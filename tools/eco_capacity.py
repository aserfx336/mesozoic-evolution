# -*- coding: utf-8 -*-
"""生态容量：一片地到底能养多少个玩家物种。

这一层不动演化树，也不动能量公式。它只把 v2.102 算出来的「每天要吃多少」
接到「一片地一年长出多少吃的」上去，问一个玩家迟早会问的问题：

    我把这个物种放进这张地图，它活得下去吗？还能再放几个？

── 为什么不是「物种数上限」──────────────────────────────────
生态学里没有「一个生态系统最多容纳 N 个物种」这种东西。有的是**能量预算**：
一片地一年长出多少可食用的东西，被多少张嘴分。物种数只是这个预算除以
「每个物种至少要多少」的结果。所以游戏里该给的是一块地 + 一份预算，
不是 12 个空槽。

── 链路 ────────────────────────────────────────────────────
    营养级 1  植物    NPP（Whittaker 1975 生物群区表）
        │ 收获率 5%（Whittaker & Likens 1973 的全球陆地均值）
    营养级 2a 昆虫    无脊椎植食者，生产/同化 25%（变温动物，效率高）
    营养级 2b 脊椎植食 生产/同化 2%（恒温动物，能量大半烧在体温上）
        │ 被捕食 40%
    营养级 3  肉食    猎物生产量 × 40% 可被收获

四个食物通道各自可供养的质量密度差两个数量级——这一点是整个模型里
最有设计价值的东西：**吃虫比吃鹿便宜 40 倍**。

── 三个锚点（用来确认参数没离谱）────────────────────────────
    5 t 植食动物     模型 1.9 只/km²      现实非洲象 0.5–2 只/km²
    150 kg 狮        模型 0.22 只/km²     塞伦盖蒂实测 0.2–0.3
    8 t 霸王龙       模型 0.010 只/km²    Marshall et al. 2021 推算 0.0087
三个锚点差 3 个数量级，同一套参数全中——所以下面的数可以当真。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import energy_model as EM
import habitat as HB

# ── 立地条件：NPP，kJ·m⁻²·yr⁻¹（Whittaker 1975 生物群区表换算）────────
BIOME = {
    '热带雨林': 35000.0,
    '温带森林': 21000.0,
    '稀树草原': 10000.0,
    '温带草原': 8000.0,
    '荒漠': 1600.0,
}
DEFAULT_BIOME = '稀树草原'

# ── 生态学参数（每个都标了出处；改这几个数就是调难度）────────────────
HARVEST_PLANT = 0.05   # 植物通道：NPP 中被植食动物**吃进肚子**的份额。
                       #
                       # **口径容易搞混，这里写清**（2026-11-14 核对）：
                       #   · Whittaker & Likens 1973 的 5% 与 Cebrian & Lartigue
                       #     2004 的中位 1.9%（区间 0.24–29%）都是「被吃掉」。
                       #   · McNaughton 1985 的 66% 是塞伦盖蒂**地上 NPP 被移除**
                       #     的份额，含踩踏、凋落、昆虫取食，不等于吃进肚子。
                       #   · 按塞伦盖蒂的实际数字反推吃进肚子的部分：1.4M 头大型
                       #     草食动物、平均 150 kg、日食干物质约 3% 体重 →
                       #     年摄入 2.3e9 kg 干 ÷ NPP 2.5e10 kg 干 = **9.2%**。
                       #
                       # 所以模型取 5% 只比塞伦盖蒂低 1.8 倍，不是低 13 倍。
                       # 而生物量已经落在现生活重区间（见 docs/ALGO-STATUS 第七节），
                       # 提高到 9% 会让稀树草原从 7 078 涨到约 12 700，贴上沿。
                       #
                       # **不要单独改这个数。** 它和「每只年进食量」是一对补偿关系：
                       # 模型群落以巨型为主（年进食 12–16 倍体重），现生草原以
                       # 200 kg 的角马为主（36 倍）。同样供给下，巨型主导的群落
                       # 生物量天然更高。改一头，生物量就整体平移。
PROD_EFF_INSECT = 0.25 # 无脊椎动物生产/同化（变温，Peters 1983 量级）
INSECT_SHARE = 0.03    # 无脊椎植食者吃掉 NPP 的份额（草原 5–10%，森林更低）
HARVEST_INSECT = 0.35  # 昆虫被食虫者收获的份额
PROD_EFF_VERT = 0.02   # 恒温动物生产/同化（Humphreys 1979：1–3%）
VERT_PB = 0.20         # 脊椎植食行会的年生产/生物量比。塞伦盖蒂实测约 0.2
                       # （8 000 kg/km² 支撑 1 500–2 000 kg/km²·yr⁻¹ 的新肉）
HARVEST_VERT = 0.50    # 脊椎猎物生产量中被捕食的份额。Sinclair 的塞伦盖蒂
import aquatic as AQ
                       # 数据显示捕食者拿走 30–50%
FISH_MULT = 3.0        # 水生态传递效率高于陆生（Pauly & Christensen 1995：10.1% vs 5–7%）

# ── 昆虫通道的温度调制 ────────────────────────────────────────────
# `insect` 原来只由 NPP 驱动，年均温完全没进模型。但变温动物的世代数由
# 有效积温决定：同一种昆虫在 30°C 一年能走完 3–4 代，在 10°C 只有 1 代。
# 世代数直接乘在**生产量**上（P/B），所以这是同一条通道的第二个乘子。
#
# Q10 = 2 是变温动物代谢率的通用尺度（Pörtner 2001, Nature 413:127 的综述
# 给 1.8–2.5；昆虫具体到 20–30°C 区间多在 2 上下）。参考温度取 25°C，
# 因为 `BIOME` 的 NPP 是在热带生物群区标定的，那边的年均温就是这个量级。
INSECT_T_REF = 25.0    # °C，标定温度
INSECT_Q10 = 2.0       # 每升 10°C 生产量翻几倍
INSECT_T_LO = 0.35     # 低温端下限：接近 0°C 时昆虫并非停产，只是极慢
INSECT_T_HI = 1.60     # 高温端上限：超过 30°C 后水分胁迫压过积温收益

MVP = 500              # 最小可存活种群（Soulé 1980 的 500 法则）
CARBONE_MASS = 21.5    # kg；Carbone et al. 1999：低于此体重的食肉动物
                       # 无法只靠脊椎猎物维生，必须转向无脊椎动物

# 单位换算：MJ per kg 湿重（和 energy_model.FOOD 一致）
KJ_PLANT, KJ_MEAT, KJ_FISH = 4200.0, 7000.0, 5000.0
KJ_INSECT = 5000.0

# 猎物的营养级：植物 1.0、陆生动物 2.2（多数是植食与小型杂食）、鱼 2.5、
# 昆虫 2.0（无脊椎植食者，正好卡在植物与脊椎动物之间——这也是食虫者在
# 营养级上「介于两者之间」的由来：TL 2.6 上下，比小型肉食者低半级）
PREY_TL = {'肉食': 2.2, '鱼食': 2.5, '植食': 1.0, '昆虫': 2.0}


def trophic_level(diet):
    """TL = 1 + Σ 份额 × 猎物 TL。纯植食 2.0，纯肉食 3.2，棘龙约 3.4。

    这是教科书定义（Lindeman 1942 用的就是这个式子），不需要新字段——
    已有的三个食性数直接算得出来。TL 只用来标位置和做界面，
    成本还是按四个通道分开算（因为 TL 相同、通道不同，价格差 8 倍）。
    """
    sh = EM.diet_shares(diet)
    return 1.0 + sum(s * PREY_TL[k] for k, s in sh.items())


def insect_climate(T):
    """昆虫生产量的温度系数。T 为年均温 °C，None 时返回 1（不调制）。"""
    if T is None:
        return 1.0
    f = INSECT_Q10 ** ((T - INSECT_T_REF) / 10.0)
    return max(INSECT_T_LO, min(INSECT_T_HI, f))


def channels(biome=DEFAULT_BIOME, T=None):
    """1 km² 一年各自能供多少公斤（含不可食部分已扣除）。单位 kg·km⁻²·yr⁻¹。

    `T` 年均温（°C）只调制昆虫通道——植物由 NPP 直接给出，肉食/鱼食由
    脊椎生产量派生，它们的温度依赖已经隐含在 `BIOME` 的 NPP 里。传 None
    时与旧行为逐位相同（`insect_climate` 返回 1.0）。
    """
    npp_kj = BIOME[biome] * 1e6                       # kJ·km⁻²·yr⁻¹

    # plant_rel：相对稀树草原的可食植物生产力（非木质份额 × 分层取食率）。
    # 0.05 这个系数是在塞伦盖蒂标定的，所以只让**相对**关系变、绝对值不动——
    # 象/狮/霸王龙三个锚点因此不受影响。雨林 0.10、温带森林 0.14、疏林 1.00。
    plant = npp_kj * HARVEST_PLANT * HB.plant_rel(biome) / KJ_PLANT

    # 昆虫：无脊椎植食者吃掉 NPP 的 INSECT_SHARE，其中 PROD_EFF 变成虫体，
    # 再被食虫者收获 HARVEST_INSECT。温度乘在**生产量**上（世代数），
    # 不乘在收获率上——变温的是虫，不是吃虫的。
    insect = npp_kj * INSECT_SHARE * PROD_EFF_INSECT * HARVEST_INSECT / KJ_INSECT
    insect *= insect_climate(T)

    # 脊椎猎物：先算植食者的生物量密度，再乘 P/B 得年生产量，再乘被捕食率。
    # 昆虫那一路也是食物，但植食脊椎动物主要吃植物——不重复计。
    #
    # `plant` 已经是「脊椎动物实际能吃掉的那一份」（非木质 × 分层取食率），
    # 不要再乘 herb_realized——那是同一件事的第二种写法，乘两次就是双计。
    prey_kg = plant                                     # 植食者能吃到的那份
    b_herb = prey_kg / _intake_per_kg(500.0)             # 500 kg 作行会代表
    vert = b_herb * VERT_PB * HARVEST_VERT

    # 鱼食**不再从陆生脊椎产量派生**。旧写法 `fish = vert × 3` 的含义是
    # 「这片森林的脊椎动物多，湖里的鱼就多」——方向碰巧对（降水多→水体多），
    # 但机制完全不成立，而且与「只做淡水」这个设定不符。
    # 现在由 `aquatic.supply()` 按水域面积与淡水鱼单产给出（见
    # docs/DESIGN-v4.0-鱼食层.md）。无 region 时用气候中值。
    fish = AQ.supply(*AQ.BIOME_CLIMATE.get(biome, (3, 900)))
    return {'植食': plant, '昆虫': insect, '肉食': vert, '鱼食': fish}


def _intake_per_kg(mass_kg):
    """每公斤体重的年进食量（kg·kg⁻¹·yr⁻¹）。Kleiber × 活动系数。"""
    e = EM.energy_profile(max(mass_kg, 1e-3), set(),
                          {'肉食': 0.0, '鱼食': 0.0, '植食': 1.0})
    return e['intakeKgDay'] * 365.25 / max(mass_kg, 1e-3)


def insect_split(mass_kg, owned):
    """肉食份额里，多少来自昆虫。Carbone 1999 的 21.5 kg 阈值。"""
    if '食虫专精' in owned:
        return 1.0
    return 1.0 / (1.0 + (max(mass_kg, 1e-3) / CARBONE_MASS) ** 2)


def area_for(mass_kg, owned, diet, biome=DEFAULT_BIOME, n=MVP):
    """养住这个物种（n 只）至少要多大的地。km²。

    四个通道共用同一片地，所以取「最紧的那一条」——吃 20% 肉的杂食者
    会被肉通道卡住，哪怕植物通道还很宽裕。这正是现实中熊的领地为什么大。

    注意这里用的是**质量**份额（intakeByKind），不是能量份额。
    能量份额是「这副身体适合吃什么」，质量才是「真要吞下多少公斤」；
    两者差着同化率，混用会让一只 5 t 的镰刀龙被误算成多要一倍的肉。
    """
    e = EM.energy_profile(mass_kg, owned, diet)
    by_kind = e['intakeByKind']          # kg·d⁻¹，三类之和 = intakeKgDay
    ch = channels(biome)

    frac_insect = insect_split(mass_kg, owned)
    need = {
        '植食': by_kind['植食'],
        '昆虫': by_kind['肉食'] * frac_insect,
        '肉食': by_kind['肉食'] * (1.0 - frac_insect),
        '鱼食': by_kind['鱼食'],
    }
    area = 0.0
    for k, kg_day in need.items():
        if kg_day <= 0:
            continue
        area = max(area, kg_day * 365.25 * n / ch[k])
    return area if area > 0 else float('inf')


def density(mass_kg, owned, diet, biome=DEFAULT_BIOME):
    """这个物种在该立地上的天然密度（只 /km²）。"""
    return 1.0 / (area_for(mass_kg, owned, diet, biome, n=1))


# 各通道的食物能量密度与同化率（与 energy_model.FOOD 一致；昆虫另算）
_CHANNEL_DIET = {
    '植食': (EM.FOOD['植食'][0], EM.FOOD['植食'][1]),
    '昆虫': (KJ_INSECT / 1000.0, 0.80),
    '肉食': (EM.FOOD['肉食'][0], EM.FOOD['肉食'][1]),
    '鱼食': (EM.FOOD['鱼食'][0], EM.FOOD['鱼食'][1]),
}


def channel_area(mass_kg, channel, biome=DEFAULT_BIOME, n=MVP):
    """只吃一个通道时，这个物种要多少地。用于做「体重 × 通道」价目表。

    和 area_for 的区别：这里不让 Carbone 阈值把小体型肉食者自动转去吃虫，
    否则那一列的斜率会混进「换通道」的效应，看不出能量标度本身。
    """
    kj_day = EM.energy_profile(max(mass_kg, 1e-3), set(),
                               {'肉食': 0.0, '鱼食': 0.0, '植食': 1.0})['kjDay']
    ed, asm = _CHANNEL_DIET[channel]
    kg_day = kj_day / (ed * asm) / 1000.0        # kJ ÷ (kJ·g⁻¹) = g，再换 kg
    return kg_day * 365.25 * n / channels(biome)[channel]


def budget(biome=DEFAULT_BIOME):
    """每个通道 1 km² 的年度预算，换成「能养多少公斤活体」。"""
    ch = channels(biome)
    out = {}
    for k, kg in ch.items():
        per_kg = _intake_per_kg(50.0)
        out[k] = kg / per_kg
    return out


# ── 物种面积曲线（MacArthur & Wilson 1967；z=0.20 是大型陆生脊椎动物常用值）
Z_SPECIES_AREA = 0.20


def species_area(n_ref, a_ref, a):
    return n_ref * (a / a_ref) ** Z_SPECIES_AREA


def guild(mass_kg, owned, diet):
    """粗分五个取食行会。教学用，不是分类学。"""
    sh = EM.diet_shares(diet)
    if sh['鱼食'] >= 0.40:
        return '鱼食'
    if sh['植食'] >= 0.50:
        return '植食'
    if sh['肉食'] >= 0.30:
        if mass_kg < CARBONE_MASS or '食虫专精' in owned:
            return '食虫肉食'
        return '大型肉食'
    return '杂食'


# ── 锚点自检 ─────────────────────────────────────────────────────────
ANCHORS = [
    ('5 t 植食动物', 5000.0, set(), {'肉食': 0.0, '鱼食': 0.0, '植食': 1.0},
     0.5, 2.0, '非洲象 0.5–2 只/km²'),
    ('150 kg 狮', 150.0, {'追击猎手'}, {'肉食': 1.0, '鱼食': 0.0, '植食': 0.0},
     0.15, 0.35, '塞伦盖蒂 0.2–0.3'),
    ('8 t 霸王龙', 8000.0, {'追击猎手'}, {'肉食': 1.0, '鱼食': 0.0, '植食': 0.0},
     0.005, 0.02, 'Marshall 2021 推算 0.0087'),
]


def check_anchors(verbose=True):
    ok = True
    for name, M, owned, diet, lo, hi, cite in ANCHORS:
        d = density(M, owned, diet)
        good = lo <= d <= hi
        ok = ok and good
        if verbose:
            print('  %-12s 模型 %7.3f 只/km²  期望 %g–%g  %-24s %s'
                  % (name, d, lo, hi, cite, '✓' if good else '✗'))
    return ok


# ── 守卫：这套参数要经得起五条不变量 ─────────────────────────────────
def self_test(verbose=True):
    err = []

    if not check_anchors(verbose):
        err.append('锚点越界')

    ch = channels()
    for k, v in ch.items():
        if v <= 0:
            err.append(f'通道 `{k}` 可供养量为 {v}，应为正')
    # 原来断言「植食 > 昆虫 > 鱼食 > 肉食」。前两条仍然成立，但**鱼食与
    # 肉食之间的顺序不该被假设**：鱼产量现在由水域面积独立决定，一个
    # 内陆区（水域 0）的鱼食可以低于肉食，一个大湖区的鱼食可以高过昆虫。
    # 把它们排成固定顺序，等于要求"有水的地方鱼一定比陆生猎物多"，
    # 这没有依据。
    if not (ch['植食'] > ch['昆虫']):
        err.append('植食通道应宽于昆虫通道，实得 %s'
                   % {k: round(v) for k, v in ch.items()})

    # TL 定义
    if abs(trophic_level({'肉食': 0, '鱼食': 0, '植食': 1}) - 2.0) > 1e-9:
        err.append('纯植食 TL 应为 2.0')
    if abs(trophic_level({'肉食': 1, '鱼食': 0, '植食': 0}) - 3.2) > 1e-9:
        err.append('纯肉食 TL 应为 3.2')

    # 标度：四条通道的斜率必须一致，且落在 0.70–0.78
    masses = [0.1, 0.84, 3.0, 10.0, 50.0, 200.0, 1000.0, 5000.0, 8000.0]
    slopes = []
    for k in ('植食', '昆虫', '肉食', '鱼食'):
        xs = [math.log(m) for m in masses]
        ys = [math.log(channel_area(m, k)) for m in masses]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        s = (sum((x - mx) * (y - my) for x, y in zip(xs, ys))
             / sum((x - mx) ** 2 for x in xs))
        slopes.append(s)
        if not (0.68 <= s <= 0.80):
            err.append(f'`{k}` 通道标度 {s:.3f} 偏离 Kleiber 的 0.75')
    if max(slopes) - min(slopes) > 0.02:
        err.append('四条通道标度不一致：%s' % [round(s, 3) for s in slopes])

    # 单调：体重越大越贵
    for k in ('植食', '肉食'):
        seq = [channel_area(m, k) for m in (1, 10, 100, 1000, 8000)]
        if any(b <= a for a, b in zip(seq, seq[1:])):
            err.append(f'`{k}` 通道占地随体重不是单调递增')

    # MVP 线性
    a1, a4 = channel_area(1000, '肉食', n=100), channel_area(1000, '肉食', n=400)
    if abs(a4 / a1 - 4.0) > 1e-6:
        err.append('占地对 MVP 不是严格线性')

    # 杂食必须按最贵的那一口算：全肉 > 半肉半植 > 全植
    t = [area_for(1000, set(), {'肉食': f, '鱼食': 0, '植食': 1 - f})
         for f in (0.0, 0.5, 1.0)]
    if not (t[0] < t[1] < t[2]):
        err.append('杂食税方向错了：全植 %.1f / 半杂 %.1f / 全肉 %.1f' % tuple(t))

    if verbose:
        print('  标度 %s（Kleiber 0.75）'
              % ', '.join('%.3f' % s for s in slopes))
        if err:
            print('  ✗ 守卫未通过：')
            for e in err:
                print('    -', e)
        else:
            print('  ✓ 守卫全过：锚点 3/3、通道有序、标度一致、单调、MVP 线性、杂食税方向正确')
    return err


if __name__ == '__main__':
    import json
    import statistics as st

    sys.stdout.reconfigure(encoding='utf-8')
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    routes = json.load(open(os.path.join(root, 'data', 'theropod_routes_v103.json'),
                            encoding='utf-8'))

    print('锚点自检（稀树草原，MVP=%d）' % MVP)
    _err = self_test()
    if _err:
        sys.exit(1)

    print('\n通道预算（kg·km⁻²·yr⁻¹）')
    for k, v in channels().items():
        print('  %-4s %12.0f' % (k, v))

    rows = []
    for s in routes['species']:
        M, owned, diet = s['mass'], set(s['owned']), s['diet']
        a = area_for(M, owned, diet)
        rows.append({'name': s['name'], 'M': M, 'area': a,
                     'guild': guild(M, owned, diet), 'diet': diet})
    rows.sort(key=lambda r: r['area'])

    print('\n%-8s %9s %9s %10s  %s' % ('物种', 'kg', '占地 km²', '只/km²', '行会'))
    for r in rows[:4] + rows[40:42] + rows[-5:]:
        print('%-8s %9.2f %9.2f %10.2f  %s'
              % (r['name'], r['M'], r['area'], MVP / r['area'], r['guild']))

    print('\n按行会汇总（中位数）')
    order = ['植食', '杂食', '食虫肉食', '大型肉食', '鱼食']
    med = {}
    for g in order:
        sub = sorted(r['area'] for r in rows if r['guild'] == g)
        if not sub:
            continue
        med[g] = sub[len(sub) // 2]
        print('  %-6s %3d 只   中位 %9.1f km²   范围 %8.1f – %9.1f'
              % (g, len(sub), med[g], sub[0], sub[-1]))

    # ── 价目表：体重 × 食物通道 ──────────────────────────────────
    print('\n一个物种达到 MVP=%d 要多少地（km²）' % MVP)
    print('  体重     纯植食      食虫      纯肉食        鱼食   每只占地(肉食)')
    for M in (0.1, 0.84, 3.0, 10.0, 50.0, 200.0, 1000.0, 5000.0, 8000.0):
        plant = channel_area(M, '植食')
        insect = channel_area(M, '昆虫')
        meat = channel_area(M, '肉食')
        fish = channel_area(M, '鱼食')
        print('  %6.2f %10.1f %9.1f %10.1f %10.1f %12.2f'
              % (M, plant, insect, meat, fish, meat / MVP))

    # ── 标度检验（用受控的价目表，不用混了杂食的行会）─────────────────
    def slope_of(pairs):
        xs = [math.log(a) for a, _ in pairs]
        ys = [math.log(b) for _, b in pairs]
        mx, my = st.mean(xs), st.mean(ys)
        return (sum((x - mx) * (y - my) for x, y in zip(xs, ys))
                / sum((x - mx) ** 2 for x in xs))

    masses = (0.1, 0.84, 3.0, 10.0, 50.0, 200.0, 1000.0, 5000.0, 8000.0)
    print('\n标度检验（受控价目表，跨 5 个数量级）')
    for ch in ('植食', '昆虫', '肉食', '鱼食'):
        lad = [(M, channel_area(M, ch)) for M in masses]
        print('  纯%-2s ln(占地)/ln(体重) = %.3f' % (ch, slope_of(lad)))
    print('  期望 0.75（Kleiber）；密度应为 −0.75（Damuth 1981）：%.3f'
          % slope_of([(M, MVP / channel_area(M, '植食')) for M in masses]))

    # ── 杂食税：最贵的那一口决定账单 ──────────────────────────────
    print('\n杂食税（5 t 体重，只改食谱）')
    base = None
    for meat in (0.0, 0.05, 0.10, 0.20, 0.40):
        a = area_for(5000.0, set(), {'肉食': meat, '鱼食': 0.0, '植食': 1.0 - meat})
        base = base or a
        print('  肉食 %2.0f%%   %9.1f km²   ×%.1f' % (meat * 100, a, a / base))

    # ── 双上限：能量够不够 vs 生态位放不放得下 ────────────────────
    # 物种-面积关系的 c 用非洲大型哺乳动物标定：10 万 km² 约 40 种 → c ≈ 4.0
    print('\n双上限（能量 ÷ 中位需求，对比生态位能塞几个）')
    print('  地图 km²    植食(能量)   大型肉食(能量)   生态位上限')
    for a in (1e3, 1e4, 1e5, 1e6):
        print('  %9.0f %12.1f %15.1f %13.1f'
              % (a, a / med.get('植食', 1), a / med.get('大型肉食', 1),
                 species_area(40, 1e5, a)))

    tot = sum(r['area'] for r in rows)
    print('\n189 个物种各自达到 MVP 合计 %.0f km²（≈ 0.8 个内蒙古）' % tot)

    # ── 导出，给以后的游戏逻辑读 ────────────────────────────────
    out = {
        'version': 'v2.104',
        'n': MVP,
        'biome': DEFAULT_BIOME,
        'params': {
            'HARVEST_PLANT': HARVEST_PLANT, 'INSECT_SHARE': INSECT_SHARE,
            'PROD_EFF_INSECT': PROD_EFF_INSECT, 'HARVEST_INSECT': HARVEST_INSECT,
            'VERT_PB': VERT_PB, 'HARVEST_VERT': HARVEST_VERT, 'FISH_MULT': FISH_MULT,
            'CARBONE_MASS': CARBONE_MASS, 'Z_SPECIES_AREA': Z_SPECIES_AREA,
        },
        'channels': {k: round(v, 1) for k, v in channels().items()},
        'species': [{
            'name': r['name'], 'mass': r['M'], 'guild': r['guild'],
            'tl': round(trophic_level(r['diet']), 2),
            'areaKm2': round(r['area'], 1),
            'perKm2': round(MVP / r['area'], 3),
        } for r in sorted(rows, key=lambda x: x['area'])],
    }
    dst = os.path.join(root, 'data', 'eco_capacity_v104.json')
    with open(dst, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('已写入 data/eco_capacity_v104.json（%d 条）' % len(out['species']))
