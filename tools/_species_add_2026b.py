# -*- coding: utf-8 -*-
"""2026-11 扩充第二轮：翼龙目 / 中生代鳄形类 / 龟鳖类 / 离龙类 / 中生代哺乳类。

设计原则（与 _species_add_2026.py 一致）：
1. 只收**有明确产地组 + 可查年代**的属。每个属的产地、层位、年代写进
   NEW_BIOTA 的 note，能追到原始描述或权威修订。
2. 体重取成年个体均值，两位有效数字口径（Benson et al. 2014 的脊椎动物
   体重数据库 / Campione & Evans 2012 体积法 / 各属原始描述）。极小型
   哺乳类按牙齿-下颌线性尺寸外推，误差大，标 conf='analog'。
3. 行会按证据判，不按分类：
   - 窃蛋龙类之外的「杂食」也要谨慎：鳄形类的 Notosuchia 是异齿、叶形齿，
     Zanno & Makovicky 2011 之外还有 Ősi 2014 的磨痕分析支持植食。
   - 翼龙的「鱼食」不等于只吃鱼：Dsungaripterus 厚齿食贝，Pterodaustro
     滤食浮游甲壳类，都归 pisc（水生食物），因为模型只有五档行会。
4. ECONICHE 只在有直接证据或强类群推断时写：
   - 翼龙全部 volant（飞行，定义性特征）
   - 水生鳄 / 离龙 / 淡水龟 aquatic（半水生同样记 aquatic，模型只有这一档）
   - Haldanodon：Guimarota 的泥炭沼泽沉积 + 粗壮前肢，Martin 2005 主张
     半水生挖掘；记 burrow+aquatic
   - Akidolestes：鼹鼠式宽短前肢、肱骨特化（Li & Luo 2006）→ burrow
   - Fruitafossor：粗壮前肢 + 管状无釉齿（Luo & Wible 2005）→ burrow
   - Spinolestes：背部棘刺与皮内成骨，Martin et al. 2015 复原为地栖/掘穴
   - Henkelotherium：长尾、攀爬型跗骨与爪（Krebs 1991）→ arboreal
5. 夜行只给「小型食虫」这一组，依据是中生代哺乳类的夜行瓶颈假说
   （Gerkema et al. 2013, Proc R Soc B）与现生同类活动模式，属类群推断，
   不是化石直接证据——所以只标在 5–50 g 的食虫属上，不标给 Gobiconodon
   这类昼行捕食者。

用法：python tools/_species_add_2026b.py   （幂等，可重复跑）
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

MARK = '# ── 2026-11 扩充物种（非恐龙）'
MARK_ECO = '# ── 2026-11 补充生态位（非恐龙）'
MARK_GS = '# ── 2026-11 群体规模（非恐龙）'

# ── 1. 新物种性状 ──────────────────────────────────────────────
# (name, zh, mass_kg, guild, browse, clade, conf, group_note)
NEW_TRAITS = [
    # ══ 翼龙目 Pterosauria（18 属）══════════════════════════════
    # 晚三叠—早侏罗：最早的翼龙辐射
    ('Eudimorphodon', '真双型齿翼龙', 1, 'pisc', 0, '翼龙类', 'species', None),
    ('Dimorphodon', '双型齿翼龙', 2, 'carn', 0, '翼龙类', 'species', None),
    ('Dorygnathus', '矛颌翼龙', 2.5, 'pisc', 0, '翼龙类', 'species', None),
    ('Campylognathoides', '弯颌翼龙', 3, 'pisc', 0, '翼龙类', 'species', None),
    # 晚侏罗 Solnhofen
    ('Scaphognathus', '舟颌翼龙', 1, 'carn', 0, '翼龙类', 'species', None),
    ('Germanodactylus', '德国翼龙', 1, 'pisc', 0, '翼龙类', 'species', None),
    # 早白垩
    ('Pterodaustro', '南翼龙', 5, 'pisc', 0, '翼龙类', 'species', (40, 'bed')),
    ('Istiodactylus', '帆翼龙', 25, 'carn', 0, '翼龙类', 'species', None),
    ('Tropeognathus', '龙骨翼龙', 80, 'pisc', 0, '翼龙类', 'species', None),
    ('Dsungaripterus', '准噶尔翼龙', 20, 'pisc', 0, '翼龙类', 'species', None),
    ('Sinopterus', '中国翼龙', 2, 'herb', 1, '翼龙类', 'species', (20, 'bed')),
    ('Nemicolopterus', '隐居森林翼龙', 0.03, 'insect', 0, '翼龙类', 'species', None),
    # 晚白垩
    ('Nyctosaurus', '夜翼龙', 2, 'pisc', 0, '翼龙类', 'species', None),
    ('Pteranodon', '无齿翼龙', 25, 'pisc', 0, '翼龙类', 'species', (30, 'bed')),
    ('Azhdarcho', '阿兹达克翼龙', 50, 'carn', 0, '翼龙类', 'species', None),
    ('Zhejiangopterus', '浙江翼龙', 20, 'carn', 0, '翼龙类', 'species', None),
    ('Hatzegopteryx', '哈采格翼龙', 250, 'carn', 0, '翼龙类', 'species', None),
    ('Quetzalcoatlus', '风神翼龙', 200, 'carn', 0, '翼龙类', 'species', None),

    # ══ 中生代鳄形类 Crocodyliformes（27 属）════════════════════
    # 基干 / 陆生（Sphenosuchia + Protosuchia）
    ('Terrestrisuchus', '陆鳄', 3, 'carn', 0, '鳄形类', 'species', None),
    ('Hesperosuchus', '黄昏鳄', 5, 'carn', 0, '鳄形类', 'species', None),
    ('Sphenosuchus', '楔鳄', 10, 'carn', 0, '鳄形类', 'species', None),
    ('Orthosuchus', '直鳄', 3, 'carn', 0, '鳄形类', 'species', None),
    ('Protosuchus', '原鳄', 10, 'carn', 0, '鳄形类', 'species', None),
    ('Dibothrosuchus', '双孔鳄', 8, 'carn', 0, '鳄形类', 'species', None),
    # Notosuchia：异齿、陆生、多数植食或杂食
    # Notosuchus 记 herb：异齿、前颌尖齿 + 叶形颊齿，齿冠磨痕分析
    # （Ősi 2014）与植食模式一致；记 omni 会让模型按肉食通道给承载力。
    ('Notosuchus', '南方鳄', 20, 'herb', 0, '鳄形类', 'species', None),
    ('Simosuchus', '钝鼻鳄', 10, 'herb', 0, '鳄形类', 'species', None),
    ('Chimaerasuchus', '奇美拉鳄', 5, 'herb', 0, '鳄形类', 'species', None),
    ('Sphagesaurus', '噬蜥鳄', 10, 'herb', 0, '鳄形类', 'species', None),
    ('Armadillosuchus', '犰狳鳄', 30, 'omni', 0, '鳄形类', 'species', None),
    ('Kaprosuchus', '野猪鳄', 200, 'carn', 0, '鳄形类', 'species', None),
    ('Araripesuchus', '阿拉里佩鳄', 10, 'omni', 0, '鳄形类', 'species', None),
    ('Pakasuchus', '帕卡鳄', 2, 'omni', 0, '鳄形类', 'species', None),
    ('Theriosuchus', '兽鳄', 2, 'carn', 0, '鳄形类', 'species', None),
    ('Libycosuchus', '利比亚鳄', 20, 'carn', 0, '鳄形类', 'species', None),
    ('Neuquensuchus', '内乌肯鳄', 10, 'carn', 0, '鳄形类', 'species', None),
    # 半水生 / 淡水（Goniopholididae, Bernissartiidae, Pholidosauridae）
    ('Bernissartia', '贝尼萨尔鳄', 5, 'carn', 0, '鳄形类', 'species', None),
    ('Pholidosaurus', '鳞鳄', 150, 'pisc', 0, '鳄形类', 'species', None),
    ('Leidyosuchus', '莱迪鳄', 150, 'pisc', 0, '鳄形类', 'species', None),
    ('Brachychampsa', '短鳄', 100, 'carn', 0, '鳄形类', 'species', None),
    ('Allodaposuchus', '异鳄', 200, 'carn', 0, '鳄形类', 'species', None),
    ('Thoracosaurus', '胸甲鳄', 300, 'pisc', 0, '鳄形类', 'species', None),
    ('Dyrosaurus', '森林鳄', 300, 'pisc', 0, '鳄形类', 'species', None),
    ('Terminonaris', '终结鳄', 800, 'pisc', 0, '鳄形类', 'species', None),
    ('Deinosuchus', '恐鳄', 5000, 'carn', 0, '鳄形类', 'species', None),
    ('Sarcosuchus', '帝鳄', 4000, 'pisc', 0, '鳄形类', 'species', None),

    # ══ 龟鳖类 Testudinata（9 属）══════════════════════════════
    # 原龟记 herb：无齿、角质喙、具腭齿（palatal teeth 通常解释为处理硬质
    # 植物）。记 omni 时它按肉食通道算承载力，在 208–213 Ma 各陆区能到
    # 5000 万只，把 20 kg 肉食者的通道整个堵死——实测 208 Ma 帧的可容纳
    # 区数从 0 变 35（全帧 1708 区：1509 → 1615）。
    ('Proganochelys', '原龟', 10, 'herb', 0, '龟类', 'species', None),
    ('Proterochersis', '前石龟', 8, 'herb', 0, '龟类', 'species', None),
    ('Kayentachelys', '卡岩龟', 2, 'omni', 0, '龟类', 'species', None),
    ('Xinjiangchelys', '新疆龟', 2, 'omni', 0, '龟类', 'species', None),
    ('Sinemys', '中国龟', 1, 'omni', 0, '龟类', 'species', None),
    ('Adocus', '阿杜龟', 20, 'omni', 0, '龟类', 'species', None),
    ('Baena', '贝纳龟', 10, 'omni', 0, '龟类', 'species', None),
    ('Nanhsiungchelys', '南雄龟', 100, 'herb', 0, '龟类', 'species', None),
    ('Kallokibotion', '巴亚齐德龟', 10, 'herb', 0, '龟类', 'species', None),

    # ══ 离龙类 Choristodera（8 属）═════════════════════════════
    ('Cteniogenys', '栉颌蜥', 0.2, 'insect', 0, '离龙类', 'species', None),
    ('Philydrosaurus', '爱水龙', 0.5, 'pisc', 0, '离龙类', 'species', None),
    ('Khurendukhosaurus', '呼仁都克龙', 1, 'pisc', 0, '离龙类', 'species', None),
    ('Tchoiria', '乔伊尔龙', 2, 'pisc', 0, '离龙类', 'species', None),
    ('Hyphalosaurus', '潜龙', 3, 'pisc', 0, '离龙类', 'species', (30, 'bed')),
    ('Ikechosaurus', '伊克昭龙', 3, 'pisc', 0, '离龙类', 'species', None),
    ('Champsosaurus', '钱普龙', 50, 'pisc', 0, '离龙类', 'species', None),
    ('Simoedosaurus', '西蒙离龙', 80, 'pisc', 0, '离龙类', 'species', None),

    # ══ 中生代哺乳类 Mammaliaformes（18 属）═════════════════════
    # 三叠末—早侏罗：哺乳形类起点
    ('Morganucodon', '摩根齿兽', 0.05, 'insect', 0, '哺乳形类', 'analog', None),
    ('Megazostrodon', '大带齿兽', 0.03, 'insect', 0, '哺乳形类', 'analog', None),
    ('Sinoconodon', '中国尖齿兽', 0.5, 'carn', 0, '哺乳形类', 'species', None),
    ('Hadrocodium', '巨首兽', 0.002, 'insect', 0, '哺乳形类', 'analog', None),
    # 侏罗
    ('Docodon', '柱齿兽', 0.03, 'insect', 0, '哺乳形类', 'analog', None),
    ('Haldanodon', '哈丹兽', 0.05, 'insect', 0, '哺乳形类', 'analog', None),
    ('Henkelotherium', '亨克尔兽', 0.03, 'insect', 0, '哺乳形类', 'analog', None),
    ('Fruitafossor', '掘兽', 0.006, 'insect', 0, '哺乳形类', 'analog', None),
    # 早白垩
    ('Sinodelphys', '中国袋兽', 0.03, 'insect', 0, '哺乳形类', 'analog', None),
    ('Akidolestes', '阿基兽', 0.02, 'insect', 0, '哺乳形类', 'analog', None),
    ('Yanoconodon', '燕山兽', 0.03, 'insect', 0, '哺乳形类', 'analog', None),
    ('Gobiconodon', '戈壁兽', 5, 'carn', 0, '哺乳形类', 'species', None),
    ('Spinolestes', '棘兽', 0.05, 'insect', 0, '哺乳形类', 'analog', None),
    ('Vincelestes', '文斯兽', 0.5, 'carn', 0, '哺乳形类', 'species', None),
    # 晚白垩
    ('Nemegtbaatar', '纳摩盖特兽', 0.5, 'herb', 0, '哺乳形类', 'species', None),
    ('Asioryctes', '亚洲掘兽', 0.03, 'insect', 0, '哺乳形类', 'analog', None),
    ('Ukhaatherium', '乌哈兽', 0.02, 'insect', 0, '哺乳形类', 'analog', None),
    ('Didelphodon', '负鼠齿兽', 1, 'carn', 0, '哺乳形类', 'species', None),
]
# 去掉占位行
NEW_TRAITS = [r for r in NEW_TRAITS if r[5]]

# ── 2. 特殊生态位（只写有证据的）────────────────────────────────
NEW_ECONICHE = {
    # ── 飞行：翼龙的定义性特征 ─────────────────────────────
    'Eudimorphodon': {'volant'}, 'Dimorphodon': {'volant'},
    'Dorygnathus': {'volant'}, 'Campylognathoides': {'volant'},
    'Scaphognathus': {'volant'}, 'Germanodactylus': {'volant'},
    'Pterodaustro': {'volant'}, 'Istiodactylus': {'volant'},
    'Tropeognathus': {'volant'}, 'Dsungaripterus': {'volant'},
    'Sinopterus': {'volant'}, 'Nemicolopterus': {'volant'},
    'Nyctosaurus': {'volant'}, 'Pteranodon': {'volant'},
    'Azhdarcho': {'volant'}, 'Zhejiangopterus': {'volant'},
    'Hatzegopteryx': {'volant'}, 'Quetzalcoatlus': {'volant'},
    # ── 半水生 / 水生鳄形类 ────────────────────────────────
    'Bernissartia': {'aquatic'}, 'Pholidosaurus': {'aquatic'},
    'Leidyosuchus': {'aquatic'}, 'Brachychampsa': {'aquatic'},
    'Allodaposuchus': {'aquatic'}, 'Thoracosaurus': {'aquatic'},
    'Dyrosaurus': {'aquatic'}, 'Terminonaris': {'aquatic'},
    'Deinosuchus': {'aquatic'}, 'Sarcosuchus': {'aquatic'},
    # ── 水生龟 / 离龙 ─────────────────────────────────────
    'Proterochersis': {'aquatic'}, 'Kayentachelys': {'aquatic'},
    'Xinjiangchelys': {'aquatic'}, 'Sinemys': {'aquatic'},
    'Adocus': {'aquatic'}, 'Baena': {'aquatic'},
    'Nanhsiungchelys': {'aquatic'},
    'Cteniogenys': {'aquatic'}, 'Philydrosaurus': {'aquatic'},
    'Khurendukhosaurus': {'aquatic'}, 'Tchoiria': {'aquatic'},
    'Hyphalosaurus': {'aquatic'}, 'Ikechosaurus': {'aquatic'},
    'Champsosaurus': {'aquatic'}, 'Simoedosaurus': {'aquatic'},
    # ── 哺乳形类：穴居 / 树栖 ──────────────────────────────
    'Haldanodon': {'burrow', 'aquatic'},   # Guimarota 泥炭沼泽，粗壮前肢
    'Akidolestes': {'burrow'},             # 鼹鼠式前肢（Li & Luo 2006）
    'Fruitafossor': {'burrow'},            # 粗壮前肢 + 管状齿（Luo & Wible 2005）
    'Spinolestes': {'burrow'},             # 背部棘刺 + 皮内成骨（Martin et al. 2015）
    'Henkelotherium': {'arboreal'},        # 攀爬型跗骨与爪（Krebs 1991）
    # ── 夜行：小型食虫类，按类群推断 ───────────────────────
    'Morganucodon': {'nocturnal'}, 'Megazostrodon': {'nocturnal'},
    'Hadrocodium': {'nocturnal'}, 'Docodon': {'nocturnal'},
    'Fruitafossor': {'burrow', 'nocturnal'},
    'Asioryctes': {'nocturnal'}, 'Ukhaatherium': {'nocturnal'},
}
NEW_ECONICHE = {k: v for k, v in NEW_ECONICHE.items() if v}

# ── 3. 生物群补种：往已有条目里加 taxa ──────────────────────────
PATCH = {
    # 翼龙
    'bt_charmouth':        ['Dimorphodon'],
    'bt_solnhofen_lagerstaette': ['Scaphognathus', 'Germanodactylus'],
    'bt_wessex':           ['Istiodactylus'],
    'bt_santana_pterosaur': ['Tropeognathus'],
    'bt_jiufotang':        ['Sinopterus', 'Nemicolopterus', 'Philydrosaurus',
                            'Yanoconodon'],
    'bt_hateg':            ['Hatzegopteryx', 'Allodaposuchus', 'Kallokibotion'],
    'bt_ojo_alamo':        ['Quetzalcoatlus'],
    # 鳄形类
    'bt_kayenta':          ['Protosuchus', 'Kayentachelys'],
    # Morganucodon 的主产地是英国 Glamorgan 的瑞替期裂隙充填与云南禄丰
    # （M. oehleri），不是南非；南非产的是 Megazostrodon。
    'bt_clarens':          ['Orthosuchus', 'Sphenosuchus'],
    'bt_upper_elliot':     ['Megazostrodon'],
    'bt_chinle':           ['Hesperosuchus'],
    'bt_lufeng':           ['Dibothrosuchus', 'Sinoconodon', 'Hadrocodium',
                            'Morganucodon'],
    'bt_anacleto':         ['Notosuchus', 'Neuquensuchus'],
    'bt_maevarano':        ['Simosuchus'],
    'bt_brazil_bauru':     ['Sphagesaurus', 'Armadillosuchus'],
    'bt_santana':          ['Araripesuchus'],
    'bt_purbeck':          ['Theriosuchus', 'Pholidosaurus'],
    'bt_bahariya_dino':    ['Libycosuchus'],
    'bt_kirtland':         ['Deinosuchus', 'Adocus', 'Baena'],
    'bt_dinosaur_park':    ['Leidyosuchus'],
    'bt_hellcreek_dino':   ['Brachychampsa', 'Didelphodon'],
    'bt_montsec':          ['Thoracosaurus', 'Simoedosaurus'],
    'bt_elrhaz':           ['Sarcosuchus'],
    'bt_kemkem':           ['Dyrosaurus'],
    'bt_blackleaf':        ['Terminonaris'],
    # 龟
    'bt_trossingen':       ['Proganochelys', 'Proterochersis'],
    'bt_xishanyao':        ['Xinjiangchelys'],
    'bt_jehol':            ['Sinemys'],
    # 离龙
    'bt_yixian':           ['Hyphalosaurus', 'Ikechosaurus', 'Monjurosuchus',
                            'Sinodelphys', 'Akidolestes'],
    'bt_yanliao':          ['Darwinopterus'],
    # 龟
    'bt_capeotway':        ['Otwayemys'],
    # 哺乳
    'bt_morrison_dino':    ['Docodon', 'Fruitafossor', 'Cteniogenys'],
    'bt_lourinha':         ['Haldanodon', 'Henkelotherium'],
    'bt_las_hoyas':        ['Spinolestes'],
    'bt_nemegt':           ['Nemegtbaatar'],
    'bt_djadochta':        ['Asioryctes'],
    'bt_ukhaa_tolgod':     ['Ukhaatherium'],
    'bt_lance':            ['Champsosaurus'],
}

# 修正过的挂靠要从原条目里摘掉，否则 PATCH 只增不减，错挂会一直留着。
PRUNE = {
    'bt_clarens': ['Morganucodon', 'Megazostrodon'],
}

# ── 4. 新生物群条目 ────────────────────────────────────────────
# id, zh, en, ma[lo,hi], block, ref(lon,lat), group, taxa, source, note
NEW_BIOTA = [
    # ══ 翼龙 ══
    ('bt_zorzino', '佐尔齐诺灰岩（意大利北部，晚三叠）', 'Calcari di Zorzino',
     [212, 203], 'cent', [9.7, 45.9], '翼龙',
     ['Eudimorphodon'],
     'Wild 1978, Mem. Soc. Ital. Sci. Nat.（Eudimorphodon ranzii 专著）；'
     'Dalla Vecchia 2003 修订',
     'A 级。贝加莫地区佐尔齐诺灰岩为诺利期潟湖-盆地相，产多具完整真双型齿翼龙'
     '骨架，其中一具胃内保留鱼类残骸，是翼龙食鱼的最早直接证据。'),

    ('bt_holzmaden', '霍尔茨马登波西多尼亚页岩（德国，早侏罗）',
     'Posidonienschiefer, Holzmaden',
     [183, 178], 'cent', [9.5, 48.6], '翼龙',
     ['Dorygnathus', 'Campylognathoides'],
     'Padian 2008（Dorygnathus 修订）；Wellnhofer 1974（Campylognathoides）',
     'A 级。施瓦本地区托阿尔期黑色页岩，缺氧底水保存完整骨架与软组织轮廓。'
     '矛颌翼龙与弯颌翼龙同层共存，是翼龙早期「长尖牙捕鱼」与「短齿未知食性」'
     '两种形态并存的关键窗口。'),

    ('bt_lagarcito', '拉加尔西托组（阿根廷圣路易斯，早白垩）', 'Lagarcito Formation',
     [105, 100], 'pata', [-66.5, -32.5], '翼龙',
     ['Pterodaustro'],
     'Bonaparte 1970（Pterodaustro guinazui）；Chinsamy et al. 2008, PLoS ONE',
     'A 级。圣路易斯省拉加尔西托组为湖相沉积，产数百具南翼龙个体（含蛋与胚胎），'
     '下颌上千根细长滤齿是滤食的直接形态证据，也是翼龙群体繁殖的少数实证之一。'),

    ('bt_niobrara', '尼奥布拉拉组（美国堪萨斯，晚白垩）', 'Niobrara Formation',
     [87, 82], 'wint_n', [-99.0, 39.0], '翼龙',
     ['Nyctosaurus', 'Pteranodon'],
     'Marsh 1876（Pteranodon）；Williston 1903；Bennett 2001 修订',
     'A 级。堪萨斯白垩纪西部内陆海道沉积，产数千件无齿翼龙标本——'
     '翼龙研究史上最重要的单一位点之一。无齿、长冠、翼展 6 m 以上，'
     '是「潜水掠捕」假说的形态基础。'),

    ('bt_dsungaria', '准噶尔吐谷鲁群（新疆，早白垩）', 'Tugulu Group, Junggar Basin',
     [133, 125], 'jung', [85.5, 45.5], '翼龙',
     ['Dsungaripterus'],
     'Young 1964, Sci. Sinica（Dsungaripterus weii）；Maisch et al. 2004',
     'A 级。准噶尔盆地连木沁组产准噶尔翼龙，吻端上翘、齿粗大而磨蚀重，'
     '通常复原为在硬质基底上撬食贝类与甲壳类。'),

    ('bt_bissekty', '比塞克提组（乌兹别克，晚白垩）', 'Bissekty Formation',
     [93, 89], 'kaz', [62.5, 42.0], '翼龙',
     ['Azhdarcho'],
     'Nesov 1984（Azhdarcho lancicollis）；Averianov 2010 综述',
     'A 级。克孜勒库姆沙漠土仑期河相-三角洲沉积，产阿兹达克翼龙颈椎与肢骨。'
     '该属是「神龙翼龙科陆生、长颈、四足行走」复原的关键材料。'),

    ('bt_jiangshan', '塘上组（浙江临海，晚白垩）', 'Tangshang Formation',
     [88, 83], 'xia', [121.1, 28.9], '翼龙',
     ['Zhejiangopterus'],
     'Cai & Feng 1994, Vert. PalAs.（Zhejiangopterus linhaiensis）',
     'B 级。浙江临海小岭头塘上组产浙江翼龙，是中国第一具较完整的翼龙骨架，'
     '无齿、长颈，属神龙翼龙科。'),

    # ══ 鳄形类 ══
    ('bt_pant_y_ffynnon', '潘特-伊-菲农采石场（英国南威尔士，晚三叠）',
     'Pant-y-ffynnon Quarry',
     [215, 205], 'cent', [-3.4, 51.5], '鳄形类',
     ['Terrestrisuchus'],
     'Crush 1984, Palaeontology（Terrestrisuchus gracilis）',
     'A 级。南威尔士瑞替期喀斯特裂隙充填，产多具陆鳄骨架。四肢细长、'
     '趾行式站立，是最早明确营陆生奔跑生活的鳄形类之一。'),

    ('bt_wulong', '五龙组（湖北，早白垩）', 'Wulong Formation',
     [125, 118], 'you', [110.8, 32.7], '鳄形类',
     ['Chimaerasuchus'],
     'Wu et al. 1995, J. Vert. Paleontol.（Chimaerasuchus paradoxus）',
     'B 级。湖北五龙组产奇美拉鳄，下颌具多尖异齿、吻部短高，'
     '是鳄形类中罕见的植食特化形态。'),

    ('bt_echkar', '埃奇卡组（尼日尔，晚白垩）', 'Echkar Formation',
     [98, 93], 'sahe', [9.0, 17.5], '鳄形类',
     ['Kaprosuchus'],
     'Sereno & Larsson 2009, ZooKeys（Kaprosuchus saharicus）',
     'A 级。尼日尔阿加德兹地区埃奇卡组，与帝鳄、尼日尔龙同层。'
     '野猪鳄具上下各一对獠牙状犬齿、四肢直立，复原为陆生奔跑捕食者。'),

    ('bt_galula', '加卢拉组（坦桑尼亚，早白垩）', 'Galula Formation',
     [108, 103], 'tanz', [33.5, -9.5], '鳄形类',
     ['Pakasuchus'],
     'O\'Connor et al. 2010, Nature 466:748（Pakasuchus kapilimai）',
     'A 级。坦桑尼亚鲁夸裂谷加卢拉组产帕卡鳄，齿列分化为门齿状、犬齿状与'
     '臼齿状，是鳄形类中「似哺乳类异齿」的极端例子。'),

    ('bt_bernissart', '贝尼萨尔（比利时，早白垩）', 'Bernissart',
     [130, 125], 'cent', [3.6, 50.5], '鳄形类',
     ['Bernissartia'],
     'Dollo 1883；Buffetaut 1975 修订（Bernissartia fagesii）',
     'A 级。比利时贝尼萨尔黏土坑以禽龙骨床闻名，同层产大量贝尼萨尔鳄，'
     '体长不足 1 m，吻短、后牙呈磨盘状，是半水生小型鳄的代表。'),

    ('bt_nanxiong', '南雄组（广东，晚白垩）', 'Nanxiong Formation',
     [75, 70], 'you', [114.3, 25.1], '龟鳖类',
     ['Nanhsiungchelys'],
     'Yeh 1966（Nanhsiungchelys wuchingensis）；Tong et al. 2019 修订',
     'B 级。广东南雄盆地南雄组产南雄龟，头骨短高、下颌喙部深，'
     '是亚洲晚白垩世特有的大型淡水龟类。'),

    ('bt_hoovor', '呼韦尔（蒙古，早白垩）', 'Höövör',
     [130, 120], 'mong', [110.5, 44.5], '离龙类',
     ['Tchoiria', 'Khurendukhosaurus', 'Gobiconodon'],
     'Efimov 1975（Tchoiria namsarai）；Kielan-Jaworowska & Dashzeveg 1989'
     '（Gobiconodon borissiaki）',
     'A 级。蒙古东戈壁呼韦尔下白垩统湖相层，同时产离龙类与戈壁兽——'
     '后者是中生代已知最大的哺乳形类之一，头骨长近 10 cm，具切割型臼齿。'),

    ('bt_la_amarga', '拉阿马尔加组（阿根廷内乌肯，早白垩）', 'La Amarga Formation',
     [130, 125], 'pata', [-69.5, -38.5], '哺乳形类',
     ['Vincelestes'],
     'Bonaparte 1986；Rougier et al. 1992（Vincelestes neuquenianus）',
     'A 级。内乌肯省拉阿马尔加组产文斯兽，保存完整头骨与骨架，'
     '是 cladotherian 支系最早的完整记录之一。'),

    ('bt_shandong', '青山群（山东，早白垩）', 'Qingshan Group',
     [133, 125], 'beic', [119.5, 36.5], '龟鳖类',
     ['Sinemys'],
     'Wiman 1930（Sinemys lens）；Brinkman & Peng 1993 修订',
     'A 级。山东青山群莱阳组产中国龟，背甲后缘具锯齿、尾部长刺，'
     '是早白垩世东亚特有的一支淡水龟类。'),
]


def fmt_traits(rows):
    out = ['', '    %s ──────────────────────────' % MARK]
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
    src = re.sub(r'\n    # ── 2026-11 扩充物种（非恐龙）[\s\S]*?(?=\n\}\n\n# ── 科级)', '\n', src)
    block = fmt_traits(NEW_TRAITS)
    anchor = '\n}\n\n# ── 科级/类群级节点的真实存续期'
    assert anchor in src, 'TRAITS 结束锚点没找到'
    src = src.replace(anchor, '\n' + block + '}\n\n# ── 科级/类群级节点的真实存续期', 1)

    # ECONICHE 幂等插入
    src = re.sub(r'\n    # ── 2026-11 补充生态位（非恐龙）[\s\S]*?(?=\n\}\n\n\ndef econiche)', '\n', src)
    eco_lines = ['', '    %s ────────────' % MARK_ECO]
    for k, v in NEW_ECONICHE.items():
        eco_lines.append("    %-24s %s," % ("'%s':" % k,
                                            '{' + ', '.join("'%s'" % x for x in sorted(v)) + '}'))
    anchor2 = '\n}\n\n\ndef econiche(name):'
    assert anchor2 in src, 'ECONICHE 结束锚点没找到'
    src = src.replace(anchor2, '\n' + '\n'.join(eco_lines) + anchor2, 1)

    # GROUP_SIZE 幂等插入
    src = re.sub(r'\n    # ── 2026-11 群体规模（非恐龙）[\s\S]*?(?=\n\}\n\n# 表里没列的按类群给默认值)', '\n', src)
    gs = [(n, g) for n, _, _, _, _, _, _, g in NEW_TRAITS if g]
    if gs:
        gs_lines = ['', '    %s ──────────' % MARK_GS]
        for n, (cnt, ev) in gs:
            gs_lines.append("    %-24s (%d, '%s')," % ("'%s':" % n, cnt, ev))
        anchor3 = '\n}\n\n# 表里没列的按类群给默认值'
        assert anchor3 in src, 'GROUP_SIZE 结束锚点没找到'
        src = src.replace(anchor3, '\n' + '\n'.join(gs_lines) + anchor3, 1)

    io.open(TRAITS_PY, 'w', encoding='utf-8').write(src)
    print('[1] guild_traits.py：+%d 物种, +%d 生态位' % (len(NEW_TRAITS), len(NEW_ECONICHE)))


def patch_catalog():
    cat = json.load(io.open(CAT, encoding='utf-8'))
    by_id = {it['id']: it for it in cat['items']}

    added = 0
    for bid, taxa in PRUNE.items():
        it = by_id.get(bid)
        if not it:
            continue
        before = list(it.get('taxa') or [])
        it['taxa'] = [t for t in before if t not in taxa]
        if len(it['taxa']) != len(before):
            print('    摘除错挂：%s -%d' % (bid, len(before) - len(it['taxa'])))

    for bid, taxa in PATCH.items():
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
    lit = sync_lit()
    print('[4] lit biota 顺序长度', len(lit))
    print('    新增物种 %d，其中翼龙 %d / 鳄形 %d / 龟 %d / 离龙 %d / 哺乳 %d'
          % (len(NEW_TRAITS),
             sum(1 for r in NEW_TRAITS if r[5] == '翼龙类'),
             sum(1 for r in NEW_TRAITS if r[5] == '鳄形类'),
             sum(1 for r in NEW_TRAITS if r[5] == '龟类'),
             sum(1 for r in NEW_TRAITS if r[5] == '离龙类'),
             sum(1 for r in NEW_TRAITS if r[5] == '哺乳形类')))


if __name__ == '__main__':
    main()
