# -*- coding: utf-8 -*-
"""非鸟恐龙分母（Hotham 2026, 1588 属）差集批次①：补 13 个「已有单元漏收」的属。

来源：data/dino_denominator.json 的库外差集，经 _dino_classify.py 剔除
鸟/足迹/蛋/单条记录/阶粗格/已判不收后剩下的 48 个真候选里的第一批。

这一批的共同点：**单元已经在库里，只是属表漏了它**——不新建单元，不动落点。
"""
import io
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, 'tools')

# (unit, genus, zh, kg, guild, browse, clade, conf, (老, 新), type_species, 说明)
BATCH = [
    ('bt_khodzhakul', 'Asiaceratops', '亚洲角龙', 12, 'herb', 0, '角龙类', 'clade', (100, 94),
     'Asiaceratops salsopaludalis',
     '乌兹别克克孜勒库姆霍贾库尔组（森诺曼）；**新角龙类**，1990 年代由 Nessov 命名。本单元此前只有 5 个哺乳形类、没有一个恐龙——它补上了唯一的植食恐龙'),
    ('bt_bissekty', 'Itemirus', '依特米龙', 15, 'carn', 0, '兽脚类', 'clade', (94, 90),
     'Itemirus medullaris',
     '乌兹别克比塞克提组（土仑）；**驰龙科**，正模是一块保存脑腔的顶骨。1950 年代命名时归入暴龙类，2014 年 CT 重建改归驰龙科'),
    ('bt_bissekty', 'Turanoceratops', '图兰角龙', 600, 'herb', 0, '角龙类', 'clade', (94, 90),
     'Turanoceratops tardabilis',
     '同组；**亚洲唯一可确认的角龙科**。牙列与前颌骨已具冠角类特征，但时代比北美最早的角龙科还早，是「角龙科亚洲起源」假说的核心材料'),
    ('bt_austro_hungarian', 'Hungarosaurus', '匈牙利龙', 500, 'herb', 0, '甲龙类', 'clade', (86, 84),
     'Hungarosaurus tormai',
     '匈牙利切赫班亚铝土矿（桑托期）；**结节龙科**，欧洲晚白垩群岛动物群里保存最好的甲龙类，正模含 450 余块骨骼。此前本单元只有 2 个恐龙'),
    ('bt_upper_elliot', 'Dracovenator', '龙猎龙', 300, 'carn', 0, '兽脚类', 'clade', (201, 193),
     'Dracovenator regenti',
     '南非上艾略特组（赫塘期）；**双脊龙科**，仅两件颌骨，但是冈瓦纳早侏罗最大的兽脚类之一，与北美 *Dilophosaurus* 构成跨半球的同科对应'),
    ('bt_upper_elliot', 'Ignavusaurus', '懦弱龙', 20, 'herb', 0, '蜥脚类', 'clade', (201, 193),
     'Ignavusaurus rachelis',
     '莱索托上艾略特组（赫塘期）；**大椎龙科**，正模是幼年个体（股骨组织学判定约 3 岁），所以体型数据不能外推到成体'),
    ('bt_isalo', 'Archaeodontosaurus', '古齿龙', 3000, 'herb', 1, '蜥脚类', 'clade', (168, 165),
     'Archaeodontosaurus descouensi',
     '马达加斯加伊萨洛组 IIIb（巴通期）；**基干蜥脚类**，牙齿同时具蜥脚类与更原始蜥脚形类的特征，是本单元唯一的蜥脚类'),
    ('bt_castrillo', 'Demandasaurus', '德曼达龙', 5000, 'herb', 1, '蜥脚类', 'clade', (126, 120),
     'Demandasaurus darwini',
     '西班牙布尔戈斯卡斯特里略德拉雷纳组（巴列姆—阿普特）；**雷巴奇斯龙科**，欧洲该科最完整的记录，脊椎具该科典型的气腔窝'),
    ('bt_camarillas', 'Delapparentia', '德拉帕伦特龙', 1500, 'herb', 1, '鸟脚类', 'clade', (126, 121),
     'Delapparentia turolensis',
     '西班牙特鲁埃尔卡马里利亚斯组（巴列姆）；**直骨龙类鸟脚类**，最初被当成 *Iguanodon bernissartensis*，2011 年依肠骨与荐椎特征独立成属'),
    ('bt_khuren_dukh', 'Choyrodon', '乔伊尔齿龙', 700, 'herb', 1, '鸟脚类', 'clade', (110, 100),
     'Choyrodon barsboldi',
     '蒙古东戈壁呼仁都赫组（阿普特—阿尔布）；**凹齿龙形类**，与 *Altirhinus* 同域共存，靠吻端与齿列形态分化取食层'),
    ('bt_itat', 'Kileskus', '哈卡斯龙', 120, 'carn', 0, '兽脚类', 'clade', (168, 165),
     'Kileskus aristotocus',
     '俄罗斯克拉斯诺亚尔斯克伊塔特组（巴通期）；**原角鼻龙科**，与中国的 *Guanlong*、英国的 *Proceratosaurus* 同科，是暴龙超科最早期成员之一。本单元此前 8 个属全是两栖类与哺乳形类'),
    ('bt_morrison_dino', 'Amphicoelias', '双腔龙', 10000, 'herb', 0, '蜥脚类', 'clade', (155, 148),
     'Amphicoelias altus',
     '美国西部莫里森组（钦莫利—提通期）；**梁龙科**，模式种 *A. altus* 依尾椎与股骨建立。注意：著名的「易碎双腔龙」已被独立为 *Maraapunisaurus*，不属于本属'),
    ('bt_morrison_dino', 'Suuwassea', '春雷龙', 6000, 'herb', 0, '蜥脚类', 'clade', (155, 148),
     'Suuwassea emilieae',
     '美国蒙大拿莫里森组（钦莫利期）；**叉龙科**，北美唯一的叉龙科。颈椎气腔与叉龙一致，但体型只有后者一半'),
]

MARK = {'guild_traits.py': 'TRAITS = {', 'range_manual.py': 'RANGE = {',
        'type_species.py': 'TYPE_SPECIES = {'}
ANCHOR = "'Caenagnathasia':"


def ins_after(path, anchor, texts):
    s = io.open(path, encoding='utf-8').read()
    a = s.index(MARK[os.path.basename(path)])
    b = s.index('\n}', a)
    seg = s[a:b].split('\n')
    idx = [i for i, l in enumerate(seg) if l.strip().startswith(anchor)]
    assert len(idx) == 1, ('anchor', path, anchor, len(idx))
    for k, t in enumerate(texts):
        seg.insert(idx[0] + 1 + k, t)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(s[:a] + '\n'.join(seg) + s[b:])


def main():
    # ── 0 备份 ────────────────────────────────────────────────
    BAK = 'data/_bak_denom1'
    os.makedirs(BAK, exist_ok=True)
    for f in ('biota_catalog.json',):
        shutil.copy('data/' + f, os.path.join(BAK, f))
    for f in ('guild_traits.py', 'range_manual.py', 'type_species.py'):
        shutil.copy('tools/' + f, os.path.join(BAK, f))
    for u in {b[0] for b in BATCH}:
        shutil.copy('data/fauna_sheets/%s.txt' % u, os.path.join(BAK, u + '.txt'))

    # ── 1 断言（全部放在插入之前）──────────────────────────────
    import guild_traits as GT
    import range_manual as RM
    import type_species as TS
    names = [b[1] for b in BATCH]
    assert len(set(names)) == len(names), '批次内重名'
    for n in names:
        assert n not in GT.TRAITS, 'TRAITS 已有 %s' % n
        assert n not in RM.RANGE, 'RANGE 已有 %s' % n
        assert n not in TS.TYPE_SPECIES, 'TYPE_SPECIES 已有 %s' % n
    cat = json.load(io.open('data/biota_catalog.json', encoding='utf-8'))
    by_id = {it['id']: it for it in cat['items']}
    for u, n, *_ in BATCH:
        assert u in by_id, '无单元 %s' % u
        assert n not in by_id[u]['taxa'], '%s 已在 %s' % (n, u)
        sh = io.open('data/fauna_sheets/%s.txt' % u, encoding='utf-8').read()
        assert n not in sh, '%s 已在清单 %s' % (n, u)
    for (u, n, zh, kg, g, b, c, conf, rg, tz, note) in BATCH:
        assert rg[0] >= rg[1], 'RANGE 方向写反 %s' % n
        assert g in ('herb', 'carn', 'insect', 'pisc', 'omni'), g
        assert b in (0, 1, 2, 3), b
    print('断言全过：%d 个属、%d 个单元' % (len(BATCH), len({b[0] for b in BATCH})))

    # ── 2 三张表 ──────────────────────────────────────────────
    ins_after('tools/guild_traits.py', ANCHOR, [
        "    '%-21s ('%s', %g, '%s', %d, '%s', '%s'),  # %s" % (
            n + "':", zh, kg, g, b, c, conf, note) for (_, n, zh, kg, g, b, c, conf, _, _, note) in BATCH])
    ins_after('tools/range_manual.py', ANCHOR, [
        "    '%-21s (%d, %d),  # %s" % (n + "':", rg[0], rg[1], note.split('；')[0])
        for (_, n, _, _, _, _, _, _, rg, _, note) in BATCH])
    ins_after('tools/type_species.py', ANCHOR, [
        "    '%-21s '%s'," % (n + "':", tz) for (_, n, _, _, _, _, _, _, _, tz, _) in BATCH])

    # ── 3 catalog ─────────────────────────────────────────────
    for u, n, zh, kg, g, b, c, conf, rg, tz, note in BATCH:
        by_id[u]['taxa'].append(n)
    io.open('data/biota_catalog.json', 'w', encoding='utf-8').write(
        json.dumps(cat, ensure_ascii=False, indent=1))

    # ── 4 清单 ────────────────────────────────────────────────
    for u, n, zh, kg, g, b, c, conf, rg, tz, note in BATCH:
        fp = 'data/fauna_sheets/%s.txt' % u
        s = io.open(fp, encoding='utf-8').read().rstrip('\n')
        s += '\n%-22s # %s（%s）——%s\n' % (n, c, zh, note.split('；')[-1])
        io.open(fp, 'w', encoding='utf-8', newline='\n').write(s)

    print('已写入：TRAITS %d / RANGE %d / TYPE_SPECIES %d'
          % (len(GT.TRAITS) + len(BATCH), len(RM.RANGE) + len(BATCH), len(TS.TYPE_SPECIES) + len(BATCH)))


if __name__ == '__main__':
    main()
