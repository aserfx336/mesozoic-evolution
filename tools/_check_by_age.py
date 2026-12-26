# -*- coding: utf-8 -*-
"""按年代分开看体型—密度：不同年代植被不同，小型植食者的处境本该不同。"""
import sys, os, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, intake as IT

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id); occ = G.build_occ(rm, br, by_id)

BINS = [(0.1, 10), (10, 100), (100, 1000), (1000, 10000), (10000, 1e9)]

def q(v, p):
    if not v: return 0.0
    v = sorted(v); k = (len(v)-1)*p; f = int(k); c = min(f+1, len(v)-1)
    return v[f] + (v[c]-v[f])*(k-f)

def sl(a, b):
    n = len(a)
    if n < 3: return 0.0
    mx = sum(a)/n; my = sum(b)/n
    return sum((x-mx)*(y-my) for x, y in zip(a, b))/max(sum((x-mx)**2 for x in a), 1e-12)

for ma in (228, 198, 168, 123, 66):
    fr = next(f for f in rm['frames'] if f['ma'] == ma); fi = rm['frames'].index(fr)
    dens = collections.defaultdict(list); xs = []; ys = []
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        sp = G.build_species(pool, ev, rec)
        if not sp: continue
        biome = G.main_biome(region); area = region['area']*G.AREA_UNIT
        N, _ = IT.solve_groups(sp, G.channels_of(region) or G.EC.channels(biome),
                               area, biome, ma=ma, shares=G.flora_of(region, ma))
        for i, s in enumerate(sp):
            if G.diet_vec(s)[0] < 0.9 or N[i] <= 0: continue
            d = N[i]/area
            xs.append(math.log10(s['m'])); ys.append(math.log10(max(d, 1e-12)))
            for lo, hi in BINS:
                if lo <= s['m'] < hi: dens[(lo, hi)].append(d); break
    row = []
    for lo, hi in BINS:
        v = dens.get((lo, hi))
        if v and len(v) >= 15:
            m = math.sqrt(lo*min(hi, 1e5)); ref = 100.0*m**-0.75
            row.append('%s:%.2f' % ('%gk' % (lo if lo >= 1 else lo*1000), q(v, .5)/ref))
        else:
            row.append('%s:—' % ('%gk' % (lo if lo >= 1 else lo*1000)))
    print('%3d Ma  斜率 %.3f  n=%5d   密度/现生：%s' % (ma, sl(xs, ys), len(xs), '  '.join(row)))
print()
print('（比值 = 该体型段中位密度 ÷ 达穆思现生典型密度；接近 1.00 表示对得上）')
