# -*- coding: utf-8 -*-
"""
v2.102 能量模型 —— 生存能耗与体型演化的 EP 代价

三件事，一个底层：

  ① 生存能耗    BMR（Kleiber） → FMR（活动） → 日需 → 进食量 → 终身预算
  ② 体成分      组织比代谢率求和；节点通过改变某一种组织的质量参与进来
  ③ 体型代价    EP ∝ |ln(m1/m0)|，与绝对体重几乎无关

------------------------------------------------------------------
核心结果：指数相消
------------------------------------------------------------------
三条异速关系：

    BMR        ∝ M^0.75     Kleiber 1932
    世代时间    ∝ M^0.25     体型越大，一代越长
    寿命        ∝ M^0.25     （与世代时间同指数）

一次体型变化的能量代价 ≈ 需要多少代 × 每代的维持能耗：

    代价 ∝ |Δln M| / r  ×  BMR × t_gen  ∝  |Δln M| · M^0.75 · M^0.25
         = |Δln M| · M^1.0

而「值不值」要跟什么比？比**终身能量预算**：

    终身预算 = BMR × 寿命 ∝ M^0.75 · M^0.25 = M^1.0

两者同阶，**M 整项约掉**，剩下无量纲的 |Δln M|。

    0.75（代谢） + 0.25（世代） − 1.00（寿命） = 0

所以「霸王龙从 8000 kg 长 100 kg」便宜，不是因为霸王龙特殊，是因为
**任何体型的任何动物，改变同样比例的身材，代价都一样**。这正是用户说的
「EP 应该和倍数相关，而不是绝对 kg」——它不是简化，是三条异速指数互相
抵消的必然结果。

唯一残留的绝对体重项是骨骼：骨量 ∝ M^1.08（Anderson et al. 1985；
Prange et al. 1979），所以「同样 +20%，大animal 要重建的骨量更多」。
这一项以 (√(m0·m1)/M_ref)^β 的形式进入，β = 0.11 —— 与既有 trim 公式同值。

------------------------------------------------------------------
文献锚点
------------------------------------------------------------------
Kleiber 1932         BMR = 70 kcal·d⁻¹·kg⁻⁰·⁷⁵ ≈ 3.40 W·kg⁻⁰·⁷⁵
Nagy 2005            FMR/BMR：真兽类≈3，鸟类更高，大型草食者更低
Rolfe & Brown 1997   器官求和只能解释 BMR 的 35–40%，其余是「其余组织」的
                     蛋白周转与离子泵——所以 q_rest 比器官低但仍是主体
Wang et al. 2001     组织比代谢率（脑/肝/心/肾/肠/肌肉/骨/脂）
Anderson et al. 1985 骨骼质量 ∝ M^1.08
Wieser 1994          生长效率 K₂ ≈ 0.5（内温动物）
Speakman 2005        「代谢钟」：终身能耗/克在 700–1500 kJ·g⁻¹ 之间近乎恒定
Karasov / Robbins    同化率：肉 0.80 / 鱼 0.85 / 虫 0.70 / 植 0.45
Alroy 1998; Hone & Benton 2005   Cope 法则与体型演化的方向性
"""

import math

# =====================================================================
# 参数
# =====================================================================
P = {
    # 维持
    'kleiber': 3.40,        # W·kg^-0.75
    'qRefMass': 50.0,       # 组织比代谢率的基准体重（kg）
    'qExp': -0.25,          # 组织比代谢率随体重下降（Kleiber 的直接推论）

    # 活动
    'actBase': 2.10,        # 巡猎（默认态）的 FMR/BMR

    # 生长 / 建成
    'kJperG': 5.5,          # 瘦组织能量密度 kJ·g⁻¹（4.7–7）
    'eta': 0.50,            # 生长（生产）效率 K₂

    # 体型代价
    'mRef': 50.0,           # 骨骼异速的基准体重
    'beta': 0.11,           # 骨骼 ∝ M^1.08 的残留：每单位体重的骨量 ∝ M^0.08
    'epPerEfold': 6.4,      # 一个 e-fold（×2.718）的体型变化 ≈ 6.4 EP
    'kUp': 1.00,            # 变大：要合成组织（含 η 损失）
    'kDown': 0.62,          # 变小：只吸收不合成，但仍要拆解（骨吸收 + 代谢下调）
    'epShare': 0.002,       # 1 EP ≡ 终身能量预算的 0.2%

    # 寿命
    'lifeCoef': 4.0,        # 寿命 = 4.0·M^0.25 年（8000 kg → 37.8 年）
    'lifeExp': 0.25,
}

# =====================================================================
# 体成分：基准异速
# =====================================================================
_BONE0, _BONE_EXP = 0.090, 0.08      # 骨骼占比 ∝ M^0.08
_BRAIN_K, _BRAIN_EXP = 0.00227, 0.698  # 脑质量 ∝ M^0.70（锚：T. rex 1.2 kg / 孔子鸟 2 g）
_GUT0, _GUT_EXP = 0.022, -0.08
_LUNG0, _LUNG_EXP = 0.009, -0.05
_FAT0 = 0.060

# 组织比代谢率（W·kg⁻¹，50 kg 基准；全部按 (M/50)^-0.25 缩放，
# 缩放因子在 μ 里约掉，所以这里只存基准值）
Q = {'bone': 0.30, 'brain': 11.0, 'gut': 7.0, 'lung': 3.0, 'fat': 0.15}

_QREST = None


def _q_rest():
    """解出「其余组织」的比代谢率，使 50 kg 基准体成分的加权和正好 = Kleiber。

    这一步是模型的自洽点：q_rest 不是拍的，是从 Kleiber 反解出来的。
    反过来说，如果哪天改了 Q 里的任何一个数，BMR 仍然会等于 Kleiber——
    变的只是「哪一部分代谢算在哪一种组织头上」。
    """
    global _QREST
    if _QREST is not None:
        return _QREST
    c0 = _base_comp(50.0)
    rest = 1.0 - sum(c0.values())
    s = sum(c0[k] * Q[k] for k in Q)
    _QREST = (P['kleiber'] - s) / rest
    return _QREST


def _base_comp(M):
    """同体重基线体成分（没有任何节点修饰）。各分量之和不保证为 1，由 rest 补齐。"""
    return {
        'bone': _BONE0 * (M / 50.0) ** _BONE_EXP,
        'brain': _BRAIN_K * M ** (_BRAIN_EXP - 1.0),
        'gut': _GUT0 * (M / 50.0) ** _GUT_EXP,
        'lung': _LUNG0 * (M / 50.0) ** _LUNG_EXP,
        'fat': _FAT0,
    }


# =====================================================================
# 节点 → 体成分 / 活动
# =====================================================================
# 只有**比代谢率明显偏离平均、且节点真的在改它的量**的组织值得接：
#   脑 11 W/kg（3.2× 平均）、肠 7（2.1×）、肺 3（0.9×）
#
# 特意**不接骨骼**。骨骼只有 0.30 W/kg，把它接进来会得到一个荒谬的读数：
# `巨型头骨`（骨量 ×1.35）显示「日常支出 −2.7%」——因为按每公斤算，
# 用便宜的骨头替换掉平均组织当然省电。数学没错，但方向是错的：
# 骨骼的增减本来就是**质量**的事（`气囊扩张` / `长骨气腔化` 都带 `size-0.05`），
# 由体重轴去表达；再用体成分表达一次，等于既算质量又算代谢，还都算反了。
#
# 同理不接肌肉：静息只有 0.6 W/kg，但带着整套血管与蛋白周转，净效应接近平均。
# 结论（也是这一版的一个发现）：**牙齿、角、冠、爪、尾羽这些外骨与附件
# 基本不改代谢**。能改代谢的身体部位只有脑、肠、肺，加上活动方式。
COMP_MOD = {
    '大脑化': {'brain': 2.50},
    '嗅觉增强': {'brain': 1.12},
    '视觉增强': {'brain': 1.08},
    '肠腔扩张': {'gut': 2.20},
    '气囊扩张': {'lung': 1.80},
}

# 活动倍数（在 actBase 上加减）
ACT_MOD = {
    # 接近方式：伏击是「等」，追击是「追」，巡猎（默认）在中间
    '伏击猎手': -0.35,
    '追击猎手': +0.85,
    '协同围猎': +0.10,
    '近身压制': -0.05,
    # 飞行：扑翼是脊椎动物里最贵的一种移动
    '动力飞行': +1.20,
    '膜翼': +0.45,
    '后足翼羽': +0.15,
    '四足弹射': +0.10,
    '空中捕食': +0.20,
    # 呼吸：气囊给的是**有氧上限**，不是省电——能持续更久，也就花得更多
    '气囊扩张': +0.15,
    # 生态与行为
    '迁徙': +0.30,
    '群居': -0.10,
    '半水生': +0.25,
    '储水组织': -0.08,
    '散热调节': -0.05,
    '食虫专精': +0.25,
    '树栖': +0.05,
    '洞穴栖息': -0.10,
    '悬垂栖息': -0.05,
}

# 食物：能量密度 kJ·g⁻¹ 湿重，同化率
#
# 四类，第四类（昆虫）是 v2026.13 补的。之前食虫者借用「肉食」的 7.0 kJ/g，
# 但昆虫湿重只有 4.5–5.5 kJ/g（脂肪含量低、含水量 65–75%，Cummins & Wuycheck
# 1971 的淡水无脊椎均值 4.5；陆生昆虫干重 20–23 kJ/g、含水 70% 折算约 5.5）。
# 7.0 是脊椎动物肌肉的数，差 1.4 倍——食虫者的进食量因此被低估、承载力
# 被高估 1.4 倍。同化率取 0.78：几丁质难消化，但食虫的鸟兽消化道短、
# 通过快、几丁质酶活性高，实测同化率 70–85%（Bell 1990 综述）。
FOOD = {'肉食': (7.0, 0.80), '鱼食': (5.0, 0.85), '植食': (4.2, 0.45),
        '昆虫': (5.0, 0.78)}


def composition(M, owned, diet):
    """当前体成分（质量占比）。基线按体重算，节点乘上去，rest 补齐。"""
    o = set(owned)
    c = _base_comp(M)
    for nid, mods in COMP_MOD.items():
        if nid not in o:
            continue
        for t, f in mods.items():
            c[t] *= f
    # 肠道随植食份额扩张：肉食者肠道 3–5% 体重，植食者可到 10–15%
    plant = (diet or {}).get('植食', 0.0)
    c['gut'] *= 1.0 + 2.2 * plant
    c['rest'] = 1.0 - sum(c.values())
    return c


def _qsum(c):
    qr = _q_rest()
    rest = c.get('rest', 1.0 - sum(c.values()))
    return sum(c[k] * Q[k] for k in Q) + rest * qr


def metabolic_ratio(M, owned, diet):
    """体成分对 BMR 的乘数。基线时为 1，所以 BMR 严格等于 Kleiber。"""
    mu = _qsum(composition(M, owned, diet)) / _qsum(_base_comp(M))
    return mu


def activity(M, owned):
    """FMR / BMR。含小型恒温代价——BMR 定义在热中性区，而小动物大多数时候不在那里。"""
    o = set(owned)
    a = P['actBase']
    for nid, v in ACT_MOD.items():
        if nid in o:
            a += v
    ts = min(1.20, 0.55 * (1.0 / max(M, 1e-3)) ** 0.25)
    if '绒羽' in o:
        ts *= 0.45          # 保温：降低下临界温度，冷天少烧一截
    a += ts
    return max(1.20, a)


def diet_shares(diet):
    """把各类食物的适配度归一成能量份额；全零时按纯肉食。

    四类（植食/肉食/鱼食/昆虫）。传入的 dict 缺哪一类就当 0——玩家的
    ptable 只用三元组、老存档里也没有第四项，缺项必须是合法的输入。
    """
    d = diet or {}
    tot = sum(max(0.0, d.get(k, 0.0)) for k in FOOD)
    if tot <= 0:
        return {k: (1.0 if k == '肉食' else 0.0) for k in FOOD}
    return {k: max(0.0, d.get(k, 0.0)) / tot for k in FOOD}


_EP_CACHE = {}


def energy_profile(M, owned, diet):
    """一次算全：BMR / FMR / 日需 / 进食 / 终身预算。"""
    # 纯函数缓存：owned/diet 在群落求解的热循环里被反复以同一份值调用
    # （cap_by_channel 每轮迭代都重算），后期帧物种数 20+，不缓存会把
    # 单帧 ptable 从几十秒拖到十几分钟。键规范化后命中，语义不变。
    key = (M, tuple(sorted(owned)), tuple(sorted((diet or {}).items())))
    hit = _EP_CACHE.get(key)
    if hit is not None:
        return hit
    mu = metabolic_ratio(M, owned, diet)
    bmr = P['kleiber'] * M ** 0.75 * mu
    act = activity(M, owned)
    fmr = bmr * act
    kj_day = fmr * 86.4                       # 1 W = 86.4 kJ·d⁻¹
    sh = diet_shares(diet)

    # 每一类食物各自按自己的同化率折算，再求和——杂食者两头都要吃，不是平均
    intake_g = 0.0
    by_kind = {}
    for k, s in sh.items():
        if s <= 0:
            by_kind[k] = 0.0
            continue
        ed, asm = FOOD[k]
        g = s * kj_day / (ed * asm)
        by_kind[k] = g
        intake_g += g

    years = P['lifeCoef'] * M ** P['lifeExp']
    life_kj = kj_day * 365.25 * years
    out = {
        'bmr': round(bmr, 3),
        'fmr': round(fmr, 3),
        'act': round(act, 3),
        'mu': round(mu, 4),
        'kjDay': round(kj_day, 1),
        'intakeKgDay': round(intake_g / 1000.0, 4),
        'intakeByKind': {k: round(v / 1000.0, 4) for k, v in by_kind.items()},
        # v2.103：三类食物各自的质量份额，与上面的「适配度」不是一回事。
        # 适配度说的是「这副身体适合吃什么」，质量份额说的是「一天真的吞下多少公斤」。
        # 两者之间隔着同化率：植物的 4.2×0.45 = 1.89 kJ/g，肉是 7.0×0.80 = 5.6，
        # 所以同样一份能量，叶子要重 2.96 倍。镰刀龙的适配度是 肉0.46/植0.70，
        # 但按质量是 肉 18% / 植 82%。
        'intakeShareByKind': {
            k: round(v / intake_g * 100.0, 2) if intake_g > 0 else 0.0
            for k, v in by_kind.items()},
        # 能量份额（= 归一化后的适配度），和质量份额并排看才看得出同化率的作用
        'energyShareByKind': {k: round(s * 100.0, 2) for k, s in sh.items()},
        'intakePctBody': round(intake_g / 1000.0 / M * 100.0, 2),
        'lifeYears': round(years, 2),
        'lifeGJ': round(life_kj / 1e6, 2),
        'comp': {k: round(v, 5) for k, v in composition(M, owned, diet).items()},
    }
    _EP_CACHE[key] = out
    return out


# =====================================================================
# 体型演化的 EP 代价
# =====================================================================
def size_ep(m0, m1):
    """从 m0 变到 m1 的演化代价（EP，未取整）。

    只依赖 |ln(m1/m0)| 与几何均值——不依赖绝对 Δkg。
    """
    if m0 <= 0 or m1 <= 0 or m0 == m1:
        return 0.0
    d = math.log(m1 / m0)
    geo = math.sqrt(m0 * m1)
    scale = (geo / P['mRef']) ** P['beta']
    k = P['kUp'] if d > 0 else P['kDown']
    return P['epPerEfold'] * abs(d) * scale * k


def size_ep_int(m0, m1):
    return max(1, int(math.ceil(size_ep(m0, m1) - 1e-9)))


def size_ep_detail(m0, m1):
    """给文档和面板用的分解。"""
    d = math.log(m1 / m0)
    geo = math.sqrt(m0 * m1)
    scale = (geo / P['mRef']) ** P['beta']
    k = P['kUp'] if d > 0 else P['kDown']
    efolds = abs(d) / math.log(2.0)
    return {
        'lnRatio': round(d, 4),
        'folds': round(m1 / m0, 4),
        'efolds': round(efolds, 3),
        'scale': round(scale, 4),
        'k': k,
        'ep': round(size_ep(m0, m1), 3),
        'lifeShare': round(size_ep(m0, m1) * P['epShare'] * 100, 3),
    }


def doc():
    """推给前端的一组参数与表——两边共用，避免手抄两份常数。"""
    return {'p': P, 'q': Q, 'qRest': round(_q_rest(), 5),
            # 基准体成分：{组织: (50 kg 处的系数, 异速指数)}；fat 是常数
            'base': {'bone': [_BONE0, _BONE_EXP],
                     'brain': [_BRAIN_K, _BRAIN_EXP],
                     'gut': [_GUT0, _GUT_EXP],
                     'lung': [_LUNG0, _LUNG_EXP],
                     'fat': _FAT0},
            'comp': COMP_MOD, 'act': ACT_MOD,
            'food': {k: list(v) for k, v in FOOD.items()}}
