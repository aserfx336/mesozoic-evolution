# -*- coding: utf-8 -*-
"""批次⑧：Mooreville / Pawpaw / Seonso 的 4 个新属进三张表。"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, 'tools')

MARK = {'guild_traits.py': 'TRAITS = {', 'range_manual.py': 'RANGE = {',
        'type_species.py': 'TYPE_SPECIES = {'}
ANCHOR = "'Caenagnathasia':"

ROWS = [
    ('Lophorhothon', '冠长鼻龙', 300, 'herb', 1, '鸟脚类', 'clade', (86, 82),
     'Lophorhothon atopus',
     '美国阿拉巴马摩尔维尔白垩（桑托—早坎潘）；**鸭嘴龙超科**，1960 年命名。'
     '正模为幼年个体，体长约 4.5 m，成体估计 300 kg 级；阿巴拉契亚陆块特有'),
    ('Eotrachodon', '始糙齿龙', 2000, 'herb', 1, '鸟脚类', 'clade', (86, 83),
     'Eotrachodon orientalis',
     '同组；**鸭嘴龙科**，2016 年命名。正模含近乎完整的颅骨，是北美东部最完整的白垩纪恐龙之一。'
     '体长约 8 m，取 2 t'),
    ('Texasetes', '德克萨斯龙', 350, 'herb', 0, '甲龙类', 'clade', (106, 100),
     'Texasetes pleurohalio',
     '美国德州波波组（阿尔布期）；**结节龙科**，1995 年命名。正模为零散甲片与颅后骨骼，'
     '体长估 3 m、取 350 kg'),
    ('Koreanosaurus', '韩国龙', 25, 'herb', 0, '鸟臀类', 'clade', (84, 80),
     'Koreanosaurus boseongensis',
     '韩国宝城仙所砾岩（坎潘期）；**棱齿龙类**，2011 年命名。朝鲜半岛第一个由躯干骨骼建立的恐龙属。'
     '体长约 2 m，取 25 kg'),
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
    for r in ROWS:
        n, (lo, hi) = r[0], r[7]
        assert lo >= hi, 'RANGE 方向写反 %s' % n
        assert n not in GT.TRAITS and n not in RM.RANGE and n not in TS.TYPE_SPECIES, n
        assert r[3] in ('herb', 'carn', 'insect', 'pisc', 'omni')
        assert r[4] in (0, 1, 2, 3) and r[6] in ('species', 'clade', 'analog')
        assert r[8].split()[0] == n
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
    print('三张表写入完成')


if __name__ == '__main__':
    main()
