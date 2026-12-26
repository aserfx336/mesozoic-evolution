# -*- coding: utf-8 -*-
"""鱼食层事实核查：大型鱼食恐龙是否还原。"""
import sys, os, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, intake as IT, aquatic as AQ, eco_capacity as EC

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id); occ = G.build_occ(rm, br, by_id)

def q(v, p):
    if not v: return 0.0
    v = sorted(v); k = (len(v)-1)*p; f = int(k); c = min(f+1, len(v)-1)
    return v[f] + (v[c]-v[f])*(k-f)

# 大型鱼食者：体重 ≥ 500 kg 且鱼食份额 > 0.3
BIG = 500.0
big = collections.Counter()      # (属, 存活?) -> 次数
big_dens = collections.defaultdict(list)
big_share = collections.defaultdict(list)
allfish = [0, 0]
byw = collections.defaultdict(lambda: [0, 0])   # 体重段 -> [活, 总]

for fr in rm['frames']:
    fi = rm['frames'].index(fr); ma = fr['ma']
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        sp = G.build_species(pool, ev, rec)
        if not sp: continue
        biome = G.main_biome(region); area = region['area']*G.AREA_UNIT
        ch = G.channels_of(region) or EC.channels(biome)
        sh = G.flora_of(region, ma)
        N, _ = IT.solve_groups(sp, ch, area, biome, ma=ma, shares=sh)
        for i, s in enumerate(sp):
            dv = G.diet_vec(s)
            if dv[2] <= 0: continue
            allfish[1] += 1
            lo = 0 if s['m'] < 10 else 1 if s['m'] < 100 else 2 if s['m'] < 1000 else 3
            byw[lo][1] += 1
            alive = N[i] > 0
            if alive:
                allfish[0] += 1
                byw[lo][0] += 1
            if s['m'] >= BIG and dv[2] > 0.3:
                genus = s['name'].split(' ')[0]
                big[(genus, alive)] += 1
                if alive:
                    big_dens[genus].append(N[i]/area)
                    big_share[genus].append(dv[2])

print('=== 鱼食者整体 ===')
print('  存活 %d/%d = %.0f%%' % (allfish[0], allfish[1], 100.0*allfish[0]/max(allfish[1],1)))
for lo, lab in [(0,'<10 kg'),(1,'10–100'),(2,'100–1 t'),(3,'>1 t')]:
    a, t = byw[lo]
    if t: print('  %-8s %4d/%4d = %3.0f%%' % (lab, a, t, 100.0*a/max(t,1)))
print()
print('=== 大型鱼食者（≥500 kg、鱼食 >30%）===')
if not big:
    print('  **一个都没有**')
else:
    print('  %-24s %5s %5s %5s %10s %8s' % ('属', '出现', '存活', '存活率', '密度中位', '鱼食份额'))
    for genus in sorted({g for g, _ in big}):
        t = big[(genus, True)] + big[(genus, False)]
        a = big[(genus, True)]
        d = q(big_dens.get(genus, []), .5) if big_dens.get(genus) else 0
        f = q(big_share.get(genus, []), .5) if big_share.get(genus) else 0
        print('  %-24s %5d %5d %4.0f%% %10.5f %8.2f' % (genus, t, a, 100.0*a/max(t,1), d, f))
