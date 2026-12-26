# -*- coding: utf-8 -*-
"""统计 2026-11 第二轮五类群：在册属数 / 进场属数 / 未进场名单。"""
import os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild_traits as GT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g = json.load(open(os.path.join(ROOT, 'data', 'guild_v1.json'), encoding='utf-8'))
live = collections.Counter()
for fr in g['frames']:
    for r in fr.get('regions', []):
        for row in (r.get('sp') or []):
            if row:
                live[row[0]] += 1

need = {'翼龙类': 20, '鳄形类': 30, '龟类': 5, '离龙类': 5, '哺乳形类': 20}
groups = collections.defaultdict(set)
for name, t in GT.TRAITS.items():
    groups[t[4]].add(name)

print('群落物种名总数:', len(live))
print('=' * 82)
for cl, want in need.items():
    names = groups[cl]
    gen = {n.split(' ')[0] for n in names}
    got = {n for n in gen if live.get(n, 0) > 0}
    mark = 'OK ' if len(got) >= want else 'MISS'
    print('%s %-8s 在册 %2d 属 / 进场 %2d 属（要求 ≥%d）  %.0f%%'
          % (mark, cl, len(gen), len(got), want, 100.0*len(got)/max(1,len(gen))))
    miss = sorted(gen - got)
    if miss:
        print('     未进场（%d）: %s' % (len(miss), ', '.join(miss)))
print('=' * 82)
