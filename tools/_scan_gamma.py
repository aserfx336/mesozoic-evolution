# -*- coding: utf-8 -*-
"""在新带宽 + 高度加权下重扫份额指数 γ。"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, intake as IT

rm, br, by_id = G.load_all(); rec = G.record_counts(by_id); occ = G.build_occ(rm, br, by_id)
CACHE = []
for ma in (228, 198, 168, 123, 66):
    fr = next(f for f in rm['frames'] if f['ma'] == ma); fi = rm['frames'].index(fr)
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        sp = G.build_species(pool, ev, rec)
        if not sp: continue
        CACHE.append((ma, region, sp))

def q(v, p):
    if not v: return 0.0
    v = sorted(v); k = (len(v)-1)*p; f = int(k); c = min(f+1, len(v)-1)
    return v[f] + (v[c]-v[f])*(k-f)

def sl(xs, ys):
    n = len(xs)
    if n < 3: return 0.0
    mx = sum(xs)/n; my = sum(ys)/n
    return sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / max(sum((x-mx)**2 for x in xs), 1e-12)

print('%4s %10s %8s %8s %9s %9s %8s' % ('γ', '植食生物量', '优势度', '共存数', '达穆思', '纯肉食', '植食存活'))
for gm in (1.0, 2.0, 3.0, 4.0, 6.0):
    IT.SHARE_EXP = gm
    bm = []; dom = []; coex = []; xh = []; yh = []; xc = []; yc = []
    al = [0, 0]
    for ma, region, sp in CACHE:
        biome = G.main_biome(region); area = region['area']*G.AREA_UNIT
        N, _ = IT.solve_groups(sp, G.channels_of(region) or G.EC.channels(biome),
                               area, biome, ma=ma, shares=G.flora_of(region, ma))
        hb = 0.0; mx = 0.0; nh = 0
        for i, s in enumerate(sp):
            dv = G.diet_vec(s)
            ph = dv[0] >= 0.9 and dv[3] < 0.02 and dv[1] < 0.05
            pc = dv[1] >= 0.9 and dv[0] < 0.05 and dv[2] < 0.05 and dv[3] < 0.1
            if ph: al[1] += 1
            if N[i] <= 0: continue
            if ph:
                al[0] += 1
                b = N[i]*s['m']/area
                hb += b; mx = max(mx, b); nh += 1
                xh.append(math.log10(s['m'])); yh.append(math.log10(max(N[i]/area, 1e-12)))
            elif pc:
                xc.append(math.log10(s['m'])); yc.append(math.log10(max(N[i]/area, 1e-12)))
        if hb > 0: bm.append(hb); dom.append(mx/hb); coex.append(nh)
    print('%4.0f %10.0f %8.3f %8.1f %9.3f %9.3f %7.0f%%'
          % (gm, q(bm, .5), q(dom, .5), q(coex, .5), sl(xh, yh), sl(xc, yc),
             100.0*al[0]/max(al[1], 1)))
