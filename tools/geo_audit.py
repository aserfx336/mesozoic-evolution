# -*- coding: utf-8 -*-
"""几何体检：我们的连续序列 vs GPlates 原始海岸线。

三个问题分开量：
  A. 重复：同一帧里两块地重叠多少。并集面积 << 面积和，就是重复。
  B. 撕裂：单个环的经度跨度 > 180°，在等距圆柱类投影里会被拉成横条。
  C. 失真：简化 + 重采样把形状改了多少（面积相对误差、最大偏移）。

用法：python tools/geo_audit.py [--ma 120]
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import paleocoast as PC          # noqa: E402

R = 6371.0
MORPH = os.path.join(ROOT, 'data', 'coast_morph_v1.json')


def ring_area_km2(ring):
    s = 0.0
    for i in range(len(ring) - 1):
        lo1, la1 = math.radians(ring[i][0]), math.radians(ring[i][1])
        lo2, la2 = math.radians(ring[i + 1][0]), math.radians(ring[i + 1][1])
        s += (lo2 - lo1) * (2 + math.sin(la1) + math.sin(la2))
    return abs(s) * R * R / 2


def ring_area_deg(ring):
    s = 0.0
    for i in range(len(ring) - 1):
        s += ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1]
    return abs(s) / 2


def raster_union(rings, res=0.5):
    """按环逐个填充（OR），返回 (并集面积 km², 重叠格数占比)。

    和浏览器的 nonzero 填充一致：每块地先各自成面，再叠在一起。
    """
    rows = int(180 / res)
    cols = int(360 / res)
    grid = [[0] * cols for _ in range(rows)]
    for r in rings:
        n = len(r)
        for i in range(rows):
            lat = -90 + (i + 0.5) * res
            xs = []
            for k in range(n - 1):
                y1, y2 = r[k][1], r[k + 1][1]
                if (y1 > lat) != (y2 > lat):
                    x1, x2 = r[k][0], r[k + 1][0]
                    xs.append(x1 + (lat - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                a, b = xs[k], xs[k + 1]
                if b - a > 360:
                    continue
                j0 = max(0, int((a + 180) / res))
                j1 = min(cols - 1, int((b + 180) / res))
                for j in range(j0, j1 + 1):
                    grid[i][j] += 1
    union = 0.0
    over = 0
    cell = 0
    for i in range(rows):
        lat = -90 + (i + 0.5) * res
        w = math.cos(math.radians(lat))
        for j in range(cols):
            if grid[i][j]:
                union += w * res * res
                cell += 1
                if grid[i][j] > 1:
                    over += 1
    return union * (math.pi / 180) ** 2 * R * R, (over / cell if cell else 0.0)


def frame_rings(M, ti):
    out = []
    for r in M['rings']:
        j = ti - r['s']
        if 0 <= j < len(r['p']) and r['p'][j]:
            p = r['p'][j]
            out.append([(p[k] / 10.0, p[k + 1] / 10.0) for k in range(0, len(p), 2)])
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    M = json.load(open(MORPH, encoding='utf-8'))
    T = M['times']
    mas = [int(sys.argv[sys.argv.index('--ma') + 1])] if '--ma' in sys.argv \
        else [228, 168, 120, 85, 66]

    print('%-8s %6s %10s %10s %8s %8s %8s'
          % ('时刻', '环数', '面积和', '并集', '重叠', '经跨>180', '环总面积'))
    for ma in mas:
        ti = T.index(ma)
        rs = frame_rings(M, ti)
        s = sum(ring_area_km2(r + [r[0]]) for r in rs) / 1e6
        union, over = raster_union([r + [r[0]] for r in rs])
        torn = sum(1 for r in rs if max(p[0] for p in r) - min(p[0] for p in r) > 180)
        # 原始数据同一时刻
        raw = PC.rings(ma, 'paleomap', tol=0.5, min_area=0.5)
        raws = sum(ring_area_km2(r) for r in raw) / 1e6
        print('%-8d %6d %9.1fM %9.1fM %7.1f%% %7d %9.1fM'
              % (ma, len(rs), s, union / 1e6, 100 * over, torn, raws))


if __name__ == '__main__':
    main()
