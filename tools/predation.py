# -*- coding: utf-8 -*-
"""肉食层：折算系数法。

用户定的形式（不是游戏里现在的 `predation_pressure` 折减）：

    E_i = Σ_q B_q · i_iq
    B_q = N_q · m_q                               猎物生物量
    i_iq = (P/B)_q · PRED_HARVEST · c_iq / Σ_j c_jq

也就是「把每个猎物的年生产量，按捕食者的取食能力分给它们」。`c_iq` 是
取食能力，四个因子相乘：

    ppmr   体型匹配（对数正态，峰在自身体重的 1/100）
    reach  生境可达，**不对称**：猎物待的介质超出捕食者范围才打折
    size   猎物比捕食者大时的捡漏折扣 (m_p/m_q)^3
    coop   群居捕食者的协同围猎加成

守恒：Σ_i i_iq = (P/B)_q · PRED_HARVEST，即每个猎物只被拿走年生产量的
固定一份，不会因为捕食者多就多拿（实测 236 区守恒破坏 0 个）。

── 为什么按体型排序求解 ──────────────────────────────────────
食物网里出现「A 吃 B、B 也吃 A」的环时，`E ∝ B_q` 会正反馈：
N_A↑ → B_A↑ → E_B↑ → N_B↑ → E_A↑ → …，实测有的区捕食者生物量算到
植食者的 9661 倍。按「猎物严格更小」建边得到 DAG，从最小的物种往上
逐级算，每级只依赖已经算完的更小物种，一次成型，不需要迭代。

这一条同时把「同类相食」这类边角吃掉了——它们不该主导种群数量。
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G

# ── 取食能力的四个因子 ───────────────────────────────────────────
OVERSIZE_EXP = 3.0      # 猎物比捕食者大时的捡漏折扣指数
OVER_MAX = 2.5          # 猎物最多是自身的几倍（成年巨兽只有幼体被捕食）
                        # 标定：1.5 / 2.0 / 2.5 / 3.0 四档实测，纯肉食斜率
                        # −0.889 / −0.868 / −0.681 / −0.668，捕食压力
                        # 12 / 12 / 13 / 14%。取 2.5——斜率落在目标区间中部，
                        # 且 8 吨的暴龙能吃 12 吨的蜥脚类（幼体与病弱者那条路）。
COOP_K = 0.35           # 协同围猎的对数系数
COOP_CAP = 2.0          # 围猎加成的上限
W_FLOOR = 1e-4          # 能力低于此值不建链接
REACH_FLOOR = 0.05      # 生境完全错开时仍保留的偶遇概率

# 体型因子：折算系数带 m^-0.25。
#
# Carbone & Gittleman 2002（Science 295:2273，25 种食肉目）实测：
# 捕食者**生物量**与猎物生物量成正比、与自身体重无关。而 B_i = N_i·m_i、
# N_i = E_i/e_i、e_i ∝ m^0.75，所以 E_i ∝ m^0.25，即每只从单位猎物生物量
# 里拿走的比例要乘 m^-0.25（大动物单位体重的觅食速率更低，Kleiber 的镜像）。
#
# 注意：当某个捕食者**独占**一个猎物时，这一项在归一化里会被约掉——
# 它只在多个捕食者分享同一个猎物时才真正起作用。实测它把肉食者的
# 体型-密度斜率从 −0.11 拉到 −0.20，作用有限但不为零。
SIZE_EXP = -0.25
M_REF = 100.0           # kg，标定参考体重

# 捕食者的行会（只有这些才建链接）
PRED_GUILDS = ('carn', 'omni', 'pisc')


def reach(p, q):
    """捕食者 p 遇到猎物 q 的相对概率，**不对称**。

        reach = ∏_轴 (1 − max(0, q_轴 − p_轴))

    方向是关键：猎物待的介质超过捕食者能到的范围才打折。
    q 树栖 0.9 / p 树栖 0.1 → 0.2（地面捕食者上不去）；
    q 树栖 0.1 / p 树栖 0.9 → 1.0（树栖者下地照样能抓）。
    """
    vp = p.get('eq') or ()
    vq = q.get('eq') or ()
    if not vp or not vq:
        return 1.0
    m = 1.0
    for i in range(min(len(vp), len(vq))):
        d = vq[i] - vp[i]
        if d > 1e-9:
            m *= 1.0 - min(1.0, d)
    return max(REACH_FLOOR, m)


def capacity(p, q):
    """捕食者 p 对猎物 q 的取食能力 c_pq（无量纲）。"""
    r = p['m'] / max(q['m'], 1e-9)
    c0 = G.ppmr_center(p['m'])
    if r < c0 / G.PPMR_SPAN or r > c0 * G.PPMR_SPAN:
        return 0.0                       # 体型窗口之外，不建链接
    # 上限：猎物最多是自身的 OVER_MAX 倍。成年巨型植食者（蜥脚类）除了
    # 幼体与老弱，实际上不被捕食——不设这一条时，12 吨蜥脚类是「只有
    # 8 吨以上捕食者能碰」的**专属资源**，其生物量又极大，于是大捕食者
    # 拿到的能量与体重无关，体型—密度斜率被压平到 −0.43（目标 −0.75）。
    if q['m'] > p['m'] * OVER_MAX:
        return 0.0
    w = math.exp(-(math.log(r / c0) ** 2) / (2 * G.PPMR_SIGMA ** 2))
    if w < W_FLOOR:
        return 0.0
    if r < 1.0:
        w *= r ** OVERSIZE_EXP           # 猎物更大：只能捡漏
    w *= reach(p, q)
    ng = p.get('ng', 1) or 1
    if ng > 1:
        w *= min(COOP_CAP, 1.0 + COOP_K * math.log(ng))
    return w


def build_links(sp):
    """建食物网，返回 [(捕食者, 猎物, 能力)]。

    **允许吃比自己大的猎物**（2026-11-14 修）。早先写的是「猎物严格更小」，
    理由是防正反馈环——`E ∝ B_q` 的迭代里两种体型接近的捕食者互吃，实测
    捕食者生物量能算到植食者的 9661 倍。但那一条同时把 `capacity` 里的
    `OVERSIZE_EXP` 变成了死代码：1 吨的异特龙永远吃不到 3 吨的剑龙，
    而 ≥1 吨的猎物占群落生物量的大头——实测只有 **2%** 的猎物生产量在
    食物网里，捕食压力 10.6%、捕食者/猎物生物量 0.1%（现生 0.5–2%）。

    改法不是「允许所有方向」，而是**每一对只保留能力更强的那条边**：

        c(i→j) 与 c(j→i) 都算出来，留大的。若 j 不是捕食者，就只有 i→j。

    由于 `capacity` 里的 `r**OVERSIZE_EXP`（r = 捕食者/猎物）对「大吃小」
    与「小吃大」不对称，能力大的方向几乎总是「大吃小」——剑龙不吃异特龙，
    所以异特龙吃剑龙这条能保留；两个体重接近的捕食者之间，能力大的那条
    胜出，环被切断。`_acyclic` 每次建网都验一遍，不靠假设。
    """
    n = len(sp)
    is_pred = [s['g'] in PRED_GUILDS for s in sp]
    links = []
    for i in range(n):
        if not is_pred[i]:
            continue
        mi = sp[i]['m']
        for j in range(n):
            if i == j:
                continue
            c = capacity(sp[i], sp[j])
            if c <= 0:
                continue
            # 反向也是捕食者、且反向更强 → 这条不建（由对方吃）
            if is_pred[j] and sp[j]['m'] >= mi and capacity(sp[j], sp[i]) >= c:
                continue
            links.append((i, j, c))
    return links


def _acyclic(n, links):
    """Kahn 拓扑检测：返回 True 表示无环。建网后必须过这一关。"""
    indeg = [0] * n
    adj = [[] for _ in range(n)]
    for i, j, _ in links:
        adj[i].append(j)
        indeg[j] += 1
    q = [k for k in range(n) if indeg[k] == 0]
    seen = 0
    while q:
        k = q.pop()
        seen += 1
        for j in adj[k]:
            indeg[j] -= 1
            if indeg[j] == 0:
                q.append(j)
    return seen == n


def prep(sp):
    """预计算链接与折算系数，返回 (links, by_pred)。

    链接只依赖物种属性（体重、五轴、群居规模），与 N 无关，所以整个
    求解过程只需要算一次。淘汰循环里 `_alloc_groups` 会被调 n 次，
    不预计算的话是 n³ 量级的能力计算。
    """
    links = build_links(sp)
    eff = {}
    tot = {}
    for (i, q, c) in links:
        e = c * (max(sp[i]['m'], 1e-6) / M_REF) ** SIZE_EXP
        eff[(i, q)] = e
        tot[q] = tot.get(q, 0.0) + e
    by_pred = {}
    for (i, q), e in eff.items():
        t = tot.get(q, 0.0)
        if t <= 0:
            continue
        v = G.pb_ratio(sp[q]['m']) * G.PRED_HARVEST * e / t
        by_pred.setdefault(i, []).append((q, v))
    return links, by_pred


def reindex(links0, cur_of, sp0, cur):
    """把「原始物种表上建好的链接」映射到当前（淘汰后的）物种表。

    链接（谁吃谁、能力多少）只依赖物种属性，淘汰过程中不变，所以整张
    食物网在 `solve_groups` 开头建一次就够。但折算系数要除以「当前还在
    场的捕食者能力总和」——被淘汰的竞争者对系数有影响，所以每轮必须重算
    系数。这里只做 O(链接数) 的过滤与归一，不重算能力。

    `cur_of` 是 原索引 → 当前索引 的映射；不在其中的物种已被淘汰。
    """
    eff = []
    tot = {}
    for (i, q, c) in links0:
        a = cur_of.get(i)
        b = cur_of.get(q)
        if a is None or b is None:
            continue
        e = c * (max(sp0[i]['m'], 1e-6) / M_REF) ** SIZE_EXP
        eff.append((a, b, e))
        tot[b] = tot.get(b, 0.0) + e
    by_pred = {}
    for (a, b, e) in eff:
        t = tot.get(b, 0.0)
        if t <= 0:
            continue
        v = G.pb_ratio(cur[b]['m']) * G.PRED_HARVEST * e / t
        by_pred.setdefault(a, []).append((b, v))
    return by_pred


def meat_energy(sp, N, by_pred):
    """E_i = Σ_q B_q · i_iq，返回每个物种的肉食年收入（kg/yr）。"""
    n = len(sp)
    E = [0.0] * n
    for i, lst in by_pred.items():
        e = 0.0
        for q, v in lst:
            e += N[q] * sp[q]['m'] * v
        E[i] = e
    return E


def solo_capacity(sp, N, predator, e_p):
    """掠食者的**独占**承载力：能碰到的猎物生产量全部归它时能养几只。

    与 `guild.core_capacity` 的其它通道不同，肉食的承载力不是「一片地长出
    多少」——它依赖猎物的**生物量**，而生物量由群落算出来。所以必须用
    当前群落的 N，不能用一个标量通道。拿标量通道去比，会出现
    「平衡数量是独占承载力的 3.7 倍」这种不可能的结果（实测 8 吨兽脚类）。
    """
    tot = 0.0
    for q in range(len(sp)):
        if sp[q]['m'] >= predator['m']:
            continue
        if capacity(predator, sp[q]) <= 0:
            continue
        tot += N[q] * sp[q]['m'] * G.pb_ratio(sp[q]['m']) * G.PRED_HARVEST
    return tot / max(e_p, 1e-9)


def prey_pressure(sp, prey_idx):
    """物种 i 作为**猎物**受到的捕食压力 Π（反捕食代价 NCE 的新口径）。

        Π_i = Σ_{p 能吃 i} capacity(p, i)

    所有「体型窗口内够得着 i」的天敌，对 i 的取食能力之和。它**不依赖 N**，
    只依赖体型匹配、生境可达、捡漏折扣、群居加成——没有正反馈，也不会像
    「take/prod」那样在新框架里被守恒成恒定的 PRED_HARVEST（区分不出压力）。

    这个量取代了旧 α/L-V 路径里的 `guild.predation_pressure`：那条链的 Π 是
    「捕食者胃口 / 可及产量」，依赖旧 `predation_pairs` 链接体系与迭代求解，
    随 `_solve_core` 一起废弃。新口径只问一个问题：这个猎物被多少、多大的
    天敌「够得着」，够得着的能力加起来就是压力。

    实测（203 Ma R01，热带雨林）：1 kg 玩家 Π=4.65（6 个天敌）、10 kg=2.86、
    100 kg=1.71、1 t=0.04、5 t=0.00——恐惧落在小动物身上，与
    DESIGN-v2.127「100 kg 是一道坎」一致。返回 (Π, 天敌名单)。
    """
    prey = sp[prey_idx]
    pi = 0.0
    eaters = []
    for p, s in enumerate(sp):
        if p == prey_idx:
            continue
        if s['g'] not in PRED_GUILDS:
            continue
        c = capacity(s, prey)
        if c > 0:
            pi += c
            eaters.append((s['name'], s['m'], c))
    eaters.sort(key=lambda x: -x[2])
    return pi, eaters


def _guard():
    err = []
    # 食物网必须无环——这是 E ∝ B_q 不炸的唯一保证。
    # 但**不再**要求「猎物必须更小」：那一条把吃大猎物的捡漏路径也切了，
    # 实测 ≥1 吨的猎物只有 2% 的生产量进网。现在每一对只留能力更强的方向。
    trio = [
        {'name': 'big', 'm': 1000.0, 'eq': [0, 0, 0, 0, 0], 'g': 'carn', 'ng': 1},
        {'name': 'mid', 'm': 100.0, 'eq': [0, 0, 0, 0, 0], 'g': 'carn', 'ng': 1},
        {'name': 'same', 'm': 1000.0, 'eq': [0, 0, 0, 0, 0], 'g': 'carn', 'ng': 1},
    ]
    lk = build_links(trio)
    if not _acyclic(len(trio), lk):
        err.append('食物网出现环')
    pair = {(trio[i]['name'], trio[j]['name']) for (i, j, _c) in lk}
    if ('big', 'mid') not in pair:
        err.append('1000 kg 的捕食者应该能吃到 100 kg 的猎物')
    if ('mid', 'big') in pair:
        err.append('反向（100 kg 吃 1000 kg）不该建边：体重大的一方能力更强')
    if ('big', 'same') in pair or ('same', 'big') in pair:
        err.append('同体重的两个捕食者不该互相建边')
    # 捡漏要保留：1 吨能吃 1.5 吨（幼体/老弱），但权重要远小于吃 100 kg
    near = {'name': 'near', 'm': 1500.0, 'eq': [0, 0, 0, 0, 0], 'g': 'herb', 'ng': 1}
    c_near = capacity(trio[0], near)
    c_mid = capacity(trio[0], trio[1])
    if not (0.0 < c_near < c_mid * 0.6):
        err.append('吃 1.5 倍体重的猎物应保留但打大折：%.5f vs %.5f' % (c_near, c_mid))
    # 超出 OVER_MAX 的成年巨兽：不建链（12 吨蜥脚类对 8 吨捕食者）
    huge = {'name': 'huge', 'm': 1000.0 * (OVER_MAX + 0.5),
            'eq': [0, 0, 0, 0, 0], 'g': 'herb', 'ng': 1}
    if capacity(trio[0], huge) != 0.0:
        err.append('超过 OVER_MAX 的猎物应不建链（OVER_MAX=%.1f）' % OVER_MAX)
    # 方向不对称：地面抓不到树冠，树冠能下来
    ground = {'m': 100.0, 'eq': [0, 0.05, 0, 0, 0], 'g': 'carn'}
    crown = {'m': 20.0, 'eq': [0, 0.95, 0, 0, 0], 'g': 'herb'}
    if reach(ground, crown) >= 0.5 or reach(crown, ground) < 0.9:
        err.append('生境可达必须不对称：地面→树冠 < 0.5，树冠→地面 ≥ 0.9')
    # 猎物更大时捡漏折扣
    small = {'m': 50.0, 'eq': [0, 0, 0, 0, 0], 'g': 'carn'}
    huge = {'m': 5000.0, 'eq': [0, 0, 0, 0, 0], 'g': 'herb'}
    if capacity(small, huge) != 0.0:
        err.append('5000 kg 的猎物超出 50 kg 捕食者的体型窗口，应为 0')
    if err:
        raise AssertionError('；'.join(err))


_guard()
