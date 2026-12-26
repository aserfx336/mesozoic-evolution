# -*- coding: utf-8 -*-
"""批次②-a：莫雷诺山组 5 个属进三张表（断言全在插入之前）。"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, 'tools')

MARK = {'guild_traits.py': 'TRAITS = {', 'range_manual.py': 'RANGE = {',
        'type_species.py': 'TYPE_SPECIES = {'}
ANCHOR = "'Caenagnathasia':"

# 属, 中文, kg, 行会, 觅食层, 类群, 可靠度, (老,新), 模式种, 出处注释
ROWS = [
    ('Nothronychus', '懒爪龙', 1000, 'herb', 1, '兽脚类', 'clade', (94, 90),
     'Nothronychus mckinleyi',
     '美国新墨西哥莫雷诺山组（土仑）与犹他 Tropic Shale；镰刀龙科。齿列叶状、具腹侧巨腹，胃部结构支持植食；'
     '体长约 4.5–5 m，取 1 t。中名取维基数据 zh 标签'),
    ('Zuniceratops', '祖尼角龙', 150, 'herb', 0, '角龙类', 'clade', (94, 90),
     'Zuniceratops christopheri',
     '同组；**角龙科基干**，双角的角龙类中最早者之一。颅后骨骼显示前肢已可承重；体长约 3–3.5 m，取 150 kg'),
    ('Suskityrannus', '', 30, 'carn', 0, '兽脚类', 'clade', (94, 90),
     'Suskityrannus hazelae',
     '同组；**暴龙超科基干**，2019 年命名（Nesbitt et al.）。正模为幼年个体，体长约 3 m；'
     '中名维基数据给「祖尼暴龙」，与 Zuniceratops 的「祖尼角龙」同为 Zuni 音译，此处从简留空以免两个「祖尼」混淆'),
    ('Jeyawati', '黑亚瓦提龙', 800, 'herb', 1, '鸟脚类', 'clade', (94, 90),
     'Jeyawati rugoculus',
     '同组；**鸭嘴龙超科基干**，2010 年命名（McDonald, Wolfe & Kirkland）。体长约 6 m，取 800 kg；'
     '中名取维基数据 zh 标签（黑亚瓦提龙）'),
    ('Edowa', '', 2, 'herb', 0, '龟类', 'clade', (94, 90),
     'Edowa zuniensis',
     '同组；**贝恩龟科**，2022 年命名（Adrian et al.）。甲壳长约 25–30 cm，按近缘贝恩龟取 2 kg；'
     '维基数据无 zh 标签，中文名留空'),
]


def ins_after(path, anchor, texts):
    s = io.open(path, encoding='utf-8').read()
    a = s.index(MARK[os.path.basename(path)])
    b = s.index('\n}', a)
    seg = s[a:b].split('\n')
    idx = [i for i, l in enumerate(seg) if l.strip().startswith(anchor)]
    assert len(idx) == 1, ('anchor', path, len(idx))
    for k, t in enumerate(texts):
        seg.insert(idx[0] + 1 + k, t)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(s[:a] + '\n'.join(seg) + s[b:])


def main():
    import guild_traits as GT
    import range_manual as RM
    import type_species as TS

    # ── 断言（全部在插入之前）────────────────────────────────
    for r in ROWS:
        n, lo, hi = r[0], r[7][0], r[7][1]
        assert lo >= hi, 'RANGE 方向写反 %s' % n
        assert n not in GT.TRAITS, 'TRAITS 已有 %s' % n
        assert n not in RM.RANGE, 'RANGE 已有 %s' % n
        assert n not in TS.TYPE_SPECIES, 'TYPE_SPECIES 已有 %s' % n
        assert r[3] in ('herb', 'carn', 'insect', 'pisc', 'omni')
        assert r[4] in (0, 1, 2, 3)
        assert r[6] in ('species', 'clade', 'analog')
        assert r[8].split()[0] == n, '模式种首词不符 %s' % n
    print('断言全过：%d 属' % len(ROWS))

    ins_after('tools/guild_traits.py', ANCHOR, [
        "    '%-21s ('%s', %g, '%s', %d, '%s', '%s'),  # %s" % (
            n + "':", zh, kg, g, b, c, conf, note)
        for (n, zh, kg, g, b, c, conf, _, _, note) in ROWS])
    ins_after('tools/range_manual.py', ANCHOR, [
        "    '%-21s (%d, %d),  # %s" % (n + "':", rg[0], rg[1], note.split('；')[0])
        for (n, _, _, _, _, _, _, rg, _, note) in ROWS])
    ins_after('tools/type_species.py', ANCHOR, [
        "    '%-21s '%s'," % (n + "':", tz) for (n, _, _, _, _, _, _, _, tz, _) in ROWS])

    import importlib
    importlib.reload(GT)
    print('写入后 TRAITS %d / RANGE %d / TYPE_SPECIES %d'
          % (len(GT.TRAITS), len(RM.RANGE), len(TS.TYPE_SPECIES)))


if __name__ == '__main__':
    main()
