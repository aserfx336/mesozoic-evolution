# -*- coding: utf-8 -*-
"""诊断 carve 的每一块水：厚度（腐蚀后是否存活）＋ 边界上贴深海的比例。

两个指标合起来才分得清：
  · **贴岸薄条**：薄（腐蚀后消失）且边界大部分贴着 DEM 深海 → 那是陆架带与
    岸线的错位，不是陆表海。
  · **真陆表海**：有腹地，或边界主要贴着陆地（只经窄口连大洋）。

深海 = PaleoDEM 的 v==0；浅海 = v∈{1,3}；陆地 = v==2。

用法：
    python312 tools/probe_carve_blobs.py 93
    python312 tools/probe_carve_blobs.py 93 --min 1.0
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.ops import unary_union                        # noqa: E402
from shapely.geometry import box                            # noqa: E402

import carve_epeiric as CE                                  # noqa: E402

ERODE = 1.2


def dem_poly(W, H, buf, vals):
    rects = []
    for r in range(H):
        base = r * W
        c = 0
        while c < W:
            if buf[base + c] not in vals:
                c += 1
                continue
            v = buf[base + c]
            c0 = c
            while c < W and buf[base + c] == v:
                c += 1
            rects.append(box(c0 - 180, 90 - (r + 1), c - 180, 90 - r))
    return unary_union(rects) if rects else None


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ma = float(sys.argv[1]) if len(sys.argv) > 1 else 93.0
    mi = 1.0
    if '--min' in sys.argv:
        mi = float(sys.argv[sys.argv.index('--min') + 1])
    rm = json.load(open(CE.RM, encoding='utf-8'))
    f = min(rm['frames'], key=lambda x: abs(x['ma'] - ma))
    sw = CE.load_sw()
    k = min(sw, key=lambda x: abs(x - f['ma']))
    W, H, buf = sw[k]
    wat = CE.water_poly(W, H, buf)
    land = CE.land_geom(f['land'])
    cut = land.intersection(wat)
    deep = dem_poly(W, H, buf, {0})
    print('%g Ma：carve %.0f °²' % (f['ma'], cut.area))
    rows = []
    for c in getattr(cut, 'geoms', [cut]):
        if c.area < mi:
            continue
        core = c.buffer(-ERODE)
        per = c.boundary.length
        dfrac = 0.0
        if deep is not None and per > 0:
            d = c.boundary.intersection(deep.buffer(0.03))
            dfrac = d.length / per
        rows.append((c.area, core.area / max(c.area, 1e-9), dfrac, c))
    rows.sort(key=lambda r: -r[0])
    print('  %8s %7s %8s  %-32s %s'
          % ('面积°²', '核心比', '贴深海', 'bbox', '代表点'))
    for a, cr, dfrac, c in rows[:30]:
        b = c.bounds
        p = c.representative_point()
        tag = ''
        if cr < .02 and dfrac > .35:
            tag = '  ← 陆架薄条'
        elif cr >= .02:
            tag = '  ← 有腹地'
        print('  %8.2f %6.2f %7.2f  (%6.1f,%5.1f)-(%6.1f,%5.1f)  (%6.1f,%5.1f)%s'
              % (a, cr, dfrac, b[0], b[1], b[2], b[3], p.x, p.y, tag))


if __name__ == '__main__':
    main()
