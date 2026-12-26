# -*- coding: utf-8 -*-
"""事实核查：这套算法的产出，对不对得上化石记录与现生群落。"""
import sys, os, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, intake as IT

rm, br, by_id = G.load_all()
rec = G.record_counts(by_id); occ = G.build_occ(rm, br, by_id)

def q(v,p):
    if not v: return 0.0
    v=sorted(v); k=(len(v)-1)*p; f=int(k); c=min(f+1,len(v)-1)
    return v[f]+(v[c]-v[f])*(k-f)

drop_att = [0,0]; drop_fill=[0,0]      # 被淘汰的：本区确证 / 类比补全
ns=[]; dens_big=[]; bm=[]
for ma in (228,168,123,66):
    fr=next(f for f in rm['frames'] if f['ma']==ma); fi=rm['frames'].index(fr)
    for region,pool,src,nf,ev in G.assemble_frame(fr,br,by_id,occ,fi):
        sp=G.build_species(pool,ev,rec)
        if not sp: continue
        biome=G.main_biome(region); area=region['area']*G.AREA_UNIT
        ch=G.channels_of(region) or G.EC.channels(biome); sh=G.flora_of(region,ma)
        N,diag=IT.solve_groups(sp,ch,area,biome,ma=ma,shares=sh)
        ns.append(sum(1 for x in N if x>=G.MVP_ABS))
        hb=0.0
        for i,s in enumerate(sp):
            att = s.get('ev')=='own'
            bucket = drop_att if att else drop_fill
            bucket[1]+=1
            if N[i] < G.MVP_ABS:
                bucket[0]+=1
                continue
            if G.diet_vec(s)[0]>=0.9 and s['m']>5000:
                dens_big.append(N[i]/area)
            if G.diet_vec(s)[0]>=0.9:
                hb += N[i]*s['m']/area
        bm.append(hb)

print('每区存活物种 中位 %.0f' % q(ns,.5))
print('被淘汰：本区有化石记录的 %d/%d = %.0f%%   类比补全的 %d/%d = %.0f%%'
      % (drop_att[0],drop_att[1],100.0*drop_att[0]/max(drop_att[1],1),
         drop_fill[0],drop_fill[1],100.0*drop_fill[0]/max(drop_fill[1],1)))
print('大型植食者（>5 吨）密度 中位 %.4f 只/km²   p10 %.4f  p90 %.4f'
      % (q(dens_big,.5), q(dens_big,.1), q(dens_big,.9)))
print('  （现生同体重典型值 0.087；非洲象 0.5–2，但那是现存量与古产量口径不同）')
print('植食生物量 中位 %.0f kg/km²' % q(bm,.5))
