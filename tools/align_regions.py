# -*- coding: utf-8 -*-
"""把区多边形修成**严格划分**：相邻区共用同一条边，没有双涂、没有缝。

问题
────
`make_region_map.rings_of()` 在 1/6° 标签栅格上逐像素边描环，两侧本该走
同一批边。但有三处工程折中会把这条保证破掉：小环被 `MINRING` 丢掉、
极区陆带走 `_band_rings` 的另一条路径、少数环 emit 时面积退化被丢。
实测每帧仍有 **0.2% 面积双涂**（相邻两区叠成平均 0.05° 宽的透镜）、
**0.7% 面积是缝**（两区之间的洞）。前端按区填色时，双涂处颜色被压深、
缝里露出陆地底色——看起来就是"交界线不统一"。

做法：平面化重建（planarize & assign）
──────────────────────────────────────
这是矢量地图处理"边界不重合"的标准手段之一（GRASS v.clean、QGIS 拓扑检查、
mapshaper 的 `-snap` 都是这一类）：

1. 把当帧全部区的外环、内环当成一组线，`unary_union` **打节点**
   —— 所有相交处被切开，共用的边被并成唯一一条弧；
2. `polygonize` 把这些弧围成**面**。面一定互不重叠、也不留缝，
   因为它们是从同一套弧切出来的；
3. 每个面判给**唯一**一个区：
   · 只落在一个区里 → 就给它；
   · 落在两个以上区里（嵌套，如「子区整块套在母区里」）→ 给**面积最小**的
     那个（更具体的赢，符合"子区是从母区里切出来的"）；
   · 一个区都不落（缝）→ 给最近的区；
4. 每个区 = 自己那些面的并集，重发环。

这样得到的划分是**构造性严格**的：相邻两区共享的那条边来自同一条弧，
坐标逐位相同。之后 `pack_map.sync_drop` 再做一次同步去共线（几何不变），
导出到 `f??.bin` 也保持一致。

连带修掉：自交环（34 帧共 41 个）经 unary_union 自然分解；嵌套（10 处，
如 108 Ma 的 R04-e 整块在 R04 里）按"最小的赢"归属后，R04 变成带洞的多边形，
洞的绕向反向，前端 `fill('nonzero')` 会正确挖空。

**只换环、不动面积**：`area` 是「格面积之和」（`build_regions` 给的），不是
环围出来的面积——环是 1/6° 像素轮廓，比格小一圈。拿环面积回写会把一批
0.02–0.03 Mkm² 的小区压到 0，而 `guild` 只收 area > 0.02 的区 → 区序与
`f??.bin` 下标错开。这是本工程最硬的一条不变量，宁可让「卡片面积」与
「图上大小」继续差那一圈海岸线。

用法：python312 tools/align_regions.py --dry
      python312 tools/align_regions.py --write
（要 shapely；主构建链的 3.13 没装，所以单独用 py312 跑）
"""

import argparse
import io
import json
import math
import os

from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RM = os.path.join(ROOT, 'data', 'region_map_v1.json')
RV = os.path.join(ROOT, 'data', 'regions_v1.json')

MINFACE = 1e-9       # °²，比这小的面当退化
MINRING = 4e-4       # °²，重发时丢掉比这更小的碎环（约 5 km²）


def shoelace(q):
    s = 0.0
    n = len(q) // 2
    for i in range(n):
        j = (i + 1) % n
        s += q[2 * i] * q[2 * j + 1] - q[2 * j] * q[2 * i + 1]
    return 0.5 * s


def mkpoly(q):
    p = Polygon([(q[i], q[i + 1]) for i in range(0, len(q) - 1, 2)])
    return p if p.is_valid else p.buffer(0)


def assemble(rec):
    """按 nonzero 语义拼几何：与最大环同向＝外环，反向＝洞。"""
    rs = [(q, shoelace(q)) for q in rec['rings']]
    if not rs:
        return None
    sgn = 1 if max(rs, key=lambda t: abs(t[1]))[1] > 0 else -1
    outers = [mkpoly(q) for q, s in rs if s * sgn > 0]
    holes = [mkpoly(q) for q, s in rs if s * sgn < 0]
    outers = [p for p in outers if not p.is_empty]
    if not outers:
        return None
    U = unary_union(outers)
    holes = [p for p in holes if not p.is_empty]
    if holes:
        U = U.difference(unary_union(holes))
    return None if (U.is_empty or not U.is_valid) else U


def sphere_area(pts):
    R = 6371.0
    s = 0.0
    n = len(pts)
    for i in range(n):
        lon0, lat0 = pts[i]
        lon1, lat1 = pts[(i + 1) % n]
        dl = math.radians(lon1 - lon0)
        if dl > math.pi:
            dl -= 2 * math.pi
        elif dl < -math.pi:
            dl += 2 * math.pi
        s += dl * (math.sin(math.radians(lat0)) + math.sin(math.radians(lat1)))
    return abs(s) * R * R / 2.0


def flat(coords, negative):
    """坐标序列 → 扁平环（2 位小数），按 negative 定绕向；退化返回 None。"""
    pts = [(round(x, 2), round(y, 2)) for x, y in coords]
    clean = []
    for p in pts:
        if not clean or p != clean[-1]:
            clean.append(p)
    if len(clean) > 1 and clean[0] == clean[-1]:
        clean.pop()
    if len(clean) < 3:
        return None
    q = [v for p in clean for v in p]
    s = shoelace(q)
    if abs(s) < MINRING:
        return None
    if (s < 0) != negative:
        q = [v for i in range(len(clean) - 1, -1, -1) for v in clean[i]]
    return q


def emit(geom):
    """shapely → (环列表, 球面积 km²)。外环正、洞反。"""
    rings, area = [], 0.0
    for g in getattr(geom, 'geoms', [geom]):
        if g.geom_type != 'Polygon' or g.is_empty:
            continue
        ext = flat(list(g.exterior.coords), False)
        if ext is None:
            continue
        rings.append(ext)
        area += sphere_area(list(g.exterior.coords))
        for r in g.interiors:
            h = flat(list(r.coords), True)
            if h is not None:
                rings.append(h)
                area -= sphere_area(list(r.coords))
    return rings, area


def planarize(P):
    """{区: 几何} → {区: 几何}，严格划分（共用弧、无重叠、无缝隙）。"""
    segs = []
    for g in P.values():
        for poly in getattr(g, 'geoms', [g]):
            if poly.geom_type != 'Polygon' or poly.is_empty:
                continue
            segs.append(LineString(poly.exterior.coords))
            for r in poly.interiors:
                segs.append(LineString(r.coords))
    if not segs:
        return {}
    U = unary_union(segs)
    faces = [p for p in polygonize(U) if p.area > MINFACE]
    owner, amb = {}, []
    for k, fce in enumerate(faces):
        rp = fce.representative_point()
        cands = [rid for rid, g in P.items() if g.contains(rp)]
        if len(cands) == 1:
            owner[k] = cands[0]
        elif len(cands) > 1:
            amb.append((k, cands))
        else:
            owner[k] = min(P, key=lambda rid: P[rid].distance(rp))
    for k, cands in amb:
        owner[k] = min(cands, key=lambda rid: P[rid].area)
    own = {}
    for k, fce in enumerate(faces):
        own.setdefault(owner[k], []).append(fce)
    return {rid: unary_union(fs) for rid, fs in own.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    if not (a.dry or a.write):
        a.dry = True

    rm = json.load(io.open(RM, encoding='utf-8'))

    st = dict(face=0, lost=0, changed=0, v0=0, v1=0)
    for f in rm['frames']:
        regions = f['regions']
        P = {}
        for r in regions:
            g = assemble(r)
            if g is not None:
                P[r['id']] = g
                st['v0'] += sum(len(q) for q in r['rings']) // 2
        if not P:
            continue
        new = planarize(P)
        st['face'] += len(new)
        lost = [rid for rid in P if rid not in new]
        if lost:
            st['lost'] += len(lost)
            for rid in lost:
                new[rid] = P[rid]

        # **只换环，不动 area / frac**。理由：`area` 是「格面积之和」，不是
        # 环围出来的面积——环是 1/6° 像素轮廓，比格小一圈（海岸线抹掉的那部分）。
        # 拿环面积去改 area 会把一批本来 0.02–0.03 Mkm² 的小区压到 0，
        # 而 `guild.assemble_frame` 只收 area > 0.02 的区 → 区序与
        # `f??.bin` 的下标直接错开（这是本工程最硬的一条不变量）。
        rings = {}
        for rid, geo in new.items():
            rr, _ar = emit(geo)
            if rr:
                rings[rid] = rr
        for r in regions:
            if r['id'] not in rings:
                continue
            r['rings'] = rings[r['id']]
            st['v1'] += sum(len(q) for q in rings[r['id']]) // 2
            st['changed'] += 1

    print('平面化：%d 个区、%d 个面；顶点 %d → %d（%+.0f%%）；没分到面的区 %d'
          % (st['changed'], st['face'], st['v0'], st['v1'],
             100.0 * (st['v1'] - st['v0']) / max(1, st['v0']), st['lost']))
    if not a.write:
        print('（--dry，未写入）')
        return
    json.dump(rm, io.open(RM, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('已写入 region_map_v1（面积未动）；接着必删 data/corridor_v1.json')


if __name__ == '__main__':
    main()
