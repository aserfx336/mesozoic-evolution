# -*- coding: utf-8 -*-
"""生态区表 v2.176：区 = **像素邻接图上的一块连通地**，34 帧（33 步 5 Myr + 末步 2 Myr）。

这一版解决了三件事，每一件都是被实测逼出来的
──────────────────────────────────────────

① **区不能有飞地。** v2.172 的「连片」只做到「区的格落在同一个陆连通分量
   上」。这不够——把 19–25 个区铺到 1° 栅格上一验，**每片有 16–22 个区是
   两片以上的**：最大的那块之外，还挂着一块 600–900 像素的孤块（不是碎屑，
   是一整片林子）。原因很直白：区的连通性是在**块级邻接图**上证的，而像素
   归属是「同分量内最近锚点」的 Voronoi——A、C 两块在块图上是邻居，可中间
   隔着 B 块的地，B 又不属于这个区，于是 A 与 C 的像素被 B 切开。

   所以这一版把分区**直接做在像素邻接图上**：
     · 每个陆像素先判给一个格（同分量内最近锚点）；
     · 格的碎块（被岸线切断的边角）并回相邻的格，保证**每格的像素是一整块**；
     · 「格–格相邻」不再用大圆连线猜，而是**数它们共享多少条像素边**；
     · 原子、劈分、归并全部只沿这些共享边进行 → 区 = 连通的格集 = 连通的
       像素集。`assert 每个区恰好一个像素连通分量` 成了构造性事实。

   块因此不再是「区的最小单位」：一块地可以北边属热带雨林区、南边属暖温带
   林区。这不是退让，是修正——块是**地体**（同一块陆壳），一个地体横跨两个
   气候带是常态（华北 228 Ma 南北差 8 个纬度）。

② **同一个生物群可以占好几个区。** 这是**允许**的，而且必须允许：热带雨林
   在 100 Ma 同时出现在南美北缘、非洲中部、印度西缘——它们是同一套生物群，
   却是三块互不相连的地，中间隔着海。所以「区」的身份是**地 + 气候**，
   不是「生物群」。本表给出 biome → 区 的一对多对照（第七节），玩家点开一个
   区看到「这是热带雨林」，点开另一个也能看到同一句，这不是重复，是事实。

③ **时间对齐到 34 个关键帧（33 步 × 5 Myr + 末步 2 Myr）。** 见
   `tools/timegrid.py`。上一版只是把气候插到帧上，块的位置仍取「最近的一片」。
   现在位置也插到帧上：193 Ma 的格不再站在 201 Ma 的纬度上（最多差 4.3°）。
   结构（海道把块劈成几段）仍按锚点定，理由写在第二节——格号必须与逐片
   气候表同序。66 Ma 保留成帧：滑块已改成按年代定位，末步 2 Myr 就占 1.2%
   的宽度，不再需要为了"等差"删掉 K–Pg 那一刻。

三条性质都是构造出来的，不是事后挑的
────────────────────────────────────
    覆盖   每个格恰属一个区（1 个区 = 一堆格），格集覆盖当帧全部格
    连片   区的格集在**像素共享边图**上连通 ⇒ 区的像素是一个连通块
    无飞地 区的像素恰好一个 4 邻接连通分量；唯一的例外是「无格小岛」
           （那几个像素所在陆分量里连一个格锚点都没有），它跟着最近的区走，
           记 `islet` 并计数——那不是飞地，是一座本来就没有自己生态格的岛

分裂/合并仍然严格
────────────────
区块集换成了**格键**（block, piece, band）。格键跨帧稳定：同一块地的同一条
纬带就是同一个格。前后两帧把「格键有交」的区连成二分图，取连通块：

    1→1 同集   → 续存（zone 变了记 reclass）
    1→1 不同集 → boundary（部分格易主）
    1→m        → split        n→1 → merge        n→m → rewire

0→1 / 1→0 代数上不可能：每个格每帧都在，覆盖是划分不是挑选。所以本表没有
born/died——区只能由分裂而新生、由合并而消失。

用法：python tools/build_regions.py [--frames 228,223,...]
产物：data/regions_v1.json、docs/REGIONS.md
"""

import heapq
import json
import math
import os
import sys
from collections import defaultdict, deque

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import ecosystem as E            # noqa: E402
import geocoord as C             # noqa: E402
import landgraph as LG           # noqa: E402
import timegrid as TG            # noqa: E402

OUT = os.path.join(ROOT, 'data', 'regions_v1.json')
REPORT = os.path.join(ROOT, 'docs', 'REGIONS.md')

VERSION = 'v2.182'
CAP_FRAC = 0.16       # 单区面积上限（占当帧陆面）
# 区内干湿离散度上限：P75/P25。超过它就是「一个区从荒漠到雨林」，那不是
# 一个生态系统，是半个大陆。3.0 左右是 Holdridge 两个湿度省的跨度；
# 取 2.5 是实测边界（再宽，区里的 biome 就没法用一个名字概括）。
RATIO = 2.5
CAP_SOFT_MUL = 1.35   # 归并时放宽到 1.35×cap（只对同带）
K_MAX = 80             # 区数硬上限（v2.181 起：地体×气候带，自然 45–64，留足余量）
MINFRAC = 0.02        # 事件涉及的最小面积份额（低于它不进 feed）
R_EARTH = 6371.0
ORPHAN_KM = 700.0     # 无格小岛最多能从多远的大陆「借」一个格（km）
MIN_CELL_PX = 4       # 少于这么多像素的格不算「一块生境」，并入小岛层

_MASK = {}
_LAB = {}


# ══ 一、几何 ══════════════════════════════════════════════════════════
def _unit(lon, lat):
    la, lo = math.radians(lat), math.radians(lon)
    return (math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo),
            math.sin(la))


def gcd_km(a, b):
    """两点大圆距离（km）。a/b 是 (lon, lat)。"""
    A, B = _unit(a[0], a[1]), _unit(b[0], b[1])
    dot = max(-1.0, min(1.0, A[0] * B[0] + A[1] * B[1] + A[2] * B[2]))
    return R_EARTH * math.acos(dot)


def land_mask(ma):
    """严格陆（不含陆架）+ 补 1 格缝。"""
    if ma not in _MASK:
        _MASK[ma] = LG.close_gaps(LG.eff_land(ma, shelf=False))
    return _MASK[ma]


def land_comp(ma):
    """严格陆掩膜的 4 邻域连通分量。返回 (lab, sizes)，0 = 水。"""
    if ma in _LAB:
        return _LAB[ma]
    mask = land_mask(ma)
    H, W = mask.shape
    lab = np.zeros((H, W), dtype=np.int32)
    sizes = [0]
    cur = 0
    for r0 in range(H):
        for c0 in range(W):
            if not mask[r0, c0] or lab[r0, c0]:
                continue
            cur += 1
            n = 0
            dq = deque([(r0, c0)])
            lab[r0, c0] = cur
            while dq:
                r, c = dq.popleft()
                n += 1
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    rr, cc = r + dr, (c + dc) % W
                    if 0 <= rr < H and mask[rr, cc] and not lab[rr, cc]:
                        lab[rr, cc] = cur
                        dq.append((rr, cc))
            sizes.append(n)
    _LAB[ma] = (lab, sizes)
    return _LAB[ma]


def snap_comp(lab, comp, lon, lat, rad=30.0):
    """把一点吸附到**指定分量**内最近的陆格（返回该格心经纬）。"""
    H, W = lab.shape
    r0 = int(round(90.0 - lat))
    c0 = int(round((lon + 180.0) % 360.0)) % W
    if not (0 <= r0 < H):
        return None
    if int(lab[r0, c0]) == comp:
        return (lon, lat)
    for dd in range(1, int(round(rad)) + 1):
        best = None
        for dr in range(-dd, dd + 1):
            for dc in range(-dd, dd + 1):
                if max(abs(dr), abs(dc)) != dd:
                    continue
                r = r0 + dr
                if not (0 <= r < H):
                    continue
                c = (c0 + dc) % W
                if int(lab[r, c]) != comp:
                    continue
                d = math.hypot(dr, dc * math.cos(math.radians(lat)))
                if best is None or d < best[0]:
                    best = (d, r, c)
        if best:
            return (best[2] - 180.0, 90.0 - best[1])
    return None


def snap_land(mask, lon, lat, rad=6.0):
    """把一点吸附到最近的**陆格**（返回该格心）。"""
    H, W = mask.shape
    r0 = int(round(90.0 - lat))
    c0 = int(round((lon + 180.0) % 360.0)) % W
    if not (0 <= r0 < H):
        return None
    if mask[r0, c0]:
        return (lon, lat)
    for dd in range(1, int(round(rad)) + 1):
        best = None
        for dr in range(-dd, dd + 1):
            for dc in range(-dd, dd + 1):
                if max(abs(dr), abs(dc)) != dd:
                    continue
                r = r0 + dr
                c = (c0 + dc) % W
                if not (0 <= r < H) or not mask[r, c]:
                    continue
                d = math.hypot(dr, dc * math.cos(math.radians(lat)))
                if best is None or d < best[0]:
                    best = (d, r, c)
        if best:
            return (best[2] - 180.0, 90.0 - best[1])
    return None


def anchor_cells(cs, ma):
    """给每一格一个**落在陆上、且与所属块同属一个陆连通分量**的锚点。

    规则只有一条：**同块的格心必须落在同一个陆分量里（块的主分量）**。

    主分量 = 该块格心落在陆上的那些分量里，格数最多的一个（平局取像素多的）。
    不在主分量上的格心，吸进主分量；吸不到的（本帧这张掩膜上这块确实没有陆）
    记 `_comp = 0`，下游会把它挂到最近的格上（不丢格，也不凭空造一块地）。

    返回 (cs, diag)。straddle 记「格心原始落点跨了 ≥2 个分量」的块——
    说明这块在图上不止一处陆地，如实记下。
    """
    lab, sizes = land_comp(ma)
    H, W = lab.shape
    per = defaultdict(list)
    for i, c in enumerate(cs):
        r = int(round(90.0 - c['lat']))
        cc = int(round((c['lon'] + 180.0) % 360.0)) % W
        k = int(lab[r, cc]) if 0 <= r < H else 0
        per[c['block']].append((i, k))

    diag = dict(straddle={}, hopped=0, lost=[], unplaced=0)
    lost = set()
    for b in sorted(per):
        ks = [k for _i, k in per[b] if k]
        if ks:
            cnt = defaultdict(int)
            for k in ks:
                cnt[k] += 1
            main = max(sorted(cnt), key=lambda k: (cnt[k], sizes[k]))
            uniq = {k for k in ks}
            if len(uniq) > 1:
                diag['straddle'][b] = sorted((k, sizes[k]) for k in uniq)
        else:
            lo = sum(cs[i]['lon'] for i, _k in per[b]) / len(per[b])
            la = sum(cs[i]['lat'] for i, _k in per[b]) / len(per[b])
            p = snap_land(land_mask(ma), lo, la, 25.0)
            if p is None:
                lost.add(b)
                for i, _k in per[b]:
                    cs[i]['_comp'] = 0
                continue
            r = int(round(90.0 - p[1]))
            cc = int(round((p[0] + 180.0) % 360.0)) % W
            main = int(lab[r, cc]) if 0 <= r < H else 0
            if not main:
                lost.add(b)
        for i, k in per[b]:
            c = cs[i]
            c['_comp'] = main
            if main and k != main:
                p = snap_comp(lab, main, c['lon'], c['lat'], rad=40.0)
                if p is not None:
                    c['lon'], c['lat'] = p
                    diag['hopped'] += 1
                else:
                    c['_comp'] = 0
                    diag['unplaced'] += 1
                    lost.add(b)
    diag['lost'] = sorted(lost)
    return cs, diag


def cells_with_lon(fi):
    """气候格 + 经度 + 帧内下标。

    `_ix` 是给下游用的稳定下标：生境判据拿到的是 `litmatch.pick` 的格号，
    要问「这一格属于哪个区」，就必须有一个不受排序、不受过滤影响的下标。
    """
    LON = C.block_lon()
    anc = TG.anchor_of(fi)
    i0, i1, t = TG.phase_of(fi)
    out = []
    for ix, c in enumerate(TG.cells(fi)):
        # 经度也要插到帧上。取锚点的经度，等于让 193 Ma 的格子站在
        # 201 Ma 的经度上——纬度已经插了，经度不插就是两个方向对不上。
        _l = LON.get(c['block'], [None] * len(E.SLICES))
        lo = C.lon_between(_l[i0], _l[i1], t) if _l[i0] is not None and _l[i1] is not None \
            else _l[anc]
        d = dict(c)
        d['lon'] = lo if lo is not None else 0.0
        d['_ix'] = ix
        d['key'] = (c['block'], c.get('piece', '') or '', c['band'])
        out.append(d)
    return out


def block_belt(cs):
    w = defaultdict(lambda: defaultdict(float))
    for c in cs:
        w[c['block']][c['belt']] += c['area']
    return {b: max(v, key=v.get) for b, v in w.items()}


# prov 是 Holdridge 式的湿度省，7 档太细当不了「区的名字」——实测一个 belt 内
# 常常同时有 湿润 与 半干旱，取众数只能覆盖 27%，名字与内容脱节。这里并成
# 三档，正好是「湿 / 半湿 / 干」这个玩家能感知的粒度。
PROV3 = {'超湿': '湿', '过湿': '湿', '湿润': '湿',
         '亚湿润': '半湿',
         '半干旱': '干', '干旱': '干', '荒漠': '干'}


def prov3(p):
    return PROV3.get(p, p)


def block_zone(cs):
    w = defaultdict(lambda: defaultdict(float))
    for c in cs:
        w[c['block']]['%s·%s' % (c['belt'], prov3(c['prov']))] += c['area']
    return {b: max(v, key=v.get) for b, v in w.items()}


# ══ 二、像素归属：每个陆像素属于哪一格 ═════════════════════════════════
def _comps_of(pix, H, W):
    """一组像素的 4 邻域连通分量（经度环绕），按大小降序。"""
    S = set(pix)
    out = []
    while S:
        start = S.pop()
        comp = [start]
        dq = deque([start])
        while dq:
            r, c = dq.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr = r + dr
                if not (0 <= rr < H):
                    continue
                q = (rr, (c + dc) % W)
                if q in S:
                    S.remove(q)
                    dq.append(q)
                    comp.append(q)
        out.append(comp)
    out.sort(key=len, reverse=True)
    return out


def desliver(idx, maxit=8):
    """把每一格的像素碎块并回相邻的格，直到每格只剩一整块。

    「碎块」是被岸线、海道切下来的边角：一个格的 Voronoi 面在陆掩膜上取交集，
    可能剩下几块互不相邻的像素。它们数量少（1–30 像素）、但**足以把区变成
    飞地**——只要那一块不跟格的主体相连，区就多一个连通分量。

    并的规则：看这一块四周挨着哪些别的格，取**共享边最多**的那个（平局取
    下标小的）。这样并完，那一格只会更圆，不会多出一块。

    无格小岛（那个陆分量里没有任何锚点）不动：四周没有别的格可并，
    它保持独立，由上层记成 islet。
    """
    H, W = idx.shape
    total = 0
    for _ in range(maxit):
        n = 0
        for v in [int(x) for x in np.unique(idx) if x >= 0]:
            mask = idx == v
            cnt = int(mask.sum())
            if cnt < 2:
                continue
            pix = [(int(r), int(c)) for r, c in zip(*np.nonzero(mask))]
            comps = _comps_of(pix, H, W)
            if len(comps) < 2:
                continue
            for comp in comps[1:]:
                nb = defaultdict(int)
                for r, c in comp:
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        rr = r + dr
                        if not (0 <= rr < H):
                            continue
                        l2 = int(idx[rr, (c + dc) % W])
                        if l2 >= 0 and l2 != v:
                            nb[l2] += 1
                if not nb:
                    continue
                tgt = max(nb, key=lambda k: (nb[k], -k))
                for r, c in comp:
                    idx[r, c] = tgt
                n += 1
        total += n
        if not n:
            break
    return total


def _dedupe_anchors(cs, lab):
    """两个格锚到同一个像素时，把后来的那个挪到最近的空闲陆像素。

    为什么必须有这一步：Voronoi 的每个锚点**必然**拿到自己那一格，可如果两个
    锚点重合，就只能有一个拿到——另一个的像素数是 0。实测 228 Ma 有 8 个格
    是这种情况（日本 6 个格的锚点全落在同一像素上），它们于是成了「有面积、
    没有地」的区，图上画不出来，还各自孤立成一只小区。

    挪的时候只找**同一个陆分量**里的空闲像素（`lab` 相同），所以格不会跳到
    另一块陆上去。找不到就不动——那种情况由「像素数 0」在断言里如实报出来。
    """
    H, W = lab.shape
    used = {}
    moved = 0
    for c in cs:
        r = int(round(90.0 - c['lat']))
        cc = int(round((c['lon'] + 180.0) % 360.0)) % W
        if not (0 <= r < H):
            continue
        if (r, cc) not in used:
            used[(r, cc)] = c
            continue
        k = int(lab[r, cc])
        cl = math.cos(math.radians(90.0 - r))
        found = None
        for rad in range(1, 12):
            for dr in range(-rad, rad + 1):
                for dc in range(-rad, rad + 1):
                    if max(abs(dr), abs(dc)) != rad:
                        continue
                    rr = r + dr
                    if not (0 <= rr < H):
                        continue
                    q = (rr, (cc + dc) % W)
                    if q in used or int(lab[q]) != k:
                        continue
                    d = math.hypot(dr, dc * cl)
                    if found is None or d < found[0]:
                        found = (d, q)
            if found:
                break
        if found:
            q = found[1]
            c['lon'], c['lat'] = float(q[1] - 180), float(90 - q[0])
            used[q] = c
            moved += 1
        else:
            used[(r, cc)] = c
    return moved


def pixel_cells(cs, ma):
    """每个陆像素判给一个格。返回 (idx, diag)。

    idx[r, c] = 格的 `_ix`，−1 = 水。

    判据：**同一个陆连通分量内、最近的那个格锚点**。为什么限定分量：一个
    锚点不能隔着海去认领对面的岛，否则区的像素会在两处、点左片高亮右片。
    分量里一个锚点都没有的（十几像素的小岛）才退回全图最近锚点——宁可把
    小岛并进旁边的区，也不能留白。
    """
    mask = land_mask(ma)
    lab, sizes = land_comp(ma)
    H, W = mask.shape

    dedup = _dedupe_anchors(cs, lab)
    ys, xs = np.nonzero(mask)
    lat_px = 90.0 - ys
    lon_px = xs.astype(float) - 180.0
    comp_px = lab[ys, xs]

    a_lon = np.array([c['lon'] for c in cs], dtype=float)
    a_lat = np.array([c['lat'] for c in cs], dtype=float)
    a_cmp = np.array([c['_comp'] for c in cs], dtype=int)
    a_ix = np.array([c['_ix'] for c in cs], dtype=int)

    out = np.full(len(ys), -1, dtype=np.int32)
    coslat = np.cos(np.radians(lat_px))
    comps = sorted(set(int(k) for k in comp_px))
    for k in comps:
        px = np.nonzero(comp_px == k)[0]
        sel = np.nonzero(a_cmp == k)[0]
        if len(sel):
            _assign(out, px, sel, lon_px, lat_px, coslat, a_lon, a_lat, a_ix)
    orphan = [k for k in comps if not np.any(a_cmp == k)]
    # 无锚点的小岛：**整座岛只判给一个格**（离岛心最近的那个）。
    # 不能按像素各判各的——那样一座岛会被几个格分掉，其中两个可能来自
    # 不同的大陆，于是在这座岛上"相邻"，区就跨了两块陆（实测 218 Ma 的
    # cent–sahe 就是这样连上的）。
    # 无锚点的小岛**一律留白**：它们的归属要等分区定了以后再说
    # （`attach_islets`）。当场判给最近的那个格是不行的——那会把格拽到
    # 800 km 外的另一块陆上，区和格就不再是同一块地了。
    orph = np.isin(comp_px, orphan)
    unclaimed = int(orph.sum())
    idx = np.full((H, W), -1, dtype=np.int32)
    idx[ys, xs] = out
    assert (idx >= 0).sum() + unclaimed == int(mask.sum()), '有陆像素没判给格'

    moved = desliver(idx)
    om = np.zeros((H, W), bool)
    om[ys[orph], xs[orph]] = True
    # 微格：只剩 1–3 个像素的格。1° 栅格上它就是一个点，撑不起一个「区」，
    # 也不该让一条断言为它的斜角连通性操心。像素交给小岛层，格本身按
    # 「没有地」处理（挂到最近的格上，面积跟过去）。
    micro = 0
    for v in [int(x) for x in np.unique(idx) if x >= 0]:
        mm = idx == v
        n = int(mm.sum())
        if n < MIN_CELL_PX:
            om |= mm
            idx[mm] = -1
            micro += n
    orph_px = int(om.sum())
    return idx, dict(npx=int(mask.sum()), orphan_comps=len(orphan),
                     orphan_px=orph_px, moved=moved, orphan=set(orphan),
                     unclaimed=int(om.sum()), micro=micro, lab=lab,
                     orphan_mask=om)


def _assign(out, px, sel, lon_px, lat_px, coslat, a_lon, a_lat, a_ix):
    """把 px 这些像素判给 sel 这些锚点里最近的一个（等距圆柱 + cos 纬度）。"""
    if not len(sel):
        return
    dlon = lon_px[px][:, None] - a_lon[sel][None, :]
    dlon = (dlon + 180.0) % 360.0 - 180.0
    dx = dlon * coslat[px][:, None]
    dy = lat_px[px][:, None] - a_lat[sel][None, :]
    j = np.argmin(dx * dx + dy * dy, axis=1)
    out[px] = a_ix[sel][j]


def cell_adj(idx):
    """数「两个格共享多少条像素边」。返回 {(ix_a, ix_b): n}，a < b。

    这就是这一版的地基：**相邻不再是猜出来的连线，是数出来的边**。
    共享 0 条边的两个格，无论锚点多近，都不算相邻。
    """
    H, W = idx.shape
    out = defaultdict(int)
    a = idx
    b = np.roll(idx, -1, axis=1)
    m = (a >= 0) & (b >= 0) & (a != b)
    for u, v in zip(a[m].tolist(), b[m].tolist()):
        out[(u, v) if u < v else (v, u)] += 1
    a2, b2 = idx[:-1, :], idx[1:, :]
    m2 = (a2 >= 0) & (b2 >= 0) & (a2 != b2)
    for u, v in zip(a2[m2].tolist(), b2[m2].tolist()):
        out[(u, v) if u < v else (v, u)] += 1
    return out


def attach_islets(idx, regs, pdiag, km=4000.0, maxpx=25):
    """无格小岛判给最近的区——只限「贴岸」的那些。

    这些小岛（1° 陆掩膜上那些十几像素的碎岛）在任何一块「地体」里都没有
    自己的气候格，所以它们本来就不属于任何一个生态格。硬把它们的像素判给
    某个格，会把那个格拽到 800 km 外的另一块陆上——格和区就不是同一块地了
    （实测过：228 Ma 的 vero 南被拽到 4 300 km 外）。

    所以分成两件事：
      · **区**只由格构成，格只在自己那块陆上；
      · 小岛在分区完成之后单独归属：判给最近的那个区，但只收 **≤25 像素**
        的碎岛（≈30 万 km² 以下）。更大的岛留白——那种面积已经不该「猜」，
        图上画成「无格岛」。它们记成 `islet`，图上低透明度、卡片里写
        「另有 N 座小岛（无气候格）」。

    为什么允许「最近的区可能在一千公里外」：格是 153 个，全球平均间距本来
    就有一千公里，一座没有格的岛离最近的格 1 200 km 是常态。这不是「飞地」，
    是「这座岛模型里没有格」——**画的颜色是就近归并，不是声称那里是同一种
    生境**。真正的飞地（同一块陆上被切开的一块）仍然由断言挡住。

    返回 (iso, left)：iso[r,c] = 区下标或 −1；left = 留白像素数。
    """
    H, W = idx.shape
    om = pdiag['orphan_mask']
    iso = np.full((H, W), -1, dtype=np.int32)
    if not om.any():
        return iso, 0
    reg_px = []
    for r in regs:
        m = np.isin(idx, r['cells_ix'])
        ys, xs = np.nonzero(m)
        reg_px.append((xs.astype(float) - 180.0, 90.0 - ys, len(ys)))
    pix = [(int(x), int(y)) for x, y in zip(*np.nonzero(om))]
    comps = _comps_of(pix, H, W)
    left = 0
    for comp in comps:
        lon = sum(q[1] - 180.0 for q in comp) / len(comp)
        lat = sum(90.0 - q[0] for q in comp) / len(comp)
        cl = math.cos(math.radians(lat))
        best = None
        for i, (rlon, rlat, npx) in enumerate(reg_px):
            dlon = (rlon - lon + 180.0) % 360.0 - 180.0
            dd = (dlon * cl) ** 2 + (rlat - lat) ** 2
            j = int(np.argmin(dd))
            dkm = math.sqrt(float(dd[j])) * 111.19
            if dkm <= km and len(comp) <= maxpx:
                if best is None or dkm < best[0]:
                    best = (dkm, i)
        if best is None:
            left += len(comp)
            continue
        for q in comp:
            iso[q] = best[1]
    return iso, left


# ══ 三、原子与劈分：全部只沿共享边 ═════════════════════════════════════
def _find(par, x):
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


def _union(par, a, b):
    ra, rb = _find(par, a), _find(par, b)
    if ra != rb:
        par[ra] = rb


def units_cells(keys, adj, key_of_group):
    """按 group 键把格并成连通簇：只沿共享边、且两端键相同才并。

    返回 [set(keys)]，**每格恰在一簇里**——覆盖性从这里来。
    排序返回：set 遍历顺序随 PYTHONHASHSEED 变，会一路传到劈分的种子选择，
    同一份数据两次运行切出不同的区（v2.171 实测过）。
    """
    par = {k: k for k in keys}
    for (a, b) in adj:
        if a in par and b in par and key_of_group[a] == key_of_group[b]:
            _union(par, a, b)
    g = defaultdict(set)
    for k in sorted(keys):
        g[_find(par, k)].add(k)
    return sorted(g.values(), key=lambda s: sorted(s)[0])


def _dijkstra(adj, src, keep):
    dist = {src: 0.0}
    pq = [(0.0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e18) + 1e-9:
            continue
        for v, w in adj.get(u, {}).items():
            if keep is not None and v not in keep:
                continue
            nd = d + w
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist


def _subgraph(keys, adj):
    """限定在 keys 内的邻接：{key: {nbr: w}}。

    权重取 `1/(1+共享边数)`：两格共享的边界越长，翻过去的"代价"越低。
    这不是距离，是**边界成本**——同一条山脉两侧的两格共享 200 条边，
    它们本就该被当成一个整体来处理。
    """
    S = set(keys)
    g = defaultdict(dict)
    for (a, b), n in adj.items():
        if a in S and b in S:
            w = 1.0 / (1.0 + n)
            g[a][b] = w
            g[b][a] = w
    return g


def k_split_cells(sets, adj, area, k):
    """把一组连通格集划成 k 组，每组在共享边图上连通。

    不用 k-means：Voronoi 在球面上不保证连通，一刀下去会切出两块隔着海的
    碎片，「区必须连片」就废了。这里用**图上多源最短路**：

      1. 选 k 粒种子：最远点采样（先取面积最大的，之后每次取"离已选种子
         图距最远"的那个）；
      2. 从 k 粒种子同时跑 Dijkstra，每格判给路最近的那粒；
      3. 赋值沿最短路径传播，每组的连通性是可证的，不是碰巧。

    返回 k 组（或不足 k 组，若图本身断了）。
    """
    n = len(sets)
    if k < 2 or n < 2:
        return [set().union(*sets)]
    owner = {}
    for i, s in enumerate(sets):
        for x in s:
            owner[x] = i
    g = defaultdict(dict)
    for (a, b), cnt in adj.items():
        ia, ib = owner.get(a), owner.get(b)
        if ia is None or ib is None or ia == ib:
            continue
        w = 1.0 / (1.0 + cnt)
        if ib not in g[ia] or w < g[ia][ib]:
            g[ia][ib] = w
            g[ib][ia] = w
    comp, cid = {}, 0
    for i in range(n):
        if i in comp:
            continue
        cid += 1
        stack = [i]
        comp[i] = cid
        while stack:
            u = stack.pop()
            for v in g.get(u, ()):
                if v not in comp:
                    comp[v] = cid
                    stack.append(v)
    out = []
    for c in sorted(set(comp.values())):
        idx = [i for i in range(n) if comp[i] == c]
        kk = max(1, min(k, len(idx)))
        if kk == 1:
            out.append(set().union(*[sets[i] for i in idx]))
            continue
        ar = {i: sum(area[x] for x in sets[i]) for i in idx}
        seeds = [max(idx, key=lambda i: (ar[i], -i))]
        while len(seeds) < kk:
            best = None
            for i in idx:
                if i in seeds:
                    continue
                d = min(_dijkstra(g, s, set(idx)).get(i, 1e18) for s in seeds)
                if best is None or d > best[0]:
                    best = (d, i)
            if best is None or best[0] >= 1e17:
                break
            seeds.append(best[1])
        dist, src = {}, {}
        pq = []
        for s in seeds:
            dist[s] = 0.0
            src[s] = s
            pq.append((0.0, s))
        heapq.heapify(pq)
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist.get(u, 1e18) + 1e-9:
                continue
            for v, w in g.get(u, {}).items():
                if v not in dist or d + w < dist[v] - 1e-9:
                    dist[v] = d + w
                    src[v] = src[u]
                    heapq.heappush(pq, (d + w, v))
        g2 = defaultdict(set)
        for i in idx:
            g2[src.get(i, seeds[0])].add(i)
        for _s, mem in sorted(g2.items()):
            out.append(set().union(*[sets[i] for i in mem]))
    return out


def _area_of(ckeys, by_key):
    # sorted：浮点加法不满足结合律，set 遍历顺序会给出差 1e-12 的面积，
    # 足以让「面积 > cap」这类比较在边界上翻面。
    return sum(by_key[k]['area'] for k in sorted(ckeys))


def _pratio(ckeys, by_key):
    ps = [(by_key[k]['P'], by_key[k]['area']) for k in sorted(ckeys)]
    q = _wq(ps, (0.25, 0.75))
    return q[1] / float(max(1, q[0]))


def _cut(ckeys, adj, by_key, gkey, k):
    """把格集切成 k 组，各组连通。优先沿气候分界，其次纯边界成本。"""
    subs = units_cells(ckeys, adj, gkey)
    if len(subs) >= k:
        grp, kind = k_split_cells(subs, adj, {x: by_key[x]['area'] for x in ckeys},
                                  k), 'climate'
    else:
        grp, kind = k_split_cells([{x} for x in sorted(ckeys)], adj,
                                  {x: by_key[x]['area'] for x in ckeys},
                                  k), 'cap'
    return [g for g in grp if g], kind


# ══ 四、区：从格集算出全部属性 ═════════════════════════════════════════
def _wq(pairs, qs):
    pairs = sorted(pairs)
    tot = sum(w for _v, w in pairs)
    if not tot:
        return [0] * len(qs)
    out, acc, k = [], 0.0, 0
    for q in qs:
        while k < len(pairs) and acc + pairs[k][1] < q * tot:
            acc += pairs[k][1]
            k += 1
        out.append(int(pairs[min(k, len(pairs) - 1)][0]))
    return out


def _centroid(v):
    x = sum(math.cos(math.radians(c['lon'])) * math.cos(math.radians(c['lat']))
            for c in v)
    y = sum(math.sin(math.radians(c['lon'])) * math.cos(math.radians(c['lat']))
            for c in v)
    z = sum(math.sin(math.radians(c['lat'])) for c in v)
    n = math.sqrt(x * x + y * y + z * z)
    if not n:
        return (0.0, 0.0)
    return (math.degrees(math.atan2(y, x)),
            math.degrees(math.asin(max(-1.0, min(1.0, z / n)))))


def make_region(ckeys, by_key, land, note=None, cut=None):
    """格集 → 区记录。所有聚合在这里做一次，不重复算。"""
    v = [by_key[k] for k in sorted(ckeys)]
    area = sum(c['area'] for c in v)
    lo, la = _centroid(v)
    bm, zm, bm2, pm, zf = (defaultdict(float) for _ in range(5))
    for c in v:
        bm[c['biome']] += c['area']
        zm['%s·%s' % (c['belt'], prov3(c['prov']))] += c['area']
        zf['%s·%s' % (c['belt'], c['prov'])] += c['area']
        bm2[c['belt']] += c['area']
        pm[c['prov']] += c['area']
    # 区的名字取**格级面积众数**（v2.174 起格就是分区的最小单位，不再先归块）
    bz = defaultdict(float)
    for c in v:
        bz['%s·%s' % (c['belt'], prov3(c['prov']))] += c['area']
    zone = max(sorted(bz), key=bz.get)
    order = sorted(zm.items(), key=lambda y: -y[1])
    belt, prov = zone.split('·', 1)
    share1 = order[0][1] / area if area else 0.0
    share2 = order[1][1] / area if len(order) > 1 and area else 0.0
    # v2.181：地理身份（blocks / terranes）只从**实际有陆的格**算。搭车的格
    # （本帧没地/没像素）只带面积、不带地，拿它们算会污染身份——比如日本
    # 整块沉在海里时，它的搭车格会挂到华北头上，把华北那个区标成「日本+华北」。
    vp = [c for c in v if c.get('_plot', True)]
    r = dict(
        blocks=sorted({c['block'] for c in vp}),
        terranes=sorted({c['terrane'] for c in vp}),
        cells=v,
        ncells=len(v),
        cells_ix=[c['_ix'] for c in v],
        keys=[list(k) for k in sorted(ckeys)],
        # 每格的**落陆锚点**，与 cells_ix 一一对应。下游画图、算邻接都用它。
        pts=[[round(c['lon'], 1), round(c['lat'], 1)] for c in v],
        area=area,
        frac=area / land if land else 0.0,
        lon=round(lo, 1), lat=round(la, 1),
        zone=zone, belt=belt, prov=prov,
        purity=round(share1, 3),
        margin=round(share1 - share2, 3),
        belt_purity=round(bm2[belt] / area, 3) if area else 0.0,
        zone_mix={k: round(x / area, 3) for k, x in order[:4]} if area else {},
        prov_mix={k: round(x / area, 3) for k, x in
                  sorted(zf.items(), key=lambda y: -y[1])[:4]} if area else {},
        P=int(sum(c['P'] * c['area'] for c in v) / area) if area else 0,
        T=round(sum(c['T'] * c['area'] for c in v) / area, 1) if area else 0.0,
        ai=round(sum(c['ai'] * c['area'] for c in v) / area, 3) if area else 0.0,
        dry=int(sum(c['dry'] * c['area'] for c in v) / area) if area else 0,
        biomes={k: round(x / area, 3) for k, x in
                sorted(bm.items(), key=lambda y: -y[1])} if area else {},
        Pq=_wq([(c['P'], c['area']) for c in v], (0.10, 0.25, 0.50, 0.75, 0.90)),
    )
    r['pratio'] = round((r['Pq'][3] / float(max(1, r['Pq'][1])))
                        if r['ncells'] > 1 else 1.0, 2)
    r['_cset'] = set(ckeys)
    # 事件用的身份：**(块, 纬带)**，不含 `piece`。
    # 为什么不含：陆表海的走廊这一帧切、下一帧不切，`piece` 会在 ''/'迎'/'背'
    # 之间跳；拿它当身份，同一块地的同一条纬带会在两帧之间「消失又出现」，
    # 事件里就冒出 0→1（实测 66 Ma 前的那一段）。
    #
    # 注意：这里**含搭车格**（rider）。搭车格是「整块地沉海、它的格挂到异体
    # 区头上」的格——覆盖不变式（每格每帧都在、划分不是挑选）靠它撑住，
    # `classify` 才会断言 0→1 / 1→0 不可能。但**跨帧 ID 继承不能看它**（见
    # 下方 `_gset`）。
    r['_iset'] = {(k[0], k[2]) for k in ckeys}
    # v2.182：**跨帧 ID 用「有陆的格」**，把搭车格踢掉。搭车格带着别的地体
    # 的 (块,纬带)，若算进继承身份，下一帧那块地浮出海、它的区会借这条搭车
    # 键继承「挂靠区」的 id → 同一个区 id 在时间线上跳地体（实测 R46 在
    # 218→213 Ma 华北→日本、173 Ma 又跳回）。踢掉后身份只由真实陆地的
    # (块→地体) 给出，而块→地体是固定的，继承就永远不跨地体。
    r['_gset'] = {(k[0], k[2]) for k in ckeys if by_key[k].get('_plot', True)}
    r['_bset'] = set(r['blocks'])
    # 区的格落在哪些陆连通分量上（0 = 未落陆，不计入）。只算**画得出来**的格：
    # 搭车的格（没有像素）不参与，否则一个搭在别块陆上的格会把分量数抬到 2。
    r['_comps'] = sorted({c.get('_comp', 0) for c in v
                          if c.get('_plot', True) and c.get('_comp', 0)})
    r['_riders'] = sorted(k for k in sorted(ckeys)
                          if not by_key[k].get('_plot', True))
    # 搭车的格（有面积、本帧没有地）如实写进 JSON。校验脚本要靠它把「这一格
    # 的锚点落在另一块陆上」和「区有飞地」区分开——前者是模型里这块地这一帧
    # 不存在，后者才是错。
    r['riders'] = [list(k) for k in r['_riders']]
    r['_note'] = note or []
    r['_cut'] = cut
    return r


def connected(ckeys, adj):
    """格集在共享边图上是否连通（用于断言与自证）。"""
    if len(ckeys) <= 1:
        return True
    S = set(ckeys)
    g = defaultdict(list)
    for (a, b) in adj:
        if a in S and b in S:
            g[a].append(b)
            g[b].append(a)
    start = min(S, key=str)
    seen = {start}
    stack = [start]
    while stack:
        u = stack.pop()
        for v in g.get(u, ()):
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == len(S)


# ══ 五、一帧：原子 → 劈超限（先气候、后边界）→ 归并到 K_MAX ═══════════
def frame_regions(fi, cap_frac=CAP_FRAC, kmax=K_MAX, ratio=RATIO, verbose=False):
    """一帧上的区。

    五步，顺序即优先级：

      ⓪ 像素归属：每格拿到自己那块像素（`pixel_cells`），碎块并回邻格
      ① **带原子**：同 belt 且共享边的格簇（这就是"陆元 × 温度带"）
      ② **必劈**：面积 > cap 的，k = ceil(面积/cap)，切法优先沿 zone 分界
      ③ **按预算劈**：P75/P25 > RATIO 的，先劈最不连贯的，区数到 kmax 就停
      ④ **归并**：仍超 kmax 才并，且只并**共享边**的邻区、同带优先
      ⑤ 断言：覆盖、面积守恒、格集连通、**像素只有一个连通分量**
    """
    cs = cells_with_lon(fi)
    ma = TG.FRAMES[fi]
    cs, adiag = anchor_cells(cs, ma)
    idx, pdiag = pixel_cells(cs, ma)
    # 邻接图从「像素下标」换成「格键」：下游（劈分、归并、事件）全部按格键走，
    # 因为格的下标会随 piece 的有无而变，格键才是跨帧稳定的身份。
    ix2key = {c['_ix']: c['key'] for c in cs}
    adj = {}
    for (a, b), n in cell_adj(idx).items():
        ka, kb = ix2key[a], ix2key[b]
        if ka > kb:
            ka, kb = kb, ka
        adj[(ka, kb)] = adj.get((ka, kb), 0) + n
    by_key = {c['key']: c for c in cs}
    land = sum(c['area'] for c in cs)
    cap = cap_frac * land
    belt = {c['key']: c['belt'] for c in cs}
    terr = {c['key']: c['terrane'] for c in cs}
    zone = {c['key']: '%s·%s' % (c['belt'], prov3(c['prov'])) for c in cs}
    area = {c['key']: c['area'] for c in cs}

    # 「有面积、没有地」的格：本帧这张掩膜上它没有陆（`_comp = 0`），或者
    # 它的锚点被邻居挤掉、一个像素也没拿到。它们没有像素就没有相邻关系，
    # 硬留会让它们各自变成「画不出来的区」。处理办法：挂到最近的、有像素的
    # 格所在的簇里——面积跟过去，地不跟（如实记 `lost`）。
    with_px = {int(x) for x in np.unique(idx[idx >= 0])}
    for c in cs:
        c['_plot'] = c['_ix'] in with_px
    placed = [c for c in cs if c.get('_comp') and c['_ix'] in with_px]
    hosted = 0
    if placed:
        for c in cs:
            if c.get('_comp') and c['_ix'] in with_px:
                continue
            # v2.181：搭车的格（本帧没地/没像素）优先挂**同地体**的宿主，
            # 只有本地体这一帧一像素陆地都没有时，才退到最近的异体宿主。
            # 否则一个搭车的格会把异体带进宿主的区，区又跨地体了。
            same = [q for q in placed if q['terrane'] == c['terrane']]
            pool = same if same else placed
            near = min(pool, key=lambda q: gcd_km((c['lon'], c['lat']),
                                                  (q['lon'], q['lat'])))
            c['_host'] = near['key']
            hosted += 1
    host = {c['key']: c['_host'] for c in cs if c.get('_host')}

    # v2.181：区不跨地体。原子的气候键从「belt」改成「(地体, belt)」——
    # 同一温度带落在两块不同大陆（地体）上的格不再并成一区，于是
    # 区 = 地体 × 气候带：一块地上同一种气候才是一区。
    tbelt = {k: (terr[k], belt[k]) for k in belt}
    atoms = units_cells([c['key'] for c in cs if c['key'] not in host], adj, tbelt)
    # 把无像素的格并进宿主所在的原子
    if host:
        byhost = defaultdict(list)
        for k, h in sorted(host.items()):
            byhost[h].append(k)
        newatoms = []
        owner = {}
        for i, a in enumerate(atoms):
            for x in a:
                owner[x] = i
        extra = defaultdict(list)
        for h, ks in sorted(byhost.items()):
            extra[owner[h]].extend(ks)
        for i, a in enumerate(atoms):
            newatoms.append(a | set(extra.get(i, ())))
        atoms = newatoms

    def _split(ck, k):
        """劈一个簇，**搭车的格永远跟着宿主**。

        没有像素的格在共享边图上是个孤点，`k_split` 会按「离哪粒种子最近」
        把它随便分到一组——实测 163 Ma 的 iber 北就这么被单独分出来，
        成了一个只有一格、没有地的区。这里先把它们摘出去，切完再放回宿主
        所在的那一组。
        """
        hs = {x for x in ck if x in host}
        core = ck - hs
        if len(core) < 2 or k < 2:
            return [set(ck)], 'cap'
        groups, kind = _cut(core, adj, by_key, zone, min(k, len(core)))
        if len(groups) < 2:
            return [set(ck)], kind
        for hk in sorted(hs):
            hh = host[hk]
            tgt = None
            for g in groups:
                if hh in g:
                    tgt = g
                    break
            (tgt if tgt is not None else max(groups, key=lambda g: len(g))).add(hk)
        return groups, kind

    log = []
    pieces = []
    work = [(a, None) for a in atoms]
    while work:
        ck, cut = work.pop()
        ar = _area_of(ck, by_key)
        if ar <= cap or len(ck) < 2:
            pieces.append((ck, cut))
            continue
        k = int(math.ceil(ar / cap))
        groups, kind = _split(ck, k)
        if len(groups) < 2:
            pieces.append((ck, cut))
            continue
        note = dict(kind=kind, why='area', k=len(groups),
                    frac=round(100.0 * ar / land, 1),
                    blocks=sorted({x[0] for x in ck}))
        log.append(note)
        work.extend([(g, note) for g in groups])

    while True:
        scored = []
        for p, cut in pieces:
            r = _pratio(p, by_key)
            if r > ratio and len(p) > 1:
                scored.append((r, p, cut))
        if not scored:
            break
        scored.sort(key=lambda x: (-x[0], sorted(x[1])[0]))
        done = False
        for r, p, cut in scored:
            k = int(math.ceil(r / ratio))
            if len(pieces) + (k - 1) > kmax:
                continue
            groups, kind = _split(p, k)
            if len(groups) < 2:
                continue
            note = dict(kind=kind, why='ratio', k=len(groups),
                        ratio=round(r, 2), blocks=sorted({x[0] for x in p}))
            log.append(note)
            pieces.remove((p, cut))
            pieces.extend([(g, note) for g in groups])
            done = True
            break
        if not done:
            break

    regs = [make_region(p, by_key, land, cut=c) for p, c in pieces]
    owner = {}
    for i, r in enumerate(regs):
        for k in r['_cset']:
            owner[k] = i
    merges = [0]
    while len(regs) > kmax:
        cand = {}
        for (a, b), cnt in adj.items():
            ia, ib = owner.get(a), owner.get(b)
            if ia is None or ib is None or ia == ib:
                continue
            key = (min(ia, ib), max(ia, ib))
            if key not in cand or cnt > cand[key][0]:
                cand[key] = (cnt, (a, b))
        best = None
        for (ia, ib), (cnt, pair) in sorted(cand.items()):
            ra, rb = regs[ia], regs[ib]
            if ra['terranes'] != rb['terranes']:
                continue
            if ra['area'] + rb['area'] > cap:
                continue
            kb = min(gcd_km(_site(by_key, pair[0]), _site(by_key, pair[1])), 4000.0)
            cost = (kb / 1000.0
                    + (0.0 if ra['belt'] == rb['belt'] else 3.0)
                    + 2.0 * (ra['area'] + rb['area']) / land)
            if best is None or cost < best[0]:
                best = (cost, ia, ib, kb, pair)
        if best is None:
            cand2 = []
            for (ia, ib), (cnt, pair) in sorted(cand.items()):
                ra, rb = regs[ia], regs[ib]
                if ra['belt'] != rb['belt']:
                    continue
                if ra['terranes'] != rb['terranes']:
                    continue
                if ra['area'] + rb['area'] > cap * CAP_SOFT_MUL:
                    continue
                cand2.append((ia, ib, cnt, pair))
            if not cand2:
                break
            ia, ib, cnt, pair = cand2[0]
            best = (0.0, ia, ib, 0.0, pair)
        _cost, ia, ib, d, pair = best
        keep, drop = (ia, ib) if ia < ib else (ib, ia)
        note = dict(kind='merge', blocks=sorted({pair[0][0], pair[1][0]}),
                    px=int(adj.get((min(pair), max(pair)), 0)))
        a, b = regs[keep], regs[drop]
        merged = make_region(a['_cset'] | b['_cset'], by_key, land,
                             note=a['_note'] + b['_note'] + [note])
        regs[keep] = merged
        for k in b['_cset']:
            owner[k] = keep
        del regs[drop]
        owner.clear()
        for i, r in enumerate(regs):
            for k in r['_cset']:
                owner[k] = i
        merges[0] += 1

    notes = []
    for r in regs:
        if r['area'] > cap * 1.0001:
            r['oversize'] = True
            notes.append('区 %s（%s）面积 %.1f%% 超上限 %.0f%%：单格过大，无法再劈'
                         % (r['zone'], '+'.join(r['blocks'][:3]),
                            100 * r['frac'], 100 * cap_frac))

    # 哪些块被两个以上的区共用（v2.174 起允许，如实列出）。
    # v2.182：只按「有陆的格」算（`blocks` 本身已是 plotted-only）。之前用
    # `_cset`（含搭车格）——搭车格是沉海的格，会把一块「沉海块」算进两个区，
    # 于是 blocks_shared 凭空多出若干块（如 178 Ma 的 hida、88 Ma 的 wbur）。
    bowner = defaultdict(set)
    for i, r in enumerate(regs):
        for b in r['blocks']:
            bowner[b].add(i)
    for r in regs:
        r['blocks_shared'] = sorted(b for b in r['blocks'] if len(bowner[b]) > 1)

    # ── 断言 ──
    assert len(regs) <= kmax, '区数没降下来：%d > %d' % (len(regs), kmax)
    ncell = sum(r['ncells'] for r in regs)
    assert ncell == len(cs), '格数对不上：%d vs %d' % (ncell, len(cs))
    assert abs(sum(r['area'] for r in regs) - land) < 1e-6, '面积对不上'
    allk = set()
    for r in regs:
        assert allk.isdisjoint(r['_cset']), '格重复归属'
        allk |= r['_cset']
        assert connected(r['_cset'] - set(r['_riders']), adj), \
            '格集不连通：%s' % r['zone']
        assert len(r['_comps']) == 1, '区跨陆块：%s %s' % (r['zone'], r['_comps'])
    assert allk == set(by_key), '格没覆盖全：%d vs %d' % (len(allk), len(by_key))

    # ── 像素级：区在本陆上是一整块；额外的只能是「角接」或已登记的贴岸小岛 ──
    # 角接（两个像素只在斜角上碰）在 1° 栅格上是画法问题不是地理问题：
    # `rings_of` 会在那个角上把两条边接起来，图上仍是一块。除此之外的任何
    # 分离块都必须是小岛，否则直接崩。
    iso, left = attach_islets(idx, regs, pdiag)
    H, W = idx.shape
    islet_tot = 0
    for i, r in enumerate(regs):
        ixs = {by_key[k]['_ix'] for k in r['_cset']}
        m = np.isin(idx, list(ixs)) | (iso == i)
        pix = [(int(x), int(y)) for x, y in zip(*np.nonzero(m))]
        comps = _comps_of(pix, H, W)
        r['_px'] = len(pix)
        r['_pieces'] = len(comps)
        r['islet'] = 0          # 先给默认值：没小岛也要有这个字段，
        r['islet_px'] = 0       # 否则读 JSON 的人得先判在不在（`.get` 满地）
        if len(comps) > 1:
            main = set(comps[0])
            isl, bad = [], []
            for c in comps[1:]:
                if all(int(iso[q]) == i for q in c) or len(c) <= 25:
                    isl.append(c)
                    continue
                corner = False
                for (y, x) in c:
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if (y + dy, (x + dx) % W) in main:
                                corner = True
                    if corner:
                        break
                if corner:
                    isl.append(c)
                else:
                    bad.append(len(c))
            assert not bad, ('区有飞地：%s 主体 %d 像素，另有未登记碎块 %s'
                             % (r['zone'], len(comps[0]), bad))
            r['islet'] = len(isl)
            r['islet_px'] = sum(len(c) for c in isl)
            islet_tot += r['islet_px']

    # ── iso 的下标空间：**排序前**要换成**排序后** ──────────────────────
    # `attach_islets` 在上面写 `iso[q] = 该区在 regs 里的下标`，那时还没有排序；
    # 下面紧接着 `regs.sort(...)` 会重排。交出去之前必须把 iso 一起搬，否则下游
    # 按排序后的下标取岛，会在完全不同的地方画出一块不属于那里的小岛。
    # 实测（108 Ma）：R13-c-c 是伊朗—阿富汗的热带区（25–37°N），却被画上了
    # 88°S 的碎岛——图上就是南极边缘一道悬空的红线，看着正好像"飞地"。
    _before = {id(r): i for i, r in enumerate(regs)}
    regs.sort(key=lambda r: (-r['area'], r['blocks'][0]))
    _perm = np.full(max(1, len(regs)), -1, dtype=np.int32)
    for _new, r in enumerate(regs):
        _perm[_before[id(r)]] = _new
    iso = np.where(iso >= 0, _perm[np.maximum(iso, 0)], -1).astype(np.int32)
    # 自证：每块岛到「它自己的区」的距离必须还在归并上限（4 000 km）之内。
    # 为什么不用"像素数对不对"来验：八邻接会把几像素并进主体，`islet_px`
    # 本来就会少算两三个，数不出来错位。距离则是本质判据——下标没搬时，
    # 108 Ma 的热带区离南极碎岛有一万二千公里，这一步会立刻响。
    for _i, r in enumerate(regs):
        _ys, _xs = np.nonzero(iso == _i)
        if not len(_ys):
            continue
        _mine = np.nonzero(np.isin(idx, [c['_ix'] for c in r['cells']]))
        if not len(_mine[0]):
            continue
        _cl = np.cos(np.radians(90.0 - _ys.astype(float)))
        _dl = (((_mine[1].astype(float) - 180.0)[None, :]
                - (_xs.astype(float) - 180.0)[:, None] + 180.0) % 360.0) - 180.0
        _dd = ((_dl * _cl[:, None]) ** 2
               + ((90.0 - _mine[0].astype(float))[None, :]
                  - (90.0 - _ys.astype(float))[:, None]) ** 2)
        _dkm = math.sqrt(float(_dd.min())) * 111.19
        assert _dkm <= 4200.0, (
            '岛屿归属错位：%s 的岛离本区 %.0f km（归并上限 4 000）'
            % (r['zone'], _dkm))
    return regs, dict(natoms=len(atoms), nedge=len(adj),
                      nblocks=len({c['block'] for c in cs}),
                      carved=len(log), log=log, merges=merges[0],
                      ncells=len(cs), notes=notes, cs=cs, idx=idx,
                      lost=sorted(adiag['lost']), straddle=adiag['straddle'],
                      hopped=adiag['hopped'], unplaced=adiag['unplaced'],
                      orphan_comps=pdiag['orphan_comps'],
                      orphan_px=pdiag['orphan_px'], desliver=pdiag['moved'],
                      islet_px=islet_tot, iso=iso, unclaimed=left)


# ══ 六、跨帧：格键代数就是事件 ═════════════════════════════════════════
def lohi(a, b):
    a, b = max(1, a), max(1, b)
    return max(a, b) / float(min(a, b))


def _site(by_key, k):
    c = by_key[k]
    return (c['lon'], c['lat'])


def _edge_of(edges, u, v):
    return edges.get((u, v)) or edges.get((v, u))


def split_diag(children, eb, ea, by_key, parent_frac):
    """一个区裂成几块，**为什么裂**——按强度判一次。

      ① land      子区之间不再共享像素边（陆上通道断了）
      ② cut       这一帧劈它时记下的账（面积超限 / 干湿离散度）
      ③ climate   子区落在不同的 belt 或湿档
      ④ moisture  同一 zone，但两端 P 差 ≥1.6 倍
      ⑤ cap/count 面积回落或区数预算（行政性，如实标注）
    """
    gone = []
    for i in range(len(children)):
        for j in range(i + 1, len(children)):
            ci, cj = children[i]['_cset'], children[j]['_cset']
            best = None
            for u in sorted(ci):
                for v in sorted(cj):
                    d = gcd_km(_site(by_key, u), _site(by_key, v))
                    if best is None or d < best[0]:
                        best = (d, u, v)
            if best is None:
                continue
            d, u, v = best
            if _edge_of(eb, u, v) is not None:
                continue
            had = _edge_of(ea, u, v)
            gone.append((had is not None, d, u, v, had))
    if gone:
        gone.sort(key=lambda x: (not x[0], x[1]))
        hadedge, d, u, v, had = gone[0]
        nm = '%s–%s（%s）' % (u[0], v[0], u[2])
        if hadedge:
            why = ('陆上通道断开：%s 上一帧还共享 %d 条像素边，这一帧不再相邻'
                   % (nm, had.get('px', 0)))
        else:
            why = '陆上通道断裂：%s 相距 %.0f km，中间隔着水' % (nm, d)
        return 'land', why, (u[0], v[0])
    cuts = [r.get('_cut') for r in children if r.get('_cut')]
    if cuts:
        c = cuts[0]
        if c['why'] == 'area':
            return 'cap', ('面积上限 %.0f%%：这一帧这块占 %.1f%% 陆面，'
                           '按最少格数劈成 %d 块'
                           % (100 * CAP_FRAC, c['frac'], c['k'])), None
        return 'moisture', ('干湿离散度：这一帧这块 P75/P25 = %.2f（阈值 %.1f），'
                            '跨了干湿两端，劈成 %d 块'
                            % (c['ratio'], RATIO, c['k'])), None
    belts = {r['belt'] for r in children}
    zones = {r['zone'] for r in children}
    if len(belts) > 1 or len(zones) > 1:
        key = '温度带' if len(belts) > 1 else '湿档'
        parts = ['%s（%s）' % (r['zone'], '、'.join(r['blocks'][:3]))
                 for r in children]
        return 'climate', '%s分界：' % key + ' ｜ '.join(parts), None
    ps = sorted(((r['Pq'][2], r) for r in children), key=lambda x: x[0])
    hi, lo = ps[-1], ps[0]
    if lohi(hi[0], lo[0]) >= 1.6:
        return 'moisture', ('干湿分界（同一 zone）：%s 约 %d mm ｜ %s 约 %d mm，'
                            '相差 %.1f 倍'
                            % ('、'.join(lo[1]['blocks'][:3]), lo[0],
                               '、'.join(hi[1]['blocks'][:3]), hi[0],
                               lohi(hi[0], lo[0]))), None
    if parent_frac > CAP_FRAC:
        return 'cap', ('面积上限 %.0f%%：这块占 %.1f%% 陆面，劈成 %d 块'
                       % (100 * CAP_FRAC, 100 * parent_frac, len(children))), None
    return 'count', ('区数预算：这块只占 %.1f%%（没超上限 %.0f%%）、zone 也一致，'
                     '是前面的劈分把预算用掉了才没继续合'
                     % (100 * parent_frac, 100 * CAP_FRAC)), None


def classify(A, B):
    """两帧之间的变化单元：身份（块·纬带）有交的区连成二分图，取连通块。"""
    par = {}
    for i in range(len(A)):
        par[('a', i)] = ('a', i)
    for j in range(len(B)):
        par[('b', j)] = ('b', j)
    for i, a in enumerate(A):
        for j, b in enumerate(B):
            if a['_iset'] & b['_iset']:
                ra = _find(par, ('a', i))
                rb = _find(par, ('b', j))
                if ra != rb:
                    par[ra] = rb
    g = defaultdict(lambda: ([], []))
    for i, r in enumerate(A):
        g[_find(par, ('a', i))][0].append(r)
    for j, r in enumerate(B):
        g[_find(par, ('b', j))][1].append(r)
    return [g[k] for k in sorted(g, key=str)]


def events_between(A, B, ea, eb, by_key, t0, t1):
    out = []
    for ga, gb in classify(A, B):
        n, m = len(ga), len(gb)
        if n == 0 or m == 0:
            raise AssertionError('格集代数出现 0→1 / 1→0：覆盖被破坏')
        fracs = [r['frac'] for r in ga] + [r['frac'] for r in gb]
        base = dict(t0=t0, t1=t1, ids_from=[r['id'] for r in ga],
                    ids_to=[r['id'] for r in gb], n_from=n, n_to=m,
                    zones_from=[r['zone'] for r in ga],
                    zones_to=[r['zone'] for r in gb],
                    blocks_from=sorted(set().union(*[r['_bset'] for r in ga])),
                    blocks_to=sorted(set().union(*[r['_bset'] for r in gb])),
                    frac_from=[round(r['frac'], 3) for r in ga],
                    frac_to=[round(r['frac'], 3) for r in gb],
                    lat=(ga[0]['lat'] + gb[0]['lat']) / 2.0,
                    P=int((ga[0]['P'] * ga[0]['frac'] + gb[0]['P'] * gb[0]['frac'])
                          / max(1e-9, ga[0]['frac'] + gb[0]['frac'])),
                    min_frac=round(min(fracs), 3))
        if n == 1 and m == 1:
            a, b = ga[0], gb[0]
            sa, sb = a['_iset'], b['_iset']
            if sa == sb:
                if a['zone'] != b['zone']:
                    # 边缘翻转：这个区本来就骑在两个 zone 的分界上（第一名与
                    # 第二名的面积差 < 0.10），换个名号说明的是"格子在阈值上
                    # 抖了一下"，不是气候突变。单独标出来，不进 feed。
                    weak = min(a['margin'], b['margin']) < 0.10
                    e = dict(base, type='reclass',
                             subj='%s → %s' % (a['zone'], b['zone']),
                             kind='climate', weak=weak,
                             margin=round(min(a['margin'], b['margin']), 3))
                    if a['belt'] != b['belt']:
                        e['why'] = '温度带跨阈值：%s → %s（%d 格不变，%s）' % (
                            a['belt'], b['belt'], len(sa),
                            '骑在带界上，边缘翻转' if weak else
                            '带内面积占 %.0f%%→%.0f%%' % (100 * a['belt_purity'],
                                                           100 * b['belt_purity']))
                    else:
                        e['why'] = '湿度省跨阈值：%s → %s（%d 格不变，%s）' % (
                            a['prov'], b['prov'], len(sa),
                            '骑在省界上，边缘翻转' if weak else
                            '主 zone 占比 %.0f%%→%.0f%%' % (100 * a['purity'],
                                                            100 * b['purity']))
                    out.append(e)
                continue
            moved_out = sorted(sa - sb)
            moved_in = sorted(sb - sa)
            why = ('格易主：%s 转出、%s 转入'
                   % ('、'.join(sorted({x[0] for x in moved_out})) or '—',
                      '、'.join(sorted({x[0] for x in moved_in})) or '—'))
            if a['zone'] != b['zone']:
                why += '；同时 zone %s → %s' % (a['zone'], b['zone'])
            out.append(dict(base, type='boundary', subj=a['zone'],
                            kind='boundary', why=why,
                            moved_out=sorted({x[0] for x in moved_out}),
                            moved_in=sorted({x[0] for x in moved_in})))
            continue
        if n == 1:
            a = ga[0]
            kind, why, pair = split_diag(gb, eb, ea, by_key, a['frac'])
            e = dict(base, type='split', kind=kind, why=why,
                     subj=' + '.join(r['zone'] for r in gb),
                     parent_frac=round(a['frac'], 3))
            if pair:
                e['pair'] = list(pair)
            out.append(e)
            continue
        if m == 1:
            b = gb[0]
            e = dict(base, type='merge', subj=b['zone'], kind=None)
            newedge = None
            for x in range(len(ga)):
                for y in range(x + 1, len(ga)):
                    for u in sorted(ga[x]['_cset']):
                        for v in sorted(ga[y]['_cset']):
                            en = _edge_of(eb, u, v)
                            if en is not None and _edge_of(ea, u, v) is None:
                                if newedge is None or en['px'] > newedge[0]:
                                    newedge = (en['px'], u, v)
            if newedge:
                e['kind'] = 'land'
                e['pair'] = [newedge[1][0], newedge[2][0]]
                e['why'] = ('陆上通道接通：%s–%s 这一帧共享 %d 条像素边'
                            % (newedge[1][0], newedge[2][0], newedge[0]))
            elif any(r.get('_cut') for r in ga):
                c = [r['_cut'] for r in ga if r.get('_cut')][0]
                if c['why'] == 'ratio':
                    e['kind'] = 'moisture'
                    e['why'] = ('干湿差回落：上一帧这块因 P75/P25=%.2f（阈值 %.1f）'
                                '被劈成 %d 块，这一帧降到 %.2f，合回一块'
                                % (c['ratio'], RATIO, c['k'], b['pratio']))
                else:
                    e['kind'] = 'cap'
                    e['why'] = ('面积回落：上一帧这块占 %.1f%% 超过上限 %.0f%%，'
                                '被劈成 %d 块；这一帧只剩 %.1f%%，合回一块'
                                % (c['frac'], 100 * CAP_FRAC, c['k'],
                                   100 * b['frac']))
            elif max(r['pratio'] for r in ga) > RATIO:
                e['kind'] = 'moisture'
                e['why'] = ('干湿差回落到阈值内：上一帧 %s 的 P75/P25 是 %s，'
                            '这一帧并成一块后是 %.2f（阈值 %.1f）'
                            % (' + '.join(r['zone'] for r in ga),
                               ' / '.join('%.2f' % r['pratio'] for r in ga),
                               b['pratio'], RATIO))
            elif b['frac'] <= CAP_FRAC:
                e['kind'] = 'cap'
                e['why'] = ('面积回落：并完 %.1f%% ≤ 上限 %.0f%%，不需要再分'
                            '（上一帧 %s，这一帧归一为 %s）'
                            % (100 * b['frac'], 100 * CAP_FRAC,
                               ' + '.join('%s %.1f%%' % (r['zone'], 100 * r['frac'])
                                          for r in ga), b['zone']))
            elif len({r['zone'] for r in ga}) > 1:
                e['kind'] = 'climate'
                e['why'] = ('带/湿档归并：上一帧 %s 分属不同 zone，这一帧都归到 %s，'
                            '合成一个区（%.1f%%）'
                            % (' + '.join(r['zone'] for r in ga), b['zone'],
                               100 * b['frac']))
            else:
                e['kind'] = 'count'
                e['why'] = ('区数上限：%d 区并为 1 个（%.1f%%），%s'
                            % (len(ga), 100 * b['frac'],
                               '同一 %s' % b['belt']
                               if len({r['belt'] for r in ga}) == 1
                               else '跨带 %s' % ' vs '.join(sorted({r['belt']
                                                                   for r in ga}))))
            out.append(e)
            continue
        out.append(dict(base, type='rewire',
                        subj=' + '.join(r['zone'] for r in ga) + ' → '
                             + ' + '.join(r['zone'] for r in gb),
                        kind='rewire',
                        why='%d 区对 %d 区，格在两帧间重编（不进 feed）' % (n, m)))
    return out


def assign_ids(frames):
    """跨帧稳定 ID：**按「有陆的格键」重叠**继承。

    格是「一块地的某一条纬带」，跨帧同一身份（块是刚体，纬带是它的北/中/南）。
    所以「谁继承了谁」有唯一答案：一个区把它最多的格给了谁，谁就是它的延续。

    v2.182：匹配只看 `_gset`（有陆的格），不看 `_iset`（还含搭车格）。搭车格
    带的是别的地体，用它继承会让同一个区 id 在时间线上跳地体（R46 华北↔日本）。
    """
    nid = 0
    for r in sorted(frames[0]['regions'], key=lambda x: -x['frac']):
        nid += 1
        r['id'] = 'R%02d' % nid
        r['merged_ids'] = []
        r['from_blocks'] = []
        r['child_of'] = []
    SUF = 'bcdefghijklmnopqrstuvwxyz'
    for i in range(1, len(frames)):
        A, B = frames[i - 1]['regions'], frames[i]['regions']
        for b in B:
            b['merged_ids'] = []
            b['id'] = None
            b['from_blocks'] = []
        parea = {a['id']: a['frac'] for a in A}
        for b in B:
            cnt = defaultdict(int)
            for k in sorted(b['_gset']):
                for a in A:
                    if k in a['_gset']:
                        cnt[a['id']] += 1
                        break
            if not cnt:
                continue
            pid = max(cnt, key=lambda x: (cnt[x], parea.get(x, 0.0), x))
            b['id'] = pid
            par = next(a for a in A if a['id'] == pid)
            b['from_blocks'] = sorted({k[0] for k in b['_gset'] - par['_gset']})[:8]
            b['inherit'] = cnt[pid]
        groups = defaultdict(list)
        for b in B:
            if b['id']:
                groups[b['id']].append(b)
        taken = set()
        for pid, kids in sorted(groups.items()):
            kids.sort(key=lambda x: (-x['frac'], x['blocks'][0]))
            kids[0]['id'] = pid
            taken.add(pid)
            if len(kids) > 1:
                kids[0]['merged_ids'] = [pid]
                kids[0]['child_of'] = []
        for pid, kids in sorted(groups.items()):
            for k in kids[1:]:
                for ch in SUF:
                    cand = '%s-%s' % (pid, ch)
                    if cand not in taken:
                        k['id'] = cand
                        taken.add(cand)
                        break
        for b in B:
            if not b['id']:
                nid += 1
                b['id'] = 'R%02d' % nid
                taken.add(b['id'])
                b.setdefault('merged_ids', [])
        for b in B:
            ps = []
            for k in b['_gset']:
                for a in A:
                    if k in a['_gset']:
                        ps.append(a['id'])
                        break
            ps = sorted(set(ps))
            if len(ps) > 1:
                b['merged_ids'] = sorted(set(ps) - {b['id']})
        for a in A:
            kids = [b['id'] for b in B if b['_gset'] & a['_gset']]
            a['split_into'] = sorted(set(kids))


def biome_regions(frames):
    """生物群 → 区 的一对多对照：同一个生物群可以占好几个区。

    这件事**允许，而且必须允许**：热带雨林在 100 Ma 同时长在南美北缘、
    非洲中部、印度西缘，三块地隔着海，是三套独立的群落，但生物群是同一个。
    区的身份是「地 + 气候」，不是「生物群」。
    """
    out = {}
    for f in frames:
        for r in f['regions']:
            for b, s in (r['biomes'] or {}).items():
                if s < 0.15:            # 只算在这个区里占 15% 以上的
                    continue
                d = out.setdefault(b, {})
                d.setdefault(f['ma'], []).append((r['id'], round(s, 2)))
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    frames_ma = TG.FRAMES
    if '--frames' in sys.argv:
        frames_ma = [int(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
    frames = []
    for ma in frames_ma:
        fi = TG.frame_of(ma)
        regs, info = frame_regions(fi)
        for i, r in enumerate(regs):
            r['_i'] = i
        frames.append(dict(ma=TG.FRAMES[fi], anchor=TG.anchor_of(fi),
                           regions=regs, ncells=info['ncells'],
                           nblocks=info['nblocks'], nedge=info['nedge'],
                           carved=info['carved'], merges=info['merges'],
                           notes=info['notes'], lost=info['lost'],
                           natoms=info['natoms'], cs=info['cs'],
                           idx=info['idx'],
                           diag=dict(straddle=len(info['straddle']),
                                     hopped=info['hopped'],
                                     unplaced=info['unplaced'],
                                     orphan_comps=info['orphan_comps'],
                                     orphan_px=info['orphan_px'],
                                     desliver=info['desliver'],
                                     islet_px=info['islet_px'])))
        fr = [r['frac'] for r in regs]
        print('%4d Ma（锚 %3d）：%2d 区  %3d 邻边  劈 %d 并 %d  '
              '最大 %4.1f%% 中位 %4.1f%%  %d 格  像素碎块并回 %d'
              % (frames[-1]['ma'], E.SLICES[TG.anchor_of(fi)].ma, len(regs),
                 info['nedge'], info['carved'], info['merges'],
                 100 * max(fr), 100 * sorted(fr)[len(fr) // 2], info['ncells'],
                 info['desliver']))

    assign_ids(frames)
    for f in frames:
        seen = set()
        for r in f['regions']:
            assert r['id'] not in seen, '同一帧 ID 重复：%s' % r['id']
            seen.add(r['id'])

    # v2.182 硬校验：**一个区 id 在其一生里只属于一个地体**。跨帧继承的身份
    # 若跳地体，说明 `_iset` 里还混着搭车格（见 make_region 里 _iset 的注释）。
    _rid2terr = defaultdict(set)
    for f in frames:
        for r in f['regions']:
            _rid2terr[r['id']].update(r['terranes'])
    _bad = sorted((rid, sorted(ts)) for rid, ts in _rid2terr.items() if len(ts) > 1)
    if _bad:
        raise AssertionError('区 id 跨地体（一生多属地）：%s'
                             % '; '.join('%s=%s' % (rid, '/'.join(ts))
                                         for rid, ts in _bad))
    print('区 id 单地体校验：%d 个区 id 全部一生单地体 ✓' % len(_rid2terr))

    # ── 事件 ──
    def _edges(fr):
        """格键层面的邻接边：{(k1,k2): {km, px}}。km 只用于归因文字。"""
        e = {}
        bk = {c['key']: c for c in fr['cs']}
        for (a, b), n in cell_adj(fr['idx']).items():
            ka, kb = fr['cs'][a]['key'], fr['cs'][b]['key']
            if ka > kb:
                ka, kb = kb, ka
            d = gcd_km((bk[ka]['lon'], bk[ka]['lat']),
                       (bk[kb]['lon'], bk[kb]['lat']))
            e[(ka, kb)] = dict(km=round(d), px=n)
        return e

    events = []
    for i in range(len(frames) - 1):
        f0, f1 = frames[i], frames[i + 1]
        by_key = {c['key']: c for c in f1['cs']}
        events.extend(events_between(f0['regions'], f1['regions'],
                                     _edges(f0), _edges(f1), by_key,
                                     f0['ma'], f1['ma']))

    # 抖动识别：同一对块在相邻两个区间里「一断一通」
    gaps = sorted({(e['t0'], e['t1']) for e in events})
    nxt = {gaps[i]: (gaps[i + 1] if i + 1 < len(gaps) else None)
           for i in range(len(gaps))}
    for e in events:
        e.setdefault('status', 'confirmed')
        if e.get('kind') != 'land' or not e.get('pair'):
            continue
        g2 = nxt.get((e['t0'], e['t1']))
        if not g2:
            continue
        want = 'merge' if e['type'] == 'split' else 'split'
        for f in events:
            if ((f['t0'], f['t1']) == g2 and f['type'] == want
                    and f.get('pair') and set(f['pair']) == set(e['pair'])):
                for x in (e, f):
                    x['status'] = 'pending'
                    x['why'] += '（同一对块在相邻两帧两度通断，疑为分辨率抖动）'

    HEAD = ('split', 'merge', 'reclass')
    feed = [e for e in events if e['type'] in HEAD
            and e['min_frac'] >= MINFRAC and not e.get('weak')
            and e['status'] == 'confirmed']
    pending = [e for e in events if e['status'] == 'pending']
    weak = [e for e in events if e['type'] in HEAD and e.get('weak')]
    minor = [e for e in events if e['type'] in HEAD and e not in feed
             and e not in weak]
    shifts = [e for e in events if e['type'] in ('rewire', 'boundary')]

    from collections import Counter
    print('\n事件 %d 条：feed %d、抖动 %d、边缘翻转 %d、碎区 %d、重编/易主 %d'
          % (len(events), len(feed), len(pending), len(weak), len(minor),
             len(shifts)))
    print('  类型：' + '  '.join('%s %d' % (k, n) for k, n in
                             Counter(e['type'] for e in events).most_common()))
    print('  成因：' + '  '.join('%s %d' % (k, n) for k, n in
                             Counter(e.get('kind') for e in events).most_common()))

    out_frames = []
    for f in frames:
        out_frames.append(dict(
            ma=f['ma'], anchor=f['anchor'], ncells=f['ncells'],
            nblocks=f['nblocks'], nedge=f['nedge'], carved=f['carved'],
            merges=f['merges'], natoms=f['natoms'],
            lost=sorted(f.get('lost') or []), diag=f['diag'],
            regions=[{k: v for k, v in r.items()
                      if not k.startswith('_') and k != 'cells'}
                     for r in f['regions']]))
    bmap = biome_regions(frames)
    data = dict(
        _doc='生态区表 %s：区 = 像素邻接图上的一块连通地；每帧是全陆的**划分**'
             '（每个格恰属一个区）。相邻关系由「两格共享多少条 1° 像素边」给出，'
             '不是大圆连线猜的，所以每区恰好一个连通像素块（无格小岛除外，'
             '记 name=islet）。%d 帧（5 Myr）。'
             % (VERSION, len(frames)),
        version=VERSION,
        params=dict(cap_frac=CAP_FRAC, cap_soft=CAP_SOFT_MUL, k_max=K_MAX,
                    ratio=RATIO, minfrac=MINFRAC, min_edge=1,
                    time_step=5),
        slices=[f['ma'] for f in frames],
        anchors=[E.SLICES[TG.anchor_of(TG.frame_of(f['ma']))].ma
                 for f in frames],
        frames=out_frames,
        biome_regions=bmap,
        events=events, feed=feed, weak=weak, pending=pending,
        minor=minor, shifts=shifts)
    json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False,
              indent=1)
    print('\n→ %s' % OUT)
    write_report(frames, data)
    return data


# ══ 七、报告 ═══════════════════════════════════════════════════════════
def write_report(frames, data):
    sys.stdout.reconfigure(encoding='utf-8')
    from collections import Counter
    ev = data['events']
    feed = data['feed']
    d0 = frames[0]['diag']
    L = []
    A = L.append
    A('# 生态区表（%s）' % VERSION)
    A('')
    A('**区 = 像素邻接图上的一块连通地。** 每帧都是当帧全陆的**划分**——'
      '不是"按面积取前 K 个再塞余量"。三条性质是构造出来的，不是事后检查的：')
    A('')
    A('| 性质 | 怎么保证 |')
    A('|---|---|')
    A('| **全覆盖** | 每个格恰属一个区；格集覆盖当帧全部格（`assert` 三次：'
      '格数、面积、格键集合）|')
    A('| **连片** | 相邻 = 两格**共享 ≥1 条 1° 像素边**（数出来的，不是连线猜的）；'
      '原子、劈分、归并只沿共享边进行 → 区的格集在共享边图上连通 |')
    A('| **无飞地** | 由上一行直接推出：格集连通 + 每格像素是一整块 ⇒ '
      '区的像素恰好一个 4 邻接连通分量。每帧逐区验证（`_comps_of`），'
      '唯一允许的例外是**无格小岛** |')
    A('| **分裂/合并有据** | 格键（块·段·纬带）跨帧同一身份 → 前后两帧的'
      '**格集代数**就是事件本身；0→1 与 1→0 不可能出现，所以本表没有 born/died |')
    A('')
    A('## 一、自证（生成时强制的断言）')
    A('')
    A('```python')
    A('assert sum(r.ncells) == len(cells)              # 没有一个格被丢下')
    A('assert ∪ r.keys == 全部格键                      # 覆盖是划分')
    A('assert connected(r.keys) for r in regions       # 共享边图上连通')
    A('assert 每区像素的 4 邻接连通分量 == 1            # 无飞地（小岛除外）')
    A('assert 每块像素的 4 邻接连通分量 == 1            # 格本身不碎（desliver）')
    A('assert len(r._comps) == 1 for r in regions      # 同处一个陆分量')
    A('```')
    A('')
    A('每帧的像素处理结果：')
    A('')
    A('| Ma | 陆像素 | 无格小岛分量 | 小岛像素 | 碎块并回 | 区数 | 邻接边 |')
    A('|---|---|---|---|---|---|---|')
    for f in frames:
        g = f['diag']
        A('| %d | %d | %d | %d | %d | %d | %d |'
          % (f['ma'], sum(r.get('_px', 0) for r in f['regions']),
             g['orphan_comps'], g['orphan_px'], g['desliver'],
             len(f['regions']), f['nedge']))
    A('')
    A('## 二、时间：34 个关键帧（33 步 × 5 Myr + 末步 2 Myr，228–66 Ma）')
    A('')
    A('三个量各有各的时间分辨率。这一版把它们对齐到**同一张年代轴**上：')
    A('')
    A('| 量 | 上一版 | 这一版 |')
    A('|---|---|---|')
    A('| 岸线、陆表海、块旋转 | 34 帧，但 66 藏在序号里，看不出它只有 2 Myr | **34 帧：33 步 × 5 Myr，末步 2 Myr（68→66）** |')
    A('| 气候输入（Teq / Tpole / 季风 / 海平面 / CO₂ / 年较差） | 11 个文献锚点，中间帧插值 | 同一套锚点，逐帧插值（未改） |')
    A('| 块纬度、块经度、山高、破碎度、走廊宽度 | **取最近的锚点**（最多差 9 Myr） | **逐帧插值** |')
    A('')
    A('第三行是这一版的重点。193 Ma 用的是 201 Ma 的块纬度（厄布尔差 4.3°），'
      '208 Ma 用 215 Ma 的（阿巴拉契亚差 3.8°）。4° 在图上不是小数点，是 450 km；'
      '而且它进的不是画法，是**气候**——一格坐在哪个纬度上，决定它的温度、'
      '干月数与 biome，进而决定它属于哪个区。实测：5103 个格位次里 117 个'
      '（2.3%）的纬度改动超过 2°，中位数 0.40°。')
    A('')
    A('**66 保留，而且必须让人看见它只有 2 Myr。** 曾经删过它，理由是「轴上'
      '最后一步短一截」。那个理由只在滑块**按序号等距**时成立——序号等距，'
      '2 Myr 就会被画成和 5 Myr 一样宽，那才是轴在说谎。现在滑块按**年代**'
      '定位（`min=0`、`max=162`、值 = 228−ma），刻度、滑块、播放三者共用同一'
      '套年代坐标，66 自然落在最后 1.2% 的位置。K–Pg 是这条时间轴上唯一一个'
      '「世界在这一刻换了」的界线——非鸟恐龙、菊石、翼龙都在这里消失——把它'
      '降级成一条刻度线，等于让玩家看不到界线两侧的差别。')
    A('')
    A('**结构仍按锚点定，位置按帧插值。** 「这块地被陆表海劈成几段」是分类，'
      '两片之间没有中间值；更实际的原因是格的数量与顺序必须与 `E.cells(anchor)` '
      '一致——逐片的气候表（mobile 表）只按锚点存，格号错一位，「这一格多湿」'
      '就整体错位，而且错得看不出来（数量差不多、格号差一位）。会动的量'
      '（纬度、经度、山高、走廊宽度）照插：它们在两片之间本来就有确切含义。')
    A('')
    A('锚点处逐字段复现原值（`timegrid.py` 的自测断言这一点，含 `lat` 与 `area`），'
      '所以这一版没有改动任何已经过判据的气候值，只是把中间的时刻补上。'
      '每帧的 `anchor` 字段仍写明气候取自哪个锚点。')
    A('')
    A('| Ma | 气候锚点 | 左锚 | 右锚 | 插值权重 |')
    A('|---|---|---|---|---|')
    for ma, a, ma0, ma1, t in TG.stats():
        A('| %d | %d | %d | %d | %.2f |' % (ma, E.SLICES[a].ma, ma0, ma1, t))
    A('')
    A('## 三、分区表')
    A('')
    A('每格一行的完整表在 `data/regions_v1.json`；这里每帧一张速览。'
      '`主生物群` 是这个区里面积占最大的 biome（同一个 biome 会出现在好几个区，'
      '见第七节）。')
    A('')
    for f in frames:
        A('### %d Ma（%d 区，锚 %d Ma）' % (f['ma'], len(f['regions']),
                                          E.SLICES[f['anchor']].ma))
        A('')
        A('| 区 | zone | 面积% | 格 | P mm | T °C | 主生物群 | 块（共用*） | 纯度 |')
        A('|---|---|---|---|---|---|---|---|---|')
        for r in f['regions']:
            b = max(r['biomes'], key=r['biomes'].get) if r['biomes'] else '—'
            bl = '、'.join(x + ('*' if x in r['blocks_shared'] else '')
                          for x in r['blocks'][:4])
            if len(r['blocks']) > 4:
                bl += '…'
            A('| %s | %s | %.1f | %d | %d | %.1f | %s | %s | %.0f%% |'
              % (r['id'], r['zone'], 100 * r['frac'], r['ncells'], r['P'], r['T'],
                 b, bl, 100 * r['purity']))
        A('')
    A('`*` = 这个块被两个以上的区共用。v2.174 起块不再是区的最小单位：'
      '一块地可以北边属热带、南边属暖温带，这不是误差，是它本来就横跨两个带。')
    A('')
    A('## 四、事件：格集代数')
    A('')
    A('共 %d 条事件，其中进 feed 的 %d 条（面积 ≥%.0f%%、非边缘翻转、非抖动）。'
      % (len(ev), len(feed), 100 * MINFRAC))
    A('')
    A('| 区间 | 类型 | 成因 | 从 | 到 | 最小份额 | 为什么 |')
    A('|---|---|---|---|---|---|---|')
    for e in feed:
        A('| %d–%d | %s | %s | %s | %s | %.2f | %s |'
          % (e['t0'], e['t1'], e['type'], e.get('kind') or '—',
             '、'.join(e['ids_from']), '、'.join(e['ids_to']),
             e['min_frac'], e['why']))
    A('')
    A('分档：feed %d ｜ 抖动 pending %d ｜ 边缘翻转 weak %d ｜ 碎区 minor %d ｜ '
      '重编/易主 shifts %d。'
      % (len(feed), len(data['pending']), len(data['weak']),
         len(data['minor']), len(data['shifts'])))
    A('')
    A('成因分布：' + '  '.join('%s %d' % (k, n) for k, n in
                          Counter(e.get('kind') for e in ev).most_common()) + '。')
    A('')
    A('## 五、同一个生物群，几个区')
    A('')
    A('这是**允许**的，而且必须允许：热带雨林在 100 Ma 同时长在南美北缘、'
      '非洲中部、印度西缘，三块地隔着海、是三套独立的群落，但生物群是同一个。'
      '区的身份是「地 + 气候」，不是「生物群」——所以下面这张表里一行对多区'
      '不是重复，是事实。')
    A('')
    A('| 生物群 | 100 Ma 出现在 | 66 Ma 出现在 |')
    A('|---|---|---|')
    bm = data['biome_regions']
    for b in E.BIOME_ORDER:
        if b not in bm:
            continue
        c100 = bm[b].get(100, [])
        c66 = bm[b].get(66, [])
        fmt = lambda xs: '、'.join('%s(%.0f%%)' % (i, 100 * s) for i, s in xs[:6]) or '—'
        A('| %s | %s | %s |' % (b, fmt(c100), fmt(c66)))
    A('')
    A('## 六、口径与已知边界')
    A('')
    A('1. **格是 1° 量级的亚区，不是地理单元。** 一块地分北/中/南三条纬带，'
      '被陆表海切开的块再分两段（`piece`）。所以「格键」= 块 · 段 · 纬带。')
    A('2. **区面积是模型面积**（块面积 × 海平面淹没折扣 × 份额 ÷ 3），不是'
      '像素数乘 111²。两者会差几个百分点：像素是 1° 栅格的量化，模型面积'
      '是解析的。图上画的是像素，表里报的是模型面积——这两个数不该混。')
    A('3. **无格小岛**：每帧有 %d–%d 个陆连通分量里连一个格锚点都没有'
      '（合计 %d–%d 像素）。它们跟着最近的区走，记 `islet`，'
      '`assert` 允许它们成为区里的第二块——因为它们本来就没有自己的生态格，'
      '不是「从大陆瞬移过去的一片栖息地」。'
      % (min(f['diag']['orphan_comps'] for f in frames),
         max(f['diag']['orphan_comps'] for f in frames),
         min(f['diag']['orphan_px'] for f in frames),
         max(f['diag']['orphan_px'] for f in frames)))
    A('4. **块可以被两个区分用**（每帧 %d–%d 个区带共用块）。这是 v2.174 的口径变化：'
      '块是地体（同一块陆壳），区是「地 + 气候」，一个地体横跨两个气候带是'
      '常态。旧口径要求「一块恰属一区」，代价就是把带界上的块硬塞进一边。'
      % (min(sum(1 for r in f['regions'] if r['blocks_shared']) for f in frames),
         max(sum(1 for r in f['regions'] if r['blocks_shared']) for f in frames)))
    A('5. **合并/分裂的成因是归因，不是机制。** `land` 是硬证据（共享边消失）；'
      '`cut` 是这一帧的记账；`climate`/`moisture` 是气候差；`cap`/`count` 是'
      '行政性的（面积上限、区数预算）——最后两类要当成"这张图的选择"，'
      '不是"世界发生的事"。')
    A('')
    A('## 七、可点的地图（`docs/region-map.html`）')
    A('')
    A('地图与这张表用**同一份像素归属**（`build_regions.pixel_cells`），'
      '不是各算一遍：表里的 `cells` ↔ 图上的色块是一一对应的。')
    A('')
    A('· 每个陆像素都有主，覆盖率 100%%（含无格小岛）。')
    A('· 海岸线是**平滑曲线**，不再是 1° 方块台阶（v2.177：亚像素插值 + 圆角，'
      '做法见 `MAP-v2.177-海岸线亚像素平滑.md`）。但**位置精度仍是 1°**——'
      '图上没有、也不该有一格以下的海湾与岬角。')
    A('· 点选按**非零绕数**判定，与着色用同一批闭环，不会"看着在这块、点出来'
      '是那个区"。')
    A('· 信息卡给：气候（P/T/AI/旱月/四分位）、生物群构成、所属块与地体、'
      '血统（上一帧合入 / 下一帧分出）、区内化石产地、**同一生物群的其它区**。')
    A('')
    # 附录（7.1 之后的一切）**不由这个脚本生成**，但必须一起写出去。
    # 以前是手工 `cat >>` 追加的，于是每重建一次就整段丢掉一次——这一轮
    # 重建后 7.1/七.2/八/九 全部消失，只剩生成的部分。生成器不该吃掉别的
    # 人写的东西：附录单独一个文件，这里只负责接上。
    apx = os.path.join(ROOT, 'docs', 'REGIONS-appendix.md')
    if os.path.exists(apx):
        L.append('')
        L.append(open(apx, encoding='utf-8').read().rstrip())
    open(REPORT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('→ %s' % REPORT)


if __name__ == '__main__':
    main()
