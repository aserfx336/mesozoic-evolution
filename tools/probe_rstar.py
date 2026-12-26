# -*- coding: utf-8 -*-
"""R* 资源竞争的检验：单物种极限、共存数、Damuth、收敛性。"""
import sys
import os
import math
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G
import rstar as RS
import intake as IT

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id)
occ = G.build_occ(rm, br, by_id)
FRAMES = (228, 198, 168, 123, 66)


def slope(xs, ys):
    n = len(xs)
    if n < 3:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den else 0.0


single = []
xs, ys = [], []
n_reg = 0
n_conv = 0
kept_rs = 0
kept_alpha = 0
t_tot = 0.0
examples = []
mass_zero = []

for ma in FRAMES:
    fr = next(f for f in rm['frames'] if f['ma'] == ma)
    fi = rm['frames'].index(fr)
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        sp = G.build_species(pool, ev, rec)
        if len(sp) < 3:
            continue
        biome = G.main_biome(region)
        area = region['area'] * G.AREA_UNIT
        ch = G.channels_of(region) or G.EC.channels(biome)
        n_reg += 1

        # 单物种极限：只放一个纯植食者
        for s in sp:
            dv = G.diet_vec(s)
            if sum(1 for x in dv if x > 1e-9) != 1 or dv[0] <= 0:
                continue
            K = G.core_capacity(s, biome, area, ch=ch)
            N1, _, _ = RS.solve([s], ch, area, biome)
            if K > 1e-9:
                single.append(N1[0] / K)
            break

        t = time.perf_counter()
        N, R, ok = RS.solve(sp, ch, area, biome)
        t_tot += time.perf_counter() - t
        if ok:
            n_conv += 1

        alive = [(s, x) for s, x in zip(sp, N) if x >= G.MVP_ABS]
        kept_rs += len(alive)
        comm, _ = G.solve_region(sp, biome, area,
                                 aridity=region.get('dry', 0) / 12.0, region=region)
        kept_alpha += len(comm)
        # 分工：R* 定「谁活」（有排斥），EBA 定「活多少」（Damuth 好）
        if alive:
            Ne = IT.allocate([s for s, _ in alive], ch, area, biome)
            for (s, _), x in zip(alive, Ne):
                if x >= 1:
                    xs.append(math.log10(s['m']))
                    ys.append(math.log10(x))
        # 记录一个"全灭"的区，看是不是参数问题
        if not alive and len(mass_zero) < 3:
            mass_zero.append((ma, region['id'], len(sp), max(N) if N else 0))
        if len(examples) < 3 and len(alive) < len(sp) - 2:
            examples.append((ma, region['id'], len(sp), len(alive)))

r = sorted(single)
print('样区 %d，收敛 %d (%.0f%%)' % (n_reg, n_conv, 100.0 * n_conv / n_reg))
print('\n单物种 N / core_capacity：中位 %.3f，p10 %.3f，p90 %.3f'
      % (r[len(r) // 2], r[len(r) // 10], r[len(r) * 9 // 10]))
print('\n共存数：R* %.1f 种/区，α 方案 %.1f 种/区'
      % (kept_rs / n_reg, kept_alpha / n_reg))
print('Damuth 斜率：R* 定集合 + EBA 定量 %.3f（n=%d）' % (slope(xs, ys), len(xs)))
print('耗时：%.1f ms/区' % (1000 * t_tot / n_reg))
print('\n全灭区：%s' % (mass_zero if mass_zero else '无'))
print('物种减少 ≥3 的区：%s' % (examples if examples else '无'))
