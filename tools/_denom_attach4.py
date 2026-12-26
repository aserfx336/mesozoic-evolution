# -*- coding: utf-8 -*-
"""批次⑨-a：把 4 个属挂进**已有单元**（不建新单元）。

  Balaur / Paludititan  → bt_hateg（哈采格岛，盆地级单元，本就跨组）
  Lusovenator           → bt_lourinha（洛里尼扬动物群，群级单元）
  Niobrarasaurus        → bt_niobrara（尼奥布拉拉白垩，同一组）

判据：这四个属的产出组**正是这些单元所代表的组/盆地/群**，不是「就近硬塞」。
`Elopteryx` 不在此列（见 docs 批次⑨ 的说明）。
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, 'tools')

MARK = {'guild_traits.py': 'TRAITS = {', 'range_manual.py': 'RANGE = {',
        'type_species.py': 'TYPE_SPECIES = {'}
ANCHOR = "'Caenagnathasia':"

# 属, 单元, 中文, kg, 行会, 觅食层, 类群, 可靠度, (老,新), 模式种, 注释, 清单行注释
ROWS = [
    ('Balaur', 'bt_hateg', '巴拉乌尔', 15, 'carn', 0, '兽脚类', 'clade', (72, 66),
     'Balaur bondoc',
     '罗马尼亚哈采格盆地登苏什-丘拉组（马斯特里赫特）；**驰龙科**，2010 年命名。'
     '前肢两指、后肢第一趾可反转，曾被解读为「岛屿特化的次级飞行者」，现多归驰龙科。'
     '体长约 2 m、取 15 kg；中名取维基数据 zh 标签',
     '驰龙科——前后肢都保留可反转趾，是哈采格岛的特有类型'),
    ('Paludititan', 'bt_hateg', '沼泽巨龙', 3000, 'herb', 1, '蜥脚类', 'clade', (72, 66),
     'Paludititan nalatzensis',
     '同盆地 Râul Mare 组（马斯特里赫特）；**泰坦龙类**，2010 年命名。'
     '哈采格岛的岛屿侏儒型蜥脚类，体长约 10–12 m、取 3 t；中名取维基数据 zh 标签',
     '泰坦龙类——哈采格岛的特有蜥脚类，体型明显小于同期大陆类型'),
    ('Lusovenator', 'bt_lourinha', '葡萄牙猎龙', 500, 'carn', 0, '兽脚类', 'clade', (152, 143),
     'Lusovenator santosi',
     '葡萄牙洛里尼扬群 Praia da Amoreira-Porto Novo 组（晚侏罗）；**鲨齿龙类**，2020 年命名，'
     '是欧洲最古老的异特龙超科之一。体长约 4–5 m、取 500 kg；中名取维基数据 zh 标签',
     '鲨齿龙类——欧洲最古老的异特龙超科之一，把该支系在劳亚大陆的出现推到启莫里期'),
    ('Niobrarasaurus', 'bt_niobrara', '尼奥布拉拉龙', 2000, 'herb', 0, '甲龙类', 'clade', (87, 83),
     'Niobrarasaurus coleii',
     '美国堪萨斯尼奥布拉拉白垩（桑托—早坎潘）；**结节龙科**，1995 年由 "Hierosaurus" coleii 独立成属。'
     '正模为部分骨架，尸体被冲入陆表海。体长约 5 m、取 2 t；中名取维基数据 zh 标签',
     '结节龙科——尸体被冲入陆表海，与翼龙同层产出'),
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

    cat_p = 'data/biota_catalog.json'
    cat = json.load(io.open(cat_p, encoding='utf-8'))
    by_id = {i['id']: i for i in cat['items']}

    # ── 断言（全部在插入之前）──────────────────────────────────
    for (n, unit, zh, kg, g, b, c, conf, rg, tz, note, shln) in ROWS:
        assert rg[0] >= rg[1], 'RANGE 方向写反 %s' % n
        assert n not in GT.TRAITS, 'TRAITS 已有 %s' % n
        assert n not in RM.RANGE, 'RANGE 已有 %s' % n
        assert n not in TS.TYPE_SPECIES, 'TYPE_SPECIES 已有 %s' % n
        assert unit in by_id, '无单元 %s' % unit
        assert n not in by_id[unit]['taxa'], '%s 已在 %s' % (n, unit)
        fp = 'data/fauna_sheets/%s.txt' % unit
        assert os.path.exists(fp), '无清单 %s' % fp
        assert n not in io.open(fp, encoding='utf-8').read(), '%s 已在清单 %s' % (n, unit)
        assert g in ('herb', 'carn', 'insect', 'pisc', 'omni')
        assert b in (0, 1, 2, 3) and conf in ('species', 'clade', 'analog')
        assert tz.split()[0] == n, '模式种首词不符 %s' % n
    print('断言全过：%d 属 / %d 单元' % (len(ROWS), len({r[1] for r in ROWS})))

    # ── 三张表 ────────────────────────────────────────────────
    ins_after('tools/guild_traits.py', ANCHOR, [
        "    '%-21s ('%s', %g, '%s', %d, '%s', '%s'),  # %s" % (
            n + "':", zh, kg, g, b, c, conf, note)
        for (n, _, zh, kg, g, b, c, conf, _, _, note, _) in ROWS])
    ins_after('tools/range_manual.py', ANCHOR, [
        "    '%-21s (%d, %d),  # %s" % (n + "':", rg[0], rg[1], note.split('；')[0])
        for (n, _, _, _, _, _, _, _, rg, _, note, _) in ROWS])
    ins_after('tools/type_species.py', ANCHOR, [
        "    '%-21s '%s'," % (n + "':", tz) for (n, _, _, _, _, _, _, _, _, tz, _, _) in ROWS])

    # ── catalog + 清单 ────────────────────────────────────────
    for (n, unit, zh, kg, g, b, c, conf, rg, tz, note, shln) in ROWS:
        by_id[unit]['taxa'].append(n)
        fp = 'data/fauna_sheets/%s.txt' % unit
        s = io.open(fp, encoding='utf-8').read().rstrip('\n')
        s += '\n%-22s # %s——%s\n' % (n, c, shln)
        io.open(fp, 'w', encoding='utf-8', newline='\n').write(s)
    json.dump(cat, io.open(cat_p, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, indent=1)
    print('已写入 catalog 与清单；TRAITS %d / RANGE %d / TS %d'
          % (len(GT.TRAITS) + len(ROWS), len(RM.RANGE) + len(ROWS), len(TS.TYPE_SPECIES) + len(ROWS)))


if __name__ == '__main__':
    main()
