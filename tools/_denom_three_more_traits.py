# -*- coding: utf-8 -*-
"""批次⑨-b：Cutzamala / Fort Crittenden / Blue Lias 的 3 个新属进三张表。"""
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
    ('Huehuecanauhtlus', '古鸭龙', 1500, 'herb', 1, '鸟脚类', 'clade', (86, 84),
     'Huehuecanauhtlus tiquichensis',
     '墨西哥格雷罗库察马拉组（桑托期）；**鸭嘴龙超科**，2012 年命名。正模含颅骨与部分头后骨骼。'
     '体长约 6 m，取 1.5 t；中名取维基数据 zh 标签（古鴨龍）'),
    ('Crittendenceratops', '克里滕登角龙', 1200, 'herb', 0, '角龙类', 'clade', (76, 72),
     'Crittendenceratops krzyzanowskii',
     '美国亚利桑那克里滕登堡组（坎潘期）；**尖角龙亚科**，2018 年命名。'
     '体长约 4–5 m，按同亚科小型属取 1.2 t；中名取维基数据 zh 标签'),
    ('Sarcosaurus', '肉龙', 150, 'carn', 0, '兽脚类', 'clade', (201, 199),
     'Sarcosaurus woodi',
     '英国莱斯特蓝灰岩组（赫塘—辛涅缪尔）；**基干新兽脚类**，1921 年命名。'
     '体长约 3–4 m、取 150 kg；中名取维基数据 zh 标签（肉龍）'),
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
