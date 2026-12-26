# -*- coding: utf-8 -*-
"""R* 资源竞争：增长只由「拿到的」与「需要的」决定。

模型（MacArthur 1970 消费者-资源，Tilman 1982 的 R* 规则）
--------------------------------------------------------
资源维度 k 沿**取食高度**连续分布（20 个 bin），每个物种有一条高斯偏好曲线
`pref_ik`。个体的年摄入 = `a_ik · R_k`，其中 `a_ik` 是攻击率、`R_k` 是该
维度的剩余资源水平。资源被所有物种的消耗压低：

    R_k = S_k / (1 + Σ_i a_ik N_i)

个体增长率：`g_i = Σ_k a_ik R_k / e_i`。`g_i > 1` 增长，`< 1` 衰减，
衰减到 0 就是被排斥。**没有任何物种之间的作用项**——一只恐龙只知道自己
吃饱没有，不知道隔壁是谁。竞争全部通过 `R_k` 这个公共池子发生。

单物种极限：`N = S/e − 1/a`，取 `a = KAPPA·e/S` 时 `N = (1 − 1/KAPPA)·S/e`。
`KAPPA = 10` 时是 0.9 倍裸承载力。

R* 的含义：物种 i 把资源压到 `R*_i = e_i/a_i`。两个物种争同一个 bin 时，
`R*` 低的（更高效的）把资源压到对方之下，对方饿死——这就是竞争排斥。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G
import habitat as HB

BINS = 20                 # 取食高度的离散数
SIGMA = 0.16              # 每个物种的取食高度宽度（高斯 σ，[0,1] 归一化）
KAPPA = 10.0              # 占领强度：单物种能拿到 (1−1/KAPPA) 的裸承载力
LAYER_MU = (0.08, 0.35, 0.88)   # 地表 / 低冠 / 高冠 的高度中心
LAYER_SIG = 0.14
LAYER_KEYS = ('地表', '低冠', '高冠')
BROWSE_MU = (0.08, 0.30, 0.62, 0.88)   # 4 档觅食层的中心高度
BROWSE_SHIFT = 0.10       # 体型把峰位在 ±0.10 内连续挪动（log 体重 10 kg→10 t）

# ── 体型优势 ──────────────────────────────────────────────────
# 取食能力 `a_ik` 带一个体重标度：`a ∝ m^β`。
#
# β 的物理含义是「大个体把资源压到多低」。平衡时 `a·R = e/G`，所以
#   R ∝ e/a ∝ m^(0.75−β)
#   · β < 0.75：大个体留下的剩余资源更多 → 大个体吃亏
#   · β = 0.75：R 与体重无关 → 中性，谁都能共存
#   · β > 0.75：大个体把资源压得更低 → 小个体被排除
#
# 现实里大型植食者确实主导群落（蜥脚类主导侏罗纪），但它们种类少——
# 所以 β 应该在 0.75 之上，靠不同的取食高度让中小型物种避开。
#
# β 同时影响单物种标定：`N = K − 1/a`，a 越大 N 越接近 K。
SIZE_BETA = 0.0
M_REF = 1000.0            # kg，标定参考体重

# 大个体食性更宽：`σ ∝ m^γ`。
#
# 这一条和 β 不同，不压制别人——它只是让大个体的偏好曲线覆盖更多高度层，
# 从而分到更多供给，而不用「把资源压到对方之下」。
#
# 为什么不用 β：实测 β 从 0 加到 0.4，Damuth 立刻从 −0.56 翻成 +0.52，
# 共存从 10.3 掉到 4.2。原因是压制小个体等于把体型-密度关系抹平，
# 而这两个都是硬约束（Damuth 有 200 种食肉目实测，共存有化石记录）。
#
# γ 有现实依据：大型植食者的食谱宽度确实随体重上升——10 t 的蜥脚类能吃
# 0.3–6 m 的植被，1 kg 的鸟臀类只在 0.3 m 以下。σ 从 0.16 涨到 0.3 左右。
SIGMA_BETA = 0.0   # 暂关：γ>0 会把 Damuth 压平（0.15 时 −0.56→−0.31）
M_REF_SIGMA = 100.0       # kg


def supply_profile(biome, ch):
    """把植物供给摊到 20 个高度 bin 上。

    三层的可食量（`layers × VHARV`）各自展开成一条高斯，叠起来归一化。
    这样「草原没有高冠」不是靠一条规则，而是高处的 bin 供给本来就是 0。
    """
    lay = HB.layers(biome)
    v = HB.VHARV.get(biome, HB.VHARV[HB.DEFAULT_BIOME])
    mass = [lay[k] * v[i] for i, k in enumerate(LAYER_KEYS)]
    tot = sum(mass) or 1.0
    w = [0.0] * BINS
    for i in range(BINS):
        x = (i + 0.5) / BINS
        for j in range(3):
            w[i] += mass[j] / tot * math.exp(-((x - LAYER_MU[j]) ** 2) / (2 * LAYER_SIG ** 2))
    s = sum(w) or 1.0
    plant = ch.get('植食', 0.0)
    return [plant * x / s for x in w]


def layer_profile(biome):
    """该 biome 的 20-bin 相对植被分布（不含供给量级，和为 1）。

    与 `supply_profile` 的区别只在于不乘 `ch['植食']`——峰位映射只关心
    「植被长在哪个高度」，不关心多少。
    """
    lay = HB.layers(biome)
    v = HB.VHARV.get(biome, HB.VHARV[HB.DEFAULT_BIOME])
    mass = [lay[k] * v[i] for i, k in enumerate(LAYER_KEYS)]
    tot = sum(mass) or 1.0
    w = [0.0] * BINS
    for i in range(BINS):
        x = (i + 0.5) / BINS
        for j in range(3):
            w[i] += mass[j] / tot * math.exp(-((x - LAYER_MU[j]) ** 2) / (2 * LAYER_SIG ** 2))
    t = sum(w) or 1.0
    return [x / t for x in w]


def quantile(xs, q):
    """累积分布的第 q 分位对应的位置。"""
    c = 0.0
    for i, x in enumerate(xs):
        c += x
        if c >= q:
            return (i + 0.5) / BINS
    return 0.95


def spectrum(s):
    """物种的取食偏好曲线，长度 BINS，和为 1。

    形状由 `habitat.BROWSE_ACCESS` 决定，**不是高斯峰**。

    那张表就是「取食能力的数值化」——行是觅食层档位，列是植被层：

        觅食层   地表   低冠   高冠
        b0      1.00   0.15   0.00     ← 够不到树冠
        b1      0.90   0.85   0.05
        b2      0.50   0.95   0.55
        b3      0.25   0.80   1.00     ← 林冠层吃满

    之前这里用一条高斯曲线代替，等于把「够不着」这个硬事实抹成了
    「概率小」：大型植食恐龙和小型鸟臀类变成峰位不同、尾巴重叠的两个高斯，
    被迫在同一份资源上按比例分，大型的那一方反而是弱势。这不是模型的
    设定，是实现的退化——把 4×3 的取食能力矩阵降成了一维的峰位。

    体型只做微调（`BROWSE_SHIFT`），不再承担主要分化。
    """
    b = min(int(s.get('b', 0) or 0), 3)
    acc = HB.BROWSE_ACCESS.get(b, HB.BROWSE_ACCESS[0])
    m = max(s.get('m', 1.0), 1e-3)
    shift = BROWSE_SHIFT * max(-1.0, min(1.0, (math.log10(m) - 1.0) / 3.0))
    sig = SIGMA * (max(m, 1e-3) / M_REF_SIGMA) ** SIGMA_BETA
    sig = max(0.08, min(0.45, sig))
    w = [0.0] * BINS
    for k in range(BINS):
        x = (k + 0.5) / BINS + shift
        for j in range(3):
            g = math.exp(-((x - LAYER_MU[j]) ** 2) / (2 * sig ** 2))
            w[k] += acc[j] * g
    t = sum(w) or 1.0
    return [x / t for x in w]


def attack_rates(sp, ch, biome, area_km2=1.0):
    """a_ik：一只个体每年能从 bin k 拿走的量。

        a_ik = KAPPA · e_i · pref_ik / S_k

    **`S_k` 必须是全区总量（kg/yr），不能是每平方公里的供给。**
    `R_k = S_k/(1+ΣaN)` 里的 N 是个体总数，`a·R` 必须得到「只·kg/yr」，
    所以 `a` 的量纲要能吃掉一个面积因子。之前这里用 per-km² 的供给、
    而 R 用总量，两边差一个 area（某区 9.36e6），多物种的 N 被整体放大
    6 个数量级——2 kg 的物种算出 4e6 只/km²、生物量 3.7e9 kg/km²。
    单物种检验没抓到这个 bug，因为那条路径两处都用了总量。
    """
    S = [x * area_km2 for x in supply_profile(biome, ch)]
    n = len(sp)
    A = [[0.0] * BINS for _ in range(n)]
    Gs = []
    for i, s in enumerate(sp):
        pr = spectrum(s)
        e = s['d']
        # 乘齿列/生境兑现率：单物种时 N = (1−1/KAPPA)·S·gain/e = 0.9·K。
        # 不乘这一项，R* 算的是「一个平均植食者」的承载力，
        # 对齿列差的物种会高估（实测 1.49 倍）。
        gain = HB.plant_gain(biome, s.get('b', 0), s.get('clade', ''))
        gain *= HB.open_gain(biome, s.get('curs', 0.0))
        Gs.append(gain)
        mw = (max(s.get('m', 1.0), 1e-3) / M_REF) ** SIZE_BETA
        for k in range(BINS):
            if S[k] > 0:
                # a 只管「搜索」，不含兑现率——否则 gain 在分子分母同时出现被约掉，
                # 单物种会算成 S/e 而不是 S·gain/e（实测高估 1.49 倍）。
                A[i][k] = KAPPA * e * pr[k] * mw / S[k]
    return A, S, Gs


def _seed_budget(sp, S, Gs, ch, biome):
    """初值：把每个 bin 的供给按偏好份额分给各物种，除以各自的年需求。

    与 `intake.allocate` 同一套口径（按能力分份额、乘兑现率），只是用偏好
    曲线而不是食性向量。总量不超过供给，所以不会从超载态起步。
    """
    n = len(sp)
    prefs = [spectrum(s) for s in sp]
    tot = [sum(prefs[i][k] for i in range(n)) for k in range(BINS)]
    out = []
    for i in range(n):
        E = 0.0
        for k in range(BINS):
            if tot[k] > 0:
                E += S[k] * prefs[i][k] / tot[k] * Gs[i]
        out.append(max(E / max(sp[i]['d'], 1e-9), 0.0))
    return out


def solve(sp, ch, area_km2, biome, iters=8000, dt=0.60, tol=1e-4):
    """迭代到不动点。返回 (N, R, 是否收敛)。"""
    n = len(sp)
    if n == 0:
        return [], [], True
    for s in sp:
        s['_biome'] = biome
    A, S, Gs = attack_rates(sp, ch, biome, area_km2)
    # 初值必须**按份额分**，不能用「每个物种独占时的 0.9 倍承载力」。
    # 后者让 n 个物种加起来是 n 倍资源，整个群落从超载态开始集体衰减：
    # g≈0.99 时每步只降 0.6%，要几百步才回到平衡，实测 11% 的区因此不收敛
    # （198 Ma 的区卡在 ΣN=1.3e9 不动，折返次数 0——不是振荡，是爬得太慢）。
    # 用能量分配的结果起步，直接从合理量级开始。
    N = _seed_budget(sp, S, Gs, ch, biome)
    for t in range(iters):
        load = [1.0] * BINS
        for i in range(n):
            if N[i] <= 0:
                continue
            Ai = A[i]
            for k in range(BINS):
                load[k] += Ai[k] * N[i]
        R = [S[k] / load[k] for k in range(BINS)]
        moved = 0.0
        for i in range(n):
            Ai = A[i]
            got = Gs[i] * sum(Ai[k] * R[k] for k in range(BINS)) / max(sp[i]['d'], 1e-9)
            # 对数空间更新：N ← N·exp(dt·(g−1))。加性更新在两物种势均力敌时
            # 会在平衡点两侧来回跳（实测收敛率只有 30%），指数形式对 g 的
            # 相对偏差不敏感，且天然保证 N > 0。
            new = N[i] * math.exp(dt * (got - 1.0))
            if new < 1e-4:
                new = 0.0
            moved = max(moved, abs(new - N[i]))
            N[i] = new
        if moved < tol * max(1.0, max(N)):
            return N, R, True
    return N, R, False
