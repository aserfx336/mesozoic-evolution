# -*- coding: utf-8 -*-
"""预计算「鸟臀目」体重档的玩家承载力表（与 build_player_table_mp.py 同一套模型）。

区别只有两处：
  · 11 档体重取鸟臀目体型梯子（小型化 IV 1 kg … 超巨型化 14000 kg，取自 data/ornith_tree.json）；
  · 缓存目录/文件名带体重表签名，不跟兽脚类表串档；输出 data/pt_raw/ptorn.js（window.PTABLE_ORNITH），
再由 tools/pack_ptdata.py 与兽脚类表合并压缩成 game/data/ptdata.js。

用法：
    python tools/build_player_table_orn.py                # 默认：切片区间内全部帧
    python tools/build_player_table_orn.py --frames 228   # 只算某几帧（调试）
"""
import argparse
import hashlib
import json
import os
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'pt_raw')
SRC = os.path.join(ROOT, 'data', 'ornith_tree.json')
DIET_TAGS = ['carn', 'omni', 'pisc', 'herb', 'piscf', 'insect']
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
                try:
                    out = G.insert_player(comm, p, biome, area, aridity=dry / 12.0, ma=ma)
                    n = out['N']
                    k = out.get('K', 0.0)
                except Exception:
                    n = k = 0.0
                # 与现有 ptable 同口径：K 落到 0 附近（数值地板）时用 N 顶替，
                # 否则共享体重档的 K 列会和 ptable 对不上（v2026.401 的兜底条件实际是 k<1）。
                if k < 1 and n > 1:
                    k = n
                cells.append([int(n), int(k)])
        rows[r['id']] = cells
    return ma, rows


CACHE = os.path.join(ROOT, 'data', 'pt_cache_orn')


def masses():
    d = json.load(open(SRC, encoding='utf-8'))
    ladder = list(d['series']['size'])
    kg = {x['id']: float(x['kg']) for x in d['sizeMassTable']}
    return [kg[i] for i in ladder]


def cache_path(ma, ms):
    sig = ','.join(str(x) for x in ms)
    h = hashlib.md5((sig + '|orn-v2').encode()).hexdigest()[:6]
    return os.path.join(CACHE, 'f%d_%s.json' % (ma, h))


def play_range():
    s = open(os.path.join(ROOT, 'game', 'data', 'events.js'), encoding='utf-8').read()
    obj = json.loads(s[s.index('{'):s.rindex('}') + 1])
    segs = obj['segs']
    return min(x['b'] for x in segs), max(x['a'] for x in segs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', default='', help='逗号分隔的 ma；空 = 全部 34 帧')
    ap.add_argument('--procs', type=int, default=8)
    a = ap.parse_args()
    ms = masses()
    s = open(os.path.join(ROOT, 'docs', 'guild', 'data.js'), encoding='utf-8').read()
    g = json.loads(s[s.index('{'):s.rindex('}') + 1])
    allma = [f['ma'] for f in g['frames']]
    want = [float(x) for x in a.frames.split(',') if x.strip()] or allma
    mas = [m for m in allma if m in set(want)]
    os.makedirs(CACHE, exist_ok=True)
    t0 = time.time()
    res = {}
    todo = []
    for ma in mas:
        p = cache_path(ma, ms)
        if os.path.exists(p):
            res[ma] = json.load(open(p, encoding='utf-8'))
        else:
            todo.append(ma)
    print('masses=%s' % ms, flush=True)
    print('已有缓存 %d 帧，待算 %d 帧' % (len(res), len(todo)), flush=True)
    if todo:
        with Pool(processes=min(a.procs, len(todo)), initializer=_init, initargs=(ms,)) as pool:
            for ma, rows in pool.imap_unordered(work, todo):
                res[ma] = rows
                json.dump(rows, open(cache_path(ma, ms), 'w', encoding='utf-8'), separators=(',', ':'))
                print('%d Ma 完成（%d/%d），%.1f 分' % (ma, len(res), len(mas), (time.time() - t0) / 60), flush=True)
    frames = [{'ma': ma, 'R': res[ma]} for ma in mas]
    lo, hi = play_range()
    frames = [f for f in frames if lo - 1e-6 <= f['ma'] <= hi + 1e-6]
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'ptorn.js')
    with open(p, 'w', encoding='utf-8') as fh:
        fh.write('window.PTABLE_ORNITH={base:0,mass:')
        json.dump(ms, fh)
        fh.write(',diet:%s,frames:' % json.dumps(DIET_TAGS))
        json.dump(frames, fh, separators=(',', ':'))
        fh.write('};\n')
    print('写出 %s  %.1f KB  %.1f 分' % (p, os.path.getsize(p) / 1024, (time.time() - t0) / 60), flush=True)


if __name__ == '__main__':
    main()
