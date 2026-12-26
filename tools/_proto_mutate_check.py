# -*- coding: utf-8 -*-
import os, sys, json, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _proto_mutate as M

CHAIN_SETS = [{'宽阔兽脚类', '坚尾龙类'}, {'宽阔兽脚类', '坚尾龙类', '虚骨龙类', '手盗龙类'}]
bad = []
for ch in CHAIN_SETS:
    for mass in (20.0, 200.0, 1500.0):
        for n, extra in M.pool(set(), ch, mass):
            if n.get('irreversible') or n.get('massStep') or (set(n.get('own') or []) & ch):
                bad.append((ch, mass, n['id']))
print('禁区泄漏', len(bad), bad[:5])

# 中后期：给一堆已买节点，看池子多大
def rand_owned(ch, mass, k, seed):
    rng = random.Random(seed)
    owned = set()
    for _ in range(k):
        cand = M.pool(owned, ch, mass)
        if not cand: break
        n, ex = rng.choice(cand)
        owned.add(n['id'])
        owned.update(ex)
    return owned

for k in (0, 5, 10, 15, 20):
    sizes = []
    for seed in range(30):
        o = rand_owned(CHAIN_SETS[1], 200.0, k, seed)
        sizes.append(len(M.pool(o, CHAIN_SETS[1], 200.0)))
    print('已买 %2d 个 → 变异候选池 中位 %2d  最小 %2d  最大 %2d'
          % (k, sorted(sizes)[len(sizes)//2], min(sizes), max(sizes)))

# 一局里变异出现次数：每帧 p = 0.35 * 0.75^n
print()
for p0 in (0.35, 0.45):
    tot = 0; dist = collections.Counter()
    for _ in range(4000):
        n = 0; got = 0
        for _f in range(34):
            if random.random() < p0 * (0.75 ** got):
                got += 1
            n += 1
        dist[got] += 1; tot += got
    print('每帧基础率 %.2f（随已获得次数 ×0.75 递减）→ 34 帧期望 %.1f 次' % (p0, tot / 4000),
          '分布', dict(sorted(dist.items())[:8]))
