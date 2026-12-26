# -*- coding: utf-8 -*-
"""诊断：中小型植食者为何密度偏低；多少物种被钉在最小密度上。"""
import sys, os, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, intake as IT, habitat as HB

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id); occ = G.build_occ(rm, br, by_id)

BINS = [(0.1, 1), (1, 10), (10, 100), (100, 1000), (1000, 10000), (10000, 1e9)]
thin_cnt = collections.Counter(); real_cnt = collections.Counter()
ncat = collections.defaultdict(list)     # 体型段 → 能吃到的类群数
flux = collections.defaultdict(list)     # 体型段 → log10(N·m^0.75)
pool_cnt = collections.Counter()         # 池里该体型段的纯植食者数
share_of = collections.defaultdict(list) # 体型段 → 自己占本区总植食能量的份额

for fr in rm['frames']:
    fi = rm['frames'].index(fr); ma = fr['ma']
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        sp = G.build_species(pool, ev, rec)
        if not sp: continue
        biome = G.main_biome(region); area = region['area']*G.AREA_UNIT
        ch = G.channels_of(region) or G.EC.channels(biome)
        sh = G.flora_of(region, ma)
        N, diag = IT.solve_groups(sp, ch, area, biome, ma=ma, shares=sh)
        thin = set(diag.get('thin') or ())
        N0, A, E = IT._alloc_groups(sp, ch, area, biome, 0.0, ma, sh)
        etot = sum(E[i] for i, s in enumerate(sp) if G.diet_vec(s)[0] >= 0.9 and N[i] > 0)
        for i, s in enumerate(sp):
            dv = G.diet_vec(s)
            if dv[0] < 0.9: continue
            for lo, hi in BINS:
                if lo <= s['m'] < hi: key = (lo, hi); break
            else:
                continue
            pool_cnt[key] += 1
            if N[i] <= 0: continue
            if s['name'] in thin: thin_cnt[key] += 1
            else: real_cnt[key] += 1
            m = s['m']; d = N[i]/area
            flux[key].append(math.log10(max(N[i]*m**0.75/area, 1e-12)))
            ncat[key].append(sum(1 for x in A[i][:len(HB.VEG_GROUPS)] if x > 1e-6))
            if etot > 0: share_of[key].append(E[i]/etot)

def q(v, p):
    if not v: return 0.0
    v = sorted(v); k = (len(v)-1)*p; f = int(k); c = min(f+1, len(v)-1)
    return v[f] + (v[c]-v[f])*(k-f)

print('%-14s %5s %6s %6s %7s %7s %7s %8s' %
      ('体型段', '池', '实际', '豁免', '类群数', '能量通量', '份额', '存活率'))
for key in BINS:
    if not pool_cnt.get(key): continue
    a = real_cnt[key]; t = pool_cnt[key]
    print('%-14s %5d %6d %6d %7.1f %7.2f %7.3f %7.0f%%' %
          ('%g–%g' % (key[0], min(key[1], 1e5)), t, a, thin_cnt[key],
           q(ncat.get(key, []), .5), q(flux.get(key, []), .5),
           q(share_of.get(key, []), .5), 100.0*(a+thin_cnt[key])/max(t, 1)))
print()
print('能量通量 = log10(个体数 × 体重^0.75 ÷ 面积)，达穆思定律要求它与体型无关（各段应接近）')
