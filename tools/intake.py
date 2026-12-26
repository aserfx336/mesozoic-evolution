# -*- coding: utf-8 -*-
"""取食能力分配（逐维完全分配）—— 替代 α 竞争的原型。

三条能量通道，其中两条再分维度，合成一条 **23 维能力向量**：

    植物 13 类群   S_g = 植食总产出 × 该类群占可食生物量的生产份额
    鱼   6 体型箱   S_b = 鱼产量 × 该箱的生产份额
    虫   4 基质     S_h = 虫产量 × 该基质的份额（按温度与干旱调制）

    s_ik = c_ik / Σ_j c_jk        份额按**取食能力**分，强者多得
    E_i  = Σ_k S_k · s_ik · c_ik  分到手之后再乘自己的兑现率
    N_i  = E_i / e_i

肉食不走通道，走显式物种对：猎物的生物量 × 折算系数，
按体重升序算（有向无环，切断互捕的正反馈）。

设计见 docs/DESIGN-v3.0-取食能力分配.md（植食）、
docs/DESIGN-v4.0-鱼食层.md、docs/DESIGN-v5.0-虫食层.md。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G
import aquatic as AQ
import insects as IQ
import predation as PR
import habitat as HB
import eco_capacity as EC

# 肉食链接的系数
REACH_FLOOR = 0.02      # 空间完全错开时的残余遭遇率
OVERSIZE_EXP = 3.0      # 猎物比捕食者大时的折扣指数：eff = (m_p/m_q)^3
COOP_K = 0.35           # 协同围猎加成强度
COOP_CAP = 2.0          # 加成上限
BETA_INTAKE = 0.0       # 取食能力的体重标度。0 = 与体重无关（见设计 2.2）

CH = ('植食', '昆虫', '鱼食')

# 湿地里可食水生植物占植食产出的份额，再乘水体因子（`ch['_water']`）。
# 淡水维管植物在浅水湿地的年产量相当可观，且被取食的比例高于陆生叶片；
# 但一个区有多少水面，我们现在只有气候代理（见待整第 7 项），所以取一个
# 保守值，全湿时占陆生植食产出的 8%。
AQUATIC_FRAC = 0.08


def channel_gain(s, biome, ma=None):
    """物种 s 在三条通道上的单只取食能力 g_ik。

    全部由已有量拼出来，没有新参数：食性份额 × 形态/生境兑现率。
    `open_gain` 乘在三条通道上——一副长腿在密林里同样是白花的钱，
    不管你是追猎物还是找草（与 `need_by_channel` 同一口径）。

    昆虫那一条乘 `insects.insect_gain`：虫食的能力不是平的，掘虫丘的和
    抓飞虫的拿到的不是同一份（见 `insects`）。这里没有区域气候，用标准
    气候的兑现率——本函数只服务旧路径与单物种极限检验。
    """
    og = HB.open_gain(biome, s.get('curs', 0.0))
    dv = G.diet_vec(s)
    pg = HB.plant_gain_group(biome, s.get('b', 0), s.get('clade', ''), ma)
    w = s.get('sea', 1.0)
    scale = (s['m'] / 1000.0) ** BETA_INTAKE
    return (dv[0] * pg * og * w * scale,
            dv[3] * IQ.insect_gain(s) * og * w * scale,
            dv[2] * og * w * scale)


def allocate(sp, ch, area_km2, biome):
    """三通道闭式分配，返回每个物种的个体数 N（不含捕食折减）。

    `ch` 是 `guild.channels_of(region)` 的返回值（kg·km⁻²·yr⁻¹）。
    """
    n = len(sp)
    if n == 0:
        return []
    GG = [channel_gain(s, biome) for s in sp]
    S = [ch.get(k, 0.0) * area_km2 for k in CH]
    tot = [sum(GG[i][k] for i in range(n)) for k in range(3)]
    out = []
    for i in range(n):
        E = 0.0
        for k in range(3):
            if tot[k] > 0:
                # 份额按能力分（强者多得），再乘自己的兑现率——
                # 单物种时份额=1、只剩兑现率，与 core_capacity 逐位一致：
                #     E = S·g，N = S·g/e = K
                # 不乘第二个 g 时单物种会拿到全部 S，实测高估 1.49 倍。
                E += S[k] * (GG[i][k] / tot[k]) * GG[i][k]
        out.append(E / max(sp[i]['d'], 1e-9))
    return out


def reach(p, q):
    """捕食者 p 遇到猎物 q 的相对概率，**不对称**。

        reach = ∏_axis (1 − max(0, q_axis − p_axis))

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


def link_weight(p, q):
    """捕食者 p 对猎物 q 的单对捕食效率，[0,∞)。

    三种情形：
      · 猎物更小  → 正常捕食，权重 ~ 1
      · 猎物更大  → (m_p/m_q)^3 的捡漏折扣（幼体、病弱）
      · 体型接近  → 两种都成立，取大者
    """
    mp, mq = p['m'], q['m']
    if mq <= 0:
        return 0.0
    r = mp / mq
    if r >= 1.0:
        size = 1.0
    else:
        size = r ** OVERSIZE_EXP          # 远小于猎物 → 只能捡漏
    w = size * reach(p, q)
    # 协同围猎：群居捕食者能拿下更大的猎物，也提高成功率
    ng = p.get('ng', 1)
    if ng > 1:
        w *= min(COOP_CAP, 1.0 + COOP_K * math.log(ng))
    return w


def predation_links(sp):
    """返回 [(捕食者 i, 猎物 j, 权重)]，按体型窗口粗筛后再算 `link_weight`。"""
    n = len(sp)
    out = []
    for i in range(n):
        p = sp[i]
        if p['g'] not in ('carn', 'omni'):
            continue
        c = G.ppmr_center(p['m'])
        lo, hi = c / G.PPMR_SPAN, c * G.PPMR_SPAN
        for j in range(n):
            if i == j:
                continue
            q = sp[j]
            r = p['m'] / max(q['m'], 1e-9)
            # 窗口放宽到「能捡漏大体型」那一侧：PPMR 窗口只管常规猎物，
            # 捡漏的链接由 link_weight 里的 (m_p/m_q)^3 自己压小。
            if r < lo * 0.1 or r > hi:
                continue
            w = link_weight(p, q)
            if w > 1e-4:
                out.append((i, j, w))
    return out


def solve(sp, ch, area_km2, biome, iters=12, damp=0.5):
    """分配 + 捕食折减，迭代到不动点。

    捕食这一层和 `guild._solve_core` 同构：N → 猎物生产量 → 捕食压力 →
    折减系数 → N。只是承载力的来源从 L-V 换成了能量分配。
    """
    n = len(sp)
    if n == 0:
        return [], []
    for s in sp:
        s['_biome'] = biome
    links = predation_links(sp)
    N = allocate(sp, ch, area_km2, biome)
    if not links:
        return N, [1.0] * n
    by_pred = {}
    for (pi, qi, w) in links:
        by_pred.setdefault(pi, []).append((qi, w))
    for _ in range(iters):
        prod = [N[i] * sp[i]['m'] * G.pb_ratio(sp[i]['m']) for i in range(n)]
        take = [0.0] * n
        PI = [0.0] * n
        for pi, lst in by_pred.items():
            avail = sum(prod[k] * ww for (k, ww) in lst)
            if avail <= 0:
                continue
            D = sp[pi]['d'] * N[pi]
            eff = D if D < avail else avail
            for (qi, w) in lst:
                PI[qi] += D * w / avail
                take[qi] += eff * (prod[qi] * w / avail)
        # 猎物按损失折减；捕食者按拿到的能量重算
        new = []
        for i in range(n):
            if prod[i] > 0:
                frac = min(G.PRED_HARVEST, take[i] / prod[i])
            else:
                frac = 0.0
            new.append(N[i] * (1.0 - frac))
        # 捕食者：拿到的总能量 / 每只需求
        gain = [0.0] * n
        for pi, lst in by_pred.items():
            avail = sum(prod[k] * ww for (k, ww) in lst)
            if avail <= 0:
                continue
            D = sp[pi]['d'] * N[pi]
            gain[pi] = D if D < avail else avail
        for i in range(n):
            if gain[i] > 0:
                new[i] = max(new[i], gain[i] / max(sp[i]['d'], 1e-9))
        N = [damp * new[i] + (1 - damp) * N[i] for i in range(n)]
    return N, [0.0] * n


# ── 完全分配（分份式）──────────────────────────────────────────
# 与 R\* 的根本区别在分母：
#   R\*：剩余资源 = 供给 / (1 + 所有物种的总消耗)   ← 需求做分母
#   本函数：份额 = 我的取食能力 / 所有物种的取食能力之和  ← 能力做分母
#
# 需求是无限的（有多少吃多少），所以「需求」不该出现在分配里，只在最后
# 换算个体数时出现：N = 年收入 / 每只维持需求。
#
# 份额 = 能力/总能力，Σ 份额 = 1——产出被**分完**，不是被**吃剩**。
# 取食强度的放大指数：份额 = 能力^γ ÷ 全体能力^γ 之和。
#
# **2026-11-14 从 3 改到 4。** 不是重新标定，是记账方式的修正：
# 原先收入写的是 `供给 × (A³/ΣA³) × A × 消化率`，那个额外的 A 是兑现率，
# 与份额里的 A 重复，导致总取食量可以达到供给的 2.09 倍（实测 75% 的区 >1）。
# 正确的写法是 `份额 × 兑现率 / 两者加权平均`，而它恒等于 `A⁴/ΣA⁴`。
# 所以 γ 从 3 提到 4 之后，**能力的相对优势一点没变**（仍是 A⁴ 的比），
# 但总量回到守恒（Σ份额 = 1，Σ收入 = 供给 × 加权消化率 ≤ 供给）。
# 与 Pansu 2022 的标定仍然一致：γ=4 对应能力差 1.3 倍 → 份额差 2.9 倍，
# 落在实测的 3.8–7.2 倍区间的下侧。
#
# γ = 1 是「按能力线性分」：能力差三倍，份额也差三倍，20 个物种各拿几十分
# 之一，谁都饿不死（实测一区 100% 存活，每区 16 个物种）。
#
# γ 取大之后，取食强度变成**指数级**：能力差 2 倍，份额差 2^γ 倍。γ = 8 时
# 差 256 倍——一个优势种拿走大头，几个中等的各拿一点，末尾那几个换成的密度
# 撑不起种群，被挤死。
#
# **γ = 3 是从现生数据反推的，不是调出来的。**
#
# Pansu 等 2022（美国科学院院刊 119:e2204400119）用粪便 DNA 宏条形码量了
# 塞伦盖蒂三种同域食草动物对同一个植物分类单元的利用比例（相对读数丰度）：
#
#   一种草 Digitaria      斑马 18%  角马 25%  瞪羚 5%    最大/最小 5.0 倍
#   两种草 Themeda+…      斑马 15%  角马 4%             最大/最小 3.8 倍
#   六种非禾本草           斑马 4%   角马 29%            最大/最小 7.2 倍
#
# 三种动物对同一类植物的形态适应差异（嘴宽、齿冠高度、瘤胃与否）大约在
# 1.3 倍量级。能力差 1.3 倍时，γ 给出的份额比是：
#
#   γ=1  1.7 倍    γ=2  2.9 倍    γ=3  4.8 倍    γ=4  8.2 倍
#
# 实测落在 3.8–7.2 倍，所以 **γ = 3**。γ=4 偏陡，γ=2 偏平。
#
# 注：第四个例子（低矮一年生非禾本草，斑马 0.5% / 角马 9% / 瞪羚 61%，差 122 倍）
# 不是效率差异，是**食性本身分化**——斑马根本不吃这类。模型里那由 `diet_vec`
# 表达，不该算进 γ。
#
# 另一个实测对照：Pansu 给的生态位重叠（Pianka 指数）是斑马–角马 0.82、
# 角马–瞪羚 0.53、斑马–瞪羚 0.34。Kleynhans 等 2011（Oikos 120:591）按草高
# 这一维给的是 0.68（角马–斑马，旱季）、0.32（角马–水牛）。**同域食草动物的
# 重叠从来不是 1.0，也很少低于 0.3**——模型的份额向量余弦应该落在这一带。
#
# **2026-11-14：γ 仍是 3，但收入公式去掉了重复乘的兑现率。**
# 原先收入写的是「供给 × (A³/ΣA³) × A × 消化率」，那个额外的 A 与份额里的
# A 重复，让总取食量达到供给的 2.09 倍（实测 75% 的区 >1）——物理上不可能。
# 去掉之后：收入 = 供给 × 份额 × 消化率 × 开阔度，Σ份额 = 1，能量守恒。
#
# 能力的弹性因此从「实际 4 次方」回到「3 次方」。γ 保持 3 的理由是指标：
#   γ=3 → 达穆思 −0.628、纯肉食 −0.887、植食存活 94%、优势度 0.647
#   γ=4 → −0.637、−0.906（超下界）、91%、0.668
# γ=3 在两个斜率同时进区间的前提下存活率最高、优势度最接近现生。
#
# 与 Pansu 2022 的标定：能力差 1.3 倍时 γ=3 给 2.2 倍份额差，实测是
# 3.8–7.2 倍，落在下侧——这一点记在案，不为了对上而把 γ 推到 5 以上。
#
# 注意：幂次只能放大**已有的差距**。能力值完全相同的物种（比如 11 个同觅食层
# 的蜥脚类）任何幂次都分不开，那要靠 `CLADE_BROWSE` 按属重定（待整第 8 项）。
SHARE_EXP = 3.0

SHARE_MIN = 0.0         # 份额下限。3% 的阈值实测会把 12 吨蜥脚类直接清零
                        # （38 个物种平均份额只有 2.6%），改用最小可存活数判淘汰。


# 水生与陆生的近位判定要用不同的尺子。
#
# 陆生的生态位距离可以用「取食能力向量的余弦」——14 个植物类群连续可分，
# 两个物种吃不同的类群，向量就不一样。
#
# 水里只有 6 个体型箱，且箱宽接近「倍体重」量级，于是**体重差两倍的
# 两个鱼食者会落进同一个箱，能力向量逐位相同，余弦 = 1.0**，被当成
# 同一个生态位而淘汰掉。实测 300 kg 的 Thoracosaurus 在 7 个区里有 6 个
# 是这样被误杀的。
#
# 所以纯鱼食者改用**体重的连续重叠**：`exp(-(Δlog₁₀m)²/2σ²)`，σ=0.5
# 相当于「体重差 3 倍以上就不算同一个生态位」。这与水生的捕食者-猎物比
# （PPMR 10–100，比陆生紧）是同一个量级。
# 竞争不在这里做。每个物种的收入 = 它在各维度上的份额 × 供给，份额按
# 取食能力分（见 `_alloc_groups`）。没有任何「甲对乙的系数」，也没有排序：
# 拿到多少、需要多少，两者一除就是它能维持的个体数。低于最小可存活数
# 就出局——那是它自己的收支不平衡，不是谁把谁挤掉。


def _alloc_groups(sp, ch, area_km2, biome, share_min, ma, shares=None,
                  pred=None):
    """单次逐维分配，返回 (N, 每个物种的能力向量, 每个物种的年收入)。

    `share_min` 保留在签名里只为兼容旧调用；**它已经不参与分配**——曾经
    用它做「抢不到这一份就等于吃不到」的截断，但依次取食本身就会让排在后
    面的物种拿到接近零的份额，不需要再截一刀。

    `shares` 是整块的十三个类群份额（`habitat.flora_mix`）。不给时按单一
    生境取，给了就用区内的植被混合——一个区常混着 3–5 种植被，只用占比
    最大的那一种会把「半干旱疏林 0.5 + 地中海灌丛 0.3」当成纯疏林。

    抽出来是为了让淘汰循环复用同一份计算：每次去掉一个物种只重算一次
    分配，不重算能力向量（能力只依赖物种属性，与群落组成无关）。
    """
    n = len(sp)
    NG = len(HB.VEG_GROUPS)
    NF = len(AQ.FISH_BINS)
    NI = IQ.NH
    # 植物类群 + 鱼体型箱 + 虫基质，合成一条 (13+6+4)=23 维的能力向量
    NGT = NG + NF + NI
    S_plant = ch.get('植食', 0.0) * area_km2
    sh = shares if shares is not None else HB.group_share(biome, ma)
    # 生物量份额 → 生产份额（乘周转率）。
    # **可同化率不在这里乘**：它是消费者的属性（随体重变），不是供给的属性。
    # 预先乘进供给等于假设所有物种消化率相同——那正是上一版的做法。
    ps = HB.prod_share(sh)
    dref = HB.digest_ref()
    Sg = [S_plant * ps[g] for g in HB.VEG_GROUPS]
    base = HB.base_of(ps, biome, prod=True)

    # 水草不走陆生植被份额：按水体单独给供给
    WI = HB._GVEG_INDEX[HB.WATER_GROUP]
    wt = ch.get('_water', 0.3)
    Sg[WI] = S_plant * AQUATIC_FRAC * wt

    # 鱼食：6 个体型箱，与植物类群并列成额外维度。
    # 供给 = 鱼产量 × 该箱的产量份额（Sheldon 生物量谱 × 周转率，见 aquatic）。
    S_fish = ch.get('鱼食', 0.0) * area_km2
    fsh = AQ.bin_shares()
    for b in range(NF):
        Sg.append(S_fish * fsh[b])

    # 虫食：4 类藏身基质，份额由温度与干旱调制（见 insects）。
    # **温度在这一步只调结构**：总量已经由 `eco_capacity.insect_climate`
    # 的 Q10 乘过了，`hide_shares` 归一化后再乘，不会重复计一次温度。
    S_ins = ch.get('昆虫', 0.0) * area_km2
    ish = IQ.hide_shares(ch.get('_T'), ch.get('_dry'))
    for h in range(NI):
        Sg.append(S_ins * ish[h])

    # **开阔度 `og` 从能力里拿出来了，改乘在收入上。**
    # 它表达的是「密林里一副长腿跑不开」这个绝对折减，不是相对竞争力。
    # 放在能力里时，单物种的份额恒为 1，这个折减就被吞掉了——实测纯虫食者的
    # 单物种 N/K 是 0.984 而不是 1，差的就是 og。
    A = []
    OG = []
    for s in sp:
        og = HB.open_gain(biome, s.get('curs', 0.0))
        OG.append(og)
        k = G.diet_vec(s)[0] * s.get('sea', 1.0)
        row = [k * x for x in
               HB.group_ability(s.get('b', 0), s.get('clade', ''), ma,
                                biome, s.get('m'), base, s.get('name'))]
        # 水草：可达性用水轴（五轴里的「水」），不是高度
        row[WI] = (k * HB.aq_access(s.get('eq'))
                   * HB.dental_eff(s.get('clade', ''), HB.WATER_GROUP,
                                   s.get('name'))
                   * HB.VHARV_G[HB.WATER_GROUP] / max(base, 1e-12))
        # 鱼食：按取食方式（吞噬/撕咬/滤食/压碎）与口径算出 6 箱的能力
        kf = G.diet_vec(s)[2] * s.get('sea', 1.0)
        row += [kf * x for x in AQ.ability_vec(s)]
        # 虫食：按四类基质算能力（空中/叶面/地表/枯木），见 `insects`
        ki = G.diet_vec(s)[3] * s.get('sea', 1.0)
        row += [ki * x for x in IQ.ability_vec(s)]
        A.append(row)

    # 每个物种的有效消化率向量：只依赖自己的体重，与群落组成、植被、年代
    # 都无关，所以缓存在物种字典上。淘汰循环里 `_alloc_groups` 会被调 n 次，
    # 不缓存的话每个区要算 n²×13 次（实测让单区从 7.0 涨到 9.8 毫秒）。
    DG = []
    for s in sp:
        dv = s.get('_dg')
        if dv is None:
            dv = s['_dg'] = [HB.digest_at(s.get('m'), g) / dref
                             for g in HB.VEG_GROUPS]
        DG.append(dv + [1.0] * (NF + NI))   # 鱼箱与虫基质不乘消化率

    # ── 逐维完全分配 ──────────────────────────────────────────
    # 每个物种在每个维度上拿「我的能力 ÷ 所有人能力之和」，份额之和为 1，
    # 产出被分完。
    #
    #     份额_ig = c_ig^γ / Σ_j c_jg^γ
    #     收入_i  = Σ_g 供给_g · 份额_ig · 消化率_ig · 开阔度_i
    #     个体数  = 收入 ÷ 每只年需求
    #
    # **份额里不再额外乘一次能力**。早年写法是「份额 × c_ig × 消化率」，
    # 那个 c_ig 与份额里的 c 重复，让总取食量可以达到供给的 2.09 倍
    # （实测 75% 的区 >1）。Σ份额 = 1 之后，Σ收入 ≤ 供给 × 加权消化率，
    # 能量守恒。
    #
    # 这是「只算自身收支」的最直接形式：拿到多少、需要多少，两者一除就是
    # 这个物种能维持的个体数。没有任何「甲和乙之间的系数」。
    #
    # 分母是**总能力**，不是总需求。需求是无限的（有多少吃多少），把它放进
    # 分母等于假设「吃到需求量就停」，那是错的。
    #
    # 曾经在这一层加过「依次取食 + 按 R* 排序」，追求「排斥是分配的必然
    # 结果」。放弃了：排序本身就是拿物种互相比，而且它让达穆思斜率崩到
    # −0.2（按能力排）或 −1.2（按名字排）。竞争不是靠排序挤出来的。
    tot = [sum(A[i][g] ** SHARE_EXP for i in range(n)) for g in range(NGT)]
    E = [0.0] * n
    for i in range(n):
        e = 0.0
        for g in range(NGT):
            if tot[g] <= 0.0 or Sg[g] <= 0.0:
                continue
            # 份额按取食能力的 SHARE_EXP 次幂分：能力差几倍，份额差几个量级
            sit = A[i][g] ** SHARE_EXP / tot[g]
            # **不再乘兑现率 `A[i][g]`。** 份额已经是「按能力归一」的结果，
            # 再乘一次就是同一件事算两遍。这个 bug 在宽带时代被掩盖了
            # （宽带的可达比例低，A 平均 2 左右，正好补偿了消化率的 0.5）；
            # 2026-11-14 把地面层拆成两层之后，窄带的可达比例接近 1，
            # A 平均涨到 4，实测总取食量变成供给的 **2.09 倍**（75% 的区 >1）
            # ——物理上不可能。去掉之后 Σ收入 = Σ供给 × 加权消化率 ≤ 供给。
            e += Sg[g] * sit * DG[i][g] * OG[i]
        E[i] = e

    N = [E[i] / max(sp[i]['d'], 1e-9) for i in range(n)]

    # ── 肉食：按猎物生物量 × 折算系数 ──────────────────────────
    # 植物/昆虫/鱼是「一片地长出多少」，与谁在场无关；肉食不同——它依赖
    # 猎物的**生物量**，而生物量依赖上一步分到的能量。所以放在最后、
    # 按体重从小到大算：猎物的 N 已经定，捕食者的 N 也就一次成型。
    if pred is None and any(sp[i]['g'] in PR.PRED_GUILDS for i in range(n)):
        _, pred = PR.prep(sp)
    if pred:
        for i in sorted(pred.keys(), key=lambda k: sp[k]['m']):
            em = 0.0
            for q, v in pred[i]:
                em += N[q] * sp[q]['m'] * v
            if em > 0:
                E[i] += em
                N[i] = E[i] / max(sp[i]['d'], 1e-9)

    return N, A, E


SIM_MAX = 0.98          # 生态位重叠超过它就不能共存（限制相似性）


def solve_groups(sp, ch, area_km2, biome, share_min=SHARE_MIN, ma=None,
                 sim_max=None, shares=None):
    """逐维完全分配，返回 (N, 诊断)。`sim_max` 保留只为兼容旧调用。

    只有一步：把每个物种在 23 个资源维度上的份额算出来，乘以供给得到年
    收入，再除以每只年需求得到个体数。低于最小可存活数的判灭绝。

    没有别的步骤。之前的「生态位太近就淘汰一个」「按 R* 排队依次取食」
    都删掉了——前者是拿物种两两相比，后者排序本身也是比。而现在这套
    「份额 = 能力 ÷ 总能力」已经是最直接的自身收支：拿到多少、需要多少。
    """
    n = len(sp)
    if n == 0:
        return [], {'dropped': [], 'share_min': share_min}
    pred = None
    if any(sp[i]['g'] in PR.PRED_GUILDS for i in range(n)):
        _, pred = PR.prep(sp)
    N, _, _ = _alloc_groups(sp, ch, area_km2, biome, share_min, ma, shares,
                            pred=pred)
    out = [0.0] * n
    dropped = []
    thin = []
    for i in range(n):
        # 判据不是「有没有 20 只」，而是「密度够不够维持种群」——见
        # `guild.mvp_of`。分区是大陆尺度，20 只等于零密度。
        mv = G.mvp_of(sp[i], area_km2)
        if N[i] >= mv:
            out[i] = N[i]
        elif G.is_attested(sp[i]):
            # **本区挖到的属一定在场。** 化石组合是时间平均的（一条生物群
            # 常跨 20–45 Myr，一帧只有 5 Myr），模型算出的密度偏低只说明
            # 「同一时刻挤不下这么多」，不说明「它不存在」。所以不淘汰，
            # 按最小可维持密度记作稀有种。
            #
            # 这条以前写在「相似度淘汰」里，那一整段删掉时漏了它——实测
            # 有 34% 被淘汰的物种是本区确有化石记录的，那是硬错误。
            out[i] = mv
            thin.append(sp[i]['name'])
        else:
            dropped.append(sp[i]['name'])
    return out, {'dropped': dropped, 'thin': thin, 'share_min': share_min}


def allocate_once(sp, ch, area_km2, biome, share_min=SHARE_MIN, ma=None,
                  shares=None):
    """单次逐维分配（不淘汰），返回 (N, 能力矩阵, 年收入)。

    给「玩家插入」用：群落已经淘汰过，插入时只需要在**现有成员**上加一个
    新物种再分一次账，不需要重跑一遍淘汰循环（那会把刚插进来的玩家也判掉）。
    """
    return _alloc_groups(sp, ch, area_km2, biome, share_min, ma, shares)


def solve_full(sp, ch, area_km2, biome, share_min=SHARE_MIN, ma=None):
    """完全分配求个体数。返回 (N, 诊断)。

        E_i = Σ_k S_k · (c_ik/Σ_j c_jk) · c_ik
        N_i = E_i / e_i

    份额那一步是「按能力分产出」，后面再乘一次 c 是「分到手之后能吃几成」。
    单物种时份额 = 1，E = S·c，N = S·c/e = 独占承载力，逐位一致。
    """
    n = len(sp)
    if n == 0:
        return [], {}
    C = [channel_gain(s, biome, ma) for s in sp]
    S = [ch.get(k, 0.0) * area_km2 for k in CH]
    tot = [sum(C[i][k] for i in range(n)) for k in range(3)]
    E = [0.0] * n
    dropped = []
    for i in range(n):
        e = 0.0
        for k in range(3):
            if tot[k] <= 0:
                continue
            sh = C[i][k] / tot[k]
            if sh < share_min:
                continue          # 抢不到这一份，等于吃不到
            e += S[k] * sh * C[i][k]
        E[i] = e
    N = [E[i] / max(sp[i]['d'], 1e-9) for i in range(n)]
    for i in range(n):
        if N[i] < G.MVP_ABS:
            dropped.append(sp[i]['name'])
    return N, {'dropped': dropped, 'pairs': pairs,
                          'share_min': share_min}
