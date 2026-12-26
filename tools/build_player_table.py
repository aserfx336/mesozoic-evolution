# -*- coding: utf-8 -*-
"""预计算玩家在每个 (帧, 区, 体重档, 食性) 的平衡数量。

为什么要预计算而不是在 JS 里重写求解器：真正的求解器是三层反馈不动点
（竞争 LV + 捕食压力 + 恐惧折减 + 通道上限），移植到 JS 必然走样，
而走样了没人能发现——它只是安静地给出另一个数。放到构建期跑，
前端只做查表与插值，数值就只有一份来源。

「玩家即腔骨龙形类」的处理：群落里与玩家同体重（±10%）同食性的本地种群，
不算竞争者，算**你自己**。不做这一步，228 Ma 的 R10 会解出 N=0
（与腔骨龙重叠 1.00，完全竞争排斥），开局第一秒就死。

输出 game/data/ptable.js
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _probe_player as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'game', 'data')

DIET_TAGS = ['carn', 'omni', 'pisc', 'herb']
DIETS = [(0.0, 1.0, 0.0), (0.35, 0.65, 0.0), (0.0, 0.6, 0.4), (0.5, 0.5, 0.0)]


def main():
    g = P.load_guild()
    nd = json.load(open(os.path.join(ROOT, 'data', 'nodes_v103.json'), encoding='utf-8'))
    ladder = nd['axes']['axes']['coel']
    masses = [x['kg'] for x in ladder]

    # 群落只建一次：一个区 22 次求解复用同一批物种对象。
    # 不缓存时 12 次/秒（community_of 里的 energy_profile 被重复算了 22 遍），
    # 缓存后 60+ 次/秒——34 帧从 54 分钟降到 10 分钟出头。
    import guild as G
    import niche_test as NT
    import math

    frames = []
    t0 = time.time()
    total = 0
    for F in g['frames']:
        ma = F['ma']
        rows = {}
        for r in F['regions']:
            biome = r.get('b') or '温带森林'
            sea = r.get('sea', 1.0)
            dry = r.get('dry', 0)
            area = r['a'] * G.AREA_UNIT
            comm0 = P.comm_of(r)
            cells = []
            for m in masses:
                for plant, meat, fish in DIETS:
                    p = NT.player_from_args(m, plant, meat, fish, [])
                    p['sea'] = sea
                    comm = [(s, N) for s, N in comm0 if not P.same_as_player(s, p)]
                    if not comm:
                        cells.append([0, 0, 0])
                        continue
                    others = sum(N for _, N in comm)
                    try:
                        res = G.insert_player(comm, p, biome, area, aridity=dry / 12.0)
                        n = res['N']
                        k = res.get('K', 0.0)     # 跨档用容量，不用入侵平衡量
                    except Exception:
                        n = k = 0.0
                    cells.append([int(n), int(others), int(k)])
                    total += 1
            rows[r['id']] = cells
        frames.append({'ma': ma, 'R': rows})
        print('帧 %d Ma 完成，累计 %d 次，%.1f 分' % (ma, total, (time.time() - t0) / 60), flush=True)

    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'ptable.js')
    with open(p, 'w', encoding='utf-8') as fh:
        fh.write('window.PTABLE={base:0,mass:')
        json.dump(masses, fh)
        fh.write(',diet:%s,frames:' % json.dumps(DIET_TAGS))
        json.dump(frames, fh, separators=(',', ':'))
        fh.write('};\n')
    print('写出 %s  %.1f KB  共 %d 次求解  %.1f 分' % (p, os.path.getsize(p) / 1024, total,
                                                   (time.time() - t0) / 60))


if __name__ == '__main__':
    main()
