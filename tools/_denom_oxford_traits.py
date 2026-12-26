# -*- coding: utf-8 -*-
"""批次③：牛津黏土组 5 个属进三张表（断言全在插入之前）。"""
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
    ('Eustreptospondylus', '美扭椎龙', 400, 'carn', 0, '兽脚类', 'clade', (165, 161),
     'Eustreptospondylus oxoniensis',
     '英国牛津 Summertown 的牛津黏土组（卡洛夫期）；**斑龙科**，正模为近完整骨架（OUM J.13588）。'
     '体长约 5 m、估重 400 kg；中名取维基数据 zh 标签'),
    ('Metriacanthosaurus', '中棘龙', 1000, 'carn', 0, '兽脚类', 'clade', (162, 159),
     'Metriacanthosaurus parkeri',
     '英国韦茅斯牛津黏土组（牛津期）；**中棘龙科**的模式属。仅颅后骨架，体长约 8 m，取 1 t；'
     '中名「中棘龙」为属级通行译名（维基数据该条目记的是种名「派克中棘龙」）'),
    ('Loricatosaurus', '铠甲龙', 1000, 'herb', 0, '剑龙类', 'clade', (165, 161),
     'Loricatosaurus priscus',
     '英国彼得伯勒段牛津黏土组（卡洛夫期）；**剑龙科**。2008 年由 Maidment 等从 "Lexovisaurus" 分出，'
     '模式种 L. priscus。体长约 5 m，估重 1 t'),
    ('Sarcolestes', '窃肉龙', 250, 'herb', 0, '甲龙类', 'clade', (165, 161),
     'Sarcolestes leedsi',
     '同组；**甲龙类**，正模仅一件带齿下颌与零星甲片，是欧洲中侏罗唯一的甲龙类。'
     '原被认为肉食（故名「窃肉」），后依齿列形态改判植食。体长估 3 m，取 250 kg'),
    ('Cetiosauriscus', '似鲸龙', 6000, 'herb', 1, '蜥脚类', 'clade', (165, 161),
     'Cetiosauriscus stewarti',
     '英国彼得伯勒段牛津黏土组（卡洛夫期）；**蜥脚类**，长期归鲸龙科，现多置于新蜥脚类基干。'
     '体长约 15 m，取 6 t'),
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
    print('三张表写入完成')


if __name__ == '__main__':
    main()
