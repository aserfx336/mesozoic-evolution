# -*- coding: utf-8 -*-
"""把干湿台账里的同向聚类写成区域降水修正：data/rain_fix_v1.json。

只有台账里**已被认定为同向聚类**的块才能写进来——这个脚本会去
`moist_ledger.json` 复核一遍，对不上就报错。理由：乘子不是一个人拍脑袋
定的数，它是「证据要求的区间 ÷ 现在的降水」反解出来的，复核是为了保证
这个反解过程没有被后来的改动悄悄破坏。

为什么允许把 135 Ma 也一起改（台账在那一格只有一条证据）
──────────────────────────────────────────────────────
`lf_sahara_intercalaire` 的条目年代是 **135–100** 的一段连续地层，不是三
个独立时刻；`clm_sahara_cret` 覆盖 120–100。两条文献说的是同一件事
（南特提斯北岸这套陆相夹层/蒸发岩），在 135 只有一条覆盖是**取样密度**
的差别，不是证据条数的差别。所以支撑的判据按「区间有重叠」算，不按
「每格两条」算——否则会因为某条文献的年代写窄了就漏掉一半。

用法：python tools/build_rain_fix.py [--dry]
"""

import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'rain_fix_v1.json')
LEDGER = os.path.join(ROOT, 'data', 'moist_ledger.json')
# v2.170：有些乘子的目标不是「P 落进区间」，而是「这一格真的判过生境判据」
# ——两者的区别见 tools/solve_habitat_fix.py 的说明（19/20 条不符的 P 本来
# 就在区间里，卡的是 biome）。这类条目标 crit=True，复核改对这份提案。
PROP = os.path.join(ROOT, 'data', 'habitat_fix_proposal.json')

# 块 → {切片: 乘子}，外加支撑条目与依据。
# 每条修正可以声明 single=True（只有一条出处）——但这要求它是「硬阈值
# 岩性」（煤 / 风成砂 / 蒸发岩），并在 why 里写明。没有这个声明的，
# 仍然要求至少两条独立出处同向。
FIX = {
    # ── 撤回的一条（留作记录，别再加回来）───────────────────────────
    # 'sahw': 135/120/100 Ma ×0.23/0.22/0.20 —— 台账里证据最硬的一处
    #（lf_sahara_intercalaire + clm_sahara_cret，两条独立出处同向要 ≤400 mm，
    # 模型给 1 700–2 000），乘子也确实把两条判据都判过了。
    #
    # **但它把整块地无差别压了 5 倍，而这块地横跨 22°N 到 −12°N**：
    # 实测 120 Ma 的 sahw 变成 150 / 405 / 342 mm，三格全是荒漠，其中
    # 4.9°N 那格是赤道；同纬度的东撒哈拉（sahe，18.7°N）仍有 921 mm 雨林。
    # 图上就是一条穿过赤道的荒漠条纹，两边同纬度是雨林。**这比原来的错更糟。**
    #
    # 试过按纬度加权（副热带峰值、赤道归零），结果是判据照样不过——因为
    # 那两条文献取样落到的正是 4.9°N 那一格（模型把这个点放在 12°N，
    # 最近格是 4.9）。也就是说：**这不是一个区域偏差，是「12°N 该不该是
    # 沙漠」这个前提本身与环流冲突**，正是 RECONCILE 里记的 conflict。
    # 换句话说，这个乘子把「为什么它只能记 conflict」量出来了。
    # ── 单源但属「硬阈值岩性」：煤 ──────────────────────────────
    # 煤不只是「偏湿」的证据：成煤要求年降水 ≳800 mm **且** 地表常年积水，
    # 这一条比任何一条气候代用指标都硬。中亚侏罗纪含煤盆地（费尔干纳）
    # 在库里只有一条（bt_fergana，B 级，Vakhrameev 1991 的区域植物地理），
    # 够不上「两条独立出处」，但它属于和风成砂同级的**岩性硬阈值**，
    # 所以按单源处理，并在 json 里标 single=true，谁都能一眼看见。
    #
    # 端点（215 / 152）取相邻约束值的平方根：这两个时刻没有文献，但让
    # 乘子从 1 跳到 1.93 会在相邻两片之间造成 2 倍的色阶跳变。取一半的
    # 对数步长是「没有证据的地方取两边之间」的最小假设。
    'kaz': dict(
        # 切片下标：slices = [228,215,201,183,168,152,135,120,100,85,66]
        # 所以 215→1（外推）201→2  183→3  168→4  152→5（外推）
        # 约束在三片（201/183/168），端点 215/152 各取 √2.35≈1.55——
        # 那两个时刻没有文献，让乘子从 1 跳到 2.35 会在相邻两片之间
        # 造成 2 倍的色阶跳变，取对数中点是没有证据处的最小假设。
        slices={1: 1.55, 2: 2.35, 3: 2.53, 4: 2.35, 5: 1.55},
        extrap=[1, 5],          # 这两片是插值，提案里没有（也本就不该有）
        support=['bt_fergana'],
        single=True,
        crit=True,
        why='费尔干纳—卡拉套的侏罗纪含煤盆地。v2.166 只把 P 抬到 750'
            '（按「≥800 的煤」的区间下沿反解），可 750 mm 在 AI 0.74 上'
            '仍是「地中海灌丛」——**P 进了区间、biome 没过，判据照样判错**。'
            'v2.170 改为按判据反解：P 到 950–1 110（AI ≥ 1.0），biome 变'
            '暖温带混交林/常绿阔叶林。这是全表最大的乘子（2.4×）；'
            '标 single 是因为只有一条出处（Vakhrameev 1991 的区域植物地理），'
            '但煤是硬阈值岩性。'),
    # ── 多源同向的微调 ──────────────────────────────────────────
    'eaus': dict(
        slices={8: 0.543},                       # 100 Ma
        support=['lf_winton', 'bt_winton_dino'],
        crit=True,
        why='澳中温顿组：岩相要 ≤900（钙质古土壤 + 蒙脱石，强季节性），'
            '脊椎动物群要 ≤900（同一条的 semiarid 期望）。'
            'v2.166 按区间反解到 0.77（1 160→893），P 是进区间了，可 AI 1.30'
            '仍把它画成「暖温带混交林」——**「P 达标 ≠ 环境对」**的样本。'
            'v2.170 按判据反解到 0.543（893→630，AI<1.0 → 半干旱疏林）。'
            '两条独立出处同向，幅度大但方向无疑。'),
    'mong': dict(
        # 取两条证据里更严的那条：岩相要 ≤400（×0.50）、生境要 ≤450（×0.60）。
        # 乘子由约束反解，不是拟合——选更严的，因为「风成砂」比「干旱带」
        # 这句话更具体。
        slices={9: 0.50},                        # 85 Ma
        support=['lf_gobi_djadochta', 'bt_djadochta'],
        why='蒙古戈壁 85 Ma 的扎多赫塔组是风成砂（沙丘前积层），'
            '文献要 P ≤ 400–450，模型给 750（地中海灌丛）。'
            '同地区 72 Ma 的奈梅格特已转为河泛平原，所以只改 85 这一片，'
            '不跨到 66——「10 Myr 内从干变湿」正是文献自己写的。'),
    # ── v2.170：按生境判据反解的一批（crit=True）────────────────────
    # 这几处的共同点：**P 本来就在文献区间里，错的是 biome**。按区间反解
    # 只能得到 1.0，判据却一直不过。乘子改成解「这一格要多湿/多干才判得
    # 过」，依据仍是同一条文献的 env 期望（见 data/env_v1.json 的 why）。
    'dec': dict(
        slices={2: 1.13, 10: 0.92},
        support=['bt_damodar', 'bt_lameta', 'clm_india_cret'],
        crit=True,
        why='印度块，两片方向相反的**真变化**：201 Ma 达莫达尔是含煤的'
            '冈瓦纳植物群（要 humid），870 mm 却因 AI 0.90 被画成半干旱'
            '疏林；66 Ma 拉梅塔是钙质古土壤夹层（要 semiarid），766 mm'
            '被画成热带季雨林。乘子 1.13 / 0.92，两个方向都有独立出处'
            '（含 66 Ma 的 clm_india_cret 250–700 mm）。'),
    'karoo': dict(
        slices={0: 1.09, 1: 1.31},
        support=['bt_molteno'],
        single=True,
        crit=True,
        why='南非莫尔泰诺（晚三叠含煤植物群）：734/663 mm 差一点到 750，'
            'biome 却给暖温带混交林/半干旱疏林。乘子 1.09/1.31 把它推到'
            'AI ≥ 1.0。single 是因为库里只有一条，但煤是硬阈值岩性。'),
    'iber': dict(
        slices={7: 1.36},
        support=['bt_amber_iberia'],
        single=True,
        crit=True,
        why='伊比利亚早白垩琥珀林：597 mm 被画成半干旱疏林，可琥珀要'
            '成林（树脂来自乔木）。乘子 1.36 → 810 mm / 热带季雨林。'
            'single：琥珀是「有树」的硬证据，与煤同级。'),
    'sich': dict(
        slices={4: 0.81},
        support=['bt_shaximiao'],
        single=True,
        crit=True,
        why='四川沙溪庙组（中侏罗紫红色泥岩 + 钙质结核）：1 040 mm 太湿，'
            'P 超出 semiarid 的上界（900）。乘子 0.81 → 844 mm。'
            'single：钙质古土壤是硬阈值岩性（与蒸发岩同级）。'),
    'ordos': dict(
        slices={8: 0.92},
        support=['bt_eggs_china'],
        crit=True,
        why='豫西—粤北白垩纪恐龙蛋层（红层夹钙质结核）：753 mm 在区间里，'
            '但 AI 0.55 让它落成热带季雨林。乘子 0.92 → 689 mm /'
            '热带旱季林（旱月 >5）。'),
    'wint_s': dict(
        slices={8: 0.88},
        support=['bt_cedar_mountain'],
        crit=True,
        why='犹他雪松山组（早白垩钙质古土壤 + 红绿杂色泥岩）：783 mm 在'
            '区间里，AI 0.57 画成热带季雨林。乘子 0.88 → 688 mm / 热带旱季林。'),
    'you': dict(
        slices={2: 0.811, 4: 1.09},
        support=['bt_lufeng', 'bt_yuanmou'],
        crit=True,
        why='云南块（华南地体东缘）的两片，方向相反，各自有各自的岩性：'
            '① 201 Ma 禄丰组是紫红色泥岩夹钙质结核的红层——典型的**半干旱**'
            '季节性泛滥平原，单格 P=899 与 biome 半干旱疏林本来都对，卡的是'
            '**区级**：区 R13 里同一地体（schi）有 9 格、2.03 Mkm²，符合半干旱'
            '的只有 22%（门槛 25%），差的那一块正是 you 自己 35.9°N 那格'
            '（P 1 056，出界 156 mm）。乘子 0.811 → 1 056/899/838 变成'
            '856/729/680，三格全落进 [200,900] 且都在半干旱疏林，区份额'
            '22% → 42%。② 168 Ma 元谋植物群正相反：1 102 mm 已经很高，AI 却'
            '只有 0.94（PET 1 170），画成半干旱疏林，乘子 1.09 → 1 200 mm，'
            'AI 过 1.0 → 常绿阔叶林。两片相差 33 Myr、岩性一红一煤，不是'
            '「同一块地忽干忽湿」的矛盾，所以按片分别给，不取折中。'),
    'pata': dict(
        slices={0: 0.88, 3: 1.26},
        support=['bt_ischigualasto', 'bt_chubut'],
        crit=True,
        why='巴塔哥尼亚两片，方向相反：228 Ma 伊斯基瓜拉斯托 952 mm，'
            '但它所在区 R08 的 P25–P75 只有 318–489——这一格是区里的湿 '
            'outlier，乘子 0.88 → 837 mm；183 Ma 丘布特植物群（树蕨 + '
            '南洋杉 + 本内苏铁，要 humid）956 mm 卡在 AI 0.91，乘子 1.26 → '
            '1 205 mm。这个目标值只比该区自己的 P75（1 056）高 14%，'
            '落在该区的实际变幅之内，不是凭空加湿。'),
}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    led = json.load(open(LEDGER, encoding='utf-8'))
    claims = led['claims']
    slices = [228, 215, 201, 183, 168, 152, 135, 120, 100, 85, 66]
    prop = {}
    if os.path.exists(PROP):
        for q in json.load(open(PROP, encoding='utf-8'))['proposals']:
            prop[(q['block'], q['ma'])] = q

    out, bad = {}, []
    for blk, spec in FIX.items():
        ent = {}
        for si, m in spec['slices'].items():
            ma = slices[si]
            if spec.get('crit'):
                # 按判据反解的条目：复核的是提案里那个绝对乘子
                q = prop.get((blk, ma))
                if q is None:
                    if si in (spec.get('extrap') or []):
                        ent[str(si)] = round(m, 3)
                        continue
                    bad.append('%s@%d 提案里没有这一片' % (blk, ma))
                elif abs(math.log(m) - math.log(q['mult'])) > 0.10:
                    bad.append('%s@%d 乘子 %.2f 与提案 %.2f 差太多'
                               % (blk, ma, m, q['mult']))
                ent[str(si)] = round(m, 3)
                continue
            cs = [c for c in claims if c['block'] == blk and c['ma'] == ma]
            if not cs:
                if spec.get('single'):
                    # 单源条目允许端点外推（台账在端点没有证据是正常的）
                    ent[str(si)] = round(m, 3)
                    continue
                bad.append('%s@%d 台账里没有证据' % (blk, ma))
                continue
            # 复核：这一格上所有证据的方向必须一致，且乘子与它们同向
            dirs = {(c['mult'] < 1) for c in cs}
            if len(dirs) > 1:
                bad.append('%s@%d 证据方向不一致：%s'
                           % (blk, ma, [c['id'] for c in cs]))
            if (m < 1) not in dirs:
                bad.append('%s@%d 乘子 %.2f 与证据方向相反' % (blk, ma, m))
            # 乘子不该比「最宽松那条证据」更狠：取区间内需求的几何中位附近
            ref = math.exp(sum(math.log(c['mult']) for c in cs) / len(cs))
            if spec.get('single'):
                # 单源：只要求方向一致、量级同号；端点外推放宽到 0.40
                lim = 0.40
            else:
                lim = 0.25
            if abs(math.log(m) - math.log(ref)) > lim:
                bad.append('%s@%d 乘子 %.2f 与证据反解的 %.2f 差太多'
                           % (blk, ma, m, ref))
            ent[str(si)] = round(m, 3)
        out[blk] = dict(slices=ent, support=spec['support'], why=spec['why'],
                        single=bool(spec.get('single')),
                        crit=bool(spec.get('crit')),
                        n_src=len(spec['support']))

    if bad:
        print('✗ 复核不通过：')
        for b in bad:
            print('   ', b)
        sys.exit(1)

    print('区域降水修正：%d 块 / %d 片（其中只有一条出处的 %d 块）'
          % (len(out), sum(len(v['slices']) for v in out.values()),
             sum(1 for v in out.values() if len(v['support']) <= 1)))
    for blk, v in out.items():
        print('  %-6s %-40s %s（%s）'
              % (blk, v['slices'],
                 '单源·' if len(v['support']) <= 1 else '多源·',
                 ', '.join(v['support'])))
    if '--dry' in sys.argv:
        return
    json.dump({'_doc': '区域降水乘子：按块、按片。乘子由干湿台账反解'
                       '（目标 P / 现值），见 tools/build_rain_fix.py。'
                       '作用点是 ecosystem.water_balance 的月降水序列。',
               'slices': {k: v['slices'] for k, v in out.items()},
               'notes': {k: dict(support=v['support'], why=v['why'],
                                 single=v['single'], crit=v['crit'])
                         for k, v in out.items()}},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→ %s' % OUT)


if __name__ == '__main__':
    main()
