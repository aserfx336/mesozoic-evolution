# -*- coding: utf-8 -*-
"""预计算玩家承载力表（多进程版）。

原来的单进程版 12 次/秒，34 帧要 54 分钟。瓶颈在 insert_player 本身
（两次 _solve_core + n² 竞争矩阵），不是数据加载，所以只能并行。
16 核机器上 8 进程约 6–8 分钟。

输出 data/pt_raw/ptable.js（构建中间产物，由 tools/pack_ptdata.py 合并压缩成 game/data/ptdata.js）：
    {mass:[11 档 kg], diet:['carn','omni','pisc','herb'],
     frames:[{ma, R:{R01:[N,O,K, N,O,K, ...]}}]}   # 每档 4 个食性，顺序 mass×diet
"""
import json
import hashlib
import os
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'pt_raw')
# 4 档食性（plant, meat, fish）：把 nodes 的 diet 增量（meat/fish/plant）
# 离散成有限档位。代表三元组与 game.js 的落档规则一一对应：
#   carn (0,1,0)  omni (0.35,0.65,0)  pisc (0,0.6,0.4)  herb (0.5,0.5,0)
# omni 的 (0.35,0.65) 经 diet_shares 后肉食份额 0.65 仍落 g=carn，
# 但它与 carn 的能量差异在 composition 的肠道扩张（plant 项），
# 与 same_as_player 里「carn/omni 互为同类」的处理一致。
DIET_TAGS = ['carn', 'omni', 'pisc', 'herb', 'piscf', 'insect']
# 第四元是取食方式（None = 用 defaults）：'滤食' 只对 pisc 有意义。
# 为什么要单独一列：滤食者吃 1–100 g 的箱，吞噬者吃 100 g–3 kg 的箱，
# 两者在群落里几乎不重叠（滤食者独占前三箱 = 鱼产量的 84%，吞噬者挤在
# 后三箱 = 13.5%）。不分开烘，玩家点了「无齿喙 + 半水生 + 中小型」也
# 查不到滤食的承载力，滤食在游戏里就只是一个词。
# 第五元是昆虫份额（0 = 不吃虫）。insect 列的配方是「肉 45% + 虫 55%」——
# 归一后昆虫占 55%，`player_from_args` 据此把 g 判成 'insect'，`diet_vec`
# 会给它 100% 的虫食份额（与群落里食虫物种同一套）。
DIETS = [(0.0, 1.0, 0.0, None, 0.0), (0.35, 0.65, 0.0, None, 0.0),
         (0.0, 0.6, 0.4, None, 0.0), (0.5, 0.5, 0.0, None, 0.0),
         (0.0, 0.6, 0.4, '滤食', 0.0), (0.0, 0.45, 0.0, None, 0.55)]

_G = None
_GUILD = None
_MASSES = None


def _init(masses):
    global _G, _GUILD, _MASSES
    import _probe_player as P
    _G = P.load_guild()
    _GUILD = P
    _MASSES = masses


def work(ma):
    import guild as G
    import niche_test as NT
    F = next(f for f in _G['frames'] if f['ma'] == ma)
    masses = _MASSES
    rows = {}
    for r in F['regions']:
        biome = r.get('b') or '温带森林'
        sea = r.get('sea', 1.0)
        dry = r.get('dry', 0)
        area = r['a'] * G.AREA_UNIT
        comm0 = _GUILD.comm_of(r)
        cells = []
        for m in masses:
            for plant, meat, fish, mode, insect in DIETS:
                p = NT.player_from_args(m, plant, meat, fish, [], insect=insect)
                if mode:
                    p['mode'] = mode
                p['sea'] = sea
                comm = [(s, N) for s, N in comm0 if not _GUILD.same_as_player(s, p)]
                if not comm:
                    cells.append([0, 0])
                    continue
                # 第二个值是「容量」K：含玩家群落里玩家能占到的资源量。
                # N 是**入侵**后的平衡量，稀有增长率 ≤ 0 时被清零
                # （「从外面挤不进来」）。但跨体型档是**原位换身**，玩家
                # 本来就在这儿，没有入侵这一步——500 kg 在 218 Ma 之后
                # 有一半的区 N=0，拿它当跨档目标就是一跨全灭。
                # 试过清零前的 LV 解：它也是 0（那些区真的没有正平衡点），
                # 所以只能用 K。K 已经含与现有物种的资源分配，不是裸容量。
                try:
                    out = G.insert_player(comm, p, biome, area, aridity=dry / 12.0,
                                          ma=ma)
                    n = out['N']
                    k = out.get('K', 0.0)
                except Exception:
                    n = k = 0.0
                # K 缺失兜底（v2026.401）：肉食的 K 走 `predation.solo_capacity`
                # （只认体型窗口内抓得到的猎物），N 走 `intake.allocate_once`——两套
                # 模型在 15% 的格子上打架：N 有几十上百万、K 落到 1e-9 地板，再被
                # int() 截成 0。K=0 会让「原位换体型」（game.js 的 useK）把目标算成 0、
                # 病害密度归零、繁盛度旧口径直接跳过该区。这里只在 K 缺失时用 N 顶替，
                # 其余格子原样不动（K>0 的格子一个数都不改）。
                if not (k > 0) and n > 0:
                    k = n
                # 只写 [平衡量 N, 容量 K]。原先中间还写了一个「区里其它物种
                # 总量 O」，但前端从来没人读它（见 docs/包体瘦身清单.md A1）。
                cells.append([int(n), int(k)])
        rows[r['id']] = cells
    return ma, rows


CACHE = os.path.join(ROOT, 'data', 'pt_cache')


def cache_path(ma, midx):
    """缓存文件名带体型档签名。

    原来只写 f<ma>.json，档位一改就会读到旧档位的缓存——11 档的表里
    塞着 5 档的数组，错位之后玩家越重承载力越高，比缺数据更难查。
    """
    # v5：食性从 2 档扩成 4 档（carn/omni/pisc/herb），单元 [N,O,K] 不变，
    # 但每档的列数从 2 变 4，旧缓存数组错位不能混用
    # v6：overlap 加肉食对猎物大小分化（SIGMA_PRED），N/K 全变，旧缓存作废
    # v7：食性改四通道（昆虫 5.0 MJ/g）+ 立地结构（冠层/奔跑），N/K 全变
    # v23：全库中文名按中文文献通行译名校正 25 条（颜地龙/拉佩托龙/鳄龙/分支龙…）
    # v24：批次 4 补 7 单元 / 24 属（北美 5 组 + 老人组 + 南非柯克伍德组），群落全变
    h = hashlib.md5((','.join(map(str, midx)) + '|v225').encode()).hexdigest()[:6]
    return os.path.join(CACHE, 'f%d_%s.json' % (ma, h))


def play_range():
    """切片实际会走到的年代区间，从 events.js 的段落表推。

    群落帧有 34 个（228→66 Ma），但一局只从 228 玩到 168。
    把 21 个走不到的帧写进 ptable 等于白塞 500 KB。
    """
    s = open(os.path.join(ROOT, 'game', 'data', 'events.js'), encoding='utf-8').read()
    obj = json.loads(s[s.index('{'):s.rindex('}') + 1])
    segs = obj['segs']
    return min(x['b'] for x in segs), max(x['a'] for x in segs)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', default='', help='逗号分隔的 ma；空 = 全部 34 帧')
    # 体型档索引（对应 axes.coel）。原先只算 2..6（0.84/3/20/50/300 kg），
    # 档外查端点，于是跨到 5000 kg 以上时承载力和 300 kg 一样，疆域不掉。
    # 现在 11 档全算，玩家走到哪一档都查得到真实解。
    ap.add_argument('--masses', default='0,1,2,3,4,5,6,7,8,9,10',
                    help='逗号分隔的体型档索引，默认全部 11 档')
    ap.add_argument('--emit', default='play', choices=('play', 'all'),
                    help='写出哪些帧：play = 只写切片区间（默认），all = 全 34 帧')
    a = ap.parse_args()
    nd = json.load(open(os.path.join(ROOT, 'data', 'nodes_v103.json'), encoding='utf-8'))
    ax = nd['axes']['axes']['coel']
    midx = [int(x) for x in a.masses.split(',')]
    masses = [ax[i]['kg'] for i in midx]
    s = open(os.path.join(ROOT, 'docs', 'guild', 'data.js'), encoding='utf-8').read()
    g = json.loads(s[s.index('{'):s.rindex('}') + 1])
    allma = [f['ma'] for f in g['frames']]
    want = [float(x) for x in a.frames.split(',') if x.strip()] or allma
    mas = [m for m in allma if m in set(want)]
    os.makedirs(CACHE, exist_ok=True)
    t0 = time.time()
    res = {}
    # 已算过的帧直接读缓存，断了不用从头再来
    todo = []
    for ma in mas:
        p = cache_path(ma, midx)
        if os.path.exists(p):
            res[ma] = json.load(open(p, encoding='utf-8'))
        else:
            todo.append(ma)
    print('已有缓存 %d 帧，待算 %d 帧' % (len(res), len(todo)), flush=True)
    if todo:
        with Pool(processes=min(8, len(todo)), initializer=_init, initargs=(masses,)) as pool:
            for ma, rows in pool.imap_unordered(work, todo):
                res[ma] = rows
                json.dump(rows, open(cache_path(ma, midx), 'w', encoding='utf-8'),
                          separators=(',', ':'))
                print('%d Ma 完成（%d/%d），%.1f 分' % (ma, len(res), len(mas),
                                                     (time.time() - t0) / 60), flush=True)
    frames = [{'ma': ma, 'R': res[ma]} for ma in mas]
    if a.emit == 'play':
        lo, hi = play_range()
        keep = [f for f in frames if lo - 1e-6 <= f['ma'] <= hi + 1e-6]
        if keep:
            print('只写切片区间 %.0f–%.0f Ma：%d → %d 帧' % (hi, lo, len(frames), len(keep)))
            frames = keep
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'ptable.js')
    with open(p, 'w', encoding='utf-8') as fh:
        fh.write('window.PTABLE={base:%d,mass:' % midx[0])
        json.dump(masses, fh)
        fh.write(',diet:%s,frames:' % json.dumps(DIET_TAGS))
        json.dump(frames, fh, separators=(',', ':'))
        fh.write('};\n')
    print('写出 %s  %.1f KB  %.1f 分' % (p, os.path.getsize(p) / 1024, (time.time() - t0) / 60))


if __name__ == '__main__':
    main()
