# -*- coding: utf-8 -*-
"""用岩相 + 区域气候两类独立证据，反解降水模型的五个参数。

为什么要"反解"而不是手调
────────────────────────
v2.149 的逐点核对只给出"中纬偏湿 1.5–2 倍"，但它是**三个点**，
调哪个参数都能对上，等于没约束。v2.150 加了 24 条岩相（desert /
semiarid / humid / marine），可判 32 组，方向一目了然：

  desert   10 组，**9 组偏高**
  semiarid  9 组，6 组偏高
  humid    13 组，**7 组偏低**

这不是"整体偏湿"，是**对比度被压平了**：干的地方不够干、湿的地方不够湿。
单一参数改不动它（加对比度会把湿的更湿、干的更干，可我们的"湿"才 650 mm，
再加就过 800 了，方向对；但把 stDrop 加大会同时压低季风区）。

所以做一次小规模网格搜索，目标函数 = 岩相 + 区域气候的越界量之和，
外加三条硬约束：
  ① 赤道带最湿的 10% 仍要 > 1500 mm（雨林带要在）
  ② 副热带干旱带仍要有 < 300 mm 的格（沙漠要在）
  ③ 全球平均降水不许偏离现状 ±15%（否则等于换了一个气候，不是校准）

用法：
  python tools/fit_precip.py            # 搜索并打印前 10 名
  python tools/fit_precip.py --apply    # 把最优值写回 analysis 输出（不自动改源码）
"""

import itertools
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import ecosystem as E      # noqa: E402
import litmatch as M       # noqa: E402

LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
OUT = os.path.join(ROOT, 'data', 'precip_fit.json')

BAND = {'desert': (0, 400), 'semiarid': (200, 900), 'humid': (800, 4000)}
_DB, _HB = set(), set()

# v2.150 把 stLat（干旱带中心纬度）也放进搜索。理由是 Parrish 1993 的
# 温室期重建：无冰世界的副热带干旱带在 **30–40°**，冰室期才压到 20–30°。
# 我们沿用了 28（现代值），结果欧洲 28°N 的铝土矿被判"太干"（499 mm），
# 而 38°N 的索伦霍芬潟湖被判"太湿"（1026 mm）——方向和文献正好相反。
GRID = {
    'stLat': [28.0, 32.0, 35.0, 38.0],
    'stDrop': [0.22, 0.30, 0.40],
    'stW': [12.5, 14.0, 15.5],
    'contFloor': [0.10, 0.14, 0.20],
    'contRelief': [0.45, 0.60, 0.75],
    'monGain': [0.95, 1.10],
}


def build_targets():
    """把所有可判的点摊成 (切片, 块们, 目标纬度, 区间, 权重)。"""
    lit = json.load(open(LIT, encoding='utf-8'))
    T = M.tables()
    tgt = []
    for it in lit['items']:
        if not it.get('blocks'):
            continue
        if it['kind'] == 'lithofacies':
            band = BAND.get(it.get('expect'))
            if not band:
                continue
            w = 1.0 if it.get('grade') == 'A' else 0.6
            for ma in T['slices']:
                a, b = it['ma']
                if not (b - 1 <= ma <= a + 1):
                    continue
                plon, plat = M.to_map(it['ref'][0], it['ref'][1], ma)
                if plon is None:
                    continue
                tgt.append(dict(id=it['id'], kind='lf', ma=ma, blocks=it['blocks'],
                                lat=plat, lon=plon, band=band, w=w))
        elif it['kind'] == 'climate' and it.get('P'):
            w = 1.0 if it.get('grade') == 'A' else 0.6
            lo, hi = it['P']
            for ma in T['slices']:
                a, b = it['ma']
                if not (b - 2 <= ma <= a + 2):
                    continue
                plon, plat = M.to_map(it['ref'][0], it['ref'][1], ma)
                if plon is None:
                    continue
                tgt.append(dict(id=it['id'], kind='cp', ma=ma, blocks=it['blocks'],
                                lat=plat, lon=plon, band=(lo * 0.75, hi * 1.25), w=w))
    return tgt


def cells_by_slice():
    return {E.SLICES[si].ma: E.cells(si) for si in range(len(E.SLICES))}


def pick(cs, blocks, lat):
    cand = [c for c in cs if c['block'] in blocks]
    if not cand:
        return None
    return min(cand, key=lambda c: abs(c['lat'] - lat))


def _block_sets(tgt):
    db = {b for t in tgt if t['kind'] == 'lf' and t['band'] == BAND['desert']
          for b in t['blocks']}
    hb = {b for t in tgt if t['kind'] == 'lf' and t['band'] == BAND['humid']
          for b in t['blocks']}
    return db, hb


def evaluate(tgt, cs_map, base_mean):
    viol, pen, n = 0.0, 0.0, 0
    by_kind = {}
    for t in tgt:
        c = pick(cs_map[t['ma']], t['blocks'], t['lat'])
        if c is None:
            continue
        lo, hi = t['band']
        P = c['P']
        if P > hi:
            v = (P - hi) / max(1.0, hi)
        elif P < lo:
            v = (lo - P) / max(1.0, lo)
        else:
            v = 0.0
        viol += t['w'] * v
        n += 1
        d = by_kind.setdefault(t['kind'], [0, 0])
        d[0] += 1
        d[1] += 1 if v > 0 else 0
    # 硬约束
    eq, arid, allp = [], [], []
    for ma, cs in cs_map.items():
        for c in cs:
            allp.append(c['P'])
            a = abs(c['lat'])
            if a < 10:
                eq.append(c['P'])
            if 12 <= a <= 35:
                arid.append(c['P'])
    eq90 = sorted(eq)[int(0.9 * (len(eq) - 1))] if eq else 0
    arid_min = min(arid) if arid else 0
    if eq90 < 1500:
        pen += 10 * (1500 - eq90) / 1500
    if arid_min > 300:
        pen += 10 * (arid_min - 300) / 300
    mean = sum(allp) / len(allp)
    if abs(mean / base_mean - 1.0) > 0.15:
        pen += 10 * (abs(mean / base_mean - 1.0) - 0.15)
    # 对比度：desert 的平均 P 必须明显低于 humid 的平均 P
    dp = [c['P'] for cs in cs_map.values() for c in cs if c['block'] in _DB]
    hp = [c['P'] for cs in cs_map.values() for c in cs if c['block'] in _HB]
    gap = (sum(hp) / len(hp) - sum(dp) / len(dp)) if dp and hp else 0
    if gap < 400:
        pen += 5 * (400 - gap) / 400
    return dict(score=viol + pen, viol=round(viol, 2), pen=round(pen, 2),
                n=n, eq90=eq90, arid_min=arid_min, mean=round(mean),
                gap=round(gap), by_kind=by_kind)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    tgt = build_targets()
    global _DB, _HB
    _DB, _HB = _block_sets(tgt)
    print('可判目标 %d 组（岩相 %d / 区域气候 %d）'
          % (len(tgt), sum(1 for t in tgt if t['kind'] == 'lf'),
             sum(1 for t in tgt if t['kind'] == 'cp')))
    base = {k: E.CST[k] for k in GRID}
    cs0 = cells_by_slice()
    allp = [c['P'] for cs in cs0.values() for c in cs]
    base_mean = sum(allp) / len(allp)
    b0 = evaluate(tgt, cs0, base_mean)
    print('现状：score %.2f（越界 %.2f + 罚 %.2f）  全球均值 %d mm  赤道P90 %d  '
          '干旱带最低 %d  干湿差 %d'
          % (b0['score'], b0['viol'], b0['pen'], b0['mean'], b0['eq90'],
             b0['arid_min'], b0['gap']))

    keys = list(GRID)
    results = []
    for vals in itertools.product(*(GRID[k] for k in keys)):
        for k, v in zip(keys, vals):
            E.CST[k] = v
        cs = cells_by_slice()
        r = evaluate(tgt, cs, base_mean)
        results.append((r['score'], dict(zip(keys, vals)), r))
    for k, v in base.items():
        E.CST[k] = v

    results.sort(key=lambda x: x[0])
    print('\n前 10 名：')
    for sc, p, r in results[:10]:
        print('  %.2f  %s | 越界 %.2f 罚 %.2f 均值 %d 赤道P90 %d 旱带最低 %d 干湿差 %d'
              % (sc, ' '.join('%s=%s' % kv for kv in p.items()),
                 r['viol'], r['pen'], r['mean'], r['eq90'], r['arid_min'], r['gap']))

    best = results[0]
    print('\n最优：%s\n  相对现状 score %.2f → %.2f'
          % (best[1], b0['score'], best[0]))
    json.dump({'_doc': '降水模型五参数网格搜索：目标 = 岩相 + 区域气候的越界量，'
                       '约束 = 雨林带/沙漠带/全球均值/干湿对比度。',
               'grid': GRID, 'baseline': b0,
               'best': {'params': best[1], 'result': best[2]},
               'top': [{'score': sc, 'params': p, 'result': r} for sc, p, r in results[:20]]},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→ %s' % OUT)


if __name__ == '__main__':
    main()
