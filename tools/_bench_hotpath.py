# -*- coding: utf-8 -*-
"""量一量「实时算」到底要多少 CPU：分三段计时。"""
import sys, os, time, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, guild_traits as GT, season as SE, niche_test as NT

t0 = time.time()
rm, br, by_id = G.load_all()
rec = G.record_counts(by_id)
occ = G.build_occ(rm, br, by_id)
corr = SE.load_corridor(rm, SE.land_of)
t_load = time.time() - t0
print('载入 + 建索引  %.2f s' % t_load)

# 区格总数
cells = sum(len(f['regions']) for f in rm['frames'])
print('帧 %d，区格总数 %d，平均每帧 %.0f 个区' % (len(rm['frames']), cells, cells / len(rm['frames'])))

# 取一帧，量装配 + 求解
fr = rm['frames'][-2]
fi = rm['frames'].index(fr)
dry_of = {r['id']: r.get('dry', 0) for r in fr['regions']}

t = time.time(); n_asm = 0; pools = []
for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
    pools.append((region, pool, ev, src))
    n_asm += 1
t_asm = time.time() - t
print('装配 %d 个区的物种池  %.2f s  (%.1f ms/区)  平均池 %d' %
      (n_asm, t_asm, t_asm / max(n_asm, 1) * 1000,
       sum(len(p) for _, p, _, _ in pools) / max(n_asm, 1)))

# 求解
t = time.time(); solved = []
for region, pool, ev, src in pools:
    biome = G.main_biome(region)
    area = region['area'] * G.AREA_UNIT
    dry = region.get('dry', 0)
    sp = G.build_species(pool, ev, rec)
    nb = corr[fi]
    nbmap = dict((k, v) for k, v in nb[region['id']])
    for s in sp:
        tg = SE.pick_target(s['m'], s['clade'], biome, dry, nb[region['id']], dry_of)
        s['mig'] = tg['to'] if tg else None
        s['sea'] = G.sea_of(s, biome, dry, ('m:' + s['mig']) if s['mig'] else 'r', nbmap)
    comm = G.solve_region(sp, biome, area, dry / 12.0)[0]
    solved.append((region, comm, biome, area, dry))
t_solve = time.time() - t
print('求解 %d 个区（群落平衡）  %.2f s  (%.1f ms/区)' %
      (n_asm, t_solve, t_solve / max(n_asm, 1) * 1000))

# 玩家插入：一个区、一档体型一个食性
t = time.time(); cnt = 0
for region, comm, biome, area, dry in solved[:20]:
    for pm in (8, 20, 60, 200, 600, 2000, 6000):
        for plant, meat in ((1, 0), (0.5, 0.5), (0, 1)):
            p = NT.player_from_args(pm, plant, meat, 0.0, []); p['sea'] = 1.0
            cm = [(s, N) for s, N in comm if abs(math.log(s['m'] / p['m'])) > 0.1]
            if not cm: cm = [(s, 0.0) for s, N in comm]
            G.insert_player(cm, p, biome, area, aridity=dry / 12.0)
            cnt += 1
t_ins = time.time() - t
print('插入玩家 %d 次  %.2f s  (%.2f ms/次)' % (cnt, t_ins, t_ins / cnt * 1000))
print()
print('全量 ptable 估算：区格 %d × 11 档 × 4 食性 = %d 次插入 ≈ %.0f 分钟（纯插入）'
      % (cells, cells * 44, cells * 44 * (t_ins / cnt) / 60))
