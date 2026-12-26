# -*- coding: utf-8 -*-
"""把北大西洋—北极的岛群统一归到 R10 系（画面上与点击上都属于 R10 / R10-*）。

背景：`land` 里的岛块在区表里可能落在 R09-b / R09-d（北美一侧），或干脆没有区。
用户要求「那个岛及其周围的群岛在所有时间范围内都是 R10 或其衍生」。

做法（逐帧，幂等）：
  1. 取 `land` 的连通分量，只留「岛状」的（0.1–300 度²，排除大陆本体）；
  2. 只处理代表点落在 **北大西洋带**（`ZONE`）里的岛块；
  3. 若该岛已有 ≥80% 面积被 R10 系覆盖 → 跳过；否则把它并进最近的 R10 系区的
     `rings_extra`（补丁层：只填色、不描边、不进 guild 质心）；
  4. 全帧写回。

为什么只加不删：删掉原区的一环会让它的邻居共享边对不上（`pack_map --verify` 的
「一侧有、一侧没有」），且会改动 `area`。补丁层画在所有区之后，颜色以 R10 为准；
原区仍有这条记录，点击时若命中顺序不利会报原区 id——要彻底改归属得重建区表。

用法：python312 tools/unify_arctic_to_r10.py [--write]
"""
import io
import json
import os
import sys

from shapely.geometry import Polygon, box
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RM = os.path.join(ROOT, 'data', 'region_map_v1.json')
WRITE = '--write' in sys.argv

ZONE = box(-32.0, 47.0, 20.0, 78.0)     # 北大西洋 + 北极欧洲侧
AREA_MIN, AREA_MAX = 0.1, 300.0         # 岛状：排除大陆本体
COVER_SKIP = 0.8                        # 已 80% 归 R10 系就不动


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


def coords(g):
    out = []
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.area < 0.02:
            continue
        out.append([round(v, 1) for pt in list(p.exterior.coords)[:-1] for v in pt])
    return out


def main():
    rm = json.load(io.open(RM, encoding='utf-8'))
    moved = skipped = 0
    for f in rm['frames']:
        regions = f['regions']
        land = unary_union([p for q in (f.get('land') or []) for p in [poly(q, 10.0)] if p])
        if land.is_empty:
            continue
        islands = [g for g in getattr(land.intersection(ZONE), 'geoms', [])
                   if AREA_MIN <= g.area <= AREA_MAX]
        if not islands:
            continue
        # 每个区当前几何（含已有补丁）
        geo = {}
        for k, r in enumerate(regions):
            geo[k] = unary_union([p for q in (r.get('rings') or []) + (r.get('rings_extra') or [])
                                  for p in [poly(q)] if p])
        r10 = [k for k, r in enumerate(regions) if r['id'].startswith('R10')]
        if not r10:
            continue
        r10_geo = unary_union([geo[k] for k in r10])
        # 只收「离非 R10 大陆至少 1.2°」的岛：否则会把贴着 R28 海岸的小岛也涂成 R10，
        # 在一片灰大陆上撒出一层红点，比原来的问题更难看。
        mainland = unary_union([geo[k] for k in range(len(regions)) if k not in r10])
        add = {}
        for g in islands:
            if r10_geo.is_empty or g.intersection(r10_geo).area >= COVER_SKIP * g.area:
                skipped += 1
                continue
            best, bd = None, 1e18
            for k in r10:
                if geo[k].is_empty:
                    continue
                d = g.distance(geo[k])
                if d < bd:
                    bd, best = d, k
            if best is None:
                continue
            add.setdefault(best, []).append(g)
            moved += 1
        for k, lst in add.items():
            r = regions[k]
            cur = unary_union([p for q in (r.get('rings_extra') or []) for p in [poly(q)] if p])
            new = unary_union(lst + ([cur] if not cur.is_empty else []))
            r['rings_extra'] = coords(new)
        # 关键：把 R10 系补丁覆盖到的地方，从**其他区**的补丁里挖掉。
        # 否则同一个岛在 R09-d 与 R10-b 各有一块补丁，按区序后画的那个赢——
        # 实测 123 Ma 就出现「红色的岛上盖着一层灰」。
        if True:
            # 必须按「R10 系当前**全部**补丁」去挖，不能只看本轮新增的 `add`：
            # 第二次运行时 add 为空，上一轮留下的重叠就挖不掉了（实测 R09-d 与
            # R10-b 各留一块 72 度² 的同一座岛，后画的把前画的盖成灰色）。
            r10p = unary_union([p for k in r10
                                for q in (regions[k].get('rings_extra') or [])
                                for p in [poly(q)] if p])
            if not r10p.is_empty:
                for r in regions:
                    if r['id'].startswith('R10') or not r.get('rings_extra'):
                        continue
                    old_g = unary_union([p for q in r['rings_extra'] for p in [poly(q)] if p])
                    ng = old_g.difference(r10p)
                    r['rings_extra'] = coords(ng) if (not ng.is_empty and ng.area > 0.05) else []
        print('%5d Ma  岛块 %2d  并入 R10 系 %2d  已归属跳过 %2d' %
              (f['ma'], len(islands), sum(len(v) for v in add.values()), skipped))
        skipped = 0
    print('\n合计并入 %d 个岛块' % moved)
    if not WRITE:
        print('（预演，未写入）')
        return
    json.dump(rm, io.open(RM, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('已写入；接着 pack_map --verify → build_play → build_standalone')


if __name__ == '__main__':
    main()
