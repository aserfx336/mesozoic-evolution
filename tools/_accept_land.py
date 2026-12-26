"""验收：各体型肉食玩家在每一帧能不能落脚。"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, niche_test as NT
import _probe_player as P

g = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                'data', 'guild_v1.json'), encoding='utf-8'))

def scan(ma, pm):
    F = min(g['frames'], key=lambda f: abs(f['ma'] - ma))
    p = NT.player_from_args(pm, 0.0, 1.0, 0.0, []); p['sea'] = 1.0
    tot = fit = 0
    for r in F['regions']:
        biome = r.get('biome') or '温带森林'
        area = r['area'] * G.AREA_UNIT
        comm = P.comm_of(r)
        if not comm: continue
        cm = [(s, N) for s, N in comm if abs(math.log(s['m'] / p['m'])) > 0.1]
        if not cm: cm = [(s, 0.0) for s, N in comm]
        out = G.insert_player(cm, p, biome, area, aridity=(r.get('dry', 0)) / 12.0)
        tot += 1
        if out['N'] > 0: fit += 1
    return fit, tot

for pm in (3, 8, 20, 200, 2000):
    row = []
    for ma in (228, 218, 208, 198, 168, 128, 98, 66):
        f, t = scan(ma, pm)
        row.append('%dMa %d/%d' % (ma, f, t))
    print('%5d kg  %s' % (pm, '  '.join(row)))
