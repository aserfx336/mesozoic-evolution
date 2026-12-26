# -*- coding: utf-8 -*-
"""修两件事：① 无主陆地并入最近的区（优先 R10 系）；② 把 1° 格子拼成整块，消掉马赛克。

为什么要单独写一个后处理：
  · `rings_extra` 是 2026-11-18 手工补的「格陵兰并入 R10 系」补丁，但当时是按**猜测**的
    格点逐格加的——实测 128 Ma 那批 125 个格子里只有 59.6 个落在真陆地上，其余 65 个浮在海里，
    于是地图上出现「一格一格的方块」（马赛克），而无主陆地仍有 574 度²、125 个碎块没解决。
  · `sea`（陆表海）也是按 1° 格下发的，前端对每个环单独描边 → 一片细网格。

做法（逐帧）：
  1. 陆地掩膜 = `land` 环（源里是 0.1° 单位，除以 10）；
  2. 无主 = 陆地 − 所有区（rings + rings_extra）；
  3. 每个面积 ≥ MIN_AREA 的碎块，挂给**几何最近**的区；若最近的 R10 系区距离不超过
     全局最近距离的 ×R10_PREF 倍，则优先挂 R10 系（用户明确要求这一片归 R10 或其衍生）；
  4. 每区的 rings_extra = 归属给它的碎块并集 → 取外环，simplify 后写回（整块，不再逐格）；
  5. `sea` 同样并集 → 外环 + 内洞，写回。

用法：
    python312 tools/fix_unowned_regions.py            # 预演，只打印
    python312 tools/fix_unowned_regions.py --write    # 写入 region_map
写回后必须重建：pack_map → build_play → build_standalone。
"""
import io
import json
import os
import sys

from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RM = os.path.join(ROOT, 'data', 'region_map_v1.json')

MIN_AREA = 0.05      # 小于 0.05 度² 的碎片是岸线细条，忽略（岛要收进来）
R10_PREF = 1.6       # R10 系区的距离容忍倍数
WRITE = '--write' in sys.argv


def poly(q, sc=1.0):
    if len(q) < 6:
        return None
    try:
        p = Polygon([(q[i] / sc, q[i + 1] / sc) for i in range(0, len(q) - 1, 2)])
    except Exception:
        return None
    if p.is_empty:
        return None
    if not p.is_valid:
        p = p.buffer(0)
    return p if p.area > 1e-9 else None


def outer_coords(g, tol):
    """几何 → 外环坐标（1 位小数），带 simplify。"""
    g = g.simplify(tol, preserve_topology=True)
    if g.is_empty:
        return []
    rings = []
    for p in (getattr(g, 'geoms', [g])):
        if p.geom_type != 'Polygon':
            continue
        c = list(p.exterior.coords)
        if len(c) < 4:
            continue
        rings.append([round(v, 1) for pt in c[:-1] for v in pt])
    return rings


def main():
    rm = json.load(io.open(RM, encoding='utf-8'))
    tot_frag = tot_area = 0
    for f in rm['frames']:
        ma = f['ma']
        regions = f['regions']
        land = unary_union([p for q in (f.get('land') or []) for p in [poly(q, 10.0)] if p])
        if land.is_empty:
            continue
        # 只用 rings 求「无主」——rings_extra 是本脚本的产出，把它算进覆盖集会让
        # 二次运行找不到任何碎块，然后把上一轮的补丁全删掉（不幂等）。
        own = {}
        for k, r in enumerate(regions):
            own[k] = unary_union([p for q in (r.get('rings') or []) for p in [poly(q)] if p])
        cover = unary_union([g for g in own.values() if not g.is_empty])
        un = land.difference(cover)
        frags = [g for g in getattr(un, 'geoms', [un]) if g.area >= MIN_AREA]
        assign = {k: [] for k in range(len(regions))}
        for g in frags:
            best, bd = None, 1e18
            best10, bd10 = None, 1e18
            for k, rg in own.items():
                if rg.is_empty:
                    continue
                d = g.distance(rg)
                if d < bd:
                    bd, best = d, k
                if regions[k]['id'].startswith('R10') and d < bd10:
                    bd10, best10 = d, k
            tgt = best10 if (best10 is not None and bd10 <= bd * R10_PREF) else best
            if tgt is None:
                continue
            assign[tgt].append(g)
        changed = 0
        for k, lst in assign.items():
            if not lst:
                continue
            r = regions[k]
            # 碎块先外扩 0.06° 再写回。原因：`outer_coords` 会把坐标四舍五入到 0.1°，
            # 贴着海岸的细条一舍入就缩回陆地里面，下一帧渲染时那条缝又露出来
            # （实测每帧仍剩 ~14 度² 无主，主要就是这种"舍入把补丁缩没了"）。
            # 补丁只填不描边，外扩 0.06° 看不出来，但保证盖住。
            add = unary_union([g.buffer(0.06) for g in lst])
            # 已有的 rings_extra 丢弃重算——旧的逐格补丁正是马赛克来源
            r['rings_extra'] = outer_coords(add, 0.0)
            changed += 1
            tot_frag += len(lst)
            tot_area += add.area
        # 其余区清掉旧补丁
        for k, r in enumerate(regions):
            if k not in assign or not assign[k]:
                if r.pop('rings_extra', None):
                    changed += 1
        # 陆表海：并成整块，消掉逐格描边
        n_sea_old = len(f.get('sea') or [])
        sea = [p for q in (f.get('sea') or []) for p in [poly(q)] if p]
        if sea:
            u = unary_union(sea)
            new = []
            for p in getattr(u, 'geoms', [u]):
                if p.geom_type != 'Polygon' or p.area < 0.02:
                    continue
                new.append([round(v, 1) for pt in list(p.exterior.coords)[:-1] for v in pt])
                for h in p.interiors:
                    new.append([round(v, 1) for pt in list(h.coords)[:-1] for v in pt])
            f['sea'] = new
        print('%5d Ma  无主碎块 %3d (%.0f 度²)  改动区 %2d  sea 环 %d→%d'
              % (ma, len(frags), sum(g.area for g in frags), changed,
                 n_sea_old, len(f.get('sea') or [])))

    print('\n合计：并入 %d 个碎块 / %.0f 度²' % (tot_frag, tot_area))
    if not WRITE:
        print('（预演，未写入）')
        return
    json.dump(rm, io.open(RM, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('已写入 region_map_v1.json；接着重建 pack_map → build_play → build_standalone')


if __name__ == '__main__':
    main()
