# -*- coding: utf-8 -*-
"""肉食层：折算系数法。

    E_i = Σ_q B_q · i_iq

    B_q   = N_q · m_q                             猎物生物量（kg/km²）
    i_iq  = (P/B)_q · PRED_HARVEST · c_iq / Σ_j c_jq

`i_iq` 就是「捕食者 i 每年能从猎物 q 的生物量里拿走多大比例」，量纲 yr⁻¹。
它由三样东西决定：

1. **取食能力** `c_iq`：体型匹配（PPMR 高斯）× 生境可达（reach）
   × 大体型捡漏折扣 × 协同围猎
2. **分食**：`c_iq / Σ_j c_jq`——同一个猎物被多个捕食者吃时，按能力分
3. **猎物的周转**：`(P/B)_q · PRED_HARVEST`——每年只有生产量的一部分可被拿走

守恒：`Σ_i i_iq = (P/B)_q · PRED_HARVEST`，即任何猎物被拿走的总量
不超过其年生产量的 55%。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G
import intake as IT

OVERSIZE_EXP = 3.0      # 猎物比捕食者大时的捡漏折扣
COOP_K = 0.35           # 协同围猎
COOP_CAP = 2.0
W_FLOOR = 1e-4          # 能力低于此值不建链接

# 体型因子：折算系数要带 m^-0.25。
#
# Carbone & Gittleman 2002 (Science 295:2273) 对 25 种食肉目的实测：
#   · 10,000 kg 猎物支撑约 90 kg 捕食者——**与捕食者体重无关**
#   · 捕食者数量 / 猎物生物量 ∝ m^-1.05
#   · 捕食者数量 / 猎物生产力 ∝ m^-0.75
#
# 第一条是关键：捕食者**生物量**与体重无关 ⇒ B_i = N_i·m_i 恒定
# ⇒ E_i ∝ m^-0.25（因为 B_i = E_i·m_i/e_i，而 e_i ∝ m^0.75）。
# 所以每只捕食者从单位猎物生物量里拿走的比例必须乘 m^-0.25——
# 大动物单位体重的觅食速率更低（Kleiber 的 m^-0.25 镜像）。
#
# 不加这一项，E_i ∝ m^0.6，摊到 e_i ∝ m^0.75 上只剩 N ∝ m^-0.15，
# 实测肉食者 Damuth 只有 -0.11（目标 -1.0 对生物量 / -0.75 对生产力）。
SIZE_EXP = -0.25
M_REF = 100.0           # kg，标定参考体重


def capacity(p, q):
    """捕食者 p 对猎物 q 的取食能力 c_pq（无量纲）。

    四个因子，每个都对应一件能观测的事：
      ppmr   体型匹配——峰在 p 体重的 1/100，对数正态
      reach  生境可达——猎物待的介质超出捕食者能到的范围就打折（不对称）
      size   猎物比捕食者大时的捡漏折扣 (m_p/m_q)^3
      coop   群居捕食者的协同加成
    """
    r = p['m'] / max(q['m'], 1e-9)
    c0 = G.ppmr_center(p['m'])
    if r < c0 / G.PPMR_SPAN or r > c0 * G.PPMR_SPAN:
        return 0.0
    w = math.exp(-(math.log(r / c0) ** 2) / (2 * G.PPMR_SIGMA ** 2))
    if w < W_FLOOR:
        return 0.0
    if r < 1.0:
        w *= r ** OVERSIZE_EXP          # 猎物更大：只能捡漏
    w *= IT.reach(p, q)                 # 生境重叠
    ng = p.get('ng', 1)
    if ng > 1:
        w *= min(COOP_CAP, 1.0 + COOP_K * math.log(ng))
    return w


def build_links(sp):
    """返回 [(捕食者 i, 猎物 j, 能力 c_ij)]，以及每个猎物的能力总和。"""
    n = len(sp)
    links = []
    for i in range(n):
        if sp[i]['g'] not in ('carn', 'omni', 'pisc'):
            continue
        for j in range(n):
            if i == j:
                continue
            c = capacity(sp[i], sp[j])
            if c > 0:
                links.append((i, j, c))
    return links


def fold_coeffs(sp, links):
    """折算系数 i_iq（yr⁻¹）。返回 ({(i,q): coeff}, {q: 总系数})。"""
    tot = {}
    for (i, q, c) in links:
        tot[q] = tot.get(q, 0.0) + c
    # 有效能力 = 原始能力 × 体型因子；归一化仍按每个猎物做，守恒不变
    eff = {(i, q): c * (max(sp[i]['m'], 1e-6) / M_REF) ** SIZE_EXP
           for (i, q, c) in links}
    tot = {}
    for (i, q), c in eff.items():
        tot[q] = tot.get(q, 0.0) + c
    out = {}
    for (i, q), c in eff.items():
        t = tot.get(q, 0.0)
        if t > 0:
            pb = G.pb_ratio(sp[q]['m'])
            out[(i, q)] = pb * G.PRED_HARVEST * c / t
    return out, tot


def energy(sp, N, links):
    """E_i = Σ_q B_q · i_iq。返回每个物种拿到的肉食能量（kg/yr per km²）。"""
    n = len(sp)
    coef, _ = fold_coeffs(sp, links)
    E = [0.0] * n
    for (i, q), v in coef.items():
        E[i] += N[q] * sp[q]['m'] * v
    return E, coef


def solve(sp, N0, links=None, iters=40, damp=0.4, tol=1e-4):
    """迭代到「拿到的能量 / 每只需求」稳定。

    捕食者：N_i = E_i / e_i
    猎物：  被拿走的那部分从生物量里扣（扣的是生产量份额，不是全部生物量）
    """
    n = len(sp)
    N = list(N0)
    if links is None:
        links = build_links(sp)
    coef, tot = fold_coeffs(sp, links)
    is_pred = [sp[i]['g'] in ('carn', 'omni', 'pisc') for i in range(n)]
    # 每个猎物被拿走的总比例
    loss = {q: sum(coef.get((i, q), 0.0) for i in range(n) if (i, q) in coef)
            for q in tot}
    for _ in range(iters):
        E = [0.0] * n
        for (i, q), v in coef.items():
            E[i] += N[q] * sp[q]['m'] * v
        new = list(N)
        for i in range(n):
            if is_pred[i] and sp[i]['d'] > 0:
                new[i] = damp * (E[i] / sp[i]['d']) + (1 - damp) * N[i]
        # 猎物存量**不更新**。i_iq 是「每年从生物量里拿走的比例」，
        # 拿的是生产量，不是存量——PRED_HARVEST=0.55 本身已经把取食限制在
        # 可持续范围内。之前每轮乘 (1−loss)，40 轮后小猎物被累积清零，
        # 结果只剩大捕食者，Damuth 斜率被翻成正的（+0.11）。
        _ = loss
        moved = max(abs(new[i] - N[i]) for i in range(n)) if n else 0.0
        N = new
        if moved < tol * max(1.0, max(N)):
            break
    return N, coef


# ── Carbone 规则的直接实现 ────────────────────────────────────
# Carbone & Gittleman 2002 的核心实测：**10,000 kg 猎物支撑 90 kg 捕食者，
# 与捕食者体重无关**。写成公式就是
#
#     B_pred_i = CARBONE_K · B_avail_i        （B_avail 是该捕食者可及的猎物生物量）
#     N_i      = B_pred_i / m_i
#
# 这一条比「折算系数」强的地方在于：它**不能被归一化抵消**。
# 折算系数 `i_iq = pb·0.55·c/Σc` 在单一捕食者独占猎物时恒等于 pb·0.55，
# 与体型无关；加 `m^-0.25` 也只是在「多个捕食者争同一猎物」时才起作用。
# 实测把指数从 -0.25 扫到 -1.05，肉食者 Damuth 只从 -0.123 变到 -0.199。
#
# 而 `N = K·B_avail/m` 的结构里，`m` 在分母上、不参与归一化，斜率直接就是
# `dlogN/dlogm = dlogB_avail/dlogm − 1`。B_avail 对体重的依赖很弱（每个捕食者
# 的可及生物量都是同一片猎物群的一个切片），所以斜率接近 −1，正是 Carbone
# 对猎物生物量的 −1.05。
CARBONE_K = 0.009       # 90 kg / 10 000 kg
CARBONE_CAP = 0.10      # 捕食者生物量上限 = 可及猎物生物量的 10%


def density_carbone(sp, N, links):
    """N_i = CARBONE_K · B_avail_i / m_i。返回新的 N（只改捕食者）。"""
    n = len(sp)
    B = [N[q] * sp[q]['m'] for q in range(n)]
    by_pred = {}
    for (i, q, c) in links:
        by_pred.setdefault(i, []).append((q, c))
    out = list(N)
    for i, lst in by_pred.items():
        tot = sum(c for _, c in lst)
        if tot <= 0:
            continue
        bav = sum(B[q] * c / tot for q, c in lst)
        ni = CARBONE_K * bav / max(sp[i]['m'], 1e-9)
        # 上限：捕食者生物量不得超过它可及猎物生物量的 CARBONE_CAP。
        # 不加这一道时迭代会发散——捕食者自己也是猎物，N_i 变大 → B_q 变大
        # → 吃它的捕食者更大 → 正反馈。实测有的区捕食者生物量算到植食者的
        # 9661 倍。10% 是非洲草原捕食者/植食者生物量比的上限。
        cap = CARBONE_CAP * bav / max(sp[i]['m'], 1e-9)
        out[i] = min(ni, cap)
    return out


def solve_carbone(sp, N0, links=None, iters=30, damp=0.5, tol=1e-4):
    """迭代：捕食者数量按 Carbone 规则；捕食者自己也是猎物，会进下一轮。"""
    n = len(sp)
    N = list(N0)
    if links is None:
        links = build_links(sp)
    for _ in range(iters):
        new = density_carbone(sp, N, links)
        for i in range(n):
            new[i] = damp * new[i] + (1 - damp) * N[i]
        moved = max(abs(new[i] - N[i]) for i in range(n)) if n else 0.0
        N = new
        if moved < tol * max(1.0, max(N)):
            break
    return N


def build_links_dag(sp):
    """只保留「猎物严格更小」的链接。

    食物网里出现 A 吃 B、B 也吃 A 的环时，`B_pred = k·B_avail` 会正反馈：
    N_A ↑ → B_A ↑ → B_avail(B) ↑ → N_B ↑ → B_B ↑ → B_avail(A) ↑ → …
    实测有的区捕食者生物量算到植食者的 9661 倍。

    现实中体型相差 30% 以内的两种兽脚类确实可能互捕幼体，但那是**同类相食**
    级别的边角，不该主导种群数量。按「体型严格递减」建边，得到的是 DAG：
    从最小的物种往上，每级只依赖已经算完的更小物种。
    """
    n = len(sp)
    links = []
    for i in range(n):
        if sp[i]['g'] not in ('carn', 'omni', 'pisc'):
            continue
        for j in range(n):
            if i == j or sp[j]['m'] >= sp[i]['m']:
                continue
            c = capacity(sp[i], sp[j])
            if c > 0:
                links.append((i, j, c))
    return links


def solve_dag(sp, N0, links=None):
    """按体型从小到大逐级算，**不需要迭代**。

    每一级的猎物都比自己小，而更小的物种已经算完（或由植食层给定），
    所以 `B_avail` 一次就能定。计算量 O(n log n) 排序 + O(links)。
    """
    n = len(sp)
    N = list(N0)
    if links is None:
        links = build_links_dag(sp)
    by_pred = {}
    for (i, q, c) in links:
        by_pred.setdefault(i, []).append((q, c))
    for i in sorted(range(n), key=lambda k: sp[k]['m']):
        lst = by_pred.get(i)
        if not lst:
            continue
        tot = sum(c for _, c in lst)
        if tot <= 0:
            continue
        bav = sum(N[q] * sp[q]['m'] * c / tot for q, c in lst)
        N[i] = CARBONE_K * bav / max(sp[i]['m'], 1e-9)
    return N
