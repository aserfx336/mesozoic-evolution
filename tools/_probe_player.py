# -*- coding: utf-8 -*-
"""探针：玩家物种在不同区、不同体重下的平衡数量。

目的有三：
  1. 测批量求解速度，决定预计算表能不能做全 34 帧；
  2. 确认「玩家即腔骨龙形类」这条处理（把同体重同食性的本地种群
     当成自己的种群移出群落）能不能救活开局；
  3. 看 228 帧哪些区真的能开。
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G
import niche_test as NT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_guild():
    s = open(os.path.join(ROOT, 'docs', 'guild', 'data.js'), encoding='utf-8').read()
    obj, _ = json.JSONDecoder().raw_decode(s[s.index('{'):])
    return obj


def comm_of(row):
    """区里带 sea 的物种对象。sea 直接用导出值，不重算——重算会跟存档差一点点。"""
    out = []
    biome = row.get('b') or row.get('biome')
    for e in row['sp']:
        name, N = e[0], float(e[1])
        tag = e[4] if len(e) > 4 else 'r'
        s = NT.species_from_name(name)
        if not s:
            continue
        s['sea'] = row.get('sea', 1.0)
        out.append((s, N))
    return out


def same_as_player(s, p):
    """同体重（±10%）同食性 → 它就是你。"""
    if s['g'] != p['g']:
        if not (s['g'] in ('carn', 'omni') and p['g'] in ('carn', 'omni')):
            return False
    return abs(math.log(s['m'] / p['m'])) < 0.1


def solve(row, mass, plant=0.0, meat=1.0, fish=0.0, drop_self=True):
    biome = row.get('b') or row.get('biome')
    dry = row.get('dry', 0)
    area = row['a'] * G.AREA_UNIT
    p = NT.player_from_args(mass, plant, meat, fish, [])
    p['sea'] = row.get('sea', 1.0)
    comm = comm_of(row)
    self_n = 0.0
    if drop_self:
        kept = []
        for s, N in comm:
            if same_as_player(s, p):
                self_n += N
            else:
                kept.append((s, N))
        comm = kept
    others = sum(N for _, N in comm)
    if not comm:
        return {'N': 0.0, 'share': 0.0, 'K': 0.0, 'self_n': self_n}
    res = G.insert_player(comm, p, biome, area, aridity=dry / 12.0)
    N = res['N']
    return {'N': N, 'share': N / (N + others) if (N + others) > 0 else 0.0,
            'K': res.get('K', 0.0), 'occupy': res.get('occupy', 0.0),
            'self_n': self_n, 'others': others, 'verdict': res.get('verdict')}


def main():
    g = load_guild()
    fr = g['frames'][0]
    land = [r for r in fr['regions'] if r.get('b') and r['b'] != '海洋' and r['a'] >= 0.3]
    print('228 Ma 陆地区', len(land))
    t0 = time.time()
    rows = []
    for r in land:
        res = solve(r, 20.0)
        rows.append((r['id'], r['b'], r['a'], r['sea'], res))
    dt = time.time() - t0
    print('耗时 %.2fs / %d 区 → 单次 %.3fs' % (dt, len(land), dt / len(land)))
    rows.sort(key=lambda x: -x[4]['N'])
    print('\n区    生物群区      面积   sea    你     份额   本地同类   竞争者量')
    for rid, b, a, sea, res in rows[:16]:
        print('%-5s %-10s %6.2f %5.2f %10s %5.1f%% %10s %9s'
              % (rid, b, a, sea, f"{int(res['N']):,}", 100 * res['share'],
                 f"{int(res['self_n']):,}", f"{res['others']/1e6:.0f}M"))
    print('\n能站住（N>0）的区', sum(1 for x in rows if x[4]['N'] > 0), '/', len(rows))


if __name__ == '__main__':
    main()
