# -*- coding: utf-8 -*-
"""整理区环：碎块归邻、幽灵陆地归区、边界按**共享弧**平滑。

要解决的三个现象（都是 1° 栅格提环留下的）
──────────────────────────────────────────
1. **直角台阶**。区界是 1/6° 归属图的像素边，一条边只能沿格走，于是放大看
   是一排 90° 垛口。单独把某个环磨圆没用——相邻两区共用的那条边会各磨各的，
   磨完就对不上，缝里露出底色。
2. **幽灵陆地**。岸线（`land`）比归属图细，岸线里有轮廓、归属图里没格的那
   一圈/一片，不属于任何区。前端先在 `land` 上铺一层陆底色，这些地方就是
   一块没有生物群系的平板色，看起来像"凭空多出来的陆地"。
3. **碎点**。归属图里有一个区孤零零的 0.5° 单格，离本体几十度远（同一张图
   里既有网格噪声也有"最近区"补缝的产物）。选中它的时候每个小格都描一圈
   白线，就是截图里那片白点阵。

做法（每帧）
────────────
① 把区和 `land` 求交：区界从此贴着真岸线，不再渗进海里，也不再留岸线缝；
② 小碎块（< SPLINTER °²）判给**接触最长的邻区**；四周全是海的（真岛）保留；
③ 幽灵陆地（land − ⋃区）逐块判给**最近的区**，此后 land ⊆ ⋃区；
④ 把所有区环当线求并打节点 → `linemerge` 成一条条**弧**；
   弧是相邻两区共用的那一段，只磨一次，两边都拿同一条 →
   平滑之后仍然逐点相同，不会开缝；
⑤ 每条弧重采样到等距 → 高斯低通 → Douglas–Peucker 压点（端点固定）；
⑥ 平滑后的弧重新 `polygonize` 出面，按"落在哪个区里"判归属（点不在任何区里
   的面就是海，丢掉）；
⑦ 每个区把它的面并起来重发环。

**只换环，不动 area**（与 `align_regions` 同一条不变量：`area` 是格面积之和，
拿环面积回写会让 0.02–0.03 Mkm² 的小区掉到 0，guild 不收，区序与 `f??.bin`
下标错开）。

用法：
    python312 tools/tidy_regions.py --dry
    python312 tools/tidy_regions.py --write
    python312 tools/tidy_regions.py --frame 178 --dry      # 单帧试
"""

import argparse
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                                              # noqa: E402
from shapely.geometry import LineString                         # noqa: E402
from shapely.ops import linemerge, polygonize, unary_union      # noqa: E402

import carve_epeiric as CE                                      # noqa: E402
import align_regions as A                                       # noqa: E402

SPLINTER = 0.35      # °²，小于它的孤立块并入邻区（约 4 300 km²，图上 1–2 px）
GHOST_MAX = 60.0     # °²，无主陆地并入邻区的面积上限（约 74 万 km²）
THIN = 60.0          # 周长²/面积 超过它算「条带」，条带一律并入，不受面积上限约束
SIGMA_MIN = 0.10     # 度，平滑核下限
SIGMA_MAX = 0.70     # 度，上限（再大就会把半岛磨掉）
DP_TOL = 0.10        # 度，压点容差（量化步长 0.02 的 5 倍，不会被量化打回锯齿）


def pieces(g):
    if g is None or g.is_empty:
        return []
    return [p for p in getattr(g, 'geoms', [g])
            if p.geom_type == 'Polygon' and not p.is_empty]


def resample(pts, step, closed):
    """沿折线等距重采样。

    **开放弧必须带住两个端点**：弧的两头是节点，被相邻的弧共用。少掉一个端点，
    弧就不再相接，`polygonize` 会合不上面——实测第一版就是这样丢了 40% 的面积。
    """
    p = np.asarray(pts, float)
    if closed:
        p = np.vstack([p, p[:1]])
    seg = np.hypot(*np.diff(p, axis=0).T)
    if seg.sum() <= 0:
        return p
    s = np.concatenate([[0.0], np.cumsum(seg)])
    n = max(3, int(round(s[-1] / step)) + (0 if closed else 1))
    t = np.linspace(0.0, s[-1], n, endpoint=not closed)
    q = np.column_stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])])
    if closed:
        q = q[:-1]
    return q


def gauss_smooth(q, sigma, closed):
    """沿弧长做高斯卷积。端点固定（它们是节点，被别的弧共用）。"""
    if sigma <= 0 or len(q) < 5:
        return q
    rad = int(max(1, min(len(q) // 2 - 1, round(sigma * 2.2))))
    k = np.exp(-0.5 * (np.arange(-rad, rad + 1) / float(sigma)) ** 2)
    k /= k.sum()
    pad = rad
    if closed:
        ext = np.vstack([q[-pad:], q, q[:pad]])
        sm = np.column_stack([np.convolve(ext[:, i], k, 'same') for i in (0, 1)])[pad:-pad]
        return sm
    ext = np.vstack([np.repeat(q[:1], pad, 0), q, np.repeat(q[-1:], pad, 0)])
    sm = np.column_stack([np.convolve(ext[:, i], k, 'same') for i in (0, 1)])[pad:-pad]
    sm[0], sm[-1] = q[0], q[-1]
    return sm


def smooth_arc(line):
    """一条弧 → 少顶点的平滑折线。"""
    closed = line.is_ring
    pts = np.asarray(line.coords, float)
    if closed:
        pts = pts[:-1]
    if len(pts) < 4:
        return line
    per = float(np.hypot(*np.diff(np.vstack([pts, pts[:1]]) if closed
                                  else pts, axis=0).T).sum())
    if per < 1.2:
        return line
    step = min(0.10, per / 80.0)
    q = resample(pts, step, closed)
    if len(q) < 6:
        return line
    sigma = float(np.clip(per / 16.0, SIGMA_MIN, SIGMA_MAX)) / step
    q = gauss_smooth(q, sigma, closed)
    if closed:
        q = np.vstack([q, q[:1]])
    g = np.asarray(LineString(q).simplify(DP_TOL, preserve_topology=False).coords, float)
    return LineString(g) if len(g) >= 2 else line


def tidy_frame(f, stats):
    land = CE.land_geom(f['land'])
    if land is None:
        return
    P = {}
    for r in f['regions']:
        g = A.assemble(r)
        if g is None:
            continue
        gi = g.intersection(land)
        if gi.is_empty:
            gi = g
        P[r['id']] = gi
    if not P:
        return
    order = [r['id'] for r in f['regions'] if r['id'] in P]
    base_v = sum(len(q) for rid in order for q in f['regions'][order.index(rid)]['rings']) // 2

    # ② 小碎块给接触最长的邻区
    moved = 0
    add = {rid: [] for rid in P}
    for rid in order:
        ps = pieces(P[rid])
        if len(ps) < 2:
            continue
        ps.sort(key=lambda p: -p.area)
        keep, drop = [ps[0]], []
        for p in ps[1:]:
            if p.area < SPLINTER:
                drop.append(p)
            else:
                keep.append(p)
        if not drop:
            continue
        for p in drop:
            probe = p.buffer(0.08)
            best, bestov = None, 0.0
            for oid in order:
                if oid == rid:
                    continue
                ov = probe.intersection(P[oid]).area
                if ov > bestov:
                    bestov, best = ov, oid
            if best is None or bestov <= 0:
                keep.append(p)      # 四周是海：真岛，留着
                continue
            add[best].append(p)
            moved += 1
        P[rid] = unary_union(keep) if len(keep) > 1 else keep[0]
    for rid, ps in add.items():
        if ps:
            P[rid] = unary_union([P[rid]] + ps)
    stats['moved'] += moved

    # ③ 幽灵陆地：**按相邻**吸收，不按"最近的区"
    #
    # 为什么不能用"最近"：幽灵里 78% 的面积是十几块**极地/内陆无主陆地**
    # （南极、西伯利亚北缘——`build_regions` 的 belt 只到冷温带，没有极地带，
    # 这些地方本来就没有区）。按最近并会把南极并进澳洲区，一个区的 bbox 直接
    # 跨 70 个纬度。按相邻就没有这个问题：只有贴着某个区的碎块才并进去，
    # 四面全是海/谁也不挨的整块大陆**留白**（那是真的没有生态数据，不是缝）。
    covered = unary_union(list(P.values()))
    ghost = land.difference(covered)
    garea = ghost.area
    if garea > 1e-6:
        for p in pieces(ghost):
            # 判据用「**共边占这块周长的比例**」，不用面积、也不用"最近"：
            #   · 按最近：南极会被并进澳洲区（实测 bbox 跨 70 个纬度）；
            #   · 按面积上限：极地那几块永远留白，用户看到的还是"无主陆地"；
            #   · 按共边比例：只有真的贴着某个区（≥15% 周长）才并过去。
            #     一条缝、一块无主内陆都符合这一条；孤悬海上的小岛不符合，保留。
            per = max(p.length, 1e-9)
            bx0, by0, bx1, by1 = p.bounds
            best, bestb = None, 0.0
            for rid in order:
                g = P[rid]
                gx0, gy0, gx1, gy1 = g.bounds
                if gx1 < bx0 - 0.5 or gx0 > bx1 + 0.5 or gy1 < by0 - 0.5 or gy0 > by1 + 0.5:
                    continue
                bl = p.boundary.intersection(g.buffer(0.08)).length / per
                if bl > bestb:
                    bestb, best = bl, rid
            if best is None or bestb < 0.15:
                stats['kept'] += p.area
                continue
            P[best] = P[best].union(p)
    stats['ghost'] += garea

    # ④⑤ 弧 → 平滑
    segs = []
    for rid in order:
        for poly in pieces(P[rid]):
            segs.append(LineString(poly.exterior.coords))
            for r in poly.interiors:
                segs.append(LineString(r.coords))
    if not segs:
        return
    arcs = linemerge(unary_union(segs))
    arcs = list(getattr(arcs, 'geoms', [arcs]))
    stats['arc'] += len(arcs)
    sm = []
    for a in arcs:
        try:
            sm.append(smooth_arc(a))
        except Exception:
            sm.append(a)

    # ⑥ 重新出面 + 判归属
    faces = [p for p in polygonize(unary_union(sm)) if p.area > A.MINFACE]
    stats['face'] += len(faces)
    own = {}
    lost = 0
    for fce in faces:
        rp = fce.representative_point()
        cands = [rid for rid in order if P[rid].contains(rp)]
        if not cands:
            if land.contains(rp):
                lost += 1
            continue
        rid = min(cands, key=lambda k: P[k].area) if len(cands) > 1 else cands[0]
        own.setdefault(rid, []).append(fce)
    stats['lost'] += lost
    new = {rid: unary_union(fs) for rid, fs in own.items()}

    # ⑦ 重发环（区表顺序不动；没分到面的区保留原环）
    v1 = 0
    for r in f['regions']:
        rid = r['id']
        if rid in new:
            rr, _ar = A.emit(new[rid])
            if rr:
                r['rings'] = rr
        v1 += sum(len(q) for q in r['rings']) // 2
    stats['v0'] += base_v
    stats['v1'] += v1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--frame', type=float)
    a = ap.parse_args()
    if not (a.dry or a.write):
        a.dry = True

    rm = json.load(io.open(CE.RM, encoding='utf-8'))
    stats = dict(moved=0, ghost=0.0, kept=0.0, arc=0, face=0, lost=0, v0=0, v1=0)
    for f in rm['frames']:
        if a.frame is not None and abs(f['ma'] - a.frame) > 1e-6:
            continue
        tidy_frame(f, stats)
        print('  %3d Ma 顶点 %d → %d' % (f['ma'], stats['v0'], stats['v1']), flush=True)

    print('碎块并入 %d 块；幽灵 %d °²（其中留白 %d °²）；弧 %d → 面 %d（判不到区 %d）'
          % (stats['moved'], stats['ghost'], stats['kept'],
             stats['arc'], stats['face'], stats['lost']))
    print('顶点 %d → %d（%+.0f%%）'
          % (stats['v0'], stats['v1'], 100.0 * (stats['v1'] - stats['v0']) / max(1, stats['v0'])))
    if not a.write:
        print('（--dry，未写入）')
        return
    json.dump(rm, io.open(CE.RM, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('已写入 region_map_v1（面积未动）')


if __name__ == '__main__':
    main()
