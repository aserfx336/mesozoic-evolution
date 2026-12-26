# -*- coding: utf-8 -*-
"""如果不做分配、只按同化率给每个物种发一份满额 K，总生物量会超多少倍。"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, season as SE

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id)
occ = G.build_occ(rm, br, by_id)
corr = SE.load_corridor(rm, SE.land_of)
fr = next(f for f in rm['frames'] if f['ma'] == 168)
fi = rm['frames'].index(fr)

ratios, ns = [], []
for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
    sp = G.build_species(pool, ev, rec)
    if len(sp) < 2:
        continue
    biome = G.main_biome(region)
    area = region['area'] * G.AREA_UNIT
    dry = region.get('dry', 0) / 12.0
    base = sum(G.core_capacity(s, biome, area) * s.get('sea', 1.0) for s in sp)
    res, _ = G.solve_region(sp, biome, area, aridity=dry)
    got = sum(N for _, N in res)
    if got > 1e-9:
        ratios.append(base / got)
        ns.append(len(sp))

ratios.sort()
print('区数 %d  平均物种 %.1f' % (len(ratios), sum(ns) / len(ns)))
print('裸 K 总和 / 实际平衡总和：中位 %.2f×  最小 %.2f×  最大 %.2f×'
      % (ratios[len(ratios) // 2], ratios[0], ratios[-1]))
print('超过 3 倍的区占 %.0f%%，超过 5 倍的占 %.0f%%'
      % (100 * sum(1 for r in ratios if r > 3) / len(ratios),
         100 * sum(1 for r in ratios if r > 5) / len(ratios)))
