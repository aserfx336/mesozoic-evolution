# -*- coding: utf-8 -*-
"""折算系数法检验：守恒、分食、量级、Damuth。"""
import sys
import os
import math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G
import rstar as RS
import pred_fold as PF

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id)
occ = G.build_occ(rm, br, by_id)


def slope(xs, ys):
    n = len(xs)
    if n < 3:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    a = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sum((x - mx) ** 2 for x in xs)
    return a / b if b else 0.0


# ── 1. 单个猎物的分食结构 ──────────────────────────────
fr = next(f for f in rm['frames'] if f['ma'] == 168)
fi = rm['frames'].index(fr)
target = None
for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
    sp = G.build_species(pool, ev, rec)
    preds = [s for s in sp if s['g'] in ('carn', 'omni')]
    if len(preds) >= 6:
        target = (region, sp)
        break
region, sp = target
biome = G.main_biome(region)
area = region['area'] * G.AREA_UNIT
ch = G.channels_of(region) or G.EC.channels(biome)
N0, R, ok = RS.solve(sp, ch, area, biome)
links = PF.build_links(sp)
coef, tot = PF.fold_coeffs(sp, links)
print('区 %s @168 Ma，%d 种，%d 条捕食链接' % (region['id'], len(sp), len(links)))

# 挑一个被多个捕食者吃的猎物
by_prey = {}
for (i, q, c) in links:
    by_prey.setdefault(q, []).append((i, c))
q = max(by_prey, key=lambda k: len(by_prey[k]))
print('\n—— 猎物 %s（%.0f kg，生物量 %.3e kg/km²）被 %d 个捕食者分食 ——'
      % (sp[q]['name'], sp[q]['m'], N0[q] * sp[q]['m'], len(by_prey[q])))
print('%-22s %9s %10s %12s %10s' % ('捕食者', 'kg', '能力 c', '折算系数 i', '拿到的能量'))
for (i, c) in sorted(by_prey[q], key=lambda x: -x[1]):
    print('%-22s %9.0f %10.4f %12.6f %10.3e'
          % (sp[i]['name'][:20], sp[i]['m'], c, coef[(i, q)],
             N0[q] * sp[q]['m'] * coef[(i, q)]))
print('%-22s %9s %10s %12.6f' % ('合计', '', '', sum(coef[(i, q)] for (i, c) in by_prey[q])))
print('应等于 (P/B)×0.55 = %.6f' % (G.pb_ratio(sp[q]['m']) * G.PRED_HARVEST))

# ── 2. 全样本统计 ─────────────────────────────────────
xs, ys = [], []
xs_all, ys_all = [], []
bad_consv = 0
n_reg = 0
for ma in (228, 198, 168, 123, 66):
    f = next(x for x in rm['frames'] if x['ma'] == ma)
    idx = rm['frames'].index(f)
    for rg, pool, src, nf, ev in G.assemble_frame(f, br, by_id, occ, idx):
        s = G.build_species(pool, ev, rec)
        if len(s) < 3:
            continue
        bm = G.main_biome(rg)
        ar = rg['area'] * G.AREA_UNIT
        c = G.channels_of(rg) or G.EC.channels(bm)
        N, R, ok = RS.solve(s, c, ar, bm)
        lk = PF.build_links(s)
        if not lk:
            n_reg += 1
            continue
        cf, tt = PF.fold_coeffs(s, lk)
        # 守恒检查
        for qq, t in tt.items():
            want = G.pb_ratio(s[qq]['m']) * G.PRED_HARVEST
            got = sum(cf.get((i, qq), 0.0) for i in range(len(s)))
            if abs(got - want) > 1e-9 * max(1.0, want):
                bad_consv += 1
                break
        Np, _ = PF.solve(s, N, lk)
        n_reg += 1
        for i in range(len(s)):
            if s[i]['g'] in ('carn', 'omni', 'pisc') and Np[i] >= G.MVP_ABS:
                xs.append(math.log10(s[i]['m']))
                ys.append(math.log10(Np[i]))
            if Np[i] >= G.MVP_ABS:
                xs_all.append(math.log10(s[i]['m']))
                ys_all.append(math.log10(Np[i]))

print('\n—— 全样本 ——')
print('区数 %d，守恒破坏 %d 个区' % (n_reg, bad_consv))
print('肉食者 Damuth %.3f（n=%d）' % (slope(xs, ys), len(xs)))
print('全体   Damuth %.3f（n=%d）' % (slope(xs_all, ys_all), len(xs_all)))
