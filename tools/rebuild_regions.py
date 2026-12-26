# -*- coding: utf-8 -*-
"""把「栅格烘焙的区环」重建成干净的「海岸线 + 区划线」矢量模型。

背景（§3.45/§3.46）：现有区环是 1° 栅格烘焙的独立轮廓，顶点巨多、一半在
海里、和海岸线脱节（端点离海岸线中位数 5°）。重建目标是：
  · 海岸线（简化后）是唯一地理边界；
  · 区划线 = 区与区之间的共享边，端点落在海岸线顶点上（共用端点）；
  · 每个区 = 若干段海岸线 + 若干段区划线围成的一个或多个封闭图形。

算法（每帧，用 scipy.spatial.Voronoi + shapely）：
  1. 简化海岸线（COAST_TOL=1°）；
  2. buffer(0) 修复海岸线自交（原 land 环自交，shapely 判无效）；
  3. 区质心作种子（51/53 落在海岸线内）；
  4. scipy Voronoi 分区（经纬当平面坐标，球面近似）；
  5. 每个 Voronoi cell 用 shapely 裁剪到海岸线内 → 区的封闭图形；
  6. 相邻区共享边天然端点落在海岸线（裁剪产生），区划线 = 共享边。

输出：直接改 region_map_v1.json（backup → region_map_v1.json.bak）。
用法：
  python tools/rebuild_regions.py            # 全部帧
  python tools/rebuild_regions.py --frames 0
  python tools/rebuild_regions.py --list
"""
import argparse
import json
import math
import os
import shutil

import numpy as np
from scipy.spatial import Voronoi
from shapely.geometry import Point, Polygon, MultiPolygon
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'region_map_v1.json')

COAST_TOL = 1.0     # 海岸线简化容差（度）
SIMPLIFY_TOL = 1.0  # 最终环再做一次 DP 简化（去 Voronoi 尖角，度）


def simplify_ring(ring, tol):
    """道格拉斯-普克，ring=[lon0,lat0,...]，返回点列表（不闭合尾点）。"""
    n = len(ring) // 2
    pts = [[ring[2*i], ring[2*i+1]] for i in range(n)]
    if not pts:
        return []
    if pts[0] == pts[-1]:
        pts.pop()
    if len(pts) < 3:
        return pts

    def d2seg(p, a, b):
        abx, aby = b[0]-a[0], b[1]-a[1]
        L2 = abx*abx + aby*aby
        if L2 == 0:
            return math.hypot(p[0]-a[0], p[1]-a[1])
        t = ((p[0]-a[0])*abx + (p[1]-a[1])*aby) / L2
        t = max(0.0, min(1.0, t))
        return math.hypot(p[0]-(a[0]+abx*t), p[1]-(a[1]+aby*t))

    keep = [False]*len(pts)
    keep[0] = keep[-1] = True
    st = [(0, len(pts)-1)]
    while st:
        i, j = st.pop()
        if j <= i+1:
            continue
        md, idx = -1.0, -1
        for k in range(i+1, j):
            d = d2seg(pts[k], pts[i], pts[j])
            if d > md:
                md, idx = d, k
        if md > tol:
            keep[idx] = True
            st.append((i, idx))
            st.append((idx, j))
    return [pts[i] for i in range(len(pts)) if keep[i]]


def centroid(rings):
    x = y = n = 0
    for r in rings:
        for i in range(0, len(r), 2):
            x += r[i]
            y += r[i+1]
            n += 1
    return (x/n, y/n) if n else (0.0, 0.0)


def ring_area_km2(pts):
    """球面面积（Mkm²），pts 为 [[lon,lat],...]。"""
    R = 6371.0
    s = 0.0
    n = len(pts)
    for i in range(n):
        lo1 = math.radians(pts[i][0]); la1 = math.radians(pts[i][1])
        lo2 = math.radians(pts[(i+1) % n][0]); la2 = math.radians(pts[(i+1) % n][1])
        s += (math.sin(la1) + math.sin(la2)) * 0.5 * (lo2 - lo1)
    return abs(s) * R * R / 1e6


def build_land(coast):
    """把简化后的海岸线环合成一个有效 MultiPolygon（修复自交）。"""
    polys = []
    for ring in coast:
        p = Polygon(ring)
        if not p.is_valid:
            p = p.buffer(0)
        if p.is_empty or p.area <= 0:
            continue
        if p.geom_type == 'Polygon':
            polys.append(p)
        elif p.geom_type == 'MultiPolygon':
            polys.extend(list(p.geoms))
    if not polys:
        return None
    return unary_union(polys)


def nearest_point_on_land(pt, land):
    """把落在海岸线外的质心投影到最近陆地点。"""
    p = Point(*pt)
    if land.contains(p) or land.touches(p):
        return pt
    nearest = land.exterior.interpolate(land.exterior.project(p))
    # 取 land 上最近点（用 boundary 采样，简单起见用 representative 的最近 exterior）
    d = land.distance(p)
    # shapely 没有直接的 closest point 到 MultiPolygon 的便捷接口，用 boundary 最近点近似
    from shapely.ops import nearest_points
    a, b = nearest_points(p, land)
    return (b.x, b.y)


def rebuild_frame(f):
    land_deg = [[round(v/10.0, 2) for v in ring] for ring in f.get('land', [])]
    coast = [simplify_ring(r, COAST_TOL) for r in land_deg]
    coast = [r for r in coast if len(r) >= 3]

    regs = f['regions']
    seeds = {r['id']: centroid(r.get('rings', [])) for r in regs}

    if not coast or not seeds:
        return None

    land = build_land(coast)
    if land is None or land.is_empty:
        return None

    # 质心投影到陆地上（处理落在海里的种子）
    from shapely.ops import nearest_points
    seed_pts = {}
    for rid, pt in seeds.items():
        p = Point(*pt)
        if land.contains(p) or land.intersects(p):
            seed_pts[rid] = pt
        else:
            a, b = nearest_points(p, land)
            seed_pts[rid] = (b.x, b.y)

    ids = list(seed_pts.keys())
    arr = np.array([seed_pts[rid] for rid in ids])

    # 加包围盒远点，避免 Voronoi 单元延伸到无穷远（凸包边界上的区会含 -1 顶点）
    xs = arr[:, 0]; ys = arr[:, 1]
    lo0, hi0 = xs.min(), xs.max()
    la0, hi1 = ys.min(), ys.max()
    pad_x = max((hi0 - lo0) * 0.5, 10.0)
    pad_y = max((hi1 - la0) * 0.5, 10.0)
    bbox = [(lo0 - pad_x, la0 - pad_y), (hi0 + pad_x, la0 - pad_y),
            (hi0 + pad_x, hi1 + pad_y), (lo0 - pad_x, hi1 + pad_y)]
    all_pts = np.vstack([arr, np.array(bbox)])
    vor = Voronoi(all_pts)

    results = {}
    for idx, rid in enumerate(ids):
        region_idx = vor.point_region[idx]
        region = vor.regions[region_idx]
        if not region or -1 in region or len(region) < 3:
            continue
        poly = Polygon([vor.vertices[i] for i in region])
        clipped = poly.intersection(land)
        if clipped.is_empty or clipped.area <= 0:
            continue
        results[rid] = clipped

    # 转成环列表（每个区 → [[[lon,lat],...], ...]）
    rings_out = {}
    for rid, geom in results.items():
        polys = []
        if geom.geom_type == 'Polygon':
            polys = [geom]
        elif geom.geom_type == 'MultiPolygon':
            polys = list(geom.geoms)
        elif geom.geom_type == 'GeometryCollection':
            polys = [g for g in geom.geoms if g.geom_type == 'Polygon']
        else:
            continue  # LineString/Point 等退化几何，跳过
        out = []
        for poly in polys:
            ext = list(poly.exterior.coords)
            # 简化 + 去掉闭合尾点
            flat = [v for p in ext for v in p]
            pts = simplify_ring(flat, SIMPLIFY_TOL)
            if len(pts) >= 3:
                out.append(pts)
            # 洞也作为独立环（区内的洞）
            for hole in poly.interiors:
                h = list(hole.coords)
                hflat = [v for p in h for v in p]
                hpts = simplify_ring(hflat, SIMPLIFY_TOL)
                if len(hpts) >= 3:
                    out.append(hpts)
        rings_out[rid] = out

    return rings_out, coast, seed_pts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', type=str, default='')
    ap.add_argument('--list', action='store_true')
    args = ap.parse_args()

    D = json.load(open(SRC, encoding='utf-8'))
    frames = D['frames']

    if args.list:
        for i, f in enumerate(frames):
            print('fi=%2d ma=%6.1f 区=%d land环=%d' % (i, f['ma'], len(f['regions']), len(f.get('land', []))))
        return

    idx = [int(x) for x in args.frames.split(',')] if args.frames else list(range(len(frames)))

    bak = SRC + '.bak'
    if not os.path.exists(bak):
        shutil.copy(SRC, bak)
        print('已备份 → %s' % bak)

    for i in idx:
        f = frames[i]
        res = rebuild_frame(f)
        if res is None:
            print('fi=%d ma=%.0f 跳过（无海岸线或区）' % (i, f['ma']))
            continue
        rings, coast, seeds = res
        new_land = [[round(v*10.0, 1) for p in r for v in p] for r in coast]
        f['land'] = new_land
        for r in f['regions']:
            rl = rings.get(r['id'], [])
            out = []
            for ring in rl:
                flat = [round(v, 2) for p in ring for v in p]
                # 区环需闭合（首尾一致），补上首点
                if len(flat) >= 6 and (flat[0] != flat[-2] or flat[1] != flat[-1]):
                    flat = flat + [flat[0], flat[1]]
                out.append(flat)
            r['rings'] = out
        n_ring = sum(len(v) for v in rings.values())
        n_vert = sum(len(rr) for v in rings.values() for rr in v)
        print('fi=%d ma=%.0f：%d 区 → %d 环 %d 顶点（海岸线 %d 环）'
              % (i, f['ma'], len(rings), n_ring, n_vert, len(coast)))

    json.dump(D, open(SRC, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('已写回 %s' % SRC)


if __name__ == '__main__':
    main()
