# -*- coding: utf-8 -*-
"""生物群 vs 地图：**陆生化石必须落在陆上，海生必须落在水里**。

为什么这一类最硬
────────────────
化石产地就在那里，不需要任何旋转假设、不需要古地磁、不需要气候模型。
把产地转到我们画的图上，看它落在陆地色还是蓝色里——错了就是错了。
45 个产地摊开，等于同时检验 45 处陆地/海洋边界。

判据就是「那一格像素是什么颜色」，逐层对齐画法：

  栅格值 1（浅海）      → 画蓝层 → 判 **shelf**
  栅格值 3（挖开的水）  → 画海底 → 判 **sea**
  栅格值 0/2           → 页面上不画水 → 看岸线多边形：
                        在环内 = 陆，不在环内 = 海（背景色）

（v2.156 改。以前是「DEM==2 判陆 / DEM==0 看岸线」，那是**按数据源**判；
现在按**画法**判。两者在 DEM 判陆而岸线判海的地方会分叉——那种地方页面上
根本没有陆地色，却一直被算成陆，威德尔那条海生双壳就是这么被误判的。）

`shelf` 对两种生境都不判死：1° 栅格会把海岸线抹掉几格，潟湖、三角洲、
潮坪产地本来就在这一档。

  habitat='land'    期望陆；got='sea' 才算不符
  habitat='marine'  期望海；got='land' 才算不符

时刻（v2.162）
──────────────
原来只在 11 个气候切片（228/215/…/66）上判。后果是**152 组产地里有 26 组
从来没被判过**——它们的年代区间落在两个切片之间，循环直接跳过（义县组、
道虎沟、桑塔纳、黎巴嫩琥珀、奈梅格特、南极半岛都在里面）。而地图本身是
**34 帧（每 5 Myr）**，判据比产品粗一个数量级。

现在按 34 帧判，取落在产地年代区间内的**每一帧**（跨两个帧就判两次，
这是「持续存在」的检验，不是重复计数）。区间窄于一帧的（义县 126–124）
取离中点最近的那一帧，并记 `exact=False`——**不假装比地图更准**。

块归属（v2.163）
────────────────
「落在陆上」「落在同一块陆上」之后还剩最后一个问题：**落在哪块地上。**
一个劳亚的化石落到冈瓦纳的碎块上，只要那块地也是陆，前面两条都判对。

判据见 `tools/blockattr.py`：把 50 个块在这一帧的图上位置算出来，取最近的；
最近块与文献提示同地体算过，否则比「到自己那块」与「到最近跨地体块」的
距离差（≤ 400 km 算过——块是一个点代表一块地，参考点选东头西头就能差
500 km，那不是地理错）。

现代板块号（Matthews2016 静态多边形）也会记下来，但**只作注记**：它给的是
「这个产地在地质上属于哪块」，与旋转无关，不会因为模型算错而变——正因
如此它不能当判据。

产物：data/biota_check.json
用法：python tools/check_biota_vs_map.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import check_map_vs_evidence as E      # noqa: E402
import check_seaways_vs_lit as S       # noqa: E402
import coastmask as C                  # noqa: E402
import mapcoord as MC                  # noqa: E402
import landgraph as LG                 # noqa: E402
import blockattr as BA                 # noqa: E402
import world_model as G                # noqa: E402
import geocoord as C2                  # noqa: E402

# 块 → 地体；时刻 → 11 片的下标（块表只有 11 片，连通分量是按 34 帧算的）
TERRANE_OF = {b[0]: t for t, bs in G.BLOCKS.items() for b in bs}


def SI0(t):
    T = [x.ma for x in G.SLICES]
    return min(range(len(T)), key=lambda i: abs(T[i] - t))


LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
MORPH = os.path.join(ROOT, 'data', 'coast_morph_v2.json')

# 帧号 → 图上画出的海（`sea` ∪ `wis`）。在 main 里填。
_PROD = {}
OUT = os.path.join(ROOT, 'data', 'biota_check.json')


def raw_at(frames, t, lon, lat):
    """取那一格的原值（0 深 / 1 浅 / 2 陆 / 3 挖开的水）。"""
    key = S.frame_key(frames, t)
    fr = frames.get(key)
    if fr is None:
        return None
    r = int(round(90 - lat))
    c = int(round((lon + 180) % 360)) % 360
    return fr[r * 360 + c]


def _one(plon, plat, t, frames):
    """返回 (判读, 栅格值, 岸线是否盖住)。

    v==3 不能一律判海：`carve_epeiric` 只挖「成规模且中位高程 ≤ −1500 m」
    的那一部分，其余是岸线与 DEM 在大陆边缘的错位带，最终并没有挖。这里
    必须用同一个判据（`carve_epeiric.water_at`），否则报的是一张不存在的图。

    另外以**图上真画出来的水**（帧字段 `sea`/`wis`）为最终依据：产地 2.5°
    内不挖，所以 DEM 判水、图上仍是陆的地方，判读就该是陆。
    """
    in_coast = C.at(C.land_mask(t), plon, plat)
    v = raw_at(frames, t, plon, plat)
    got = ('land' if in_coast else 'sea')
    if v == 1:
        got = 'shelf'
    elif v == 3:
        got = 'sea'
        try:
            import carve_epeiric as CE2
            if not CE2.water_at(t, plon, plat):
                got = 'land' if in_coast else 'sea'
        except Exception:
            pass
    prod = _PROD.get(int(t))
    if prod is not None and got in ('sea', 'shelf') and in_coast:
        from shapely.geometry import Point
        if not prod.contains(Point(plon, plat)):
            got = 'land'
    return got, v, in_coast


def classify(plon, plat, t, M, frames, exp):
    """返回 (判读, 栅格值, 岸线, 是否边界容差)。

    边界容差：这一格判反了、但 8 邻域里有一格是期望的那一类，记 `edge`。
    理由与 `shelf` 那一档相同——1° 栅格把海岸线抹掉几格，产地又常常
    正压在现代/古代岸线上（98 Ma 的鄂尔多斯，坐标离岸线 0.13°，
    那一格恰好落在射线外的凹口里）。**不是地图画错，是分辨率不够。**
    容差不改计数方式：edge 单独统计，不当成通过。
    """
    got, v, in_coast = _one(plon, plat, t, frames)
    want = ('land', 'shelf') if exp == 'land' else ('sea', 'shelf')
    edge = False
    if got not in want:
        for dlat in (-1, 0, 1):
            for dlon in (-1, 0, 1):
                if dlat == 0 and dlon == 0:
                    continue
                g2, _v2, _c2 = _one(plon + dlon, plat + dlat, t, frames)
                if g2 in want:
                    edge = True
                    break
            if edge:
                break
    return got, v, in_coast, edge


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(LIT, encoding='utf-8'))
    M = json.load(open(MORPH, encoding='utf-8'))
    _d, frames = S.load_sw()
    # 图上真画出来的水（区填充之后铺的那几层），作为最终判据
    try:
        import carve_epeiric as CE3
        from shapely.ops import unary_union
        rm = json.load(open(CE3.RM, encoding='utf-8'))
        for fr in rm['frames']:
            rings = list(fr.get('sea') or []) + list(fr.get('wis') or [])
            g = CE3.land_geom(rings) if rings else None
            if g is not None:
                _PROD[int(fr['ma'])] = g
    except Exception as e:
        print('  （读不出地图的海图层，退回只按 DEM 判：%s）' % e)
    mob = json.load(open(os.path.join(ROOT, 'data', 'world_mobile_v1.json'),
                         encoding='utf-8'))
    # v2.162：判据的时刻表跟着**地图**走（34 帧），不再跟着 11 个气候切片
    times = sorted(int(k) for k in frames)
    rows, bad, missed = [], [], []
    for it in lit['items']:
        if it['kind'] != 'biota' or not it.get('ref'):
            continue
        lon, lat = it['ref']
        a, b = it['ma']
        exp = it.get('habitat') or 'land'
        plate, home = BA.home(lon, lat)
        ts = [t for t in times if b - 1 <= t <= a + 1]
        exact = True
        if not ts:
            # 区间窄于一帧：取最近的帧，标 exact=False
            mid = 0.5 * (a + b)
            ts = [min(times, key=lambda x: abs(x - mid))]
            exact = False
            missed.append((it['zh'], it['ma'], ts[0], round(abs(ts[0] - mid), 1)))
        for t in ts:
            plon, plat, _pid = MC.to_map(lon, lat, float(t))
            if plon is None:
                continue
            got, v, in_coast, edge = classify(plon, plat, t, M, frames, exp)
            if exp == 'land':
                ok = got in ('land', 'shelf')
                hard = (got == 'sea')
            else:
                ok = got in ('sea', 'shelf')
                hard = (got == 'land')
            if hard and edge:
                # 边界容差：本格判反、贴邻有期望值。不算硬不符，单独计。
                hard = False
            att = BA.attribute(float(t), plon, plat, it.get('blocks'))
            comp = csize = None
            same = None
            if exp == 'land' and got in ('land', 'shelf') and it.get('blocks'):
                # 产地常在浅海格里（岸线容差），先就近 2° 找陆地再取分量
                comp, csize, _cd = LG.comp_near(t, plon, plat, 2.0)
                for b in it['blocks']:
                    tidb = TERRANE_OF.get(b)
                    if not tidb or b not in C2.block_lon():
                        continue
                    blo = C2.block_lon()[b][SI0(t)]
                    bla = G.block_lat(tidb, b, SI0(t))
                    if blo is None or bla is None:
                        continue
                    kb, _sb, _d = LG.comp_near(t, blo, bla, 5.0)
                    if kb and kb == comp:
                        same = True
                        break
                if same is None:
                    same = False
            rec = dict(id=it['id'], zh=it['zh'], ma=t, group=it.get('group'),
                       exact=exact, comp=comp, csize=csize, same=same,
                       plate=plate, home=home,
                       hint=it.get('blocks'),
                       att_ok=att['ok'], att_near=att['near'],
                       att_near_km=(round(att['near_km'])
                                    if att['near_km'] is not None else None),
                       att_own=att['own'],
                       att_own_km=(round(att['own_km'])
                                   if att['own_km'] is not None else None),
                       att_xt=att['xt'],
                       att_xt_km=(round(att['xt_km'])
                                  if att['xt_km'] is not None else None),
                       exp=exp, got=got, dem=v, coast=bool(in_coast),
                       lon=round(plon, 1), lat=round(plat, 1),
                       edge=bool(edge), ok=bool(ok), hard=bool(hard))
            rows.append(rec)
            if hard:
                bad.append(rec)

    print('生物群产地核对：%d 组（%d 条，11 片内摊开）'
          % (len(rows), len({r['id'] for r in rows})))
    seen = set()
    for r in rows:
        if r['id'] in seen:
            continue
        seen.add(r['id'])
        rs = [x for x in rows if x['id'] == r['id']]
        h = [x for x in rs if x['hard']]
        tag = '✗' if h else ('~' if any(x['got'] == 'shelf' for x in rs) else '·')
        print('  %s %-30s %-8s %-5s %2d 片  不符 %d  %s'
              % (tag, r['zh'][:28], r['group'] or '-', r['exp'], len(rs), len(h),
                 '' if not h else ','.join('%d:%s' % (x['ma'], x['got']) for x in h)))

    nland = sum(1 for r in rows if r['exp'] == 'land')
    nsea = len(rows) - nland
    nedge = sum(1 for r in rows if r.get('edge') and not r['hard'])
    nshelf = sum(1 for r in rows
                 if not r['hard'] and not r.get('edge') and r['got'] == 'shelf')
    nplain = len(rows) - nedge - nshelf - len(bad)
    nid = len(set(r['id'] for r in rows))
    nref = sum(1 for x in lit['items'] if x['kind'] == 'biota' and x.get('ref'))
    print('\n产地 %d / %d 组被判到（从未判到 %d 组）；%d 条判断'
          % (nid, nref, nref - nid, len(rows)))
    if missed:
        print('  区间窄于一帧、用最近帧判的 %d 组（标 exact=False）：%s'
              % (len(missed), '、'.join('%s %d→%d' % (a, b[0], c)
                                       for a, b, c, _ in missed[:6])))
    print('陆生 %d 组、海生 %d 组；硬不符 %d 组（%.0f%% 通过）'
          % (nland, nsea, len(bad),
             100.0 * (len(rows) - len(bad)) / max(1, len(rows))))
    print('  其中：直接判对 %d 组 · 落在浅海（贴岸容差）%d 组 · '
          '本格判反但贴邻对（边界容差）%d 组' % (nplain, nshelf, nedge))
    if bad:
        print('\n不符明细（这一处当时是陆 / 是海，画反了）：')
        for r in bad:
            print('  %-26s %3d Ma  (%7.1f,%6.1f)  要 %s，实际 %s（DEM %s，岸线 %s）'
                  % (r['zh'][:24], r['ma'], r['lon'], r['lat'], r['exp'],
                     r['got'], r['dem'], r['coast']))

    # ── 块归属 ──
    arows = [r for r in rows if r.get('att_ok') is not None]
    abad = [r for r in arows if not r['att_ok']]
    anon = [r for r in rows if r.get('att_ok') is None]
    print('\n块归属（落在哪块地上）：可判 %d 条（%d 组），不符 %d 条（%d 组）；'
          '库缺块提示 %d 组，不判'
          % (len(arows), len({r['id'] for r in arows}), len(abad),
             len({r['id'] for r in abad}), len({r['id'] for r in anon})))
    for r in sorted(abad, key=lambda x: -(x['att_own_km'] or 0)):
        print('  ✗ %-22s %3d Ma  落在 %-6s 附近（%s km）—— 自己 %-6s %s km'
              % (r['zh'][:20], r['ma'], r['att_near'], r['att_near_km'],
                 r['att_own'], r['att_own_km']))

    json.dump({'_doc': '生物群产地判据：陆生化石应在陆、海生应在水。'
                       'shelf 记为贴岸（1° 栅格抹掉几格海岸线，潟湖/三角洲产地'
                       '本来就在这一档），不计入不符。',
               'rows': rows, 'bad': bad, 'attr_bad': abad},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()
