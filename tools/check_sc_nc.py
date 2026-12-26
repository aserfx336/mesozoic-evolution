# -*- coding: utf-8 -*-
"""华南与华北的相对位置：在六套模型里各是多少，我们的地图画的又是多少。

为什么单查这一对。东亚的绝对古坐标在模型之间能差 60° 经度
（`tools/check_coast_models.py`），但那个数里混着两件事：

  1. **整块平移** —— 真极漂移有没有校正、参考系怎么定。两块一起被搬走，
     相对格局没变，对玩法没影响。
  2. **几何错误** —— 两块被拉开、叠在一起、或转错角度。这是真画错。

秦岭—大别缝合带给了唯一能分开这两件事的判据。它闭合于**晚三叠世**
（Meng & Zhang 1999, Geology 27:123，指出存在两条缝合带，最终沿勉略缝合带
在晚三叠世拼合；古地磁 APWP 收敛也支持这一时限）。此后华北与华南之间
**再没有洋盆**——两块此后是同一块欧亚的一部分。

于是判据很硬：
  · 换模型，两块的中心距可以有差（那是绝对位置的事）
  · 但**同一模型内**，两块在拼合之后不允许再有相对运动
  · 拼合之前，两块应当**相向**收敛（相对位移单调减小）

三个量：
  · 中心距 —— 还挨不挨着
  · 相对位移（自 195 Ma 起）—— 拼合后有没有偷偷滑动
  · 混血偏移 —— 块的经度与纬度是不是来自同一个模型

用法：
    python tools/check_sc_nc.py
"""

import json
import math
import os
import sys

import pygplates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import compare_models as M          # noqa: E402
import world_model as G             # noqa: E402
import geocoord as C                # noqa: E402

TIMES = [228, 215, 201, 195, 183, 168, 152, 135, 120, 105, 90, 75, 66]

# 参照点全部取克拉通内部，离缝合带与板块边界都远。这样六套模型的分区
# 不会把同一个点判给不同的块，量出来的差就是旋转的差，不是「这点归谁」。
NORTH = [('北京', 116.4, 39.9), ('大同', 113.3, 40.1), ('太原', 112.5, 37.9),
         ('济南', 117.0, 36.7), ('安阳', 114.4, 36.1)]
SOUTH = [('武汉', 114.3, 30.6), ('长沙', 113.0, 28.2), ('南昌', 115.9, 28.7),
         ('贵阳', 106.7, 26.6), ('广州', 113.3, 23.1)]

# 我们的地图里，这两块各由 3 个块构成（`world_model.BL`）
OUR_N = ['ordos', 'yanliao', 'jiao']
OUR_S = ['sich', 'xia', 'you']

# 判据（先写死，再看结果，不许事后改门槛）
LOCK_FROM = 195        # 缝合带闭合：此后相对位移应为 0
MAX_SLIDE_KM = 150     # 允许的残差（数值误差级）


def sph_km(a, b):
    p1, p2 = math.radians(a[1]), math.radians(b[1])
    dl = math.radians(b[0] - a[0])
    c = (math.sin(p1) * math.sin(p2) +
         math.cos(p1) * math.cos(p2) * math.cos(dl))
    return math.degrees(math.acos(max(-1.0, min(1.0, c)))) * 111.19


def pt_km(p, q):
    return sph_km(p.to_lat_lon()[::-1], q.to_lat_lon()[::-1])


def rot_pt(rot, part, lon, lat, ma):
    r = part.partition_point(pygplates.PointOnSphere(lat, lon))
    if r is None:
        return None
    pid = r.get_feature().get_reconstruction_plate_id()
    q = rot.get_rotation(ma, pid) * pygplates.PointOnSphere(lat, lon)
    qlat, qlon = q.to_lat_lon()
    return ((qlon + 180) % 360) - 180, qlat, pid


def mean_lonlat(pts):
    x = y = z = 0.0
    for lon, lat in pts:
        lo, la = math.radians(lon), math.radians(lat)
        x += math.cos(la) * math.cos(lo)
        y += math.cos(la) * math.sin(lo)
        z += math.sin(la)
    n = math.sqrt(x * x + y * y + z * z)
    if n < 1e-12:
        return 0.0, 0.0
    return (math.degrees(math.atan2(y, x)),
            math.degrees(math.asin(max(-1, min(1, z / n)))))


def section_models(mods):
    """六套模型：中心距、相对位移、纬差。"""
    out = {}
    print('A. 华北—华南 中心距（km）')
    print('%-13s %-6s' % ('模型', '参考系') + ''.join('%6d' % t for t in TIMES))
    for nm, (rot, part), rf in mods:
        N, S_, pids = [], [], None
        for _, lon, lat in NORTH[:1] + SOUTH[:1]:
            pass
        # 用两个代表点定板块 id，再取全部点的位置
        pid_n = pt = None
        rn = rot_pt(rot, part, *NORTH[2][1:], TIMES[0])
        rs = rot_pt(rot, part, *SOUTH[0][1:], TIMES[0])
        pid_n, pid_s = (rn[2] if rn else None), (rs[2] if rs else None)

        vals, row = {}, []
        for t in TIMES:
            nn = [rot_pt(rot, part, lon, lat, t) for _, lon, lat in NORTH]
            ss = [rot_pt(rot, part, lon, lat, t) for _, lon, lat in SOUTH]
            nn = [(x[0], x[1]) for x in nn if x]
            ss = [(x[0], x[1]) for x in ss if x]
            if len(nn) < 3 or len(ss) < 3:
                row.append('%6s' % '—')
                continue
            cn, cs = mean_lonlat(nn), mean_lonlat(ss)
            vals[t] = dict(d=sph_km(cn, cs), dlat=cn[1] - cs[1],
                           cn=cn, cs=cs)
            row.append('%6.0f' % vals[t]['d'])
        out[nm] = dict(frame=rf, pid=(pid_n, pid_s), vals=vals)
        print('%-13s %-6s' % (nm, rf) + ''.join(row))

    # ── 相对运动：以 195 Ma 为基准 ──
    # 这里**必须**用 R_fixed⁻¹·R_moving 自己合成。
    # pyGPlates 的 get_rotation(t, moving, fixed) 两参版本不等于这个合成
    # （实测 66 Ma 给 (28.98°N, 149.2°E)，而正确合成给 (27.74°N, 114.2°E)），
    # 用它会把「刚性连接」误判成「滑了 1300 km」。这个坑踩过一次。
    print('\nB. 华南相对华北，自 %d Ma 起滑了多远（km）' % LOCK_FROM)
    print('%-13s %-8s' % ('模型', '板块 id') + ''.join('%6d' % t for t in TIMES))
    for nm, (rot, part), rf in mods:
        a, b = out[nm]['pid']
        if a is None or b is None:
            print('%-13s 分区失败' % nm)
            continue
        P = pygplates.PointOnSphere(SOUTH[0][2], SOUTH[0][1])

        def rel(t=None):
            return (rot.get_rotation(t, a).get_inverse() *
                    rot.get_rotation(t, b))

        base = rel(LOCK_FROM) * P
        row = []
        slide = {}
        for t in TIMES:
            d = pt_km(rel(t) * P, base)
            slide[t] = d
            row.append('%6.0f' % d)
        out[nm]['slide'] = slide
        print('%-13s %3d/%-4d' % (nm, a, b) + ''.join(row))
    return out


def section_ours(out):
    """我们的地图：同一口径下的中心距，以及「混血坐标」偏移。"""
    P = json.load(open(os.path.join(ROOT, 'data', 'paleo_blocks_paleomap.json'),
                       encoding='utf-8'))['blocks']
    LON = C.block_lon()
    SL = G.SLICES

    def cen(ids, si, lat_src):
        """向量质心。**不能用经纬度的中位数**——那个量不是刚体不变量：
        地体一转，中位经度与中位纬度拼出来的点自己就会漂，于是「刚体」
        也会被量出几百公里的假运动（本工具 v1 就栽在这里）。"""
        tid = 'nchi' if ids is OUR_N else 'schi'
        x = y = z = 0.0
        n = 0
        for b in ids:
            lon = LON[b][si]
            lat = P[b]['lat'][si] if lat_src == 'P' else G.block_lat(tid, b, si)
            if lon is None or lat is None:
                continue
            lo, la = math.radians(lon), math.radians(lat)
            x += math.cos(la) * math.cos(lo)
            y += math.cos(la) * math.sin(lo)
            z += math.sin(la)
            n += 1
        if not n:
            return 0.0, 0.0
        r = math.sqrt(x * x + y * y + z * z)
        return (math.degrees(math.atan2(y, x)),
                math.degrees(math.asin(max(-1, min(1, z / r)))))

    print('\nC. 我们的地图 vs PALEOMAP 自己的块表（中心距，km，向量质心）')
    print('%-6s %12s %12s %8s' % ('Ma', '全用 PALEOMAP', '我们（刚体表）', '差'))
    rows = []
    for si, s in enumerate(SL):
        a = cen(OUR_N, si, 'P')
        b = cen(OUR_S, si, 'P')
        c = cen(OUR_N, si, 'U')
        d = cen(OUR_S, si, 'U')
        dp, du = sph_km(a, b), sph_km(c, d)
        rows.append(dict(ma=s.ma, paleomap=dp, ours=du, diff=du - dp))
        print('%6d %12.0f %12.0f %8.0f' % (s.ma, dp, du, du - dp))
    out['_ours'] = rows

    # 混血偏移：经度来自 PALEOMAP，纬度来自手调轨迹，二者拼起来
    # 指的那个点，两套模型都不认。量它离 PALEOMAP 自己的点有多远。
    print('\nD. 我们的 (经,纬) 离 PALEOMAP 同名块多远'
          '（东亚六块现在是刚体表，纬度按古地磁，差值是**设计上的**）')
    print('%-9s %-7s' % ('块', '纬度来源') +
          ''.join('%6d' % s.ma for s in SL))
    hyb = []
    for tid, bs in G.BLOCKS.items():
        for b in bs:
            bid = b[0]
            if bid not in P:
                continue
            src = 'ANCHOR' if bid in G.ANCHOR else '手调'
            ds = []
            for si in range(len(SL)):
                pl, pt = P[bid]['lon'][si], P[bid]['lat'][si]
                ol, ot = LON[bid][si], G.block_lat(tid, bid, si)
                if None in (pl, pt, ol, ot):
                    ds.append(None)
                    continue
                ds.append(sph_km((pl, pt), (ol, ot)))
            hyb.append(dict(id=bid, src=src, d=ds))
            print('%-9s %-7s' % (bid, src) +
                  ''.join('%6.1f' % d if d is not None else '     —'
                          for d in ds))
    out['_hybrid'] = hyb

    # 228 那一片单独看：ANCHOR 在 228 也是外推的，两套都不稳。
    # 183 之后才是「缝合已闭合、坐标该稳」的区间。
    def stat(hs, lo=0):
        v = [d for h in hs for d in h['d'][lo:] if d]
        v.sort()
        return len(v), (v[len(v) // 2] if v else 0), (v[-1] if v else 0)

    RIGID6 = {'ordos', 'yanliao', 'jiao', 'sich', 'xia', 'you'}
    for tag, cond in (('ANCHOR 纬 + PALEOMAP 经（同源）', lambda h: h['src'] == 'ANCHOR'),
                      ('刚体表（东亚六块）', lambda h: h['id'] in RIGID6),
                      ('手调纬 + PALEOMAP 经（余下九块）',
                       lambda h: h['src'] == '手调' and h['id'] not in RIGID6)):
        hs = [h for h in hyb if cond(h)]
        n1, m1, x1 = stat(hs)
        n2, m2, x2 = stat(hs, lo=3)      # 从 183 起
        print('\n  %s' % tag)
        print('    全时段   %3d 个，中位 %4.0f km，最大 %5.0f km' % (n1, m1, x1))
        print('    183 之后 %3d 个，中位 %4.0f km，最大 %5.0f km' % (n2, m2, x2))
    return out


def main():
    mods = []
    for nm, d, src, rf in M.MODELS:
        m = M.load(nm, d)
        if m:
            mods.append((nm, m, rf))
    out = section_models(mods)

    print('\nE. 判定（%d Ma 之后相对位移应 ≈ 0，容差 %d km）'
          % (LOCK_FROM, MAX_SLIDE_KM))
    for nm in out:
        if not isinstance(out[nm], dict) or 'slide' not in out[nm]:
            continue
        after = [v for t, v in out[nm]['slide'].items() if t <= LOCK_FROM]
        worst = max(after)
        before = out[nm]['slide'].get(228)
        verdict = '刚性连接 ✓' if worst <= MAX_SLIDE_KM else '仍在滑动 ✗'
        print('  %-13s 拼合前 %4.0f km → 拼合后最大 %3.0f km   %s'
              % (nm, before if before else 0, worst, verdict))

    out = section_ours(out)

    rows = out['_ours']
    late = [r for r in rows if r['ma'] <= LOCK_FROM]
    span_ours = max(r['ours'] for r in late) - min(r['ours'] for r in late)
    span_p = max(r['paleomap'] for r in late) - min(r['paleomap'] for r in late)
    print('\nF. 我们的地图在 %d Ma 之后的中心距极差：%.0f km' % (LOCK_FROM, span_ours))
    print('   PALEOMAP 自身的极差：%.0f km（它的块表抽样误差）' % span_p)
    if span_ours > span_p + 50:
        print('   → 超出 %.0f km，等于凭空让两块地又相对运动了一回'
              % (span_ours - span_p))
    else:
        print('   → 比 PALEOMAP 自己的块表还稳（%.0f vs %.0f km）：刚体表生效'
              % (span_ours, span_p))

    res = os.path.join(ROOT, 'data', 'sc_nc_check.json')
    json.dump(dict(times=TIMES, lock_from=LOCK_FROM,
                   models={nm: dict(frame=v['frame'], pid=v.get('pid'),
                                    vals={str(t): x for t, x in
                                          v['vals'].items()},
                                    slide={str(t): x for t, x in
                                           v.get('slide', {}).items()})
                           for nm, v in out.items()
                           if isinstance(v, dict) and 'vals' in v},
                   ours=rows, hybrid=out['_hybrid']),
              open(res, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n→ %s' % res)


if __name__ == '__main__':
    main()
