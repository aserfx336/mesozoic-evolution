# -*- coding: utf-8 -*-
"""肉食层方案 A：能量流 + 体型限制相似性。

复用现有 PPMR 链接，不新建资源池：
    P_q    = N_q·m_q·pb(m_q)
    take_i = PRED_HARVEST · Σ_q P_q·w_iq/Σ_j w_jq
    N_i    = take_i / e_i
捕食者之间的排斥靠「体型比 < 2 且共享猎物 > 60%」剔除。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G

SHARE_MIN = 0.60        # 共享猎物超过这个比例，算同一个生态位
SIZE_RATIO = 2.0        # 体型比小于这个倍数，算同一个体型档


def prey_production(sp, N):
    return [N[i] * sp[i]['m'] * G.pb_ratio(sp[i]['m']) for i in range(len(sp))]


def take_by_predator(sp, N, links):
    """每个猎物按捕食者能力分配。返回每个物种拿到的能量（kg/yr）。"""
    n = len(sp)
    take = [0.0] * n
    by_prey = {}
    for (pi, qi, w) in links:
        by_prey.setdefault(qi, []).append((pi, w))
    prod = prey_production(sp, N)
    for qi, lst in by_prey.items():
        tot = sum(w for _, w in lst)
        if tot <= 0:
            continue
        pool = G.PRED_HARVEST * prod[qi]
        for pi, w in lst:
            take[pi] += pool * w / tot
    return take


def diet_overlap(sp, i, j, links):
    """两个捕食者的食物重叠（按链接权重向量的余弦）。"""
    wi, wj = {}, {}
    for (pi, qi, w) in links:
        if pi == i:
            wi[qi] = wi.get(qi, 0.0) + w
        if pi == j:
            wj[qi] = wj.get(qi, 0.0) + w
    if not wi or not wj:
        return 0.0
    num = sum(wi[k] * wj.get(k, 0.0) for k in wi)
    na = math.sqrt(sum(v * v for v in wi.values()))
    nb = math.sqrt(sum(v * v for v in wj.values()))
    return num / (na * nb) if na > 0 and nb > 0 else 0.0


def solve(sp, N0, links, iters=8, damp=0.5):
    """迭代：捕食者拿到的能量 → 数量；猎物被吃掉 → 减产。

    只更新捕食者（g in carn/omni/pisc），猎物 N 按被吃掉的份额折减。
    """
    n = len(sp)
    N = list(N0)
    carn = [i for i in range(n) if sp[i]['g'] in ('carn', 'omni', 'pisc')]
    if not carn:
        return N, []
    for _ in range(iters):
        take = take_by_predator(sp, N, links)
        new = list(N)
        for i in carn:
            want = take[i] / max(sp[i]['d'], 1e-9)
            new[i] = damp * want + (1 - damp) * N[i]
        # 猎物：被拿走的部分从生产量里扣，转化为 N 的折减
        prod = prey_production(sp, N)
        eaten = [0.0] * n
        tot_by_prey = {}
        for (pi, qi, w) in links:
            tot_by_prey[qi] = tot_by_prey.get(qi, 0.0) + w
        for (pi, qi, w) in links:
            t = tot_by_prey.get(qi, 0.0)
            if t > 0:
                eaten[qi] += G.PRED_HARVEST * prod[qi] * w / t
        for i in range(n):
            if i in carn or prod[i] <= 0:
                continue
            frac = min(G.PRED_HARVEST, eaten[i] / prod[i])
            new[i] = max(0.0, N[i] * (1.0 - frac))
        N = new
    # 限制相似性：体型相近 + 食物高度重叠 → 剔弱者
    kept = list(carn)
    changed = True
    while changed:
        changed = False
        for a in range(len(kept)):
            for b in range(a + 1, len(kept)):
                i, j = kept[a], kept[b]
                r = max(sp[i]['m'], sp[j]['m']) / max(min(sp[i]['m'], sp[j]['m']), 1e-9)
                if r > SIZE_RATIO:
                    continue
                if diet_overlap(sp, i, j, links) < SHARE_MIN:
                    continue
                weak = i if N[i] < N[j] else j
                kept.remove(weak)
                N[weak] = 0.0
                changed = True
                break
            if changed:
                break
    return N, kept
