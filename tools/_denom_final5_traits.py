# -*- coding: utf-8 -*-
"""批次⑩：最后 5 个属进三张表。"""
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
    ('Augustynolophus', '奥氏栉龙', 3000, 'herb', 1, '鸟脚类', 'clade', (72, 66),
     'Augustynolophus morrisi',
     '美国加州莫雷诺组（马斯特里赫特）；**鸭嘴龙亚科**，2014 年由 "Saurolophus" morrisi 独立成属，'
     '加州州化石。体长约 8 m，取 3 t；中名取维基数据 zh 标签（奧氏櫛龍）'),
    ('Canardia', '鸭龙', 1500, 'herb', 1, '鸟脚类', 'clade', (72, 66),
     'Canardia garonnensis',
     '法国阿列日奥扎斯泥灰岩（马斯特里赫特）；**赖氏龙亚科**，2013 年命名，是欧洲最晚的赖氏龙亚科之一。'
     '体长约 6 m，取 1.5 t；中名取维基数据 zh 标签（鴨龍）'),
    ('Normanniasaurus', '诺曼尼亚龙', 4000, 'herb', 1, '蜥脚类', 'clade', (110, 106),
     'Normanniasaurus genceyi',
     '法国诺曼底铁质砾岩（阿尔布期）；**泰坦龙形类**，2013 年命名。仅依脊椎与骨盆建立，'
     '体长估 10–12 m、取 4 t；中名取维基数据 zh 标签'),
    ('Tastavinsaurus', '塔斯塔维斯龙', 6000, 'herb', 1, '蜥脚类', 'clade', (122, 119),
     'Tastavinsaurus sanzi',
     '西班牙特鲁埃尔塞尔特组（晚巴列姆—早阿普特）；**泰坦龙形类**，2008 年命名，'
     '是西班牙最完整的早白垩世蜥脚类。体长约 15 m，取 6 t；中名取维基数据 zh 标签'),
    ('Boreonykus', '北方爪龙', 20, 'carn', 0, '兽脚类', 'clade', (75, 73),
     'Boreonykus certekorum',
     '加拿大阿尔伯塔瓦皮提组（坎帕期）；**驰龙科**，2015 年命名。材料为牙齿与颅后碎片，'
     '体长约 2 m、取 20 kg；中名取维基数据 zh 标签（北方爪龍）'),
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
