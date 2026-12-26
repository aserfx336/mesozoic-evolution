# -*- coding: utf-8 -*-
"""属级性状表：体重、取食行会、觅食层、代谢档。

为什么要手工建这张表：`biota_catalog.json` 里只有属名，没有体重，没有食性。
能量模型（v2.102）算的是「一个给定体重的动物每天吃多少」，它不知道
Tyrannosaurus 是 8 t 还是 800 kg。这一层就是把「名字」接到「数」上。

── 取值纪律 ────────────────────────────────────────────────
1. 体重取**成年个体均值**，不是最大标本。Marshall et al. 2021 对霸王龙
   取 5200 kg 而非 Sue 的 8400 kg，理由是同批标本里有一半是亚成体。
   本表对大型兽脚类取成年均值，对蜥脚类取属级中位数。
2. 食性按**行会**分五类，不按分类学：herb / carn / insect / pisc / omni。
   兽脚类不等于肉食——似鸟龙、窃蛋龙、镰刀龙是杂食或植食，
   Therizinosaurus 与 Deinocheirus 的胃内容物已经证实这一点。
3. 觅食层（browse）只对植食者有意义：0=地面、1=中层、2=冠层、3=超高冠层。
   莫里森组的 Ca 同位素研究（Norris et al. 2025）证实共存植食恐龙
   按**植物部位**分化，不是按高度——所以这个轴只用来降竞争系数，
   不用来当主判据。
   第 4 档（3）只给腕龙类：腕龙肩高 5–6 m、颈可上举到 9–12 m，明显高于
   圆顶龙（最大约 5–6 m）与梁龙类（颈近水平、贴地取食）。原来的三档
   把腕龙和圆顶龙压在同一层，两者重叠 0.53、竞争系数 0.99，圆顶龙必被排除。
4. `conf` 标这条数据的可靠度：
   - `species`：该属有专门的体重研究
   - `clade`：按科/亚科均值外推（如 Titanosauria）
   - `analog`：按现生同类外推（小型哺乳类、鸟类）

数据来源：主要体重估计汇总自 Benson et al. 2014（恐龙体重数据库）、
Campione & Evans 2012（体积法）、Marshall et al. 2021（霸王龙）、
以及各属原始描述。数值精确到两位有效数字——再精确是假精度。
"""

# 字段：zh 中文名, m 体重 kg, g 行会, b 觅食层, c 类群, conf 可靠度
# 行会：herb 植食 / carn 肉食 / insect 食虫 / pisc 鱼食 / omni 杂食
TRAITS = {
    # ── 大型兽脚类 ────────────────────────────────────────────
    'Tyrannosaurus':        ('霸王龙',      8000, 'carn', 0, '兽脚类', 'species'),
    'Tarbosaurus':          ('特暴龙',      5000, 'carn', 0, '兽脚类', 'species'),
    'Daspletosaurus':       ('达斯布雷龙',  3000, 'carn', 0, '兽脚类', 'species'),
    'Albertosaurus':        ('阿尔伯塔龙',  2500, 'carn', 0, '兽脚类', 'species'),
    'Gorgosaurus':          ('蛇发女怪龙',  2500, 'carn', 0, '兽脚类', 'species'),
    'Allosaurus':           ('异特龙',      1500, 'carn', 0, '兽脚类', 'species'),  # **2025 年修订**：俄克拉何马 Kenton 采石场的"食蜥王龙"材料是嵌合体——正模椎弓归梁龙科蜥脚类，兽脚类部分另立 *A. anax*（王异特龙）；`Saurophaganax` 判疑名，故本库不收
    'Torvosaurus':          ('蛮龙',        2000, 'carn', 0, '兽脚类', 'species'),  # **2026 年修订**：葡萄牙的 T. gurneyi 缺乏可鉴别特征，视为 T. tanneri 的同物异名——坦氏蛮龙因此是除脆弱异龙外第二种横跨晚侏罗欧洲与北美的巨型兽脚类
    'Carcharodontosaurus':  ('鲨齿龙',      6000, 'carn', 0, '兽脚类', 'species'),
    'Spinosaurus':          ('棘龙',        7000, 'pisc', 0, '兽脚类', 'species'),
    'Siamosaurus':          ('暹罗龙',      2000, 'pisc', 0, '兽脚类', 'clade'),
    'Baryonyx':             ('重爪龙',      1500, 'pisc', 0, '兽脚类', 'species'),
    'Neovenator':           ('新猎龙',      1500, 'carn', 0, '兽脚类', 'species'),
    'Yangchuanosaurus':     ('永川龙',      3000, 'carn', 0, '兽脚类', 'species'),
    'Cryolophosaurus':      ('冰脊龙',       500, 'carn', 0, '兽脚类', 'species'),
    'Dilophosaurus':        ('双脊龙',       400, 'carn', 0, '兽脚类', 'species'),
    'Ceratosaurus':         ('角鼻龙',       700, 'carn', 0, '兽脚类', 'species'),
    'Majungasaurus':        ('玛君龙',      1000, 'carn', 0, '兽脚类', 'species'),
    'Carnotaurus':          ('食肉牛龙',    1500, 'carn', 0, '兽脚类', 'species'),
    'Abelisaurus':          ('阿贝力龙',    1500, 'carn', 0, '兽脚类', 'species'),
    'Giganotosaurus':       ('南方巨兽龙',  8000, 'carn', 0, '兽脚类', 'species'),
    'Rajasaurus':           ('印度龙',      1500, 'carn', 0, '兽脚类', 'clade'),
    'Australovenator':      ('南方猎龙', 500, 'carn', 0, '兽脚类', 'species'),
    'Fukuiraptor':          ('福井盗龙',     200, 'carn', 0, '兽脚类', 'species'),
    'Lourinhanosaurus':     ('洛里尼扬龙',   500, 'carn', 0, '兽脚类', 'clade'),
    'Elaphrosaurus':        ('轻龙',         200, 'omni', 0, '兽脚类', 'species'),
    'Guanlong':             ('冠龙',         100, 'carn', 0, '兽脚类', 'species'),
    'Yutyrannus':           ('羽王龙',      1400, 'carn', 0, '兽脚类', 'species'),
    'Utahraptor':           ('犹他盗龙',     500, 'carn', 0, '兽脚类', 'species'),
    'Deinonychus':          ('恐爪龙',        70, 'carn', 0, '兽脚类', 'species'),
    'Velociraptor':         ('伶盗龙',        15, 'carn', 0, '兽脚类', 'species'),
    'Microraptor':          ('小盗龙',         1, 'carn', 0, '兽脚类', 'species'),
    'Troodon':              ('伤齿龙',        50, 'omni', 0, '兽脚类', 'species'),
    'Anchiornis':           ('近鸟龙',      0.11, 'carn', 0, '兽脚类', 'species'),
    'Xiaotingia':           ('晓廷龙',         1, 'carn', 0, '兽脚类', 'species'),
    'Sinosauropteryx':      ('中华龙鸟',       1, 'carn', 0, '兽脚类', 'species'),  # **2025 年修订**：汪筱林等据新材料重新启用「中华鸟龙科」Sinosauropterygidae，并废弃美颌龙科在热河类群中的用法——美颌龙科的模式属长足美颌龙可能不属虚骨龙类
    'Scipionyx':            ('棒爪龙',       5, 'carn', 0, '兽脚类', 'species'),
    'Coelophysis':          ('腔骨龙',        20, 'carn', 0, '兽脚类', 'species'),
    'Herrerasaurus':        ('埃雷拉龙',     200, 'carn', 0, '兽脚类', 'species'),
    'Eoraptor':             ('始盗龙',        10, 'omni', 0, '兽脚类', 'species'),
    'Staurikosaurus':       ('南十字龙',      30, 'carn', 0, '兽脚类', 'species'),
    'Buriolestes':          ('布氏盗龙',  10, 'omni', 0, '兽脚类', 'species'),
    'Pisanosaurus':         ('皮萨诺龙',      10, 'herb', 0, '鸟臀类', 'species'),
    'Saturnalia':           ('农神龙',        10, 'omni', 0, '蜥脚形类', 'species'),
    'Plateosaurus':         ('板龙',         700, 'herb', 1, '蜥脚形类', 'species'),

    # ── 似鸟龙 / 窃蛋龙 / 镰刀龙 / 镰刀龙类 ──────────────────
    'Deinocheirus':         ('恐手龙',      6000, 'omni', 0, '兽脚类', 'species'),
    'Falcarius':            ('铸镰龙', 100, 'herb', 1, '兽脚类', 'species'),  # 镰刀龙类早期基干属，非 Therizinosaurus
    'Therizinosaurus':      ('镰刀龙',      5000, 'herb', 2, '兽脚类', 'species'),
    'Shuvuuia':             ('鸟面龙',       3.5, 'insect', 0, '兽脚类', 'species'),
    # Citipati 比 Oviraptor 大得多（2.5–3 m 对 1.6–2 m），此前两者都按 35–40 kg
    # 写，等于把两种同域同食性的窃蛋龙科压成同一个体重点，竞争重叠 0.965，
    # 必然被排除掉一个。按 Paul 2010 / Persons & Currie 的体型重建取 80 kg。
    #
    # 食性记 'herb' 而不是 'omni'：窃蛋龙类无齿、具喙、下颌深而短、咬肌附着面
    # 极大，Zanno & Makovicky 2011（PNAS 108:232）把它们归入植食性形态类群；
    # 本模块开头的说明也早写了「窃蛋龙是杂食或植食」。记 'omni' 时模型给它
    # 的承载力被肉食通道卡在 1.4M（同区原角龙 29M），于是它在任何有大型
    # 植食者的区里都进不来——这不是生态结论，是「杂食者被按肉食算容量」
    # 的算法副作用。
    'Citipati':             ('葬火龙',        80, 'herb', 0, '兽脚类', 'species'),
    'Oviraptor':            ('窃蛋龙',        35, 'herb', 0, '兽脚类', 'species'),
    'Limusaurus':           ('泥潭龙',        15, 'herb', 0, '兽脚类', 'species'),
    # 似鸟龙类按植食记：无齿、角质喙、磨石胃（gastroliths），Barrett 2005
    # 综述认为似鸟龙形类以植物为主食；Zanno & Makovicky 2011 把它们归入
    # 植食性形态类群。'omni' 会让模型把它的承载力按肉食通道算（1.4M 级），
    # 结果它连纳摩盖特这样的大型植食者群落都进不去。
    'Gallimimus':           ('似鸡龙',       450, 'herb', 0, '兽脚类', 'species'),
    'Mononykus':            ('单爪龙',         3, 'insect', 0, '兽脚类', 'species'),

    # ── 蜥脚类 ────────────────────────────────────────────────
    'Brontosaurus':         ('雷龙',       15000, 'herb', 1, '蜥脚类', 'species'),
    'Apatosaurus':          ('迷惑龙',     18000, 'herb', 1, '蜥脚类', 'species'),
    'Diplodocus':           ('梁龙',       12000, 'herb', 1, '蜥脚类', 'species'),
    'Camarasaurus':         ('圆顶龙',     15000, 'herb', 2, '蜥脚类', 'species'),
    'Cetiosaurus':          ('鲸龙',       10000, 'herb', 1, '蜥脚类', 'species'),
    'Argentinosaurus':      ('阿根廷龙',   60000, 'herb', 1, '蜥脚类', 'species'),
    'Brachiosaurus':        ('腕龙',       35000, 'herb', 3, '蜥脚类', 'species'),
    'Giraffatitan':         ('长颈巨龙',   30000, 'herb', 3, '蜥脚类', 'species'),
    'Rebbachisaurus':       ('雷巴齐斯龙',  7000, 'herb', 0, '蜥脚类', 'species'),
    'Shunosaurus':          ('蜀龙',        3000, 'herb', 1, '蜥脚类', 'species'),
    'Omeisaurus':           ('峨眉龙',     10000, 'herb', 2, '蜥脚类', 'species'),
    'Lufengosaurus':        ('禄丰龙',      1800, 'herb', 1, '蜥脚类', 'species'),
    'Massospondylus':       ('大椎龙',       500, 'herb', 1, '蜥脚类', 'species'),
    'Kotasaurus':           ('科塔龙',      9000, 'herb', 2, '蜥脚类', 'species'),
    # ── 印度 Kota 组（早侏罗世 183–178 Ma）补全 ─────────────────
    # 原 bt_kota 条目只有 Kotasaurus + Barapasaurus 两个蜥脚类，印度区物种池
    # 贫乏（183/178 Ma 35% 的区只有 2 个物种）。按 Kota 组真实化石补：
    #   兽脚类：Dandakosaurus（大型坚尾龙类，nomen dubium 但「大型肉食恐龙」
    #           的类群与体型有据，Molina-Pérez & Larramendi 2016 估 10 m / 2.3 t）
    #   哺乳类：Kotatherium / Indotherium / Indozostrodon（三个命名属，食虫，
    #           体型参照同类的 Morganucodon / Megazostrodon 量级）
    'Dandakosaurus':        ('丹达寇龙',    2300, 'carn', 0, '兽脚类', 'clade'),
    'Kotatherium':          ('科塔兽',      0.01, 'insect', 0, '哺乳形类', 'species'),
    'Indotherium':          ('印度兽',      0.03, 'insect', 0, '哺乳形类', 'species'),
    'Indozostrodon':        ('印度带齿兽', 0.03, 'insect', 0, '哺乳形类', 'species'),
    # ── 印度科塔组补遗（下段辛涅缪尔—普林斯巴赫 / 上段托阿尔）──────────
    # 清单来自 Bandyopadhyay & Roy Chowdhury 1996、Bandyopadhyay & Sengupta 2006 综述，
    # 以及 Prasad & Manhas 的微体系列（Palaeontol. Electronica 2007 有完整名录）。
    # **关键分层**：Barapasaurus / Kotasaurus / 楔齿蜥 / Kotatherium 产下段（~196–184），
    # Trishulotherium / 龟 / 翼龙产上段（~182–174）——库内原先一律记 183–175，是错的。
    'Rebbanasaurus':        ('', 0.1, 'insect', 0, '喙头类', 'species'),  # 印度科塔组下段；**楔齿蜥类**，Evans et al. 2001 命名；仅知颌骨与牙齿，齿列有前倾的节状结构
    'Godavarisaurus':       ('', 0.15, 'insect', 0, '喙头类', 'species'),  # 印度科塔组下段；**楔齿蜥类**，Evans et al. 2001 命名；与 Rebbanasaurus 同层，靠齿骨形态区分
    'Bharatagama':          ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 印度科塔组下段；**有鳞类**，Evans et al. 2002 命名；种名 rebbanensis 取自产地；颌骨细弱、牙齿单尖
    'Paikasisaurus':        ('', 0.1, 'insect', 0, '有鳞类', 'species'),  # 印度科塔组下段；**有鳞类**，Yadagiri 1986 命名；仅知颌骨碎片，与 Bharatagama 同层
    'Paikasigudodon':       ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 印度科塔组上段（Paikasigudem 村）；**巨带齿兽科**（Megazostrodontidae），原名 Kotatherium yadagirii，2002 年独立成属；仅知一枚上臼齿
    'Trishulotherium':      ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 印度科塔组上段；**对称齿兽类**，Yadagiri 1984 命名；仅知一枚下臼齿，三主尖排列紧密
    'Nakunodon':            ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 印度科塔组上段；**双齿兽科**（Amphidontidae），Yadagiri 1985 命名；仅知一枚上臼齿；Averianov 2002 认为其位置未定
    'Gondtherium':          ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 印度科塔组上段；**柱齿兽科**（Docodontidae），Prasad & Manhas 2001 命名；臼齿有宽大的磨蚀面，与同层 Dyskritodon 的切割型齿形成取食分化
    'Godavariodon':         ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 印度科塔组上段；**柱齿兽科**，Prasad 2003 命名；与 Gondtherium 同层
    'Indobaatar':           ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 印度科塔组上段；**始兽科**（Eobaataridae）多瘤齿兽，Parmar et al. 2013 命名；仅知一枚上前臼齿——若归属正确，是印度板块最早的多瘤齿兽
    'Indochelys':           ('', 1, 'omni', 0, '龟类', 'species'),  # 印度科塔组上段；**隐颈龟类**，Datta et al. 2000 命名；仅知甲壳，是印度最早的确切龟类
    # ── 摩洛哥 Toundoute 陆相层（Azilal 组 / Tafraout 群，托阿尔—早阿伦期）──
    # 非洲唯一的托阿尔期蜥脚类产地，也是全冈瓦纳同期仅有的几处之一。
    'Tazoudasaurus':        ('', 8000, 'herb', 0, '蜥脚类', 'species'),  # 摩洛哥高阿特拉斯 Toundoute 陆相层（托阿尔 183–174）；**火山齿龙科**（Vulcanodontidae），Allain et al. 2004 命名；**非洲唯一命名的托阿尔期蜥脚类**；已采 600 余件骨骼、至少 10 个个体的幼年—成年系列，是早期蜥脚类里解剖学最完整的一种；下颌保留原蜥脚型特征、牙齿呈匙状并有 V 形磨蚀面
    'Berberosaurus':        ('', 400, 'carn', 0, '兽脚类', 'species'),  # 摩洛哥高阿特拉斯 Toundoute 陆相层（托阿尔）；**角鼻龙类**，Allain et al. 2007 命名；正模为部分头后骨架；**可能是已知最早的角鼻龙类**，也是北非最早正式命名的大型兽脚类（Allain et al. 2007, Geobios）
    # ── 西班牙拉斯奥亚斯补遗（La Huérguina 组，巴列姆 130–125）──────
    # 单元原先只有 4 个条目（三种鸟 + 一种哺乳），而 PBDB 全表 53 属。
    # 筛掉 17 种鱼，补 20 个陆生/淡水属——含 Concavenator、Pelecanimimus、
    # Eoalulavis 三个世界级标本，它们此前完全不在库里。
    'Concavenator':        ('昆卡猎龙', 500, 'carn', 0, '兽脚类', 'species'),  # 西班牙拉斯奥亚斯（La Huérguina 组，巴列姆 130–125）；**鲨齿龙类**，Ortega et al. 2010, Nature 467:203 命名；正模近乎完整；**背椎神经棘在第 10–11 背椎处骤然拉高形成驼峰**，功能不明（展示/脂肪储存皆有说法）；尺骨上有**一排羽茎瘤**——若解释正确，是大型兽脚类有羽毛结构的早期证据之一
    'Pelecanimimus':       ('', 30, 'omni', 0, '兽脚类', 'species'),  # 西班牙拉斯奥亚斯；**新颌龙类**，Pérez-Moreno et al. 1994, Nature 370:363 命名；**牙齿 220 枚以上，是已知兽脚类里最多的**，且分大小两型；下颌有喉囊状软组织印痕；前肢短、第三指退化
    'Eoalulavis':          ('', 0.05, 'carn', 0, '鸟类', 'species'),  # 西班牙拉斯奥亚斯；**反鸟类**，Sanz et al. 1996, Nature 382:356 命名；**第一件保存小翼羽（alula）的化石鸟**——这个结构让低速飞行时的升力控制成为可能，是把鸟类飞行能力往前推的关键标本
    'Crusafontia':         ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 西班牙拉斯奥亚斯与 Uña；**干群兽类（Dryolestidae）**，Krebs 1969 命名；仅知牙齿与颌骨
    'Eobaatar':            ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 西班牙拉斯奥亚斯与蒙古；**始兽科（Eobaataridae）的命名属**，多瘤齿兽型；牙齿粗短带瘤状脊
    'Galveodon':           ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 西班牙拉斯奥亚斯；**柱齿兽类（Docodonta）**，单型 G. nannothus；仅知牙齿
    'Hoyalacerta':         ('', 0.02, 'insect', 0, '有鳞类', 'species'),  # 西班牙拉斯奥亚斯；**石龙子型硬皮蜥**，Evans & Barbadillo 1997 命名；正模为一件近乎完整的骨架，腹部保存皮骨板
    'Jucaraseps':          ('', 0.01, 'insect', 0, '有鳞类', 'species'),  # 西班牙拉斯奥亚斯；**有鳞类**，Bolet & Evans 2012 命名；**该产地最小的爬行类**（约 5 cm），头骨相对身体极小
    'Meyasaurus':          ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 西班牙拉斯奥亚斯与蒙特塞克；**石龙子型硬皮蜥**，Vidal 1915 命名；该产地最常见的蜥蜴之一
    'Scandensia':          ('', 0.03, 'insect', 0, '有鳞类', 'species'),  # 西班牙拉斯奥亚斯；**有鳞类**，Evans & Barbadillo 1998 命名；**四肢细长、趾爪弯曲，被解释为攀爬型**——中生代小型蜥蜴里少见的树栖适应
    'Hoyasemys':           ('', 0.5, 'omni', 0, '龟类', 'species'),  # 西班牙拉斯奥亚斯；**真隐颈龟类**，Pérez-García et al. 2011 命名；正模含完整甲壳与头骨，是该产地唯一的龟
    'Cassissuchus':        ('', 20, 'carn', 0, '鳄形类', 'species'),  # 西班牙拉斯奥亚斯；**阿托波鳄科**，Buscalioni 2017 命名；吻短、齿粗，陆生小型伏击型；正模含近乎完整的头骨
    'Montsecosuchus':      ('', 50, 'carn', 0, '鳄形类', 'species'),  # 西班牙拉斯奥亚斯与蒙特塞克；**阿托波鳄科**，Buscalioni & Sanz 1988 命名；与 Cassissuchus 同层，靠体型与吻部比例区分
    'Sabresuchus':         ('', 100, 'carn', 0, '鳄形类', 'species'),  # 西班牙拉斯奥亚斯；**西丰鳄类**，Buscalioni et al. 2008 命名；**齿冠侧扁带锯齿、前后缘均有利刃**，是特化的陆生捕食型鳄
    'Unasuchus':           ('', 20, 'carn', 0, '鳄形类', 'species'),  # 西班牙拉斯奥亚斯；**阿托波鳄科**，Brinkmann 1992 命名；仅知颌骨与皮骨板
    'Gracilibatrachus':    ('', 0.03, 'insect', 0, '两栖类', 'species'),  # 西班牙拉斯奥亚斯；**无尾目（盘舌蟾类）**，单型 G. avallei；体形细长、后肢长，善跳
    'Hylaeobatrachus':     ('', 0.05, 'insect', 0, '两栖类', 'species'),  # 西班牙拉斯奥亚斯与比利时伯尼萨尔；**蝾螈**，Dollo 1884 命名；**幼态持续、终生保留外鳃**，与现生洞螈同型；两个产地相隔 5 Myr 且分属不同陆块，是西欧—伊比利亚交换的证据
    'Iberobatrachus':      ('', 0.03, 'insect', 0, '两栖类', 'species'),  # 西班牙拉斯奥亚斯；**无尾目**，单型 I. angeloi
    'Valdotriton':         ('', 0.02, 'insect', 0, '两栖类', 'species'),  # 西班牙拉斯奥亚斯；**蝾螈（Salamandroidea）**，Evans & Milner 1996 命名；**与同层 Hylaeobatrachus 相反，它完成了变态、不保留外鳃**——两种蝾螈在同一水体里采取了不同的生活史策略
    'Wealdenbatrachus':    ('', 0.05, 'insect', 0, '两栖类', 'species'),  # 西班牙拉斯奥亚斯；**无尾目**，单型 W. jucarensis；属名指其与英国韦尔登群蛙类的相似
    # ── 葡萄牙吉马罗塔补遗（Alcobaça 组，启莫里 155–150）────────────
    # 全库最厚的侏罗纪微体哺乳点：PBDB 54 属里 15 种保罗肖法兽科、5 种干群兽类。
    # 单元原只有 9 个条目。筛掉 3 鱼、3 足迹、1 海生鳄、1 异名后补 28 属。
    'Aviatyrannis':        ('', 10, 'carn', 0, '兽脚类', 'species'),  # 葡萄牙吉马罗塔（Alcobaça 组，启莫里 155–150）；**暴龙超科**，Rauhut 2003 命名；仅知髂骨与牙齿；**是暴龙类在侏罗纪的少数记录之一**，说明该类群在晚侏罗已进入欧洲
    'Lourinhasaurus':      ('', 15000, 'herb', 0, '蜥脚类', 'species'),  # 葡萄牙吉马罗塔与洛里尼扬；**喀麦隆龙科（Camarasauridae）**，Dantas et al. 1998 命名；正模含部分头后骨架，是伊比利亚晚侏罗最常见的蜥脚类之一
    'Knoetschkesuchus':    ('', 5, 'carn', 0, '鳄形类', 'species'),  # 葡萄牙吉马罗塔（K. guimarotae）与德国 Langenberg（K. langenbergensis）；**阿托波鳄科**，Schwarz et al. 2017 命名；**同一属跨伊比利亚与中欧两地**，是该科在晚侏罗的少数完好材料；体型小、吻短，陆生—半水生
    'Lisboasaurus':        ('', 0.1, 'insect', 0, '有鳞类', 'species'),  # 葡萄牙吉马罗塔；**有鳞类（石龙子型）**，Seiffert 1973 命名；最初被当成鳄，后据颌骨与牙齿改归蜥蜴
    'Marmoretta':          ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 葡萄牙吉马罗塔与英国；**鳞龙形类**，Evans 1991 命名；体形似现生楔齿蜥但更小，是该类群在侏罗纪的少见记录
    'Saurillodon':         ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 葡萄牙吉马罗塔；**副斑蜥科（Paramacellodidae）**，Seiffert 1973 命名；仅知颌骨与皮骨板
    'Portugalophis':       ('', 0.2, 'carn', 0, '有鳞类', 'species'),  # 葡萄牙吉马罗塔；**蛇类（Ophidia）**，Caldwell et al. 2015 命名；正模为一段颌骨与椎骨；**是已知最早的蛇之一**——它的存在把蛇类的起源推到中侏罗，且支持「蛇类起源于陆生穴居蜥蜴」而非海生
    'Platychelys':         ('', 5, 'omni', 0, '龟类', 'species'),  # 葡萄牙吉马罗塔与德国索伦霍芬；**平胸龟科（Platychelyidae）的命名属**，Wagner 1853 命名；甲壳极扁、颈不能完全缩回，水生
    'Peltochelys':         ('', 1, 'omni', 0, '龟类', 'species'),  # 葡萄牙吉马罗塔与比利时伯尼萨尔；**Compsemydidae**，Dollo 1884 命名；甲壳薄、具中棱
    'Craspedochelys':      ('', 5, 'omni', 0, '龟类', 'species'),  # 葡萄牙吉马罗塔；**蛇颈龟科（Plesiochelyidae）**，Bräm 1965 命名；甲壳厚重，河口—潟湖环境
    'Dryolestes':          ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔与美国莫里森组；**干群兽科（Dryolestidae）的命名属**，Marsh 1878 命名；臼齿三主尖呈剪切型，是侏罗纪最常见的微体哺乳之一
    'Guimarotodus':        ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**干群兽科**，Martin 1999 命名；仅知牙齿
    'Krebsotherium':       ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**干群兽科**，Martin 1999 命名；与 Dryolestes 同层
    'Drescheratherium':    ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**Paurodontidae**（干群兽类），Martin 1999 命名；下颌细弱、齿数减少
    'Nanolestes':          ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**枝兽类（Cladotheria）**，Martin 2002 命名；体型极小，是吉马罗塔最小的哺乳之一
    'Paulchoffatia':       ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**保罗肖法兽科（Paulchoffatiidae）的命名属**，Kühne 1961 命名；多瘤齿兽型，门齿粗壮、前臼齿呈剪切刃——吉马罗塔动物群的主体
    'Kuehneodon':          ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**保罗肖法兽科**，Hahn 1969 命名；该科种数最多的属之一
    'Guimarotodon':        ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**保罗肖法兽科**，Hahn 1969 命名；属名取自产地
    'Henkelodon':          ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**保罗肖法兽科**，Hahn 1987 命名；仅知牙齿
    'Kielanodon':          ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**保罗肖法兽科**，Hahn 1987 命名；种名纪念波兰古哺乳动物学家 Zofia Kielan-Jaworowska
    'Meketibolodon':       ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**保罗肖法兽科**，Hahn 1993 命名；仅知牙齿
    'Meketichoffatia':     ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**保罗肖法兽科**，Hahn 1993 命名；与 Meketibolodon 同层
    'Parachoffatia':       ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**保罗肖法兽科**，Hahn & Hahn 1998 命名；属名「旁肖法兽」指其与 Paulchoffatia 的形态接近
    'Plesiochoffatia':     ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**保罗肖法兽科**，Hahn & Hahn 1999 命名
    'Pseudobolodon':       ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**保罗肖法兽科**，Hahn 1977 命名；臼齿脊形似 Bolodon 但更粗
    'Renatodon':           ('', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**保罗肖法兽科**，Hahn 2001 命名；该科最小的成员之一
    'Bathmochoffatia':     ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**保罗肖法兽科**，Hahn & Hahn 1998 命名；属名「阶梯肖法兽」指其臼齿的阶梯状磨蚀面
    'Proalbionbaatar':     ('', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙吉马罗塔；**Albionbaataridae**，Hahn & Hahn 1998 命名；**把该科从英国 Purbeck 往前推到启莫里期**，是这类多瘤齿兽最早的记录
    # ── 英国巴通期（Forest Marble / Kilmaluag，168–165）──────────────
    # 基尔林顿—塞伦塞斯特的「石燕灰岩」筛洗层，是**全库最老的微体脊椎层之一**：
    # 最早的蝾螈（Marmorerpeton）、最早的蛇之一（Eophis）、最早的哺乳形类保存
    # （Amphitherium，1818 年就被研究过）。全部 <500 g，除 Cardiodon 一种蜥脚类。
    'Amphitherium':        ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble（巴通 168–165）；**Amphitheriidae 的命名属**，Broderip 1828 命名；**最早被科学描述的中生代哺乳动物**——正模下颌早在 1812 年就采到，Cuvier 看过但认为是负鼠；臼齿有 8–10 个尖，形态介于摩根齿兽与兽类之间
    'Balnealacerta':       ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 英国 Forest Marble；**有鳞类**，种名 silvestris =「林中」；仅知颌骨与椎骨
    'Bellairsia':          ('', 0.02, 'insect', 0, '有鳞类', 'species'),  # 英国 Forest Marble 与苏格兰 Kilmaluag；**有鳞类基干**，Evans 1998 命名；正模近乎完整，2022 年 CT 重建显示它已具备有鳞类的颅顶结构，但还保留一些双孔类祖征
    'Borealestes':         ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble 与 Kilmaluag；**柱齿兽科（Docodonta）**，Waldman & Savage 1972 命名；**苏格兰 Skye 的第一件中生代哺乳动物**；臼齿有宽大的磨蚀面（PBDB 误标为硬骨鱼）
    'Cardiodon':           ('', 5000, 'herb', 0, '蜥脚类', 'species'),  # 英国 Forest Marble；**真蜥脚类基干**，Owen 1841 命名；仅知牙齿——**英国最早命名的恐龙之一**，属名「心齿」指齿冠横切面呈心形；与 Cetiosaurus 同层，长期被视为其后备名
    'Cyrtlatherium':       ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble；**柱齿兽科**，单型 C. canei；仅知牙齿
    'Eodiscoglossus':      ('', 0.02, 'insect', 0, '两栖类', 'species'),  # 英国 Forest Marble（西班牙与北美另有种）；**盘舌蟾科**，Vidal 1915 命名；**已知最早的无尾类之一**；本单元只收巴通期的材料
    'Eophis':              ('', 0.05, 'carn', 0, '有鳞类', 'species'),  # 英国 Forest Marble；**蛇类（Ophidia）**，Caldwell et al. 2015 命名；单型 E. underwoodi；**已知最早的蛇之一**——仅知一段下颌与椎骨，但已具备蛇式的颌骨联结；与同期葡萄牙的 Portugalophis 一起把蛇类起源推到中侏罗
    'Hahnotherium':        ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble；**Hahnotheriidae 的命名属**，多瘤齿兽型；臼齿脊形独特，仅知牙齿
    'Kermackodon':         ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble 与 White Limestone；**Kermackodontidae 的命名属**，单型 K. oxfordensis；属名纪念 Kermack 夫妇（英国中生代哺乳研究的奠基者）；牙齿多瘤齿兽型但颌骨保留祖征
    'Krusatodon':          ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble 与 Kilmaluag；**柱齿兽科**，Sigogneau-Russell 2003 命名；2024 年一项研究据牙齿生长线推断它的**寿命约 7 年、生长慢于现生小型哺乳**（Panciroli et al. 2024）
    'Marmorerpeton':       ('', 0.1, 'insect', 0, '两栖类', 'species'),  # 英国 Forest Marble 与 Kilmaluag；**已知最早的蝾螈之一**，Evans et al. 1988 命名；正模含颌骨与脊椎，椎体为双凹型；比现生蝾螈更粗壮，可能半水生
    'Oxiella':             ('', 0.03, 'insect', 0, '有鳞类', 'species'),  # 英国 Forest Marble；**有鳞类**，单型 O. tenuis；种名「细弱」指其极细的颌骨
    'Palaeoxonodon':       ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble 与 White Limestone；**干群兽类**，Freeman 1979 命名；仅知牙齿，臼齿三主尖呈剪切型
    'Paritatodon':         ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble 与 White Limestone；**柱齿兽科（Tegotheriidae）**，Martin & Averianov 2010 命名；仅知牙齿
    'Phascolotherium':     ('', 0.05, 'carn', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble；**Amphilestidae**，Owen 1838 命名；**最早被命名的三种中生代哺乳之一**（同期 Ward 的 Amphitherium、Owen 的 Phascolotherium）；臼齿尖高、剪切型，食虫偏肉
    'Simpsonodon':         ('', 0.04, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble 与 White Limestone；**柱齿兽科（Simpsonodontidae）**，Kermack et al. 1987 命名；属名纪念 George Gaylord Simpson
    'Stereognathus':       ('', 0.5, 'herb', 0, '兽孔类', 'species'),  # 英国 Forest Marble（蒙古阿普特另有种）；**三列齿兽类（Tritylodontidae）**，Charlesworth 1855 命名；**该类群在侏罗纪的最后代表之一**；颊齿有复杂的横脊，专司磨碎植物；是英国巴通期体型最大的陆生动物之一（PBDB 误标为硬骨鱼/杯龙类）
    'Stylidens':           ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble；**摩干齿兽类（Morganucodonta）**，单型 S. hookeri；仅知牙齿
    'Wareolestes':         ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble 与 Kilmaluag；**巨带齿兽科（Megazostrodontidae）**，Freeman 1979 命名；仅知牙齿
    'Woodeatonia':         ('', 0.01, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Forest Marble 与 White Limestone；**哺乳形类**，单型 W. parva；种名「小」，是该层最小的哺乳之一
    'Ceoptera':            ('', 1, 'pisc', 0, '翼龙类', 'species'),  # 苏格兰 Kilmaluag（巴通 168–165）；**达尔文翼龙类（Darwinoptera）**，Martin-Silverstone et al. 2025 命名；**苏格兰第二件翼龙、Skye 岛第一件**；正模含部分骨架与翼，翼展约 1.5 m
    'Eileanchelys':        ('', 1, 'omni', 0, '龟类', 'species'),  # 苏格兰 Kilmaluag；**已知最早的水生龟之一**，Anquetin et al. 2009 命名；正模含近乎完整的骨架与甲壳，**中耳结构显示它已适应水下听觉**——这是龟类回到水中的最早解剖证据
    # ── 蒙古 Dzunbain 组（科布多，阿普特 120–110）───────────────────
    # 蒙古西部 Khovd 的湖相灰绿色泥岩。**是亚洲早白垩最完整的微体脊椎组合**：
    # 7 种哺乳形类（含最早的兽类之一 Kielantherium、真兽类 Prokennalestes）
    # 与 7 种蜥蜴同层，另有剑龙类与甲龙类各一种。
    'Arginbaatar':         ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 蒙古 Dzunbain 组（阿普特 120–110）；**多瘤齿兽（Arginbaataridae 命名属）**，Trofimov 1980 命名；仅知牙齿，臼齿脊形独特
    'Arguimus':            ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 蒙古 Dzunbain 组；**哺乳形类**，单型 A. khosbajari；仅知牙齿
    'Gobiotheriodon':      ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 蒙古 Dzunbain 组（印度 Quilon 另有记录）；**干群兽类**，Trofimov 1980 命名；原名 Gobiodon 被鱼占用，1990 年代改名
    'Hovurlestes':         ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 蒙古 Dzunbain 组；**哺乳形类**，单型 H. noyon；种名取自蒙古语「王子」
    'Kielantherium':       ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 蒙古 Dzunbain 组；**兽类（Theria）**，Dashzeveg 1975 命名；**已知最早的兽类之一**——仅知牙齿，但三角齿形态已具兽类的磨切两用结构
    'Monobaatar':          ('', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 蒙古 Dzunbain 组；**多瘤齿兽（Eobaataridae）**，单型 M. mimicus；种名「拟态」指其牙齿与始兽相似
    'Prokennalestes':      ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 蒙古 Dzunbain 组；**真兽类**，Kielan-Jaworowska & Dashzeveg 1989 命名；**已知最早的真兽类之一**——仅知颌骨与牙齿，但齿式为原始的三尖型
    'Gurvelus':            ('', 0.02, 'insect', 0, '有鳞类', 'species'),  # 蒙古 Dzunbain 组；**有鳞类**，单型 G. khangaicus；仅知颌骨
    'Hoburogekko':         ('', 0.02, 'insect', 0, '有鳞类', 'species'),  # 蒙古 Dzunbain 组；**壁虎类**，单型 H. suchanovi；**已知最早的壁虎之一**，正模为一件近乎完整的颅骨
    'Hodzhakulia':         ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 蒙古 Dzunbain 组与乌兹别克 Khodzhakul（到 94）；**有鳞类**，Nessov 1985 命名；仅知颌骨
    'Khereidia':           ('', 0.03, 'insect', 0, '有鳞类', 'species'),  # 蒙古 Dzunbain 组；**有鳞类**，单型 K. aptiana；种名指阿普特期
    'Naimanosaurus':       ('', 0.03, 'insect', 0, '有鳞类', 'species'),  # 蒙古 Dzunbain 组；**有鳞类**，单型 N. dinosauroaequalis；属名易误认为恐龙，实为蜥蜴
    'Palaeoxanta':         ('', 0.03, 'insect', 0, '有鳞类', 'species'),  # 蒙古 Dzunbain 组；**有鳞类（Xantusiidae 近缘）**，单型 P. conicodentata；牙齿锥形
    'Paradorsetisaurus':   ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 蒙古 Dzunbain 组；**有鳞类（Dorsetisauridae）**，单型 P. postumus；与英国的 Dorsetisaurus 近缘——早白垩欧亚陆路连通的证据
    'Kirgizemys':          ('', 2, 'omni', 0, '龟类', 'species'),  # 蒙古 Dzunbain 组（吉尔吉斯、韩国、西伯利亚另有记录，属级 137–94）；**隐颈龟类**，Nessov & Khosatzky 1973 命名；甲壳较扁
    'Mongolostegus':       ('', 1500, 'herb', 0, '剑龙类', 'species'),  # 蒙古 Dzunbain 组；**剑龙科**，Tumanova & Alifanov 2018 命名；正模含部分骨架与骨板；**亚洲早白垩罕见的剑龙类**
    'Shamosaurus':         ('', 2000, 'herb', 0, '甲龙类', 'species'),  # 蒙古 Dzunbain 组；**甲龙科（Shamosaurinae 命名属）**，Tumanova 1983 命名；正模含颅骨与部分甲壳；与后期甲龙类相比颅骨较短宽
    # ── 瑞士 Reuchenette 组（汝拉，启莫里 157–149）──────────────────
    # 汝拉山北麓的礁后潟湖相。只收 3 个陆生/淡水属：足迹 6 个与海生 5 个不收。
    'Amanzia':              ('', 10000, 'herb', 0, '蜥脚类', 'species'),  # 瑞士 Reuchenette 组（启莫里 155–152）；**图里亚龙类**，Schwarz et al. 2020 命名；原名 Cetiosaurus greppini；正模含部分骨架，是瑞士唯一的蜥脚类
    'Jurassichelon':        ('', 2, 'omni', 0, '龟类', 'species'),  # 瑞士 Reuchenette 组（启莫里 152–149）；**阔胸龟类（Eucryptodira）**，Joyce et al. 2015 命名；甲壳较扁，颈短
    'Portlandemys':         ('', 5, 'omni', 0, '龟类', 'species'),  # 瑞士 Reuchenette 组与英国 Portland Stone（启莫里 152–143）；**阔胸龟类**，Gaffney 1975 命名；甲壳厚重、颈不能完全缩回
    # ── 印度拉梅塔组补遗（马斯特里赫特 70–66）────────────────────
    # 拉梅塔组是印度晚白垩唯一的陆相脊椎层，也是**印度板块在白垩纪末孤立漂移**时
    # 的动物群样本：5 种阿贝力龙科、4 种泰坦巨龙类、2 种侧颈龟、1 种蛇。
    # PBDB 41 属里 17 种鱼、5 种蛋、1 个足迹不收，补 9 个。
    'Indosaurus':          ('', 700, 'carn', 0, '兽脚类', 'species'),  # 印度拉梅塔组（马斯特里赫特 70–66）；**阿贝力龙科**，von Huene & Matley 1933 命名；仅知部分颅骨，**是印度最早命名的兽脚类之一**；眶后骨粗壮、颅骨短高，与南美的阿贝力龙类近缘——这是印度—南美在晚白垩仍有间断联系的证据
    'Indosuchus':          ('', 500, 'carn', 0, '兽脚类', 'species'),  # 印度拉梅塔组；**阿贝力龙科**，von Huene & Matley 1933 命名；仅知颅骨与部分椎骨；吻部较 Indosaurus 细长
    'Rahiolisaurus':       ('', 500, 'carn', 0, '兽脚类', 'species'),  # 印度拉梅塔组（古吉拉特 Rahioli）；**阿贝力龙科**，Novas et al. 2010 命名；正模含部分骨架，是印度阿贝力龙类中材料最完整的一种
    'Lametasaurus':        ('', 200, 'carn', 0, '兽脚类', 'species'),  # 印度拉梅塔组；**阿贝力龙科（归属有争议）**，Matley 1923 命名；正模是混合材料，曾被认为含甲龙类与鳄类的骨板，现多视为嵌合体
    'Laevisuchus':         ('', 10, 'carn', 0, '兽脚类', 'species'),  # 印度拉梅塔组；**西北阿根廷龙科（Noasauridae）**，von Huene & Matley 1933 命名；仅知颈椎，椎体轻、气腔化程度高——**印度唯一的角鼻龙类小型成员**
    'Jainosaurus':         ('', 15000, 'herb', 0, '蜥脚类', 'species'),  # 印度拉梅塔组；**泰坦巨龙类**，Hunt et al. 1995 命名；原名 Titanosaurus septentrionalis；正模含脑颅与部分头后骨，是印度材料最完整的泰坦巨龙类之一
    'Carteremys':          ('', 20, 'omni', 0, '龟类', 'species'),  # 印度拉梅塔组；**侧颈龟（Bothremydidae）**，Williams 1953 命名；仅知甲壳，水生
    'Jainemys':            ('', 10, 'omni', 0, '龟类', 'species'),  # 印度拉梅塔组；**侧颈龟（Bothremydidae）**，Gaffney et al. 2006 命名；甲壳较扁，与马达加斯加、南美的同类近缘
    'Sanajeh':             ('', 5, 'carn', 0, '蛇类', 'species'),  # 印度拉梅塔组；**马达加斯加蛇科（Madtsoiidae）**，Wilson et al. 2010 命名；**正模是一具缠绕在泰坦巨龙蛋窝上的骨架**——这是「蛇捕食恐龙蛋」的直接化石证据，也是已知最早的同类行为记录（Wilson et al. 2010, PLoS Biol. 8:e1000322）
    # ── 巴基斯坦维塔克里组（俾路支，马斯特里赫特 70–66）────────────
    # Malkani 系列的泰坦巨龙类命名地。四个属全基于碎片材料，分类可信度低，
    # 但 PBDB 收录，按属级入库并在注释标明。
    'Pakisaurus':          ('', 10000, 'herb', 0, '蜥脚类', 'species'),  # 巴基斯坦 Vitakri 组（马斯特里赫特 70–66）；**泰坦巨龙类（Pakisauridae 命名属）**，Malkani 2006 命名；正模为部分尾椎与后肢；分类可信度低（材料碎片化），按 PBDB 收录
    'Imrankhanhero':       ('', 8000, 'herb', 0, '蜥脚类', 'species'),  # 巴基斯坦 Vitakri 组；**泰坦巨龙类（Pakisauridae）**，Malkani 2021 命名；仅知部分骨架；同上存疑
    'Ikqaumishan':         ('', 6000, 'herb', 0, '蜥脚类', 'species'),  # 巴基斯坦 Vitakri 组；**泰坦巨龙类（Gspsauridae）**，Malkani 2023 命名；仅知部分椎骨；同上存疑
    'Qaikshaheen':         ('', 5000, 'herb', 0, '蜥脚类', 'species'),  # 巴基斯坦 Vitakri 组；**泰坦巨龙类（Balochisauridae）**，Malkani 2023 命名；仅知部分骨架；同上存疑
    # ── 马达加斯加 Isalo II（中三叠拉丁—卡尼 241–227）──────────────
    # 库里的 bt_isalo 挂的是 Lapparentosaurus（168–164），实际是 **Isalo III**。
    # Isalo II 是三叠纪的，属级年代 241–227，此前完全没建。
    'Isalorhynchus':       ('', 20, 'herb', 0, '喙头类', 'species'),  # 马达加斯加 Isalo II（拉丁—卡尼 241–227）；**喙头龙类（Hyperodapedontinae）**，Whatley 2000 命名；颅骨短宽、上颌双排粗齿与下颌齿板构成剪切结构；**是马达加斯加在三叠纪中期与南美、印度同属一个动物群区的直接证据**
    'Dadadon':             ('', 0.05, 'carn', 0, '兽孔类', 'analog'),  # 马达加斯加 Isalo II；**犬齿兽类（三锥齿兽型）**，Flynn et al. 2000 命名；仅知颌骨与牙齿；PBDB 误标为硬骨鱼/杯龙类
    'Kongonaphon':         ('', 0.05, 'insect', 0, '主龙形类', 'species'),  # 马达加斯加 Isalo II；**鸟颈类主龙形类（Avemetatarsalia）**，Kammerer et al. 2020 命名；体长约 10 cm——**是鸟颈类已知最小的成员之一**，支持「恐龙与翼龙的共同祖先体型很小」这一假说（Kammerer et al. 2020, PNAS）
    'Mambachiton':         ('', 5, 'carn', 0, '主龙形类', 'species'),  # 马达加斯加 Isalo II；**早期主龙形类**，Nesbitt et al. 2023 命名；正模含背部的**两列皮骨板**——在主龙形类基干位置出现装甲，说明「主龙类祖先无甲」的通说需要修正
    # ── 英国韦塞克斯组补遗（巴列姆 130–125）────────────────────
    # 单元原 6 属（Neovenator、Iguanodon、Hypsilophodon、Istiodactylus、
    # Comptonatus、Vectidromeus），PBDB 全表 45 属、缺 29。筛掉 7 鱼/软骨鱼、
    # 1 蛋（Oolithes）、1 现生属（Trionyx），补 16 个陆生/淡水属——
    # **2021 年后的新属一个都没进过库**，本轮补齐。
    'Brighstoneus':        ('', 1000, 'herb', 0, '鸟脚类', 'species'),  # 英国怀特岛韦塞克斯组（巴列姆 130–125）；**鸭嘴龙形类**，Lockwood et al. 2021 命名；**上颌有 28 颗牙（同期 Iguanodon 约 15 颗）**，吻部略下弯、鼻部中空——怀特岛的禽龙类此前只认 Iguanodon/Mantellisaurus 两属，这是第三个
    'Ceratosuchops':       ('', 1500, 'carn', 0, '兽脚类', 'species'),  # 英国怀特岛韦塞克斯组；**棘龙科**，Barker et al. 2021 命名；种名 inferodios =「地狱鹭」；仅知头骨碎片，吻端有**密集的吻突与鼻孔后移**——与同层的 Riparovenator 同科但吻形不同，两者构成欧洲最早的棘龙科记录
    'Riparovenator':       ('', 1000, 'carn', 0, '兽脚类', 'species'),  # 英国怀特岛韦塞克斯组；**棘龙科**，Barker et al. 2021 命名；种名 milnerae 纪念古生物学家 Angela Milner；与 Ceratosuchops 在同一篇论文里发表，两者靠吻部与眶后骨形态区分
    'Eotyrannus':          ('', 200, 'carn', 0, '兽脚类', 'species'),  # 英国怀特岛韦塞克斯组（132–125）；**暴龙超科**，Hutt et al. 2001 命名；正模含头骨与部分头后骨架；**前肢相对长、三指，与后期暴龙类的短二指形成对比**——是暴龙类早期形态的关键标本
    'Vectiraptor':         ('', 30, 'carn', 0, '兽脚类', 'species'),  # 英国怀特岛韦塞克斯组；**驰龙科**，Longrich et al. 2021 命名；仅知背椎与骶椎，椎体气腔化程度高——说明欧洲早白垩的驰龙类比此前认为的更多样
    'Vectipelta':          ('', 1000, 'herb', 0, '甲龙类', 'species'),  # 英国怀特岛韦塞克斯组（巴列姆）；**甲龙类（结节龙科）**，Pound et al. 2023 命名；种名纪念英国自然历史博物馆的 Paul Barrett；**甲片形态与 Polacanthus 不同，且系统位置比后者更基干**——怀特岛因此有两种并存的有甲恐龙。PBDB 把年代记作 139–137，是层位映射错，按韦塞克斯组记 130–125
    'Yaverlandia':         ('', 30, 'herb', 0, '肿头龙类', 'species'),  # 英国怀特岛韦塞克斯组；**肿头龙类**，Galton 1971 命名；仅知一件额顶骨穹窿；一度被当作兽脚类，2005 年据 CT 改归肿头龙类
    'Ornithopsis':         ('', 10000, 'herb', 0, '蜥脚类', 'species'),  # 英国怀特岛韦塞克斯组（132–125）；**腕龙类**，Seeley 1870 命名；仅知椎体，长期与 Cetiosaurus、Pelorosaurus 混淆——是英国最早被认出的蜥脚类之一
    'Caulkicephalus':      ('', 10, 'pisc', 0, '翼龙类', 'species'),  # 英国怀特岛韦塞克斯组；**鸟掌翼龙科**，Steel et al. 2005 命名；**吻端三对相邻的小牙**是它的鉴别特征（种名 trimicrodon =「三小齿」）
    'Wightia':             ('', 10, 'omni', 0, '翼龙类', 'species'),  # 英国怀特岛韦塞克斯组；**古神翼龙科（Tapejaridae）**，Martill et al. 2022 命名；仅知部分头骨与颌骨；**这是该类群在欧洲的首次记录**——此前古神翼龙科只见于南美与中国
    'Uktenadactylus':      ('', 15, 'pisc', 0, '翼龙类', 'species'),  # 英国怀特岛韦塞克斯组与美国德州；**安哈翼龙科**，Rodrigues & Kellner 2008 命名；吻端膨大成匙形
    'Coloborhynchus':      ('', 20, 'pisc', 0, '翼龙类', 'species'),  # 英国怀特岛韦塞克斯组；**安哈翼龙科**，Owen 1874 命名；吻端有发达的冠状突起，是英国最早命名的翼龙之一
    'Anteophthalmosuchus': ('', 200, 'carn', 0, '鳄形类', 'species'),  # 英国怀特岛韦塞克斯组与西班牙；**似鳄科（Goniopholididae）**，Salisbury & Naish 2011 命名；眼眶位置极靠前（属名「眼前鳄」），吻短宽
    'Koumpiodontosuchus':  ('', 10, 'omni', 0, '鳄形类', 'species'),  # 英国怀特岛韦塞克斯组；**伯尼萨尔鳄科（Bernissartiidae）**，Sweetman et al. 2015 命名；**牙齿呈钮扣状、颌部短高，用于压碎硬壳**——与同层其他鳄的取食方式完全不同
    'Wesserpeton':         ('', 0.05, 'insect', 0, '两栖类', 'species'),  # 英国怀特岛韦塞克斯组；**阿尔巴螈科（Albanerpetontidae）**，Sweetman & Gardner 2013 命名；仅知颌骨；该类群外形似蝾螈但实为独立支系，一直存续到中新世
    'Yaverlestes':         ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国怀特岛韦塞克斯组；**Spalacotheriidae**，Sweetman 2008 命名；仅知一枚下臼齿；与同层的 Eobaatar 构成英国早白垩仅有的两种哺乳
    # ── 德国索伦霍芬陆生与淡水补遗（启莫里—提通 152–149）─────────
    # PBDB 78 属里 40+ 是鱼、5 种海生爬行（鱼龙与地蜥鳄），真陆生/淡水 18 个。
    # 这批是潟湖岛链上的蜥蜴、龟、翼龙与小型鳄——索伦霍芬不只有始祖鸟和鱼。
    # 帕因滕（Painten）与索伦霍芬同层同区，Juravenator 等产自帕因滕的也挂在这里。
    'Ardeosaurus':         ('', 0.2, 'insect', 0, '有鳞类', 'species'),  # 德国索伦霍芬（启莫里—提通 152–149）；**Ardeosauridae 的命名属**，Meyer 1860 命名；正模为完整的压扁骨架，**眼眶大、四肢细**，长期被当作壁虎类，现多置于有鳞类基干
    'Bavarisaurus':        ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 德国索伦霍芬与帕因滕；**有鳞类**，Hoffstetter 1953 命名；**正模是一具完整骨架，腹腔里还保存着一条小鱼**——是中生代蜥蜴取食的直接证据
    'Eichstaettisaurus':   ('', 0.1, 'insect', 0, '有鳞类', 'species'),  # 德国索伦霍芬与帕因滕；**有鳞类**，Kuhn 1958 命名；头骨短高、脊椎细长，是该产地最常见的蜥蜴之一
    'Schoenesmahl':        ('', 0.1, 'insect', 0, '有鳞类', 'species'),  # 德国帕因滕；**Eichstaettisauridae**，Conrad 2018 命名；正模腹腔内保存一只小鳄形类幼体，是罕见的「蜥蜴吃鳄」记录
    'Leptosaurus':         ('', 0.05, 'insect', 0, '喙头类', 'species'),  # 德国索伦霍芬与帕因滕；**楔齿蜥类**，Meyer 1850 命名；吻部细长、牙齿细密
    'Pleurosaurus':        ('', 0.5, 'pisc', 0, '喙头类', 'species'),  # 德国索伦霍芬；**Pleurosauridae 的命名属**，Meyer 1831 命名；**身体极度拉长、四肢短小，水生**——楔齿蜥类里唯一走水下路线的支系，与现生楔齿蜥形态差别极大
    'Alligatorellus':      ('', 2, 'carn', 0, '鳄形类', 'species'),  # 德国索伦霍芬与法国；**阿托波鳄科**，Gervais 1871 命名；体形小、背甲分节，陆生—半水生；是索伦霍芬潟湖岛链上的小型捕食者
    'Eurysternum':         ('', 2, 'omni', 0, '龟类', 'species'),  # 德国索伦霍芬与帕因滕；**Eurysternidae 的命名属**，Wagner 1861 命名；甲壳薄、颈长
    'Parachelys':          ('', 1, 'omni', 0, '龟类', 'species'),  # 德国索伦霍芬；**Eurysternidae**，Meyer 1864 命名；仅知甲壳
    'Solnhofia':           ('', 5, 'omni', 0, '龟类', 'species'),  # 德国索伦霍芬与帕因滕；**海龟类（Thalassemydidae）**，Gaffney 1975 命名；**四肢已变成桨状，是潟湖—浅海里活动的海龟**
    'Idiochelys':          ('', 2, 'omni', 0, '龟类', 'species'),  # 德国帕因滕；**Eurysternidae**，Meyer 1839 命名；甲壳近乎圆形
    'Palaeomedusa':        ('', 3, 'omni', 0, '龟类', 'species'),  # 德国帕因滕；**Eurysternidae**，Meyer 1860 命名；甲壳扁、边缘薄
    'Juravenator':         ('', 1, 'carn', 0, '兽脚类', 'species'),  # 德国帕因滕（启莫里 152–149）；**坚尾龙类基干**，Göhlich & Chiappe 2006 命名；**正模是一具近乎完整的幼年个体，尾部保存鳞片印痕、却未见羽毛**——与同期带羽毛的兽脚类形成对照，是「羽毛并非全线覆盖」的关键证据
    'Ardeadactylus':       ('', 5, 'pisc', 0, '翼龙类', 'species'),  # 德国索伦霍芬；**梳颌翼龙科**，Bennett 2013 命名；原名 Pterodactylus longicollum，颈极长
    'Aurorazhdarcho':      ('', 2, 'pisc', 0, '翼龙类', 'species'),  # 德国索伦霍芬；**梳颌翼龙科**，Frey et al. 2011 命名；体型小，翼展约 50 cm
    'Ctenochasma':         ('', 2, 'pisc', 0, '翼龙类', 'species'),  # 德国索伦霍芬；**梳颌翼龙科**，Meyer 1852 命名；**吻部有上百枚细长如梳的牙齿，用于滤食**——翼龙里少见的滤食者
    'Cycnorhamphus':       ('', 5, 'pisc', 0, '翼龙类', 'species'),  # 德国索伦霍芬与法国；**Gallodactylidae**，Seeley 1870 命名；吻端前部牙齿集中、后部无齿
    'Gnathosaurus':        ('', 5, 'pisc', 0, '翼龙类', 'species'),  # 德国索伦霍芬；**梳颌翼龙科**，Meyer 1834 命名；**吻端膨大成匙形，边缘一圈细齿**，是索伦霍芬最大的翼龙之一
    # ── 葡萄牙洛里尼扬组与比利时伯尼萨尔补遗（欧洲收口）────────────
    # 洛里尼扬 PBDB 42 属、库内 17：缺 25 里 3 鱼、5 足迹（Anomoepus/Deltapodus/
    # Jurabrontes/Pteraichnus/Therangospodus）、1 海生鳄（Machimosaurus），
    # 收 11 个真属；另补伯尼萨尔的 Chitracephalus。
    'Draconyx':            ('', 150, 'herb', 0, '鸟脚类', 'species'),  # 葡萄牙洛里尼扬组（启莫里—提通 152–148）；**弯龙科**，Mateus & Antunes 2001 命名；正模含颌骨与部分头后骨架；牙齿叶状、前颌骨无齿
    'Eousdryosaurus':      ('', 200, 'herb', 0, '鸟脚类', 'species'),  # 葡萄牙洛里尼扬组；**树脚龙科**，Escaso et al. 2014 命名；正模含腰带与后肢；**第一趾（hallux）只残留一枚极小趾骨**，种名 nanohallucis 即指此——树脚龙科典型的窄足型
    'Lusotitan':           ('', 15000, 'herb', 0, '蜥脚类', 'species'),  # 葡萄牙洛里尼扬组；**腕龙科**，Antunes & Mateus 2003 命名；原名 Brachiosaurus atalaiensis，据前肢与脊椎独立成属；是伊比利亚晚侏罗最大的蜥脚类之一
    'Zby':                 ('', 3000, 'herb', 0, '蜥脚类', 'species'),  # 葡萄牙洛里尼扬组；**图里亚龙类（Turiasauria）**，Mateus et al. 2014 命名；仅知部分颈椎与背椎；**图里亚龙类在晚侏罗的少数记录**——该类群主体在早—中侏罗，这条说明它一直延续到提通期
    'Lusitanisuchus':      ('', 10, 'carn', 0, '鳄形类', 'species'),  # 葡萄牙洛里尼扬组与吉马罗塔；**中真鳄类**，Schwarz & Fechner 2004 命名；仅知颌骨与牙齿，体形小
    'Selenemys':           ('', 2, 'omni', 0, '龟类', 'species'),  # 葡萄牙洛里尼扬组；**Pleurosternidae**，Pérez-García & Ortega 2011 命名；甲壳近乎圆形、颈长
    'Bernardodon':         ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙洛里尼扬组（Porto Dinheiro）；**Pinheirodontidae**，Hahn & Hahn 1999 命名；多瘤齿兽型，仅知牙齿
    'Ecprepaulax':         ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙洛里尼扬组；**Pinheirodontidae**，Hahn & Hahn 1999 命名；与 Bernardodon 同层
    'Iberodon':            ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙洛里尼扬组；**Pinheirodontidae**，Hahn & Hahn 1999 命名；仅知牙齿
    'Pinheirodon':         ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 葡萄牙洛里尼扬组；**Pinheirodontidae 的命名属**，Hahn & Hahn 1999 命名；臼齿脊形独特
    'Portopinheirodon':    ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 葡萄牙洛里尼扬组；**干群兽科（Dryolestidae）**，Martin 1999 命名；与同层的 Pinheirodontidae 分属不同支系
    'Chitracephalus':      ('', 5, 'omni', 0, '龟类', 'species'),  # 比利时伯尼萨尔（Sainte-Barbe Clays，巴列姆 130–125）；**Compsemydidae**，Dollo 1884 命名；**头骨相对身体极大、甲壳扁平**，属名「盾头龟」即指此
    # ── 南美三叠纪补遗：查尼亚雷斯组与卡图里塔组 ─────────────────
    # 查尼亚雷斯（阿根廷拉里奥哈，拉丁 236–233）PBDB 19 属、**库内 0 属**——
    # 完全空的单元，连 ref 都写反了。补 13 个。
    # 卡图里塔（巴西，诺利 225–216）PBDB 22 属、库内 12，补 9 个（Eubrontes 是足迹属不收）。
    'Brasilitherium':      ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 巴西卡图里塔组（诺利 225–216）；**Brasilodontidae**，Bonaparte et al. 2003 命名；**齿骨已完全主导下颌、具哺乳动物式的双重关节**，是最接近哺乳动物的三叠纪合弓类之一
    'Minicynodon':         ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 巴西卡图里塔组；**Brasilodontidae**，Bonaparte et al. 2010 命名；仅知头骨碎片，比 Brasilitherium 更小
    'Cargninia':           ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 巴西卡图里塔组；**鳞龙形类**，Bonaparte et al. 2010 命名；仅知颌骨
    'Clevosaurus':         ('', 0.1, 'insect', 0, '喙头类', 'species'),  # 巴西卡图里塔组与英国、中国；**楔齿蜥类（Clevosauridae 命名属）**，Swinton 1939 命名；**同一属横跨三块大陆**——是晚三叠—早侏罗陆路连通的直接证据
    'Lanceirosphenodon':   ('', 0.05, 'insect', 0, '喙头类', 'species'),  # 巴西卡图里塔组；**楔齿蜥类**，2023 年命名；仅知颌骨
    'Microsphenodon':      ('', 0.02, 'insect', 0, '喙头类', 'species'),  # 巴西卡图里塔组；**楔齿蜥类**，Bonaparte & Sues 2006 命名；是该组最小的楔齿蜥
    'Macrocollum':         ('', 200, 'herb', 0, '蜥脚形类', 'species'),  # 巴西卡图里塔组；**Unaysauridae**，Müller et al. 2018 命名；**一次出土三具近乎完整的骨架、彼此关联**——是三叠纪恐龙群居行为的少见直接证据
    'Maehary':             ('', 1, 'carn', 0, '主龙形类', 'species'),  # 巴西卡图里塔组；**Gracilisuchidae**，Kellner et al. 2022 命名；正模含头骨与部分头后骨，把该类群的记录从阿根廷扩展到巴西
    'Soturnia':            ('', 0.5, 'herb', 0, '主龙形类', 'species'),  # 巴西卡图里塔组；**前棱蜥科（Procolophonidae）**，Cisneros & Schultz 2003 命名；**颊部有大而圆的凹槽**（种名 caliodon 指此），可能与咬肌或听觉有关
    # ── 巴西圣玛丽亚组补遗（卡尼 233–228）──────────────────────
    # PBDB 62 属、库内 28、缺 34；本轮补 10 个（劳氏鳄类 3、坚蜥类 3、
    # 横齿兽科 3、鸟鳄科 1）。圣玛丽亚组是全库最富的三叠纪单元之一。
    'Prestosuchus':        ('', 900, 'carn', 0, '主龙形类', 'species'),  # 巴西圣玛丽亚组（卡尼 233–228）；**劳氏鳄科**，von Huene 1942 命名；**已知最完整的劳氏鳄类骨架**之一，头骨粗壮、齿冠侧扁带锯齿，是晚三叠的顶级陆生捕食者
    'Decuriasuchus':       ('', 100, 'carn', 0, '主龙形类', 'species'),  # 巴西圣玛丽亚组；**劳氏鳄科**，França et al. 2011 命名；**一坑出土至少九个个体的关联骨架**——是主龙形类群居行为最直接的证据之一
    'Dagasuchus':          ('', 200, 'carn', 0, '主龙形类', 'species'),  # 巴西圣玛丽亚组；**Loricata 基干**，Lacerda et al. 2016 命名；仅知腰带与后肢，**髂骨形态介于早期主龙形类与劳氏鳄类之间**
    'Dynamosuchus':        ('', 100, 'carn', 0, '主龙形类', 'species'),  # 巴西圣玛丽亚组；**鸟鳄科（Ornithosuchidae）**，Müller et al. 2020 命名；**唯一产南美的鸟鳄科**——该类群其余成员全在阿根廷，这条把分布补全
    'Aetobarbakinoides':   ('', 100, 'herb', 0, '主龙形类', 'species'),  # 巴西圣玛丽亚组；**坚蜥类（Aetosauria）**，Desojo et al. 2012 命名；**皮骨板形态介于 Aetosauroides 与更进步的支系之间**，是坚蜥类早期分化的关键标本
    'Polesinesuchus':      ('', 30, 'herb', 0, '坚蜥类', 'species'),  # 巴西圣玛丽亚组；**坚蜥类**，Lacerda et al. 2018 命名；体型小、骨板轻薄
    'Luangwa':             ('', 20, 'herb', 0, '兽孔类', 'species'),  # 巴西圣玛丽亚组与赞比亚；**横齿兽科（Traversodontidae）**，Brink 1963 命名；**同一属横跨南美与非洲**——是晚三叠冈瓦纳西部连通的直接证据
    'Menadon':             ('', 30, 'herb', 0, '兽孔类', 'species'),  # 巴西圣玛丽亚组与马达加斯加；**横齿兽科**，Flynn et al. 2000 命名；颊齿有复杂的横脊，专司磨碎植物；同一属跨南美—马达加斯加
    'Gomphodontosuchus':   ('', 10, 'herb', 0, '兽孔类', 'species'),  # 巴西圣玛丽亚组；**横齿兽科**，von Huene 1928 命名；仅知头骨，吻部短宽
    # Kota 组的甲状龙类皮内成骨（Bodepalli 1 km 南）与鸟臀类孤立牙，均未定种，
    # 用类群占位 + 同期同类体型（Scelidosaurus 300 kg / Lesothosaurus–Scutellosaurus
    # 量级）。它们补足中小型植食生态位，也作为丹达科龙的猎物。

    # ── 北美钦利组（晚三叠世 228–205 Ma）补全 ─────────────────
    # 原 bt_chinle 条目只有 Coelophysis / Placerias / Phytosaurus / Hesperosuchus
    # 四个，缺掉钦利组最具代表性的伪鳄类主龙。北半球三叠纪陆地动物群的核心
    # 正是这批「恐龙之前的统治者」，补它们才能让劳亚侧三叠纪生态位不空。
    #   劳氏鳄类：Postosuchus（顶级掠食者，4–6 m / 250–300 kg，Chatterjee 1985；
    #             Molina-Pérez & Larramendi 2016 估 280 kg）
    #   坚蜥类：Desmatosuchus（大型装甲植食，肩部巨刺，4.5–5 m / 280–300 kg）、
    #           Typothorax（中型装甲植食，2.5 m / 100–104 kg）
    #   植龙类：Smilosuchus（大型半水生，头骨 1.55 m、全长 5–8 m / 500–800 kg，
    #           鱼食为主，兼伏击陆生猎物）
    'Postosuchus':          ('波斯特鳄',     280, 'carn', 0, '劳氏鳄类', 'species'),
    'Desmatosuchus':        ('链鳄',         300, 'herb', 0, '坚蜥类', 'species'),
    'Typothorax':           ('正体龙',       100, 'herb', 0, '坚蜥类', 'species'),
    'Smilosuchus':          ('凿齿鳄',       500, 'pisc', 0, '植龙类', 'species'),
    # 坚蜥类模式属（苏格兰 Elgin，Lossiemouth 砂岩，晚三叠卡尼期 221–206 Ma）。
    # 2.1–2.7 m，头仅 25 cm（<10% 体长），前端无齿的喙上翘、后部钉状牙——
    # 用喙拔植物（木贼/蕨/苏铁），像猪一样拱土觅食。体型取 Desmatosuchus(5m/300kg)
    # 与 Typothorax(2.5m/100kg) 之间，2.7 m 估约 80 kg。
    'Stagonolepis':         ('锹鳞龙',        80, 'herb', 0, '坚蜥类', 'species'),
    'Lapparentosaurus':     ('拉帕伦特龙', 12000, 'herb', 2, '蜥脚类', 'clade'),
    'Bothriospondylus':     ('沟椎龙',     10000, 'herb', 2, '蜥脚类', 'clade'),
    'Dinheirosaurus':       ('迪涅鲁龙',   10000, 'herb', 1, '蜥脚类', 'clade'),
    'Phuwiangosaurus':      ('普威安龙',   10000, 'herb', 2, '蜥脚类', 'clade'),
    'Isisaurus':            ('伊西斯龙',   12000, 'herb', 1, '蜥脚类', 'clade'),
    'Rapetosaurus':         ('拉佩托龙',     10000, 'herb', 1, '蜥脚类', 'species'),
    'Aegyptosaurus':        ('埃及龙',     10000, 'herb', 1, '蜥脚类', 'clade'),
    'Titanosaurus':         ('巨龙',       12000, 'herb', 1, '蜥脚类', 'clade'),
    'Diamantinasaurus':     ('迪亚曼蒂纳龙', 15000, 'herb', 1, '蜥脚类', 'species'),
    'Sauroposeidon':        ('波塞冬龙',   30000, 'herb', 3, '蜥脚类', 'species'),
    'Magyarosaurus':        ('马扎尔龙',    1000, 'herb', 1, '蜥脚类', 'species'),

    # ── 鸟脚类 ────────────────────────────────────────────────
    'Iguanodon':            ('禽龙',        3000, 'herb', 1, '鸟脚类', 'species'),
    'Edmontosaurus':        ('埃德蒙顿龙',  3000, 'herb', 1, '鸟脚类', 'species'),
    'Saurolophus':          ('栉龙',        2000, 'herb', 1, '鸟脚类', 'species'),
    'Corythosaurus':        ('盔龙',        4000, 'herb', 1, '鸟脚类', 'species'),
    'Olorotitan':           ('奥洛龙',      3000, 'herb', 1, '鸟脚类', 'species'),
    'Charonosaurus':        ('卡戎龙',      4000, 'herb', 1, '鸟脚类', 'species'),
    'Mandschurosaurus':     ('满洲龙',      3000, 'herb', 1, '鸟脚类', 'clade'),
    'Maiasaura':            ('慈母龙',      2500, 'herb', 1, '鸟脚类', 'species'),
    'Tenontosaurus':        ('腱龙',        1000, 'herb', 0, '鸟脚类', 'species'),
    'Hypsilophodon':        ('棱齿龙',        20, 'herb', 0, '鸟脚类', 'species'),
    'Jeholosaurus':         ('热河龙',         5, 'herb', 0, '鸟脚类', 'species'),
    'Leaellynasaura':       ('雷利诺龙',       5, 'herb', 0, '鸟脚类', 'species'),
    'Atlascopcosaurus':     ('阿特拉斯科普柯龙', 5, 'herb', 0, '鸟脚类', 'species'),
    'Timimus':              ('提米龙',       100, 'herb', 0, '鸟脚类', 'species'),
    'Fulgurotherium':       ('闪电兽龙',       6, 'herb', 0, '鸟脚类', 'species'),
    'Diluvicursor':         ('洪流奔龙',       5, 'herb', 0, '鸟脚类', 'species'),
    'Zalmoxes':             ('扎尔莫克斯龙',  200, 'herb', 0, '鸟脚类', 'species'),  # **2026 年修订**：原 Z. shqiperorum 具角龙类亲和力，已独立为 Ferenceratops，本属现仅余 Z. robustus
    'Koshisaurus':          ('越龙',         500, 'herb', 1, '鸟脚类', 'species'),

    # ── 角龙 ──────────────────────────────────────────────────
    'Psittacosaurus':       ('鹦鹉嘴龙',      20, 'herb', 0, '角龙类', 'species'),
    'Protoceratops':        ('原角龙',       100, 'herb', 0, '角龙类', 'species'),
    'Triceratops':          ('三角龙',      8000, 'herb', 1, '角龙类', 'species'),
    'Centrosaurus':         ('尖角龙',      2500, 'herb', 1, '角龙类', 'species'),
    'Pachyrhinosaurus':     ('肿鼻角龙',    3000, 'herb', 1, '角龙类', 'species'),
    'Einiosaurus':          ('野牛龙',      1500, 'herb', 0, '角龙类', 'species'),

    # ── 剑龙 / 甲龙 ───────────────────────────────────────────
    'Stegosaurus':          ('剑龙',        5000, 'herb', 1, '剑龙类', 'species'),
    'Kentrosaurus':         ('钉状龙',      1000, 'herb', 1, '剑龙类', 'species'),
    'Gastonia':             ('加斯顿龙',    1000, 'herb', 0, '甲龙类', 'species'),
    'Polacanthus':          ('多刺甲龙',    1000, 'herb', 0, '甲龙类', 'species'),
    'Antarctopelta':        ('南极甲龙',     500, 'herb', 0, '甲龙类', 'species'),
    'Pinacosaurus':         ('绘龙',        1500, 'herb', 0, '甲龙类', 'species'),
    'Ankylosaurus':         ('甲龙',        6000, 'herb', 0, '甲龙类', 'species'),
    'Pachycephalosaurus':   ('肿头龙',       450, 'herb', 0, '鸟臀类', 'species'),
    'Trinisaura':           ('特立尼龙',        50, 'herb', 0, '鸟脚类', 'species'),
    'Struthiosaurus':       ('厚甲龙',       350, 'herb', 0, '甲龙类', 'species'),

    # ── 非恐龙：合弓类 / 早期主龙 ────────────────────────────
    'Placerias':            ('扁肯氏兽',      1000, 'herb', 0, '二齿兽类', 'species'),  # 中文名据中文维基「扁肯氏兽属」
    'Ischigualastia':       ('伊斯基瓜拉斯托兽', 3000, 'herb', 0, '二齿兽类', 'species'),
    'Dinodontosaurus':      ('恐齿龙兽',      2000, 'herb', 0, '二齿兽类', 'species'),  # 中文名据中文维基「恐齿龙兽属」
    'Bienotherium':         ('卞氏兽',        50, 'herb', 0, '三列齿兽类', 'species'),
    'Kayentatherium':       ('卡岩兽',        10, 'herb', 0, '三列齿兽类', 'species'),
    'Phytosaurus':          ('植龙',         500, 'carn', 0, '植龙类', 'clade'),

    # ── 鳄形类 / 龟 / 两栖 ───────────────────────────────────
    'Nannosuchus':          ('侏儒鳄',        20, 'pisc', 0, '鳄形类', 'clade'),
    'Goniopholis':          ('棱角鳞鳄',         200, 'pisc', 0, '鳄形类', 'species'),
    'Atoposaurus':          ('奇异鳄',        30, 'pisc', 0, '鳄形类', 'clade'),
    'Baurusuchus':          ('包鲁鳄',       300, 'carn', 0, '鳄形类', 'species'),
    'Isisfordia':           ('伊西斯福德鳄',  20, 'pisc', 0, '鳄形类', 'species'),
    'Plesiochelys':         ('蛇颈龟',       100, 'herb', 0, '龟类', 'species'),
    'Otwayemys':            ('奥特韦龟',      50, 'herb', 0, '龟类', 'species'),
    'Yabeinosaurus':        ('矢部龙',         1, 'insect', 0, '有鳞类', 'species'),
    'Dalinghosaurus':       ('大凌河蜥',       1, 'insect', 0, '有鳞类', 'species'),  # 中文名据中文维基「大凌河蜥屬」；蜥蜴，-saurus 此处置「蜥」不置「龙」
    'Monjurosuchus':        ('满洲鳄',         1, 'pisc', 0, '离龙类', 'species'),
    'Chunerpeton':          ('初螈',         0.1, 'insect', 0, '两栖类', 'species'),
    'Liaobatrachus':        ('辽蟾',        0.05, 'insect', 0, '两栖类', 'species'),
    'Beelzebufo':           ('魔鬼蛙',         2, 'carn', 0, '两栖类', 'species'),

    # ── 哺乳形类 ──────────────────────────────────────────────
    'Castorocauda':         ('河狸尾兽',       1, 'pisc', 0, '哺乳形类', 'species'),
    'Repenomamus':          ('爬兽',           6, 'carn', 0, '哺乳形类', 'species'),
    'Juramaia':             ('中华侏罗兽',   0.02, 'insect', 0, '哺乳形类', 'species'),
    'Eomaia':               ('始祖兽',      0.02, 'insect', 0, '哺乳形类', 'species'),
    'Zalambdalestes':       ('重褶齿兽',     0.1, 'insect', 0, '哺乳形类', 'species'),
    'Deltatheridium':       ('三角齿兽',    0.05, 'carn', 0, '哺乳形类', 'species'),
    'Kryptobaatar':         ('隐多尖齿兽',   0.1, 'omni', 0, '哺乳形类', 'species'),
    'Steropodon':           ('硬齿鸭嘴兽',   2, 'pisc', 0, '哺乳形类', 'species'),  # 闪电岭 Griman Creek 组（100–96）；m1 长 6.6 mm，与 Obdurodon insignis（≈2 kg）近等，故由 5 改为 2 kg（Flannery et al. 2023 综述）
    'Volaticotherium':      ('翔兽',        0.05, 'insect', 0, '哺乳形类', 'species'),
    'Jeholodens':           ('热河兽',      0.03, 'insect', 0, '哺乳形类', 'species'),
    'Zhangheotherium':      ('张和兽',      0.03, 'insect', 0, '哺乳形类', 'species'),

    # ── 鸟类 ──────────────────────────────────────────────────
    'Archaeopteryx':        ('始祖鸟',       0.5, 'carn', 0, '鸟类', 'species'),
    'Confuciusornis':       ('孔子鸟',       0.3, 'omni', 1, '鸟类', 'species'),
    'Sapeornis':            ('会鸟',         1.0, 'herb', 1, '鸟类', 'species'),
    'Jeholornis':           ('热河鸟',       0.5, 'herb', 1, '鸟类', 'species'),
    'Yanornis':             ('燕鸟',         0.3, 'pisc', 0, '鸟类', 'species'),
    'Cathayornis':          ('华夏鸟',       0.1, 'insect', 0, '鸟类', 'species'),
    'Iberomesornis':        ('伊比利亚鸟',  0.05, 'insect', 0, '鸟类', 'species'),
    'Concornis':            ('康科鸟',       0.1, 'insect', 0, '鸟类', 'species'),
    'Vegavis':              ('维加鸟',         1, 'pisc', 0, '鸟类', 'species'),
    'Baminornis':           ('八闽鸟',      0.05, 'insect', 0, '鸟类', 'species'),
    'Fujianvenator':        ('福建猎龙',     0.1, 'insect', 0, '鸟类', 'species'),

    # ── 翼龙 ──────────────────────────────────────────────────
    'Pterodactylus':        ('翼手龙',       0.5, 'pisc', 0, '翼龙类', 'species'),
    'Rhamphorhynchus':      ('喙嘴龙',       0.2, 'pisc', 0, '翼龙类', 'species'),
    'Anurognathus':         ('蛙嘴龙',  0.03, 'insect', 0, '翼龙类', 'species'),
    'Tapejara':             ('古神翼龙',       5, 'herb', 1, '翼龙类', 'species'),
    'Tupuxuara':            ('妖精翼龙',      20, 'pisc', 0, '翼龙类', 'species'),
    'Anhanguera':           ('脊颌翼龙',      25, 'pisc', 0, '翼龙类', 'species'),
    'Nurhachius':           ('努尔哈赤翼龙',  15, 'pisc', 0, '翼龙类', 'species'),
    'Zhenyuanopterus':      ('振元翼龙',      30, 'pisc', 0, '翼龙类', 'species'),
    'Jeholopterus':         ('热河翼龙',     0.2, 'insect', 0, '翼龙类', 'species'),
    'Darwinopterus':        ('达尔文翼龙',   0.5, 'carn', 0, '翼龙类', 'species'),
    'Europejara':           ('欧洲神翼龙',    10, 'herb', 1, '翼龙类', 'clade'),
    'Alanqa':               ('不死鸟翼龙',    20, 'carn', 0, '翼龙类', 'clade'),
    'Tharsis':              ('塔尔西斯翼龙',   5, 'pisc', 0, '翼龙类', 'clade'),


    # ── 类群级节点 ────────────────────────────────────────────
    # 化石记录经常只到科/类群（"Abelisauridae indet."），不给属。
    # 这些不是凑数：一个 1.5 t 的阿贝力龙科和一只 1.5 t 的玛君龙，
    # 在能量与竞争模型里是同一个节点。体重取该类群的中位数。

    # ── 未知物种（生活印迹推断，诚实标注 + 编号）────────────────
    # 化石记录有时只到「脚印/足迹/模糊记录」，不给属。这时不硬塞一个
    # 凭空的具体属，也不让区域空着——按足迹尺寸 + 时代 + 生态位，填一个
    # 诚实的「未知」占位，用 U-编号区分。体重取该类群在该时代的中位数，
    # conf='analog' 表示「按同类外推」，不是本区实挖。
    'Grallator':            ('未知兽脚类恐龙 U-TH-01', 30,   'carn', 0, '兽脚类', 'analog'),  # 三叠—早侏罗小型兽脚类足迹
    'Iguanodontipus':       ('未知鸟脚类恐龙 U-OR-01', 1500, 'herb', 1, '鸟脚类', 'analog'),  # 早白垩鸟脚类足迹
    'Sauropodopus':         ('未知蜥脚类恐龙 U-SA-01', 12000,'herb', 2, '蜥脚类', 'analog'),  # 早白垩蜥脚类足迹
    'Koreanaornis':         ('未知鸟类 U-AV-01',        0.1,  'insect', 0, '鸟类', 'analog'),  # 早白垩小型鸟足迹
    'Jindongornipes':       ('未知鸟类 U-AV-02',        0.3,  'omni',  0, '鸟类', 'analog'),  # 早白垩中型鸟足迹

    # ── 鱼（作为猎物节点，也占鱼食通道）──────────────────────





    # ── 2026-11 扩充物种 ──────────────────────────────────
    #   蜥脚形类
    'Chromogisaurus':          ('颜地龙',        50, 'herb', 0, '蜥脚形类', 'species'),
    'Panphagia':               ('滥食龙',          3, 'omni', 0, '蜥脚形类', 'species'),
    'Guaibasaurus':            ('瓜伊巴龙',        60, 'herb', 0, '蜥脚形类', 'species'),
    'Unaysaurus':              ('乌纳伊龙',        70, 'herb', 1, '蜥脚形类', 'species'),
    'Melanorosaurus':          ('黑水龙',       1300, 'herb', 1, '蜥脚形类', 'species'),
    'Ruehleia':                ('吕勒龙',        400, 'herb', 1, '蜥脚形类', 'species'),
    'Sarahsaurus':             ('莎拉龙',         90, 'herb', 1, '蜥脚形类', 'species'),
    'Yunnanosaurus':           ('云南龙',        300, 'herb', 1, '蜥脚形类', 'species'),
    'Jingshanosaurus':         ('金山龙',       2500, 'herb', 1, '蜥脚形类', 'species'),
    'Glacialisaurus':          ('冰河龙',       5000, 'herb', 1, '蜥脚形类', 'species'),
    #   蜥脚类
    'Barapasaurus':            ('巨脚龙',       7000, 'herb', 2, '蜥脚类', 'species'),
    'Mamenchisaurus':          ('马门溪龙',     20000, 'herb', 2, '蜥脚类', 'species'),
    'Cedarosaurus':            ('雪松龙',      10000, 'herb', 2, '蜥脚类', 'species'),
    # 重龙是梁龙科的 diplodocine，钉状齿、颈基近水平，与梁龙同一取食层
    # （Upchurch & Barrett 2000 的颈部姿态与牙齿形态分区）。原表填 2（高层）
    # 与同为 15000 kg、b=2 的圆顶龙重叠 1.000，直接把圆顶龙挤成 0。
    'Barosaurus':              ('重龙',       15000, 'herb', 1, '蜥脚类', 'species'),
    'Supersaurus':             ('超龙',       35000, 'herb', 1, '蜥脚类', 'species'),
    'Haplocanthosaurus':       ('简棘龙',      12000, 'herb', 0, '蜥脚类', 'species'),
    'Dicraeosaurus':           ('叉龙',       12000, 'herb', 0, '蜥脚类', 'species'),
    'Janenschia':              ('詹氏龙',      20000, 'herb', 0, '蜥脚类', 'species'),
    'Tornieria':               ('托氏龙',      15000, 'herb', 1, '蜥脚类', 'species'),
    'Nigersaurus':             ('尼日尔龙',      4000, 'herb', 0, '蜥脚类', 'species'),
    'Patagotitan':             ('巴塔哥巨龙',    55000, 'herb', 1, '蜥脚类', 'species'),
    'Futalognkosaurus':        ('富塔隆柯龙',    38000, 'herb', 1, '蜥脚类', 'species'),
    'Paralititan':             ('潮汐龙',      40000, 'herb', 1, '蜥脚类', 'species'),
    'Opisthocoelicaudia':      ('后凹尾龙',     15000, 'herb', 1, '蜥脚类', 'species'),
    'Nemegtosaurus':           ('纳摩盖吐龙',    12000, 'herb', 1, '蜥脚类', 'species'),
    'Neuquensaurus':           ('内乌肯龙',      7000, 'herb', 1, '蜥脚类', 'species'),
    'Bonitasaura':             ('博妮塔龙',     10000, 'herb', 0, '蜥脚类', 'species'),
    'Alamosaurus':             ('阿拉摩龙',     30000, 'herb', 1, '蜥脚类', 'species'),
    'Wintonotitan':            ('温顿龙',      15000, 'herb', 1, '蜥脚类', 'species'),
    #   鸟臀类
    'Heterodontosaurus':       ('异齿龙',          3, 'herb', 0, '鸟臀类', 'species'),
    'Lesothosaurus':           ('莱索托龙',         5, 'herb', 0, '鸟臀类', 'species'),
    'Eocursor':                ('黎明龙',          1, 'herb', 0, '鸟臀类', 'species'),
    'Scelidosaurus':           ('腿龙',         300, 'herb', 0, '鸟臀类', 'species'),
    'Scutellosaurus':          ('小盾龙',         15, 'herb', 0, '鸟臀类', 'species'),
    #   剑龙类
    'Huayangosaurus':          ('华阳龙',       2500, 'herb', 1, '剑龙类', 'species'),
    'Tuojiangosaurus':         ('沱江龙',       3500, 'herb', 1, '剑龙类', 'species'),
    'Miragaia':                ('米拉加亚龙',     2000, 'herb', 1, '剑龙类', 'species'),
    'Dacentrurus':             ('锐龙',        5000, 'herb', 1, '剑龙类', 'species'),
    #   甲龙类
    'Liaoningosaurus':         ('辽宁龙',          3, 'herb', 0, '甲龙类', 'species'),
    'Tarchia':                 ('多智龙',       3000, 'herb', 0, '甲龙类', 'species'),
    'Euoplocephalus':          ('包头龙',       3500, 'herb', 0, '甲龙类', 'species'),
    'Edmontonia':              ('埃德蒙顿甲龙',     3000, 'herb', 0, '甲龙类', 'species'),
    #   角龙类
    'Yinlong':                 ('隐龙',          15, 'herb', 0, '角龙类', 'species'),
    'Bagaceratops':            ('弱角龙',         20, 'herb', 0, '角龙类', 'species'),
    'Leptoceratops':           ('纤角龙',        100, 'herb', 0, '角龙类', 'species'),
    'Pentaceratops':           ('五角龙',       5000, 'herb', 1, '角龙类', 'species'),
    'Styracosaurus':           ('戟龙',        4000, 'herb', 1, '角龙类', 'species'),
    #   鸟脚类
    'Ouranosaurus':            ('豪勇龙',       2500, 'herb', 2, '鸟脚类', 'species'),
    'Lurdusaurus':             ('沉龙',        5500, 'herb', 2, '鸟脚类', 'species'),
    'Camptosaurus':            ('弯龙',        1000, 'herb', 1, '鸟脚类', 'species'),
    'Dryosaurus':              ('橡树龙',         80, 'herb', 0, '鸟脚类', 'species'),
    'Mantellisaurus':          ('曼特尔龙',      1500, 'herb', 1, '鸟脚类', 'species'),
    'Jinzhousaurus':           ('锦州龙',       1000, 'herb', 1, '鸟脚类', 'species'),
    'Brachylophosaurus':       ('短冠龙',       3000, 'herb', 1, '鸟脚类', 'species'),
    'Prosaurolophus':          ('原栉龙',       2000, 'herb', 1, '鸟脚类', 'species'),
    'Parasaurolophus':         ('副栉龙',       3000, 'herb', 2, '鸟脚类', 'species'),
    'Hypacrosaurus':           ('亚冠龙',       4000, 'herb', 1, '鸟脚类', 'species'),
    'Telmatosaurus':           ('沼泽龙',        600, 'herb', 1, '鸟脚类', 'species'),
    'Thescelosaurus':          ('奇异龙',        300, 'herb', 0, '鸟脚类', 'species'),
    'Orodromeus':              ('山奔龙',         20, 'herb', 0, '鸟脚类', 'species'),
    'Oryctodromeus':           ('掘奔龙',         30, 'herb', 0, '鸟脚类', 'species'),
    'Qantassaurus':            ('坎塔斯龙',        15, 'herb', 0, '鸟脚类', 'species'),
    #   兽脚类
    'Eodromaeus':              ('曙奔龙',          5, 'carn', 0, '兽脚类', 'species'),
    'Liliensternus':           ('理理恩龙',       200, 'carn', 0, '兽脚类', 'species'),
    'Sinraptor':               ('中国盗龙',      1500, 'carn', 0, '兽脚类', 'species'),
    'Acrocanthosaurus':        ('高棘龙',       5000, 'carn', 0, '兽脚类', 'species'),
    'Suchomimus':              ('似鳄龙',       2500, 'pisc', 0, '兽脚类', 'species'),
    'Kryptops':                ('隐面龙',        200, 'carn', 0, '兽脚类', 'species'),
    'Deltadromeus':            ('三角洲奔龙',     1000, 'carn', 0, '兽脚类', 'species'),
    'Bahariasaurus':           ('巴哈里亚龙',     4000, 'carn', 0, '兽脚类', 'species'),
    'Siamotyrannus':           ('暹罗暴龙',      1000, 'carn', 0, '兽脚类', 'species'),
    'Kinnareemimus':           ('金娜丽鸟龙',      100, 'omni', 0, '兽脚类', 'species'),
    'Fukuivenator':            ('福井猎龙',        25, 'carn', 0, '兽脚类', 'species'),
    'Dilong':                  ('帝龙',           7, 'carn', 0, '兽脚类', 'species'),
    'Beipiaosaurus':           ('北票龙',         35, 'herb', 1, '兽脚类', 'species'),
    'Mei':                     ('寐龙',           1, 'carn', 0, '兽脚类', 'species'),
    'Sinornithosaurus':        ('中国鸟龙',         3, 'carn', 0, '兽脚类', 'species'),
    'Yi':                      ('奇翼龙',       0.38, 'carn', 0, '兽脚类', 'species'),
    'Alioramus':               ('分支龙',      500, 'carn', 0, '兽脚类', 'species'),
    'Conchoraptor':            ('康可盗龙',        18, 'omni', 0, '兽脚类', 'species'),
    'Byronosaurus':            ('拜伦龙',          5, 'carn', 0, '兽脚类', 'species'),
    'Masiakasaurus':           ('玛西亚卡龙',       20, 'carn', 0, '兽脚类', 'species'),
    'Rahonavis':               ('胁空鸟龙',         1, 'carn', 0, '兽脚类', 'species'),
    'Unenlagia':               ('半鸟龙',         50, 'carn', 0, '兽脚类', 'species'),
    'Austroraptor':            ('南方盗龙',       300, 'carn', 0, '兽脚类', 'species'),
    'Dromaeosaurus':           ('驰龙',          20, 'carn', 0, '兽脚类', 'species'),
    'Saurornitholestes':       ('蜥鸟盗龙',        12, 'carn', 0, '兽脚类', 'species'),
    'Ornithomimus':            ('似鸟龙',        170, 'herb', 0, '兽脚类', 'species'),
    'Ornitholestes':           ('嗜鸟龙',         15, 'carn', 0, '兽脚类', 'species'),







    # ── 2026-11 扩充物种（非恐龙） ──────────────────────────
    #   翼龙类
    'Eudimorphodon':           ('真双型齿翼龙',        1, 'pisc', 0, '翼龙类', 'species'),
    'Dimorphodon':             ('双型齿翼龙',        2, 'carn', 0, '翼龙类', 'species'),
    'Dorygnathus':             ('矛颌翼龙',       2.5, 'pisc', 0, '翼龙类', 'species'),
    'Campylognathoides':       ('曲颌形翼龙',         3, 'pisc', 0, '翼龙类', 'species'),
    'Scaphognathus':           ('舟颌翼龙',         1, 'carn', 0, '翼龙类', 'species'),
    'Germanodactylus':         ('德国翼龙',         1, 'pisc', 0, '翼龙类', 'species'),
    'Pterodaustro':            ('南翼龙',          5, 'pisc', 0, '翼龙类', 'species'),
    'Istiodactylus':           ('帆翼龙',         25, 'carn', 0, '翼龙类', 'species'),
    'Tropeognathus':           ('龙骨翼龙',        80, 'pisc', 0, '翼龙类', 'species'),
    'Dsungaripterus':          ('准噶尔翼龙',       20, 'pisc', 0, '翼龙类', 'species'),
    'Sinopterus':              ('中国翼龙',         2, 'herb', 1, '翼龙类', 'species'),
    'Nemicolopterus':          ('隐居森林翼龙',     0.03, 'insect', 0, '翼龙类', 'species'),
    'Nyctosaurus':             ('夜翼龙',          2, 'pisc', 0, '翼龙类', 'species'),
    'Pteranodon':              ('无齿翼龙',        25, 'pisc', 0, '翼龙类', 'species'),
    'Azhdarcho':               ('阿兹达克翼龙',       50, 'carn', 0, '翼龙类', 'species'),
    'Zhejiangopterus':         ('浙江翼龙',        20, 'carn', 0, '翼龙类', 'species'),
    'Hatzegopteryx':           ('哈采格翼龙',      250, 'carn', 0, '翼龙类', 'species'),
    'Quetzalcoatlus':          ('风神翼龙',       200, 'carn', 0, '翼龙类', 'species'),
    #   鳄形类
    'Terrestrisuchus':         ('陆鳄',           3, 'carn', 0, '鳄形类', 'species'),
    'Hesperosuchus':           ('黄昏鳄',          5, 'carn', 0, '鳄形类', 'species'),
    'Sphenosuchus':            ('楔鳄',          10, 'carn', 0, '鳄形类', 'species'),
    'Orthosuchus':             ('直鳄',           3, 'carn', 0, '鳄形类', 'species'),
    'Protosuchus':             ('原鳄',          10, 'carn', 0, '鳄形类', 'species'),
    'Dibothrosuchus':          ('裂头鳄',          8, 'carn', 0, '鳄形类', 'species'),
    'Notosuchus':              ('南方鳄',         20, 'herb', 0, '鳄形类', 'species'),
    'Simosuchus':              ('狮鼻鳄',         10, 'herb', 0, '鳄形类', 'species'),
    'Chimaerasuchus':          ('奇美拉鳄',         5, 'herb', 0, '鳄形类', 'species'),
    'Sphagesaurus':            ('泥炭鳄',         10, 'herb', 0, '鳄形类', 'species'),
    'Armadillosuchus':         ('犰狳鳄',         30, 'omni', 0, '鳄形类', 'species'),
    'Kaprosuchus':             ('野猪鳄',        200, 'carn', 0, '鳄形类', 'species'),
    'Araripesuchus':           ('阿拉利坡鳄',       10, 'omni', 0, '鳄形类', 'species'),
    'Pakasuchus':              ('帕卡鳄',          2, 'omni', 0, '鳄形类', 'species'),
    'Theriosuchus':            ('野兽鳄',         2, 'carn', 0, '鳄形类', 'species'),  # 中文名据维基数据 zh 标签「野兽鳄」（与兽孔类 Therioherpeton 的「兽鳄」区分）
    'Libycosuchus':            ('利比亚鳄',        20, 'carn', 0, '鳄形类', 'species'),
    'Neuquensuchus':           ('内乌肯鳄',        10, 'carn', 0, '鳄形类', 'species'),
    'Bernissartia':            ('贝尼萨尔鳄',        5, 'carn', 0, '鳄形类', 'species'),
    'Pholidosaurus':           ('鳞鳄',         150, 'pisc', 0, '鳄形类', 'species'),
    'Leidyosuchus':            ('莱迪鳄',        150, 'pisc', 0, '鳄形类', 'species'),
    'Brachychampsa':           ('短鳄',         100, 'carn', 0, '鳄形类', 'species'),
    'Allodaposuchus':          ('异鳄',         200, 'carn', 0, '鳄形类', 'species'),
    'Thoracosaurus':           ('胸甲鳄',        300, 'pisc', 0, '鳄形类', 'species'),
    'Dyrosaurus':              ('森林鳄',        300, 'pisc', 0, '鳄形类', 'species'),
    'Terminonaris':            ('终结鳄',        800, 'pisc', 0, '鳄形类', 'species'),
    'Deinosuchus':             ('恐鳄',        5000, 'carn', 0, '鳄形类', 'species'),
    'Sarcosuchus':             ('帝鳄',        4000, 'pisc', 0, '鳄形类', 'species'),
    #   龟类
    # 25 kg：甲长 60–70 cm、全长约 91 cm，按现生陆龟/鳖的甲长—体重关系换算
    # 落在 20–30 kg。旧值 10 kg 只对应 40 cm 甲长，等于把一只中小型龟记成了
    # 一只大个儿的箱龟，承载力被高估了两三倍。
    'Proganochelys':           ('原龟',          25, 'herb', 0, '龟类',  'species'),
    'Proterochersis':          ('前石龟',          8, 'herb', 0, '龟类',  'species'),
    'Kayentachelys':           ('卡岩龟',          2, 'omni', 0, '龟类',  'species'),
    'Xinjiangchelys':          ('新疆龟',          2, 'omni', 0, '龟类',  'species'),
    'Sinemys':                 ('中国龟',          1, 'omni', 0, '龟类',  'species'),
    'Adocus':                  ('阿杜龟',         20, 'omni', 0, '龟类',  'species'),
    'Baena':                   ('贝纳龟',         10, 'omni', 0, '龟类',  'species'),
    'Nanhsiungchelys':         ('南雄龟',        100, 'herb', 0, '龟类',  'species'),
    'Kallokibotion':           ('巴亚齐德龟',       10, 'herb', 0, '龟类',  'species'),
    #   离龙类
    'Cteniogenys':             ('栉颌蜥',        0.2, 'insect', 0, '离龙类', 'species'),
    'Philydrosaurus':          ('爱水龙',        0.5, 'pisc', 0, '离龙类', 'species'),
    'Khurendukhosaurus':       ('呼仁都克龙',        1, 'pisc', 0, '离龙类', 'species'),
    'Tchoiria':                ('乔伊尔龙',         2, 'pisc', 0, '离龙类', 'species'),
    'Hyphalosaurus':           ('潜龙',           3, 'pisc', 0, '离龙类', 'species'),
    'Ikechosaurus':            ('伊克昭龙',         3, 'pisc', 0, '离龙类', 'species'),
    'Champsosaurus':           ('鳄龙',         50, 'pisc', 0, '离龙类', 'species'),
    'Simoedosaurus':           ('西莫多龙',        80, 'pisc', 0, '离龙类', 'species'),
    #   哺乳形类
    'Morganucodon':            ('摩根齿兽',      0.05, 'insect', 0, '哺乳形类', 'analog'),
    'Megazostrodon':           ('大带齿兽',      0.03, 'insect', 0, '哺乳形类', 'analog'),
    'Sinoconodon':             ('中国尖齿兽',      0.5, 'carn', 0, '哺乳形类', 'species'),
    'Hadrocodium':             ('巨颅兽',      0.002, 'insect', 0, '哺乳形类', 'analog'),
    'Docodon':                 ('柱齿兽',       0.03, 'insect', 0, '哺乳形类', 'analog'),
    'Haldanodon':              ('哈丹兽',       0.05, 'insect', 0, '哺乳形类', 'analog'),
    'Henkelotherium':          ('亨克尔兽',      0.03, 'insect', 0, '哺乳形类', 'analog'),
    'Fruitafossor':            ('弗鲁塔掘兽',       0.006, 'insect', 0, '哺乳形类', 'analog'),
    'Sinodelphys':             ('中国袋兽',      0.03, 'insect', 0, '哺乳形类', 'analog'),
    'Akidolestes':             ('阿基兽',       0.02, 'insect', 0, '哺乳形类', 'analog'),
    'Yanoconodon':             ('燕尖齿兽',       0.03, 'insect', 0, '哺乳形类', 'analog'),
    'Gobiconodon':             ('戈壁尖齿兽',          5, 'carn', 0, '哺乳形类', 'species'),
    'Spinolestes':             ('刺掠兽',        0.05, 'insect', 0, '哺乳形类', 'analog'),
    'Vincelestes':             ('文斯掠兽',        0.5, 'carn', 0, '哺乳形类', 'species'),
    'Nemegtbaatar':            ('纳摩盖特兽',      0.5, 'herb', 0, '哺乳形类', 'species'),
    'Asioryctes':              ('亚洲掘兽',      0.03, 'insect', 0, '哺乳形类', 'analog'),
    'Ukhaatherium':            ('乌哈兽',       0.02, 'insect', 0, '哺乳形类', 'analog'),
    'Didelphodon':             ('负鼠齿兽',         1, 'carn', 0, '哺乳形类', 'species'),

    # ── 中国肯氏兽动物群（中三叠，山西二马营组 / 新疆克拉玛依组）──────
    # 华北第一个有规模的陆生四足动物群：二齿兽类占多数，顶级捕食者是
    # 引鳄科的山西鳄而不是恐龙。年代 247–242 Ma（安尼期—拉丁期）。
    # 注意：本游戏帧从 228 Ma 起，这几条当前不会进场——它们是给
    # 「把帧前推到中三叠」准备的数据，也是这一批物种唯一可靠的出处。

    # ── 三叠纪伪鳄类与宽额鲵类（2026-11-14 补）────────────────────
    'Rutiodon':                ('狂齿鳄', 500, 'pisc', 0, '植龙类', 'species'),  # 北美钦利组等，卡尼—诺利
    'Pseudopalatus':           ('伪帕拉鳄', 400, 'pisc', 0, '植龙类', 'species'),  # 北美西南，诺利期，吻部具装饰性脊
    'Leptosuchus':             ('瘦鳄', 300, 'pisc', 0, '植龙类', 'species'),  # 北美，卡尼期，植龙科基干
    'Angistorhinus':           ('狭喙龙', 600, 'pisc', 0, '植龙类', 'species'),  # 北美+摩洛哥，卡尼期
    'Nicrosaurus':             ('尼克罗龙', 400, 'pisc', 0, '植龙类', 'species'),  # 西欧 Stubensandstein，诺利期
    'Mystriosuchus':           ('迷鳄', 300, 'pisc', 0, '植龙类', 'species'),  # 西欧，诺利期，吻极细长、半水生
    'Saurosuchus':             ('蜥鳄', 1500, 'carn', 0, '劳氏鳄类', 'species'),  # 阿根廷伊斯基瓜拉斯托组，卡尼期，劳氏鳄类最早的大体型掠食者
    'Fasolasuchus':            ('法索拉鳄', 2500, 'carn', 0, '劳氏鳄类', 'species'),  # 阿根廷 Los Colorados 组，诺利期，已知最大的劳氏鳄类之一
    'Rauisuchus':              ('劳氏鳄', 500, 'carn', 0, '劳氏鳄类', 'species'),  # 巴西，卡尼期
    'Teratosaurus':            ('怪兽鳄', 500, 'carn', 0, '劳氏鳄类', 'species'),  # 德国 Stubensandstein，诺利期；中文名据中文维基「怪獸鱷屬」；原名「巨齿龙」是 Megalosaurus 的旧译，属名 Teratosaurus 意为「怪物蜥蜴」，劳氏鳄类
    'Poposaurus':              ('波波龙', 200, 'carn', 0, '劳氏鳄类', 'species'),  # 北美，卡尼—诺利期，两足行走的劳氏鳄类
    'Aetosaurus':              ('坚蜥', 30, 'herb', 0, '坚蜥类', 'species'),  # 德国，诺利期，坚蜥类里体型最小的一类
    'Paratypothorax':          ('副正体龙', 150, 'herb', 0, '坚蜥类', 'species'),  # 北美+西欧，诺利期
    'Longosuchus':             ('隆鳄', 200, 'herb', 0, '坚蜥类', 'species'),  # 北美+摩洛哥，卡尼期
    'Scutarx':                 ('盾鳄', 100, 'herb', 0, '坚蜥类', 'species'),  # 北美钦利组，诺利期
    'Ornithosuchus':           ('鸟鳄', 400, 'carn', 0, '鸟鳄类', 'species'),  # 苏格兰 Lossiemouth，卡尼期，两足
    'Riojasuchus':             ('里约鳄', 200, 'carn', 0, '鸟鳄类', 'species'),  # 阿根廷，诺利期
    'Venaticosuchus':          ('脉鳄', 100, 'carn', 0, '鸟鳄类', 'species'),  # 阿根廷伊斯基瓜拉斯托组，卡尼期
    'Metoposaurus':            ('宽额螈', 250, 'pisc', 0, '两栖类', 'species'),  # 西欧，诺利期，宽额鲵科模式属

    # ── 离片椎类与干群无足类（2026-11-14 补，据用户提供文献）──────
    'Chinlestegophis':       ('钦利蛇螈', 0.3, 'insect', 0, '两栖类', 'species'),  # Pardo et al. 2017 PNAS——科罗拉多钦利组卡尼期干群无足类
    'Eocaecilia':            ('曙蚓螈', 0.05, 'insect', 0, '两栖类', 'species'),  # Jenkins & Walsh 1993；San Mauro et al. 2014——亚利桑那卡延塔组，最早的无足类之一
    'Cyclotosaurus':         ('', 300, 'pisc', 0, '两栖类', 'species'),  # Schoch 2013 JSP——德国诺利期大型离片椎类；查不到中文文献译名，按 §2.1 留空（前端回退拉丁名）；维基数据无 zh 标签，镜像站的「環龍龍」是机器直译，不采信
    'Plagiosaurus':          ('斜横螈', 100, 'pisc', 0, '两栖类', 'species'),  # Schoch 2013 JSP——德国诺利期 Stereospondyli

    # ── 晚侏罗冈瓦纳：Cañadón Calcáreo 组 + 敦达古鲁组（2026-11-14 补）──
    'Tehuelchesaurus':         ('特维尔切龙', 9000, 'herb', 2, '蜥脚类', 'species'),  # 阿根廷丘布特省 Cañadón Calcáreo 组，Oxfordian–Tithonian；圆顶龙科，体长约 15 m、估重 9 t（Paul 2010）
    'Brachytrachelopan':       ('短颈潘龙', 5000, 'herb', 0, '蜥脚类', 'species'),  # 同组；叉龙科，体长不足 10 m，颈长为其他叉龙科的 60%，专食 1–2 m 高植被
    'Almadasuchus':            ('阿尔马达鳄', 15, 'carn', 0, '鳄形类', 'species'),  # 同组 Puesto Almada 段（Oxfordian）；Hallopodidae，鳄形类冠群的姊妹群，已知最晚的非鳄形类鳄形动物之一
    'Dysalotosaurus':          ('难捕龙', 80, 'herb', 1, '鸟脚类', 'species'),  # 坦桑尼亚敦达古鲁组上启莫里阶；橡树龙科，体长 2.5 m、80 kg（Paul 2016），数千件标本产自同一骨床
    'Tendaguria':              ('敦达古鲁龙', 20000, 'herb', 2, '蜥脚类', 'species'),  # 同组；体长约 20 m，神经棘几乎消失，系统位置未定（或多孔椎龙类、或图里亚龙类）
    'Ostafrikasaurus':         ('东非龙', 1000, 'carn', 0, '兽脚类', 'species'),  # 同组上恐龙段；仅一颗 4.9 cm 牙齿，齿冠具厚锯齿与 11 条舌面隆突，是最早的棘龙科记录
    'Australodocus':           ('南方梁龙', 4000, 'herb', 1, '蜥脚类', 'species'),  # 同组；梁龙科，体长 17 m、4 t，冈瓦纳唯一确切的晚侏罗梁龙科

    # ── 澳大利亚与西非中—晚侏罗、早白垩（2026-11-14 补）────────────
    'Rhoetosaurus':            ('瑞拖斯龙', 9000, 'herb', 2, '蜥脚类', 'species'),  # 昆士兰 Walloon Coal Measures（Bathonian–Callovian）；体长 12–15 m，澳洲已知最完整的中生代蜥脚类骨架，也是澳洲最古老的恐龙之一
    'Ozraptor':                ('澳洲盗龙', 50, 'carn', 0, '兽脚类', 'species'),  # 西澳 Colalura 砂岩（Bajocian，约 170 Ma）；正模仅一段胫骨远端（8×4 cm），推测体长 2 m，可能是最古老的阿贝力龙超科
    'Koolasuchus':             ('酷拉龙', 500, 'pisc', 0, '两栖类', 'species'),  # 维多利亚 Strzelecki 群（Aptian，约 120 Ma）；小嘴螈科，体长 3–5 m，离片椎类最后的孑遗，极地冷水河流中的伏击者
    'Minmi':                   ('敏迷龙', 300, 'herb', 0, '甲龙类', 'species'),  # 昆士兰 Bungil 组（Aptian–Albian）；南半球第一个被命名的甲龙，体长 2–3 m，背部骨甲与尾侧棘刺
    'Muttaburrasaurus':        ('木他龙', 2800, 'herb', 1, '鸟脚类', 'species'),  # 昆士兰 Mackunda 组（Albian）；体长 7–8 m，中空突起的鼻部可能用于发声，澳洲最完整的恐龙骨架之一
    'Jobaria':                 ('约巴龙', 20000, 'herb', 2, '蜥脚类', 'species'),  # 尼日尔 Tiourarén 组（Bathonian–Oxfordian，2009 年修正）；体长 21.3 m、22.4 t，标本完整度 95%，脊椎构造原始、无鞭状尾
    'Afrovenator':             ('非洲猎龙', 2100, 'carn', 0, '兽脚类', 'species'),  # 同组；体长 8 m，斑龙科，头骨近乎完整，牙齿 5 cm，前肢三爪

    'Spinostropheus':          ('棘椎龙', 200, 'carn', 0, '兽脚类', 'species'),  # 尼日尔 Tiourarén 组；体长 4 m、200 kg（Paul 2010），颈椎上突发育，原始角鼻龙类

    # ── 北美莫里森组 / 早白垩 / 晚白垩（2026-11-14 补）────────────
    'Coelurus':                ('虚骨龙', 20, 'carn', 0, '兽脚类', 'species'),  # 莫里森组；体长 2.4 m、20 kg，尾椎中空（属名本义），莫里森组第一种被命名的小型兽脚类（Marsh 1879）
    'Marshosaurus':            ('马什龙', 250, 'carn', 0, '兽脚类', 'species'),  # 莫里森组克利夫兰-劳埃德采石场；头骨长 60 cm、体长 5–6 m，皮亚尼兹基龙科（Madsen 1976；Benson 2009）
    'Stokesosaurus':           ('史托龙', 150, 'carn', 0, '兽脚类', 'species'),  # 莫里森组；已知材料仅两件肠骨，泛暴龙类，与始暴龙近缘（Madsen 1974；Brusatte & Carr 2016）
    'Hesperosaurus':           ('西龙', 2500, 'herb', 1, '剑龙类', 'species'),  # 莫里森组下部第 1 地层带；体长 6–7 m、2–3 t，背板比剑龙低而长，保存了首个剑龙类背板角质鞘印痕（Carpenter et al. 2001）
    'Tanycolagreus':           ('长臂猎龙', 100, 'carn', 0, '兽脚类', 'species'),  # 莫里森组；体长约 3.3 m，前肢相对长，原始虚骨龙类（Carpenter et al. 2005）
    'Sauropelta':              ('蜥结龙', 1500, 'herb', 0, '甲龙类', 'species'),  # Cloverly 组；体长 5 m，结节龙科最早且最原始的成员之一，肩部具大型骨棘，尾长占体长近一半（Ostrom 1970；Carpenter 1984）
    'Chasmosaurus':            ('开角龙', 3000, 'herb', 2, '角龙类', 'species'),  # 恐龙公园组；体长 5–6 m、3.6 t，头盾具两对大孔，开角龙亚科的模式属（Lambe 1914）；**2026 年修订**：原归本属的 CMNFV 8800 已独立为 Cryptarcus，另有部分「罗氏开角龙」标本仍无法归入任何已知属
    'Struthiomimus':           ('似鸵龙', 150, 'omni', 0, '兽脚类', 'species'),  # 恐龙公园组—地狱溪组；体长 4 m，似鸟龙科，后肢胫骨长于股骨，奔跑速度估计可达 50 km/h（Osborn 1912）

    # ── 北美知名动物群补遗（2026-11-14）──────────────────────────
    'Vancleavea':              ('范克利夫龙', 40, 'pisc', 0, '主龙形类', 'species'),  # 钦利组；体长 1.2–3.9 m，全身覆骨质鳞甲、尾部有 30 片高骨板组成竖鳍，半水生（Long & Murry 1995；Nesbitt et al. 2009）
    'Machaeroprosopus':        ('剑鼻鳄', 600, 'pisc', 0, '植龙类', 'species'),  # 钦利组；体长可达 8 m，鼻部有刀状骨质冠，是钦利组最常见的植龙之一（Long & Murry 1995）
    'Oligokyphus':             ('小驼兽', 1, 'herb', 0, '兽孔类', 'species'),  # 卡延塔组；三瘤齿兽科，体长约 50 cm，仍保留退化的方骨—方轭骨关节，不是哺乳类（Hennig 1922）
    'Fruitadens':              ('弗鲁塔齿龙', 1, 'omni', 0, '鸟脚类', 'species'),  # 莫里森组；体长 65–75 cm、500–750 g，已知最小的鸟臀目恐龙之一，异齿龙科（Butler et al. 2010）
    'Nanosaurus':              ('侏儒龙', 10, 'herb', 0, '鸟脚类', 'species'),  # 莫里森组；体长约 1.2 m，二足善跑，分类长期混乱（曾归入 Othnielia/Nanosaurus 多名）（Marsh 1877；Carpenter & Galton 2018）
    'Lambeosaurus':            ('赖氏龙', 3000, 'herb', 2, '鸟脚类', 'species'),  # 恐龙公园组；体长 9–15 m，头冠呈斧状前倾，冠内鼻管位于前部（Parks 1923）
    'Stegoceras':              ('剑角龙', 40, 'herb', 0, '肿头龙类', 'species'),  # 恐龙公园组；体长 2 m，颅顶穹隆厚达 7 cm，肿头龙类的模式属（Lambe 1902）
    'Panoplosaurus':           ('胄甲龙', 1500, 'herb', 0, '甲龙类', 'species'),  # 恐龙公园组；体长 5–7 m，结节龙科，肩部有大片融合骨甲（Lambe 1919）
    'Anodontosaurus':          ('无齿甲龙', 2000, 'herb', 0, '甲龙类', 'species'),  # 马蹄谷组；体长 5 m，尾槌宽扁，正模因保存破损被误认为「无齿」（Sternberg 1929；Penkalski 2018）
    'Bambiraptor':             ('斑比盗龙', 2, 'carn', 0, '兽脚类', 'species'),  # 双药组；体长 0.7 m、2 kg，驰龙科，脑容量/体型比为已知恐龙最大，标本完整度 95%（Burnham et al. 2000）
    'Achelousaurus':           ('河神龙', 3000, 'herb', 2, '角龙类', 'species'),  # 双药组最上层；体长 6 m，鼻部为骨质隆起而非角，头盾顶端一对短角，厚鼻龙族（Sampson 1996）
    'Gryposaurus':             ('格里芬龙', 3000, 'herb', 1, '鸟脚类', 'species'),  # 双药组—恐龙公园组；体长 8–9 m，鼻部拱起呈钩状，鸭嘴龙科（Lambe 1914）
    'Kritosaurus':             ('小贵族龙', 3000, 'herb', 1, '鸟脚类', 'species'),  # 柯特兰组；体长 9 m，鼻骨拱起，与格里芬龙近缘（Brown 1910）
    'Sphaerotholus':           ('圆头龙', 40, 'herb', 0, '肿头龙类', 'species'),  # 地狱溪组；颅顶穹隆小而成球形，与剑角龙近缘，标本仅数块额顶骨（Goodwin et al. 2006）
    'Microvenator':            ('小猎龙', 5, 'carn', 0, '兽脚类', 'species'),  # Cloverly 组；体长 1.2 m（未成年个体），已知最原始的窃蛋龙类，1933 年 Brown 因混入恐爪龙牙齿误称「巨齿龙」（Ostrom 1970）
    'Zephyrosaurus':           ('西风龙', 10, 'herb', 0, '鸟脚类', 'species'),  # Cloverly 组；体长 1.8 m，棱齿龙类，可能营穴居（Sues 1980）
    'Aquilops':                ('鹰角龙', 2, 'herb', 0, '角龙类', 'species'),  # Cloverly 组；颅骨仅 84 mm（幼体），估成体体长 60 cm、1.5 kg，美洲最早的确切新角龙类（Farke et al. 2014）
    'Hippodraco':              ('马龙', 1000, 'herb', 1, '鸟脚类', 'species'),  # 雪松山组黄猫段下段；体长 4.5 m，基干禽龙类（McDonald et al. 2010）
    'Iguanacolossus':          ('鬣蜥巨龙', 3000, 'herb', 1, '鸟脚类', 'species'),  # 同层；体长 9 m，基干禽龙类，与马龙同文命名（McDonald et al. 2010）

    # ── 北美补遗第二批（原本误判为「查不到译名」）─────────────────
    'Revueltosaurus':          ('雷留图龙', 100, 'herb', 0, '主龙类', 'species'),  # 钦利组；牙齿与早期鸟臀目几乎无法区分，长期被当成三叠纪鸟臀目恐龙，2004 年找到完整骨骼后改归镶嵌踝类主龙（Hunt 1989；Parker et al. 2005）
    'Mymoorapelta':            ('迈摩尔甲龙', 500, 'herb', 0, '甲龙类', 'species'),  # 莫里森组第 4–5 地层带；体长 2.7 m，已知最早的甲龙类之一，与怪嘴龙并列（Kirkland & Carpenter 1994）
    'Koparion':                ('剖齿龙', 2, 'carn', 0, '兽脚类', 'species'),  # 莫里森组；仅一枚牙齿，齿冠似解剖刀，伤齿龙科，是該科最古老的记录之一（Chure 1994）
    'Yurgovuchia':             ('郊狼龙', 40, 'carn', 0, '兽脚类', 'species'),  # 雪松山组黄猫段；驰龙科，正模为部分颈椎与尾椎（Senter et al. 2012）
    'Moabosaurus':             ('摩押龙', 5000, 'herb', 1, '蜥脚类', 'species'),  # 雪松山组黄猫段道吞维斯采石场；体长 9.75 m，图里亚龙类，至少 18 个个体的 5 500 块骨骼（Britt et al. 2017）
    'Martharaptor':            ('玛莎盗龙', 50, 'carn', 0, '兽脚类', 'species'),  # 雪松山组；基干镰刀龙类，手爪深而强烈弯曲，介于铸镰龙与镰刀龙之间（Senter et al. 2012）
    'Nedcolbertia':            ('内德科尔特龙', 50, 'carn', 0, '兽脚类', 'species'),  # 雪松山组；基干坚尾龙类，三个个体，1998 年命名（Kirkland et al. 1998）
    'Atrociraptor':            ('野蛮盗龙', 20, 'carn', 0, '兽脚类', 'species'),  # 马蹄谷组；驰龙科，头骨粗壮、牙齿深锯齿，2022 年研究认为适合攻击大型猎物（Currie & Varricchio 2004）
    'Scolosaurus':             ('刺甲龙', 2000, 'herb', 0, '甲龙类', 'species'),  # 恐龙公园组下部；体长 6 m，尾槌圆锥形、肩部有大棘刺，长期被误当成包头龙（Nopcsa 1928；Penkalski 2013）
    'Dakotaraptor':            ('达科塔盗龙', 450, 'carn', 0, '兽脚类', 'species'),  # 地狱溪组；体长 5 m，已知最大的驰龙类之一，尺骨有羽茎瘤，证明大型驰龙前肢长飞羽（DePalma et al. 2015）
    'Acheroraptor':            ('冥河盗龙', 40, 'carn', 0, '兽脚类', 'species'),  # 地狱溪组；仅上颌骨与齿骨，已知最晚的驰龙类之一，与达科塔盗龙同期（Evans et al. 2013）
    'Alphadon':                ('阿法齿负鼠', 1, 'omni', 0, '哺乳形类', 'species'),  # 地狱溪组/兰斯组/斯科拉德组；体长约 30 cm，后兽下纲，牙齿显示杂食（Simpson 1929）
    'Bistahieversor':          ('虐龙', 2500, 'carn', 0, '兽脚类', 'species'),  # 柯特兰组；体长 9 m，北美最完整的基干暴龙类颅骨，64 颗牙、眼上有额外开孔（Carr & Williamson 2010）
    'Ziapelta':                ('齐亚甲龙', 2000, 'herb', 0, '甲龙类', 'species'),  # 柯特兰组猎人冲积段；体长 4.6–6.1 m，以新墨西哥齐亚族的太阳图腾命名（Arbour et al. 2014）
    'Bisticeratops':           ('比斯蒂角龙', 2000, 'herb', 0, '角龙类', 'species'),  # 柯特兰组；体长 5 m，开角龙亚科，头骨上有暴龙类咬痕且部分愈合（Dalman et al. 2022）
    'Ojoceratops':             ('白杨山角龙', 2000, 'herb', 0, '角龙类', 'species'),  # 奥霍阿拉莫组；外形极似三角龙，方形颈盾，鳞状骨是自衍征（Sullivan & Lucas 2010）
    'Glyptodontopelta':        ('雕齿甲龙', 1000, 'herb', 0, '甲龙类', 'species'),  # 奥霍阿拉莫组；仅皮内成骨，结节龙科，属名意为「雕齿兽的装甲」（Ford 2000；Burns 2008）

    # ── 南美知名动物群补遗（2026-11-14）──────────────────────────────
    # 每个属的年代写在自己的 range_manual 条目里，与生物群 ma 无关。
    'Exaeretodon':             ('冕齿兽', 60, 'herb', 0, '兽孔类', 'species'),  # 横齿兽科；体长 1.8 m，唯一有乳齿证据的非哺乳形犬齿兽——幼体不能咀嚼、需亲代照料（Cabrera 1943；Liu 2007；Abdala et al. 2002）
    'Hyperodapedon':           ('异平齿龙', 20, 'herb', 0, '喙头龙类', 'species'),  # 喙头龙目；体长 1.3 m、20 kg，上颌双排粗齿与下颌单排齿板剪切植物，是三叠纪最特化的植食者之一（Huxley 1859；Langer & Schultz 2000）
    'Chiniquodon':             ('奇尼瓜齿兽', 5, 'carn', 0, '兽孔类', 'species'),  # 奇尼瓜齿兽科；体型近狗，犬齿—臼齿全分化，次生腭与膈膜已出现，与早期恐龙同域竞争（von Huene 1936）
    'Massetognathus':          ('啮颌兽', 10, 'herb', 0, '兽孔类', 'species'),  # 横齿兽科；体长 50 cm，颊齿顶面平坦具多条横脊，专司磨碎植物茎根（Romer 1967）
    'Riojasaurus':             ('里奥哈龙', 7000, 'herb', 1, '蜥脚类', 'species'),  # 里奥哈龙科；体长 10 m、7 t，前后肢近等长、荐椎 4 节，是已知最早完全四足的蜥脚形类之一（Bonaparte 1969）
    'Coloradisaurus':          ('科罗拉多斯龙', 100, 'herb', 0, '蜥脚类', 'species'),  # 大椎龙科；体长约 4 m，与里奥哈龙同层但体型小得多，占据中型植食者生态位（Bonaparte 1978；Galton & Upchurch 2004）
    'Lessemsaurus':            ('莱森龙', 5000, 'herb', 2, '蜥脚类', 'species'),  # 黑丘龙科；体长约 9 m，颈椎较长、四肢柱状，处于原蜥脚类向蜥脚类过渡的位置（Bonaparte 1999；Pol & Powell 2007）
    'Zupaysaurus':             ('恶魔龙', 200, 'carn', 0, '兽脚类', 'species'),  # 新兽脚类；体长 4 m，头骨有两条矢状嵴，是南美最早的兽脚类之一（Arcucci & Coria 2003）
    'Gnathovorax':             ('噬颌龙', 80, 'carn', 0, '兽脚类', 'species'),  # 艾雷拉龙科；正模近乎完整（仅缺左胸带与左前肢），是已知最完整的艾雷拉龙科，提供了颅内软组织信息（Pacheco et al. 2019）
    'Pampadromaeus':           ('平原驰龙', 15, 'omni', 0, '蜥脚类', 'species'),  # 基干蜥脚形类；体长约 1.5 m、二足善奔，兼具兽脚类与蜥脚形类的镶嵌特征（Cabreira et al. 2011）
    'Sacisaurus':              ('塞龙', 30, 'herb', 0, '恐龙形类', 'species'),  # 西里龙科；体长 1.5 m，前颌两块骨片类似鸟臀目的前齿骨，是恐龙的最近亲之一（Ferigolo & Langer 2006）
    'Brasilodon':              ('巴西齿兽', 0.5, 'insect', 0, '哺乳形类', 'species'),  # 巴西齿兽科；体长约 12 cm，齿骨—鳞骨关节已成形，是最接近哺乳动物的三叠纪合弓类之一（Bonaparte et al. 2005）
    'Riograndia':              ('里奥格兰德兽', 0.2, 'insect', 0, '哺乳形类', 'species'),  # 三棱齿兽科；头骨长 3.5 cm，齿骨—鳞骨关节比巴西齿兽更接近哺乳动物，且是独立演化（Bonaparte et al. 2001；Rawson et al. 2024）
    'Jachaleria':              ('哈查尔兽', 200, 'herb', 0, '二齿兽类', 'species'),  # 史达勒克兽科；南美最后的二齿兽类之一，与里奥哈龙同层，标志二齿兽类在冈瓦纳的末路（Bonaparte 1971）
    'Mussaurus':               ('鼠龙', 500, 'herb', 1, '蜥脚类', 'species'),  # 板龙科；幼体全长仅 20 cm（最初被误认为鼠类大小），成体约 3 m、500 kg，巢群化石保存了胚胎与幼体（Bonaparte & Vince 1979；Pol & Powell 2007）
    'Patagosaurus':            ('巴塔哥尼亚龙', 9000, 'herb', 2, '蜥脚类', 'species'),  # 鲸龙科；体长 15 m，是南美最早的大型蜥脚类之一，至少 12 个个体的骨床（Bonaparte 1979；Holwerda et al. 2021）
    'Piatnitzkysaurus':        ('皮亚尼兹基龙', 700, 'carn', 0, '兽脚类', 'species'),  # 皮亚尼兹基龙科；体长 6.6 m，头骨带泪骨角，是南美中侏罗最完整的兽脚类（Bonaparte 1979；Rauhut 2004）
    'Eoabelisaurus':           ('始阿贝力龙', 1500, 'carn', 0, '兽脚类', 'species'),  # 阿贝力龙科；体长 7.5 m，已知最古老、最原始的阿贝力龙科，把该科记录前推 4 000 万年（Pol & Rauhut 2012）
    'Bagualia':                ('野马龙', 10000, 'herb', 2, '蜥脚类', 'species'),  # 真蜥脚类；牙齿砝瑯质厚达其他植食者的七倍，专啃针叶树；托阿尔期升温事件后取代原蜥脚类成为优势植食者（Pol et al. 2020）
    'Manidens':                ('手齿龙', 1, 'omni', 0, '鸟脚类', 'species'),  # 畸齿龙科；体长 60 cm，前颌有特化的犬状齿、颊齿具高冠，杂食（Pol et al. 2011）
    'Condorraptor':            ('神鹰盗龙', 300, 'carn', 0, '兽脚类', 'species'),  # 皮亚尼兹基龙科；体长约 4.5 m，与皮亚尼兹基龙同域共存（Rauhut 2005）
    'Volkheimeria':            ('佛克海姆龙', 3000, 'herb', 2, '蜥脚类', 'species'),  # 真蜥脚类；体长约 10 m，脊椎构造原始，与巴塔哥尼亚龙同层（Bonaparte 1979）
    'Asfaltovenator':          ('沥青猎龙', 1500, 'carn', 0, '兽脚类', 'species'),  # 异特龙超科；体长 7–8 m，兼具斑龙类与异特龙类的镶嵌特征，是异特龙超科已知最早的成员之一（Rauhut & Pol 2019）
    'Amargasaurus':            ('阿马加龙', 2500, 'herb', 1, '蜥脚类', 'species'),  # 叉龙科；体长 10 m，颈背神经棘分叉成两排长棘，是蜥脚类中最奇特的形态之一（Salgado & Bonaparte 1991）
    'Zapalasaurus':            ('萨帕拉龙', 5000, 'herb', 2, '蜥脚类', 'species'),  # 雷巴齐斯龙科；体长 20 m，与阿马加龙同层，说明早白垩的南美仍有梁龙超科（Salgado et al. 2006）
    'Mapusaurus':              ('马普龙', 5000, 'carn', 0, '兽脚类', 'species'),  # 鲨齿龙科；体长 12 m，至少 7 个个体的骨床，是已知最大的兽脚类之一（Coria & Currie 2006）
    'Skorpiovenator':          ('蝎猎龙', 1200, 'carn', 0, '兽脚类', 'species'),  # 阿贝力龙科；体长 6.2 m，头骨布满褶皱与结节、背侧两排开孔，正模近乎完整（Canale et al. 2009）
    'Cathartesaura':           ('秃鹫龙', 3000, 'herb', 1, '蜥脚类', 'species'),  # 雷巴齐斯龙科；乌因库尔组残存的梁龙类，颈椎骨板组合与内部气腔符合该科（Gallina & Apesteguía 2005）
    'Limaysaurus':             ('利迈河龙', 8000, 'herb', 1, '蜥脚类', 'species'),  # 雷巴齐斯龙科；体长 20 m，化石中保存胃石，与阿根廷龙、马普龙共享潟湖平原（Calvo & Salgado 1995；Salgado et al. 2004）
    'Ekrixinatosaurus':        ('爆诞龙', 1500, 'carn', 0, '兽脚类', 'species'),  # 阿贝力龙科；体长 7–9 m，吻部最宽处 40 cm，按比例是所有兽脚类中最宽的嘴（Calvo et al. 2004）
    'Megaraptor':              ('大盗龙', 1000, 'carn', 0, '兽脚类', 'species'),  # 大盗龙科；体长 8 m，手部第一指爪长 42 cm，最初被误认为驰龙类的镰刀爪（Novas 1998；Paul 2010）
    'Antarctosaurus':          ('南极龙', 12000, 'herb', 2, '蜥脚类', 'species'),  # 南极龙科；体长 18 m，肩高约 5 m，属名意为「北方的相反」而非南极洲（von Huene 1929）
    'Rocasaurus':              ('洛卡龙', 5000, 'herb', 1, '蜥脚类', 'species'),  # 萨尔塔龙科；体长约 8 m，艾伦组的小型泰坦巨龙类（Salgado & Azpilicueta 2000）
    'Panamericansaurus':       ('泛美龙', 3000, 'herb', 1, '蜥脚类', 'species'),  # 风神龙族；体长约 11 m，与洛卡龙同层（Calvo & Porfiri 2010）
    'Patagopelta':             ('巴塔哥甲龙', 300, 'herb', 0, '甲龙类', 'species'),  # 副甲龙类；体长约 2 m，南美第一个被命名的甲龙类，体型小是先天而非幼体（Riguetti et al. 2022）
    'Aucasaurus':              ('奥卡龙', 700, 'carn', 0, '兽脚类', 'species'),  # 阿贝力龙科；正模保存到头骨至第 13 尾椎，已知最完整的阿贝力龙科之一，头骨有生前受创痕迹（Coria et al. 2002）
    'Koleken':                 ('粘土岩龙', 500, 'carn', 0, '兽脚类', 'species'),  # 阿贝力龙科；2024 年命名，与食肉牛龙同层共存，证明拉科洛尼亚组至少有兩種阿贝力龙科（Pol et al. 2024）
    'Baurutitan':              ('包鲁巨龙', 15000, 'herb', 2, '蜥脚类', 'species'),  # 岩盔龙类；体长约 14 m，包鲁群马里利亚组，与乌贝拉巴巨龙、三角区龙同层（Kellner et al. 2005）
    'Uberabatitan':            ('乌贝拉巴巨龙', 25000, 'herb', 2, '蜥脚类', 'species'),  # 岩盔龙类；体长 27 m，巴西已知最大的蜥脚类，包鲁群最年轻的泰坦巨龙类（Salgado & Carvalho 2008）
    'Maxakalisaurus':          ('马萨卡利神龙', 10000, 'herb', 1, '蜥脚类', 'species'),  # 风神龙族；体长约 13 m，皮内成骨已被描述，亚当曼蒂纳组（Kellner et al. 2006）
    'Trigonosaurus':           ('三角区龙', 8000, 'herb', 1, '蜥脚类', 'species'),  # 岩盔龙类；模式种产自乌贝拉巴附近的塞拉达加尔加段，与包鲁巨龙同层（Campos et al. 2005）
    'Aeolosaurus':             ('风神龙', 10000, 'herb', 1, '蜥脚类', 'species'),  # 风神龙族模式属；尾椎前关节突延长成棒状，是识别该族的标志（Powell 1987）
    'Gondwanatitan':           ('冈瓦纳巨龙', 7000, 'herb', 1, '蜥脚类', 'species'),  # 风神龙族；体长约 7 m，亚当曼蒂纳组的小型泰坦巨龙类（Kellner & Azevedo 1999）
    'Mariliasuchus':           ('马里利亚鳄', 30, 'omni', 0, '鳄形类', 'species'),  # 诺托鳄类；陆生、鼻孔前位、齿列分化为门齿状—犬齿状—臼齿状，杂食（Carvalho & Bertini 1999）
    'Uruguaysuchus':           ('乌拉圭鳄', 40, 'carn', 0, '鳄形类', 'clade'),  # 诺托鳄类乌拉圭鳄科；乌拉圭吉琼组，体长约 1.2 m；与马达加斯加 Simosuchus、非洲 Anatosuchus 同科，是南美—非洲陆桥的证据
    'Adamantinasuchus':        ('阿达曼蒂纳鳄', 15, 'omni', 0, '鳄形类', 'species'),  # 诺托鳄类；头骨短高、眼窝前移，小型陆生杂食鳄形类（Nobre & Carvalho 2006）

    # ── 南美第二批：翼龙 / 鸟 / 蛇 / 鳄 / 恐龙（2026-11-14）──────────
    'Sanjuansaurus':           ('圣胡安龙', 150, 'carn', 0, '兽脚类', 'species'),  # 艾雷拉龙科；股骨 39.5 cm、体长约 3 m，与艾雷拉龙、南十字龙互为姊妹群，是已知最早的恐龙之一（Alcober & Martínez 2010）
    'Adeopapposaurus':         ('远食龙', 70, 'herb', 0, '蜥脚类', 'species'),  # 大椎龙科；上下颌前端覆角质喙、颈部细长，属名意为「遥远进食的蜥蜴」；四个个体与两个头骨同层（Martínez 2009）
    'Allkaruen':               ('古脑翼龙', 2, 'pisc', 1, '翼龙类', 'species'),  # 双型齿翼龙类；仅一个颅骨，CT 重建显示其中脑与内耳为「镶嵌型」——既保留基干翼龙的小脑形态，又有进步翼龙的粗大半规管（Codorniú et al. 2016）
    'Bajadasaurus':            ('巴哈达龙', 3000, 'herb', 1, '蜥脚类', 'species'),  # 叉龙科；颈椎神经棘向前伸长成两排棘刺，与阿马加龙同源；头骨 44 颗铅笔状牙齿只长在颌前（Gallina et al. 2019）
    'Leinkupal':               ('末梁龙', 5000, 'herb', 2, '蜥脚类', 'species'),  # 梁龙亚科；体长 9 m，是已知最晚的梁龙科，证明该支系在白垩纪并未灭绝（Gallina et al. 2014）
    'Ninjatitan':              ('忍者巨龙', 8000, 'herb', 2, '蜥脚类', 'species'),  # 泰坦巨龙形类；已知最早的泰坦巨龙类之一，把该支系南美记录推到贝里亚期（Carballido et al. 2021）
    'Amargatitanis':           ('阿马加巨龙', 4000, 'herb', 2, '蜥脚类', 'species'),  # 泰坦巨龙类；与阿马加龙、萨帕拉龙同层，三属占据不同取食高度（Apesteguía 2007）
    'Ligabueino':              ('力加布龙', 3, 'carn', 0, '兽脚类', 'species'),  # 阿贝力龙超科；体长不足 1 m，拉阿马尔加组唯一命名的兽脚类，威胁不到同层的阿马加龙（Bonaparte 1996）
    'Agustinia':               ('奥古斯丁龙', 10000, 'herb', 2, '蜥脚类', 'species'),  # 雷巴齐斯龙科；体长 15 m，曾被复原为背部带骨板，现证实是肋骨与骨盆错置（Bonaparte 1999；Bellardini et al. 2022）
    'Rayososaurus':            ('雷尤守龙', 5000, 'herb', 2, '蜥脚类', 'species'),  # 雷巴齐斯龙科；与非洲的雷巴齐斯龙近缘，是南美—非洲陆桥在早白垩仍存在的证据（Bonaparte 1996）
    'Tyrannotitan':            ('魁纣龙', 6000, 'carn', 0, '兽脚类', 'species'),  # 鲨齿龙科；体长 12 m，身体粗壮度仅次于霸王龙，与南方巨兽龙、马普龙同族（Novas et al. 2005）
    'Chubutisaurus':           ('丘布特龙', 12000, 'herb', 2, '蜥脚类', 'species'),  # 泰坦巨龙形类；体长 18–20 m，是魁纣龙的主要猎物之一（Del Corro 1975；Carballido et al. 2011）
    'Santanadactylus':         ('桑塔纳翼龙', 20, 'pisc', 1, '翼龙类', 'species'),  # 翼手龙类；翼展约 3 m，桑塔纳组最早命名的翼龙之一（de Buisonjé 1980）
    'Tupandactylus':           ('雷神翼龙', 20, 'omni', 1, '翼龙类', 'species'),  # 古神翼龙科；头冠由两根骨棒支撑、大半为角质软组织，冠高超过头骨本身；无齿（Kellner & Campos 2007）
    'Thalassodromeus':         ('掠海翼龙', 30, 'carn', 0, '翼龙类', 'species'),  # 掠海翼龙科；头骨 1.4 m、冠几乎占一半，下颌无齿、边缘如剪刀，可能贴水面掠捕（Kellner & Campos 2002）
    'Buitreraptor':            ('阿根廷鹫龙', 3, 'carn', 0, '兽脚类', 'species'),  # 驰龙科；体长 1.5 m、3 kg，吻部细长、牙齿无锯齿，取食小型猎物；半鸟亚科在冈瓦纳的首次确认（Makovicky et al. 2005）
    'Najash':                  ('纳哈什蛇', 2, 'carn', 0, '蛇类', 'species'),  # 基干蛇类；保留发达的後肢并伸出肋笼之外、荐椎与骨盆仍相连，是蛇类身体构型起源的关键化石（Apesteguía & Zaher 2006）；中文名据维基数据 zh 标签「納哈什蛇」；原「纳哈什」缺类群后缀
    'Gualicho':                ('瓜利乔龙', 500, 'carn', 0, '兽脚类', 'species'),  # 坚尾龙类；体长 6–7 m，前肢极度缩短、可能仅两指，与暴龙类、阿贝力龙类趋同（Apesteguía et al. 2016）
    'Caiuajara':               ('凯瓦神翼龙', 5, 'pisc', 1, '翼龙类', 'species'),  # 古神翼龙科；翼展 2.35 m，同一骨床保存数十个不同年龄个体，是翼龙群居育幼的直接证据（Manzig et al. 2014）
    'Alvarezsaurus':           ('阿瓦拉慈龙', 5, 'insect', 0, '兽脚类', 'species'),  # 阿瓦拉慈龙科；体长 1.4 m，前肢粗短、爪钩状，取食昆虫；该科的模式属（Bonaparte 1991）
    'Patagopteryx':            ('巴塔哥鸟', 10, 'omni', 0, '鸟类', 'species'),  # 真鸟类；家鸡大小，胸骨无龙骨突、无叉骨、前肢短于后肢，是恐龙第二次失去飞行能力最早的明确例子（Alvarenga & Bonaparte 1992）
    'Neuquenornis':            ('内乌肯鸟', 1, 'carn', 0, '鸟类', 'species'),  # 反鸟亚纲；跗跖骨 46.8 mm、体长约 30 cm，是当时体型最大的反鸟之一，与昆卡鸟、华夏鸟近缘（Chiappe & Calvo 1994）
    'Dinilysia':               ('恐蛇', 5, 'carn', 0, '蛇类', 'species'),  # 恐蛇科；体长 1.5–2 m，已完全失去四肢与肩带、骨盆带，内耳前庭宽大成球形，指示穴居生活（Woodward 1901；Yi & Norell 2015）
    'Comahuesuchus':           ('科玛绘鳄', 10, 'omni', 0, '鳄形类', 'species'),  # 诺托鳄类；吻短、颊齿呈叶状，小型陆生杂食鳄形类，与马里利亚鳄近缘（Bonaparte 1991）
    'Lomasuchus':              ('洛马鳄', 150, 'carn', 0, '鳄形类', 'species'),  # 佩罗鳄科；吻部深、牙齿粗壮，陆生伏击型掠食者（Gasparini et al. 1991）
    'Wargosuchus':             ('座狼鳄', 100, 'carn', 0, '鳄形类', 'species'),  # 包鲁鳄科；仅一个前上颌与齿骨，牙齿侧扁带锯齿，陆生hypercarnivore（Martinelli & Pais 2008）
    'Patagonykus':             ('巴塔哥爪龙', 10, 'insect', 0, '兽脚类', 'species'),  # 阿瓦拉慈龙科；巴塔哥爪龙亚科的模式属，前肢特化适于挖掘（Novas 1996）
    'Bonatitan':               ('博纳巨龙', 6000, 'herb', 1, '蜥脚类', 'species'),  # 萨尔塔龙科；艾伦组泰坦巨龙类，与洛卡龙、泛美龙同层（Martinelli & Forasiepi 2004）
    'Willinakaqe':             ('南似鸭龙', 3000, 'herb', 1, '鸟脚类', 'species'),  # 鸭嘴龙科；南美少数确切的鸭嘴龙类之一，艾伦组（Juárez Valieri et al. 2010）
    'Lapampasaurus':           ('拉潘帕龙', 1000, 'herb', 1, '鸟脚类', 'species'),  # 鸭嘴龙科；仅部分骨架与椎骨，拉潘帕省立博物馆藏（Coria et al. 2012）
    'Bonapartenykus':          ('波氏爪龙', 40, 'insect', 0, '兽脚类', 'species'),  # 阿瓦拉慈龙科；体长 2.4–2.6 m，该科最大的成员之一；正模与数枚蛋同层，死于产卵过程中（Agnolín et al. 2012）
    'Bonapartesaurus':         ('波拿巴龙', 3000, 'herb', 1, '鸟脚类', 'species'),  # 鸭嘴龙科；神经棘高，艾伦组（Cruzado-Caballero & Powell 2017）
    'Aerotitan':               ('风巨神翼龙', 50, 'carn', 0, '翼龙类', 'species'),  # 神龙翼龙科；仅一块 264 mm 的吻部，无齿，翼展估计 5 m 以上，是南美第一个确切的神龙翼龙科（Novas et al. 2012）
    'Limenavis':               ('阈鸟', 1, 'carn', 0, '鸟类', 'species'),  # 扇尾类；已知干群鸟类中最接近现生鸟类共同祖先的物种之一（Clarke & Chiappe 2001）
    'Enantiornis':             ('反鸟', 0.5, 'carn', 0, '鸟类', 'species'),  # 反鸟亚纲；该亚纲的模式属，牙齿仍存、胸骨具龙骨突，营飞行生活（Walker 1981）
    'Soroavisaurus':           ('姐妹鸟龙鸟', 0.5, 'carn', 0, '鸟类', 'species'),  # 反鸟亚纲鸟龙鸟科；与内乌肯鸟近缘，阿根廷萨尔塔 El Brete 动物群（Chiappe 1993）
    'Pycnonemosaurus':         ('密林龙', 2900, 'carn', 0, '兽脚类', 'species'),  # 阿贝力龙科；体长 9 m，已知最大的阿贝力龙科之一，巴西马托格罗索（Kellner & Campos 2002）
    'Stratiotosuchus':         ('兵鳄', 400, 'carn', 0, '鳄形类', 'species'),  # 包鲁鳄科；头骨深、吻部侧扁，陆生顶级掠食者，包鲁盆地（Campos et al. 2001）
    'Campinasuchus':           ('坎皮纳鳄', 100, 'carn', 0, '鳄形类', 'species'),  # 包鲁鳄科；亚当曼蒂纳组的小型陆生鳄形类（Carvalho et al. 2011）
    'Gondwanasuchus':          ('冈瓦纳鳄', 50, 'carn', 0, '鳄形类', 'species'),  # 包鲁鳄科；头骨强烈侧扁、牙齿具深沟、可能具双眼视觉；体型小，占据小型兽脚类的生态位（Marinho et al. 2013）
    'Aplestosuchus':           ('饕餮鳄', 200, 'carn', 0, '鳄形类', 'species'),  # 包鲁鳄科；正模腹内保存了一只小鳄形类的遗骸，是白垩纪鳄类捕食鳄类的直接证据（Godoy et al. 2014）
    'Pissarrachampsa':         ('皮萨拉鳄', 150, 'carn', 0, '鳄形类', 'species'),  # 包鲁鳄科；狗形头骨、巨大犬齿、陆生四肢，完全缺乏骨皮（Montefeltro et al. 2011）
    'Peirosaurus':             ('佩罗鳄', 300, 'carn', 0, '鳄形类', 'species'),  # 佩罗鳄科；马斯特里赫特期巴西，吻部深、牙齿粗壮（Price 1955）
    'Uberabasuchus':           ('乌贝拉巴鳄', 200, 'carn', 0, '鳄形类', 'species'),  # 佩罗鳄科；乌贝拉巴附近的包鲁群，陆生肉食（Carvalho et al. 2004）

    # ── 南美第三批：翼龙 / 鸟 / 蛇 / 哺乳 / 龟 / 鳄（2026-11-14）────────
    # 中文名留空的条目：中文文献里查不到通行译名，按约定不硬造，前端回退显示拉丁名。
    'Cearadactylus':           ('西阿翼龙', 15, 'pisc', 1, '翼龙类', 'species'),  # 鸟掌翼龙科；翼展 4–5.5 m、15 kg，上下颌牙齿交锁，适合咬住滑鱼（Leonardi & Borgomanero 1985）
    'Brasileodactylus':        ('巴西翼龙', 10, 'pisc', 1, '翼龙类', 'species'),  # 鸟掌翼龙科；翼展约 4 m，吻长而尖、前段圆锥状齿向前倾（Kellner 1984）
    'Unwindia':                ('安文翼龙', 5, 'pisc', 1, '翼龙类', 'species'),  # 枪嘴翼龙科；仅一段吻部，属名纪念翼龙研究者 David Unwin（Martill 2011）
    'Bicentenaria':            ('双百龙', 50, 'carn', 0, '兽脚类', 'species'),  # 虚骨龙类；体长 2.5–3 m，正模含多个个体的 disarticulated 骨骼，为阿根廷五月革命两百周年命名（Novas et al. 2012）
    'Alnashetri':              ('纤腿龙', 2, 'insect', 0, '兽脚类', 'species'),  # 阿瓦拉慈龙超科；仅一条关联后肢，胫骨远端具独特低嵴，与首楔齿蜥、纳哈什同层（Makovicky et al. 2012）
    'Priosphenodon':           ('首楔齿蜥', 5, 'herb', 0, '喙头类', 'species'),  # 楔齿蜥类；坎德勒罗斯组的小型植食喙头类，与早期蛇、哺乳动物同处一个「小型脊椎动物」群落（Apesteguía & Novas 2003）
    'Oxalaia':                 ('奥沙拉龙', 4000, 'pisc', 0, '兽脚类', 'species'),  # 棘龙科；体长 12–14 m，巴西最大兽脚类，前颌骨齿列显示以鱼为主（Kellner et al. 2011）
    'Overosaurus':             ('奥韦罗龙', 5000, 'herb', 1, '蜥脚类', 'species'),  # 风神龙族；体长 10 m，岩盔龙类中体型最小者之一，40 节关联椎骨（Coria et al. 2013）
    'Neuquenraptor':           ('内乌肯盗龙', 15, 'carn', 0, '兽脚类', 'species'),  # 驰龙科半鸟亚科；波特苏埃洛组，与半鸟龙近缘（Novas & Pol 2005）
    'Madtsoia':                ('玛德松纳蛇', 200, 'carn', 0, '有鳞类', 'species'),  # 巨蛇科；体长可达 6 m，口腔无活动的方骨，只能吞食较小的猎物（Simpson 1933；La Colonia 材料）
    'Patagomaia':              ('巴塔哥母兽', 14, 'omni', 0, '哺乳形类', 'species'),  # 哺乳形类；体重 14 kg，是中生代已知最大的哺乳动物之一，髋臼完全愈合（Chimento et al. 2024）
    'Maip':                    ('迈普龙', 5000, 'carn', 0, '兽脚类', 'species'),  # 大盗龙科；体长 9–10 m，已知最大的大盗龙类，乔里洛组（Rolando et al. 2022）
    'Isasicursor':             ('伊萨西奔龙', 200, 'herb', 1, '鸟脚类', 'species'),  # 薄板类；乔里洛组的小型鸟脚类，与迈普龙、努洛巨龙同层（Novas et al. 2019）
    'Nullotitan':              ('努洛巨龙', 10000, 'herb', 2, '蜥脚类', 'species'),  # 泰坦巨龙类；乔里洛组，南美最南端的晚白垩世蜥脚类之一（Novas et al. 2019）
    'Secernosaurus':           ('独孤龙', 1000, 'herb', 1, '鸟脚类', 'species'),  # 鸭嘴龙科；体长 4–5 m，南美第一个被命名的鸭嘴龙类，属名意为「分离的蜥蜴」（Brett-Surman 1979）
    'Talenkauen':              ('小头龙', 300, 'herb', 1, '鸟脚类', 'species'),  # 薄板类；体长 4 m，前颌仍保留牙齿、尚有第一趾；正模旁保存一枚刚孵化的幼体牙齿（Novas et al. 2004；Rozadilla et al. 2020）
    'Maaradactylus':           ('', 20, 'pisc', 1, '翼龙类', 'species'),  # 鸟掌翼龙科；头骨 75 cm，为阿拉里佩盆地最大的鸟掌翼龙类之一（Bantim et al. 2014）
    'Faxinalipterus':          ('法希纳尔翼龙', 1, 'pisc', 1, '翼龙类', 'species'),  # 三叠纪的翼龙形类；仅少量肢骨，是南美最古老的「可能属于翼龙」的记录（Bonaparte et al. 2010）
    'Coloniatherium':          ('科洛尼亚兽', 1, 'omni', 0, '哺乳形类', 'species'),  # 干群兽类（南贼兽类）；拉科洛尼亚组的小型哺乳动物（Rougier et al. 2009）
    'Reigitherium':            ('瑞吉兽', 0.5, 'herb', 0, '哺乳形类', 'species'),  # 干群兽类；牙齿高冠，推测植食或杂食（Bonaparte 1990）
    'Aoniraptor':              ('', 300, 'carn', 0, '兽脚类', 'species'),  # 大盗龙类；体长 6 m，乌因库尔组 Violante 农场（Motta et al. 2016）
    'Ilokelesia':              ('肌肉龙', 500, 'carn', 0, '兽脚类', 'species'),  # 阿贝力龙科；乌因库尔组，保留原始与衍生特征镶嵌（Coria & Salgado 1998）
    'Choconsaurus':            ('乔冈龙', 8000, 'herb', 2, '蜥脚类', 'species'),  # 泰坦巨龙类；乌因库尔组，与马普龙、阿根廷龙同层（Simón et al. 2017）
    'Taurovenator':            ('牛猎龙', 1000, 'carn', 0, '兽脚类', 'species'),  # 鲨齿龙科；仅眶后骨与部分骨骼，乌因库尔组（Rolando et al. 2016）
    'Viavenator':              ('道猎龙', 700, 'carn', 0, '兽脚类', 'species'),  # 阿贝力龙科；巴霍德拉卡尔帕组，正模含完整颅腔（Filippi et al. 2016）
    'Tratayenia':              ('特拉塔尼亚龙', 1000, 'carn', 0, '兽脚类', 'species'),  # 大盗龙科；仅背椎与荐椎，巴霍德拉卡尔帕组（Poropat et al. 2018）
    'Barreirosuchus':          ('巴雷鲁鳄', 200, 'carn', 0, '鳄形类', 'species'),  # 包鲁鳄科；亚当曼蒂纳组，吻部较其他包鲁鳄宽（Franco-Rosas et al. 2011）
    'Caipirasuchus':           ('凯皮拉鳄', 20, 'omni', 0, '鳄形类', 'species'),  # 泥炭鳄科；小型陆生杂食鳄形类，前齿抓取、后齿研磨；2024 年发现其翼骨腔可能用于发声（Iori & Carvalho 2011）
    'Notobatrachus':           ('南方蛙', 0.5, 'insect', 0, '两栖类', 'species'),  # 原始蛙类；卡尼亚东阿斯法托组的无尾类，是南美最早的蛙（Reig 1956；Báez & Nicoli 2004）
    'Prochelidella':           ('原蛇颈龟', 5, 'omni', 0, '龟类', 'species'),  # 蛇颈龟科；巴霍德拉卡尔帕组的小型侧颈龟（Lapparent de Broin & de la Fuente 2001）
    'Yaminuechelys':           ('亚米纽龟', 20, 'omni', 0, '龟类', 'species'),  # 蛇颈龟科；甲长可达 80 cm，阿根廷巴塔哥尼亚最晚白垩世（de la Fuente et al. 2001）
    'Arackar':                 ('阿拉卡尔龙', 5000, 'herb', 2, '蜥脚类', 'species'),  # 岩盔龙类；智利阿塔卡马 Hornitos 组，智利最完整的蜥脚类标本（Rubilar-Rogers et al. 2021）
    'Quilmesaurus':            ('酋尔龙', 500, 'carn', 0, '兽脚类', 'species'),  # 阿贝力龙科；仅股骨远端与胫骨，艾伦组（Coria 2001）
    'Huallasaurus':            ('呼阿拉龙', 1000, 'herb', 1, '鸟脚类', 'species'),  # 鸭嘴龙科；原被归入独孤龙，2022 年独立成属（Rozadilla et al. 2022）
    'Kelumapusaura':           ('凯卢马普龙', 3000, 'herb', 1, '鸟脚类', 'species'),  # 鸭嘴龙科；艾伦组，南美鸭嘴龙类单系群的成员（Rozadilla et al. 2022）
    'Gonkoken':                ('似鹄龙', 1000, 'herb', 1, '鸟脚类', 'species'),  # 基干鸭嘴龙类；智利多罗特亚组，填补南美鸭嘴龙类早期记录（Alarcón-Muñoz et al. 2023）；中文名据中文维基「似鵠龍屬」（维基数据标签作「擬鵝龍屬」）；属名在阿奥尼肯克语中意为「像鹅一样」
    'Menucocelsior':           ('深潭龙', 3000, 'herb', 1, '蜥脚类', 'species'),  # 泰坦巨龙类；艾伦组，与洛卡龙、泛美龙同层（Rolando et al. 2022）

    # ── 南美晚三叠世小型类群（2026-11-14，中文名待定）─────────────────
    'Bagualosaurus':           ('巴瓜尔龙', 30, 'herb', 1, '蜥脚类', 'species'),  # 蜥脚形类；体长约 2.5 m，圣玛丽亚组，已知最早的大型化蜥脚形类之一（Pretto et al. 2018）
    'Nhandumirim':             ('小鶆䴈龙', 10, 'omni', 0, '蜥脚类', 'species'),  # 蜥脚形类；圣玛丽亚组的小型个体，股骨组织学显示为独立物种而非幼体（Marsola et al. 2019）
    'Probainognathus':         ('原搓颌兽', 3, 'carn', 0, '兽孔类', 'species'),  # 中文名据《古脊椎动物学报》中国尖齿兽一文（原文如此）；新颌兽类；犬齿兽中最早出现下颌双关节的属之一，是哺乳动物中耳演化的关键环节（Romer 1970）
    'Teyumbaita':              ('', 50, 'herb', 0, '喙头类', 'species'),  # 喙头龙类；卡图里塔组的植食喙头类，头骨短宽、齿板发达（Montefeltro et al. 2010）
    'Prozostrodon':            ('原带齿兽', 2, 'carn', 0, '哺乳形类', 'species'),  # 巴西齿兽科；保留双关节下颌，处于犬齿兽向哺乳形类过渡的位置（Bonaparte & Barberena 2001）
    'Siriusgnathus':           ('天狼颌兽', 10, 'herb', 0, '兽孔类', 'species'),  # 中文名据中文维基「天狼颔兽属」（颔为维基误字，从「颌」）；横齿兽科；卡图里塔组，颊齿宽大、适于研磨植物（Martinelli et al. 2017）

    # ── 南极 Snow Hill Island 组 + 南美第四批（2026-11-14）────────────
    # 中文名为空的条目：中文文献查不到通行译名，按约定不硬造。
    'Morrosaurus':             ('莫罗龙', 50, 'herb', 0, '鸟脚类', 'species'),  # 南极詹姆斯罗斯岛雪丘岛组；薄板类，体长 4.5–5 m，比同岛的特里尼龙大一倍有余；正模仅一条右后肢，第四跖骨后突包裹第三跖骨（Rozadilla et al. 2016）
    'Imperobator':             ('强战龙', 150, 'carn', 0, '兽脚类', 'species'),  # 同组 Cape Lamb 段；半鸟龙科，高 2 m，体型与犹他盗龙相当，是已知最大的近鸟类之一；因第二趾无镰刀爪被排除出驰龙科（Ely & Case 2019）
    'Dreadnoughtus':           ('无畏龙', 49000, 'herb', 2, '蜥脚类', 'species'),  # 阿根廷圣克鲁斯省垒丘组；体长 26 m，2020 年重新估算体重 49 t，化石保存完整度逾 70%，是已知最完整的巨型泰坦巨龙类（Lacovara et al. 2014；Bates et al. 2015）
    'Puertasaurus':            ('普尔塔龙', 70000, 'herb', 2, '蜥脚类', 'species'),  # 阿根廷巴塔哥尼亚帕里艾克组；背椎宽 1.68 m，创脊椎动物最宽脊椎骨纪录，体长 30 m、估重 60–75 t，与阿根廷龙竞争最大陆生动物（Novas et al. 2005）
    'Saltasaurus':             ('萨尔塔龙', 7000, 'herb', 1, '蜥脚类', 'species'),  # 阿根廷萨尔塔省 Lecho 组；体长 12 m，第一个被确认具皮内成骨的蜥脚类，骨板直径 0.5–11 cm；奥卡马韦沃蛋巢产地被认为属于本属（Bonaparte & Powell 1980）
    'Mendozasaurus':           ('门多萨龙', 10000, 'herb', 2, '蜥脚类', 'species'),  # 阿根廷门多萨省；隆柯龙类，与富塔隆柯龙、普尔塔龙同支，颈椎有宽厚颈肋与高神经棘（González Riga 2003）
    'Tapuiasaurus':            ('塔普亚龙', 10000, 'herb', 2, '蜥脚类', 'species'),  # 巴西米纳斯吉拉斯州 Quiricó 组；保存了已知最完整的泰坦巨龙类头骨，也是最早的进步型泰坦巨龙类之一，头骨形态却类似梁龙科（Zaher et al. 2011）
    'Brasilotitan':            ('巴西巨龙', 5000, 'herb', 1, '蜥脚类', 'species'),  # 巴西圣保罗州 Adamantina 组；下颌呈 L 形、齿骨联合向内侧扭曲，是本属独有特征（Machado et al. 2013）
    'Pellegrinisaurus':        ('柏利连尼龙', 30000, 'herb', 2, '蜥脚类', 'species'),  # 阿根廷内格罗河省艾伦组下部；体长 24–25 m，中后段尾椎前后拉长、神经棘垂直压缩（Salgado 1996）
    'Lavocatisaurus':          ('拉瓦卡特龙', 3000, 'herb', 1, '蜥脚类', 'species'),  # 阿根廷内乌肯省雷尤守组；雷巴齐斯龙科，成体与幼体共存，头骨加长似梁龙，为蜥脚类具角质喙提供进一步证据（Canudo et al. 2018）
    'Pilmatueia':              ('皮尔马图埃龙', 2000, 'herb', 1, '蜥脚类', 'species'),  # 阿根廷内乌肯省穆里辛科组；第一个确切的凡蓝今期叉龙科，与阿马加龙互为姊妹群（Coria et al. 2018）
    'Notocolossus':            ('南巨龙', 40000, 'herb', 2, '蜥脚类', 'species'),  # 阿根廷门多萨省 Cerro Barcino 组；保存了完整的跗骨与足部，估重 40 t 以上（González Riga et al. 2016）
    'Adamantisaurus':          ('阿达曼提龙', 4000, 'herb', 1, '蜥脚类', 'species'),  # 巴西圣保罗州 Adamantina 组；仅六节前段尾椎，尾椎神经弓位置特殊（Santucci & Bertini 2006）
    'Atacamatitan':            ('阿塔卡马巨龙', 8000, 'herb', 2, '蜥脚类', 'species'),  # 智利安托法加斯塔大区 Tolar 组；智利第二个被命名的恐龙，泰坦巨龙类（Kellner et al. 2011）
    'Narambuenatitan':         ('纳拉姆布埃纳巨龙', 6000, 'herb', 1, '蜥脚类', 'species'),  # 阿根廷内乌肯省内乌肯群；部分骨骼含颅后材料，与风神龙族近缘（Filippi et al. 2011）
    'Petrobrasaurus':          ('巴西石油龙', 8000, 'herb', 2, '蜥脚类', 'species'),  # 阿根廷内乌肯省 Plottier 组；泰坦巨龙类，与门多萨龙、富塔隆柯龙同处隆柯龙类辐射（Filippi et al. 2011）
    'Barrosasaurus':           ('巴罗莎龙', 10000, 'herb', 2, '蜥脚类', 'species'),  # 阿根廷内乌肯省阿纳克莱托组；仅三节背椎，椎体侧凹发达（Salgado & Coria 2009）
    'Malarguesaurus':          ('马拉圭龙', 12000, 'herb', 2, '蜥脚类', 'species'),  # 阿根廷门多萨省 Sierra de Reyes 组；尾椎前关节突板发达，与风神龙族近缘（González Riga et al. 2009）
    'Gasparinisaura':          ('加斯帕里尼龙', 15, 'herb', 0, '鸟脚类', 'species'),  # 阿根廷内格罗河省内乌肯群；体长 1.8 m，薄板类，股骨前转子的形态证明薄板类适应奔跑（Coria & Salgado 1996）
    'Anabisetia':              ('阿纳拜斯龙', 20, 'herb', 0, '鸟脚类', 'species'),  # 阿根廷内乌肯省波特苏埃洛组；薄板类，体长 2 m，前颌无齿、颊齿呈叶状（Coria & Calvo 2002）
    'Macrogryphosaurus':       ('巨谜龙', 300, 'herb', 1, '鸟脚类', 'species'),  # 阿根廷内乌肯省波特苏埃洛组；体长 6 m，薄板类的命名属，胸骨呈板状、肋骨两侧有薄骨板（Calvo et al. 2007）
    'Notohypsilophodon':       ('南方棱齿龙', 10, 'herb', 0, '鸟脚类', 'species'),  # 阿根廷丘布特省；体长 1.3 m，南美少数早白垩世鸟脚类之一，踝部保留原始构造（Martínez 1998）
    'Mahuidacursor':           ('岭奔龙', 50, 'herb', 0, '鸟脚类', 'species'),  # 阿根廷内格罗河省 Bajo de la Carpa 组；薄板类，肩胛骨细长、前肢相对短（Cruzado-Caballero et al. 2019）
    'Orkoraptor':              ('齿河盗龙', 500, 'carn', 0, '兽脚类', 'species'),  # 阿根廷圣克鲁斯省垒丘组；体长 6 m，大盗龙科，南美已知最南端的肉食恐龙之一；属名取自特维尔切语「有牙齿的河流」（Novas et al. 2008）
    'Austrocheirus':           ('南手龙', 500, 'carn', 0, '兽脚类', 'species'),  # 同垒丘组；基干阿贝力龙类，手部形态原始、指节短，与齿河盗龙、无畏龙同层（Ezcurra et al. 2010）
    'Achillesaurus':           ('阿基里斯龙', 10, 'insect', 0, '兽脚类', 'species'),  # 阿根廷内格罗河省 Bajo de la Carpa 组；阿瓦拉慈龙科，足部有独特的鉴定特征，以希腊神话中踝部脆弱的阿基里斯命名（Martinelli & Vera 2007）
    'Ixalerpeton':             ('跃蜥', 1, 'insect', 0, '兔鳄类', 'species'),  # 中文名据中科院南京古生物所科普「波萊西內跃蜥 Ixalerpeton polesinensis」（2022-07-22 转载化石网译文）；维基数据 zh 标签作「跃螈」，但 -erpeton 此处译「蜥」更准（本属是主龙类，不是两栖类）。巴西圣玛丽亚组；兔鳄类，与早期恐龙同层，后肢已具二足奔跑特征但前肢仍长（Cabreira et al. 2016）
    'Yacarerani':              ('首凯门鳄', 5, 'omni', 0, '鳄形类', 'species'),  # 玻利维亚 Cajones 组；诺托鳄类，下颌前端两枚前突牙似兔门齿，后部牙齿适于研磨块茎（Novas et al. 2009）
    'Cronopio':                ('克罗诺皮奥兽', 0.5, 'insect', 0, '哺乳形类', 'species'),  # 阿根廷内格罗河省坎德勒罗斯组；子午猬类，头骨长 2.7 cm，犬齿细长如剑，是南美最早的确切哺乳形类之一（Rougier et al. 2011）
    'Mesungulatum':            ('中生蹄兽', 1, 'omni', 0, '哺乳形类', 'species'),  # 阿根廷内格罗河省洛斯阿拉米托斯组；中生蹄兽科的模式属，颊齿有磨蚀面，是最早显示「磨食」咀嚼方式的哺乳形类之一（Bonaparte 1986）
    'Gondwanatherium':         ('冈瓦纳兽', 2.4, 'herb', 0, '哺乳形类', 'species'),  # 同组；冈瓦纳兽类，体重约 2.4 kg，门齿高冠持续生长，是最早被识别的冈瓦纳兽类（Bonaparte 1986）
    'Ferugliotherium':         ('费鲁格利兽', 0.5, 'omni', 0, '哺乳形类', 'species'),  # 阿根廷内格罗河省艾伦组；冈瓦纳兽类中最原始的一支，仅牙齿与下颌碎片（Bonaparte 1986）
    'Argentoconodon':          ('阿根廷齿兽', 0.1, 'carn', 0, '哺乳形类', 'species'),  # 阿根廷丘布特省卡尼亚东阿斯法托组；三尖齿兽类，股骨形态与翔兽一致，可能具滑翔能力（Rougier et al. 2007；Gaetano & Rougier 2011）
    'Yungavolucris':           ('云加鸟', 0.2, 'carn', 0, '鸟类', 'species'),  # 阿根廷萨尔塔省 Lecho 组 El Brete 产地；反鸟亚纲，跗跖骨粗短、适应树栖（Chiappe 1993）
    'Lectavis':                ('勒库鸟', 0.3, 'carn', 0, '鸟类', 'species'),  # 同 El Brete 产地；反鸟亚纲，胫跗骨与跖骨比例显示为涉禽式后肢（Chiappe 1993）
    'Martinavis':              ('马丁鸟', 0.2, 'carn', 0, '鸟类', 'species'),  # 同 El Brete 产地，另见法国与北美同期地层；反鸟亚纲，肱骨形态独特（Walker & Dyke 2009）
    'Alamitornis':             ('阿拉米托鸟', 0.2, 'carn', 0, '鸟类', 'species'),  # 阿根廷内格罗河省洛斯阿拉米托斯组；反鸟亚纲，仅肱骨远端（Agnolín & Martinelli 2009）

    # ── 巴西罗穆阿尔多组 / 包鲁群补遗（2026-11-14）─────────────────
    'Irritator':               ('激龙', 2500, 'pisc', 0, '兽脚类', 'species'),  # 巴西塞阿拉州罗穆阿尔多组；体长 8.5 m，棘龙科，头骨近乎完整（80 cm），吻部扁长、牙齿圆锥无锯齿，鼻孔后移——典型的水边伏击型鱼食者；属名意为「令人抓狂的」，因正模曾被化石贩子用石膏伪造（Martill et al. 1996）
    'Santanaraptor':           ('桑塔纳盗龙', 20, 'carn', 0, '兽脚类', 'species'),  # 同组；体长 1.25 m（幼体），基干虚骨龙类，正模保存了矿化的表皮、肌纤维与疑似血管（Kellner 1999）
    'Vespersaurus':            ('西向龙', 15, 'carn', 0, '兽脚类', 'species'),  # 巴西巴拉那州里约巴拉那组；体长 1.5 m，西北阿根廷龙科，足部为功能性的单趾型——只有中趾着地，两侧趾爪离地且锋利，是已知唯一这样的兽脚类（Zaher et al. 2019）
    'Berthasaura':             ('伯莎龙', 15, 'herb', 0, '兽脚类', 'species'),  # 巴西巴拉那州戈约埃雷组；角鼻龙类，完全无齿、吻端具角质喙，是极少数植食性的兽脚类之一（de Souza et al. 2021）
    'Itasuchus':               ('埃他鳄', 200, 'pisc', 0, '鳄形类', 'species'),  # 巴西米纳斯吉拉斯州乌贝拉巴附近；诺托鳄类，吻部细长似长吻鳄，半水生鱼食（Price 1955）
    'Pepesuchus':              ('佩佩鳄', 150, 'carn', 0, '鳄形类', 'species'),  # 巴西圣保罗州包鲁群；佩罗鳄科，头骨三角形、每侧上颌 17 枚锯齿状侧扁牙，半水生（Campos et al. 2011）
    'Morrinhosuchus':          ('镊鳄', 5, 'omni', 0, '鳄形类', 'species'),  # 巴西圣保罗州 Adamantina 组；泥炭鳄科，颊齿球状、横截面圆形，与马里利亚鳄同为少数具磨食齿的诺托鳄类（Iori & Carvalho 2009）
    'Baurubatrachus':          ('包鲁蛙', 0.3, 'insect', 0, '两栖类', 'species'),  # 巴西米纳斯吉拉斯州 Adamantina 组；无尾类，裴维蛙科，是南美晚白垩世少数保存较好的蛙类（Báez & Peri 1991）
    'Uberabatrachus':          ('乌贝拉巴蛙', 0.2, 'insect', 0, '两栖类', 'species'),  # 巴西米纳斯吉拉斯州乌贝拉巴组；无尾类，与现生负子蟾科近缘，指示该科在晚白垩世已分布于冈瓦纳（Báez et al. 2013）

    # ── 三叠纪基干类群 + 白垩纪泰坦巨龙/鳄类/龟类（2026-11-14）──────
    'Cerritosaurus':           ('塞里托龙', 30, 'carn', 0, '主龙形类', 'species'),  # 巴西圣玛丽亚组；原鳄龙科，头骨扁平、吻部较长（Price 1947）
    'Proterochampsa':          ('原鳄龙', 300, 'pisc', 0, '主龙形类', 'species'),  # 阿根廷伊斯基瓜拉斯托组与巴西 Santa Maria 组；原鳄龙科最大成员，体长可达 5 m，头骨布满结节、尾部侧扁，生态位接近现代鳄鱼，是三叠纪最大型的半水生掠食者之一（Reig 1959）
    'Sillosuchus':             ('岩鳄', 200, 'herb', 0, '波波龙类', 'species'),  # 阿根廷圣胡安省伊斯基瓜拉斯托组；苏牟龙科，体长可达 3 m，是波波龙类中体型最大者，颈椎长、头骨小、牙齿弱，可能为杂食或植食（Alcober & Parrish 1997）
    'Austroposeidon':          ('南方波塞冬龙', 40000, 'herb', 2, '蜥脚类', 'species'),  # 巴西圣保罗州包鲁群；体长约 25 m，是巴西已知最大的恐龙，隆柯龙类的姐妹群；1953 年即已发掘，2016 年才正式命名（Bandeira et al. 2016）
    'Rinconsaurus':            ('林孔龙', 8000, 'herb', 1, '蜥脚类', 'species'),  # 阿根廷内乌肯省下篷组；体长约 11 m、肩高 2.5 m，体型纤细；尾椎呈现「双前凹—双内凹—双后凹—双外凸」的怪异序列，种名 caudamirus 即「奇异的尾巴」（Calvo & González Riga 2003）
    'Muyelensaurus':           ('穆耶恩龙', 10000, 'herb', 1, '蜥脚类', 'species'),  # 阿根廷内乌肯省；林孔龙类，与林孔龙构成林孔龙类的核心，皮质骨以编织状纤维骨为主（Calvo et al. 2007）
    'Quetecsaurus':            ('焱龙', 12000, 'herb', 2, '蜥脚类', 'species'),  # 阿根廷门多萨省内乌肯盆地利桑德罗山组；属名取自 Milcayac 语 quetec「火」，与富塔隆柯龙、门多萨龙近缘；肱骨近端呈明显 S 形（González Riga & Ortiz David 2014）
    'Sarmientosaurus':         ('萨米恩托龙', 10000, 'herb', 1, '蜥脚类', 'species'),  # 阿根廷丘布特省；正模是一个与前三节颈椎相连的完整头骨，CT 重建显示其内耳半规管近乎水平、眼球极大，推测头部常保持低垂姿态取食地表植被（Martínez et al. 2016）
    'Drusilasaura':            ('德鲁斯拉龙', 15000, 'herb', 2, '蜥脚类', 'species'),  # 阿根廷圣克鲁斯省 Bajo Barreal 组；泰坦巨龙类，背椎具深的椎体侧凹（Navarrete et al. 2011）
    'Baalsaurus':              ('巴力龙', 5000, 'herb', 1, '蜥脚类', 'species'),  # 阿根廷内乌肯省；仅一件近乎完整的齿骨，齿骨高而厚，是南美少数保存下颌的泰坦巨龙类（Calvo & González Riga 2019）
    'Tachiraptor':             ('塔奇拉盗龙', 15, 'carn', 0, '兽脚类', 'species'),  # 委内瑞拉塔奇拉州拉金塔组；体长约 1.5 m，新兽脚类，是南美北部已知最早的兽脚类之一；与拉金塔龙（Laquintasaura）同层（Langer et al. 2014）
    'Spectrovenator':          ('幽灵猎龙', 200, 'carn', 0, '兽脚类', 'species'),  # 巴西米纳斯吉拉斯州基里科组；体长 1.4–2.2 m，基干阿贝力龙类，头骨几乎完整，是侏罗型与晚白垩型阿贝力龙类之间的过渡形态；属名意为「幽灵猎手」，因骨架是在塔普亚龙正模之下意外发现的（Zaher et al. 2020）
    'Tietasaura':              ('蒂埃塔龙', 20, 'herb', 0, '鸟脚类', 'species'),  # 巴西巴伊亚州 Marfim 组；薄板类，2024 年命名，是巴西少数早白垩世鸟脚类（Bandeira et al. 2024）
    'Montealtosuchus':         ('蒙特阿尔托鳄', 150, 'carn', 0, '鳄形类', 'species'),  # 巴西圣保罗州 Adamantina 组；佩罗鳄科，体长约 2 m，头骨保存完好，陆生掠食者（Carvalho et al. 2007）
    'Cynodontosuchus':         ('犬齿鳄', 100, 'carn', 0, '鳄形类', 'species'),  # 阿根廷内乌肯省；包鲁鳄科，牙齿粗壮、吻部短，陆生（Woodward 1896）
    'Bretesuchus':             ('布雷特鳄', 300, 'carn', 0, '鳄形类', 'species'),  # 阿根廷萨尔塔省莱乔组 El Brete 产地；西贝鳄类，吻部深、牙齿侧扁带锯齿，是南美最早确认的西贝鳄类之一（Gasparini et al. 1993）
    'Candidodon':              ('坎迪多齿鳄', 50, 'omni', 0, '鳄形类', 'species'),  # 巴西马拉尼昂州 Itapecuru 组；诺托鳄类，前颌有大型犬齿状牙，颊齿呈叶状，杂食（Carvalho & Campos 1988）
    'Keresdrakon':             ('夺魂翼龙', 20, 'carn', 0, '翼龙类', 'species'),  # 巴西巴拉那州戈约埃雷组；神龙翼龙科，与凯瓦神翼龙同层但体型更大、无齿，是该组唯一的大型掠食性翼龙（Kellner et al. 2019）
    'Patagoniaemys':           ('巴塔哥尼亚龟', 10, 'omni', 0, '龟类', 'species'),  # 阿根廷丘布特省 La Colonia 组；侧颈龟类，是南美最晚白垩世少数保存较好的龟类（Gasparini & de la Fuente 2000）
    'Cambaremys':              ('坎巴雷龟', 5, 'omni', 0, '龟类', 'species'),  # 巴西米纳斯吉拉斯州；侧颈龟类，与现生蛇颈龟科近缘（Lapparent de Broin 2001）
    'Botucaraitherium':        ('博图卡莱兽', 1, 'omni', 0, '哺乳形类', 'species'),  # 巴西卡图里塔组；巴西齿兽科，牙齿形态介于犬齿兽与哺乳形类之间（Bonaparte et al. 2003）
    'Irajatherium':            ('伊拉哈兽', 0.2, 'insect', 0, '哺乳形类', 'species'),  # 同组；三棱齿兽科，与里奥格兰德兽近缘，上颌保留双关节痕迹（Bonaparte et al. 2001）

    # ── 智利龙 / 拉金塔龙 / 南美早白垩蜥蜴（2026-11-14）─────────────
    'Chilesaurus':             ('智利龙', 200, 'herb', 0, '兽脚类', 'species'),  # 智利伊瓦涅斯将军艾森大区托基组；体长 1.6 m（幼体）至 3.2 m（成体），两指手、骨盆后伸如鸟臀目、踝骨似蜥脚类、钉状齿带磨蚀痕——这种「鸭嘴兽式」的镶嵌特征使它的系统位置至今争议未决：是兽脚类、还是鸟臀目的早期分支？2004 年由 7 岁的迭戈·苏亚雷斯发现（Novas et al. 2015；Baron & Barrett 2017）
    'Laquintasaura':           ('拉金塔龙', 10, 'omni', 0, '鸟臀类', 'species'),  # 委内瑞拉塔奇拉州拉金塔组；体长约 1 m，已知最早的鸟臀目之一，或属基干装甲类；同一骨床至少四个 3–12 岁个体，是恐龙群居行为最早的证据之一；牙齿三角形带锯齿，杂食（Barrett et al. 2014）
    'Leyesaurus':              ('莱耶龙', 50, 'herb', 0, '蜥脚类', 'species'),  # 阿根廷圣胡安省；大椎龙科，体长约 2.5 m，头骨相对完整，是南美早侏罗世最完整的基干蜥脚形类之一（Apaldetti et al. 2011）
    'Tijubina':                ('蒂茹比蜥', 0.1, 'insect', 0, '有鳞类', 'species'),  # 巴西阿拉里皮盆地克拉图组；已知最早的蜥蜴之一，体长不足 20 cm，四肢纤细、适于攀爬（Bonfim & Marques 1997）
    'Calanguban':              ('卡兰古巴蜥', 0.1, 'insect', 0, '有鳞类', 'species'),  # 同组；蜥蜴类，2024 年重新研究确认其具侧生齿与眶后骨，是冈瓦纳少数早白垩世鳞龙类（Simões et al. 2017）
    'Aymberedactylus':         ('小蜥翼龙', 1, 'pisc', 1, '翼龙类', 'species'),  # 巴西塞阿拉州克拉图组；仅有下颌联合，无齿、联合部短而深，是克拉图组唯一被命名的翼龙（Pêgas et al. 2016）
    'Brasiliguana':            ('巴西鬣蜥', 0.5, 'insect', 0, '有鳞类', 'species'),  # 巴西圣保罗州 Adamantina 组；鬣蜥类，是南美晚白垩世少数确切的鳞龙类，牙齿端生、适于抓握（Nava & Martinelli 2011）

    # ── 南美第五批：犬齿兽 / 翼龙 / 鸟 / 龟（2026-11-14）───────────
    'Trucidocynodon':          ('', 30, 'carn', 0, '兽孔类', 'species'),  # 巴西圣玛丽亚组上段（Paleorrota，Agudo）；体长 1.2 m、30 kg，是已知最大的三叠纪肉食性犬齿兽之一，也是整个中生代最大的新颌兽类。正模近乎完整且关节相连；四肢近直立、前肢可能趾行，是最早具备奔跑适应的合弓类之一。CT 重建显示其大脑半球向两侧扩张，相对智力为三叠纪最高水平；下犬齿比上犬齿更长，上颌有深齿窝可容纳（Oliveira et al. 2010；Stefanello et al. 2018）
    'Alemoatherium':           ('', 1, 'insect', 0, '兽孔类', 'species'),  # 同组；原带齿兽类，上颌与齿列显示其为小型食虫者（Martinelli et al. 2017）
    'Santacruzgnathus':        ('', 0.5, 'insect', 0, '兽孔类', 'species'),  # 同组；原带齿兽类，仅一件下颌，牙齿形态接近巴西齿兽（Martinelli et al. 2016）
    'Torukjara':               ('托鲁克神翼龙', 5, 'pisc', 1, '翼龙类', 'species'),  # 巴西巴拉那州「翼龙坟场」（凯瓦群里奥巴拉那组）；古神翼龙亚科，与凯瓦神翼龙同域共存但头冠形态不同，2024 年据正模颅骨独立成属；属名取自《阿凡达》的托鲁克与图皮语 jara「主宰」（Pêgas 2024）
    'Kariridraco':             ('卡里里翼龙', 5, 'pisc', 1, '翼龙类', 'species'),  # 巴西塞阿拉州罗穆阿尔多组；古神翼龙科，颅骨具低而长的骨质冠，是阿拉里佩盆地少数保存颅后骨骼的翼龙（Cerqueira et al. 2021）
    'Mirischia':               ('小坐骨龙', 5, 'carn', 0, '兽脚类', 'species'),  # 巴西阿拉里佩盆地桑塔纳群；体长约 2 m，美颌龙科，骨盆左右不对称（种名 asymmetrica 即指此）；标本保存了可能的软组织痕迹，是南美极少数小型虚骨龙类（Naish et al. 2004）
    'Cratoavis':               ('克拉图鸟', 0.1, 'carn', 0, '鸟类', 'species'),  # 巴西阿拉里佩盆地克拉图组；反鸟亚纲，正模保存了近乎完整的骨架与羽毛印痕，是该组少数鸟类之一（Carvalho et al. 2015）
    'Antarcticavis':           ('南极鸟', 0.5, 'omni', 0, '鸟类', 'species'),  # 南极詹姆斯罗斯岛雪丘岛组 Cape Lamb 段；雁形类（或近雁形类），是南极最古老的今颚类鸟类之一（Cordes-Person et al. 2021）
    'Yatenavis':               ('亚特鸟', 0.2, 'carn', 0, '鸟类', 'species'),  # 同组；反鸟亚纲，2023 年据一件肱骨命名，是南极已知最晚的反鸟（Herrera et al. 2023）
    'Bonapartemys':            ('博纳帕特龟', 20, 'omni', 0, '龟类', 'species'),  # 阿根廷丘布特省；泛蛇颈龟类，与南美现生蛇颈龟科的早期分支近缘（de la Fuente & Iturralde-Vinent 2001）
    'Linderochelys':           ('林德罗龟', 30, 'omni', 0, '龟类', 'species'),  # 阿根廷内乌肯省；泛蛇颈龟类，甲壳较厚、颈部较短（de la Fuente et al. 2007）

    # ── 南美第六批：阿贝力龙/鲨齿龙辐射 + 智利哺乳（2026-11-14）─────
    'Elemgasem':               ('齧王龙', 500, 'carn', 0, '兽脚类', 'species'),  # 阿根廷内乌肯省坎德勒罗斯组；阿贝力龙科短吻龙类，体长约 4 m；正模含部分头骨、脊椎与近乎完整的后肢，是坎德勒罗斯组第一种阿贝力龙类（Baiano et al. 2022）
    'Guemesia':                ('格梅斯龙', 300, 'carn', 0, '兽脚类', 'species'),  # 阿根廷萨尔塔省洛斯布兰基托斯组；阿贝力龙科，仅一件缺顶部的颅骨，是该科在阿根廷西北部唯一的记录，脑颅形态比同期其他阿贝力龙类更原始（Agnolín et al. 2022）
    'Thanos':                  ('萨诺斯龙', 600, 'carn', 0, '兽脚类', 'species'),  # 巴西圣保罗州 São José do Rio Preto 组；阿贝力龙科，体长 5.5–6.5 m，唯一保存的寰椎—枢椎复合体显示其颈部灵活性高于其他阿贝力龙类；属名取自漫威角色灭霸（Delcourt & Iori 2018）
    'Meraxes':                 ('米拉西斯龙', 4000, 'carn', 0, '兽脚类', 'species'),  # 阿根廷内乌肯省乌因库尔组；鲨齿龙科南方巨兽龙族，体长 11 m、4 t；正模含近乎完整的颅骨与前肢，前肢极度缩短但保留功能性爪；骨组织学显示其 4 岁时生长最快、约 40 岁死亡（Canale et al. 2022）
    'Titanomachya':            ('巨陨龙', 1000, 'herb', 1, '蜥脚类', 'species'),  # 阿根廷丘布特省拉科洛尼亚组；岩盔龙类，体长约 6 m，是该组首次发现的蜥脚类，也是南美最晚的小型泰坦巨龙类之一；属名取自希腊神话泰坦之战（Pérez-Moreno et al. 2024）
    'Orretherium':             ('五齿兽', 0.5, 'herb', 0, '哺乳形类', 'species'),  # 智利麦哲伦-智利南极大区多罗特亚组；冈瓦纳兽类五齿兽科，正模为一段带五颗牙齿的下颌，是美洲最南端已知最早的哺乳形类之一；与麦哲伦齿兽、袋鼠类恐龙同层（Martinelli et al. 2021）
    'Austrotriconodon':        ('南方三尖齿兽', 0.3, 'omni', 0, '哺乳形类', 'species'),  # 阿根廷内格罗河省洛斯阿拉米托斯组；子午猬类，牙齿三尖、齿冠高，是南美少数晚白垩世子午猬类（Bonaparte 1986）
    'Condorodon':              ('孔多尔齿兽', 0.05, 'insect', 0, '哺乳形类', 'species'),  # 阿根廷丘布特省卡尼亚东阿斯法托组；三尖齿兽类，仅一颗下臼齿，与阿根廷锥齿兽同为南美仅有的两种早侏罗世三尖齿兽（Gaetano & Rougier 2012）
    'Magallanodon':            ('麦哲伦齿兽', 1, 'herb', 0, '哺乳形类', 'species'),  # 智利多罗特亚组；冈瓦纳兽类，2020 年据一枚牙齿命名，与五齿兽同层，说明智利南端在坎潘期已有两种不同的冈瓦纳兽类共存（Goin et al. 2020）
    'Stegouros':               ('覆尾龙', 100, 'herb', 0, '甲龙类', 'species'),  # 智利多罗特亚组（Río de las Chinas 河谷）；体长 1.8–2 m、约 100 kg，甲龙类副甲龙类，2021 年 12 月《自然》封面论文命名。尾部只有 26 节尾椎，末端 12 节被 7 对扁平三角形皮内成骨覆盖，最后 5 对愈合成一块平板——形状酷似阿兹特克人的黑曜石锯剑（macuahuitl），既不是甲龙的尾锤也不是剑龙的尾刺。系统发育分析显示它与澳洲盾龙、南极甲龙构成一个前所未知的支系「副甲龙类」，早在 1.67 亿年前就与真甲龙类分道扬镳（Soto-Acuña et al. 2021, Nature）
    # ── 南美第七批：巴塔哥尼亚—巴西—乌拉圭—智利—玻利维亚（2026-11-14）──
# 年代全部写在 range_manual.py，与生物群解绑；生物群 ma 只当地理锚点用。
    'Xenotarsosaurus':       ('异踝龙', 500, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷丘布特省巴霍巴雷阿尔组；阿贝力龙科，体长约 4.5–5 m，正模为一件背椎与近乎完整的后肢，踝部构造独特（属名即「奇异的踝」）（Bonaparte et al. 1986；Ibiricu et al. 2013）
    'Aniksosaurus':          ('阿尼科龙', 50, 'carn', 0, '兽脚类', 'clade'),  # 同组；基干虚骨龙类，体长约 2 m，至少五具个体同处一个骨床，骨组织学显示均为亚成年，是南美最早的小型兽脚类集群证据（Martínez & Novas 2006；Ibiricu et al. 2013）
    'Epachthosaurus':        ('沉重龙', 12000, 'herb', 1, '蜥脚类', 'species'),  # 同组；岩盔龙类，体长约 15 m、10–12 t，标本 UNPSJB-PV 920 是已知最完整的泰坦巨龙类骨架之一，仅缺颅骨与部分颈尾（Powell 1990；Martínez et al. 2004）
    'Katepensaurus':         ('卡泰彭龙', 7000, 'herb', 1, '蜥脚类', 'clade'),  # 同组；雷巴齐斯龙科，正模含部分颅骨与颅后骨骼，背椎气腔化程度高（Ibiricu et al. 2013）
    'Campylodoniscus':       ('弯齿龙', 9000, 'herb', 1, '蜥脚类', 'clade'),  # 同组；仅一件带七颗牙齿的上颌，齿冠粗壮而弯曲，分类位置存疑，暂置于泰坦巨龙类（von Huene 1929）
    'Argyrosaurus':          ('银龙', 20000, 'herb', 1, '蜥脚类', 'clade'),  # 阿根廷丘布特省拉戈科尔韦瓦皮组（原归巴霍巴雷阿尔组）；银龙科，正模为一只巨型左前肢，估体长 20–30 m、15–20 t（Lydekker 1893；Carballido et al. 2017）
    'Elaltitan':             ('埃拉尔泰坦龙', 15000, 'herb', 1, '蜥脚类', 'clade'),  # 同组；岩盔龙类，体长约 18 m，正模含背椎、骶椎与后肢（Mannion & Otero 2012）
    'Chakisaurus':           ('原驼龙', 60, 'herb', 1, '鸟脚类', 'clade'),  # 阿根廷内格罗河省乌因库尔组；薄板类鸟脚类，是该组首个命名的鸟臀目；多个不同年龄个体同层，前肢无四足行走适应，尾基前凹（Alvarez Nogueira et al. 2024）
    'Astigmasaura':          ('阿斯提格玛龙', 4000, 'herb', 1, '蜥脚类', 'clade'),  # 同组下部 El Orejano 产地；雷巴齐斯龙科，正模为近乎完整且关节相连的骨架，后肢向后屈曲保存（Bellardini et al. 2025）
    'Bustingorrytitan':      ('布斯廷戈里泰坦龙', 30000, 'herb', 1, '蜥脚类', 'clade'),  # 同组；泰坦巨龙类，四件标本，股骨长 2.2 m，估重 25–35 t（Simón & Salgado 2024）
    'Chucarosaurus':         ('坚毅龙', 25000, 'herb', 1, '蜥脚类', 'clade'),  # 同组；巨像龙类，体长约 18 m、高 8 m，肱骨为股骨长的 78%（Agnolín et al. 2023）
    'Overoraptor':           ('奥韦罗盗龙', 15, 'carn', 0, '兽脚类', 'clade'),  # 同组；半鸟龙类，正模含部分前肢与后肢，前肢具羽翼、后肢趾骨比例显示善跑，是半鸟龙类镶嵌演化的关键证据（Motta et al. 2020）
    'Tralkasaurus':          ('雷霆龙', 300, 'carn', 0, '兽脚类', 'clade'),  # 同组；阿贝力龙科中型成员，上颌长 22 cm、耻骨长 35 cm，估体长 4–5 m（Cerroni et al. 2020）
    'Huinculsaurus':         ('乌因库尔龙', 30, 'omni', 0, '兽脚类', 'clade'),  # 同组；西北阿根廷龙科轻巧龙亚科，仅五节椎体，体长 3.4 m，牙齿退化、可能杂食（Baiano et al. 2020）
    'Andesaurus':            ('安第斯龙', 15000, 'herb', 1, '蜥脚类', 'clade'),  # 阿根廷内乌肯省坎德勒罗斯组；最基干的泰坦巨龙类之一，尾椎双平型，估重 15 t（Calvo & Bonaparte 1991）
    'Nopcsaspondylus':       ('诺普恰椎龙', 5000, 'herb', 1, '蜥脚类', 'clade'),  # 同组；雷巴齐斯龙科，仅一节背椎，椎体气腔构造独特（Apesteguía 2007）
    'Jakapil':               ('贾卡皮尔龙', 10, 'herb', 0, '甲龙类', 'clade'),  # 同组；疑似早期甲龙类，体长约 1.5 m，具多排皮内成骨与叶状齿，是南美极少数侏罗纪之后的基干装甲类（Riguetti et al. 2022）
    'Campananeyen':          ('坎帕纳内延龙', 3000, 'herb', 1, '蜥脚类', 'clade'),  # 同组；雷巴齐斯龙科，正模含高度气腔化的荐前骨骼，是南美气腔化最强的梁龙超科之一（Lerzo et al. 2024）
    'Avitabatrachus':        ('阿维塔蛙', 0.2, 'insect', 0, '两栖类', 'clade'),  # 同组；无尾类负子蟾科，是南美最早的蛙类之一（Báez et al. 2000）
    'Chadititan':            ('盐滩泰坦龙', 2000, 'herb', 1, '蜥脚类', 'clade'),  # 阿根廷内格罗河省阿纳克莱托组；林孔龙类，体长约 7 m、四肢纤细，与占化石总数九成的淡水龟共生（Agnolín et al. 2025）
    'Vitosaura':             ('维托龙', 400, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷拉里奥哈省洛斯利亚诺斯组；阿贝力龙科，体长 4.5–5.5 m，是该科在阿根廷西北部的记录（Jiménez Velandia et al. 2025）
    'Pitekunsaurus':         ('皮特昆龙', 5000, 'herb', 1, '蜥脚类', 'clade'),  # 同组（阿纳克莱托组）；岩盔龙类，正模含部分颅骨与颅后骨骼（Filippi & Garrido 2008）
    'Llukalkan':             ('柳卡尔坎龙', 500, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷内乌肯省巴霍德拉卡尔帕组；阿贝力龙科，颅骨具独特嵴与血管沟，估体长 5–6 m（Gianechini et al. 2021）
    'Niebla':                ('迷雾龙', 70, 'carn', 0, '兽脚类', 'species'),  # 阿根廷内格罗河省艾伦组顶部；阿贝力龙科，体长 4–4.5 m、约 70 kg，骨组织学显示 9 岁以上已达骨骼成熟，说明小型化是成年体型而非幼体（Aranciaga Rolando et al. 2020）
    'Diuqin':                ('迪乌钦龙', 10, 'carn', 0, '兽脚类', 'clade'),  # 同组（巴霍德拉卡尔帕组）；半鸟龙类，正模含骶骨与部分前肢，是巴塔哥尼亚北部该类群的又一记录（Porfiri et al. 2024）
    'Pamparaptor':           ('潘帕盗龙', 5, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷内乌肯省波特苏埃洛组；小型坚尾龙类，仅知一件近乎完整的足部（Porfiri et al. 2011）
    'Traukutitan':           ('特劳库泰坦龙', 8000, 'herb', 1, '蜥脚类', 'clade'),  # 同组；泰坦巨龙类，正模含 4 节尾椎与部分后肢（Juárez Valieri & Calvo 2011）
    'Kaijutitan':            ('怪兽巨龙', 15000, 'herb', 1, '蜥脚类', 'clade'),  # 阿根廷内乌肯省巴罗萨山组（早科尼亚克阶，约 87 Ma）；泰坦巨龙类，正模含颅骨，前段颈椎神经棘分叉（Filippi et al. 2019）
    'Argentinadraco':        ('阿根廷龙翼龙', 150, 'carn', 0, '翼龙类', 'clade'),  # 同组（波特苏埃洛组）；神龙翼龙科，仅一件下颌联合，下颌腹侧具显著龙骨（Kellner & Calvo 2017）
    'Gasparinisuchus':       ('加斯帕里尼鳄', 200, 'carn', 0, '鳄形类', 'clade'),  # 巴西米纳斯吉拉斯州阿达曼蒂纳组；佩罗萨鳄科，吻部短宽、牙齿粗壮（Martinelli et al. 2012）
    'Pehuenchesuchus':       ('佩文切鳄', 100, 'carn', 0, '鳄形类', 'clade'),  # 阿根廷内乌肯省；西贝鳄类，正模为一件带齿下颌（Turner & Calvo 2005）
    'Arrudatitan':           ('阿鲁达泰坦龙', 10000, 'herb', 1, '蜥脚类', 'clade'),  # 巴西圣保罗州阿达曼蒂纳组；风神龙类，正模含 20 余节尾椎，尾椎前凹后凸（Silva Junior et al. 2021）
    'Labidiosuchus':         ('唇鳄', 30, 'omni', 0, '鳄形类', 'clade'),  # 巴西米纳斯吉拉斯州马拉利亚组；诺托鳄类，前颌骨具一对极长的镊状齿，齿列形态在鳄形类中独一无二（Kellner et al. 2011）
    'Peiropemys':            ('佩罗龟', 15, 'omni', 0, '龟类', 'clade'),  # 同组；Podocnemididae 侧颈龟，甲壳中等厚度（Gaffney et al. 2011）
    'Pricemys':              ('普里斯龟', 10, 'omni', 0, '龟类', 'clade'),  # 同组；Podocnemididae，2011 年据一件颅骨与甲壳命名（Gaffney et al. 2011）
    'Pristiguana':           ('原始鬣蜥', 0.3, 'insect', 0, '有鳞类', 'clade'),  # 巴西米纳斯吉拉斯州马拉利亚组；鬣蜥类，是南美最古老的鬣蜥之一（Estes & Price 1973）
    'Gueragama':             ('圭拉鬣蜥', 0.2, 'insect', 0, '有鳞类', 'clade'),  # 巴西巴拉那州戈约埃雷组「翼龙坟场」；鬣蜥类，与凯瓦神翼龙、伯莎龙同层，说明白垩纪沙漠中已有鳞龙类（Simões et al. 2015）
    'Araripedactylus':       ('阿拉里佩翼龙', 15, 'pisc', 1, '翼龙类', 'clade'),  # 巴西塞阿拉州桑塔纳群；鸟掌翼龙类，仅一件翼掌骨，估翼展 4.5–5 m（Wellnhofer 1977）
    'Ludodactylus':          ('卢多翼龙', 15, 'pisc', 1, '翼龙类', 'clade'),  # 同群；鸟掌翼龙科，兼具头冠与牙齿，正模颅骨几乎完整（Frey et al. 2003）
    'Barbosania':            ('巴博萨翼龙', 5, 'pisc', 1, '翼龙类', 'clade'),  # 同群；鸟掌翼龙科，正模含颅骨与部分颅后骨骼（Elgin & Frey 2011）
    'Chubutemys':            ('丘布特龟', 30, 'omni', 0, '龟类', 'clade'),  # 阿根廷丘布特省塞罗巴尔西诺组；最原始的侧颈龟之一，颅后骨骼保留多项祖征（Gaffney et al. 2007）
    'Yeutherium':            ('尤氏兽', 0.5, 'omni', 0, '哺乳形类', 'clade'),  # 智利多罗特亚组；Reigitheriidae 子午猬类，2025 年据一件上颌命名，是冈瓦纳最南端的子午猬类之一（Chimento et al. 2025）
    'Udelartitan':           ('乌德拉泰坦龙', 12000, 'herb', 1, '蜥脚类', 'clade'),  # 乌拉圭派桑杜省吉琼组；萨尔塔龙超科，体长 15–16 m，正模含 60 节尾椎与蛋壳（Soto et al. 2024）
    'Mesetasaurus':          ('梅塞塔龙', 15000, 'herb', 1, '蜥脚类', 'clade'),  # 同组；风神龙类，2026 年据两节保存极佳的尾椎命名，与乌德拉泰坦龙属不同支系（Soto Núñez et al. 2026）
    'Padillasaurus':         ('帕迪亚龙', 12000, 'herb', 1, '蜥脚类', 'clade'),  # 哥伦比亚博亚卡省帕哈组；腕龙科，是南美唯一的早白垩世腕龙科，也是该海相组中唯一的陆生脊椎动物（Carballido et al. 2015）
    'Noterpeton':            ('南方螈', 1, 'insect', 0, '两栖类', 'clade'),  # 玻利维亚埃尔莫利诺组 Pajcha Pata 产地；Noterpetontidae，兼具无足类与离片椎类特征，是南美少数白垩纪两栖类（Rage et al. 1993）
    'Saltenia':              ('萨尔塔蛙', 0.1, 'insect', 0, '两栖类', 'clade'),  # 阿根廷萨尔塔省莱乔组；负子蟾科，是南美最晚白垩世少数蛙类之一（Reig 1959）
    'Argentodites':          ('阿根廷兽', 0.05, 'omni', 0, '哺乳形类', 'clade'),  # 阿根廷丘布特省拉科洛尼亚组；多瘤齿兽类，仅知臼齿（Kielan-Jaworowska et al. 2007）
    'Elbretornis':           ('埃尔布雷特鸟', 0.15, 'carn', 0, '鸟类', 'clade'),  # 阿根廷萨尔塔省莱乔组 El Brete 产地；反鸟亚纲，仅知肱骨与尺骨（Walker & Dyke 2009）
    'Powellvenator':         ('鲍威尔猎龙', 20, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷拉里奥哈省洛斯彩色组；腔骨龙类，据两件后肢命名，是诺利期少数兽脚类之一（Ezcurra 2017）
    'Coloradisuchus':        ('科罗拉多鳄', 30, 'carn', 0, '鳄形类', 'clade'),  # 同组；原鳄类，正模含颅骨与下颌，是最晚的三叠纪原鳄类之一（Martínez et al. 2018）
    'Hemiprotosuchus':       ('半原鳄', 40, 'carn', 0, '鳄形类', 'clade'),  # 同组；原鳄类，仅一件颅骨（Bonaparte 1971）
    'Pseudhesperosuchus':    ('假黄昏鳄', 30, 'carn', 0, '鳄形类', 'clade'),  # 同组；喙头鳄类，正模含近乎完整的骨架（Bonaparte 1969）
    'Neoaetosauroides':      ('新埃托龙', 60, 'herb', 0, '主龙形类', 'clade'),  # 同组；链鳄科，吻端上翘、牙齿少而粗，是最晚的埃托龙类之一（Bonaparte 1969）
    'Olkasuchus':            ('奥尔卡鳄', 100, 'herb', 0, '主龙形类', 'clade'),  # 同组；链鳄亚科，2025 年据一件含皮内成骨的躯干骨架命名（Desojo et al. 2025）
    'Chaliminia':            ('', 2, 'carn', 0, '兽孔类', 'clade'),  # 同组；三瘤齿兽科，仅知颅骨碎片与牙齿（Bonaparte 1980）
    'Tessellatia':           ('', 0.5, 'insect', 0, '兽孔类', 'clade'),  # 同组；犬齿兽类，2022 年据一件部分颅骨命名，CT 显示内耳与脑腔形态介于犬齿兽与哺乳形类之间（Martinelli et al. 2022）
    'Palaeochersis':         ('古龟', 20, 'omni', 0, '龟类', 'clade'),  # 同组；最古老的侧颈龟之一，正模含完整甲壳与头骨（Rougier et al. 1995）
    'Trialestes':            ('特里亚莱斯特鳄', 20, 'carn', 0, '鳄形类', 'clade'),  # 阿根廷圣胡安省伊斯基瓜拉斯托组；最早的真鳄形类之一，兼具恐龙式后肢与鳄式踝部（Bonaparte 1982；Novas 1994）
    'Aetosauroides':         ('似埃托龙', 100, 'omni', 0, '主龙形类', 'clade'),  # 同组；埃托龙科，是南美最常见的三叠纪埃托龙类（Casamiquela 1960）
    'Ignotosaurus':          ('未知龙', 10, 'herb', 0, '恐龙形类', 'clade'),  # 同组；西里龙科，仅知部分髂骨与后肢（Martínez et al. 2013）
    'Incertovenator':        ('不定猎龙', 10, 'carn', 0, '主龙形类', 'clade'),  # 同组；鸟颈类主龙，2021 年据一件关联的颈椎与后肢命名（Pacheco et al. 2021）
    'Diegocanis':            ('', 1, 'carn', 0, '兽孔类', 'clade'),  # 同组；犬齿兽类，仅知一件带齿的上颌（Martínez et al. 2013）
    'Ecteninion':            ('', 2, 'carn', 0, '兽孔类', 'clade'),  # 同组；犬齿兽类，正模含完整颅骨，是最早的犬齿兽类之一（Martínez et al. 1996）
    'Pseudochampsa':         ('假鳄', 50, 'pisc', 0, '主龙形类', 'clade'),  # 同组；原鳄龙科，正模含近乎完整的骨架，吻部细长、半水生（Trotteyn & Ezcurra 2014）
    'Therioherpeton':        ('兽鳄', 0.5, 'insect', 0, '兽孔类', 'clade'),  # 中文名据《古脊椎动物学报》中国尖齿兽一文；巴西圣玛丽亚组；犬齿兽类，正模含颅骨与下颌，是最早的犬齿兽类之一（Bonaparte & Barberena 1975）
    'Aleodon':               ('', 5, 'carn', 0, '兽孔类', 'clade'),  # 同组；犬齿兽类，具多排臼齿状颊齿（Crompton 1955）
    'Melkamter':             ('梅尔坎特翼龙', 5, 'pisc', 1, '翼龙类', 'clade'),  # 阿根廷丘布特省卡尼亚东阿斯法托组；单窗孔类翼龙，2024 年命名，是该类群最早的记录（Fernandes et al. 2024）
    'Sphenocondor':          ('楔齿蜥', 0.2, 'insect', 0, '喙头类', 'clade'),  # 同组；喙头蜥类，仅一件下颌（Apesteguía et al. 2012）
    'Asfaltomylos':          ('阿斯法托兽', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 同组；Henosferidae，仅知牙齿，是南美最早的哺乳形类之一（Rauhut et al. 2002）
    'Anchisaurus':           ('安琪龙', 27, 'herb', 0, '蜥脚形类', 'clade'),  # 美国康涅狄格州波特兰组；蜥脚形类，体长约 2 m，是最早被命名的北美恐龙之一（Marsh 1885；Yates 2010）
    'Aardonyx':              ('阿尔多尼克斯龙', 500, 'herb', 0, '蜥脚形类', 'clade'),  # 南非自由州埃利奥特组；蜥脚形类，前肢已具部分四足行走特征，是蜥脚类四足化的关键过渡（Yates et al. 2010）
    'Antetonitrus':          ('安泰龙', 2000, 'herb', 1, '蜥脚形类', 'clade'),  # 南非卡鲁盆地下埃利奥特组；最基干的蜥脚类之一，前肢仍保留可抓握的拇指（Yates & Kitching 2003）
    'Chindesaurus':          ('钦德龙', 50, 'carn', 0, '恐龙形类', 'clade'),  # 美国亚利桑那州钦利组；基干恐龙形类，正模含部分椎体与后肢（Long & Murry 1995）
    'Emausaurus':            ('埃毛龙', 50, 'herb', 0, '甲龙类', 'clade'),  # 德国梅克伦堡早侏罗世；基干装甲类，仅知一件颅骨与部分颅后骨骼（Haubold 1990）
    'Kayentavenator':        ('卡岩塔猎龙', 30, 'carn', 0, '兽脚类', 'clade'),  # 美国亚利桑那州卡岩塔组；基干坚尾龙类，正模含部分骨盆与后肢（Gay 2010）
    'Segisaurus':            ('塞吉龙', 10, 'carn', 0, '兽脚类', 'clade'),  # 同组；腔骨龙类，正模含部分骨架，锁骨保存说明兽脚类锁骨普遍存在（Camp 1936；Carrano et al. 2005）
    'Euskelosaurus':         ('优肢龙', 1000, 'herb', 0, '蜥脚形类', 'clade'),  # 南非与莱索托上三叠统；蜥脚形类，股骨粗壮、具四足行走倾向（Huxley 1866）
    'Blikanasaurus':         ('布利卡纳龙', 500, 'herb', 0, '蜥脚形类', 'clade'),  # 南非开普省下埃利奥特组；蜥脚形类，仅知一件后肢，跖骨短粗、趾行程度低（Galton & van Heerden 1985）
    'Camelotia':             ('卡美洛龙', 1000, 'herb', 0, '蜥脚形类', 'clade'),  # 英国萨默塞特郡与南威尔士上三叠统；蜥脚形类，正模含部分颅后骨骼（Galton 1985）

    # ── 南美第八批：名录比对 + 2024–2026 新命名（2026-11-14）──────
    'Ingentia':            ('巨体龙', 10000, 'herb', 1, '蜥脚形类', 'clade'),  # 阿根廷圣胡安省克夫拉达德尔巴罗组；莱森龙科，体长 7–10 m、约 10 t，是已知最早达到巨型化的蜥脚形类；骨组织呈季节性生长、椎体高度气腔化，说明鸟类式气囊在三叠纪末已出现（Apaldetti et al. 2018, Nat Ecol Evol）
    'Amygdalodon':         ('杏仁齿龙', 15000, 'herb', 1, '蜥脚类', 'clade'),  # 阿根廷丘布特省塞罗卡内雷罗组；真蜥脚类，仅知牙齿、椎体与肋骨，牙齿匙形、边缘具细锯齿（Cabrera 1947）
    'Genyodectes':         ('咬颌龙', 1000, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷丘布特省塞罗巴尔西诺组；角鼻龙科，正模为带牙齿的前上颌骨与齿骨，前上颌齿异常细长（Woodward 1901；Rauhut 2004）
    'Emiliasaura':         ('艾米莉亚龙', 300, 'herb', 1, '鸟脚类', 'clade'),  # 阿根廷内乌肯省穆里辛科组；薄板类鸟脚类，2024 年命名，是南美最古老的薄板类之一（Coria et al. 2024）
    'Cienciargentina':     ('科学阿根廷龙', 3000, 'herb', 1, '蜥脚类', 'clade'),  # 阿根廷内格罗河省乌因库尔组；雷巴齐斯龙科，2024 年命名，椎体气腔化程度高（Lerzo et al. 2024）
    'Inawentu':            ('伊纳文图龙', 10000, 'herb', 1, '蜥脚类', 'clade'),  # 阿根廷内乌肯省巴霍德拉卡尔帕组；泰坦巨龙类，颅骨近乎完整、方骨短粗，2024 年命名（Filippi et al. 2024）
    'Bravasaurus':         ('布拉瓦龙', 7000, 'herb', 1, '蜥脚类', 'clade'),  # 阿根廷拉里奥哈省谢纳加德尔里奥瓦科组；泰坦巨龙类，与大量恐龙蛋同层产出（Hechenleitner et al. 2020）
    'Rinconraptor':        ('林孔盗龙', 1000, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷内乌肯省巴霍德拉卡尔帕组 Cerro Overo 产地；大盗龙科，体长约 7 m，2026 年据 10 节尾椎与部分肢骨命名，支持大盗龙类在晚白垩世持续增大（Motta et al. 2026, Palaeontol Electron）
    'Noasaurus':           ('诺阿龙', 30, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷萨尔塔省莱乔组；西北阿根廷龙科，最初被复原为具镰刀状第二趾爪，后来证明那是手爪与脚爪混装（Bonaparte & Powell 1980）
    'Velocisaurus':        ('迅足龙', 15, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷内乌肯省巴霍德拉卡尔帕组；西北阿根廷龙科，跖骨极度缩短、趾骨比例极端，是已知最善奔跑的角鼻龙类之一（Bonaparte 1991）
    'Amazonsaurus':        ('亚马逊龙', 10000, 'herb', 1, '蜥脚类', 'clade'),  # 巴西马拉尼昂州伊塔佩库鲁组；梁龙超科，体长约 12 m，是巴西少见的早白垩世蜥脚类（Carvalho et al. 2003）
    'Dasosaurus':          ('达索龙', 15000, 'herb', 1, '蜥脚类', 'clade'),  # 巴西托坎廷斯州伊塔佩库鲁组；桑波龙类，体长约 20 m，与西班牙 Garumbatitan 近缘，指示早白垩世南美—欧洲的陆桥联系（Mayer et al. 2026, JSP）
    'Aratasaurus':         ('阿拉塔龙', 30, 'carn', 0, '兽脚类', 'clade'),  # 巴西塞阿拉州罗穆阿尔多组；虚骨龙类，正模含近乎完整的后肢，是巴西少数保存较好的小型兽脚类（Sayão et al. 2020）
    'Ibirania':            ('伊比拉尼亚龙', 5000, 'herb', 1, '蜥脚类', 'clade'),  # 巴西圣保罗州 São José do Rio Preto 组；泰坦巨龙类，体长约 6 m，骨组织学显示生长缓慢，是已知最小的泰坦巨龙类之一（Navarro et al. 2022）
    'Caieiria':            ('卡埃里亚龙', 8000, 'herb', 1, '蜥脚类', 'clade'),  # 巴西米纳斯吉拉斯州 Serra da Galga 组；泰坦巨龙类，2022 年据尾椎与部分腰带命名（Silva Junior et al. 2022）
    'Kurupi':              ('库鲁皮龙', 400, 'carn', 0, '兽脚类', 'clade'),  # 巴西圣保罗州马拉利亚组；阿贝力龙科，体长约 5 m，是马拉利亚组首个命名的陆生四足动物，尾椎横突近端具独特的楔形突（Iori et al. 2021）
    'Ypupiara':            ('伊普皮亚拉龙', 20, 'pisc', 0, '兽脚类', 'clade'),  # 巴西米纳斯吉拉斯州 Serra da Galga 组；半鸟亚科，牙齿细长稀疏、无锯齿，推断为鱼食性；正模在 2018 年国家博物馆大火中焚毁（Brum et al. 2021）
    'Navaornis':           ('纳瓦鸟', 0.08, 'insect', 0, '鸟类', 'species'),  # 巴西圣保罗州阿达曼蒂纳组；反鸟亚纲，头骨无齿且三维保存，脑腔形态恰介于始祖鸟与现代鸟之间，填补 6000 万年空白（Chiappe et al. 2024, Nature 635: 376）
    'Tametara':            ('塔梅塔拉蛇', 0.03, 'insect', 0, '有鳞类', 'species'),  # 巴西圣保罗州阿达曼蒂纳组 José Martin Suárez 化石点；已知最早的穴居蛇之一，保存 103 节关节相连椎体，颅骨致密重叠、内耳半规管简化、视顶盖不发育，三条独立证据指向掘穴生活（Simões et al. 2026, Nature）
    'Kank':                ('坎克龙', 20, 'pisc', 0, '兽脚类', 'clade'),  # 阿根廷圣克鲁斯省乔里洛组；半鸟科，颈椎高度气腔化、颈部灵活如鹭，牙齿具纵脊，与鱼化石同层，推断为捕鱼型（Motta et al. 2026, JVP）
    'Kostensuchus':        ('科斯滕鳄', 200, 'carn', 0, '鳄形类', 'clade'),  # 同组；佩罗萨鳄科，吻部宽厚的大型陆生鳄形类，正模含颅骨、下颌与部分颅后骨骼（Fiorelli et al. 2022）
    'Kookne':              ('库克内鸟', 0.3, 'omni', 0, '鸟类', 'clade'),  # 同组；今颚类，仅一件乌喙骨，形态接近雁形类，是南美最南端的中生代今颚类之一（Novas et al. 2019）
    'Notosphenos':         ('南方楔齿蜥', 0.3, 'insect', 0, '喙头类', 'clade'),  # 同组；楔齿蜥科，仅一件带齿骨片，与里奥内格罗蛇同层，是南美最南端的中生代鳞龙类组合（Agnolín et al. 2024）
    'Rionegrophis':        ('里奥内格罗蛇', 0.5, 'carn', 0, '有鳞类', 'clade'),  # 同组；马达加斯加蛇科（Madtsoiidae），仅一件椎体，是南美最南端的中生代蛇类（Agnolín et al. 2024）
    'Patagorhynchus':      ('巴塔哥鸭嘴兽', 0.5, 'insect', 0, '哺乳形类', 'clade'),  # 同组；单孔类鸭嘴兽科，仅一件带臼齿的齿骨，是南美唯一的单孔类，也是冈瓦纳最晚的中生代单孔类（Chimento et al. 2023）

    'Yeneen':              ('耶内恩龙', 9000, 'herb', 1, '蜥脚类', 'clade'),  # 阿根廷内乌肯省巴霍德拉卡尔帕组 Cerro Overo–La Invernada；泰坦巨龙类，体长 10–12 m、8–10 t，正模含 6 节颈椎、10 节背椎、骶骨与首节尾椎，是内乌肯盆地桑托期保存最好的泰坦巨龙类之一；与 Narambuenatitan、Overosaurus 近缘，同一地点还有两个蜥脚类层位（Filippi et al. 2026, Hist Biol）

    # ── 南美第九批：新种索引站（novataxa 等）2024–2026（2026-11-14）──
    'Joaquinraptor':       ('霍金龙', 1000, 'carn', 0, '兽脚类', 'species'),  # 阿根廷丘布特省拉戈科尔韦瓦皮组；大盗龙科，体长约 7 m、逾 1000 kg，正模含大部分颅骨、前后肢、肋骨与椎骨，是已知最完整的大盗龙类骨架，也是该类群存活到白垩纪末的直接证据；下颌之间嵌有一段鳄类腿骨、骨面留有齿痕，顶级捕食者地位有实证；死亡时约 19 岁（Ibiricu et al. 2025, Nat Commun）
    'Galgadraco':          ('加尔加翼龙', 50, 'carn', 0, '翼龙类', 'clade'),  # 巴西米纳斯吉拉斯州 Serra da Galga 组；神龙翼龙科，仅一件吻端，是包鲁群首个确认的翼龙，与罗马尼亚 Albadraco 近缘，系统位置嵌在 Quetzalcoatlida 内部；同层还出过一件可能属于幼体的下颌（Giaretta et al. 2025）
    'Bakiribu':            ('巴基里布翼龙', 5, 'pisc', 1, '翼龙类', 'clade'),  # 巴西塞阿拉州罗穆阿尔多组；梳颌翼龙科，上下颌各有 440–568 枚密集梳状细齿、齿间隙小于齿径，滤食型；两具个体的颌骨与四条鱼一起保存在一枚反刍物（regurgitalite）里，很可能被棘龙类吞下后吐出——这是翼龙被捕食的第一手证据（Pêgas et al. 2025）
    'Spathagnathus':       ('', 8, 'carn', 1, '翼龙类', 'clade'),  # 德国索伦霍芬 Brunn 采石场；**梳颌翼龙科颌龙亚科**，2025 年命名；已知最古老的颌龙亚科，齿列粗壮、推测取食硬壳猎物（Fernandes et al. 2025）
    'Tsogtopteryx':        ('', 5, 'carn', 0, '翼龙类', 'clade'),  # 蒙古巴彦希雷组；**神龙翼龙科**，2025 年命名；翼展仅 1.6–1.9 m，是已知最小的神龙翼龙科，且为成年个体
    'Gobiazhdarcho':       ('', 15, 'carn', 0, '翼龙类', 'clade'),  # 蒙古巴彦希雷组；**神龙翼龙科**，2025 年命名；与 Tsogtopteryx 同层共存，翼展约 3–3.5 m
    'Garudapterus':        ('', 8, 'pisc', 1, '翼龙类', 'clade'),  # 泰国呵叻群（层位大致等同 Sao Khua 组）；**梳颌翼龙科颌龙亚科**，2025 年命名；东南亚首个命名的翼龙，喙端菱形、齿向外侧（Manitkoon et al. 2025）
    'Nipponopterus':       ('', 15, 'carn', 0, '翼龙类', 'clade'),  # 日本熊本县三船群上部；**神龙翼龙科**，2025 年命名；日本首个命名的翼龙，仅第六颈椎，翼展约 3–3.5 m
    'Antusuchus':          ('安图鳄', 300, 'carn', 0, '鳄形类', 'clade'),  # 阿根廷内格罗河省坎德勒罗斯组 La Buitrera 产地；佩罗萨鳄科，2026 年命名，与同产地的 Araripesuchus 共存，说明该地点在森诺曼期已有两种以上陆生鳄形类（Novas et al. 2026）
    'Epoidesuchus':        ('魔咒鳄', 250, 'carn', 0, '鳄形类', 'clade'),  # 巴西圣保罗州阿达曼蒂娜组；伊塔苏鳄科，吻部细长呈管状、牙齿稀疏互锁，下颌长 35 cm，推断为半水生、生态位接近现代鳄类，是包鲁群里少见的「走水路」的诺托鳄类（Ruiz et al. 2024）
    'Ibirasuchus':         ('伊比拉鳄', 250, 'carn', 0, '鳄形类', 'clade'),  # 巴西圣保罗州 São José do Rio Preto 组；伊塔苏鳄科，仅颅顶数块骨，按顶骨占颅长 16% 的比例推算体长可达 4 m；该组同时存在 Epoidesuchus，两种伊塔苏鳄共存（Iori et al. 2025, JSAMES）
    'Amabilis':            ('阿马比利龟', 5, 'omni', 0, '龟类', 'clade'),  # 同组；Podocnemididae 侧颈龟，甲壳中等大小，是该组少数正式命名的龟类之一（Hermanson et al. 2020）
    'Colhuehuapisuchus':   ('科尔韦瓦皮鳄', 200, 'carn', 0, '鳄形类', 'clade'),  # 阿根廷丘布特省；佩罗萨鳄科，吻部宽厚，与马达加斯加 Miadanasuchus 近缘，是南美最晚的宽吻佩罗萨鳄类之一（Novas et al. 2025 引证，属级已成立）
    'Dinevenator':         ('迪内猎龙', 50, 'carn', 0, '兽脚类', 'clade'),  # 美国新墨西哥州柯特兰组 De-na-zin 段；伤齿龙科，仅一件顶骨，二十年里先后被归入 Saurornitholestes、Xenovenator，2026 年独立成属；顶骨异常粗壮，归入伤齿龙族中一支粗壮型支系（Jasinski & Sullivan 2026）
    'Nyana':               ('尼亚纳龙', 500, 'herb', 0, '蜥脚形类', 'clade'),  # 南非下艾略特组；蜥脚形类，2026 年命名，补上了三叠纪末南非蜥脚形类的空缺（2026）

    # ── 南美第十批：拉阿马尔加 / 艾伦 / 阿纳克莱托 / 塞罗巴尔西诺 / 洛斯阿拉米托斯 ──
    'Lamarqueavis':        ('拉马尔克鸟', 0.3, 'omni', 0, '鸟类', 'clade'),  # 阿根廷内格罗河省艾伦组；今颚类，仅一件乌喙骨，形态与 Cimolopteryx 接近，是南美少数最晚白垩世今颚类（Agnolín 2010）
    'Alamitophis':         ('阿拉米托蛇', 1, 'carn', 0, '有鳞类', 'clade'),  # 洛斯阿拉米托斯组与艾伦组；马达加斯加蛇科，仅知躯干椎体，是南美最晚白垩世蛇类之一（Albino 1986；Martinelli & Forasiepi 2004）
    'Patagoniophis':       ('巴塔哥蛇', 1, 'carn', 0, '有鳞类', 'clade'),  # 同组；马达加斯加蛇科，仅一件躯干椎体，椎体关节突构造与 Alamitophis 不同（Albino 1986）
    'Paleoteius':          ('古壁蜥', 0.1, 'insect', 0, '有鳞类', 'clade'),  # 同组 Arriagada 农场；石龙子型蜥蜴，2026 年据一件保存颅骨与骨架的标本命名，补上冈瓦纳晚白垩世鳞龙类的空白（Agnolín et al. 2026, Sci Rep）
    'Iaremys':             ('伊亚雷龟', 2, 'omni', 0, '龟类', 'clade'),  # 同组；蛇颈龟科，颅骨扁平，2024 年命名，是该科在巴塔哥尼亚最晚白垩世的记录之一（Agnolín et al. 2024, Alcheringa）
    'Trapalcochelys':      ('特拉帕尔科龟', 20, 'herb', 0, '龟类', 'clade'),  # 同组；迈奥拉尼龟型类，甲壳厚、具颈盾，与南方同类组成冈瓦纳特有的龟类支系（Sterli et al. 2013, Ameghiniana）
    'Amargasuchus':        ('阿马加鳄', 50, 'carn', 0, '鳄形类', 'clade'),  # 阿根廷内乌肯省拉阿马尔加组；楔鳄科（Trematochampsidae），正模与阿马加龙正模同层共生，仅颅骨碎片（Musacchio 1970 层位；Chiappe 1988）
    'Laplatasaurus':       ('拉普拉塔龙', 15000, 'herb', 1, '蜥脚类', 'clade'),  # 阿根廷内乌肯省阿纳克莱托组；泰坦巨龙类，体长约 18 m，正模含尾椎与后肢，是南美最早命名的一批泰坦巨龙类之一（Huene 1929；Gallina & Otero 2015 修订）
    'Kaikaifilusaurus':    ('卡伊凯菲蜥', 0.3, 'insect', 0, '喙头类', 'clade'),  # 阿根廷丘布特省塞罗巴尔西诺组 La Paloma 段；楔齿蜥类，仅一件带齿颌骨，是南美早白垩世少数喙头类（Apesteguía & Carballido 2014）
    'Barcinosuchus':       ('巴尔西诺鳄', 200, 'carn', 0, '鳄形类', 'clade'),  # 同组 Cerro Castaño 段；佩罗萨鳄科，正模含颅骨、下颌与颅后骨骼，是丘布特群首个鳄形类（Leardi & Pol 2009, Cretaceous Res）
    'Alamitosphenos':      ('阿拉米托楔齿蜥', 0.2, 'insect', 0, '喙头类', 'clade'),  # 阿根廷内格罗河省洛斯阿拉米托斯组；楔齿蜥科，2023 年据小型颌骨命名，提高了该类群在冈瓦纳的形态多样性（Agnolín et al. 2023, PGA）
    'Kawasphenodon':       ('卡瓦楔齿蜥', 0.3, 'insect', 0, '喙头类', 'clade'),  # 同组；楔齿蜥科，正模为带齿颌骨，牙齿愈合于颌骨、无替换（Apesteguía 2005, C R Palevol）
    'Leonardus':           ('莱昂纳德兽', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 同组；子午猬类，牙齿具明显犬齿状前臼齿（Bonaparte 1990）
    'Bondesius':           ('邦德兽', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 同组；子午猬类，仅知下臼齿（Bonaparte 1999）
    'Casamiquelia':        ('卡萨米克拉兽', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 同组；子午猬类，仅知牙齿（Bonaparte 1990）
    'Groebertherium':      ('格勒贝尔兽', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 同组；子午猬类，牙齿保存较好，是理解该类群齿列分化的关键材料（Bonaparte 1985）
    'Paraungulatum':       ('副蹄兽', 0.05, 'herb', 0, '哺乳形类', 'clade'),  # 同组；子午猬类中的植食型，臼齿宽大、具研磨面（Bonaparte 1990）
    'Rougiertherium':      ('鲁吉尔兽', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 同组；子午猬类，仅知牙齿（Bonaparte 1999）

    'Aerosteon':           ('风骨龙', 2000, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷内乌肯省阿纳克莱托组；大盗龙类，正模含气腔化的脊椎、肋骨与叉骨，是首个证实兽脚类具鸟类式气囊系统的恐龙之一（Sereno et al. 2008, PLoS ONE）

    # ── 南美第十一批：拉科洛尼亚 / 多罗特亚 / 克拉图 ────────────
    'Calvarichelys':       ('卡尔瓦里龟', 1, 'omni', 0, '龟类', 'clade'),  # 阿根廷丘布特省拉科洛尼亚组；蛇颈龟科，正模含颅骨、下颌与颅后骨骼，是南美最晚白垩世少数保存颅骨的龟类（Gelfo et al. 2009 层位；de la Fuente et al. 2015）
    'Notopolytheles':      ('南多瘤齿兽', 0.05, 'omni', 0, '哺乳形类', 'clade'),  # 同组；多瘤齿兽类，仅知臼齿，是南美极少数确证的多瘤齿兽之一，说明该类群在冈瓦纳持续到白垩纪末（Kielan-Jaworowska et al. 2007 之后的修订）
    'Eomadtsoia':          ('始马达加斯加蛇', 1, 'carn', 0, '有鳞类', 'clade'),  # 同组；马达加斯加蛇科，正模为一段躯干椎体，是该科最早的记录之一（Albino 2000 修订）
    'Araripemys':          ('阿拉里佩龟', 1, 'omni', 0, '龟类', 'clade'),  # 巴西塞阿拉州克拉图组；侧颈龟类，甲壳薄、颈长，是阿拉里佩盆地最常见的龟类，适应静水湖泊（Price 1973）
    'Susisuchus':          ('苏西鳄', 30, 'pisc', 0, '鳄形类', 'clade'),  # 同组；新鳄类，吻部细长、牙齿细密，半水生，是克拉图组少数鳄形类（Salisbury et al. 2003）

    'Anaschisma':              ('', 300, 'pisc', 0, '两栖类', 'species'),  # 北美钦利组/雷东达组，诺利期；Gee et al. 2019 把 Koskinonodon、Buettneria、Borborophagus 并入本属，Apachesaurus 现作 A. gregorii

    # ── 克洛弗利组补遗（R09，2026-11-15）──────────────
    'Tatankacephalus':     ('', 1500, 'herb', 0, '甲龙类', 'species'),  # 美国蒙大拿克洛弗利组（阿尔布期，U-Pb 108.7–108.3 Ma）；结节龙科，正模为 32 cm 头骨，颅顶圆隆、眼窝圆、枕部有横脊，前上颌仍留牙齿（基干特征）；Holtz 估体长约 7 m（Parsons & Parsons 2009, Can J Earth Sci；Thompson et al. 2012 归结节龙科）
    'Rugocaudia':          ('皱尾龙', 8000, 'herb', 1, '蜥脚类', 'species'),  # 美国蒙大拿克洛弗利组（阿尔布期，108.5 Ma）；泰坦巨龙形类，正模为 14 节前段尾椎，椎体侧凹与神经弓构造独特；作者本人提示可能是疑名（Woodruff 2012, JVP）
    'Astroconodon':        ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 北美早白垩—晚白垩（112–94 Ma），克洛弗利与三一河群；真三尖齿兽类，是最早发现的白垩纪真三尖齿兽，颊齿具剪切脊，小型食虫/食肉者，也有作者主张半水生鱼食（Patterson 1951；Kielan-Jaworowska et al. 2004）
    'Janumys':             ('', 0.03, 'omni', 0, '哺乳形类', 'clade'),  # 美国犹他雪松山组（阿尔布—森诺曼界线，约 105–94 Ma）；多瘤齿兽类，仅知颊齿，归入「斜齿兽类」暂定位置（Eaton & Cifelli 2001）
    'Montanalestes':       ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国蒙大拿克洛弗利组（约 110 Ma，113–100 区间）；真兽类，仅知一段下颌与三颗臼齿，是最早的北美真兽类记录之一（Cifelli 1999, Nature 401）
    'Naomichelys':         ('奈欧米龟', 15, 'herb', 0, '龟类', 'species'),  # 北美阿普特—坎潘期（125–72 Ma），克洛弗利组常见；海拉龟科，甲壳厚实带瘤突、四肢粗壮，为陆生型基干龟（Hay 1908；Joyce & Anquetin 2012 修订）
    'Ptilotodon':          ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 美国俄克拉何马安特勒斯组与蒙大拿克洛弗利组（阿普特—阿尔布期）；鞭尾蜥科，正模为一段带四颗牙的下颌，因尺寸小也可能是幼体（Nydam & Cifelli 2002, JVP 22）
    'Albanerpeton':        ('阿尔班螈', 0.05, 'insect', 0, '两栖类', 'species'),  # 北美—欧洲—亚洲，白垩纪阿普特期至古近纪（本库只取白垩纪段 115–66 Ma）；阿尔班螈科，头颈粗壮、适于掘穴，是离片椎类全灭后仍延续的异椎类孑遗（Estes & Hoffstetter 1976；Carrano et al. 2022 报道克洛弗利新种）

    # ── 克洛弗利补遗②：PBDB 核出的缺口（2026-11-15）──────────────
    'Scotiophryne':        ('', 0.05, 'insect', 0, '两栖类', 'species'),  # 美国蒙大拿克洛弗利组等（阿普特—马斯特里赫特，PBDB 22 条记录，121.4–66 Ma）；无尾目，正模为髂骨与胫跗骨，皮骨有疣突（pustulosa 即「有疱的」），是北美白垩纪最常见的蛙类之一（Estes 1969；PBDB taxon 37108）
    'Ostrombatrachos':     ('', 0.05, 'insect', 0, '两栖类', 'species'),  # 美国蒙大拿克洛弗利组（阿尔布期，PBDB 121.4–100.5 Ma，仅 1 条记录）；无尾目，正模为一段髂骨，与 Scapherpeton 近缘；种加词 nodos 指髂骨背脊呈结节状（PBDB taxon 262605）
    'Corviconodon':        ('', 0.05, 'insect', 0, '哺乳形类', 'species'),  # 美国蒙大拿克洛弗利组、犹他雪松山组（阿尔布—森诺曼，PBDB 7 条记录，110.1–93.9 Ma）；三尖齿兽类，颊齿具三列锥状齿尖、行剪切式咀嚼，是白垩纪中期北美小型食虫兽（Cifelli & Madsen 1998；PBDB taxon 39738）
    'Paracimexomys':       ('', 0.1, 'omni', 0, '哺乳形类', 'species'),  # 北美西部（阿普特—马斯特里赫特，PBDB 66 条记录，121.4–66 Ma），克洛弗利组有产出；多瘤齿兽类，臼齿具多列齿尖适于研磨，原归入 Cimexomys，1982 年独立成属；多瘤齿兽类依内耳形态普遍推断夜行（Archibald 1982；Kielan-Jaworowska et al. 2004）
    'Bryceomys':           ('', 0.08, 'herb', 0, '哺乳形类', 'species'),  # 美国犹他雪松山组、蒙大拿克洛弗利组（阿普特—坎潘，PBDB 20 条记录，121.4–72.2 Ma）；多瘤齿兽类，仅知颊齿，齿尖磨蚀面显示以植物为主（Eaton & Cifelli 2001）
    'Atokatheridium':      ('', 0.02, 'insect', 0, '哺乳形类', 'species'),  # 美国俄克拉何马安特勒斯组与蒙大拿克洛弗利组（阿普特—阿尔布，PBDB 2 条记录，121.4–100.5 Ma）；三角齿兽类（Deltatheroida），正模为带臼齿的下颌，是最早的三角齿兽类记录之一（Kielan-Jaworowska & Cifelli 2001, JVP 21）
    'Oklatheridium':       ('', 0.02, 'insect', 0, '哺乳形类', 'species'),  # 美国俄克拉何马、得克萨斯、蒙大拿（阿普特—森诺曼，PBDB 9 条记录，121.4–93.9 Ma）；三角齿兽类，臼齿具高尖切割脊，与亚洲 Deltatheridium 同支；2008 年命名时是三角齿兽类最早的化石证据（Davis, Cifelli & Kielan-Jaworowska 2008）
    'Argaliatherium':      ('', 0.02, 'insect', 0, '哺乳形类', 'species'),  # 美国蒙大拿克洛弗利组（阿尔布—森诺曼，PBDB 110.1–93.9 Ma，仅 1 条记录）；早期兽类（真兽或近真兽），仅知零散颊齿，种名 robustum 指齿冠粗壮；样本太少，系统位置尚未稳定（PBDB taxon 39745）
    'Pappotherium':        ('', 0.02, 'insect', 0, '哺乳形类', 'species'),  # 美国得克萨斯三一河群、蒙大拿克洛弗利组（阿普特—森诺曼，PBDB 7 条记录，119.6–93.9 Ma）；鼹兽类（Tribosphenida），臼齿已有三楔式咬合面，是白垩纪中期北美最典型的基干兽类之一（Slaughter 1965；Davis & Cifelli 2011）
    'Paramacellodus':      ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 北美—欧洲（牛津期—森诺曼，PBDB 24 条记录，168.2–93.9 Ma），克洛弗利组有产出；石龙子型硬皮蜥，皮骨板覆盖全身、齿列细密，是侏罗—白垩纪最常见的陆生小蜥之一（Hoffstetter 1967；Evans & Chure 1998）
    'Glyptops':            ('', 5, 'herb', 0, '龟类', 'species'),  # 北美西部（启莫里奇—马斯特里赫特，PBDB 52 条记录，154.8–72.2 Ma），克洛弗利组常见；侧胸龟类，背甲低平带雕纹、无喉盾，生活于静水——ornatus 即「有纹饰的」（Hay 1908；Gaffney 1972）

    # ── 雪松山组（R09 第二单元，2026-11-15；PBDB 核出）──────────────
    'Animantarx':          ('活堡龙', 1000, 'herb', 0, '甲龙类', 'species'),  # 美国犹他雪松山组（阿尔布—森诺曼，PBDB 121.4–100.5 Ma）；结节龙科，背甲由小锥状骨板密布、无尾锤，肩胛骨后缘有独特的横向突起（Carpenter et al. 1999；PBDB taxon 63718）
    'Cedarpelta':          ('雪松甲龙', 3000, 'herb', 0, '甲龙类', 'species'),  # 美国犹他雪松山组（阿尔布—森诺曼，PBDB 3 条记录，121.4–100.5 Ma）；甲龙科，吻部与腭部保留多排小齿（甲龙类中罕见），头骨后部有大型副枕突，是甲龙科早期成员（Carpenter et al. 2001；PBDB taxon 63720）
    'Eolambia':            ('原赖氏龙', 1500, 'herb', 0, '鸟脚类', 'species'),  # 美国犹他雪松山组（阿尔布—森诺曼，PBDB 12 条记录，121.4–93.9 Ma）；鸭嘴龙超科，已知数百件骨骼，含成体与幼体集群，是该组最常见的鸟脚类；牙齿为典型鸭嘴龙式多列齿系（Kirkland 1998；McDonald et al. 2012 修订；PBDB taxon 64264）
    'Fona':                ('福纳龙', 20, 'herb', 0, '鸟脚类', 'species'),  # 美国犹他雪松山组（森诺曼，PBDB 3 条记录，100.5–93.9 Ma）；棱齿龙类（Thescelosauridae），**多件标本保存于原地洞穴中，四肢粗壮、耻骨前倾、肱骨三角嵴发达，是掘穴的直接证据**；体长约 2 m（Avrahami et al. 2024, Anat Rec；PBDB taxon 474896）
    'Iani':                ('过渡龙', 400, 'herb', 0, '鸟脚类', 'species'),  # 美国犹他雪松山组（森诺曼，PBDB 100.5–93.9 Ma）；腱龙科（Tenontosauridae），正模为近乎完整的头骨与骨架；颌部肌肉与齿列介于薄板类与鸭嘴龙类之间，是禽龙类向鸭嘴龙类过渡的关键一环（Zanno et al. 2023；PBDB taxon 474899）
    'Peloroplites':        ('重怪龙', 2500, 'herb', 0, '甲龙类', 'species'),  # 美国犹他雪松山组（阿尔布—森诺曼，PBDB 121.4–100.5 Ma）；结节龙科，体长 5–6 m，是北美最大的结节龙类之一；背甲骨板与颅骨特征介于 Cedarpelta 与晚期结节龙类之间（Carpenter et al. 2008；PBDB taxon 136796）
    'Planicoxa':           ('扁臀龙', 400, 'herb', 1, '鸟脚类', 'species'),  # 美国犹他雪松山组与南达科他 Lakota 组（阿普特—阿尔布，PBDB 121.4–113.2 Ma）；禽龙类，髂骨极扁、棘突低矮，是本属命名的依据（venenica 指产地 Poison Strip 段）（DiCroce & Carpenter 2001；PBDB taxon 64260）
    'Mierasaurus':         ('米耶拉龙', 8000, 'herb', 2, '蜥脚类', 'species'),  # 美国犹他雪松山组 Yellow Cat 段（巴列姆期，PBDB 139.1–132.6 Ma）；图里亚龙类，与葡萄牙的 Zby 近缘，是北美极少数非新蜥脚类的蜥脚类，说明欧洲—北美在早白垩仍有陆桥；体长约 10 m（Royo-Torres et al. 2017；PBDB taxon 363022）
    'Abydosaurus':         ('', 10000, 'herb', 3, '蜥脚类', 'species'),  # 美国犹他雪松山组（森诺曼，PBDB 100.5–93.9 Ma）；腕龙科，正模含三具完整头骨——是蜥脚类中罕见保存头骨的材料，牙齿长而窄、磨蚀面陡，取食高处枝叶（Chure et al. 2010；PBDB taxon 169940）
    'Brontomerus':         ('雷脚龙', 6000, 'herb', 3, '蜥脚类', 'species'),  # 美国犹他雪松山组（阿尔布—森诺曼，PBDB 121.4–100.5 Ma）；圆顶龙形类，髂骨侧板极度扩展，附着巨大的股骨后收肌，是本属得名「雷大腿」的由来——可能用于后踢防御（Taylor, Wedel & Cifelli 2011；PBDB taxon 172067）
    'Venenosaurus':        ('毒龙', 5000, 'herb', 2, '蜥脚类', 'species'),  # 美国犹他雪松山组 Poison Strip 段（阿普特—阿尔布，PBDB 121.4–113.2 Ma）；腕龙科，颈椎细长、神经弓低，与 Cedarosaurus 同层但尾椎比例不同（Tidwell et al. 2001；PBDB taxon 64324）
    'Siats':               ('西雅茨龙', 4000, 'carn', 0, '兽脚类', 'species'),  # 美国犹他雪松山组（森诺曼，PBDB 100.5–93.9 Ma）；大盗龙类，体长 9–11 m，是北美晚白垩早期最大的兽脚类；种名取自犹他州 Ute 族传说中食人的怪物 Siats（Zanno & Makovicky 2013；PBDB taxon 261461）
    'Moros':               ('', 78, 'carn', 0, '兽脚类', 'species'),  # 美国犹他雪松山组（森诺曼，约 96.4 Ma，PBDB 100.5–93.9 Ma）；暴龙超科，正模为股骨、胫骨与部分齿骨，体高约 1.2 m；骨组织学显示为亚成体，填补了北美暴龙超科 7000 万年的化石空白（Zanno et al. 2019, Commun Biol；PBDB taxon 372061）
    'Cedrorestes':         ('雪松山龙', 600, 'herb', 1, '鸟脚类', 'species'),  # 美国犹他雪松山组 Yellow Cat 段（巴列姆期，PBDB 137.05–132.6 Ma）；禽龙类，正模为部分骨盆与后肢，髂骨形态介于腱龙与鸭嘴龙类之间（Gilpin et al. 2007）
    'Hoplitosaurus':       ('装甲龙', 1000, 'herb', 0, '甲龙类', 'species'),  # 美国南达科他 Lakota 组（阿普特—阿尔布，PBDB 121.4–113.2 Ma）；多刺甲龙亚科，背甲骨板高耸带棱脊、肩部有大型尖刺，与欧洲 Polacanthus 近缘（Lucas 1902；Kirkland 1998 修订；PBDB taxon 38849）
    'Dakotasuchus':        ('达科塔鳄', 200, 'pisc', 0, '鳄形类', 'species'),  # 美国堪萨斯 Dakota 组、犹他雪松山组（森诺曼，PBDB 100.5–93.9 Ma）；腔鳄科（Pholidosauridae），吻部细长、牙齿细密互锁，淡水伏击型鱼食者（Mook 1941；PBDB taxon 38358）
    'Toxolophosaurus':     ('', 1, 'herb', 0, '喙头类', 'species'),  # 美国蒙大拿 Cloverly 组与犹他雪松山组（巴列姆—阿普特，PBDB 137.05–100.5 Ma）；楔齿蜥类，正模为带牙齿的上颌与下颌，齿列呈凿状适于碾磨，是北美早白垩少见的喙头类（Olson 1960；PBDB taxon 37830）
    'Cifelliodon':         ('西菲利齿兽', 0.1, 'herb', 0, '哺乳形类', 'species'),  # 美国犹他雪松山组 Yellow Cat 段（巴列姆期，PBDB 137.05–132.6 Ma）；哈拉米亚兽类（Hahnodontidae），正模为近乎完整的头骨——白垩纪哺乳形类中极罕见；齿冠多尖、适于碾磨，耳区形态支持哈拉米亚兽类与多瘤齿兽类近缘（Huttenlocker et al. 2018, Nature；PBDB taxon 371146）
    'Jugulator':           ('', 0.5, 'carn', 0, '哺乳形类', 'species'),  # 美国犹他雪松山组（森诺曼，PBDB 100.5–93.9 Ma）；三尖齿兽类，颊齿齿尖高耸呈切割式，是白垩纪中期北美较大的食肉型小兽（种名 amplissimus 即「极宽阔的」）（Cifelli & Madsen 1998；PBDB taxon 39741）

    # ── R09 第三批：开帕罗维茨 / 马蹄谷 / 朱迪思河（2026-11-15）──────────
    'Kosmoceratops':       ('华丽角龙', 1200, 'herb', 0, '角龙类', 'species'),  # 美国犹他开帕罗维茨组（晚坎潘，76.0–75.9 Ma）；开角龙亚科，**已知头饰最华丽的恐龙**——15 只角与角状突起，顶骨后缘 8 枚前弯、2 枚侧弯的钩状突起，鼻角呈刀刃状；体长约 4.5 m（Sampson et al. 2010, PLoS ONE；PBDB taxon 174442）
    'Utahceratops':        ('犹他角龙', 3000, 'herb', 1, '角龙类', 'species'),  # 美国犹他开帕罗维茨组（76.4–75.5 Ma）；开角龙亚科，头骨极大而颈盾相对短，眶上角短粗朝前外侧；与 Kosmoceratops 同层共存，是「拉腊米迪亚南部特有 province」假说的核心证据（Sampson et al. 2010；PBDB taxon 174441）
    'Nasutoceratops':      ('大鼻角龙', 1500, 'herb', 0, '角龙类', 'species'),  # 美国犹他开帕罗维茨组（76.0–75.5 Ma）；尖角龙亚科，吻部异常深而短、外鼻孔占据眼眶前 75% 的头骨长度，鼻骨可能气腔化（角龙类中仅见）；眶上角前指、长达 457 mm，是尖角龙亚科最长（Sampson et al. 2013；PBDB taxon 261956）
    'Teratophoneus':       ('怪猎龙', 1500, 'carn', 0, '兽脚类', 'species'),  # 美国犹他开帕罗维茨组（76.5–75.5 Ma）；暴龙亚科，体长约 6 m，吻部较短、前上颌齿列横宽，代表暴龙类向南方的独立支系（Carr et al. 2011；PBDB taxon 261459）
    'Talos':               ('', 38, 'carn', 0, '兽脚类', 'species'),  # 美国犹他开帕罗维茨组（约 76 Ma）；伤齿龙科，正模含后肢与部分骨盆，第二趾爪异常弯曲、有愈合的咬伤痕迹，是伤齿龙类食腐/掠食行为的直接证据；体长约 2 m（Zanno et al. 2011, PLoS ONE；PBDB taxon 261468）
    'Akainacephalus':      ('钉头龙', 3000, 'herb', 0, '甲龙类', 'species'),  # 美国犹他开帕罗维茨组（76.26 Ma）；甲龙亚科，**南拉腊米迪亚已知最完整的甲龙标本**，含完整头骨与尾锤、原位骨板与角质；颅骨棱脊密集，与蒙古的 Saichania 近缘而非同层的北美类群（Wiersma & Irmis 2018, PeerJ；PBDB taxon 377283）
    'Hagryphus':           ('哈格里芬龙', 50, 'omni', 0, '兽脚类', 'species'),  # 美国犹他开帕罗维茨组（75.95 Ma）；近颌龙科，仅知一具关联的左前肢与桡骨远端，掌骨细长、第三指退化；体长 2.4–3 m，是该科在南部拉腊米迪亚的唯一记录（Zanno & Sampson 2005；PBDB taxon 143776）
    'Mirarce':             ('妙阿尔刻鸟', 1, 'carn', 0, '鸟类', 'species'),  # 美国犹他开帕罗维茨组（76–74.1 Ma）；反鸟类，正模含叉骨、胸骨与完整前肢，**胸骨龙骨突发达、肩带构造显示主动扇翅能力强于多数反鸟类**；体型近现代红头美洲鹫（Atterholt et al. 2018, PeerJ；PBDB taxon 377716）
    'Arvinachelys':        ('', 20, 'herb', 0, '龟类', 'species'),  # 美国犹他开帕罗维茨组（约 76 Ma）；贝氏龟科，**有两个外鼻孔而非一个**，外形似猪鼻，是龟类中罕见的畸形/衍征；背甲低平（Lively 2015, JVP 35）
    'Aenigmadelphys':      ('', 0.02, 'insect', 0, '哺乳形类', 'species'),  # 美国犹他开帕罗维茨组（76–74 Ma）；后兽类，仅知零散臼齿；无英文维基条目，年代取开帕罗维茨组年龄（Roberts et al. 2013 的 40Ar/39Ar 与古地磁）
    'Varalphadon':         ('', 0.03, 'omni', 0, '哺乳形类', 'species'),  # 北美西部（森诺曼—坎潘，100.5–72.2 Ma，PBDB 15 条记录），开帕罗维茨组有产出；后兽类，臼齿三楔式、齿尖锐利，与 Alphadon 近缘但臼齿比例不同（Johanson 1996；PBDB taxon 39995）
    'Lutemys':             ('', 10, 'herb', 0, '龟类', 'species'),  # 美国犹他开帕罗维茨组（76–74 Ma）；贝氏龟科，甲壳较厚、颈盾区构造独特；无英文维基条目，年代取开帕罗维茨组年龄
    'Eotriceratops':       ('始三角龙', 5000, 'herb', 1, '角龙类', 'species'),  # 加拿大艾伯塔马蹄谷组（68.8 Ma）；开角龙亚科，**头骨长近 3 m，是已知最大的角龙类头骨之一**；额角粗长、鼻角存在，形态介于 Anchiceratops 与 Triceratops 之间（Wu et al. 2007）
    'Anchiceratops':       ('准角龙', 2000, 'herb', 1, '角龙类', 'species'),  # 加拿大艾伯塔马蹄谷组（73–68 Ma，PBDB 7 条记录）；开角龙亚科，颈盾极长呈长方形、边缘有粗大三角突，眶上角长而鼻角短；已发现约十余具头骨（Brown 1914；PBDB taxon 38857）
    'Arrhinoceratops':     ('无鼻角龙', 2000, 'herb', 1, '角龙类', 'species'),  # 加拿大艾伯塔马蹄谷组（70.6–70 Ma）；开角龙亚科，命名者误以为它没有独立鼻角骨而取名「无鼻角」，后证伪；颈盾短宽、眶上角粗壮（Parks 1925；PBDB taxon 38856）
    'Albertavenator':      ('艾伯塔猎龙', 30, 'carn', 0, '兽脚类', 'species'),  # 加拿大艾伯塔马蹄谷组（71.5–71 Ma）；伤齿龙科，仅知部分额骨；**骨组织学与形态显示它与较老的 Troodon 不是同一属**，是马蹄谷组特有的伤齿龙类（Evans et al. 2017, Can J Earth Sci；PBDB taxon 358186）
    'Apatoraptor':         ('迷惑盗龙', 200, 'omni', 0, '兽脚类', 'species'),  # 加拿大艾伯塔马蹄谷组（约 74 Ma）；近颌龙科，正模为关联的部分骨架；**最初被误认为似鸟龙类**，后因尾椎与胸骨特征改归近颌龙科（Funston & Currie 2016）
    'Epichirostenotes':    ('后纤手龙', 100, 'omni', 0, '兽脚类', 'species'),  # 加拿大艾伯塔马蹄谷组（约 72 Ma）；近颌龙科，正模含部分头骨与下颌；属名意为「在 Chirostenotes 之后」，因层位更高（Sullivan et al. 2011）
    'Parksosaurus':        ('帕克氏龙', 100, 'herb', 0, '鸟脚类', 'species'),  # 加拿大艾伯塔马蹄谷组（70–69.5 Ma）；新鸟臀类，正模含大部分关节相连的骨架与部分头骨；**是北美最晚期少数非鸭嘴龙类的鸟脚类之一**（Sternberg 1937；PBDB taxon 57169）
    'Montanoceratops':     ('蒙大拿角龙', 170, 'herb', 0, '角龙类', 'species'),  # 美国蒙大拿圣玛丽河组、加拿大艾伯塔马蹄谷组（约 70 Ma）；纤角龙科，体长约 2.5 m；尾椎神经棘高、尾侧扁似鳄，是早期角龙类保留原始尾形的例证（Brown & Schlaikjer 1942）
    'Dromiceiomimus':      ('似鸸鹋龙', 135, 'omni', 0, '兽脚类', 'species'),  # 加拿大艾伯塔马蹄谷组（73.5–68.5 Ma）；似鸟龙科，后肢极长、胫骨长于股骨，估算奔跑时速可达 70 km；部分作者认为它是 Ornithomimus 的次异名（Russell 1972；PBDB taxon 38540）
    'Zuul':                ('祖鲁龙', 2500, 'herb', 0, '甲龙类', 'species'),  # 美国蒙大拿朱迪思河组（约 75 Ma）；甲龙亚科，**正模是北美已知最完整的甲龙类标本**——含完整头骨与尾锤，且原位保存了骨板、角质鞘与皮肤印痕；尾锤两侧各两排大棘（Arbour & Evans 2017, R Soc Open Sci；PBDB taxon 351689）
    'Lokiceratops':        ('洛基角龙', 4000, 'herb', 0, '角龙类', 'species'),  # 美国蒙大拿朱迪思河组（约 78.1 Ma）；尖角龙亚科，**同一地层段内已知第五种角龙类**，是「角龙类高度分异、同域共存」的最强证据；颈盾上有一对不对称的刀状长角（Loewen et al. 2024, PeerJ；PBDB taxon 476033）
    'Medusaceratops':      ('梅杜莎角龙', 3000, 'herb', 0, '角龙类', 'species'),  # 美国蒙大拿朱迪思河组（中坎潘，约 77.5 Ma）；尖角龙亚科，颈盾边缘有多枚长而弯的钩状突，形似美杜莎的发辫；部分标本曾被归入 Albertaceratops（Ryan et al. 2010）
    'Albertaceratops':     ('亚伯达角龙', 2000, 'herb', 0, '角龙类', 'species'),  # 加拿大艾伯塔奥尔德曼组、美国蒙大拿朱迪思河组（约 77.5 Ma）；尖角龙亚科，**是尖角龙亚科最基干的成员**——同时具有尖角龙类的短鼻角与角龙类的长眶上角；正模为一具近乎完整的头骨（Ryan 2007；PBDB taxon 113274）
    'Avaceratops':         ('爱氏角龙', 400, 'herb', 0, '角龙类', 'species'),  # 美国蒙大拿朱迪思河组（约 77 Ma）；尖角龙亚科，体型小（约 2.3 m）但正模可能是幼体；颈盾实心无窗孔，是该亚科少见的原始特征（Dodson 1986；PBDB taxon 38858）
    'Spiclypeus':          ('钉盾龙', 3000, 'herb', 0, '角龙类', 'species'),  # 美国蒙大拿朱迪思河组（76.24–75.21 Ma）；开角龙亚科，颈盾后缘 6 枚大型棘突，其中中央两枚向前弯、外侧各两枚向外弯；眶上角短而粗（Mallon et al. 2016, PLoS ONE）
    'Furcatoceratops':     ('叉角龙', 1000, 'herb', 0, '角龙类', 'species'),  # 美国蒙大拿朱迪思河组（75.9–75.3 Ma）；尖角龙亚科，正模为一具亚成体骨架；鼻角呈分叉状、颈盾短，系统位置介于 Bagaceratops 类与晚期尖角龙类之间（Ishikawa et al. 2023, Cret Res；PBDB taxon 474895）
    'Probrachylophosaurus': ('原短冠龙', 3000, 'herb', 1, '鸟脚类', 'species'),  # 美国蒙大拿朱迪思河组、加拿大艾伯塔福尔莫斯特组（80.45–79 Ma）；鸭嘴龙科，头冠为短桨状鼻骨突，形态介于 Acristavus 与 Brachylophosaurus 之间；骨组织学显示性成熟耗时约为慈母龙的两倍（Freedman Fowler & Horner 2015, PLoS ONE）

    # ── R09 第四批：阿古哈组与北美晚白垩小脊椎（2026-11-15）──────────
    'Agujaceratops':       ('阿古哈角龙', 2000, 'herb', 1, '角龙类', 'species'),  # 美国得州大弯国家公园阿古哈组（坎潘晚期，约 77–73 Ma，PBDB 16 条记录）；开角龙亚科，两个种 A. mariscalensis 与 A. mavericus；颈盾较短、顶骨后缘钩突粗大（Lucas et al. 2006；PBDB taxon 94773）
    'Angulomastacator':    ('弯嚼龙', 2000, 'herb', 1, '鸟脚类', 'species'),  # 美国得州阿古哈组上页岩段（76.6 Ma）；赖氏龙亚科，正模为一段左前上颌骨，**前端向下弯折约 45°、齿列随之弯曲，鸭嘴龙类中仅见**；仅一件标本，支持阿古哈组恐龙的地方性特有（Wagner & Lehman 2009；PBDB taxon 150294）
    'Aquilarhinus':        ('鹰鼻龙', 1500, 'herb', 1, '鸟脚类', 'species'),  # 美国得州阿古哈组（坎潘期）；鸭嘴龙科，下颌前部呈铲状、喙形似鹰嘴，与其他鸭嘴龙类的喙都不同；原被归为 Kritosaurus sp.，2019 年独立成属（Prieto-Márquez et al. 2019；PBDB taxon 384839）
    'Malefica':            ('女巫龙', 2500, 'herb', 1, '鸟脚类', 'species'),  # 美国得州阿古哈组（81.5–76.9 Ma）；鸭嘴龙科，正模含颅骨与部分骨架；系统位置在鸭嘴龙科的早期分支上，说明坎潘期北美南部鸭嘴龙类分异远高于既往认识（Prieto-Márquez & Wagner 2023, Cret Res；PBDB taxon 475132）
    'Yehuecauhceratops':   ('太古角龙', 500, 'herb', 0, '角龙类', 'species'),  # 墨西哥科阿韦拉州 Cerro del Pueblo 组（坎潘期，约 72 Ma，PBDB 亦记于阿古哈组）；尖角龙亚科，体长约 3 m，鳞骨下缘有一枚粗糙突起（推测支撑小角）；与同environment 的 Agujaceratops、Coahuilaceratops 可能存在生态位分化（Rivera-Sylva et al. 2017；PBDB taxon 370828）
    'Chupacabrachelys':    ('卓柏卡布拉龟', 30, 'herb', 0, '龟类', 'species'),  # 美国得州阿古哈组（坎潘期，PBDB 9 条记录）；Bothremydidae 科，**正模是已知最完整的 bothremydid 标本之一**；属名取自墨西哥传说中的吸血怪物（Lehman & Wick 2010, JVP 30；PBDB taxon 172152）
    'Yelmochelys':         ('', 5, 'herb', 0, '龟类', 'species'),  # 墨西哥科阿韦拉 Cerro del Pueblo 组、美国得州阿古哈组（坎潘期，PBDB 6 条记录）；动胸龟科，甲壳小、腹甲具韧带，是白垩纪少见的动胸龟类（Brinkman et al. 2016）
    'Gallolestes':         ('', 0.02, 'insect', 0, '哺乳形类', 'species'),  # 美国得州阿古哈组、墨西哥（坎潘期，PBDB 2 条记录）；鼩兽科（Zhelestidae），仅知臼齿，是白垩纪晚期北美少见的基干真兽类（PBDB taxon 90832）
    'Paleomolops':         ('', 0.02, 'insect', 0, '哺乳形类', 'species'),  # 美国得州阿古哈组（坎潘期，PBDB 1 条记录）；早期真兽类，仅知零散颊齿；样本极少，系统位置未定（PBDB taxon 45732）
    'Catactegenys':        ('', 0.1, 'carn', 0, '有鳞类', 'species'),  # 美国得州阿古哈组（坎潘晚期）；夜蜥科（Xantusiidae），**可能是现代沙漠夜蜥的直接祖先**；颌骨粗壮、牙齿重度磨蚀，推断能咬碎硬壳，取食阿古哈组常见的硬壳软体动物；体型大于所有已知夜蜥类（Nydam et al. 2013, JVP 33）
    'Basilemys':           ('皇室龟', 200, 'herb', 0, '龟类', 'species'),  # 北美西部（坎潘—马斯特里赫特，PBDB 128 条记录，100.5–66 Ma）；南雄龟科，**陆生型大龟**，甲壳厚重带深雕纹、四肢粗壮具爪，是白垩纪北美最大的陆龟之一；在阿古哈、柯特兰、兰斯、弗鲁特兰各组均常见（Hay 1908；PBDB taxon 37632）
    'Meniscoessus':        ('', 1, 'herb', 0, '哺乳形类', 'species'),  # 北美（桑托期—马斯特里赫特，PBDB 165 条记录，85.7–66 Ma）；多瘤齿兽类，臼齿多列齿尖、可研磨，占据现代啮齿类的生态位；是 Judithian/Edmontonian/Lancian 三个北美陆相阶的标准化石（Cope 1882；PBDB taxon 39797）
    'Cimexomys':           ('间异兽', 0.05, 'omni', 0, '哺乳形类', 'species'),  # 北美（桑托期—古新世，PBDB 56 条记录，85.7–63.4 Ma）；多瘤齿兽类，臼齿齿尖少而钝，体型仅数十克；属名 Cimex（臭虫）+ mys（鼠）（Archibald 1982；PBDB taxon 39735）
    'Cimolodon':           ('白垩齿兽', 0.1, 'herb', 0, '哺乳形类', 'species'),  # 北美（阿尔布—马斯特里赫特，PBDB 133 条记录，106.3–60.9 Ma）；多瘤齿兽类，上臼齿齿式 4:5，齿尖排列成两列；是白垩纪北美分布最广的多瘤齿兽之一（Marsh 1889；PBDB taxon 39793）
    'Mesodma':             ('', 0.03, 'omni', 0, '哺乳形类', 'species'),  # 北美（桑托期—古新世，PBDB 254 条记录，100.5–57.5 Ma）；多瘤齿兽类，**记录数在白垩纪哺乳类中最多**，体型约 30 g；最早的确定记录来自犹他 Straight Cliffs 组（Eaton 2006；PBDB taxon 39801）
    'Compsemys':           ('', 5, 'herb', 0, '龟类', 'species'),  # 北美（坎潘—古新世，PBDB 167 条记录，85.7–56 Ma）；贝氏龟科，甲壳厚重带瘤突（PBDB taxon 37633）
    'Odaxosaurus':         ('', 0.1, 'insect', 0, '有鳞类', 'species'),  # 北美（森诺曼—始新世，PBDB 65 条记录，93.9–37 Ma）；蛇蜥科（Anguidae），皮骨板发达、体形细长，是该科在白垩纪的代表（Gilmore 1928；PBDB taxon 38095）
    'Scapherpeton':        ('', 0.2, 'insect', 0, '两栖类', 'species'),  # 北美（康尼亚克—古新世，PBDB 171 条记录，89.8–57.5 Ma）； scapherpetontid 科，头骨扁平、下颌具特殊关节，水生型蝾螈；地狱溪组最常见的两栖类之一（Cope 1876；PBDB taxon 37153）
    'Aspideretoides':      ('', 15, 'carn', 0, '龟类', 'species'),  # 北美（坎潘—始新世，PBDB 48 条记录，83.6–56 Ma）；鳖科，背甲退化失去骨板、边缘柔软，水生伏击型；由 Trionyx/Aspideretes 分出（Gardner et al. 1995；PBDB taxon 67343）
    'Neurankylus':         ('', 20, 'herb', 0, '龟类', 'species'),  # 北美（阿尔布—古新世，PBDB 70 条记录，89.8–60.9 Ma）；贝氏龟科，甲壳具明显中棱、颈盾区构造原始，曾被单列为一科（Neurankylidae）（Lambe 1902；PBDB taxon 37636）
    'Leptochamops':        ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 北美（康尼亚克—马斯特里赫特，PBDB 43 条记录，89.8–66 Ma）；Chamopsiidae 科，颌骨细弱、齿列密集，是白垩纪晚期北美最常见的小蜥之一（PBDB taxon 38196）
    'Cimolomys':           ('白垩兽', 0.1, 'herb', 0, '哺乳形类', 'species'),  # 北美（桑托期—马斯特里赫特，PBDB 93 条记录，85.7–66 Ma）；多瘤齿兽类，属名希腊语意为「白垩鼠」；Cimolomyidae 科的模式属（Marsh 1889；PBDB taxon 39798）
    'Turgidodon':          ('', 0.03, 'omni', 0, '哺乳形类', 'species'),  # 北美西部（坎潘—马斯特里赫特，PBDB 66 条记录，83.6–66 Ma）；后兽类，原被归入 Alphadon，1990 年独立成属；臼齿粗壮（种名 praesagus 意为「预兆的」）（Cifelli 1990；PBDB taxon 39907）
    'Chamops':             ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 北美（桑托期—始新世，PBDB 33 条记录，93.9–56 Ma）；多楔齿蜥类，吻部较其他多楔齿蜥短钝；曾被认为与鞭尾蜥近缘，现多认为接近鬣蜥类（Marsh 1892；PBDB taxon 38147）
    'Parasaniwa':          ('副萨尼瓦蜥', 0.05, 'insect', 0, '有鳞类', 'species'),  # 美国西部（坎潘—马斯特里赫特，PBDB 28 条记录，83.6–66 Ma）；巨蜥型小蜥，颌骨细长、齿尖后弯（Gilmore 1928；PBDB taxon 38193）
    'Denazinemys':         ('', 10, 'herb', 0, '龟类', 'species'),  # 美国西南部（坎潘—马斯特里赫特，PBDB 78 条记录，83.6–66 Ma）；贝氏龟科，甲壳带结节状雕纹（种名 nodosa 即「多节的」）；原归入 Baena，2006 年独立（Lucas & Sullivan 2006；PBDB taxon 94331）
    'Thescelus':           ('', 10, 'herb', 0, '龟类', 'species'),  # 美国西部（坎潘—马斯特里赫特，PBDB 13 条记录，83.6–66 Ma）；贝氏龟科，甲壳低平（PBDB taxon 37641）
    'Helopanoplia':        ('', 15, 'carn', 0, '龟类', 'species'),  # 北美（坎潘—马斯特里赫特，PBDB 70 条记录，83.6–66 Ma）；鳖科，背甲退化，水生（PBDB taxon 67345）
    'Essonodon':           ('', 1.2, 'herb', 0, '哺乳形类', 'species'),  # 北美（坎潘晚期—马斯特里赫特，PBDB 23 条记录，83.6–66 Ma）；多瘤齿兽类，**体重约 1.18 kg，是白垩纪较大的多瘤齿兽**；地狱溪、弗鲁特兰、Frenchman 组均有（Simpson 1927；Williamson et al. 2016 估重；PBDB taxon 39840）
    'Cimolestes':          ('白垩掠兽', 0.05, 'insect', 0, '哺乳形类', 'species'),  # 北美（坎潘晚期—古新世，PBDB 43 条记录，83.6–56 Ma）；真兽类，齿列完整、适于食虫；**一具完整骨架显示它是树栖的敏捷捕食者——长趾可抓握枝条、尾部具缠绕性且长度超过体长两倍，尾椎数为已知哺乳类之最**（Marsh 1889；Grande 2013；PBDB taxon 40221）

    # ── R09 第五批：柯特兰/双药/兰斯的大型物种（2026-11-15）──────────
    'Ahshislepelta':       ('史色甲龙', 500, 'herb', 0, '甲龙类', 'species'),  # 美国新墨西哥柯特兰组 Hunter Wash 段（74.5 Ma）；甲龙科，正模为不完整的头后骨架，肱骨尺寸介于 Eopincosaurus 与 Talarurus 之间，是小型甲龙类（Burns & Sullivan 2011）
    'Ahshislesaurus':      ('', 3000, 'herb', 1, '鸟脚类', 'species'),  # 美国新墨西哥柯特兰组 Hunter Wash 段（约 75 Ma）；鸭嘴龙科栉龙亚科，**2025 年新属**——1916 年采集的标本争了百年才定名；下颌前部异常深，是鸭嘴龙类中独有特征（Dalman et al. 2025）
    'Anasazisaurus':       ('阿纳萨齐龙', 3000, 'herb', 1, '鸟脚类', 'species'),  # 美国新墨西哥柯特兰组 Farmington 段（约 74 Ma）；鸭嘴龙科栉龙亚科，仅知部分头骨；鼻骨短脊位于两眼之间上方；长期与 Kritosaurus 纠缠（Hunt & Lucas 1993）
    'Naashoibitosaurus':   ('纳秀毕吐龙', 3000, 'herb', 1, '鸟脚类', 'species'),  # 美国新墨西哥柯特兰组（约 73 Ma）；鸭嘴龙科，属名来自纳瓦霍语 naʼashǫ́ʼii bitooh「蜥蜴溪」；仅知部分骨架，同样曾归入 Kritosaurus（Hunt & Lucas 1993）
    'Navajoceratops':      ('纳瓦霍角龙', 3000, 'herb', 1, '角龙类', 'species'),  # 美国新墨西哥柯特兰组 Hunter Wash 段（75.0–73.4 Ma）；开角龙亚科，**在层位上正好介于 Pentaceratops 与 Anchiceratops 之间的过渡型**；正模为部分头骨（Fowler & Freedman Fowler 2020, PeerJ）
    'Terminocavus':        ('封顶角龙', 3000, 'herb', 1, '角龙类', 'species'),  # 美国新墨西哥柯特兰组（75.0–74.6 Ma）；开角龙亚科，颈盾上缘呈心形、中央凹刻极窄；与 Navajoceratops 同文描述，被认为构成一条演进序列（Fowler & Freedman Fowler 2020）
    'Nodocephalosaurus':   ('结节头龙', 1500, 'herb', 0, '甲龙类', 'species'),  # 美国新墨西哥柯特兰组 De-na-zin 段（73.5–72 Ma，PBDB 6 条记录）；甲龙科，仅知部分头骨；体长约 4.5 m、1.5 t；颅骨结节排列与蒙古 Saichania、同区的 Akainacephalus 一致——**暗示晚白垩存在亚洲—北美之间的甲龙类交流**（Sullivan 1999；Wiersma & Irmis 2018）
    'Navajodactylus':      ('纳瓦霍翼龙', 20, 'carn', 0, '翼龙类', 'species'),  # 美国新墨西哥柯特兰组、加拿大恐龙公园组（75.6–74.4 Ma）；神龙翼龙科，仅知翼骨与一枚翼指骨；**是北美西部极少数坎潘期翼龙记录之一**（Sullivan & Fowler 2011）
    'Denazinosuchus':      ('德纳兹鳄', 400, 'pisc', 0, '鳄形类', 'species'),  # 美国新墨西哥柯特兰组（84.9–70.6 Ma）；棱角鳞鳄科，吻部中等长、牙齿圆锥钝，半水生伏击型；是该科在圣胡安盆地最晚的记录（Lucas & Sullivan 2003）
    'Torosaurus':          ('牛角龙', 6000, 'herb', 1, '角龙类', 'species'),  # 北美西部（马斯特里赫特，68–66 Ma）；开角龙亚科，**头骨长 2.2–2.8 m，是陆生动物中最大的头骨之一**；颈盾有两个大型窗孔（属名「穿孔的蜥蜴」由此而来）；与 Triceratops 的关系长期争论，2022 年的骨组织学与个体发育研究支持它是独立属而非三角龙的成年个体（Marsh 1891；Sullivan et al. 2022）
    'Xenovenator':         ('异猎龙', 30, 'carn', 0, '兽脚类', 'species'),  # 美国新墨西哥柯特兰组（74–72 Ma，PBDB 3 条记录）；伤齿龙科，仅知部分上颌与齿骨；**是柯特兰组唯一的伤齿龙类**（Higgins et al. 2020）
    'Boremys':             ('', 10, 'herb', 0, '龟类', 'species'),  # 北美西部（坎潘—古新世，PBDB 4 条记录）；贝氏龟科，甲壳低平；由 Baena pulchra 分出（Lambe 1906）
    'Scabremys':           ('', 10, 'herb', 0, '龟类', 'species'),  # 美国新墨西哥柯特兰组（坎潘期，PBDB 2 条记录）；贝氏龟科，仅知甲壳碎片；无英文维基条目，年代取柯特兰组与 PBDB 阶级区间
    'Acristavus':          ('始无冠龙', 3000, 'herb', 1, '鸟脚类', 'species'),  # 美国蒙大拿双药组、犹他瓦萨奇组（约 79 Ma）；鸭嘴龙科，**头骨完全无冠**——是鸭嘴龙科最基干的成员之一，说明头冠是后来才演化出来的；同时期北美只此一属无冠（Gates et al. 2011）
    'Brontotholus':        ('', 2000, 'herb', 0, '肿头龙类', 'species'),  # 美国蒙大拿双药组（75.5–75.3 Ma，PBDB 3 条记录）；肿头龙科，**是已知体型最大的肿头龙类之一**，额顶穹隆粗壮（2023 年命名）
    'Cerasinops':          ('斗吻角龙', 20, 'herb', 0, '角龙类', 'species'),  # 美国蒙大拿双药组、加拿大奥尔德曼组（80.2–77 Ma，PBDB 3 条记录）；纤角龙科，体长约 0.9 m、20 kg；后肢比例显示已能二足奔跑，是新角龙类中的小型基干类型（Chinnery 2004；注：中文维基另作「赤角龙属」，两说并存）
    'Oohkotokia':          ('', 2000, 'herb', 0, '甲龙类', 'species'),  # 美国蒙大拿双药组（约 74 Ma，PBDB 5 条记录）；甲龙科，正模含颅骨与大量甲片；属名来自黑脚语 ooh'kotoka「石头」，指其厚重的骨甲（Penkalski 2013）
    'Prenoceratops':       ('倾角龙', 20, 'herb', 0, '角龙类', 'species'),  # 美国蒙大拿双药组、加拿大奥尔德曼组（约 74.3 Ma）；纤角龙科，体长 1.3 m、20 kg；**四足姿态但后肢仍长，是角龙类由二足向四足过渡的中间形态**（Chinnery 2004）
    'Stellasaurus':        ('星角龙', 2000, 'herb', 0, '角龙类', 'species'),  # 美国蒙大拿双药组（约 75.2 Ma）；尖角龙亚科，正模为顶骨；**被认为是 Styracosaurus—Einiosaurus—Achelousaurus—Pachyrhinosaurus 这条演进线上的过渡环节**；属名致敬 David Bowie 的《Starman》（Wilson, Ryan & Evans 2020, R Soc Open Sci）
    'Montanazhdarcho':     ('蒙大拿神翼龙', 15, 'carn', 0, '翼龙类', 'species'),  # 美国蒙大拿双药组（约 74 Ma）；神龙翼龙科，正模含部分翼骨与颈椎；**骨组织学显示它死时尚未成年，且生长速率与鸟类相近**——是早期神龙翼龙类生理学的重要证据（Padian, de Ricqlès & Horner 1995）
    'Borealosuchus':       ('', 300, 'pisc', 0, '鳄形类', 'species'),  # 北美（马斯特里赫特—始新世，70.6–47.8 Ma）；真鳄类，体长 3.2–4.5 m；由 Leidyosuchus 分出，是少数跨过 K-Pg 界线仍存活的鳄类之一（Brochu 1997；本库截到 66）
    'Stenonychosaurus':    ('细爪龙', 50, 'carn', 0, '兽脚类', 'species'),  # 加拿大艾伯塔恐龙公园组、美国兰斯组与双药组（76–66 Ma）；伤齿龙科，**脑容量相对体重在非鸟恐龙中最大之一**，前肢可对握、第二趾有大型镰爪；长期被并入 Troodon，2017 年恢复为独立属（Sternberg 1932；Evans et al. 2017）
    'Pectinodon':          ('梳齿龙', 30, 'carn', 0, '兽脚类', 'species'),  # 美国兰斯组、地狱溪组（67–66 Ma）；伤齿龙科，仅知牙齿，齿冠具细密梳状锯齿；原被归为 Troodon bakkeri（Carpenter 1982）
    'Prodiplocynodon':     ('', 100, 'pisc', 0, '鳄形类', 'species'),  # 美国怀俄明兰斯组（70–66 Ma）；真鳄超科，**是白垩纪极少数真鳄超科记录之一**；正模为一件缺下颌的头骨，1892 年采集、1941 年描述（Mook 1941）

    # ── R09 第六批：兰斯组小型脊椎（2026-11-15）──────────
    'Batodon':             ('', 0.005, 'insect', 0, '哺乳形类', 'species'),  # 美国怀俄明兰斯组、蒙大拿地狱溪组（坎潘—马斯特里赫特，PBDB 3 条记录）；鼩兽科，**是白垩纪已知最小的哺乳动物之一，体重约 5 g**，仅知牙齿（Marsh 1892；PBDB taxon 40259）
    'Clemensodon':         ('', 0.1, 'herb', 0, '哺乳形类', 'species'),  # 美国怀俄明兰斯组（马斯特里赫特）；多瘤齿兽类，正模仅几枚牙齿；原被当作 Kimbetohia campi 的一部分，1992 年据齿冠与釉质微结构独立成属（Krause 1992；PBDB taxon 39835）
    'Gypsonictops':        ('', 0.05, 'insect', 0, '哺乳形类', 'species'),  # 北美（坎潘—马斯特里赫特，PBDB 22 条记录）；Gypsonictopidae 科的模式属，**是白垩纪北美少数真兽类之一**——当时该大陆由多瘤齿兽类与后兽类主导；可能延续到古新世（Simpson 1927；PBDB taxon 40214）
    'Leptalestes':         ('纤细掠兽', 0.02, 'omni', 0, '哺乳形类', 'species'),  # 美国兰斯组与圣玛丽河组（坎潘—马斯特里赫特，PBDB 12 条记录）；后兽类，属名意为「纤细的掠食者」，体型仅约 20 g（Davis 2007；PBDB taxon 39908）
    'Nanocuris':           ('', 0.3, 'carn', 0, '哺乳形类', 'species'),  # 加拿大萨斯喀彻温、美国怀俄明兰斯组与地狱溪组（马斯特里赫特，72.1–70.6 Ma）；三角齿兽类，**是白垩纪北美最大的食肉型小兽之一**；最初被单列为一科置于真兽类，2010 年新标本证明它属三角齿兽类（Fox et al. 2007；Wilson & Riedel 2010）
    'Pediomys':            ('', 0.03, 'omni', 0, '哺乳形类', 'species'),  # 北美（坎潘—马斯特里赫特，PBDB 10 条记录）；后兽类，Pediomyidae 科的模式属，臼齿具膨大齿尖（Pediomys 意为「平原鼠」）（Marsh 1889；PBDB taxon 39917）
    'Protalphadon':        ('', 0.03, 'omni', 0, '哺乳形类', 'species'),  # 北美西部（森诺曼—马斯特里赫特，99.6–66 Ma，PBDB 3 条记录）；后兽类，原属 Alphadon，1990 年独立；臼齿三楔式（Cifelli 1990；PBDB taxon 39985）
    'Protungulatum':       ('古踝兽', 0.1, 'omni', 0, '哺乳形类', 'species'),  # 北美（马斯特里赫特—普埃尔坎，70.6–63.8 Ma）；真兽类，**长期被认为是已知最早的有胎盘类（或与其最近缘的类群）之一**；内耳形态支持它位于泛真有蹄类基部（Sloan & Van Valen 1965；Orliac 2016）
    'Allacodon':           ('', 0.05, 'herb', 0, '哺乳形类', 'species'),  # 美国怀俄明兰斯组（马斯特里赫特，PBDB 8 条记录）；多瘤齿兽类，仅知颊齿；无英文维基条目，年代取兰斯组与 PBDB 区间（PBDB taxon 39832）
    'Delphodon':           ('', 0.05, 'carn', 0, '哺乳形类', 'species'),  # 美国兰斯组（马斯特里赫特，PBDB 4 条记录）；鼩兽科，下颌细长、齿列尖锐；与 Cimolestes 近缘（PBDB taxon 40224）
    'Glasbius':            ('', 0.03, 'omni', 0, '哺乳形类', 'species'),  # 美国兰斯组、加拿大斯科拉德组（马斯特里赫特，PBDB 3 条记录）；后兽类，Glasbiidae 科的模式属，臼齿齿尖低钝（PBDB taxon 39922）
    'Nortedelphys':        ('', 0.03, 'omni', 0, '哺乳形类', 'species'),  # 美国兰斯组（马斯特里赫特，PBDB 5 条记录）；后兽类，属名意为「北方的负鼠」；无英文维基条目，年代取兰斯组与 PBDB 区间（PBDB taxon 39930）
    'Protolambda':         ('', 0.05, 'herb', 0, '哺乳形类', 'species'),  # 北美西部（坎潘—马斯特里赫特，PBDB 17 条记录）；后兽类，Pediomyidae 科，臼齿宽大适于碾磨，是兰斯组最常见的植食型后兽之一（PBDB taxon 39918）
    'Obamadon':            ('', 0.1, 'omni', 0, '有鳞类', 'species'),  # 美国蒙大拿地狱溪组、怀俄明兰斯组（马斯特里赫特，约 66 Ma）；多楔齿蜥类，**牙齿高而细、主尖与副尖间有舌侧沟**；据齿形推断取食昆虫与植物；属名致敬奥巴马，理由是其牙齿整齐（Longrich et al. 2012, PNAS）
    'Palaeosaniwa':        ('古萨尼瓦蜥', 3, 'carn', 0, '有鳞类', 'species'),  # 加拿大艾伯塔、美国兰斯组与地狱溪组（70.6–66 Ma）；巨蜥型蜥，**体长可达 1.5–2 m，是白垩纪北美最大的陆生蜥蜴**，牙齿侧扁带锯齿，捕食小脊椎动物；属名意为「古代的 Saniwa」（Gilmore 1928）
    'Paraderma':           ('副毒蜥', 0.3, 'carn', 0, '有鳞类', 'species'),  # 美国怀俄明兰斯组（马斯特里赫特，PBDB 5 条记录）；巨蜥型类（Monstersauria），与现生毒蜥近缘；1964 年归入 Parasaniwidae，1983 年改归毒蜥科（Estes 1964）
    'Socognathus':         ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 加拿大艾伯塔、美国怀俄明兰斯组（中坎潘—晚马斯特里赫特，83.5–66 Ma）；Chamopsiidae 科，颌骨细小、齿列密集（Gao & Fox 1991）
    'Meniscognathus':      ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 美国怀俄明兰斯组（马斯特里赫特，PBDB 7 条记录）；Chamopsiidae 科，下颌联合处呈半月形加厚，是本属得名依据；无英文维基条目（PBDB taxon 38214）
    'Contogenys':          ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 美国兰斯组（马斯特里赫特，PBDB 1 条记录）；Globauridae 科，该科今天只分布于非洲与南美，北美白垩纪记录说明其曾有更广的分布（PBDB taxon 38230）
    'Habrosaurus':         ('', 1, 'insect', 0, '两栖类', 'species'),  # 加拿大艾伯塔恐龙公园组、美国兰斯组（84.9–58.7 Ma，PBDB 15 条记录）；鳗螈科，**是该科已知最古老也最大的成员**，体长约 1 m；兰斯组很常见（Gilmore 1928；Gardner 2003 修订；本库截到 66）
    'Opisthotriton':       ('', 0.2, 'insect', 0, '两栖类', 'species'),  # 北美（坎潘—兰西安，84–64 Ma，PBDB 9 条记录）；Batrachosauroididae 科，水生型蝾螈，椎体双凹；兰斯组与地狱溪组常见（Auffenberg 1961；本库截到 66）
    'Prodesmodon':         ('', 0.2, 'insect', 0, '两栖类', 'species'),  # 美国兰斯组（70.6–63.3 Ma，PBDB 14 条记录）；Batrachosauroididae 科，正模为一段下颌，首次描述即来自兰斯组（Estes 1964；本库截到 66）
    'Ceramornis':          ('陶土鸟', 0.5, 'carn', 0, '鸟类', 'species'),  # 美国怀俄明兰斯组 Lull 2 地点（马斯特里赫特，约 66 Ma）；白垩翼鸟科，仅知一段近端乌喙骨；该科有时被置于鸻形目，**但马斯特里赫特期鸻形目是否已分化尚不确定**（Brodkorb 1963；Longrich 2009）
    'Cimolopteryx':        ('白垩翼鸟', 0.3, 'carn', 0, '鸟类', 'species'),  # 美国怀俄明兰斯组、加拿大 Frenchman 组（68–66 Ma）；白垩翼鸟科，仅知乌喙骨；属名意为「白垩的翼」；是白垩纪最晚期少数确证的今鸟型类之一（Marsh 1892）
    'Torotix':             ('唳鸟', 0.5, 'pisc', 0, '鸟类', 'species'),  # 美国怀俄明兰斯组（66.9–66 Ma）；今鸟型类，仅知一段肱骨；**沿西部内陆海道生活的水鸟**，但无法判断是海鸟还是淡水鸟（Brodkorb 1963）
    'Eubaena':             ('', 5, 'herb', 0, '龟类', 'species'),  # 美国兰斯组与地狱溪组（马斯特里赫特，PBDB 4 条记录）；贝氏龟科，甲壳低平、前部略窄（PBDB taxon 37645）
    'Hayemys':             ('', 5, 'herb', 0, '龟类', 'species'),  # 美国怀俄明兰斯组（马斯特里赫特，PBDB 1 条记录）；贝氏龟科，仅知甲壳；无英文维基条目（PBDB taxon 37647）
    'Stygiochelys':        ('', 5, 'herb', 0, '龟类', 'species'),  # 美国兰斯组（马斯特里赫特，PBDB 2 条记录）；贝氏龟科；属名意为「冥河的龟」；无英文维基条目（PBDB taxon 37650）

    # ── 圣胡安盆地弗鲁特兰组（晚坎潘，75.5–74.5 Ma）──────────────
    # 该组与上覆柯特兰组共享 Hunter Wash 地方动物群，前几轮已把大头补完，
    # 这一批只剩 5 个被漏掉的属：一个巨型角龙、一只鳖、一条蛇、两种牙形属。
    'Titanoceratops':      ('泰坦角龙', 6500, 'herb', 1, '角龙类', 'species'),  # 美国新墨西哥弗鲁特兰组上段或柯特兰组下段（74.5–73.7 Ma）；正模 OMNH 10165，**头骨复原后 2.65 m，是陆生动物最长头骨之一**；股骨 108 cm、额角 105 cm，体重估 6.5 t，为当时北美最大动物（Longrich 2011, Cretaceous Research）
    'Gilmoremys':          ('', 10, 'carn', 0, '龟类', 'species'),  # 美国新墨西哥弗鲁特兰组（G. gettyspherensis，75.5–74.5 Ma）与兰斯组/地狱溪组（G. lancensis，马斯特里赫特）；Plastomeninae 亚科，甲壳扁薄、吻端有软甲边缘；肉食性鳖类，捕食鱼与无脊椎动物（Joyce & Lyson 2011；Joyce, Lyson & Sertich 2018）
    'Paronychodon':        ('近爪牙龙', 10, 'carn', 0, '兽脚类', 'analog'),  # 北美西部（坎潘—马斯特里赫特，75–66 Ma）；模式种 P. lacustris 的牙齿长约 1 cm、无锯齿、横切面 D 形；分类长期不定，现多按伤齿龙科或恐爪龙类处理；体重按同等齿列的小型驰龙类现生类比（Cope 1876；Currie, Rigby & Sloan 1990）
    'Richardoestesia':     ('理查德伊斯特斯龙', 20, 'carn', 0, '兽脚类', 'clade'),  # 加拿大艾伯塔恐龙公园组、美国兰斯组与地狱溪组（76.5–66 Ma）；模式种 R. gilmorei 的正模是一对 193 mm 长的细长下颌；**牙齿锯齿密度 5–6 个/mm 是该属的鉴别特征**；有研究据其多见于海相地点推测为似鹭的鱼类食者（Currie, Rigby & Sloan 1990；Larson & Currie 2013）
    'Coniophis':           ('过渡性蛇', 0.06, 'carn', 0, '蛇类', 'analog'),  # 北美西部（土伦—普里阿邦，94–34 Ma，本库截到 66）；**蛇类起源的关键过渡型**：头骨吻部不能动、躯干已具蛇形，脊椎形态指示穴居；弗鲁特兰组的 C. cosgriffi 体长约 0.6 m，取食软体小型猎物（Marsh 1892；Armstrong-Ziegler 1978；Longrich, Bhullar & Gauthier 2012）

    # ── 圣胡安盆地补遗第七批（柯特兰组 + 奥霍阿拉莫组 Naashoibito 段）──
    'Bistius':             ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 美国新墨西哥柯特兰组 Hunter Wash 段（晚坎潘，约 75–73 Ma）；后兽类，Clemens & Lillegraven 1986 把它列为「既不像后兽也不像真兽」的进步兽类之一，仅知牙齿；体重按现生 20 g 级负鼠类比
    'Chedighaii':          ('', 25, 'carn', 0, '龟类', 'clade'),  # 美国新墨西哥柯特兰组 Hunter Wash 段（正模 KUVP 14765 为近乎完整的头骨）、墨西哥 Cerro del Pueblo 组、北卡罗来纳 Tar Heel 组；Bothremydidae 侧颈龟，**头骨腭面宽大，属碾碎型取食者**，吃软体动物与甲壳类；属名来自纳瓦霍语 ch'ééh digháhii「龟」（Gaffney, Tong & Meylan 2006）
    'Kimbetohia':          ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 美国新墨西哥柯特兰组至古新世纳西米恩托组（坎潘末—普埃尔坎）；Ptilodontidae 多瘤齿兽，臼齿宽大适于碾磨，与 Clemensodon 近缘（Simpson 1936；Krause 1992）
    'Hoplochelys':         ('', 2, 'omni', 0, '龟类', 'clade'),  # 美国新墨西哥柯特兰组与奥霍阿拉莫组、得州阿古哈组、墨西哥 Cerro del Pueblo 组，延至古新世 North Horn 组；**动胸龟总科（Kinosternoidea）的早期成员**，是现生泥龟—动胸龟支系的近亲（Knauss et al. 2010）
    'Dineobellator':       ('纳瓦霍战龙', 30, 'carn', 0, '兽脚类', 'species'),  # 美国新墨西哥奥霍阿拉莫组 Naashoibito 段（马斯特里赫特，约 70–66 Ma）；驰龙科真驰龙类，**尺骨有羽茎瘤、第二趾镰爪带未愈合凿痕**；体长 2.5–3 m、估重 25–40 kg（Jasinski, Sullivan & Dodson 2020；Jasinski et al. 2022 骨学复核给出本属自己的估值，故记 species）
    'Peneteius':           ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 美国新墨西哥奥霍阿拉莫组、犹他开帕罗维茨组、得州阿古哈组、蒙大拿地狱溪组（坎潘—马斯特里赫特）；白齿蜥类（Teiidae），仅知颌骨与牙齿，齿形适于食虫（Estes 1969；PBDB 12 条记录）

    # ── 恐龙公园组（Belly River 群上部，晚坎潘 76.5–75 Ma）──────────
    'Cryodrakon':          ('', 200, 'carn', 0, '翼龙类', 'clade'),  # 加拿大艾伯塔恐龙公园组（76.7–74.3 Ma）；神龙翼龙科，**翼展约 10 m，是已知最大的飞行动物之一**；1972 年起被误归为 Quetzalcoatlus，2019 年据一节 40 cm 的颈椎与肱骨独立成属（Hone, Habib & Therrien 2019）
    'Vagaceratops':        ('', 1800, 'herb', 1, '角龙类', 'clade'),  # 恐龙公园组上段（约 76 Ma）；开角龙亚科，**颈盾上缘有 10 个以上小角突、鼻角极短**；原为 Chasmosaurus irvinensis，2010 年独立（Sampson et al. 2010）
    'Dyoplosaurus':        ('', 1500, 'herb', 0, '甲龙类', 'clade'),  # 恐龙公园组（约 76.5–75 Ma）；甲龙亚科，**尾锤由两块大骨板包住、坐骨有独特突起**；1924 年命名后一度并入 Euoplocephalus，2009 年恢复（Arbour, Burns & Sissons 2009）
    'Platypelta':          ('', 1200, 'herb', 0, '甲龙类', 'clade'),  # 恐龙公园组（77.5–76.5 Ma）；甲龙亚科，颅骨与甲片组合区别于 Euoplocephalus，2018 年据 AMNH 5337 等标本独立（Penkalski 2018）
    'Unescoceratops':      ('', 60, 'herb', 0, '角龙类', 'clade'),  # 恐龙公园组（76.5–75 Ma）；**已知最小的角龙类之一**，仅知部分齿骨，牙齿结构介于 Leptoceratops 与 Cerasinops 之间（Ryan et al. 2012）
    'Foraminacephale':     ('', 12, 'herb', 0, '肿头龙类', 'clade'),  # 恐龙公园组与奥尔德曼组（77–73 Ma）；**颅顶穹隆布满孔洞**，属名即「孔头」；原归 Stegoceras/Prenocephale，2016 年独立（Schott & Evans 2016）
    'Latenivenatrix':      ('', 50, 'carn', 0, '兽脚类', 'clade'),  # 恐龙公园组（约 75.5 Ma）；**已知最大的伤齿龙类之一**，体长约 3 m，正模是一具部分头后骨架（van der Reest & Currie 2017）
    'Hesperonychus':       ('', 1.5, 'carn', 0, '兽脚类', 'clade'),  # 恐龙公园组（76.5–75 Ma）；小盗龙类，**北美已知最小的非鸟恐龙**，仅知一具骨盆，体重估 1–2 kg（Longrich & Currie 2009）
    'Chirostenotes':       ('纤手龙', 50, 'omni', 0, '兽脚类', 'clade'),  # 恐龙公园组（76.5–75 Ma）；近颌龙科，体长约 2.9 m、估重 50 kg；**正模只是一双手**，脚、颌、骨盆分别被命名过，1988 年才合并（Gilmore 1924；Sues 1997）
    'Caenagnathus':        ('近颌龙', 100, 'omni', 0, '兽脚类', 'clade'),  # 恐龙公园组（约 75.5 Ma）；近颌龙科的模式属，**正模是一块无齿下颌，1940 年曾被当成鸟**；与 Chirostenotes 长期纠缠（Sternberg 1940）
    'Citipes':             ('', 5, 'omni', 0, '兽脚类', 'clade'),  # 恐龙公园组（76.9–75.8 Ma）；小型近颌龙科，正模先后被归入 Ornithomimus、Macrophalangia、Elmisaurus、Chirostenotes、Leptorhynchos，2020 年独立（Funston 2020）
    'Axestemys':           ('', 30, 'omni', 0, '龟类', 'clade'),  # 北美西部（坎潘—始新世，本库截到 66）；大型鳖科，**A. byssina 全长可达 2 m，比任何现生鳖都大**；甲壳无盾片、边缘为革质（Hay 1899；Vitek 2012）
    'Judithemys':          ('', 5, 'omni', 0, '龟类', 'clade'),  # 加拿大艾伯塔恐龙公园组（77–75.5 Ma）；大贝氏龟类（Macrobaenidae），甲壳低平（Parham & Hutchison 2003）
    'Plesiobaena':         ('', 2, 'omni', 0, '龟类', 'clade'),  # Belly River 群（坎潘）；贝氏龟科，甲壳小而圆，是恐龙公园组最常见的龟之一（Lambe 1902）
    'Lophochelys':         ('', 3, 'omni', 0, '龟类', 'clade'),  # 恐龙公园组（坎潘）；贝氏龟科，仅知甲壳碎片（PBDB 2 条记录）
    'Eodelphis':           ('', 0.6, 'carn', 0, '哺乳形类', 'clade'),  # 恐龙公园组与朱迪思河组（坎潘，约 78–75 Ma）；袋犬科（Stagodontidae），**牙齿粗壮适于咬碎，可能是半水生捕食者**；体重约 0.6 kg，是当时最大的哺乳动物之一（Matthew 1916）
    'Paranyctoides':       ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 恐龙公园组（桑托期—坎潘期）；早期真兽类，仅知牙齿与下颌，臼齿三尖并排（Fox 1979）
    'Palintropus':         ('', 0.15, 'carn', 0, '鸟类', 'analog'),  # 恐龙公园组与兰斯组（76.5–66 Ma）；今鸟型类，仅知乌喙骨；模式种 P. retusus 原被当成 Cimolopteryx（Brodkorb 1970）
    'Gerontoseps':         ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 恐龙公园组（坎潘）；小型的带蛇类（Natricidae? 见原文），仅知颌骨（2020 年代微体化石修订，PBDB 记录）
    'Glyptogenys':         ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 恐龙公园组（坎潘）；小型石龙子型蜥，仅知颌骨（PBDB 记录）
    'Orthrioscincus':      ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 恐龙公园组（坎潘）；石龙子型蜥，仅知颌骨与皮骨（PBDB 记录）
    'Sphenosiagon':        ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 恐龙公园组（坎潘）；楔齿蜥类，仅知颌骨（PBDB 记录）
    'Hensonbatrachus':     ('', 0.05, 'insect', 0, '两栖类', 'analog'),  # 恐龙公园组（坎潘）；无尾类，仅知髂骨（PBDB 记录）
    'Tyrrellbatrachus':    ('', 0.05, 'insect', 0, '两栖类', 'analog'),  # 恐龙公园组（坎潘）；无尾类，仅知髂骨（PBDB 记录）
    'Lisserpeton':         ('', 0.2, 'insect', 0, '两栖类', 'analog'),  # 恐龙公园组与兰斯组（坎潘—马斯特里赫特）；蝾螈，椎体双凹，水生（PBDB 记录）

    # ── 朱迪思河组（蒙大拿，中坎潘 78–76 Ma）──────────────────────
    'Judiceratops':        ('', 1200, 'herb', 0, '角龙类', 'clade'),  # 蒙大拿朱迪思河组（78–77.5 Ma）；**已知最古老的开角龙亚科**，颈盾后缘有大型三角状突起，正模为部分头骨与颈盾（Longrich 2013）
    'Aquiladelphis':       ('', 0.02, 'omni', 0, '哺乳形类', 'analog'),  # 蒙大拿朱迪思河组、加拿大 Milk River 组、犹他 Wahweap 组（桑托—坎潘）；后兽类，仅知牙齿与颌骨（Fox 1971）
    'Filikomys':           ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 朱迪思河组、奥尔德曼组、双药组（坎潘，约 78–74 Ma）；多瘤齿兽，**2020 年据幼体集中出土推断有群居育幼行为**（Weaver et al. 2020）
    'Ectocentrocristus':   ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙大拿朱迪思河组（坎潘）；白齿蜥类，仅知颌骨与牙齿（Fox 1981）
    'Falepetrus':          ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 朱迪思河组与 Mesaverde 组（坎潘）；小型兽类，仅知牙齿（Cifelli 1990）
    'Nezpercius':          ('', 0.05, 'insect', 0, '两栖类', 'analog'),  # 朱迪思河组与 Wahweap 组（坎潘）；无尾类，仅知髂骨（Blob et al. 2001）
    'Labrodioctes':        ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙大拿朱迪思河组（坎潘）；石龙子型蜥，仅知颌骨（Gao & Fox 1991）

    # ── 开帕罗维茨组（犹他，晚坎潘 76–74 Ma）──────────────────────
    'Hutchemys':           ('', 15, 'omni', 0, '龟类', 'clade'),  # 犹他开帕罗维茨组至古新世 Fort Union 组（坎潘—古新世）；Plastomeninae 鳖类，**甲壳后缘有独特的锯齿状突起**，与 Gilmoremys 近缘（Joyce et al. 2009）
    'Palaeoscincosaurus':  ('', 800, 'herb', 0, '甲龙类', 'clade'),  # 犹他开帕罗维茨组与科罗拉多 Denver 组（坎潘—古新世）；结节龙科，仅知牙齿与部分甲片，**是少数跨过 K-Pg 的甲龙类之一**（Kirkland et al. 1997）
    'Avitotherium':        ('', 0.02, 'omni', 0, '哺乳形类', 'analog'),  # 犹他开帕罗维茨组（坎潘）；后兽类，仅知牙齿（Cifelli 1990）
    'Bothriagenys':        ('', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 犹他雪松山组—开帕罗维茨组、得州阿古哈组（阿尔布—坎潘）；多瘤齿兽（Eaton 2006）
    'Iqualadelphis':       ('', 0.02, 'omni', 0, '哺乳形类', 'analog'),  # 加拿大 Milk River 组至犹他开帕罗维茨组（桑托—坎潘）；后兽类（Fox 1987）
    'Symmetrodontoides':   ('', 0.01, 'insect', 0, '哺乳形类', 'analog'),  # 犹他 Straight Cliffs—开帕罗维茨组（土伦—坎潘）；**对称齿兽类**，臼齿三尖呈对称三角（Fox 1976）
    'Theatonius':          ('', 0.05, 'insect', 0, '两栖类', 'analog'),  # 犹他开帕罗维茨组至兰斯组（坎潘—马斯特里赫特）；无尾类，仅知髂骨（Fox 1976）
    'Tripennaculus':       ('', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 犹他开帕罗维茨组与加拿大 Frenchman 组（坎潘—马斯特里赫特）；多瘤齿兽（Eaton 2006）

    # ── 多库姆群（得州—新墨西哥，晚三叠 228–208 Ma）──────────────────
    # 与钦利组同时代、不同盆地：钦利在科罗拉多高原，多库姆在得州—新墨西哥
    # 的南侧裂谷带。两者约六成属重叠，但下面这 16 个基本只见于多库姆。
    'Trilophosaurus':      ('三棱龙', 40, 'herb', 0, '主龙形类', 'species'),  # 得州多库姆群（卡尼—诺利，属级 237–208.5，本库起于 228）；三棱龙科，**颌骨短高、牙齿愈合成横脊状的叶状齿板**，体长可达 2.5 m，是晚三叠世少数专性植食的基干主龙形类（Case 1928；Sues 1999）
    'Shuvosaurus':         ('苏牟龙', 20, 'omni', 0, '劳氏鳄类', 'species'),  # 得州库珀峡谷组（诺利期，约 220–212）；**无齿、具角质喙、两足行走的波波龙类**，外形酷似似鸟龙，长期被当成恐龙，伪鳄类亲缘直到 Effigia 出土才确认（Chatterjee 1993；Nesbitt 2007）
    'Dromomeron':          ('股奔蜥', 1, 'insect', 0, '恐龙形类', 'species'),  # 新墨西哥与得州钦利/多库姆群（220–211.9）；**兔蜥科**，股骨长约 15 cm、全身体长 0.8 m；与最早的恐龙同层共存，说明恐龙并未立即取代其他恐龙形类（Irmis et al. 2007；Nesbitt et al. 2009）
    'Lucianovenator':      ('', 25, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷圣胡安克夫拉达德尔巴罗组；**腔骨龙科**，2017 年命名；南美少数三叠纪兽脚类之一
    'Sphenotitan':         ('', 1, 'herb', 0, '喙头类', 'clade'),  # 阿根廷圣胡安克夫拉达德尔巴罗组；**楔齿蜥类**，2013 年命名；体型最大的三叠纪楔齿蜥，齿列适应植食（opisthodont 型）
    'Technosaurus':        ('科技龙', 5, 'omni', 0, '恐龙形类', 'species'),  # 得州库珀峡谷组（约 210）；**命名时是个嵌合体**（前颌骨与齿骨来自不同动物），现多归西里龙科恐龙形类；体长约 1 m，牙齿粗短、可能兼食植物与小型动物（Chatterjee 1984；Nesbitt et al. 2007）
    'Calyptosuchus':       ('', 150, 'herb', 0, '坚蜥类', 'species'),  # 得州多库姆群（诺利中期，约 219）；坚蜥类，**背脊两列皮内成骨、吻端似猪**，用于拱掘植物根茎；原名 Stagonolepis wellesi，2018 年重描述后独立（Long & Ballew 1985；Parker 2018）
    'Garzapelta':          ('', 150, 'herb', 0, '坚蜥类', 'species'),  # 得州库珀峡谷组（诺利期）；2024 年据成套皮内成骨命名，**侧板形态介于副型坚蜥类与链鳄亚科之间**，系统位置随所用骨板部位而变——把坚蜥类骨板的趋同演化问题挑明了（Reyes, Martz & Small 2024）
    'Apachesaurus':        ('', 40, 'carn', 0, '两栖类', 'species'),  # 亚利桑那—得州钦利/多库姆群（诺利期）；**变头螈科**，颅长仅 10–15 cm，是钦利—多库姆动物群里最常见的两栖类，半水生、取食小鱼与水生无脊椎动物（Hunt 1993）
    'Paleorhinus':         ('古吠龙', 120, 'carn', 0, '植龙类', 'species'),  # 怀俄明与得州（221.5–205.6）；**基干植龙类**，体长约 2.5 m，吻端无特化，靠"缺少衍征"来识别，分类史极其纠缠（Williston 1904；Stocker & Butler 2013）
    'Wannia':              ('', 100, 'carn', 0, '植龙类', 'species'),  # 得州（晚卡尼—早诺利，230–220）；**已知最基干的植龙类**，仅一具标本；原为 Paleorhinus scurriensis，2013 年据五个自近裔独立成属（Langston 1949；Stocker 2013）
    'Libognathus':         ('', 0.5, 'herb', 0, '副爬行类', 'species'),  # 得州库珀峡谷组 Post Quarry（诺利期）；**前棱蜥类**，美国西南首次确证的该类群；仅知颌骨，牙列具替换功能（Small 1997）
    'Argodicynodon':       ('迅二齿兽', 250, 'herb', 0, '二齿兽类', 'species'),  # 得州 Tecovas 组 Boren 采石场（诺利期）；**钉齿兽科**，颅长 33 cm、估全长约 2 m；与 Placerias 近缘，但矢状嵴高而窄、具细长外露獠牙（Mueller et al. 2023）
    'Adelobasileus':       ('', 0.01, 'insect', 0, '兽孔类', 'species'),  # 得州 Tecovas 组（卡尼期，225–220）；**哺乳形类的近亲**，仅知部分头骨；耳蜗管已具哺乳动物式形态，是犬齿兽类向哺乳形类过渡的关键一环（Lucas & Hunt 1990）
    'Caseosaurus':         ('凯斯龙', 20, 'carn', 0, '恐龙形类', 'species'),  # 得州 Tecovas 组（221.5–212）；**基干蜥臀类**，仅知髂骨；体长约 2 m、两足行走的轻巧捕食者，与 Chindesaurus 的关系长期争议（Hunt et al. 1998）
    'Spinosuchus':         ('棘鳄龙', 30, 'herb', 0, '主龙形类', 'species'),  # 得州多库姆群（卡尼—诺利，属级 237–208.5，本库起于 228）；**三棱龙科**，仅知一列椎骨；分类史从虚骨龙类到劳氏鳄类来回搬，现归三棱龙科（von Huene 1932；Spielmann et al. 2009）
    'Sierritasuchus':      ('', 100, 'herb', 0, '坚蜥类', 'species'),  # 得州 Tecovas 组（晚三叠）；**链鳄亚科坚蜥类**，侧板具前缘带锯齿的弯棘；正模是亚成体，1939 年出土后被归入 Desmatosuchus，2008 年独立（Parker et al. 2008）
    'Tecovasaurus':        ('特科瓦斯龙', 5, 'herb', 0, '主龙形类', 'analog'),  # 得州 Tecovas 组（221.5–212）；仅知牙齿，先后被归为基干鸟臀类、主龙形类、甚至横齿兽类犬齿兽，现视为归属不明的羊膜动物（Hunt & Lucas 1994；Kammerer et al. 2012）

    # ── 卡延塔组扩容（亚利桑那，早侏罗 197–183 Ma）────────────────────
    # 原单元只有 11 属（大头：Dilophosaurus / Sarahsaurus / Scutellosaurus）；
    # 这次补的是同一批 quarry 出土的「小东西」——鳄形类 3、兽类 2、
    # 喙头类 1、两栖类 1、翼龙 1，以及被长期归入 Syntarsus 的腔骨龙类。
    'Calsoyasuchus':       ('卡索亚鳄', 20, 'carn', 0, '鳄形类', 'clade'),  # 亚利桑那卡延塔组（辛涅缪尔—普林斯巴赫，约 196.5）；**仅一具不完整头骨，却是当时最衍生的鳄形类之一**：鼻骨与额骨沿中线有深沟，2002 年据此独立成属，系统位置在胶鳄科基部与更基干位置之间来回摆（Tykoski et al. 2002）
    'Eopneumatosuchus':    ('始气腔鳄', 15, 'carn', 0, '鳄形类', 'clade'),  # 卡延塔组两处产地（辛涅缪尔期）；基干鳄形类，**眶后区有极度膨大的气腔**，属名即「曙气腔鳄」；标本碎，长期只作系统发育矩阵里的一个末端（Crompton & Smith 1980）
    'Kayentasuchus':       ('卡延塔鳄', 5, 'carn', 0, '鳄形类', 'clade'),  # 卡延塔组东北部（辛涅缪尔—普林斯巴赫）；**楔形鳄类**，仅一具骨架，四肢仍近直立、无真鳄式的跗骨关节，说明「鳄形类」在早侏罗还全是陆生轻巧的小型捕食者（Clark & Sues 2002）
    'Dinnebitodon':        ('丁尼齿兽', 2, 'herb', 0, '三列齿兽类', 'clade'),  # 卡延塔组（约 189）；三列齿兽，与同组的 Kayentatherium 极近缘，**靠颊齿的齿尖排布区分**：横脊更少、齿带更弱；这类动物是侏罗纪的「大型啮齿类」生态位（Sues 1986）
    'Dinnetherium':        ('丁尼兽', 0.05, 'insect', 0, '哺乳形类', 'analog'),  # 卡延塔组 Gold Spring 采石场 1（辛涅缪尔期）；哺乳形类，正模是一件右下颌（MNA V3221），2011 年据其独特性建立了单型的丁尼兽科与丁尼兽目（Jenkins, Crompton & Downs 1983；Averianov 2011）
    'Navajosphenodon':     ('', 0.5, 'insect', 0, '喙头类', 'analog'),  # 卡延塔组（辛涅缪尔—普林斯巴赫）；**颅骨与骨架完整articulated**，具完整的下颞弓，与现生楔齿蜥同属楔齿蜥亚科，是最古老的该类群之一；CT 重建显示其颅骨形态在 1.9 亿年间几乎没变（Simões, Kinney-Broderick & Pierce 2022）
    'Prosalirus':          ('原螈', 0.05, 'insect', 0, '两栖类', 'analog'),  # 卡延塔组（195.2–182.7）；**已知最早具备完整跳跃机制的蛙**：髂骨 elongated、荐前椎仅 8 枚、胫腓骨愈合，1995 年据此命名（Shubin & Jenkins 1995）
    'Rhamphinion':         ('喙颈龙', 0.3, 'carn', 0, '翼龙类', 'analog'),  # 卡延塔组（辛涅缪尔—普林斯巴赫中期）；**北美西部最早的翼龙**，仅知后枕部与下颌碎片；归双型齿翼龙科（Padian 1984）
    'Megapnosaurus':       ('合跖龙', 13, 'carn', 0, '兽脚类', 'species'),  # 非洲与北美（199–183）；腔骨龙科，体长可达 2.2 m、重约 13 kg。北美的是 M. kayentakatae（卡延塔组与莫伊纳夫组），原名 Syntarsus kayentakatae——Syntarsus 一名被甲虫占用后于 2001 年改现名（Raath 1969；Ivie et al. 2001；McDavid & Bugos 2022）

    # ── 钦利组补缺（亚利桑那—新墨西哥—科罗拉多，晚三叠 228–202 Ma）──────
    # 上一轮只补了多库姆群；钦利组自己有 70 个 PBDB 属没入库，这里补 26 个。
    'Daemonosaurus':       ('邪灵龙', 15, 'carn', 0, '兽脚类', 'clade'),  # 新墨西哥 Ghost Ranch 钦利组最上部（瑞替期）；**短头、前颌骨带獠牙状巨齿的基干兽脚类**，保留新兽脚类的原始特征，说明三叠纪末仍有基干谱系与新兽脚类共存（Sues et al. 2011；Nesbitt & Sues 2020）
    'Effigia':             ('灵鳄', 20, 'omni', 0, '波波龙类', 'clade'),  # 新墨西哥 Ghost Ranch（瑞替期）；**无齿、具喙、两足、长颈的波波龙类**，外形与似鸟龙类几乎无法区分，是「鳄系与恐龙趋同」的经典案例；正模在 AMNH 阁楼里躺了 60 年才被认出（Nesbitt & Norell 2006）
    'Tawa':                ('太阳神龙', 15, 'carn', 0, '兽脚类', 'clade'),  # 新墨西哥 Ghost Ranch Hayden 采石场（约 215）；**基干兽脚类**，保存了完整的颅后骨架与多具个体；它的出现与 Coelophysis、Herrerasaurus 的近缘类同层，支持「恐龙起源于冈瓦纳、随后全球辐射」（Nesbitt et al. 2009）
    'Vivaron':             ('', 250, 'carn', 0, '劳氏鳄类', 'clade'),  # 新墨西哥钦利组（诺利中期约 212）；**美国西南已知第二种劳氏鳄类**，仅一块右上颌骨（正模）；它的存在说明晚三叠世泛大陆上同类劳氏鳄的分布远比动物群差异所显示的要广（Lessner et al. 2016）
    'Eucoelophysis':       ('真腔骨龙', 5, 'omni', 0, '恐龙形类', 'clade'),  # 新墨西哥钦利组（诺利中期约 212）；**西里龙科**，命名时被当成腔骨龙类，2007 年起归到 Silesaurus 的近缘；它是「恐龙形类在晚三叠已有植食/杂食分支」的证据之一（Sullivan & Lucas 1999；Nesbitt et al. 2007）
    'Kwanasaurus':         ('似鹰龙', 8, 'herb', 0, '恐龙形类', 'clade'),  # 科罗拉多 Eagle Basin 钦利组（诺利期）；**西里龙科中头骨最深、植食特化最强的一种**：吻部短高、牙齿呈叶状带锯齿；与 Dromomeron 同层（Martz & Small 2019）
    'Acaenasuchus':        ('', 5, 'herb', 0, '坚蜥类', 'clade'),  # 亚利桑那钦利组 Blue Mesa 段（卡尼—诺利，228–216.5）；**坚蜥类中的「小刺猬」**：背椎神经棘与皮内成骨都带尖刺，长期被当成独立的「尖刺鳄科」，现多视为坚蜥类的幼体或特化类型（Long & Murry 1995；Parker & McCord 2005）
    'Adamanasuchus':       ('阿达马纳鳄', 100, 'herb', 0, '坚蜥类', 'clade'),  # 亚利桑那钦利群（晚卡尼 222–216.5）；坚蜥类，**Adamanian 陆生脊椎动物阶的命名层位就出自它的产地**；吻部与副型坚蜥类接近，皮内成骨侧板带前缘凹口（Lucas, Hunt & Spielmann 2007）
    'Rioarribasuchus':     ('里奥阿里巴鳄', 80, 'herb', 0, '坚蜥类', 'clade'),  # 亚利桑那—新墨西哥钦利组（晚卡尼）；**链鳄亚科坚蜥类**，原名 Desmatosuchus chamaensis，2006 年独立成属；肩部有加长的侧棘，但未形成链鳄那样的长角（Zeigler, Heckert & Lucas 2003；Lucas, Hunt & Spielmann 2006）
    'Protome':             ('', 300, 'carn', 0, '植龙类', 'clade'),  # 亚利桑那石化森林国家公园钦利组 Sonsela 段 Lot\'s Wife 层（221.5–205.6）；**小型植龙类**，正模是一具不完整头骨；最初被当成 Smilosuchus adamanensis，2012 年据鼻孔位置与颅顶形态独立（Stocker 2012）
    'Rugarhynchos':        ('', 10, 'carn', 0, '主龙形类', 'clade'),  # 新墨西哥 Bluewater Creek 组（诺利中期约 220）；**多斯韦利亚科**，原名 Doswellia sixmilensis，2020 年独立；吻部延长、颅骨骨面深皱、无下颞窗，与鳄形类、棘龙类、植龙类在头骨形态上高度趋同（Heckert et al. 2012；Wynd et al. 2020）
    'Syntomiprosopus':     ('', 2, 'carn', 0, '主龙形类', 'clade'),  # 亚利桑那钦利组（诺利期约 219）；**吻部极短的主龙形类**，短到与白垩纪的 Simosuchus 相当，是三叠纪基干主龙与白垩纪鳄形类之间趋同的又一个例子（Heckert et al. 2021）
    'Tecovasuchus':        ('特科瓦斯鳄', 60, 'herb', 0, '坚蜥类', 'clade'),  # 得州 Tecovas 组、新墨西哥 Bluewater Creek 组与 Santa Rosa 组（231.4–205）；**St. Johnsian 亚阶的标准化石**：背侧副中皮内成骨后缘强烈增厚成斜面、饰纹为深坑加放射沟（Martz & Small 2006；Heckert et al. 2007）
    'Skybalonyx':          ('', 0.2, 'insect', 0, '主龙形类', 'analog'),  # 亚利桑那石化森林钦利组（223–220）；**镰龙类**，仅知第二指的大型爪；爪宽大于高、关节髁分离，功能形态分析指示**掘土甚至穴居**——与其他镰龙类的树栖生活相反，且常与粪化石共生（Jenkins et al. 2020）
    'Ancistronychus':      ('', 0.3, 'insect', 0, '主龙形类', 'analog'),  # 亚利桑那石化森林钦利组（晚卡尼）；**镰龙类**，仅知第二指大型爪；爪尖分叉，与鼹鼠、穿山甲的掘土爪同构，功能分析同样指向掘土（Gonçalves & Sidor 2019）
    'Avicranium':          ('鸟头龙', 0.5, 'insect', 0, '主龙形类', 'analog'),  # 新墨西哥钦利组（诺利晚期—瑞替期 213–203）；**镰龙类**，仅一具被岩石包裹的颅骨，CT 重建显示其颅骨**形态极为鸟状**：无眶后骨、方颧骨与鳞骨相接，是双孔类形态分异度的极端例子（Pritchard & Nesbitt 2017）
    'Drepanosaurus':       ('镰龙', 1, 'insect', 0, '主龙形类', 'analog'),  # 意大利与北美西南（晚三叠）；**镰龙科的模式属**：第二指有巨大钩爪、尾端具特化的抓握结构，树栖；北美材料出自钦利组河岸环境（Pinna 1979）
    'Funcusvermis':        ('前卫虫螈', 0.02, 'insect', 0, '两栖类', 'analog'),  # 亚利桑那石化森林钦利组 Blue Mesa 段（诺利期 223–218）；**已知最古老的蚓螈（无足两栖类）**，据上百件颌骨与颅后碎片建立；股骨残迹说明当时还有腿——现生蚓螈完全无足（Kligman et al. 2023）
    'Kataigidodon':        ('', 0.05, 'insect', 0, '兽孔类', 'analog'),  # 亚利桑那钦利组（诺利期约 221）；**真犬齿兽类**，仅知一件右下颌；是赤道泛大陆上极少数晚三叠世犬齿兽记录之一（Kligman, Marsh, Sues & Sidor 2020）
    'Microzemiotes':       ('', 0.02, 'carn', 0, '有鳞类', 'analog'),  # 亚利桑那钦利组 Sonsela 段（诺利中期）；仅一件带三颗牙的左齿骨；**牙齿具沟槽，是已知最早带毒液输送系统的爬行动物之一**（与 Uatchitodon 并列）（Burch et al. 2024）
    'Whitakersaurus':      ('', 0.1, 'insect', 0, '喙头类', 'analog'),  # 新墨西哥 Ghost Ranch Coelophysis 采石场 Rock Point 组（208–201）；**楔齿蜥类**，仅知颌骨碎片；把该类群的北美记录延到三叠纪最末期（Heckert et al. 2008）
    'Redondasaurus':       ('雷东达龙', 800, 'carn', 0, '植龙类', 'clade'),  # 新墨西哥与得州（诺利晚期—瑞替期 215–202）；**最年轻、最衍生的植龙类**，也是三叠纪末大灭绝前该类的最后代表；颅骨长逾 1 m，吻端明显下弯（Hunt & Lucas 1993）
    'Pravusuchus':         ('邪鳄', 300, 'carn', 0, '植龙类', 'clade'),  # 亚利桑那钦利组 Sonsela 段（诺利期 228–209）；**细吻植龙类**，三具标本原被归入 Smilosuchus 或 Leptosuchus；自近裔是前颌骨后缘的独特突起（Stocker 2010）
    'Stenomyti':           ('', 5, 'herb', 0, '坚蜥类', 'clade'),  # 科罗拉多 Eagle Basin 钦利组（晚三叠）；**小型坚蜥类**，有颅骨、颅后骨架与多件参证标本；八个自近裔，但皮内成骨与 Aetosaurus 几乎无法区分——正好说明骨板不是可靠的分类依据（Small & Martz 2013）
    'Camposaurus':         ('坎普龙', 5, 'carn', 0, '兽脚类', 'clade'),  # 亚利桑那钦利组 Bluewater Creek 组（诺利中期 220–216.5）；**已知最古老的新兽脚类**，仅知胫骨与踝部；与 Coelophysis 的区别靠距骨上升突的形态（Hunt et al. 1998；Ezcurra & Brusatte 2011）
    'Krzyzanowskisaurus':  ('克兹扎诺斯基龙', 3, 'herb', 0, '主龙形类', 'analog'),  # 亚利桑那—新墨西哥钦利群（221.5–201.6）；**牙齿分类单元**，正模是一颗牙；原被当作「可能的鸟臀类」、命名 Revueltosaurus hunti，因模式种 R. callenderi 被证明是伪鳄类而改名；归属至今未定（Heckert 2002, 2005；Irmis et al. 2006）

    # ── 穆森图奇特段（犹他雪松山组上部，森诺曼 98–95 Ma）──────────────
    # 这 16 个是 Cifelli 团队 1987–2016 年从 Mussentuchit 地方动物群筛洗出来的
    # 微体属：10 个哺乳类、6 个蜥蜴。全部只有牙齿与颌骨碎片，中文名一律留空。
    'Adelodelphys':        ('', 0.01, 'insect', 0, '哺乳形类', 'analog'),  # 犹他雪松山组穆森图奇特段（森诺曼 98–95）；后兽类，仅知牙齿；Cifelli 2004 据该地点的 22 件标本建立（Cifelli 2004, Bull. AMNH 285）
    'Culicolestes':        ('', 0.01, 'insect', 0, '哺乳形类', 'analog'),  # 穆森图奇特段（98–95）；三楔齿兽类，2016 年据一批上下臼齿建立，齿冠的三角座与跟座比例介于后兽与真兽之间（Cifelli, Cohen & Davis 2016）
    'Dakotadens':          ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 穆森图奇特段与 Naturita 组（98–95）；真兽类，臼齿具膨大的下跟座；与 Dakota 组的材料同属一个种（Eaton 1993；Cifelli et al. 2016）
    'Kokopellia':          ('', 0.02, 'omni', 0, '哺乳形类', 'analog'),  # 穆森图奇特段（98–95）；**北美最早的后兽类之一**，仅一件下颌；Cifelli 1993 用它论证后兽类牙齿特征的演化顺序（Cifelli 1993, PNAS）
    'Pariadens':           ('', 0.03, 'carn', 0, '哺乳形类', 'analog'),  # 穆森图奇特段、Naturita 组与 Iron Springs 组（98–72）；**袋犬科**，与北美的 Eodelphis、亚洲的 Asiatherium 近缘，牙齿粗壮适于咬碎（Cifelli & Eaton 1987, Nature）
    'Sinbadelphys':        ('', 0.01, 'insect', 0, '哺乳形类', 'analog'),  # 穆森图奇特段（98–95）；后兽类，2018 年在穆森图奇特的新筛洗点又采到（Avrahami et al. 2018；Cifelli 2004）
    'Spalacolestes':       ('', 0.015, 'insect', 0, '哺乳形类', 'analog'),  # 穆森图奇特段与 Iron Springs 组（98–95）；**对称齿兽类**（Spalacotheriidae），臼齿三尖共线、咬合为剪切式，是这类「活到白垩纪的侏罗纪型哺乳类」的北美代表（Cifelli & Madsen 1999）
    'Spalacotheridium':    ('', 0.01, 'insect', 0, '哺乳形类', 'analog'),  # 穆森图奇特段、Straight Cliffs 组与 Eagle 组（98–84）；对称齿兽类，个体比 Spalacolestes 更小（Cifelli 1990）
    'Cedaromys':           ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 雪松山组穆森图奇特段至 Wahweap 组（98–72）；多瘤齿兽，属名即「雪松鼠」；三个种，模式种 C. bestia（Eaton & Cifelli 2001）
    'Ameribaatar':         ('', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 穆森图奇特段（98–95）；多瘤齿兽，归 Plagiaulacida 还是 Cimolodonta 至今未定；属名意为「美洲英雄」，种名纪念 Zofia Kielan-Jaworowska（Eaton & Cifelli 2001）
    'Bicuspidon':          ('', 0.02, 'insect', 0, '有鳞类', 'analog'),  # 穆森图奇特段、Naturita 组，东到摩洛哥与匈牙利（98–66）；**多雕齿蜥科**，下颌每侧有两颗特化的犬状齿（Nydam & Cifelli 2002）
    'Dicothodon':          ('', 0.02, 'omni', 0, '有鳞类', 'analog'),  # 穆森图奇特段、Straight Cliffs 组、墨西哥 El Gallo 组（98–72）；多雕齿蜥科，牙齿为叶状带多列小尖，**是白垩纪蜥蜴中少见的兼食植物者**（Nydam 2013；Chavarría-Arellano et al. 2018）
    'Dimekodontosaurus':   ('', 0.02, 'insect', 0, '有鳞类', 'analog'),  # 穆森图奇特段（98–95）；蜥蜴，仅知颌骨与牙齿；属名指其牙齿具两个显著尖（Nydam 2002）
    'Harmodontosaurus':    ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 穆森图奇特段（98–95）；**白齿蜥科**，是该科最早的记录之一；牙齿单尖、基部有发达的齿带（Nydam 2002）
    'Hypostylos':          ('', 0.02, 'insect', 0, '有鳞类', 'analog'),  # 穆森图奇特段与得州阿古哈组 Abajo Shale 段（98–72）；**副巨蜥科**，身体细长、四肢短小，是白垩纪蜥蜴动物群里最常见的一类（Wick & Shiller 2020）
    'Primaderma':          ('', 0.05, 'carn', 0, '有鳞类', 'analog'),
    # ── 大洋洲（澳洲，PBDB 补；2026-11-15 第 12 轮）──────────────────
    # 三个陆相单元：温顿组（96–92 Ma）、尤默拉组（125–110）、闪电岭/Griman Creek
    # （100–96）。体重一律注明依据；只有牙齿/颌骨碎片的单孔类按科均值或现生同类
    # 外推（conf=clade/analog），不假装是实测。
    'Savannasaurus':       ('草原龙', 20000, 'herb', 1, '蜥脚类', 'species'),  # 昆士兰温顿组（森诺曼—土伦 96–92）；Poropat et al. 2016 估 15–20 t，取 20 t；躯干极宽、骨盆跨度逾 1 m，适应泛滥平原泥地
    'Confractosuchus':     ('', 40, 'carn', 0, '鳄形类', 'clade'),  # 温顿组上部（约 93 Ma）；真鳄类，体长 2–2.5 m，腹内保存幼年鸟脚类；**澳洲首例鳄—恐龙捕食证据**（White et al. 2022）；体重按同体长真鳄类外推
    'Ferrodraco':          ('', 10, 'pisc', 0, '翼龙类', 'species'),  # 温顿组（森诺曼 96 Ma）；鸟掌翼龙科，翼展 4 m、体重 10 kg（Pentland et al. 2019）
    'Galleonosaurus':      ('', 20, 'herb', 0, '鸟脚类', 'clade'),  # Wonthaggi 组（晚巴列姆—早阿普特 125–118）；小型鸟脚类，股骨仅 13 cm；体重按 Diluvicursor 等比外推（Herne et al. 2019）
    'Bishops':             ('', 0.05, 'insect', 0, '哺乳形类', 'analog'),  # 尤默拉组（115–110）；单孔类，仅一件约 1.5 cm 齿骨；体重按现生针鼹幼体量级外推（Rich et al. 2020）
    'Kryoryctes':          ('', 3.5, 'insect', 0, '哺乳形类', 'clade'),  # 尤默拉组（115–110）；单孔类，肱骨与现生 Tachyglossus aculeatus 近等，综述据此给 ≈3.5 kg（Flannery et al. 2023）
    'Sundrius':            ('', 4, 'omni', 0, '哺乳形类', 'clade'),  # 尤默拉组（115–110）；Kollikodontidae，臼齿与 Kollikodon 同尺度；该科估 4–8 kg，取下限（Flannery et al. 2023）
    'Fostoria':            ('', 300, 'herb', 0, '鸟脚类', 'clade'),  # Griman Creek 组（100–96）；基干禽龙类，仅腰带与后肢；体重按非鸭嘴龙型禽龙类均值外推（Bell et al. 2019）
    'Rapator':             ('', 1000, 'carn', 0, '兽脚类', 'clade'),  # Griman Creek 组（100–96）；仅一件掌骨 I，按 Australovenator 等比（体长估 9 m）给 1 t（Molnar 1980；White et al. 2013）
    'Weewarrasaurus':      ('', 15, 'herb', 0, '鸟脚类', 'clade'),  # Griman Creek 组（100–96）；蛋白石化的齿骨与牙齿，小型鸟脚类；体重按 Galleonosaurus 同量级外推（Phil & Bell 2018）
    'Kollikodon':          ('', 2, 'omni', 0, '哺乳形类', 'species'),  # Griman Creek 组（约 100–96）；Kollikodontidae，臼齿瘤状适于硬壳食物；按 m1 面积回归估 ≈1.9 kg（Legendre 1986；Pian et al. 2016 引）
    'Stirtodon':           ('', 8, 'pisc', 0, '哺乳形类', 'clade'),  # Griman Creek 组（100–96）；仅一枚特大上前臼齿，长于 Obdurodon dicksoni 近一倍；按 Obdurodon 属量级外推（Rich et al. 2020；Flannery et al. 2023）
    'Spoochelys':          ('', 5, 'herb', 0, '龟类', 'clade'),  # Griman Creek 组（100–96）；侧颈龟类，甲壳薄；体重按同壳体长度的小型侧颈龟外推（Smith & Kear 2013）
    # ── 大洋洲第二轮：Wonthaggi 组（Strzelecki 群，126–119 Ma）──────────
    # 这五个是 Flat Rocks 筛洗点出的微体属。全部只有颌骨/牙齿/一段尺骨，
    # 体重按现生同类或近缘类群外推（analog/clade），不假装是实测。
    'Ausktribosphenos':    ('', 0.01, 'insect', 0, '哺乳形类', 'analog'),  # Wonthaggi 组 Flat Rocks（126–121）；齿骨仅 16 mm，估体长约 85 mm；按现生鼩鼱量级外推（Rich et al. 1997）
    'Corriebaatar':        ('', 0.08, 'herb', 0, '哺乳形类', 'analog'),  # Wonthaggi 组（126–121）；**澳洲首个多瘤齿兽**，仅知一枚第四前臼齿；按白垩纪多瘤齿兽均值外推（Rich et al. 2009）
    'Kryoparvus':          ('', 0.005, 'insect', 0, '哺乳形类', 'analog'),  # Wonthaggi 组（126–121）；Ausktribosphenidae，比 Ausktribosphenos 更小；按同类最小个体外推（Rich et al. 2020）
    'Serendipaceratops':   ('', 150, 'herb', 0, '角龙类', 'clade'),  # Wonthaggi 组（121–119）；**南半球唯一的角龙类记录**，仅一段尺骨；体重按基干角龙类均值外推（Rich & Vickers-Rich 2003）
    'Teinolophos':         ('', 0.04, 'insect', 0, '哺乳形类', 'species'),  # Wonthaggi 组（126–121）；单孔类，下颌长 ~1 cm；综述按齿骨比例估 ≈40 g（Rich et al. 1999；Flannery et al. 2023）
    'Garbina':             ('', 20, 'herb', 0, '鸟脚类', 'clade'),  # 昆士兰 Walloon 煤系（168–160）；仅知股骨，小型鸟脚类；体重按基干鸟脚类均值外推（Rich et al. 2020）
    # ── 大洋洲第三批：PBDB 未收的澳洲恐龙（2026-11-15）──────────────
    # Australotitan 2021 年才命名，PBDB 至今 0 条记录；Kunbarrasaurus、Austrosaurus
    # 在 PBDB 有记录但库里没有。三个都按原始描述写，不靠 PBDB 反推。
    'Australotitan':       ('南方泰坦巨龙', 45000, 'herb', 1, '蜥脚类', 'clade'),  # 温顿组南部（昆士兰 Eromanga 盆地，森诺曼—土伦 96–92）；**澳洲已发现的最大恐龙**，长 25–30 m、臀高 5–6.5 m；原文体重区间 23–74 t，取中值 45 t（Hocknull et al. 2021, PeerJ 9:e11317）
    'Kunbarrasaurus':      ('昆巴拉龙', 350, 'herb', 0, '甲龙类', 'clade'),  # 昆士兰 Allaru 泥岩（晚阿尔布 106–103）；**澳洲最完整的甲龙**，长 ~3.5 m，皮内成骨带钉状突；体重按小型甲龙类均值外推（Leahy et al. 2015, PeerJ 3:e1475）
    'Austrosaurus':        ('澳洲龙', 10000, 'herb', 1, '蜥脚类', 'clade'),  # 昆士兰 Allaru 泥岩（阿尔布 104–100）；澳洲第一个被命名的蜥脚类（1933），仅几节椎骨；体重按泰坦巨龙形类均值外推（Longman 1933；Coombs & Molnar 1981）
  # 穆森图奇特段（98–95）；**似毒蜥类**，牙齿基部有深沟，与现生毒蜥（Heloderma）的毒牙同构，是白垩纪少数可能具毒液的蜥蜴（Nydam 2000）

    # ── 非洲第一批：马埃瓦拉诺组（马达加斯加，晚马斯特里赫特 70–66）──────
    # 这个单元此前只有 6 个「明星属」（玛君龙、拉佩托龙、玛西亚卡龙、胁空鸟龙、
    # 狮鼻鳄、魔鬼蛙）。Krause 团队 1993 年以来的筛洗还产出一整套微体动物群：
    # 5 种蛇、1 种蜥、3 种龟、3 种哺乳类、2 种鸟、1 种泰坦巨龙。本轮全部按原始
    # 描述补齐，微体属的体重一律标 analog/clade，不假装是实测。
    'Mahajangasuchus':     ('马任加鳄', 300, 'carn', 0, '鳄形类', 'clade'),  # 马埃瓦拉诺组（70–66）；**马任加鳄科的模式属**，吻宽扁、牙齿侧扁带锯齿；正模 UA 8654 无头骨，FMNH PR 2389 后来补上——内鼻孔被翼骨包成真鳄类的样子，系统位置却在真鳄类之外。体长 3–4 m，体重按上限 360 kg 取成年均值（Buckley & Brochu 1999；Turner & Buckley 2008）
    'Miadanasuchus':       ('米亚达纳鳄', 120, 'carn', 0, '鳄形类', 'clade'),  # 马埃瓦拉诺组（70–66）；原名 Trematochampsa oblita（Buffetaut & Taquet 1979），2009 年据 Miadana 山新材料独立成属；佩罗萨鳄科，齿列高低交错，估体长约 3 m。Ankazomihaboka 组另有归入本属的牙齿/脊椎，若成立可早到康尼亚克——**未采用**（无自近裔，只有零散材料），区间仍按模式产地（Simons & Buckley 2009）
    'Adinophis':           ('', 0.2, 'carn', 0, '有鳞类', 'analog'),  # 马埃瓦拉诺组（70–66）；巨蛇科，仅知少量脊椎；与 Menarana 同层，体型小（不足 1 m），体重按小型巨蛇类比现生蟒蚺外推（Pritchard et al. 2014）
    'Indophis':            ('', 0.1, 'carn', 0, '有鳞类', 'analog'),  # 马埃瓦拉诺组（70–66）；尼日蛇科；**模式种 I. sahnii 产印度 Naskal 的 Intertrappean 层**，马岛的 I. fanambinana 是 2014 年加的第二种——这个属把印度与马岛的晚白垩蛇类连在一起（Rage & Prasad 1992；Pritchard et al. 2014）
    'Kelyophis':           ('', 0.05, 'carn', 0, '蛇类', 'analog'),  # 马埃瓦拉诺组（70–66）；尼日蛇科，**体长不足 1 m**；脊椎短、关节突不像水生尼日蛇类那样腹移，作者据此判断它并不水栖，与半干旱季节性环境相符（Laduke et al. 2010）
    'Menarana':            ('曼纳拉纳蛇', 2, 'carn', 0, '蛇类', 'clade'),  # 马埃瓦拉诺组（70–66）；巨蛇科，模式种 M. nosymena，另含西班牙的 M. laurasiae；仅知脊椎、肋骨与基枕部，体重按中型巨蛇类外推（Laduke et al. 2010）
    'Konkasaurus':         ('', 0.3, 'insect', 0, '有鳞类', 'analog'),  # 马埃瓦拉诺组（70–66）；**非洲晚白垩唯一的蜥蜴、马达加斯加最古老的蜥蜴**；部分骨架加皮内成骨，原归绳蜥科，2026 年 micro-CT 复核定到板蜥科（Krause et al. 2003；2026 年 CT 研究）
    'Kinkonychelys':       ('', 8, 'omni', 0, '龟类', 'clade'),  # 马埃瓦拉诺组（70.6–66）；bothremydid 侧颈龟；正模 UA 9748 是**马达加斯加前全新世的第一件龟颅骨**；与印度的 Sankuchemys、Kurmademys 同族，是马岛—印度在晚白垩仍相连的证据之一（Gaffney et al. 2009）
    'Sahonachelys':        ('', 1, 'pisc', 0, '龟类', 'clade'),  # 马埃瓦拉诺组（70–66）；**「快嘴蛙龟」**：吻扁、口缘圆、舌骨扩大，是龟类中专性吸食的罕见例子，取食蝌蚪、鱼苗与水生昆虫幼虫；甲长约 25 cm，淡水（Joyce et al. 2021, RSOS 8:210098）
    'Sokatra':             ('', 2, 'omni', 0, '龟类', 'clade'),  # 马埃瓦拉诺组（70.6–66）；sahonachelyid 侧颈龟的模式属，与 Sahonachelys 同科；甲长约 30 cm，体重按同壳体长度的侧颈龟外推（Gaffney & Krause 2011）
    'Adalatherium':        ('狂兽', 3, 'herb', 0, '哺乳形类', 'species'),  # 马埃瓦拉诺组（70–66）；**南半球中生代最完整的哺乳动物骨架**；正模是亚成体，估重 3.1 kg（区间 1.8–5.2），仍是冈瓦纳已知最大的中生代哺乳形类；前颌骨孔洞之多只少于 Vincelestes（Krause et al. 2020, Nature 581:421）
    'Vintana':             ('文塔纳兽', 9, 'herb', 0, '哺乳形类', 'species'),  # 马埃瓦拉诺组（70.6–66）；仅一具 12.5 cm 颅骨，估重 8.74 kg，是**恐龙时代第二大的哺乳动物**（仅次于 Repenomamus）；嗅球占脑容积 14%、眼窝大、内耳对高频敏感 → 夜行（Krause et al. 2014, Nature 515:512）
    'Lavanify':            ('', 0.5, 'herb', 0, '哺乳形类', 'analog'),  # 马埃瓦拉诺组（约 71–66）；仅两枚高冠弯齿（11.2 / 9.8 mm），齿冠带漏斗状窝与纵沟，与印度 Bharattherium 最近缘；冈瓦纳兽类，推测取食硬质植物，体重按小型冈瓦纳兽类外推（Krause et al. 1997）
    'Vorona':              ('乌如那鸟', 0.5, 'omni', 0, '鸟类', 'analog'),  # 马埃瓦拉诺组（70–66）；**马达加斯加第一件白垩纪鸟类化石**，仅知零散后肢（UA 8651）；基干鸟胸类，兼具原始与衍生特征，系统位置至今在鸟胸类与反鸟类之间摆动（Forster et al. 1996, Nature 382:532）
    'Falcatakely':         ('镰喙鸟', 0.2, 'omni', 0, '鸟类', 'analog'),  # 马埃瓦拉诺组（70–66）；反鸟类，**喙长而高、由前颌骨主导、牙齿几乎全失**，外形与现生犀鸟、巨嘴鸟趋同；CT 显示其面骨发育方式与任何已知中生代鸟类都不同（O'Connor et al. 2020, Nature 588:272）
    'Vahiny':              ('瓦西尼龙', 10000, 'herb', 1, '蜥脚类', 'clade'),  # 马埃瓦拉诺组（70–66）；**仅一具脑颅**，与同层的 Rapetosaurus 共存；脑颅的静脉窦与耳区特征说明它是另一支泰坦巨龙类，不是 Rapetosaurus 的异名；体重按中型泰坦巨龙类外推（Curry Rogers & Wilson 2014）

    # ── 大洋洲第四批：Toolebuc 段（Rolling Downs 群，晚阿尔布 104–100）──────
    # 依据 Poropat et al. 2023《An annotated checklist of Australian Mesozoic tetrapods》
    # 附录表 A9/A10 核对：该段此前的四个命名属全部缺库。全是飞行类群——
    # 该组的海生爬行类（蛇颈龙、鱼龙、海龟）按约束④ 永久不收，清单里用 `~` 记了。
    'Nanantius':           ('', 0.2, 'insect', 0, '鸟类', 'analog'),  # Toolebuc 段（晚阿尔布 104–100）；**澳洲白垩纪唯一的鸟类属**（直到 2026 年 Tenuicruris 命名），仅一件胫跗骨（QM F12992）；反鸟类，体重按小型反鸟类外推（Molnar 1986；Poropat et al. 2023 附录 A10）
    'Aussiedraco':         ('澳洲翼龙', 5, 'pisc', 0, '翼龙类', 'clade'),  # Toolebuc 段（105–104）；仅一件齿骨前段，先后被归入 Ornithocheirus / Anhanguera / Lonchodectes，2011 年才独立成属；现归 Targaryendraconidae，齿骨无脊、齿槽指示上下颌牙齿交错咬合（Kellner, Rodrigues & Costa 2011；Pêgas et al. 2019）
    'Mythunga':            ('迷图加翼龙', 10, 'pisc', 0, '翼龙类', 'clade'),  # Toolebuc 段（阿尔布）；仅部分头骨（QM F18896），鸟掌翼龙类，与 Ferrodraco 近缘；部分作者视为存疑名；体重按 Ferrodraco 的 4 m 翼展量级外推（Molnar & Thulborn 2008）
    'Thapunngaka':         ('', 25, 'pisc', 0, '翼龙类', 'clade'),  # Toolebuc 段（晚阿尔布 104.3–100.5）；**澳洲已知最大的翼龙**，仅前颌骨与齿骨碎片，翼展估计约 7 m；鸟掌翼龙类，吻部有低矮骨脊（Richards, Stumkat & Salisbury 2021）

    # ── 非洲第二辑：凯姆凯姆群（摩洛哥，森诺曼 100–94）──────────────────
    # 这个单元的清单此前从未建过（catalog 里只有 5 个属）。按 SOP 建单后，
    # PBDB 四组 + GBIF 交叉核对，补 11 个：4 个鳄形类、1 种龟、2 种蛇、
    # 1 种蛙、3 种翼龙。鱼类一律不收（约束④）。
    'Hamadasuchus':        ('哈米德鳄', 100, 'carn', 0, '鳄形类', 'clade'),  # 凯姆凯姆群（阿尔布—森诺曼）；**深吻、齿列异型、牙齿侧扁带锯齿**的西贝鳄类，颅骨由 ROM 52620 等标本完整描述；体型按中型陆生鳄形类估计（Buffetaut 1994；Larsson & Sues 2007）
    'Elosuchus':           ('埃罗鳄', 300, 'pisc', 0, '鳄形类', 'clade'),  # 凯姆凯姆群、尼日尔与阿尔及利亚（森诺曼）；长吻的腔鳄科，2016 年 Meunier & Larsson 做了属级修订并新建 E. broinae；体型按大型长吻鳄类估计（de Broin 2002；Meunier & Larsson 2016）
    'Aegisuchus':          ('', 600, 'carn', 0, '鳄形类', 'clade'),  # 凯姆凯姆群（森诺曼 98–93）；**仅一具脑颅**，颅骨顶面有盾状皮骨板，据此建立埃及鳄科；吻部极扁而宽，推断为伏击型大个体（Holliday & Gardner 2012, PLOS ONE）
    'Laganosuchus':        ('薄煎饼鳄', 200, 'pisc', 0, '鳄形类', 'clade'),  # 摩洛哥与尼日尔的森诺曼；**「薄煎饼鳄」**：吻部扁平如板、牙齿细密呈钉状，属口盖鳄科；模式种 L. thaumastos 产尼日尔，L. maghrebensis 产摩洛哥（Sereno & Larsson 2009, ZooKeys 28）
    'Galianemys':          ('', 3, 'omni', 0, '龟类', 'clade'),  # 凯姆凯姆群；侧颈龟类 bothremydid，两个种（G. whitei、G. emringeri）据颅骨与甲片建立；体重按同壳体长度的淡水侧颈龟外推（Gaffney, Tong & Meylan 2002）
    'Lapparentophis':      ('', 0.5, 'carn', 0, '蛇类', 'analog'),  # 凯姆凯姆群（?阿尔布—森诺曼）；**陆生蛇类**，仅知零散躯椎；模式种 L. defrennei 产阿尔及利亚，摩洛哥的 L. ragei 是 2019 年据两节椎骨命名（Hoffstetter 1959；Vullo 2019）
    'Norisophis':          ('', 0.1, 'carn', 0, '有鳞类', 'analog'),  # 凯姆凯姆群（森诺曼）；基干蛇类，仅知脊椎；体重按小型基干蛇类外推（Klein et al. 2017）
    'Oumtkoutia':          ('', 0.05, 'insect', 0, '两栖类', 'analog'),  # 凯姆凯姆群（森诺曼）；**非洲最早的负子蟾科（Pipidae）之一**，仅知髂骨与颌骨碎片；体重按小型现生负子蟾外推（Rage & Dutheil 2008）
    'Apatorhamphus':       ('', 8, 'pisc', 0, '翼龙类', 'clade'),  # 凯姆凯姆群（森诺曼）；神龙翼龙形类，可能属朝阳翼龙科；仅几块吻部碎片，翼展估计 3–7 m，体重按中等翼展的神龙翼龙形类外推（McPhee et al. 2020, Cretaceous Research）
    'Leptostomia':         ('', 0.3, 'insect', 0, '翼龙类', 'analog'),  # 凯姆凯姆群 Ifezouane 组（森诺曼，可能早到阿尔布）；**已知最小的翼龙之一**：全颅估计仅 6–20 cm，吻极细长、上下缘平直，功能形态指示像鹬类那样在泥里探食无脊椎动物（Smith et al. 2021）
    'Nicorhynchus':        ('', 20, 'pisc', 0, '翼龙类', 'clade'),  # 凯姆凯姆群与英国 Cambridge Greensand（阿尔布—土伦 105–92.5）；原归 Coloborhynchus，2020 年独立成属；模式种是英国的 N. capito，摩洛哥的 N. fluviferox 是第二种（Holgado & Pêgas 2020）
    # ── 非洲第三辑：埃奇卡组（尼日尔，森诺曼 98–93）────────────────────
    'Rugops':              ('皱褶龙', 410, 'carn', 0, '兽脚类', 'clade'),  # 尼日尔 Echkar 组（约 95 Ma）；**基干阿贝力龙类**，仅知部分头骨：颅顶有成排凹坑（对应鳞片），吻端可能有角质护甲；估长 4.4–5.3 m、体重 410 kg（Sereno, Wilson & Conrad 2004, Proc. R. Soc. B 271:1325）
    'Fortignathus':        ('', 80, 'pisc', 0, '鳄形类', 'clade'),  # 尼日尔 Echkar（或上覆 Farak）组（阿尔布—森诺曼）；**吻长而窄**，仅知三件不完整下颌；2002 年原被归入 Elosuchus（E. felixi），2016 年独立成属，系统位置在野猪鳄科与伊塔鳄科之间摆动（de Lapparent de Broin 2002；Young et al. 2016）
    # ── 非洲第四辑：巴哈里亚组（埃及，森诺曼 100–94）──────────────────
    # Stromer 1911–1914 采的标本 1944 年毁于慕尼黑轰炸，三属都只剩模型与照片。
    'Tameryraptor':        ('塔梅里盗龙', 4000, 'carn', 0, '兽脚类', 'clade'),  # 埃及巴哈里亚组（森诺曼）；**2025 年才从鲨齿龙里拆出来**：正模 SNSB-BSPG 1922 X 46 是 Stromer 1931 年归入 Carcharodontosaurus saharicus 的那具骨架，1944 年毁于轰炸，2025 年据旧照片重新描述；吻部有角状突起，是非洲唯一保存了部分颅后骨架的鲨齿龙类（Kellermann, Cuesta & Rauhut 2025, PLOS ONE）。体重按大型鲨齿龙类外推
    'Stomatosuchus':       ('无棘腔鳄', 1200, 'pisc', 0, '鳄形类', 'clade'),  # 埃及巴哈里亚组（森诺曼 100–94）；**口盖鳄科的模式属**：吻极扁宽、颌骨无齿、下颌形似鹈鹕的喉囊，模式种 S. inermis 的唯一下颌与部分颅骨已于 1944 年毁于轰炸，现多据尼日尔的 Laganosuchus 推断其形态（Stromer 1925；Sereno & Larsson 2009）
    'Aegyptosuchus':       ('埃及鳄', 150, 'carn', 0, '鳄形类', 'clade'),  # 埃及巴哈里亚组（森诺曼）；**埃及鳄科的模式属**（与摩洛哥的 Aegisuchus 同科），仅知部分颌骨与颅骨碎片；系统上是真鳄类的姐妹群（Stromer 1933；Holliday & Gardner 2012）
    # ── 非洲第五辑：埃尔哈兹组（尼日尔，阿普特—阿尔布 115–110）──────────
    # 撒哈拉「恐龙大发现」的经典层位。此前库里只有 6 个明星属，这里补 8 个：
    # 1 个兽脚类、1 个鸟脚类、1 个蜥脚类伴生的小型兽脚、4 种龟、2 种鳄形类。
    'Afromimus':           ('似非洲龙', 20, 'carn', 0, '兽脚类', 'clade'),  # 尼日尔 Elrhaz 组（115–110）；**2017 年据一条右腿、若干脊椎与肋骨建立**，最初被归为似鸟龙类，后续分析多把它放进阿贝力龙超科附近；说明非洲早白垩已有「小型、腿长的虚骨龙类」这一层（Sereno 2017, Ameghiniana 54:576；Cerroni et al. 2019）
    'Elrhazosaurus':       ('艾尔雷兹龙', 40, 'herb', 0, '鸟脚类', 'clade'),  # 尼日尔 Elrhaz 组（约 115）；基干禽龙类，原被归入 Valdosaurus（V. nigeriensis），2009 年独立成属；仅知股骨等零散材料，体重按小型基干禽龙类外推（Galton & Taquet 1982；Galton 2009）
    'Eocarcharia':         ('', 800, 'carn', 0, '兽脚类', 'clade'),  # 尼日尔 Elrhaz 组（约 112）；鲨齿龙类，仅知几块颅骨；眶后骨粗壮、带明显眉脊，可能用于同类顶撞。2020 年后的研究指出这批材料是**嵌合体**（正模或属重爪龙亚科，上颌骨与牙齿属另一未命名类群），但本属名仍有效（Sereno & Brusatte 2008；2020 年后修订）
    'Anatosuchus':         ('鸭鳄', 5, 'carn', 0, '鳄形类', 'clade'),  # 尼日尔 Elrhaz 组（115–110）；**「鸭鳄」**：吻宽扁如鸭嘴的小型诺托鳄类，体长约 1 m；吻形与现生鸭嘴兽式取食无涉，可能用于在浅水里翻搅（Sereno, Sidor, Larsson & Gado 2003, JVP 23:477）
    'Stolokrosuchus':      ('索托鳄', 150, 'pisc', 0, '鳄形类', 'clade'),  # 尼日尔 Elrhaz 组（115–110）；**吻极细长、管状，形似恒河鳄**，仅知一具近乎完整的头骨；系统位置在佩罗萨鳄科、马任加鳄科与伊塔鳄科之间反复，但都属诺托鳄类。半水生，取食鱼类与水中敏捷猎物（Larsson & Gado 2000）
    'Francemys':           ('', 1, 'omni', 0, '龟类', 'clade'),  # 尼日尔 Elrhaz 组（115–110）；bothremydid 侧颈龟，2019 年据甲片与颅骨建立；体重按小型淡水侧颈龟外推（Pérez-García 2019）
    'Taquetochelys':       ('', 0.5, 'omni', 0, '龟类', 'clade'),  # 尼日尔 Elrhaz 组（115–110）；araripemydid 侧颈龟，法国—尼日尔联合考察队采于加杜法瓦；体重按同科最小个体外推（de Broin 1980）
    'Teneremys':           ('', 2, 'omni', 0, '龟类', 'clade'),  # 尼日尔 Elrhaz 组（115–110）；侧颈龟类，与 Francemys 同层；de Broin 1980 据甲片建立
    # ── 非洲第六辑：坦达古鲁组（坦桑尼亚，晚侏罗 155–146）──────────────
    # 德国 1909–1913 年考察的产地。库里原有 10 个属（腕龙、剑龙、叉龙、钉状龙……），
    # 这一轮补兽脚类 2 个、蜥脚类 1 个、翼龙 1 个、哺乳类 3 个。
    'Veterupristisaurus':  ('旧鲨齿龙', 1500, 'carn', 0, '兽脚类', 'clade'),  # 坦桑尼亚坦达古鲁组（启莫里—提通 154–150）；**非洲已知最早的鲨齿龙类**，2011 年据中段尾椎建立（原名 Ceratosaurus? roechlingi）；椎体侧腔与神经棘形态把它和侏罗纪的斑龙类区分开（Rauhut 2011, Special Papers in Palaeontology 86:195）
    'Wamweracaudia':       ('旺韦拉尾龙', 15000, 'herb', 1, '蜥脚类', 'clade'),  # 坦桑尼亚坦达古鲁组（155–145）；**马门溪龙类**，2019 年据一串联椎与尾椎命名；它的存在说明侏罗纪晚期亚洲式的马门溪龙类曾分布到东非（Mannion et al. 2019）
    'Tendaguripterus':     ('敦达古鲁翼龙', 1, 'carn', 0, '翼龙类', 'clade'),  # 坦桑尼亚坦达古鲁组（151–148）；仅一件下颌骨，齿骨短、粗、高，齿槽缘呈扇贝状，**推断为压碎硬壳无脊椎动物的食性**；翼展约 1 m（Unwin & Heinrich 1999；Kellner 2007 建坦达古鲁翼龙科）
    'Brancatherulum':      ('', 0.01, 'insect', 0, '哺乳形类', 'analog'),  # 坦桑尼亚坦达古鲁组（启莫里—提通）；仅一件 21 mm 的无齿齿骨，属干群扎兽类或柱齿兽类；体重按现生鼩鼱量级外推（Dietrich 1927）
    'Staffia':             ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 坦桑尼亚坦达古鲁组；异兽亚纲（哈拉米齿兽类），仅知牙齿；这类动物多被复原为取食硬质植物的中小型哺乳类（Heinrich 1999）
    'Tendagurodon':        ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 坦桑尼亚坦达古鲁组；双磨齿兽科，仅知牙齿（Heinrich 1999）
    'Tendagurutherium':    ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 坦桑尼亚坦达古鲁组；穿磨齿兽科，仅知牙齿（Heinrich 2001）
    # ── 非洲第七辑：加卢拉组与瓦迪米尔克组（两个小单元）──────────────────
    'Mnyamawamtuka':       ('姆图卡排水兽龙', 5000, 'herb', 1, '蜥脚类', 'clade'),  # 坦桑尼亚加拉拉组 Mtuka 段（中白垩 110–100）；**石树龙类泰坦巨龙**，2019 年据一具部分骨架命名，属名在斯瓦希里语里意为「姆图卡河流域的野兽」；它是非洲中白垩少数几具关联保存的泰坦巨龙骨架之一（Gorscak & O'Connor 2019, PLOS ONE 14:e0211412）
    'Kababisha':           ('', 0.1, 'insect', 0, '两栖类', 'analog'),  # 苏丹瓦迪米尔克组（森诺曼）；**海牛螈科蝾螈**，仅知颌骨与脊椎；它是非洲白垩纪极少数蝾螈记录之一（Evans, Milner & Werner 1996）。两个种（K. humarensis、K. sudanensis），模式种未在可核来源中标明，双名留空
    'Krebsophis':          ('', 0.1, 'carn', 0, '有鳞类', 'analog'),  # 苏丹瓦迪米尔克组（森诺曼）；拉塞尔蛇科，仅知脊椎；该类群以蛇类中「后关节突有特殊铰合」为特征（Rage & Werner 1999）
    'Nubianophis':         ('', 0.1, 'carn', 0, '有鳞类', 'analog'),  # 苏丹瓦迪米尔克组（森诺曼）；尼日蛇科，仅知脊椎（Rage & Werner 1999）
    # ── 亚洲开篇：下沙溪庙组（四川自贡大山铺，中侏罗 168–160）────────────
    # 「蜀龙动物群」的命名地。库里原有 4 个明星属（蜀龙、峨眉龙、华阳龙、永川龙），
    # 这一轮补的是筛洗与后续采集出来的：1 个翼龙、1 个离片椎类、1 个鳄、4 种龟、2 个三列齿兽。
    'Angustinaripterus':   ('狭鼻翼龙', 1, 'pisc', 0, '翼龙类', 'clade'),  # 四川自贡大山铺下沙溪庙组（中侏罗）；**喙嘴翼龙科**，1983 年据一件头骨与下颌命名；吻部极窄长，是亚洲中侏罗少数翼龙之一（He, Yang & Su 1983）
    'Bashanosaurus':       ('巴山龙', 300, 'herb', 0, '剑龙类', 'clade'),  # 重庆云阳下沙溪庙组（巴通期 166±1.5 Ma，锆石 U-Pb）；**已知最基干的剑龙类之一**，2022 年据三具不完整骨架命名；肩胛骨与背椎的原始特征说明剑龙类在巴通期已经分化（Dai et al. 2022, J. Vertebr. Paleontol.）
    'Sinobrachyops':       ('中国螈', 30, 'carn', 0, '两栖类', 'clade'),  # 四川自贡大山铺下沙溪庙组（中侏罗）；**短头螈科离片椎类**，1985 年据一具头骨命名；它是离片椎类在侏罗纪的少数残存记录之一，头骨宽扁、眼孔靠前（Dong 1985，古脊椎动物学报 23:301）
    'Sunosuchus':          ('孙氏鳄', 150, 'pisc', 0, '鳄形类', 'clade'),  # 四川、新疆、吉尔吉斯与泰国（中侏罗—早白垩 165–140）；**角鳞鳄科**，2011 年把泰国的 Goniopholis phuwiangensis 也归入本属；吻部中等细长，半水生（Young 1948；De Andrade et al. 2011）
    'Bashuchelys':         ('', 3, 'omni', 0, '龟类', 'clade'),  # 四川盆地中侏罗；**大巴山龟科（Bashuchelyidae）的唯一属**，2011 年据甲片与颅骨建立；体重按同壳体长度的淡水侧颈龟外推（Tong et al. 2011, Geological Magazine）
    'Protoxinjiangchelys': ('', 2, 'omni', 0, '龟类', 'clade'),  # 四川盆地早—晚侏罗（180–156）；新疆龟类，2012 年据一具完整背甲与腹甲命名，模式种 P. salis（Tong et al. 2012）
    'Sichuanchelys':       ('', 2, 'omni', 0, '龟类', 'clade'),  # 四川自贡大山铺下沙溪庙组（中侏罗）；新疆龟类，甲壳较薄；体重按小型淡水龟外推（Tong et al. 2011）
    'Bienotheroides':      ('', 1, 'herb', 0, '哺乳形类', 'clade'),  # 四川与湖北中—上侏罗（172–146）；**三列齿兽类**，1982 年据颅骨命名，已知 6 个种；门齿增大、颊齿呈横脊，是「似哺乳爬行类吃到侏罗纪末」的代表（Young 1982；Liu et al. 2022）
    'Polistodon':          ('多齿兽', 1, 'herb', 0, '哺乳形类', 'clade'),  # 四川下沙溪庙组（巴通—卡洛夫 172–161）；三列齿兽类，仅一具头骨；有作者认为它是西伯利亚 Stereognathus 的一种（He & Cai 1984；Averianov et al. 2017）
    # ── 亚洲第二辑：上沙溪庙组（四川自贡—重庆，中侏罗 161–155）────────────
    # 「马门溪龙—沱江龙」层位。库里原有 2 个属，这轮补的都是筛洗与后续采集的小型类群：
    # 3 种龟、1 种鳄、1 个哺乳形类，另把两端都有种的西蜀鳄与成渝龟一并补上。
    'Hsisosuchus':         ('西蜀鳄', 250, 'carn', 0, '鳄形类', 'clade'),  # 四川自贡与重庆（中—晚侏罗）；**西蜀鳄科的模式属**，正模为颅骨与尾椎皮骨板；H. chowi 的头骨长 25 cm，全身估约 3 m，是当时四川盆地的中大型伏击型捕食者（Young & Chow 1953；Peng & Shu 2005，古脊椎动物学报 43:312）
    'Sichuanosuchus':      ('四川鳄', 40, 'carn', 0, '鳄形类', 'clade'),  # 四川（晚侏罗—早白垩）；**四川鳄科的模式属**，吻短、齿列异型，体型小；S. huidongensis 产上沙溪庙组，S. shuhanensis 产早白垩（Peng 1995；Wu et al. 1997；Pol & Powell 2004 的系统分析把它放在鳄形类基干）
    'Chengyuchelys':       ('成渝龟', 1, 'omni', 0, '龟类', 'clade'),  # 四川（晚侏罗—早白垩）；**成渝龟科的模式属**，1950 年成渝铁路修建时采得；C. baenoides 的甲壳 17×11.5 cm，背甲扁平、沿中椎部有一平宽凹沟（Young & Chow 1953；重庆自然博物馆藏品资料）
    'Hongkongochelys':     ('香港龟', 1, 'omni', 0, '龟类', 'clade'),  # 四川内江上沙溪庙组（晚侏罗）；**中国龟科在四川的首次记录**：甲壳 16.2×14.3 cm，椎盾横宽、第 7–8 椎板退化、无上臀板、腹甲具中窗与侧窗；属名纪念香港回归（叶勇 1999，古脊椎动物学报 37(2):81–87）
    'Tienfuchelys':        ('天府龟', 2, 'omni', 0, '龟类', 'clade'),  # 四川资阳与重庆上沙溪庙组（晚侏罗）；新疆龟类，背甲卵形高凸、前缘内凹，有纵行粗脊与凹沟纹饰；T. tzuyangensis 由杨钟健与周明镇 1953 年命名（Young & Chow 1953）
    'Sinaspideretes':      ('中国鳖', 0.4, 'omni', 0, '龟类', 'clade'),  # 四川盆地上沙溪庙组（晚侏罗 161.2–155.7）；**鳖类（Trionychia）已知最早、最基干的代表**，也可能是隐颈龟类最古老的成员；正模甲壳 14.5×9.7 cm，背甲凸起、表面有细蠕虫状纹饰；2013 年起 Yehguia 被视为本属异名（Young & Chow 1953；Ouyang, Li & Tong 2014, Geological Magazine 151:600）
    'Shuotherium':         ('蜀兽', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 四川南江上沙溪庙组（中侏罗）与英国 Forest Marble（167–148）；**蜀兽目与「假磨楔齿」概念的命名属**：下臼齿的跟座位于三角座前方；正模仅一件左下颌带 7 枚牙齿；2024 年 Nature 的齿列同源性研究把它与柱齿兽类合并为柱齿兽形类；体型与现生鼠类相当，推测穴居食虫（Chow & Rich 1982；Mao et al. 2024）
    # ── 亚洲第四辑：义县组鸟类（辽西，早白垩 126–124）────────────────────
    # 热河分三轮做，本轮只做鸟。18 个属全是 PBDB 的义县组记录里库中没有的；
    # 鱼类按约束④ 不收，花吉营组的两个（Jibeinia、Vescornis）与九佛堂组的
    # Parapengornis 也剔除，Shenzhouraptor 与 Scansoriopteryx 是同物异名。
    'Archaeorhynchus':     ('古啄鸟', 0.25, 'herb', 0, '鸟类', 'species'),  # 辽西义县组（125–120）；**最早的具喙鸟之一**，上下颌有角质喙的滋养孔；胃区保存胃石，推断植食；是最基干的今鸟型类之一（Zhou & Zhang 2006, Zoologica Scripta 35:363）
    'Changchengornis':     ('长城鸟', 0.25, 'omni', 1, '鸟类', 'species'),  # 辽西义县组（124.6）；孔子鸟科，吻部比孔子鸟更尖，暗示食性与孔子鸟不同（Ji, Chiappe & Ji 1999）
    'Dalingheornis':       ('大凌河鸟', 0.05, 'insect', 1, '鸟类', 'species'),  # 辽西义县组大王杖子段（122）；**已知最早的异趾型（第 1、2 趾反转对握）中生代鸟类**，趾型与现生咬鹃同构，指示攀爬生活；正模是幼体，尾椎 20 节（Zhang et al. 2006, Acta Geologica Sinica 80:631）
    'Eoenantiornis':       ('始反鸟', 0.08, 'insect', 1, '鸟类', 'species'),  # 辽西义县组（124.6）；**最古老的进步反鸟之一**，正模 IVPP V11537 是近乎完整的骨架并保存羽毛（Hou et al. 1999；Zhou, Chiappe & Zhang 2005）
    'Eogranivora':         ('古食种鸟', 0.2, 'herb', 0, '鸟类', 'species'),  # 辽西义县组（125）；**已知最早的食种子今鸟型类**：无齿、嗉囊里保存种子、胃里有胃石；第 1 趾完全消失，是奔跑适应（Zheng et al. 2018, Proc. R. Soc. B 285:20172494）
    'Grabauornis':         ('葛利普鸟', 0.1, 'insect', 1, '鸟类', 'species'),  # 辽西义县组（125）；反鸟类，肱骨/尺骨比 95%，具小翼羽，飞行能力良好；属名纪念地质学家葛利普（Dalsätt, Ericson & Zhou 2014）
    'Hongshanornis':       ('红山鸟', 0.05, 'insect', 0, '鸟类', 'species'),  # 辽西义县组尖山沟段（124.6）；**红山鸟科的命名属**，后肢细长，2014 年新标本确认其跗跖与趾的比例适合在浅水与泥滩行走（Zhou & Zhang 2005；Chiappe et al. 2014, PeerJ 2:e234）
    'Jixiangornis':        ('吉祥鸟', 0.4, 'omni', 0, '鸟类', 'species'),  # 辽西义县组（124.5）；**无齿但保留长尾**，前肢长为首肢的 131%，说明具备一定飞行能力；无齿性状与现代鸟类独立演化（Ji et al. 2002）
    'Junornis':            ('俊鸟', 0.1, 'insect', 1, '鸟类', 'species'),  # 辽西义县组（126–122）；反鸟类，正模保存羽毛与**一对超长的装饰性尾羽**，2026 年的新研究把它与宝鸟科比较（Liu et al. 2017；Clark et al. 2026, PLOS ONE）
    'Liaoningornis':       ('辽宁鸟', 0.03, 'insect', 1, '鸟类', 'species'),  # 辽西义县组四合屯（124.6）；麻雀大小，胸骨具深龙骨突与一对前侧突，跗跖两端愈合、趾爪强弯，指示良好的栖息与飞行能力；2012 年重新研究归入反鸟类（Hou 1996；O'Connor 2012, 古脊椎动物学报 50:25）
    'Longicrusavis':       ('长腿鸟', 0.1, 'carn', 0, '鸟类', 'species'),  # 辽西义县组大王杖子段（122）；红山鸟科，地栖涉禽型，与红山鸟同域共存（O'Connor et al. 2010）
    'Longirostravis':      ('长嘴鸟', 0.08, 'insect', 0, '鸟类', 'species'),  # 辽西义县组中上部（125）；鹌鹑大小，吻细长微弯、前端 5 对锥形小齿，推断像蛎鹬一样在泥中探食；胸骨两侧有三叉状突（Hou et al. 2004, Naturwissenschaften 91:22）
    'Shanweiniao':         ('扇尾鸟', 0.1, 'insect', 0, '鸟类', 'species'),  # 辽西义县组大王杖子段（122）；长嘴鸟科，**已知唯一尾羽能产生升力的反鸟**；2022 年的定量食性分析把它排在地栖类（如冢雉、百灵）之间（O'Connor et al. 2009；Miller et al. 2022, BMC Biology 20:101）
    'Tianyuornis':         ('天宇鸟', 0.05, 'insect', 0, '鸟类', 'species'),  # 辽西义县组（125.5–122.5）；红山鸟科，亚成体标本保留上颌与下颌牙齿，确认该科有齿（Zhang et al. 2014, 古脊椎动物学报 52）
    'Xinghaiornis':        ('星海鸟', 0.15, 'insect', 0, '鸟类', 'species'),  # 辽西义县组（阿普特期 125）；无齿的基干鸟胸类，形态上是「早期鸟类的镶嵌体」（Wang et al. 2013, Acta Geologica Sinica 87:686）
    'Zhongornis':          ('中鸟', 0.02, 'insect', 1, '鸟类', 'species'),  # 辽西义县组凌源（122）；**尾椎 13 节、无尾综骨**，形态上正处在长尾的 Avialae 与短尾的 Pygostylia 之间；正模是约 8 cm 的幼体（Gao et al. 2008, Palaeontology 51:775）
    'Abitusavis':          ('别鸟', 0.3, 'omni', 0, '鸟类', 'species'),  # 辽西义县组（阿普特期）；今鸟型类，与燕鸟科的分异有关（Wang et al. 2020, J. Syst. Palaeontol. 18:1805）
    'Gretcheniao':         ('格雷琴鸟', 0.3, 'carn', 0, '鸟类', 'species'),  # 辽西义县组（巴列姆期 125）；宝鸟类的基干成员，前肢比例指示较好的飞行性能；2026 年的研究把宝鸟科基干位置定在它附近（Chiappe et al. 2019, PeerJ 7:e7846）
    # ── 亚洲第五辑：义县组哺乳类与翼龙（辽西，早白垩 126–122）──────────
    # 热河第二轮。哺乳类 9 个（三尖齿兽类 4、对称齿类 3、真兽 1、多瘤齿兽 1）、
    # 翼龙 15 个（梳颌翼龙科 8、北方翼龙科 1、无尾颌翼龙科 1、古魔翼龙科 1、其他 4）。
    'Acristatherium':      ('无冠兽', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 辽西义县组陆家屯段（125）；**基干真兽类**，正模是一件 25 mm 的头骨；保留隔颌骨的残迹，这一性状此前只见于非哺乳的兽孔类（Hu et al. 2010, Proc. R. Soc. B 277:229）
    'Ambolestes':          ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 辽西义县组（126）；基干真兽类，正模是一具完整骨架，性状上兼有早期真兽与早期后兽的特征，属名「ambo-」即「两者」（Bi et al. 2018）
    'Anebodon':            ('萌齿兽', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 辽西义县组陆家屯段（125）；张和兽科，仅一件头骨与下颌（Bi et al. 2016）
    'Chaoyangodens':       ('朝阳兽', 0.04, 'insect', 0, '哺乳形类', 'analog'),  # 辽西义县组大王杖子段（124.6–122.2）；真三尖齿兽类，正模是完整骨架，吻至髋 10.9 cm；**保存了真兽类化石中最古老的完整镫骨**，呈矩形、带大的镫骨孔（Hou & Meng 2014, Chinese Science Bulletin 59:546）
    'Juchilestes':         ('锯齿盗兽', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 辽西义县组陆家屯段（123.2）；双掠兽科，正模 D2607 是三维保存的部分头骨与下颌，臼齿呈钝角（Gao et al. 2010, Proc. R. Soc. B 277:237）
    'Maotherium':          ('毛兽', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 辽西义县组尖山沟段（124.6）；对称齿类，正模保存毛印痕；M. asiaticus 保留骨化的麦克尔软骨，是哺乳动物中耳演化的关键标本（Rougier et al. 2003；Ji et al. 2009, Science 326:278）
    'Meemannodon':         ('弥曼齿兽', 0.15, 'carn', 0, '哺乳形类', 'analog'),  # 辽西义县组陆家屯段（125）；戈壁尖齿兽科，体型在热河哺乳类中偏大，牙齿适于切割（Li & Wang 2007）
    'Ningchengodon':       ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 内蒙古宁城盆地义县组（早白垩）；对称齿类的穴磨兽类，2024 年据一件下颌命名（Zhang, Zhou & Luo 2024, Acta Palaeontologica Polonica 69）
    'Sinobaatar':          ('中国俊兽', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 辽西义县组大王杖子段（124–122，另有阜新组的两个种）；**多瘤齿兽类**，正模是相当完整的骨架；一件暴龙类标本（GMV 2124）的胃区里发现了本属的下颌（Hu & Wang 2002；Qiu et al. 2025）
    'Beipiaopterus':       ('北票翼龙', 0.3, 'pisc', 0, '翼龙类', 'clade'),  # 辽西义县组（阿普特期 124.6）；梳颌翼龙科，正模 BPM 0002 是亚成体的部分骨架，**翼展约 1 m**；翼膜经 SEM 观察含大量血管，被认为参与体温调节（Lü 2003；Lü et al. 2005）
    'Boreopterus':         ('北方翼龙', 1, 'pisc', 0, '翼龙类', 'clade'),  # 辽西义县组（巴列姆—阿普特 124.6）；**北方翼龙科的模式属**，牙齿细长密集，被解释为滤食（Lü & Ji 2005）
    'Cathayopterus':       ('华夏翼龙', 0.4, 'pisc', 0, '翼龙类', 'clade'),  # 辽西义县组（122）；梳颌翼龙科，属名用「Cathay」（契丹）指中国，种名纪念葛利普（Wang & Zhou 2006）
    'Dendrorhynchoides':   ('树翼龙', 0.05, 'insect', 0, '翼龙类', 'clade'),  # 辽西义县组（124.6）；**无尾颌翼龙科**，原名 Dendrorhynchus 被原生动物占用，1999 年改名；体型极小、口裂宽，夜间捕食昆虫（Ji, Ji & Padian 1999）
    'Elanodactylus':       ('鹗翼龙', 0.6, 'pisc', 0, '翼龙类', 'clade'),  # 辽西义县组（125.8–119.6）；梳颌翼龙科，颈椎形态与现生鹗类趋同（Andres & Ji 2008）
    'Eopteranodon':        ('始无齿翼龙', 1, 'herb', 0, '翼龙类', 'clade'),  # 辽西义县组（124.6）；**古魔翼龙科（Tapejaridae）**，无齿、头骨高，多被复原为取食果实与种子（Lü & Zhang 2005；2023 年又添 E. yixianensis，有效性存疑）
    'Eosipterus':          ('东方翼龙', 0.6, 'pisc', 0, '翼龙类', 'clade'),  # 辽西义县组（124.6）；梳颌翼龙科，1997 年命名，是热河最早的翼龙之一（Ji & Ji 1997）
    'Feilongus':           ('飞龙', 4, 'pisc', 0, '翼龙类', 'clade'),  # 辽西义县组（巴列姆—阿普特 124.6）；梳颌翼龙科，**翼展约 2.4 m**，吻端向上升起、牙齿细密（Wang et al. 2005）
    'Gegepterus':          ('格格翼龙', 0.2, 'pisc', 0, '翼龙类', 'clade'),  # 辽西义县组（124.6）；梳颌翼龙科，正模是幼体，吻部有密集的针状齿（Wang et al. 2007）
    'Gladocephaloideus':   ('剑头翼龙', 0.4, 'pisc', 0, '翼龙类', 'clade'),  # 辽西义县组金刚山段（121）；梳颌翼龙科，头骨长而低、牙齿细密（Lü et al. 2012）
    'Haopterus':           ('郝氏翼龙', 0.8, 'pisc', 0, '翼龙类', 'clade'),  # 辽西义县组（124.6）；翼手喙龙类，**翼展约 1.4 m**，是最早被详细描述的具头脊翼龙之一（Wang & Lü 2001）
    'Moganopterus':        ('莫干翼龙', 15, 'pisc', 0, '翼龙类', 'clade'),  # 辽西义县组（124.5）；梳颌翼龙科，**头骨长 95 cm，是已知最大的具齿翼龙头骨**，翼展估计 7 m（Lü et al. 2012）
    'Ningchengopterus':    ('宁城翼龙', 0.05, 'insect', 0, '翼龙类', 'clade'),  # 内蒙古宁城义县组（130–122）；正模是幼体，翼展不足 0.5 m（Lü 2009）
    'Pterofiltrus':        ('滤齿翼龙', 0.3, 'pisc', 0, '翼龙类', 'clade'),  # 辽西义县组（125）；梳颌翼龙科，属名直译「滤齿」，牙齿细长如筛（Jiang & Wang 2011）
    'Yixianopterus':       ('义县翼龙', 0.5, 'pisc', 0, '翼龙类', 'clade'),  # 辽西义县组金刚山段（124.6）；翼手喙龙类，正模 JZMP-V-12 在入藏前被修补过，头骨大部分是人为拼补（Lü et al. 2006；Jiang et al. 2021 修订）
    # ── 亚洲第六辑：义县组有鳞类与龟（辽西，早白垩 126–121）──────────────
    # 热河第三轮，也是义县组收尾。3 种蜥蜴 + 3 种龟；种群数量上这是热河
    # 最容易被忽视的一层——蜥蜴在义县组已命名 8 个属，此前库里只有 2 个。
    'Liaoningolacerta':    ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 辽西义县组（125–121）；**短吻**的小型蜥蜴，仅一件骨架；中文名未核到可靠出处，留空（Evans & Wang 2010 之后的义县组蜥蜴综述）
    'Liushusaurus':        ('柳树蜥', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 辽西义县组（125–121）；已知 8 件标本，多件保存软体印痕；**尾椎上有成排棘刺**（种名 acanthocaudata 即「棘尾」）（Evans & Wang 2010, J. Syst. Palaeontol. 8:81）
    'Xianglong':           ('翔龙', 0.05, 'insect', 1, '有鳞类', 'analog'),  # 辽西义县组朱城子段（巴列姆期 126–124）；**滑翔蜥蜴**：每侧 8 根超长肋支撑皮膜，滑翔方式与现生飞蜥（Draco）趋同；正模 LPM 000666 是一具完整骨架带皮膜印痕（Li et al. 2007, PNAS 104:5507）
    'Manchurochelys':      ('满洲龟', 1, 'omni', 0, '龟类', 'clade'),  # 辽西义县组尖山沟与金刚山段（125–121）；1942 年据「满洲国」命名；曾归入中国龟科，现多置于大贝氏龟科；**是义县组最常见的龟之一，但完整标本罕见**（Endo & Shikama 1942；Tong, Ji & Ji 2004）
    'Ordosemys':           ('鄂尔多斯龟', 0.5, 'omni', 0, '龟类', 'clade'),  # 辽西义县组尖山沟段（125–121）；**隐颈龟类**，背甲扁平、具侧窗；本属另有产自内蒙古罗汉洞组与蒙古 Khulsangol 的种，本单元只收义县组的 O. liaoxiensis（Brinkman & Peng 1994；Tong, Ji & Ji 2004, Am. Mus. Novit. 3438）
    'Xiaochelys':          ('', 0.3, 'omni', 0, '龟类', 'clade'),  # 内蒙古宁城义县组（早白垩 125–121）；**中国龟科**，2015 年据一件完整骨架命名，是最基干的冠群龟类之一；中文名未核到可靠出处，留空（Zhou & Rabi 2015, Scientific Reports 5:16299）
    # ── 亚洲第七辑：九佛堂组反鸟类（辽西，早白垩；本单元后移至 118 帧）──────
    # 热河第四轮。九佛堂组库外 92 个属名里鸟占 60 余个，本轮先做反鸟类 28 个，
    # 今鸟型类与非鸟脊椎留下轮。**Aberratiodontus 是 Yanornis 的异名、
    # Camptodontornis 与 Shengjingornis 都是 Longipteryx 的异名**，均不单列。
    'Alethoalaornis':      ('', 0.1, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组（阿普特期）；反鸟类，仅一件骨架；维基无条目，中文名与双名按 PBDB 记录取 A. agitornis
    'Bohaiornis':          ('渤海鸟', 0.5, 'carn', 0, '鸟类', 'species'),  # 辽西九佛堂组（120）；**渤海鸟科的模式属**，体型在反鸟类中偏大，吻部相对宽；正模保存一对带状尾羽；曾被报道腹内有大型胃石并推断为掠食性，2021 年复检认为是死后形成的矿物结核（Hu et al. 2011；Liu et al. 2021）
    'Boluochia':           ('波罗赤鸟', 0.15, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组波罗赤（120）；长翼鸟科，正模保存很差，2010 年复检认为与幼年 Longipteryx 几乎无法区分，只靠第四跖骨外张保留属的地位（Zhou 1995；O'Connor et al. 2010）
    'Brevirostruavis':     ('短嘴鸟', 0.05, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组（120–113）；反鸟类，**舌器超长（基舌骨约为头长的 2 倍）**，被解释为像啄木鸟或太阳鸟那样探取花蜜与昆虫；吻部却很短（Li et al. 2021, J. Anat. 240:627）
    'Chiappeavis':         ('契氏鸟', 0.2, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组建昌（120）；鹏鸟科，正模是亚成体，**尾羽呈扇形、能产生升力**；前颌骨异常大（种名 magnapremaxillo 即「大前颌」）（O'Connor et al. 2016）
    'Chongmingia':         ('重明鸟', 0.3, 'omni', 0, '鸟类', 'species'),  # 辽西九佛堂组朝阳（121–113）；基干尾综骨类，**保留原始肩带与胸骨**，是早期鸟类形态分异的关键标本；属名取自《山海经》的重明鸟（Wang et al. 2016, Sci. Rep. 6:19700）
    'Chromeornis':         ('乐队鸟', 0.05, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组（120）；长翼鸟科的小型成员，正模石板与对板上保存了大部分关节连接的骨架，食管区有一团胃石（作者认为可能是病死前试图吐出）（O'Connor et al. 2025）
    'Cratonavis':          ('克拉通鷔', 0.2, 'insect', 1, '鸟类', 'species'),  # 辽西九佛堂组（120）；尾综骨类，**头骨像恐龙、肩带像鸟**——枕部与方颧骨保留非鸟兽脚类的形态，而肩胛与喙突已高度特化（Li et al. 2023, Nat. Ecol. Evol. 7:20）
    'Dapingfangornis':     ('大平房鸟', 0.15, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组大平房（120）；反鸟类，胸骨同时具长、短两种侧突，鼻孔处有一枚独特的刺状突（Li et al. 2006）
    'Eocathayornis':       ('始华夏鸟', 0.08, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组波罗赤（120）；反鸟类，**比华夏鸟与中华鸟更基干**；正模骨骼仅存印痕（Zhou 2002, JVP 22:49）
    'Fortunguavis':        ('', 0.1, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组（阿普特期）；反鸟类，属名「强壮爪」指其粗壮的脚爪；维基无条目，中文名留空（Wang et al. 2014）
    'Gracilornis':         ('纤细鸟', 0.1, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组朝阳（阿普特期）；华夏鸟科的反鸟类，属名指其纤细的骨架；正模为近完整的头骨与头后骨架（Li & Hou 2011）
    'Houornis':            ('侯氏鸟', 0.1, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组（120）；反鸟类，原名 Cathayornis caudatus，2015 年独立成属；曾被当作疑名（Wang & Liu 2015）
    'Huoshanornis':        ('火山鸟', 0.08, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组朝阳（120）；反鸟类，胸骨与腰带特征把它放在华夏鸟科附近（Wang et al. 2010, Condor 112:432）
    'Imparavis':           ('奇异鸟', 0.2, 'omni', 0, '鸟类', 'species'),  # 辽西九佛堂组（120）；**已知第一种无齿的反鸟**——反鸟类普遍保留牙齿，本属上下颌完全无齿，说明「无齿化」在反鸟类中独立发生过（Wang et al. 2024, Cret. Res. 159:105867）
    'Longipteryx':         ('长翼鸟', 0.15, 'pisc', 0, '鸟类', 'species'),  # 辽西九佛堂组朝阳（120.3）；**长翼鸟科的模式属**，吻长超过头长之半、前端有粗壮的锥形齿，2023 年的功能形态分析把它排在鱼食—食虫之间（Zhang et al. 2001；Clark et al. 2023, PeerJ 11:e15139）
    'Longusunguis':        ('长爪鸟', 0.3, 'carn', 0, '鸟类', 'species'),  # 辽西九佛堂组（120.3）；渤海鸟科，体型较大、爪长，与 Parabohaiornis 同批命名（Wang et al. 2014）
    'Monoenantiornis':     ('孤反鸟', 0.1, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组四合当（早白垩）；反鸟类，正模为一件亚成体，用于讨论反鸟类的骨骼发育序列（Hu & O'Connor 2017）
    'Parabohaiornis':      ('副渤海鸟', 0.3, 'carn', 0, '鸟类', 'species'),  # 辽西九佛堂组（120.3）；渤海鸟科，与 Longusunguis 同批命名，构成该科的副渤海鸟—长爪鸟支（Wang et al. 2014）
    'Pengornis':           ('鹏鸟', 0.5, 'omni', 0, '鸟类', 'species'),  # 辽西九佛堂组大平房（120）；**鹏鸟科的命名属**，已知最大的早白垩反鸟类之一；肱骨头、肩峰与前颈椎的性状此前只见于今鸟型类，因此被用来质疑反鸟类是否为单系（Zhou, Clarke & Zhang 2008）
    'Piscivorenantiornis': ('食鱼反鸟', 0.15, 'pisc', 0, '鸟类', 'species'),  # 辽西九佛堂组（120）；**已知第一种确证食鱼的反鸟类**：腹腔内保存鱼骨，喙部形态与现生鱼食鸟类趋同（Wang, Zhou & Sullivan 2016；Wang & Zhou 2017, JVP 37:e1278702）
    'Pterygornis':         ('翼鸟', 0.08, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组大平房（阿普特期）；反鸟类，正模保存翼部软体与羽毛（Wang et al. 2016）
    'Rapaxavis':           ('抓握鸟', 0.1, 'insect', 1, '鸟类', 'species'),  # 辽西九佛堂组（阿尔布早期）；长翼鸟科，**脚趾能像现生鸟类一样抓握**，正模 DMNH D2522 保存近乎完整；属名 rapax+avis 即「抓握之鸟」（Morschhauser et al. 2009；O'Connor et al. 2011）
    'Xiangornis':          ('', 0.1, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组大平房（阿普特期 120）；反鸟类，正模只有左翼与相邻的肩带、胸骨；维基数据的 zh 标签不成词，留空（Hu et al. 2012, JVP 32:639）
    'Yangavis':            ('杨氏鸟', 0.25, 'omni', 0, '鸟类', 'species'),  # 辽西九佛堂组（阿普特期）；孔子鸟科，是本科在九佛堂组的代表，前肢比例显示比孔子鸟更强的飞行能力（Wang & Zhou 2018）
    'Yuanchuavis':         ('', 0.2, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组（120–113）；鹏鸟科，**尾羽呈高度递变的扇状并带一对超长中央尾羽**，与现生雄太阳鸟的「飘带尾」趋同；黑素体分析显示中央尾羽深色（Wang et al. 2021, Curr. Biol. 31:4845）
    'Yuanjiawaornis':      ('原家洼鸟', 0.4, 'omni', 0, '鸟类', 'species'),  # 辽西九佛堂组（早白垩）；体型较大的反鸟类，头骨缺失、也无羽毛保存，系统位置未定（Hu et al. 2015）
    'Zhouornis':           ('', 0.4, 'omni', 1, '鸟类', 'species'),  # 辽西九佛堂组（阿普特期）；大型反鸟类，正模保存了反鸟类中罕见的完好头骨，为本科的颅骨解剖提供了基准（Zhang et al. 2013, JVP 33:1176）；维基 zh 标签「周氏鳡」是鱼名，明显错配，留空
    # ── 亚洲第八辑：九佛堂组非鸟脊椎（翼龙 12 + 龟 3 + 蜥 1 + 离龙 1 + 哺乳 2）
    # Huaxiapterus 是 Sinopterus 的异名、Longchengpterus 是 Nurhachius 的异名，均不单列；
    # Liaoxitriton 的 zhongjiani 种记在义县组（124），与本单元窗口不相交，排除。
    'Chaoyangopterus':     ('朝阳翼龙', 1, 'carn', 0, '翼龙类', 'clade'),  # 辽西九佛堂组大平房（120）；**朝阳翼龙科的模式属**，无齿、颈椎细长，体型中等（Wang & Zhou 2003）
    'Eoazhdarcho':         ('始神龙翼龙', 1.5, 'carn', 0, '翼龙类', 'clade'),  # 辽西九佛堂组朝阳（120）；朝阳翼龙科，属名意为「 dawn Azhdarcho」，是神龙翼龙类在早白垩的早期代表（Lü & Ji 2005）
    'Forfexopterus':       ('剪嘴翼龙', 3, 'pisc', 0, '翼龙类', 'clade'),  # 辽西九佛堂组（121–119）；梳颌翼龙科，**吻端不成匙形、也无头脊**，牙齿比其他梳颌翼龙更弯；翼指四节指骨的相对长度在全科中独一无二（Jiang et al. 2016）
    'Guidraco':            ('鬼龙', 8, 'pisc', 0, '翼龙类', 'clade'),  # 辽西九佛堂组（120）；**鸟掌翼龙科**，属名「鬼 + 龙」；颅骨高、牙齿粗大，与巴西的早白垩翼龙高度相似，是「中国—巴西早白垩翼龙动物群相近」的主要证据（Wang et al. 2012）
    'Hongshanopterus':     ('红山翼龙', 2, 'carn', 0, '翼龙类', 'clade'),  # 辽西九佛堂组大平房（阿普特期）；**帆翼龙科**，翼展 1.8–1.9 m，上颌约 36 枚三角扁平的齿；在该科中位置最基干（齿列超过颅骨前 1/3、部分齿向后倾）（Wang et al. 2008）
    'Ikrandraco':          ('伊卡兰翼龙', 3, 'pisc', 0, '翼龙类', 'clade'),  # 辽西九佛堂组（120）与英国 Cambridge Greensand；**下颌有龙骨状脊**（属名取自《阿凡达》里的伊卡兰），可能用于在水面掠食时稳定下颌（Wang et al. 2014；2020 年把英国的 Ornithocheirus machaerorhynchus 并入）
    'Jidapterus':          ('吉大翼龙', 1, 'carn', 0, '翼龙类', 'clade'),  # 辽西九佛堂组朝阳（122.1）；朝阳翼龙科，**无齿**（种名 edentus 即「无齿」），属名取自吉林大学（Dong, Sun & Wu 2003）
    'Liaoningopterus':     ('辽宁翼龙', 15, 'pisc', 0, '翼龙类', 'clade'),  # 辽西九佛堂组朝阳（120）；**鸟掌翼龙科**，翼展约 5 m，是热河最大的翼龙之一；头骨长、齿粗大（Wang & Zhou 2003）
    'Liaoxipterus':        ('辽西翼龙', 2, 'carn', 0, '翼龙类', 'clade'),  # 辽西九佛堂组朝阳（120）；帆翼龙科，正模是一件下颌，**齿少而粗、吻短**（种名 brachyognathus 即「短颌」）（Dong & Lü 2005）
    'Linlongopterus':      ('林龙翼龙', 2, 'pisc', 0, '翼龙类', 'clade'),  # 辽西九佛堂组（120）；翼手喙龙类，仅知部分颅骨与下颌（Rodrigues et al. 2015）
    'Shenzhoupterus':      ('神州翼龙', 1, 'carn', 0, '翼龙类', 'clade'),  # 辽西九佛堂组（120）；朝阳翼龙科，**头骨高、眼眶大、无齿**，颈椎短（Lü et al. 2008）
    'Vesperopterylus':     ('黄昏翼龙', 0.03, 'insect', 1, '翼龙类', 'clade'),  # 辽西九佛堂组建昌喇嘛洞（122.1）；**无尾颌翼龙科在地质上最年轻的成员**：第一趾反转、爪强弯，能攀握树枝；尾相对短，介于无尾的热河翼龙与长尾的树翼龙之间（Lü et al. 2017）
    'Jeholochelys':        ('', 0.5, 'omni', 0, '龟类', 'clade'),  # 辽西九佛堂组四合当（早白垩）；**中国龟科**，正模与另外六具骨架一起描述（五具近完整）；**多指节现象**（第五趾多一节指骨），与现生鳖类趋同，指示水生适应（Shao et al. 2018, PeerJ 6:e5371）
    'Liaochelys':          ('辽龟', 0.5, 'omni', 0, '龟类', 'clade'),  # 辽西九佛堂组建昌喇嘛洞（早白垩）；中国龟科，背甲低平（Zhou 2010）
    'Perochelys':          ('', 1, 'omni', 0, '龟类', 'clade'),  # 辽西九佛堂组喇嘛洞（阿普特期）；**热河生物群第一种鳖类（soft-shelled turtle）**，甲壳退化、边缘柔软（Li, Joyce & Liu 2015）
    'Indrasaurus':         ('因陀罗蜥', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 辽西九佛堂组（120）；**正模是从一只小盗龙的胃里取出来的**——整只被吞下的蜥蜴；属名取自吠陀神话中被巨龙吞下的因陀罗（O'Connor et al. 2019, Curr. Biol. 29:2423）
    'Liaoxisaurus':        ('辽西龙', 3, 'pisc', 0, '离龙类', 'clade'),  # 辽西九佛堂组朝阳（早白垩）；**离龙类**（鳄形但非鳄），部分骨架，吻长、牙齿尖（Gao et al. 2005）
    'Lactodens':           ('', 0.05, 'insect', 0, '哺乳形类', 'analog'),  # 辽西九佛堂组（120）；小型哺乳形类，仅知牙齿；维基无条目，中文名留空（PBDB 记 L. sheni）
    'Liaoconodon':         ('辽尖齿兽', 0.1, 'carn', 0, '哺乳形类', 'analog'),  # 辽西九佛堂组喇嘛洞小台子（120）；**真三尖齿兽类**，正模 IVPP V16051 是近完整的骨架与头骨；**半水生**：身体长、四肢呈桨状；它的听骨保留了哺乳动物中耳演化的过渡状态（Meng, Wang & Li 2011, Nature 472:181）
    # ── 亚洲第十辑：九佛堂组今鸟型类与收尾（辽西，早白垩；本单元后移至 118 帧）──
    # 热河收口。今鸟型类 15 个、反鸟类 8 个、长尾鸟类 2 个。
    # **Juehuaornis / Dingavis / Changzuiornis 三者 2016 年被提出可能同属**
    # （Juehuaornis 命名最早、有优先权），尚未正式异名化；按 Sapeornis/Omnivoropteryx
    # 同口径只收 Juehuaornis，另两个记 `~`，避免同一只鸟在游戏里出现三次。
    'Juehuaornis':         ('觉华鸟', 0.3, 'pisc', 0, '鸟类', 'species'),  # 辽西凌源九佛堂组（阿普第期 122.1）；**吻长占头骨全长 70% 以上**，前颌骨前端尖而下钩、向前超出下颌；前后肢近等长，仅上颌骨与齿骨有齿（Wang, Wang & Hu 2015, Global Geology 2015(1):7）
    'Chaoyangia':          ('朝阳鸟', 0.35, 'omni', 0, '鸟类', 'species'),  # 辽西朝阳九佛堂组（120）；**朝阳鸟科的模式属**，正模 IVPP V9934 只有脊椎、肋骨、腰带与股骨；无齿、具喙，1993 年命名时是最早的今鸟型类之一（Hou & Zhang 1993；O'Connor & Zhou 2012 重新描述）
    'Iteravis':            ('旅鸟', 0.3, 'omni', 0, '鸟类', 'species'),  # 辽西九佛堂组（125–120）；属名意为「旅途之鸟」；**产自一个以今鸟型类为主的产地**（与通常反鸟占多数的热河其他点不同），这点是它最重要的信息（Zhou, O'Connor & Wang 2014, Chin. Sci. Bull. 59:5366）
    'Jianchangornis':      ('建昌鸟', 0.4, 'omni', 0, '鸟类', 'species'),  # 辽西建昌九佛堂组（120）；基干今鸟型类，**上下颌均有细齿**（种名 microdonta 即「细齿」）；正模保存胃区内容物（Zhou, Zhang & Li 2009, 古脊椎动物学报 47:299）
    'Mengciusornis':       ('孟子鸟', 0.3, 'omni', 0, '鸟类', 'species'),  # 辽西九佛堂组（阿普第期）；**叉尾鸟科（Schizoouridae）**，与 Schizooura 同科，**保留牙齿**（种名 dentatus 即「有齿」），说明该科在无齿的叉尾鸟之外还有有齿成员（Wang et al. 2019）
    'Parahongshanornis':   ('副红山鸟', 0.08, 'insect', 0, '鸟类', 'species'),  # 辽西朝阳元家洼九佛堂组（中阿普第期 120）；红山鸟科，**该科已知最年轻的成员**；股骨仅 24 mm，胸骨全长具龙骨突、后缘两对深凹（Li, Wang & Hou 2011, 古脊椎动物学报 49:195）
    'Piscivoravis':        ('食鱼鸟', 0.4, 'pisc', 0, '鸟类', 'species'),  # 辽西九佛堂组（阿普第期 120）；**胃区保存鱼类遗骸**，是热河极少数直接证据的鱼食鸟类；系统位置比 Archaeorhynchus 更进步，与 Jianchangornis、Patagopteryx 构成多分支（Zhou, Zhou & O'Connor 2013, Hist. Biol. 26:608）
    'Schizooura':          ('叉尾鸟', 0.3, 'omni', 0, '鸟类', 'species'),  # 辽西九佛堂组（120）；**叉尾鸟科的命名属**：尾综骨深叉状；**无齿具喙**，被解释为地面觅食者（种名 lii 纪念李传夔）（Zhou, Zhou & O'Connor 2012, 古脊椎动物学报 50:9）
    'Shuilingornis':       ('水灵鸟', 0.2, 'pisc', 0, '鸟类', 'species'),  # 辽西建昌九佛堂组（阿普第期）；**甘肃鸟科（Gansuidae）**，与 Gansus 同科，是已知最早的**半水生鸟类**之一；近完整关联骨架（Wang et al. 2025, Cret. Res. 166:106014）
    'Similiyanornis':      ('似燕鸟', 0.3, 'omni', 0, '鸟类', 'species'),  # 辽西九佛堂组（阿普第期）；**燕鸟科（Yanornithidae）**，属名即「似燕鸟」；胸骨相对短（种名 brevipectus 即「短胸」）；与 Abitusavis 同批命名，用于厘定燕鸟科的范围（Wang et al. 2020, J. Syst. Palaeontol. 18:1805）
    'Songlingornis':       ('松岭鸟', 0.3, 'omni', 0, '鸟类', 'species'),  # 辽西九佛堂组（120）；**松岭鸟科（Songlingornithidae）的模式属**，与 Yanornis、Yixianornis 构成一个支系；有学者主张它与 Yanornis 同属（若如此 Yanornis 应并入本属），但未被普遍接受（Hou 1997；Clarke et al. 2006）
    'Yixianornis':         ('义县鸟', 0.3, 'omni', 0, '鸟类', 'species'),  # 辽西朝阳九佛堂组（早阿普第期 120）；正模保存**完好的羽毛印痕**，包括廓羽与尾羽；种名纪念葛利普（Amadeus Grabau）；与 Yanornis、Songlingornis 同支（Zhou & Zhang 2001）
    'Gansus':              ('甘肃鸟', 0.3, 'pisc', 0, '鸟类', 'species'),  # 甘肃玉门下沟组（属型 G. yumenensis）与辽西九佛堂组（G. zheni）；**已知最早的鸟胸类之一**，也是最早具**脚蹼**的鸟类——后肢形态与现生潜鸟、䴙䴘趋同；本单元只收九佛堂的 G. zheni（Hou & Liu 1984；Liu et al. 2014, Zootaxa 3884:253）
    'Kunpengornis':        ('鲲鹏鸟', 0.4, 'pisc', 0, '鸟类', 'species'),  # 辽西九佛堂组（阿普第期）；**2026 年命名**，近完整关联骨架；**腹腔内保存鱼骨**，是该论文所说「食鱼鸟类第一次辐射」的代表；属名取自《庄子》的鲲鹏（Huang et al. 2026, Cret. Res. 179:106244）
    'Zhongjianornis':      ('锺健鸟', 0.3, 'omni', 0, '鸟类', 'species'),  # 辽西建昌九佛堂组（120）；**无齿具喙**、鸽大小；正模 IVPP V15900 是完整骨架（仅缺几节尾椎）；属名纪念杨钟健（Zhou, Zhang & Li 2010）
    'Largirostrornis':     ('大嘴鸟', 0.2, 'pisc', 0, '鸟类', 'species'),  # 辽西九佛堂组（120.3±0.7）；反鸟类，头骨约 32 mm，齿骨与前颌骨各 6 枚齿；**躯干比当时已知的任何反鸟都长**；有作者主张它是 Cathayornis yandica 的次异名（Hou 1997；Zhou & Wang 2010）
    'Longchengornis':      ('龙城鸟', 0.15, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组（120）；反鸟类，仅一件标本；同样有作者主张它是 Cathayornis yandica 的次异名（Hou 1997；Zhou & Wang 2010）
    'Linyiornis':          ('临沂鸟', 0.08, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组（早白垩）；反鸟类，**三维保存**的骨架，并保存**卵泡**——据此推断其繁殖策略；属名中的 Linyi 是辽宁的产地地名（王敏等 2016, JVP 36:e1054496）
    'Musivavis':           ('镶嵌鸟', 0.15, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组（阿普第期 122–118.9）；真反鸟类，属名「镶嵌」指其性状组合介于渤海鸟科与其他反鸟类之间；系统分析把它放在比渤海鸟科更基干的位置（Wang et al. 2022, J. Paleontol. 96:961）
    'Neobohaiornis':       ('新渤海鸟', 0.3, 'carn', 0, '鸟类', 'species'),  # 辽西喇嘛洞九佛堂组（阿普第期约 119）；**渤海鸟科**，保存完好的骨架与羽毛印痕；它的体型明显小于其他渤海鸟类，被解释为该科晚期的「小型化」（Shen et al. 2024）
    'Parapengornis':       ('副鹏鸟', 0.5, 'carn', 0, '鸟类', 'species'),  # 辽西凌源九佛堂组（120）；**鹏鸟科**，正模 IVPP V18687 近完整并保存廓羽；牙齿细长、收缩、尖端后弯；2015 年据尾综骨宽大推断它能垂直攀附树干（后来 Wang & O'Connor 2017 与 Zelenkov 2017 都质疑「像啄木鸟」的复原，改与现生王鹟类的尾羽相比）（Hu et al. 2015, PLOS ONE 10:e0126791）
    'Sinornis':            ('中华鸟', 0.05, 'insect', 0, '鸟类', 'species'),  # 辽西朝阳九佛堂组（120）；**1992 年命名时是最完整的早期鸟类骨架**：麻雀大小，兼具 Archaeopteryx 式的原始性状（可动的手部带爪、耻骨具足）与进步性状；种名 santensis 取自朝阳县旧称「三塔」（Sereno & Rao 1992）
    'Shangyang':           ('上羊鸟', 0.05, 'insect', 0, '鸟类', 'species'),  # 辽西九佛堂组（120）；反鸟类，**左右前颌骨完全愈合**（含额突）——这一「进步」性状此前被认为只出现在晚白垩的进步今鸟型类中，本属证明它在反鸟类里平行演化；胸骨具一对前外侧突（王敏、周忠和 2019, J. Syst. Palaeontol. 17:1079）
    'Kompsornis':          ('优雅鸟', 0.5, 'omni', 0, '鸟类', 'species'),  # 辽西九佛堂组（120）；**热河鸟形类（Jeholornithiformes）**，与 Jeholornis 近缘但骨骼愈合方式与生长速率不同；长尾、长翼、几乎无齿（Wang et al. 2020）
    'Neimengornis':        ('内蒙鸟', 0.5, 'omni', 0, '鸟类', 'species'),  # 辽西九佛堂组（阿普第期）；**热河鸟形类**，正模 IMMNH-PV00122 是单一标本；属名意为「内蒙古之鸟」（Wang et al. 2021）
    # ── 蒙古第一辑：奈梅格特组（蒙古南戈壁，马斯特里赫特 72–66）──────────
    # 此前只有 10 个明星属。库外 42 个属名里：蛋化石 9、现生鱼与鳖 2、线虫同名属 1、
    # 异名 1（Nomingia=Elmisaurus）、错层 2（Shamosuchus→Djadokhta、Tsaotanemys→民和组），
    # 其余 28 个本轮全收。
    'Adasaurus':           ('恶灵龙', 60, 'carn', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；驰龙科，**镰刀爪明显小而钝**（功能退化），泪骨后弯；体长 2.4–3.5 m、体重 36–87 kg（Barsbold 1983；2010 年修订归入伶盗龙亚科）
    'Anserimimus':         ('似鹅龙', 150, 'omni', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；似鸟龙科，**前肢比同科其他成员更强壮**，属名「鹅的模仿者」；推测为杂食（Barsbold 1988）
    'Avimimus':            ('拟鸟龙', 15, 'omni', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；**窃蛋龙类**，1981 年命名时因「鸟一样的特征」得名；已知多具骨架，可能群居；有作者据前肢与胸骨推断它接近飞行能力（Kurzanov 1981；Funston et al. 2018 增补 A. nemegtensis）
    'Bagaraatan':          ('小掠龙', 100, 'carn', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；属名在蒙古语里是「小 + 猛兽」；仅知下颌与部分颅后，系统位置在暴龙超科与虚骨龙类之间反复；估长 3–4 m（Osmólska 1996）
    'Borogovia':           ('无聊龙', 20, 'carn', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；伤齿龙科，属名取自《爱丽丝梦游仙境》里的「Borogoves」；仅知一条后肢，**第二趾不能过度后伸**，与同科其他成员不同（Osmólska 1987）
    'Elmisaurus':          ('单足龙', 40, 'omni', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（约 70 Ma）；**近颌龙科**，属名「脚掌之蜥」，正模是跖骨与腕骨；**Nomingia gobiensis 已被并入本属**（维基 taxobox 与 PBDB 记录均已合并），故不单列（Osmólska 1981；Currie et al. 2016）
    'Gobiraptor':          ('戈壁盗龙', 5, 'omni', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（72–70）；窃蛋龙科，正模 MPC-D 102/111 是一具**幼体**的不完整骨架；系统分析显示它与同域的窃蛋龙类都不近缘（Lee et al. 2019, PLOS ONE 14:e0210867）
    'Nemegtomaia':         ('耐梅盖特母龙', 40, 'omni', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组与巴伦戈约特组（72–70）；**窃蛋龙科**，属名原为 Nemegtia（被占用）→ Nemegtomaia，「母龙」指窃蛋龙类有孵卵行为；2007 年发现一具**伏在蛋巢上**的标本，骨架上有皮蠹啃食痕迹；体长约 2 m；是窃蛋龙亚科中唯一有头脊的成员（Lü et al. 2004/2005）
    'Nemegtonykus':        ('耐梅盖特爪龙', 5, 'insect', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；**阿瓦拉慈龙科**，是该组继 Mononykus 之后的第二个阿瓦拉慈龙类；维基标签作「纳摩盖吐爪龙」，此处按同组 Nemegtomaia、Nemegtemys 的译名统一（Lee et al. 2019, Sci. Rep. 9:15493）
    'Oksoko':              ('', 100, 'omni', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；**窃蛋龙科**，属名取自雅库特神话的三头鹰 Öksökö；正模是一个多具个体的化石块，**前肢只剩两指**（窃蛋龙类普遍三指），是该类群指骨减少的证据；中文维基标签「获救三头鹰龙」不成词，留空（Funston et al. 2020）
    'Rinchenia':           ('瑞钦龙', 20, 'omni', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；窃蛋龙科，原名 Oviraptor mongoliensis（Barsbold 1986），1997 年独立成属；属名纪念蒙古学者 Byambyn Rinchen（Barsbold 1997）
    'Saurornithoides':     ('蜥鸟龙', 40, 'carn', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（约 75 Ma）；**伤齿龙科**，1924 年由 Osborn 命名，是亚洲第一个伤齿龙类；**听觉与视觉发达**，内耳半规管与现生夜行鸟类趋同（Osborn 1924；Norell et al. 2009 修订）
    'Tochisaurus':         ('鸵鸟龙', 30, 'carn', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；伤齿龙科，属名「鸵鸟之蜥」——跖骨**功能上只有两趾承重**，与鸵鸟趋同；正模 PIN 551-224 只有一条左跖骨（长 242 mm，是亚洲伤齿龙类中较大的）（Kurzanov & Osmólska 1991）
    'Zanabazar':           ('扎纳巴扎尔龙', 100, 'carn', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；**已知最大、最衍化的伤齿龙类之一**，正模含颅骨、脊椎与右后肢；原名 Saurornithoides junior（Barsbold 1974），2009 年独立成属；属名纪念蒙古活佛扎纳巴扎尔（Norell et al. 2009, Am. Mus. Novit. 3654）
    'Barsboldia':          ('巴思钵氏龙', 5000, 'herb', 1, '鸟脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；**鸭嘴龙科**，仅知部分脊椎、骨盆与肋骨；神经棘异常高，是它独立成属的主要依据；属名纪念蒙古古生物学家 Rinchen Barsbold（Maryańska & Osmólska 1981）
    'Homalocephale':       ('平头龙', 30, 'herb', 0, '鸟脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；**厚头龙类**，颅顶平坦（属名「平的头」），体长 1.8 m；曾被当作 Prenocephale 的幼体，后来幼体标本证明两者不同（Maryańska & Osmólska 1974）
    'Prenocephale':        ('倾头龙', 40, 'herb', 0, '鸟脚类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；**厚头龙类**，颅顶前倾（属名「倾斜的头」），正模 ZPAL MgD-I/104；与 Homalocephale 同域共存（Maryańska & Osmólska 1974）
    'Gravemys':            ('', 2, 'omni', 0, '龟类', 'clade'),  # 蒙古巴伦戈约特组与奈梅格特组（83.6–66）；林得霍姆龟科，维基无条目，中文名留空（PBDB 记 G. barsboldi）
    'Kuhnemys':            ('', 1, 'omni', 0, '龟类', 'clade'),  # 蒙古奈梅格特组（K. breviplastra）与巴彦希雷组（K. orlovi）；**鳖科**，属级跨早白垩—晚白垩，本单元只收奈梅格特的种；维基无条目，中文名留空
    'Mongolemys':          ('', 3, 'omni', 0, '龟类', 'clade'),  # 蒙古奈梅格特组（M. elegans，该组最常见的龟）与早白垩的 Dzunbain 组；林得霍姆龟科；维基无条目，中文名留空（PBDB 27 条记录）
    'Mongolochelys':       ('', 20, 'herb', 0, '龟类', 'clade'),  # 蒙古奈梅格特组（M. efremovi）；**四川龟科**，甲壳厚实、体型大，多被视为陆生；维基无条目，中文名留空（PBDB 12 条记录）
    'Nemegtemys':          ('', 1, 'omni', 0, '龟类', 'clade'),  # 蒙古奈梅格特组（马斯特里赫特）；**鳖科（Cyclanorbinae 亚科）**，甲壳退化；维基无条目，中文名留空（Danilov et al. 2014）
    'Altanulia':           ('奥谭蛙', 0.05, 'insect', 0, '两栖类', 'analog'),  # 蒙古奈梅格特组；盘舌蟾科（Discoglossidae）蛙类，仅知零散骨骼；属级年代 PBDB 记 99.6–65.5（跨格），本单元只取晚白垩段（Gubin 1993）
    'Buginbaatar':         ('', 0.5, 'herb', 0, '哺乳形类', 'analog'),  # 蒙古奈梅格特组 Bügiyn Tsav（早马斯特里赫特 70）；**多瘤齿兽类**，是蒙古白垩纪唯一不属于柱齿兽超科的多瘤齿兽；据牙齿尺寸略大于体重 0.8–1 kg 的 Valenopsalis；属名含「baatar」（蒙古语英雄）；维基无中文名，留空（Kielan-Jaworowska & Sochava 1969）
    'Gobipteryx':          ('戈壁鸟', 0.1, 'omni', 0, '鸟类', 'species'),  # 蒙古奈梅格特组（75–71）；**反鸟类**，1974 年命名时被当作古颚类；正模是颅骨，另有保存胚胎的蛋化石归入本属；**无齿**；Nanantius valifanovi 是它的异名（Elżanowski 1974；Chiappe et al. 2001）
    'Gurilynia':           ('格日勒鸟', 0.5, 'carn', 0, '鸟类', 'species'),  # 蒙古奈梅格特组 Gurilyn Tsav（70–66）；**反鸟类中体型较大的一种**，仅知零散骨骼（Kurochkin 1999；Clarke & Norell 2004 复核）
    'Teviornis':           ('特维鸟', 1, 'omni', 0, '鸟类', 'species'),  # 蒙古奈梅格特组（约 70）；**雁形目鸭科**（Presbyornithidae），与 Vegavis 并列为已知最早的新鸟亚纲之一；仅知一条跗跖骨（Kurochkin, Dyke & Karhu 2002）
    'Brodavis':            ('布氏鸟', 0.5, 'pisc', 0, '鸟类', 'species'),  # 蒙古奈梅格特组（B. mongoliensis，马斯特里赫特）；**黄昏鸟目**，但该属是**已知唯一的淡水黄昏鸟**（文献原话 first freshwater hesperornithiform），骨硬化程度低、可能保留部分飞行能力；不属海生类群（Martin, Kurochkin & Tokaryk 2012, Palaeoworld 21:59）
    # ── 蒙古第二辑：扎多赫塔组（蒙古南戈壁，坎潘晚奥 75–71）──────────────
    # 此前只有 5 个明星属。库外 83 个属名里：蛋化石 8、蜥蜴 39、哺乳 15，
    # 本轮先做恐龙/鳄/龟/蛙/鸟 22 个，蜥蜴与哺乳留下轮。
    'Aepyornithomimus':    ('似象鸟龙', 100, 'omni', 0, '兽脚类', 'clade'),  # 蒙古扎多赫塔组（坎潘 75）；似鸟龙科，属名「似象鸟」（Aepyornis 是马达加斯加的隆鸟）；正模 MPC-D 100/130 只知跖骨（Chinzorig et al. 2017）
    'Almas':               ('阿玛斯龙', 15, 'carn', 0, '兽脚类', 'clade'),  # 蒙古 Ukhaa Tolgod 扎多赫塔组（75–71）；**伤齿龙科**，属名取自蒙古民间传说中的「阿玛斯」（野人）；正模 IGM 100/1323 是部分关联骨架（Pei et al. 2017, Am. Mus. Novit. 3889）
    'Archaeornithoides':   ('原鸟形龙', 1, 'carn', 0, '兽脚类', 'clade'),  # 蒙古扎多赫塔组（约 75）；**仅知一件破碎的幼体头骨**，1992 年命名时被认为是「最早的鸟类近亲」；后来的分析在伤齿龙科、近鸟龙类与虚骨龙类之间反复，甚至有人认为它是被哺乳类啃咬过的幼体（Elżanowski & Wellnhofer 1992；Bever & Norell 2009）
    'Gobivenator':         ('戈壁猎龙', 20, 'carn', 0, '兽脚类', 'clade'),  # 蒙古扎多赫塔组（坎潘晚期 72）；**伤齿龙科**，正模 MPC-D 100/86 是**已知最完整的晚白垩伤齿龙标本**，腭部结构保存极佳（Tsuihiji et al. 2014, Naturwissenschaften 101:131）
    'Halszkaraptor':       ('哈兹卡盗龙', 1, 'pisc', 0, '兽脚类', 'clade'),  # 蒙古扎多克赫塔组（75–71）；**半水生驰龙科**：吻长、牙齿细密、颈椎多而短、前肢似桨，被复原成像现生秋沙鸭那样在水中捕食；属名纪念波兰古生物学家 Halszka Osmólska；2020 年后有作者质疑「半水生」的推断（Cau et al. 2017, Nature 552:395）
    'Khaan':               ('可汗龙', 20, 'omni', 0, '兽脚类', 'clade'),  # 蒙古 Ukhaa Tolgod 扎多赫塔组（75–71）；**窃蛋龙科**，属名在蒙古语里是「可汗」；正模 IGM 100/1127 与另一具标本被昵称为「罗密欧与朱丽叶」，两者死于同一地点（Clark, Norell & Barsbold 2001）
    'Mahakala':            ('大黑天龙', 0.5, 'carn', 0, '兽脚类', 'clade'),  # 蒙古扎多赫塔组（约 75–80）；**半鸟龙亚科（Halszkaraptorinae）的命名属**，是最基干的驰龙科之一；体型极小（估 <1 kg），作者据此提出「小型化在飞行能力之前就已出现」；属名取自藏传佛教的护法神大黑天（Turner et al. 2007）
    'Shri':                ('吉祥龙', 5, 'carn', 0, '兽脚类', 'clade'),  # 蒙古巴伦戈约特组（S. devi，2021）与扎多赫塔组（S. rapax，2025）；**小型驰龙科**，属名取自藏传佛教的吉祥天母；S. rapax 的正模是近乎完整的骨架（头骨后来遗失）（Turner et al. 2021；Moutrille et al. 2025）
    'Tsaagan':             ('白魔龙', 15, 'carn', 0, '兽脚类', 'clade'),  # 蒙古扎多赫塔组（约 75）；**驰龙科**，属名在蒙古语里意为「白」；正模 IGM 100/1015 保存了完好的颅骨，内耳结构显示听力敏锐（Norell et al. 2006）
    'Haya':                ('何耶龙', 5, 'herb', 0, '鸟脚类', 'clade'),  # 蒙古扎多赫塔组与 Javkhlant 组（桑托期—坎潘期）；**基干新鸟脚类**，已知多具完整骨架、含胃石；属名取自佛教护法「何耶揭唎婆」（Makovicky et al. 2011）
    'Udanoceratops':       ('安德萨角龙', 700, 'herb', 1, '角龙类', 'clade'),  # 蒙古扎多赫塔组（坎潘期）；**已知最大的纤角龙科**：体长约 4 m、体重约 700 kg，头骨 60–70 cm，比第二大的 Montanoceratops 还长一半；下颌粗壮、可能能咬断骨头；正模标本的下颌上有疑似同类咬伤（Kurzanov 1992）
    'Eopinacosaurus':      ('', 1000, 'herb', 0, '甲龙类', 'clade'),  # 蒙古扎多赫塔组与中国巴彦满达呼组（75–71）；**2026 年从 Pinacosaurus 拆出的新属**：模式种即原 P. mephistocephalus，头骨后角与鳞骨形态与 P. grangeri 不同；维基无中文名，留空（Penkalski 2026）
    'Artzosuchus':         ('', 5, 'carn', 0, '鳄形类', 'clade'),  # 蒙古扎多赫塔组 Üüden Sair（坎潘期）；**基干鳄形类**，仅知破碎材料，系统位置无法确定；维基无中文名，留空（Efimov 1983）
    'Gobiosuchus':         ('戈壁鳄', 10, 'carn', 0, '鳄形类', 'clade'),  # 蒙古 Bayn Dzak 扎多赫塔组（早坎潘）；**戈壁鳄科（Gobiosuchidae）的命名属**，体表有多层皮骨板、四肢直立，是陆生小型鳄形类（Osmólska 1972）
    'Shamosuchus':         ('沙漠鳄', 200, 'pisc', 0, '鳄形类', 'clade'),  # 蒙古扎多赫塔组（75–71）、Iren Dabasu 与 Udurchukan；**副鳄科（Paralligatoridae）**，吻中等细长、半水生；是亚洲晚白垩最常见的鳄形类之一（Mook 1924；上轮从 bt_nemegt 改挂至此）
    'Zaraasuchus':         ('刺猬鳄', 3, 'carn', 0, '鳄形类', 'clade'),  # 蒙古 Zos 峡谷扎多赫塔组（晚白垩）；**戈壁鳄科**，属名「刺猬鳄」指其体表多刺状皮骨板；正模 IGM 100/1321（Pol & Norell 2004）
    'Zosuchus':            ('', 3, 'carn', 0, '鳄形类', 'clade'),  # 蒙古 Zos 峡谷扎多赫塔组（晚白垩）；基干鳄形类，属名取产地 Zos 峡谷；正模 IGM 100/1304；维基无中文名，留空（Pol & Norell 2004）
    'Hanbogdemys':         ('', 1, 'omni', 0, '龟类', 'clade'),  # 蒙古扎多赫塔组（H. jaganchobili）与巴彦希雷组；南雄龟科；维基无条目，中文名留空
    'Zangerlia':           ('', 5, 'omni', 0, '龟类', 'clade'),  # 蒙古扎多赫塔组（Z. ukhaachelys、Z. dzamynchondi 两个种）；**南雄龟科**，甲壳厚、可能有陆生倾向；维基无条目，中文名留空
    'Gobiates':            ('', 0.05, 'insect', 0, '两栖类', 'analog'),  # 蒙古扎多赫塔组与巴伦戈约特组（83.6–66）；**戈壁蟾科（Gobiatidae）的命名属**，已知 26 条记录、多个种；维基无条目，中文名留空
    'Apsaravis':           ('乌哈神翼鸟', 0.2, 'carn', 0, '鸟类', 'species'),  # 蒙古 Ukhaa Tolgod 扎多赫塔组（坎潘期约 78）；**今鸟型类**，正模 IGM 100/971 是近乎完整的骨架；它是「填补鸟类演化关键空白」的标本——同时具有今鸟型类与更基干鸟类的性状（Norell & Clarke 2001, Nature 409:181）
    'Elsornis':            ('沙鸟', 0.3, 'carn', 0, '鸟类', 'species'),  # 蒙古 Togrogiin Shiree 扎多赫塔组（坎潘期约 80）；**反鸟类（鸟龙鸟科 Avisauridae）**，三维保存；胸带比例显示它**不会飞或几乎不会飞**，可能像始祖鸟那样攀树后滑翔扑食（Chiappe et al. 2007, J. Syst. Palaeontol. 5:193）
    # ── 蒙古第三辑：巴彦希雷组（蒙古东戈壁，森诺曼—桑托期 96–89）──────────
    # 新建单元。库外 29 个属名里：蛋化石 5、现生鳖 1、错层 2（Zaraapelta 产巴伦戈约特、
    # Anosteira 是新生代龟），其余 21 个全收。这一层的特色是「四属镰刀龙类同域」。
    'Achillobator':        ('', 280, 'carn', 0, '兽脚类', 'clade'),  # 蒙古巴彦希雷组（森诺曼—康尼亚克 96–89）；**驰龙科**，已知最大的驰龙类之一：体长 4.5–5 m、体重 250–300 kg；骨骼粗壮、前肢相对短、骨盆原始（耻骨近乎垂直），属名取自阿基里斯；中文名「阿基里斯龙」已被阿根廷的 Achillesaurus 占用，留空（Perle et al. 1999）
    'Amtocephale':         ('阿米特头龙', 20, 'herb', 0, '鸟脚类', 'clade'),  # 蒙古巴彦希雷组 Amtgai（森诺曼—康尼亚克）；**厚头龙类**，仅知一件亚成体的额顶穹窿；可能是**已知最古老的厚头龙科**（取决于本组的确切年代）；属名取自产地 Amtgai（Watabe, Tsogtbaatar & Sullivan 2011）
    'Bayshinoryctes':      ('', 0.05, 'insect', 0, '哺乳形类', 'analog'),  # 蒙古巴彦希雷组（B. shuvalovi）；仅知牙齿；维基无条目，中文名与双名留空
    'Duonychus':           ('双爪龙', 300, 'herb', 0, '兽脚类', 'clade'),  # 蒙古巴彦希雷组（森诺曼—早康尼亚克 96–90）；**镰刀龙科**，**手部只剩两指**（多数兽脚类三指），配长而强弯的爪，被解释为抓握植物；2025 年命名，正模含脊椎、大部分前肢与部分骨盆（Kobayashi et al. 2025）
    'Enigmosaurus':        ('秘龙', 500, 'herb', 0, '兽脚类', 'clade'),  # 蒙古巴彦希雷组下部（森诺曼—土伦 96–89）；**镰刀龙类**，仅知一具保存良好的骨盆；属名「谜之蜥」；是本组第三种镰刀龙类（Barsbold 1983）
    'Erketu':              ('长生天龙', 5000, 'herb', 1, '蜥脚类', 'clade'),  # 蒙古巴彦希雷组（96–89）；**somphospondylan 蜥脚类**，本组第一个被描述的蜥脚类；颈椎极度延长，**相对体长的颈长比任何蜥脚类都大**；属名取自蒙古神话中的「长生天」（Ksepka & Norell 2006）
    'Erlikosaurus':        ('死神龙', 200, 'herb', 0, '兽脚类', 'clade'),  # 蒙古巴彦希雷组（96–89）；**镰刀龙科**，正模是**该科保存最完整的颅骨**；体长约 3.4 m、体重 150–250 kg，是本组最小的镰刀龙类；喙发达、牙齿用于撕叶；属名取自蒙古神话中的冥王 Erlik（Barsbold & Perle 1980）
    'Garudimimus':         ('似金翅鸟龙', 90, 'omni', 0, '兽脚类', 'clade'),  # 蒙古巴彦希雷组（96–89）；**似鸟龙类**，体长约 3.5 m、体重 77–98 kg；上下颌**均无齿**（比原始似鸟龙类进步），后肢短粗、跑不快；2014 年起被归入恐手龙科，与 Deinocheirus 互为姐妹群；属名取自印度神话的金翅鸟（Barsbold 1981）
    'Gobiapalone':         ('', 3, 'omni', 0, '龟类', 'clade'),  # 蒙古巴彦希雷组；**鳖科**，维基无条目、PBDB 只记属名，中文名与双名均留空
    'Gobihadros':          ('戈壁鸭龙', 2000, 'herb', 1, '鸟脚类', 'clade'),  # 蒙古巴彦希雷组（森诺曼—桑托期 96–83.6）；**基干鸭嘴龙超科**，已知多具骨架、含各年龄段个体，是研究鸭嘴龙类生长序列的材料；体长约 7.5 m（Tsogtbaatar et al. 2019）
    'Graciliceratops':     ('雅角龙', 5, 'herb', 0, '角龙类', 'clade'),  # 蒙古巴彦希雷组（96–89）；**新角龙类**，仅知一件幼体标本（部分头骨与颅后）；属名「纤细的角龙」（Sereno 2000）
    'Khankhuuluu':         ('王子龙', 400, 'carn', 0, '兽脚类', 'clade'),  # 蒙古巴彦希雷组（土伦—桑托期）；**暴龙超科**，2025 年命名；标本 1972–73 年采到、1977 年曾被归入 Alectrosaurus，后被认出是独立类群；头骨浅、腿细长，兼具基干暴龙超科与进步暴龙科的性状；属名在蒙古语里意为「王子」（Voris et al. 2025）
    'Kharakhutulia':       ('', 2, 'omni', 0, '龟类', 'clade'),  # 蒙古巴彦希雷组（K. kalandadzei）；维基无条目，中文名留空
    'Kizylkumemys':        ('', 1, 'omni', 0, '龟类', 'clade'),  # 蒙古巴彦希雷组与乌兹别克 Khodzhakul、泰国 Khok Kruat、老挝 Sao Khua；白垩纪亚洲广布的龟；维基无条目，中文名留空
    'Lindholmemys':        ('', 2, 'omni', 0, '龟类', 'clade'),  # 蒙古巴彦希雷组与巴伦戈约特组，另有乌兹别克与哈萨克记录；**林得霍姆龟科**；维基无条目，中文名留空
    'Paragravemys':        ('', 2, 'omni', 0, '龟类', 'clade'),  # 蒙古巴彦希雷组（P. erratica）；林得霍姆龟科；维基无条目，中文名留空
    'Paralligator':        ('副短吻鳄', 200, 'pisc', 0, '鳄形类', 'clade'),  # 蒙古巴彦希雷组与奈梅格特组（森诺曼—马斯特里赫特 96–70）；**副鳄科（Paralligatoridae）的命名属**；吻中等细长、半水生；**synonyms 里明列 Shamosuchus tersus / ulanicus / ulgicus**——本组此前记作 Shamosuchus 的材料实为此属（Konzhukova 1954；Storey 2007 系统分析）
    'Segnosaurus':         ('慢龙', 1300, 'herb', 0, '兽脚类', 'clade'),  # 蒙古巴彦希雷组（102–86）；**镰刀龙科（Therizinosauridae）的模式属**：1979 年命名时建立了「慢龙科」，后来证明它是镰刀龙科的次异名；体长 6–7 m、体重约 1.3 t；下颌前端下弯、后部牙齿有额外的锯齿与第三切嵴；四趾承重（兽脚类中罕见）（Perle 1979）
    'Talarurus':           ('篮尾龙', 700, 'herb', 0, '甲龙类', 'clade'),  # 蒙古巴彦希雷组（96–89）；**甲龙亚科**，亚洲已知最古老的甲龙亚科之一；体长 5–6 m、体重 454–907 kg；吻部呈方形、适于啃草，与同域的 Tsagantegia 形成生态位分化；属名「篮状尾」（Maleev 1952）
    'Tsagandelta':         ('', 0.1, 'carn', 0, '哺乳形类', 'analog'),  # 蒙古巴彦希雷组（102–86）；**三角齿兽类（Deltatheroida）**，是该组已知的第一件哺乳动物；这类动物是亚洲白垩纪最常见的非兽脚类食肉者；维基无中文名，留空（Rougier et al. 2015）
    'Tsagantegia':         ('白山龙', 500, 'herb', 0, '甲龙类', 'clade'),  # 蒙古巴彦希雷组（92–86）；**甲龙亚科**，仅知一件颅骨；吻部延长、面部皮骨板扁平，与 Talarurus 的方形吻明显不同；属名取自产地 Tsagan Teg（Tumanova 1993）
    # ── 蒙古第四辑：扎多赫塔组的微体动物群（蜥蜴 32 + 哺乳 13 + 1 个兽脚类）──
    # 蒙古考察队筛洗出的「微体层」，热河之外全库最厚。多数属只有颌骨或额骨，
    # 维基半数无条目 → 中文名与双名留空。**Kol 不是蜥蜴而是阿瓦拉慈龙类的兽脚类**。
    'Kol':                 ('', 22, 'carn', 0, '兽脚类', 'clade'),  # 蒙古 Ukhaa Tolgod 扎多赫塔组（约 75）；**阿瓦拉慈龙类**（部分分析放到窃蛋龙类附近），属名在蒙古语里是「脚」；**仅知一件完整的足**，但跖骨呈极端的「窄跖型」（中跖骨被两侧跖骨夹扁，是奔跑适应）；估长 1.8–2.4 m、体重 20–24 kg，是已知最大的阿瓦拉慈龙类之一（Turner, Nesbitt & Norell 2009, Am. Mus. Novit. 3648）
    'Adamisaurus':         ('', 0.2, 'herb', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组（10 条记录，本组最常见的蜥蜴）；**多褶齿蜥科**，颌骨粗壮、牙齿宽扁呈多尖脊状，是白垩纪极少数植食性蜥蜴之一；体重按同头长的大型石龙子外推（Sulimski 1972；Gao & Norell 2000）
    'Aiolosaurus':         ('', 0.3, 'carn', 0, '有鳞类', 'analog'),  # 蒙古 Ukhaa Tolgod 扎多赫塔组（坎潘期）；**巨蜥超科**，正模是一件完整的颅骨与下颌；2012 年的分析把它放在巨蜥类基干（Gao & Norell 2000）
    'Bainguis':            ('', 0.02, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组与大拉姆戈约特；**蛇蜥科（Anguidae）**，是本科在亚洲白垩纪的少数记录之一；种名 parvus 即「小」（Borsuk-Białynicka 1984）
    'Carusia':             ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔与巴伦戈约特组（火焰崖、Ukhaa Tolgod、Khermeen Tsav）；**Carusiidae 的命名属**，与现生瘤蜥（Xenosaurus）互为姐妹群——颅顶覆大型圆形皮骨板、额骨愈合；原名 Carolina 被金龟子占用，1987 年改名（Borsuk-Białynicka 1985；Gao & Norell 1998）
    'Cherminotus':         ('', 0.2, 'carn', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组（约 75）；巨蜥类（Varanidae 或与其近缘），仅知一件颅骨；属名取自蒙古语「cherem」+「notos」（Borsuk-Białynicka 1984）
    'Conicodontosaurus':   ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组；**白齿蜥科（Teiidae）**，牙齿呈锥形（属名 conico-dont 即「锥齿」）；是本科在亚洲的少数白垩纪记录（Gilmore 1943；Gao & Norell 2000 修订）
    'Ctenomastax':         ('', 0.02, 'insect', 0, '有鳞类', 'analog'),  # 蒙古 Ukhaa Tolgod 扎多赫塔组；**戈壁蜥类（Gobiguania）**，正模是一件近乎完整的颅骨；与 Temujinia、Saichangurvel 构成一个支系（Conrad & Norell 2007）
    'Eoxanta':             ('', 0.02, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组；**夜蜥科（Xantusiidae）**，属名「曙夜蜥」；仅知颌骨与额骨（Borsuk-Białynicka 1984）
    'Estesia':             ('埃斯塔蜥', 0.3, 'carn', 0, '有鳞类', 'analog'),  # 蒙古 Ukhaa Tolgod 扎多赫塔组（75–71）；**巨蜥类**，属名纪念 Richard Estes；**牙齿有与现生毒蜥同构的沟槽**，是「白垩纪蜥蜴已有毒液系统」的主要证据（Norell, McKenna & Novacek 1992；Fry et al. 2010）
    'Flaviagama':          ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组；**原鬣蜥科（Priscagamidae）**，属名「黄色的鬣蜥」；颅骨高、牙齿少而粗（Borsuk-Białynicka & Moody 1984）
    'Gilmoreteius':        ('', 0.3, 'herb', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔与巴伦戈约特组；**多褶齿蜥类**，颅骨长约 120 mm（该类群中偏大）；原名 Macrocephalosaurus 被占用，1998 年改名以纪念 Gilmore；牙齿宽扁呈横脊，推断植食兼食虫；四个种未标模式种 → 双名留空（Sulimski 1975；Langer 1998）
    'Globaura':            ('', 0.03, 'insect', 0, '有鳞类', 'analog'),  # 蒙古 Ukhaa Tolgod 扎多赫塔组；**盾蜥类（Diploglossa）**或与其近缘，仅知颅骨；属名「球状尾」（Gao & Norell 2000）
    'Gobekko':             ('', 0.02, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组（约 75）；**壁虎类（Gekkota）的基干成员**，是已知最古老的壁虎形类之一；颅骨小、眼窝大，推断夜行（Borsuk-Białynicka 1990；Daza et al. 2013）
    'Gobiderma':           ('', 0.1, 'carn', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组；**巨蜥类**，颅骨比现生毒蜥（Heloderma）更狭长，外形被认为与之相近；属名 gobi+derma 即「戈壁的皮」（Borsuk-Białynicka 1984）
    'Gobinatus':           ('', 0.15, 'herb', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组；**多褶齿蜥科**，属名「戈壁的鸭嘴」（指其宽扁的吻）；牙齿呈多尖横脊状，推断植食（Sulimski 1975）
    'Gurvansaurus':        ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组；属名含蒙古语「gurvan」（三），仅知零散颌骨；分类位置未定（Alifanov 1989）
    'Isodontosaurus':      ('', 0.05, 'omni', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组与中国（7 条记录）；**戈壁蜥类（Gobiguania）**，属名「等齿蜥」；正模为颌骨，是该类群最早被命名的成员之一（Gilmore 1943；Daza et al. 2012）
    'Mimeosaurus':         ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔与巴伦戈约特组；**原鬣蜥科**，是该科最早被命名的属（Gilmore 1943）；**前颌骨缩小、上颌有两对犬齿状大牙**，在鬣蜥类中独一无二（Borsuk-Białynicka & Moody 1984）
    'Myrmecodaptria':      ('', 0.02, 'insect', 0, '有鳞类', 'analog'),  # 蒙古 Ukhaa Tolgod 扎多赫塔组；属名「食蚁的」，**颅骨极度延长**、眼位靠前、颅顶覆骨质结节；2012 年的分析把它与 Carusia 放在一起（Gao & Norell 2000；Gauthier et al. 2012）
    'Ovoo':                ('', 0.1, 'carn', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组（约 80）；**巨蜥科**，是已知最小、最早的巨蜥之一；属名取自蒙古的「敖包」；颅骨里有一对在其他蜥蜴中未见的小骨（Norell, Gao & Conrad 2008）
    'Parmeosaurus':        ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组（4 条记录）；**石龙子类**，**体表覆骨皮板**（种名 scutatus 即「有鳞甲的」），是该类群中罕见的带甲成员（Gao & Norell 2000）
    'Phrynosomimus':       ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组；**原鬣蜥科**，属名「似角蜥」（Phrynosoma 是现生角蜥）；颅骨表面粗糙（Borsuk-Białynicka & Moody 1984）
    'Pleurodontagama':     ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古 Khermeen Tsav 扎多赫塔组；**原鬣蜥科**，颅骨宽、吻平、眼窝大；**牙齿为「半侧生」而非该类的端生**，且可能终生替换，被视为端生齿演化的过渡类型（Borsuk-Białynicka & Moody 1984；Borsuk-Białynicka 1996）
    'Priscagama':          ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔与巴伦戈约特组、中国；**原鬣蜥科的命名属**，颅骨细长轻盈；与 Pleurodontagama 极相似，只能靠牙齿形状区分（Borsuk-Białynicka & Moody 1984）
    'Saichangurvel':       ('', 0.03, 'insect', 0, '有鳞类', 'analog'),  # 蒙古 Ukhaa Tolgod 扎多赫塔组（75–71）；**戈壁蜥类**，属名在蒙古语里是「美丽的蜥蜴」；正模 IGM 3/858 是一具**完整关节连接的骨架**，在沙丘崩塌中原地埋藏（Conrad & Norell 2007）
    'Shinisauroides':      ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组；属名「似鳄蜥」（Shinisaurus 是现生鳄蜥）；颅骨特征与 Carusia 接近（Borsuk-Białynicka 1984）
    'Slavoia':             ('', 0.02, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔与巴伦戈约特组（另有早白垩 Dzunbain 组与哈萨克 Bostobe 组的记录）；**石龙子类**，被提出是**蚯蚓蜥（Amphisbaenia）已知最早的近亲**；体型极小、四肢短（Sulimski 1984）
    'Tchingisaurus':       ('', 0.2, 'herb', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组；**多褶齿蜥科**，属名取自「成吉思」；牙齿宽扁呈横脊，推断植食（Sulimski 1975）
    'Telmasaurus':         ('蒂尔马蜥', 0.5, 'carn', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔与巴伦戈约特组（75–71）；**巨蜥超科**，是本组体型最大的蜥蜴之一；属名取自蒙古语「telmen」（湖）（Gilmore 1943）
    'Temujinia':           ('', 0.03, 'insect', 0, '有鳞类', 'analog'),  # 蒙古 Ukhaa Tolgod 扎多赫塔组；**Temujiniidae 的命名属**（后并入戈壁蜥类），属名取自「铁木真」；与 Ctenomastax 互为姐妹群（Gao & Norell 2000；Conrad & Norell 2007）
    'Xihaina':             ('', 0.03, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组；**鬣蜥科**，属名「西海」；仅知颌骨与额骨（Gao & Norell 2000）
    'Zapsosaurus':         ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古扎多赫塔组；**戈壁蜥类**，正模是一件颅骨与下颌；在 2012 年的分析中与 Anchaurosaurus 互为姐妹群（Gao & Norell 2000）
    'Asiatherium':         ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 蒙古扎多赫塔组（坎潘期）；**后兽类**（或后兽—真兽分歧附近），正模是一件保存良好的颅骨与下颌；体重按同头长的小型有袋类外推（Trofimov & Szalay 1994）
    'Barunlestes':         ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 蒙古扎多赫塔组；**扎兰巴达兽科（Zalambdalestidae）**，仅知牙齿与颌骨；维基无条目，中文名与双名留空（Kielan-Jaworowska 1975）
    'Bulganbaatar':        ('', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 蒙古扎多赫塔组（另有哈萨克记录）；**多瘤齿兽类**（Djadochtatherioidea），属名取自 Bayn Dzak 附近的布尔干村；作者认为它是 Nemegtbaatar 的祖先（Kielan-Jaworowska 1974）
    'Chulsanbaatar':       ('', 0.012, 'herb', 0, '哺乳形类', 'analog'),  # 蒙古扎多赫塔与巴伦戈约特组（84.9–70.6）；**多瘤齿兽类**，颅骨仅 2 cm，**成体体重估 12 g**（与小鼠相当）；听骨保存极佳；作者据大眼与骨盆结构推断夜行、胎生但幼体发育不全，行为似现生沙鼠（Kielan-Jaworowska 1974；Wilson et al. 2012）
    'Deltatheroides':      ('', 0.03, 'carn', 0, '哺乳形类', 'analog'),  # 蒙古扎多赫塔组（坎潘—马斯特里赫特）；**三角齿兽科**，是亚洲白垩纪最常见的肉食性哺乳类之一；正模是一件颅骨（Gregory & Simpson 1926）
    'Djadochtatherium':    ('', 0.08, 'herb', 0, '哺乳形类', 'analog'),  # 蒙古扎多赫塔与巴伦戈约特组；**扎多赫塔兽科（Djadochtatheriidae）的命名属**，颅骨长约 45 mm，是该科较大的成员；原名归入北美的 Catopsalis（Simpson 1925）
    'Hyotheridium':        ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 蒙古扎多赫塔组（?晚圣通—早坎潘）；**可能的真兽类**，也可能属三角齿兽科；正模是一件保存很差、上下颌粘连的颅骨，系统位置难定（Gregory & Simpson 1926）
    'Kamptobaatar':        ('', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 蒙古扎多赫塔组；**斯隆兽科（Sloanbaataridae）**，属名「弯曲的英雄」指其颧弓的弯折；颅骨约 2 cm、全身约 10 cm（Kielan-Jaworowska 1970）
    'Kennalestes':         ('堪纳掠兽', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 蒙古扎多赫塔组与巴彦满达呼组；**真兽类**，外形似鼩鼱，1968 年命名；是白垩纪真兽类解剖学的基准材料之一（Kielan-Jaworowska 1968）
    'Maelestes':           ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 蒙古扎多赫塔组（71–75）；**真兽类**，正模是近乎完整的骨架；**保留上耻骨（epipubic bone）**，据此被排除在胎盘类之外；2007 年的分析用它论证「胎盘类直到 K-Pg 附近才出现」（Wible et al. 2007, Nature 447:1003）
    'Mangasbaatar':        ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 蒙古扎多赫塔组；**扎多赫塔兽科**，属名含蒙古语「mangas」（怪物）；仅知颅骨与牙齿（2016 年命名）
    'Sloanbaatar':         ('', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 蒙古扎多赫塔组；**斯隆兽科的命名属**，属名纪念古生物学家 R. E. Sloan；仅知颅骨与牙齿（Kielan-Jaworowska 1970）
    'Tombaatar':           ('', 0.1, 'herb', 0, '哺乳形类', 'analog'),  # 蒙古 Ukhaa Tolgod 扎多赫塔组；**扎多赫塔兽科**，颅骨约 6 cm，是该科较大的成员；属名含蒙古语「tom」（大）（Rougier, Novacek & Dashzeveg 1997）
    # ── 清理占位符：把 5 个「高阶元/科名」换成真实属 ─────────────────────
    'Compsognathus':       ('美颌龙', 3, 'carn', 0, '兽脚类', 'clade'),  # 德国索伦霍芬与法国 Canjuers（晚侏罗提通 150.8–145）；**已知第一种保存较完整的兽脚类**（1850s）；两只标本的腹腔内都保存了小型蜥蜴，是极少数食性可确定的恐龙；颌骨细长、牙齿细小不弯曲（Wagner 1859；Ostrom 1978）；**2025 年修订**：汪筱林等认为美颌龙科不是单系、模式属长足美颌龙可能属巨齿龙类，热河的小型兽脚类应归中华鸟龙科；本属自身仍成立，但「美颌龙科」这一容器在热河类群中已不适用
    'Nanuqsaurus':         ('北极熊龙', 700, 'carn', 0, '兽脚类', 'clade'),  # 美国阿拉斯加北坡 Prince Creek 组（晚坎潘—早马斯特里赫特 73–66）；**已知分布最北的暴龙类**：属名在因纽皮雅特语里是「北极熊」；仅知部分颅骨与牙齿；体型估计在 5–6 m、500–900 kg 之间，比同纬度南侧的暴龙类小，被解释为高纬地区的「矮化」（Fiorillo & Tykoski 2014, PLOS ONE 9:e91287）
    'Alaskacephale':       ('阿拉斯加头龙', 40, 'herb', 0, '鸟脚类', 'clade'),  # 美国阿拉斯加 Prince Creek 组（早马斯特里赫特 70–69）；**肿头龙科**，仅知一件鳞骨，上有两排结节——这是它独立成属的唯一依据；与 Pachycephalosaurus 近缘；与 Pachyrhinosaurus、Edmontosaurus、Nanuqsaurus、Unnuakomys 同层（Sullivan 2006）
    'Unnuakomys':          ('', 0.01, 'insect', 0, '哺乳形类', 'analog'),  # 美国阿拉斯加 Prince Creek 组（马斯特里赫特 69）；**后兽类**（Pediomyidae），是**已知分布最北的後兽类**；仅知牙齿；属名在因纽皮雅特语里意为「夜之鼠」（Eberle et al. 2019, J. Syst. Palaeontol. 17:1805）
    'Catopsbaatar':        ('', 0.1, 'herb', 0, '哺乳形类', 'analog'),  # 蒙古 Hermiin Tsav 巴伦戈约特组（约 72）；**扎多赫塔兽科**，颅骨长 70 mm，是该科最大的成员之一；**踝部有距（spur）**，与现生雄鸭嘴兽同构但无毒腺；门齿粗壮，适于啃咬硬种子，咀嚼方式为向后剪切；原名 Djadochtatherium catopsaloides，1994 年独立（Kielan-Jaworowska 1994）
    # ── 蒙古第五辑：巴伦戈约特组（Baruungoyot，坎潘 75–71）──────────────
    # 蒙古晚白垩序列的最后一环（Bayan Shireh 96–89 → Djadokhta 75–71 →
    # Baruungoyot 75–71 → Nemegt 71–66）。这一层的特色是「小型类群极厚」：
    # 6 种阿瓦拉慈龙类、3 种半鸟龙亚科、26 种蜥蜴、2 种哺乳。
    'Breviceratops':       ('矮脚龙', 10, 'herb', 0, '角龙类', 'clade'),  # 蒙古巴伦戈约特组（坎潘期）；**原角龙科**，原名 Protoceratops kozlowskii（Maryańska & Osmólska 1975），1990 年独立成属；属名「矮角脸」指其头骨短（Kurzanov 1990）
    'Ceratonykus':         ('角爪龙', 0.76, 'insect', 0, '兽脚类', 'clade'),  # 蒙古巴伦戈约特组；**阿瓦拉慈龙科**，体长约 75 cm、体重 760 g（原文给值）；作者曾据腰带特征质疑阿瓦拉慈龙类属兽脚类，未被接受；2022 年有作者认为它是 Parvicursor 的次异名（Alifanov & Barsbold 2009）
    'Harenadraco':         ('沙地龙', 3, 'carn', 0, '兽脚类', 'clade'),  # 蒙古巴伦戈约特组（约 72）；**伤齿龙科**，2024 年命名，是该组已知的第一种伤齿龙类；仅知零散骨架；它的存在说明伤齿龙类在 Nemegt 盆地的每一个组里都有（Lee et al. 2024）
    'Hollanda':            ('', 0.1, 'carn', 0, '鸟类', 'species'),  # 蒙古 Khermeen Tsav 巴伦戈约特组（约 75）；**地栖快跑鸟**，仅知后肢，趾骨排列奇特，功能上类似现生走鹃；系统位置在鸟胸类、松岭鸟科与反鸟类之间反复（Bell et al. 2010, Cret. Res. 31:16）
    'Hulsanpes':           ('胡山足龙', 1, 'carn', 0, '兽脚类', 'clade'),  # 蒙古 Khulsan 巴伦戈约特组（75–72）；**半鸟龙亚科（Halszkaraptorinae）**，属名「胡山（Khulsan）之足」；正模 ZPAL MgD-I/173 是未成年个体；是该亚科的第一件记录（Osmólska 1982）
    'Jaculinykus':         ('', 1, 'insect', 0, '兽脚类', 'clade'),  # 蒙古巴伦戈约特组（72–71）；**阿瓦拉慈龙科**，属名取自罗马神话的投枪「jaculum」；正模是近乎完整的关节连接骨架（含颅骨），**手部第一指极度增大、第二指退化**，形态介于 Shuvuuia 的三指与 Linhenykus 的单指之间；2023 年的论文据其睡姿讨论非鸟恐龙的类鸟睡眠行为（Kubo et al. 2023, PLOS ONE 18:e0293801）
    'Khulsanurus':         ('胡山尾龙', 1, 'insect', 0, '兽脚类', 'clade'),  # 蒙古 Khulsan 巴伦戈约特组（坎潘期）；**阿瓦拉慈龙科**，属名「胡山的尾」；2022 年据尾椎与后肢建立（Averianov & Lopatin 2022）
    'Kuru':                ('作明佛母龙', 20, 'carn', 0, '兽脚类', 'clade'),  # 蒙古巴伦戈约特组（72–71）；**驰龙科**，属名取自藏传佛教的作明佛母（Kurukullā）；正模 MPC-D 100/54 含部分颅骨；原名「Airakoraptor」是裸名（Napoli et al. 2021）
    'Natovenator':         ('游猎龙', 1, 'pisc', 0, '兽脚类', 'clade'),  # 蒙古巴伦戈约特组（72–71）；**半鸟龙亚科**，2022 年命名；正模是近乎完整的骨架，**胸廓侧扁呈流线型、前肢似桨、牙齿多而细**，是该类群半水生生活的关键证据（Lee et al. 2022, Commun. Biol. 5:1185）
    'Ondogurvel':          ('卵岩龙', 1, 'insect', 0, '兽脚类', 'clade'),  # 蒙古巴伦戈约特组（坎潘期 72.1）；**阿瓦拉慈龙科**，属名在蒙古语里是「蛋蜥」；正模是一具部分骨架（Averianov & Lopatin 2022）
    'Parvicursor':         ('小驰龙', 0.5, 'insect', 0, '兽脚类', 'clade'),  # 蒙古巴伦戈约特组（约 72）；**阿瓦拉慈龙科**，属名「小奔跑者」，是已知最小的非鸟恐龙之一；后肢细长适于快跑（Karhu & Rautian 1996）
    'Quaesitosaurus':      ('非凡龙', 10000, 'herb', 0, '蜥脚类', 'clade'),  # 蒙古巴伦戈约特组（72–71）；**纳摩盖吐龙科（Nemegtosauridae）**，仅知一件颅骨；吻部低长、牙齿呈钉状排在前端，与梁龙类相似，因此推测缺失的身体也像梁龙类（Kurzanov & Bannikov 1983）
    'Saichania':           ('美甲龙', 1500, 'herb', 0, '甲龙类', 'clade'),  # 蒙古巴伦戈约特组（坎潘期）；**甲龙科**，属名在蒙古语里意为「美丽」；体长 5–7 m、体重 1.4–2.0 t，是甲龙科中体格最粗壮的成员之一；颈椎、肩带与肋骨多处愈合，前肢极强壮（Maryańska 1977）
    'Tylocephale':         ('膨头龙', 40, 'herb', 0, '鸟脚类', 'clade'),  # 蒙古 Khulsan 巴伦戈约特组；**肿头龙科**，体长 2 m、体重 40 kg；**颅顶穹窿是已知肿头龙类中最高的**，且异常厚、表面粗糙，穹窿后方有一排棘突与结节；牙齿带锯齿，食性可能比单纯植食更杂（Maryańska & Osmólska 1974）
    'Gobipipus':           ('戈壁雏鸟', 0.05, 'insect', 0, '鸟类', 'species'),  # 蒙古巴伦戈约特组（坎潘中期 80–76）；**反鸟类**，正模是一件未孵化的胚胎，与蛋壳一起产出；属名「戈壁的雏鸟」（Kurochkin, Chatterjee & Mikhailov 2013）
    'Nessovbaatar':        ('', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 蒙古巴伦戈约特组（84.9–70.6）；**多瘤齿兽类**（斯隆兽科），属名纪念俄罗斯古生物学家 Nessov；仅知牙齿与颌骨（Kielan-Jaworowska & Hurum 1997）
    'Zofialestes':         ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 蒙古巴伦戈约特组；**扎兰巴达兽科**，属名纪念波兰古生物学家 Zofia Kielan-Jaworowska；仅知牙齿（种名 longidens 即「长齿」）
    'Altanteius':          ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；属名含「Altai」（阿尔泰）；仅知零散颌骨，分类位置未定（Alifanov 2000 之后）
    'Aprisaurus':          ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**多褶齿蜥科**，属名「野猪蜥」指其粗壮的颌；牙齿宽扁（Alifanov 2000）
    'Barungoia':           ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；PBDB 归 Reptilia 但无科级归属；仅知零散材料（Alifanov 2000）
    'Campedosaurus':       ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**Cherminsauridae**，属名「平原蜥」（Alifanov 2000）
    'Chamaeleognathus':    ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**原鬣蜥科**，属名「地蜥之颌」；颌骨细弱（Alifanov 2000）
    'Cherminsaurus':       ('', 0.2, 'herb', 0, '有鳞类', 'analog'),  # 蒙古 Khermeen Tsav 巴伦戈约特组（3 条记录）；**多褶齿蜥科**，属名「赫尔门之蜥」；牙齿宽扁呈横脊，是较粗壮的大型成员（Alifanov 2000）
    'Cretagama':           ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**原鬣蜥科**，属名「白垩鬣蜥」，种名纪念 Borsuk-Białynicka（Alifanov 2000）
    'Cyclurasia':          ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；仅知零散颌骨，分类位置未定（Alifanov 2000）
    'Darchansaurus':       ('', 0.1, 'herb', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**多褶齿蜥科**，属名取自产地 Darchan；牙齿宽扁（Alifanov 2000）
    'Desertiguana':        ('', 0.03, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**角蜥科（Phrynosomatidae）**，仅知一件左下颌；这是该科在亚洲白垩纪的唯一记录（Alifanov 2013）
    'Erdenetesaurus':      ('', 0.1, 'herb', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**多褶齿蜥科**，属名含蒙古语「erdenet」（宝）；牙齿宽扁（Alifanov 2000）
    'Gladidenagama':       ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**栉尾蜥科（Hoplocercidae）**，属名「剑鬣蜥」；颅骨与颌骨（Alifanov 2000）
    'Gobileon':            ('', 0.1, 'herb', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**多褶齿蜥科**，属名「戈壁狮」；牙齿宽扁呈横脊（Alifanov 2000）
    'Igua':                ('', 0.01, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**戈壁蜥类（Gobiguania）**，正模是一件仅 14 mm 的颅骨（可能为幼体），吻臀长估 55–65 mm；牙齿为三尖、侧生；外形与现生 Liolaemus、Tropidurus 相近（Borsuk-Białynicka & Alifanov 1991）
    'Mongolochamops':      ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；属名「蒙古的遁蜥」；PBDB 归 Reptilia 无科级归属（Alifanov 2000）
    'Morunasius':          ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**原鬣蜥科**，属名取自西班牙的莫鲁纳（Moruna）化石点（Alifanov 2000）
    'Parameiva':           ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；属名「似美蜥」（Meiva 是现生鞭尾蜥）；仅知零散颌骨（Alifanov 2000）
    'Paravaranus':         ('', 0.2, 'carn', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**Paravaranidae 的命名属**，属名「似巨蜥」；颌骨细长，推断为主动捕食的小型巨蜥类（Alifanov 2000）
    'Polrussia':           ('', 0.01, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**戈壁蜥类**，属名纪念参与考察的波兰与俄罗斯学者；颅骨仅 12 mm，是已知最小的戈壁蜥类之一；牙齿单尖（其余戈壁蜥类多尖）（Borsuk-Białynicka & Alifanov 1991）
    'Prodenteia':          ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；属名「前齿蜥」；PBDB 归 Reptilia 无科级归属（Alifanov 2000）
    'Proplatynotia':       ('', 0.15, 'carn', 0, '有鳞类', 'analog'),  # 蒙古 Khermeen Tsav 巴伦戈约特组（约 75）；**巨蜥超科**（Necrosauridae），属名「前扁背蜥」；吻部延长（Borsuk-Białynicka 1984）
    'Pyramicephalosaurus': ('', 0.2, 'herb', 0, '有鳞类', 'analog'),  # 蒙古 Khermeen Tsav 巴伦戈约特组（坎潘期）；**Piramicephalosauridae 的命名属**（Alifanov 1988 原文归白齿蜥科，2000 年改归多褶齿蜥亚科）；**是蜥蜴不是肿头龙**——名字里的「cephalosaurus」只是指颅顶呈锥状；牙齿宽扁，推断植食（Alifanov 1988；Gao & Norell 2000）
    'Saniwides':           ('', 0.2, 'carn', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**巨蜥科**，属名「似巨蜥」（Saniwa 是现生的拟巨蜥）；颌骨粗壮（Alifanov 2000）
    'Tuberocephalosaurus': ('', 0.2, 'herb', 0, '有鳞类', 'analog'),  # 蒙古巴伦戈约特组；**多褶齿蜥科**，属名「瘤头蜥」——同样因为名字常被误当成肿头龙，实为蜥蜴；牙齿宽扁呈横脊（Alifanov 2000）
    'Albertochampsa':      ('', 60, 'carn', 0, '鳄形类', 'clade'),  # 加拿大艾伯塔恐龙公园组（坎潘 77–74）；**短吻鳄类**，正模 UCMP 134806 是一具近乎完整的头骨；与 Leidyosuchus 近缘，是 Belly River 群少数几种鳄形类之一（Erickson 1972）。此属由 GBIF 的 UCMP 馆藏记录查出，PBDB 的 Dinosaur Park 表里没有
    # ── 摩洛哥克萨尔梅特利利（Ksar Metlili，最晚侏罗—最早白垩 145–141）──
    # 冈瓦纳东北缘唯一的陆相微体脊椎化石库，全部材料为筛洗牙齿与颌骨碎片。
    # 20 属里 13 个是哺乳形类，其余是两栖、有鳞与一种小型鳄。大型恐龙只有
    # 无法定属的牙齿，所以这一层没有 >1 t 的成员——它是「微体层」，不是
    # 「小型动物群」：真实动物群里的蜥脚类、鸟脚类在这个产地就是没有采到。
    'Afriquiamus':         ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 摩洛哥 Ksar Metlili（145–141）；**近磨兽科**（Peramuridae），Lasseron et al. 2020 命名，种名 richardfoxi 纪念 Richard Fox；仅知下臼齿，齿尖尖锐，食虫
    'Atlasodon':           ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 摩洛哥 Ksar Metlili；Lasseron et al. 2020 命名（种名 monbaroni），仅知牙齿，科级未定；属名取自阿特拉斯山
    'Denisodon':           ('', 0.02, 'omni', 0, '哺乳形类', 'analog'),  # 摩洛哥 Ksar Metlili；**哈恩齿兽科**（Hahnodontidae），牙齿粗壮、齿冠有多列瘤状脊，形态与多瘤齿兽类趋同，推测杂食（Lasseron et al. 2020）
    'Donodon':             ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 摩洛哥 Ksar Metlili；**多齿兽科**（Donodontidae）的命名属，是冈瓦纳特有的兽类支系，与北方大陆的干群兽类平行演化；牙齿三尖、尖锐（Sigogneau-Russell 1991）
    'Dyskritodon':         ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 摩洛哥 Ksar Metlili（种 D. amazighi）；**真三锥齿兽类**，另一 species 产印度早白垩，是冈瓦纳内部陆桥的直接证据；齿尖锐利，食虫
    'Hahnodon':            ('', 0.02, 'omni', 0, '哺乳形类', 'analog'),  # 摩洛哥 Ksar Metlili；**哈恩齿兽科**的命名属（Sigogneau-Russell 1991）；牙齿横脊发育、齿带粗壮，功能上接近多瘤齿兽，推测杂食
    'Hypomylos':           ('', 0.01, 'insect', 0, '哺乳形类', 'analog'),  # 摩洛哥 Ksar Metlili；Sigogneau-Russell 1992 命名，两个种（phelizoni / micros）；仅知牙齿，是已知最小的中生代哺乳形类之一
    'Ichthyoconodon':      ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 摩洛哥 Ksar Metlili；**三锥齿兽科**，属名「鱼锥齿」说的是齿形像鱼牙，不是食鱼；牙齿侧扁带锯齿（Sigogneau-Russell 1995）
    'Microderson':         ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 摩洛哥 Ksar Metlili；Lasseron et al. 2020 命名（种名 laaroussii），仅知牙齿
    'Minimus':             ('', 0.01, 'insect', 0, '哺乳形类', 'analog'),  # 摩洛哥 Ksar Metlili；Lasseron et al. 2020 命名（种名 richardfoxi）；属名即「最小」，体型估计在 5 g 量级
    'Peramus':             ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Purbeck 与摩洛哥 Ksar Metlili 共有；**近磨兽科**，是「兽类」（Theria）支系最早的一批成员之一；牙齿已具备磨切两用的三尖结构
    'Thereuodon':          ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 摩洛哥 Ksar Metlili；**兽齿兽科**（Thereuodontidae）的命名属；仅知牙齿
    'Tribotherium':        ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 摩洛哥 Ksar Metlili；Sigogneau-Russell 1991 命名（种 africanum）；仅知牙齿，科级未定
    'Anoualerpeton':       ('', 0.02, 'insect', 0, '两栖类', 'analog'),  # 摩洛哥 Ksar Metlili 与英国 Purbeck 共有；**阿尔巴螈科**（Albanerpetontidae），形似小鲵但皮肤有鳞、下颌有独特关节，是离片椎类里独立的一支；食虫
    'Aygroua':             ('', 0.02, 'insect', 0, '两栖类', 'analog'),  # 摩洛哥 Ksar Metlili；**无尾目**（蛙类），种名 anoualensis 取自产地安努阿尔；仅知髂骨与颌骨，是非洲最早的蛙类记录之一
    'Rubricacaecilia':     ('', 0.05, 'insect', 0, '两栖类', 'analog'),  # 摩洛哥 Ksar Metlili；**蚓螈类**（caecilian），种名 monbaroni；仅知椎骨，是非洲最早的蚓螈记录
    'Tarratosaurus':       ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 摩洛哥 Ksar Metlili（145–141）；正模 MNHN MCM 140 是一件保存 10 枚牙齿的左下颌；**穴居特化**——下颌粗短、牙齿球状，功能上类似现生的石龙子与蚯蚓蜥，属名在希腊语里同时有「掘土」与「使人困惑」两义（Broschinski & Sigogneau-Russell 1996）
    'Tingitana':           ('', 0.05, 'insect', 0, '喙头类', 'species'),  # 摩洛哥 Ksar Metlili；种名 anoualae，正模 MCM 120 是一件下颌；**楔齿蜥类**，是非洲后侏罗纪的唯一记录，说明该类群在冈瓦纳西部一直存活到白垩纪最早期（Evans & Sigogneau-Russell 1997）

    # ── 美国兰斯组补遗（马斯特里赫特 72–66）────────────────────────
    # 单元原有 66 属但几乎全是微体：大型恐龙只有 8 个，蜥蜴只有 4 种，
    # 而 Longrich et al. 2012 (PNAS 109:21396) 一篇就给出北美末马斯特里赫特
    # 27 种蜥蜴 + 3 种蛇。本轮按 PBDB 全表（145 属）过筛，收 30 个真属：
    # 7 哺乳、4 龟、4 两栖、9 蜥蜴、1 鳄、3 鸟、2 恐龙。
    'Altacreodus':         ('', 0.05, 'carn', 0, '哺乳形类', 'analog'),  # 美国兰斯组（马斯特里赫特）；原 Cimolestes magnus，2015 年独立成属；臼齿有发达的切割脊，是干群兽类里少见的肉食倾向（Fox 2015）
    'Camptomus':            ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 美国兰斯组；**褶齿兽科**（Ptilodontidae）多瘤齿兽，仅知牙齿；牙齿粗短带瘤状脊，适于啃咬
    'Hatcheritherium':      ('', 0.05, 'insect', 0, '哺乳形类', 'analog'),  # 美国兰斯组；单型属，正模为一件下颌；分类位置未定
    'Neoplagiaulax':        ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 美国兰斯组；**新褶齿兽科**的命名属，是本单元最常见的小型多瘤齿兽（96 条 PBDB 记录）；真实存续到古新世，本库截到 66
    'Parikimys':            ('', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 美国兰斯组；**新褶齿兽科**，Cifelli 命名；仅知牙齿
    'Paressonodon':         ('', 0.1, 'herb', 0, '哺乳形类', 'analog'),  # 美国兰斯组（种 P. nelsoni）；**仿鼠兽科**（Cimolomyidae），是本科较大的成员
    'Telacodon':            ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 美国兰斯组；**食虫兽科**（Cimolestidae），仅知牙齿
    'Cedrobaena':           ('', 3, 'omni', 0, '龟类', 'species'),  # 美国兰斯组；**贝氏龟科**（Baenidae），Lyson & Joyce 2010 命名；背甲具中棱，是本科在北美的末白垩记录之一；真实存续到古新世
    'Emarginachelys':       ('', 1, 'omni', 0, '龟类', 'species'),  # 美国兰斯组；仅知腹甲与背甲碎片，属名「无边缘的龟」指其缘盾缺失
    'Osteopygis':           ('', 5, 'omni', 0, '龟类', 'species'),  # 美国兰斯组；**大贝龟科**（Macrobaenidae），壳薄、四肢具蹼，河口—海生；北美东部最常见的水龟之一
    'Plastomenus':          ('', 4, 'omni', 0, '龟类', 'species'),  # 美国兰斯组；**板龟科**（Plastomenidae）的命名属，甲壳次生加厚，是软壳龟类里的特化支系
    'Eopelobates':          ('', 0.05, 'insect', 0, '两栖类', 'species'),  # 美国兰斯组；**锄足蟾科**（Pelobatidae），北美—欧洲分布；真实存续到中新世
    'Palaeobatrachus':      ('', 0.05, 'insect', 0, '两栖类', 'species'),  # 美国兰斯组；**古蛙科**的命名属，完全水生、终生保留侧线；欧洲的续存支系一直到中新世，本库截到 66
    'Paradiscoglossus':     ('', 0.02, 'insect', 0, '两栖类', 'species'),  # 美国兰斯组；盘舌蟾类，仅知髂骨；属名「似盘舌蟾」
    'Piceoerpeton':         ('', 0.05, 'insect', 0, '两栖类', 'species'),  # 美国兰斯组；**肩螈科**（Scapherpetontidae），半水生蝾螈，具幼态持续；真实存续到始新世
    'Cemeterius':           ('', 1.5, 'carn', 0, '有鳞类', 'species'),  # 美国兰斯组与地狱溪组；**巨蜥型 platynotan**，2012 年命名；**颌骨粗壮、牙齿短粗且舌侧膨大、无锯齿**，体型仅次于 Palaeosaniwa（后者 SVL 82 cm / 6 kg）；是北美末白垩第二大蜥蜴（Longrich et al. 2012）
    'Colpodontosaurus':     ('', 0.3, 'carn', 0, '有鳞类', 'species'),  # 美国兰斯组（坎潘—马斯特里赫特 85.7–66）；**巨蜥型 platynotan**，属名「盾齿蜥」
    'Estescincosaurus':     ('', 0.02, 'insect', 0, '有鳞类', 'species'),  # 美国兰斯组；**石龙子超科**（Scincoidea），Longrich et al. 2012 命名（种 E. cooki）；仅知颌骨
    'Exostinus':            ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 美国兰斯组；**异蜥科**（Xenosauridae），北美特有支系；牙齿单尖、颌骨粗短
    'Haptosphenus':         ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 美国兰斯组；**Chamopsiidae**（旧归鞭尾蜥科），是北美末白垩最常见的小蜥之一；牙齿楔形、下颌高
    'Lamiasaurus':          ('', 0.2, 'carn', 0, '有鳞类', 'species'),  # 美国兰斯组（南怀俄明）；Longrich et al. 2012 命名，种名 ferox =「凶猛」；**注意 PBDB 拼作 Lamiasaura，按原文与原始命名用 Lamiasaurus**；颌骨细长、牙齿弯尖，主动捕食型
    'Litakis':              ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 美国兰斯组；Estes 1964 据一件带特殊齿型的颌骨命名，曾疑归始蜥类（Eolacertilia），现多置于巨蜥型类
    'Lonchisaurus':         ('', 0.03, 'insect', 0, '有鳞类', 'species'),  # 美国兰斯组（东怀俄明）；**石龙子形类**（Scincomorpha），Longrich et al. 2012 命名（种 L. trichurus）
    'Pariguana':            ('', 0.2, 'herb', 0, '有鳞类', 'species'),  # 美国兰斯组（东怀俄明）；**鬣蜥科**（Iguanidae），**北美已知最古老的鬣蜥**——此前的「白垩纪鬣蜥」记录实为多褶齿蜥类（Longrich et al. 2012）
    'Doratodon':            ('', 5, 'carn', 0, '鳄形类', 'species'),  # 美国兰斯组；**西丰鳄类**（Ziphosuchia），欧洲—北美分布；齿冠侧扁带锯齿、前后缘均有利刃，是特化的陆生小型鳄
    'Graculavus':           ('', 0.2, 'carn', 0, '鸟类', 'species'),  # 美国兰斯组；**鸻形目干群**，北美最早的海岸鸟类之一；肱骨与现生鸻鹬类接近（Marsh 1872）
    'Lonchodytes':          ('', 0.3, 'carn', 0, '鸟类', 'species'),  # 美国兰斯组；仅知跗跖骨，分类位置长期未定（曾归潜鸟目、鸻形目）
    'Potamornis':           ('', 1, 'pisc', 0, '鸟类', 'species'),  # 美国兰斯组；**黄昏鸟目**，正模为一件腰带；**淡水种**——与 Brodavis 一样是黄昏鸟类在河口—内陆的记录，按约束④的例外口径收（原文 first freshwater hesperornithiform 系列）
    'Dryptosaurus':         ('伤龙', 1000, 'carn', 0, '兽脚类', 'species'),  # 美国新泽西 Navesink 组为主（马斯特里赫特 70–66），兰斯组的西部材料为未定种；**北美东部第一个被命名的兽脚类**（Cope 1866，原名 Laelaps），比暴龙早 40 年；前肢三指、指骨异常长；PBDB 的 113–66 跨度含早期误归，按 76–66 记
    'Nodosaurus':           ('结节龙', 3000, 'herb', 0, '甲龙类', 'species'),  # 美国怀俄明 Frontier 组正模（100.5–93.9）；兰斯组的记录为未定种材料；**结节龙科的命名属**，无尾锤、体侧有纵列骨板（Marsh 1889）
    # ── 加拿大斯科拉德组补遗（马斯特里赫特 72–66）──────────────────
    # 与兰斯组、地狱溪组同属北美末白垩「三足」，但单元长期只有 12 属：
    # 艾伯塔的微体脊椎主要是 1990 年代 Fox 团队筛洗出来的，散在几十条小记录里。
    'Albertosuchus':        ('', 100, 'carn', 0, '鳄形类', 'species'),  # 加拿大斯科拉德组；单型 A. knudsenii（Wu 与 Brinkman 与 Fox 2007）；吻部短宽、牙齿粗钝，是北美最北的末白垩鳄之一
    'Alostera':             ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 加拿大斯科拉德组（83.6–66）；**支兽科**（Zhelestidae），与中亚的支兽属近缘——这是「北美—亚洲陆桥」在末白垩的一条哺乳动物证据；仅知牙齿，牙齿宽扁带脊，推断植食/杂食（Fox 1990 年代）
    'Ambilestes':           ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 加拿大斯科拉德组；**食虫兽科**（Cimolestidae），单型 A. cerberoides；真实存续到古新世
    'Protochelydra':        ('', 30, 'carn', 0, '龟类', 'species'),  # 加拿大斯科拉德组（83.6–48.1）；**鳄龟类**（Panchelydridae，现生鳄龟的干群），壳面粗糙带棱、腹甲十字形不能完全闭合；大型淡水龟，主动捕食
    'Schowalteria':         ('', 20, 'herb', 0, '哺乳形类', 'species'),  # 加拿大斯科拉德组；**全齿兽类**（Stylinodontidae），**北美唯一的中生代全齿兽类**——该类群主体在亚洲与南美，北美只有这一件下颌；体型约 20 kg，远大于同层其他哺乳（Scott & Fox 2015）
    'Scollardius':          ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),
    'Stypodontosaurus':     ('', 0.1, 'insect', 0, '有鳞类', 'species'),  # 加拿大斯科拉德组；**Chamopsiidae**（Longrich et al. 2012 归入），种名 melletes =「探子」；仅知颌骨与牙齿
    # ── 美国地狱溪组补遗（马斯特里赫特 72–66）────────────────────
    # 北美末白垩最大产地（PBDB 176 属），库里却只有 68 个 taxa，
    # 而且其中一条「Anzu wyliei」写成了种名——guild 认不出，Anzu 一直没进场。
    # 本轮修掉那条并按全表过筛：26 个真属入库（5 龟、2 蝾螈、9 哺乳、
    # 4 兽脚、1 肿头龙、2 鸟、1 翼龙、1 鳄、1 蛇）。
    'Anzu':                ('安祖龙', 250, 'omni', 0, '兽脚类', 'species'),  # 美国地狱溪组（马斯特里赫特）；**近颌龙科**，Lamanna et al. 2014 命名；300 kg 级、有高大骨质冠、无齿喙，前肢长而具三指爪；**它是北美已知最大的窃蛋龙类**，与同层体型仅一半的 Eoneophron 并存，说明该类群在北美有生态位分化
    'Albertonykus':        ('', 0.5, 'insect', 0, '兽脚类', 'species'),  # 加拿大 Horseshoe Canyon 组正模，地狱溪组为未定种材料；**北美已知唯一的阿瓦拉慈龙类**，2008 年命名；前肢极短粗、单指、爪巨大，用于掘开蚁巢与朽木
    'Trierarchuncus':      ('', 1, 'insect', 0, '兽脚类', 'species'),  # 美国地狱溪组（马斯特里赫特）；**阿瓦拉慈龙科**，Funston et al. 2020 命名；仅知前肢与趾骨，第二指极度粗大、末端为巨型钩爪；三种个体大小共存，被解释为同一属的不同年龄
    'Eoneophron':          ('', 30, 'omni', 0, '兽脚类', 'species'),  # 美国地狱溪组；**近颌龙科**，Atkins-Weltman et al. 2024 命名；体型约为 Anzu 的一半，两者同层——这是北美窃蛋龙类存在生态位分化的直接证据
    'Platytholus':         ('', 40, 'herb', 0, '鸟脚类', 'species'),  # 美国地狱溪组；**肿头龙科**，McDonald et al. 2023 命名；仅知一件额顶骨，穹窿低平、结节密集；与 Pachycephalosaurus、Sphaerotholus 同层，三种肿头龙类并存
    'Avisaurus':           ('', 1, 'carn', 0, '鸟类', 'species'),  # 美国地狱溪组与蒙大拿双药组；**鸟胸反鸟类**；跗跖骨粗壮、趾爪强烈弯曲，是北美末白垩的**猛禽型鸟**，生态位与今日的鸮或鹰相当
    'Wakinyantanka':       ('', 0.5, 'carn', 0, '鸟类', 'species'),  # 美国地狱溪组；2025 年命名，种名 styxi 取自冥河（Styx）；仅知部分后肢
    'Infernodrakon':       ('', 100, 'carn', 0, '翼龙类', 'species'),  # 美国地狱溪组；**神龙翼龙科**，2025 年命名；仅知一节颈椎——**椎体极度延长、骨壁极薄**，与 Quetzalcoatlus 同型，据此推算翼展 4–5 m；是北美最北的末白垩翼龙记录
    'Protocaiman':         ('', 50, 'carn', 0, '鳄形类', 'species'),  # 美国地狱溪组与阿根廷；**短吻鳄科**，吻部短高、牙齿粗钝，适应压碎硬壳；它的存在说明短吻鳄类在末白垩已经从北美扩散到南美
    'Gamerabaena':         ('', 3, 'omni', 0, '龟类', 'species'),  # 美国地狱溪组；**贝氏龟科**，单型 G. sonsalla；背甲较扁、颈长
    'Palatobaena':         ('', 5, 'omni', 0, '龟类', 'species'),  # 美国地狱溪组（真实存续到 51）；**贝氏龟科**，**腭部特化、下颌无齿、可能具滤食结构**——与同科其他成员的压碎型取食完全不同
    'Peckemys':            ('', 2, 'omni', 0, '龟类', 'species'),  # 美国地狱溪组；**贝氏龟科**，2019 年命名；仅知甲壳
    'Saxochelys':          ('', 3, 'omni', 0, '龟类', 'species'),  # 美国地狱溪组；**贝氏龟科**，2019 年命名；背甲具明显中棱，与同层四种贝氏龟并存
    'Tullochelys':         ('', 2, 'omni', 0, '龟类', 'species'),  # 美国地狱溪组；仅知甲壳碎片
    'Paranecturus':        ('', 0.1, 'insect', 0, '两栖类', 'species'),  # 美国地狱溪组；**洞螈科**（Proteidae），**北美已知最早的洞螈科**；幼态持续、终生保留外鳃，与现生洞螈同型
    'Proamphiuma':         ('', 0.5, 'insect', 0, '两栖类', 'species'),  # 美国地狱溪组（83.6–63.4）；**鳗螈科**（Amphiumidae）的早期成员，身体细长、四肢极度退化
    'Cerberophis':         ('', 0.3, 'carn', 0, '有鳞类', 'species'),  # 美国地狱溪组；**真蛇下目**，Longrich et al. 2012 命名；仅知一件椎骨，是北美末白垩三种蛇之一（另两种为 Coniophis 与一条未命名的蝮型蛇）
    'Baioconodon':         ('', 1, 'omni', 0, '哺乳形类', 'species'),  # 美国地狱溪组最顶部与古新世（72.2–60.9）；**熊犬科**（Arctocyonidae）；**跨界存活**——是少数跨过 K-Pg 的北美哺乳之一
    'Mimatuta':            ('', 0.1, 'omni', 0, '哺乳形类', 'species'),  # 美国地狱溪组（72.2–63.4）；**熊犬科**，体型小于 Baioconodon；牙齿丘形，杂食
    'Oxyprimus':           ('', 0.05, 'insect', 0, '哺乳形类', 'species'),  # 美国地狱溪组（72.2–57.5）；**熊犬科**，牙齿三尖、尖锐，食虫
    'Paleoungulatum':      ('', 0.5, 'herb', 0, '哺乳形类', 'species'),  # 美国地狱溪组；**Periptychidae**，单型 P. hooleyi；牙齿丘形、釉质厚，是**最早的「有蹄」型哺乳之一**——该类群在古新世才爆发，这是它的前夜
    'Procerberus':         ('', 0.05, 'insect', 0, '哺乳形类', 'species'),  # 美国地狱溪组（72.2–60.9）；**食虫兽科**，跨界存活
    'Stygimys':            ('', 0.1, 'herb', 0, '哺乳形类', 'analog'),  # 美国地狱溪组（83.6–60.9）；**始磨齿兽科**多瘤齿兽，是地狱溪最常见的多瘤齿兽之一；牙齿粗短带瘤状脊，啃咬型
    'Thlaeodon':           ('', 0.05, 'insect', 0, '哺乳形类', 'analog'),  # 美国地狱溪组；**负鼠科**，仅知牙齿；属名「疣齿」指臼齿表面的瘤状结构
    'Thylacodon':          ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 美国地狱溪组（72.2–63.4）；**蛇纹兽科**（Herpetotheriidae），体型极小，与 Alphadon 同层
    'Valenopsalis':        ('', 5, 'herb', 0, '哺乳形类', 'species'),  # 美国地狱溪组（72.2–63.4）；**全齿兽科**（Taeniolabididae），**北美末白垩体型最大的多瘤齿兽之一**（约 5 kg）；门齿粗壮，啃咬硬植物
    # ── 坦桑尼亚加卢拉组拆段（Mtuka 100–95 / Namba 74–71）────────────
    # 原单元 ma 写的是 108–103（早期「中白垩」的笼统估计），把四个属全挡在窗外。
    # Widlansky et al. 2018 的古地磁把组内分成两段：Mtuka 约 100 Ma，
    # Namba 晚坎潘—早马斯特里赫特 74–71。两个单元分开建。
    'Rukwatitan':           ('', 10000, 'herb', 0, '蜥脚类', 'species'),  # 坦桑尼亚加卢拉组 Mtuka 段（森诺曼 ~100）；**泰坦巨龙类**，2014 年命名；仅知部分头后骨架，前肢相对长、肱骨粗壮；与马拉维的 Karongasaurus 近缘（Gorscak et al. 2014, JVP 34:1133）
    'Rukwasuchus':          ('', 50, 'carn', 0, '鳄形类', 'species'),  # 坦桑尼亚加卢拉组 Mtuka 段（森诺曼）；**佩罗鳄科**（Peirosauridae），2014 年命名；吻部短高、牙齿侧扁带锯齿，陆生伏击型（Sertich 与 O'Connor 2014）
    'Shingopana':           ('', 5000, 'herb', 0, '蜥脚类', 'species'),  # 坦桑尼亚加卢拉组 Namba 段（74–71）；**泰坦巨龙类**，2017 年命名；颈椎有独特的侧腔与附突，与南美的 Aeolosaurini 近缘——这是冈瓦纳内部的又一条联系（Gorscak et al. 2017, JVP）
    'Galulatherium':        ('', 0.05, 'insect', 0, '哺乳形类', 'analog'),  # 坦桑尼亚加卢拉组 Namba 段（74–71）；**哺乳形类**，2019 年命名；仅知一件下颌，牙齿形态接近北方的干群兽类，是东非晚白垩唯一的哺乳记录（O'Connor et al. 2019, Acta Palaeontol. Pol. 64:65）
    # ── 2024–2025 年新命名的属（文献补，PBDB 尚未收录或刚收录）─────
    # 来源：Wikipedia 年度综述（20XX in archosaur paleontology），逐条回溯原文。
    # 只收落在已有单元里的陆生属；海生与足迹一律不收。
    'Uriash':              ('', 8000, 'herb', 0, '蜥脚类', 'species'),  # 罗马尼亚 Densuș-Ciula 组（马斯特里赫特）；**泰坦巨龙类**，2025 年命名；哈采格岛已知最大的蜥脚类，体重远超同岛的 Magyarosaurus——说明「岛屿侏儒化」不是全岛一致的（Díez Díaz et al. 2025）
    'Ardetosaurus':        ('', 15000, 'herb', 0, '蜥脚类', 'species'),  # 美国 Morrison 组（启莫里）；**梁龙亚科**，2024 年命名；正模含 14 节尾椎与骨盆，尾椎有异常的气腔化，是北美梁龙类中最完整的一具之一（van der Linden et al. 2024）
    'Athenar':             ('', 5000, 'herb', 0, '蜥脚类', 'species'),  # 美国 Morrison 组（提通，犹他）；**梁龙科（叉龙亚科）**，2025 年命名；颈椎神经棘分叉、前部颈椎短，是 Morrison 最北的叉龙类记录（Whitlock et al. 2025）
    'Sidersaura':          ('', 15000, 'herb', 0, '蜥脚类', 'species'),  # 阿根廷 Huincul 组（森诺曼—土伦）；**雷巴齐斯龙科**，2024 年命名；体长 18 m，是该科已知最大的成员——此前认为雷巴齐斯龙类在晚白垩已被泰坦巨龙类取代（Lerzo et al. 2024）
    'Comptonatus':         ('', 1000, 'herb', 0, '鸟脚类', 'species'),  # 英国 Wessex 组（巴列姆）；**鸭嘴龙形类**，2024 年命名；正模含颅骨与大部分骨架，是英国已知最完整的早期鸭嘴龙形类（Lockwood et al. 2024）
    'Hesperonyx':          ('', 200, 'herb', 0, '鸟脚类', 'species'),  # 葡萄牙 Lourinhã 组（晚侏罗）；**禽龙类**，2024 年命名；仅知部分前肢与后肢，是伊比利亚半岛已知最早的禽龙类之一（Rotatori et al. 2024）
    'Vectidromeus':        ('', 10, 'herb', 0, '鸟脚类', 'species'),  # 英国 Wessex 组（巴列姆）；**棱齿龙类**，2024 年命名；与 Hypsilophodon 同层但前颌骨形态不同——这是怀特岛「小型鸟脚类多样性」的第一条证据（Longrich et al. 2024）
    'Anteavis':            ('', 5, 'carn', 0, '兽脚类', 'species'),  # 阿根廷 Ischigualasto 组（卡尼期）；**早期兽脚类**，2025 年命名；仅知后肢，胫骨细长、跖骨短，是南美最早的兽脚类之一（Martínez et al. 2025）
    'Ophiussasuchus':      ('', 200, 'carn', 0, '鳄形类', 'species'),  # 葡萄牙 Lourinhã 组（启莫里—提通）；**似鳄科**（Goniopholididae），2024 年命名；颅骨近乎完整，吻部宽扁（López-Rojas et al. 2024）
    'Kuttysuchus':         ('', 100, 'omni', 0, '坚蜥类', 'species'),  # 印度 Dharmaram 组（晚三叠）；**坚蜥类**（Paratypothoracini），2025 年命名；皮骨板形态独特，是印度半岛最早的坚蜥类之一（Haldar 等 2025）
    'Parvosuchus':         ('', 5, 'carn', 0, '坚蜥类', 'species'),  # 巴西 Santa Maria 组（拉丁—卡尼期）；**坚蜥类（Gracilisuchidae）**，2024 年命名；体型仅约 1 m，是已知最小的假鳄类之一（Müller 2024）
    'Schultzsuchus':       ('', 200, 'carn', 0, '主龙形类', 'species'),  # 巴西 Santa Maria 组（拉丁—卡尼期）；**波波龙类**，2024 年据原 Prestosuchus loricatus 重新命名；背部有两列皮骨板，是波波龙类中少见的装甲类型（Desojo 与 Rauhut 2024）
    'Tainrakuasuchus':     ('', 50, 'carn', 0, '主龙形类', 'species'),  # 巴西 Santa Maria 组（拉丁期）；**波波龙类**，2025 年命名；种名 bellator =「战士」；颅骨粗壮、齿冠侧扁（Müller et al. 2025）
    'Thikarisuchus':       ('', 20, 'carn', 0, '鳄形类', 'species'),  # 美国 Blackleaf 组（森诺曼，蒙大拿）；**新鳄类**，2025 年命名，归入新建立的 Wannchampsidae；牙齿形态独特（种名 xenodentes =「异齿」）（Allen et al. 2025）
    'Thilastikosuchus':    ('', 10, 'carn', 0, '鳄形类', 'species'),  # 巴西 Quiricó 组（早白垩）；**诺托鳄类**，2025 年命名；皮骨板呈规则的矩形，种名 scutorectangularis 即指此（Carvalho et al. 2025）
    # ── 英国韦尔登群补遗（贝里阿斯—巴列姆 135–128）────────────────
    # 单元原先只有 2 个属：PBDB 里「Wealden」是群名，按 formation=Wealden 查是 0 条，
    # 必须拆成 Wadhurst Clay / Tunbridge Wells Sand / Weald Clay / Hastings Beds 四个组。
    # 四组合并 48 属，补 21 个陆生属——含第一个被命名的恐龙 Megalosaurus。
    'Megalosaurus':        ('斑龙', 1000, 'carn', 0, '兽脚类', 'species'),  # 英国 Stonesfield 组正模（中侏罗 168–166），Wealden 群为未定种材料；**第一个被命名的恐龙**（Buckland 1824），也是「恐龙」（Dinosauria）这个类群名的词根；标本只含下颌与部分头后骨，长期被当成各种兽脚类的「默认归属」
    'Becklespinax':        ('贝克斯棘龙', 800, 'carn', 0, '兽脚类', 'species'),  # 英国 Wadhurst Clay（贝里阿斯—凡兰吉尼）；单型 B. altispinax；**神经棘极高**（长于椎体三倍），形似棘龙类的背帆但系统位置在坚尾龙类基干；原名 Acrocanthosaurus? altispinax，1988 年独立（Olshevsky 1988 命名）
    'Ornithodesmus':       ('鸟腱龙', 5, 'carn', 0, '兽脚类', 'species'),  # 英国怀特岛 Wessex/Wealden；单型 O. cluniculus，正模为一块骶椎；1897 年命名时被当成鸟，1913 年改归翼龙，**2007 年 Naish 与 Martill 据骶椎形态改归驰龙科**——翼龙那部分材料另立 Istiodactylus
    'Barilium':            ('巴里龙', 2000, 'herb', 0, '鸟脚类', 'species'),  # 英国 Wadhurst Clay（贝里阿斯—凡兰吉尼）；**禽龙科**，2010 年命名；原名 Iguanodon dawsoni，据腰带与后肢独立成属；与 Hypselospinus 同层（Norman 2010）
    'Hypselospinus':       ('高棘龙', 1000, 'herb', 0, '鸟脚类', 'species'),  # 英国 Wadhurst Clay；**禽龙科**，2010 年命名；原名 Iguanodon fittoni，神经棘高、体型比 Barilium 细（Norman 2010）
    'Valdosaurus':         ('瓦尔多人龙', 100, 'herb', 0, '鸟脚类', 'species'),  # 英国怀特岛与萨塞克斯；**树脚龙科**（Dryosauridae），1982 年命名；仅知股骨与部分腰带，是该科在欧洲最早的代表
    'Hylaeosaurus':        ('森林龙', 2000, 'herb', 0, '甲龙类', 'species'),  # 英国萨塞克斯 Wealden；**结节龙科**，Owen 1842 命名，是**甲龙类的命名属**；正模含部分骨架与肩刺，是 1842 年建立 Dinosauria 的三个属之一（另两个是 Megalosaurus 与 Iguanodon）
    'Pelorosaurus':        ('畸形龙', 10000, 'herb', 0, '蜥脚类', 'species'),  # 英国 Wealden；**腕龙科**，Owen 1842 命名；正模是一节肱骨，是欧洲最早被认出的蜥脚类之一
    'Haestasaurus':        ('海斯塔龙', 5000, 'herb', 0, '蜥脚类', 'species'),  # 英国 Hastings Beds（贝里阿斯）；单型 H. becklesii；原名 Pelorosaurus becklesii，2015 年据前肢独立成属；正模含皮肤印痕
    'Lonchodraco':         ('矛喙龙', 1, 'carn', 0, '翼龙类', 'species'),  # 英国 Wealden 与 Cambridge Greensand；**矛喙龙科**，2013 年命名；原名 Ornithocheirus giganteus，吻端有矛状突起
    'Hulkepholis':         ('', 100, 'carn', 0, '鳄形类', 'species'),  # 英国 Wadhurst Clay 与西班牙；**似鳄科**（Goniopholididae），2013 年命名；吻部细长，与同科的 Goniopholis 形态不同
    'Brodiechelys':        ('', 1, 'omni', 0, '龟类', 'species'),  # 英国 Purbeck 与 Wealden；**新疆龟科**（Xinjiangchelyidae）；水生小型龟
    'Helochelydra':        ('', 5, 'omni', 0, '龟类', 'species'),  # 英国 Wealden；**Helochelydridae 的命名属**；甲壳厚重、表面粗糙，陆生倾向
    'Hylaeochelys':        ('', 3, 'omni', 0, '龟类', 'species'),  # 英国 Wealden；甲壳较扁，水生
    'Pleurosternon':       ('', 10, 'omni', 0, '龟类', 'species'),  # 英国 Purbeck 与 Wealden；**Pleurosternidae 的命名属**；壳宽扁、颈长，水生
    'Tretosternon':        ('', 5, 'omni', 0, '龟类', 'species'),  # 英国 Wealden；**Helochelydridae**
    'Dorsetisaurus':       ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 英国 Purbeck 与 Wealden；**Dorsetisaurus 科（Anguimorpha）的命名属**；仅知颌骨与椎骨
    'Aegialodon':          ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Wadhurst Clay；**Aegialodontidae 的命名属**，仅知一件下臼齿；牙齿有发达的切割脊
    'Laolestes':           ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Purbeck 与 Wealden；**干群兽类（Dryolestidae）**；仅知牙齿
    'Loxaulax':            ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 英国 Wealden；**始兽科**（Eobaataridae，多瘤齿兽型）；牙齿粗短带瘤状脊
    'Spalacotherium':      ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Purbeck 与 Wealden；**Spalacotheriidae 的命名属**；牙齿呈独特的三角剪切结构
    # ── 英国 Purbeck 群补遗（贝里阿斯 143–139）──────────────────
    # 与韦尔登群同样的问题：PBDB 里查 formation='Purbeck' 是 0 条，得拆成
    # Lulworth 组（57 属）与 Durlston 组（14 属）。并集 65 属，补 39 个陆生属。
    # 这是全库最厚的一层微体脊椎：24 种哺乳形类 + 8 种蜥蜴 + 4 种两栖 + 3 种喙头类。
    'Albionbaatar':        ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 英国 Lulworth 组（贝里阿斯）；**Albionbaatar 科命名属**，多瘤齿兽型；仅知牙齿（Kielan-Jaworowska 与 Ensom 1994）
    'Amblotherium':        ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；**干群兽类（Dryolestidae）**，多个种；牙齿三尖剪切型
    'Apricosiren':         ('', 0.02, 'insect', 0, '两栖类', 'analog'),  # 英国 Lulworth 组；蝾螈，仅知颌骨与椎骨
    'Becklesius':          ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 英国 Purbeck；**副斑蜥科（Paramacellodidae）**，多个种；皮骨板覆盖全身
    'Bolodon':             ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；**斜齿兽科（Plagiaulacidae）**，多个种；门齿粗壮，啃咬型
    'Celtedens':           ('', 0.02, 'insect', 0, '两栖类', 'analog'),  # 英国 Purbeck 与西班牙；**阿尔巴螈科**，与摩洛哥的 Anoualerpeton 同科
    'Chunnelodon':         ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Lulworth 组；单型；种名 alopekodes =「像狐狸的」，指牙齿形态（Ensom 与 Sigogneau-Russell 1998）
    'Ctenacodon':          ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 英国 Purbeck 与北美 Morrison；**Allodontidae**，多个种；多瘤齿兽型
    'Dorsetodon':          ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Lulworth 组；单型；**Paurodontidae**（干群兽类）
    'Durlstodon':          ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Durlston 组；2020 年命名；单型
    'Durlstotherium':      ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Durlston 组；2020 年命名；单型
    'Durotrigia':          ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 英国 Lulworth 组；单型；种名 triconidens =「三锥齿」
    'Echinodon':           ('', 5, 'herb', 0, '鸟臀类', 'species'),  # 英国 Purbeck；**异齿龙科**（Heterodontosauridae），Owen 1861 命名；上颌前端有獠牙状大齿、颊齿呈叶状，是异齿龙科在欧洲的唯一代表
    'Gerhardodon':         ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；单型；**Pinheirodontidae**（多瘤齿兽型）
    'Homoeosaurus':        ('', 0.05, 'insect', 0, '喙头类', 'species'),  # 英国 Purbeck 与德国 Solnhofen；**楔齿蜥类（Homoeosauridae 命名属）**，多个种；体形似现生楔齿蜥
    'Kouriogenys':         ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；单型；**近磨兽科**（Peramuridae）
    'Magnimus':            ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Lulworth 组；单型；属名「大」是反讽，实际只有几克
    'Novaculadon':         ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；单型；**斜齿兽科**；种名 mirabilis =「奇异」指其独特的磨石状齿冠
    'Nuthetes':            ('', 20, 'carn', 0, '兽脚类', 'species'),  # 英国 Purbeck；**驰龙科**，Owen 1854 命名；仅知颌骨与牙齿，是欧洲最早的驰龙类记录之一；种名 destructor =「破坏者」
    'Opisthias':           ('', 0.1, 'herb', 0, '喙头类', 'species'),  # 英国 Purbeck 与北美 Morrison；**楔齿蜥类（Eilenodontinae）**；牙齿宽扁呈横脊，植食——该亚群以「咀嚼」著称
    'Owenodon':            ('', 300, 'herb', 0, '鸟脚类', 'species'),  # 英国 Durlston 组；鸟脚类（禽龙类基干）；原名 Iguanodon hoggii，2009 年独立成属
    'Parasaurillus':       ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 英国 Purbeck；单型；石龙子型硬皮蜥
    'Parviraptor':         ('', 0.05, 'carn', 0, '有鳞类', 'species'),  # 英国 Purbeck；**Anguimorpha**，是欧洲最早的巨蜥型类之一；种名「小盗贼」指其细小的颌骨（Evans 1994）
    'Peraiocynodon':       ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；**柱齿兽科（Docodontidae）**，多个种；PBDB 把它误标为硬骨鱼，实为哺乳形类
    'Peramuroides':        ('', 0.03, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；单型；**近磨兽科**
    'Peraspalax':          ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；**干群兽类（Dryolestidae）**，两个种；属名「似鼹鼠」指其掘土型下颌
    'Phascolestes':        ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；单型；**干群兽类**；种名 mustelula =「小鼬」
    'Plagiaulax':          ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；**斜齿兽科命名属**，Falconer 1857 命名；多瘤齿兽型，门齿粗壮
    'Pseudosaurillus':     ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 英国 Purbeck；单型；副斑蜥科
    'Purbicella':          ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 英国 Purbeck；单型；壁虎类（?Gekkota），2012 年命名
    'Saurillus':           ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 英国 Purbeck；**副斑蜥科**，多个种
    'Sunnybatrachus':      ('', 0.02, 'insect', 0, '两栖类', 'analog'),  # 英国 Purbeck；单型；无尾目
    'Sunnyodon':           ('', 0.02, 'herb', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；单型；**Paulchoffatiidae**，多瘤齿兽型
    'Taupezia':            ('', 0.05, 'insect', 0, '有鳞类', 'species'),  # 英国 Durlston 组；单型；石龙子型
    'Tinodon':             ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Purbeck 与北美 Morrison；**Tinodontidae 命名属**，多个种
    'Tongemys':            ('', 1, 'omni', 0, '龟类', 'species'),  # 英国 Purbeck；单型；**Compsemydidae**；属名「通古斯之龟」是误称，实产英国
    'Tribactonodon':       ('', 0.02, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Durlston 组；单型；三锥齿兽类
    'Triconodon':          ('', 0.05, 'carn', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；**三锥齿兽科命名属**，Owen 1859 命名；**中生代哺乳类的经典代表**，牙齿三主尖带切割脊
    'Trioracodon':         ('', 0.05, 'insect', 0, '哺乳形类', 'analog'),  # 英国 Purbeck；**三锥齿兽科**，多个种
    # ── 西班牙比利亚尔-德尔阿尔索维斯波组（提通—贝里阿斯 155–143）──
    # 新建单元。图里亚龙类的命名地，欧洲侏罗—白垩之交最厚的陆相序列。
    # PBDB 19 属里 6 个足迹属、1 个鱼、1 个海生龟，补 6 个陆生属。
    'Turiasaurus':         ('图里亚龙', 30000, 'herb', 0, '蜥脚类', 'species'),  # 西班牙 Villar del Arzobispo 组（提通—贝里阿斯 155–143）；**图里亚龙类（Turiasauria）的命名属**，2006 年命名；体长 30 m、体重 30–40 t，是**欧洲已知最大的陆生动物**；肱骨长 1.79 m，是已知蜥脚类中最大的之一（Royo-Torres et al. 2006, Science 314:1925）
    'Losillasaurus':       ('洛西利亚龙', 15000, 'herb', 0, '蜥脚类', 'species'),  # 西班牙 Villar del Arzobispo 组；**图里亚龙类**，2001 年命名；体长约 25 m，与 Turiasaurus 同层但体型小一号（Casanovas et al. 2001）
    'Galvesaurus':         ('加尔韦龙', 10000, 'herb', 0, '蜥脚类', 'species'),  # 西班牙 Villar del Arzobispo 组；**腕龙科**，2006 年命名；体长约 15 m，是该组三种蜥脚类里最小的一种——三种体型梯度并存（Royo-Torres et al. 2006）
    'Aragosaurus':         ('阿拉贡龙', 15000, 'herb', 0, '蜥脚类', 'species'),  # 西班牙 Villar del Arzobispo 组；**腕龙科**，Sanz et al. 1987 命名，是西班牙最早命名的恐龙之一；正模含部分骨架
    'Oblitosaurus':        ('', 300, 'herb', 0, '鸟脚类', 'species'),  # 西班牙 Villar del Arzobispo 组；**鸟脚类（鸭嘴龙形类基干）**，2023 年命名；种名 bunnueli 纪念导演布努埃尔；正模含牙齿与部分后肢（Sánchez-Fenollosa et al. 2023）
    'Riodevemys':          ('', 5, 'omni', 0, '龟类', 'species'),  # 西班牙 Villar del Arzobispo 组与葡萄牙；**Pleurosternidae**，2019 年命名；水生
    # ── 摩洛哥阿尔加纳盆地（晚三叠卡尼—诺利 237–227）──────────────
    # 北非晚三叠唯一的陆相脊椎序列。33 属里 16 个足迹属、8 个鱼，收 7 个真属。
    # 228 帧的西北非区（R08，5.60 Mkm²）一直空着，这一层正好填上。
    'Azendohsaurus':       ('阿森多龙', 100, 'herb', 0, '主龙形类', 'species'),  # 摩洛哥 Timezgadiouine 组（卡尼—诺利 237–227）与马达加斯加；**阿森多龙科（Azendohsauridae）的命名属**，1972 年命名；体长 2–3 m，**牙齿叶状带锯齿、颈椎有独特的骨化肌腱**——它是主龙形类里一条独立于恐龙的植食化路线（Flynn et al. 2010, JVP）
    'Arganasuchus':        ('', 300, 'carn', 0, '劳氏鳄类', 'species'),  # 摩洛哥 Timezgadiouine 组；**劳氏鳄科**，1999 年命名；仅知上颌与部分头后骨，是北非晚三叠唯一的劳氏鳄类（Jalil 1999）
    'Diodorus':            ('', 20, 'omni', 0, '主龙形类', 'species'),  # 摩洛哥 Timezgadiouine 组；**西里龙科**（Silesauridae），种名 scytobrachion =「皮革臂」；西里龙科是恐龙的姊妹群，这条把该类群的分布推到北非（Kammerer et al. 2012）
    'Moghreberia':         ('', 400, 'herb', 0, '二齿兽类', 'species'),  # 摩洛哥 Timezgadiouine 组；**Stahleckeriidae**，1980 年命名；**北非唯一的晚三叠二齿兽**；2023 年重释其头骨形态，确认与南非的 Placerias 近缘（Kammerer et al. 2023）
    'Parasuchus':          ('', 300, 'carn', 0, '植龙类', 'species'),  # 摩洛哥 Timezgadiouine 组与印度；**植龙科（Parasuchidae）的命名属**，吻部细长、牙齿交错咬合，鱼食为主
    'Almasaurus':          ('', 150, 'carn', 0, '两栖类', 'species'),  # 摩洛哥 Timezgadiouine 组；**Almasauridae 的命名属**，离片椎类；头骨宽扁，底栖伏击型
    'Dutuitosaurus':       ('', 150, 'carn', 0, '两栖类', 'species'),  # 摩洛哥 Timezgadiouine 组；**宽额鲵科**（Metoposauridae）；与同层的 Metoposaurus 并存，靠体型与吻部比例区分
    # ── 摩洛哥埃尔梅尔斯群（中侏罗巴柔—巴通 168–161）──────────────
    # 三个组的并集只有 7 属，但含已知最早的甲龙类 Spicomellus。
    # 168–173 帧的西北非区一直空着，这一层正好填上。
    'Atlasaurus':          ('阿特拉斯龙', 15000, 'herb', 0, '蜥脚类', 'species'),  # 摩洛哥 Guettioua 段（巴柔—巴通 168–165）；**腕龙科**，1999 年命名；**头骨相对身体异常大**（是其他腕龙类的两倍比例），前肢与后肢长度比也不同于同科——但它只有约 15 m，是该科较小的成员（Monbaron et al. 1999）
    'Adratiklit':          ('', 3000, 'herb', 0, '剑龙类', 'species'),  # 摩洛哥 El Mers III（巴柔—巴通 168–161）；**剑龙科**，2019 年命名；**把剑龙科的确定记录往前推到中侏罗**——此前该科在非洲只有凡兰吟期的零星牙齿（Maidment et al. 2019, Gondwana Res.）
    'Spicomellus':         ('', 1000, 'herb', 0, '甲龙类', 'species'),  # 摩洛哥 El Mers III；**甲龙类**，2021 年命名；正模是一段肋骨的碎片——**肋骨上直接融合着皮内骨刺**，这种「骨刺长在肋骨上」的结构在其他甲龙类里从未见过；它把甲龙类的起源从晚侏罗推到中侏罗，是**已知最早的甲龙类**（Maidment et al. 2021, Nat. Ecol. Evol.）
    'Thyreosaurus':        ('', 2000, 'herb', 0, '剑龙类', 'species'),  # 摩洛哥 El Mers III；**剑龙科**，2024 年命名；背甲由厚实的骨板组成，与 Adratiklit 同层但骨板形态不同——两种剑龙科并存（Maidment et al. 2024）
    'Siderops':             ('', 100, 'carn', 0, '两栖类', 'species'),  # 澳大利亚昆士兰 Evergreen 组（早侏罗 193–175）；**离椎螈（Chigutisauridae）**，1983 年命名；体长 2.5 m，头骨宽扁、边缘有锯齿状骨板；该科在南美、南非、印度都有记录，这是**澳洲的唯一代表**（Warren & Hutchinson 1983）

    # ── 新疆准噶尔石树沟群（中—晚侏罗 164–157）─────────────────────
    # 这一层是亚洲中晚侏罗最完整的陆相脊椎动物群，此前只挂了 14 属（3 帧），
    # 缺的全是微体与龟鳄——它们正是判断「湿润河湖相」与「干旱戈壁相」的分界。
    'Annemys':              ('', 1.5, 'omni', 0, '龟类', 'clade'),  # 准噶尔石树沟群 + 吐鲁番齐古组；**新疆龟科**，2000 年命名（模式种 A. latiens 原归 Xinjiangchelys）；西伯利亚 Itat 组（巴通期）的 A. sp. 是**该属最老的记录**；吐鲁番鄯善「Mesa Chelonia」一处就堆了约 1800 只——干旱期水体退缩、龟群聚集后干死，再被暴雨泥流就地掩埋（Wings et al. 2012, Naturwissenschaften）
    'Dsungarodon':          ('', 0.04, 'omni', 0, '哺乳形类', 'analog'),  # 准噶尔齐古组（牛津期）柳树沟骨层 + 石树沟组上部；**柱齿兽类**（Simpsonodontidae），2005 年命名；下臼齿有大型「假三角座」，咀嚼为**四阶段横向研磨**——除切割外还有磨碎功能，食性偏杂食甚至植食；与欧洲的 Simpsonodon、Krusatodon 近缘而非亚洲其他柱齿兽（Pfretzschner et al. 2005, Acta Palaeontol. Pol.）
    'Junggarsuchus':        ('', 2, 'carn', 0, '鳄形类', 'analog'),  # 准噶尔石树沟群五彩湾组（卡洛夫—牛津 165–161）；**楔鳄类**（Sphenosuchia），2004 年命名；**完全陆生、四肢直立行走**，肩带与腰带结构接近兽脚类而非现生鳄——它是鳄形类早期「陆生疾走」路线的直接证据（Clark et al. 2004, Nature）
    'Klamelia':             ('', 0.3, 'herb', 0, '哺乳形类', 'analog'),  # 准噶尔石树沟群五彩湾组 165–161；**三列齿兽类**（Tritylodontidae），1984 年命名；仅知牙齿与颌骨碎片，颊齿有多个纵列齿尖，靠前后向研磨植食
    'Kryptodrakon':         ('', 0.4, 'carn', 0, '翼龙类', 'analog'),  # 准噶尔石树沟群 161–155；**已知最早的翼手龙类**（Pterodactyloidea），2014 年命名；翼展约 1.4 m，掌骨已延长但未到后期翼手龙类的程度——把翼手龙类的起源从晚侏罗推到中侏罗（Andres, Clark & Xu 2014, Curr. Biol.）
    'Sericipterus':         ('', 0.5, 'pisc', 0, '翼龙类', 'analog'),  # 准噶尔石树沟群 161–155；**喙嘴龙科**（Rhamphorhynchidae），2010 年命名；翼展约 1.7 m，前上颌骨有纵向嵴，牙齿细长前倾——捕鱼（Andres et al. 2010, JVP）
    # ── 新疆准噶尔齐古组（晚侏罗牛津 158–149，柳树沟骨层）─────────────
    # 这一层是亚洲晚侏罗唯一的「微体为主」动物群，与石树沟群同盆地、上下相接。
    'Nominosuchus':         ('', 2, 'carn', 0, '鳄形类', 'analog'),  # 准噶尔齐古组柳树沟 + 蒙古 Shar Teg；**阿托波龙科**（Atoposauridae），小型陆生鳄形类；头骨短宽、吻部钝，牙齿细尖——捕食无脊椎与小型脊椎
    'Sineleutherus':        ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # 准噶尔齐古组柳树沟骨层（模式种 S. uyguricus，2010 年命名）+ 西伯利亚 Itat 组；**始兽科**（Eleutherodontidae，异兽类）；牙齿有平行纵列齿尖，前后向研磨——植食。柳树沟动物群里它代表异兽类这一支
    'Tegotherium':          ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # 准噶尔齐古组柳树沟 + 蒙古 Shar Teg；**柱齿兽类**（Tegotheriidae 的命名属）；颊齿宽、齿尖低钝，磨碎型——与同层的 Dsungarodon 分工不同
    # ── 新疆准噶尔吐谷鲁群连木沁组（乌尔禾，早白垩 130–119）──────────
    # 这一层就是「乌尔禾动物群」：翼龙与龟鳄为主，恐龙只有零散牙齿与骨。
    'Dracochelys':          ('', 1, 'omni', 0, '龟类', 'analog'),  # 准噶尔吐谷鲁群连木沁组；**大贝类龟**（Macrobaenidae），1992 年命名；双枚小孔状的颈盾结构是本属的鉴别特征，与同层的 Ordosemys 靠甲壳纹饰与颈板形状区分
    'Edentosuchus':         ('', 5, 'carn', 0, '鳄形类', 'analog'),  # 准噶尔吐谷鲁群连木沁组；**原鳄类**（Protosuchia），1973 年命名；头骨短高、牙齿有锯齿，陆生捕食者——原鳄类在早白垩已很稀少，这是亚洲最晚的记录之一
    'Gobiops':              ('', 1, 'carn', 0, '两栖类', 'analog'),  # 准噶尔吐谷鲁群连木沁组 + 蒙古；**短头鲵科**（Brachyopidae），离片椎类；头骨宽扁、眼窝靠前，底栖伏击型——离片椎类在早白垩已接近末路
    'Lonchognathosaurus':   ('', 20, 'pisc', 0, '翼龙类', 'analog'),  # 准噶尔吐谷鲁群连木沁组；**准噶尔翼龙科**，2004 年命名；吻端尖细如矛、前上颌骨有低嵴，与 Dsungaripterus 同层共存但吻形不同——两者靠取食方式分开
    'Noripterus':           ('', 10, 'pisc', 0, '翼龙类', 'analog'),  # 准噶尔吐谷鲁群连木沁组；**准噶尔翼龙科**，1973 年命名；体型比 Dsungaripterus 小一半，牙齿粗壮、齿列限于吻端——同层三种准噶尔翼龙科并存
    # ── 新疆哈密胜金口组（早白垩阿普特，哈密翼龙动物群）────────────────
    'Hamipterus':           ('哈密翼龙', 8, 'pisc', 0, '翼龙类', 'species'),  # 新疆哈密胜金口组（阿普特）；**哈密翼龙科**（Istiodactylidae），2014 年命名；**一处产地已采出数百个个体与 215 枚三维保存的蛋**，蛋内还有胚胎骨骼——这是全球已知规模最大的翼龙繁殖群，说明哈密曾是翼龙集群产卵地（Wang et al. 2014, Curr. Biol.；蛋与胚胎见 Wang et al. 2017, Science）
    # ── 印度普兰希塔—戈达瓦里盆地默莱里组（上/下两段，晚三叠）──────────
    # 这一层是**印度板块还没离开冈瓦纳时的动物群**，也是印度唯一的晚三叠陆相脊椎层。
    'Alwalkeria':           ('艾沃克龙', 25, 'carn', 0, '蜥臀类', 'analog'),  # 下默莱里组（卡尼期）；**艾雷拉龙类或基干蜥臀类**，1994 年命名（原名 Walkeria 已被苔藓虫占用，故改名）；已知颌骨、椎体与后肢，是印度最早的恐龙之一
    'Malerisaurus':         ('', 10, 'carn', 0, '主龙形类', 'analog'),  # 下默莱里组 + 提基组；**原蜥形类**（Protorosauria），1980 年命名；体长约 1.5 m，颈部略长、后肢长于前肢——双足行走的早期主龙形类
    'Panthasaurus':         ('', 100, 'carn', 0, '两栖类', 'analog'),  # 下默莱里组；**宽额鲵科**（Metoposauridae），原名 Metoposaurus maleriensis，2019 年独立成属；头骨宽扁、眼窝靠前，底栖伏击
    'Jaklapallisaurus':     ('', 100, 'herb', 0, '蜥脚形类', 'analog'),  # 上默莱里组 + 下达马拉姆组（诺利—瑞替）；**Unaysauridae**，2011 年命名；比同时代的蜥脚形类更粗壮
    'Nambalia':             ('', 120, 'herb', 0, '蜥脚形类', 'analog'),  # 上默莱里组；**基干蜥脚形类**，2011 年命名；正模含至少三个不同体型个体的部分头后骨，堆在一起
    'Maleriraptor':         ('马拉利盗龙', 30, 'carn', 0, '蜥臀类', 'analog'),  # 上默莱里组（早诺利）；**艾雷拉龙类**，2025 年命名；正模 ISIR 282 早在 1985 年前就采到，因无法与下段的 Alwalkeria 比对而搁置了 40 年
    'Kranosaura':           ('', 10, 'carn', 0, '主龙形类', 'analog'),  # 上默莱里组；**Protopyknosia**（厚头主龙形类），2021 年命名；仅知两枚 9 cm 的穹顶状额顶骨——**与后期肿头龙类趋同**，与北美三叠纪的 Triopticus 互为姊妹群
    'Compsocerops':         ('', 60, 'carn', 0, '两栖类', 'analog'),  # 上默莱里组 + 巴西圣玛丽亚组；**离椎螈科**（Chigutisauridae），头骨宽扁、侧缘有锯齿状骨板
    'Kuttycephalus':        ('', 50, 'carn', 0, '两栖类', 'analog'),  # 上默莱里组；**离椎螈科**，与上者同层共存，靠头骨轮廓与枕部结构区分
    # ── 印度德干插层（马斯特里赫特 68–66）──────────────────────────
    # **印度板块孤立漂移时唯一的哺乳动物窗口**。全是筛洗微体，体重按臼齿大小推算。
    'Deccanolestes':        ('', 0.03, 'insect', 0, '哺乳类', 'analog'),  # 德干插层 Naskal（马斯特里赫特）；**真兽类**，1988 年命名；除牙齿外还有距骨、跟骨、肱骨与尺骨——是**晚白垩真兽类里解剖最完整的之一**，系统位置长期争议（基干真兽类 / 与 euarchontans 近缘）；被认为**跨 K-Pg 存活**（Prasad & Sahni 1988；Prasad et al. 1994；Wilson et al. 2007）
    'Sahnitherium':         ('', 0.05, 'insect', 0, '哺乳类', 'analog'),  # 德干插层 Rangapur；**真兽类**，2003 年命名；仅知一枚上臼齿，是印度晚白垩第三种真兽
    'Kharmerungulatum':     ('', 1, 'omni', 0, '哺乳类', 'analog'),  # 德干插层 Kisalpuri；**原始有蹄类**（archaic ungulate），2007 年命名；牙齿已出现原始的有蹄类形态——是**已知最早的有蹄类之一**
    'Bharattherium':        ('', 1, 'herb', 0, '哺乳类', 'analog'),  # 德干插层 Kisalpuri；**南美兽科**（Sudamericidae，冈瓦纳兽类），2007 年命名；**高冠齿**——同期层位已找到禾草，推测它是**最早啃食禾草的哺乳动物**之一；与南美、马达加斯加、南极的同类构成冈瓦纳陆块联系的证据；也被认为跨 K-Pg 存活
    'Dakshina':             ('', 0.5, 'herb', 0, '哺乳类', 'analog'),  # 德干插层 Naskal；**南美兽科**（冈瓦纳兽类）；与 Bharattherium 同科不同属，靠臼齿脊纹区分
    'Avashishta':           ('', 0.1, 'herb', 0, '哺乳类', 'analog'),  # 德干**下插层**（Bacharam，稍早于插层主体）；**异兽类**（Haramiyida），2006 年命名；晚白垩异兽类在冈瓦纳极少见，这一条把该类群的分布推到印度
    'Indobatrachus':        ('', 0.05, 'insect', 0, '两栖类', 'analog'),  # 德干插层（孟买一带）；**蛙类**，原名 Rana malabarica；德干玄武岩之间最常见的脊椎化石之一，蝌蚪与成体都有
    'Kurmademys':           ('', 20, 'omni', 0, '龟类', 'analog'),  # 印度南部 Kallamedu 与德干插层；**博特龟科**（Bothremydidae，侧颈龟），2006 年命名；博特龟科在白垩纪末遍布冈瓦纳
    # ── 印度达马拉姆组（上/下两段，晚三叠—早侏罗）──────────────────
    'Venkatasuchus':        ('', 150, 'omni', 0, '坚蜥类', 'analog'),  # 下达马拉姆组（诺利中晚期）；**坚蜥类**（Typothoracini），2023 年命名；皮骨板上有脊与深沟，与同层的 Kuttysuchus 靠背隆起形态区分——两个近缘坚蜥类同层共存
    'Lamplughsaura':        ('', 300, 'herb', 0, '蜥脚形类', 'analog'),  # 上达马拉姆组（赫塘—辛涅缪尔）；**基干蜥脚形类**，2007 年命名；体长约 4 m，前肢已略长于后肢但仍能双足行走——蜥脚类四足化的中间状态
    'Pradhania':            ('', 150, 'herb', 0, '蜥脚形类', 'analog'),  # 上达马拉姆组；**大椎龙科**（Massospondylidae），2007 年命名；颈部较长、体型纤细
    # ── 泰国呵叻高原（普卡东组 /  Sao Khua 组，晚侏罗—早白垩）──────────
    # khor 块此前 51 个区实例 own=0：库里唯一的泰国单元装的是别组的属。
    'Phuwiangvenator':      ('', 400, 'carn', 0, '兽脚类', 'analog'),  # Sao Khua 组（巴列姆—阿普特）；**大盗龙类**，2019 年命名；体长约 5.5 m，手部与 foot 已出现大盗龙类的加长特征
    'Vayuraptor':           ('', 150, 'carn', 0, '兽脚类', 'analog'),  # Sao Khua 组；**大盗龙类**，2019 年命名；比 Phuwiangvenator 小而纤细，两者同层靠体型分开——东南亚最早的大盗龙类记录
    'Siamosuchus':          ('', 30, 'pisc', 0, '鳄形类', 'analog'),  # Sao Khua 组（Phu Phok）；**棱角鳄科**（Goniopholididae），2007 年命名；吻部中长、牙齿略钝，河湖捕食
    'Varanosuchus':         ('', 5, 'carn', 0, '鳄形类', 'analog'),  # Sao Khua 组（2024 年命名）；**阿托波龙科**（Atoposauridae），小型、头骨短宽，陆生捕食无脊椎与小型脊椎
    'Isanemys':             ('', 5, 'omni', 0, '龟类', 'analog'),  # Sao Khua 组；**阿杜龟科**（Adocidae），侧颈龟；甲壳较扁，河湖底栖
    'Protoshachemys':       ('', 10, 'omni', 0, '龟类', 'analog'),  # Sao Khua 组；**阿杜龟科**，与 Shachemys 近缘但更原始——阿杜龟科在东南亚的早期代表
    'Chalawan':             ('', 300, 'pisc', 0, '鳄形类', 'analog'),  # 普卡东组上部（Nong Bua Lamphu）；**扁鳄科**（Pholidosauridae），2019 年命名；仅知一件近乎完整的下颌——**是该组保存最好的脊椎化石**；原归 Sunosuchus thailandicus，后独立成属
    'Indosinosuchus':       ('', 150, 'pisc', 0, '鳄形类', 'analog'),  # 普卡东组（Phu Noi）；**海鳄亚目中的真蜥鳄科**（Teleosauridae），2019 年命名；**淡水生活**——真蜥鳄科通常是海生的，这一条是罕见的淡水记录；**2026 年修订**：半岛印中鳄 I. peninsularis 与 I. kalasinensis 无明显形态差异，判为后者的次异名
    'Kalasinemys':          ('', 5, 'omni', 0, '龟类', 'analog'),  # 普卡东组（Phu Noi）；**新疆龟科**，2019 年命名；有头骨与甲壳
    'Phunoichelys':         ('', 3, 'omni', 0, '龟类', 'analog'),  # 普卡东组（Phu Noi）；**新疆龟科**，与 Kalasinemys 同层共存
    'Yakemys':              ('', 10, 'omni', 0, '龟类', 'analog'),  # 普卡东组；**大贝类龟**（Macrobaenidae），2021 年命名；甲壳有多列纵向脊
    'Basilochelys':         ('', 20, 'omni', 0, '龟类', 'analog'),  # 普卡东组（Kham Phok）；**鳖型类**（Trionychoid），2014 年命名；甲板退化、边缘柔软
    'Minimocursor':         ('', 10, 'herb', 0, '鸟臀类', 'analog'),  # 普卡东组（Phu Noi）；**基干新鸟臀类**，2023 年命名；体长约 1 m，几乎完整的关节连接骨架 + 下颌 + 后肢，是东南亚该类的第一件完整材料
    'Uragasaurus':          ('', 10000, 'herb', 0, '蜥脚类', 'analog'),  # 普卡东组（Phu Noi）；**马门溪龙科**，2022 年命名；仅知一枚前段背椎，同产地另有颅后材料但未归入——**东南亚罕见的马门溪龙科记录**
    # ── 泰国 Khok Kruat 组（阿普特 121–112）────────────────────────
    'Khoratosuchus':        ('', 30, 'pisc', 0, '鳄形类', 'analog'),  # Khok Kruat 组（呵叻）；**基干新鳄类**，2009 年命名；吻部短、牙齿细密，河湖捕食
    'Nagatitan':            ('', 10000, 'herb', 0, '蜥脚类', 'analog'),  # Khok Kruat 组（猜也蓬）；**真蜥脚类**（Euhelopodidae）；与 Sao Khua 组的 Phuwiangosaurus 同科，是该科在东南亚的第二处记录
    'Ratchasimasaurus':     ('', 1000, 'herb', 0, '鸟脚类', 'analog'),  # Khok Kruat 组（呵叻）；**禽龙类**，2011 年命名；仅知一件齿骨，牙齿排列与齿冠形态已属禽龙类
    'Siamodon':             ('', 800, 'herb', 0, '鸟脚类', 'analog'),  # Khok Kruat 组；**禽龙类**，2011 年命名；上颌骨带齿列，齿冠有粗大的边缘小齿
    'Siamraptor':           ('', 2000, 'carn', 0, '兽脚类', 'analog'),  # Khok Kruat 组；**鲨齿龙类**，2019 年命名；体长约 8 m，头骨碎片与椎体显示与非洲—南美的鲨齿龙类近缘——**东南亚第一个明确命名的鲨齿龙类**
    'Sirindhorna':          ('', 3000, 'herb', 0, '鸟脚类', 'analog'),  # Khok Kruat 组；**鸭嘴龙形类**（Hadrosauroidea），2015 年命名；齿骨与脑颅，是东南亚最早的鸭嘴龙形类之一
    'Shachemys':            ('', 10, 'omni', 0, '龟类', 'analog'),  # Khok Kruat 组；**阿杜龟科**（Adocidae），侧颈龟；与蒙古、中国的同类构成亚洲白垩纪的连续分布
    # ── 西西伯利亚舍斯塔科沃（Ilek 组，巴列姆—阿普特 126–113）──────────
    # wsib 块此前 88 个区实例、0 个单元——全库最大的无单元空白。
    'Sibirotitan':          ('', 10000, 'herb', 0, '蜥脚类', 'analog'),  # Ilek 组（舍斯塔科沃）；**巨龙形类**，2018 年命名；以 8 节荐椎融合成的「星形荐椎」为特征，是西伯利亚少见的蜥脚类
    'Kiyacursor':           ('', 100, 'carn', 0, '兽脚类', 'analog'),  # Ilek 组（舍斯塔科沃）；**西北阿根廷龙科**（Noasauridae），2024 年命名；后肢纤细、善于奔跑——该类群在亚洲北部的首次记录
    'Xenocretosuchus':      ('', 1, 'herb', 0, '哺乳形类', 'analog'),  # Ilek 组（舍斯塔科沃）；**三列齿兽类**（Tritylodontidae），1999 年命名；**白垩纪的三列齿兽极罕见**——该类群在侏罗纪末已近绝灭，这是最晚的记录之一
    'Kyasuchus':            ('', 30, 'carn', 0, '鳄形类', 'analog'),  # Ilek 组（舍斯塔科沃）；**沙尔泰鳄科**（Shartegosuchidae），小型陆生鳄形类
    'Tagarosuchus':         ('', 20, 'carn', 0, '鳄形类', 'analog'),  # Ilek 组（舍斯塔科沃）；**沙尔泰鳄科**，与上者同层共存
    'Kiyatriton':           ('', 0.1, 'carn', 0, '两栖类', 'analog'),  # Ilek 组（舍斯塔科沃）；**有尾类**（蝾螈），西伯利亚白垩纪少见的滑体两栖
    'Ilekia':               ('', 0.05, 'insect', 0, '有鳞类', 'analog'),  # Ilek 组（舍斯塔科沃）；**副石龙子科**（Paramacellodidae），小型蜥蜴
    'Shestakovia':          ('', 0.1, 'insect', 0, '有鳞类', 'analog'),  # Ilek 组（舍斯塔科沃）；**异蜥科**（Xenosauridae），与现生异蜥近缘
    'Kiyatherium':          ('', 0.03, 'insect', 0, '哺乳类', 'analog'),  # Ilek 组（舍斯塔科沃）；**张和兽科**（Zhangheotheriidae），对齿兽类
    'Kemchugia':            ('', 0.03, 'insect', 0, '哺乳类', 'analog'),  # Ilek 组（大克姆丘格）；**双凫兽科**（Amphilestidae），始兽类
    'Acinacodus':           ('', 0.03, 'insect', 0, '哺乳类', 'analog'),  # Ilek 组（舍斯塔科沃）；**Amphidontidae**，始兽类；臼齿有独特的切割脊
    'Baidabatyr':           ('', 0.05, 'insect', 0, '哺乳类', 'analog'),  # Ilek 组（舍斯塔科沃）；多瘤齿兽类，臼齿齿尖排列是亚洲白垩纪少见的类型
    'Yermakia':             ('', 0.03, 'insect', 0, '哺乳类', 'analog'),  # Ilek 组（舍斯塔科沃）；**Tinodontidae**，对齿兽类
    'Sibirotherium':        ('', 0.04, 'herb', 0, '哺乳形类', 'analog'),  # Ilek 组（舍斯塔科沃）；**柱齿兽类**（Tegotheriidae）；与蒙古 Shar Teg 的 Tegotherium 近缘
    'Evgenavis':            ('', 0.05, 'insect', 0, '鸟类', 'analog'),  # Ilek 组（舍斯塔科沃）；**反鸟**，2014 年命名；仅知一件叉骨
    'Mystiornis':           ('', 0.04, 'insect', 0, '鸟类', 'analog'),  # Ilek 组（舍斯塔科沃）；**反鸟**（Mystiornithidae），与上者同层——西伯利亚白垩纪少见的鸟类记录
    # ── 哈萨克斯坦 Bostobe 组（桑托—坎潘 86–72）──────────────────────
    # kaz 块 81 个区实例、此前只 3 个单元。这些属在 228–66 网格内的唯一
    # 记录就是本组，属级区间按本组跨度记（不是「调到能出场」）。
    'Aralosaurus':          ('', 2500, 'herb', 1, '鸟脚类', 'analog'),  # Bostobe 组；**鸭嘴龙科**，1968 年命名；**亚洲最早的鸭嘴龙科之一**，头骨有中空鼻嵴
    'Batyrosaurus':         ('', 1000, 'herb', 1, '鸟脚类', 'analog'),  # Bostobe 组；**鸭嘴龙形类**（2012 年命名）；与 Aralosaurus 同层靠体型与齿列分开
    'Aralazhdarcho':        ('', 10, 'carn', 0, '翼龙类', 'analog'),  # Bostobe 组；**神龙翼龙科**（Azhdarchidae），2007 年命名；翼展约 3 m，颈椎极度延长
    'Samrukia':             ('', 10, 'carn', 0, '翼龙类', 'analog'),  # Bostobe 组；2011 年按「巨型鸟类的下颌」命名，后重释为**神龙翼龙科的下颌**——与本单元另一种翼龙同目不同属
    'Kansajsuchus':         ('', 100, 'pisc', 0, '鳄形类', 'analog'),  # Bostobe 组；**副鳄科**（Paralligatoridae），吻部中长，河湖捕食
    'Zholsuchus':           ('', 50, 'carn', 0, '鳄形类', 'analog'),  # Bostobe 组；小型鳄形类
    'Khunnuchelys':         ('', 20, 'omni', 0, '龟类', 'analog'),  # Bostobe 组；**鳖科**，甲板退化
    'Anatolemys':           ('', 5, 'omni', 0, '龟类', 'analog'),  # Bostobe 组；**大贝类龟**（Macrobaenidae）
    'Bishara':              ('', 0.02, 'insect', 0, '两栖类', 'analog'),  # Bostobe 组；**锄足蟾类**，小型蛙
    'Eoscapherpeton':       ('', 0.2, 'carn', 0, '两栖类', 'analog'),  # Bostobe 组；**隐鳃鲵科**（Cryptobranchidae），与现生大鲵同科——水栖
    'Parazhelestes':        ('', 0.05, 'herb', 0, '哺乳类', 'analog'),  # Bostobe 组；**Zhelestidae**，白垩纪的基干有胎盘类；牙齿低冠、有磨蚀面，偏植食
    'Zhalmouzia':           ('', 0.03, 'herb', 0, '哺乳类', 'analog'),  # Bostobe 组；**Zhelestidae**，与上者同科不同属
    # ── 雅库特 Teete（Batylykh 组，早白垩 138–125）────────────────────
    # 北极圈内唯一成层的早白垩陆相微体点。vero 块 57 个区实例、此前 0 个单元。
    'Cryoharamiya':         ('', 0.05, 'herb', 0, '哺乳形类', 'analog'),  # Batylykh 组 Teete；**真异兽类**（Euharamiyida），2019 年命名；牙齿多列齿尖、前后向研磨——植食。**异兽类在北极圈的首次记录**
    'Sangarotherium':       ('', 0.03, 'insect', 0, '哺乳类', 'analog'),  # Batylykh 组 Teete；**真三尖齿兽类**（Eutriconodonta），2023 年命名；论文标题「从亚洲到美洲」——该属被用来讨论三尖齿兽类的白令陆桥扩散
    'Khorotherium':         ('', 0.03, 'herb', 0, '哺乳形类', 'analog'),  # Batylykh 组 Teete；**柱齿兽类**（Tegotheriidae）；与蒙古 Shar Teg、西西伯利亚的同类构成亚洲连续的柱齿兽分布
    'Kulgeriherpeton':      ('', 0.1, 'carn', 0, '两栖类', 'analog'),  # Batylykh 组 Teete；Teete 唯一的命名两栖属（K. ultimus），材料为颅骨与椎体
    'Yuanotherium':         ('', 0.8, 'herb', 0, '哺乳形类', 'analog'),  # 准噶尔石树沟群 161–155；**三列齿兽类**，2009 年命名；与 Klamelia 同层共存，靠颊齿列数与齿尖排布区分——石树沟群一层就有两种三列齿兽
    # ── 苏格兰埃尔金（Lossiemouth 砂岩，晚三叠 228–216）────────────────
    # 全库最早的「小型主龙形类为主」动物群；距今 228 帧正好是网格最老的一帧。
    'Saltopus':             ('', 1, 'carn', 0, '恐龙形类', 'analog'),  # Lossiemouth 砂岩；**恐龙形类**（Dinosauromorpha），2011 年重新描述后确认不是恐龙本身；体长约 60 cm，后肢长、双足奔跑
    'Scleromochlus':        ('', 0.01, 'insect', 0, '主龙形类', 'analog'),  # Lossiemouth 砂岩；**鸟颈类主龙**，体长仅约 18 cm，体重十克级——**三叠纪最小的主龙形类之一**；与翼龙类的亲缘长期争议
    'Erpetosuchus':         ('', 2, 'carn', 0, '主龙形类', 'analog'),  # Lossiemouth 砂岩 + 美国纽黑文；**厄鳄科**（Erpetosuchidae）的命名属，体长约 50 cm，四足行走的陆生捕食者
    'Leptopleuron':         ('', 0.5, 'herb', 0, '副爬行类', 'analog'),  # Lossiemouth 砂岩；**前棱蜥科**（Procolophonidae），体长约 25 cm，颊部有突出的鳞骨棘——前棱蜥类在三叠纪末的欧洲代表
    'Brachyrhinodon':       ('', 5, 'herb', 0, '喙头龙类', 'analog'),  # Lossiemouth 砂岩；**喙头龙类**（Rhynchosauria），吻部短宽、颊齿成排研磨——与印度的 Hyperodapedon 同目不同属

    # ── 江西赣州河口群（最晚白垩 72–66）──────────────────────────────
    # 中国最完整的「窃蛋龙类 + 哺乳类」共层动物群。
    'Yubaatar':             ('', 0.15, 'herb', 0, '哺乳类', 'analog'),  # 赣州河口群；**多瘤齿兽类**（Cimolodonta），2015 年命名；臼齿多列齿尖，植食——华南最晚白垩少见的哺乳动物实体材料
    'Erythrobaatar':        ('', 0.2, 'herb', 0, '哺乳类', 'analog'),  # 赣州河口群；**多瘤齿兽类**（Taeniolabidoidea），与 Yubaatar 同层不同科
    'Eurycephalosuchus':    ('', 3, 'carn', 0, '鳄形类', 'analog'),  # 赣州河口群；**阿托波龙科**（Atoposauridae），2022 年命名；头骨短宽、牙齿细尖，小型陆生鳄形类
    'Yechilacerta':         ('', 0.03, 'insect', 0, '有鳞类', 'analog'),  # 赣州河口群；**Gilmoreteiidae**，小型蜥蜴，与蒙古的同类构成亚洲最晚白垩的连续分布

    # ── 甘肃新民堡群中沟组（早白垩 126–104）──────────────────────────
    'Gansubatrachus':       ('', 0.02, 'insect', 0, '两栖类', 'analog'),  # 中沟组；**蛙类**，2023 年命名；甘肃早白垩唯一的命名两栖属
    # ── 2021–2023 新属（B 站《古生物简讯》文集批次 1）────────────────
    'Dzharatitanis':        ('', 6000, 'herb', 0, '蜥脚类', 'analog'),  # 乌兹别克贝斯克提组（土仑）；**雷巴奇斯龙科**，2021 年命名；正模仅一块前段尾椎，是该科在亚洲的唯一记录、也是最晚记录之一
    'Ulughbegsaurus':       ('', 1500, 'carn', 0, '兽脚类', 'analog'),  # 贝斯克提组；**鲨齿龙类**，2021 年命名；体长 7.5–8 m、体重逾 1 t，是土仑期中亚的顶级掠食者
    'Dzharaonyx':           ('', 1, 'insect', 0, '兽脚类', 'analog'),  # 贝斯克提组；**阿瓦拉慈龙类**，2022 年命名；体型极小，前肢特化为单指挖掘型
    'Tuebingosaurus':       ('', 700, 'herb', 0, '蜥脚形类', 'analog'),  # 德国特罗辛根组（诺利）；**大脚类**（Massopoda），2022 年命名；原被归入「普氏」板龙，正模含腰带、尾椎与后肢
    'Transylvanosaurus':    ('', 25, 'herb', 0, '鸟脚类', 'analog'),  # 罗马尼亚哈采格盆地（马斯特里赫特）；**凹齿龙科**（Rhabdodontidae），2022 年命名；头骨宽扁，欧洲岛屿环境的小型植食者
    # ── 批次 2：墨西哥 Cerro del Pueblo（坎潘 74–72）────────────
    'Coahuilasaurus':       ('', 2000, 'herb', 1, '鸟脚类', 'analog'),  # 墨西哥普韦布洛山组；**鸭嘴龙科**，2024 年命名；吻端有大型突起
    'Tlatolophus':          ('', 3000, 'herb', 1, '鸟脚类', 'analog'),  # 同上；**赖氏龙亚科副栉龙族**，2021 年命名；头冠有与副栉龙类似的空腔，可能发声
    'Latirhinus':           ('', 3000, 'herb', 1, '鸟脚类', 'analog'),  # 同上；**鸭嘴龙科**，2012 年命名；鼻部宽大
    'Velafrons':            ('', 3000, 'herb', 1, '鸟脚类', 'analog'),  # 同上；**赖氏龙亚科**，2007 年命名；幼年个体，头冠尚未发育
    'Paraxenisaurus':       ('', 5000, 'omni', 0, '兽脚类', 'analog'),  # 同上；**恐手龙科**（Deinocheiridae），2020 年命名；北美该科唯一记录
    'Mexidracon':           ('', 200, 'omni', 0, '兽脚类', 'analog'),  # 同上；**似鸟龙类**，2025 年命名；前肢细长

    # ── 批次 2：美国 Menefee（坎潘 78–75）────────────────────
    'Menefeeceratops':      ('', 1500, 'herb', 0, '角龙类', 'analog'),  # 新墨西哥梅尼菲组；**尖角龙亚科**，2021 年命名；已知最早的尖角龙亚科，体长约 4 m
    'Ornatops':             ('', 2000, 'herb', 1, '鸟脚类', 'analog'),  # 同上；**鸭嘴龙科短冠龙族**，2021 年命名；该族最靠南的记录
    'Dynamoterror':         ('', 1000, 'carn', 0, '兽脚类', 'analog'),  # 同上；**暴龙科**，2018 年命名；仅知额骨与椎体
    'Invictarx':            ('', 1000, 'herb', 0, '甲龙类', 'analog'),  # 同上；**结节龙科**，2018 年命名；仅知皮骨板与肋骨

    # ── 批次 2：西班牙 Talarn（马斯特里赫特 68–66）─────────────
    'Tamarro':              ('', 30, 'carn', 0, '兽脚类', 'analog'),  # 塔拉恩组；**伤齿龙科金凤鸟亚科**，2021 年命名；该亚科在欧洲的唯一记录，岛屿环境体型偏大
    'Calvarius':            ('', 300, 'herb', 1, '鸟脚类', 'analog'),  # 同上；**鸭嘴龙形类**，2023 年命名；胫骨粗壮，善奔跑
    'Pararhabdodon':        ('', 500, 'herb', 1, '鸟脚类', 'analog'),  # 同上；**凹齿龙科**，1993 年命名；欧洲岛屿特有的植食者

    # ── 批次 2：日本 Ohyamashimo（早白垩 112–106）─────────────
    'Hypnovenator':         ('', 10, 'carn', 0, '兽脚类', 'analog'),  # 兵库县篠山组；**伤齿龙科**，2024 年命名；日本首个命名于国内的兽脚类新属
    'Sasayamagnomus':       ('', 5, 'herb', 0, '角龙类', 'analog'),  # 同上；**新角龙类**，2024 年命名；亚洲最早的新角龙类之一
    'Tambatitanis':         ('', 10000, 'herb', 0, '蜥脚类', 'analog'),  # 同上；**泰坦巨龙形类**，2014 年命名；日本已知最完整的蜥脚类
    'Sasayamamylos':        ('', 0.02, 'insect', 0, '哺乳类', 'analog'),  # 同上；**真兽类？**多瘤齿兽类，2013 年命名；亚洲早白垩少见的哺乳动物

    # ── 批次 2：津巴布韦 Pebbly Arkose（诺利 220–210）──────────
    'Mbiresaurus':          ('', 30, 'herb', 0, '蜥脚形类', 'analog'),  # 津巴布韦 Pebbly Arkose 组；**最古老的蜥脚形类之一**，2022 年命名；近乎完整的骨架
    'Musankwa':             ('', 200, 'herb', 0, '蜥脚形类', 'analog'),  # 同上；**蜥脚形类**，2024 年命名；非洲南部诺利期少见的骨架材料

    # ── 批次 2：西班牙 Arcillas de Morella（巴列姆 130–125）─────
    'Protathlitis':         ('', 1000, 'pisc', 0, '兽脚类', 'analog'),  # 莫雷利亚粘土组；**棘龙科**，2023 年命名；欧洲棘龙科多样性的又一例
    'Garumbatitan':         ('', 8000, 'herb', 0, '蜥脚类', 'analog'),  # 同上；**泰坦巨龙形类**，2023 年命名；部分头后骨骼
    'Morelladon':           ('', 2000, 'herb', 1, '鸟脚类', 'analog'),  # 同上；**禽龙类**，2015 年命名；背椎有高神经棘
    'Vallibonavenatrix':    ('', 1000, 'pisc', 0, '兽脚类', 'analog'),  # 同上；**棘龙科**，2019 年命名；与 Protathlitis 同层不同属
    'Eodortoka':            ('', 10, 'omni', 0, '龟类', 'analog'),  # 同上；** Dortokidae**，2014 年命名；欧洲早白垩的原始侧颈龟
    # ── 批次 3：西班牙 Figuerola / Villalba de la Sierra / Tremp / Enciso / Mirambell ──
    'Fylax':                ('', 1000, 'herb', 1, '鸟脚类', 'analog'),  # 西班牙非格罗拉组（马斯特里赫特）；**鸭嘴龙超科**，2021 年命名；齿骨冠状突/齿骨比达 0.31，植物处理能力更强
    'Rhabdodon':            ('', 500, 'herb', 1, '鸟脚类', 'analog'),  # 西班牙—法国—罗马尼亚；**凹齿龙科命名属**；欧洲晚白垩岛屿环境最常见的植食恐龙
    'Portellsaurus':        ('', 500, 'herb', 1, '鸟脚类', 'analog'),  # 西班牙马加斯德米兰贝尔组（巴列姆）；**基干鸭嘴龙超科**，2021 年命名；齿骨背腹缘平齐
    'Qunkasaura':           ('', 10000, 'herb', 0, '蜥脚类', 'analog'),  # 西班牙女巨人昆卡龙（Villalba de la Sierra 组）；**盐龙类**（Saltasauridae），2024 年命名
    'Ampelosaurus':         ('', 12000, 'herb', 0, '蜥脚类', 'analog'),  # 法国—西班牙 Lo Hueco；**泰坦巨龙类**；欧洲晚白垩最常见的蜥脚类之一
    'Lirainosaurus':        ('', 2000, 'herb', 0, '蜥脚类', 'analog'),  # 西班牙 Laño；**泰坦巨龙类**；体型小、骨骼粗壮——岛屿侏儒化的候选
    'Lohuecotitan':         ('', 10000, 'herb', 0, '蜥脚类', 'analog'),  # 西班牙 Lo Hueco；**泰坦巨龙类**，2016 年命名；部分头后骨骼
    'Foxemys':              ('', 10, 'omni', 0, '龟类', 'analog'),  # 西班牙—法国；**博特龟科**（侧颈龟），欧洲晚白垩常见
    'Iberoccitanemys':      ('', 10, 'omni', 0, '龟类', 'analog'),  # 西班牙 Lo Hueco；**博特龟科**，与 Foxemys 同层
    'Musturzabalsuchus':    ('', 200, 'carn', 0, '鳄形类', 'analog'),  # 西班牙；**鳄形类**，吻部中长
    'Abditosaurus':         ('', 14000, 'herb', 0, '蜥脚类', 'analog'),  # 西班牙特雷姆群（Tremp）；**盐龙类**，2022 年命名；欧洲已知最大的蜥脚类之一，被搁置近 60 年才描述
    'Hainina':              ('', 0.05, 'insect', 0, '哺乳类', 'analog'),  # 西班牙—法国；**多瘤齿兽类**，晚白垩—古新世
    'Riojavenatrix':        ('', 1000, 'pisc', 0, '兽脚类', 'analog'),  # 西班牙恩西索群（阿普特）；**棘龙科**，2024 年命名

    # ── 批次 3：日本 Kitadani / Kita-ama / Osoushinai ────────────────
    'Fukuisaurus': ('', 2000, 'herb', 1, '鸟脚类', 'analog'),  # 日本福井县北谷组（巴列姆—阿普特）；**禽龙类**，2003 年命名；近乎完整的头骨
    'Fukuititan':           ('', 5000, 'herb', 0, '蜥脚类', 'analog'),  # 北谷组；**泰坦巨龙形类**，2010 年命名；日本最早命名的蜥脚类之一
    'Fukuipteryx':          ('', 0.5, 'insect', 1, '鸟类', 'analog'),  # 北谷组；**基干鸟类**，2019 年命名；保存有尾综骨的原始鸟
    'Symmetrolestes':       ('', 0.05, 'insect', 0, '哺乳类', 'analog'),  # 北谷组；**对齿兽类**，2004 年命名；日本首个中生代哺乳动物
    'Tyrannomimus':         ('', 100, 'omni', 0, '兽脚类', 'analog'),  # 北谷组；**似鸟龙类**，2023 年命名；股骨有似鸟龙类特有的股骨嵴
    'Yamatosaurus':         ('', 3000, 'herb', 1, '鸟脚类', 'analog'),  # 日本兵库县黄田组（马斯特里赫特）；**基干鸭嘴龙科**，2021 年命名；不属于栉龙亚科也不属于赖氏龙亚科
    'Paralitherizinosaurus':('', 1000, 'herb', 0, '兽脚类', 'analog'),  # 日本北海道尾白内组（土仑—科尼亚克）；**镰刀龙类**，2022 年命名；亚洲最晚的镰刀龙类之一
    'Mesodermochelys':      ('', 300, 'omni', 0, '龟类', 'analog'),  # 日本—俄罗斯；**原龟科**（海龟），甲壳极度特化
    # ── 2026 批次 6：辽宁海房沟组（166–160）
    'Megacauda':             ('', 0.5, 'omni', 0, '合弓类', 'clade'),  # 辽宁海房沟组（中侏罗）；**合弓类**，2026 年命名；正模 PMOL-AM00026 是基本完整的个体，尾椎特别粗壮（属名即「巨尾」）；种加词致敬孙革
    # ── 2026 批次 6：河北南园组（155–145）
    'Yuezhuornis':           ('', 0.05, 'insect', 0, '鸟类', 'analog'),  # 河北杨源南园组（晚侏罗）；**鸟类**，2026 年命名；属名取自中国古代神鸟「鸑鷟」；正模 IVPP V34427 是不完整且部分铰接的个体
    # ── 2026 批次 6：印度提基组（228–216）
    'Rewasaurus':            ('', 20, 'omni', 0, '主龙类', 'clade'),  # 印度雷瓦盆地提基组（晚三叠诺利）；**主龙形类（归属存疑）**，2026 年命名；正模 IITKGPR1191 仅部分颅前骨骼，体型小
    # ── 2026 批次 6：意大利弗尔尼白云岩组（216–210）
    'Simonettoia':           ('', 5, 'carn', 0, '主龙类', 'clade'),  # 意大利弗尔尼白云岩组（诺利）；**爬行类**，2026 年命名；正模 MFSN 24992 含椎骨、肋骨、腹膜肋与四肢；属名致敬 Luca Simonetto
    # ── 2026 批次 5：韩国一城山组（113–94）
    'Doolysaurus':           ('', 200, 'herb', 1, '鸟脚类', 'clade'),  # 韩国庆尚盆地一城山组（阿尔布—森诺曼）；**鸟脚类**，2026 年命名；正模 KDRC-SA-V001 含部分头骨、椎骨与肢体，胃石保存；属名取自韩国动画《小恐龙多利》
    # ── 2026 批次 5：西班牙卡斯特里略德拉雷纳组（126–120）
    'Foskeia':               ('', 3, 'herb', 0, '鸟脚类', 'clade'),  # 西班牙布尔戈斯卡斯特里略德拉雷纳组（巴列姆—阿普特，~125 Ma）；**凹齿龙形类**，2026 年命名；体长仅约 50 cm、体重约 3 kg，是目前已知最小的鸟脚类恐龙，也是最早的「棘齿龙形类」；幼年四足、成年转双足
    # ── 2026 批次 5：吉林嫩江组（84–72）
    'Changchunerpeton':      ('', 0.3, 'carn', 0, '两栖类', 'clade'),  # 吉林农安嫩江组（康尼亚克—坎潘）；**有尾两栖类**，2026 年命名；正模 RCPS VJ4001 是不完整的寰椎椎体——嫩江组脊椎材料极稀
    # ── 2026 批次 4：英国剑桥绿砂岩（100–94）
    'Hintighernia':          ('', 20, 'carn', 0, '翼龙类', 'clade'),  # 英国剑桥绿砂岩；**古神翼龙科（中国翼龙亚科）**，2026 年命名；标本曾被先后归为鸟掌翼龙与鸟嘴翼龙；与怀特翼龙组成姊妹演化支
    'Ornithostoma':          ('', 10, 'carn', 0, '翼龙类', 'clade'),  # 同上；**朝阳翼龙科**，1871 年命名；长期被视为疑名，2026 年修订限定模式标本为上下颚残段并改归朝阳翼龙科
    # ── 2026 批次 4：奥匈群岛（切赫班亚 86–84 + 戈萨 84–80）
    'Ajkaceratops':          ('', 50, 'herb', 0, '角龙类', 'clade'),  # 匈牙利切赫班亚组；**角龙类**，2010 年命名；岛屿侏儒化的角龙类，2026 年新标本支持部分「凹齿龙科」实为角龙类
    'Hungarobatrachus':      ('', 0.1, 'insect', 0, '两栖类', 'analog'),  # 同上；**新蛙类**，2010 年命名；中生代劳亚大陆唯一确定的新蛙类
    'Mochlodon':             ('', 200, 'herb', 1, '鸟脚类', 'clade'),  # 奥地利戈萨群 + 匈牙利切赫班亚组；**凹齿龙科**，1861 年命名；属级并集含两个种（M. suessi 奥地利、M. vorosi 匈牙利）；M. vorosi 可能是 Ajkaceratops 的异名，待定
    'Caenagnathasia':       ('', 5, 'omni', 0, '兽脚类', 'clade'),  # 乌兹别克贝斯克提组 + 内蒙古二连达布苏组（IVPP V34803）；**近颌龙科**，1993 年命名；体型小，下颌联合处部分愈合
    'Augustynolophus':     ('奥氏栉龙', 3000, 'herb', 1, '鸟脚类', 'clade'),  # 美国加州莫雷诺组（马斯特里赫特）；**鸭嘴龙亚科**，2014 年由 "Saurolophus" morrisi 独立成属，加州州化石。体长约 8 m，取 3 t；中名取维基数据 zh 标签（奧氏櫛龍）
    'Canardia':            ('鸭龙', 1500, 'herb', 1, '鸟脚类', 'clade'),  # 法国阿列日奥扎斯泥灰岩（马斯特里赫特）；**赖氏龙亚科**，2013 年命名，是欧洲最晚的赖氏龙亚科之一。体长约 6 m，取 1.5 t；中名取维基数据 zh 标签（鴨龍）
    'Normanniasaurus':     ('诺曼尼亚龙', 4000, 'herb', 1, '蜥脚类', 'clade'),  # 法国诺曼底铁质砾岩（阿尔布期）；**泰坦龙形类**，2013 年命名。仅依脊椎与骨盆建立，体长估 10–12 m、取 4 t；中名取维基数据 zh 标签
    'Tastavinsaurus':      ('塔斯塔维斯龙', 6000, 'herb', 1, '蜥脚类', 'clade'),  # 西班牙特鲁埃尔塞尔特组（晚巴列姆—早阿普特）；**泰坦龙形类**，2008 年命名，是西班牙最完整的早白垩世蜥脚类。体长约 15 m，取 6 t；中名取维基数据 zh 标签
    'Boreonykus':          ('北方爪龙', 20, 'carn', 0, '兽脚类', 'clade'),  # 加拿大阿尔伯塔瓦皮提组（坎帕期）；**驰龙科**，2015 年命名。材料为牙齿与颅后碎片，体长约 2 m、取 20 kg；中名取维基数据 zh 标签（北方爪龍）
    'Huehuecanauhtlus':    ('古鸭龙', 1500, 'herb', 1, '鸟脚类', 'clade'),  # 墨西哥格雷罗库察马拉组（桑托期）；**鸭嘴龙超科**，2012 年命名。正模含颅骨与部分头后骨骼。体长约 6 m，取 1.5 t；中名取维基数据 zh 标签（古鴨龍）
    'Crittendenceratops':  ('克里滕登角龙', 1200, 'herb', 0, '角龙类', 'clade'),  # 美国亚利桑那克里滕登堡组（坎潘期）；**尖角龙亚科**，2018 年命名。体长约 4–5 m，按同亚科小型属取 1.2 t；中名取维基数据 zh 标签
    'Sarcosaurus':         ('肉龙', 150, 'carn', 0, '兽脚类', 'clade'),  # 英国莱斯特蓝灰岩组（赫塘—辛涅缪尔）；**基干新兽脚类**，1921 年命名。体长约 3–4 m、取 150 kg；中名取维基数据 zh 标签（肉龍）
    'Balaur':              ('巴拉乌尔', 15, 'carn', 0, '兽脚类', 'clade'),  # 罗马尼亚哈采格盆地登苏什-丘拉组（马斯特里赫特）；**驰龙科**，2010 年命名。前肢两指、后肢第一趾可反转，曾被解读为「岛屿特化的次级飞行者」，现多归驰龙科。体长约 2 m、取 15 kg；中名取维基数据 zh 标签
    'Paludititan':         ('沼泽巨龙', 3000, 'herb', 1, '蜥脚类', 'clade'),  # 同盆地 Râul Mare 组（马斯特里赫特）；**泰坦龙类**，2010 年命名。哈采格岛的岛屿侏儒型蜥脚类，体长约 10–12 m、取 3 t；中名取维基数据 zh 标签
    'Lusovenator':         ('葡萄牙猎龙', 500, 'carn', 0, '兽脚类', 'clade'),  # 葡萄牙洛里尼扬群 Praia da Amoreira-Porto Novo 组（晚侏罗）；**鲨齿龙类**，2020 年命名，是欧洲最古老的异特龙超科之一。体长约 4–5 m、取 500 kg；中名取维基数据 zh 标签
    'Niobrarasaurus':      ('尼奥布拉拉龙', 2000, 'herb', 0, '甲龙类', 'clade'),  # 美国堪萨斯尼奥布拉拉白垩（桑托—早坎潘）；**结节龙科**，1995 年由 "Hierosaurus" coleii 独立成属。正模为部分骨架，尸体被冲入陆表海。体长约 5 m、取 2 t；中名取维基数据 zh 标签
    'Lophorhothon':        ('冠长鼻龙', 300, 'herb', 1, '鸟脚类', 'clade'),  # 美国阿拉巴马摩尔维尔白垩（桑托—早坎潘）；**鸭嘴龙超科**，1960 年命名。正模为幼年个体，体长约 4.5 m，成体估计 300 kg 级；阿巴拉契亚陆块特有
    'Eotrachodon':         ('始糙齿龙', 2000, 'herb', 1, '鸟脚类', 'clade'),  # 同组；**鸭嘴龙科**，2016 年命名。正模含近乎完整的颅骨，是北美东部最完整的白垩纪恐龙之一。体长约 8 m，取 2 t
    'Texasetes':           ('德克萨斯龙', 350, 'herb', 0, '甲龙类', 'clade'),  # 美国德州波波组（阿尔布期）；**结节龙科**，1995 年命名。正模为零散甲片与颅后骨骼，体长估 3 m、取 350 kg
    'Koreanosaurus':       ('韩国龙', 25, 'herb', 0, '鸟臀类', 'clade'),  # 韩国宝城仙所砾岩（坎潘期）；**棱齿龙类**，2011 年命名。朝鲜半岛第一个由躯干骨骼建立的恐龙属。体长约 2 m，取 25 kg
    'Kerberosaurus':       ('克贝洛斯龙', 3000, 'herb', 1, '鸟脚类', 'clade'),  # 俄罗斯阿穆尔乌杜尔坎组（马斯特里赫特）；**鸭嘴龙亚科**（2004 年命名）。与北美 Prosaurolophus 最近缘，说明马斯特里赫特期亚美之间仍有陆桥。体长约 8 m、估重 3 t；中名取维基数据 zh 标签
    'Magnapaulia':         ('巨保罗龙', 5000, 'herb', 1, '鸟脚类', 'clade'),  # 墨西哥下加州埃尔加约组（晚坎潘）；**赖氏龙亚科**，2012 年由 "Lambeosaurus" laticaudus 独立成属。体长约 12–15 m，是已知最大的赖氏龙亚科之一，取 5 t；中名取维基数据 zh 标签
    'Yamaceratops':        ('阎王角龙', 20, 'herb', 0, '角龙类', 'clade'),  # 蒙古东戈壁贾夫赫兰特组（桑托期）；**新角龙类**，2006 年命名。体长约 1.5 m；体重按近缘基干角龙类（Archaeoceratops 级）取 20 kg；中名取维基数据 zh 标签
    'Albinykus':           ('游光爪龙', 1, 'insect', 0, '兽脚类', 'clade'),  # 同组；**阿瓦拉慈龙类**，2011 年命名（Nesbitt et al.）。正模保存了呈鸟状折叠的后肢，是已知最小的阿瓦拉慈龙类之一（约 1 m、1 kg）。食性按该类群特化的细长颌骨与单指前肢记 insect
    'Kulindadromeus':      ('库琳达奔龙', 2, 'herb', 0, '鸟臀类', 'clade'),  # 俄罗斯外贝加尔乌库列伊组（巴通期）；**基干新鸟臀类**，2014 年《Science》命名。体长约 1–1.5 m、2 kg；**第一种确认带羽毛的鸟臀类**，体表同时保存丝状羽毛与鳞片
    'Thanatotheristes':    ('死掠龙', 2000, 'carn', 0, '兽脚类', 'clade'),  # 加拿大阿尔伯塔福尔莫斯特组 Herronton 砂岩段（早坎潘）；**暴龙亚科**，2020 年命名，是北美已知最南端的暴龙亚科。体长约 8 m、估重 2 t；中名取维基数据 zh 标签
    'Colepiocephale':      ('结头龙', 20, 'herb', 0, '肿头龙类', 'clade'),  # 同组；**肿头龙类**，2003 年由 "Stegoceras" lambei 提升为属，正模为一件额顶穹隆。体长约 1.5 m；体重按同类小型属（Foraminacephale 12 kg、Stegoceras 40 kg）取 20 kg；中名取维基数据 zh 标签（結頭龍）
    'Xenoceratops':        ('异角龙', 2000, 'herb', 0, '角龙类', 'clade'),  # 同组；**尖角龙亚科**，2012 年命名（Ryan, Evans & Shepherd），此前材料在地下室搁置数十年。体长约 6 m；体重按同亚科（Spinops / Coronosaurus 均记 2000）取 2 t；中名取维基数据 zh 标签
    'Malawisaurus':        ('马拉维龙', 8000, 'herb', 1, '蜥脚类', 'clade'),  # 马拉维姆瓦卡松古提恐龙层（巴列姆—阿普特）；**泰坦龙类**，正模含颅骨与部分头后骨骼，是非洲最早命名的泰坦龙类之一。体长约 12–16 m，取 8 t；中名取维基数据 zh 标签
    'Karongasaurus':       ('卡龙加龙', 3000, 'herb', 1, '蜥脚类', 'clade'),  # 同组；**泰坦龙类**，仅一件齿骨与数枚牙齿（Gomani 2005）。属级有效但鉴别特征有限，体长按泰坦龙类小型属估 9 m、取 3 t，可靠性只能记 clade
    'Malawisuchus':        ('马拉维鳄', 5, 'omni', 0, '鳄形类', 'clade'),  # 同组；**诺托鳄类**，正模为部分骨架。齿列形态复杂（具多尖齿与磨蚀面），O'Connor 等主张其能处理植物性食物，故记 omni 而非纯 carn。体长约 0.6 m，取 5 kg
    'Eustreptospondylus':  ('美扭椎龙', 400, 'carn', 0, '兽脚类', 'clade'),  # 英国牛津 Summertown 的牛津黏土组（卡洛夫期）；**斑龙科**，正模为近完整骨架（OUM J.13588）。体长约 5 m、估重 400 kg；中名取维基数据 zh 标签
    'Metriacanthosaurus':  ('中棘龙', 1000, 'carn', 0, '兽脚类', 'clade'),  # 英国韦茅斯牛津黏土组（牛津期）；**中棘龙科**的模式属。仅颅后骨架，体长约 8 m，取 1 t；中名「中棘龙」为属级通行译名（维基数据该条目记的是种名「派克中棘龙」）
    'Loricatosaurus':      ('铠甲龙', 1000, 'herb', 0, '剑龙类', 'clade'),  # 英国彼得伯勒段牛津黏土组（卡洛夫期）；**剑龙科**。2008 年由 Maidment 等从 "Lexovisaurus" 分出，模式种 L. priscus。体长约 5 m，估重 1 t
    'Sarcolestes':         ('窃肉龙', 250, 'herb', 0, '甲龙类', 'clade'),  # 同组；**甲龙类**，正模仅一件带齿下颌与零星甲片，是欧洲中侏罗唯一的甲龙类。原被认为肉食（故名「窃肉」），后依齿列形态改判植食。体长估 3 m，取 250 kg
    'Cetiosauriscus':      ('似鲸龙', 6000, 'herb', 1, '蜥脚类', 'clade'),  # 英国彼得伯勒段牛津黏土组（卡洛夫期）；**蜥脚类**，长期归鲸龙科，现多置于新蜥脚类基干。体长约 15 m，取 6 t
    'Nothronychus':        ('懒爪龙', 1000, 'herb', 1, '兽脚类', 'clade'),  # 美国新墨西哥莫雷诺山组（土仑）与犹他 Tropic Shale；镰刀龙科。齿列叶状、具腹侧巨腹，胃部结构支持植食；体长约 4.5–5 m，取 1 t。中名取维基数据 zh 标签
    'Zuniceratops':        ('祖尼角龙', 150, 'herb', 0, '角龙类', 'clade'),  # 同组；**角龙科基干**，双角的角龙类中最早者之一。颅后骨骼显示前肢已可承重；体长约 3–3.5 m，取 150 kg
    'Suskityrannus':       ('', 30, 'carn', 0, '兽脚类', 'clade'),  # 同组；**暴龙超科基干**，2019 年命名（Nesbitt et al.）。正模为幼年个体，体长约 3 m；中名维基数据给「祖尼暴龙」，与 Zuniceratops 的「祖尼角龙」同为 Zuni 音译，此处从简留空以免两个「祖尼」混淆
    'Jeyawati':            ('黑亚瓦提龙', 800, 'herb', 1, '鸟脚类', 'clade'),  # 同组；**鸭嘴龙超科基干**，2010 年命名（McDonald, Wolfe & Kirkland）。体长约 6 m，取 800 kg；中名取维基数据 zh 标签（黑亚瓦提龙）
    'Edowa':               ('', 2, 'herb', 0, '龟类', 'clade'),  # 同组；**贝恩龟科**，2022 年命名（Adrian et al.）。甲壳长约 25–30 cm，按近缘贝恩龟取 2 kg；维基数据无 zh 标签，中文名留空
    'Asiaceratops':        ('亚洲角龙', 12, 'herb', 0, '角龙类', 'clade'),  # 乌兹别克克孜勒库姆霍贾库尔组（森诺曼）；**新角龙类**，1990 年代由 Nessov 命名。本单元此前只有 5 个哺乳形类、没有一个恐龙——它补上了唯一的植食恐龙
    'Itemirus':            ('依特米龙', 15, 'carn', 0, '兽脚类', 'clade'),  # 乌兹别克比塞克提组（土仑）；**驰龙科**，正模是一块保存脑腔的顶骨。1950 年代命名时归入暴龙类，2014 年 CT 重建改归驰龙科
    'Turanoceratops':      ('图兰角龙', 600, 'herb', 0, '角龙类', 'clade'),  # 同组；**亚洲唯一可确认的角龙科**。牙列与前颌骨已具冠角类特征，但时代比北美最早的角龙科还早，是「角龙科亚洲起源」假说的核心材料
    'Hungarosaurus':       ('匈牙利龙', 500, 'herb', 0, '甲龙类', 'clade'),  # 匈牙利切赫班亚铝土矿（桑托期）；**结节龙科**，欧洲晚白垩群岛动物群里保存最好的甲龙类，正模含 450 余块骨骼。此前本单元只有 2 个恐龙
    'Dracovenator':        ('龙猎龙', 300, 'carn', 0, '兽脚类', 'clade'),  # 南非上艾略特组（赫塘期）；**双脊龙科**，仅两件颌骨，但是冈瓦纳早侏罗最大的兽脚类之一，与北美 *Dilophosaurus* 构成跨半球的同科对应
    'Ignavusaurus':        ('懦弱龙', 20, 'herb', 0, '蜥脚类', 'clade'),  # 莱索托上艾略特组（赫塘期）；**大椎龙科**，正模是幼年个体（股骨组织学判定约 3 岁），所以体型数据不能外推到成体
    'Archaeodontosaurus':  ('古齿龙', 3000, 'herb', 1, '蜥脚类', 'clade'),
    # ── 马达加斯加 Isalo III 补遗（巴通 168–165）─────────────────
    # PBDB formation="Isalo III"/"Isalo IIIb" 共 5 属，库里原只有 2 属。
    'Narindasaurus':       ('纳林达龙', 8000, 'herb', 2, '蜥脚类', 'clade'),  # 马达加斯加 Isalo III；**图里亚龙类蜥脚类**，Royo-Torres et al. 2020 命名（正模 MNHN MAJ 423–430，部分骨架：牙、尾椎、人字骨、尺骨、胫骨、腓骨、耻骨）。此前一直被并进 Bothriospondylus / Lapparentosaurus，2020 年依系统发育分析独立成属。体长 13.5 m、约 8 t（dinoanimals 依原文估算，非论文直给，故标 clade）
    'Ambondro':            ('', 0.01, 'insect', 0, '哺乳类', 'clade'),  # 马达加斯加 Isalo IIIb；**南方磨楔齿类（Australosphenida）**，Flynn et al. 1999 命名（正模仅一枚下臼齿）。**它是「哺乳动物在冈瓦纳的早期分化」的关键证据之一**，与阿根廷 Asfaltomylos 同科。体重按现生鼩鼱类比（约 10 g），标 clade
    'Razanandrongobe':     ('祖巨蜥鳄', 900, 'carn', 0, '鳄形类', 'species'),
    # ── 马达加斯加 Ambolafotsy（土伦 94–89）：岛上唯一的晚白垩早期恐龙 ──
    'Dahalokely':          ('小匪龙', 135, 'carn', 0, '兽脚类', 'clade'),  # 马达加斯加北部 Diego 盆地 Ambolafotsy 组；**阿贝力龙超科**，Farke & Sertich 2013, PLoS ONE 8(4):e62047 命名（正模 UA 9855：1 节颈椎 + 6 节背椎 + 肋骨，亚成体，无颅骨）。体长 3.8 m、约 135 kg（dinoanimals 依阿贝力龙类体型估算，ESR 2/4；dinochecker 给 200 kg，取较低者保守）→ 标 clade。**它是马达加斯加与印度分离前后唯一的恐龙记录**：土伦期马岛仍与印度相连成「印度—马达加斯加」，此后再无 89–72 Ma 的陆生记录  # 马达加斯加 Isalo IIIb；**诺托鳄类（中真鳄类）**，Maganuco et al. 2006 命名、Dal Sasso et al. 2017 PeerJ 补颅骨。体长 7 m、800–1000 kg（原文直给），**已知最大的侏罗纪非海生中真鳄类**；牙齿锯齿状、齿槽粗壮，与暴龙科趋同，能咬穿骨骼
  # 马达加斯加伊萨洛组 IIIb（巴通期）；**基干蜥脚类**，牙齿同时具蜥脚类与更原始蜥脚形类的特征，是本单元唯一的蜥脚类
    'Demandasaurus':       ('德曼达龙', 5000, 'herb', 1, '蜥脚类', 'clade'),  # 西班牙布尔戈斯卡斯特里略德拉雷纳组（巴列姆—阿普特）；**雷巴奇斯龙科**，欧洲该科最完整的记录，脊椎具该科典型的气腔窝
    'Delapparentia':       ('德拉帕伦特龙', 1500, 'herb', 1, '鸟脚类', 'clade'),  # 西班牙特鲁埃尔卡马里利亚斯组（巴列姆）；**直骨龙类鸟脚类**，最初被当成 *Iguanodon bernissartensis*，2011 年依肠骨与荐椎特征独立成属
    'Choyrodon':           ('乔伊尔齿龙', 700, 'herb', 1, '鸟脚类', 'clade'),  # 蒙古东戈壁呼仁都赫组（阿普特—阿尔布）；**凹齿龙形类**，与 *Altirhinus* 同域共存，靠吻端与齿列形态分化取食层
    'Kileskus':            ('哈卡斯龙', 120, 'carn', 0, '兽脚类', 'clade'),  # 俄罗斯克拉斯诺亚尔斯克伊塔特组（巴通期）；**原角鼻龙科**，与中国的 *Guanlong*、英国的 *Proceratosaurus* 同科，是暴龙超科最早期成员之一。本单元此前 8 个属全是两栖类与哺乳形类
    'Amphicoelias':        ('双腔龙', 10000, 'herb', 0, '蜥脚类', 'clade'),  # 美国西部莫里森组（钦莫利—提通期）；**梁龙科**，模式种 *A. altus* 依尾椎与股骨建立。注意：著名的「易碎双腔龙」已被独立为 *Maraapunisaurus*，不属于本属
    'Suuwassea':           ('春雷龙', 6000, 'herb', 0, '蜥脚类', 'clade'),  # 美国蒙大拿莫里森组（钦莫利期）；**叉龙科**，北美唯一的叉龙科。颈椎气腔与叉龙一致，但体型只有后者一半
    'Acynodon':                ('', 30, 'carn', 0, '鳄形类', 'clade'),  # 西班牙/意大利；Hylaeochampsidae，1997 年命名，短吻、异齿
    'Arenysaurus':             ('', 3000, 'herb', 0, '鸟脚类', 'clade'),  # 西班牙特伦普盆地 La Posa 组；赖氏龙亚科，2009 年命名，**伊比利亚唯一的赖氏龙亚科**
    'Arenysuchus':             ('', 100, 'carn', 0, '鳄形类', 'clade'),  # 西班牙 La Posa 组；Allodaposuchidae，2011 年命名
    'Ogresuchus':              ('', 200, 'carn', 0, '鳄形类', 'clade'),  # 西班牙 La Posa 组；塞贝鳄类，2020 年命名，**欧洲罕见的塞贝鳄类**，标本曾被非法交易
    'Polysternon':             ('', 20, 'herb', 0, '龟类', 'clade'),  # 西班牙/法国；Foxemydina 侧颈龟，欧洲晚白垩最常见的小型龟
    'Pyroraptor':              ('', 70, 'carn', 0, '兽脚类', 'clade'),  # 法国/西班牙；驰龙科，2000 年命名，仅少数趾骨与尾椎
    'Solemys':                 ('', 5, 'herb', 0, '龟类', 'clade'),  # 西班牙/法国；Solemydinae 龟类
    'Gettyia':                 ('', 0.3, 'insect', 0, '鸟类', 'clade'),  # 美国蒙大拿双药组；Avisauridae 反鸟，2018 年命名，仅跗跖骨
    'Leptorhynchos':           ('', 20, 'herb', 0, '兽脚类', 'clade'),  # 美国蒙大拿双药组；近颌龙科，2014 年命名，仅下颌与牙齿
    'Magnuviator':             ('', 0.05, 'insect', 0, '有鳞类', 'clade'),  # 美国蒙大拿双药组；鬣蜥形类，2017 年命名，保存完好的颅骨
    'Piksi':                   ('', 0.5, 'carn', 0, '翼龙类', 'clade'),  # 美国蒙大拿双龙组；鸟掌翼龙类，2002 年命名，曾一度被认为是鸟
    'Rubeosaurus':             ('', 2000, 'herb', 0, '角龙类', 'clade'),  # 美国蒙大拿双药组；尖角龙亚科，2010 年命名；现多认为与 Styracosaurus 同属
    'Adelolophus':             ('', 2000, 'herb', 0, '鸟脚类', 'clade'),  # 美国犹他 Wahweap 组；赖氏龙亚科，2014 年命名，仅上颌
    'Diabloceratops':          ('', 1500, 'herb', 0, '角龙类', 'clade'),  # 美国犹他 Wahweap 组；尖角龙亚科，2010 年命名，**已知最早的尖角龙亚科之一**
    'Machairoceratops':        ('', 1200, 'herb', 0, '角龙类', 'clade'),  # 美国犹他 Wahweap 组；尖角龙亚科，2016 年命名，顶骨具镰刀状长棘
    'Lythronax':               ('', 2000, 'carn', 0, '兽脚类', 'clade'),  # 美国犹他 Wahweap 组；暴龙亚科，2013 年命名，**已知最早的暴龙亚科之一**
    'Eoalphadon':              ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 美国犹他 Wahweap 组；Alphadontidae，后兽类
    'Iugomortiferum':          ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国犹他 Wahweap 组；后兽形类，仅牙齿
    'Zygiocuspis':             ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国犹他 Wahweap 组；Tribosphenida，仅牙齿
    'Anmolpakhi':              ('', 0.5, 'carn', 0, '翼龙类', 'clade'),  # 巴基斯坦维塔克里组；翼龙类，Malkani 命名
    'Balochisaurus':           ('', 10000, 'herb', 0, '蜥脚类', 'clade'),  # 巴基斯坦维塔克里组；泰坦龙类，2006 年命名
    'Dgkhansaurus':            ('', 8000, 'herb', 0, '蜥脚类', 'clade'),  # 巴基斯坦维塔克里组；泰坦龙类，Malkani 命名
    'Gspsaurus':               ('', 12000, 'herb', 0, '蜥脚类', 'clade'),  # 巴基斯坦维塔克里组；蜥脚类，Malkani 命名
    'Induszalim':              ('', 50, 'carn', 0, '鳄形类', 'clade'),  # 巴基斯坦维塔克里组；鳄形类，Malkani 命名
    'Khanazeem':               ('', 6000, 'herb', 0, '蜥脚类', 'clade'),  # 巴基斯坦维塔克里组；蜥脚类，Malkani 命名
    'Khetranisaurus':          ('', 6000, 'herb', 0, '蜥脚类', 'clade'),  # 巴基斯坦维塔克里组；泰坦龙类，2006 年命名
    'Marisaurus':              ('', 10000, 'herb', 0, '蜥脚类', 'clade'),  # 巴基斯坦维塔克里组；泰坦龙类，2006 年命名
    'Nicksaurus':              ('', 5000, 'herb', 0, '蜥脚类', 'clade'),  # 巴基斯坦维塔克里组；萨尔塔龙科，Malkani 命名
    'Pabwehshi':               ('', 100, 'carn', 0, '鳄形类', 'clade'),  # 巴基斯坦维塔克里组；塞贝鳄类，2006 年命名，**该组研究最充分的属**（有上颌与齿列）
    'Pashtosaurus':            ('', 7000, 'herb', 0, '蜥脚类', 'clade'),  # 巴基斯坦维塔克里组；泰坦龙类，Malkani 命名
    'Saraikimasoom':           ('', 3000, 'herb', 0, '蜥脚类', 'clade'),  # 巴基斯坦维塔克里组；泰坦龙类，Malkani 命名
    'Saraikisaurus':           ('', 0.5, 'carn', 0, '翼龙类', 'clade'),  # 巴基斯坦维塔克里组；Malkani 描述为翼龙，材料仅颌骨
    'Sulaimanisaurus':         ('', 6000, 'herb', 0, '蜥脚类', 'clade'),  # 巴基斯坦维塔克里组；泰坦龙类，2006 年命名
    'Sulaimanisuchus':         ('', 40, 'carn', 0, '鳄形类', 'clade'),  # 巴基斯坦维塔克里组；鳄形类，Malkani 命名
    'Vitakridrinda':           ('', 500, 'carn', 0, '兽脚类', 'clade'),  # 巴基斯坦维塔克里组；兽脚类（阿贝力龙类？），2006 年命名，仅牙齿与尾椎
    'Vitakrisaurus':           ('', 300, 'carn', 0, '兽脚类', 'clade'),  # 巴基斯坦维塔克里组；兽脚类，Malkani 命名
    'Lycorhinus':              ('', 1, 'herb', 0, '鸟脚类', 'clade'),  # 南非克拉伦斯组；异齿龙科，1924 年命名，**已知最早的异齿龙科之一**
    'Notochampsa':             ('', 20, 'carn', 0, '鳄形类', 'clade'),  # 南非克拉伦斯组；原鳄类，1904 年命名
    'Pedeticosaurus':          ('', 30, 'carn', 0, '鳄形类', 'clade'),  # 南非克拉伦斯组；鳄形类，1975 年命名
    'Tritylodontoides':        ('', 5, 'herb', 0, '三列齿兽类', 'clade'),  # 南非克拉伦斯组；三列齿兽类（犬齿兽类），具粗壮门齿
    'Anchistodelphys':         ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国犹他直崖组；后兽形类，1997 年命名
    'Monocnemodon':            ('', 0.05, 'insect', 0, '有鳞类', 'clade'),  # 美国犹他直崖组；石龙子形类，2013 年命名
    'Utahgenys':               ('', 0.02, 'insect', 0, '有鳞类', 'clade'),  # 美国犹他直崖组；Contogeniidae 蜥蜴，2013 年命名
    'Cnodontosaurus':          ('', 0.05, 'insect', 0, '有鳞类', 'clade'),  # 美国犹他直崖组；蛇蜥形类，2013 年命名
    'Stangerochampsa':         ('', 150, 'carn', 0, '鳄形类', 'clade'),  # 加拿大马蹄谷组；短吻鳄类，1996 年命名
    'Proxestops':              ('', 1, 'insect', 0, '有鳞类', 'clade'),  # 美国阿古哈组；雕齿蜥亚科，正模为一件下颌
    'Lamiasaura':              ('', 1, 'carn', 0, '有鳞类', 'clade'),  # 美国兰斯组；有鳞类，仅颌骨与牙齿
    'Brachyuranochampsa':      ('', 200, 'carn', 0, '鳄形类', 'clade'),  # 加拿大恐龙公园组；鳄超科，1940 年命名
    'Geminiraptor':            ('', 20, 'carn', 0, '兽脚类', 'clade'),  # 美国雪松山组黄猫段；伤齿龙科，2010 年命名，**北美最早的伤齿龙类之一**
    'Unquillosaurus':      ('', 500, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷洛斯布兰基托斯组；原描述为巨型鸟类，现归鲨齿龙科，仅一件耻骨
    'Lamarquesaurus':          ('', 0.2, 'insect', 0, '喙头蜥类', 'clade'),  # 阿根廷艾伦组；楔齿蜥类，2004 年命名，仅颌骨
    'Palaeophrynops':          ('', 5, 'herb', 0, '龟类', 'clade'),  # 阿根廷洛斯阿拉米托斯组；Panchelidae 龟类，2016 年命名
    'Mariliabatrachus':        ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 巴西阿达曼蒂纳组；新蛙类，2024 年命名
    'Yuraramirim':             ('', 3, 'herb', 0, '龟类', 'clade'),  # 巴西阿达曼蒂纳组；Peiropemydidae 侧颈龟，2023 年命名
    'Barrosasuchus':           ('', 30, 'carn', 0, '鳄形类', 'clade'),  # 阿根廷巴霍德拉克尔帕组；Peirosauridae，2018 年命名
    'Kinesuchus':              ('', 20, 'carn', 0, '鳄形类', 'clade'),  # 阿根廷巴霍德拉克尔帕组；Peirosauridae，2018 年命名
    'Lomalatachelys':          ('', 8, 'herb', 0, '龟类', 'clade'),  # 阿根廷巴霍德拉克尔帕组；Panchelidae 龟类，2012 年命名
    'Microsuchus':             ('', 10, 'carn', 0, '鳄形类', 'clade'),  # 阿根廷巴霍德拉克尔帕组；中真鳄类，2017 年重新厘定
    'Paleochelco':             ('', 0.3, 'insect', 0, '有鳞类', 'clade'),  # 阿根廷巴霍德拉克尔帕组；有鳞类，2019 年命名，分类位置存疑
    'Olindalacerta':           ('', 0.05, 'insect', 0, '有鳞类', 'clade'),  # 巴西克拉图组；蜥蜴类，2013 年命名
    'Tetrapodophis':           ('', 0.2, 'carn', 0, '有鳞类', 'clade'),  # 巴西克拉图组；2015 年命名，原描述为**四足蛇**，2021 年重新解释为海生侏儒蜥（Dolichosauridae）；本组为淡水—潟湖相，故收，类群按现行认识记为有鳞类
    'Coloradosphenodon':       ('', 0.3, 'insect', 0, '喙头蜥类', 'clade'),  # 阿根廷洛斯科罗拉多斯组；楔齿蜥类，2016 年命名
    'Elkanemys':               ('', 5, 'herb', 0, '龟类', 'clade'),  # 阿根廷波特苏埃洛组；Podocnemidoidae 侧颈龟，2021 年命名
    'Bicharracosaurus':        ('', 3000, 'herb', 0, '蜥脚类', 'clade'),  # 阿根廷卡尼亚东卡尔卡雷奥组；大鼻龙类蜥脚类，2022 年命名
    'Pandoravenator':          ('', 100, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷卡尼亚东卡尔卡雷奥组；坚尾龙类，2017 年命名，仅部分颅后骨架
    'Pachagnathus':            ('', 0.5, 'carn', 0, '翼龙类', 'clade'),  # 阿根廷克夫拉达德尔巴罗组；Raeticodactylidae 翼龙，2022 年命名，仅下颌
    'Waluchelys':              ('', 10, 'herb', 0, '龟类', 'clade'),  # 阿根廷克夫拉达德尔巴罗组；Australochelyidae 龟类，2020 年命名，**已知最古老的龟之一**
    'Yelaphomte':              ('', 0.5, 'carn', 0, '翼龙类', 'clade'),  # 阿根廷克夫拉达德尔巴罗组；Raeticodactylidae 翼龙，2022 年命名
    'Comahuesaurus':           ('', 10000, 'herb', 0, '蜥脚类', 'clade'),  # 阿根廷洛汉库拉组；Rebbachisauridae 蜥脚类，2012 年命名
    'Ligabuesaurus':           ('', 12000, 'herb', 0, '蜥脚类', 'clade'),  # 阿根廷洛汉库拉组；Somphospondyli 蜥脚类，2006 年命名
    'Rionegrochelys':          ('', 5, 'herb', 0, '龟类', 'clade'),  # 阿根廷普洛蒂尔组；蛇颈龟科，2017 年命名
    'Llanosuchus':             ('', 20, 'carn', 0, '鳄形类', 'clade'),  # 阿根廷洛斯亚诺斯组；Notosuchia，2024 年命名
    'Titanochampsa':           ('', 500, 'carn', 0, '鳄形类', 'clade'),  # 巴西马利亚组；中真鳄类，2024 年命名，体型大
    'Avimaia':                 ('', 0.2, 'insect', 0, '鸟类', 'clade'),  # 中国甘肃下沟组；反鸟，2019 年命名，**体内保存未产出的蛋**，为恐龙与鸟的生殖生理提供直接证据
    'Changmachelys':           ('', 1.5, 'herb', 0, '龟类', 'clade'),  # 中国甘肃下沟组；Macrobaenidae 龟类，2014 年命名
    'Changmaornis':            ('', 0.3, 'carn', 0, '鸟类', 'clade'),  # 中国甘肃下沟组；今鸟型类，2013 年命名
    'Dunhuangia':              ('', 0.2, 'insect', 0, '鸟类', 'clade'),  # 中国甘肃下沟组；反鸟，2015 年命名
    'Feitianius':              ('', 0.15, 'insect', 0, '鸟类', 'clade'),  # 中国甘肃下沟组；反鸟，2015 年命名，尾羽具两种形态
    'Jiuquanornis':            ('', 0.3, 'carn', 0, '鸟类', 'clade'),  # 中国甘肃下沟组；今鸟型类，2013 年命名
    'Qiliania':                ('', 0.3, 'insect', 0, '鸟类', 'clade'),  # 中国甘肃下沟组；反鸟，2011 年命名
    'Yumenornis':              ('', 0.2, 'carn', 0, '鸟类', 'clade'),  # 中国甘肃下沟组；今鸟型类，2013 年命名
    'Mozomus':                 ('', 0.03, 'insect', 0, '哺乳形类', 'clade'),  # 中国辽宁沙海组；Mozomuridae，哈拉米亚类，2013 年命名
    'Heishanobaatar':          ('', 0.05, 'herb', 0, '哺乳形类', 'clade'),  # 中国辽宁沙海组；Eobaataridae 多瘤齿兽，2010 年命名
    'Kielanobaatar':           ('', 0.02, 'herb', 0, '哺乳形类', 'clade'),  # 中国辽宁沙海组；Albionbaataridae 多瘤齿兽，2010 年命名
    'Heishanlestes':           ('', 0.03, 'insect', 0, '哺乳形类', 'clade'),  # 中国辽宁沙海组；Spalacolestinae，2006 年命名
    'Endotherium':             ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 中国辽宁阜新组；真兽类，1947 年命名，**亚洲最早的真兽类之一**
    'Meiconodon':              ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 中国辽宁阜新组；Alticonodontinae，2009 年命名
    'Liaobaatar':              ('', 0.05, 'herb', 0, '哺乳形类', 'clade'),  # 中国辽宁阜新组；Eobaataridae 多瘤齿兽，1999 年命名
    'Passumys':                ('', 0.05, 'herb', 0, '哺乳形类', 'clade'),  # 美国南达科他 Lakota 组；Allodontoidea 多瘤齿兽，2014 年命名
    'Infernolestes':           ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国南达科他 Lakota 组；Spalacotheriidae
    'Lakotalestes':            ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国南达科他 Lakota 组；柱齿兽科，2006 年命名
    'Fumodelphodon':           ('', 0.05, 'carn', 0, '哺乳形类', 'clade'),  # 美国犹他 Straight Cliffs 组；Stagodontidae，2013 年命名，后兽类
    'Hoodootherium':           ('', 0.05, 'carn', 0, '哺乳形类', 'clade'),  # 美国犹他 Straight Cliffs 组；Stagodontidae，2013 年命名
    'Scalaridelphys':          ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国犹他 Straight Cliffs 组；Aquiladelphidae，2013 年命名
    'Huasteconodon':           ('', 0.1, 'carn', 0, '哺乳形类', 'clade'),  # 墨西哥 La Boca 组（早侏罗）；Gobiconodontidae，2008 年命名
    'Bocaconodon':             ('', 0.05, 'carn', 0, '哺乳形类', 'clade'),  # 墨西哥 La Boca 组；哺乳形类，2008 年命名
    'Victoriaconodon':         ('', 0.05, 'carn', 0, '哺乳形类', 'clade'),  # 墨西哥 La Boca 组；Triconodontidae，2008 年命名
    'Solanutherium':           ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 阿根廷艾伦组；Meridiolestida，2012 年命名
    'Trapalcotherium':         ('', 0.1, 'herb', 0, '哺乳形类', 'clade'),  # 阿根廷艾伦组；Gondwanatheria，2009 年命名，仅牙齿
    'Arariphrynus':            ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 巴西克拉图组；新蛙类，2019 年命名
    'Eurycephalella':          ('', 0.1, 'insect', 0, '两栖类', 'clade'),  # 巴西克拉图组；新蛙类，2009 年命名，头骨特别宽
    'Cratia':                  ('', 0.03, 'insect', 0, '两栖类', 'clade'),  # 巴西克拉图组；新蛙类，2009 年命名
    'Cratopipa':               ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 巴西克拉图组；Pipimorpha，2019 年命名
    'Primaevorana':            ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 巴西克拉图组；新蛙类
    'Alamitherium':            ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 阿根廷洛斯阿拉米托斯组；Casamiquelidae 柱齿兽类
    'Brandonia':               ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 阿根廷洛斯阿拉米托斯组；柱齿兽类
    'Barberenia':              ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 阿根廷洛斯阿拉米托斯组；柱齿兽类
    'Quirogatherium':          ('', 0.1, 'herb', 0, '哺乳形类', 'clade'),  # 阿根廷洛斯阿拉米托斯组；Mesungulatidae，该组最大的哺乳类之一
    'Shirerpeton':             ('', 0.02, 'insect', 0, '两栖类', 'clade'),  # 日本石川桑岛组（手取群）；albanerpetontid，2018 年命名
    'Hakusanodon':             ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 日本石川桑岛组；真三尖齿兽类
    'Hakusanobaatar':          ('', 0.05, 'herb', 0, '哺乳形类', 'clade'),  # 日本石川桑岛组；Eobaataridae 多瘤齿兽
    'Tedoribaatar':            ('', 0.05, 'herb', 0, '哺乳形类', 'clade'),  # 日本石川桑岛组；Eobaataridae 多瘤齿兽
    'Urupia':                  ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 俄罗斯克拉斯诺亚尔斯克伊塔特组；蝾螈类，2018 年命名
    'Egoria':                  ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 俄罗斯伊塔特组；蝾螈类，2018 年命名
    'Itatodon':                ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 俄罗斯伊塔特组；柱齿兽类，2005 年命名
    'Anthracolestes':          ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 俄罗斯伊塔特组；柱齿兽科
    'Hutegotherium':           ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 俄罗斯伊塔特组；Tegotheriidae 柱齿兽类
    'Amphibetulimus':          ('', 0.03, 'insect', 0, '哺乳形类', 'clade'),  # 俄罗斯伊塔特组；Amphitheriidae，与英国 Stonesfield 的 Amphitherium 近缘
    'Tashtykia':               ('', 0.05, 'herb', 0, '哺乳形类', 'clade'),  # 俄罗斯伊塔特组；多瘤齿兽，2021 年命名
    'Tagaria':                 ('', 0.05, 'herb', 0, '哺乳形类', 'clade'),  # 俄罗斯伊塔特组；多瘤齿兽，2021 年命名
    'Horezmia':                ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 乌兹别克霍贾库尔组；石炭螈类（Eoscapherpetontinae）
    'Bobolestes':              ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 乌兹别克霍贾库尔组；Bobolestidae，1997 年命名
    'Sheikhdzheilia':          ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 乌兹别克霍贾库尔组；Zhelestidae
    'Eozhelestes':             ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 乌兹别克霍贾库尔组；Zhelestidae
    'Oxlestes':                ('', 0.3, 'carn', 0, '哺乳形类', 'clade'),  # 乌兹别克霍贾库尔组；Zhelestidae，该组体型最大的哺乳类
    'Psalodon':                ('', 0.5, 'herb', 0, '哺乳形类', 'clade'),  # 美国莫里森组；Allodontidae 多瘤齿兽，1927 年命名
    'Glirodon':                ('', 0.3, 'herb', 0, '哺乳形类', 'clade'),  # 美国莫里森组；多瘤齿兽，臼齿齿冠具横向脊
    'Zofiabaatar':             ('', 0.15, 'herb', 0, '哺乳形类', 'clade'),  # 美国莫里森组上部；多瘤齿兽，Morrison 最晚的多瘤齿兽之一
    'Comotherium':             ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；柱齿兽科，1990 年命名
    'Euthlastus':              ('', 0.03, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；柱齿兽科，齿形心形
    'Melanodon':               ('', 0.04, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；柱齿兽科
    'Miccylotyrans':           ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；柱齿兽科，体型极小
    'Pelicopsis':              ('', 0.03, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；柱齿兽科
    'Kepolestes':              ('', 0.03, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；柱齿兽科，1998 年命名
    'Herpetairus':             ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；柱齿兽科，1979 年命名。**PBDB 另有拼写 Herpetarius，同物异名，未收**
    'Malthacolestes':          ('', 0.03, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；柱齿兽科
    'Archaeotrigon':           ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；Paurodontidae
    'Foxraptor':               ('', 0.1, 'carn', 0, '哺乳形类', 'clade'),  # 美国莫里森组上部；Paurodontidae，1990 年命名
    'Paurodon':                ('', 0.1, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；Paurodontidae 的模式属
    'Tathiodon':               ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；Paurodontidae
    'Araeodon':                ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；Paurodontidae
    'Amphidon':                ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；Amphidontidae，1925 年命名
    'Enneodon':                ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；1925 年命名。**PBDB 另有拼写 Ennacodon，同物异名，未收**
    'Comodon':                 ('', 0.03, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；Amphilestidae，三尖齿兽类
    'Aploconodon':             ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；Amphilestidae
    'Triconolestes':           ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；Volaticotherini，1998 年命名
    'Cifellilestes':           ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国莫里森组；摩根齿兽类，2021 年命名，Morrison 少见的摩根齿兽
    'Procerobatrachus':        ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 乌兹别克 Bissekty 组；盘舌蟾科
    'Daulestes':               ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组；Asioryctitheria，真兽类基干
    'Zhelestes':               ('', 0.1, 'herb', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组；Zhelestidae 的模式属
    'Uzbekbaatar':             ('', 0.1, 'herb', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组；Cimolodonta 多瘤齿兽
    'Eoungulatum':             ('', 0.1, 'insect', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组；Zhelestinae，齿形似蹄类
    'Shalbaatar':              ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组；Spalacolestinae 多瘤齿兽
    'Uchkudukodon':            ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组；Asioryctitheria
    'Bulaklestes':             ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组；Asioryctitheria
    'Sazlestes':               ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组；真兽类基干
    'Ortalestes':              ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组；Zhelestidae
    'Marsasia':                ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组；Asiatheriidae
    'Cretasorex':              ('', 0.01, 'insect', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组；鼩鼱科，已知最早的鼩鼱类之一
    'Beiyanerpeton':           ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 中国辽宁髫髻山组；蝾螈亚目，2012 年命名，保存完好的中侏罗蝾螈
    'Qinglongtriton':          ('', 0.1, 'insect', 0, '两栖类', 'clade'),  # 中国河北髫髻山组；蝾螈亚目，2015 年命名
    'Linglongtriton':          ('', 0.1, 'insect', 0, '两栖类', 'clade'),  # 中国辽宁髫髻山组；隐鳃鲵亚目，2022 年命名
    'Xianshou':                ('', 0.1, 'insect', 0, '哺乳形类', 'clade'),  # 中国辽宁髫髻山组；Kermackodontidae，2014 年命名，具滑翔膜
    'Rugosodon':               ('', 0.1, 'herb', 0, '哺乳形类', 'clade'),  # 中国辽宁髫髻山组；多瘤齿兽，2013 年命名，臼齿已具磨蚀面
    'Shenshou':                ('', 0.3, 'insect', 0, '哺乳形类', 'clade'),  # 中国辽宁髫髻山组；Euharamiyida，2013 年命名，具滑翔膜
    'Docofossor':              ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 中国河北髫髻山组；柱齿兽类，2015 年命名，指节短，掘穴
    'Maiopatagium':            ('', 0.2, 'insect', 0, '哺乳形类', 'clade'),  # 中国河北髫髻山组；Kermackodontidae，2017 年命名，滑翔
    'Vilevolodon':             ('', 0.15, 'herb', 0, '哺乳形类', 'clade'),  # 中国河北髫髻山组；Kermackodontidae，2017 年命名，滑翔植食
    'Pseudotribos':            ('', 0.03, 'insect', 0, '哺乳形类', 'clade'),  # 中国内蒙古道虎沟（髫髻山组）；Shuotheriidae，2007 年命名，臼齿具「假磨楔」
    'Megaconus':               ('', 0.25, 'herb', 0, '哺乳形类', 'clade'),  # 中国内蒙古道虎沟；Kermackodontidae，2013 年命名，陆生，耳部仍为爬行类式
    'Agilodocodon':            ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 中国内蒙古道沟；柱齿兽类，2015 年命名，树栖
    'Mirusodens':              ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 中国内蒙古道虎沟；Arboroharamiyidae，2024 年命名
    'Arboroharamiya':          ('', 0.3, 'herb', 0, '哺乳形类', 'clade'),  # 中国内蒙古道虎沟；Arboroharamiyidae，2013 年命名，具滑翔膜
    'Adinodon':                ('', 0.05, 'carn', 0, '哺乳形类', 'clade'),  # 美国得州 Antlers 组（阿普特—阿尔布）；后兽下纲，2018 年命名；仅臼齿
    'Atokasaurus':             ('', 0.1, 'insect', 0, '有鳞类', 'clade'),  # 美国俄克拉何马 Antlers 组；副巨蜥科，1999 年命名
    'Holoclemensia':           ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国得州 Antlers 组；Holoclemensiidae，1968 年命名；早期真兽形类
    'Kermackia':               ('', 0.05, 'carn', 0, '哺乳形类', 'clade'),  # 美国得州 Antlers 组；Kermackiidae，1971 年命名
    'Prosiren':                ('', 0.1, 'insect', 0, '两栖类', 'clade'),  # 美国得州 Antlers 组；Prosirenidae 无尾类，1969 年命名
    'Spalacotheroides':        ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 美国得州 Antlers 组；Spalacolestinae，1981 年命名
    'Wannchampsus':            ('', 15, 'carn', 0, '鳄形类', 'clade'),  # 美国得州 Antlers 组；Paralligatoridae，2014 年命名；陆生倾向的中型鳄类
    'Pachycentrata':           ('', 0.2, 'insect', 0, '两栖类', 'clade'),  # 尼日尔 In Beceten（科尼亚克—桑托）；负子蟾亚科，2019 年由 *"Rana" taqueti* 重新命名；体长约 10 cm
    'Inbecetenanura':          ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 尼日尔 In Beceten（科尼亚克—桑托）；Pipinomorpha 无尾类，体型极小
    'Aralobatrachus':          ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 乌兹别克 Bissekty 组（土仑—科尼亚克）；盘舌蟾科，1985 年命名
    'Kizylkuma':               ('', 0.03, 'insect', 0, '两栖类', 'clade'),  # 乌兹别克 Bissekty 组；盘舌蟾科
    'Nesovtriton':             ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 乌兹别克 Bissekty 组；有尾类，1997 年命名
    'Nukusurus':               ('', 0.02, 'insect', 0, '两栖类', 'clade'),  # 乌兹别克 Bissekty 组；albanerpetontid，2013 年命名
    'Gobiatoides':             ('', 0.03, 'insect', 0, '两栖类', 'clade'),  # 乌兹别克 Bissekty 组；Gobiatidae 无尾类
    'Saevesoederberghia':      ('', 0.03, 'insect', 0, '两栖类', 'clade'),  # 乌兹别克 Bissekty 组；盘舌蟾科，2015 年命名
    'Estesina':                ('', 0.02, 'insect', 0, '两栖类', 'clade'),  # 乌兹别克 Bissekty 组；盘舌蟾科
    'Itemirella':              ('', 0.02, 'insect', 0, '两栖类', 'clade'),  # 乌兹别克 Bissekty 组；盘舌蟾科
    'Bissektia':               ('', 0.02, 'insect', 0, '两栖类', 'clade'),  # 乌兹别克 Bissekty 组；无尾类，体型极小
    'Paralatonia':             ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 罗马尼亚 Hateg 盆地（马斯特里赫特）；盘舌蟾科，2005 年命名
    'Hatzegobatrachus':        ('', 0.1, 'insect', 0, '两栖类', 'clade'),  # 罗马尼亚 Hateg 盆地；铃蟾科，2013 年命名；岛屿环境中的蛙类
    'Enneabatrachus':          ('', 0.02, 'insect', 0, '两栖类', 'clade'),  # 美国莫里森组（启莫里奇—提通）；盘舌蟾科，1993 年命名；仅髂骨
    'Rhadinosteus':            ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 美国莫里森组；掘足蟾科，1998 年命名；已知最完整的侏罗纪蛙类之一
    'Iridotriton':             ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 美国莫里森组；有尾类，2006 年命名
    'Rileymillerus':           ('', 0.3, 'insect', 0, '两栖类', 'clade'),  # 美国得州 Cooper Canyon 组（诺利）；离片椎类，1999 年命名；三叠纪末残存的离片椎类
    'Bakonybatrachus':         ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 匈牙利 Csehbánya 组（桑托）；盘舌蟾科，2012 年命名
    'Jeholotriton':            ('', 0.05, 'insect', 0, '两栖类', 'clade'),  # 中国河北髫髻山组（卡洛夫—牛津）；蝾螈亚目，2000 年命名；幼体保留外鳃
    'Liaoxitriton':            ('', 0.1, 'insect', 0, '两栖类', 'clade'),  # 中国辽宁义县—九佛堂组；有尾类，1998 年命名；该属有两种，分别产髫髻山组与九佛堂组
    'Acrotholus':              ('', 40, 'herb', 1, '肿头龙类', 'clade'),  # 加拿大阿尔伯塔 Milk River 组（晚桑托—早坎潘）；肿头龙亚科，2013 年命名；颅顶穹隆已发育但体型仅约 40 kg
    'Albertatherium':          ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 加拿大 Milk River 组；Alphadontidae，后兽下纲，牙齿已具磨楔结构
    'Alticonodon':             ('', 0.05, 'carn', 0, '哺乳形类', 'clade'),  # 加拿大 Milk River 组；三尖齿兽亚科，2014 年命名
    'Aocnodromeus':            ('', 0.05, 'insect', 0, '有鳞类', 'clade'),  # 加拿大 Milk River 组；石龙子科，2020 年命名；已知最早的石龙子类之一
    'Apistodon':               ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 加拿大 Milk River 组；Pediomyoidea，2017 年命名
    'Cnephasaurus':            ('', 0.1, 'insect', 0, '有鳞类', 'clade'),  # 加拿大 Milk River 组；鬣蜥科，2013 年命名；种名意为「食蝗者」
    'Gilchristosuchus':        ('', 30, 'carn', 0, '鳄形类', 'clade'),  # 加拿大 Milk River 组；新鳄类，1993 年命名；仅一件上颌与下颌
    'Gryphoceratops':          ('', 20, 'herb', 0, '角龙类', 'clade'),  # 加拿大 Milk River 组；纤角龙科，2012 年命名；已知最小的角龙类之一，体长约 1 m
    'Jimemys':                 ('', 10, 'herb', 0, '龟类', 'clade'),  # 加拿大 Milk River 组；Plastomenidae 龟类，上白垩北美少数完整的鳖类材料
    'Penemabuya':              ('', 0.05, 'insect', 0, '有鳞类', 'clade'),  # 加拿大 Milk River 组；石龙子科，2019 年命名
    'Picopsis':                ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 加拿大 Milk River 组；Picopsidae，1982 年命名；仅牙齿
    'Potamotelses':            ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 加拿大 Milk River 组；磨楔齿类，2015 年命名
    'Viridomys':               ('', 0.02, 'herb', 0, '哺乳形类', 'clade'),  # 加拿大 Milk River 组；多瘤齿兽，1979 年命名
    'Zapsalis':                ('', 20, 'carn', 0, '兽脚类', 'clade'),  # 加拿大 Milk River 组与朱迪思河组；驰龙亚科，仅牙齿；形态属，分类位置存疑
    'Irenosaurus':             ('', 3, 'pisc', 0, '离龙类', 'clade'),  # 蒙古 Khuren Dukh 组（阿普特—阿尔布）；离龙类，1983 年命名；该组第二个离龙类
    'Tika':                    ('', 0.3, 'insect', 0, '喙头蜥类', 'clade'),  # 阿根廷 Candeleros 组（森诺曼）；楔齿蜥科，2021 年命名；仅一件上颌
    'Patagosphenos':           ('', 1, 'herb', 0, '喙头蜥类', 'clade'),  # 阿根廷 Huincul 组（森诺曼—土仑）；楔齿蜥科 Eilenodontinae，2019 年命名；牙齿已连成齿板，与 Eilenodon 同亚科
    'Theretairus':             ('', 0.05, 'insect', 0, '喙头蜥类', 'clade'),  # 美国莫里森组（启莫里奇—提通）；楔齿蜥科，上颚具多列齿
    'Priacodon':               ('', 0.1, 'carn', 0, '哺乳形类', 'clade'),  # 美国莫里森组 + 葡萄牙 Lourinhã 组；三尖齿兽科，牙齿具三尖纵列
    'Diablophis':              ('', 0.3, 'carn', 0, '蛇类', 'clade'),  # 美国莫里森组（提通）；**侏罗纪的蛇类**，2015 年从 Eophis 相关材料中命名，把蛇类起源推到中侏罗
    'Paleollanosaurus':        ('', 0.05, 'insect', 0, '喙头蜥类', 'clade'),  # 美国得州 Tecovas 组（诺利）；楔齿蜥科，三叠纪少见的喙头类实体材料
    'Deltadectes':             ('', 0.05, 'insect', 0, '喙头蜥类', 'clade'),  # 德国 Klettgau 与瑞士（瑞替）；Gephyrosauridae，2022 年命名
    'Oenosaurus':              ('', 0.2, 'insect', 0, '喙头蜥类', 'clade'),  # 德国 Mörnsheim 组（提通）；楔齿蜥科，齿已连成宽的齿板，2012 年命名
    'Sphenofontis':            ('', 0.05, 'insect', 0, '喙头蜥类', 'clade'),  # 德国 Torleite 组（启莫里奇）；楔齿蜥亚科，2021 年命名
    'Vadasaurus':              ('', 0.1, 'insect', 0, '喙头蜥类', 'clade'),  # 德国 Torleite 组（启莫里奇）；喙头类，2018 年命名；后肢略延长，可能半水生
    'Sulestes':                ('', 0.05, 'carn', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组（土仑—科尼亚克）；三角齿兽科，2004 年命名
    'Aspanlestes':             ('', 0.05, 'carn', 0, '哺乳形类', 'clade'),  # 乌兹别克 Bissekty 组（土仑—科尼亚克）；Zhelestidae，2015 年命名
    'Barbatodon':              ('', 0.2, 'herb', 0, '哺乳形类', 'clade'),  # 罗马尼亚 Hateg 盆地（马斯特里赫特）；Kogaionidae 多瘤齿兽，牙齿带红色铁质釉
    'Nidophis':                ('', 0.6, 'carn', 0, '蛇类', 'clade'),  # 罗马尼亚 Hateg 盆地（马斯特里赫特）；Madtsoiidae，2013 年命名；岛屿环境中的中型蛇
    'Australophis':            ('', 1, 'carn', 0, '蛇类', 'clade'),  # 阿根廷 Allen 组（坎潘—马斯特里赫特）；Aniliidae，南美最晚的中生代蛇类之一
    'Shokawa':                 ('', 2, 'pisc', 0, '离龙类', 'clade'),  # 日本石川 Kuwajima 组（豪特里维—巴列姆）；离龙类，1999 年命名；亚洲最早的离龙类之一
    'Pachystropheus':          ('', 2, 'pisc', 0, '离龙类', 'clade'),  # 英国 Westbury 组（瑞替）；离龙类，脊椎形态已具水生特征
    'Coeruleodraco':           ('', 0.5, 'pisc', 0, '离龙类', 'clade'),  # 中国河北髫髻山组（卡洛夫—牛津）；离龙类，2018 年命名；已知最早的离龙类之一，保留较多原始特征
    'Itapeuasaurus':       ('', 5000, 'herb', 1, '蜥脚类', 'clade'),  # 巴西马拉尼昂 Alcântara 组（森诺曼）；雷巴齐斯龙亚科，2019 年命名；蜥脚类在巴西东北的唯一记录
    'Coringasuchus':       ('', 20, 'carn', 0, '鳄形类', 'clade'),  # 巴西马拉尼昂 Alcântara 组（森诺曼）；诺托鳄类，2009 年命名；齿型明显异型
    'Caririsuchus':        ('', 50, 'carn', 0, '鳄形类', 'clade'),  # 巴西 Araripe 盆地 Romualdo 组（阿普特—阿尔布）；佩佩鳄亚科，1991 年命名；陆生、中小型
    'Cearachelys':         ('', 20, 'herb', 0, '龟类', 'clade'),  # 巴西 Araripe 盆地 Romualdo 组（阿普特—阿尔布）；Bothremydidae 龟类，2001 年命名；近乎完整的头骨
    'Brasilemys':          ('', 60, 'herb', 0, '龟类', 'clade'),  # 巴西 Araripe 盆地 Romualdo 组（阿普特—阿尔布）；Podocnemidinura 龟类，2000 年命名；该组最大龟类之一
    'Caririemys':          ('', 10, 'herb', 0, '龟类', 'clade'),  # 巴西 Araripe 盆地 Romualdo 组（阿普特—阿尔布）；侧颈龟类，2007 年命名；仅一件甲壳与椎骨
    'Roxochelys':          ('', 30, 'herb', 0, '龟类', 'clade'),  # 巴西 Bauru 群（坎潘）；Podocnemidoidae 龟类，1953 年命名；PBDB 把 Cambaremys 也并入本属
    'Kuruleufenia':        ('', 0.1, 'insect', 0, '两栖类', 'clade'),  # 阿根廷巴塔哥尼亚 Chorrillo 组（坎潘—马斯特里赫特）；负子蟾科，2016 年命名；种名指其形态似爪蟾
    'Lajasvenator':        ('拉哈斯猎龙', 200, 'carn', 0, '兽脚类', 'clade'),  # 阿根廷内乌肯 Mulichinco 组（凡兰吟）；鲨齿龙科，2020 年命名；已知最小的鲨齿龙科之一，体长约 2.9–3.5 m，南美白垩纪最早的鲨齿龙科
    'Burkesuchus':         ('', 5, 'carn', 0, '鳄形类', 'clade'),  # 智利 Aysén 的 Toqui 组（提通—贝里亚）；新鳄类，2021 年命名；南美最南端侏罗—白垩交界的鳄形类记录
    'Thanatosdrakon':      ('死神翼龙', 200, 'carn', 0, '翼龙类', 'species'),  # 阿根廷门多萨 Plottier 组（科尼亚克—桑托）；神龙翼龙科风神翼龙亚科，2022 年命名；正模翼展约 7 m、副模约 9 m，南美已知最大翼龙
    'Promastodonsaurus':   ('', 300, 'pisc', 0, '两栖类', 'clade'),  # 阿根廷 Ischigualasto 组（卡尼）；引螈超科离片椎类，1963 年命名；体长约 3 m，头骨巨大、水生
    'Pseudotherium':       ('', 2, 'carn', 0, '兽孔类', 'clade'),  # 阿根廷 Ischigualasto 组（卡尼）；前颌兽类犬齿兽，2019 年命名；仅一件吻部，牙齿已高度分化
    'Taytalura':           ('', 0.05, 'insect', 0, '鳞龙类', 'clade'),  # 阿根廷 Ischigualasto 组（卡尼）；鳞龙形类，2021 年命名；已知最完整的早期鳞龙类头骨之一，体长约 10 cm
    'Cryptobicuspidon':    ('', 0.1, 'insect', 0, '鳞龙类', 'clade'),  # 巴西 Quiricó 组（巴列姆—阿普特）；鳞龙类（Borioteiioidea），2023 年命名；下颌联合厚实、齿型复杂
    'Neokotus':            ('', 0.1, 'insect', 0, '鳞龙类', 'clade'),  # 巴西 Quiricó 组（巴列姆—阿普特）；副巨蜥科鳞龙，2020 年命名；南美最早的确切鳞龙类之一
    'Baalemys':            ('', 20, 'herb', 0, '龟类', 'clade'),  # 阿根廷 Portezuelo 组（土仑—科尼亚克）；蛇颈龟科，2024 年命名
    'Patagosuchus':        ('', 30, 'carn', 0, '鳄形类', 'clade'),  # 阿根廷 Portezuelo 组（土仑—科尼亚克）；佩罗鳄科，2016 年命名
    'Portezueloemys':      ('', 15, 'herb', 0, '龟类', 'clade'),  # 阿根廷 Portezuelo 组（土仑—科尼亚克）；Podocnemidinura 龟类，2003 年命名
    'Itapecuruemys':       ('', 5, 'herb', 0, '龟类', 'clade'),  # 巴西马拉尼昂 Itapecuru 组（阿普特—阿尔布）；侧颈龟类，2021 年命名
    'Banguela':            ('', 5, 'carn', 0, '翼龙类', 'clade'),  # 巴西 Araripe 盆地 Romualdo 组（阿普特—阿尔布）；准噶尔翼龙科，2014 年命名；下颌前部无齿、后部齿呈钉状
    'Arthurdactylus':      ('', 2, 'carn', 0, '翼龙类', 'clade'),  # 巴西 Araripe 盆地 Crato 组（阿普特）；鸟掌翼龙科，1994 年命名；种名致敬柯南·道尔
    'Caupedactylus':       ('', 3, 'carn', 0, '翼龙类', 'clade'),  # 巴西 Araripe 盆地 Crato 组（阿普特）；古神翼龙亚科，2013 年命名；头骨近乎完整，具低矮头饰
    'Lacusovagus':         ('', 2, 'carn', 0, '翼龙类', 'clade'),  # 巴西 Araripe 盆地 Crato 组（阿普特）；朝阳翼龙科，2008 年命名；该科在南美的唯一记录
    'Kaririavis':          ('', 0.05, 'omni', 0, '鸟类', 'clade'),  # 巴西 Araripe 盆地 Crato 组（阿普特）；真鸟类，2021 年命名；南美最早的今鸟型类之一
    'Aphaurosuchus':       ('', 300, 'carn', 0, '鳄形类', 'clade'),  # 巴西 Bauru 群（坎潘）；包鲁鳄亚科，2021 年命名；头骨巨大、陆生掠食
    'Caryonosuchus':       ('', 200, 'carn', 0, '鳄形类', 'clade'),  # 巴西 Bauru 群（坎潘）；凹齿鳄亚科，2011 年命名；吻端具角质化突起
    'Roxochampsa':         ('', 150, 'carn', 0, '鳄形类', 'clade'),  # 巴西 Bauru 群（坎潘）；Itasuchidae 鳄形类，2018 年重新厘定；宽吻、半水生
    'Boipeba':             ('', 0.1, 'carn', 0, '蛇类', 'clade'),  # 巴西 Bauru 群（坎潘）；盲蛇超科，2020 年命名；已知最早的盲蛇类之一，椎骨已高度特化
    'Brasilestes':         ('', 0.1, 'insect', 0, '哺乳类', 'clade'),  # 巴西 Bauru 群（坎潘）；磨楔齿类，2018 年命名；仅一枚臼齿，南美最晚的中生代哺乳类记录之一
    'Dianchungosaurus':    ('', 3, 'carn', 0, '鳄形类', 'clade'),  # 云南禄丰组；**喙头鳄类**，1982 年命名；仅下颌与牙齿，是该类群在东亚的早期记录
    'Dianosuchus':         ('', 3, 'carn', 0, '鳄形类', 'clade'),  # 云南禄丰组；**喙头鳄类**，1980 年命名；头骨短高、眶后区加厚
    'Dianzhongia':         ('', 2, 'herb', 0, '兽孔类', 'clade'),  # 云南禄丰组；**三瘤齿兽类**，1981 年命名；颊齿横脊发达，植食
    'Kunminia':            ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 云南禄丰组；**摩根齿兽类**，1947 年命名；中国最早命名的三叠—侏罗纪哺乳形类之一
    'Lufengia':            ('', 3, 'herb', 0, '兽孔类', 'clade'),  # 云南禄丰组；**三瘤齿兽类**，1984 年命名
    'Phyllodontosuchus':   ('', 1, 'carn', 0, '鳄形类', 'clade'),  # 云南禄丰组；**喙头鳄类**，2000 年命名；齿呈叶状、边缘锯齿，与同层其他鳄形类分化明显
    'Platyognathus':       ('', 5, 'carn', 0, '鳄形类', 'clade'),  # 云南禄丰组；**原鳄类**，1944 年命名；下颌扁平、齿列粗壮
    'Yunnanodon':          ('', 2, 'herb', 0, '兽孔类', 'clade'),  # 云南禄丰组；**三瘤齿兽类**，1986 年命名；与 Lufengia、Dianzhongia 同层，三者以颊齿形态分化
    'Gresslyosaurus':      ('', 1200, 'herb', 2, '蜥脚形类', 'clade'),  # 德国与瑞士的 Knollenmergel；**板龙科**，1857 年命名、2007 年重新厘定；与 Plateosaurus 同层共存但颅骨与齿列有别，部分作者主张并入板龙属
    'Thomasia':            ('', 0.05, 'herb', 0, '哺乳形类', 'clade'),  # 德国特罗辛根与瑞士 Hallau 的瑞替阶；**哈拉米亚兽类**，臼齿多尖可研磨，是中生代最早的植食性哺乳形类之一
    'Elachistosuchus':     ('', 0.2, 'insect', 0, '主龙形类', 'clade'),  # 德国哈尔伯施塔特；**主龙形类**（位置长期未定，曾被视为喙头类或原鳄类），1949 年命名、2015 年 CT 重新描述；体型仅约 20 cm
    'Gerrothorax':         ('', 30, 'pisc', 0, '两栖类', 'clade'),  # 格陵兰弗莱明峡湾组（另见德国）；**斜蜥科离片椎类**，体长约 1 m，颅骨极度扁平、眼位于头顶，底栖伏击
    'Arcticodactylus':     ('', 0.05, 'insect', 0, '翼龙类', 'clade'),  # 格陵兰弗莱明峡湾组；**真型齿翼龙科**，翼展仅约 24 cm，是最小的翼龙之一；与始翼龙类同层，说明小型翼龙在诺利期已分化
    'Kuehneotherium':      ('', 0.02, 'insect', 0, '哺乳形类', 'clade'),  # 格陵兰 Ørsted Dal 段；**摩根齿兽类**，臼齿已有三角座形态，是哺乳动物咬合方式起源的关键材料
    'Brachyzostrodon':     ('', 0.05, 'insect', 0, '哺乳形类', 'clade'),  # 格陵兰 Ørsted Dal 段；**摩根齿兽类**，与 Kuehneotherium 同层
    'Haramiyavia':         ('', 0.1, 'herb', 0, '哺乳形类', 'clade'),  # 格陵兰 Ørsted Dal 段；**哈拉米亚兽类**，颊齿多尖、可作水平研磨，是中生代最早的植食性哺乳形类之一
    'Mitredon':            ('', 0.5, 'omni', 0, '兽孔类', 'clade'),  # 格陵兰 Ørsted Dal 段；**犬齿兽类**（原归三瘤齿兽类，现多作基干 probainognathian），仅下颌与牙齿
    'Cryptochersis':       ('', 5, 'omni', 0, '龟类', 'clade'),  # 格陵兰弗莱明峡湾组；**原龟科**，与 Proganochelys 同层，甲壳已完全骨化但无现代龟的颈部收回机制
    'Ypomonetikochelys':   ('', 3, 'omni', 0, '龟类', 'clade'),  # 格陵兰弗莱明峡湾组；**原龟科**，该科在诺利—瑞替期的北缘代表
    'Lisowicia':           ('', 9000, 'herb', 0, '二齿兽类', 'clade'),  # 波兰 Zbąszynek 组（利斯索维采）；**史塔勒克兽科**，2018/2019 年命名；已知最大的二齿兽，体长约 4.5 m、体重 6–10 t，四肢直立——三叠纪末二齿兽类并未衰退，而是独立演化出巨型化
    'Smok':                ('', 1000, 'carn', 0, '主龙形类', 'clade'),  # 波兰 Zbąszynek 组（利斯索维采）；**主龙形类**（位置未定，或为劳氏鳄类近缘），2012 年命名；体长可达 5–6 m，是欧洲晚三叠最大的陆生掠食者之一
    'Paulodon':            ('', 400, 'herb', 1, '鸟脚类', 'clade'),  # 西班牙特鲁埃尔卡马里利亚斯组；**直骨龙类鸟脚类**，2025 年由 "Iguanodon" galvensis 提升为属；颈肋与肠骨形态支持它比禽龙更衍生
    'Zavacephale':         ('', 3, 'omni', 0, '鸟臀类', 'clade'),  # 蒙古东戈壁呼仁都赫组；**基干肿头龙类**，2025 年命名（Chinzorig et al.）；颅顶穹隆尚未发育，是肿头龙类早期分化的证据
    'Obelignathus':        ('', 150, 'herb', 1, '鸟脚类', 'clade'),  # 法国普罗旺斯爬行动物粘土与砂岩组；**凹齿龙形类**，2025 年由 "Rhabdodon" septimanicus 提升为属；齿列与颌骨支持它与 Rhabdodon 分属
    'Newtonsaurus':        ('', 300, 'carn', 0, '兽脚类', 'clade'),  # 英国萨默塞特利尔斯托克组；**基干兽脚类**，2025 年由 "Zanclodon" cambrensis 重新命名（原名被占用且材料混杂）；仅牙齿与颌骨碎片
    'Ahvaytum':            ('', 30, 'omni', 0, '蜥脚形类', 'clade'),  # 美国怀俄明波波阿吉组；**基干蜥脚形类**，2025 年命名（Lovelace et al.）；北美罕见的卡尼期恐龙，与西南部动物群同期但分属不同盆地
    'Huayracursor':        ('', 18, 'herb', 1, '蜥脚形类', 'clade'),  # 阿根廷拉里奥哈圣多明戈组；**巴瓜尔龙类**，2025 年命名（Hechenleitner et al., Nature）；近完整骨架，颈椎已开始延长，体型与颈长都介于卡尼期与诺利期蜥脚形类之间
    'Nanotyrannus':        ('矮暴龙', 700, 'carn', 0, '兽脚类', 'species'),  # 美国蒙大拿 Lance 组与地狱溪组；**暴龙科**，1946 年命名、1988 年重新厘定；长期被视为幼年霸王龙，2025 年两篇独立研究（Zanno & Napoli, Nature；Griffin et al., Science）据舌骨组织学与一具近成年骨架确认其为独立属——成年体重约 700 kg，远小于霸王龙的 6700–8200 kg，两者在末白垩北美共存
    'Dzharacursor':        ('', 30, 'omni', 0, '兽脚类', 'clade'),  # 乌兹别克比塞克提组；**似鸟龙科**，2025 年由 "Archaeornithomimus" bissektensis 提升为独立属（Averianov & Sues）；体型小、后肢细长
    'Enigmacursor':        ('', 5, 'herb', 0, '鸟臀类', 'clade'),  # 美国科罗拉多莫里森组；**非角足类新鸟臀类**，2025 年命名；仅一件下颌与颅后材料，系统位置尚未稳定（Maidment & Barrett）
    'Istiorachis':         ('', 300, 'herb', 1, '鸟脚类', 'clade'),  # 英国怀特岛韦塞克斯组；**直骨龙类鸟脚类**，2025 年命名；喙部与齿列显示它处于禽龙类辐射的早期阶段
    'Manipulonyx':         ('', 1, 'insect', 0, '兽脚类', 'clade'),  # 蒙古奈梅格特组；**阿瓦拉慈龙科小驰龙亚科**，2025 年命名；前肢极短、单指粗壮，掘食型
    'Petrustitan':         ('', 1500, 'herb', 2, '蜥脚类', 'clade'),  # 罗马尼亚Sînpetru组；**泰坦巨龙类**，2025 年命名（Díez Díaz et al.）；哈采格岛侏儒化的又一例，由 "Magyarosaurus" hungaricus 材料建立
    'Utetitan':            ('', 12000, 'herb', 2, '蜥脚类', 'clade'),  # 美国犹他 North Horn / 得州 Black Peaks，可能还有 Javelina 组；**泰坦巨龙类**，2025 年命名（Paul）；北美最晚白垩蜥脚类之一
    'Pattisaura':          ('', 3, 'carn', 0, '鳄形类', 'clade'),  # 美国得州库珀峡谷组（多库姆群）；**鳄形类基干成员**，2025 年命名；体型纤细、陆生倾向
    # ── 2026 批次 2：哈采格盆地（罗马尼亚 72–66）
    'Ferenceratops':         ('', 200, 'herb', 0, '角龙类', 'clade'),  # 罗马尼亚圣彼得鲁组；**角龙类**，2026 年命名；原名 Zalmoxes shqiperorum，新研究认为其乌喙骨胸骨突与髂骨形态具角龙类亲和力而独立成属。**同时提示部分「凹齿龙科」实为角龙类**
    'Kryptohadros':          ('', 500, 'herb', 1, '鸟脚类', 'clade'),  # 罗马尼亚登苏什-西乌拉组；**鸭嘴龙科**，2026 年命名；正模 LPB (FGGUB) R.2882，属名「隐藏的强壮」指其长期未被识别
    # ── 2026 批次 2：特雷姆组（西班牙 68–66）
    'Synorerpeton':          ('', 0.05, 'insect', 0, '两栖类', 'analog'),  # 西班牙特雷姆组；**有尾两栖类**，2026 年命名；正模 MPZ 2009/219 是融合的额骨，归入标本含颅骨与全身——特雷姆组罕见的完整两栖材料
    # ── 2026 批次 2：印度（上默莱里 220–208 / 德干插层 68–66）
    'Primisuchus':           ('', 500, 'carn', 0, '伪鳄类', 'clade'),  # 印度上默莱里组；**细鳄型类（Leptosuchomorpha）**，2026 年命名；印度首个细鳄型类记录，正模 ISIR270 含部分颅骨
    'Gokakelys':             ('', 5, 'omni', 0, '龟类', 'analog'),  # 印度德干暗色岩插层；**龟类**，2026 年命名；正模 RTMNU/DG/VERT/2/47L/2023 是完整头骨；种加词「黎明」指其生存于 K-Pg 交界——**PBDB 记录跨界线到 61.7 Ma，模型止于 66**
    # ── 2026 批次 2：钦利组 Sonsela 段（美国 213–208）
    'Sonselasuchus':         ('', 100, 'omni', 0, '伪鳄类', 'clade'),  # 美国钦利组 Sonsela 段；**苏牟龙科**，2026 年命名；正模 PEFO 47305/UWBM 119436，归入标本近 950 件（至少 36 个个体），是该科最富的样本。PBDB 记 227–206 是钦利组阶粗格，按段年代写
    # ── 2026 批次 2：赣州河口组（江西 72–66）
    'Xenodontolacerta':      ('', 0.5, 'insect', 0, '有鳞类', 'analog'),  # 江西赣州河口组；**有鳞类**，2026 年命名；正模 CVEB20180206 含部分头骨与下颌，异型齿明显
    # ── 2026 批次 1：九佛堂组（辽西 120–118）
    'Archetheridium':        ('', 0.03, 'insect', 0, '哺乳类', 'analog'),  # 辽西九佛堂组；**哺乳类**，2026 年命名；正模 IVPP V34823 是基本完整的个体，九佛堂少见的完整哺乳骨架
    'Dongoconodon':          ('', 0.05, 'insect', 0, '哺乳类', 'analog'),  # 同上；**哺乳类（锥齿兽类）**，2026 年命名；正模 IMMNH-PV01700 缺失左前肢，尾椎扁宽
    'Norellraptor':          ('', 10, 'carn', 0, '兽脚类', 'clade'),  # 同上；**驰龙科**，2026 年命名；属名与种加词分别致敬 Mark Norell 与 Rinchen Barsbold，两位均于 2025 年去世
    # ── 2026 批次 1：莫里森组（美国西部 156–148）
    'Dystrophaeus':          ('', 12000, 'herb', 0, '蜥脚类', 'clade'),  # 美国犹他州莫里森组；**基干蜥脚类**，1877 年命名，有效性争议近 150 年；2026 年新标本（UMNH 24959，与正模同点无重合部位）支持其有效
    'Eilenodon':             ('', 2, 'omni', 0, '喙头蜥类', 'clade'),  # 同上；**楔齿蜥类**，1979 年命名；吻部粗壮、齿列特化，SVL 超 30 cm——莫里森组四种楔齿蜥中体型最大者
    # ── 2026 批次 1：恐龙公园 / 老人 / 地狱溪
    'Cryptarcus':            ('', 3000, 'herb', 0, '角龙类', 'clade'),  # 加拿大恐龙公园组；**开角龙亚科**，2026 年命名；正模 CMNFV 8800 是近乎完整的头骨，材料长期藏在开角龙属（Chasmosaurus）里
    'Tromerosaurus':         ('', 2000, 'carn', 0, '兽脚类', 'clade'),  # 加拿大老人组；**暴龙科**，2026 年命名；兼具蛇发女怪龙与惧龙特征，泪骨角相对孤立
    'Infernogallus':         ('', 30, 'omni', 0, '兽脚类', 'clade'),  # 美国地狱溪组；**鸟型兽脚类**，2026 年命名；正模 ROM VP 65050 含头骨与四肢，外形似鸟（属名即「地狱之鸡」）
    # ── 2026 批次 1：英国早白垩（韦塞克斯 130–125 / 威尔登 135–128）
    'Invictibellatrix':      ('', 500, 'carn', 0, '兽脚类', 'clade'),  # 英国威塞克斯组；**大盗龙类**，2026 年命名；仅部分颅后脑壳，是大盗龙类在劳亚大陆的早期记录之一
    'Calamosaurus':          ('', 10, 'omni', 0, '兽脚类', 'clade'),  # 英国怀特岛早白垩；**阿尔瓦雷斯龙类**，1889 年命名；2026 年重新厘定为阿尔瓦雷斯龙类，支持该类群早期已遍布各大洲
    'Paludohadros':          ('', 2000, 'herb', 1, '鸟脚类', 'clade'),  # 英国威尔登黏土组（Surrey 的 Smokejacks 矿坑）；**鸭嘴龙超科**，2026 年命名；正模 NHMUK PV R 16396 含颅骨与全身，威塞克斯组可能也有归入标本
    # ── 批次 6（C 层收尾）：欧洲—格陵兰—广西 4 组 ──────────────
    'Dornraptor':            ('', 300, 'carn', 0, '兽脚类', 'clade'),  # 英国 Charmouth Mudstone 组（辛涅缪尔）；**基干兽脚类**，2024 年命名；材料 160 年来一直被归为「Megalosaurus」
    'Iberospinus':           ('', 1500, 'pisc', 0, '兽脚类', 'clade'),  # 葡萄牙帕波塞科组（巴列姆）；**棘龙科**，2022 年命名；腰带与尾椎证明棘龙类的骨盆并不都像 Spinosaurus 那样极端后移
    'Cariocecus':            ('战神龙', 1000, 'herb', 1, '鸟脚类', 'clade'),  # 同上；**基干鸭嘴龙超科**，2025 年命名；上颌骨与颧骨完全愈合（鸟脚类中仅见），眶上骨低覆于眼上，葡萄牙首个禽龙类头骨
    'Issi':                  ('寒极龙', 500, 'herb', 1, '蜥脚类', 'clade'),  # 格陵兰詹姆斯地马尔姆罗斯克林特组（诺利）；**板龙类**，2021 年命名；格陵兰首个命名的恐龙，原被归为板龙
    'Caletodraco':           ('', 1000, 'carn', 0, '兽脚类', 'clade'),  # 法国诺曼底（森诺曼）；**阿贝力龙科**，2024 年命名；欧洲北部首个阿贝力龙科，暗示该科曾沿大西洋岸北扩
    'Erectopus':            ('', 500, 'carn', 0, '兽脚类', 'clade'),  # 法国—葡萄牙；**中棘龙科**，1882 年命名、1997 年修订；原本挂在 catalog 但性状表缺条目，从未出场
    'Pendraig':             ('', 2, 'carn', 0, '兽脚类', 'clade'),  # 英国南威尔士潘特伊夫农采石场裂隙；**腔骨龙超科**，2021 年命名；英国三叠纪首个确切兽脚类，标本曾被误放进鳄类抽屉
    # ── 批次 5：亚洛瓦奇组 86–84（塔吉克斯坦）
    'Kansaignathus':         ('', 25, 'carn', 0, '兽脚类', 'clade'),  # 塔吉克斯坦亚洛瓦奇组；**驰龙科**，2022 年命名；中亚首个确切驰龙科，仅下颌
    'Kulbeckia':             ('', 0.05, 'insect', 0, '哺乳类', 'analog'),  # 同上；**真兽类（Zalambdalestidae）**，1997 年命名；亚洲桑托期少见的真兽
    'Tadzhikosuchus':        ('', 200, 'carn', 0, '鳄形类', 'clade'),  # 同上；**鳄形类**，1980 年命名；前颌齿粗大
    # ── 批次 5：巴拉班赛组 166–162（吉尔吉斯）
    'Alpkarakush':           ('', 1500, 'carn', 0, '兽脚类', 'clade'),  # 吉尔吉斯巴拉班赛组；**中棘龙科**，2025 年命名；中亚首个大型中棘龙科，眶后有独特角突
    'Changetisaurus':        ('', 0.3, 'insect', 0, '有鳞类', 'analog'),  # 同上；**鳞龙类**，1985 年命名；中亚中侏罗少见的蜥蜴
    'Ferganasaurus':         ('', 8000, 'herb', 0, '蜥脚类', 'clade'),  # 同上；**蜥脚类**（新蜥脚类），2003 年命名；费尔干纳盆地唯一的蜥脚类
    'Ferganobatrachus':      ('', 1, 'carn', 0, '两栖类', 'clade'),  # 同上；**离片椎类**（短头鲵科），1990 年命名；中亚离片椎类的最晚记录之一
    'Ferganocephale':        ('', 10, 'herb', 0, '鸟臀类', 'clade'),  # 同上；**鸟臀类**（肿头龙形类？），2005 年命名；仅牙齿，无齿缘
    'Ferganodon':            ('', 0.1, 'insect', 0, '哺乳类', 'analog'),  # 同上；**哺乳类（Klameliidae）**，2006 年命名；与准噶尔 Klamelia 近缘
    'Kokartus':              ('', 0.3, 'carn', 0, '两栖类', 'clade'),  # 同上；**有尾两栖类（卡拉龙科）**，2000 年命名；保存有鳃骨
    'Peipehsuchus':          ('', 300, 'pisc', 0, '鳄形类', 'clade'),  # 同上；**鳄形类**（真鳄类），1948 年命名；长吻，鱼食
    'Tashkumyrodon':         ('', 0.05, 'insect', 0, '哺乳类', 'analog'),  # 同上；**柱齿兽类**，2004 年命名；PBDB 误标为硬骨鱼
    'Toxocheloides':         ('', 5, 'omni', 0, '龟类', 'analog'),  # 同上；**龟类**，1999 年命名；甲壳薄
    # ── 批次 5：乌拉素海组 94–90（内蒙古）
    'Sinocephale':           ('', 200, 'herb', 0, '肿头龙类', 'clade'),  # 内蒙古乌拉素海组；**肿头龙科**，2021 年命名；原名 Troodon bexelli，中国首个有效肿头龙
    # ── 批次 5：阿苏组 113–100（巴西）
    'Tiamat':                ('', 15000, 'herb', 0, '蜥脚类', 'clade'),  # 巴西波蒂瓜尔盆地阿苏组；**泰坦巨龙类**，2024 年命名；南美东北部首个泰坦巨龙类
    # ── 批次 5：库塞尔组 84–72（埃及）
    'Igai':                  ('', 10000, 'herb', 0, '蜥脚类', 'clade'),  # 埃及库塞尔组；**盐龙类**，2023 年命名；埃及唯一的坎潘蜥脚类，与摩洛哥 Phosphatotitan 不同支
    'Mansourasaurus':        ('', 5000, 'herb', 0, '蜥脚类', 'clade'),  # 同上；**泰坦巨龙类**（真泰坦巨龙类），2018 年命名；证明非洲晚白垩蜥脚类与欧亚有联系
    'Wahasuchus':            ('', 300, 'carn', 0, '鳄形类', 'clade'),  # 同上；**鳄形类**（？副短吻鳄科），2023 年命名；陆生鳄形类
    'Khargachelys':          ('', 20, 'omni', 0, '龟类', 'analog'),  # 同上；**博特龟科**（侧颈龟），2023 年命名；埃及首个坎潘侧颈龟
    # ── 批次 5：奥勒德阿卜杜恩 70–66（摩洛哥）
    'Ajnabia':               ('', 250, 'herb', 1, '鸟脚类', 'clade'),  # 摩洛哥磷酸盐（Couche III）；**赖氏龙亚科艾瑞龙族**，2020 年命名；非洲首个赖氏龙亚科，暗示跨海扩散
    'Minqaria':              ('', 500, 'herb', 1, '鸟脚类', 'clade'),  # 同上；**艾瑞龙族**，2024 年命名；与 Ajnabia 同层第二种
    'Taleta':                ('', 300, 'herb', 1, '鸟脚类', 'clade'),  # 同上（上 Couche III）；**艾瑞龙族**，2025 年命名；齿大而齿数少，当地第三种鸭嘴龙
    'Chenanisaurus':         ('', 1000, 'carn', 0, '兽脚类', 'clade'),  # 同上；**阿贝力龙科**，2017 年命名；非洲最晚的阿贝力龙科之一
    'Phosphatotitan':        ('', 4000, 'herb', 0, '蜥脚类', 'clade'),  # 同上（下 Couche III）；**阿根廷龙科**，2026 年命名；与南美 Patagotitan 近缘，体重仅其 6%，岛屿侏儒化候选
    'Phosphatodraco':        ('', 100, 'carn', 0, '翼龙类', 'clade'),  # 同上；**神龙翼龙科**，2003 年命名；摩洛哥首个命名的翼龙
    'Tethydraco':            ('', 40, 'carn', 0, '翼龙类', 'clade'),  # 同上；**无齿翼龙科**，2018 年命名；与夜翼龙科五种同层
    'Barbaridactylus':       ('', 30, 'carn', 0, '翼龙类', 'clade'),  # 同上；**夜翼龙科**，2018 年命名；该科体型最大者
    'Alcione':               ('', 20, 'carn', 0, '翼龙类', 'clade'),  # 同上；**夜翼龙科**，2018 年命名；体型最小，翼展不足 2 m
    'Simurghia':             ('', 25, 'carn', 0, '翼龙类', 'clade'),  # 同上；**夜翼龙科**，2018 年命名；与 Alcione 同层不同属
    'Pachyvaranus':          ('', 30, 'carn', 0, '有鳞类', 'clade'),  # 同上；**巨蜥类**（Pachyvaranidae），2011 年命名；椎体异常粗壮，半水生
    # ── 批次 5：圣玛丽亚组（挂靠）
    'Amanasaurus':           ('', 20, 'herb', 0, '蜥脚形类', 'clade'),  # 巴西南部圣玛丽亚组；**蜥脚形类**（非蜥脚类），2022 年命名；体型仅 1 m，早期蜥脚形类的体型分化
    # ── 批次 4：北美 5 组 + 老人组 + 南非柯克伍德组 ──────────────────
    # 老人组 79–77
    'Albertadromeus':        ('', 15, 'herb', 0, '鸟脚类', 'clade'),  # 加拿大老人组（Belly River 群）；**棱齿龙类**，2013 年命名；胫骨比股骨长，善奔跑
    'Coronosaurus':          ('', 2000, 'herb', 0, '角龙类', 'clade'),  # 老人组上部；**尖角龙亚科**，2012 年命名（原 Centrosaurus brinkmani）；鼻角短、顶骨缘饰呈冠状
    'Gremlin':               ('', 200, 'herb', 0, '角龙类', 'clade'),  # 老人组；**尖角龙亚科**，2024 年命名；仅一块顶骨，但缘饰形态可定属，体型小
    'Plesiolophus':          ('', 2500, 'herb', 1, '鸟脚类', 'clade'),  # 老人组（Warner 附近）；**赖氏龙亚科副栉龙族**，2026 年命名；比 Parasaurolophus 原始，是北美副栉龙族的最基干成员
    'Spinops':               ('', 2000, 'herb', 0, '角龙类', 'clade'),  # 老人组；**尖角龙亚科**，2011 年命名；标本 1916 年采到、搁置近百年才描述
    'Wendiceratops':         ('', 1500, 'herb', 0, '角龙类', 'clade'),  # 老人组上部（Pinhorn 省立公园）；**尖角龙亚科**，2015 年命名；鼻部前弯的角是该类群最早出现之一
    # 刘易斯维尔组 96–94（appl）
    'Ampelognathus':         ('', 10, 'herb', 0, '鸟脚类', 'clade'),  # 德州刘易斯维尔组；**基干鸟脚类**，2023 年命名；阿巴拉契亚陆块首个明确的小型鸟脚类
    'Protohadros':           ('', 2500, 'herb', 1, '鸟脚类', 'clade'),  # 德州刘易斯维尔组；**鸭嘴龙形类**（非鸭嘴龙科），1998 年命名；头骨前倾，取食姿态低
    'Deltasuchus':           ('', 300, 'carn', 0, '鳄形类', 'clade'),  # 德州刘易斯维尔组；**帕卢克鳄科**，2017 年命名；陆生鳄形类，与恐龙同层
    'Scolomastax':           ('', 100, 'omni', 0, '鳄形类', 'clade'),  # 德州刘易斯维尔组；**副短吻鳄科**，2019 年命名；异型齿，后牙磨蚀提示硬食/杂食
    'Woodbinesuchus':        ('', 500, 'pisc', 0, '鳄形类', 'clade'),  # 德州 Woodbine 群上部；**磷鳄科**，1998 年命名；淡水长吻鳄
    'Flexomornis':           ('', 0.2, 'insect', 0, '鸟类', 'analog'),  # 德州刘易斯维尔组；**鸟纲**（反鸟/今鸟基干），2009 年命名；仅几块肢骨，阿巴拉契亚块最早鸟类之一
    'Gehennachelys':         ('', 5, 'omni', 0, '龟类', 'analog'),  # 德州刘易斯维尔组；**贝恩龟科**，2019 年命名；甲壳有独特的中腹突
    'Pleurochayah':          ('', 20, 'omni', 0, '龟类', 'analog'),  # 德州刘易斯维尔组；**博特龟科**，2021 年命名；阿巴拉契亚块首个侧颈龟
    # 其余北美 / 南非
    'Rativates':             ('', 50, 'omni', 0, '兽脚类', 'clade'),  # 加拿大恐龙公园组下部；**似鸟龙科**，2016 年命名；原归似鸵龙，体型仅其一半
    'Nevadadromeus':         ('', 10, 'herb', 0, '鸟脚类', 'clade'),  # 内华达柳树塘组；**棱齿龙类**，2022 年命名；内华达首个命名恐龙，股骨第四转子缺失
    'Sierraceratops':        ('', 4000, 'herb', 0, '角龙类', 'clade'),  # 新墨西哥霍尔湖组（73.5–72.5，取整到网格）；**开角龙亚科**，2022 年命名；与 Kirtland 动物群不同支
    'Labocania':             ('', 1500, 'carn', 0, '兽脚类', 'clade'),  # 墨西哥下加州拉博卡纳罗哈组；**暴龙超科**，1974 年命名；材料破碎，归属长期不定
    'Alexornis':             ('', 0.1, 'insect', 0, '鸟类', 'analog'),  # 下加州拉博卡纳罗哈组；**鸟纲**，1976 年命名；北美最早命名的中生代鸟类之一
    'Bravoceratops':         ('', 4000, 'herb', 0, '角龙类', 'clade'),  # 德州哈维利纳组；**开角龙亚科**，2013 年命名；额角几乎不发育，靠顶骨缘饰展示
    'Wellnhopterus':         ('', 150, 'carn', 0, '翼龙类', 'clade'),  # 德州哈维利纳组；**神龙翼龙科**，2021 年命名（原「Javelina azhdarchid」）；吻部粗短，与该科其余长吻成员不同
    'Iyuku':                 ('', 50, 'herb', 0, '鸟脚类', 'clade'),  # 南非柯克伍德组（Uitenhage 群）；**鸟脚类**，2022 年命名；含多具幼体，是罕见的育幼群
    'Nqwebasaurus':          ('', 2, 'carn', 0, '兽脚类', 'clade'),  # 同上；**基干虚骨龙类**，2000 年命名；非洲最早的虚骨龙类之一，前颌齿少而粗
    'Paranthodon':           ('', 1000, 'herb', 0, '剑龙类', 'clade'),  # 同上；**剑龙科**，1929 年命名；非洲唯一有效的剑龙类，材料为上颌与齿
}

# ── 科级/类群级节点的真实存续期（ma = [最早, 最晚]，lo 大=古老）────────
# 科级名字（conf='clade'）在生物群目录里常挂在「生物地理分区 / 扩散史」这类
# 宽泛条目上（如 bg_realm_dino_laurasia ma=[130,66]），那 64 Myr 是**类群
# 层面的长期演化线**，不是「暴龙科这个科」的存续期。若不修正，暴龙科会
# 在 130 Ma 就出现——那时连它的祖先都还没分化。
# 这里给每个科/类群标**研究估算的真实存续期**，guild.py 在算时间锚点时，
# 科级名字用它替代生物群条目自己的宽区间。
CLADE_RANGE = {
    # ── 兽脚类各科 ────────────────────────────────────────────
    'Tyrannosauridae':        [84, 66],    # 暴龙科：坎潘—马斯特里赫特
    'Spinosauridae':          [140, 93],   # 棘龙科：早白垩—塞诺曼末（棘龙 100–93）
    'Carcharodontosauridae':  [145, 90],   # 鲨齿龙科：晚侏罗末—土伦
    'Abelisauridae':          [170, 66],   # 阿贝力龙科：中侏罗—马斯特里赫特
    'Theropoda':              [231, 66],   # 兽脚类：晚三叠—K-Pg（亚目，本来就这么长）
    # ── 鸟臀类 / 植食各科 ─────────────────────────────────────
    'Ceratopsidae':           [83, 66],    # 角龙科：坎潘—马斯特里赫特
    'Hadrosauridae':          [86, 66],    # 鸭嘴龙科：桑顿—马斯特里赫特
    'Ankylosauridae':         [100, 66],   # 甲龙科：阿尔布—马斯特里赫特
    'Ornithischia':           [233, 66],   # 鸟臀类：晚三叠—K-Pg（亚目）
    # ── 蜥脚类 ────────────────────────────────────────────────
    'Sauropoda':              [201, 66],   # 蜥脚类：早侏罗—K-Pg（亚目）
    'Titanosauria':           [145, 66],   # 泰坦巨龙类：晚侏罗—K-Pg
    'Saltasauridae':          [80, 66],    # 萨尔塔龙科：坎潘—马斯特里赫特
    'Lithostrotia':           [120, 66],   # 石树龙类：早白垩—K-Pg
    # ── 其他 ──────────────────────────────────────────────────
    'Multituberculata':       [166, 34],   # 多瘤齿兽：中侏罗—渐新世（本游戏到 66 截断）
    'Pterosauria':            [228, 66],   # 翼龙类：晚三叠—K-Pg
}

# ── 类群级占位符 → 它命名的演化支里的具体属（用于同区去重）──────────
# 类群级占位符（conf='clade' 且名字是裸科/目/类群名，如 Abelisauridae、
# Theropoda）的语义是「化石记录只到这一级，不给属」。它和它命名的演化支
# 里的具体属是**同一个生物**，不该在同一区同时进场——否则一个生态位被
# 两个几乎相同的东西占着，物种池的多样性名额被白占，竞争重叠也被虚高。
#
# 压制规则（见 guild.assemble_frame）：同区已有某占位符的成员属时，删掉
# 那个占位符；占位符只在「该区一个成员属都没有」时保留（化石真的只到科级）。
#
# 映射凭系统发生，只列库内确实存在的属。总类群占位符（Theropoda /
# Ornithischia / Sauropoda / Pterosauria）覆盖太宽，用一个 clade 前缀即可
# 表达，但为了可读仍显式列出关键成员；漏掉的属不会误删——只会让那个
# 占位符在「有漏网成员属」的区里多待一阵，属于保守行为。
PLACEHOLDER_MEMBERS = {
    # 兽脚类各科
    'Abelisauridae':          ['Rajasaurus', 'Carnotaurus', 'Majungasaurus', 'Abelisaurus'],
    'Tyrannosauridae':        ['Tyrannosaurus', 'Tarbosaurus', 'Daspletosaurus',
                               'Albertosaurus', 'Gorgosaurus', 'Zhuchengtyrannus',
                               'Qianzhousaurus', 'Alectrosaurus', 'Alioramus'],
    'Carcharodontosauridae':  ['Carcharodontosaurus', 'Giganotosaurus', 'Acrocanthosaurus'],
    'Spinosauridae':          ['Spinosaurus', 'Baryonyx', 'Suchomimus', 'Siamosaurus'],
    # 鸟臀类 / 植食各科
    'Hadrosauridae':          ['Edmontosaurus', 'Parasaurolophus', 'Corythosaurus',
                               'Saurolophus', 'Maiasaura', 'Mandschurosaurus'],
    'Ceratopsidae':           ['Triceratops', 'Centrosaurus', 'Styracosaurus',
                               'Pachyrhinosaurus', 'Protoceratops'],
    'Ankylosauridae':         ['Ankylosaurus', 'Euoplocephalus', 'Saichania',
                               'Pinacosaurus', 'Talarurus'],
    # 蜥脚类（总类群与类群级）
    'Sauropoda':              ['Diplodocus', 'Apatosaurus', 'Camarasaurus',
                               'Brachiosaurus', 'Mamenchisaurus', 'Omeisaurus'],
    'Titanosauria':           ['Saltasaurus', 'Rapetosaurus', 'Isisaurus',
                               'Phuwiangosaurus', 'Alamosaurus', 'Nemegtosaurus'],
    'Saltasauridae':          ['Saltasaurus', 'Rapetosaurus', 'Nemegtosaurus'],
    'Lithostrotia':           ['Saltasaurus', 'Rapetosaurus', 'Isisaurus',
                               'Phuwiangosaurus', 'Alamosaurus'],
    # 哺乳形类 / 翼龙 / 其他
    'Volaticotheria':         ['Volaticotherium'],
    'Multituberculata':       ['Kryptobaatar', 'Deltatheridium'],
    'Pterosauria':            ['Pterodactylus', 'Rhamphorhynchus', 'Dsungaripterus',
                               'Quetzalcoatlus', 'Hatzegopteryx', 'Anurognathus'],
    # 总类群（覆盖太宽，列代表成员；漏网不误删）
    'Theropoda':              ['Allosaurus', 'Ceratosaurus', 'Dilophosaurus',
                               'Coelophysis', 'Herrerasaurus', 'Shidaisaurus',
                               'Gasosaurus', 'Fukuiraptor', 'Sinraptor', 'Yutyrannus'],
    'Ornithischia':           ['Hypsilophodon', 'Iguanodon', 'Dryosaurus',
                               'Lesothosaurus', 'Stegosaurus', 'Ankylosaurus'],
}

# ── 非属级条目（类群占位符 / 遗迹）────────────────────────────────
# `guild.is_attested()` 要把「本区挖到的属」托底到最小可维持密度：一个属能
# 留下化石，说明当年种群足够大。但类群级占位符不是属——它的语义是「化石
# 只到科级」，密度该由模型算，算不出来就是没有，不能托底。
#
# **判据必须显式列，不能拿 TRAITS 的 `conf` 字段代替**（2026-11-15 修）：
# `conf` 记的是**体重估计的可靠度**（species/clade/analog），跟「化石鉴定到
# 哪一级」是两件事。旧写法 `conf != 'clade'` 把两者混为一谈，结果是
# 183 个「体重按科均值外推」的真属失去了托底（Hoplochelys 因此一帧不进），
# 而 'theropod tracks' 这种 conf='analog' 的遗迹反而拿到了托底。
NON_GENUS = frozenset(
    list(PLACEHOLDER_MEMBERS) + list(CLADE_RANGE) + [
        'titanosaurs', 'pterosaurs',
        'Kota ornithischian', 'Kota thyreophoran',
        'Caudipteryx-like oviraptorosaurs',
        'theropod tracks', 'ornithopod tracks', 'sauropod tracks',
    ])


def is_genus_entry(name):
    """该名字是不是一个属（而不是类群占位符/遗迹）。"""
    return name.strip() not in NON_GENUS

# ── 特殊生态位 ────────────────────────────────────────────────
# 物种除「体重档 + 食性」外，还可能有超越这两轴的生存方式。这些生态位
# 在竞争与灭绝模型里要单独识别，否则一只 20 kg 的穴居掘奔龙和一只
# 20 kg 的地面食虫者会被当成完全相同的竞争者——事实上前者挖洞躲捕食，
# 后者只能靠跑。标记只在「有直接证据或强类群推断」时才写，不猜。
#
# 取值（可叠加，存 set）：
#   burrow    穴居 / 挖洞（Oryctodromeus 洞穴、Shuvuuia 掘土前肢、哺乳类）
#   aquatic   水生 / 半水生（鱼、鳄形类、Steropodon、棘龙类半水生）
#   arboreal  树栖 / 攀爬（小盗龙、擅攀鸟龙、早期灵长形类）
#   volant    空中飞行 / 滑翔（翼龙、鸟类、翔兽、擅攀鸟龙）
#   nocturnal 夜行（Shuvuuia 听泡＋巩膜环证据、部分哺乳形类）
# ── 数值（v2026-11）──────────────────────────────────────────────
# 上面那套二元标签已被**数值**取代：`tools/econiche_num.py` 给每个物种五条
# 0–1 的轴（aqua/arbor/burrow/volant/noct），口径与进化树 v2.53 的三条轴
# 完全一致（半水生 +0.35、长吻锥齿 +0.08、背脊 +0.05 → 棘龙 0.48）。
# `ECONICHE` 现在是从数值**还原**出来的标签集合，不再手写——手写会漂：
# 树上算出棘龙 0.48，物种库里却只剩一个布尔值，模型看不见 0.48 和 0.95 的差别。
try:
    import econiche_num as EN
except ImportError:      # 从仓库根目录直接 import 时 tools/ 不在 sys.path 上
    import os as _os
    import sys as _sys
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    import econiche_num as EN
ECONICHE = {k: EN.tags(k) for k in EN.NUM if EN.tags(k)}
# ── 三叠纪宽额鲵类与半水生的植龙 ────────────────────────────────
# 宽额鲵类是底栖伏击型两栖类，扁平大头、侧线感受水流，几乎不离水；
# Mystriosuchus 的吻部极细长、四肢短，是植龙类里最水生的一支。
ECONICHE.update({
    'Austrotriconodon': {'burrow'},
    'Condorodon':       {'burrow'},
    'Torukjara':        {'volant', 'arboreal'},
    'Kariridraco':      {'volant'},
    'Cratoavis':        {'volant', 'arboreal'},
    'Antarcticavis':    {'volant', 'aquatic'},
    'Yatenavis':        {'volant'},
    'Bonapartemys':     {'aquatic'},
    'Linderochelys':    {'aquatic'},
    'Aymberedactylus':  {'volant'},
    'Tijubina':         {'arboreal'},
    'Calanguban':       {'arboreal'},
    'Brasiliguana':     {'arboreal'},
    'Keresdrakon':      {'volant'},
    'Proterochampsa':   {'aquatic'},
    'Patagoniaemys':    {'aquatic'},
    'Cambaremys':       {'aquatic'},
    'Irritator':        {'aquatic'},   # 水边伏击型鱼食者
    'Itasuchus':        {'aquatic'},
    'Pepesuchus':       {'aquatic'},
    'Baurubatrachus':   {'aquatic'},
    'Uberabatrachus':   {'aquatic'},
    'Yungavolucris':    {'volant', 'arboreal'},
    'Lectavis':         {'volant'},
    'Martinavis':       {'volant'},
    'Alamitornis':      {'volant'},
    'Argentoconodon':   {'arboreal'},   # 股骨形态与翔兽一致，可能滑翔
    'Cronopio':         {'nocturnal'},
    'Araripemys':        {'aquatic'},
    'Calvarichelys':     {'aquatic'},
    'Notopolytheles':    {'burrow', 'nocturnal'},
    'Susisuchus':        {'aquatic'},
    'Alamitosphenos':    {'burrow'},
    'Amargasuchus':      {'aquatic'},
    'Bondesius':         {'burrow', 'nocturnal'},
    'Casamiquelia':      {'burrow', 'nocturnal'},
    'Groebertherium':    {'burrow', 'nocturnal'},
    'Iaremys':           {'aquatic'},
    'Kaikaifilusaurus':  {'burrow'},
    'Kawasphenodon':     {'burrow'},
    'Lamarqueavis':      {'volant'},
    'Leonardus':         {'burrow', 'nocturnal'},
    'Paraungulatum':     {'burrow'},
    'Rougiertherium':    {'burrow', 'nocturnal'},
    'Trapalcochelys':    {'aquatic'},
    'Amabilis':        {'aquatic'},
    'Bakiribu':        {'volant'},
    'Epoidesuchus':    {'aquatic'},
    'Galgadraco':      {'volant'},
    'Ibirasuchus':     {'aquatic'},
    'Kookne':          {'aquatic', 'volant'},
    'Navaornis':       {'arboreal', 'volant'},
    'Tametara':        {'burrow', 'nocturnal'},
    # ── 南美第七批：飞行 / 水生 / 穴居 ──────────────────────
    'Araripedactylus':   {'volant'},
    'Argentinadraco':    {'volant'},
    'Argentodites':      {'burrow', 'nocturnal'},
    'Asfaltomylos':      {'burrow', 'nocturnal'},
    'Avitabatrachus':    {'aquatic'},
    'Barbosania':        {'volant'},
    'Chubutemys':        {'aquatic'},
    'Elbretornis':       {'arboreal', 'volant'},
    'Gueragama':         {'arboreal'},
    'Ludodactylus':      {'volant'},
    'Melkamter':         {'volant'},
    'Noterpeton':        {'aquatic'},
    'Palaeochersis':     {'aquatic'},
    'Peiropemys':        {'aquatic'},
    'Pricemys':          {'aquatic'},
    'Pristiguana':       {'arboreal'},
    'Pseudochampsa':     {'aquatic'},
    'Saltenia':          {'aquatic'},
    'Sphenocondor':      {'burrow'},
    'Yeutherium':        {'burrow'},
    # ── 南美第三批：飞行 / 水生 ───────────────────────────────
    'Cearadactylus':    {'volant'},
    'Brasileodactylus': {'volant'},
    'Unwindia':         {'volant'},
    'Maaradactylus':    {'volant'},
    'Faxinalipterus':   {'volant'},
    'Notobatrachus':    {'aquatic'},
    'Prochelidella':    {'aquatic'},
    'Yaminuechelys':    {'aquatic'},
    'Madtsoia':         {'burrow'},
    # ── 南美第二批：飞行与穴居 ────────────────────────────────
    'Allkaruen':        {'volant'},
    'Santanadactylus':  {'volant'},
    'Tupandactylus':    {'volant', 'arboreal'},
    'Thalassodromeus':  {'volant'},
    'Caiuajara':        {'volant', 'arboreal'},
    'Aerotitan':        {'volant'},
    'Neuquenornis':     {'volant'},
    'Enantiornis':      {'volant'},
    'Soroavisaurus':    {'volant'},
    'Limenavis':        {'volant'},
    'Dinilysia':        {'burrow', 'nocturnal'},
    'Najash':           {'burrow'},
    'Vancleavea':      {'aquatic'},
    'Machaeroprosopus':{'aquatic'},
    'Koolasuchus':     {'aquatic'},
    'Chinlestegophis': {'aquatic', 'burrow'},   # 干群无足类，水边钻穴
    'Cyclotosaurus':   {'aquatic'},
    'Plagiosaurus':    {'aquatic'},
    'Metoposaurus':   {'aquatic'},
    'Mystriosuchus':  {'aquatic'},
})
# 钦利组补的伪鳄类主龙不在进化树里，手动补生态位标签：
#   植龙类（Smilosuchus 等）与现生鳄同生态位——半水生，潜伏水边伏击。
ECONICHE.setdefault('Smilosuchus', {'aquatic'})
ECONICHE.setdefault('Phytosaurus', {'aquatic'})
ECONICHE.setdefault('Anaschisma', {'aquatic'})

# 大洋洲：鳄与单孔类的生态位按现生同类推定（2026-11-15）
for _n, _t in (('Confractosuchus', {'aquatic'}), ('Ferrodraco', {'volant'}),
               ('Kryoryctes', {'burrow', 'nocturnal'}), ('Bishops', {'nocturnal'}),
               ('Sundrius', {'nocturnal'}), ('Kollikodon', {'nocturnal'}),
               ('Stirtodon', {'nocturnal'}),
               ('Ausktribosphenos', {'nocturnal'}), ('Corriebaatar', {'nocturnal'}),
               ('Kryoparvus', {'nocturnal'}), ('Teinolophos', {'nocturnal'})):
    ECONICHE.setdefault(_n, _t)
ECONICHE.setdefault('Albanerpeton', {'burrow'})
ECONICHE.setdefault('Scotiophryne', {'aquatic'})
ECONICHE.setdefault('Ostrombatrachos', {'aquatic'})
ECONICHE.setdefault('Paracimexomys', {'nocturnal'})
ECONICHE.setdefault('Bryceomys', {'nocturnal'})

# 摩洛哥克萨尔梅特利利（145–141）。全部为筛洗微体，生态位只能按现生同类推定：
# 哺乳形类一律夜行（牙齿显微磨痕与现生食虫类一致，且当时以恐龙为主的昼间
# 捕食压力如此推断）；两栖与穴居蜥为掘土；蛙类贴水。
for _n in ('Afriquiamus', 'Atlasodon', 'Denisodon', 'Donodon', 'Dyskritodon',
           'Hahnodon', 'Hypomylos', 'Ichthyoconodon', 'Microderson', 'Minimus',
           'Peramus', 'Thereuodon', 'Tribotherium'):
    ECONICHE.setdefault(_n, {'nocturnal'})
ECONICHE.setdefault('Tarratosaurus', {'burrow'})
ECONICHE.setdefault('Anoualerpeton', {'burrow'})
ECONICHE.setdefault('Rubricacaecilia', {'burrow'})
ECONICHE.setdefault('Aygroua', {'aquatic'})

# 美国兰斯组补遗（72–66）。生态位按现生同类推定：
# 多瘤齿兽与食虫兽夜行；龟与蛙贴水；鸻形目与 Lonchodytes 能飞；
# Potamornis 是黄昏鸟类，潜水；Pariguana 是鬣蜥，树栖。
for _n in ('Altacreodus', 'Camptomus', 'Hatcheritherium', 'Neoplagiaulax',
           'Parikimys', 'Paressonodon', 'Telacodon'):
    ECONICHE.setdefault(_n, {'nocturnal'})
for _n in ('Cedrobaena', 'Emarginachelys', 'Osteopygis', 'Plastomenus',
           'Eopelobates', 'Palaeobatrachus', 'Paradiscoglossus', 'Piceoerpeton',
           'Potamornis'):
    ECONICHE.setdefault(_n, {'aquatic'})
for _n in ('Graculavus', 'Lonchodytes'):
    ECONICHE.setdefault(_n, {'volant'})
ECONICHE.setdefault('Pariguana', {'arboreal'})

# 加拿大斯科拉德组补遗：鳄与鳄龟类水生，哺乳夜行。
for _n in ('Albertosuchus', 'Protochelydra'):
    ECONICHE.setdefault(_n, {'aquatic'})
for _n in ('Alostera', 'Ambilestes', 'Schowalteria', 'Scollardius'):
    ECONICHE.setdefault(_n, {'nocturnal'})

# 美国地狱溪组补遗：龟与蝾螈与短吻鳄贴水；旗盘翼龙与两种鸟能飞；哺乳夜行。
for _n in ('Gamerabaena', 'Palatobaena', 'Peckemys', 'Saxochelys', 'Tullochelys',
           'Paranecturus', 'Proamphiuma', 'Protocaiman'):
    ECONICHE.setdefault(_n, {'aquatic'})
for _n in ('Infernodrakon', 'Avisaurus', 'Wakinyantanka'):
    ECONICHE.setdefault(_n, {'volant'})
for _n in ('Baioconodon', 'Mimatuta', 'Oxyprimus', 'Paleoungulatum', 'Procerberus',
           'Stygimys', 'Thlaeodon', 'Thylacodon', 'Valenopsalis'):
    ECONICHE.setdefault(_n, {'nocturnal'})
ECONICHE.setdefault('Glyptops', {'aquatic'})
ECONICHE.setdefault('Fona', {'burrow'})
ECONICHE.setdefault('Dakotasuchus', {'aquatic'})
ECONICHE.setdefault('Cifelliodon', {'nocturnal'})
ECONICHE.setdefault('Aenigmadelphys', {'nocturnal'})
ECONICHE.setdefault('Varalphadon', {'nocturnal'})
ECONICHE.setdefault('Arvinachelys', {'aquatic'})
ECONICHE.setdefault('Lutemys', {'aquatic'})
ECONICHE.setdefault('Albertochampsa', {'aquatic'})

# 非洲第三辑：埃奇卡组（2026-11-15）
#   Fortignathus 是长吻鳄形类（野猪鳄科/伊塔鳄科的半水生支），标 aquatic；
#   Rugops 是陆生兽脚类，不标。
ECONICHE.setdefault('Fortignathus', {'aquatic'})

# 非洲第四辑：巴哈里亚组（2026-11-15）
#   Stomatosuchus 是无齿、鹈鹕式喉囊的滤食性鳄形类；Aegyptosuchus 吻宽扁、眼位靠上 → 半水生。
ECONICHE.setdefault('Stomatosuchus', {'aquatic'})
ECONICHE.setdefault('Aegyptosuchus', {'aquatic'})

# 非洲第五辑：埃尔哈兹组（2026-11-15）
#   Stolokrosuchus 是细长吻的半水生鳄形类；三种龟都是淡水侧颈龟。
#   Anatosuchus 吻宽扁但肢体比例偏陆生（诺托鳄类的常态），不标水生。
ECONICHE.setdefault('Stolokrosuchus', {'aquatic'})
for _n in ('Francemys', 'Taquetochelys', 'Teneremys'):
    ECONICHE.setdefault(_n, {'aquatic'})
# 非洲第六辑：坦达古鲁组（2026-11-15）
#   Tendaguripterus 是翼龙；三种哺乳类都是夜行小型类群（现生同类推断）。
ECONICHE.setdefault('Tendaguripterus', {'volant'})
for _n in ('Brancatherulum', 'Tendagurodon', 'Tendagurutherium'):
    ECONICHE.setdefault(_n, {'nocturnal'})
# 非洲第七辑：加卢拉组与瓦迪米尔克组（2026-11-15）
#   Kababisha 是海牛螈科蝾螈（淡水）；两种蛇不标水生。
ECONICHE.setdefault('Kababisha', {'aquatic'})
# 亚洲开篇：下沙溪庙组（2026-11-15）
#   Sinobrachyops 是宽扁头的离片椎类（水生伏击）；Sunosuchus 是半水生角鳞鳄；
#   四种龟都是淡水类群；Angustinaripterus 是翼龙。
ECONICHE.setdefault('Sinobrachyops', {'aquatic'})
ECONICHE.setdefault('Sunosuchus', {'aquatic'})
ECONICHE.setdefault('Angustinaripterus', {'volant'})
for _n in ('Bashuchelys', 'Protoxinjiangchelys', 'Sichuanchelys'):
    ECONICHE.setdefault(_n, {'aquatic'})
# 亚洲第二辑：上沙溪庙组（2026-11-15）
#   西蜀鳄与四川鳄都是半水生伏击型；四种龟均为淡水类群；蜀兽是小型食虫哺乳形类。
ECONICHE.setdefault('Hsisosuchus', {'aquatic'})
ECONICHE.setdefault('Sichuanosuchus', {'aquatic'})
for _n in ('Chengyuchelys', 'Hongkongochelys', 'Tienfuchelys', 'Sinaspideretes'):
    ECONICHE.setdefault(_n, {'aquatic'})
# 亚洲第四辑：义县组鸟类（2026-11-16）
#   全部是飞行鸟类；Dalingheornis / Liaoningornis / Zhongornis 等有攀爬或栖息适应，另标 arboreal。
ECONICHE.setdefault('Dalingheornis', {'volant', 'arboreal'})
ECONICHE.setdefault('Liaoningornis', {'volant', 'arboreal'})
ECONICHE.setdefault('Zhongornis', {'volant', 'arboreal'})
# 亚洲第五辑：义县组哺乳类与翼龙（2026-11-16）
#   哺乳类：除 Repenomamus 式的捕食者外都是小型食虫类，标 burrow/nocturnal；
#   翼龙全部 volant，梳颌翼龙科多为滤食/鱼食；树翼龙是夜行食虫的无尾颌翼龙。
for _n in ('Acristatherium', 'Ambolestes', 'Anebodon', 'Chaoyangodens', 'Juchilestes',
           'Maotherium', 'Meemannodon', 'Ningchengodon', 'Sinobaatar'):
    ECONICHE.setdefault(_n, {'burrow', 'nocturnal'})
ECONICHE.setdefault('Dendrorhynchoides', {'volant', 'nocturnal'})
# 亚洲第八辑：九佛堂组非鸟脊椎（2026-11-16）
#   翼龙全部 volant（黄昏翼龙另标 arboreal）；三种龟、辽西龙（离龙）与辽尖齿兽（半水生）标 aquatic。
for _n in ('Chaoyangopterus', 'Eoazhdarcho', 'Forfexopterus', 'Guidraco', 'Hongshanopterus',
           'Ikrandraco', 'Jidapterus', 'Liaoningopterus', 'Liaoxipterus', 'Linlongopterus',
           'Shenzhoupterus'):
    ECONICHE.setdefault(_n, {'volant'})
ECONICHE.setdefault('Vesperopterylus', {'volant', 'arboreal'})
for _n in ('Jeholochelys', 'Liaochelys', 'Perochelys', 'Liaoxisaurus', 'Liaoconodon'):
    ECONICHE.setdefault(_n, {'aquatic'})
# 亚洲第十辑：九佛堂组今鸟型类与收尾（2026-11-16）
#   今鸟型类中 Schizooura / Zhongjianornis / Chaoyangia 是地面觅食的无齿类，标 ground；
#   Gansus / Shuilingornis 半水生；Kompsornis / Neimengornis 是长尾树栖型。
for _n in ('Juehuaornis', 'Chaoyangia', 'Iteravis', 'Jianchangornis', 'Mengciusornis',
           'Parahongshanornis', 'Piscivoravis', 'Schizooura', 'Shuilingornis',
           'Similiyanornis', 'Songlingornis', 'Yixianornis', 'Gansus', 'Kunpengornis',
           'Zhongjianornis', 'Largirostrornis', 'Longchengornis', 'Linyiornis',
           'Musivavis', 'Neobohaiornis', 'Parapengornis', 'Sinornis', 'Shangyang'):
    ECONICHE.setdefault(_n, {'volant'})
for _n in ('Gansus', 'Shuilingornis'):
    ECONICHE.setdefault(_n, {'volant', 'aquatic'})
for _n in ('Kompsornis', 'Neimengornis'):
    ECONICHE.setdefault(_n, {'arboreal'})
# 蒙古第一辑：奈梅格特组（2026-11-16）
#   龟与蛙半水生（Mongolochelys 甲壳厚实、多视为陆生，不标 aquatic）；
#   Brodavis 是淡水潜水鸟，标 aquatic；其余四种鸟标 volant。
for _n in ('Gravemys', 'Kuhnemys', 'Mongolemys', 'Nemegtemys', 'Altanulia'):
    ECONICHE.setdefault(_n, {'aquatic'})
ECONICHE.setdefault('Brodavis', {'aquatic'})
for _n in ('Gobipteryx', 'Gurilynia', 'Teviornis'):
    ECONICHE.setdefault(_n, {'volant'})
# 蒙古第二辑：扎多赫塔组（2026-11-16）
#   Halszkaraptor 半水生（waterfowl-like）；Shamosuchus / Gobiosuchus 半水生；
#   龟与蛙水生；Apsaravis 是飞行鸟类；Elsornis 不会飞（胸带比例指示），不标 volant。
for _n in ('Halszkaraptor', 'Shamosuchus', 'Gobiosuchus', 'Hanbogdemys', 'Zangerlia', 'Gobiates'):
    ECONICHE.setdefault(_n, {'aquatic'})
ECONICHE.setdefault('Apsaravis', {'volant'})
# 蒙古第三辑：巴彦希雷组（2026-11-16）
#   Paralligator 是半水生鳄形类；五种龟水生；Gobiapalone 是鳖。
for _n in ('Paralligator', 'Gobiapalone', 'Kharakhutulia', 'Kizylkumemys',
           'Lindholmemys', 'Paragravemys'):
    ECONICHE.setdefault(_n, {'aquatic'})
# 蒙古第四辑：扎多赫塔组微体动物群（2026-11-16）
#   蜥蜴：Gobekko 是壁虎类（夜行）；Slavoia 是蚯蚓蜥近亲（穴居）；其余地栖。
#   哺乳类：全部按现生小型食虫/植食类推断夜行 + 穴居（与义县组哺乳类同口径）。
ECONICHE.setdefault('Gobekko', {'nocturnal'})
ECONICHE.setdefault('Slavoia', {'burrow'})
for _n in ('Asiatherium', 'Barunlestes', 'Bulganbaatar', 'Chulsanbaatar', 'Deltatheroides',
           'Djadochtatherium', 'Hyotheridium', 'Kamptobaatar', 'Kennalestes', 'Maelestes',
           'Mangasbaatar', 'Sloanbaatar', 'Tombaatar'):
    ECONICHE.setdefault(_n, {'burrow', 'nocturnal'})

# 清理占位符补入的真实属（2026-11-16）
#   Unnuakomys 与 Catopsbaatar 是小型夜行哺乳类（同前例）；另三个是恐龙，不需标注。
for _n in ('Unnuakomys', 'Catopsbaatar'):
    ECONICHE.setdefault(_n, {'burrow', 'nocturnal'})
# 蒙古第五辑：巴伦戈约特组（2026-11-16）
#   Natovenator 与 Hulsanpes 是半鸟龙亚科（复原为半水生）；Gobipipus 是反鸟胚胎。
#   两种哺乳类按前例标夜行 + 穴居。
for _n in ('Natovenator', 'Hulsanpes'):
    ECONICHE.setdefault(_n, {'aquatic'})
ECONICHE.setdefault('Gobipipus', {'volant'})
for _n in ('Nessovbaatar', 'Zofialestes'):
    ECONICHE.setdefault(_n, {'burrow', 'nocturnal'})



ECONICHE.setdefault('Elsornis', {'arboreal'})



# 亚洲第七辑：九佛堂组反鸟类（2026-11-16）
#   全部 volant；Cratonavis / Rapaxavis / Zhouornis 有攀爬或栖息适应，另标 arboreal。
for _n in ('Cratonavis', 'Rapaxavis', 'Zhouornis'):
    ECONICHE.setdefault(_n, {'volant', 'arboreal'})
for _n in ('Alethoalaornis', 'Bohaiornis', 'Boluochia', 'Brevirostruavis', 'Chiappeavis',
           'Chongmingia', 'Chromeornis', 'Dapingfangornis', 'Eocathayornis', 'Fortunguavis',
           'Gracilornis', 'Houornis', 'Huoshanornis', 'Imparavis', 'Longipteryx',
           'Longusunguis', 'Monoenantiornis', 'Parabohaiornis', 'Pengornis',
           'Piscivorenantiornis', 'Pterygornis', 'Xiangornis', 'Yangavis', 'Yuanchuavis',
           'Yuanjiawaornis'):
    ECONICHE.setdefault(_n, {'volant'})
# 亚洲第六辑：义县组有鳞类与龟（2026-11-16）
#   翔龙是滑翔蜥蜴 → arboreal；其余蜥蜴地栖；三种龟都是淡水类群。
ECONICHE.setdefault('Xianglong', {'arboreal'})
for _n in ('Manchurochelys', 'Ordosemys', 'Xiaochelys'):
    ECONICHE.setdefault(_n, {'aquatic'})
for _n in ('Beipiaopterus', 'Boreopterus', 'Cathayopterus', 'Elanodactylus', 'Eopteranodon',
           'Eosipterus', 'Feilongus', 'Gegepterus', 'Gladocephaloideus', 'Haopterus',
           'Moganopterus', 'Ningchengopterus', 'Pterofiltrus', 'Yixianopterus'):
    ECONICHE.setdefault(_n, {'volant'})
for _n in ('Archaeorhynchus', 'Changchengornis', 'Eoenantiornis', 'Eogranivora', 'Grabauornis',
           'Hongshanornis', 'Jixiangornis', 'Junornis', 'Longicrusavis', 'Longirostravis',
           'Shanweiniao', 'Tianyuornis', 'Xinghaiornis', 'Abitusavis', 'Gretcheniao'):
    ECONICHE.setdefault(_n, {'volant'})






# 非洲第二辑：凯姆凯姆群（2026-11-15）
#   鳄形类：Elosuchus 长吻鱼食、Laganosuchus 板状吻伏击、Aegisuchus 宽扁头伏击 → 半水生；
#   Hamadasuchus 深吻带锯齿、肢体比例偏陆生 → 不标水生。
#   龟与蛙是淡水类群；三种翼龙都是飞行类群。
for _n, _t in (('Elosuchus', {'aquatic'}), ('Laganosuchus', {'aquatic'}),
               ('Aegisuchus', {'aquatic'}), ('Galianemys', {'aquatic'}),
               ('Oumtkoutia', {'aquatic'}),
               ('Apatorhamphus', {'volant'}), ('Leptostomia', {'volant'}),
               ('Nicorhynchus', {'volant'})):
    ECONICHE.setdefault(_n, _t)


# 非洲第一批：马埃瓦拉诺组（2026-11-15）
#   三种龟都是淡水侧颈龟（薄甲、肢骨无海洋特化）；Sahonachelys 的吸食口缘尤其依赖静水；
#   马任加鳄吻宽扁、眼位靠上（与 Mourasuchus 同型）→ 半水生伏击；
#   Vintana 嗅球占脑 14%、眼窝大、内耳高频敏感，是夜行的直接形态证据。
for _n, _t in (('Kinkonychelys', {'aquatic'}), ('Sahonachelys', {'aquatic'}),
               ('Sokatra', {'aquatic'}), ('Mahajangasuchus', {'aquatic'}),
               ('Vintana', {'nocturnal'})):
    ECONICHE.setdefault(_n, _t)

# 大洋洲第四批：Toolebuc 段的四个飞行类群（皆非海生爬行类，属飞行/树栖类群）
for _n in ('Nanantius', 'Aussiedraco', 'Mythunga', 'Thapunngaka'):
    ECONICHE.setdefault(_n, {'volant'})
ECONICHE.setdefault('Mirarce', {'volant'})
ECONICHE.setdefault('Chupacabrachelys', {'aquatic'})
ECONICHE.setdefault('Yelmochelys', {'aquatic'})
ECONICHE.setdefault('Compsemys', {'aquatic'})
ECONICHE.setdefault('Scapherpeton', {'aquatic'})
ECONICHE.setdefault('Aspideretoides', {'aquatic'})
ECONICHE.setdefault('Neurankylus', {'aquatic'})
ECONICHE.setdefault('Denazinemys', {'aquatic'})
ECONICHE.setdefault('Thescelus', {'aquatic'})
ECONICHE.setdefault('Helopanoplia', {'aquatic'})
ECONICHE.setdefault('Meniscoessus', {'nocturnal'})
ECONICHE.setdefault('Cimexomys', {'nocturnal'})
ECONICHE.setdefault('Cimolodon', {'nocturnal'})
ECONICHE.setdefault('Mesodma', {'nocturnal'})
ECONICHE.setdefault('Cimolomys', {'nocturnal'})
ECONICHE.setdefault('Essonodon', {'nocturnal'})
ECONICHE.setdefault('Turgidodon', {'nocturnal'})
ECONICHE.setdefault('Catactegenys', {'nocturnal'})
ECONICHE.setdefault('Cimolestes', {'arboreal', 'nocturnal'})
ECONICHE.setdefault('Navajodactylus', {'volant'})
ECONICHE.setdefault('Montanazhdarcho', {'volant'})
ECONICHE.setdefault('Denazinosuchus', {'aquatic'})
ECONICHE.setdefault('Borealosuchus', {'aquatic'})
ECONICHE.setdefault('Prodiplocynodon', {'aquatic'})
ECONICHE.setdefault('Boremys', {'aquatic'})
ECONICHE.setdefault('Scabremys', {'aquatic'})
ECONICHE.setdefault('Batodon', {'nocturnal'})
ECONICHE.setdefault('Clemensodon', {'nocturnal'})
ECONICHE.setdefault('Gypsonictops', {'nocturnal'})
ECONICHE.setdefault('Leptalestes', {'nocturnal'})
ECONICHE.setdefault('Nanocuris', {'nocturnal'})
ECONICHE.setdefault('Pediomys', {'nocturnal'})
ECONICHE.setdefault('Protalphadon', {'nocturnal'})
ECONICHE.setdefault('Protungulatum', {'nocturnal'})
ECONICHE.setdefault('Allacodon', {'nocturnal'})
ECONICHE.setdefault('Delphodon', {'nocturnal'})
ECONICHE.setdefault('Glasbius', {'nocturnal'})
ECONICHE.setdefault('Nortedelphys', {'nocturnal'})
ECONICHE.setdefault('Protolambda', {'nocturnal'})
ECONICHE.setdefault('Habrosaurus', {'aquatic'})
ECONICHE.setdefault('Opisthotriton', {'aquatic'})
ECONICHE.setdefault('Prodesmodon', {'aquatic'})
ECONICHE.setdefault('Eubaena', {'aquatic'})
ECONICHE.setdefault('Hayemys', {'aquatic'})
ECONICHE.setdefault('Stygiochelys', {'aquatic'})
ECONICHE.setdefault('Ceramornis', {'volant'})
ECONICHE.setdefault('Cimolopteryx', {'volant'})
ECONICHE.setdefault('Torotix', {'aquatic', 'volant'})
# 弗鲁特兰组：鳖类半水生；Coniophis 的脊椎形态（神经棘简化、椎体加长）指示掘地
ECONICHE.setdefault('Gilmoremys', {'aquatic'})
ECONICHE.setdefault('Coniophis', {'burrow'})
# 圣胡安盆地第七批：两种侧颈龟/泥龟类半水生，两种小兽夜行
ECONICHE.setdefault('Chedighaii', {'aquatic'})
ECONICHE.setdefault('Hoplochelys', {'aquatic'})
ECONICHE.setdefault('Bistius', {'nocturnal'})
ECONICHE.setdefault('Kimbetohia', {'nocturnal'})
# 恐龙公园组：翼龙与鸟类飞行，龟与蝾螈半水生，两种小兽夜行
for _n, _t in (('Cryodrakon', {'volant'}), ('Palintropus', {'volant'}),
               ('Axestemys', {'aquatic'}), ('Judithemys', {'aquatic'}),
               ('Plesiobaena', {'aquatic'}), ('Lophochelys', {'aquatic'}),
               ('Lisserpeton', {'aquatic'}), ('Eodelphis', {'aquatic', 'nocturnal'}),
               ('Paranyctoides', {'nocturnal'})):
    ECONICHE.setdefault(_n, _t)
# 多库姆群：两种植龙与一种变头螈半水生（吻端与四肢都指向水中取食）
for _n, _t in (('Paleorhinus', {'aquatic'}), ('Wannia', {'aquatic'}),
               ('Apachesaurus', {'aquatic'})):
    ECONICHE.setdefault(_n, _t)

# 卡延塔组：三种鳄形类半水生，喙头类与哺乳形类夜行，翼龙飞行
for _n, _t in (('Calsoyasuchus', {'aquatic'}), ('Eopneumatosuchus', {'aquatic'}),
               ('Kayentasuchus', {'aquatic'}), ('Rhamphinion', {'volant'}),
               ('Navajosphenodon', {'nocturnal'}), ('Dinnetherium', {'nocturnal'})):
    ECONICHE.setdefault(_n, _t)

# 钦利组：植龙类与多斯韦利亚科近水，镰龙类分树栖与掘土两路
# 穆森图奇特段：小型哺乳类与小型蜥蜴按现生同类推定夜行（躲避恐龙捕食）
for _n in ('Adelodelphys', 'Culicolestes', 'Dakotadens', 'Kokopellia', 'Sinbadelphys',
           'Spalacolestes', 'Spalacotheridium', 'Cedaromys', 'Ameribaatar', 'Pariadens',
           'Bicuspidon', 'Dicothodon', 'Dimekodontosaurus', 'Harmodontosaurus',
           'Hypostylos', 'Primaderma'):
    ECONICHE.setdefault(_n, {'nocturnal'})

for _n, _t in (('Protome', {'aquatic'}), ('Redondasaurus', {'aquatic'}),
               ('Pravusuchus', {'aquatic'}), ('Rugarhynchos', {'aquatic'}),
               ('Drepanosaurus', {'arboreal'}), ('Avicranium', {'arboreal'}),
               ('Skybalonyx', {'burrow'}), ('Ancistronychus', {'burrow'})):
    ECONICHE.setdefault(_n, _t)

# 英国韦尔登群补遗：龟与似鳄科贴水；矛喙龙能飞；哺乳夜行。
for _n in ('Brodiechelys', 'Helochelydra', 'Hylaeochelys', 'Pleurosternon',
           'Tretosternon', 'Hulkepholis'):
    ECONICHE.setdefault(_n, {'aquatic'})
ECONICHE.setdefault('Lonchodraco', {'volant'})
for _n in ('Aegialodon', 'Laolestes', 'Loxaulax', 'Spalacotherium'):
    ECONICHE.setdefault(_n, {'nocturnal'})

# 英国 Purbeck 群补遗（143–139）：哺乳形类夜行，两栖与龟贴水，石龙子型硬皮蜥掘土。
for _n in ('Albionbaatar', 'Amblotherium', 'Bolodon', 'Chunnelodon', 'Ctenacodon',
           'Dorsetodon', 'Durlstodon', 'Durlstotherium', 'Gerhardodon', 'Kouriogenys',
           'Magnimus', 'Novaculadon', 'Peraiocynodon', 'Peramuroides', 'Peraspalax',
           'Phascolestes', 'Plagiaulax', 'Sunnyodon', 'Tinodon', 'Tribactonodon',
           'Triconodon', 'Trioracodon'):
    ECONICHE.setdefault(_n, {'nocturnal'})
for _n in ('Apricosiren', 'Celtedens', 'Sunnybatrachus', 'Tongemys'):
    ECONICHE.setdefault(_n, {'aquatic'})
for _n in ('Becklesius', 'Parasaurillus', 'Pseudosaurillus', 'Saurillus', 'Tauropecia' if False else 'Taupezia'):
    ECONICHE.setdefault(_n, {'burrow'})

# 摩洛哥阿尔加纳（晚三叠）与澳洲埃弗格林（早侏罗）：离椎螈、植龙与似鳄类贴水。
for _n in ('Almasaurus', 'Dutuitosaurus', 'Parasuchus', 'Siderops'):
    ECONICHE.setdefault(_n, {'aquatic'})

# 印度科塔组补遗与摩洛哥 Toundoute：哺乳形类夜行；
# 楔齿蜥与小型有鳞类地栖/穴居；Indochelys 水生。
for _n in ('Paikasigudodon', 'Trishulotherium', 'Nakunodon', 'Gondtherium',
           'Godavariodon', 'Indobaatar'):
    ECONICHE.setdefault(_n, {'nocturnal'})
for _n in ('Rebbanasaurus', 'Godavarisaurus', 'Bharatagama', 'Paikasisaurus'):
    ECONICHE.setdefault(_n, {'burrow'})
ECONICHE.setdefault('Indochelys', {'aquatic'})

# 西班牙拉斯奥亚斯（巴列姆）：鳄与龟与两栖贴水，鸟能飞，
# 哺乳夜行，Scandensia 四肢细长趾爪弯曲（攀爬型）。
for _n in ('Cassissuchus', 'Montsecosuchus', 'Sabresuchus', 'Unasuchus',
           'Hoyasemys', 'Gracilibatrachus', 'Hylaeobatrachus', 'Iberobatrachus',
           'Valdotriton', 'Wealdenbatrachus'):
    ECONICHE.setdefault(_n, {'aquatic'})
ECONICHE.setdefault('Eoalulavis', {'volant'})
ECONICHE.setdefault('Scandensia', {'arboreal'})
for _n in ('Crusafontia', 'Eobaatar', 'Galveodon'):
    ECONICHE.setdefault(_n, {'nocturnal'})

# 葡萄牙吉马罗塔（启莫里）：龟与阿托波鳄贴水，波氏兽类与干群兽类夜行。
for _n in ('Platychelys', 'Peltochelys', 'Craspedochelys', 'Knoetschkesuchus'):
    ECONICHE.setdefault(_n, {'aquatic'})
for _n in ('Dryolestes', 'Guimarotodus', 'Krebsotherium', 'Drescheratherium', 'Nanolestes',
           'Paulchoffatia', 'Kuehneodon', 'Guimarotodon', 'Henkelodon', 'Kielanodon',
           'Meketibolodon', 'Meketichoffatia', 'Parachoffatia', 'Plesiochoffatia',
           'Pseudobolodon', 'Renatodon', 'Bathmochoffatia', 'Proalbionbaatar'):
    ECONICHE.setdefault(_n, {'nocturnal'})
# Portugalophis 是陆生穴居起源的早期蛇。
ECONICHE.setdefault('Portugalophis', {'burrow'})

# 英国韦塞克斯组（巴列姆）：4 种翼龙能飞，鳄与阿尔巴螈贴水，哺乳夜行。
for _n in ('Caulkicephalus', 'Wightia', 'Uktenadactylus', 'Coloborhynchus'):
    ECONICHE.setdefault(_n, {'volant'})
for _n in ('Anteophthalmosuchus', 'Koumpiodontosuchus', 'Wesserpeton'):
    ECONICHE.setdefault(_n, {'aquatic'})
ECONICHE.setdefault('Yaverlestes', {'nocturnal'})

# 英国巴通期（168–165）：哺乳形类夜行；蝾螈与蛙与龟贴水；
# 三种蜥蜴与 Eophis 地栖/穴居；Ceoptera 能飞。
for _n in ('Amphitherium', 'Borealestes', 'Cyrtlatherium', 'Hahnotherium', 'Kermackodon',
           'Krusatodon', 'Palaeoxonodon', 'Paritatodon', 'Phascolotherium', 'Simpsonodon',
           'Stylidens', 'Wareolestes', 'Woodeatonia'):
    ECONICHE.setdefault(_n, {'nocturnal'})
for _n in ('Marmorerpeton', 'Eodiscoglossus', 'Eileanchelys'):
    ECONICHE.setdefault(_n, {'aquatic'})
for _n in ('Balnealacerta', 'Bellairsia', 'Oxiella', 'Eophis'):
    ECONICHE.setdefault(_n, {'burrow'})
ECONICHE.setdefault('Ceoptera', {'volant'})

# 蒙古 Dzunbain 组（阿普特）：哺乳形类夜行；蜥蜴地栖；龟贴水。
for _n in ('Arginbaatar', 'Arguimus', 'Gobiotheriodon', 'Hovurlestes',
           'Kielantherium', 'Monobaatar', 'Prokennalestes'):
    ECONICHE.setdefault(_n, {'nocturnal'})
for _n in ('Gurvelus', 'Hoburogekko', 'Hodzhakulia', 'Khereidia',
           'Naimanosaurus', 'Palaeoxanta', 'Paradorsetisaurus'):
    ECONICHE.setdefault(_n, {'burrow'})
ECONICHE.setdefault('Kirgizemys', {'aquatic'})
for _n in ('Jurassichelon', 'Portlandemys'):
    ECONICHE.setdefault(_n, {'aquatic'})

# 印度拉梅塔组（70–66）：两种侧颈龟贴水，Sanajeh 地栖蛇。
for _n in ('Carteremys', 'Jainemys'):
    ECONICHE.setdefault(_n, {'aquatic'})
ECONICHE.setdefault('Sanajeh', {'burrow'})

# 德国索伦霍芬—帕因滕（启莫里—提通）：5 种翼龙能飞；龟与阿托波鳄与水生的
# Pleurosaurus 贴水；5 种蜥蜴与 2 种楔齿蜥地栖。
for _n in ('Ardeadactylus', 'Aurorazhdarcho', 'Ctenochasma', 'Cycnorhamphus', 'Gnathosaurus'):
    ECONICHE.setdefault(_n, {'volant'})
for _n in ('Alligatorellus', 'Eurysternum', 'Parachelys', 'Solnhofia',
           'Idiochelys', 'Palaeomedusa', 'Pleurosaurus'):
    ECONICHE.setdefault(_n, {'aquatic'})

# 葡萄牙洛里尼扬与比利时伯尼萨尔：龟与小型鳄贴水；6 种哺乳夜行。
for _n in ('Selenemys', 'Chitracephalus', 'Lusitanisuchus'):
    ECONICHE.setdefault(_n, {'aquatic'})
for _n in ('Bernardodon', 'Ecprepaulax', 'Iberodon', 'Pinheirodon', 'Portopinheirodon'):
    ECONICHE.setdefault(_n, {'nocturnal'})

# 南美三叠纪：查尼亚雷斯组的原鳄科与植龙类半水生（该组 12 个特有属
# 2026-11-16 已因「整段在 228 帧之前」删库，此处不再设置）；卡图里塔组的
# 楔齿蜥与小型鳞龙地栖、哺乳形类夜行。
for _n in ('Clevosaurus', 'Lanceirosphenodon', 'Microsphenodon', 'Cargninia', 'Soturnia'):
    ECONICHE.setdefault(_n, {'burrow'})
for _n in ('Brasilitherium', 'Minicynodon'):
    ECONICHE.setdefault(_n, {'nocturnal'})
# 圣玛丽亚组与查尼亚雷斯组的植龙类半水生；横齿兽科与坚蜥类地栖。
for _n in ('Prestosuchus', 'Decuriasuchus', 'Dagasuchus', 'Dynamosuchus'):
    ECONICHE.setdefault(_n, {'aquatic'})


def econiche_num(name):
    """取五轴数值 {aqua, arbor, burrow, volant, noct}；没有记录返回 None。"""
    return EN.axes(name.strip())


def econiche(name):
    """取特殊生态位集合；没有就返回空 set（不猜）。"""
    return ECONICHE.get(name.strip(), set())


# 行会 → 食性份额（给 energy_model 用）
GUILD_DIET = {
    'herb':   {'植食': 1.0, '肉食': 0.0, '鱼食': 0.0},
    'carn':   {'植食': 0.0, '肉食': 1.0, '鱼食': 0.0},
    'insect': {'植食': 0.0, '肉食': 1.0, '鱼食': 0.0},
    'pisc':   {'植食': 0.0, '肉食': 0.0, '鱼食': 1.0},
    'omni':   {'植食': 0.5, '肉食': 0.4, '鱼食': 0.1},
}

# ── 属级「巨型前爪」（2026-11-14）─────────────────────────────────
# 爪长超过小臂的类群。只收**用前爪取食**的那一支：阿尔瓦兹龙类。
#
# 为什么必须单列：`GUILD_OWNED` 是行会级的，insect 行会的节点包里没有
# 「巨型前爪」，于是单爪龙在虫食层只能靠 burrow 0.45 换算——枯木虫丘的
# 能力 0.37，与一只 3 公斤的通用食虫兽拉不开。而它的整条前肢就是一件
# 破开朽木与虫丘的工具（Mononykus 的单指、Shuvuuia 的肱骨三角嵴）。
#
# 不放进去的两支，都有理由：
#   · 大盗龙类（Megaraptor 等）：巨爪是抓握与穿刺，吃的是脊椎动物；
#   · 镰刀龙类：巨爪是拉枝条，走植食/发酵那条路。
# 它们挂上「巨型前爪」也不会被虫食层加成（加成只作用于虫食能力），
# 但少一条无意义的标记更好查。
CLAW_TAXA = frozenset({
    'Mononykus', 'Shuvuuia', 'Haplocheirus', 'Xiyunykus', 'Bannykus',
    'Parvicursor', 'Patagonykus', 'Alvarezsaurus', 'Linhenykus',
    'Qiupanykus', 'Nemegtonykus', 'Albinykus', 'Kol',
})

# ── 属级食性覆盖（2026-11-14）────────────────────────────────────
# `GUILD_DIET` 是**按行会一刀切**：pisc 行会 57 条全填成「鱼 1.00、肉 0.00」。
# 对大型鱼食恐龙这是错的，而且后果很硬：它们只从鱼通道拿能量，而鱼的产量谱
# 里 100 kg 那一箱只占 2.5%——实测棘龙只有 12% 的区能活下来、似鳄龙 6%、
# 帝鳄 5%。
#
# 化石记录不支持「纯鱼食」：
#   · 重爪龙的胃内容物是 Lepidotes 鳞片 **+ 幼年禽龙骨骼**（Charig & Milner
#     1997）——它吃陆生恐龙。
#   · 棘龙：吻部与齿列确实适应捕鱼，但 2020 年后的尾椎与后肢研究加上
#     Hone & Holtz (2021) 的综述，把它判为「岸栖、广食」，不是主动潜水追捕。
#   · 帝鳄与长吻鳄类都是广食性：鱼、龟、恐龙都吃。
#
# 所以按属给鱼/肉的比例。这一列改的是**食性**，不是算法——混合食性让它们
# 同时从鱼通道和肉食通道取食，不再被单一条通道的产量谱卡死。
DIET_TAXA = {
    # 属名: (鱼, 肉)
    'Spinosaurus':     (0.60, 0.40),   # 吻部适应捕鱼，但体轴不支持快速潜水
    'Suchomimus':      (0.70, 0.30),   # 吻更长、齿更细密，食鱼倾向强于棘龙
    'Siamosaurus':     (0.70, 0.30),   # 牙齿形态同棘龙科，同位素示食鱼
    'Baryonyx':        (0.65, 0.35),   # 胃内容物：Lepidotes + 幼年禽龙
    'Sarcosuchus':     (0.55, 0.45),   # 广食性鳄：鱼、龟、恐龙
    'Terminonaris':    (0.70, 0.30),   # 长吻鳄类，食鱼为主
    # 单脊龙被错标成 pisc 行会——它是陆生肉食兽脚类，吻部没有棘龙科的特化。
    'Monolophosaurus': (0.10, 0.90),
}
# ── 中国恐龙数据库（v2026.15）──────────────────────────────────
# `tools/cn_species.py` 由 `_gen_cn_species.py` 从《中国恐龙数据库》339 条记录
# 生成。合并规则分两种：
#   · 游戏里没有的属 → 整条写入（中文名、体重、食性、觅食层、类群、置信）
#   · 游戏里已有的属 → **只用表里的体重与食性覆盖**，中文名/觅食层/类群保持
#     原值。原因：那些条目是逐条核对过的（腕龙的 browse=3、原龟的食性），
#     表里只有一个体重数和一个「植食性」标签，拿它覆盖会把核对过的结果冲掉。
try:
    import cn_species as _CN
except ImportError:      # 从仓库根目录直接 import 时 tools/ 不在 sys.path 上
    import os as _os
    import sys as _sys
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    import cn_species as _CN

CN_UPDATED = []
CN_SKIPPED = []
for _name, _row in _CN.TRAITS.items():
    if _name in TRAITS:
        _zh, _m, _g, _b, _cl, _cf = TRAITS[_name]
        _nm, _ng, _ncf = _row[1], _row[2], _row[5]
        # 只采纳**表里有实测体重**（conf=species）的条目。表里没体重时是
        # 用体长回归补的——拿回归值覆盖游戏里核对过的值，等于用一条
        # 带长尾的曲线去推翻实测（Microraptor 会被推到 3.4 kg）。
        if _ncf != 'species':
            if _ng != _g:
                CN_SKIPPED.append((_name, '表里无实测体重，食性 %s→%s 也一并跳过' % (_g, _ng)))
            continue
        # 只改体重，不改食性。表里的「食性」列是**食谱描述**而不是行会归属：
        # 甲龙那行写「树叶，软果，蚂蚁等昆虫」，按字面判会把甲龙变成食虫者；
        # 鹦鹉嘴龙写「植食性」才是结论。同一列里两种写法混着，没法自动区分，
        # 所以已有属的食性保持原值（那是逐条核对过的），只有新增属才用表里的。
        if abs(_nm - _m) > max(0.25 * _m, 0.01):
            TRAITS[_name] = (_zh, _nm, _g, _b, _cl, 'species')
            CN_UPDATED.append((_name, _m, _nm, _g, _g))
    else:
        TRAITS[_name] = _row

# 食虫者的代谢/活动特征：体型小、活动高、必须专精
GUILD_OWNED = {
    'herb':   set(),
    'carn':   {'追击猎手'},
    'insect': {'食虫专精'},
    'pisc':   set(),
    'omni':   set(),
}
# 类群 → 该类的默认觅食层（性状表里没写时用）
CLADE_BROWSE = {
    '蜥脚类': 2, '鸟脚类': 1, '角龙类': 0, '剑龙类': 0, '甲龙类': 0,
    '兽脚类': 0, '鸟类': 1, '翼龙类': 1, '哺乳形类': 0,
}

# ── 群体规模：典型同时活动的个体数，1 = 独居 ──────────────────────
# 只用于反捕食代价里的稀释效应：群体越大，个体被吃掉的概率越低。
# 稀释不是 1/N（捕食者也会被大群吸引），是次线性的 N^-β。
#
# 证据分两档：
#   'bed'   骨床 / 巢群 / 平行行迹——同一地点、同一物种、多个体、同一年龄谱
#   'infer' 按类群或现生同类推断，没有直接证据
#
# 骨床数字本身不等于群体规模：Hilda 的尖角龙骨床是洪水堆积的累积
# （1,000–3,000 个体、2.3 km²），活着的群不会一次站这么多。这里取的是
# **同时活动**的典型群体，比骨床总量小一到两个数量级。
GROUP_SIZE = {
    # ── 角龙类：北美的骨床是全球最硬的群居证据 ────────────────
    'Centrosaurus':      (400, 'bed'),   # Hilda 骨床 1,000–3,000 个体
    'Pachyrhinosaurus':  (200, 'bed'),   # Alberta / Alaska 大骨床
    'Styracosaurus':     (150, 'bed'),   # 骨床
    'Einiosaurus':       (100, 'bed'),   # 骨床（数百）
    'Triceratops':       (10,  'infer'),  # 多为零散个体，非大骨床 → 家族群
    'Protoceratops':     (20,  'bed'),    # Djadokhta 多个体层位
    'Psittacosaurus':    (20,  'bed'),    # Lujiatun 幼体群

    # ── 鸭嘴龙类：巢群 + 骨床 ──────────────────────────────
    'Maiasaura':         (100, 'bed'),    # Egg Mountain 巢群
    'Edmontosaurus':     (200, 'bed'),    # 大骨床 + 同位素迁徙
    'Corythosaurus':     (100, 'infer'),
    'Saurolophus':       (100, 'infer'),
    'Charonosaurus':     (100, 'infer'),
    'Olorotitan':        (100, 'infer'),
    'Mandschurosaurus':  (100, 'infer'),
    'Iguanodon':         (30,  'bed'),    # Bernissart 30 余个体
    'Tenontosaurus':     (10,  'infer'),
    'Hypsilophodon':     (10,  'bed'),    # Isle of Wight 骨床

    # ── 蜥脚类：平行行迹 + 巢群 ────────────────────────────
    'Brachiosaurus':     (15,  'infer'),
    'Giraffatitan':      (15,  'infer'),
    'Apatosaurus':       (15,  'infer'),
    'Diplodocus':        (15,  'infer'),  # 多个体骨床
    'Camarasaurus':      (15,  'infer'),
    'Shunosaurus':       (20,  'bed'),
    'Lufengosaurus':     (20,  'bed'),    # 禄丰骨床
    'Massospondylus':    (20,  'bed'),    # 巢群

    # ── 兽脚类：多数独居，少数有硬证据 ────────────────────
    'Coelophysis':       (50,  'bed'),    # Ghost Ranch 1,000+ 个体
    'Albertosaurus':     (10,  'bed'),    # Dry Island 26 个体
    'Daspletosaurus':    (5,   'bed'),    # Judith River 多个体骨床
    'Deinonychus':       (5,   'infer'),  # 与腱龙共生的多个体
    'Velociraptor':      (5,   'bed'),    # fighting dinosaurs / 骨床
    'Utahraptor':        (5,   'bed'),    # 2021 多个体含幼体骨床
    'Troodon':           (5,   'bed'),    # Egg Mountain 巢群
    'Oviraptor':         (5,   'bed'),
    'Citipati':          (5,   'bed'),
    'Falcarius':         (20,  'bed'),    # Utah 骨床
    'Tyrannosaurus':     (1,   'infer'),  # 无群体狩猎的直接证据
    'Carcharodontosaurus': (1, 'infer'),
    'Spinosaurus':       (1,   'infer'),
    'Allosaurus':        (1,   'infer'),  # Cleveland-Lloyd 是陷阱堆积，不是群居
    'Torvosaurus':       (1,   'infer'),
    'Ceratosaurus':      (1,   'infer'),
    'Majungasaurus':     (1,   'infer'),
    'Yangchuanosaurus':  (1,   'infer'),
    'Tarbosaurus':       (1,   'infer'),
    'Gorgosaurus':       (1,   'infer'),

    # ── 甲龙 / 剑龙：独居，绘龙幼体群例外 ──────────────────
    'Pinacosaurus':      (10,  'bed'),    # 幼体群骨床
    'Stegosaurus':       (1,   'infer'),

    # ── 翼龙：巢群（Hamipterus 数百枚蛋）────────────────────
    'Pterodactylus':     (30,  'infer'),

    # ── 鸟类：巢群与混群 ────────────────────────────────
    'Confuciusornis':    (20,  'bed'),    # 热河大量个体同层
    'Sapeornis':         (20,  'infer'),
    'Jeholornis':        (20,  'infer'),
    'Yanornis':          (20,  'infer'),
    'Vegavis':           (20,  'infer'),
    'Archaeopteryx':     (1,   'infer'),






    # ── 2026-11 群体规模（有直接证据的）──────────────
    'Barapasaurus':          (6, 'bed'),
    'Barosaurus':            (5, 'infer'),
    'Supersaurus':           (5, 'infer'),
    'Haplocanthosaurus':     (5, 'infer'),
    'Patagotitan':           (6, 'infer'),
    'Telmatosaurus':         (10, 'infer'),
    'Orodromeus':            (20, 'bed'),
    'Oryctodromeus':         (3, 'bed'),
    'Beipiaosaurus':         (3, 'infer'),
    'Ornithomimus':          (10, 'infer'),







    # ── 2026-11 群体规模（非恐龙） ──────────
    'Pterodaustro':          (40, 'bed'),
    'Sinopterus':            (20, 'bed'),
    'Pteranodon':            (30, 'bed'),
    'Hyphalosaurus':         (30, 'bed'),
}

# 表里没列的按类群给默认值（标 'clade'）
CLADE_GROUP = {
    '角龙类': 5, '鸟脚类': 10, '蜥脚类': 15, '剑龙类': 1, '甲龙类': 1,
    '兽脚类': 1, '鸟类': 15, '翼龙类': 20, '哺乳形类': 1, '鳄形类': 1,
    '龟类': 1, '两栖类': 1, '硬骨鱼': 30, '软骨鱼': 5, '有鳞类': 1,
    '植龙类': 1, '离龙类': 1, '二齿兽类': 5, '三列齿兽类': 5,
    '蜥脚形类': 10, '鸟臀类': 5,
}


# 名称别名：生物群表里出现但表里没有的拼写
ALIAS = {
    'titanosaurs': 'Titanosauria',
    'fish': None, 'plants': None, 'pterosaurs': None, 'mammals': None,
    'crocodyliforms': None, 'teleosts': None, 'testudines': None,
    'choristoderes': None, 'sturgeon': None, 'paddlefish': None,
}


def lookup(name):
    """取性状；没有就返回 None（不猜）。"""
    n = name.strip()
    if n in TRAITS:
        return TRAITS[n]
    a = ALIAS.get(n)
    if a and a in TRAITS:
        return TRAITS[a]
    # 种名去掉 epithet 再试一次：'Allosaurus fragilis' → 'Allosaurus'
    if ' ' in n:
        g = n.split(' ')[0]
        if g in TRAITS:
            return TRAITS[g]
    return None


def coverage(names):
    """诊断：一份属名表里有多少能被性状表接住。"""
    hit = [n for n in names if lookup(n)]
    return len(hit), len(names), hit


def group_size(name):
    """典型群体规模（同时活动的个体数）与证据档位。

    找不到属级条目就退到类群默认值，再不行返回 (1, 'unknown')
    ——独居是保守默认，不猜成群居。
    """
    t = lookup(name)
    if not t:
        return 1, 'unknown'
    clade = t[4]
    n = name.strip()
    for key in (n, n.split(' ')[0], ALIAS.get(n)):
        if key and key in GROUP_SIZE:
            return GROUP_SIZE[key]
    if clade in CLADE_GROUP:
        return CLADE_GROUP[clade], 'clade'
    return 1, 'unknown'



# 新疆准噶尔石树沟群（164–157）。龟贴水；两种翼龙能飞；两种三列齿兽与
# 柱齿兽类是小型夜行植食/杂食者（牙齿显微磨痕与现生同类一致）。
for _n, _t in (('Annemys', {'aquatic'}), ('Kryptodrakon', {'volant'}),
               ('Sericipterus', {'volant'})):
    ECONICHE.setdefault(_n, _t)
for _n in ('Dsungarodon', 'Klamelia', 'Yuanotherium'):
    ECONICHE.setdefault(_n, {'nocturnal'})


# 新疆准噶尔吐谷鲁群连木沁组（130–119）。龟与离片椎类贴水；两种准噶尔翼龙
# 科能飞；原鳄类陆生，不标 aquatic。
for _n, _t in (('Dracochelys', {'aquatic'}), ('Gobiops', {'aquatic'}),
               ('Lonchognathosaurus', {'volant'}), ('Noripterus', {'volant'})):
    ECONICHE.setdefault(_n, _t)

ECONICHE.setdefault('Hamipterus', {'volant'})

# 印度默莱里组（上/下两段）。三种离片椎类底栖伏击（贴水）；Kranosaura 仅知穹顶、
# 按厚头主龙形类推定为陆生捕食者，不标 aquatic。
for _n in ('Panthasaurus', 'Compsocerops', 'Kuttycephalus'):
    ECONICHE.setdefault(_n, {'aquatic'})

# 印度德干插层（68–66）。哺乳类一律夜行（微体、牙齿磨痕与现生食虫类一致）；
# 蛙贴水；博特龟科为淡水侧颈龟。
for _n in ('Deccanolestes', 'Sahnitherium', 'Kharmerungulatum', 'Bharattherium',
           'Dakshina', 'Avashishta'):
    ECONICHE.setdefault(_n, {'nocturnal'})
for _n in ('Indobatrachus', 'Kurmademys'):
    ECONICHE.setdefault(_n, {'aquatic'})

# 泰国呵叻高原。龟类与两种淡水鳄贴水；Varanosuchus 陆生（不标 aquatic）。
for _n in ('Isanemys', 'Protoshachemys', 'Chalawan', 'Indosinosuchus',
           'Kalasinemys', 'Phunoichelys', 'Yakemys', 'Basilochelys', 'Siamosuchus'):
    ECONICHE.setdefault(_n, {'aquatic'})

# 泰国 Khok Kruat 组（121–112）。鳄与龟贴水。
for _n in ('Khoratosuchus', 'Shachemys'):
    ECONICHE.setdefault(_n, {'aquatic'})

# 西西伯利亚 Ilek 组（126–113）。哺乳类与蜥蜴夜行；蝾螈与龟贴水；两种反鸟能飞。
for _n in ('Acinacodus', 'Baidabatyr', 'Kiyatherium', 'Kemchugia', 'Yermakia',
           'Ilekia', 'Shestakovia', 'Gobiconodon', 'Sibirotherium'):
    ECONICHE.setdefault(_n, {'nocturnal'})
for _n, _t in (('Kiyatriton', {'aquatic'}), ('Kirgizemys', {'aquatic'}),
               ('Evgenavis', {'volant'}), ('Mystiornis', {'volant'})):
    ECONICHE.setdefault(_n, _t)

# 哈萨克斯坦 Bostobe 组（86–72）。龟、蛙、蝾螈与鳄贴水；两种翼龙能飞；哺乳类与蜥蜴夜行。
for _n in ('Khunnuchelys', 'Anatolemys', 'Lindholmemys', 'Adocus', 'Bishara',
           'Gobiates', 'Eoscapherpeton', 'Kansajsuchus', 'Shachemys'):
    ECONICHE.setdefault(_n, {'aquatic'})
for _n in ('Aralazhdarcho', 'Samrukia'):
    ECONICHE.setdefault(_n, {'volant'})
for _n in ('Parazhelestes', 'Zhalmouzia', 'Slavoia'):
    ECONICHE.setdefault(_n, {'nocturnal'})

# 雅库特 Teete（138–125）。哺乳形类夜行；两栖贴水。
for _n in ('Cryoharamiya', 'Sangarotherium', 'Khorotherium'):
    ECONICHE.setdefault(_n, {'nocturnal'})
ECONICHE.setdefault('Kulgeriherpeton', {'aquatic'})

# 埃尔金（228–216）：两种哺乳/蜥蜴类夜行不适用；蛙与鳄贴水；
# Ganzhou 哺乳类夜行，Yechilacerta 夜行，Eurycephalosuchus 陆生不标 aquatic。
for _n in ('Yubaatar', 'Erythrobaatar', 'Yechilacerta'):
    ECONICHE.setdefault(_n, {'nocturnal'})
for _n in ('Gansubatrachus', 'Eurycephalosuchus'):
    ECONICHE.setdefault(_n, {'aquatic'})

# 批次 1：掘足型阿瓦拉慈龙类多夜间活动；其余不标。
ECONICHE.setdefault('Dzharaonyx', {'nocturnal'})

# 批次 2：龟与棘龙科贴水；哺乳类夜行。
for _n in ('Eodortoka', 'Protathlitis', 'Vallibonavenatrix'):
    ECONICHE.setdefault(_n, {'aquatic'})
ECONICHE.setdefault('Sasayamamylos', {'nocturnal'})

# 批次 3：龟与棘龙科贴水；哺乳类夜行。
for _n in ('Foxemys', 'Iberoccitanemys', 'Mesodermochelys', 'Riojavenatrix'):
    ECONICHE.setdefault(_n, {'aquatic'})
for _n in ('Hainina', 'Symmetrolestes'):
    ECONICHE.setdefault(_n, {'nocturnal'})

# 2025 批次 A：翼龙全为飞行；鳄形类基干与掘食型阿瓦拉慈龙类按习性标。
for _n in ('Spathagnathus', 'Tsogtopteryx', 'Gobiazhdarcho', 'Garudapterus', 'Nipponopterus'):
    ECONICHE.setdefault(_n, {'volant'})
ECONICHE.setdefault('Pattisaura', {'aquatic'})
ECONICHE.setdefault('Manipulonyx', {'nocturnal'})

# 北方晚三叠：半水生离片椎类与原龟贴水，翼龙飞行。
for _n in ('Gerrothorax', 'Cryptochersis', 'Ypomonetikochelys'):
    ECONICHE.setdefault(_n, {'aquatic'})
ECONICHE.setdefault('Arcticodactylus', {'volant'})

# 禄丰组：摩根齿兽类多为夜行。
ECONICHE.setdefault('Kunminia', {'nocturnal'})
