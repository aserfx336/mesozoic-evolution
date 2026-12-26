# -*- coding: utf-8 -*-
"""逐维分配的整链验收（34 帧全量）。口径见 docs/ALGO-STATUS.md。

输出：植食生物量、优势度、共存数、达穆思斜率、纯肉食者斜率、
四个行会的存活率、单区耗时。
"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G
import intake as IT

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id); occ = G.build_occ(rm, br, by_id)


def q(v, p):
    if not v:
        return 0.0
    v = sorted(v); k = (len(v) - 1) * p; f = int(k); c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def sl(xs, ys):
    n = len(xs)
    if n < 3:
        return 0.0
    mx = sum(xs) / n; my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den else 0.0


bm = []; dom = []; coex = []
xs_h = []; ys_h = []; xs_c = []; ys_c = []
alive = {}
nreg = 0; nsp_tot = 0
t0 = time.time()
for fr in rm['frames']:
    fi = rm['frames'].index(fr)
    ma = fr['ma']
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        sp = G.build_species(pool, ev, rec)
        if not sp:
            continue
        biome = G.main_biome(region); area = region['area'] * G.AREA_UNIT
        ch = G.channels_of(region) or G.EC.channels(biome)
        shares = G.flora_of(region, ma)
        N, _ = IT.solve_groups(sp, ch, area, biome, ma=ma, shares=shares)
        nreg += 1; nsp_tot += len(sp)
        hb = 0.0; mx = 0.0; nh = 0
        # 分类口径：纯植食 = 植食 ≥90% 且虫 <2%；纯肉食 = 肉食 ≥90% 且
        # 其余通道都近乎为零。肉食者身上那点虫食尾巴（21.5 公斤阈值的
        # f 曲线永不为零）不能当成第二个通道，否则「纯肉食」会一个都取不到。
        for i, s in enumerate(sp):
            dv = G.diet_vec(s)
            pure_h = dv[0] >= 0.9 and dv[3] < 0.02 and dv[1] < 0.05
            pure_c = dv[1] >= 0.9 and dv[0] < 0.05 and dv[2] < 0.05 and dv[3] < 0.1
            pure_f = dv[2] >= 0.9 and dv[0] < 0.05 and dv[1] < 0.05
            kind = ('植食' if pure_h else '肉食' if pure_c else '鱼食' if pure_f else
                    '虫食' if dv[3] >= 0.12 else '混食')
            a = alive.setdefault(kind, [0, 0])
            a[1] += 1
            if N[i] < G.MVP_ABS:
                continue
            a[0] += 1
            b = N[i] * s['m'] / area
            if pure_h:
                hb += b; nh += 1
                mx = max(mx, b)
                xs_h.append(math.log10(s['m'])); ys_h.append(math.log10(max(N[i] / area, 1e-12)))
            elif pure_c:
                xs_c.append(math.log10(s['m'])); ys_c.append(math.log10(max(N[i] / area, 1e-12)))
        if hb > 0:
            bm.append(hb); dom.append(mx / hb); coex.append(nh)
dt = time.time() - t0

print('区 %d、物种位置 %d、耗时 %.1f 秒（%.1f 毫秒/区）'
      % (nreg, nsp_tot, dt, 1000.0 * dt / max(nreg, 1)))
print('植食生物量 kg/km²  中位 %.0f  p90 %.0f' % (q(bm, .5), q(bm, .9)))
print('优势度（最大种份额）中位 %.3f  p90 %.3f' % (q(dom, .5), q(dom, .9)))
print('共存植食物种数     中位 %.1f  p90 %.1f' % (q(coex, .5), q(coex, .9)))
print('达穆思斜率（纯植食）%.3f  （目标 −0.75±0.15，n=%d）' % (sl(xs_h, ys_h), len(xs_h)))
print('纯肉食者斜率        %.3f  （目标 −0.75±0.15，n=%d）' % (sl(xs_c, ys_c), len(xs_c)))
print('存活率：' + '  '.join('%s %.0f%%(%d/%d)' % (k, 100.0*v[0]/max(v[1],1), v[0], v[1])
                            for k, v in sorted(alive.items())))
