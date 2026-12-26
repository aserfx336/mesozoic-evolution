# -*- coding: utf-8 -*-
"""批次⑦：Kerberosaurus / Magnapaulia 进三张表（断言全在插入之前）。"""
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
    ('Kerberosaurus', '克贝洛斯龙', 3000, 'herb', 1, '鸟脚类', 'clade', (72, 66),
     'Kerberosaurus manakini',
     '俄罗斯阿穆尔乌杜尔坎组（马斯特里赫特）；**鸭嘴龙亚科**（2004 年命名）。'
     '与北美 Prosaurolophus 最近缘，说明马斯特里赫特期亚美之间仍有陆桥。'
     '体长约 8 m、估重 3 t；中名取维基数据 zh 标签'),
    ('Magnapaulia', '巨保罗龙', 5000, 'herb', 1, '鸟脚类', 'clade', (76, 72),
     'Magnapaulia laticaudus',
     '墨西哥下加州埃尔加约组（晚坎潘）；**赖氏龙亚科**，2012 年由 "Lambeosaurus" laticaudus 独立成属。'
     '体长约 12–15 m，是已知最大的赖氏龙亚科之一，取 5 t；中名取维基数据 zh 标签'),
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
