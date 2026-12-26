# -*- coding: utf-8 -*-
"""把 carve 挖出的水按「有没有腹地」分类：贴岸薄条 vs 真陆表海。

## 为什么要分

`carve_epeiric` 的判据是「PaleoDEM 判浅海 ∩ 岸线画成陆」。两套数据在**海岸线**
上必然错位：PALEOMAP 的陆地环按 0 m 岸线画，PaleoDEM 的浅海层含 0 ~ −200 m 的
陆架带，于是沿岸会有一条被削掉的边——宽度取决于两者差多少度，与「当时有没有
陆表海」无关。真正要挖的是**伸进大陆内部、自己有腹地**的水体。

判据用形态学：把每块水按 1.2° 腐蚀一次，
  · 腐蚀后消失  → 薄条（宽度 < 2.4°），贴岸错位，不该挖
  · 腐蚀后还在  → 有腹地，真陆表海
阈值 2.4° 的来由：1° 栅格的开运算已经磨掉约 0.5°，剩下的错位带实测 1–3°。

用法：
    python312 tools/classify_carve.py            # 全部 34 帧
    python312 tools/classify_carve.py 93         # 单帧详表
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.ops import unary_union                        # noqa: E402
from shapely.geometry import Polygon, box                   # noqa: E402

import carve_epeiric as CE                                  # noqa: E402

ERODE = 1.2          # 度


def components(g):
    if g is None or g.is_empty:
        return []
    return [p for p in getattr(g, 'geoms', [g]) if not p.is_empty]


def analyze(f, sw):
    k = min(sw, key=lambda x: abs(x - f['ma']))
    W, H, buf = sw[k]
    wat = CE.water_poly(W, H, buf)
    land = CE.land_geom(f['land'])
    if wat is None or land is None:
        return None
    cut = land.intersection(wat)
    if cut.is_empty:
        return None
    comps = components(cut)
    thin = fat = 0.0
    thin_n = fat_n = 0
    rows = []
    for c in comps:
        if c.area < 0.4:
            continue
        core = c.buffer(-ERODE)
        a = c.area
        if core.is_empty or core.area < 0.02 * a:
            thin += a
            thin_n += 1
            kind = '薄条'
        else:
            fat += a
            fat_n += 1
            kind = '腹地'
        if abs(f['ma'] - 93) < 1e-6 or len(sys.argv) > 1:
            b = c.bounds
            rows.append((kind, a, core.area, b, c.representative_point()))
    return {'thin': thin, 'thin_n': thin_n, 'fat': fat, 'fat_n': fat_n, 'rows': rows}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    one = None
    if len(sys.argv) > 1:
        try:
            one = float(sys.argv[1])
        except ValueError:
            one = None
    rm = json.load(open(CE.RM, encoding='utf-8'))
    sw = CE.load_sw()
    frames = rm['frames']
    if one is not None:
        frames = [min(frames, key=lambda x: abs(x['ma'] - one))]
    print('%5s %9s %9s %6s %6s %8s' % ('Ma', '薄条°²', '腹地°²', '薄条块', '腹地块', '薄条占比'))
    T = [0.0, 0.0, 0, 0]
    for f in frames:
        r = analyze(f, sw)
        if not r:
            print('%5d   —' % f['ma'])
            continue
        tot = r['thin'] + r['fat']
        pct = 100.0 * r['thin'] / tot if tot else 0
        print('%5d %9.1f %9.1f %6d %6d %7.0f%%'
              % (f['ma'], r['thin'], r['fat'], r['thin_n'], r['fat_n'], pct))
        T[0] += r['thin']
        T[1] += r['fat']
        T[2] += r['thin_n']
        T[3] += r['fat_n']
        if one is not None:
            print('\n  逐块（面积 > 0.4 °²）：')
            rr = sorted(r['rows'], key=lambda x: -x[1])
            print('  %-4s %8s %8s  %-34s %s'
                  % ('类', '面积°²', '腐蚀后°²', 'bbox', '代表点'))
            for kind, a, ca, b, pt in rr:
                print('  %-4s %8.2f %8.2f  (%6.1f,%5.1f)-(%6.1f,%5.1f)  (%6.1f,%5.1f)'
                      % (kind, a, ca, b[0], b[1], b[2], b[3], pt.x, pt.y))
    if one is None:
        print('-' * 56)
        print('合计 薄条 %.0f °²（%d 块）| 腹地 %.0f °²（%d 块）| 薄条占 %.0f%%'
              % (T[0], T[2], T[1], T[3], 100.0 * T[0] / max(T[0] + T[1], 1e-9)))


if __name__ == '__main__':
    main()
