# -*- coding: utf-8 -*-
"""用 pyGPlates 直接跑 PALEOMAP 旋转模型，逐顶点核对我们的图。

三件事：
  A. 关键帧：我们的几何 vs 模型在同一时刻的输出（差 = 我们的简化/重采样）
  B. 中间帧：我们把两帧线性插出来的形状 vs 模型在那一刻的真值
     —— 这才是「5 Myr 键距够不够」的直接证据
  C. 把键距拉成 10 / 15 Myr，误差怎么涨

模型文件：data/pmm/Rotations/PALEOMAP_PlateModel.rot
         data/pmm/Coastlines/PALEOMAP_coastlines.gpmlz

用法：python tools/pygplates_verify.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import pygplates                                   # noqa: E402

PMM = os.path.join(ROOT, 'data', 'pmm')
ROT = os.path.join(PMM, 'Rotations', 'PALEOMAP_PlateModel.rot')
COAST = os.path.join(PMM, 'Coastlines', 'PALEOMAP_coastlines.gpmlz')
MORPH = os.path.join(ROOT, 'data', 'coast_morph_v1.json')

R = 6371.0


def model_rings(t, rot_model, features):
    """模型在 t 时刻的海岸线环（lon,lat）。"""
    rec = []
    pygplates.reconstruct(features, rot_model, rec, t)
    out = []
    for rf in rec:
        g = rf.get_reconstructed_geometry()
        if g is None:
            continue
        try:
            poly = g if isinstance(g, pygplates.PolygonOnSphere) else None
        except Exception:
            poly = None
        if poly is None:
            continue
        ll = poly.to_lat_lon_point_list()
        pts = [(p.get_longitude(), p.get_latitude()) for p in ll]
        if len(pts) >= 4:
            out.append(pts)
    return out


def ours(t, M):
    """我们的几何在 t 时刻（与页面同一套插值）。"""
    T = M['times']
    if t >= T[0]:
        i0 = i1 = 0
        f = 0.0
    elif t <= T[-1]:
        i0 = i1 = len(T) - 1
        f = 0.0
    else:
        i0 = 0
        while i0 < len(T) - 1 and T[i0 + 1] > t:
            i0 += 1
        i1 = i0 + 1
        f = (T[i0] - t) / (T[i0] - T[i1])
    out = []
    for r in M['rings']:
        a = i0 - r['s']
        b = i1 - r['s']
        pa = r['p'][a] if 0 <= a < len(r['p']) else None
        pb = r['p'][b] if 0 <= b < len(r['p']) else None
        q = pa or pb
        if not q:
            continue
        q2 = pb or pa
        out.append([((q[k] + (q2[k] - q[k]) * f) / 10.0,
                     (q[k + 1] + (q2[k + 1] - q[k + 1]) * f) / 10.0)
                    for k in range(0, len(q), 2)])
    for cp in M.get('caps', {}).get(str(T[i0]), []):
        out.append([(cp[k] / 10.0, cp[k + 1] / 10.0)
                    for k in range(0, len(cp), 2)])
    return out


class Grid(object):
    """顶点网格索引，用来查最近点。"""

    def __init__(self, pts, cell=2.0):
        self.cell = cell
        self.d = {}
        for lon, lat in pts:
            k = (int((lat + 90) // cell), int(((lon + 180) % 360) // cell))
            self.d.setdefault(k, []).append((lon, lat))

    def nearest(self, lon, lat, maxr=6):
        c = self.cell
        best = 1e9
        i0 = int((lat + 90) // c)
        j0 = int(((lon + 180) % 360) // c)
        for di in range(-maxr, maxr + 1):
            for dj in range(-maxr, maxr + 1):
                for x, y in self.d.get((i0 + di, (j0 + dj) % int(360 // c)), []):
                    dx = (x - lon)
                    dx = (dx + 180) % 360 - 180
                    d = (dx * math.cos(math.radians(lat))) ** 2 + (y - lat) ** 2
                    if d < best:
                        best = d
        return None if best > 1e8 else math.sqrt(best) * 111.32


def compare(mine, ref):
    """逐顶点：我们的每个顶点到模型最近顶点的距离（km）。"""
    allp = [p for r in ref for p in r]
    g = Grid(allp)
    ds, miss = [], 0
    for r in mine:
        for lon, lat in r:
            d = g.nearest(lon, lat)
            if d is None:
                miss += 1
            else:
                ds.append(d)
    ds.sort()
    if not ds:
        return None
    n = len(ds)
    return dict(n=n, miss=miss, med=ds[n // 2],
                p95=ds[int(0.95 * (n - 1))], p99=ds[int(0.99 * (n - 1))],
                big=100.0 * sum(1 for d in ds if d > 100) / n)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    rot = pygplates.RotationModel(ROT)
    feats = pygplates.FeatureCollection(COAST)
    M = json.load(open(MORPH, encoding='utf-8'))
    T = M['times']

    print('模型：%s\n环路：%d 个要素\n' % (os.path.basename(ROT), len(feats)))

    print('A. 关键帧（同刻对比：我们的简化几何 vs 模型原始几何）')
    print('%-8s %7s %9s %9s %9s %7s' % ('时刻', '顶点', '中位 km', 'P95 km', 'P99 km', '>100km'))
    for t in (228, 198, 168, 138, 118, 88, 66):
        ref = model_rings(t, rot, feats)
        mine = ours(t, M)
        c = compare(mine, ref)
        if c:
            print('%-8d %7d %9.1f %9.1f %9.1f %6.1f%%'
                  % (t, c['n'], c['med'], c['p95'], c['p99'], c['big']))

    print('\nB. 两帧之间（模型真值 vs 我们的线性插值）')
    print('%-8s %7s %9s %9s %9s %7s' % ('时刻', '顶点', '中位 km', 'P95 km', 'P99 km', '>100km'))
    for t in (225.5, 210.5, 195.5, 175.5, 160.5, 145.5, 125.5, 110.5, 90.5, 71):
        ref = model_rings(t, rot, feats)
        mine = ours(t, M)
        c = compare(mine, ref)
        if c:
            print('%-8d %7d %9.1f %9.1f %9.1f %6.1f%%'
                  % (t, c['n'], c['med'], c['p95'], c['p99'], c['big']))

    print('\nC. 键距对比：同一批中间时刻，用不同键距插值')
    print('%-10s %9s %9s %9s' % ('键距', '中位 km', 'P95 km', 'P99 km'))
    for step in (5, 10, 15):
        keys = [m for i, m in enumerate(T) if i % (step // 5) == 0]
        sub = {'times': keys,
               'rings': [], 'caps': M.get('caps', {})}
        # 重建子集序列
        allmed, allp95, allmx = [], [], []
        for t in (195.5, 160.5, 125.5, 90.5):
            if t >= keys[0] or t <= keys[-1]:
                continue
            i0 = 0
            while i0 < len(keys) - 1 and keys[i0 + 1] > t:
                i0 += 1
            i1 = i0 + 1
            f = (keys[i0] - t) / (keys[i0] - keys[i1])
            mine = []
            for r in M['rings']:
                a = T.index(keys[i0]) - r['s']
                b = T.index(keys[i1]) - r['s']
                pa = r['p'][a] if 0 <= a < len(r['p']) else None
                pb = r['p'][b] if 0 <= b < len(r['p']) else None
                q = pa or pb
                if not q:
                    continue
                q2 = pb or pa
                mine.append([((q[k] + (q2[k] - q[k]) * f) / 10.0,
                              (q[k + 1] + (q2[k + 1] - q[k + 1]) * f) / 10.0)
                             for k in range(0, len(q), 2)])
            ref = model_rings(t, rot, feats)
            c = compare(mine, ref)
            if c:
                allmed.append(c['med'])
                allp95.append(c['p95'])
                allmx.append(c['p99'])
        if allmed:
            print('%-10s %9.1f %9.1f %9.1f'
                  % ('%d Myr' % step, sorted(allmed)[len(allmed) // 2],
                     max(allp95), max(allmx)))


if __name__ == '__main__':
    main()
