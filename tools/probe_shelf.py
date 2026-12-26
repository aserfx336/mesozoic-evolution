# -*- coding: utf-8 -*-
"""探针：浅海补水面要用多大的高水位、多大的开口。

不写入任何数据，只打印几种参数下的取舍：

  · 海生证据点里有多少从「陆」变成「水」；
  · 陆生证据点里有多少被淹掉（**这是硬约束**，不能拿它换海生）；
  · 一共淹多少格。

规则本身是一条物理规则，不是拟合出来的：
**把海平面抬到 +H 米，凡是与深海连通（BFS 只经过 z ≤ H 的格）的低地都进水。**
Cretaceous 高水位期海平面确实比今天高 100–250 m，所以 H 是量级问题不是自由参数。

用法：python tools/probe_shelf.py
"""

import json
import os
import sys
from collections import deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import build_seaway as B          # noqa: E402
import coastmask as C             # noqa: E402
import check_seaways_vs_lit as S  # noqa: E402
import mapcoord as MC             # noqa: E402

H, W = 181, 360


def dem_grid(ma):
    g = B.load_frame(int(round(ma / 5.0) * 5))
    if g is None:
        return None
    z = np.array([[(-9999.0 if v is None else float(v)) for v in row]
                  for row in g], dtype=float)
    return z


def flood(z, level):
    """从深海出发，只经过 z ≤ level 的格扩散。返回新增进水格。"""
    deep = z <= -200.0
    passable = z <= level
    seen = deep.copy()
    q = deque(map(tuple, np.argwhere(deep)))
    while q:
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            rr = r + dr
            cc = (c + dc) % W
            if 0 <= rr < H and passable[rr, cc] and not seen[rr, cc]:
                seen[rr, cc] = True
                q.append((rr, cc))
    return seen & ~deep


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(os.path.join(ROOT, 'data', 'lit_db_v2.json'),
                         encoding='utf-8'))
    pts = []
    for it in lit['items']:
        if it['kind'] != 'biota' or not it.get('ref'):
            continue
        pts.append((it, it['ref'], it.get('habitat') or 'land', it['ma']))
    mob = json.load(open(os.path.join(ROOT, 'data', 'world_mobile_v1.json'),
                         encoding='utf-8'))
    times = mob['slices']

    for level in (40, 60, 80, 120):
        fix, brk, added = [], [], 0
        for ma in (228, 183, 148, 118, 98, 66):
            z = dem_grid(ma)
            if z is None:
                continue
            coast = C.land_mask(ma)
            fl = flood(z, level)
            add = fl & coast
            added += int(add.sum())
            for it, ref, hab, (a, b) in pts:
                if not (b - 1 <= ma <= a + 1):
                    continue
                plon, plat, _pid = MC.to_map(ref[0], ref[1], float(ma))
                if plon is None:
                    continue
                r = int(round(90 - plat))
                c = int(round((plon + 180) % 360))
                if not (0 <= r < H):
                    continue
                v = int(z[r, c])
                was_land = bool(coast[r, c]) and not (v == 0)
                now_sea = bool(add[r, c])
                if hab == 'marine' and was_land and now_sea:
                    fix.append((ma, it['zh'][:18]))
                if hab == 'land' and now_sea:
                    brk.append((ma, it['zh'][:18], plon, plat))
        print('H=%3d m  淹 %5d 格 | 海生救回 %2d | 陆生被淹 %2d'
              % (level, added, len(fix), len(brk)))
        if fix:
            print('        救回：' + '、'.join('%d %s' % x for x in fix))
        if brk:
            print('        误伤：' + '、'.join('%d %s(%.0f,%.0f)' % x for x in brk))


if __name__ == '__main__':
    main()
