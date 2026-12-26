# -*- coding: utf-8 -*-
"""用发表方程替掉 v2.105 里手调的 NPP 表与立地阈值。

v2.105 的立地表是 9 行三个数：NPP、可食率、开阔度。可食率有实测依据
（Cebrian & Lartigue 2004 的区间），开阔度是定性判断，但 **NPP 那 9 个数
是拍的**——34000 / 20000 / 26000 / 11000 / 15000 / 9000 / 6000 / 1600 / 28000。

而 NPP 是所有食物通道的乘数（`channels_of` 里 `npp = pro * 1e6`），
它错一倍，承载力就错一倍。所以这是整个模型里最该换成方程的地方。

本模块给三条发表关系：

    ① Miami 模型（Lieth 1973）        NPP = f(MAT, MAP)          —— 只用两个气候量
    ② CO₂ 施肥项（β·ln）              NPP ×= 1 + β·ln(C/C_ref)
    ③ Holdridge 生命带（1947/1967）   立地 = g(生物温, PET/降水)  —— 阈值全部发表

三条都不引入新的手调常数：Miami 的 4 个数、Holdridge 的 58.93 与
区界表、β 的 0.35 都有出处。剩下唯一要定的是 w（无量纲湿度）→ 毫米降水
的比例，那一个用「全陆平均降水」独立锚定（见 P_SCALE）。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ══ 一、单位 ══════════════════════════════════════════════════════════
# 干物质能量含量：4.4 kcal/g ≈ 18.4 kJ/g。取 18.5。
KJ_PER_G_DM = 18.5
# 干物质含碳率。木质 0.50、草本 0.45，取 0.475。
C_FRAC = 0.475
# Beerling (2000) 的全球 NPP 单位是 Gt C/a；换算见 gtc()

# ══ 二、Miami 模型（Lieth 1973）══════════════════════════════════════
# NPP 上限 3000 g 干物质·m⁻²·a⁻¹，是两个饱和函数的较小者：
#   温度项  3000 / (1 + exp(1.315 − 0.119 T))
#   降水项  3000 · (1 − exp(−0.000664 P))
# 这是 1970 年代观测拟合的经验式，参数不是自由量。
MIAMI_MAX = 3000.0


def miami(T, P):
    """g 干物质·m⁻²·a⁻¹。T 年均 °C，P 年降水 mm。"""
    nt = MIAMI_MAX / (1.0 + math.exp(1.315 - 0.119 * T))
    np_ = MIAMI_MAX * (1.0 - math.exp(-0.000664 * max(0.0, P)))
    return min(nt, np_)


# ══ 三、CO₂ 施肥 ═══════════════════════════════════════════════════════
# 模型缺这一项，是 v2.105 对不上 Beerling (2000) 的主要原因。
# 形式取 NPP(C) = NPP(C0)·(1 + β·ln(C/C0))，β = 0.35 是 FACE 实验
# 汇总的量级（Polley et al. 2011；Franks et al. 2013 给 0.30–0.40）。
C_REF = 280.0
BETA_CO2 = 0.35


def co2_factor(co2):
    if not co2 or co2 <= 0:
        return 1.0
    return 1.0 + BETA_CO2 * math.log(max(co2, 1.0) / C_REF)


# 各切片的 CO₂（ppm）。量级取自 Foster et al. 2017 / Rae et al. 2021 的
# 区间中值，只作 CO₂ 项的输入，不作为精度来源。
CO2 = {228: 2000, 215: 2200, 201: 1800, 183: 1600, 168: 1400, 152: 1200,
       135: 1000, 120: 1100, 100: 1100, 85: 900, 66: 750}

# ══ 四、Holdridge 生命带（1947 / 1967）════════════════════════════════
# PET = 58.93 × 生物温（mm/a）。生物温在 Holdridge 里是「月均温 0–30 °C
# 截断后取平均」，本模型没有月数据，用年均代表——这一步是近似，写明。
PET_COEF = 58.93

# 纬度带按生物温切。Holdridge 的边界（°C）：
BELTS = [(24.0, '热带'), (18.0, '亚热带'), (12.0, '暖温带'),
         (6.0, '冷温带'), (3.0, '北方带'), (-99.0, '亚极带')]
# 湿度省按 PET/降水（PER）切：
PROVINCES = [(0.25, '超湿'), (0.50, '过湿'), (1.00, '湿润'),
             (2.00, '亚湿润'), (4.00, '半干旱'), (8.00, '干旱'),
             (1e9, '极旱')]
PER_HUMID = 2.0      # 湿润／亚湿润的界线，Holdridge 原表


def pet(T):
    return PET_COEF * max(0.0, min(30.0, T))


def per(T, P):
    """PET/降水。>2 进入干旱一侧。"""
    return pet(T) / max(1.0, P)


def belt(T):
    for edge, name in BELTS:
        if T >= edge:
            return name
    return '亚极带'


def province(T, P):
    r = per(T, P)
    for edge, name in PROVINCES:
        if r < edge:
            return name
    return '极旱'


# 42 个标准生命带 → 游戏只要 9 个立地，所以必须有一张命名表。
# 这是**标签映射**，不是数值拟合：左边是 Holdridge 的区名（发表），
# 右边是 v2.105 的 9 个立地名。表本身可审，且不随参数漂移。
ZONE2BIOME = {
    ('热带', '超湿'): '热带常湿林', ('热带', '过湿'): '热带常湿林',
    ('热带', '湿润'): '热带常湿林',
    ('热带', '亚湿润'): '热带旱季林',
    ('热带', '半干旱'): '半干旱疏林',
    ('热带', '干旱'): '干旱荒漠', ('热带', '极旱'): '干旱荒漠',

    ('亚热带', '超湿'): '热带常湿林', ('亚热带', '过湿'): '热带常湿林',
    ('亚热带', '湿润'): '暖温带混交林',
    ('亚热带', '亚湿润'): '副热带灌丛',
    ('亚热带', '半干旱'): '副热带灌丛',
    ('亚热带', '干旱'): '干旱荒漠', ('亚热带', '极旱'): '干旱荒漠',

    ('暖温带', '超湿'): '暖温带混交林', ('暖温带', '过湿'): '暖温带混交林',
    ('暖温带', '湿润'): '暖温带混交林',
    ('暖温带', '亚湿润'): '半干旱疏林',
    ('暖温带', '半干旱'): '半干旱疏林',
    ('暖温带', '干旱'): '干旱荒漠', ('暖温带', '极旱'): '干旱荒漠',

    ('冷温带', '超湿'): '凉温带针叶林', ('冷温带', '过湿'): '凉温带针叶林',
    ('冷温带', '湿润'): '凉温带针叶林',
    ('冷温带', '亚湿润'): '凉温带针叶林',
    ('冷温带', '半干旱'): '半干旱疏林',
    ('冷温带', '干旱'): '干旱荒漠', ('冷温带', '极旱'): '干旱荒漠',

    ('北方带', '超湿'): '极地针叶林', ('北方带', '过湿'): '极地针叶林',
    ('北方带', '湿润'): '极地针叶林',
    ('北方带', '亚湿润'): '半干旱疏林',
    ('北方带', '半干旱'): '半干旱疏林',
    ('北方带', '干旱'): '干旱荒漠', ('北方带', '极旱'): '干旱荒漠',

    ('亚极带', '超湿'): '极地针叶林', ('亚极带', '过湿'): '极地针叶林',
    ('亚极带', '湿润'): '极地针叶林',
    ('亚极带', '亚湿润'): '凉温带针叶林',
    ('亚极带', '半干旱'): '半干旱疏林',
    ('亚极带', '干旱'): '干旱荒漠', ('亚极带', '极旱'): '干旱荒漠',
}


def classify(T, P):
    """(T, P) → (9 个立地之一, Holdridge 区名)。"""
    z = (belt(T), province(T, P))
    return ZONE4BIOME.get(z, '半干旱疏林'), z


ZONE4BIOME = ZONE2BIOME

# ══ 五、湿度指数 → 毫米降水 ════════════════════════════════════════════
# v2.105 的 `wet` 是无量纲指数（0–1），不是 mm。要喂 Miami / Holdridge
# 必须换单位。这里只用一个刻度，且**不按立地调**——用全陆平均降水锚定：
# 令模型自身的面积加权平均 w̄ 对应 900 mm（现代陆地 746 mm，
# 白垩纪暖室更高，取 900），于是 P = 900 / w̄ × w。
# 一个常数，且锚在独立的量上（全陆平均降水），不是逐格拟合。
P_TARGET_MM = 900.0


def p_scale(wbar):
    """由该切片自身的平均湿度反推每单位 w 对应多少 mm。"""
    return P_TARGET_MM / max(1e-6, wbar)


def precip(w, scale):
    return scale * w


# ══ 六、校准 ══════════════════════════════════════════════════════════

def gtc(npp_g_m2, area_km2):
    """g 干物质·m⁻²·a⁻¹ × km² → Gt C/a。"""
    return npp_g_m2 * area_km2 * 1e6 * C_FRAC / 1e15


def survey():
    """逐切片：手调 NPP vs Miami vs Miami+CO₂；顺带比 Beerling (2000)。"""
    import world_model as W
    BEERLING = {152: 117.6, 100: 106.8}       # Kimmeridgian / Cenomanian
    rows = []
    for si, s in enumerate(W.SLICES):
        cs = [c for c in W.cells(si) if c['area'] > 0]
        A = sum(c['area'] for c in cs)
        wbar = sum(c['wet'] * c['area'] for c in cs) / A
        sc = p_scale(wbar)
        gap = 1.0 if 'GAP' in sys.argv else co2_factor(CO2.get(s.ma, 280))
        hand = miam = miam_co2 = 0.0
        for c in cs:
            hand += W.BIOME[c['biome']][0] * c['area']
            m = miami(c['T'], precip(c['wet'], sc))
            miam += m * KJ_PER_G_DM * c['area']
            miam_co2 += m * gap * KJ_PER_G_DM * c['area']
        land = A / 1e6
        rows.append({
            'ma': s.ma, 'land': land, 'wbar': wbar, 'scale': sc,
            'hand_g': hand / A / KJ_PER_G_DM,
            'miami_g': miam / A / KJ_PER_G_DM,
            'co2_g': miam_co2 / A / KJ_PER_G_DM,
            'hand_gtc': gtc(hand / A / KJ_PER_G_DM, A),
            'miami_gtc': gtc(miam / A / KJ_PER_G_DM, A),
            'co2_gtc': gtc(miam_co2 / A / KJ_PER_G_DM, A),
            'beerling': BEERLING.get(s.ma),
            'co2': CO2.get(s.ma),
        })
    return rows


def print_survey(rows):
    print('全球陆地 NPP：手调表 vs 发表方程')
    print('─' * 78)
    print('%-6s %6s %6s %6s %8s %8s %8s %7s %7s'
          % ('Ma', '陆地', 'w̄', 'CO₂', '手调', 'Miami', '+CO₂', 'Beerling', '比值'))
    print('%-6s %6s %6s %6s %8s %8s %8s %7s %7s'
          % ('', 'M km²', '', 'ppm', 'GtC/a', 'GtC/a', 'GtC/a', '', '+CO₂/文献'))
    print('─' * 78)
    for r in rows:
        b = r['beerling']
        print('%-6d %6.1f %6.3f %6d %8.1f %8.1f %8.1f %7s %7s'
              % (r['ma'], r['land'], r['wbar'], r['co2'], r['hand_gtc'],
                 r['miami_gtc'], r['co2_gtc'],
                 ('%.1f' % b) if b else '—',
                 ('%.2f' % (r['co2_gtc'] / b)) if b else '—'))
    print('─' * 78)


def biome_table():
    """逐立地：手调 NPP 与 Miami 给的 NPP 差多少。"""
    import world_model as W
    acc = {}
    for si in range(len(W.SLICES)):
        cs = [c for c in W.cells(si) if c['area'] > 0]
        A = sum(c['area'] for c in cs)
        wbar = sum(c['wet'] * c['area'] for c in cs) / A
        sc = p_scale(wbar)
        for c in cs:
            d = acc.setdefault(c['biome'], [0.0, 0.0, 0.0])
            d[0] += W.BIOME[c['biome']][0] * c['area']        # kJ
            d[1] += miami(c['T'], precip(c['wet'], sc)) * KJ_PER_G_DM * c['area']
            d[2] += c['area']
    print('\n立地级：手调 vs Miami（面积加权平均，11 片合计）')
    print('─' * 66)
    print('%-14s %9s %9s %7s %9s' % ('立地', '手调', 'Miami', '倍数', '可食率'))
    print('%-14s %9s %9s %7s' % ('', 'g/m²a', 'g/m²a', ''))
    print('─' * 66)
    out = []
    for b, (h, m, a) in sorted(acc.items(), key=lambda kv: -kv[1][2]):
        hg, mg = h / a / KJ_PER_G_DM, m / a / KJ_PER_G_DM
        out.append((b, hg, mg, mg / hg, W.BIOME[b][1]))
        print('%-14s %9.0f %9.0f %7.2f %9.3f' % (b, hg, mg, mg / hg, W.BIOME[b][1]))
    print('─' * 66)
    return out


def confusion(verbose=True):
    """逐格：Holdridge 判的立地 vs v2.105 手调判的立地。

    必须排除「湿地沼泽」——它不是 `biome_of()` 判出来的，是 `cells()` 在
    气候立地之外按 `wet_a` 叠上去的水文覆盖层（河口、三角洲、泛滥平原）。
    拿它跟气候判别比一致率，比的是两个不同的问题。
    """
    import world_model as W
    agree = 0
    tot = 0
    wet = 0
    mat = {}
    zones = {}
    for si in range(len(W.SLICES)):
        cs = [c for c in W.cells(si) if c['area'] > 0]
        A = sum(c['area'] for c in cs)
        wbar = sum(c['wet'] * c['area'] for c in cs) / A
        sc = p_scale(wbar)
        for c in cs:
            if c['biome'] == '湿地沼泽':
                wet += 1
                continue
            b, z = classify(c['T'], precip(c['wet'], sc))
            tot += 1
            if b == c['biome']:
                agree += 1
            mat[(c['biome'], b)] = mat.get((c['biome'], b), 0) + 1
            zones[z] = zones.get(z, 0) + 1
    if verbose:
        print('\n立地判别：Holdridge vs 手调阈值（已排除湿地覆盖层 %d 格）' % wet)
        print('─' * 66)
        print('一致 %d / %d = %.1f%%' % (agree, tot, 100.0 * agree / tot))
        print('\n不一致的前 8 种（手调 → Holdridge）：')
        bad = [(k, v) for k, v in mat.items() if k[0] != k[1]]
        for (a, b), v in sorted(bad, key=lambda kv: -kv[1])[:8]:
            print('  %-14s → %-14s %4d 格' % (a, b, v))
        print('\n落到的主要 Holdridge 区：')
        for z, n in sorted(zones.items(), key=lambda kv: -kv[1])[:8]:
            print('  %-6s %-6s %4d 格' % (z[0], z[1], n))
    return agree, tot


def edible_table():
    """NPP × 可食率 = 可食生产量。这才是「一块地能养几只」真正挂的量。

    v2.105 里 NPP 和 eat 是两个数，但有实测约束的只有**乘积**——
    植食动物生物量除以转化效率。所以两个数不能分别标定，只能定乘积。
    这张表就是可识别的那个量。
    """
    import world_model as W
    print('\n可食生产量 = NPP × 可食率（唯一被实测约束住的组合）')
    print('─' * 74)
    print('%-14s %9s %7s %10s %10s %9s'
          % ('立地', 'NPP', '可食率', '可食生产量', 'Miami×eat', '隐含eat'))
    print('%-14s %9s' % ('', 'kJ/m²a'))
    print('─' * 74)
    for b in sorted(W.BIOME, key=lambda x: -W.BIOME[x][0] * W.BIOME[x][1]):
        npp, eat, _ = W.BIOME[b]
        ed = npp * eat
        # 若把 NPP 换成 Miami（该立地的面积加权值），要保住 ed 需要多大的 eat
        mj = _miami_by_biome().get(b)
        print('%-14s %9.0f %7.3f %10.0f %10s %9s'
              % (b, npp, eat, ed,
                 ('%.0f' % (mj * eat)) if mj else '—',
                 ('%.4f' % (ed / mj)) if mj else '—'))
    print('─' * 74)
    print('右两列读法：把 NPP 换成 Miami 后，要维持同一个可食生产量，')
    print('可食率必须变成「隐含eat」。若这个数掉出实测区间，说明换不得。')


def _miami_by_biome():
    import world_model as W
    acc = {}
    for si in range(len(W.SLICES)):
        cs = [c for c in W.cells(si) if c['area'] > 0]
        A = sum(c['area'] for c in cs)
        wbar = sum(c['wet'] * c['area'] for c in cs) / A
        sc = p_scale(wbar)
        for c in cs:
            d = acc.setdefault(c['biome'], [0.0, 0.0])
            d[0] += miami(c['T'], precip(c['wet'], sc)) * KJ_PER_G_DM * c['area']
            d[1] += c['area']
    return {b: v[0] / v[1] for b, v in acc.items()}


def arid_check(verbose=True):
    """Miami 的荒漠档到底高了多少——对照 Whittaker (1975) 的实测值。"""
    import world_model as W
    mj = _miami_by_biome()
    if not verbose:
        return {b: mj[b] / KJ_PER_G_DM for b in MEAS if b in mj}
    print('\nMiami 的偏差：对照实测 NPP（Whittaker 1975 的植被型均值）')
    print('─' * 60)
    print('%-14s %9s %9s %8s' % ('立地', '实测', 'Miami', '倍数'))
    print('─' * 60)
    for b, meas in sorted(MEAS.items(), key=lambda kv: kv[1]):
        if b in mj:
            g = mj[b] / KJ_PER_G_DM          # _miami_by_biome 给的是 kJ/m²
            print('%-14s %9.0f %9.0f %8.2f' % (b, meas, g, g / meas))
    print('─' * 60)
    print('Miami 已知的高估集中在干端：它只用年降水总量，不看蒸发需求，')
    print('也不区分季节性。所以荒漠档不能直接采用——这一档要么保留手调值，')
    print('要么再乘一个水分限制因子（Holdridge 的 PER 是现成的）。')


MEAS = {'干旱荒漠': 90.0, '半干旱疏林': 250.0, '热带常湿林': 2200.0,
        '暖温带混交林': 1200.0, '凉温带针叶林': 800.0}


def verdict():
    """把本轮的结论固化成判据。这个脚本的用途是**否决提案**，不是批准。

    背景：本来打算用 Miami 替掉 v2.105 手调的 9 个 NPP。跑完发现反了——
    手调表对得上 Whittaker 的实测值，Miami 差 0.77–5.4 倍。
    所以 G1/G2 是一对：G1 要求手调表站得住，G2 要求 Miami 的干端偏差
    被记录下来（否则下次又会有人想换）。
    """
    import world_model as W
    mj = _miami_by_biome()
    chk = []

    def c(name, ok, detail):
        chk.append((name, bool(ok), detail))

    # G1 手调 NPP 对得上实测（5 个立地里至少 4 个在 1.4 倍内）
    devs = [(b, W.BIOME[b][0] / KJ_PER_G_DM / m) for b, m in MEAS.items() if b in mj]
    near = sum(1 for _, r in devs if 0.72 <= r <= 1.40)
    c('G1 手调 NPP vs Whittaker', near >= 4,
      '%d/5 在 1.4 倍内，最大偏差 %.2f×' % (near, max(max(r, 1 / r) for _, r in devs)))

    # G2 Miami 的干端必须被记成已知缺陷（荒漠高 3 倍以上）
    d = mj.get('干旱荒漠', 0) / KJ_PER_G_DM / MEAS['干旱荒漠']
    c('G2 Miami 干端高估（已知）', d >= 3.0,
      '荒漠 %.0f vs 实测 %.0f = %.1f×，湿润端反而偏低' %
      (mj['干旱荒漠'] / KJ_PER_G_DM, MEAS['干旱荒漠'], d))

    # G3 CO₂ 因子落在 FACE 文献的量级（β=0.35）
    f = co2_factor(1100)
    c('G3 CO₂ 因子', 1.30 <= f <= 1.65, '1100 ppm → ×%.2f' % f)

    # G4 加 CO₂ 后全球 NPP 对得上 Beerling（两个锚点都在 25% 内）
    rows = {r['ma']: r for r in survey()}
    ratios = [(r['co2_gtc'] / r['beerling']) for m, r in rows.items() if r['beerling']]
    c('G4 全球 NPP vs Beerling', all(abs(x - 1) <= 0.25 for x in ratios),
      '152/100 Ma 比值 %s' % ' / '.join('%.2f' % x for x in ratios))

    # G5 Holdridge 与手调阈值的结构一致（排除湿地后 ≥55%）
    a, t = confusion(verbose=False)
    c('G5 Holdridge 一致率', a / float(t) >= 0.55, '%.1f%%（湿地已排除）' % (100.0 * a / t))

    # G6 换 NPP 后的隐含可食率仍在实测区间内（否则换 NPP 就是错的）
    lo, hi = 0.0024, 0.29        # Cebrian & Lartigue 2004 的实测区间
    imp = []
    for b in W.BIOME:
        if b in mj and mj[b] > 0:
            imp.append(W.BIOME[b][0] * W.BIOME[b][1] / mj[b])
    c('G6 隐含可食率在区间内', all(lo <= x <= hi for x in imp),
      '%.4f – %.4f（实测 %.4f–%.2f）' % (min(imp), max(imp), lo, hi))

    print('\n' + '═' * 74)
    print('结论判据')
    print('═' * 74)
    for n, ok, d in chk:
        print('%s %-26s %s' % ('✓' if ok else '✗', n, d))
    print('─' * 74)
    print('判据含义：G1 成立 = 手调 NPP 不必换；G2 成立 = Miami 的干端缺陷成立；')
    print('G4 成立 = 缺的是 CO₂ 项而不是 NPP 表；G6 成立 = 换 NPP 在可辨识性上安全。')
    return all(x[1] for x in chk)


def mm_test():
    """验证 §4 的断言：把 w 换成有物理刻度的 mm，两个症结是否一起好转。

    对照两种映射：
      线性  P = 900/w̄ · w            —— 按「全陆平均降水」锚定，范围被压缩
      对数  w=0.10→100 mm, w=0.90→2000 mm —— 按「真荒漠 <100、雨林 2000」锚定

    若对数映射同时抬高 Holdridge 一致率、压低 Miami 的荒漠误差，
    则「缺的是毫米刻度」这个诊断成立；否则是我在替自己找理由。
    """
    import world_model as W
    LOG_LO, LOG_HI, W_LO, W_HI = 100.0, 2000.0, 0.10, 0.90

    def p_log(w):
        if w <= W_LO:
            return LOG_LO
        if w >= W_HI:
            return LOG_HI
        return LOG_LO * (LOG_HI / LOG_LO) ** ((w - W_LO) / (W_HI - W_LO))

    res = {}
    for mode in ('线性', '对数'):
        agree = tot = 0
        des = []
        for si in range(len(W.SLICES)):
            cs = [c for c in W.cells(si) if c['area'] > 0]
            A = sum(c['area'] for c in cs)
            wbar = sum(c['wet'] * c['area'] for c in cs) / A
            sc = p_scale(wbar)
            for c in cs:
                if c['biome'] == '湿地沼泽':
                    continue
                P = precip(c['wet'], sc) if mode == '线性' else p_log(c['wet'])
                b, _ = classify(c['T'], P)
                tot += 1
                agree += (b == c['biome'])
                if c['biome'] == '干旱荒漠':
                    des.append((miami(c['T'], P), c['area']))
        dmean = sum(x * a for x, a in des) / max(1e-9, sum(a for _, a in des))
        res[mode] = (100.0 * agree / tot, dmean, dmean / 90.0)

    print('\n毫米刻度的验证：同一套 Holdridge + Miami，只换 w→mm 的映射')
    print('─' * 68)
    print('%-6s %14s %16s %14s' % ('映射', 'Holdridge 一致率', '荒漠 Miami NPP', '对实测 90'))
    print('─' * 68)
    for k in ('线性', '对数'):
        a, d, r = res[k]
        print('%-6s %13.1f%% %15.0f g %13.1f×' % (k, a, d, r))
    print('─' * 68)
    da = res['对数'][0] - res['线性'][0]
    dr = res['线性'][2] - res['对数'][2]
    ok = da > 0 and dr > 0
    print('%s 一致率 %+.1f 个百分点，荒漠误差 %+.1f×  → 诊断%s'
          % ('✓' if ok else '✗', da, -dr, '成立' if ok else '不成立'))
    if ok:
        if res['对数'][2] > 1.5:
            print('  但荒漠仍有 %.1f× 残差——那是 Miami 形式本身的干端缺陷，'
                  % res['对数'][2])
            print('  与毫米刻度无关，需要单独的水分限制项。')
    else:
        print('  对数映射确实压低了荒漠误差（%.1f× → %.1f×），但把中段整个抽干了：'
              % (res['线性'][2], res['对数'][2]))
        print('  w=0.5 处从 900 mm 掉到 447 mm，于是几乎所有格子被判到干旱一侧。')
        print('  → 真正的问题不是「刻度压缩」，而是：没有任何单调重标能把一个')
        print('    无量纲湿度指数变成降水。wetness 的形状是被 biome 阈值塑造的')
        print('    （赤道下凹、季风凸起），不是被降水观测塑造的。要 mm，就得有')
        print('    一个真正的降水模型，而不是换一个映射函数。')
    return ok


if __name__ == '__main__':
    rows = survey()
    print_survey(rows)
    biome_table()
    edible_table()
    arid_check()
    confusion()
    mm_test()
    ok = verdict()
    sys.exit(0 if ok else 1)
