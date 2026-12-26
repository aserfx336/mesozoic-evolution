# -*- coding: utf-8 -*-
"""生物地理 vs 地图：用"两块该不该挨着"测几何。

为什么这一类值得单独一个检查
────────────────────────────
古地磁给纬度、岩相给干湿，两者都不管**两块之间的水平距离**。
生物地理管：共有同一个属，说明当时的距离在扩散能力之内；分区特有属，
说明已经隔开。于是它成了唯一一类"用距离而不是方位"约束几何的证据。

判据（`sites` 是两个现代参考点，`limit_km` 是阈值）：

    expect_km='near'  两点在图上必须 <  limit_km（当时连通/同一块）
    expect_km='far'   两点在图上必须 >  limit_km（当时已隔开）

**这条测的是"我们画出来的相对位置"，不是"经度错了多少度"。**
古经度没有独立观测（v2.138），所以绝对经度不可能被这条判死；但
"两块被画得离了 6 000 km"是错的，无论经度取多少——这正是它能抓的东西。

产物：data/biogeo_check.json
用法：python tools/check_biogeo_vs_map.py
"""

import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import mapcoord as MC      # noqa: E402

LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
OUT = os.path.join(ROOT, 'data', 'biogeo_check.json')

SLICES = [228, 215, 201, 183, 168, 152, 135, 120, 100, 85, 66]


def km(a, b):
    lo1, la1 = a
    lo2, la2 = b
    p1, p2 = math.radians(la1), math.radians(la2)
    dl = math.radians(((lo2 - lo1 + 180) % 360) - 180)
    c = (math.sin(p1) * math.sin(p2)
         + math.cos(p1) * math.cos(p2) * math.cos(dl))
    return 6371.0 * math.acos(max(-1.0, min(1.0, c)))   # acos 已是弧度


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(LIT, encoding='utf-8'))
    rows, bad = [], []

    print('生物地理逐条（near 要 < 阈值，far 要 > 阈值）：')
    for it in lit['items']:
        # v2.152：biota 类的条目也可能带 sites（恐龙/哺乳的跨陆扩散），
        # 与 biogeo 用同一条判据。两类合在一起才算"距离检验"的全貌。
        if it['kind'] not in ('biogeo', 'biota') or not it.get('sites'):
            continue
        s1, s2 = it['sites']
        lim = it['limit_km']
        exp = it['expect_km']
        a, b = it['ma']
        line, fails = [], 0
        for ma in SLICES:
            if not (b - 1 <= ma <= a + 1):
                continue
            p1 = MC.to_map(s1[0], s1[1], float(ma))
            p2 = MC.to_map(s2[0], s2[1], float(ma))
            if p1[0] is None or p2[0] is None:
                continue
            d = km(p1[:2], p2[:2])
            ok = d < lim if exp == 'near' else d > lim
            rec = dict(id=it['id'], zh=it['zh'], ma=ma, exp=exp, lim=lim,
                       km=round(d), ok=bool(ok),
                       a=[round(p1[0], 1), round(p1[1], 1)],
                       b=[round(p2[0], 1), round(p2[1], 1)])
            rows.append(rec)
            if not ok:
                fails += 1
                bad.append(rec)
            line.append('%d:%d%s' % (ma, round(d), '' if ok else '✗'))
        tag = '·' if not fails else '✗'
        print('  %s %-24s %-5s <%-5d %s'
              % (tag, it['zh'][:22], exp, lim, '  '.join(line)))

    got = len(rows)
    print('\n合计 %d 组，不符 %d 组（%.0f%% 通过）'
          % (got, len(bad), 100.0 * (got - len(bad)) / max(1, got)))
    if bad:
        print('\n不符明细：')
        for r in bad:
            print('  %-22s %3d Ma  %s → 相距 %d km（要 %s %d）'
                  % (r['zh'][:20], r['ma'], r['exp'], r['km'], r['exp'], r['lim']))

    json.dump({'_doc': '生物地理判据：两点的地图坐标距离 vs 文献给的连通/隔离阈值。'
                       '测的是画出来的相对位置，不是绝对经度。',
               'rows': rows, 'bad': bad},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→ %s' % OUT)


if __name__ == '__main__':
    main()
