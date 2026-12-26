# -*- coding: utf-8 -*-
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, intake as IT
rm,br,by_id=G.load_all(); rec=G.record_counts(by_id); occ=G.build_occ(rm,br,by_id)
def q(v,p):
    if not v: return 0.0
    v=sorted(v); k=(len(v)-1)*p; f=int(k); c=min(f+1,len(v)-1)
    return v[f]+(v[c]-v[f])*(k-f)
def sl(xs,ys):
    n=len(xs)
    if n<3: return 0.0
    mx=sum(xs)/n; my=sum(ys)/n
    return sum((x-mx)*(y-my) for x,y in zip(xs,ys))/max(sum((x-mx)**2 for x in xs),1e-12)
for frac in (0.01, 0.02, 0.05, 0.10, 0.20):
    G.DENSITY_FRAC = frac
    ns=[]; bm=[]; dom=[]; tot=0; alive=0; xc=[];yc=[]; xh=[];yh=[]
    for ma in (228,168,123,66):
        fr=next(f for f in rm['frames'] if f['ma']==ma); fi=rm['frames'].index(fr)
        for region,pool,src,nf,ev in G.assemble_frame(fr,br,by_id,occ,fi):
            sp=G.build_species(pool,ev,rec)
            if not sp: continue
            biome=G.main_biome(region); area=region['area']*G.AREA_UNIT
            ch=G.channels_of(region) or G.EC.channels(biome); sh=G.flora_of(region,ma)
            N,_=IT.solve_groups(sp,ch,area,biome,ma=ma,shares=sh)
            k=sum(1 for x in N if x>=G.MVP_ABS); ns.append(k); tot+=len(sp); alive+=k
            hb=0.0; mx=0.0
            for i,s in enumerate(sp):
                if N[i]<G.MVP_ABS: continue
                dv=G.diet_vec(s); b=N[i]*s['m']/area
                ph=dv[0]>=0.9 and dv[3]<0.02 and dv[1]<0.05
                pc=dv[1]>=0.9 and dv[0]<0.05 and dv[2]<0.05 and dv[3]<0.1
                if ph:
                    hb+=b; mx=max(mx,b)
                    xh.append(math.log10(s['m'])); yh.append(math.log10(max(N[i]/area,1e-12)))
                elif pc:
                    xc.append(math.log10(s['m'])); yc.append(math.log10(max(N[i]/area,1e-12)))
            bm.append(hb); dom.append(mx/hb if hb>0 else 0)
    print('密度下限=现生×%.2f  每区 %4.1f  存活 %3.0f%%  生物量 %4.0f  优势度 %.3f  达穆思 %.3f  纯肉食 %.3f'
          %(frac, q(ns,.5), 100.0*alive/tot, q(bm,.5), q(dom,.5), sl(xh,yh), sl(xc,yc)))
