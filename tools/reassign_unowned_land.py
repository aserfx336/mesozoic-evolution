# -*- coding: utf-8 -*-
"""无格陆地（`rings_extra`）的归属：按**时间连续性**定 owner，整块重算。

问题（用户 2026-11-19 报的"北美和 R10 中间那座岛没有归属"）：
那座岛在 223/218 Ma 是 R10 的**区环**，在 228 Ma 却是「无格陆地」（区表里没有
它的 1° 气候格），被 `fix_unowned_regions.py` 按「最近区」草草塞给 R09；
208–198 Ma 又塞给 R31；133 Ma 给 R79、128/113 Ma 给 R09-d……
同一块地在 30 帧里换了 **6 个主**，玩家看到的就是「有时没归属、有时归错邻居」。

更根本的一层：区表是按 1° 气候格建的，个别陆块在若干帧里没有格（格心落在海里），
于是同一块陆地在「有格帧」是区环、在「无格帧」掉成 void。**它会飘**。

做法（逐帧，幂等）：
  1. `land` 连通块（≥ COMP_MIN 度²）逐个算「区环覆盖率」→ 有主（≥ ANY）就记 owner；
  2. 没主的块，去**相邻帧**（±1 ±2 ±3 ±4，由近及远）找几何对应的那块（质心 ≤ MATCH_DEG、
     面积比 0.5–2.0），用它的 owner——这就是"同一块地不该逐帧换主"；
  3. 还是找不到（极区、边缘），退回最近区（保留旧的 R10 系 ×1.6 偏好）；
  4. 补丁 = `land − 区环` 的碎块，**按所属连通块的 owner 整块归并**（不再逐块就近，
     否则一块大陆上的两条缝会分给两个区），外扩 0.06° 后并集写回 `rings_extra`。

与旧工具的关系：本脚本**取代** `fix_unowned_regions.py` 的归属规则与
`unify_arctic_to_r10.py`（后者的「北大西洋岛群归 R10 系」在这里是时间连续性的
自然结果，不再需要写死地理框）。两者保留作历史记录，不再重跑。

用法：
    python312 tools/reassign_unowned_land.py            # 预演
    python312 tools/reassign_unowned_land.py --write
写回后：pack_map.py --verify → build_play.py → build_standalone.py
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

COMP_MIN = 0.2       # 连通块入册门槛（度²）：太小的岸线碎片没什么可追的
ANY = 0.05           # 区环覆盖到这个比例就算「有主」（一片大陆里伸出去的角）
MATCH_DEG = 9.0      # 跨帧匹配：质心位移上限
MATCH_RATIO = (0.45, 2.2)
R10_PREF = 1.6       # 兜底「最近区」时给 R10 系的容忍倍数（沿用旧规则）
FRAG_MIN = 0.03      # 补丁碎块门槛
PAD = 0.06           # 补丁外扩：抵掉 outer_coords 的 0.1° 取整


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


def outer_coords(g, tol=0.0):
    g = g.simplify(tol, preserve_topology=True)
    if g.is_empty:
        return []
    out = []
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.area < 0.02:
            continue
        c = list(p.exterior.coords)
        if len(c) < 4:
            continue
        out.append([round(v, 1) for pt in c[:-1] for v in pt])
    return out


def main():
    rm = json.load(io.open(RM, encoding='utf-8'))
    frames = rm['frames']

    # ── 第一遍：每帧的连通块 + 区环覆盖率 ───────────────────────────────
    info = []          # fi -> {regs:[id], comps:[{g, c, a, own, cov}]}
    for fi, f in enumerate(frames):
        land = unary_union([p for q in (f.get('land') or []) for p in [poly(q, 10.0)] if p])
        ids = [r['id'] for r in f['regions']]
        rg = {}
        for k, r in enumerate(f['regions']):
            u = unary_union([p for q in (r.get('rings') or []) for p in [poly(q)] if p])
            if not u.is_empty:
                rg[r['id']] = u
        comps = []
        if not land.is_empty:
            for g in getattr(land, 'geoms', [land]):
                if g.area < COMP_MIN:
                    continue
                c = g.centroid
                cov, own = 0.0, None
                for rid, u in rg.items():
                    a = g.intersection(u).area / g.area
                    if a > cov:
                        cov, own = a, rid
                if cov < ANY:
                    own = None
                comps.append(dict(g=g, x=c.x, y=c.y, a=g.area, own=own, cov=cov))
        info.append(dict(ids=ids, rg=rg, land=land, comps=comps))

    # ── 第二遍：无主块按相邻帧补 owner ─────────────────────────────────
    fixed = 0
    for fi, F in enumerate(info):
        for c in F['comps']:
            if c['own']:
                continue
            best = None
            for d in (1, 2, 3, 4):
                for j in (fi - d, fi + d):
                    if not (0 <= j < len(info)):
                        continue
                    for o in info[j]['comps']:
                        if not o['own']:
                            continue
                        if abs(o['x'] - c['x']) > MATCH_DEG or abs(o['y'] - c['y']) > MATCH_DEG:
                            continue
                        r = o['a'] / c['a']
                        if not (MATCH_RATIO[0] <= r <= MATCH_RATIO[1]):
                            continue
                        dist = ((o['x'] - c['x']) ** 2 + (o['y'] - c['y']) ** 2) ** 0.5
                        score = dist + d * 1.5
                        if best is None or score < best[0]:
                            best = (score, o['own'])
                if best is not None:
                    break
            if best is not None and best[1] in F['ids']:
                c['own'] = best[1]
                c['via'] = 'time'
                fixed += 1

    # ── 第三遍：兜底最近区（R10 系 ×1.6）──────────────────────────────
    near = 0
    for F in info:
        for c in F['comps']:
            if c['own']:
                continue
            bd, bk, bd10, bk10 = 1e18, None, 1e18, None
            for rid, u in F['rg'].items():
                d = c['g'].distance(u)
                if d < bd:
                    bd, bk = d, rid
                if rid.startswith('R10') and d < bd10:
                    bd10, bk10 = d, rid
            c['own'] = bk10 if (bk10 and bd10 <= bd * R10_PREF) else bk
            if c['own']:
                c['via'] = 'near'
                near += 1

    # ── 第四遍：按块 owner 重算每个区的 rings_extra ────────────────────
    tot_frag = tot_area = 0
    for fi, F in enumerate(info):
        f = frames[fi]
        if F['land'].is_empty:
            continue
        cover = unary_union([g for g in F['rg'].values()])
        un = F['land'].difference(cover)
        frags = [g for g in getattr(un, 'geoms', [un]) if g.area >= FRAG_MIN]
        add = {r['id']: [] for r in f['regions']}
        for g in frags:
            rep = g.representative_point()
            own, bd = None, 1e18
            for c in F['comps']:                    # 碎块跟着它所在的那块地走
                d = c['g'].distance(rep)
                if d <= 0.01 and d < bd:
                    bd, own = d, c['own']
            if own is None:                         # 不属于任何入册块：就近兜底
                for rid, u in F['rg'].items():
                    d = g.distance(u)
                    if d < bd:
                        bd, own = d, rid
            if own in add:
                add[own].append(g)
        changed = 0
        for r in f['regions']:
            lst = add[r['id']]
            if not lst:
                if r.pop('rings_extra', None):
                    changed += 1
                continue
            # **不要在这里裁 ±180**（2026-11-19 试过、已回滚）：极冠那块补丁是绕着
            # 极点的一圈，Sutherland–Hodgman 一剪就碎，实测北极少掉 1900 度² 的归属。
            # 跨接缝的环交给前端 `pathRing()` 断开子路径处理。
            new = outer_coords(unary_union([g.buffer(PAD) for g in lst]), 0.0)
            if new != (r.get('rings_extra') or []):
                changed += 1
            r['rings_extra'] = new
            tot_frag += len(lst)
            tot_area += sum(g.area for g in lst)
        n_time = sum(1 for c in F['comps'] if c.get('via') == 'time')
        n_near = sum(1 for c in F['comps'] if c.get('via') == 'near')
        print('%5d Ma  块 %2d（跨帧定主 %2d / 就近 %2d）  补丁碎块 %3d  改动区 %2d'
              % (f['ma'], len(F['comps']), n_time, n_near, len(frags), changed))

    print('\n跨帧定主 %d 块，就近兜底 %d 块；补丁 %d 碎块 / %.0f 度²'
          % (fixed, near, tot_frag, tot_area))
    if not WRITE:
        print('（预演，未写入）')
        return
    json.dump(rm, io.open(RM, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('已写入 region_map_v1.json；接着 pack_map --verify → build_play → build_standalone')


if __name__ == '__main__':
    main()
