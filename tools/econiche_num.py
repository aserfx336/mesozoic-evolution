# -*- coding: utf-8 -*-
"""物种特殊生态位的**数值**表（0–1，越高越适应）。

为什么要有这张表：v2.53 给玩家进化树加了三条连续轴 `arbor` / `aqua` / `fossor`
（`docs/DESIGN-v2.53-新增三条生态轴.md`），量纲是「节点贡献累加」——
半水生 +0.35、长吻锥齿 +0.08、背脊 +0.05 → 棘龙 0.48。物种库这边却一直是
`ECONICHE` 的二元集合（`{'aquatic'}`），于是树上算出来的 0.48 落到群落模型里
只剩一个布尔值：棘龙（0.48）和沧龙（0.95）拿到同一个 0.45 的竞争折扣。

这里把五条轴都补成数值，口径**直接沿用树那一套**，一个数两个消费者：
树上的侧栏、群落的 `eco_damp`、前端的 `rivalN`。这样「水生 0.48」在三个地方
是同一个 0.48，不会各说各话。

轴的语义（与 v2.53 一致）：
    aqua    游泳、潜水、在水中推进
    arbor   攀爬树干、抓握枝条、在冠层间移动（**不含滑翔**，滑翔记在 volant 的低档）
    burrow  挖掘、拓宽、住在自己挖的洞里
    volant  空中活动度：0.2–0.4 = 只滑翔 / 0.45–0.65 = 有动力飞行但弱 /
            0.7+ = 强动力飞行。**故意不把滑翔记成 0**：滑翔者确实离开了地面
            这一层介质，只是离开得不彻底，梯度表达比一刀切更接近事实。
    noct    夜行程度：0.6+ = 有巩膜环/听觉的直接证据 / 0.45–0.55 = 昏晨或
            纲级推定 / <0.4 = 偏昼行

分级标尺（填表时统一用这套，免得同一分在不同类群里含义不同）：
    aqua    0.85+ 终生在水  0.55–0.75 主要在水中觅食、有游泳器
            0.30–0.50 半水生  0.15–0.25 涉水/水边、无游泳特化  <0.1 陆生
    arbor   0.60+ 真正树栖  0.35–0.55 攀爬/悬垂  0.15–0.30 能上树但主要在地面
    burrow  0.60+ 自己挖洞居住  0.40–0.55 半穴居/常住洞穴
            0.20–0.35 会挖但不常住  0.10–0.19 只为筑巢或取食而刨
    volant  0.70+ 强动力飞行  0.45–0.65 弱动力飞行  0.20–0.40 滑翔为主
    noct    0.60+ 夜行  0.45–0.55 昏晨/推定  <0.40 昼行

置信档沿用 guild_traits 的三档：
    species = 有该属的直接形态/遗迹证据
    clade   = 按科/类群的共有特征推定
    analog  = 按现生生态类比

每条都写了理由，`tools/_report_econiche.py` 会把它们导成一份可核对的表。
"""
from __future__ import annotations

# 轴顺序固定为 (aqua, arbor, burrow, volant, noct)，别再改——导出给前端的是数组。
AXES = ('aqua', 'arbor', 'burrow', 'volant', 'noct')

# 二元标签的还原门槛。夜行放宽到 0.40：巩膜环只能判「大瞳孔」，
# 多数中生代「夜行」其实是昏晨活动，0.40 以下错开的时段不足以支撑一个独立生态位。
TAG_MIN = {'aqua': 0.30, 'arbor': 0.30, 'burrow': 0.30,
           'volant': 0.30, 'noct': 0.40}

TAG_OF = {'aqua': 'aquatic', 'arbor': 'arboreal', 'burrow': 'burrow',
          'volant': 'volant', 'noct': 'nocturnal'}

# name: (aqua, arbor, burrow, volant, noct, conf, note)
NUM = {
    # ── 阿尔瓦兹龙类 ──────────────────────────────────────────────
    # 巩膜环内径比例与 lagena 长度都接近仓鸮 → 可在全黑下捕猎（Choiniere
    # et al. 2021, Science 372:610）。单指巨爪的功能是**掘开**虫穴/砾石，
    # 不是自己挖洞住——所以 burrow 给 0.45 而不是 0.8。
    'Shuvuuia':        (0, 0, 0.45, 0, 0.80, 'species', '巩膜环+lagena 近仓鸮；前肢单指巨爪掘开虫穴'),
    'Mononykus':       (0, 0, 0.45, 0, 0.60, 'clade', '阿尔瓦兹龙类早期即具夜视；单指前肢掘土'),

    # ── 中生代哺乳形类 ────────────────────────────────────────────
    'Repenomamus':     (0, 0, 0.45, 0, 0.35, 'clade', '后肢指数落于掘穴型（獾类）；4–14 kg 大体型，夜行性弱'),
    'Multituberculata': (0, 0, 0.55, 0, 0.50, 'clade', '多瘤齿兽类以洞居为主'),
    'Kryptobaatar':    (0, 0, 0.60, 0, 0.50, 'species', '沙丘环境穴居者，头骨/前肢适应挖掘'),
    'Akidolestes':     (0, 0, 0.45, 0, 0.50, 'clade', '对齿兽类小型食虫者，穴居为类比推定'),
    'Spinolestes':     (0, 0, 0.45, 0, 0.45, 'analog', '毛皮+棘刺；现生具棘小型食虫类多为地表穴居'),
    'Fruitafossor':    (0, 0, 0.80, 0, 0.50, 'species', '粗壮前肢+粗短指节，典型 scratch-digger，食白蚁'),
    'Haldanodon':      (0.45, 0, 0.55, 0, 0.40, 'species', '半水生+半穴居食虫者，类似鼩鼹/鸭嘴兽'),
    'Castorocauda':    (0.70, 0, 0.40, 0, 0.40, 'species', '河狸式尾+后足蹼膜+鱼食齿，最早的水生哺乳形类'),
    'Steropodon':      (0.55, 0, 0, 0, 0.40, 'species', '鸭嘴兽式下颌管（电感受）+淡水螺虾食性，但无极端水生特化'),
    'Morganucodon':    (0, 0, 0.25, 0, 0.55, 'clade', '夜间瓶颈假说 + 小型食虫'),
    'Megazostrodon':   (0, 0, 0.20, 0, 0.55, 'clade', '同上'),
    'Hadrocodium':     (0, 0, 0.20, 0, 0.55, 'clade', '同上'),
    'Docodon':         (0, 0, 0.20, 0, 0.50, 'clade', '柱齿兽类食虫，夜行为纲级推定'),
    'Asioryctes':      (0, 0, 0.25, 0, 0.50, 'clade', '真兽类基干，穴居/夜行为类比'),
    'Ukhaatherium':    (0, 0, 0.20, 0, 0.50, 'clade', '同上'),
    'Volaticotherium': (0, 0, 0, 0.35, 0.35, 'species', '皮膜滑翔，非动力飞行'),
    'Volaticotheria':  (0, 0, 0, 0.35, 0.35, 'clade', '同上（类群级）'),
    'Henkelotherium':  (0, 0.50, 0.10, 0, 0.35, 'species', '攀爬型踝关节与可对握的脚，树栖'),

    # ── 燕辽与热河的早期哺乳形类：攀爬、陆生、掘穴三分 ────────────
    # 这一组原来一条记录都没有，五轴全零，于是四类虫食基质的能力逐位相同、
    # 余弦 1.0，同一个区里只能留一个（实测虫食者存活 48% 全出在这条上）。
    # 骨架上的差别是明的，分成三组：
    #   攀爬  侏罗兽、始祖兽、中国袋兽 —— 趾骨能抓握、爪侧扁
    #   陆生  张和兽、热河兽 —— 爪有宽厚背缘、无攀爬特化，前肢粗壮偏掘
    #   涉水  燕山兽 —— 肩带与肢骨曾被判为半水生
    'Juramaia':        (0, 0.50, 0, 0, 0.50, 'species',
                        '前肢与腕骨有攀爬适应，原文判为「在树上取食昆虫的哺乳动物」（Luo et al. 2011, Nature 476:442）'),
    'Juramaia sinensis': (0, 0.50, 0, 0, 0.50, 'species', '同上'),
    'Eomaia':          (0, 0.50, 0, 0, 0.45, 'species',
                        '种名 scansoria 意为「攀爬的」；趾骨比例与弯曲度介于全树栖与攀爬型之间，地面与树上都活动（Ji et al. 2002, Nature 416:816）'),
    'Sinodelphys':     (0, 0.48, 0, 0, 0.45, 'species',
                        '与始祖兽骨骼结构相似，可抓握、走枝；爪侧扁，与张和兽的宽厚爪相反（Luo et al. 2003, Science 302:1934）'),
    'Zhangheotherium': (0, 0.12, 0.30, 0, 0.50, 'species',
                        '对齿兽类；爪有宽厚背缘、无攀爬特化，归陆生；前肢粗壮，会刨但不常住'),
    'Jeholodens':      (0, 0.10, 0.35, 0, 0.50, 'species',
                        '三尖齿兽类；爪形同张和兽，陆生；前肢粗壮偏掘'),
    'Yanoconodon':     (0.25, 0.10, 0.35, 0, 0.45, 'clade',
                        '三尖齿兽类；肩带与肢骨曾被判为半水生（Luo et al. 2007, Nature 446:288），后有争议，半水生与掘穴各取一半'),
    'Zalambdalestes':  (0, 0.05, 0.10, 0, 0.45, 'species',
                        '长后肢、长跖骨，跳跃型；地面奔跑取食，不攀爬'),

    # ── 棘龙类：同一个尺子上量出来的 ──────────────────────────────
    # 棘龙 0.48 = 树上的 aqua 值（半水生 0.35 + 长吻锥齿 0.08 + 背脊 0.05）。
    # Hone & Holtz 2021 对「完全水生」有实质反驳，所以不上 0.6。
    'Spinosaurus':            (0.48, 0.02, 0, 0, 0.20, 'species', '背帆+桨状尾+致密骨；与树轴口径一致'),
    'Spinosaurus aegyptiacus': (0.48, 0.02, 0, 0, 0.20, 'species', '同上'),
    'Spinosauridae':          (0.42, 0, 0, 0, 0.20, 'clade', '长吻锥齿+鱼食为主的科级推定'),
    'Baryonyx':               (0.38, 0, 0, 0, 0.20, 'species', '腹中鱼鳞+长吻锥齿；岸栖渔猎'),
    'Siamosaurus':            (0.40, 0, 0, 0, 0.20, 'species', '牙釉同位素偏淡水水生'),
    'Suchomimus':             (0.38, 0, 0, 0, 0.20, 'species', '同上，吻端扩大但无桨尾'),

    # ── 植龙 / 离龙 / 两栖类 ──────────────────────────────────────
    'Phytosaurus':     (0.55, 0, 0, 0, 0.20, 'clade', '植龙类半水生伏击，鼻孔高位'),
    'Chunerpeton':     (0.75, 0, 0, 0, 0.30, 'species', '幼态持续+侧线系统，全水生'),
    'Liaobatrachus':   (0.50, 0, 0, 0, 0.30, 'species', '湖相地层中的蛙类，水生/半水生'),
    'Beelzebufo':      (0.20, 0, 0.15, 0, 0.35, 'species', '主流解释为陆生伏击型（角蛙类），非水生（Evans et al. 2014）'),
    'Cteniogenys':     (0.35, 0, 0, 0, 0.30, 'species', '小型蜥形离龙，浅水/岸栖'),
    'Monjurosuchus':   (0.65, 0, 0, 0, 0.30, 'species', '蹼足+侧扁尾，半水生离龙'),
    'Monjurosuchus splendens': (0.65, 0, 0, 0, 0.30, 'species', '同上'),
    'Philydrosaurus':  (0.60, 0, 0, 0, 0.30, 'species', '离龙类，半水生'),
    'Khurendukhosaurus': (0.60, 0, 0, 0, 0.30, 'clade', '离龙类，半水生'),
    'Tchoiria':        (0.65, 0, 0, 0, 0.30, 'clade', '同上'),
    'Hyphalosaurus':   (0.80, 0, 0, 0, 0.30, 'species', '蹼足+长颈，全水生'),
    'Ikechosaurus':    (0.75, 0, 0, 0, 0.30, 'clade', '离龙类，水生'),
    'Champsosaurus':   (0.75, 0, 0, 0, 0.30, 'species', '长吻+侧扁尾，鳄式水生伏击'),
    'Simoedosaurus':   (0.75, 0, 0, 0, 0.30, 'clade', '同上'),

    # ── 鳄形类 ────────────────────────────────────────────────────
    'Nannosuchus':     (0.35, 0, 0, 0, 0.30, 'clade', '小型奇异鳄类：四肢细长、几乎无甲，接近陆生'),
    'Atoposaurus':     (0.25, 0, 0, 0, 0.30, 'species', '奇异鳄科：四肢细长、无甲，很可能已放弃半水生生活'),
    'Goniopholis':     (0.60, 0, 0, 0, 0.30, 'species', '宽吻+厚重甲，典型的沿岸半水生'),
    'Isisfordia':      (0.55, 0, 0, 0, 0.30, 'species', '基干真鳄类，半水生'),
    'Bernissartia':    (0.50, 0, 0, 0, 0.30, 'species', '小型新鳄类，半水生/岸栖'),
    'Pholidosaurus':   (0.65, 0, 0, 0, 0.30, 'clade', '长吻鳞鳄类，水生'),
    'Leidyosuchus':    (0.55, 0, 0, 0, 0.30, 'clade', '短吻鳄科基干，半水生'),
    'Brachychampsa':   (0.45, 0, 0, 0, 0.30, 'species', '钝齿碾碎型，偏岸栖/浅水'),
    'Allodaposuchus':  (0.45, 0, 0, 0, 0.30, 'clade', '岛屿环境中的陆栖倾向鳄类'),
    'Thoracosaurus':   (0.70, 0, 0, 0, 0.30, 'clade', '长吻胸甲鳄类，水生'),
    'Dyrosaurus':      (0.75, 0, 0, 0, 0.30, 'species', '极度细长的吻，鱼食水生'),
    'Terminonaris':    (0.75, 0, 0, 0, 0.30, 'clade', '同上'),
    'Deinosuchus':     (0.65, 0, 0, 0, 0.30, 'species', '巨型短吻鳄式，伏击于水边'),
    'Sarcosuchus':     (0.60, 0, 0, 0, 0.30, 'species', '长吻但体型巨大，半水生'),

    # ── 龟鳖类 ────────────────────────────────────────────────────
    # 南雄龟科（Nanhsiungchelyidae）是**完全陆生**的：粗壮柱状肱骨 +
    # 前肢形态学把整科归到陆生龟；厚壳蛋产于干旱红层。原先记 aquatic 是错的。
    'Proganochelys':   (0.30, 0, 0, 0, 0.25, 'species', '甲长 60–70 cm、壳低平；2021 前肢形态 99.99% 陆生 vs 2024 FEA 90.41% 水生，取中'),
    'Proterochersis':  (0.25, 0, 0, 0, 0.25, 'species', '骨盆与腹甲愈合，体型小、壳高，判为陆生'),
    'Kayentachelys':   (0.50, 0, 0, 0, 0.25, 'species', '早侏罗世湖相地层，半水生'),
    'Xinjiangchelys':  (0.55, 0, 0, 0, 0.25, 'clade', '新疆龟类，淡水半水生'),
    'Sinemys':         (0.55, 0, 0, 0, 0.25, 'species', '甲缘棘刺+淡水，游泳能力有限'),
    'Adocus':          (0.55, 0, 0, 0, 0.25, 'species', '阿杜龟科，河湖底栖'),
    'Baena':           (0.50, 0, 0, 0, 0.25, 'species', '大鼻龟类，淡水'),
    'Nanhsiungchelys': (0.15, 0, 0.30, 0, 0.25, 'species', '南雄龟科为完全陆生龟；厚壳蛋产于干旱红层'),

    # ── 近鸟类 / 兽脚类 ───────────────────────────────────────────
    # 小盗龙：四翼**滑翔**，没有动力飞行的骨骼适应（Dececchi et al. 2016）；
    # 巩膜环判为夜行（Schmitz & Motani 2011）。所以 volant 0.25 + noct 0.70。
    'Microraptor':     (0, 0.40, 0, 0.25, 0.70, 'species', '四翼滑翔无动力飞行；巩膜环判夜行'),
    # 近鸟龙：换羽不同步（Kiat et al. 2025）+ 前肢气动性能不足（Dececchi 2016）
    # → 陆生、不能飞。「arboreal」这个标签本来就是错的，原先记 0.4 量级。
    'Anchiornis':      (0, 0.20, 0, 0.10, 0.45, 'species', '换羽不同步→飞行丧失；陆生，仅有限滑翔'),
    'Anchiornis huxleyi': (0, 0.20, 0, 0.10, 0.45, 'species', '同上'),
    'Xiaotingia':      (0, 0.40, 0, 0.10, 0.45, 'species', '爪式手部+弯爪，强攀爬能力；无动力飞行骨骼适应'),
    'Xiaotingia zhengi': (0, 0.40, 0, 0.10, 0.45, 'species', '同上'),
    'Rahonavis':       (0, 0.40, 0, 0.20, 0.45, 'species', '后肢镰爪+可缠绕尾，树栖/攀爬'),
    'Yi':              (0, 0.35, 0, 0.15, 0.45, 'species', '膜翼但无动力飞行；树栖-滑翔'),
    'Troodon':         (0, 0.10, 0.15, 0, 0.55, 'species', '巩膜环偏大→偏夜行；掘土筑巢（Varricchio 1997）'),
    'Oryctodromeus':   (0, 0, 0.85, 0, 0.35, 'species', '唯一有实体+遗迹双重证据的穴居恐龙；成体与两只幼体同穴'),

    # ── 翼龙目 ────────────────────────────────────────────────────
    # 全部是动力飞行者，差异在「多大程度上离地」。夜行按 Schmitz & Motani 2011：
    # Rhamphorhynchus 明确夜行；Scaphognathus 明确昼行；一种滤食性翼龙（≈南翼龙）
    # 夜行。其余没有巩膜环数据的按昼行偏晨昏给 0.20。
    'Pterosauria':         (0.20, 0, 0, 0.80, 0.25, 'clade', '翼龙类整体：动力飞行'),
    'Pterodactylus':       (0.20, 0, 0, 0.85, 0.20, 'species', '小型翼手龙类，强飞行'),
    'Rhamphorhynchus':     (0.20, 0, 0, 0.85, 0.60, 'species', '巩膜环判为夜行（S&M 2011）；尾膜+鱼食'),
    'Anurognathus':        (0, 0, 0, 0.85, 0.45, 'species', '短宽翼、大眼，空中捕虫，偏晨昏'),
    'Tapejara':            (0, 0, 0, 0.80, 0.20, 'species', '大型头饰，植食/杂食，飞行'),
    'Tupuxuara':           (0.10, 0, 0, 0.78, 0.20, 'species', '帆状头饰，海岸飞行'),
    'Anhanguera':          (0.30, 0, 0, 0.85, 0.25, 'species', '吻端前倾，水面掠食'),
    'Nurhachius':          (0.30, 0, 0, 0.85, 0.25, 'clade', '同上'),
    'Zhenyuanopterus':     (0.25, 0, 0, 0.82, 0.25, 'species', '长吻、针状齿，鱼食'),
    'Jeholopterus':        (0, 0.20, 0, 0.80, 0.45, 'species', '宽翼+毛状构造，空中捕虫'),
    'Darwinopterus':       (0.10, 0, 0, 0.82, 0.30, 'species', '过渡型翼龙，动力飞行'),
    'Darwinopterus modularis': (0.10, 0, 0, 0.82, 0.30, 'species', '同上'),
    'Europejara':          (0, 0, 0, 0.80, 0.20, 'species', '植食性神翼龙类'),
    'Alanqa':              (0, 0, 0, 0.78, 0.20, 'species', '阿兹达克翼龙类，陆上取食'),
    'Eudimorphodon':       (0.20, 0, 0, 0.80, 0.20, 'species', '异齿型，鱼食'),
    'Dimorphodon':         (0, 0.25, 0, 0.65, 0.25, 'species', '飞行能力弱、后肢适于攀握，可能树栖/岩栖'),
    'Dorygnathus':         (0.20, 0, 0, 0.80, 0.20, 'species', '长牙鱼食'),
    'Campylognathoides':   (0.10, 0, 0, 0.82, 0.20, 'species', '较宽翼，飞行'),
    'Scaphognathus':       (0, 0, 0, 0.82, 0.10, 'species', '巩膜环判为**昼行**（S&M 2011），少数有反证的样本'),
    'Germanodactylus':     (0.10, 0, 0, 0.82, 0.20, 'species', '德国翼龙类，海岸'),
    'Pterodaustro':        (0.35, 0, 0, 0.85, 0.55, 'species', '上千枚鬃状齿、鸭式滤食；S&M 的滤食性夜行样本'),
    'Istiodactylus':       (0, 0, 0, 0.80, 0.20, 'species', '宽钝吻、齿冠呈刀片状，食腐'),
    'Tropeognathus':       (0.25, 0, 0, 0.85, 0.20, 'species', '大型龙骨吻，海面掠食'),
    'Dsungaripterus':      (0, 0, 0, 0.80, 0.20, 'species', '钝齿碾碎型，岸边取食硬壳'),
    'Sinopterus':          (0, 0, 0, 0.82, 0.20, 'species', '小型无齿植食'),
    'Nemicolopterus':      (0, 0.25, 0, 0.85, 0.20, 'species', '极小体型、弯趾可抓握，树栖倾向'),
    'Nyctosaurus':         (0.25, 0, 0, 0.85, 0.25, 'species', '极端长翼、无前三指，海面飞行'),
    'Pteranodon':          (0.25, 0, 0, 0.85, 0.20, 'species', '无齿长冠，海面滑翔觅食'),
    'Azhdarcho':           (0, 0, 0, 0.75, 0.20, 'clade', '阿兹达克翼龙类：巨型、陆上取食时间长'),
    'Zhejiangopterus':     (0, 0, 0, 0.75, 0.20, 'clade', '同上'),
    'Hatzegopteryx':       (0, 0, 0, 0.72, 0.20, 'species', '岛屿巨型翼龙，陆栖倾向更重'),
    'Quetzalcoatlus':      (0, 0, 0, 0.72, 0.20, 'species', '巨型，地面取食时间占比高'),

    # ── 鸟类 ──────────────────────────────────────────────────────
    'Archaeopteryx':       (0, 0.20, 0, 0.50, 0.10, 'species', '无胸骨龙骨、翼载荷高，弱飞行/滑翔；S&M 判昼行'),
    'Archaeopteryx lithographica': (0, 0.20, 0, 0.50, 0.10, 'species', '同上'),
    'Confuciusornis':      (0, 0.30, 0, 0.70, 0.15, 'species', '无齿喙+胸骨龙骨，动力飞行但载荷高'),
    'Confuciusornis sanctus': (0, 0.30, 0, 0.70, 0.15, 'species', '同上'),
    'Sapeornis':           (0, 0.20, 0, 0.70, 0.15, 'species', '大型、宽翼，热气流翱翔'),
    'Jeholornis':          (0, 0.20, 0, 0.55, 0.15, 'species', '长尾、翼载荷高，弱飞行'),
    'Jeholornis prima':    (0, 0.20, 0, 0.55, 0.15, 'species', '同上'),
    'Yanornis':            (0.20, 0, 0, 0.80, 0.15, 'species', '今鸟型类，胸骨与翼骨适应持续飞行'),
    'Cathayornis':         (0, 0.25, 0, 0.78, 0.15, 'clade', '反鸟类的典型：翼形适于机动飞行'),
    'Iberomesornis':       (0, 0.25, 0, 0.75, 0.15, 'clade', '同上'),
    'Concornis':           (0, 0.25, 0, 0.78, 0.15, 'clade', '同上'),
    'Vegavis':             (0.35, 0, 0, 0.80, 0.15, 'species', '雁形目基干，潜水取食'),
    'Vegavis iaai':        (0.35, 0, 0, 0.80, 0.15, 'species', '同上'),
    'Baminornis':          (0.15, 0, 0, 0.78, 0.15, 'species', '今鸟型类，短尾+胸骨龙骨'),
    'Baminornis zhenghensis': (0.15, 0, 0, 0.78, 0.15, 'species', '同上'),
    'Fujianvenator':       (0.15, 0, 0, 0.45, 0.20, 'species', '超长后肢，奔走/涉水为主，飞行能力弱'),
    'Fujianvenator prodigiosus': (0.15, 0, 0, 0.45, 0.20, 'species', '同上'),
    # 韩国鸟只有足迹（三趾型、湖滨相），是热河以外少数有遗迹证据的中生代鸟。
    # 足迹的趾间角与爪痕偏涉禽型，不攀树，落到地面或浅水边取食。
    'Koreanaornis':        (0.30, 0.08, 0, 0.35, 0.15, 'species',
                            '三趾足迹见于湖滨沉积，趾间角与爪痕偏涉禽型；按足迹推定陆地/浅水边取食'),

    # ── 有鳞类（蜥蜴）────────────────────────────────────────────
    # 热河群的两种蜥蜴都保存了完整的四肢与趾，趾长而弯、爪侧扁，是攀爬型，
    # 与现生树栖蜥蜴的趾形一致。它们吃虫，也在枝干上找虫。
    'Yabeinosaurus':       (0, 0.40, 0, 0, 0.30, 'species',
                            '热河群完整骨架；趾长而弯、爪侧扁，攀爬型；胎生证据，非穴居'),
    'Dalinghosaurus':      (0, 0.50, 0, 0, 0.30, 'species',
                            '长趾+侧扁爪，树栖型蜥蜴；体型 1 公斤，是热河群最大的食虫蜥蜴'),
}


try:
    import cn_species as _CN
except ImportError:
    import os as _os
    import sys as _sys
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    import cn_species as _CN
NUM.update(_CN.NUM)


def axes(name):
    """返回 {轴: 值}；没有记录返回 None（= 无特殊生态位，纯陆生/昼行）。"""
    row = NUM.get(name)
    if row is None and ' ' in name:
        row = NUM.get(name.split(' ')[0])
    if row is None:
        return None
    return dict(zip(AXES, row[:5]))


def vec(name):
    """返回 [aqua, arbor, burrow, volant, noct]；导出给前端用这个。"""
    a = axes(name)
    return [a[k] for k in AXES] if a else None


def tags(name):
    """按阈值还原二元标签集合（与旧 ECONICHE 的语义一致）。"""
    a = axes(name)
    if not a:
        return set()
    return {TAG_OF[k] for k in AXES if a[k] >= TAG_MIN[k]}
