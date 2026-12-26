"""统计三个目标类群：性状表里的种数 / 真正进入群落的种数。"""
import os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild_traits as GT

SAURO = {'蜥脚类', '蜥脚形类'}
ORNITH = {'鸟脚类', '角龙类', '甲龙类', '剑龙类', '鸟臀类'}
THERO = {'兽脚类'}

g = json.load(open(os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), 'data', 'guild_v1.json'), encoding='utf-8'))
live = collections.Counter()
for fr in g['frames']:
    for r in fr.get('regions', []):
        for row in (r.get('sp') or []):
            if row:
                live[row[0]] += 1

tab = collections.defaultdict(set)
for name, t in GT.TRAITS.items():
    tab[t[4]].add(name)

def show(title, clades, need):
    names = set()
    for c in clades:
        names |= tab.get(c, set())
    # 只算属级（去掉种加词重复）
    gen = {n.split(' ')[0] for n in names}
    in_game = {n for n in gen if live.get(n, 0) > 0}
    print('%-14s 性状表 %3d 属 / %3d 条；进入群落 %3d 属（%.0f%%）  要求 ≥%d'
          % (title, len(gen), len(names), len(in_game),
             100.0 * len(in_game) / max(1, len(gen)), need))
    miss = sorted(gen - in_game)
    if miss:
        print('   未进场（%d）: %s' % (len(miss), ', '.join(miss[:24])))
    return len(in_game)

print('群落物种名总数:', len(live))
print('=' * 78)
a = show('蜥脚形亚目', SAURO, 30)
b = show('鸟臀目', ORNITH, 40)
c = show('兽脚类', THERO, 40)
print('=' * 78)
print('合计 %d 属' % (a + b + c))
