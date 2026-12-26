# -*- coding: utf-8 -*-
"""补上「PALEOMAP 岸线没画、但 PALEOMAP 高程说是陆地」的那几块。

问题
----
GPlates 的岸线是**按板块**给的：每块板只给属于它的那段海岸线。板与板之间
在极点附近会被经度压缩放大，几度的空档在方位投影里就是一大块空白——
93 Ma 南极西半球整片消失、南极点上出现齿轮状缺口，都是这一个原因。

高程数据是**整张图**给的，没有板缝。两个产品同属 PALEOMAP（DEM 2018、
旋转 2021），边界差 1–2°，所以：

    空格 = (DEM 高程 > 0 的陆地) − (岸线并集)

只保留「贴着已有海岸线」且面积够大的连通块：贴边是防止把模型分歧
（DEM 有陆、岸线没陆）当成缺失而凭空造出一块大陆；面积门槛是滤掉
1–2° 的边界毛刺。

产物：data/land_gap_v1.json
    {times:[...], gaps:{'93': [lon,lat,lon,lat,...]}}   （扁平的，给前端直接用）

用法：python tools/build_land_gap.py [--probe]
"""

import json
import math
import os
import sys

import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import build_seaway as B          # noqa: E402

EA = os.environ.get('PALEO_COAST') or os.path.join(ROOT, 'data', 'coast_ea')
# v2.159：底图换模型，帧文件名后缀跟着换
MODEL = os.environ.get('PALEO_MODEL') or 'paleomap'
RAW = os.path.join(ROOT, 'data', 'coast')
OUT = os.path.join(ROOT, 'data', 'land_gap_v1.json')

MIN_AREA = 60.0        # 平方度；小于这个的当作边界毛刺
TOUCH_DEG = 3.0        # 必须离已有海岸线这么近，才算「漏画」而不是「模型分歧」
POLAR_LAT = 58.0       # 只补极区：板缝在极点附近被经度压缩放大，低纬没有这个问题
NLON, NLAT = 360, 181


def frames():
    return list(range(228, 67, -5)) + [66]


def src(ma):
    p = os.path.join(EA, '%d-%s.json' % (ma, MODEL))
    return p if os.path.exists(p) else os.path.join(RAW, '%d-%s.json' % (ma, MODEL))


def coast_polys(path):
    d = json.load(open(path, encoding='utf-8'))
    polys = []
    for f in d['features']:
        g = f.get('geometry') or {}
        t = g.get('type')
        pp = ([g['coordinates']] if t == 'Polygon'
              else g['coordinates'] if t == 'MultiPolygon' else [])
        for poly in pp:
            if not poly:
                continue
            ext = [(float(x), float(y)) for x, y in poly[0]]
            if len(ext) < 4:
                continue
            p = Polygon(ext)
            if not p.is_valid:
                p = p.buffer(0)
            if not p.is_empty:
                polys.append(p)
    return polys


def dem_land(ma):
    """DEM 陆地 → 多边形。按行合并连续格子，再做一次并集。"""
    g = B.load_frame(int(round(ma / 5.0) * 5))
    if g is None:
        return None
    boxes = []
    for r in range(NLAT):
        row = g[r]
        lat1 = 90 - r
        lat0 = lat1 - 1
        c = 0
        while c < NLON:
            z = row[c]
            if z is None or z <= 0:
                c += 1
                continue
            c2 = c
            while c2 + 1 < NLON:
                z2 = row[c2 + 1]
                if z2 is None or z2 <= 0:
                    break
                c2 += 1
            boxes.append(box(c - 180, lat0, c2 + 1 - 180, lat1))
            c = c2 + 1
    if not boxes:
        return None
    return unary_union(boxes)


def rings_of(geom, min_area=0.0):
    out = []
    geoms = [geom] if geom.geom_type == 'Polygon' else list(geom.geoms)
    for p in geoms:
        if p.area < min_area:
            continue
        q = p.simplify(0.35)
        if q.is_empty or q.geom_type != 'Polygon':
            q = p
        pts = list(q.exterior.coords)
        if len(pts) >= 4:
            out.append([v for x, y in pts for v in (round(x, 1), round(y, 1))])
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    probe = '--probe' in sys.argv
    ms = frames()[:1] if probe else frames()
    gaps, tot = {}, 0
    for ma in ms:
        p = src(ma)
        if not os.path.exists(p):
            continue
        polys = coast_polys(p)
        dem = dem_land(ma)
        if dem is None:
            print('%3d Ma  DEM 缺帧，跳过' % ma)
            continue
        coast = unary_union(polys)
        diff = dem.difference(coast)
        keep, dropped = [], 0
        for g in ([diff] if diff.geom_type == 'Polygon' else list(diff.geoms)):
            if g.area < MIN_AREA:
                dropped += 1
                continue
            b = g.bounds
            polar = (min(abs(b[1]), abs(b[3])) > POLAR_LAT)
            if not polar:
                dropped += 1
                continue
            if not g.buffer(TOUCH_DEG).intersects(coast):
                dropped += 1
                continue
            keep.append(g)
        rs = []
        for g in keep:
            rs.extend(rings_of(g, MIN_AREA * 0.5))
        if rs:
            gaps[str(ma)] = rs
            tot += len(rs)
        print('%3d Ma  岸线面 %4d  缺失块 %2d（丢 %2d）  面积 %s'
              % (ma, len(polys), len(rs), dropped,
                 ['%.0f' % g.area for g in keep]))
    js = json.dumps({'_doc': '岸线覆盖缺口：DEM 说是陆地、岸线并集里没有，'
                             '且贴着实有海岸线的连通块。坐标直接是度。'
                             '由 tools/build_land_gap.py 生成。',
                     'min_area': MIN_AREA, 'touch_deg': TOUCH_DEG,
                     'times': sorted(int(k) for k in gaps), 'gaps': gaps},
                    ensure_ascii=False, separators=(',', ':'))
    open(OUT, 'w', encoding='utf-8').write(js)
    print('\n%d 块缺口 → %s（%.0f KB）'
          % (tot, OUT, os.path.getsize(OUT) / 1024))


if __name__ == '__main__':
    main()
