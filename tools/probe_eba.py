# -*- coding: utf-8 -*-
"""取食能力分配（EBA）原型的四项检验。

1 单物种极限：纯植食单种群落，N 必须等于 core_capacity
2 Damuth：log N ~ log m 的斜率，目标 −0.75 ± 0.15
3 共存数：与 α 方案逐区比，同取食层物种数是否偏多
4 守恒：Σ N·e ≤ Σ S·area
"""
import sys
import os
import math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G
import intake as IT

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id)
occ = G.build_occ(rm, br, by_id)

FRAMES = (228, 198, 168, 123, 66)


def slope(xs, ys):
    n = len(xs)
    if n < 3:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den else 0.0


xs_e = []
ys_e = []
xs_a = []
ys_a = []
ratio_single = []
bad_cons = 0
n_region = 0
n_more = 0
more_detail = []

for ma in FRAMES:
    fr = next(f for f in rm['frames'] if f['ma'] == ma)
    fi = rm['frames'].index(fr)
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        sp = G.build_species(pool, ev, rec)
        if not sp:
            continue
        biome = G.main_biome(region)
        area = region['area'] * G.AREA_UNIT
        ch = G.channels_of(region) or G.EC.channels(biome)
        n_region += 1

        # 1 单物种极限：挑一个纯植食的，单独算
        for s in sp:
            dv = G.diet_vec(s)
            if sum(1 for x in dv if x > 1e-9) != 1 or dv[0] <= 0:
                continue          # 只取真正单通道的纯植食者
            alone = [s]
            chs = ch.get('植食', 0.0) * area
            need = G.need_by_channel(s, biome)
            if need.get('植食', 0) <= 0:
                continue
            K_old = G.core_capacity(s, biome, area, ch=ch)
            N_new = IT.allocate(alone, ch, area, biome)[0]
            if K_old > 1e-9:
                ratio_single.append(N_new / K_old)
            break

        # 2/3 多物种
        N_eba = IT.allocate(sp, ch, area, biome)
        comm, _ = G.solve_region(sp, biome, area,
                                 aridity=region.get('dry', 0) / 12.0, region=region)
        N_old = {s['name']: N for s, N in comm}
        for s, N in zip(sp, N_eba):
            if N >= G.MVP_ABS:
                xs_e.append(math.log10(s['m']))
                ys_e.append(math.log10(N))
        for s, N in comm:
            if N > 1:
                xs_a.append(math.log10(s['m']))
                ys_a.append(math.log10(N))

        # 同取食层（同 b 值）的共存数
        def layers(lst):
            d = {}
            for s in lst:
                d.setdefault(round(s.get('b', 0), 1), 0)
                d[round(s.get('b', 0), 1)] += 1
            return sum(1 for v in d.values() if v > 1)

        k_old = sum(1 for _, N in comm if N > 0)
        k_new = sum(1 for N in N_eba if N >= G.MVP_ABS)   # 与 α 方案同一道 MVP 线
        if k_new > k_old:
            n_more += 1
            if len(more_detail) < 3:
                more_detail.append((ma, region['id'], k_old, k_new))

        # 4 守恒
        e_tot = sum(N * s['d'] for s, N in zip(sp, N_eba))
        s_tot = sum(ch.get(k, 0.0) for k in IT.CH) * area
        if s_tot > 0 and e_tot > s_tot * 1.02:
            bad_cons += 1

print('样区 %d' % n_region)
r = sorted(ratio_single)
print('\n1 单物种极限  N_eba / core_capacity：中位 %.6f，p10 %.6f，p90 %.6f'
      % (r[len(r) // 2], r[len(r) // 10], r[len(r) * 9 // 10]))
print('  完全相等的占 %.0f%%' % (100.0 * sum(1 for x in r if abs(x - 1) < 1e-12) / len(r)))

print('\n2 Damuth 斜率  EBA %.3f（n=%d）  α 方案 %.3f（n=%d）'
      % (slope(xs_e, ys_e), len(xs_e), slope(xs_a, ys_a), len(xs_a)))

print('\n3 共存数  EBA 比 α 方案多的区：%d / %d = %.0f%%'
      % (n_more, n_region, 100.0 * n_more / n_region))
for ma, rid, a, b in more_detail:
    print('   %g Ma %s：α %d → EBA %d' % (ma, rid, a, b))

print('\n4 总量守恒  超供给 2%% 的区：%d' % bad_cons)
