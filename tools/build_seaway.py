"""从 PALEOMAP PaleoDEM 里切出「陆表海」——0 到 −200 m 的浅海。

为什么必须用高程而不是画走廊：
  1. 陆表海是**连续的一片水**，不是三条线。西西伯利亚海在 150 Ma 从泰米尔
     一直伸到咸海，宽窄每 5 Myr 都变；手画走廊只会画成一根管子。
  2. 它有边界。证据（6 条海相落陆）要求的是「这块当时是海」，不是「有条水道
     从这里过」。
  3. PaleoDEM 是 Scotese 自己的产品，和我们的海岸线同一套旋转，不会打架。
     —— 这一点要验证，见下面 IoU。

栅格已经是古坐标（重建后的经纬度），不需要再转。

产物：data/seaway_v1.json（34 帧 × 360×181 的 3 值位图 + RLE）
"""

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

DEM = os.path.join(ROOT, 'data', 'paleodem',
                   'PaleoDEMS_long_lat_elev_csv_v2.csv')
NLON, NLAT = 360, 181
SHALLOW = -200.0          # 0 到 −200 m 算陆表海


def load_frame(ma):
    """读一帧，返回 360×181 的高程网格（行 0 = 90°N）。"""
    path = os.path.join(DEM, 'Map%02d_%03dMa.csv' % (0, ma))
    cand = [f for f in os.listdir(DEM) if f.endswith('_%03dMa.csv' % ma)]
    if not cand:
        return None
    path = os.path.join(DEM, cand[0])
    g = [[None] * NLON for _ in range(NLAT)]
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            p = line.split(',')
            if len(p) < 3:
                continue
            try:
                lon, lat, z = int(float(p[0])), int(float(p[1])), float(p[2])
            except ValueError:
                continue
            r = 90 - lat
            c = (lon + 180) % 360
            if 0 <= r < NLAT and 0 <= c < NLON:
                g[r][c] = z
    return g


def mask_from_grid(g, lo, hi):
    """高程落在 (lo, hi] 的格子。"""
    out = [[False] * NLON for _ in range(NLAT)]
    for r in range(NLAT):
        row = g[r]
        orow = out[r]
        for c in range(NLON):
            z = row[c]
            if z is not None and lo < z <= hi:
                orow[c] = True
    return out


def mask_from_rings(rs):
    """扫描线：每度纬度求一次交点，成对填充。

    比逐格点测试快两个数量级，而且天然处理「环跨日界线」——
    把每个区间按 0/±360 各填一遍即可。
    """
    m = [[False] * NLON for _ in range(NLAT)]
    for r in range(NLAT):
        lat = 90 - r + 0.5                      # 格心
        xs = []
        for ring in rs:
            n = len(ring)
            for i in range(n):                 # 含闭合边：末点→首点
                j = (i + 1) % n
                y1, y2 = ring[i][1], ring[j][1]
                if (y1 > lat) != (y2 > lat):
                    x1, x2 = ring[i][0], ring[j][0]
                    xs.append(x1 + (lat - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            a, b = xs[k], xs[k + 1]
            if b - a > 360:
                continue
            for d in (0.0, 360.0, -360.0):
                i0 = max(0, int(math.floor(a + d + 180)))
                i1 = min(NLON - 1, int(math.ceil(b + d + 180)))
                row = m[r]
                for j in range(i0, i1 + 1):
                    row[j] = True
    return m


def rings_of(M, t):
    import check_map_vs_evidence as C
    return C.rings_at(M, t)


def inside(rs, lon, lat):
    """环的经度可能被解缠到 200° 这种位置，格点却在 −180..180。

    直接判会大面积误判（实测能把陆地面积算成两倍）。所以三个经度副本各试一次。
    """
    import check_map_vs_evidence as C
    for d in (0.0, 360.0, -360.0):
        if C.inside(rs, lon + d, lat):
            return True
    return False


def compare(M, ma):
    """PaleoDEM 的陆地掩膜 vs 我们海岸线的陆地掩膜。"""
    g = load_frame(ma)
    if g is None:
        return None
    rs = rings_of(M, ma)
    a = b = both = demland = coastland = 0
    for r in range(NLAT):
        lat = 90 - r
        w = math.cos(math.radians(lat))
        for c in range(NLON):
            lon = c - 180
            z = g[r][c]
            if z is None:
                continue
            d = z > 0
            k = inside(rs, lon, lat)
            if d and k:
                both += w
            if d:
                demland += w
            if k:
                coastland += w
    inter = both
    union = demland + coastland - both
    return dict(iou=100.0 * inter / union if union else 0,
                dem=demland, coast=coastland,
                only_dem=demland - both, only_coast=coastland - both)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    M = json.load(open(os.path.join(ROOT, 'data', 'coast_morph_v1.json'),
                       encoding='utf-8'))

    print('先验证 PaleoDEM 与我们的海岸线是否同源（按纬度加权）：')
    print('%-8s %8s %10s %10s %10s' % ('Ma', 'IoU', 'DEM独有', '岸线独有', '共同'))
    for ma in (228, 183, 150, 120, 100, 66):
        c = compare(M, ma)
        if not c:
            print('%-8d 缺帧' % ma)
            continue
        tot = c['dem'] + c['coast'] - 0
        print('%-8d %7.1f%% %9.1f%% %9.1f%% %10.0f'
              % (ma, c['iou'],
                 100.0 * c['only_dem'] / max(1, tot),
                 100.0 * c['only_coast'] / max(1, tot), c['dem'] / 2.0))
    print()

    # 陆表海统计
    print('陆表海（0 ~ −200 m）面积，按纬度加权：')
    print('%-8s %10s %10s %10s' % ('Ma', '格数', '面积 Mkm²', '占陆地'))
    frames = []
    for ma in (228, 213, 198, 183, 168, 153, 138, 120, 100, 85, 66):
        g = load_frame(ma)
        if g is None:
            continue
        sh = mask_from_grid(g, SHALLOW, 0.0)
        land = mask_from_grid(g, 0.0, 1e9)
        n = area = larea = 0.0
        for r in range(NLAT):
            lat = 90 - r
            cell = 111.19 ** 2 * math.cos(math.radians(lat))
            for c in range(NLON):
                if sh[r][c]:
                    n += 1
                    area += cell
                if land[r][c]:
                    larea += cell
        frames.append((ma, int(n), area / 1e6, 100.0 * area / max(1, larea)))
        print('%-8d %10d %10.1f %9.1f%%' % frames[-1])


if __name__ == '__main__':
    main()
