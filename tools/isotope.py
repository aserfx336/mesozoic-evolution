# -*- coding: utf-8 -*-
"""降水氧同位素 δ¹⁸O：一条与岩性正交的通道。

为什么需要它：岩性（煤 / 蒸发岩 / 风成 / 钙质层）认的是**气候带**——够不够湿、
旱季多长。它分不出「同样的年降水，水是从 800 km 外来的还是 2 500 km 外来的」。
δ¹⁸O 认的正是**水汽路径**：瑞利蒸馏每凝结一次就把重的 ¹⁸O 留在雨里，
剩下的蒸汽越来越轻。于是一条从海岸往内陆的剖面，δ¹⁸O 会单调变负——
这件事跟长不长煤、有没有钙质层是两套独立的信息。

做法（三项，不多不少）：

    δ¹⁸O_ppt = δ_sea − tempCoef·(T_eq − T) − cont(d) − alt(h) − amount(P)

    T_eq      同片赤道的年均温（水汽的源区温度）
    T         站点年均温。这一项同时含纬度与海拔，是最主要的一项
    cont(d)   大陆效应：离岸每公里贫化 contPerKm，指数饱和
    alt(h)    海拔效应：每米贫化 altPerM
    amount(P) 雨量效应：低纬大雨更轻（热带站点的实测规律）

成岩碳酸盐记的是土壤水，土壤水来自降水，所以还要一步钙-水分馏：

    δ¹⁸O_PC ≈ δ¹⁸O_ppt + (18.03×10³/T − 32.42)      （O'Neil 1969，T 用 K）

25 °C 时那一项是 +28.1‰。这就是为什么成岩碳酸盐的数（+22‰）比降水（−6‰）
高二十几个千分号，也是为什么两个标度不能混着看。

**这一层仍然不算独立验证。** 外部锚点只有两个数（Jolivet et al. 2021 的白垩纪
主峰 +22 ± 0.5‰ VSMOW；Gregory et al. 1989 的下白垩统 75°S 次峰 +10‰），
两个数只能定两个系数，定完再说「对上了」就是循环论证。它现在能做的是
**自洽性**与**形状**：热带要有平台、向极单调变负、同纬度内陆要比海岸轻。

v2.111 补了三条**有实测值**的记录（Chinle、Morrison、Wealden，见 D18O 表），
残差 −4.4 / −1.5 / −7.2‰，三个同号、均值 −4.4‰、均方根 5.0‰，
模型给出的轻重顺序与记录有 2/3 对同序。三条同号说明缺一个系统项
（最可能是土壤碳酸盐的蒸发富集），但三个点定不了两个以上的系数，
所以这一版**不拿它调参**。这条通道要真独立，需要的是同一剖面内部
「同纬度、不同离岸距离」的横向剖面，不是再加十个不同地点的点。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ecosystem as E
import world_model as GEO

ISO = {
    # 无冰期的海水。现代是 0（有冰），冰期海水偏正；中生代无冰盖，
    # 各家给 −1 到 −1.5。取 −1.0。
    'sea': -1.0,
    # 每降 1 °C 的贫化（‰）。Dansgaard 的中高纬实测是 0.6–0.7，
    # 但中生代极区暖、纬向温差小，实测梯度反而更大一点。取 0.95，
    # 这是**被两个锚点约束过的数**，不是独立测出来的——见文件头。
    'tempCoef': 0.95,
    # 大陆效应：每公里贫化，指数饱和（饱和尺度 1800 km）
    'contPerKm': 0.0030,
    'contScale': 1800.0,
    'contMax': 12.0,
    # 海拔效应：每米贫化（现代观测 −0.15 到 −0.30 ‰/100 m）
    'altPerM': 0.0022,
    'altMax': 8.0,
    # 雨量效应：每毫米贫化，封顶
    'amountPerMm': 0.0012,
    'amountMax': 4.5,
}

# 外部锚点：成岩碳酸盐 δ¹⁸O（VSMOW）
ANCHOR_MAIN = 22.0      # 白垩纪主峰，Jolivet et al. 2021
ANCHOR_COLD = 10.0      # 下白垩统 75°S 次峰，Gregory et al. 1989
ANCHOR_COLD_LAT = -75.0


# ══ 逐条记录的实测值 ══════════════════════════════════════════════════
# v2.111 补的。三条，都是**成岩/土壤碳酸盐**（不是海相灰岩，不是化石壳），
# 都报在 VPDB 上——换算到 VSMOW 用 Coplen et al. 1983：
#     δ¹⁸O_VSMOW = 1.03091 × δ¹⁸O_VPDB + 30.91
#
# 为什么只有三条：21 条岩石记录里，能查到「地点 × 层位 × δ¹⁸O_PC」的
# 只有这三条。其余要么只有岩性描述，要么给的是海相碳酸盐、化石磷酸盐
# 或洞穴次生方解石——那些走的是别的分馏路径，混进来就不是同一条通道了。
D18O = [
    # (记录名, δ¹⁸O_VPDB, 误差, 出处, 说明)
    ('美国西南 Chinle', -4.4, 0.4,
     'NMGS Guidebook 54, Table 1（Chinle Group 成岩方解石，Petrified Forest 组 '
     'Blue Mesa 段 4 个样：−4.2/−3.9/−4.7/−4.7）',
     '卡尼期低纬（~12°N）的红层钙质层。同组 Owl Rock 段更负（−4.0…−7.3），'
     'Rasmussen et al. 2022 给 Sonsela 段 −5…−8，都在这个量级'),
    ('美国 Morrison', -10.0, 0.65,
     'Brundridge et al. 2013（GSA Abstracts 45(7): 839）Brushy Basin 段 '
     'Cleveland-Lloyd 湖沼碳酸盐 n=30',
     '启莫里期 32°N 的钙质古土壤，是这批记录里最负的一条'),
    ('英国–德国 Wealden', -4.0, 0.5,
     'Robinson et al. 2002, J. Geol. Soc. 159: 215–224（Wessex 组钙质层，'
     '保存良好的微晶；成岩铁方解石 −6.3）',
     '贝里阿斯–巴列姆期 38°N。作者把它的成岩环境判成「半干旱、地中海型」'),
]


def vsmow(vpdb):
    """VPDB → VSMOW（Coplen et al. 1983 的线性式）。

    这两套标度不能混着看：同一个样，VPDB 的 −4.4 是 VSMOW 的 26.4，
    差 30 个千分号。白垩纪成岩碳酸盐的主峰 +22‰ 是 VSMOW 口径。
    """
    return 1.03091 * vpdb + 30.91


def d18o_ppt(lat, s, P, T, d_coast=0.0, elev=0.0):
    """降水的 δ¹⁸O（‰ SMOW，相对 VSMOW）。"""
    teq = E.temp_at(0.0, s)
    d = ISO['sea']
    d -= ISO['tempCoef'] * max(0.0, teq - T)
    if d_coast > 0.0:
        d -= min(ISO['contMax'],
                 ISO['contPerKm'] * ISO['contScale']
                 * (1.0 - math.exp(-d_coast / ISO['contScale'])))
    if elev > 0.0:
        d -= min(ISO['altMax'], ISO['altPerM'] * elev)
    d -= min(ISO['amountMax'], ISO['amountPerMm'] * P)
    return d


def calcite(dw, Tsoil):
    """土壤水 → 成岩碳酸盐的分馏（O'Neil 1969）。"""
    tk = max(250.0, Tsoil + 273.15)
    return dw + (18.03e3 / tk - 32.42)


def cell_iso(c, si):
    """一个生境格 → (δ¹⁸O_ppt, δ¹⁸O_PC, 离岸 km, 海拔 m)。"""
    s = E.SLICES[si]
    # 离岸距离直接取水文那一侧的口径（c['inland'] × inlandScale）。
    # 它已经含了陆表海的走廊（v2.111：85 Ma 的西部内陆到水 357 km，
    # 不是它读出来的 d0 950 km）与淹没折扣——同位素与降水必须站在
    # **同一个点**上，否则两条通道的差会被几何差污染。
    d = c['inland'] * E.CST['inlandScale']
    elev = 0.0
    if c['relief'] > 0.0:
        elev = 2600.0 * max(0.0, min(1.0, (c['relief'] - 0.35) / 0.55))
    dw = d18o_ppt(c['lat'], s, c['P'], c['T'], d, elev)
    return dw, calcite(dw, c['T']), d, elev


def grid(si):
    out = []
    for c in E.cells(si):
        dw, dc, d, elev = cell_iso(c, si)
        out.append({'lat': c['lat'], 'area': c['area'], 'dppt': dw,
                    'dpc': dc, 'd': d, 'elev': elev, 'T': c['T'],
                    'P': c['P'], 'block': c['block'], 'terrane': c['terrane'],
                    'bname': c.get('bname', '')})
    return out


def zonal(si, step=10):
    """按纬度带做面积加权平均，返回 [(lat 中值, δ_PC, δ_ppt, 面积)]。"""
    g = grid(si)
    bins = {}
    for c in g:
        b = int(math.floor((c['lat'] + 90.0) / step)) * step - 90 + step / 2.0
        d = bins.setdefault(b, [0.0, 0.0, 0.0])
        d[0] += c['area'] * c['dpc']
        d[1] += c['area'] * c['dppt']
        d[2] += c['area']
    return [(b, v[0] / v[2], v[1] / v[2], v[2]) for b, v in sorted(bins.items())
            if v[2] > 0]


def anchors(si):
    """把模型与两个外部锚点对一次账。

    主峰对应的是**热带**的 δ_PC（面积加权），不是 −40…40° 的平均——把 35–40°
    掺进来会把「峰」稀释成「坡」。锚点 +22 ± 0.5 是那个峰，所以比的是峰。
    """
    z = zonal(si)
    warm = [v for b, v, _, _ in z if -25 <= b <= 25]
    main = sum(warm) / len(warm)
    cold = [v for b, v, _, _ in z if -85 <= b <= -65]
    coldv = sum(cold) / len(cold) if cold else float('nan')
    return main, coldv


def at_lat(si, lat):
    """取最近纬度带的 δ_PC。"""
    z = zonal(si)
    return min(z, key=lambda r: abs(r[0] - lat))[1]


def record_o18(verbose=True):
    """三条有实测 δ¹⁸O 的记录：模型 vs 岩石。

    判据用 ±2‰（成岩碳酸盐的分析与层位误差之和的量级）。
    这个函数**不改任何系数**——它只报残差。要改也是先知道残差长什么样。
    """
    import proxies as P
    rows = []
    for name, vpdb, err, src, note in D18O:
        r = [x for x in P.RECORDS if x.name == name][0]
        o = P.evaluate(r)
        c = {'lat': r.lat, 'inland': o['site']['inland'], 'P': o['wb']['P'],
             'T': o['wb']['T'], 'terrane': r.terrane, 'block': r.block,
             'relief': E.relief_of(o['site'])}
        dw, dc, d, elev = cell_iso(c, E.SI[r.ma])
        rows.append((r, vpdb, vsmow(vpdb), err, dc, dc - vsmow(vpdb), src, note,
                     o['wb']['ai']))
    if verbose:
        print('\n' + '═' * 96)
        print('δ¹⁸O_PC 逐条对账（VSMOW ‰）：三条有实测值的记录')
        print('%-18s %5s %6s %9s %9s %7s %5s' %
              ('地点', 'Ma', '°', '岩石', '模型', '差', 'AI'))
        for r, vpdb, vs, err, dc, dif, src, note, ai in rows:
            print('  %-16s %5d %+6.1f %8.1f %9.1f %+7.1f %5.2f'
                  % (r.name, r.ma, r.lat, vs, dc, dif, ai))
        print('─' * 96)
        print('  出处：')
        for r, vpdb, vs, err, dc, dif, src, note, ai in rows:
            print('    · %s：%.1f‰ VPDB = %.1f‰ VSMOW（±%.1f）。%s'
                  % (r.name, vpdb, vs, err, src))
    return rows


def independent(verbose=True):
    """这条通道到底能不能「验」？三个量放一起看。

    ① 记录间的实测极差  vs  模型自己的纬向极差
    ② 残差的符号：同号 = 有系统项没算进去；乱跳 = 记录本身是噪声
    ③ 秩：模型排出来的顺序与记录排出来的顺序一致吗

    这三个都不是拟合量，全部是算出来的。所以下面的话是**读数**，不是结论先行。
    """
    rows = record_o18(verbose=False)
    vals = [vs for _, _, vs, _, _, _, _, _, _ in rows]
    spread = max(vals) - min(vals)
    z = [v for _, v, _, _ in zonal(E.SI[100])]
    grad = max(z) - min(z)
    res = [dif for _, _, _, _, _, dif, _, _, _ in rows]
    mean = sum(res) / len(res)
    rms = math.sqrt(sum(x * x for x in res) / len(res))
    same = all(x < 0 for x in res) or all(x > 0 for x in res)
    # 秩：按实测值的排名 vs 按模型值的排名，数同序对
    obs = sorted(range(len(rows)), key=lambda i: -vals[i])
    mod = sorted(range(len(rows)), key=lambda i: -rows[i][4])
    conc = sum(1 for i in range(len(rows)) for j in range(i + 1, len(rows))
               if (obs.index(i) - obs.index(j)) * (mod.index(i) - mod.index(j)) > 0)
    pairs = len(rows) * (len(rows) - 1) // 2
    out = {'spread': spread, 'grad': grad, 'mean': mean, 'rms': rms,
           'same_sign': same, 'concordant': conc, 'pairs': pairs, 'rows': rows}
    if verbose:
        print('\n' + '─' * 96)
        print(' ① 量级：记录间极差 %.1f‰，模型全纬向极差 %.1f‰（100 Ma）→ %.2f 倍'
              % (spread, grad, spread / grad if grad else float('nan')))
        print(' ② 残差：均值 %+.1f‰，均方根 %.1f‰，三个%s'
              % (mean, rms, '同号' if same else '不同号'))
        print(' ③ 秩：三个点的排序，模型给 %s，记录给 %s——%d / %d 对同序'
              % (' > '.join(rows[i][0].name.split()[-1] for i in mod),
                 ' > '.join(rows[i][0].name.split()[-1] for i in obs), conc, pairs))
        print('─' * 96)
        if same and abs(mean) > 2.0:
            print('  三条同号且均值 %+.1f‰ → 有一个**系统项**没算进去，不是随机噪声。'
                  % mean)
            print('  候选：土壤碳酸盐的蒸发富集（O\'Neil 的钙-水分馏假设与土壤水'
                  '平衡、没有蒸发）、')
            print('  形成深度（Bk 层 20–100 cm，夏天蒸发最重）、或者热带水汽的'
                  '再循环（模型只给一次瑞利蒸馏）。')
        if not same:
            print('  残差不同号 → 记录之间本身就散，先把站点级的噪声压下去再谈检验。')
        print('  但**三个点定不了两个以上的系数**，所以这一版不拿它调参：')
        print('  能说的是「偏轻、且方向一致」，不能说的是「模型错了多少」。')
        print('  要让这条通道真独立，需要的是同一剖面内部的横向剖面'
              '（同纬度、不同离岸距离），不是再加十条不同地点的点。')
    return out


def self_test(verbose=True):
    err = []
    chk = lambda c, m: None if c else err.append(m)

    # ① 不出现 NaN / 越界
    for si in range(len(E.SLICES)):
        for c in grid(si):
            chk(-60 < c['dpc'] < 60, '%d Ma %.0f° δ¹⁸O_PC %.1f 越界'
                % (E.SLICES[si].ma, c['lat'], c['dpc']))

    # ② 纬向单调：|lat| 越大越轻（同片、同一块的南北差可以打破单调，
    #    所以只查面积加权的纬向平均）
    for si in (0, 5, 10):
        z = zonal(si)
        for k in range(1, len(z)):
            if abs(z[k][0]) > abs(z[k - 1][0]) and abs(z[k][0]) < 80:
                chk(z[k][1] <= z[k - 1][1] + 0.6,
                    '%d Ma %.0f° 没比 %.0f° 更轻（%.1f vs %.1f）'
                    % (E.SLICES[si].ma, z[k][0], z[k - 1][0], z[k][1], z[k - 1][1]))

    # ③ 热带要有平台：20°S–20°N 的极差不超过 3‰
    for si in (0, 10):
        z = [v for b, v, _, _ in zonal(si) if -20 <= b <= 20]
        chk(max(z) - min(z) < 3.0, '%d Ma 热带 δ¹⁸O 没有平台（极差 %.1f）'
            % (E.SLICES[si].ma, max(z) - min(z)))

    # ④ 大陆效应必须存在：同纬度、同温度，只改离岸距离就要轻 ≥2‰。
    #    不能拿两个不同纬度的块比——温度项会把结论盖掉（卡鲁 52°S 冷，
    #    它比刚果 24°C 的内陆还轻，那是纬度造成的，不是距离）。
    for si in (0, 8):
        s = E.SLICES[si]
        T = E.temp_at(30.0, s)
        near = d18o_ppt(30.0, s, 1000.0, T, 150.0, 0.0)
        far = d18o_ppt(30.0, s, 1000.0, T, 2500.0, 0.0)
        chk(far < near - 2.0, '%d Ma 大陆效应太弱（%.1f → %.1f）'
            % (s.ma, near, far))
        high = d18o_ppt(30.0, s, 1000.0, T, 150.0, 2000.0)
        chk(high < near - 1.5, '%d Ma 海拔效应太弱（%.1f → %.1f）'
            % (s.ma, near, high))

    # ⑤ 与两个锚点同量级：主峰 −5‰ 以内，极区次峰 −8‰ 以内
    main, coldv = anchors(E.SI[100])
    chk(abs(main - ANCHOR_MAIN) < 5.0,
        '100 Ma 主峰 %.1f 与锚点 %.0f 差太多' % (main, ANCHOR_MAIN))
    chk(abs(coldv - ANCHOR_COLD) < 8.0,
        '100 Ma 75°S 次峰 %.1f 与锚点 %.0f 差太多' % (coldv, ANCHOR_COLD))

    # ⑥ 三条实测记录的残差必须在 ±10‰ 之内。这不是精度要求，是**粗筛**：
    #    如果 VPDB 与 VSMOW 混用了，残差会一下跳到 −30‰ 附近；
    #    如果温度项的符号反了，热带与极区会互换。
    for r, vpdb, vs, sig, dc, dif, src, note, ai in record_o18(verbose=False):
        chk(-10.0 < dif < 10.0, '%s 的 δ¹⁸O 残差 %+.1f‰ 越界（标度混用？）'
            % (r.name, dif))
    chk(25.0 < vsmow(-4.4) < 27.5, 'VPDB→VSMOW 换算不对：%.2f' % vsmow(-4.4))

    if verbose:
        if err:
            print('同位素自检 ✗ %d 条' % len(err))
            for e in err:
                print('  ·', e)
        else:
            print('同位素自检 ✓ 6 组全过（%d 片 × %d 格 + 3 条实测记录）'
                  % (len(E.SLICES), len(E.cells(0))))
    return err


def report():
    print('\n' + '═' * 78)
    print('降水氧同位素 δ¹⁸O（‰ SMOW）：一条与岩性正交的通道')
    print('%-8s %-10s %-10s %-10s %-10s' % ('Ma', '热带 δ_PC', '35°N', '75°S', '块间极差'))
    for si in (0, 3, 5, 8, 10):
        g = [c for c in grid(si) if c['terrane'] == 'laur_w']
        gap = max(c['dppt'] for c in g) - min(c['dppt'] for c in g)
        print('%-8d %-10.1f %-10.1f %-10.1f %-10.1f'
              % (E.SLICES[si].ma, at_lat(si, 0.0), at_lat(si, 35.0),
                 at_lat(si, -75.0), gap))
    print('─' * 78)
    for ma in (100,):
        main, coldv = anchors(E.SI[ma])
        print('%d Ma 对锚点：主峰 模型 %.1f vs 记录 +%.0f ± 0.5（差 %+.1f）'
              % (ma, main, ANCHOR_MAIN, main - ANCHOR_MAIN))
        print('         极区 模型 %.1f vs 记录 +%.0f（差 %+.1f）'
              % (coldv, ANCHOR_COLD, coldv - ANCHOR_COLD))
    print('  两个锚点只能定两个系数，所以这是自洽，不是独立验证。')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    self_test()
    report()
    record_o18()
    independent()
