# -*- coding: utf-8 -*-
"""批次⑥：Javkhlant / Ukureyskaya 的 3 个新属进三张表（断言全在插入之前）。"""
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
    ('Yamaceratops', '阎王角龙', 20, 'herb', 0, '角龙类', 'clade', (86, 84),
     'Yamaceratops dorngobiensis',
     '蒙古东戈壁贾夫赫兰特组（桑托期）；**新角龙类**，2006 年命名。体长约 1.5 m；'
     '体重按近缘基干角龙类（Archaeoceratops 级）取 20 kg；中名取维基数据 zh 标签'),
    ('Albinykus', '游光爪龙', 1, 'insect', 0, '兽脚类', 'clade', (86, 84),
     'Albinykus baatar',
     '同组；**阿瓦拉慈龙类**，2011 年命名（Nesbitt et al.）。正模保存了呈鸟状折叠的后肢，'
     '是已知最小的阿瓦拉慈龙类之一（约 1 m、1 kg）。食性按该类群特化的细长颌骨与单指前肢记 insect'),
    ('Kulindadromeus', '库琳达奔龙', 2, 'herb', 0, '鸟臀类', 'clade', (168, 165),
     'Kulindadromeus zabaikalicus',
     '俄罗斯外贝加尔乌库列伊组（巴通期）；**基干新鸟臀类**，2014 年《Science》命名。'
     '体长约 1–1.5 m、2 kg；**第一种确认带羽毛的鸟臀类**，体表同时保存丝状羽毛与鳞片'),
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
