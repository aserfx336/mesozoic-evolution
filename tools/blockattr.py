# -*- coding: utf-8 -*-
"""块归属：这个化石到底落在**哪块地**上，与文献说的地体是否一致。

为什么它和「是不是陆」是两件事
──────────────────────────────
v2.162 之前只问「这一格是不是陆」。一个产地落在**另一块地**上（比如一个
劳亚的化石落到了冈瓦纳的碎块上），只要那块地也是陆，就判对——可那在图上
就是「这个生物群出现在一个它不该在的大陆上」，比落水更荒谬。

v2.163 加了连通分量，问「是不是同一块陆」。这挡住了孤岛，但挡不住
「落在一块**相邻但不同**的陆块上」——泛大陆内部本来就是连着的。

所以这一层问的是：**离它最近的那块地，是不是它自己那块。**

三条判法，按可靠性排
────────────────────
1. **最近块**（主判据）。把 50 个块在这一帧的图上位置算出来，量产地到每个
   块的大圆距离，取最近的。若最近的块与文献提示**同地体**，直接算过——
   地体内部各块只是同一块大陆上的分区，差 300 km 不是错。
2. **跨地体比较**。若最近的块属于别的地体，就比较「到自己的距离」与
   「到最近跨地体块的距离」：差 ≤ `MARGIN_KM` 算过。理由：块的参考点是
   一个点，一个地体在图上跨 2 000 km，参考点选在东头还是西头能差出
   500 km——这不是地理位置错，是「点代表面」的固有误差。
3. **现代板块号**（只作注记，不判）。用 Matthews2016 的现代板块多边形问
   这个现代坐标落在几号板，再看哪些块的采样点也在这个板上。它给的是
   「这个产地在地质上属于哪块」，与旋转无关，所以**不会**因为模型算错而
   变——正因如此它不能当判据（英国落 315 号板、我们给 `cent` 的采样点在
   欧洲大陆，地理没错却会判不符）。它只用来标「我们的块表覆盖到这块板了吗」。

两个真实的缺陷是这一层挖出来的
──────────────────────────────
* **准噶尔（jung）没有采样点**。50 块里唯一一块 PTS 为空，经纬都走兜底，
  228 Ma 被放到 19.3°E/45°N（欧洲），168/152 Ma 到 72–74°E，而石树沟自己
  的点落在 96–107°E——差 1 700–1 800 km。补三点后归位到 50–520 km。
* **块表没有哈萨克块**。卡拉套（70°E/43.7°N）与费尔干纳（71.5°E/40.5°N）
  在中亚西部，我们 50 块里最近的是塔里木北（tar_n），文献提示写的是
  `tuh`（吐哈，89°E）——那是个错标，但也说明块表在这一带是空的。

用法：
    python tools/blockattr.py            # 打一张归属核对表
    from blockattr import attribute      # 判据里调用
"""

import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import world_model as G            # noqa: E402
import geocoord as C               # noqa: E402

MARGIN_KM = 400.0        # 「到自己」比「到最近跨地体块」允许多出来的距离
T = [s.ma for s in G.SLICES]
TERRANE_OF = {b[0]: t for t, bs in G.BLOCKS.items() for b in bs}
TERRANE_ZH = {t[0]: t[1] for t in G.TERRANES}

_POS = None
_LON = None


def si_of(ma):
    """最近的气候切片下标（块表只有 11 片）。"""
    return min(range(len(T)), key=lambda i: abs(T[i] - ma))


def positions():
    """{bid: [(lon, lat)] * 11}，块在每一片的图上位置。只算一次。"""
    global _POS, _LON
    if _POS is not None:
        return _POS
    _LON = C.block_lon()
    out = {}
    for tid, bs in G.BLOCKS.items():
        for b in bs:
            bid = b[0]
            lo = _LON.get(bid, [None] * len(T))
            out[bid] = [(lo[i], G.block_lat(tid, bid, i)) for i in range(len(T))]
    _POS = out
    return out


def km(a, b):
    """大圆距离（km）。"""
    if a is None or b is None or a[0] is None or b[0] is None:
        return None
    lo1, la1 = math.radians(a[0]), math.radians(a[1])
    lo2, la2 = math.radians(b[0]), math.radians(b[1])
    h = (math.sin((la2 - la1) / 2) ** 2
         + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)
    return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(h)))


def attribute(ma, plon, plat, hint):
    """判这个点在 `ma` 这一刻落在哪块地上。

    返回 dict：
      own  / own_km   最近的**提示内**块
      near / near_km  最近的块（不限提示）——「它实际落在哪块地上」
      xt   / xt_km    最近的**跨地体**块
      same_terr       最近块是否与提示同地体
      ok / why        判定；hint 为空时 ok=None
    """
    pos = positions()
    if not hint:
        # 没有块提示就不判，但**仍然**报它落在哪块地附近——那是注记，
        # 让人看得见「库缺这一条」，而不是让它从表里消失。
        si0 = si_of(ma)
        near, near_km = None, None
        for bid, seq in pos.items():
            d = km((plon, plat), seq[si0])
            if d is not None and (near_km is None or d < near_km):
                near, near_km = bid, d
        return dict(own=None, own_km=None, near=near, near_km=near_km,
                    xt=None, xt_km=None, same_terr=None, ok=None,
                    why='没有块提示')
    si = si_of(ma)
    p = (plon, plat)
    hterr = {TERRANE_OF.get(b) for b in hint}
    own = own_km = None
    near = near_km = None
    xt = xt_km = None
    for bid, seq in pos.items():
        d = km(p, seq[si])
        if d is None:
            continue
        if near_km is None or d < near_km:
            near, near_km = bid, d
        if bid in hint:
            if own_km is None or d < own_km:
                own, own_km = bid, d
        elif TERRANE_OF.get(bid) not in hterr:
            if xt_km is None or d < xt_km:
                xt, xt_km = bid, d
    same_terr = (near is not None and TERRANE_OF.get(near) in hterr)
    if same_terr:
        return dict(own=own, own_km=own_km, near=near, near_km=near_km,
                    xt=xt, xt_km=xt_km, same_terr=True, ok=True,
                    why='最近块 %s 与提示同地体' % near)
    if own is None or xt is None:
        return dict(own=own, own_km=own_km, near=near, near_km=near_km,
                    xt=xt, xt_km=xt_km, same_terr=False, ok=None,
                    why='缺块位置，无法比较')
    ok = own_km <= xt_km + MARGIN_KM
    return dict(own=own, own_km=own_km, near=near, near_km=near_km,
                xt=xt, xt_km=xt_km, same_terr=False, ok=bool(ok),
                why=('%s %.0f km，比跨地体的 %s %.0f km %s %.0f'
                     % (own, own_km, xt, xt_km,
                        '近' if ok else '远', abs(own_km - xt_km))))


# ── 现代板块号（只作注记）──────────────────────────────────────────────
_PART = None
_BP = None


def _partition():
    global _PART
    if _PART is None:
        import pygplates
        import compare_models as CM
        _rot, _PART = CM.load('Matthews16', 'matthews2016')
        _ = pygplates
    return _PART


def plate_of(lon, lat):
    """现代坐标落在 Matthews2016 的几号板。"""
    import pygplates
    r = _partition().partition_point(pygplates.PointOnSphere(lat, lon))
    return r.get_feature().get_reconstruction_plate_id() if r else None


def block_plates():
    """{bid: set(pid)}：每块的采样点落在哪些板上。"""
    global _BP
    if _BP is not None:
        return _BP
    import reanchor as R
    out = {}
    for tid, bs in G.BLOCKS.items():
        for b in bs:
            pts = R.PTS.get(b[0]) or []
            out[b[0]] = {plate_of(lo, la) for lo, la in pts} - {None}
    _BP = out
    return out


def home(lon, lat):
    """这个现代坐标所在的板，以及哪些块也在这块板上。"""
    p = plate_of(lon, lat)
    if p is None:
        return None, []
    return p, sorted(b for b, s in block_plates().items() if p in s)


def selftest(n=60, seed=7):
    """负对照：把块提示**故意改错**，看判据抓不抓得到。

    一条判据说「全过」的时候，必须先证明它不是什么都判过。做法：随机挑
    产地，把提示换成一个**跨地体**的块（随机），再判一次。若判据有效，
    这些被改过的应当几乎全被判出不符；抓不到的就说明这一步是空的。

    同时报「正向」：原提示下判过的比例。两个数一起看才有意义——
    正向低说明地图有问题，负对照低说明**尺子是坏的**。
    """
    import random
    rnd = random.Random(seed)
    lit = json.load(open(os.path.join(ROOT, 'data', 'lit_db_v2.json'),
                         encoding='utf-8'))
    import mapcoord as MC
    pool = [b for b in TERRANE_OF]
    items = [it for it in lit['items']
             if it['kind'] == 'biota' and it.get('ref') and it.get('blocks')]
    rnd.shuffle(items)
    pos_hit = pos_n = neg_hit = neg_n = 0
    misses = []
    for it in items[:n]:
        ma = it['ma'][0]
        q = MC.to_map(it['ref'][0], it['ref'][1], float(ma))
        if q[0] is None:
            continue
        base = attribute(ma, q[0], q[1], it['blocks'])
        if base['ok'] is None:
            continue
        pos_n += 1
        pos_hit += bool(base['ok'])
        # 换一个跨地体的块
        hterr = {TERRANE_OF.get(b) for b in it['blocks']}
        cand = [b for b in pool if TERRANE_OF.get(b) not in hterr]
        wrong = rnd.choice(cand)
        r = attribute(ma, q[0], q[1], [wrong])
        if r['ok'] is None:
            continue
        neg_n += 1
        if not r['ok']:
            neg_hit += 1
        else:
            misses.append((it['zh'], it['blocks'], wrong,
                           r['own_km'], r['xt_km']))
    print('负对照（%d 组抽样）：' % n)
    print('  正向：原提示判过的 %d/%d（%.0f%%）'
          % (pos_hit, pos_n, 100.0 * pos_hit / max(1, pos_n)))
    print('  改错：被判出不符的 %d/%d（%.0f%%）'
          % (neg_hit, neg_n, 100.0 * neg_hit / max(1, neg_n)))
    if misses:
        print('  抓不到的（按设计会漏，都是相邻块）：')
        for z in misses[:8]:
            print('    %-20s 真 %-5s 假 %-5s  假块 %s km / 最近跨地体 %s km'
                  % (z[0][:18], '/'.join(z[1]), z[2], z[3], z[4]))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(os.path.join(ROOT, 'data', 'lit_db_v2.json'),
                         encoding='utf-8'))
    import mapcoord as MC
    bt = [it for it in lit['items']
          if it['kind'] == 'biota' and it.get('ref')]
    print('产地 %d 组（有 ref）' % len(bt))
    rows = []
    for it in bt:
        hint = it.get('blocks') or []
        a, b = it['ma']
        for ma in sorted({a, b}):
            q = MC.to_map(it['ref'][0], it['ref'][1], float(ma))
            if q[0] is None:
                continue
            r = attribute(ma, q[0], q[1], hint)
            r.update(id=it['id'], zh=it['zh'], ma=ma, hint=hint,
                     lon=round(q[0], 1), lat=round(q[1], 1))
            rows.append(r)
    judged = [r for r in rows if r['ok'] is not None]
    bad = [r for r in judged if not r['ok']]
    nohint = [r for r in rows if r['ok'] is None]
    print('可判 %d 条（%d 组）；不符 %d 条（%d 组）；无提示 %d 条（%d 组）'
          % (len(judged), len({r['id'] for r in judged}), len(bad),
             len({r['id'] for r in bad}), len(nohint),
             len({r['id'] for r in nohint})))
    if bad:
        print('\n落在别的地体上：')
        for r in sorted(bad, key=lambda x: -(x['own_km'] or 0)):
            print('  %-24s %3d Ma  落在 %-6s 附近（%5.0f km）——自己 %-6s %5.0f km'
                  % (r['zh'][:22], r['ma'], r['near'], r['near_km'] or 0,
                     r['own'], r['own_km'] or 0))
    if '--selftest' in sys.argv:
        print()
        selftest()
    if nohint:
        print('\n库缺块提示（不判，只报它落在哪）：%d 组'
              % len({r['id'] for r in nohint}))
        for r in nohint[:12]:
            print('  %-24s → 最近块 %s' % (r['zh'][:22], r['near']))


if __name__ == '__main__':
    main()
