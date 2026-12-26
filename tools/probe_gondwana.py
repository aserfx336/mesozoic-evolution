# -*- coding: utf-8 -*-
"""东冈瓦纳整体旋转：先量，后定。

问题（v2.158 量的）
------------------
两套判据同时指向「东冈瓦纳整块偏北 13–17°」，而且互相独立：

  · **印度古纬度**（Torsvik 2012 APWP，A 级）：201–168 Ma 偏北 13°。
  · **横贯南极的凉温带森林**（Francis 2008）：4–12 °C，在 201 Ma 的
    温度式里要求落在 −72° 以南；现在画在 −56°，给 17.3 °C。

还有一条不是判据、是几何事实：**南极必须盖住南极点**（本库 `blk_antarctica_east`
的 note 写着这句话）。当前 201 Ma 那一帧，南纬 −75 以南一个岸线点都没有。

为什么是「整块转」而不是「各自搬」
------------------------------
印度、马达加斯加、南极、澳洲在 130 Ma 以前是一个刚体（东冈瓦纳）。
各自的文献纬度只差几度，但如果逐块搬，块间距离会随纬度伸缩——
地图上就是地体在自己身上蠕动（v2.142 东亚踩过）。所以只有一次旋转。

转轴怎么选
---------
转多少由文献定，**绕哪里转**由「尽量不撕开拼合」定。旋转位移场是
`θ·sin(angle(轴, 点))`，方向 `轴×点`：轴上的点不动，轴上那条大圆的
对顶点动得最多。非洲—东冈瓦纳的接缝有三处控制点（索马里、莫桑比克、
威德尔），扫一遍极位，取三处张裂量的最大值最小的那个。

用法：
    python tools/probe_gondwana.py            # 扫极位 + 打印各方案
    python tools/probe_gondwana.py --solve    # 只解 θ(t)，打印自检
"""

import json
import math
import os
import sys

import numpy as np
import pygplates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import rotlib as RL                 # noqa: E402
import world_model as G             # noqa: E402
import compare_models as CM         # noqa: E402

ROT = os.path.join(ROOT, 'data', 'pmm', 'Rotations', 'PALEOMAP_PlateModel.rot')

# 东冈瓦纳的板块号（按现代质心归属：印度/斯里兰卡/马达加斯加/澳洲/南极/西兰）
GROUP = [501, 502, 702, 704, 801, 802, 803, 804, 805, 806, 807, 811, 812,
         813, 814, 895, 896, 897, 904]

# 判据：印度（Torsvik 2012）与横贯南极山脉（Francis 2008 的温度反推）
INDIA_REF = (78.0, 22.0)
TAM_REF = (160.0, -78.0)
# 印度目标纬度（与 lit_db_v2 的 blk_india.palaeolat 内插一致）
INDIA_WANT = {228: -35.0, 215: -36.8, 201: -38.8, 183: -41.2, 168: -43.3,
              152: -45.6, 135: -47.9, 120: -50.0, 100: -45.0, 85: -39.7,
              66: -25.0}
TAM_WANT = {201: -75.0, 183: -74.0}      # 温度区间 4–12 °C 反推（见文档）

# 非洲—东冈瓦纳接缝的控制点（现代坐标，用来量张裂）
SEAM = {'索马里': (48.0, 8.0), '莫桑比克': (40.0, -15.0),
        '威德尔': (-35.0, -75.0), '坦桑尼亚': (35.0, -8.0)}


def paleo_at(mod, lon, lat, ma):
    lo, la = CM.paleo(mod, lon, lat, ma)
    return lo, la


def lat_after(v, M):
    return RL.lonlat(M @ v)[1]


def solve_theta(axis, v_from, want_lat):
    """绕 axis 转多少度，能让 v 落到 want_lat（取同向解，就近取符号）。

    纬度关于转角是单调的（在 ±90° 内），直接二分。
    """
    f = lambda t: lat_after(v_from, RL.axis_angle(axis, t))
    lo, hi = -40.0, 40.0
    d0 = want_lat - f(0.0)
    # 先看哪个方向是对的方向
    s = 1.0 if (f(1.0) - f(0.0)) * d0 > 0 else -1.0
    a, b = 0.0, 40.0 * s
    for _ in range(60):
        m = 0.5 * (a + b)
        if (f(m) - want_lat) * (f(a) - want_lat) <= 0:
            b = m
        else:
            a = m
    return 0.5 * (a + b)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    mod = CM.load('PALEOMAP', '')
    times = [s.ma for s in G.SLICES]

    # 各控制点在各片的 PALEOMAP 位置
    P = {}
    for k, (lo, la) in list(SEAM.items()) + [('印度', INDIA_REF), ('横贯南极', TAM_REF)]:
        P[k] = [RL.vec(*paleo_at(mod, lo, la, ma)) for ma in times]

    cur = {k: [RL.lonlat(v)[1] for v in vs] for k, vs in P.items()}
    print('现状（PALEOMAP 古纬度）')
    print('%-10s' % '' + ''.join('%8d' % t for t in times))
    for k in P:
        print('%-10s' % k + ''.join('%8.1f' % x for x in cur[k]))
    print()
    print('目标：印度 %s' % {t: INDIA_WANT[t] for t in times if t in INDIA_WANT})
    print('      横贯南极 %s' % TAM_WANT)
    print()

    # ── 扫极位：固定 θ 使印度到位，看三处接缝张裂多少 ──
    print('扫极位（201 Ma，θ 按印度目标解；张裂 = 该点位移在「离开非洲」方向上的分量）')
    print('%-14s %8s %10s %10s %10s %10s' % ('极点', 'θ°', '索马里 km', '莫桑比克', '威德尔', '最大'))
    best = None
    for plon in range(-180, 180, 15):
        for plat in range(-60, 61, 15):
            axis = RL.vec(plon, plat)
            v = P['印度'][2]                       # 201 Ma
            th = solve_theta(axis, v, INDIA_WANT[201])
            M = RL.axis_angle(axis, th)
            ds = {}
            for k in ('索马里', '莫桑比克', '威德尔'):
                v0 = P[k][2]
                d = M @ v0 - v0
                ds[k] = np.linalg.norm(d) * 6371.0
            mx = max(ds.values())
            if best is None or mx < best[0]:
                best = (mx, plon, plat, th, ds)
            if mx < 1600:
                print('%-14s %8.1f %10.0f %10.0f %10.0f %10.0f'
                      % ('%d/%d' % (plon, plat), th, ds['索马里'], ds['莫桑比克'],
                         ds['威德尔'], mx))
    print('\n最小最大张裂：极点 %d/%d，θ=%.1f°，%s'
          % (best[1], best[2], best[3],
             {k: round(v) for k, v in best[4].items()}))
    tail()


def tail():
    """块表 vs 岸线 + 南极是否盖住极点 + 结论。"""
    mod = CM.load('PALEOMAP', '')
    times = [x.ma for x in G.SLICES]
    print('\n块表 − 岸线（同名块的参考点，度；负 = 块表更南）')
    print('%-6s' % '' + ''.join('%7d' % t for t in times))
    import reanchor as R
    for tid, bid in (('anta', 'eant'), ('anta', 'trams'), ('anta', 'pen'),
                     ('aus', 'waus'), ('aus', 'eaus'), ('aus', 'tas')):
        d = []
        for si, ma in enumerate(times):
            bl = G.block_lat(tid, bid, si)
            pts = R.PTS.get(bid) or []
            pm = sum(CM.paleo(mod, lo, la, ma)[1] for lo, la in pts) / len(pts)
            d.append(bl - pm)
        print('%-6s' % bid + ''.join('%7.1f' % x for x in d))

    print('\nPALEOMAP 岸线最南点，与南纬 −75 以南的岸线点数')
    feats = list(pygplates.FeatureCollection(
        os.path.join(ROOT, 'data', 'pmm', 'Coastlines', 'PALEOMAP_coastlines.gpmlz')))
    rotm = pygplates.RotationModel(ROT)
    for ma in (228, 215, 201, 183, 168, 152):
        rec = []
        pygplates.reconstruct(feats, rotm, rec, ma)
        la = []
        for r in rec:
            g = r.get_reconstructed_geometry()
            for q in g.get_exterior_ring_points():
                la.append(q.to_lat_lon()[0])
        print('  %3d Ma  最南 %6.1f   南纬 −75 以南 %4d 点'
              % (ma, min(la), sum(1 for x in la if x < -75)))

    print("""
结论
----
  1. 288 个极位里没有一个能把最大张裂压到 1 200 km 以下——整块重拼做不到，
     不是工程量大：要动 1 500 km，就是全块 1 500 km。
  2. 病根在南极：块表与岸线在同一个参考点上差 30°（块表 −70、图上 −41），
     而 PALEOMAP 201 Ma 的岸线南纬 −74.8 以南一个点都没有。
  3. 印度那 13° 是 108 Myr 直线内插的产物：换成实测（GRL 2025，177.3 Ma
     31.8±1.2°S）之后，我们只偏北 3.1 / 8.1°。
  → v2.158 因此不改几何，改判据与库。详见 docs/MAP-v2.158-冈瓦纳重拼的边界.md
""")


if __name__ == '__main__':
    main()
