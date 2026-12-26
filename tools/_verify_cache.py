# -*- coding: utf-8 -*-
"""验证 need_by_channel 缓存没有改变求解结果：抽帧重算，与在册 guild_v1 对比。"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, season as SE

rm, br, by_id = G.load_all()
corr = SE.load_corridor(rm, SE.land_of)
rec = G.record_counts(by_id)
occ = G.build_occ(rm, br, by_id)
old = json.load(open('data/guild_v1.json', encoding='utf-8'))
oldF = {round(f['ma']): f for f in old['frames']}

for ma in (208, 128, 66):
    fr = min(rm['frames'], key=lambda f: abs(f['ma'] - ma))
    fi = rm['frames'].index(fr)
    dry_of = {r['id']: r.get('dry', 0) for r in fr['regions']}
    nb = corr[fi]        # 与主线同一个数据源（缓存文件），否则比的是两套走廊
    mx = 0.0; ncell = 0; diff = []
    for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
        biome = G.main_biome(region); area = region['area'] * G.AREA_UNIT
        dry = region.get('dry', 0)
        sp = G.build_species(pool, ev, rec)
        nbmap = dict((k, v) for k, v in nb[region['id']])
        for s in sp:
            tg = SE.pick_target(s['m'], s['clade'], biome, dry, nb[region['id']], dry_of)
            s['mig'] = tg['to'] if tg else None
            s['sea'] = G.sea_of(s, biome, dry, ('m:' + s['mig']) if s['mig'] else 'r', nbmap)
        comm = G.solve_region(sp, biome, area, dry / 12.0)[0]
        ncell += 1
        new = {d['name']: N for d, N in comm}
        o = oldF.get(round(fr['ma']), {})
        oc = None
        for r2 in o.get('regions', []):
            if r2['id'] == region['id']:
                oc = {e[0]: e[1] for e in (r2.get('sp') or [])}
                break
        if oc is None:
            continue
        s1, s2 = set(new), set(oc)
        if s1 != s2:
            diff.append((region['id'], sorted(s1 - s2)[:3], sorted(s2 - s1)[:3]))
        for k in s1 & s2:
            d = abs(new[k] - oc[k]) / max(abs(oc[k]), 1e-12)
            mx = max(mx, d)
    print('%d Ma：%d 个区，物种集合差异 %d 个，数量最大相对偏差 %.2e'
          % (fr['ma'], ncell, len(diff), mx))
    for d in diff[:3]:
        print('     ', d)
