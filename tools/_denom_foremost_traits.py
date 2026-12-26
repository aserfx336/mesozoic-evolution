# -*- coding: utf-8 -*-
"""批次⑤：福尔莫斯特组 3 个新属进三张表（断言全在插入之前）。"""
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
    ('Thanatotheristes', '死掠龙', 2000, 'carn', 0, '兽脚类', 'clade', (80, 77),
     'Thanatotheristes degrootorum',
     '加拿大阿尔伯塔福尔莫斯特组 Herronton 砂岩段（早坎潘）；**暴龙亚科**，2020 年命名，'
     '是北美已知最南端的暴龙亚科。体长约 8 m、估重 2 t；中名取维基数据 zh 标签'),
    ('Colepiocephale', '结头龙', 20, 'herb', 0, '肿头龙类', 'clade', (80, 77),
     'Colepiocephale lambei',
     '同组；**肿头龙类**，2003 年由 "Stegoceras" lambei 提升为属，正模为一件额顶穹隆。'
     '体长约 1.5 m；体重按同类小型属（Foraminacephale 12 kg、Stegoceras 40 kg）取 20 kg；'
     '中名取维基数据 zh 标签（結頭龍）'),
    ('Xenoceratops', '异角龙', 2000, 'herb', 0, '角龙类', 'clade', (80, 77),
     'Xenoceratops foremostensis',
     '同组；**尖角龙亚科**，2012 年命名（Ryan, Evans & Shepherd），此前材料在地下室搁置数十年。'
     '体长约 6 m；体重按同亚科（Spinops / Coronosaurus 均记 2000）取 2 t；中名取维基数据 zh 标签'),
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
