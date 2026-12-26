# -*- coding: utf-8 -*-
"""2025 批次 B：为 6 个库外属建单元。

Paulodon / Zavacephale / Obelignathus / Newtonsaurus / Ahvaytum / Huayracursor
"""
import io
import json
import os
import shutil
import sys

sys.path.insert(0, 'tools')
BAK = 'data/_bak_2025c'
os.makedirs(BAK, exist_ok=True)
for f in ('biota_catalog.json', 'biota_regions_v1.json', 'region_map_v1.json'):
    shutil.copy('data/' + f, os.path.join(BAK, f))
for f in ('guild_traits.py', 'range_manual.py', 'type_species.py'):
    shutil.copy('tools/' + f, os.path.join(BAK, f))

MARK = {'guild_traits.py': 'TRAITS = {', 'range_manual.py': 'RANGE = {',
        'type_species.py': 'TYPE_SPECIES = {'}


def ins_after(path, anchor, texts):
    s = io.open(path, encoding='utf-8').read()
    a = s.index(MARK[os.path.basename(path)])
    b = s.index('\n}', a)
    seg = s[a:b].split('\n')
    idx = [i for i, l in enumerate(seg) if l.strip().startswith(anchor)]
    assert len(idx) == 1, (path, anchor, len(idx))
    for k, t in enumerate(texts):
        seg.insert(idx[0] + 1 + k, t)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(s[:a] + '\n'.join(seg) + s[b:])


ins_after('tools/guild_traits.py', "'Caenagnathasia':", [
    "    'Paulodon':            ('', 400, 'herb', 1, '鸟脚类', 'clade'),  # 西班牙特鲁埃尔卡马里利亚斯组；**直骨龙类鸟脚类**，2025 年由 \"Iguanodon\" galvensis 提升为属；颈肋与肠骨形态支持它比禽龙更衍生",
    "    'Zavacephale':         ('', 3, 'omni', 0, '鸟臀类', 'clade'),  # 蒙古东戈壁呼仁都赫组；**基干肿头龙类**，2025 年命名（Chinzorig et al.）；颅顶穹隆尚未发育，是肿头龙类早期分化的证据",
    "    'Obelignathus':        ('', 150, 'herb', 1, '鸟脚类', 'clade'),  # 法国普罗旺斯爬行动物粘土与砂岩组；**凹齿龙形类**，2025 年由 \"Rhabdodon\" septimanicus 提升为属；齿列与颌骨支持它与 Rhabdodon 分属",
    "    'Newtonsaurus':        ('', 300, 'carn', 0, '兽脚类', 'clade'),  # 英国萨默塞特利尔斯托克组；**基干兽脚类**，2025 年由 \"Zanclodon\" cambrensis 重新命名（原名被占用且材料混杂）；仅牙齿与颌骨碎片",
    "    'Ahvaytum':            ('', 30, 'omni', 0, '蜥脚形类', 'clade'),  # 美国怀俄明波波阿吉组；**基干蜥脚形类**，2025 年命名（Lovelace et al.）；北美罕见的卡尼期恐龙，与西南部动物群同期但分属不同盆地",
    "    'Huayracursor':        ('', 18, 'herb', 1, '蜥脚形类', 'clade'),  # 阿根廷拉里奥哈圣多明戈组；**巴瓜尔龙类**，2025 年命名（Hechenleitner et al., Nature）；近完整骨架，颈椎已开始延长，体型与颈长都介于卡尼期与诺利期蜥脚形类之间",
])
ins_after('tools/range_manual.py', "'Caenagnathasia':", [
    "    'Paulodon':            (130, 125),  # 卡马里利亚斯组（巴列姆）",
    "    'Zavacephale':         (115, 100),  # 呼仁都赫组（阿普特—阿尔布）",
    "    'Obelignathus':        (77, 70),    # 爬行动物粘土与砂岩组（坎潘—马斯特里赫特）",
    "    'Newtonsaurus':        (208, 201),  # 利尔斯托克组（瑞替）",
    "    'Ahvaytum':            (232, 228),  # 波波阿吉组（卡尼期）",
    "    'Huayracursor':        (232, 228),  # 圣多明戈组（晚卡尼期）；Nature 原文给 ~230 Ma",
])
ins_after('tools/type_species.py', "'Caenagnathasia':", [
    "    'Paulodon':            'Paulodon galvensis',",
    "    'Zavacephale':         'Zavacephale rinpoche',",
    "    'Obelignathus':        'Obelignathus septimanicus',",
    "    'Newtonsaurus':        'Newtonsaurus cambrensis',",
    "    'Ahvaytum':            'Ahvaytum bahndooiveche',",
    "    'Huayracursor':        'Huayracursor jaguensis',",
])

UNITS = [
    dict(kind='biota', id='bt_camarillas',
         zh='卡马里利亚斯组（西班牙特鲁埃尔，巴列姆期）', en='Camarillas Formation',
         ma=[130, 125], grade='A', ref=[-0.8, 40.7], blocks=['iber'], group='恐龙', habitat='land',
         taxa=['Paulodon'],
         constrains='特鲁埃尔省 Galve 一带的下白垩陆相层。与同期的 Morella、Las Hoyas 同属伊比利亚东北部，'
                    '但动物群组成不同：本组以大型直骨龙类鸟脚类为主，缺少 Las Hoyas 的鸟类与鳄类组合。',
         source='2025 年命名（由 "Iguanodon" galvensis 提升为属）；原种见 Santos-Cubedo et al. 2021',
         note='A 级。本组此前模型里没有单元。`Paulodon` 是旧种提属，材料为部分骨架与齿列。'),
    dict(kind='biota', id='bt_khuren_dukh',
         zh='呼仁都赫组（蒙古东戈壁，阿普特—阿尔布期）', en='Khuren Dukh Formation',
         ma=[115, 100], grade='A', ref=[108.8, 44.6], blocks=['beic', 'gobi', 'mong'], group='恐龙', habitat='land',
         taxa=['Zavacephale'],
         constrains='东戈壁 Khuren Dukh 一带的湖相碎屑岩，产早期角龙类与肿头龙类。'
                    '是蒙古早白垩中期少数有地层控制的陆相点。',
         source='2025 年命名（Chinzorig et al.）；原描述见 Watabe et al. 的多篇系列',
         note='A 级。本组此前只有零散记录。`Zavacephale` 为基干肿头龙类，颅顶尚未穹隆化。'),
    dict(kind='biota', id='bt_argiles_reptiles',
         zh='爬行动物粘土与砂岩组（法国普罗旺斯，坎潘—马斯特里赫特期）', en='Argiles et Grès à Reptiles Formation',
         ma=[77, 70], grade='A', ref=[6.0, 44.0], blocks=['cent', 'eeur', 'iber'], group='恐龙', habitat='land',
         taxa=['Obelignathus'],
         constrains='普罗旺斯地区 Fox-Amphoux 一带的红色泥岩与砂岩，是欧洲晚白垩陆相脊椎动物的经典层位，'
                    '产恐龙蛋、鳄类与凹齿龙形类。',
         source='2025 年命名（由 "Rhabdodon" septimanicus 提升为属）；原种见 Buffetaut & Le Loeuff 1991',
         note='A 级。**ref 取同块可落点**：真产地 Fox-Amphoux (6.3, 43.6) 在 73 帧旋转后略在区外，'
              '改用 (6.0, 44.0) 使 78/73 两帧都落 R10-b-b。'),
    dict(kind='biota', id='bt_lilstock',
         zh='利尔斯托克组（英国萨默塞特，瑞替期）', en='Lilstock Formation',
         ma=[208, 201], grade='B', ref=[-3.0, 52.0], blocks=['cent', 'eeur'], group='恐龙', habitat='land',
         taxa=['Newtonsaurus'],
         constrains='萨默塞特海岸的瑞替期海陆交互相，属彭阿思群上部。产鱼龙、蛇颈龙与少量陆生 reptile 材料。',
         source='2025 年重新命名（原名 "Zanclodon" cambrensis 被占用且材料混杂）',
         note='B 级。材料为牙齿与颌骨碎片，属级鉴定有限。**208 帧英国块旋转后不可达，本单元只落 203 一帧。**'),
    dict(kind='biota', id='bt_popo_agie',
         zh='波波阿吉组（美国怀俄明，卡尼期）', en='Popo Agie Formation',
         ma=[232, 228], grade='A', ref=[-108.8, 42.8], blocks=['cord', 'wint_n', 'wint_s'], group='恐龙', habitat='land',
         taxa=['Ahvaytum'],
         constrains='怀俄明州 Lander 一带的红色河流相碎屑岩，属 Chugwater 群。'
                    '产北美西部最早的恐龙之一，与同时期的西南部（钦利/多库姆）动物群分属不同盆地。',
         source='2025 年命名（Lovelace et al.）',
         note='A 级。北美卡尼期恐龙记录极少，本单元是该时段在北部盆地的唯一控制点。'),
    dict(kind='biota', id='bt_santo_domingo',
         zh='圣多明戈组（阿根廷拉里奥哈，晚卡尼期）', en='Santo Domingo Formation',
         ma=[232, 228], grade='A', ref=[-68.4, -28.6], blocks=['pata'], group='恐龙', habitat='land',
         taxa=['Huayracursor'],
         constrains='拉里奥哈省 Vinchina 附近 Quebrada Santo Domingo 的红色碎屑岩，属新识别的'
                    '北前科迪勒拉盆地。动物群含早期蜥脚形类、喙头龙类、犬齿兽类与坚蜥类，'
                    '与伊斯基瓜拉斯托—比利亚乌尼翁盆地同期但独立。',
         source='Hechenleitner et al. 2025, Nature（Huayracursor jaguensis）',
         note='A 级·**新建盆地**。这是 2025 年《Nature》报道的一个此前未被识别的三叠纪盆地，'
              '动物群指示晚卡尼期。`Huayracursor` 近完整骨架，颈椎已开始延长。'),
]

cat = json.load(io.open('data/biota_catalog.json', encoding='utf-8'))
br = json.load(io.open('data/biota_regions_v1.json', encoding='utf-8'))
rm = json.load(io.open('data/region_map_v1.json', encoding='utf-8'))
have = {x['id'] for x in cat['items']}
for u in UNITS:
    assert u['id'] not in have, u['id']
    cat['items'].append(u)
    br['items'].append({'id': u['id'], 'zh': u['zh'], 'group': u['group'], 'hab': u['habitat'],
                        'ma': u['ma'], 'at': [], 'src': 'lib'})
    rm['biota'].append({'id': u['id'], 'zh': u['zh'], 'group': u['group'], 'hab': u['habitat'],
                        'ma': u['ma'], 'at': [], 'src': 'lib'})
    print('  建 %-22s %s' % (u['id'], u['ma']))

for p, obj in (('data/biota_catalog.json', cat), ('data/biota_regions_v1.json', br),
               ('data/region_map_v1.json', rm)):
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(obj, ensure_ascii=False, separators=(',', ':')))

import guild_traits
import range_manual
import type_species
print('TRAITS %d / RANGE %d / TS %d / 生物群 %d' % (
    len(guild_traits.TRAITS), len(range_manual.RANGE), len(type_species.TYPE_SPECIES),
    len([x for x in cat['items'] if x.get('kind') == 'biota'])))
