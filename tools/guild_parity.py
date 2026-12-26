# -*- coding: utf-8 -*-
"""页面与求解器的一致性检查。

页面 docs/guild/index.html 在浏览器里重算了一遍承载力、竞争、捕食、
Lotka-Volterra 平衡。它和 tools/guild.py 是两份独立实现，必须逐案对齐，
否则玩家在页面上看到的「站住了」和 CLI 报的「进不去」会打架——之前就
出过这事：肉食者漏了「追击猎手 +0.85」，入侵增长率符号翻反。

用法：
    python tools/guild_parity.py --emit          # 生成用例 + Python 端结果
    node   tools/_guild_parity.js                # 在浏览器里跑同一批用例
    python tools/guild_parity.py --check         # 比对
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G
import niche_test as NT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = os.path.join(ROOT, 'data', '_parity_cases.json')
RESULT = os.path.join(ROOT, 'data', '_parity_page.json')

# 覆盖：不同年代、不同生物群区、不同体重、三种食性
CASES_DEF = [
    (66, 'R04', 500, 0, 1, 0),      # 晚白垩热带雨林，中型肉食
    (66, 'R04', 30, 0, 1, 0),       # 小型肉食（食虫份额大）
    (66, 'R04', 6000, 0, 1, 0),     # 顶级捕食者
    (66, 'R04', 3000, 1, 0, 0),     # 大型植食
    (66, 'R04', 500, 0.5, 0.4, 0.1),  # 杂食
    (153, 'R05', 500, 0, 1, 0),
    (153, 'R05', 5000, 0, 1, 0),
    (153, 'R05', 2000, 1, 0, 0),
    (153, 'R05', 5, 0, 1, 0),
    (98, 'R09', 200, 0, 1, 0),
    (148, 'R03', 80, 0, 0, 1),      # 鱼食
    (198, 'R02', 1000, 0, 1, 0),
    (153, 'R01', 50, 0, 1, 0, ['群居']),   # 稀树草原 dry=7：稀释最强
    (66, 'R04', 50, 0, 1, 0, ['群居']),    # 热带雨林：稀释最弱
]


def one(ma, rid, mass, plant, meat, fish, owned=None):
    r = NT.run(ma, rid, mass, plant, meat, fish, owned or [], verbose=False)
    if r is None:
        return None
    return {
        'N': r['N'], 'K': r['K'], 'occ': r['occupy'],
        'PI': r['PI'], 'phi': r['phi'], 'delta': r['delta'],
        'status': r['status'], 'mvpShort': r['mvp_short'],
        'inv': r['r_invasion'], 'hold': r['r_hold'],
        'verdict': r['verdict'],
        'competitor': r['competitor'], 'ratio': r['size_ratio'],
        'overlap': r['overlap'],
        'lost': r['lost'], 'released': r['released'],
        'playerGuild': r['player']['guild'],
        'nComm': r['region']['n_species'],
        'biome': r['region']['biome'],
    }


def emit():
    out = []
    for case in CASES_DEF:
        ma, rid, mass, plant, meat, fish = case[:6]
        owned = case[6] if len(case) > 6 else []
        exp = one(ma, rid, mass, plant, meat, fish, owned)
        out.append({'ma': ma, 'rid': rid, 'mass': mass,
                    'plant': plant, 'meat': meat, 'fish': fish,
                    'owned': owned, 'expect': exp})
    json.dump(out, open(CASES, 'w', encoding='utf-8'), ensure_ascii=False)
    print('写出 %d 个用例 → %s' % (len(out), CASES))
    for c in out:
        e = c['expect']
        if not e:
            print('  %d Ma %s  %6.0f kg  区不存在' % (c['ma'], c['rid'], c['mass']))
            continue
        print('  %d Ma %s  %6.0f kg%s  N=%-10s K=%-10s inv=%+.2f hold=%+.2f  %s'
              % (c['ma'], c['rid'], c['mass'], ' 群居' if c.get('owned') else '',
                 '{:,.0f}'.format(e['N']), '{:,.0f}'.format(e['K']),
                 e['inv'], e['hold'], e['verdict']))


def check():
    if not os.path.exists(RESULT):
        print('缺 %s —— 先跑 node tools/_guild_parity.js' % RESULT)
        return 1
    cases = json.load(open(CASES, encoding='utf-8'))
    got = json.load(open(RESULT, encoding='utf-8'))
    bad = 0
    print('%-22s %-9s %-9s %-9s %-9s %-9s %-6s %-7s %s'
          % ('用例', 'ΔN', 'ΔK%', 'Δinv', 'Δhold', 'Δφ', 'Δδ', '结论', ''))
    for c, g in zip(cases, got):
        e = c['expect']
        tag = '%dMa %s %.0fkg%s' % (c['ma'], c['rid'], c['mass'],
                                    ' 群居' if c.get('owned') else '')
        if e is None or g is None:
            print('%-22s  %s' % (tag, '一端缺失'))
            bad += 1
            continue
        dN = abs(e['N'] - g['N'])
        dK = abs(e['K'] - g['K']) / max(1.0, e['K']) * 100
        di = abs(e['inv'] - g['inv'])
        dh = abs(e['hold'] - g['hold'])
        dp = abs(e.get('phi', 1.0) - g.get('phi', 1.0))
        dd = abs(e.get('delta', 1.0) - g.get('delta', 1.0))
        ok = (dN <= max(2.0, 0.002 * max(e['N'], 1)) and dK < 0.5
              and di < 0.01 and dh < 0.01 and dp < 0.01 and dd < 0.005
              and e['verdict'] == g['verdict']
              and e.get('status') == g.get('status')
              and abs(e.get('mvpShort', 0) - g.get('mvpShort', 0)) < 0.5)
        if not ok:
            bad += 1
        vd = '一致' if (e['verdict'] == g['verdict'] and e.get('status') == g.get('status')) \
             else '%s/%s≠%s/%s' % (e['verdict'], e.get('status'),
                                   g['verdict'], g.get('status'))
        print('%-22s %-9.0f %-9.2f %-9.3f %-9.3f %-9.3f %-6.3f %-9s %s'
              % (tag, dN, dK, di, dh, dp, dd, vd, '' if ok else '← 不一致'))
    print('\n%d / %d 一致' % (len(cases) - bad, len(cases)))
    return 0 if bad == 0 else 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--emit', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--run', action='store_true', help='emit + 跑浏览器 + check')
    a = ap.parse_args()
    if a.run:
        emit()
        subprocess.run(['node', os.path.join(ROOT, 'tools', '_guild_parity.js')],
                       check=True)
        sys.exit(check())
    if a.emit:
        emit()
    if a.check:
        sys.exit(check())
    if not (a.emit or a.check):
        ap.print_help()


if __name__ == '__main__':
    main()
