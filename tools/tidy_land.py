# -*- coding: utf-8 -*-
"""岸线整形：去针状海湾 + 磨圆 + 压点。

问题
────
`f['land']` 是「今日 0 m 岸线按板块旋转」拼出来的，块与块之间留下大量
**细长针状海湾**（同一条海岸上来回对折的楔形），以及 1 格一个的直角台阶。
`tidy_regions` 把区拉到岸线上之后，这些针状物就变成了「区环边缘的马赛克」——
区环在针两侧各走一遍，看起来是一排尖刺。

做法
────
1. **开运算**（`buffer(-r).buffer(+r)`，r=1°）：窄于 2° 的针状湾/针状半岛闭合。
2. **Chaikin 2 轮 + Douglas–Peucker 0.10°**：把剩下的直角台阶磨成缓折线。
3. 重发环：外环统一负绕向、洞正绕向（与 `land_geom`「最大环定基准」同一约定），
   存成 ×10 整数（原格式）。

**只动 `f['land']`**。区环要由 `tidy_regions` 重新贴岸线才看得到效果：
顺序必须是 `tidy_land` → `tidy_regions` → `pack_map`。

用法：
    python312 tools/tidy_land.py --dry
    python312 tools/tidy_land.py --write
"""

import argparse
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon                          # noqa: E402
from shapely.ops import unary_union                           # noqa: E402

import carve_epeiric as CE                                    # noqa: E402

OPEN_R = 1.00      # 度，开运算半径：窄于 2r 的针状湾闭合
CHAIKIN = 2        # Chaikin 轮数
DP_TOL = 0.10      # 度，压点容差
MIN_ISLAND = 0.25  # °²，整形后仍小于它的独立岛丢掉（约 3 000 km²）


def chaikin(pts, n=2):
    q = pts
    for _ in range(n):
        out = []
        for i in range(len(q)):
            p0, p1 = q[i], q[(i + 1) % len(q)]
            out.append((0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1]))
            out.append((0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1]))
        q = out
    return q


def tidy_geom(g):
    """开运算去针 → 磨圆 → 压点。"""
    a0 = g.area
    core = g.buffer(-OPEN_R, join_style=1)
    if core.is_empty:
        return None, a0
    g2 = core.buffer(OPEN_R, join_style=1)
    outs = []
    for poly in getattr(g2, 'geoms', [g2]):
        if poly.geom_type != 'Polygon' or poly.is_empty or poly.area < MIN_ISLAND:
            continue
        p = Polygon(chaikin(list(poly.exterior.coords)[:-1], CHAIKIN))
        if not p.is_valid:
            p = p.buffer(0)
        for h in poly.interiors:
            hp = Polygon(chaikin(list(h.coords)[:-1], CHAIKIN))
            if not hp.is_valid:
                hp = hp.buffer(0)
            if not hp.is_empty:
                p = p.difference(hp)
        p = p.simplify(DP_TOL, preserve_topology=True)
        if p is not None and not p.is_empty:
            outs.append(p)
    if not outs:
        return None, a0
    return unary_union(outs), a0


def emit(geom, neg_outer):
    rings = []
    for poly in getattr(geom, 'geoms', [geom]):
        if poly.geom_type != 'Polygon' or poly.is_empty:
            continue
        for ring, is_hole in [(poly.exterior, False)] + [(h, True) for h in poly.interiors]:
            pts = [(round(x, 1), round(y, 1)) for x, y in list(ring.coords)[:-1]]
            clean = []
            for p in pts:
                if not clean or p != clean[-1]:
                    clean.append(p)
            if len(clean) > 1 and clean[0] == clean[-1]:
                clean.pop()
            if len(clean) < 3:
                continue
            s = 0.0
            n = len(clean)
            for i in range(n):
                x0, y0 = clean[i]
                x1, y1 = clean[(i + 1) % n]
                s += x0 * y1 - x1 * y0
            if (s < 0) != (neg_outer != is_hole):
                clean = clean[::-1]
            rings.append([int(round(v * 10)) for p in clean for v in p])
    return rings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--frame', type=float)
    a = ap.parse_args()
    if not (a.dry or a.write):
        a.dry = True

    rm = json.load(io.open(CE.RM, encoding='utf-8'))
    A0 = A1 = V0 = V1 = 0
    for f in rm['frames']:
        if a.frame is not None and abs(f['ma'] - a.frame) > 1e-6:
            continue
        g = CE.land_geom(f['land'])
        if g is None:
            continue
        neg = sum(1 for r in f['land'] if len(r) >= 6 and CE.sa(r) < 0) > \
              sum(1 for r in f['land'] if len(r) >= 6 and CE.sa(r) > 0)
        g2, a0 = tidy_geom(g)
        if g2 is None:
            print('  %3d Ma 整形后为空，跳过' % f['ma'])
            continue
        rings = emit(g2, neg)
        v0 = sum(len(r) for r in f['land']) // 2
        v1 = sum(len(r) for r in rings) // 2
        f['land'] = rings
        A0 += a0
        A1 += g2.area
        V0 += v0
        V1 += v1
        print('  %3d Ma 陆地 %.0f → %.0f °²，环 %d，顶点 %d → %d'
              % (f['ma'], a0, g2.area, len(rings), v0, v1), flush=True)

    print('合计 陆地 %.0f → %.0f °²（%+.1f%%）；顶点 %d → %d（%+.0f%%）'
          % (A0, A1, 100 * (A1 - A0) / max(A0, 1e-9), V0, V1,
             100 * (V1 - V0) / max(V0, 1)))
    if not a.write:
        print('（--dry，未写入）')
        return
    json.dump(rm, io.open(CE.RM, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('已写入 region_map_v1；接着必跑 tidy_regions')


if __name__ == '__main__':
    main()
