# -*- coding: utf-8 -*-
"""全球陆表海：把 PaleoDEM 判为浅海、而岸线画成陆的格，统一挖成水面。

## 为什么不是一张张 PLAIN 表

`tools/seaway_wis.py` 用「中轴线 + 半宽剖面」只手画了西部内陆海道，因为
PaleoDEM 把那一条画得太窄（4–10° 宽的海道只剩 1–2 格）。但**其他陆表海
DEM 画得够宽**：欧洲白垩海、西西伯利亚海、埃罗曼加海、跨撒哈拉海道、
侏罗纪的桑丹斯海与俄罗斯台地海——它们的形状与时段 DEM 都有，
逐个手画既慢又不准。

所以分两层：

* **规则层（本脚本）**：`DEM 浅海 ∩ 岸线陆地` 全部挖成水。这是全球统一规则，
  时段完全由 PaleoDEM 的 5 Myr 帧决定，不用人工猜。
* **补丁层（seaway_wis.py）**：只对 DEM 画得太窄、会断成虚线的那一条
  （西部内陆海道）按文献宽度补。

## 史实（时段校验用）

白垩纪海侵自阿普特期起持续上升，**晚森诺曼—早土伦（约 94–90 Ma）达全球最大**，
此后高位维持到坎潘期，再长期海退至马斯特里赫特—丹尼期
（Mansour et al. 2024, *Earth-Science Reviews* 256:104863；
NL/SPB 白垩纪综述：Aptian–Turonian 连续海侵、late Cenomanian–early Turonian 峰顶）。
同一批海侵事件在特提斯、原北大西洋、西欧、北美西部内陆海道、印度都可对比。

## 做法

1. 读 `data/seaway_v3.json`（360×181，值 1 = 浅海，3 = 已挖开的水，2 = 陆）。
2. `水 = (v==1) | (v==3)`，转成 1° 方格；按行做游程合并成矩形再 union
   （逐格 union 太慢）。
3. 与 `region_map_v1.json` 的陆地环（0.1° 单位）求交，得到「画成陆的海」。
4. 从各区环里减掉；结果同时写进帧字段 `f['sea']`（度制环），供 game.js
   在区填充之后铺海色。
5. 小于 MIN_BLOB 的碎块丢弃（避免撒芝麻）。

## 用法

    python312 tools/carve_epeiric.py --dry
    python312 tools/carve_epeiric.py --write

只改环几何与帧字段，**不动区数、区序、区 id、area、at**。
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon, Point, box            # noqa: E402
from shapely.ops import unary_union                         # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RM = os.path.join(ROOT, 'data', 'region_map_v1.json')
SW = os.path.join(ROOT, 'data', 'seaway_v3.json')

MIN_BLOB = 5.0          # °²，小于这个面积的碎水块丢掉（1° 格 ≈ 1 °²，5 格起）
SIMPLIFY = 0.18         # 度，压点容差

# ── 边界形状：不做马赛克，做折线 ────────────────────────────────
# 水是从 1° 栅格拼出来的，边必然是 1° 的直角台阶。原来的做法是
# buffer(+0.45)→buffer(−0.45)（形态学开运算）再 simplify(0.18)：台阶会变成
# 45° 斜切，放大看仍是锯齿，而且顶点数反而涨（每个台阶至少 2 个点）。
# 现在改成 **Chaikin 角切**（把每个顶点换成相邻 1/4、3/4 两点）做 3 轮，
# 台阶被抹成斜线，再用较大的容差压点。结果是一条顶点很少的折线。
SMOOTH_ITERS = 3
SMOOTH_TOL = 0.45
# Chaikin 每个凸角都往里切，1° 的台阶切掉半格，整体面积会少 8–10%。
# 磨完再外扩这么多找回来（join_style=1 圆角），之后重新压点。
BUFFER_BACK = 0.15

# ── v==3（DEM 判深海、岸线判陆）的取舍 ────────────────────────────
# v==1 是「0 ~ −200 m 的浅海」，本身就是陆表海的证据，照挖。
# v==3 是两类东西混在一起：
#   · 岸线把一条**窄洋**糊成了陆（特提斯、泛大洋的桥）——该挖；
#   · 岸线与 DEM 在大陆边缘差几度，DEM 的深海格压到画出来的陆上——不该挖。
# 用两条门槛分开：成规模的（≥ DEEP_MIN_CELLS）且中位高程确实是洋底的
# （≤ DEEP_MEDIAN）才挖。1 格 ≈ 1 °² ≈ 12 400 km²，200 格 ≈ 250 万 km²，
# 只有真正的洋盆够这个量级；边缘错位带是几十格。
DEEP_MIN_CELLS = 200
DEEP_MEDIAN = -1500.0
ZM = os.path.join(ROOT, 'data', 'seaway_m16_z.json')


def load_sw():
    global _SW
    if _SW is not None:
        return _SW
    d = json.load(open(SW, encoding='utf-8'))
    W, H = d['w'], d['h']
    out = {}
    for k, fr in d['frames'].items():
        buf = bytearray(W * H)
        p = 0
        for i in range(0, len(fr), 2):
            buf[p:p + fr[i + 1]] = bytes([fr[i]]) * fr[i + 1]
            p += fr[i + 1]
        out[int(k)] = (W, H, bytes(buf))
    _SW = out
    return out


_SW = None
_WM = {}


def water_mask(k):
    """该帧判为水的格（v==1 ∪ 成规模的 v==3），与 carve 的取舍完全一致。

    判据（`check_*_vs_map`）必须用这一个，不能各自把 v==3 当海：
    v==3 里大部分是岸线与 DEM 在大陆边缘的错位带，并不挖。
    """
    import numpy as np
    if k in _WM:
        return _WM[k]
    W, H, buf = load_sw()[k]
    arr = np.frombuffer(buf, dtype=np.uint8).reshape(H, W)
    zw, zh, zf = load_z()
    zk = min(zf, key=lambda x: abs(x - k))
    z = np.array(zf[zk], dtype=np.float64).reshape(zh, zw)
    m = (arr == 1) | deep_keep(arr, z)
    _WM[k] = m
    return m


def water_at(k, lon, lat):
    """某帧某点是否判为水。"""
    m = water_mask(int(k))
    r = int(round(90 - lat))
    c = int(round((lon + 180) % 360)) % 360
    if not (0 <= r < m.shape[0]):
        return False
    return bool(m[r, c])


_ZC = None


def load_z():
    """搬移后的高程（米），与 `seaway_v3` 同一坐标系。"""
    global _ZC
    if _ZC is None:
        if not os.path.exists(ZM):
            raise SystemExit('缺 %s：先跑 tools/build_dem_m16.py' % ZM)
        d = json.load(open(ZM, encoding='utf-8'))
        W, H = d['w'], d['h']
        out = {}
        for k, fr in d['frames'].items():
            a = [0] * (W * H)
            p = 0
            for i in range(0, len(fr), 2):
                a[p:p + fr[i + 1]] = [fr[i]] * fr[i + 1]
                p += fr[i + 1]
            out[int(k)] = a
        _ZC = (W, H, out)
    return _ZC


def water_poly(W, H, buf, keep=None):
    """水格 → 多边形（按行游程合并成矩形再 union）。

    `keep` 给了就按它取舍（布尔掩膜，形状 H×W），否则 v∈{1,3} 全算水。
    """
    rects = []
    for r in range(H):
        base = r * W
        c = 0
        while c < W:
            v = buf[base + c]
            on = (keep[r, c] if keep is not None else v in (1, 3))
            if not on:
                c += 1
                continue
            c0 = c
            while c < W and (keep[r, c] if keep is not None else buf[base + c] == v):
                c += 1
            lon0 = c0 - 180
            lon1 = c - 180
            lat0 = 90 - (r + 1)
            lat1 = 90 - r
            rects.append(box(lon0, lat0, lon1, lat1))
    if not rects:
        return None
    g = unary_union(rects)
    return g


def label4(mask, W, H):
    """4 连通标记（经度环绕）。返回 (标签图, 块数)。"""
    import numpy as np
    lab = np.zeros((H, W), np.int32)
    cur = 0
    for r0 in range(H):
        row = mask[r0]
        for c0 in range(W):
            if not row[c0] or lab[r0, c0]:
                continue
            cur += 1
            st = [(r0, c0)]
            lab[r0, c0] = cur
            while st:
                r, c = st.pop()
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    r2, c2 = r + dr, (c + dc) % W
                    if 0 <= r2 < H and mask[r2, c2] and not lab[r2, c2]:
                        lab[r2, c2] = cur
                        st.append((r2, c2))
    return lab, cur


def drop_speckle(mask, W, H):
    """去掉高纬重采样摩尔纹：只保留**内部有 3×3 实心核**的水块。

    为什么会有点阵：`seaway_v3` 的浅海层是把现代 1° 格按板块旋转搬到古坐标、
    再取最近邻得到的。高纬经线收敛，源格挤到一起、中间留空，于是同一片浅海
    变成「间隔 0.4° 的对角点阵」。`water_poly` 之后那道 ±0.45° 开运算刚好把
    这些点**连成实心带**——南极—澳洲边缘因此画成七八条平行细条（"条形码"）。

    判据不用「块小」，因为点阵在 4 连通下往往是连成一片的（条带内 s 与 s 上下
    相邻），既不小也不孤立；也不用「多数滤波」，那会把真实浅海一起削掉一半。
    用**形状**：一块真海总有一处 3×3 全水（核），摩尔纹条带最宽 1–2 格，处处
    有陆格，没有核。整块按有无核取舍，水格只掉 9–25%。
    """
    import numpy as np
    lab, n = label4(mask, W, H)
    if n == 0:
        return mask
    cnt = np.zeros(mask.shape, np.int16)
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            cnt += np.roll(np.roll(mask.astype(np.int16), dr, axis=0), dc, axis=1)
    ok = np.zeros(n + 1, bool)
    ok[np.unique(lab[cnt == 9])] = True
    ok[0] = False
    return ok[lab]


def label8(mask):
    """8 连通标记（返回 (标签图, 块数)）。1° 栅格，纯 Python 够快。"""
    H, W = mask.shape
    lab = [[0] * W for _ in range(H)]
    n = 0
    for r0 in range(H):
        row = mask[r0]
        for c0 in range(W):
            if not row[c0] or lab[r0][c0]:
                continue
            n += 1
            lab[r0][c0] = n
            st = [(r0, c0)]
            while st:
                rr, cc = st.pop()
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        r2 = rr + dr
                        c2 = (cc + dc) % W
                        if 0 <= r2 < H and mask[r2][c2] and not lab[r2][c2]:
                            lab[r2][c2] = n
                            st.append((r2, c2))
    return lab, n


def deep_keep(arr, zgrid):
    """v==3 里只留「成规模 + 确实是洋底」的块。返回布尔掩膜。"""
    import numpy as np
    m3 = (arr == 3)
    if not m3.any():
        return m3
    lab, n = label8(m3)
    lab = np.array(lab, dtype=np.int32)
    out = np.zeros_like(m3)
    for i in range(1, n + 1):
        sel = (lab == i)
        cnt = int(sel.sum())
        if cnt < DEEP_MIN_CELLS:
            continue
        med = float(np.median(zgrid[sel]))
        if med > DEEP_MEDIAN:
            continue
        out |= sel
    return out


def sa(r):
    s = 0.0
    n = len(r) // 2
    for i in range(n):
        j = (i + 1) % n
        s += r[2 * i] * r[2 * j + 1] - r[2 * j] * r[2 * i + 1]
    return s / 2


def land_geom(rings):
    """按 nonzero 语义还原陆地层：与最大环同向 = 外，反向 = 洞。"""
    if not rings:
        return None
    big = max(rings, key=lambda r: abs(sa(r)))
    sgn = 1 if sa(big) > 0 else -1
    outs, hols = [], []
    for r in rings:
        pts = [(r[i] / 10.0, r[i + 1] / 10.0) for i in range(0, len(r) - 1, 2)]
        if len(pts) < 3:
            continue
        p = Polygon(pts)
        if not p.is_valid:
            p = p.buffer(0)
        (outs if sa(r) * sgn > 0 else hols).append(p)
    g = unary_union(outs)
    if hols:
        g = g.difference(unary_union(hols))
    return g


NEEDLE_ELONG = 60.0    # P²/A 超过它算「针状」
NEEDLE_AREA = 30.0     # °²，且面积小于它 → 丢掉


def drop_needles(g):
    """丢掉针状水块：1° 栅格在窄湾里会被拉成细长楔形，画出来是一根根尖刺。

    实测全库只丢 30 块 / 466 °²（海面 0.7%），但正是图上看最扎眼的那几根。
    判据用 P²/A（周长平方 / 面积），针状块能到 60 以上，成片的海在 30 以下。
    """
    if g is None or g.is_empty:
        return g
    keep = []
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.is_empty:
            continue
        if p.length ** 2 / max(p.area, 1e-9) > NEEDLE_ELONG and p.area < NEEDLE_AREA:
            continue
        keep.append(p)
    if not keep:
        return None
    return unary_union(keep)


def rings_of(g):
    out = []
    for poly in getattr(g, 'geoms', [g]):
        if not isinstance(poly, Polygon) or poly.is_empty:
            continue
        for ring in [poly.exterior] + list(poly.interiors):
            flat = []
            for x, y in list(ring.coords)[:-1]:
                flat.append(round(float(x), 2))
                flat.append(round(float(y), 2))
            if len(flat) >= 6:
                out.append(flat)
    return out


def chaikin(pts, iters=SMOOTH_ITERS):
    """闭合环的 Chaikin 角切。每个顶点 → 两条新点，台阶被抹成斜线。"""
    if len(pts) < 4:
        return pts
    p = list(pts)
    for _ in range(iters):
        out = []
        n = len(p)
        for i in range(n):
            x0, y0 = p[i]
            x1, y1 = p[(i + 1) % n]
            out.append((0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1))
            out.append((0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1))
        p = out
    return p


def smooth_poly(g):
    """把多边形（含洞）磨圆并压点。容差按 SMOOTH_TOL，顶点数通常降到 1/10。"""
    outs = []
    for poly in getattr(g, 'geoms', [g]):
        if not isinstance(poly, Polygon) or poly.is_empty:
            continue
        try:
            shell = chaikin(list(poly.exterior.coords)[:-1])
            holes = [chaikin(list(it.coords)[:-1]) for it in poly.interiors]
            p = Polygon(shell, holes)
            if not p.is_valid:
                p = p.buffer(0)
            p = p.simplify(SMOOTH_TOL, preserve_topology=True)
            if not p.is_valid:
                p = p.buffer(0)
            if BUFFER_BACK:
                p = p.buffer(BUFFER_BACK, join_style=1)
            p = p.simplify(SMOOTH_TOL * 0.5, preserve_topology=True)
            if p is not None and not p.is_empty and p.area >= MIN_BLOB:
                outs.append(p)
        except Exception:
            outs.append(poly)
    if not outs:
        return None
    return unary_union(outs)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    write = '--write' in sys.argv
    rm = json.load(open(RM, encoding='utf-8'))
    sw = load_sw()
    keys = sorted(sw)
    tot = 0.0
    for f in rm['frames']:
        ma = f['ma']
        k = min(keys, key=lambda x: abs(x - ma))
        W, H, buf = sw[k]
        import numpy as np
        arr = np.frombuffer(buf, dtype=np.uint8).reshape(H, W)
        zw, zh, zf = load_z()
        zk = min(zf, key=lambda x: abs(x - k))
        zgrid = np.array(zf[zk], dtype=np.float64).reshape(zh, zw)
        keep = (arr == 1)
        d3 = deep_keep(arr, zgrid)
        n3 = int(d3.sum())
        keep |= d3
        keep = drop_speckle(keep, W, H)
        wat = water_poly(W, H, buf, keep)
        if wat is None:
            print('%3d Ma  无浅海' % ma)
            continue
        land = land_geom(f['land'])
        if land is None:
            continue
        cut = land.intersection(wat)
        if cut.is_empty:
            print('%3d Ma  浅海与陆地不相交' % ma)
            continue
        # **产地保护**：每个生物群落点周围 2.5° 不挖。
        # 理由：`at` 是人工核对过的产地位置，落在水里说明 DEM 与文献冲突
        # （坦达古鲁、索伦霍芬、瑟兰都是潟湖/礁湖相，DEM 把整片判成浅海）。
        # 判据里「文献说是陆地」优先于「DEM 说是水」，这与 `check_*_vs_lit`
        # 的取向一致。第一遍没做保护，755 个落点里有 59 个掉进海里。
        prot = []
        for reg in f['regions']:
            for b in (reg.get('bio') or []):
                prot.append(Point(b[3], b[4]).buffer(2.5))
        if prot:
            cut = cut.difference(unary_union(prot))
            if cut.is_empty:
                continue
        # 去碎块
        keep = [p for p in getattr(cut, 'geoms', [cut]) if p.area >= MIN_BLOB]
        cut = unary_union(keep) if keep else None
        if cut is None or cut.is_empty:
            print('%3d Ma  切出来的都是碎块' % ma)
            continue
        # 1° 方格拼出来的边是直角台阶。Chaikin 角切 3 轮把它抹成斜线，
        # 再按 SMOOTH_TOL 压点——要的是「顶点少的折线」，不是马赛克。
        cut = smooth_poly(cut)
        if cut is None or cut.is_empty:
            continue
        # 存成帧字段，并在区环里减掉
        cut = drop_needles(cut)
        if cut is None or cut.is_empty:
            f['sea'] = []
            continue
        rr_new = rings_of(cut)
        # **先清空再写**：`extend` 会让重跑变成叠加（2026-11-15 实测跑第二遍，
        # 海环 78 → 156，同一片海被画两遍，颜色叠深）。
        f['sea'] = rr_new
        nv = sum(len(x) // 2 for x in rr_new)
        dreg = 0.0
        for j, r in enumerate(f['regions']):
            rr = r.get('rings') or []
            if not rr:
                continue
            g = None
            for ring in rr:
                pts = [(ring[i], ring[i + 1]) for i in range(0, len(ring) - 1, 2)]
                if len(pts) < 3:
                    continue
                p = Polygon(pts)
                if not p.is_valid:
                    p = p.buffer(0)
                g = p if g is None else g.union(p)
            if g is None:
                continue
            ng = g.difference(cut)
            if ng.is_empty:                    # 整区被淹：保留原环，宁可不动
                continue
            dreg += g.area - ng.area
            if not write:
                continue
            r['rings'] = rings_of(ng)
        print('%3d Ma  浅海∩陆地 %7.1f °²（%d 块 / %d 顶点）| 各区减 %.1f °² | v3 保留 %d 格'
              % (ma, cut.area, len(getattr(cut, 'geoms', [cut])), nv, dreg, n3))
        tot += cut.area
    print('\n合计挖出水面 %.1f °²' % tot)
    if not write:
        print('（--dry，未写入）')
        return
    json.dump(rm, open(RM, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('已写入。接着重打 pack_map / build_play / build_standalone，'
          '并刷新 region-map.html 的 const D 行。')


if __name__ == '__main__':
    main()
