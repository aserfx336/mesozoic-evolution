# -*- coding: utf-8 -*-
"""模型保留的植食物种数 vs 同层位实际有化石记录的植食属数。"""
import sys, os, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, intake as IT

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id); occ = G.build_occ(rm, br, by_id)

def q(v, p):
    if not v: return 0.0
    v = sorted(v); k = (len(v)-1)*p; f = int(k); c = min(f+1, len(v)-1)
    return v[f] + (v[c]-v[f])*(k-f)

pairs = []       # (模型保留数, 化石确证数, 池内总数)
for fr in rm['frames']:
    fi = rm['frames'].index(fr); ma = fr['ma']
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        sp = G.build_species(pool, ev, rec)
        if not sp: continue
        biome = G.main_biome(region); area = region['area']*G.AREA_UNIT
        N, diag = IT.solve_groups(sp, G.channels_of(region) or G.EC.channels(biome),
                                  area, biome, ma=ma, shares=G.flora_of(region, ma))
        att = 0; alive = 0; total = 0
        for i, s in enumerate(sp):
            if G.diet_vec(s)[0] < 0.9: continue
            total += 1
            if G.is_attested(s): att += 1
            if N[i] > 0: alive += 1
        if att >= 3:
            pairs.append((alive, att, total))

print('对照：模型保留的植食者 vs 同层位化石确证的植食属（%d 个区）' % len(pairs))
print('  化石确证的属数    中位 %.0f   p10 %.0f  p90 %.0f' %
      (q([p[1] for p in pairs], .5), q([p[1] for p in pairs], .1), q([p[1] for p in pairs], .9)))
print('  模型保留的物种数  中位 %.0f   p10 %.0f  p90 %.0f' %
      (q([p[0] for p in pairs], .5), q([p[0] for p in pairs], .1), q([p[0] for p in pairs], .9)))
print('  比值（模型/化石） 中位 %.2f' % q([p[0]/max(p[1],1) for p in pairs], .5))
print()
print('注：化石确证 = 本区有属级记录且不是类群占位符。一条生物群常跨 20–45 Myr，')
print('    一帧只有 5 Myr，所以「同层位属数」是上限，模型数低于它是正常的。')
