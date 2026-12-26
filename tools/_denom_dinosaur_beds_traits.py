# -*- coding: utf-8 -*-
"""批次④：马拉维恐龙层 3 个属进三张表（断言全在插入之前）。"""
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
    ('Malawisaurus', '马拉维龙', 8000, 'herb', 1, '蜥脚类', 'clade', (122, 113),
     'Malawisaurus dixeyi',
     '马拉维姆瓦卡松古提恐龙层（巴列姆—阿普特）；**泰坦龙类**，正模含颅骨与部分头后骨骼，'
     '是非洲最早命名的泰坦龙类之一。体长约 12–16 m，取 8 t；中名取维基数据 zh 标签'),
    ('Karongasaurus', '卡龙加龙', 3000, 'herb', 1, '蜥脚类', 'clade', (122, 113),
     'Karongasaurus gittelmani',
     '同组；**泰坦龙类**，仅一件齿骨与数枚牙齿（Gomani 2005）。属级有效但鉴别特征有限，'
     '体长按泰坦龙类小型属估 9 m、取 3 t，可靠性只能记 clade'),
    ('Malawisuchus', '马拉维鳄', 5, 'omni', 0, '鳄形类', 'clade', (122, 113),
     'Malawisuchus mwakasyungutiensis',
     '同组；**诺托鳄类**，正模为部分骨架。齿列形态复杂（具多尖齿与磨蚀面），'
     'O\'Connor 等主张其能处理植物性食物，故记 omni 而非纯 carn。体长约 0.6 m，取 5 kg'),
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
