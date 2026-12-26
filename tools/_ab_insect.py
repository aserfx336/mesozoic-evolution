# -*- coding: utf-8 -*-
"""虫食层 A/B：关掉虫食通道（供给置 0 + 不判虫食近位）对比打开。"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, intake as IT, insects as IQ

OFF = os.environ.get('NO_INSECT') == '1'
if OFF:
    IQ.hide_shares = lambda T=None, dry=None: [0.0, 0.0, 0.0, 0.0]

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
    num = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    den = sum((x-mx)**2 for x in xs)
    return num/den if den else 0.0

bm=[]; dom=[]; coex=[]; nh_all=[]
xs_h=[]; ys_h=[]; xs_c=[]; ys_c=[]
alive={}; nreg=0
t0=time.time()
for fr in rm['frames']:
    fi = rm['frames'].index(fr); ma = fr['ma']
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        sp = G.build_species(pool, ev, rec)
        if not sp: continue
        biome = G.main_biome(region); area = region['area']*G.AREA_UNIT
        ch = G.channels_of(region) or G.EC.channels(biome)
        shares = G.flora_of(region, ma)
        N,_ = IT.solve_groups(sp, ch, area, biome, ma=ma, shares=shares)
        nreg += 1
        hb=0.0; mx=0.0; nh=0; ntot=0
        for i,s in enumerate(sp):
            dv = G.diet_vec(s)
            # 纯肉食：肉食份额 ≥0.9，其余通道（含残留昆虫尾巴）都算杂质
            pure_carn = dv[1] >= 0.9 and dv[0] < 0.05 and dv[2] < 0.05 and dv[3] < 0.1
            pure_herb = dv[0] >= 0.9 and dv[3] < 0.02 and dv[1] < 0.05
            kind = '肉食' if pure_carn else ('植食' if pure_herb else
                   '虫食' if dv[3] >= 0.12 else '混食')
            a = alive.setdefault(kind, [0,0]); a[1] += 1
            if N[i] <= 0: continue
            a[0] += 1; ntot += 1
            b = N[i]*s['m']/area
            if pure_herb:
                hb += b; nh += 1; mx = max(mx, b)
                xs_h.append(math.log10(s['m'])); ys_h.append(math.log10(max(N[i]/area,1e-12)))
            elif pure_carn:
                xs_c.append(math.log10(s['m'])); ys_c.append(math.log10(max(N[i]/area,1e-12)))
        if hb > 0: bm.append(hb); dom.append(mx/hb); coex.append(nh)
        nh_all.append(ntot)
dt = time.time()-t0
tag = '虫食关闭' if OFF else '虫食打开'
print('[%s] 区 %d  %.1f 秒（%.1f ms/区）' % (tag, nreg, dt, 1000*dt/nreg))
print('  植食生物量 中位 %.0f   优势度 %.3f   共存植食 %.1f'
      % (q(bm,.5), q(dom,.5), q(coex,.5)))
print('  每区物种数 中位 %.0f   达穆思 %.3f(n=%d)  纯肉食 %.3f(n=%d)'
      % (q(nh_all,.5), sl(xs_h,ys_h), len(xs_h), sl(xs_c,ys_c), len(xs_c)))
print('  存活：' + '  '.join('%s %.0f%%(%d/%d)' % (k,100.0*v[0]/max(v[1],1),v[0],v[1])
                            for k,v in sorted(alive.items())))
