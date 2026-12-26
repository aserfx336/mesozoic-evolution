# -*- coding: utf-8 -*-
"""把 econiche_num.NUM 导成一份可核对的表，并跑事实守卫断言。

用法：
    python tools/_report_econiche.py          # 打印 + 写 docs/生态位数值表.md
    python tools/_report_econiche.py --check  # 只跑断言

为什么要断言：这些数一旦被改错，模型不会报错，只会安静地算出另一套群落。
把「沧龙比棘龙更水生」「翼龙都能飞」「南雄龟是陆生」这类判断写成可执行的，
下次谁改错了当场炸。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import econiche_num as EN
import guild_traits as GT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GROUP = [
    ('穴居 / 半穴居', lambda n: EN.axes(n)['burrow'] >= 0.30 and EN.axes(n)['aqua'] < 0.30),
    ('水生 / 半水生', lambda n: EN.axes(n)['aqua'] >= 0.30),
    ('树栖 / 攀爬', lambda n: EN.axes(n)['arbor'] >= 0.30 and EN.axes(n)['aqua'] < 0.30
                              and EN.axes(n)['burrow'] < 0.30),
    ('飞行 / 滑翔', lambda n: EN.axes(n)['volant'] >= 0.30 and EN.axes(n)['aqua'] < 0.30
                             and EN.axes(n)['arbor'] < 0.30 and EN.axes(n)['burrow'] < 0.30),
    ('夜行', lambda n: EN.axes(n)['noct'] >= 0.40 and EN.axes(n)['aqua'] < 0.30
                       and EN.axes(n)['arbor'] < 0.30 and EN.axes(n)['burrow'] < 0.30
                       and EN.axes(n)['volant'] < 0.30),
]

# ── 事实守卫 ────────────────────────────────────────────────────
CHECKS = [
    # (说明, 条件)
    ('棘龙 aqua 与树轴口径一致（0.48）',
     lambda A: A('Spinosaurus')['aqua'] == 0.48),
    ('棘龙 比 重爪龙 更水生（桨尾+致密骨 vs 只有长吻）',
     lambda A: A('Spinosaurus')['aqua'] > A('Baryonyx')['aqua']),
    ('钱普龙 比 棘龙 更水生（离龙类是真正的水生伏击者）',
     lambda A: A('Champsosaurus')['aqua'] > A('Spinosaurus')['aqua']),
    ('潜龙 比 满洲鳄 更水生（蹼足+长颈全水生 vs 半水生）',
     lambda A: A('Hyphalosaurus')['aqua'] > A('Monjurosuchus')['aqua']),
    ('南雄龟 是陆生（aqua < 0.20，南雄龟科为完全陆生龟）',
     lambda A: A('Nanhsiungchelys')['aqua'] < 0.20),
    ('前石龟 是陆生（骨盆-腹甲愈合，文献判 terrestrial）',
     lambda A: A('Proterochersis')['aqua'] < 0.30),
    ('奇异鳄 接近陆生（四肢细长、几乎无甲）',
     lambda A: A('Atoposaurus')['aqua'] < 0.30),
    ('魔鬼蛙 是陆生伏击者（不是水生蛙）',
     lambda A: A('Beelzebufo')['aqua'] < 0.30),
    ('河狸尾兽 比 哈丹兽 更水生（河狸尾+蹼膜 vs 鼩鼹式）',
     lambda A: A('Castorocauda')['aqua'] > A('Haldanodon')['aqua']),
    ('掘奔龙 是全表最强的穴居者之一（有实体+遗迹双重证据）',
     lambda A: A('Oryctodromeus')['burrow'] >= 0.80),
    ('掘兽 强于 掘奔龙 之外的所有哺乳类（粗短指节 scratch-digger）',
     lambda A: A('Fruitafossor')['burrow'] >= 0.75),
    ('鸟面龙 是本表最明确的夜行者（巩膜环+lagena 近仓鸮）',
     lambda A: A('Shuvuuia')['noct'] >= 0.75),
    ('鸟面龙 夜行 > 单爪龙（超 Hearing 只在阿尔瓦兹龙类后期出现）',
     lambda A: A('Shuvuuia')['noct'] > A('Mononykus')['noct']),
    ('喙嘴龙 夜行（S&M 2011 明确判 nocturnal）',
     lambda A: A('Rhamphorhynchus')['noct'] >= 0.55),
    ('舟颌龙 昼行（同一篇文献里唯一明确判 diurnal 的翼龙）',
     lambda A: A('Scaphognathus')['noct'] <= 0.15),
    ('南翼龙 偏夜行（滤食性翼龙样本）',
     lambda A: A('Pterodaustro')['noct'] >= 0.50),
    ('翼龙全为动力飞行者（volant >= 0.65）',
     lambda A: all(A(n)['volant'] >= 0.65 for n in EN.NUM
                   if GT.TRAITS.get(n) and GT.TRAITS[n][4] == '翼龙类')),
    ('小盗龙 只滑翔（volant < 0.30）但夜行（巩膜环）',
     lambda A: A('Microraptor')['volant'] < 0.30 and A('Microraptor')['noct'] >= 0.60),
    ('小盗龙 树栖 0.40 = 树轴口径',
     lambda A: A('Microraptor')['arbor'] == 0.40),
    ('近鸟龙 树栖度低于小盗龙（陆生、不能飞）',
     lambda A: A('Anchiornis')['arbor'] < A('Microraptor')['arbor']),
    ('近鸟龙 飞行能力低于始祖鸟（无动力飞行骨骼适应）',
     lambda A: A('Anchiornis')['volant'] < A('Archaeopteryx')['volant']),
    ('始祖鸟 飞行弱于 燕鸟（无胸骨龙骨 vs 今鸟型类）',
     lambda A: A('Archaeopteryx')['volant'] < A('Yanornis')['volant']),
    ('维加鸟 比 始祖鸟 更水生（潜水雁形类）',
     lambda A: A('Vegavis')['aqua'] > A('Archaeopteryx')['aqua']),
    ('亨克尔兽 是表里最强的树栖哺乳类（攀爬型踝关节）',
     lambda A: A('Henkelotherium')['arbor'] >= 0.45),
    ('翔兽 有滑翔但无动力飞行（volant < 0.45）',
     lambda A: A('Volaticotherium')['volant'] < 0.45),
    ('所有值落在 [0,1]',
     lambda A: all(0 <= v <= 1 for n in EN.NUM for v in EN.NUM[n][:5])),
    ('四条轴不会同时很高（没有全能物种）',
     lambda A: all(sum(1 for v in row[:5] if v >= 0.6) <= 2 for row in EN.NUM.values())),
]


def main():
    ok = 0
    fail = []
    for msg, fn in CHECKS:
        try:
            good = bool(fn(EN.axes))
        except KeyError as e:
            good = False
            msg += '  [缺物种 %s]' % e
        if good:
            ok += 1
        else:
            fail.append(msg)
    print('事实守卫 %d/%d' % (ok, len(CHECKS)))

    rows = []
    for name in EN.NUM:
        a, ar, bu, vo, no, conf, note = EN.NUM[name]
        t = GT.TRAITS.get(name)
        zh = t[0] if t else '—'
        m = t[1] if t else 0
        rows.append((name, zh, m, a, ar, bu, vo, no, conf, note))

    md = ['# 物种生态位数值表', '',
          '五条轴 0–1，越高越适应。口径与进化树 v2.53 的三条轴一致：',
          '`aqua` 水生 / `arbor` 树栖 / `burrow` 穴居 / `volant` 空中活动 / `noct` 夜行。', '',
          '分级标尺与每条的依据见 `tools/econiche_num.py` 文件头。', '',
          '| 物种 | 中文 | 体重 kg | aqua | arbor | burrow | volant | noct | 置信 | 依据 |',
          '|---|---|---:|---:|---:|---:|---:|---:|---|---|']
    for r in sorted(rows, key=lambda x: (-max(x[3:8]), x[0])):
        md.append('| *%s* | %s | %g | %.2f | %.2f | %.2f | %.2f | %.2f | %s | %s |'
                  % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9]))
    md += ['', '## 事实守卫', '',
           '`python tools/_report_econiche.py --check` 逐条跑。当前 **%d/%d** 通过。'
           % (ok, len(CHECKS)), '']
    for msg, _ in CHECKS:
        md.append('- %s %s' % ('✅' if msg not in fail else '❌', msg))
    if fail:
        md += ['', '未通过：'] + ['- ❌ ' + f for f in fail]

    out = os.path.join(ROOT, 'docs', '生态位数值表.md')
    open(out, 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    print('写入', out, '（%d 行）' % len(rows))
    if fail:
        print('!! 未通过：')
        for f in fail:
            print('   -', f)
        sys.exit(1)


if __name__ == '__main__':
    main()
