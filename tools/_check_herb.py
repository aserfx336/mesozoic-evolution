# -*- coding: utf-8 -*-
"""植食层事实核查：把模型产出与现生/化石参照逐项对照。"""
import sys, os, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, intake as IT, habitat as HB

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id); occ = G.build_occ(rm, br, by_id)

def q(v, p):
    if not v: return 0.0
    v = sorted(v); k = (len(v)-1)*p; f = int(k); c = min(f+1, len(v)-1)
    return v[f] + (v[c]-v[f])*(k-f)

def sl(xs, ys):
    n = len(xs)
    if n < 3: return 0.0
    mx = sum(xs)/n; my = sum(ys)/n
    return sum((x-mx)*(y-my) for x, y in zip(xs, ys))/max(sum((x-mx)**2 for x in xs), 1e-12)

# 体型分段（公斤）
BINS = [(0, 1), (1, 10), (10, 100), (100, 1000), (1000, 10000), (10000, 1e9)]
bin_dens = collections.defaultdict(list)
xs = []; ys = []
by_biome = collections.defaultdict(lambda: {'bm': [], 'n': [], 'dom': []})
by_diet = collections.Counter()
dom_list = []
for fr in rm['frames']:
    fi = rm['frames'].index(fr); ma = fr['ma']
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        sp = G.build_species(pool, ev, rec)
        if not sp: continue
        biome = G.main_biome(region); area = region['area']*G.AREA_UNIT
        N, _ = IT.solve_groups(sp, G.channels_of(region) or G.EC.channels(biome),
                               area, biome, ma=ma, shares=G.flora_of(region, ma))
        hb = 0.0; mx = 0.0; nh = 0
        for i, s in enumerate(sp):
            dv = G.diet_vec(s)
            if N[i] <= 0: continue
            if dv[0] < 0.9: continue
            b = N[i]*s['m']/area
            hb += b; nh += 1
            mx = max(mx, b)
            d = N[i]/area
            xs.append(math.log10(s['m'])); ys.append(math.log10(max(d, 1e-12)))
            for lo, hi in BINS:
                if lo <= s['m'] < hi:
                    bin_dens[(lo, hi)].append((s['m'], d)); break
        if hb > 0:
            by_biome[biome]['bm'].append(hb)
            by_biome[biome]['n'].append(nh)
            by_biome[biome]['dom'].append(mx/hb)

print('=== 体型—密度（纯植食者，n=%d）===' % len(xs))
print('  达穆思斜率 %.3f   （目标 −0.75±0.15）' % sl(xs, ys))
print()
print('%-16s %6s %11s %11s %8s' % ('体型段', 'n', '模型密度中位', '现生参照', '比值'))
for lo, hi in BINS:
    v = bin_dens.get((lo, hi))
    if not v or len(v) < 10: continue
    m = math.sqrt(max(lo, 0.5)*min(hi, 1e5))     # 几何中点
    ref = 100.0*m**-0.75
    med = q([d for _, d in v], .5)
    lab = '%g–%g kg' % (lo, min(hi, 1e5))
    print('%-16s %6d %11.4f %11.4f %8.2f' % (lab, len(v), med, ref, med/ref if ref else 0))
print()
print('=== 各生境（面积加权前，按区中位）===')
for b, d in sorted(by_biome.items(), key=lambda kv: -len(kv[1]['bm'])):
    if len(d['bm']) < 15: continue
    print('  %-12s 区 %4d  生物量 %6.0f  共存 %4.1f  优势度 %.3f'
          % (b, len(d['bm']), q(d['bm'], .5), q(d['n'], .5), q(d['dom'], .5)))
