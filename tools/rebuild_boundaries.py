# -*- coding: utf-8 -*-
"""从「游戏原始区环」提取区划线，端点吸附到「简化海岸线」，重建区环。

背景：之前 rebuild_regions.py 用 Voronoi 从质心重建了区环，用户不要了。
现在改为：保留游戏**原始区环**（region_map_v1.json.bak，1/6° 栅格、顶点巨多）
作为「区边线」的来源，从其中提取「区划线」，再配合已简化的海岸线重新围出
每个区的封闭图形。

区划线定义（用户口径）：
  · 区划线 = 被 ≥2 个区共享的边（原始区环里，同一条边出现在两个或更多区里）。
  · 它们是「区与区之间的公用线」。
  · 端点起始于海岸线，与海岸线端点共用（投影吸附到最近海岸线顶点）。
  · 每个区 = 若干段海岸线 + 若干段区划线围成的一个或多个封闭图形。

算法（每帧，scipy/shapely 由 Python312 提供）：
  1. 读原始区环（.bak）→ 提取共享边（量化端点匹配，1/6° 栅格本身已对齐）；
  2. 共享边连成区划线：在度数 != 2 的顶点处断开（度数1=海岸线端点、度数3=交汇点），
     每条区划线是一条简单折线；
  3. 区划线 DP 简化（BOUND_TOL=0.3°），去栅格尖角；
  4. 端点投影到简化海岸线（shapely nearest_points 到 land 边界），端点坐标替换为海岸线点；
  5. 用全部区划线切割陆地（unary_union 线 → polygonize）→ 封闭面；
  6. 每个封闭面归属到区：用原始区环做参考（取面质心，找它落在哪个原始区的环内；
     找不到就用最近原始区环）；
  7. 写回 region_map_v1.json：
       · regions[].rings = 该区所有封闭面的环（度）
       · land = 简化海岸线（0.1° 单位，原样保留）
       · 顶层新增 '_boundaries' = 每帧的区划线列表（度，供编辑器独立渲染/编辑）

输出：直接改 region_map_v1.json（backup → region_map_v1.json.bak 已存在则不覆盖）。
用法：
  python tools/rebuild_boundaries.py            # 全部帧
  python tools/rebuild_boundaries.py --frames 0
  python tools/rebuild_boundaries.py --list
"""
import argparse
import json
import math
import os
from collections import Counter, defaultdict

import numpy as np
from shapely.geometry import Point, Polygon, MultiPolygon, LineString, MultiLineString
from shapely.ops import unary_union, nearest_points, polygonize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'region_map_v1.json')          # 当前（海岸线已简化）
BAK = os.path.join(ROOT, 'data', 'region_map_v1.json.bak')      # 游戏原始区环

BOUND_TOL = 0.3      # 区划线 DP 简化容差（度）
EDGE_Q = 0.01        # 共享边端点量化容差（度），1/6° 栅格本身对齐，这里留小余量


def simplify_ring(pts, tol):
    """道格拉斯-普克。pts=[[lon,lat],...]，返回简化后的点列表（不闭合）。"""
    pts = [list(p) for p in pts]
    if len(pts) < 3:
        return pts
    if pts[0] == pts[-1]:
        pts = pts[:-1]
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


def build_land(coast_deg):
    """简化海岸线环 → 有效 MultiPolygon（修复自交）。coast_deg 是 [[lon,lat],...]。"""
    polys = []
    for ring in coast_deg:
        try:
            p = Polygon(ring)
        except Exception:
            continue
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


def extract_shared_lines(regs):
    """从原始区环提取共享边，连成区划线（在度数!=2处断开）。

    返回 (lines, endpoints)：
      lines: list[list[[lon,lat],...]]，每条是一条简单折线（按相邻顺序排好）。
      endpoints: list[(type0, type1)]，标记每条线两端的节点类型：
                 type=1 → 度数1端点（区划线搭在海岸线上，需投影）；
                 type=3 → 度数3交汇点（三区交汇，内陆，不投影）。
    """
    # 1) 收集所有边，量化端点
    edge_owners = defaultdict(set)   # (qa,qb) -> {区id}
    edge_geom = {}                    # (qa,qb) -> [ [lon,lat], [lon,lat] ]（真实坐标）
    for r in regs:
        for ring in r.get('rings', []):
            n = len(ring)//2
            for i in range(n-1):
                a = (ring[2*i], ring[2*i+1])
                b = (ring[2*i+2], ring[2*i+3])
                if a == b:
                    continue
                qa = (round(a[0]/EDGE_Q), round(a[1]/EDGE_Q))
                qb = (round(b[0]/EDGE_Q), round(b[1]/EDGE_Q))
                key = (qa, qb) if qa < qb else (qb, qa)
                edge_owners[key].add(r['id'])
                edge_geom[key] = [a, b]

    shared = [k for k, v in edge_owners.items() if len(v) >= 2]

    # 2) 构建邻接（用真实坐标作为节点键）
    def ptkey(p):
        return (round(p[0], 6), round(p[1], 6))
    adj = defaultdict(set)
    coord = {}
    for k in shared:
        a, b = edge_geom[k]
        ka, kb = ptkey(a), ptkey(b)
        coord[ka], coord[kb] = a, b
        adj[ka].add(kb)
        adj[kb].add(ka)

    deg = {n: len(s) for n, s in adj.items()}

    # 3) 遍历每条链。用「边」去重（无向边，规范化 (min,max)）。
    #    从度数1端点出发 → 走到度数1端点或度数3交汇点；
    #    从度数3交汇点出发 → 沿每条未访问边走链到下一个特殊点；
    #    剩余未访问边 → 闭合环。
    visited_edges = set()
    lines = []
    endpoints = []

    def mark(u, v):
        visited_edges.add((u, v) if u < v else (v, u))

    def seen(u, v):
        return ((u, v) if u < v else (v, u)) in visited_edges

    def walk_chain(start, first):
        """从 start 出发，经 first 邻接点，走到度数!=2 处。返回 (chain, endnode)。"""
        chain = [start, first]
        prev, cur = start, first
        guard = 0
        while deg.get(cur, 0) == 2 and guard < 100000:
            nxts = [x for x in adj[cur] if x != prev]
            if not nxts:
                break
            nxt = nxts[0]
            mark(cur, nxt)
            chain.append(nxt)
            prev, cur = cur, nxt
            guard += 1
        return chain, cur

    # 3a) 度数1端点：必有一条链
    deg1 = [n for n in adj if deg[n] == 1]
    for s in deg1:
        for nbr in list(adj[s]):
            if seen(s, nbr):
                continue
            mark(s, nbr)
            chain, end = walk_chain(s, nbr)
            lines.append([coord[n] for n in chain])
            endpoints.append((1, deg.get(end, 1)))

    # 3b) 度数3交汇点：沿每条未访问边走链
    deg3 = [n for n in adj if deg[n] >= 3]
    for s in deg3:
        for nbr in list(adj[s]):
            if seen(s, nbr):
                continue
            mark(s, nbr)
            chain, end = walk_chain(s, nbr)
            lines.append([coord[n] for n in chain])
            endpoints.append((deg[s], deg.get(end, 3)))

    # 3c) 剩余未访问边 → 闭合环（全部节点度数2）
    for u in list(adj.keys()):
        for v in list(adj[u]):
            if seen(u, v):
                continue
            # 走闭合环
            chain = [u]
            prev = None
            cur = u
            guard = 0
            while guard < 100000:
                nxts = [x for x in adj[cur] if x != prev]
                if not nxts:
                    break
                nxt = nxts[0]
                mark(cur, nxt)
                if nxt == u:
                    break
                chain.append(nxt)
                prev, cur = cur, nxt
                guard += 1
            if len(chain) >= 3:
                lines.append([coord[n] for n in chain])
                endpoints.append((2, 2))

    return lines, endpoints


def project_endpoint_to_coast(pts, coast_verts, types):
    """把折线的「度数1端点」投影到最近海岸线顶点；度数3交汇点保留原位。

    pts: [[lon,lat],...]；types: (type0, type1)，type=1 表示该端需投影。
    coast_verts: set of (lon,lat) 海岸线顶点（度，round 6 位）。
    返回新折线。
    """
    if len(pts) < 2:
        return pts
    res = [list(p) for p in pts]
    for idx, t in zip((0, -1), types):
        if t != 1:
            continue  # 度数3交汇点不投影
        p = res[idx]
        key = (round(p[0], 6), round(p[1], 6))
        if key in coast_verts:
            continue
        best = None
        best_d = 1e18
        for cv in coast_verts:
            d = (p[0]-cv[0])**2 + (p[1]-cv[1])**2
            if d < best_d:
                best_d = d
                best = cv
        if best is not None:
            res[idx] = [best[0], best[1]]
    # 去重相邻点
    cleaned = [res[0]]
    for p in res[1:]:
        if math.hypot(p[0]-cleaned[-1][0], p[1]-cleaned[-1][1]) > 1e-6:
            cleaned.append(p)
    if len(cleaned) < 2:
        return res
    return cleaned


def assign_faces_to_regions(faces, regs, land):
    """把每个封闭面归属到区。用「面与原始区环的最大面积交叠」判断（稳健）。"""
    # 构建原始区环的多边形集合（每个区 → shapely 多边形并集）
    reg_polys = {}
    for r in regs:
        polys = []
        for ring in r.get('rings', []):
            pts = [(ring[2*i], ring[2*i+1]) for i in range(len(ring)//2)]
            if len(pts) < 3:
                continue
            try:
                p = Polygon(pts)
                if not p.is_valid:
                    p = p.buffer(0)
                if p.is_empty:
                    continue
                if p.geom_type == 'Polygon':
                    polys.append(p)
                elif p.geom_type == 'MultiPolygon':
                    polys.extend(list(p.geoms))
            except Exception:
                continue
        if polys:
            reg_polys[r['id']] = unary_union(polys)

    assignment = {}
    for fi, face in enumerate(faces):
        best_rid = None
        best_area = -1.0
        # 用最大交叠面积归属（比质心点判定稳健，能容忍区划线投影的微小错位）
        for rid, upoly in reg_polys.items():
            inter = face.intersection(upoly)
            if not inter.is_empty and inter.area > best_area:
                best_area = inter.area
                best_rid = rid
        assignment[fi] = best_rid
    return assignment


def rebuild_frame(raw_frame, land_deg, coast_rings):
    """重建一帧。raw_frame=原始帧(.bak)，land_deg=简化海岸线(度)，coast_rings=海岸线环列表(度)。

    核心思路（区别于之前的 Voronoi / polygonize 方案）：
      每个区的封闭图形 = 原始区环 ∩ 简化陆地（shapely intersection）。
      —— 区环保真（保留原始位置/形状），只把「在简化海岸线外」的部分裁掉；
      —— 相邻区的裁剪结果共享边，就是区划线，端点天然落在海岸线。
    这样不会丢区、不会碎片化。
    """
    regs = raw_frame['regions']

    # 1) 构建陆地（简化海岸线）
    land = build_land(coast_rings)
    if land is None or land.is_empty:
        return None

    # 2) 每个区：原始区环 → shapely 多边形 → intersection(land) → 封闭图形
    clipped_by_region = {}
    for r in regs:
        polys = []
        for ring in r.get('rings', []):
            pts = [(ring[2*i], ring[2*i+1]) for i in range(len(ring)//2)]
            if len(pts) < 3:
                continue
            try:
                p = Polygon(pts)
                if not p.is_valid:
                    p = p.buffer(0)
                if p.is_empty:
                    continue
                if p.geom_type == 'Polygon':
                    polys.append(p)
                elif p.geom_type == 'MultiPolygon':
                    polys.extend(list(p.geoms))
            except Exception:
                continue
        if not polys:
            continue
        upoly = unary_union(polys)
        inter = upoly.intersection(land)
        if inter.is_empty:
            continue
        # 过滤退化几何（Point/LineString 裁剪后可能退化）
        if inter.geom_type == 'Polygon':
            clipped_by_region[r['id']] = inter
        elif inter.geom_type == 'MultiPolygon':
            clipped_by_region[r['id']] = inter
        elif inter.geom_type == 'GeometryCollection':
            polys_ok = [g for g in inter.geoms if g.geom_type == 'Polygon']
            if polys_ok:
                clipped_by_region[r['id']] = unary_union(polys_ok)
        # Point/LineString 跳过（面积 0，无封闭图形）

    if not clipped_by_region:
        return None

    # 3) 简化每个区的封闭图形环，转成扁平 [lon,lat,...] 列表
    rings_by_region = {}
    for rid, geom in clipped_by_region.items():
        polys = [geom] if geom.geom_type == 'Polygon' else list(geom.geoms)
        out = []
        for poly in polys:
            if poly.geom_type != 'Polygon':
                continue
            ext = list(poly.exterior.coords)
            pts = simplify_ring(ext, BOUND_TOL)
            if len(pts) >= 3:
                f2 = [round(v, 2) for p in pts for v in p]
                # 闭合
                if f2[0] != f2[-2] or f2[1] != f2[-1]:
                    f2 = f2 + [f2[0], f2[1]]
                out.append(f2)
            for hole in poly.interiors:
                h = list(hole.coords)
                hpts = simplify_ring(h, BOUND_TOL)
                if len(hpts) >= 3:
                    h2 = [round(v, 2) for p in hpts for v in p]
                    if h2[0] != h2[-2] or h2[1] != h2[-1]:
                        h2 = h2 + [h2[0], h2[1]]
                    out.append(h2)
        if out:
            rings_by_region[rid] = out

    # 4) 从裁剪结果中提取区划线 = 被 ≥2 区共享的边
    #    （用原始区环提取共享边作为区划线来源，端点已因裁剪落在海岸线上）
    boundaries_out = extract_boundaries_from_clipped(clipped_by_region)

    return rings_by_region, boundaries_out


def extract_boundaries_from_clipped(clipped_by_region):
    """从各区的裁剪结果中提取区划线（被≥2区共享的边，端点已落海岸线）。

    返回 list[flat [lon,lat,...]]，每条区划线一条折线（简化后）。
    """
    # 收集所有区的边（量化端点）
    edge_owners = defaultdict(set)
    edge_geom = {}
    for rid, geom in clipped_by_region.items():
        polys = [geom] if geom.geom_type == 'Polygon' else list(geom.geoms)
        for poly in polys:
            ext = list(poly.exterior.coords)
            n = len(ext)
            for i in range(n-1):
                a = ext[i]
                b = ext[i+1]
                if a == b:
                    continue
                qa = (round(a[0]/EDGE_Q), round(a[1]/EDGE_Q))
                qb = (round(b[0]/EDGE_Q), round(b[1]/EDGE_Q))
                key = (qa, qb) if qa < qb else (qb, qa)
                edge_owners[key].add(rid)
                edge_geom[key] = [list(a), list(b)]

    # 共享边（≥2区）
    shared = [k for k, v in edge_owners.items() if len(v) >= 2]

    # 连成折线（在度数!=2 处断开）
    def ptkey(p):
        return (round(p[0], 6), round(p[1], 6))
    adj = defaultdict(set)
    coord = {}
    for k in shared:
        a, b = edge_geom[k]
        ka, kb = ptkey(a), ptkey(b)
        coord[ka], coord[kb] = a, b
        adj[ka].add(kb)
        adj[kb].add(ka)
    deg = {n: len(s) for n, s in adj.items()}

    visited_edges = set()
    def mark(u, v):
        visited_edges.add((u, v) if u < v else (v, u))
    def seen(u, v):
        return ((u, v) if u < v else (v, u)) in visited_edges

    lines = []
    deg1 = [n for n in adj if deg[n] == 1]
    for s in deg1:
        for nbr in list(adj[s]):
            if seen(s, nbr):
                continue
            mark(s, nbr)
            chain = [s, nbr]
            prev, cur = s, nbr
            guard = 0
            while deg.get(cur, 0) == 2 and guard < 100000:
                nxts = [x for x in adj[cur] if x != prev]
                if not nxts:
                    break
                nxt = nxts[0]
                mark(cur, nxt)
                chain.append(nxt)
                prev, cur = cur, nxt
                guard += 1
            lines.append([coord[n] for n in chain])
    deg3 = [n for n in adj if deg[n] >= 3]
    for s in deg3:
        for nbr in list(adj[s]):
            if seen(s, nbr):
                continue
            mark(s, nbr)
            chain, prev, cur = [s, nbr], s, nbr
            guard = 0
            while deg.get(cur, 0) == 2 and guard < 100000:
                nxts = [x for x in adj[cur] if x != prev]
                if not nxts:
                    break
                nxt = nxts[0]
                mark(cur, nxt)
                chain.append(nxt)
                prev, cur = cur, nxt
                guard += 1
            lines.append([coord[n] for n in chain])
    # 闭合环
    for u in list(adj.keys()):
        for v in list(adj[u]):
            if seen(u, v):
                continue
            chain = [u]
            prev = None
            cur = u
            guard = 0
            while guard < 100000:
                nxts = [x for x in adj[cur] if x != prev]
                if not nxts:
                    break
                nxt = nxts[0]
                mark(cur, nxt)
                if nxt == u:
                    break
                chain.append(nxt)
                prev, cur = cur, nxt
                guard += 1
            if len(chain) >= 3:
                lines.append([coord[n] for n in chain])

    # 简化 + 扁平输出
    out = []
    for ln in lines:
        pts = simplify_ring(ln, BOUND_TOL)
        if len(pts) >= 2:
            flat = [round(v, 2) for p in pts for v in p]
            out.append(flat)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', type=str, default='')
    ap.add_argument('--list', action='store_true')
    args = ap.parse_args()

    raw = json.load(open(BAK, encoding='utf-8'))
    cur = json.load(open(SRC, encoding='utf-8'))
    raw_frames = raw['frames']
    cur_frames = cur['frames']

    if args.list:
        for i, f in enumerate(raw_frames):
            print('fi=%2d ma=%6.1f 区=%d land环=%d' % (i, f['ma'], len(f['regions']), len(f.get('land', []))))
        return

    idx = [int(x) for x in args.frames.split(',')] if args.frames else list(range(len(raw_frames)))

    # 备份当前（含 .bak 时说明已备份过原始，这里只备份「当前」到单独文件避免覆盖原始）
    cur_bak = SRC + '.preboundary'
    if not os.path.exists(cur_bak):
        import shutil
        shutil.copy(SRC, cur_bak)
        print('已备份当前 → %s' % cur_bak)

    boundaries_all = {}
    for i in idx:
        rf = raw_frames[i]
        cf = cur_frames[i]
        # 当前简化海岸线（0.1° → 度）
        land_deg = [[round(v/10.0, 2) for v in ring] for ring in cf.get('land', [])]
        coast_rings = [[p for p in ring] for ring in land_deg]  # 已经是 [[lon,lat],...]? 需转换
        # land_deg 目前是扁平 [lon,lat,lon,lat,...]，转成点列表
        coast_pts = []
        for ring in land_deg:
            pts = [[ring[2*k], ring[2*k+1]] for k in range(len(ring)//2)]
            if len(pts) >= 3:
                coast_pts.append(pts)

        res = rebuild_frame(rf, land_deg, coast_pts)
        if res is None:
            print('fi=%d ma=%.0f 跳过（无区划线或海岸线）' % (i, rf['ma']))
            continue
        rings_by_region, boundaries = res

        # 写回区环（度，扁平，闭合）
        for r in cf['regions']:
            rl = rings_by_region.get(r['id'], [])
            out = []
            for ring in rl:
                if len(ring) >= 6 and (ring[0] != ring[-2] or ring[1] != ring[-1]):
                    ring = ring + [ring[0], ring[1]]
                out.append(ring)
            r['rings'] = out

        boundaries_all[str(i)] = boundaries

        n_ring = sum(len(v) for v in rings_by_region.values())
        n_vert = sum(len(rr) for v in rings_by_region.values() for rr in v)
        print('fi=%d ma=%.0f：%d 区 → %d 环 %d 顶点，区划线 %d 条'
              % (i, rf['ma'], len(rings_by_region), n_ring, n_vert, len(boundaries)))

    # 顶层新增 _boundaries（供编辑器独立渲染区划线）
    cur['_boundaries'] = boundaries_all

    json.dump(cur, open(SRC, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('已写回 %s（区环 + land + _boundaries）' % SRC)


if __name__ == '__main__':
    main()
