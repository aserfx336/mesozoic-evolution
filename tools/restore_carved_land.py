# -*- coding: utf-8 -*-
"""把上一轮被 `carve_epeiric` 误挖掉的陆地补回各区环。

## 为什么需要这一步

`carve_epeiric` 对每个区做的是 `rings = rings.difference(cut)`。上一轮的
`cut` 来自一份错位的 DEM（见 `docs/海侵修复-哨兵与坐标系.md`），在北美西部
削掉了一条 3–6° 宽的陆地。修好数据源之后**重跑不会把陆补回来**——减法是
不可逆的，区环已经少了一块。

区环削了，但帧字段 `f['land']`（矢量岸线，`coast_morph_v2`）没削。所以：

   缺失 = land − ⋃(各区环)

这里面既有「被挖掉的陆」，也有本来就属于无区地带的碎块。只补前者：
**只补与上一轮 `f['sea']` 相交的部分**（旧 sea 环就是当时挖的形状）。

补法：每块缺失按「到哪个区的距离最近」归属，union 进那个区。归属规则沿用
`align_regions.py` 的兜底（无归属给最近区），保证不出现无主陆地。

## 用法

    python312 tools/restore_carved_land.py --dry
    python312 tools/restore_carved_land.py --write

只改各区 `rings`，不动区数、区序、`area`、`bio`、`at`。补完必须重跑
`tools/align_regions.py`（边界共用弧）与 `tools/carve_epeiric.py`。
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon                        # noqa: E402
from shapely.ops import unary_union                          # noqa: E402
from shapely.validation import make_valid                     # noqa: E402

import carve_epeiric as CE                                   # noqa: E402

TOL = 0.35          # 判定「这块是挖出来的」用的缓冲（度）


def region_geom(rings):
    """各区环 → 一个（尽量合法的）多边形。

    `align_regions` 平面化后的环里有极近的重复顶点，直接 `Polygon` 会得到
    自交面，`union` 时报 `side location conflict`。所以先 `make_valid`，
    再在 union 失败时退回 `buffer(0)`。
    """
    g = None
    for ring in rings or []:
        pts = [(ring[i], ring[i + 1]) for i in range(0, len(ring) - 1, 2)]
        if len(pts) < 3:
            continue
        try:
            p = Polygon(pts)
            if not p.is_valid:
                p = make_valid(p)
            if p.is_empty:
                continue
            g = p if g is None else unary_union([g, p])
        except Exception:
            p = Polygon(pts).buffer(0)
            if p.is_empty:
                continue
            try:
                g = p if g is None else unary_union([g, p])
            except Exception:
                g = p if g is None else g.union(p.buffer(1e-9))
    return g


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    write = '--write' in sys.argv
    rm = json.load(open(CE.RM, encoding='utf-8'))
    tot = 0.0
    print('%5s %10s %10s %8s %8s' % ('Ma', '缺失°²', '其中该补', '块数', '落区'))
    for f in rm['frames']:
        land = CE.land_geom(f['land'])
        if land is None:
            continue
        geos = [(j, region_geom(r.get('rings'))) for j, r in enumerate(f['regions'])]
        geos = [(j, g) for j, g in geos if g is not None]
        if not geos:
            continue
        U = unary_union([g for _, g in geos])
        miss = land.difference(U)
        if miss.is_empty:
            print('%5d %10.1f %10.1f' % (f['ma'], 0, 0))
            continue
        old = region_geom(f.get('sea')) if f.get('sea') else None
        if old is None or old.is_empty:
            print('%5d %10.1f %10s' % (f['ma'], miss.area, '（无旧 sea）'))
            continue
        cand = miss.intersection(old.buffer(TOL))
        if cand.is_empty:
            print('%5d %10.1f %10.1f' % (f['ma'], miss.area, 0))
            continue
        pieces = [p for p in getattr(cand, 'geoms', [cand])
                  if p.area >= 0.05 and not p.is_empty]
        add = {j: [] for j, _ in geos}
        for p in pieces:
            pt = p.representative_point()
            j = min(geos, key=lambda t: t[1].distance(pt))[0]
            add[j].append(p)
        tot += sum(p.area for p in pieces)
        hit = [j for j, v in add.items() if v]
        print('%5d %10.1f %10.1f %8d %8s'
              % (f['ma'], miss.area, sum(p.area for p in pieces), len(pieces),
                 ','.join(str(f['regions'][j].get('id')) for j in hit[:4])))
        if not write:
            continue
        for j, ps in add.items():
            if not ps:
                continue
            r = f['regions'][j]
            g = region_geom(r.get('rings'))
            for p in ps:
                g = p if g is None else g.union(p)
            r['rings'] = CE.rings_of(g)
        # 旧 sea 已作废：清掉，交给 carve_epeiric 重算
        f['sea'] = []
    print('\n合计补回 %.1f °²' % tot)
    if not write:
        print('（--dry，未写入）')
        return
    json.dump(rm, open(CE.RM, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('已写入。接着跑 align_regions.py → carve_epeiric.py --write。')


if __name__ == '__main__':
    main()
