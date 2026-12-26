# -*- coding: utf-8 -*-
"""保真度：我们画出来的陆地，和 GPlates 原始海岸线差多少。

做法：两张 0.25° 的陆地掩膜（原始 / 我们的），逐格比。
  · 漏画（原始有我们没有）→ 多半是简化抹掉的小岛、或拼合缝
  · 多画（我们有原始没有）→ 多半是缝隙被描边补上了

这不是「和历史像不像」，是「我们的处理有没有改形状」。
和历史像不像由模型决定（PALEOMAP），不是我们决定的。

用法：python tools/fidelity.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import paleocoast as PC          # noqa: E402

RES = 0.25
MORPH = os.path.join(ROOT, 'data', 'coast_morph_v1.json')


def mask(rings):
    rows = int(180 / RES)
    cols = int(360 / RES)
    grid = bytearray(rows * cols)
    for r in rings:
        n = len(r)
        ys = [p[1] for p in r]
        i0 = max(0, int((min(ys) + 90) / RES) - 1)
        i1 = min(rows - 1, int((max(ys) + 90) / RES) + 1)
        for i in range(i0, i1 + 1):
            lat = -90 + (i + 0.5) * RES
            xs = []
            for k in range(n - 1):
                y1, y2 = r[k][1], r[k + 1][1]
                if (y1 > lat) != (y2 > lat):
                    x1, x2 = r[k][0], r[k + 1][0]
                    xs.append(x1 + (lat - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            base = i * cols
            for k in range(0, len(xs) - 1, 2):
                a, b = xs[k], xs[k + 1]
                if b - a > 300:
                    continue
                j0 = max(0, int((a + 180) / RES))
                j1 = min(cols - 1, int((b + 180) / RES))
                for j in range(j0, j1 + 1):
                    grid[base + j] = 1
    return grid


def area_of(grid):
    rows = int(180 / RES)
    cols = int(360 / RES)
    s = 0.0
    for i in range(rows):
        lat = -90 + (i + 0.5) * RES
        w = math.cos(math.radians(lat))
        n = sum(grid[i * cols:(i + 1) * cols])
        s += w * n
    return s * RES * RES * (math.pi / 180) ** 2 * 6371.0 ** 2 / 1e6


def frame_rings(M, ti, cap):
    out = []
    for r in M['rings']:
        j = ti - r['s']
        if 0 <= j < len(r['p']) and r['p'][j]:
            p = r['p'][j]
            out.append([(p[k] / 10.0, p[k + 1] / 10.0) for k in range(0, len(p), 2)])
    for p in cap:
        out.append([(p[k] / 10.0, p[k + 1] / 10.0) for k in range(0, len(p), 2)])
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    M = json.load(open(MORPH, encoding='utf-8'))
    T = M['times']
    caps = M.get('caps', {})
    print('%-6s %9s %9s %9s %8s %8s' %
          ('时刻', '原始面积', '我们', '对称差', '漏画', '多画'))
    for ma in (228, 198, 168, 138, 118, 88, 66):
        ti = T.index(ma)
        ours = frame_rings(M, ti, caps.get(str(ma), []))
        raw = PC.rings(ma, 'paleomap', tol=0.5, min_area=0.5)
        A = mask([[p for p in r] for r in raw])
        B = mask([r + [r[0]] for r in ours])
        miss = sum(1 for i in range(len(A)) if A[i] and not B[i])
        extra = sum(1 for i in range(len(A)) if B[i] and not A[i])
        both = sum(1 for i in range(len(A)) if A[i] and B[i])
        a = area_of(A)
        print('%-6d %8.1fM %8.1fM %8.1fM %7.2f%% %7.2f%%'
              % (ma, a, area_of(B),
                 (miss + extra) * RES * RES, 100.0 * miss / (both + miss),
                 100.0 * extra / (both + miss)))


if __name__ == '__main__':
    main()
