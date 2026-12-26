# -*- coding: utf-8 -*-
"""淡水鱼食层：产量、体型谱、口径。

设计见 `docs/DESIGN-v4.0-鱼食层.md` 的阶段 1。三件事：

  1. 产量从「陆生脊椎产量 × 3」改成「水域面积 × 淡水鱼单产」
  2. 鱼产量按**体型谱**切成 6 箱（不是按分类群——水生的分化轴是尺寸）
  3. 口径是硬边界：吞不下的体型箱直接 0，不是打折

**只管淡水**（河流与湖泊）。中生代的内陆海、潟湖不在这一层里——那需要
盐度与海相数据，见设计文档待填第 3 项。
"""

import math

# ── 体型谱 ────────────────────────────────────────────────────────
# 6 个对数箱，从 1 克到 100 公斤。Sheldon 等（1972）发现海洋生物量在**等
# 对数体长箱**里大致相等——也就是说每一箱的总产量差不多。淡水与陆生也
# 大致成立（斜率略偏）。
#
# 这条规律让「按体型谱分产量」不需要任何新数据：只用总产量除以箱数。
# 真实的谱有斜率（大个体略少），留一个参数，初值 0。
FISH_BINS = (0.001, 0.01, 0.1, 1.0, 10.0, 100.0)     # kg
SHELDON_SLOPE = 0.0     # 生物量谱的倾斜，0 = 完全平坦

# **但产量份额不是平坦的。** Sheldon 说的是「生物量」在等对数箱里相等，
# 而产量 = 生物量 × 周转率，鱼的 P/B 随体重下降约 m^-0.25（与代谢同标度）。
# 所以 1 克的箱与 100 公斤的箱生物量一样，产量却差 (10^5)^0.25 ≈ 18 倍。
#
# 不加这一项的话，100 公斤的箱会分到 1/6 的产量，而它的鱼一年只长
# 0.3 倍体重——相当于假设大鱼的周转和小鱼一样快，巨型鱼食者会被高估
# 一到两个数量级。
BIN_PB_EXP = -0.25

# ── 产量 ──────────────────────────────────────────────────────────
# 淡水鱼净生产量，按**水面面积**计（kg·km⁻² 水面·yr⁻¹）。
# 4200 是中等营养状态湖泊/大河的量级：现生内陆水体自然鱼产量约
# 2 000–8 000，富营养湖可达 15 000 以上。中生代的泛滥平原湖群偏富营养，
# 取中上值。
FISH_PROD = 4200.0

# 其中被鱼食者拿走的部分。鱼类被更高营养级取食的比例约 30–60%，
# 取中值。**注意这不是 `PRED_HARVEST`（陆生 0.55）的复用**，
# 两者的对象不同：这里是从「鱼的生产量」里拿走，不含陆生的恐惧折扣。
FISH_HARVEST = 0.55

# ── 水域面积 ──────────────────────────────────────────────────────
# 区面积里有多少是水面。数据里没有这个字段（`frac` 不是，见设计文档），
# 只能用气候代理：干月数 + 年降水。
#
# 上限 18%：中生代低地遍布泛滥平原与湖群（莫里森组、热河群都是大湖系），
# 但一个「区」是大陆块尺度，不可能全是水。
WATER_MAX = 0.18

# 无 region 时（旧路径 `channels(biome)`）用的典型气候。不给的话
# 「热带雨林」和「荒漠」会算出**同一个**鱼产量，那显然不对。
BIOME_CLIMATE = {
    '热带雨林': (0, 2400), '温带森林': (1, 1100), '稀树草原': (5, 800),
    '温带草原': (6, 500), '荒漠': (10, 200),
}


def water_frac(dry=None, P=None):
    """水域面积占区面积的比例。

        WATER_MAX × (1 − 干月/12) × (0.25 + 0.75·min(1, P/1200))

    干月那一项是「一年里有几个月有水」，降水那一项是「水体能不能全年维持」。
    两者相乘而不是取其一：湿季短但降水大的地方（季风区）仍然有大河，
    而降水小的地方即使干月少也只有零星水塘。
    """
    d = 3.0 if dry is None else max(0.0, min(12.0, float(dry)))
    p = 900.0 if P is None else max(0.0, float(P))
    return WATER_MAX * (1.0 - d / 12.0) * (0.25 + 0.75 * min(1.0, p / 1200.0))


def supply(dry=None, P=None):
    """鱼食通道的供给（kg·km⁻² 陆地·yr⁻¹）。"""
    return FISH_PROD * FISH_HARVEST * water_frac(dry, P)


def bin_shares():
    """每个体型箱占鱼**产量**的份额，和为 1。

        份额_i ∝ 10^(斜率·i) × m_i^BIN_PB_EXP
                 ↑ 生物量谱        ↑ 周转率

    实测（`BIN_PB_EXP=-0.25`）：1 克箱 45%、10 克 25%、100 克 14%、
    1 公斤 8%、10 公斤 4.5%、100 公斤 2.5%。大鱼那一箱的产量只有最小
    那箱的十八分之一——这决定了巨型鱼食者为什么稀少。
    """
    n = len(FISH_BINS)
    mid = (n - 1) / 2.0
    w = [math.pow(10.0, SHELDON_SLOPE * (i - mid))
         * math.pow(FISH_BINS[i] / FISH_BINS[0], BIN_PB_EXP)
         for i in range(n)]
    t = sum(w)
    return [x / t for x in w]


# ── 口径：唯一的硬边界 ────────────────────────────────────────────
# 现生硬骨鱼张口高度 ≈ 0.25–0.35 倍体长，可吞猎物最大体重约 (gape)³ ×
# 密度比，折算到体重上约 3%。超出就是吞不下，没有渐变。
GAPE_RATIO = 0.03

# 颌型对有效口径的倍数。撕咬型（鲨、植龙、棘龙科）能攻击远大于口径的
# 猎物，但只能撕下一部分，效率要打折——这里用「放大口径 + 降低效率」
# 表达，效率折扣放在 `MODE_EFF` 的低体型段。
MODE_GAPE = {
    '吞噬': 1.0,
    '撕咬': 2.5,
    '滤食': 1.0,      # 滤食不看口径，看滤器密度
    '压碎': 1.0,
}

# 咬不动的部分：撕咬型处理大猎物时只能拿到一部分肉
MODE_EFF = {
    '吞噬': 1.00,
    '撕咬': 0.45,
    '滤食': 0.90,
    '压碎': 0.85,
}

# 口径内的偏好峰：捕食者吃自己体重的 1/32 左右（对数 -1.5）。
# 水生的捕食者-猎物比（PPMR）比陆生紧得多，现生鱼类多在 10–100 之间。
PEAK = -1.8
SIGMA = 0.8

# ── 取食方式 ──────────────────────────────────────────────────────
# 类群默认值 + 属级覆盖（与齿型矩阵同一套做法：属名优先）。
MODE_CLADE = {
    '兽脚类': '吞噬', '离龙类': '吞噬', '鳄形类': '吞噬',
    '翼龙类': '吞噬', '鸟类': '吞噬', '硬骨鱼': '吞噬',
    '软骨鱼': '撕咬', '龟类': '压碎', '哺乳形类': '吞噬',
}

MODE_TAXA = {
    # 撕咬：吻部长、齿大而粗、能攻击超过口径的猎物
    'Spinosaurus': '撕咬', 'Baryonyx': '撕咬', 'Suchomimus': '撕咬',
    'Irritator': '撕咬', 'Oxalaia': '撕咬', 'Ichthyovenator': '撕咬',
    'Siamosaurus': '撕咬', 'Cristatusaurus': '撕咬',
    'Hybodus': '撕咬', 'Ptychodus': '压碎',
    # 压碎：底栖、吃硬壳
    'Lepidotes': '压碎', 'Lepidotus': '压碎',
    # 滤食：细密齿耙/鲸须状构造，吃浮游与极小鱼。
    # 中生代最典型的是南翼龙（Pterodaustro）——上千枚针状齿当滤器，
    # 与现生的琵鹭/火烈鸟是同一个生态位，只是用牙而不是喙。
    # 栉颌翼龙科（Ctenochasmatidae）整科都是滤食：细密针状齿当滤器。
    # 这是中生代唯一确凿的「脊椎动物滤食」支系，南翼龙只是最极端的一个。
    'Pterodaustro': '滤食', 'Ctenochasma': '滤食', 'Gnathosaurus': '滤食',
    'Huanhepterus': '滤食', 'Kepodactylus': '滤食', 'Moganopterus': '滤食',
    'Feilongus': '滤食', 'Pterofiltrus': '滤食', 'Lonchodectes': '滤食',
    'Platodontopteryx': '滤食',
    # 现生类比：琵鹭与火烈鸟用喙当滤器，与南翼龙同一个生态位。
    'Platalea': '滤食', 'Phoenicopterus': '滤食', 'Presbyornis': '滤食',
}

# 滤食可以吃到的体型箱（权重）。滤器捕的是浮游动物与极小幼鱼，
# 与口径无关——所以 5 公斤的南翼龙吃的是 1 克的箱，而 5 公斤的
# 一般鱼食者（口径 0.15 kg）只能吃到 0.1 的箱。
# 滤食的权重不能给满：滤器不挑食，只能按水体里的密度被动截留，
# 所以对每一箱的效率都低于「主动追一条鱼」。给满（1.0/1.0/0.25）时
# 南翼龙的兑现率是 8.0，比同体重的吞噬型高 2.4 倍——太高了。
WINDOW_CUT = 0.03      # 取食窗口的截断：低于它算「碰不到」

FILTER_BINS = {0: 0.75, 1: 0.55, 2: 0.10}

# ── 滤食的体型窗：为什么是「中小型」──────────────────────────────
# 滤食不靠口径，靠**滤器的相对面积**与**处理水的速率**。体重上去之后，
# 单位体重能过筛的水量下降，而维持需求按体重的 0.75 次方涨：
#
#     滤食效率(m) = exp(−(log₁₀(m / 10 kg))² / (2 × 1.0²))
#
#   3 kg 0.78   10 kg 1.00   30 kg 0.87   100 kg 0.47
#   260 kg 0.35（门槛） 300 kg 0.30（出局） 1.5 t 0.006
#
# 峰值放在 10 kg，是因为现生淡水滤食者（琵鹭 1.5 kg、火烈鸟 3 kg、
# 鲢鱼 5 kg）与中生代的南翼龙（5 kg）都在这一带。恐手龙 6 吨也滤食，
# 但它是**湿地宽喙**路线——用巨大的喙在浅水里兜，不靠密齿过滤，
# 那是另一条路径，不该用这条曲线。
#
# 这一项让「无齿喙 + 半水生 + 中小型」成为一条真的生态位：60 kg 的
# 滤食者能吃到 1–10 g 的浮游与幼鱼，而同体重的吞噬者口径下限是
# 1.8 kg（0.03 × 60），两者的猎物完全不重叠。
FILTER_M_OPT = 10.0
FILTER_SIGMA_M = 0.90

# 形态门槛：没齿的喙（或细密滤齿）+ 真的进得了水。
FILTER_AQUA_MIN = 0.30


def filter_skill(m):
    """体型对滤食效率的折扣，[0,1]。"""
    mm = max(float(m or 1.0), 1e-6)
    x = math.log10(mm / FILTER_M_OPT)
    return math.exp(-(x * x) / (2.0 * FILTER_SIGMA_M ** 2))


def mode_of(sp):
    """该物种的取食方式。

    优先级：显式指定 > 属名/类群 > **形态判定**。

    形态判定是为玩家物种留的入口：一个自定义名字的物种不可能出现在
    `MODE_TAXA` 里，而玩家点出来的「无齿喙 + 半水生 + 中小型」应当真的
    能用滤食。判据三条，缺一不可：

      1. `beak` 为真（无齿喙节点给）
      2. 水轴 ≥ 0.30（半水生节点给 0.35，涉水类群自带 0.3 上下）
      3. 体重的滤食效率 ≥ 0.35（≈ 1.4–260 kg，见 `filter_skill`）

    第 3 条就是「中小型」：60 kg 还能滤（0.78），300 kg 只剩 0.13，
    1.5 吨 0.013——不是禁止，是**不划算**，与体重窗的定义一致。
    """
    md = sp.get('mode')
    if md in MODE_EFF:
        return md
    nm = sp.get('name') or ''
    if nm in MODE_TAXA:
        return MODE_TAXA[nm]
    g = nm.split(' ')[0]
    if g in MODE_TAXA:
        return MODE_TAXA[g]
    if sp.get('beak'):
        eq = sp.get('eq') or ()
        aqua = float(eq[0]) if eq else float(sp.get('aqua') or 0.0)
        if aqua >= FILTER_AQUA_MIN and filter_skill(sp.get("m")) >= 0.35:
            return '滤食'
    return MODE_CLADE.get(sp.get('clade', ''), '吞噬')


def window(m, mode, bm):
    """体重 m 的取食者对体重 bm 的猎物箱的取食窗口，[0,1]。"""
    if mode == '滤食':
        w = FILTER_BINS.get(FISH_BINS.index(bm) if bm in FISH_BINS else -1, 0.0)
        return w * filter_skill(m)
    mm = max(m or 1.0, 1e-6)
    if bm > mm * GAPE_RATIO * MODE_GAPE.get(mode, 1.0):
        return 0.0                       # 吞不下，硬边界
    x = math.log10(bm / mm)
    return math.exp(-((x - PEAK) ** 2) / (2.0 * SIGMA ** 2))


# ── 参照取食者 ────────────────────────────────────────────────────
# 100 kg 的吞噬型鱼食者。用它把能力归一化到「1.0 = 一个普通鱼食者的水平」，
# 与植食层的「5 吨参照植食者」同一个做法——单物种时 N 正好等于独占承载力。
REF_M = 100.0
_REF = [None]


def ref_base():
    """参照取食者按体型箱份额加权的取食能力总和（归一化分母）。"""
    if _REF[0] is None:
        sh = bin_shares()
        mode = '吞噬'
        _REF[0] = sum(sh[i] * window(REF_M, mode, bm) * MODE_EFF[mode]
                      for i, bm in enumerate(FISH_BINS)
                      if window(REF_M, mode, bm) >= WINDOW_CUT) or 1.0
    return _REF[0]


def ability_vec(sp):
    """该物种对 6 个体型箱的取食能力，已除以参照值。

    与植食的 `group_ability` 同理：单物种时份额为 1，年收入 =
    供给 × 能力，正好等于它独占时的取食量。
    """
    m = sp.get('m')
    mode = mode_of(sp)
    eff = MODE_EFF.get(mode, 1.0)
    base = ref_base()
    # 高斯尾截断：窗口 < 3% 的箱**碰不到**，不是「碰到一点」。
    # 这一条是「滤食」成为一条真路线的前提——不截断时，20 kg 的吞噬者对
    # 1 g 箱的窗口是 0.007、对 10 g 是 0.28，它的箱集合与滤食者完全相同
    # （都是前三个箱），而份额归一后「无竞争时拿满它能碰到的箱」，
    # 于是两者的 N 逐位相同，滤食只剩 9% 的平均差。
    # 截断之后，20 kg 吞噬者只能碰 10 g / 100 g / 1 kg（47% 产量），
    # 滤食者碰 1 g / 10 g / 100 g（84%）。猎物集合不再重叠。
    return [(window(m, mode, bm) * eff / base if window(m, mode, bm) >= WINDOW_CUT else 0.0)
            for bm in FISH_BINS]


def fish_gain(sp):
    """该物种的鱼食兑现率，1.0 = 参照取食者水平。

    与 `habitat.plant_gain` 对称：供给端是「鱼产量 × 体型箱份额」，
    `core_capacity` 与逐维分配都用这一个函数，避免两条路径各算一套。
    """
    sh = bin_shares()
    av = ability_vec(sp)
    return sum(sh[i] * av[i] for i in range(len(FISH_BINS)))


def _guard():
    err = []
    w = water_frac(3, 900)
    if not (0.0 <= w <= WATER_MAX):
        err.append('水域占比越界：%.3f' % w)
    if abs(sum(bin_shares()) - 1.0) > 1e-9:
        err.append('体型箱份额和不为 1')
    if abs(fish_gain({'m': REF_M, 'clade': '硬骨鱼', 'name': 'x'}) - 1.0) > 1e-9:
        err.append('参照取食者的兑现率不为 1')
    # 口径必须是真的硬边界：4 吨的捕食者吃不到 1 吨的鱼
    if window(4000.0, '吞噬', 100.0) <= 0:
        err.append('4000 kg 的吞噬者应能吃到 100 kg 的鱼')
    if window(100.0, '吞噬', 100.0) > 0:
        err.append('100 kg 的吞噬者不该吃到 100 kg 的鱼')
    # 滤食必须能吃到最小的箱，而普通吞噬者吃不到
    if window(5.0, '滤食', 0.001) <= 0:
        err.append('滤食者应能吃到 1 g 的箱')
    if window(5.0, '吞噬', 0.001) <= 0:
        err.append('5 kg 的吞噬者应能吃到 1 g 的箱（不该为 0）')
    # 滤食的重点在**最小的两箱**：同体重的吞噬者峰值在中箱，滤食者在小箱。
    # 这一条保证「滤食」不是一个空标签——它真的把取食重心挪到了浮游一档。
    f5 = {'name': 'Pterodaustro', 'clade': '翼龙类', 'm': 5.0}
    t5 = {'name': 'Anhanguera', 'clade': '翼龙类', 'm': 5.0}
    af, at = ability_vec(f5), ability_vec(t5)
    if not (af[0] > at[0]):
        err.append('滤食者对小箱的能力应高于同体重吞噬者')
    if not (af[2] < at[2]):
        err.append('滤食者对 100 g 箱的能力应低于同体重吞噬者')
    # 大体型能吃到更大的箱，但单只分到的**生产份额**反而更小——
    # 这是密度随体重下降的来源，不是 bug。
    big = {'m': 4000.0, 'clade': '兽脚类', 'name': 'Spinosaurus'}
    sml = {'m': 1.0, 'clade': '硬骨鱼', 'name': 'x'}
    if max(ability_vec(big)) <= 0:
        err.append('巨型鱼食者应至少能吃到最大的箱')
    if window(1.0, '吞噬', 100.0) > 0:
        err.append('1 kg 的鱼不该吃到 100 kg 的鱼')
    if not (0.0 < fish_gain(big) < fish_gain(sml)):
        err.append('巨型鱼食者的兑现率应小于小鱼的（%.3f vs %.3f）'
                   % (fish_gain(big), fish_gain(sml)))
    if err:
        raise AssertionError('；'.join(err))


_guard()
