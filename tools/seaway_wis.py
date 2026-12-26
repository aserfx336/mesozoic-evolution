# -*- coding: utf-8 -*-
"""西部内陆海道（Western Interior Seaway）：把陆表海从陆地里挖出来。

## 为什么必须单独做

`region_map_v1.json` 的陆地环（`f['land']`）与各区环（`f['regions'][j]['rings']`）
都是**今日 0 m 岸线旋转**得到的。这套几何**结构上不可能有陆表海**——
陆表海是大陆内部的浅水淹没，不是板块边界，任何板块重建都不会把它画出来。

`data/seaway_v3.json`（PALEOMAP PaleoDEM 切的 0 ~ −200 m 浅海）里其实**有**
这条海道，但区表这一层没用它：`build_regions` 的陆地掩膜是
`岸线 ∧ (DEM != 3)`，只减掉手工挖开的 881 格，**把 v==1 的浅海当成了陆地**。
于是 93 Ma 的北美在图上是一整块，而实际上被海道劈成拉腊米迪亚与阿巴拉契亚。

## 怎么补

不用 DEM 栅格直接挖，两个理由：

1. 1° 栅格把这条 4–10° 宽的海道画成 1–2 格，越往南越断（93 Ma 在 35°N
   只剩 1 格），挖出来是虚线而不是海。
2. 区表的最小格是「省 × 纬带」（全球 156 格，每格约 7°），比海道还粗，
   靠栅格挖必然挖穿。

所以按文献给一条**带宽度的时间序列**：中轴线固定在北美大平原（现代坐标），
每帧给一个半宽剖面，逐帧做古坐标旋转后连同陆地环、区环一起减掉。

## 史实与取值依据

* 起止：阿普特—马斯特里赫特（Aptian–Maastrichtian），最早是北方的**莫瑞海**
  （Mowry Sea，以 Mowry 页岩命名），南方墨西哥湾一支原属特提斯；两支在
  晚白垩世连通成完整海道（Kauffman 1984；Cumbaa, Shimada & Cook 2010）。
* 最大期：森诺曼—土伦期（~93 Ma）。最大时南北纵贯 4800 km（北冰洋—墨西哥湾），
  宽约 1000–1600 km，中部水深约 100 m（Kauffman 1977, 1984）。
  另一组常见数字：宽 1000 km、深 800–900 m（维基百科，引 Kauffman）。
* 退却：晚白垩世拉拉米造山持续抬升，海道在达科他地区断开、南退，残余称
  **皮埃尔海道**（Pierre Seaway）；古新世初只剩密西西比湾。
* 分隔：把北美分成西侧的**拉腊米迪亚**（Laramidia）与东侧的**阿巴拉契亚**
  （Appalachia）——这正是游戏里北美东西两套动物群不能混的前提。

半宽按「宽 1000–1600 km」折算（45°N 处 1° 经度 ≈ 79 km，故 8–12° ≈ 630–950 km，
取偏保守值）。莫瑞海阶段只开北段，南方墨西哥湾一支另算，两者在 98 Ma 前后才连通。

## 用法

    python312 tools/seaway_wis.py --dry        # 逐帧报挖掉的面积
    python312 tools/seaway_wis.py --write      # 写入 region_map_v1.json

只改环几何，**不动区数、区序、area、at**——`f??.bin` 的 nRegions 与 world.js 都不受影响。
跑完重打 `pack_map.py`、`build_play.py`、`build_standalone.py`，并刷新
`docs/region-map.html` 的 `const D` 行。
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon, MultiPolygon          # noqa: E402
from shapely.ops import unary_union                         # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RM = os.path.join(ROOT, 'data', 'region_map_v1.json')

# 中轴线：现代经纬度，从墨西哥湾岸到北冰洋岸
AXIS = [
    (-96.5, 27.3), (-97.4, 30.5), (-98.6, 34.0), (-100.0, 37.5),
    (-101.2, 41.0), (-102.6, 44.5), (-104.4, 48.0), (-106.6, 51.5),
    (-109.4, 55.0), (-113.0, 59.0), (-117.5, 64.0), (-122.5, 69.5),
]

# 每帧的半宽剖面（度）。键是帧年代，值是 [(现代纬度下限, 半宽), ...]
# 半宽按纬度分段线性插值；列表两端之外为 0。
PROFILE = {
    118: [],
    113: [(52, 1.8), (62, 1.6)],                        # 莫瑞海：只开北段
    108: [(48, 2.6), (60, 2.2)],
    103: [(46, 3.6), (56, 3.0), (33, 1.4)],             # 北段宽 + 墨西哥湾一支，中间未连通
     98: [(25, 4.0), (35, 5.0), (55, 4.6), (66, 3.4)],  # 连通
     93: [(25, 4.6), (35, 6.2), (50, 6.0), (66, 4.2)],  # 最大期（半宽 6° ≈ 950 km at 45°N）
     88: [(26, 4.0), (38, 5.2), (54, 4.8), (64, 3.4)],
     83: [(27, 3.6), (40, 4.6), (54, 4.2), (62, 3.0)],
     78: [(28, 3.2), (42, 4.0), (54, 3.6), (60, 2.6)],
     73: [(30, 2.6), (44, 3.2), (54, 2.8)],             # 皮埃尔海道，南退
     68: [(29, 1.8), (40, 2.0)],                        # 只剩南段
     66: [],
}

TAPER = 0.06        # 两端各 12% 的轴长上宽度渐收，避免海道两端是刀切
NSEG = 60           # 中轴线插值段数


def _width_at(prof, lat):
    """按纬度插值半宽（度）。prof 为 [(lat, w), ...]，按 lat 升序。"""
    if not prof:
        return 0.0
    pts = sorted(prof)
    if lat <= pts[0][0]:
        return pts[0][1]
    if lat >= pts[-1][0]:
        return pts[-1][1]
    for (a, wa), (b, wb) in zip(pts, pts[1:]):
        if a <= lat <= b:
            t = (lat - a) / (b - a)
            return wa + (wb - wa) * t
    return 0.0


def _axis_samples():
    """把中轴线加密到 NSEG 段，返回 [(lon, lat, t)]，t 是弧长参数 0..1。"""
    out = []
    tot = 0.0
    seg = []
    for a, b in zip(AXIS, AXIS[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        seg.append((a, b, d))
        tot += d
    acc = 0.0
    for a, b, d in seg:
        n = max(1, int(round(NSEG * d / tot)))
        for i in range(n):
            t = i / n
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                        (acc + d * t) / tot))
        acc += d
    out.append((AXIS[-1][0], AXIS[-1][1], 1.0))
    return out


def _smooth(t):
    """两端渐收因子：中间 1，两端 0。"""
    if t < TAPER:
        x = t / TAPER
    elif t > 1 - TAPER:
        x = (1 - t) / TAPER
    else:
        return 1.0
    return 0.5 - 0.5 * math.cos(math.pi * x)


def corridor(ma, to_map):
    """该帧的走廊多边形（地图坐标），没有则 None。"""
    prof = PROFILE.get(ma)
    if not prof:
        return None
    left, right = [], []
    ok = 0
    for lon, lat, t in _axis_samples():
        w = _width_at(prof, lat) * _smooth(t)
        if w <= 0.05:
            continue
        mlon, mlat, _pid = to_map(lon, lat, ma)
        if mlon is None:
            continue
        ok += 1
        left.append((mlon, mlat, w, lon, lat))
        right.append((mlon, mlat, w, lon, lat))
    if ok < 4:
        return None
    # 用相邻点求法向，左右各偏 w 度
    chain_l, chain_r = [], []
    for i, (x, y, w, _lo, _la) in enumerate(left):
        j0 = max(0, i - 1)
        j1 = min(len(left) - 1, i + 1)
        dx = left[j1][0] - left[j0][0]
        dy = left[j1][1] - left[j0][1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        chain_l.append((x + nx * w, y + ny * w))
        chain_r.append((x - nx * w, y - ny * w))
    ring = chain_l + chain_r[::-1]
    if len(ring) < 5:
        return None
    p = Polygon(ring)
    if not p.is_valid:
        p = p.buffer(0)
    if p.is_empty:
        return None
    return p


def rings_of_geom(g, flip=False):
    """shapely 几何 → [ring, ...]，ring 是 [lon, lat, ...] 扁平数组。

    **绕向要按目标层的约定**：源文件里两层的绕向是相反的——
    区环是逆时针（正面积，见 93 Ma：65 正 / 1 负），陆地环是顺时针
    （93 Ma：123 负 / 8 正，那 8 个正的正是洞）。页面用 `nonzero` 填充，
    绕向决定「这块是实心还是洞」，所以陆地这一层要整体翻向（`flip=True`），
    否则挖出来的海道会变成实心。第一版没翻，结果陆地反而多了 700 °²。
    """
    out = []
    polys = [g] if isinstance(g, Polygon) else list(getattr(g, 'geoms', []))
    for poly in polys:
        if not isinstance(poly, Polygon) or poly.is_empty:
            continue
        for k, ring in enumerate([poly.exterior] + list(poly.interiors)):
            if k == 0:
                pts = list(ring.coords)                     # 外环按原向
            else:
                pts = list(ring.coords)[::-1]               # 洞反向，nonzero 才挖得掉
            flat = []
            for x, y in pts[:-1] if len(pts) > 1 else pts:
                flat.append(round(float(x), 2))
                flat.append(round(float(y), 2))
            if len(flat) >= 6:
                if flip:
                    pts2 = [(flat[i], flat[i + 1]) for i in range(0, len(flat), 2)]
                    flat = []
                    for x, y in pts2[::-1]:
                        flat.append(x)
                        flat.append(y)
                out.append(flat)
    return out


def _scale(g, k):
    from shapely.affinity import scale as _sc
    return _sc(g, xfact=k, yfact=k, origin=(0, 0))


def union_rings(rings):
    ps = []
    for r in rings:
        pts = [(r[i], r[i + 1]) for i in range(0, len(r) - 1, 2)]
        if len(pts) < 3:
            continue
        p = Polygon(pts)
        if not p.is_valid:
            p = p.buffer(0)
        if not p.is_empty:
            ps.append(p)
    if not ps:
        return None
    return unary_union(ps)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    dry = '--dry' in sys.argv or '--write' not in sys.argv
    import mapcoord as MC

    rm = json.load(open(RM, encoding='utf-8'))
    tot_land = 0.0
    tot_reg = 0.0
    touched = 0
    for f in rm['frames']:
        ma = f['ma']
        cor = corridor(ma, MC.to_map)
        if cor is None:
            print('%3d Ma  无海道' % ma)
            continue
        # ① 陆地层：**不动**。
        #    试过把走廊作为反向环追加进 `f['land']` 当洞，两次都不稳：
        #    陆地外环本身在个别帧互相重叠（绕数 −2），一个 +1 的洞抵不干净；
        #    而 shapely 输出环的绕向又不保证，重算整层会把 8 个真洞弄丢。
        #    改成把走廊单独下发成一帧字段 `wis`，由 game.js 在**区填充之后**
        #    铺一层海色——这样既不碰原有几何，也不依赖绕数。
        wring = []
        for x, y in list(cor.exterior.coords)[:-1]:
            wring.append(round(x, 2))
            wring.append(round(y, 2))
        dl = cor.area
        # ② 各区环
        dr = 0.0
        newrings = {}
        for j, r in enumerate(f['regions']):
            g = union_rings(r.get('rings') or [])
            if g is None:
                continue
            ng = g.difference(cor)
            dr += g.area - (ng.area if ng is not None else 0.0)
            newrings[j] = rings_of_geom(ng) if ng is not None else []
        print('%3d Ma  走廊 %7.1f °² | 陆地 −%6.1f °² | 各区 −%6.1f °²'
              % (ma, cor.area, dl, dr))
        tot_land += dl
        tot_reg += dr
        touched += 1
        if not dry:
            f.setdefault('wis', []).append(wring)
            for j, rr in newrings.items():
                f['regions'][j]['rings'] = rr

    print('\n合计：陆地 −%.1f °²，各区 −%.1f °²，%d 帧有海道' % (tot_land, tot_reg, touched))
    if dry:
        print('（--dry，未写入）')
        return
    json.dump(rm, open(RM, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('已写入 region_map_v1.json。接着重打 pack_map / build_play / 单文件版，'
          '并刷新 region-map.html 的 const D 行。')


if __name__ == '__main__':
    main()
