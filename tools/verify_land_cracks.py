# -*- coding: utf-8 -*-
"""自证：图上「陆内的黑洞」还剩多少。

判据是什么
──────────
后端交给前端的陆地是**两套几何**：区多边形（1° 区表栅格化来的，决定涂什么
色）与矢量岸线环（`land`，决定涂到哪儿为止——前端 `clip` 到它）。两套几何
只要有一点对不上，缝里就什么都没画，露出来是背景色 `#070c12`。对得上的地方
是海岸（紧挨着海，黑边读作海），对不上的地方在**大陆内部**——那才是"空心的
黑边"。

烘过的陆地（`_bake_land`）里，**封闭水域 = 环表里的正环**（外环顺时针、
洞逆时针），所以"陆内黑"就是这些正环。它们分两类：

  · 区表也说是水（覆盖低）→ 真内陆海/湖，**该留**；
  · 区表说是陆（覆盖高）→ 缝／口袋，**不该有**。

于是有两条判据，都必须是 0 违规：

**A. 洞的区覆盖**：任何一个洞，落在区覆盖里的比例 ≥ `HOLE_KEEP_COV`（0.50）
   就算违规——建库时就该把它填掉的。v2.186 放宽到"面积 <1°² 才填"，漏掉了
   一整套**细长**的缝（几度长、零点几度宽，面积 3–5°²，还带鼓包），画出来
   正是用户截图里"细黑线串着黑三角"那种。

**B. 沿岸细缝**：区覆盖里、陆地环外、且上下左右各 0.6° 都还是陆的像素
   （0.1° 栅格）。抓的是"洞"以外、贴着海岸的缝。

用法：python tools/verify_land_cracks.py [--tol 0.05] [--data 路径] [--holes]
退出码 1 表示有违规（A 有任一洞，或 B 超 0.05% 陆地面积）。
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data', 'region_map_v1.json')
S = 0.1                      # 栅格分辨率（度）
W, H = int(360 / S), int(180 / S)
HOLE_KEEP_COV = 0.50         # 与 make_region_map 保持同一个门槛


def _area(g):
    a = np.asarray(g, float).reshape(-1, 2)
    x, y = a[:, 0], a[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def _mask(polys, holes_after=True):
    """环集合 → 0.1° 布尔掩膜。先填全部外环，再把洞挖掉（顺序要一致，
    否则后画的外环会把先挖的洞填回去）。"""
    im = Image.new('1', (W, H), 0)
    dr = ImageDraw.Draw(im)
    ext = [g for g in polys if _area(g) < 0]
    hole = [g for g in polys if _area(g) >= 0]
    for g in ext:
        a = np.asarray(g, float).reshape(-1, 2)
        dr.polygon([((x + 180) / S, (90 - y) / S) for x, y in a], fill=1)
    if holes_after:
        for g in hole:
            a = np.asarray(g, float).reshape(-1, 2)
            dr.polygon([((x + 180) / S, (90 - y) / S) for x, y in a], fill=0)
    return np.array(im)


def _regcover(fr):
    """区覆盖 = 外环并集 **减去** 正环（区里的湖）。与 `_bake_land` 的 `_union`
    同一个语义：区数据里"洞"就是水，不能算陆。
    （66 Ma 只有 3 个区级洞，7.6–9.3°²，正好落在南极、西伯利亚、里海那三处
    陆内水面上——不减去的话它们会被判成"区说是陆"，反而误填真湖。）"""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    ext, hol = [], []
    for r in fr['regions']:
        for g in r['rings']:
            a = np.asarray(g, float).reshape(-1, 2)
            p = Polygon(a)
            if not p.is_valid:
                p = p.buffer(0)
            if p.is_empty:
                continue
            (hol if _area(g) > 0 else ext).append(p)
    if not ext:
        return None
    U = unary_union(ext)
    if hol:
        U = U.difference(unary_union(hol))
    return None if U.is_empty else U


def main():
    from shapely.geometry import Polygon

    sys.stdout.reconfigure(encoding='utf-8')
    tol = 0.05
    if '--tol' in sys.argv:
        tol = float(sys.argv[sys.argv.index('--tol') + 1])
    path = DATA
    if '--data' in sys.argv:
        path = sys.argv[sys.argv.index('--data') + 1]
    verbose = '--holes' in sys.argv
    D = json.load(open(path, encoding='utf-8'))
    bad = 0
    tot_in = tot_land = 0
    tot_holes = 0
    tot_harea = 0.0
    rows = []
    for fr in D['frames']:
        Rg = _mask([np.asarray(g, float) for r in fr['regions'] for g in r['rings']])
        RU = _regcover(fr)
        viol, worst, nh, harea = 0, 0.0, 0, 0.0
        for g in fr['land']:
            if _area(g) <= 0:
                continue
            nh += 1
            p = Polygon(np.asarray(g, float).reshape(-1, 2) / 10.0)
            if not p.is_valid:
                p = p.buffer(0)
            if p.is_empty or p.area <= 0:
                continue
            harea += p.area
            cov = p.intersection(RU).area / p.area
            worst = max(worst, cov)
            if cov >= HOLE_KEEP_COV:
                viol += 1
                if verbose:
                    b = p.bounds
                    print('   x %4d Ma 洞 %7.2f°² cov %.2f lon[%.1f,%.1f] lat[%.1f,%.1f]'
                          % (fr['ma'], p.area, cov, b[0], b[2], b[1], b[3]))
        rings = [np.asarray(g, float) / 10.0 for g in fr['land']]
        L = _mask(rings)
        diff = Rg & ~L
        inner = diff.copy()
        for ax in (0, 1):
            for s in (1, -1):
                inner &= np.roll(L, s * 6, axis=ax)
        n_land = int(L.sum())
        n_in = int(inner.sum())
        pct = 100.0 * n_in / max(1, n_land)
        ok = (viol == 0) and pct <= tol
        bad += 0 if ok else 1
        tot_in += n_in
        tot_land += n_land
        tot_holes += nh
        tot_harea += harea
        rows.append((fr['ma'], nh, harea, worst, viol, n_in, pct, ok))
    for ma, nh, ha, worst, viol, n_in, pct, ok in rows:
        print('%4d Ma  洞 %2d 个 %7.1f°²  最大区覆盖 %.2f  违规 %d  '
              '沿岸细缝 %4d px (%.3f%%)  %s'
              % (ma, nh, ha, worst, viol, n_in, pct, 'PASS' if ok else 'FAIL'))
    print('合计：洞 %d 个 %.0f°²；沿岸细缝 %d px / 陆 %d px = %.3f%%（阈值 %.2f%%/帧，'
          '违规帧 %d）'
          % (tot_holes, tot_harea, tot_in, tot_land,
             100.0 * tot_in / max(1, tot_land), tol, bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
