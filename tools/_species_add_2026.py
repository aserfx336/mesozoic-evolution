# -*- coding: utf-8 -*-
"""2026-11 物种扩充：蜥脚形亚目 + 鸟臀目 + 兽脚类。

设计原则（与全项目一致）：
1. 只收**有明确产地组 + 可查年代**的属，不凭印象塞人。
2. 体重取成年个体均值（Benson et al. 2014 / Campione & Evans 2012 口径），
   两有效数字；巨型蜥脚类因估计区间宽，取区间中值。
3. 行会按**证据**判，不按分类：镰刀龙类/似鸟龙类是杂食或植食，
   北票龙按胃内容物与齿列判植食。
4. ECONICHE 只在有直接证据或强类群推断时写：
   - 掘奔龙 Oryctodromeus：带骨架的洞穴（Varricchio et al. 2007）
   - 寐龙 Mei：成群睡姿埋藏（Xu & Norell 2004）→ 不写夜行
   - 奇翼龙 Yi：皮膜翼 + 棒状腕骨（Xu et al. 2015）
   - 胁空鸟龙 Rahonavis：树栖（反转拇趾 + 弯曲脚爪），飞行能力仍有争议 → 只写树栖
   - 似鳄龙 Suchomimus：棘龙科，半水生（类群推断）
   - 伤齿龙 Troodon：巩膜环/听泡支持夜行（类群推断，与鸟面龙同档）
5. 沉龙 Lurdusaurus 的「河马式半水生」是 Holtz 的推测，2023 年后肢分析
   反而支持重力型四足陆生 → **不写 aquatic**，在 note 里注明。

用法：python tools/_species_add_2026.py   （幂等，可重复跑）
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAITS_PY = os.path.join(ROOT, 'tools', 'guild_traits.py')
CAT = os.path.join(ROOT, 'data', 'biota_catalog.json')
LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')

MARK = '# ── 2026-11 扩充物种'

# ── 1. 新物种性状 ──────────────────────────────────────────────
# (name, zh, mass_kg, guild, browse, clade, conf, group_note)
# group_note 只用于 GROUP_SIZE，None = 用类群默认
NEW_TRAITS = [
    # ══ 蜥脚形亚目（基干 + 蜥脚类）══════════════════════════════
    # 三叠纪基干
    ('Chromogisaurus', '克罗莫龙', 50, 'herb', 0, '蜥脚形类', 'species', None),
    ('Panphagia', '泛食龙', 3, 'omni', 0, '蜥脚形类', 'species', None),
    ('Guaibasaurus', '瓜伊巴龙', 60, 'herb', 0, '蜥脚形类', 'species', None),
    ('Unaysaurus', '乌纳伊龙', 70, 'herb', 1, '蜥脚形类', 'species', None),
    # 晚三叠—早侏罗
    ('Melanorosaurus', '黑水龙', 1300, 'herb', 1, '蜥脚形类', 'species', None),
    ('Ruehleia', '吕勒龙', 400, 'herb', 1, '蜥脚形类', 'species', None),
    ('Sarahsaurus', '莎拉龙', 90, 'herb', 1, '蜥脚形类', 'species', None),
    ('Yunnanosaurus', '云南龙', 300, 'herb', 1, '蜥脚形类', 'species', None),
    ('Jingshanosaurus', '金山龙', 2500, 'herb', 1, '蜥脚形类', 'species', None),
    ('Glacialisaurus', '冰河龙', 5000, 'herb', 1, '蜥脚形类', 'species', None),
    # 早—中侏罗蜥脚类
    ('Barapasaurus', '巨脚龙', 7000, 'herb', 2, '蜥脚类', 'species', (6, 'bed')),
    ('Mamenchisaurus', '马门溪龙', 20000, 'herb', 2, '蜥脚类', 'species', None),
    ('Cedarosaurus', '雪松龙', 10000, 'herb', 2, '蜥脚类', 'species', None),
    # 晚侏罗
    ('Barosaurus', '重龙', 15000, 'herb', 2, '蜥脚类', 'species', (5, 'infer')),
    ('Supersaurus', '超龙', 35000, 'herb', 1, '蜥脚类', 'species', (5, 'infer')),
    ('Haplocanthosaurus', '简棘龙', 12000, 'herb', 0, '蜥脚类', 'species', (5, 'infer')),
    ('Dicraeosaurus', '叉龙', 12000, 'herb', 1, '蜥脚类', 'species', None),
    ('Janenschia', '詹氏龙', 20000, 'herb', 0, '蜥脚类', 'species', None),
    ('Tornieria', '托氏龙', 15000, 'herb', 2, '蜥脚类', 'species', None),
    # 白垩纪
    ('Nigersaurus', '尼日尔龙', 4000, 'herb', 0, '蜥脚类', 'species', None),
    ('Patagotitan', '巴塔哥巨龙', 55000, 'herb', 2, '蜥脚类', 'species', (6, 'infer')),
    ('Futalognkosaurus', '富塔隆柯龙', 38000, 'herb', 2, '蜥脚类', 'species', None),
    ('Paralititan', '潮汐龙', 40000, 'herb', 2, '蜥脚类', 'species', None),
    ('Opisthocoelicaudia', '后凹尾龙', 15000, 'herb', 2, '蜥脚类', 'species', None),
    ('Nemegtosaurus', '纳摩盖吐龙', 12000, 'herb', 1, '蜥脚类', 'species', None),
    ('Neuquensaurus', '内乌肯龙', 7000, 'herb', 1, '蜥脚类', 'species', None),
    ('Bonitasaura', '博妮塔龙', 10000, 'herb', 0, '蜥脚类', 'species', None),
    ('Alamosaurus', '阿拉摩龙', 30000, 'herb', 1, '蜥脚类', 'species', None),
    ('Wintonotitan', '温顿龙', 15000, 'herb', 1, '蜥脚类', 'species', None),

    # ══ 鸟臀目 ═════════════════════════════════════════════════
    # 基干鸟臀类
    ('Heterodontosaurus', '异齿龙', 3, 'herb', 0, '鸟臀类', 'species', None),
    ('Lesothosaurus', '莱索托龙', 5, 'herb', 0, '鸟臀类', 'species', None),
    ('Eocursor', '黎明龙', 1, 'herb', 0, '鸟臀类', 'species', None),
    ('Scelidosaurus', '腿龙', 300, 'herb', 0, '鸟臀类', 'species', None),
    ('Scutellosaurus', '小盾龙', 15, 'herb', 0, '鸟臀类', 'species', None),
    # 剑龙类
    ('Huayangosaurus', '华阳龙', 2500, 'herb', 0, '剑龙类', 'species', None),
    ('Tuojiangosaurus', '沱江龙', 3500, 'herb', 0, '剑龙类', 'species', None),
    ('Miragaia', '米拉加亚龙', 2000, 'herb', 0, '剑龙类', 'species', None),
    ('Dacentrurus', '锐龙', 5000, 'herb', 0, '剑龙类', 'species', None),
    # 甲龙类
    ('Liaoningosaurus', '辽宁龙', 3, 'herb', 0, '甲龙类', 'species', None),
    ('Tarchia', '多智龙', 3000, 'herb', 0, '甲龙类', 'species', None),
    ('Euoplocephalus', '包头龙', 3500, 'herb', 0, '甲龙类', 'species', None),
    ('Edmontonia', '埃德蒙顿甲龙', 3000, 'herb', 0, '甲龙类', 'species', None),
    # 角龙类
    ('Yinlong', '隐龙', 15, 'herb', 0, '角龙类', 'species', None),
    ('Bagaceratops', '弱角龙', 20, 'herb', 0, '角龙类', 'species', None),
    ('Leptoceratops', '纤角龙', 100, 'herb', 0, '角龙类', 'species', None),
    ('Pentaceratops', '五角龙', 5000, 'herb', 0, '角龙类', 'species', None),
    ('Styracosaurus', '戟龙', 4000, 'herb', 0, '角龙类', 'species', (150, 'bed')),
    # 鸟脚类
    ('Ouranosaurus', '豪勇龙', 2500, 'herb', 2, '鸟脚类', 'species', None),
    ('Lurdusaurus', '沉龙', 5500, 'herb', 2, '鸟脚类', 'species', None),
    ('Camptosaurus', '弯龙', 1000, 'herb', 1, '鸟脚类', 'species', None),
    ('Dryosaurus', '橡树龙', 80, 'herb', 0, '鸟脚类', 'species', None),
    ('Mantellisaurus', '曼特尔龙', 1500, 'herb', 1, '鸟脚类', 'species', None),
    ('Jinzhousaurus', '锦州龙', 1000, 'herb', 1, '鸟脚类', 'species', None),
    ('Brachylophosaurus', '短冠龙', 3000, 'herb', 1, '鸟脚类', 'species', None),
    ('Prosaurolophus', '原栉龙', 2000, 'herb', 1, '鸟脚类', 'species', None),
    ('Parasaurolophus', '副栉龙', 3000, 'herb', 2, '鸟脚类', 'species', None),
    ('Hypacrosaurus', '亚冠龙', 4000, 'herb', 1, '鸟脚类', 'species', None),
    ('Telmatosaurus', '沼泽龙', 600, 'herb', 1, '鸟脚类', 'species', (10, 'infer')),
    ('Thescelosaurus', '奇异龙', 300, 'herb', 0, '鸟脚类', 'species', None),
    ('Orodromeus', '山奔龙', 20, 'herb', 0, '鸟脚类', 'species', (20, 'bed')),
    ('Oryctodromeus', '掘奔龙', 30, 'herb', 0, '鸟脚类', 'species', (3, 'bed')),
    ('Qantassaurus', '坎塔斯龙', 15, 'herb', 0, '鸟脚类', 'species', None),

    # ══ 兽脚类 ═════════════════════════════════════════════════
    ('Eodromaeus', '曙奔龙', 5, 'carn', 0, '兽脚类', 'species', None),
    ('Liliensternus', '理理恩龙', 200, 'carn', 0, '兽脚类', 'species', None),
    ('Sinraptor', '中国盗龙', 1500, 'carn', 0, '兽脚类', 'species', None),
    ('Acrocanthosaurus', '高棘龙', 5000, 'carn', 0, '兽脚类', 'species', None),
    ('Suchomimus', '似鳄龙', 2500, 'pisc', 0, '兽脚类', 'species', None),
    ('Kryptops', '隐面龙', 200, 'carn', 0, '兽脚类', 'species', None),
    ('Deltadromeus', '三角洲奔龙', 1000, 'carn', 0, '兽脚类', 'species', None),
    ('Bahariasaurus', '巴哈里亚龙', 4000, 'carn', 0, '兽脚类', 'species', None),
    ('Siamotyrannus', '暹罗暴龙', 1000, 'carn', 0, '兽脚类', 'species', None),
    ('Kinnareemimus', '金娜丽鸟龙', 100, 'omni', 0, '兽脚类', 'species', None),
    ('Fukuivenator', '福井猎龙', 25, 'carn', 0, '兽脚类', 'species', None),
    ('Dilong', '帝龙', 7, 'carn', 0, '兽脚类', 'species', None),
    ('Beipiaosaurus', '北票龙', 35, 'herb', 1, '兽脚类', 'species', (3, 'infer')),
    ('Mei', '寐龙', 1, 'carn', 0, '兽脚类', 'species', None),
    ('Sinornithosaurus', '中国鸟龙', 3, 'carn', 0, '兽脚类', 'species', None),
    ('Yi', '奇翼龙', 0.38, 'carn', 0, '兽脚类', 'species', None),
    ('Alioramus', '阿利奥拉龙', 500, 'carn', 0, '兽脚类', 'species', None),
    ('Conchoraptor', '康可盗龙', 18, 'omni', 0, '兽脚类', 'species', None),
    ('Byronosaurus', '拜伦龙', 5, 'carn', 0, '兽脚类', 'species', None),
    ('Masiakasaurus', '玛西亚卡龙', 20, 'carn', 0, '兽脚类', 'species', None),
    ('Rahonavis', '胁空鸟龙', 1, 'carn', 0, '兽脚类', 'species', None),
    ('Unenlagia', '半鸟龙', 50, 'carn', 0, '兽脚类', 'species', None),
    ('Austroraptor', '南方盗龙', 300, 'carn', 0, '兽脚类', 'species', None),
    ('Dromaeosaurus', '驰龙', 20, 'carn', 0, '兽脚类', 'species', None),
    ('Saurornitholestes', '蜥鸟盗龙', 12, 'carn', 0, '兽脚类', 'species', None),
    ('Ornithomimus', '似鸟龙', 170, 'omni', 0, '兽脚类', 'species', (10, 'infer')),
    ('Ornitholestes', '嗜鸟龙', 15, 'carn', 0, '兽脚类', 'species', None),
]

# ── 2. 特殊生态位（只写有证据的）────────────────────────────────
NEW_ECONICHE = {
    # 穴居：掘奔龙是唯一有「带骨架洞穴」实证的非鸟恐龙
    'Oryctodromeus': {'burrow'},
    # 树栖 / 滑翔
    'Rahonavis': {'arboreal'},          # 反转拇趾 + 弯曲脚爪；飞行能力仍争议
    'Yi': {'arboreal', 'volant'},       # 皮膜翼 + 棒状腕骨
    'Microraptor': None,                # 已有，占位说明不覆盖
    # 半水生：棘龙科类群推断
    'Suchomimus': {'aquatic'},
    # 夜行：伤齿龙巩膜环小、听泡发达，与鸟面龙同档
    'Troodon': {'nocturnal'},
    'Mei': None,
}
NEW_ECONICHE = {k: v for k, v in NEW_ECONICHE.items() if v}

# ── 3. 生物群补种：往已有条目里加 taxa ──────────────────────────
PATCH = {
    'bt_ischigualasto':   ['Eodromaeus', 'Chromogisaurus', 'Panphagia'],
    'bt_trossingen':      ['Liliensternus', 'Ruehleia'],
    'bt_kayenta':         ['Sarahsaurus', 'Scutellosaurus'],
    'bt_mount_kirkpatrick': ['Glacialisaurus'],
    'bt_lufeng':          ['Yunnanosaurus', 'Jingshanosaurus'],
    'bt_kota':            ['Barapasaurus'],
    'bt_cerro_barcino':   ['Patagotitan'],
    'bt_shishugou':       ['Sinraptor', 'Yinlong'],
    'bt_hateg':           ['Telmatosaurus'],
    'bt_eumeralla':       ['Qantassaurus'],
    'bt_shaximiao':       ['Huayangosaurus'],
    'bt_morrison_dino':   ['Barosaurus', 'Supersaurus', 'Haplocanthosaurus',
                           'Camptosaurus', 'Dryosaurus', 'Torvosaurus', 'Ornitholestes'],
    'bt_tendaguru_dino':  ['Dicraeosaurus', 'Janenschia', 'Tornieria'],
    'bt_lourinha':        ['Miragaia', 'Dacentrurus'],
    'bt_yixian':          ['Liaoningosaurus', 'Jinzhousaurus', 'Dilong',
                           'Beipiaosaurus', 'Mei', 'Sinornithosaurus'],
    'bt_yanliao':         ['Yi'],
    'bt_cedar_mountain':  ['Cedarosaurus'],
    'bt_nemegt':          ['Opisthocoelicaudia', 'Nemegtosaurus', 'Alioramus'],
    'bt_djadochta':       ['Byronosaurus'],
    'bt_maevarano':       ['Masiakasaurus', 'Rahonavis'],
    'bt_dinosaur_park':   ['Euoplocephalus', 'Prosaurolophus', 'Styracosaurus',
                           'Dromaeosaurus', 'Saurornitholestes'],
    'bt_horseshoe_canyon': ['Edmontonia', 'Hypacrosaurus'],
    'bt_two_medicine':    ['Orodromeus'],
    'bt_kemkem':          ['Deltadromeus'],
    'bt_bahariya_dino':   ['Paralititan', 'Bahariasaurus'],
    'bt_tetori':          ['Fukuivenator'],
    'bt_phu_kradung':     ['Siamotyrannus', 'Kinnareemimus'],
    'bt_cloverly':        ['Acrocanthosaurus'],
    'bt_winton_dino':     ['Wintonotitan'],
}

# ── 4. 新生物群条目 ────────────────────────────────────────────
# id, zh, en, ma[lo,hi], block, ref(lon,lat), group, taxa, source, note
NEW_BIOTA = [
    ('bt_caturrita', '卡图里塔组（巴西南部，晚三叠）', 'Caturrita Formation',
     [225, 216], 'para', [-53.5, -29.7], '恐龙',
     ['Guaibasaurus', 'Unaysaurus'],
     'Bonaparte et al. 1999（Guaibasaurus）；Leal et al. 2004（Unaysaurus tolentinoi）',
     'B 级。巴西南里奥格兰德州卡图里塔组，与圣玛丽亚组上下叠置，时代为诺利期。'
     '瓜伊巴龙是基干蜥脚形类，乌纳伊龙是早期板龙类。'),

    ('bt_clarens', '克拉伦斯组（南非，早侏罗）', 'Clarens Formation',
     [200, 190], 'karoo', [28.5, -30.5], '恐龙',
     ['Heterodontosaurus', 'Lesothosaurus'],
     'Crompton & Charig 1962（Heterodontosaurus）；Thulborn 1970（Lesothosaurus）',
     'A 级。卡鲁盆地克拉伦斯组（埃略特组上部）以风成砂岩为主，'
     '产异齿龙、莱索托龙等小型鸟臀类——鸟臀目早期分化的关键窗口。'),

    ('bt_upper_elliot', '上艾略特组（南非，晚三叠—早侏罗）', 'Upper Elliot Formation',
     [215, 200], 'karoo', [27.8, -30.2], '恐龙',
     ['Melanorosaurus', 'Eocursor'],
     'Haughton 1924（Melanorosaurus）；Butler et al. 2007（Eocursor parvus）',
     'A 级。上艾略特组产黑水龙（大型基干蜥脚形类）与黎明龙（最早的确切鸟臀类之一），'
     '是「蜥脚形类大型化」与「鸟臀目起源」两条线交汇的层位。'),

    ('bt_charmouth', '查茅斯组（英国，早侏罗）', 'Charmouth Mudstone Formation',
     [199, 190], 'cent', [-2.9, 50.7], '恐龙',
     ['Scelidosaurus'],
     'Owen 1861（Scelidosaurus harrisonii）；Norman 2020, J. Vert. Paleontol.（形态学专著）',
     'A 级。多塞特郡查茅斯海岸的查茅斯泥岩组产多具完整腿龙骨架，'
     '是甲龙类早期形态（四足、皮内成骨、无尾锤）最完整的证据。'),

    ('bt_shangshaximiao', '上沙溪庙组（四川自贡，中侏罗）', 'Upper Shaximiao Formation',
     [161, 155], 'sich', [104.8, 29.4], '恐龙',
     ['Mamenchisaurus', 'Tuojiangosaurus'],
     'Young 1954（Mamenchisaurus）；Dong et al. 1977（Tuojiangosaurus）',
     'A 级。自贡大山铺—伍家坝一带上沙溪庙组，马门溪龙以 19 节颈椎、'
     '颈长近体长一半著称；沱江龙是同层位的剑龙类。'),

    ('bt_vectis', '韦克蒂斯组（英国怀特岛，早白垩）', 'Vectis Formation',
     [130, 125], 'cent', [-1.3, 50.6], '恐龙',
     ['Mantellisaurus'],
     'Huttley et al. 2007（Mantellisaurus atherfieldensis 修订）',
     'B 级。怀特岛韦克蒂斯组（威尔登群上部）产曼特尔龙，'
     '是禽龙类与鸭嘴龙类之间的过渡形态。'),

    ('bt_elrhaz', '埃拉兹组（尼日尔，早白垩）', 'Elrhaz Formation',
     [115, 110], 'sahe', [9.5, 16.8], '恐龙',
     ['Nigersaurus', 'Ouranosaurus', 'Lurdusaurus', 'Suchomimus', 'Kryptops'],
     'Sereno et al. 1999, Science 286: 1342–1347（Nigersaurus、Suchomimus 等）；'
     'Taquet & Russell 1999（Lurdusaurus、Ouranosaurus）',
     'A 级。尼日尔泰内雷沙漠 Gadoufaoua 的埃拉兹组（阿普特期），'
     '是「非洲早白垩河泛平原动物群」最完整的一处：尼日尔龙 500 多颗牙的齿列、'
     '豪勇龙背帆、似鳄龙半水生、沉龙的重型四足体型同层共存。'),

    ('bt_blackleaf', '布莱克利夫组（美国蒙大拿，晚白垩）', 'Blackleaf Formation',
     [95, 90], 'wint_n', [-112.5, 45.5], '恐龙',
     ['Oryctodromeus'],
     'Varricchio et al. 2007, Proc. R. Soc. B 274: 1361–1368（掘奔龙洞穴与骨架）',
     'A 级。蒙大拿西南部布莱克利夫组（森诺曼期）发现填充砂岩的洞穴，'
     '内有成年个体与两只幼体骨架——目前唯一有实证的穴居非鸟恐龙。'),

    ('bt_baruungoyot', '巴伦戈约特组（蒙古，晚白垩）', 'Baruungoyot Formation',
     [75, 71], 'mong', [101.0, 43.5], '恐龙',
     ['Tarchia', 'Bagaceratops', 'Conchoraptor'],
     'Maryańska 1977（Tarchia）；Maryańska & Osmólska 1975（Bagaceratops、Conchoraptor）',
     'A 级。蒙古南戈壁巴伦戈约特组（坎潘期），以干旱沙丘环境下的'
     '多智龙、弱角龙、康可盗龙组合为特征，与下伏扎多赫塔组动物群明显不同。'),

    ('bt_judith_river', '朱迪思河组（美国蒙大拿，晚白垩）', 'Judith River Formation',
     [78, 76], 'wint_n', [-109.5, 47.5], '恐龙',
     ['Brachylophosaurus'],
     'Horner 1988（Brachylophosaurus）；Fowler 2017（骨床埋藏学）',
     'A 级。蒙大拿中部的朱迪思河组（坎潘期中期）产短冠龙多个体骨床，'
     '是鸭嘴龙类群居与迁徙的直接证据。'),

    ('bt_kirtland', '柯特兰组（美国新墨西哥，晚白垩）', 'Kirtland Formation',
     [75, 73], 'wint_s', [-108.0, 36.0], '恐龙',
     ['Pentaceratops', 'Parasaurolophus'],
     'Osborn 1923（Pentaceratops）；Wiman 1931（Parasaurolophus tubicen）',
     'A 级。圣胡安盆地柯特兰组（坎潘期晚期），'
     '五角龙与副栉龙代表北美南部特有的角龙—鸭嘴龙组合。'),

    ('bt_scollard', '斯科拉德组（加拿大艾伯塔，最晚白垩）', 'Scollard Formation',
     [70, 68], 'wint_n', [-113.0, 51.5], '恐龙',
     ['Leptoceratops', 'Thescelosaurus', 'Ornithomimus'],
     'Sternberg 1951（Leptoceratops）；Gilmore 1913（Thescelosaurus）；'
     'Marsh 1890（Ornithomimus）',
     'A 级。艾伯塔省斯科拉德组（马斯特里赫特期）与地狱溪组为同期异相，'
     '产纤角龙、奇异龙、似鸟龙——K-Pg 前北美西部的小型恐龙组合。'),

    ('bt_lance', '兰斯组（美国怀俄明，最晚白垩）', 'Lance Formation',
     [69, 66], 'wint_n', [-106.5, 43.0], '恐龙',
     ['Triceratops', 'Edmontosaurus', 'Leptoceratops'],
     'Hatcher et al. 1907（Lance 组脊椎动物群）；Horner et al. 2011（地狱溪—兰斯对比）',
     'A 级。怀俄明州兰斯组与蒙大拿地狱溪组为同一河流系统的上下游，'
     '动物群高度一致，作为「北美最晚白垩」的南侧代表。'),

    ('bt_ojo_alamo', '奥霍阿拉莫组（美国新墨西哥，最晚白垩）', 'Ojo Alamo Formation',
     [70, 66], 'wint_s', [-108.5, 36.5], '恐龙',
     ['Alamosaurus'],
     'Gilmore 1922（Alamosaurus sanjuanensis）；Fowler & Sullivan 2011（体型重估）',
     'A 级。圣胡安盆地奥霍阿拉莫组产阿拉摩龙——北美最晚白垩唯一的泰坦龙类，'
     '说明 70 Ma 前后南美泰坦龙类经中美地峡扩散到了北美。'),

    ('bt_portezuelo', '波特苏埃洛组（阿根廷内乌肯，晚白垩）', 'Portezuelo Formation',
     [94, 92], 'pata', [-69.5, -38.0], '恐龙',
     ['Futalognkosaurus', 'Unenlagia'],
     'Calvo et al. 2007（Futalognkosaurus）；Novas & Puerta 1997（Unenlagia）',
     'A 级。内乌肯盆地波特苏埃洛组（土伦—科尼亚克期），'
     '富塔隆柯龙与半鸟龙同层——南美巨型泰坦龙类与驰龙类近缘支系的共同证据。'),

    ('bt_allen', '阿伦组（阿根廷里奥内格罗，晚白垩）', 'Allen Formation',
     [86, 80], 'pata', [-67.5, -39.0], '恐龙',
     ['Neuquensaurus', 'Bonitasaura', 'Austroraptor'],
     'Lydekker 1893（Neuquensaurus）；Apesteguía 2004（Bonitasaura）；'
     'Novas et al. 2009（Austroraptor）',
     'A 级。内乌肯盆地阿伦组（坎潘期），以内乌肯龙、博妮塔龙等小型化泰坦龙类'
     '和南方盗龙为特征，代表冈瓦纳南部晚白垩的岛屿化/小型化趋势。'),
]


def fmt_traits(rows):
    out = ['', '    %s ──────────────────────────────────' % MARK]
    last = None
    for name, zh, m, g, b, clade, conf, _gs in rows:
        if clade != last:
            out.append('    #   %s' % clade)
            last = clade
        key = "'%s':" % name
        line = '    %-26s (%-8s %8s, %-7s %d, %-6s %s),' % (
            key, "'%s'," % zh, m, "'%s'," % g, b, "'%s'," % clade, "'%s'" % conf)
        out.append(line)
    return '\n'.join(out) + '\n'


def patch_traits_py():
    src = io.open(TRAITS_PY, encoding='utf-8').read()
    # 幂等：先删掉上一次插入的块
    src = re.sub(r'\n    # ── 2026-11 扩充物种[\s\S]*?(?=\n\}\n\n# ── 科级)', '\n', src)
    block = fmt_traits(NEW_TRAITS)
    anchor = '\n}\n\n# ── 科级/类群级节点的真实存续期'
    assert anchor in src, 'TRAITS 结束锚点没找到'
    src = src.replace(anchor, '\n' + block + '}\n\n# ── 科级/类群级节点的真实存续期', 1)

    # ECONICHE 幂等插入
    src = re.sub(r'\n    # ── 2026-11 补充生态位[\s\S]*?(?=\n\}\n\n\ndef econiche)', '\n', src)
    eco_lines = ['', '    # ── 2026-11 补充生态位（只写有证据的）──────────────']
    for k, v in NEW_ECONICHE.items():
        eco_lines.append("    %-24s %s," % ("'%s':" % k, '{' + ', '.join("'%s'" % x for x in sorted(v)) + '}'))
    eco_block = '\n'.join(eco_lines) + '\n'
    anchor2 = '\n}\n\n\ndef econiche(name):'
    assert anchor2 in src, 'ECONICHE 结束锚点没找到'
    src = src.replace(anchor2, '\n' + eco_block + '}\n\n\ndef econiche(name):', 1)

    # GROUP_SIZE 幂等插入
    src = re.sub(r'\n    # ── 2026-11 群体规模[\s\S]*?(?=\n\}\n\n# 表里没列的按类群给默认值)', '\n', src)
    gs = [(n, g) for n, _, _, _, _, _, _, g in NEW_TRAITS if g]
    if gs:
        gs_lines = ['', '    # ── 2026-11 群体规模（有直接证据的）──────────────']
        for n, (cnt, ev) in gs:
            gs_lines.append("    %-24s (%d, '%s')," % ("'%s':" % n, cnt, ev))
        anchor3 = '\n}\n\n# 表里没列的按类群给默认值'
        assert anchor3 in src, 'GROUP_SIZE 结束锚点没找到'
        src = src.replace(anchor3, '\n' + '\n'.join(gs_lines) + anchor3, 1)

    io.open(TRAITS_PY, 'w', encoding='utf-8').write(src)
    print('[1] guild_traits.py 已更新：+%d 物种, +%d 生态位' % (len(NEW_TRAITS), len(NEW_ECONICHE)))


def patch_catalog():
    cat = json.load(io.open(CAT, encoding='utf-8'))
    by_id = {it['id']: it for it in cat['items']}

    # 4a. 已有条目补 taxa
    added = 0
    for bid, taxa in PATCH.items():
        if taxa is None:
            continue
        it = by_id.get(bid)
        if not it:
            print('    ! 缺条目', bid)
            continue
        cur = list(it.get('taxa') or [])
        for t in taxa:
            if t not in cur:
                cur.append(t)
                added += 1
        it['taxa'] = cur

    # 4b. 新条目
    newcnt = 0
    for (bid, zh, en, ma, block, ref, grp, taxa, src, note) in NEW_BIOTA:
        if bid in by_id:
            it = by_id[bid]
            it.update({'zh': zh, 'en': en, 'ma': ma, 'blocks': [block], 'ref': ref,
                       'group': grp, 'taxa': taxa, 'source': src, 'note': note,
                       'habitat': 'land', 'kind': 'biota', 'grade': 'A'})
        else:
            cat['items'].append({
                'kind': 'biota', 'id': bid, 'zh': zh, 'en': en, 'ma': ma,
                'grade': 'A', 'ref': ref, 'blocks': [block], 'group': grp,
                'habitat': 'land', 'taxa': taxa, 'constrains': note,
                'source': src, 'note': note, 'detail': [], 'err': None, 'obs': None,
            })
            newcnt += 1
    cat['count'] = len(cat['items'])
    json.dump(cat, io.open(CAT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('[2] biota_catalog.json：补种 %d 个 taxa，新建 %d 条目，共 %d 条'
          % (added, newcnt, len(cat['items'])))


def sync_lit():
    cat = json.load(io.open(CAT, encoding='utf-8'))
    cat_biota = {it['id']: it for it in cat['items'] if it['kind'] == 'biota'}
    lit = json.load(io.open(LIT, encoding='utf-8'))
    for it in lit['items']:
        if it.get('kind') != 'biota':
            continue
        c = cat_biota.get(it['id'])
        if not c:
            continue
        for f in ('taxa', 'ma', 'blocks', 'ref', 'habitat', 'group'):
            it[f] = c.get(f)
    have = {it['id'] for it in lit['items']}
    for bid, c in cat_biota.items():
        if bid not in have:
            lit['items'].append(c)
    lit['count'] = len(lit['items'])
    from collections import Counter
    lit['kinds'] = dict(Counter(it.get('kind') for it in lit['items']))
    json.dump(lit, io.open(LIT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    nb = sum(1 for it in lit['items'] if it.get('kind') == 'biota')
    print('[3] lit_db_v2.json 同步，biota 共 %d 条' % nb)
    return [it['id'] for it in lit['items'] if it.get('kind') == 'biota']


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    patch_traits_py()
    patch_catalog()
    lit_biota = sync_lit()
    print('[4] lit biota 顺序长度', len(lit_biota))


if __name__ == '__main__':
    main()
