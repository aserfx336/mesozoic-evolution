# -*- coding: utf-8 -*-
"""虫食层事实核查：存活、体型—密度、温度响应、巨爪类群。"""
import sys, os, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, intake as IT, insects as IQ, eco_capacity as EC

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id); occ = G.build_occ(rm, br, by_id)

def q(v, p):
    if not v: return 0.0
    v = sorted(v); k = (len(v)-1)*p; f = int(k); c = min(f+1, len(v)-1)
    return v[f] + (v[c]-v[f])*(k-f)

BINS = [(0, 0.1), (0.1, 1), (1, 10), (10, 100), (100, 1e9)]
alive = collections.defaultdict(lambda: [0, 0])   # 体型段 [活, 总]
dens = collections.defaultdict(list)
byT = collections.defaultdict(lambda: [0, 0])
claw = collections.defaultdict(lambda: [0, 0])
claw_d = collections.defaultdict(list)
mat = collections.defaultdict(list)               # 基质 → 兑现率份额
xs = []; ys = []

for fr in rm['frames']:
    fi = rm['frames'].index(fr); ma = fr['ma']
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        sp = G.build_species(pool, ev, rec)
        if not sp: continue
        biome = G.main_biome(region); area = region['area']*G.AREA_UNIT
        ch = G.channels_of(region) or EC.channels(biome)
        sh = G.flora_of(region, ma)
        N, _ = IT.solve_groups(sp, ch, area, biome, ma=ma, shares=sh)
        T = region.get('T')
        band = '<10' if (T is not None and T < 10) else ('>=24' if (T and T >= 24) else '10-24')
        for i, s in enumerate(sp):
            dv = G.diet_vec(s)
            if dv[3] < 0.10: continue
            for lo, hi in BINS:
                if lo <= s['m'] < hi: key = (lo, hi); break
            else:
                continue
            alive[key][1] += 1
            byT[band][1] += 1
            if N[i] <= 0: continue
            alive[key][0] += 1
            byT[band][0] += 1
            d = N[i]/area
            dens[key].append(d)
            xs.append(math.log10(s['m'])); ys.append(math.log10(max(d, 1e-12)))
            # 巨爪类群（阿尔瓦兹龙类）
            g0 = s['name'].split(' ')[0]
            if g0 in ('Mononykus', 'Shuvuuia', 'Haplocheirus', 'Parvicursor',
                      'Patagonykus', 'Alvarezsaurus', 'Xiyunykus', 'Bannykus'):
                claw[g0][1] += 1
                if N[i] > 0: claw[g0][0] += 1
                claw_d[g0].append(d)

def sl(a, b):
    n = len(a)
    if n < 3: return 0.0
    mx = sum(a)/n; my = sum(b)/n
    return sum((x-mx)*(y-my) for x, y in zip(a, b))/max(sum((x-mx)**2 for x in a), 1e-12)

print('=== 食虫者（虫食份额 ≥10%%）===')
tot = sum(v[1] for v in alive.values()); a = sum(v[0] for v in alive.values())
print('  总存活 %d/%d = %.0f%%   密度中位 %.2f 只/km²  体型—密度斜率 %.3f'
      % (a, tot, 100.0*a/max(tot,1), q([x for v in dens.values() for x in v], .5), sl(xs, ys)))
print('  %-12s %6s %6s %7s %10s' % ('体型段', 'n', '存活', '存活率', '密度中位'))
for k in BINS:
    v = alive.get(k)
    if not v or not v[1]: continue
    print('  %-12s %6d %6d %6.0f%% %10.2f'
          % ('%g–%g kg' % (k[0], min(k[1], 1e5)), v[1], v[0], 100.0*v[0]/v[1],
             q(dens.get(k, []), .5)))
print('  按温度：' + '  '.join('%s %.0f%%(%d/%d)' % (k, 100.0*v[0]/max(v[1],1), v[0], v[1])
                              for k, v in sorted(byT.items())))
print()
print('=== 阿尔瓦兹龙类（巨爪）===')
for g0, v in sorted(claw.items()):
    print('  %-14s %4d/%4d = %3.0f%%  密度中位 %.3f'
          % (g0, v[0], v[1], 100.0*v[0]/max(v[1],1), q(claw_d[g0], .5)))

print()
print('=== 四类基质上的能力（按真实形态与节点）===')
import guild_traits as GT
rows = [('Mononykus', None), ('Shuvuuia', None), ('Fruitafossor', None),
        ('Anurognathus', None), ('30 克通用', (0.03, (0,0,0,0,0), set()))]
for nm, raw in rows:
    if raw:
        m, eq, ow = raw
        args = {'name': nm, 'm': m, 'eq': eq, 'clade': '兽脚类', 'owned': ow}
    else:
        t = GT.lookup(nm)
        if not t: continue
        key = nm.split(' ')[0]
        ow = set(GT.GUILD_OWNED[t[2]])
        if key in GT.CLAW_TAXA: ow.add('巨型前爪')
        args = {'name': nm, 'm': t[1], 'eq': G._eq_vec(nm), 'clade': t[4], 'owned': ow}
    c = IQ.capacity(args)
    print('  %-14s %7.2f kg  空中 %.2f  叶面 %.2f  地表 %.2f  枯木 %.2f   兑现率 %.2f'
          % (nm, args['m'], c[0], c[1], c[2], c[3], IQ.insect_gain(args, 25, 3)))
