# -*- coding: utf-8 -*-
"""干湿证据台账：把所有说「这里干/湿」的文献汇到一起，按 块 × 切片 聚类。

为什么需要一本台账
──────────────────
岩相、生境、气候点三套判据各自说着一件事，可它们说的是**同一件事**——
这一处当时多湿。分开看会得到三个互不相干的失败清单，合起来看才看得出
「蒙古戈壁在 85 Ma 被画成了地中海灌丛」这种区域性的错。

聚类的最小单位是 **块 × 切片**，不是格子：地图的气候是按块算的，
一处产地旁边那格与它共享同一个 `inland / src / shadow`，改一格等于改一片。

合并规则（宁可不动）
────────────────────
  · 只有**独立出处**才计数：同一块、同一片上，两条同向的证据才算一条主张。
  · 需要的乘子 = 目标 P / 现在的 P（目标取区间里离现在最近的那一端）。
    区间内就直接记 1.0。
  · 同向证据的乘子取几何中位；只有偏离 1 超过 1.30 倍、且至少 2 条证据
    同向，才进候选表。1.30 是「一格气候参数在块尺度上的可信带宽」，
    小于它的差异不值得动地图。

用法：python tools/moist_ledger.py            # 打印台账与候选
      python tools/moist_ledger.py --json     # 只写 data/moist_ledger.json
"""

import json
import math
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import litmatch as M          # noqa: E402
import ecosystem as E         # noqa: E402

OUT = os.path.join(ROOT, 'data', 'moist_ledger.json')
MIN_N = 2          # 至少几条独立证据（这一条是硬门槛）
MIN_DEV = 1.30     # 旧门槛：偏离超过这个倍数才提。v2.166 起只用来分档，不再否决
# v2.166：门槛改了。原来的「偏离 >1.30×」是我自己拍的，它把
# 「温顿 1160 → 要 ≤900」（×0.78，两条独立出处同向：lf_winton + bt_winton_dino）
# 挡在外面，可那两条一条是岩相、一条是脊椎动物群，说的是同一件事。
# 现在的规矩：**多源同向 = 可以改**，改多少由区间边界决定（P 落到边界，
# 不越界——越界就是拿证据当拟合目标）。偏离幅度只用来分「大改」与「微调」，
# 用来排序，不再用来否决。


def _band_mult(P, lo, hi):
    """目标区间 → 需要的乘子（区间内 = 1.0）。"""
    if P <= 0:
        return 1.0
    if lo is not None and P < lo:
        return lo / float(P)
    if hi is not None and P > hi:
        return hi / float(P)
    return 1.0


def claims():
    """把三类文献翻成 (bid, si, 需要的乘子, 出处)。"""
    lit = json.load(open(os.path.join(ROOT, 'data', 'lit_db_v2.json'),
                         encoding='utf-8'))
    ev = json.load(open(os.path.join(ROOT, 'data', 'env_v1.json'),
                        encoding='utf-8'))['items']
    T = M.tables()
    c = T['c']
    out = []
    for it in lit['items']:
        band = None
        if it['kind'] == 'lithofacies':
            e = it.get('expect')
            band = {'desert': (0, 400), 'semiarid': (200, 900),
                    'humid': (800, 4000)}.get(e)
        elif it['kind'] == 'climate':
            if it.get('habitat') == 'marine':
                continue
            p = it.get('P')
            band = (p[0], p[1]) if p else None
        elif it['kind'] == 'biota' and it['id'] in ev:
            e = ev[it['id']]['env']
            band = {'arid': (0, 450), 'semiarid': (200, 900),
                    'humid': (750, 4000)}.get(e)
        if not band:
            continue
        a, b = it['ma']
        for ma in T['slices']:
            if not (b - 1 <= ma <= a + 1):
                continue
            si = M.slice_for(ma, tol=1)
            if si is None:
                continue
            bi, dd, how, bid = M.pick(it, si)
            if bi is None:
                continue
            # **必须读回未修正的降水**：这张表一旦写进 rain_fix_v1.json，
            # 格子上的 P 就已经乘过那个乘子了。不除掉它，台账会看见
            # 「已经改好的世界」，第二次跑出来的需求乘子变成 1.0，
            # 复核就会把正确的修正判成「与证据方向相反」——套着自己的
            # 鞋带往上提。除掉之后台账是幂等的：改与不改，反解值一样。
            mul = E.rain_mult(bid, si)
            P = c['P'][bi] / (mul if mul else 1.0)
            m = _band_mult(P, band[0], band[1])
            out.append(dict(id=it['id'], zh=it['zh'], kind=it['kind'],
                            ma=ma, si=si, block=bid, P=int(P),
                            band=list(band), mult=round(m, 3),
                            biome=T['d']['biomes'][c['BM'][bi]]))
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    cl = claims()
    g = defaultdict(list)
    for r in cl:
        g[(r['block'], r['ma'])].append(r)
    print('干湿证据：%d 条，落在 %d 个 块×切片 上' % (len(cl), len(g)))

    cand = []
    for (blk, ma), rs in g.items():
        need = [r for r in rs if abs(r['mult'] - 1.0) > 1e-9]
        if len({r['id'] for r in need}) < MIN_N:
            continue
        lm = sum(math.log(r['mult']) for r in need) / len(need)
        m = math.exp(lm)
        same = all((r['mult'] < 1) == (m < 1) for r in need)
        big = not (1.0 / MIN_DEV < m < MIN_DEV)
        cand.append(dict(block=blk, ma=ma, mult=round(m, 3), n=len(need),
                         same=bool(same), big=bool(big),
                         items=[r['id'] for r in need],
                         detail=['%s %s→%s P%s' % (r['id'], r['band'],
                                                  r['mult'], r['P'])
                                 for r in need]))
    cand.sort(key=lambda x: -abs(math.log(x['mult'])))

    multi = [x for x in cand if x['same']]
    print('\n候选（≥%d 条独立、同向）：%d 个，其中偏离 >%.2f× 的 %d 个'
          % (MIN_N, len(multi), MIN_DEV,
             sum(1 for x in multi if x['big'])))
    for x in sorted(multi, key=lambda y: -abs(math.log(y['mult']))):
        print('  %-6s %3d Ma  ×%.2f  %s  %s'
              % (x['block'], x['ma'], x['mult'],
                 '大改' if x['big'] else '微调',
                 ', '.join(x['items'])))

    # 按块汇总：同一块多个相邻切片同向，才适合写一条跨时间的修正
    byblk = defaultdict(list)
    for x in cand:
        if x['same']:
            byblk[x['block']].append(x)
    print('\n按块（%d 块有同向候选）：' % len(byblk))
    for blk, xs in sorted(byblk.items(), key=lambda y: -len(y[1])):
        ms = [x['ma'] for x in xs]
        print('  %-6s %d 片 %s  ×%.2f…×%.2f'
              % (blk, len(xs), ms, min(x['mult'] for x in xs),
                 max(x['mult'] for x in xs)))

    json.dump({'_doc': '干湿证据台账。claims = 每条文献需要的降水乘子；'
                       'cand = 同块同片 ≥2 条同向且偏离 >1.30× 的候选修正。',
               'claims': cl, 'cand': cand},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if '--json' not in sys.argv:
        print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()
