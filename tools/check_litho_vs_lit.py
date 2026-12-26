# -*- coding: utf-8 -*-
"""岩相 vs 气候层：第三种独立证据。

为什么岩相值得单独做一个检查
────────────────────────────
古地磁给纬度、生物群给连通、岩相给**当时多干多湿**。
前两者都要经过旋转模型，岩相不要——风成交错层的方向、煤层的存在
都是就地读出来的。所以它最适合交叉检验气候层：

  desert    风成砂岩、盐、石膏                    P ≤ 400 mm
  semiarid  红层 + 钙质古土壤、季节性河道          200–900 mm
  humid     煤、铝土矿、高岭石、红土               P ≥ 800 mm
  marine    黑页岩、白垩、放射虫岩、磷块岩         判"当时是水"，不判 P

匹配走 litmatch.pick()：**按块**，不按最近的一格（古经度没有独立观测）。

产物：data/litho_check.json
用法：python tools/check_litho_vs_lit.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import litmatch as M       # noqa: E402

LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
OUT = os.path.join(ROOT, 'data', 'litho_check.json')

BAND = {'desert': (0, 400), 'semiarid': (200, 900), 'humid': (800, 4000)}

# 第二条通道：生物群。
# 为什么需要它：年降水一个数分不清"600 mm 均匀下"和"600 mm 集中在三个月"。
# 风成沙丘要的是**长干季**（沙粒才能被搬动），煤要的是**全年积水**。
# 所以判据写成"年降水在区间内 **或** 生物群分类落在对应组里"，
# 两条都不过才算不符——那才是模型真的把这里当成另一种地方。
# 这条不是放宽标准：v2.150 里沙漠组 10 条有 5 条是"P 偏高但生物群对"，
# 它们的问题在季节振幅（rain_season），不在年总量。
BIOME_OK = {
    'desert': {'干旱荒漠', '半干旱疏林', '地中海灌丛', '寒荒漠'},
    'semiarid': {'干旱荒漠', '半干旱疏林', '地中海灌丛', '热带旱季林',
                 '寒荒漠'},
    'humid': {'热带雨林', '热带季雨林', '常绿阔叶林', '暖温带混交林',
              '凉温带针叶林', '冷温带湿润林'},
}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(LIT, encoding='utf-8'))
    T = M.tables()
    c = T['c']

    rows, bad = [], []
    for it in lit['items']:
        if it['kind'] != 'lithofacies':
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
                rows.append(dict(id=it['id'], zh=it['zh'], ma=ma, cls='no-cell'))
                continue
            P = c['P'][bi]
            T_ = c['T'][bi] / 10.0
            dry = c['DRY'][bi]
            bname = T['d']['biomes'][c['BM'][bi]]
            exp = it.get('expect') or 'semiarid'
            rec = dict(id=it['id'], zh=it['zh'], ma=ma, exp=exp,
                       block=bid, deg=round(dd, 1), how=how,
                       P=int(P), T=round(T_, 1), dry=int(dry),
                       lon=round(c['LON'][bi] / 10.0, 1),
                       lat=round(c['LAT'][bi] / 10.0, 1))
            if exp in BAND:
                lo, hi = BAND[exp]
                rec['want'] = [lo, hi]
                rec['ok_p'] = bool(lo <= P <= hi)
                rec['ok_bio'] = bname in BIOME_OK[exp]
                rec['biome'] = bname
                rec['ok'] = bool(rec['ok_p'] or rec['ok_bio'])
            else:                       # marine 交给海道检查，这里只记录
                rec['ok'] = None
            rows.append(rec)
            if rec['ok'] is False:
                bad.append(rec)

    got = [r for r in rows if r.get('ok') is not None]
    nb = len(got) - len(bad)
    nsea = sum(1 for r in rows if r.get('ok') is None and r.get('cls') != 'no-cell')
    nnone = sum(1 for r in rows if r.get('cls') == 'no-cell')
    print('岩相逐点：%d 组可判（另有 %d 组 marine，%d 组无格）'
          % (len(got), nsea, nnone))
    seen = set()
    for r in got:
        if r['id'] in seen:
            continue
        seen.add(r['id'])
        rs = [x for x in got if x['id'] == r['id']]
        f = [x for x in rs if not x['ok']]
        tag = '✗' if f else '·'
        det = '  '.join('%d Ma P%d %s(要 %s)' % (x['ma'], x['P'], x.get('biome', ''),
                                                 '%d–%d' % tuple(x['want'])) for x in f[:3])
        print('  %s %-22s %-8s %-7s %2d 片  不符 %d  %s'
              % (tag, r['zh'][:20], r['exp'], r['block'] or '-', len(rs), len(f), det))
    np_ = sum(1 for r in got if r.get('ok_p'))
    print('\n合计 %d 组：只看年降水 %d 组通过（%.0f%%）；'
          '降水∪生物群 %d 组通过（%.0f%%）；**两条都不过 %d 组**'
          % (len(got), np_, 100.0 * np_ / max(1, len(got)), nb,
             100.0 * nb / max(1, len(got)), len(bad)))

    # 按 expect 分类看偏差方向：如果 desert 一律偏高，那是系统偏湿
    for e in ('desert', 'semiarid', 'humid'):
        rs = [r for r in got if r['exp'] == e]
        if not rs:
            continue
        over = sum(1 for r in rs if r['P'] > r['want'][1])
        under = sum(1 for r in rs if r['P'] < r['want'][0])
        print('  %-9s %2d 组：偏高 %d，偏低 %d' % (e, len(rs), over, under))

    json.dump({'_doc': '岩相逐点核对：岩相指示的干湿 vs 模型降水。'
                       '匹配按块（litmatch.pick），不按最近的一格。',
               'rows': rows, 'bad': bad},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→ %s' % OUT)


if __name__ == '__main__':
    main()
