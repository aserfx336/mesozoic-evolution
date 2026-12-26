# -*- coding: utf-8 -*-
"""核对东亚三块的古纬度：我们的表、PALEOMAP 原表、文献约束，三方对照。

文献数据在 `data/eastasia_polar_v1.json`，每条带原文数字、出处与等级：
  A = 论文正文直接给古纬度
  B = 由论文的极位反算
  C = 按论文给的漂移速率内插

判据：|差| ≤ 2σ 记为「合」，2–4σ 记为「偏」，>4σ 记为「不合」。
σ 用文献自己的不确定度，不用我们自己的——拿对方的尺子量。

用法：
    python tools/check_eastasia_polar.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import world_model as G          # noqa: E402


def interp(series, times, ma):
    """按片内插一个纬度序列。越界用端点。"""
    if ma >= times[0]:
        return series[0]
    if ma <= times[-1]:
        return series[-1]
    for i in range(len(times) - 1):
        if times[i] >= ma >= times[i + 1]:
            f = (times[i] - ma) / (times[i] - times[i + 1])
            return series[i] + (series[i + 1] - series[i]) * f
    return series[-1]


def main():
    D = json.load(open(os.path.join(ROOT, 'data', 'eastasia_polar_v1.json'),
                       encoding='utf-8'))
    items = D['items']
    times = [s.ma for s in G.SLICES]
    P = json.load(open(os.path.join(ROOT, 'data',
                                    'paleo_blocks_paleomap.json'),
                       encoding='utf-8'))['blocks']
    # 塔里木在 BL 里是 tar_n / tar_s 两块，取其平均作为地体值
    P_OF = {'nchi': ['ordos', 'yanliao', 'jiao'],
            'schi': ['sich', 'xia', 'you'],
            'tarim': ['tar_n', 'tar_s']}

    print('%-11s %-6s %5s %8s %8s %8s %8s %6s'
          % ('约束', '地体', 'Ma', '文献', '我们', '差', 'PALEOMAP', '等级'))
    print('-' * 74)
    stats = {'A': [], 'B': [], 'C': []}
    rows = []
    for it in items:
        tid = it['terrane']
        ma = it['ma']
        lit = it['lat']
        sig = it['sigma']
        ours = interp(G.TERRANES[G.TI[tid]][4], times, ma)
        ids = [b for b in P_OF[tid] if b in P]
        pl = interp([sum(P[b]['lat'][i] for b in ids) / len(ids)
                     for i in range(len(times))], times, ma) if ids else None
        d = ours - lit
        flag = '合' if abs(d) <= 2 * sig else ('偏' if abs(d) <= 4 * sig else '不合')
        stats[it['grade']].append(abs(d))
        rows.append(dict(id=it['id'], terrane=tid, ma=ma, lit=lit, sigma=sig,
                         ours=ours, paleomap=pl, diff=d, grade=it['grade'],
                         flag=flag))
        print('%-11s %-6s %5d %8.1f %8.1f %+8.1f %8s %6s  %s'
              % (it['id'], tid, ma, lit, ours, d,
                 '%.1f' % pl if pl is not None else '—',
                 it['grade'], flag))

    print()
    for g in ('A', 'B', 'C'):
        v = stats[g]
        if v:
            print('  %s 级 %2d 条：平均 |差| %.1f°，最大 %.1f°'
                  % (g, len(v), sum(v) / len(v), max(v)))

    # 逐地体汇总：真正要回答的是「哪一块的表不可信」
    print('\n按地体汇总（只算 A 级，A 级是正文给的数）')
    print('%-6s %6s %10s %10s' % ('地体', '条数', '我们平均差', '最大差'))
    for tid in ('nchi', 'schi', 'tarim'):
        v = [abs(r['diff']) for r in rows
             if r['terrane'] == tid and r['grade'] == 'A']
        if v:
            print('%-6s %6d %10.1f %10.1f'
                  % (tid, len(v), sum(v) / len(v), max(v)))

    out = os.path.join(ROOT, 'data', 'eastasia_polar_check.json')
    json.dump(dict(rows=rows, times=times), open(out, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\n→ %s' % out)

    print('\n拓扑约束（不是数值，是「允不允许」）：')
    for t in D['_topology']:
        print('  · %s\n    %s' % (t['claim'], t['source']))
    print('\n已知缺口：')
    for c in D['_caveats']:
        print('  · %s' % c)


if __name__ == '__main__':
    main()
