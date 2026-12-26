# -*- coding: utf-8 -*-
"""肉食层事实核查：斜率、捕食压力、PPMR、关键类群。"""
import sys, os, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, intake as IT, predation as PR, eco_capacity as EC

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id); occ = G.build_occ(rm, br, by_id)

def q(v, p):
    if not v: return 0.0
    v = sorted(v); k = (len(v)-1)*p; f = int(k); c = min(f+1, len(v)-1)
    return v[f] + (v[c]-v[f])*(k-f)

def sl(a, b):
    n = len(a)
    if n < 3: return 0.0
    mx = sum(a)/n; my = sum(b)/n
    return sum((x-mx)*(y-my) for x, y in zip(a, b))/max(sum((x-mx)**2 for x in a), 1e-12)

BINS = [(1, 10), (10, 100), (100, 1000), (1000, 1e9)]
dens = collections.defaultdict(list); alive = collections.defaultdict(lambda: [0, 0])
xs = []; ys = []
ratio = []            # 捕食者生物量 / 猎食者生物量
press = []            # 捕食拿走 / 猎物生产量
ppmr = collections.defaultdict(list)   # 捕食者体重档 → 猎物中位体重比
big = collections.defaultdict(lambda: [0, 0, []])   # 属 → [活, 总, 密度]

for fr in rm['frames']:
    fi = rm['frames'].index(fr); ma = fr['ma']
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        sp = G.build_species(pool, ev, rec)
        if not sp: continue
        biome = G.main_biome(region); area = region['area']*G.AREA_UNIT
        ch = G.channels_of(region) or EC.channels(biome)
        sh = G.flora_of(region, ma)
        N, _ = IT.solve_groups(sp, ch, area, biome, ma=ma, shares=sh)
        # 捕食链
        links, by_pred = PR.prep(sp) if any(s['g'] in PR.PRED_GUILDS for s in sp) else ([], {})
        Em = PR.meat_energy(sp, N, by_pred) if by_pred else [0.0]*len(sp)
        pred_bio = 0.0; prey_bio = 0.0
        for i, s in enumerate(sp):
            dv = G.diet_vec(s)
            if dv[1] < 0.5:
                if N[i] > 0: prey_bio += N[i]*s['m']/area
                continue
            for lo, hi in BINS:
                if lo <= s['m'] < hi: key = (lo, hi); break
            else:
                continue
            alive[key][1] += 1              # 先计总数，存活另计
            if N[i] <= 0:
                continue
            alive[key][0] += 1
            b = N[i]*s['m']/area
            pred_bio += b
            d = b/s['m']
            dens[key].append(d)
            xs.append(math.log10(s['m'])); ys.append(math.log10(max(d, 1e-12)))
            g0 = s['name'].split(' ')[0]
            if s['m'] >= 500:
                big[g0][1] += 1
                big[g0][0] += 1
                big[g0][2].append(d)
        # 捕食压力：被拿走的肉 ÷ 猎物生产量
        prod = sum(N[i]*s['m']*G.pb_ratio(s['m']) for i, s in enumerate(sp) if N[i] > 0)
        taken = sum(Em[i] for i, s in enumerate(sp) if N[i] > 0)
        if prod > 0: press.append(taken/prod)
        if prey_bio > 0: ratio.append(pred_bio/prey_bio)
        # 实际 PPMR：每个捕食者吃到的猎物加权体重 / 自身体重
        for i, lst in (by_pred or {}).items():
            if N[i] <= 0: continue
            # 按**能量贡献**加权：E_q = B_q · i_q，再乘猎物自己的体重。
            # 早先写成 B_q²·i，等于多乘一次生物量——大猎物被双重加权，
            # PPMR 算出 4.3（猎物是自身 4 倍），那是口径错，不是模型错。
            tot = sum(N[qq]*sp[qq]['m']*v for qq, v in lst)
            if tot <= 0: continue
            wm = sum(N[qq]*sp[qq]['m']*v*sp[qq]['m'] for qq, v in lst)/tot
            ppr = wm/max(sp[i]['m'], 1e-9)
            for lo, hi in BINS:
                if lo <= sp[i]['m'] < hi: ppmr[(lo, hi)].append(ppr); break

tot = sum(v[1] for v in alive.values()); a = sum(v[0] for v in alive.values())
print('=== 肉食者（纯肉食份额 ≥50%%）===')
print('  存活 %d/%d = %.0f%%   密度中位 %.4f 只/km²   体型—密度斜率 %.3f'
      % (a, tot, 100.0*a/max(tot,1), q([x for v in dens.values() for x in v], .5), sl(xs, ys)))
print('  %-12s %6s %7s %12s' % ('体重档', 'n', '存活率', '密度中位'))
for k in BINS:
    v = alive.get(k)
    if not v or not v[1]: continue
    print('  %-12s %6d %6.0f%% %12.4f'
          % ('%g–%g kg' % (k[0], min(k[1], 1e5)), v[1], 100.0*v[0]/v[1], q(dens.get(k, []), .5)))
print()
print('=== 捕食压力 ===')
print('  捕食者生物量 ÷ 猎物生物量   中位 %.1f%%  p10 %.1f%%  p90 %.1f%%'
      % (100*q(ratio,.5), 100*q(ratio,.1), 100*q(ratio,.9)))
print('  被拿走的肉 ÷ 猎物年生产量   中位 %.1f%%  p10 %.1f%%  p90 %.1f%%   （上限 PRED_HARVEST=55%%）'
      % (100*q(press,.5), 100*q(press,.1), 100*q(press,.9)))
print('  现生参照：捕食者/猎物生物量 0.3–1%%（塞伦盖蒂：狮+斑鬣狗约 40–50 kg/km²，'
      '有蹄类 5 000–8 000 kg/km²）；捕食压力 10–40%%')
print()
print('=== 实际捕食者-猎物比（猎物中位体重 ÷ 捕食者体重）===')
for k in BINS:
    v = ppmr.get(k)
    if not v: continue
    print('  捕食者 %-10s 中位 %.3f  p10 %.3f  p90 %.3f  （模型中心 1/6 = 0.167）'
          % ('%g–%g kg' % (k[0], min(k[1], 1e5)), q(v,.5), q(v,.1), q(v,.9)))
print()
print('=== 大型肉食者（≥500 kg）===')
for g0, v in sorted(big.items(), key=lambda kv: -kv[1][1])[:10]:
    print('  %-22s %4d/%4d = %3.0f%%  密度中位 %.5f'
          % (g0, v[0], v[1], 100.0*v[0]/max(v[1],1), q(v[2], .5)))
