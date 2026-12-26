# -*- coding: utf-8 -*-
import os, sys, json, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _proto_mutate as M

CHAIN = {'宽阔兽脚类', '坚尾龙类'}
gm = json.load(open('data/guild_v1.json', encoding='utf-8'))
rm = json.load(open('data/region_map_v1.json', encoding='utf-8'))
FM = [f['ma'] for f in gm['frames']]

def get(ma, rid):
    fi = FM.index(ma)
    return ({x['id']: x for x in rm['frames'][fi]['regions']}[rid],
            {r['id']: r for r in gm['frames'][fi]['regions']}[rid])

def sim(ma, rid, pm=20.0, diet='herb', n=6000, seed=7):
    r, g = get(ma, rid)
    pr = M.pressures(r, g, pm, diet)
    rng = random.Random(seed)
    cand = M.pool(set(), CHAIN, pm)
    hits = collections.Counter()
    for _ in range(n):
        node, _x = cand[M.draw(cand, pr, rng)]
        hits[node['id']] += 1
    return pr, cand, hits

F = gm['frames'][0]; ma = F['ma']
rmap = {x['id']: x for x in rm['frames'][0]['regions']}
rows = []
for gr in F['regions']:
    if not gr['sp'] or gr['id'] not in rmap: continue
    rows.append((M.pressures(rmap[gr['id']], gr, 20.0, 'herb')['arid'], gr['id']))
rows.sort()
print('%d Ma   候选池 %d 个' % (ma, len(M.pool(set(), CHAIN, 20.0))))
dry_rid, wet_rid = rows[-1][1], rows[0][1]

for rid in (dry_rid, wet_rid):
    pr, cand, hits = sim(ma, rid)
    top = ', '.join('%s=%.2f' % (k, v) for k, v in pr.items())
    print('\n%s   %s' % (rid, top))
    print('  %-10s %6s  %s' % ('节点', '占比', '压力归属'))
    for k, v in hits.most_common(9):
        own = [p for p, t in M.ADAPT.items() if k in t]
        print('  %-10s %5.1f%%  %s' % (k, 100 * v / 6000, ('/'.join(own) or '中性')))
print('\n===== 关键性状的跨区对比 =====')
res = {}
for rid in (dry_rid, wet_rid):
    pr, cand, hits = sim(ma, rid)
    res[rid] = hits
for k in ('储水组织', '散热调节', '半水生', '加长颈', '洞穴栖息', '掘穴'):
    a = 100 * res[dry_rid].get(k, 0) / 6000
    b = 100 * res[wet_rid].get(k, 0) / 6000
    print('  %-8s 干旱区 %4.1f%%   湿润区 %4.1f%%   倍数 %s'
          % (k, a, b, ('%.1fx' % (a / b)) if b > 0.01 else '∞'))
