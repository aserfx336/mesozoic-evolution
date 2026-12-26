# -*- coding: utf-8 -*-
"""非中国属的年代区间（Ma，老, 新）。

《中国恐龙数据库》只覆盖中国属。其余属的年代此前完全没约束——它们跟
所属生物群的 ma 走，而生物群常跨 20–45 Myr、又带 5 Myr 容差，于是暴龙
出现在 73 Ma（实际 68–66）、剑龙出现在 158 Ma（实际 155–145）。

这里补的是**文献里有明确存续期**的常见属。没有把握的一律不写——
宁可让它走生物群 ma，也不要编一个精确到 Myr 的假数字。

每条都是「首次出现 – 最后出现」的化石记录范围（不是地层单位边界），
取自已发表的产地与年代综述。四舍五入到 Myr。
"""

RANGE = {
    # ── 三叠纪 ────────────────────────────────────────────────
    'Coelophysis':     (216, 203),   # Chinle / Dockum，诺利期
    'Herrerasaurus':   (231, 225),   # Ischigualasto，卡尼期
    'Eoraptor':        (231, 225),   # 同上
    'Pisanosaurus':    (231, 225),   # 同上
    'Riojasaurus':     (227, 213),   # Los Colorados，诺利期
    'Plateosaurus':    (214, 204),   # Knollenmergel，诺利期
    'Liliensternus':   (216, 201),   # 中欧，诺利—瑞替期
    'Proganochelys':   (216, 201),   # 德国 Trossingen，诺利期
    'Proterochersis':  (216, 201),   # 同上
    'Placerias':       (221, 210),   # Chinle，诺利期
    'Phytosaurus':     (221, 210),   # 同上
    'Protosuchus':     (201, 190),   # 亚利桑那 Kayenta，辛涅缪尔期
    'Dibothrosuchus':  (200, 190),   # 云南禄丰，早侏罗世

    # ── 侏罗纪 ────────────────────────────────────────────────
    'Massospondylus':  (200, 183),   # 南非上部艾略特组，赫塘—普林斯巴赫
    'Anchisaurus':     (200, 190),   # 美国东北，早侏罗世
    'Dilophosaurus':   (201, 184),   # Kayenta，辛涅缪尔—普林斯巴赫
    'Morganucodon':    (205, 190),   # 英国/中国，瑞替—辛涅缪尔
    'Megazostrodon':   (200, 190),   # 南非上部艾略特组
    'Sinoconodon':     (210, 190),   # 云南，瑞替—早侏罗世
    'Juramaia':        (161, 158),   # 燕辽，牛津期
    'Castorocauda':    (166, 164),   # 燕辽，卡洛夫期
    'Anchiornis':      (161, 158),   # 燕辽，牛津期
    'Xiaotingia':      (161, 158),   # 同上
    'Guanlong':        (161, 158),   # 同上
    'Allosaurus':      (155, 145),   # Morrison，钦莫利—提通期
    'Stegosaurus':     (155, 145),   # Morrison
    'Brachiosaurus':   (154, 150),   # Morrison
    'Diplodocus':      (154, 152),   # Morrison
    'Apatosaurus':     (152, 151),   # Morrison
    'Camarasaurus':    (155, 145),   # Morrison
    'Ceratosaurus':    (153, 148),   # Morrison
    'Archaeopteryx':   (152, 148),   # 索伦霍芬，提通期
    'Rhamphorhynchus': (152, 148),   # 同上

    # ── 白垩纪 ────────────────────────────────────────────────
    'Iguanodon':       (126, 122),   # 英国 Wealden，巴列姆—阿普特
    'Mantellisaurus':  (130, 125),   # 同上
    'Deinonychus':     (115, 108),   # Cloverly，阿普特—阿尔布
    'Tenontosaurus':   (115, 108),   # 同上
    'Confuciusornis':  (126, 120),   # 燕辽，豪特里维—巴列姆
    'Microraptor':     (125, 120),   # 燕辽，巴列姆—阿普特
    'Sinosauropteryx': (125, 122),   # 燕辽
    'Caudipteryx':     (125, 122),   # 燕辽
    'Yutyrannus':      (125, 122),   # 燕辽
    'Jeholosaurus':    (125, 122),   # 燕辽
    'Spinosaurus':     (99, 93),     # 埃及 Bahariya，森诺曼期
    'Carcharodontosaurus': (100, 93),  # Kem Kem 100–94 + 巴哈里亚 98–93 + 尼日尔 Echkar 组（C. iguidensis，塞诺曼约 95–93）；旧值只取 Kem Kem,  # 北非，森诺曼期
    'Giganotosaurus':  (97, 95),     # 阿根廷 Candeleros，森诺曼期
    'Pteranodon':      (86, 84),     # Niobrara，圣通期
    'Pinacosaurus':    (86, 75),     # 蒙古、中国，圣通—坎潘期
    'Velociraptor':    (75, 71),     # Djadokhta，坎潘期
    'Protoceratops':   (75, 71),     # 同上
    'Oviraptor':       (75, 71),     # 同上
    'Citipati':        (75, 71),     # 同上
    'Parasaurolophus': (76, 73),     # 朱迪斯河 / Kaiparowits，坎潘期
    'Edmontosaurus':   (73, 66),     # 马斯特里赫特期
    'Tyrannosaurus':   (68, 66),     # 马斯特里赫特期最晚段
    'Triceratops':     (68, 66),     # 同上
    'Ankylosaurus':    (68, 66),     # 同上
    'Pachycephalosaurus': (68, 66),  # 同上
    'Gallimimus':      (70, 66),     # Nemegt，马斯特里赫特期
    'Therizinosaurus': (70, 66),     # 同上
    'Deinocheirus':    (70, 66),     # 同上

    # ══ 兽脚类补全（物种独立进场，2026-11-14）══════════════════════
    # 这批属此前无独立年代，进场时间被所属生物群的 ma 整段跨度绑死
    # （如中国「侏罗纪陆生脊椎动物群」ma=[201,145] 会把晚侏罗的属一路拖到
    # 三叠纪末）。下面按各属首现—末现的文献区间独立给年代，单位 Ma（老, 新）。
    'Abelisaurus':          (83, 74),    # 阿根廷 Anacleto 组，坎潘期
    'Acrocanthosaurus':     (115, 110),  # 北美 Twin Mountains/Antlers，阿普特—阿尔布
    'Albertosaurus':        (71, 68),    # 加拿大 Horseshoe Canyon，马斯特里赫特早期
    'Alioramus':            (70, 66),    # 蒙古 Nemegt，马斯特里赫特期
    'Australovenator':      (98, 95),    # 澳洲 Winton 组，森诺曼期
    'Austroraptor':         (72, 70),    # 阿根廷 Allen 组，坎潘期
    'Bahariasaurus':        (98, 93),    # 埃及 Bahariya，森诺曼期
    'Baryonyx':             (130, 125),  # 英国 Wealden，豪特里维—巴列姆期
    'Buriolestes':          (233, 228),  # 巴西 Santa Maria 组，卡尼期
    'Byronosaurus':         (80, 75),    # 蒙古 Djadokhta，坎潘期
    'Carnotaurus':          (72, 69),    # 阿根廷 La Colonia 组，坎潘—马斯特里赫特
    'Conchoraptor':         (75, 71),    # 蒙古 Barun Goyot，坎潘期
    'Cryolophosaurus':      (194, 188),  # 南极 Hanson 组，普林斯巴赫—托阿尔
    'Dandakosaurus':        (196, 184),  # 印度 Kota 组下段（辛涅缪尔—普林斯巴赫）；原记 183–175 是上段的数，下段不含托阿尔
    'Daspletosaurus':       (77, 74),    # 加拿大 Dinosaur Park，坎潘期
    'Deltadromeus':         (98, 93),    # 埃及 Bahariya，森诺曼期
    'Dromaeosaurus':        (77, 70),  # 恐龙公园 / 老人 / 朱迪斯河组（77–74）+ 阿拉斯加 Prince Creek 与 Ferris 组（72–70）,    # 加拿大 Dinosaur Park，坎潘期
    'Elaphrosaurus':        (152, 145),  # 坦桑尼亚 Tendaguru，钦莫利—提通期
    'Eodromaeus':           (231, 229),  # 阿根廷 Ischigualasto，卡尼期
    'Falcarius':            (139, 133),  # Yellow Cat 段（139–132.6）；原写 130–125 偏年轻
    'Fukuiraptor':          (127, 121),  # 日本 Kitadani 组，巴列姆—阿普特
    'Fukuivenator':         (127, 121),  # 同上
    'Gorgosaurus':          (77, 74),    # 加拿大 Dinosaur Park，坎潘期
    'Grallator':            (220, 100),  # 足迹属：晚三叠—早白垩的兽脚类足迹
    'Kinnareemimus':        (130, 125),  # 泰国 Sao Khua 组，豪特里维—巴列姆期
    'Kryptops':             (115, 110),  # 尼日尔 Elrhaz 组，阿普特—阿尔布
    'Lourinhanosaurus':     (152, 145),  # 葡萄牙 Lourinhã，钦莫利—提通期
    'Majungasaurus':        (72, 66),    # 马达加斯加 Maevarano，坎潘—马斯特里赫特
    'Masiakasaurus':        (72, 66),    # 同上
    'Mononykus':            (72, 68),    # 蒙古 Nemegt，马斯特里赫特期
    'Neovenator':           (130, 125),  # 英国 Wessex 组，巴列姆期
    'Ornitholestes':        (155, 148),  # 美国 Morrison，钦莫利—提通期
    'Ornithomimus':         (77, 66),    # 北美 Dinosaur Park—Horseshoe Canyon
    'Rahonavis':            (72, 66),    # 马达加斯加 Maevarano，坎潘—马斯特里赫特
    'Rajasaurus':           (70, 66),    # 印度 Lameta 组，马斯特里赫特期
    'Saurornitholestes':    (77, 74),    # 加拿大 Dinosaur Park，坎潘期
    'Scipionyx':            (113, 110),  # 意大利 Pietraroja，阿尔布期
    'Shuvuuia':             (80, 75),    # 蒙古 Djadokhta，坎潘期
    'Siamosaurus':          (130, 125),  # 泰国 Sao Khua 组，豪特里维—巴列姆期
    'Siamotyrannus':        (130, 125),  # 同上
    'Staurikosaurus':       (233, 228),  # 巴西 Santa Maria 组，卡尼期
    'Suchomimus':           (115, 110),  # 尼日尔 Elrhaz 组，阿普特—阿尔布
    'Torvosaurus':          (153, 148),  # 美国 Morrison / 葡萄牙 Lourinhã
    'Troodon':              (77, 74),    # 加拿大 Dinosaur Park，坎潘期
    'Unenlagia':            (90, 88),    # 阿根廷 Portezuelo 组，土伦—康尼亚克
    'Utahraptor':           (137, 133),  # Yellow Cat 段（贝里阿斯—瓦兰今 137–132.6，PBDB 段级）；原写 130–124 是 Poison Strip 的层位，整批 Yellow Cat 属被推迟了约 8 Myr（Kirkland et al. 2020 年代学）

    # ══ 蜥脚类 / 蜥脚形类补全（2026-11-14）═════════════════════════
    'Aegyptosaurus':        (99, 93),    # 埃及 Bahariya，森诺曼期
    'Alamosaurus':          (70, 66),    # 北美西南，马斯特里赫特期
    'Argentinosaurus':      (97, 95),    # 阿根廷 Candeleros，森诺曼期
    'Barapasaurus':         (196, 184),  # 印度 Kota 组下段（辛涅缪尔—普林斯巴赫）；enwiki 196.5–183、Bandyopadhyay et al. 2010 定为下段
    'Barosaurus':           (155, 148),  # 美国 Morrison，钦莫利—提通期
    'Bonitasaura':          (86, 80),    # 阿根廷 Bajo de la Carpa，圣通期
    'Bothriospondylus':     (163, 157),  # 英国，牛津期
    'Brontosaurus':         (155, 148),  # 美国 Morrison，钦莫利—提通期
    'Cedarosaurus':         (137, 133),  # Yellow Cat 段（137–132.6）；Paluxy 组的是另一个种，不计入属级区间
    'Cetiosaurus':          (170, 163),  # 英国，巴通—卡洛夫期
    'Chromogisaurus':       (231, 229),  # 阿根廷 Ischigualasto，卡尼期
    'Diamantinasaurus':     (98, 95),    # 澳洲 Winton 组，森诺曼期
    'Dicraeosaurus':        (152, 145),  # 坦桑尼亚 Tendaguru，钦莫利—提通期
    'Dinheirosaurus':       (152, 145),  # 葡萄牙 Lourinhã，同期
    'Futalognkosaurus':     (90, 88),    # 阿根廷 Portezuelo，土伦—康尼亚克
    'Giraffatitan':         (152, 145),  # 坦桑尼亚 Tendaguru，钦莫利—提通期
    'Glacialisaurus':       (194, 188),  # 南极 Hanson 组，普林斯巴赫—托阿尔
    'Guaibasaurus':         (225, 216),  # 巴西 Caturrita 组，诺利期
    'Haplocanthosaurus':    (155, 148),  # 美国 Morrison，钦莫利—提通期
    'Isisaurus':            (70, 66),    # 印度 Lameta 组，马斯特里赫特期
    'Janenschia':           (152, 145),  # 坦桑尼亚 Tendaguru，钦莫利—提通期
    'Kotasaurus':           (196, 184),  # 印度 Kota 组下段（辛涅缪尔—普林斯巴赫）；原记 183–175 落在上段，与产出层位矛盾
    'Lapparentosaurus':     (168, 164),  # 马达加斯加 Isalo III，巴通期
    'Magyarosaurus':        (72, 66),    # 罗马尼亚 Hațeg，坎潘—马斯特里赫特
    'Melanorosaurus':(227, 200),  # PBDB 227.3–192.9（9 条，南非下艾略特组）  # 南非 Elliot 组下部，诺利—瑞替期
    'Nemegtosaurus':        (70, 66),    # 蒙古 Nemegt，马斯特里赫特期
    'Neuquensaurus':        (86, 72),    # 阿根廷 Anacleto—Allen，圣通—坎潘期
    'Nigersaurus':          (115, 110),  # 尼日尔 Elrhaz 组，阿普特—阿尔布
    'Opisthocoelicaudia':   (70, 66),    # 蒙古 Nemegt，马斯特里赫特期
    'Panphagia':            (231, 229),  # 阿根廷 Ischigualasto，卡尼期
    'Paralititan':          (99, 93),    # 埃及 Bahariya，森诺曼期
    'Patagotitan':          (101, 95),   # 阿根廷 Cerro Barcino，阿尔布—森诺曼
    'Phuwiangosaurus':     (130, 113),   # 泰国 Sao Khua（130–125）+ Khok Kruat（121.4–113.2）；旧值只取 Sao Khua
    'Rapetosaurus':         (72, 66),    # 马达加斯加 Maevarano，坎潘—马斯特里赫特
    'Rebbachisaurus':       (99, 93),    # 摩洛哥 Kem Kem，森诺曼期
    'Ruehleia':             (214, 204),  # 德国 Trossingen，诺利期
    'Sarahsaurus':          (196, 190),  # 美国 Kayenta 组，辛涅缪尔期
    'Saturnalia':           (233, 228),  # 巴西 Santa Maria 组，卡尼期
    'Sauropodopus':         (210, 100),  # 足迹属：晚三叠—早白垩的蜥脚类足迹
    'Sauroposeidon':        (115, 110),  # 美国 Antlers 组，阿普特—阿尔布
    'Supersaurus':          (155, 148),  # 美国 Morrison，钦莫利—提通期
    'Titanosaurus':         (70, 66),    # 印度 Lameta 组，马斯特里赫特期
    'Tornieria':            (152, 145),  # 坦桑尼亚 Tendaguru，钦莫利—提通期
    'Unaysaurus':           (225, 216),  # 巴西 Caturrita 组，诺利期
    'Wintonotitan':         (98, 95),    # 澳洲 Winton 组，森诺曼期

    # ══ 鸟臀类各支补全（2026-11-14）═════════════════════════════
    # 鸟脚类
    'Atlascopcosaurus':     (115, 108),  # 澳洲 Eumeralla 组，阿普特—阿尔布
    'Brachylophosaurus':    (77, 75),    # 美国 Judith River 组，坎潘期
    'Camptosaurus':         (155, 148),  # 美国 Morrison，钦莫利—提通期
    'Corythosaurus':        (77, 75),    # 加拿大 Dinosaur Park，坎潘期
    'Diluvicursor':         (115, 108),  # 澳洲 Eumeralla 组，阿普特—阿尔布
    'Dryosaurus':           (155, 148),  # 美国 Morrison，钦莫利—提通期
    'Fulgurotherium':       (100, 95),   # 闪电岭 Griman Creek；PBDB 5 条记录全在此组，原 115–108 是旧维多利亚归属（2026-11-15 改）
    'Hypacrosaurus':        (77, 68),    # 双药组 H. stebingeri 76.5–74 与马蹄谷组 H. altispinus 73–68；属级取并集（Horner & Currie 1994）
    'Hypsilophodon':       (155, 125),   # 英国 Wessex/Wealden（130–125）+ 西班牙 Villar del Arzobispo（154.8–143.1）；旧值只取英国
    'Iguanodontipus':       (150, 100),  # 足迹属：侏罗末—早白垩的鸟脚类足迹
    'Koshisaurus':          (127, 121),  # 日本 Kitadani 组，巴列姆—阿普特
    'Leaellynasaura':       (115, 108),  # 澳洲 Eumeralla 组，阿普特—阿尔布
    'Lurdusaurus':          (115, 110),  # 尼日尔 Elrhaz 组，阿普特—阿尔布
    'Maiasaura':            (77, 74),    # 美国 Two Medicine 组，坎潘期
    'Olorotitan':           (72, 66),    # 俄罗斯 Kundur，马斯特里赫特期
    'Orodromeus':           (77, 74),    # 美国 Two Medicine 组，坎潘期
    'Oryctodromeus':        (99, 95),    # 美国 Blackleaf 组，森诺曼期
    'Ouranosaurus':         (115, 110),  # 尼日尔 Elrhaz 组，阿普特—阿尔布
    'Prosaurolophus':       (77, 74),    # 加拿大 Dinosaur Park，坎潘期
    'Qantassaurus':         (115, 108),  # 澳洲，阿普特—阿尔布
    'Saurolophus':          (72, 68),    # 蒙古 Nemegt / 加拿大，马斯特里赫特早期
    'Telmatosaurus':        (72, 66),    # 罗马尼亚 Hațeg，坎潘—马斯特里赫特
    'Thescelosaurus':       (68, 66),    # 美国 Hell Creek，马斯特里赫特末期
    'Timimus':              (113, 95),   # 尤默拉组 + Griman Creek（PBDB 113.2–93.9，两处皆有；2026-11-15 改）
    'Trinisaura':           (72, 70),    # 南极 Snow Hill 岛，坎潘期
    'Zalmoxes':             (72, 66),    # 罗马尼亚 Hațeg，坎潘—马斯特里赫特
    # 基干鸟臀类
    'Eocursor':             (201, 193),  # 南非 Elliot 组下部，诺利—瑞替期
    'Heterodontosaurus':    (200, 190),  # 南非 Elliot 组，赫塘—辛涅缪尔
    'Lesothosaurus':        (200, 190),  # 南非 Elliot 组，赫塘—辛涅缪尔
    'Scelidosaurus':        (196, 190),  # 英国 Charmouth，辛涅缪尔期
    'Scutellosaurus':       (196, 190),  # 美国 Kayenta 组，辛涅缪尔期
    # 甲龙类
    'Antarctopelta':        (72, 70),    # 南极 Snow Hill 岛，坎潘期
    'Edmontonia':           (77, 68),    # 恐龙公园组 E. rugosidens（77–75）与马蹄谷组 E. longiceps（71–68）；属级取并集
    'Albertochampsa':       (77, 74),    # 加拿大 Dinosaur Park，坎潘期（Erickson 1972；单产地属，区间即组跨度）
    'Euoplocephalus':       (77, 74),    # 加拿大 Dinosaur Park，坎潘期
    'Gastonia':             (137, 133),  # Yellow Cat 段（137–132.6）；Poison Strip 的参证记录按段级格 121.4–100.5 不可靠，不采用
    'Polacanthus':          (130, 125),  # 英国 Wessex 组，巴列姆期
    'Struthiosaurus':       (84, 66),  # 奥地利 Grünbach 与西班牙 Vitoria（坎潘 84–72）+ 罗马尼亚 Sebeş / Râul Mare（马斯特里赫特 72–66）,    # 罗马尼亚 Hațeg，坎潘—马斯特里赫特
    'Tarchia':              (75, 68),    # 蒙古 Barun Goyot—Nemegt，坎潘—马斯特里赫特
    # 剑龙类
    'Dacentrurus':          (155, 145),  # 英国 / 葡萄牙，钦莫利—提通期
    'Kentrosaurus':         (152, 145),  # 坦桑尼亚 Tendaguru，钦莫利—提通期
    'Miragaia':             (152, 145),  # 葡萄牙 Lourinhã，钦莫利—提通期
    # 角龙类
    'Centrosaurus':         (77, 75),    # 加拿大 Dinosaur Park，坎潘期
    'Einiosaurus':          (77, 74),    # 美国 Two Medicine 组，坎潘期
    'Leptoceratops':        (68, 66),    # 加拿大 Scollard，马斯特里赫特末期
    'Pachyrhinosaurus':     (72, 68),    # 加拿大 Horseshoe Canyon，马斯特里赫特早期
    'Pentaceratops':        (75, 73),    # 美国 Kirtland / Fruitland，坎潘期
    'Styracosaurus':        (77, 75),    # 加拿大 Dinosaur Park，坎潘期

    # ══ 翼龙类补全（2026-11-14）═════════════════════════════════
    'Alanqa':               (99, 93),    # 摩洛哥 Kem Kem，森诺曼期
    'Anhanguera':           (112, 108),  # 巴西 Santana 组，阿尔布期
    'Anurognathus':         (152, 148),  # 德国 Solnhofen，提通期
    'Azhdarcho':           (92, 83),   # 乌兹别克 Bissekty（92–90）+ 塔吉克 Yalovach（85.7–83.6）；旧值只取 Bissekty
    'Campylognathoides':    (183, 178),  # 德国 Holzmaden，托阿尔期
    'Darwinopterus':        (161, 158),  # 燕辽髫髻山组，牛津期
    'Dimorphodon':          (196, 190),  # 英国 Lyme Regis，辛涅缪尔期
    'Dorygnathus':          (183, 178),  # 德国 Holzmaden，托阿尔期
    'Dsungaripterus':       (125, 120),  # 中国准噶尔，阿普特期
    'Eudimorphodon':        (215, 204),  # 意大利，诺利期
    'Europejara':           (130, 125),  # 西班牙，巴列姆期
    'Germanodactylus':      (152, 148),  # 德国 Solnhofen，提通期
    'Hatzegopteryx':        (72, 66),    # 罗马尼亚 Hațeg，坎潘—马斯特里赫特
    'Istiodactylus':        (130, 125),  # 英国 Wessex 组，巴列姆期
    'Jeholopterus':         (125, 122),  # 燕辽义县组，阿普特期
    'Nemicolopterus':       (122, 120),  # 燕辽九佛堂组，阿普特期
    'Nurhachius':           (122, 120),  # 燕辽九佛堂组，阿普特期
    'Nyctosaurus':          (86, 84),    # 美国 Niobrara，圣通期
    'Pterodactylus':        (152, 148),  # 德国 Solnhofen，提通期
    'Pterodaustro':         (105, 100),  # 阿根廷，阿尔布期
    'Quetzalcoatlus':       (68, 66),    # 美国 Javelina 组，马斯特里赫特末期
    'Scaphognathus':        (152, 148),  # 德国 Solnhofen，提通期
    'Sinopterus':           (122, 120),  # 燕辽九佛堂组，阿普特期
    'Tapejara':             (112, 108),  # 巴西 Santana 组，阿尔布期
    'Tharsis':              (152, 148),  # 德国 Solnhofen，提通期
    'Tropeognathus':        (112, 108),  # 巴西 Santana 组，阿尔布期
    'Tupuxuara':            (112, 108),  # 巴西 Santana 组，阿尔布期
    'Zhejiangopterus':      (85, 80),    # 中国浙江，圣通—坎潘期
    'Zhenyuanopterus':      (125, 122),  # 燕辽义县组，阿普特期

    # ══ 鳄形类补全（2026-11-14）═════════════════════════════════
    'Allodaposuchus':       (72, 66),    # 罗马尼亚 Hațeg，坎潘—马斯特里赫特
    'Araripesuchus':        (115, 66),   # 南美 / 非洲 / 马达加斯加，阿普特—马斯特里赫特（下限由马达加斯加的 A. tsangatsangana 拉到 K-Pg，Turner 2006）
    'Armadillosuchus':      (90, 80),    # 巴西 Bauru 组，土伦—圣通
    'Atoposaurus':          (152, 145),  # 德国，钦莫利—提通期
    'Baurusuchus':          (90, 80),    # 巴西 Bauru 组，土伦—圣通
    'Bernissartia':        (130, 93),   # 比利时 Bernissart（模式产地，130–125）+ 英国 Wessex + 西班牙 Morella + 美国 Cedar Mountain + 德州 Lewisville（100.5–93.9）；PBDB 39 条跨欧美
    'Brachychampsa':       (79, 66),   # 北美西部，坎潘—马斯特里赫特；PBDB 93.9–63.4，Judith River 与 Menefee 均有记录
    'Chimaerasuchus':       (125, 120),  # 中国，阿普特期
    'Deinosuchus':          (80, 73),    # 北美西部，坎潘期
    'Dyrosaurus':           (99, 93),    # 北非，森诺曼期
    'Goniopholis':          (168, 84),  # 欧洲，钦莫利—提通期
    'Hesperosuchus':        (221, 210),  # 美国 Chinle，诺利期
    'Isisfordia':           (104, 95),   # 温顿组下部（Isisford，晚阿尔布 104–100）+ Griman Creek（100–96）；2026-11-15 延到 95
    # ── 大洋洲（澳洲，2026-11-15 第 12 轮）──────────────────────────────
    # 区间口径：按单元的实测年龄，不按 PBDB 的阶级格。温顿组上部 96–92、
    # 尤默拉组 115–110、Griman Creek 组 100–96（Steropodon 按 100.2–96.6）。
    'Savannasaurus':       (96, 92),    # 温顿组（Poropat et al. 2016）
    'Confractosuchus':     (96, 92),    # 温顿组（森诺曼—土伦；标本层位约 93 Ma，White et al. 2022）
    'Ferrodraco':          (96, 92),    # 温顿组，森诺曼（Pentland et al. 2019）
    'Galleonosaurus':      (125, 118),  # Wonthaggi 组（Herne et al. 2019）
    'Ausktribosphenos':    (126, 121),  # Wonthaggi 组 Flat Rocks（Rich et al. 1997）
    'Corriebaatar':        (126, 121),  # Wonthaggi 组（Rich et al. 2009）
    'Kryoparvus':          (126, 121),  # Wonthaggi 组（Rich et al. 2020）
    'Serendipaceratops':   (121, 119),  # Wonthaggi 组上部（Rich & Vickers-Rich 2003）
    'Teinolophos':         (126, 121),  # Wonthaggi 组（Rich et al. 1999）
    'Garbina':             (168, 160),  # 昆士兰 Walloon 煤系（模式产地；PBDB 的 Broome 记录未采）
    'Australotitan':       (96, 92),    # 温顿组南部（Hocknull et al. 2021）
    'Kunbarrasaurus':      (106, 103),  # Allaru 泥岩（Leahy et al. 2015）
    'Austrosaurus':        (104, 100),  # Allaru 泥岩（Longman 1933；Coombs & Molnar 1981）
    'Bishops':             (115, 110),  # 尤默拉组（Rich et al. 2020）
    'Kryoryctes':          (115, 110),  # 尤默拉组
    'Sundrius':            (115, 110),  # 尤默拉组
    'Fostoria':            (100, 96),   # Griman Creek 组
    'Rapator':             (100, 96),   # Griman Creek 组
    'Weewarrasaurus':      (100, 96),   # Griman Creek 组
    'Kollikodon':          (100, 96),   # Griman Creek 组
    'Stirtodon':           (100, 96),   # Griman Creek 组
    'Spoochelys':          (100, 96),   # Griman Creek 组
    'Steropodon':          (100, 96),   # Griman Creek 组（原 (110,100) 偏早，改到实测层位）

    # ══ 非洲第一批：马埃瓦拉诺组（马达加斯加，晚马斯特里赫特）══════════════
    # 含化石层位是 Anembalemba 段上部，晚马斯特里赫特 70.6–66 Ma（Rogers et al.
    # 2007 据 Berivotra 组磁性地层把顶界定在 Chron 30N/29R 转换，约 65.8 Ma）；
    # 组级跨度 72–66。单产地属取 70–66，与生物群 ma（72–66）不逐位相同，避免
    # 把「属年代」退回成「组年代」。
    'Mahajangasuchus':     (70, 66),    # Maevarano（enwiki taxobox 70–66；Buckley & Brochu 1999）
    'Miadanasuchus':       (70, 66),    # Maevarano（Simons & Buckley 2009）；Ankazomihaboka 组材料或早到康尼亚克
    'Adinophis':           (70, 66),    # Maevarano（Pritchard et al. 2014）
    'Indophis':            (70, 66),    # Maevarano（Pritchard et al. 2014）；模式种在印度 Intertrappean（马斯特里赫特）
    'Kelyophis':           (70, 66),    # Maevarano（enwiki taxobox 70–66；Laduke et al. 2010）
    'Menarana':            (70, 66),    # Maevarano（enwiki taxobox 70–66；Laduke et al. 2010）
    'Konkasaurus':         (70, 66),    # Maevarano（Krause et al. 2003）
    'Kinkonychelys':       (70, 66),    # Maevarano（enwiki taxobox 70.6–66）
    'Sahonachelys':        (70, 66),    # Maevarano（enwiki taxobox 70–66；Joyce et al. 2021）
    'Sokatra':             (70, 66),    # Maevarano（enwiki taxobox 70.6–66；Gaffney & Krause 2011）
    'Adalatherium':        (70, 66),    # Maevarano（enwiki taxobox 70–66；Krause et al. 2020）
    'Vintana':             (70, 66),    # Maevarano（enwiki taxobox 70.6–66；Krause et al. 2014）
    'Lavanify':            (71, 66),    # Maevarano（Krause et al. 1997：约 71–66）
    'Vorona':              (70, 66),    # Maevarano（Forster et al. 1996）
    'Falcatakely':         (70, 66),    # Maevarano（O'Connor et al. 2020：约 68–70）
    'Vahiny':              (70, 66),    # Maevarano（Curry Rogers & Wilson 2014）

    # ══ 大洋洲第四批：Toolebuc 段（Eromanga 盆地，晚阿尔布）══════════════════
    # 依据 Poropat et al. 2023 附录表 A9/A10。Toolebuc 沉积期为 104.3–100.5 Ma
    # （Thapunngaka 原文给的区间），其余三个按该段记。
    'Nanantius':           (104, 100),  # Toolebuc（晚阿尔布）；enwiki taxobox 给 ~112–100（含更早的阿尔布记录）
    'Aussiedraco':         (105, 104),  # Toolebuc（enwiki taxobox 105–104）
    'Mythunga':            (104, 100),  # Toolebuc（晚阿尔布）
    'Thapunngaka':         (104, 100),  # Toolebuc（原文 104.3–100.5）

    # ══ 非洲第二辑：凯姆凯姆群（摩洛哥，森诺曼）══════════════════════════════
    # 群的时代取 100–94（Sereno et al. 1996 以来通用的森诺曼区间）。单产地属
    # 与生物群同跨度会被审计标为「疑似未解绑」的**低优先**项（窗口 6 Myr ≤ 10），
    # 这在 SOP 里是允许的：只产自该组时区间相同是正常的。
    'Hamadasuchus':        (105, 94),   # 凯姆凯姆群（enwiki: Albian–Cenomanian）
    'Elosuchus':           (100, 94),   # 摩洛哥 / 尼日尔 / 阿尔及利亚，森诺曼
    'Aegisuchus':          (98, 93),    # 凯姆凯姆群（enwiki taxobox 98–93）
    'Laganosuchus':        (100, 94),   # 摩洛哥与尼日尔，森诺曼（enwiki 记 ~95）
    'Galianemys':          (100, 94),   # 凯姆凯姆群
    'Lapparentophis':      (105, 94),   # 阿尔及利亚—摩洛哥，?阿尔布—森诺曼
    'Norisophis':          (100, 94),   # 凯姆凯姆群，森诺曼
    'Oumtkoutia':          (100, 94),   # 凯姆凯姆群，森诺曼
    'Apatorhamphus':       (100, 94),   # 凯姆凯姆群，森诺曼
    'Leptostomia':         (105, 94),   # Ifezouane 组，?阿尔布—森诺曼
    'Nicorhynchus':        (105, 93),   # 英国 + 摩洛哥，阿尔布—土伦（enwiki 105–92.5）
    # ══ 非洲第三辑：埃奇卡组（尼日尔）══════════════════════════════════
    'Rugops':              (98, 93),    # Echkar 组（enwiki 记 ~95 Ma；单产地属取组跨度）
    'Fortignathus':        (105, 94),   # Echkar / Farak 组，阿尔布—森诺曼
    # ══ 非洲第四辑：巴哈里亚组（埃及）══════════════════════════════════
    'Tameryraptor':        (100, 94),   # 巴哈里亚组，森诺曼
    'Stomatosuchus':       (100, 94),   # 巴哈里亚组（enwiki taxobox 100–94）
    'Aegyptosuchus':       (100, 94),   # 巴哈里亚组（enwiki taxobox 100.5–93.9）
    # ══ 非洲第五辑：埃尔哈兹组（尼日尔，阿普特—阿尔布）══════════════════
    'Afromimus':           (115, 110),  # Elrhaz 组（enwiki 记 ~112）
    'Elrhazosaurus':       (115, 110),  # Elrhaz 组（enwiki 记 ~115）
    'Eocarcharia':         (115, 110),  # Elrhaz 组（enwiki 记 ~112）
    'Anatosuchus':         (115, 110),  # Elrhaz 组（Aptian–Albian）
    'Stolokrosuchus':      (115, 110),  # Elrhaz 组（Aptian–Albian）
    'Francemys':           (115, 110),  # Elrhaz 组
    'Taquetochelys':       (115, 110),  # Elrhaz 组
    'Teneremys':           (115, 110),  # Elrhaz 组
    # ══ 非洲第六辑：坦达古鲁组（坦桑尼亚）══════════════════════════════
    'Veterupristisaurus':  (154, 150),  # 坦达古鲁组（enwiki 154–150）
    'Wamweracaudia':       (155, 145),  # 坦达古鲁组（enwiki 155–145）
    'Tendaguripterus':     (151, 148),  # 坦达古鲁组（enwiki 151–148）
    'Brancatherulum':      (152, 145),  # 坦达古鲁组，启莫里—提通
    'Staffia':             (152, 145),  # 坦达古鲁组
    'Tendagurodon':        (152, 145),  # 坦达古鲁组
    'Tendagurutherium':    (152, 145),  # 坦达古鲁组
    # ══ 非洲第七辑：加卢拉组与瓦迪米尔克组 ═══════════════════════════
    'Mnyamawamtuka':       (100, 95),   # 加拉拉组 Mtuka 段；古地磁定 ~100 Ma（Widlansky et al. 2018），enwiki 的 110 起是旧估计
    'Kababisha':           (100, 94),   # 瓦迪米尔克组，森诺曼
    'Krebsophis':          (100, 94),   # 瓦迪米尔克组，森诺曼
    'Nubianophis':         (100, 94),   # 瓦迪米尔克组，森诺曼
    # ══ 亚洲开篇：下沙溪庙组（四川自贡）══════════════════════════════
    'Angustinaripterus':   (170, 160),  # 下沙溪庙组，中侏罗
    'Bashanosaurus':       (167, 164),  # 云阳下沙溪庙组（原文 166±1.5 Ma）
    'Sinobrachyops':       (170, 160),  # 下沙溪庙组，中侏罗
    'Sunosuchus':          (165, 155),  # 中国 / 吉尔吉斯 / 泰国，中侏罗—早白垩（enwiki 165–140）
    'Bashuchelys':         (170, 160),  # 下沙溪庙组
    'Protoxinjiangchelys': (170, 160),  # 四川盆地早—晚侏罗（enwiki 180–156，取与本单元相交段）
    'Sichuanchelys':       (168, 160),  # 下沙溪庙组
    'Bienotheroides':      (168, 150),  # 下沙溪庙 168–160 + 石树沟 164–158 + 蒙古 Shar Teg（约 155–150）；旧值只到 160，把后两处排除了,  # 中—上侏罗（enwiki 172–146，取与本单元相交段）
    'Polistodon':          (168, 161),  # 下沙溪庙组（enwiki 172–161）
    # ══ 亚洲第二辑：上沙溪庙组（四川）══════════════════════════════════
    'Hsisosuchus':         (168, 155),  # 中—晚侏罗（enwiki: Middle-Late Jurassic）
    'Sichuanosuchus':      (161, 100),  # 晚侏罗—早白垩（enwiki 150–100.5，模式种在晚侏罗）
    'Chengyuchelys':       (168, 145),  # 中—晚侏罗（下段 C. zigongensis → 上段 C. baenoides；PBDB 末点 143.1 是跨 J/K 的粗格，取 145）
    'Hongkongochelys':     (161, 155),  # 上沙溪庙组（晚侏罗；单产地属）
    'Tienfuchelys':        (163, 157),  # 上沙溪庙组（PBDB 该产地 163.5–157.3，牛津期）
    'Sinaspideretes':      (161.2, 155.7),  # 上沙溪庙组（enwiki taxobox 原值）
    'Shuotherium':         (167, 148),  # 中—晚侏罗（enwiki 167.3–148.4）

    'Kaprosuchus':          (99, 93),    # 尼日尔 Echkar 组，森诺曼期（原先误记 115–110）
    'Leidyosuchus':         (77, 68),    # 北美，坎潘—马斯特里赫特早期
    'Libycosuchus':         (99, 93),    # 埃及 Bahariya，森诺曼期
    'Nannosuchus':          (145, 140),  # 英国，贝里亚斯—凡兰吟
    'Neuquensuchus':        (86, 80),    # 阿根廷，圣通期
    'Notosuchus':           (86, 80),    # 阿根廷，圣通期
    'Orthosuchus':          (200, 190),  # 南非 Elliot 组，赫塘—辛涅缪尔
    'Pakasuchus':           (100, 95),   # 加拉拉组 Mtuka 段；原按阿普特—阿尔布（115–108）记，古地磁把该段定为 ~100 Ma
    'Pholidosaurus':        (145, 140),  # 英国，贝里亚斯—凡兰吟
    'Sarcosuchus':          (120, 94),   # 尼日尔 Elrhaz 120–113 + 摩洛哥 Kem Kem（Gara Sbaa/Ifezouane）100–94
    'Simosuchus':           (72, 66),    # 马达加斯加 Maevarano，坎潘—马斯特里赫特
    'Sphagesaurus':         (90, 80),    # 巴西 Bauru 组，土伦—圣通
    'Sphenosuchus':         (200, 190),  # 南非 Elliot 组，赫塘—辛涅缪尔
    'Terminonaris':         (95, 90),    # 北美，森诺曼—土伦
    'Terrestrisuchus':      (210, 204),  # 英国，瑞替期
    'Theriosuchus':         (168, 140),  # 英国巴通（Kirtlington）—Purbeck；新疆齐古组柳树沟另有记录（Averianov et al. 2016），旧值 150 起把中侏罗记录排除了
    'Thoracosaurus':        (68, 66),    # 北美 / 欧洲，马斯特里赫特末期

    # ══ 哺乳形类补全（2026-11-14）═════════════════════════════════
    'Akidolestes':          (125, 122),  # 燕辽义县组，阿普特期
    'Asioryctes':           (80, 75),    # 蒙古 Djadokhta，坎潘期
    'Deltatheridium':       (80, 75),    # 蒙古 Djadokhta，坎潘期
    'Didelphodon':          (68, 66),    # 美国 Hell Creek，马斯特里赫特末期
    'Docodon':              (155, 148),  # 美国 Morrison，钦莫利—提通期
    'Eomaia':               (125, 122),  # 燕辽义县组，阿普特期
    'Fruitafossor':         (155, 148),  # 美国 Morrison，钦莫利—提通期
    'Gobiconodon':          (130, 100),  # 蒙古 / 中国，巴列姆—阿尔布
    'Hadrocodium':          (196, 190),  # 云南禄丰，辛涅缪尔期
    'Haldanodon':           (155, 148),  # 葡萄牙 Guimarota，钦莫利—提通期
    'Henkelotherium':       (155, 148),  # 葡萄牙 Guimarota，钦莫利—提通期
    'Indotherium':          (196, 184),  # 印度 Kota 组下段；含被并掉的 Indozostrodon simpsoni（Prasad et al. 2006）
    'Indozostrodon':        (196, 184),  # = Indotherium pranhitai 的次异名（Prasad et al. 2006），已从单元撤出
    'Jeholodens':           (125, 122),  # 燕辽义县组，阿普特期
    'Kotatherium':          (196, 184),  # 印度 Kota 组下段（辛涅缪尔—普林斯巴赫）
    # ── 印度科塔组补遗（下段 ~196–184 / 上段 ~182–174）──────────────
    # 依据 Bandyopadhyay & Roy Chowdhury 1996、Bandyopadhyay & Sengupta 2006：
    # 下段含蜥脚类与楔齿蜥，上段才算托阿尔。上段鱼类与西欧托阿尔期可对比。
    'Rebbanasaurus':       (196, 184),   # 下段
    'Godavarisaurus':      (196, 184),   # 下段
    'Bharatagama':         (196, 184),   # 下段
    'Paikasisaurus':       (196, 184),   # 下段
    'Paikasigudodon':      (182, 174),   # 上段（原名 Kotatherium yadagirii）
    'Trishulotherium':     (182, 174),   # 上段
    'Nakunodon':           (182, 174),   # 上段
    'Gondtherium':         (182, 174),   # 上段
    'Godavariodon':        (182, 174),   # 上段
    'Indobaatar':          (182, 174),   # 上段
    'Indochelys':          (182, 174),   # 上段
    # ── 摩洛哥 Toundoute 陆相层（托阿尔—早阿伦期）──────────────────
    'Tazoudasaurus':       (183, 174),
    'Berberosaurus':       (183, 174),
    # ── 西班牙拉斯奥亚斯（巴列姆 130–125）────────────────────────
    'Concavenator':        (130, 125),
    'Pelecanimimus':       (130, 125),
    'Eoalulavis':          (130, 125),
    'Crusafontia':         (130, 125),
    'Eobaatar':          (126, 110),  # 西班牙 Camarillas（晚巴列姆 126–121）+ 蒙古 Dzunbain（阿普特 120–110）,  # **真值 130–110**（西班牙 Camarillas/Artoles/Blesa + 英国 Wessex + 蒙古 Dzunbain）；Dzunbain 无单元，扩到 110 会铺到 108 帧
    'Galveodon':           (130, 125),
    'Hoyalacerta':         (130, 125),
    'Jucaraseps':          (130, 125),
    'Meyasaurus':          (130, 125),
    'Scandensia':          (130, 125),
    'Hoyasemys':           (130, 125),
    'Cassissuchus':        (130, 125),
    'Montsecosuchus':      (130, 125),
    'Sabresuchus':         (126, 66),  # 西班牙 La Huérguina / Camarillas（晚巴列姆 126–121）+ 罗马尼亚 Sînpetru / Densuș-Ciula / Pui（马斯特里赫特 72–66）；旧值只取西班牙,
    'Unasuchus':           (130, 125),
    'Gracilibatrachus':    (130, 125),
    'Hylaeobatrachus':     (130, 125),
    'Iberobatrachus':      (130, 125),
    'Valdotriton':         (130, 125),
    'Wealdenbatrachus':    (130, 125),
    # ── 葡萄牙吉马罗塔（启莫里 155–150）──────────────────────────
    'Aviatyrannis':        (155, 150),
    'Lourinhasaurus':      (155, 150),
    'Knoetschkesuchus': (155, 148),  # 属级并集：Alcobaça 155–150 + 德国 Süntel 152–149 + Lourinhã 152–148（PBDB 给 152.2–145.1，但 145 端点在 143 帧溢出 0.5 Myr，触发跨块 fill，故取库内单元下界 148）
    'Lisboasaurus':        (155, 150),
    'Marmoretta':        (168, 149),  # 属级并集：**模式种 M. oxoniensis 产英国 Forest Marble 与 Kilmaluag（巴通 168–166）** + 葡萄牙 Alcobaça 155–149；原收在 155–150 等于把模式种产地排除在外
    'Saurillodon':         (155, 150),
    'Portugalophis':       (155, 150),
    'Platychelys':    (157, 149),  # 属级并集：瑞士 Reuchenette 157–152 + 德国 Solnhofen/Painten 152–149 + 葡萄牙 Alcobaça 155–150；Reuchenette 单元已建（bt_reuchenette）
    'Peltochelys':         (155, 150),
    'Craspedochelys':      (155, 150),
    'Dryolestes':       (155, 150),  # **真值 156–148**（美国 Morrison + 葡萄牙 Alcobaça）；写 156 会让 158 帧的 5 Myr 窗口擦到 156 端点、进而触发 9 个跨块 fill 假节点，故收到 155–150
    'Guimarotodus':        (155, 150),
    'Krebsotherium':       (155, 150),
    'Drescheratherium':    (155, 150),
    'Nanolestes':          (155, 150),
    'Paulchoffatia':       (155, 150),
    'Kuehneodon':          (155, 150),
    'Guimarotodon':        (155, 150),
    'Henkelodon':          (155, 150),
    'Kielanodon':          (155, 150),
    'Meketibolodon':       (155, 150),
    'Meketichoffatia':     (155, 150),
    'Parachoffatia':       (155, 150),
    'Plesiochoffatia':     (155, 150),
    'Pseudobolodon':       (155, 150),
    'Renatodon':           (155, 150),
    'Bathmochoffatia':     (155, 150),
    'Proalbionbaatar':     (155, 150),
    # ── 英国巴通期 Forest Marble / Kilmaluag（168–165）──────────────
    'Amphitherium':        (168, 165),
    'Balnealacerta':       (168, 165),
    'Bellairsia':          (168, 165),
    'Borealestes':         (168, 165),
    'Cardiodon':           (168, 165),
    'Cyrtlatherium':       (168, 165),
    'Eodiscoglossus':      (168, 110),   # 英国 Forest Marble（168–165，E. oxoniensis）+ 西班牙 + 蒙古 Dzunbain（119.6–110.1）；属级是两种的并集
    'Eophis':              (168, 165),
    'Hahnotherium':        (168, 165),
    'Kermackodon':         (168, 165),
    'Krusatodon':          (168, 165),
    'Marmorerpeton':       (168, 165),
    'Oxiella':             (168, 165),
    'Palaeoxonodon':       (168, 165),
    'Paritatodon':         (168, 161.5),
    'Phascolotherium':     (168, 165),
    'Simpsonodon':         (168, 161.5),
    'Stereognathus':       (168, 113),
    'Stylidens':           (168, 165),
    'Wareolestes':         (168, 165),
    'Woodeatonia':         (168, 165),
    'Ceoptera':            (168, 165),
    'Eileanchelys':        (168, 165),
    # ── 蒙古 Dzunbain 组（阿普特 120–110）────────────────────────
    'Arginbaatar':         (120, 110),
    'Arguimus':            (120, 110),
    'Gobiotheriodon':      (120, 110),
    'Hovurlestes':         (120, 110),
    'Kielantherium':       (120, 110),
    'Monobaatar':          (120, 110),
    'Prokennalestes':      (120, 110),
    'Gurvelus':            (120, 110),
    'Hoburogekko':         (120, 110),
    'Hodzhakulia':         (120, 110),
    'Khereidia':           (120, 110),
    'Naimanosaurus':       (120, 110),
    'Palaeoxanta':         (120, 110),
    'Paradorsetisaurus':   (120, 110),
    'Kirgizemys':          (137, 94),   # 中亚多组：Murtoi 137–133 + Alamyshik 113–106 + Khuren Dukh 110–100 + Khodzhakul 100–94（原 120–110 只覆盖其中一段）
    # 埃尔金（228–216）5 属；PBDB 只有阶粗格 237–205.7，按 Lossiemouth 砂岩实测跨度记。
    'Saltopus':            (228, 216),
    'Scleromochlus':       (228, 216),
    'Erpetosuchus':        (228, 216),
    'Leptopleuron':        (228, 216),
    'Brachyrhinodon':      (228, 216),
    # 赣州河口群（72–66）4 属
    'Yubaatar':            (72, 66),
    'Erythrobaatar':       (72, 66),
    'Eurycephalosuchus':   (72, 66),
    'Yechilacerta':        (72, 66),
    # 中沟组
    'Gansubatrachus':      (113, 106),
    # 批次 1：贝斯克提 3 属（土仑 94–90）+ 特罗辛根 1 + 哈采格 1
    'Dzharatitanis':       (94, 90),
    'Ulughbegsaurus':      (94, 90),
    'Dzharaonyx':          (94, 90),
    'Tuebingosaurus':      (214, 204),   # 特罗辛根组实测跨度（单产地）
    'Transylvanosaurus':   (72, 66),     # 哈采格盆地（单产地）
    # 批次 2：六个组的属级区间（单产地属取组跨度；多产地按 PBDB）
    'Coahuilasaurus':      (74, 72), 'Tlatolophus': (73, 72), 'Latirhinus': (73, 72),
    'Velafrons':           (73, 72), 'Paraxenisaurus': (73, 72), 'Mexidracon': (73, 72),
    'Menefeeceratops':     (78, 75), 'Ornatops': (78, 75), 'Dynamoterror': (78, 75), 'Invictarx': (78, 75),
    'Tamarro':             (68, 66), 'Calvarius': (68, 66), 'Pararhabdodon': (68, 66),
    'Hypnovenator':        (112, 106), 'Sasayamagnomus': (112, 106), 'Tambatitanis': (112, 106),
    'Sasayamamylos':       (112, 106),
    'Mbiresaurus':         (220, 210), 'Musankwa': (220, 210),
    'Protathlitis':        (130, 125), 'Garumbatitan': (130, 125), 'Morelladon': (130, 125),
    'Vallibonavenatrix':   (130, 125), 'Eodortoka': (130, 125),
    # 批次 3：西班牙 4 组 + 日本 3 组（单产地属取组跨度）
    'Fylax':               (67, 66), 'Rhabdodon': (72, 66), 'Portellsaurus': (130, 125),
    'Qunkasaura':          (72, 66), 'Ampelosaurus': (72, 66), 'Lirainosaurus': (72, 66),
    'Lohuecotitan':        (72, 66), 'Foxemys': (72, 66), 'Iberoccitanemys': (72, 66),
    'Musturzabalsuchus':   (72, 66), 'Abditosaurus': (68, 66), 'Hainina': (68, 66),
    'Riojavenatrix':       (125, 121),
    'Fukuisaurus':         (127, 121), 'Fukuititan': (127, 121), 'Fukuipteryx': (127, 121),
    'Symmetrolestes':      (127, 121), 'Tyrannomimus': (127, 121),
    'Yamatosaurus':        (72, 66), 'Paralitherizinosaurus': (94, 90),
    'Mesodermochelys':     (94, 66),   # 属级并集：北海道尾白内组 94–90 + 兵库黄田组 72–66
    'Mongolostegus':       (120, 110),
    'Shamosaurus':         (120, 110),
    # 2026 批次 6：辽宁海房沟组（166–160）
    'Megacauda': (166, 160),
    # 2026 批次 6：河北南园组（155–145）
    'Yuezhuornis': (155, 145),
    # 2026 批次 6：印度提基组（228–216）
    'Rewasaurus': (228, 216),
    # 2026 批次 6：意大利弗尔尼白云岩组（216–210）
    'Simonettoia': (216, 210),
    # 2026 批次 5：韩国一城山组（113–94）
    'Doolysaurus': (113, 94),
    # 2026 批次 5：西班牙卡斯特里略德拉雷纳组（126–120）
    'Foskeia': (126, 120),
    # 2026 批次 5：吉林嫩江组（84–72）
    'Changchunerpeton': (84, 72),
    # 2026 批次 4：英国剑桥绿砂岩（100–94）
    'Hintighernia': (100, 94), 'Ornithostoma': (100, 94),
    # 2026 批次 4：奥匈群岛（切赫班亚 86–84 + 戈萨 84–80）
    'Ajkaceratops': (86, 84), 'Hungarobatrachus': (86, 84), 'Mochlodon': (86, 80),
    'Caenagnathasia':      (94, 90),   # 贝斯克提组 94–90 + 二连达布苏组 96–90
    'Augustynolophus':     (72, 66),  # 美国加州莫雷诺组（马斯特里赫特）
    'Canardia':            (72, 66),  # 法国阿列日奥扎斯泥灰岩（马斯特里赫特）
    'Normanniasaurus':     (110, 106),  # 法国诺曼底铁质砾岩（阿尔布期）
    'Tastavinsaurus':      (122, 119),  # 西班牙特鲁埃尔塞尔特组（晚巴列姆—早阿普特）
    'Boreonykus':          (75, 73),  # 加拿大阿尔伯塔瓦皮提组（坎帕期）
    'Huehuecanauhtlus':    (86, 84),  # 墨西哥格雷罗库察马拉组（桑托期）
    'Crittendenceratops':  (76, 72),  # 美国亚利桑那克里滕登堡组（坎潘期）
    'Sarcosaurus':         (201, 199),  # 英国莱斯特蓝灰岩组（赫塘—辛涅缪尔）
    'Balaur':              (72, 66),  # 罗马尼亚哈采格盆地登苏什-丘拉组（马斯特里赫特）
    'Paludititan':         (72, 66),  # 同盆地 Râul Mare 组（马斯特里赫特）
    'Lusovenator':         (152, 143),  # 葡萄牙洛里尼扬群 Praia da Amoreira-Porto Novo 组（晚侏罗）
    'Niobrarasaurus':      (87, 83),  # 美国堪萨斯尼奥布拉拉白垩（桑托—早坎潘）
    'Lophorhothon':        (86, 82),  # 美国阿拉巴马摩尔维尔白垩（桑托—早坎潘）
    'Eotrachodon':         (86, 83),  # 同组
    'Texasetes':           (106, 100),  # 美国德州波波组（阿尔布期）
    'Koreanosaurus':       (84, 80),  # 韩国宝城仙所砾岩（坎潘期）
    'Kerberosaurus':       (72, 66),  # 俄罗斯阿穆尔乌杜尔坎组（马斯特里赫特）
    'Magnapaulia':         (76, 72),  # 墨西哥下加州埃尔加约组（晚坎潘）
    'Yamaceratops':        (86, 84),  # 蒙古东戈壁贾夫赫兰特组（桑托期）
    'Albinykus':           (86, 84),  # 同组
    'Kulindadromeus':      (168, 165),  # 俄罗斯外贝加尔乌库列伊组（巴通期）
    'Thanatotheristes':    (80, 77),  # 加拿大阿尔伯塔福尔莫斯特组 Herronton 砂岩段（早坎潘）
    'Colepiocephale':      (80, 77),  # 同组
    'Xenoceratops':        (80, 77),  # 同组
    'Malawisaurus':        (122, 113),  # 马拉维姆瓦卡松古提恐龙层（巴列姆—阿普特）
    'Karongasaurus':       (122, 113),  # 同组
    'Malawisuchus':        (122, 113),  # 同组
    'Eustreptospondylus':  (165, 161),  # 英国牛津 Summertown 的牛津黏土组（卡洛夫期）
    'Metriacanthosaurus':  (162, 159),  # 英国韦茅斯牛津黏土组（牛津期）
    'Loricatosaurus':      (165, 161),  # 英国彼得伯勒段牛津黏土组（卡洛夫期）
    'Sarcolestes':         (165, 161),  # 同组
    'Cetiosauriscus':      (165, 161),  # 英国彼得伯勒段牛津黏土组（卡洛夫期）
    'Nothronychus':        (94, 90),  # 美国新墨西哥莫雷诺山组（土仑）与犹他 Tropic Shale
    'Zuniceratops':        (94, 90),  # 同组
    'Suskityrannus':       (94, 90),  # 同组
    'Jeyawati':            (94, 90),  # 同组
    'Edowa':               (94, 90),  # 同组
    'Asiaceratops':        (100, 94),  # 乌兹别克克孜勒库姆霍贾库尔组（森诺曼）
    'Itemirus':            (94, 90),  # 乌兹别克比塞克提组（土仑）
    'Turanoceratops':      (94, 90),  # 同组
    'Hungarosaurus':       (86, 84),  # 匈牙利切赫班亚铝土矿（桑托期）
    'Dracovenator':        (201, 193),  # 南非上艾略特组（赫塘期）
    'Ignavusaurus':        (201, 193),  # 莱索托上艾略特组（赫塘期）
    'Archaeodontosaurus':  (168, 165),  # 马达加斯加伊萨洛组 IIIb（巴通期）
    'Narindasaurus':       (168, 165),  # 马达加斯加 Isalo III（巴通期）；PBDB 168.2–165.3，取整
    'Ambondro':            (168, 165),  # 马达加斯加 Isalo IIIb；PBDB 168.2–165.3，单点记录取整到阶
    'Razanandrongobe':     (168, 165),  # 马达加斯加 Isalo IIIb；PBDB 168.2–165.3，2 条记录
    'Dahalokely':          (94, 89),    # 马达加斯加 Ambolafotsy；PBDB 93.9–89.8（土伦阶），取整
    'Demandasaurus':       (126, 120),  # 西班牙布尔戈斯卡斯特里略德拉雷纳组（巴列姆—阿普特）
    'Delapparentia':       (126, 121),  # 西班牙特鲁埃尔卡马里利亚斯组（巴列姆）
    'Choyrodon':           (110, 100),  # 蒙古东戈壁呼仁都赫组（阿普特—阿尔布）
    'Kileskus':            (168, 165),  # 俄罗斯克拉斯诺亚尔斯克伊塔特组（巴通期）
    'Amphicoelias':        (155, 148),  # 美国西部莫里森组（钦莫利—提通期）
    'Suuwassea':           (155, 148),  # 美国蒙大拿莫里森组（钦莫利期）
    'Acynodon':                (72, 66),   # 西班牙 La Posa / 美国双药组
    'Arenysaurus':             (72, 66),   # 西班牙 La Posa / 美国双药组
    'Arenysuchus':             (72, 66),   # 西班牙 La Posa / 美国双药组
    'Ogresuchus':              (72, 66),   # 西班牙 La Posa / 美国双药组
    'Polysternon':             (72, 66),   # 西班牙 La Posa / 美国双药组
    'Pyroraptor':              (72, 66),   # 西班牙 La Posa / 美国双药组
    'Solemys':                 (72, 66),   # 西班牙 La Posa / 美国双药组
    'Gettyia':                 (80, 74),   # 西班牙 La Posa / 美国双药组
    'Leptorhynchos':           (80, 74),   # 西班牙 La Posa / 美国双药组
    'Magnuviator':             (80, 74),   # 西班牙 La Posa / 美国双药组
    'Piksi':                   (80, 74),   # 西班牙 La Posa / 美国双药组
    'Rubeosaurus':             (80, 74),   # 西班牙 La Posa / 美国双药组
    'Adelolophus':             (81, 76),   # Wahweap 组（坎潘早期）
    'Diabloceratops':          (81, 76),   # Wahweap 组（坎潘早期）
    'Machairoceratops':        (81, 76),   # Wahweap 组（坎潘早期）
    'Lythronax':               (81, 76),   # Wahweap 组（坎潘早期）
    'Eoalphadon':              (81, 76),   # Wahweap 组（坎潘早期）
    'Iugomortiferum':          (81, 76),   # Wahweap 组（坎潘早期）
    'Zygiocuspis':             (81, 76),   # Wahweap 组（坎潘早期）
    'Anmolpakhi':              (70, 66),   # 全库组表差集补缺：组跨度
    'Balochisaurus':           (70, 66),   # 全库组表差集补缺：组跨度
    'Dgkhansaurus':            (70, 66),   # 全库组表差集补缺：组跨度
    'Gspsaurus':               (70, 66),   # 全库组表差集补缺：组跨度
    'Induszalim':              (70, 66),   # 全库组表差集补缺：组跨度
    'Khanazeem':               (70, 66),   # 全库组表差集补缺：组跨度
    'Khetranisaurus':          (70, 66),   # 全库组表差集补缺：组跨度
    'Marisaurus':              (70, 66),   # 全库组表差集补缺：组跨度
    'Nicksaurus':              (70, 66),   # 全库组表差集补缺：组跨度
    'Pabwehshi':               (70, 66),   # 全库组表差集补缺：组跨度
    'Pashtosaurus':            (70, 66),   # 全库组表差集补缺：组跨度
    'Saraikimasoom':           (70, 66),   # 全库组表差集补缺：组跨度
    'Saraikisaurus':           (70, 66),   # 全库组表差集补缺：组跨度
    'Sulaimanisaurus':         (70, 66),   # 全库组表差集补缺：组跨度
    'Sulaimanisuchus':         (70, 66),   # 全库组表差集补缺：组跨度
    'Vitakridrinda':           (70, 66),   # 全库组表差集补缺：组跨度
    'Vitakrisaurus':           (70, 66),   # 全库组表差集补缺：组跨度
    'Lycorhinus':              (200, 190),   # 全库组表差集补缺：组跨度
    'Notochampsa':             (200, 190),   # 全库组表差集补缺：组跨度
    'Pedeticosaurus':          (200, 190),   # 全库组表差集补缺：组跨度
    'Tritylodontoides':        (200, 190),   # 全库组表差集补缺：组跨度
    'Anchistodelphys':         (94, 90),   # 全库组表差集补缺：组跨度
    'Monocnemodon':            (94, 90),   # 全库组表差集补缺：组跨度
    'Utahgenys':               (94, 90),   # 全库组表差集补缺：组跨度
    'Cnodontosaurus':          (94, 90),   # 全库组表差集补缺：组跨度
    'Stangerochampsa':         (73, 68),   # 全库组表差集补缺：组跨度
    'Proxestops':              (83, 72),   # 全库组表差集补缺：组跨度
    'Lamiasaura':              (69, 66),   # 全库组表差集补缺：组跨度
    'Brachyuranochampsa':      (77, 74),   # 全库组表差集补缺：组跨度
    'Geminiraptor':            (139, 133),   # 全库组表差集补缺：组跨度
    'Unquillosaurus':      (75, 70),   # 南美组表差集补缺：洛斯布兰基托斯组跨度
    'Lamarquesaurus':          (73, 66),   # 南美组表差集补缺：组跨度
    'Palaeophrynops':          (72, 66),   # 南美组表差集补缺：组跨度
    'Mariliabatrachus':        (90, 80),   # 南美组表差集补缺：组跨度
    'Yuraramirim':             (90, 80),   # 南美组表差集补缺：组跨度
    'Barrosasuchus':           (88, 83),   # 南美组表差集补缺：组跨度
    'Kinesuchus':              (88, 83),   # 南美组表差集补缺：组跨度
    'Lomalatachelys':          (88, 83),   # 南美组表差集补缺：组跨度
    'Microsuchus':             (88, 83),   # 南美组表差集补缺：组跨度
    'Paleochelco':             (88, 83),   # 南美组表差集补缺：组跨度
    'Olindalacerta':           (120, 115),   # 南美组表差集补缺：组跨度
    'Tetrapodophis':           (120, 115),   # 南美组表差集补缺：组跨度
    'Coloradosphenodon':       (226, 213),   # 南美组表差集补缺：组跨度
    'Elkanemys':               (90, 88),   # 南美组表差集补缺：组跨度
    'Bicharracosaurus':        (160, 150),   # 南美组表差集补缺：组跨度
    'Pandoravenator':          (160, 150),   # 南美组表差集补缺：组跨度
    'Pachagnathus':            (227, 208),   # 南美组表差集补缺：组跨度
    'Waluchelys':              (227, 208),   # 南美组表差集补缺：组跨度
    'Yelaphomte':              (227, 208),   # 南美组表差集补缺：组跨度
    'Comahuesaurus':           (120, 110),   # 南美组表差集补缺：组跨度
    'Ligabuesaurus':           (113, 110),   # 南美组表差集补缺：组跨度
    'Rionegrochelys':          (90, 85),   # 南美组表差集补缺：组跨度
    'Llanosuchus':             (84, 72),   # 南美组表差集补缺：组跨度
    'Titanochampsa':           (72, 66),   # 南美组表差集补缺：组跨度
    'Avimaia':                 (121, 113),   # 甘肃酒泉下沟组（PBDB 组粗格 121.4–113.2）
    'Changmachelys':           (121, 113),   # 甘肃酒泉下沟组（PBDB 组粗格 121.4–113.2）
    'Changmaornis':            (121, 113),   # 甘肃酒泉下沟组（PBDB 组粗格 121.4–113.2）
    'Dunhuangia':              (121, 113),   # 甘肃酒泉下沟组（PBDB 组粗格 121.4–113.2）
    'Feitianius':              (121, 113),   # 甘肃酒泉下沟组（PBDB 组粗格 121.4–113.2）
    'Jiuquanornis':            (121, 113),   # 甘肃酒泉下沟组（PBDB 组粗格 121.4–113.2）
    'Qiliania':                (121, 113),   # 甘肃酒泉下沟组（PBDB 组粗格 121.4–113.2）
    'Yumenornis':              (121, 113),   # 甘肃酒泉下沟组（PBDB 组粗格 121.4–113.2）
    'Mozomus':                 (120, 110),   # 按类群补缺第四批：组跨度
    'Heishanobaatar':          (121, 100),   # 按类群补缺第四批：组跨度
    'Kielanobaatar':           (121, 100),   # 按类群补缺第四批：组跨度
    'Heishanlestes':           (121, 100),   # 按类群补缺第四批：组跨度
    'Endotherium':             (121, 100),   # 按类群补缺第四批：组跨度
    'Meiconodon':              (121, 100),   # 按类群补缺第四批：组跨度
    'Liaobaatar':              (121, 100),   # 按类群补缺第四批：组跨度
    'Passumys':                (139, 133),   # 按类群补缺第四批：组跨度
    'Infernolestes':           (139, 133),   # 按类群补缺第四批：组跨度
    'Lakotalestes':            (139, 121),   # 按类群补缺第四批：组跨度
    'Fumodelphodon':           (94, 90),   # 按类群补缺第四批：组跨度
    'Hoodootherium':           (94, 90),   # 按类群补缺第四批：组跨度
    'Scalaridelphys':          (94, 90),   # 按类群补缺第四批：组跨度
    'Huasteconodon':           (193, 184),   # 按类群补缺第四批：组跨度
    'Bocaconodon':             (193, 184),   # 按类群补缺第四批：组跨度
    'Victoriaconodon':         (193, 184),   # 按类群补缺第四批：组跨度
    'Solanutherium':           (72, 66),   # 按类群补缺第四批：组跨度
    'Trapalcotherium':         (72, 66),   # 按类群补缺第四批：组跨度
    'Arariphrynus':            (120, 113),   # 按类群补缺第三批：组跨度
    'Eurycephalella':          (120, 113),   # 按类群补缺第三批：组跨度
    'Cratia':                  (120, 113),   # 按类群补缺第三批：组跨度
    'Cratopipa':               (120, 113),   # 按类群补缺第三批：组跨度
    'Primaevorana':            (120, 113),   # 按类群补缺第三批：组跨度
    'Alamitherium':            (72, 66),   # 按类群补缺第三批：组跨度
    'Brandonia':               (72, 66),   # 按类群补缺第三批：组跨度
    'Barberenia':              (72, 66),   # 按类群补缺第三批：组跨度
    'Quirogatherium':          (72, 66),   # 按类群补缺第三批：组跨度
    'Shirerpeton':             (126, 121),   # 按类群补缺第三批：组跨度
    'Hakusanodon':             (126, 121),   # 按类群补缺第三批：组跨度
    'Hakusanobaatar':          (126, 121),   # 按类群补缺第三批：组跨度
    'Tedoribaatar':            (126, 121),   # 按类群补缺第三批：组跨度
    'Urupia':                  (168, 165),   # 按类群补缺第三批：组跨度
    'Egoria':                  (168, 165),   # 按类群补缺第三批：组跨度
    'Itatodon':                (168, 165),   # 按类群补缺第三批：组跨度
    'Anthracolestes':          (168, 165),   # 按类群补缺第三批：组跨度
    'Hutegotherium':           (168, 165),   # 按类群补缺第三批：组跨度
    'Amphibetulimus':          (168, 165),   # 按类群补缺第三批：组跨度
    'Tashtykia':               (168, 165),   # 按类群补缺第三批：组跨度
    'Tagaria':                 (168, 165),   # 按类群补缺第三批：组跨度
    'Horezmia':                (100, 94),   # 按类群补缺第三批：组跨度
    'Bobolestes':              (100, 94),   # 按类群补缺第三批：组跨度
    'Sheikhdzheilia':          (100, 94),   # 按类群补缺第三批：组跨度
    'Eozhelestes':             (100, 94),   # 按类群补缺第三批：组跨度
    'Oxlestes':                (100, 94),   # 按类群补缺第三批：组跨度
    'Psalodon':                (155, 143),   # 按类群补缺第二批：组跨度
    'Glirodon':                (155, 143),   # 按类群补缺第二批：组跨度
    'Zofiabaatar':             (149, 143),   # 按类群补缺第二批：组跨度
    'Comotherium':             (155, 143),   # 按类群补缺第二批：组跨度
    'Euthlastus':              (155, 143),   # 按类群补缺第二批：组跨度
    'Melanodon':               (155, 143),   # 按类群补缺第二批：组跨度
    'Miccylotyrans':           (155, 143),   # 按类群补缺第二批：组跨度
    'Pelicopsis':              (155, 143),   # 按类群补缺第二批：组跨度
    'Kepolestes':              (152, 145),   # 按类群补缺第二批：组跨度
    'Herpetairus':             (155, 143),   # 按类群补缺第二批：组跨度
    'Malthacolestes':          (155, 143),   # 按类群补缺第二批：组跨度
    'Archaeotrigon':           (155, 143),   # 按类群补缺第二批：组跨度
    'Foxraptor':               (149, 143),   # 按类群补缺第二批：组跨度
    'Paurodon':                (155, 143),   # 按类群补缺第二批：组跨度
    'Tathiodon':               (155, 143),   # 按类群补缺第二批：组跨度
    'Araeodon':                (155, 143),   # 按类群补缺第二批：组跨度
    'Amphidon':                (155, 143),   # 按类群补缺第二批：组跨度
    'Enneodon':                (155, 143),   # 按类群补缺第二批：组跨度
    'Comodon':                 (155, 143),   # 按类群补缺第二批：组跨度
    'Aploconodon':             (155, 143),   # 按类群补缺第二批：组跨度
    'Triconolestes':           (155, 143),   # 按类群补缺第二批：组跨度
    'Cifellilestes':           (149, 145),   # 按类群补缺第二批：组跨度
    'Procerobatrachus':        (94, 90),   # 按类群补缺第二批：组跨度
    'Daulestes':               (94, 90),   # 按类群补缺第二批：组跨度
    'Zhelestes':               (94, 86),   # 按类群补缺第二批：组跨度
    'Uzbekbaatar':             (94, 86),   # 按类群补缺第二批：组跨度
    'Eoungulatum':             (94, 86),   # 按类群补缺第二批：组跨度
    'Shalbaatar':              (94, 86),   # 按类群补缺第二批：组跨度
    'Uchkudukodon':            (94, 90),   # 按类群补缺第二批：组跨度
    'Bulaklestes':             (94, 90),   # 按类群补缺第二批：组跨度
    'Sazlestes':               (94, 90),   # 按类群补缺第二批：组跨度
    'Ortalestes':              (94, 90),   # 按类群补缺第二批：组跨度
    'Marsasia':                (94, 90),   # 按类群补缺第二批：组跨度
    'Cretasorex':              (94, 90),   # 按类群补缺第二批：组跨度
    'Beiyanerpeton':           (162, 159),   # 按类群补缺第二批：组跨度
    'Qinglongtriton':          (162, 155),   # 按类群补缺第二批：组跨度
    'Linglongtriton':          (162, 155),   # 按类群补缺第二批：组跨度
    'Xianshou':                (162, 155),   # 按类群补缺第二批：组跨度
    'Rugosodon':               (162, 155),   # 按类群补缺第二批：组跨度
    'Shenshou':                (162, 155),   # 按类群补缺第二批：组跨度
    'Docofossor':              (162, 155),   # 按类群补缺第二批：组跨度
    'Maiopatagium':            (162, 155),   # 按类群补缺第二批：组跨度
    'Vilevolodon':             (162, 155),   # 按类群补缺第二批：组跨度
    'Pseudotribos':            (165, 161),   # 按类群补缺第二批：组跨度
    'Megaconus':               (165, 161),   # 按类群补缺第二批：组跨度
    'Agilodocodon':            (165, 161),   # 按类群补缺第二批：组跨度
    'Mirusodens':              (165, 161),   # 按类群补缺第二批：组跨度
    'Arboroharamiya':          (168, 152),   # 按类群补缺第二批：组跨度
    'Adinodon':                (119, 110),   # 美国得州/俄克拉何马 Antlers 组（阿普特—阿尔布）
    'Atokasaurus':             (119, 110),   # 美国得州/俄克拉何马 Antlers 组（阿普特—阿尔布）
    'Holoclemensia':           (119, 110),   # 美国得州/俄克拉何马 Antlers 组（阿普特—阿尔布）
    'Kermackia':               (119, 110),   # 美国得州/俄克拉何马 Antlers 组（阿普特—阿尔布）
    'Prosiren':                (119, 110),   # 美国得州/俄克拉何马 Antlers 组（阿普特—阿尔布）
    'Spalacotheroides':        (119, 110),   # 美国得州/俄克拉何马 Antlers 组（阿普特—阿尔布）
    'Wannchampsus':            (119, 110),   # 美国得州/俄克拉何马 Antlers 组（阿普特—阿尔布）
    'Pachycentrata':           (89, 84),   # 尼日尔 In Beceten（科尼亚克—桑托）
    'Inbecetenanura':          (89, 84),   # 尼日尔 In Beceten（科尼亚克—桑托）
    'Aralobatrachus':          (94, 90),   # 按类群补缺：组跨度
    'Kizylkuma':               (94, 90),   # 按类群补缺：组跨度
    'Nesovtriton':             (94, 90),   # 按类群补缺：组跨度
    'Nukusurus':               (94, 90),   # 按类群补缺：组跨度
    'Gobiatoides':             (94, 90),   # 按类群补缺：组跨度
    'Saevesoederberghia':      (94, 90),   # 按类群补缺：组跨度
    'Estesina':                (94, 90),   # 按类群补缺：组跨度
    'Itemirella':              (94, 90),   # 按类群补缺：组跨度
    'Bissektia':               (94, 90),   # 按类群补缺：组跨度
    'Paralatonia':             (72, 66),   # 按类群补缺：组跨度
    'Hatzegobatrachus':        (72, 66),   # 按类群补缺：组跨度
    'Enneabatrachus':          (155, 143),   # 按类群补缺：组跨度
    'Rhadinosteus':            (149, 143),   # 按类群补缺：组跨度
    'Iridotriton':             (149, 143),   # 按类群补缺：组跨度
    'Rileymillerus':           (228, 206),   # 按类群补缺：组跨度
    'Bakonybatrachus':         (85, 84),   # 按类群补缺：组跨度
    'Jeholotriton':            (165, 161),   # 按类群补缺：组跨度
    'Liaoxitriton':            (122, 118),   # 按类群补缺：组跨度
    'Acrotholus':              (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Albertatherium':          (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Alticonodon':             (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Aocnodromeus':            (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Apistodon':               (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Cnephasaurus':            (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Gilchristosuchus':        (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Gryphoceratops':          (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Jimemys':                 (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Penemabuya':              (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Picopsis':                (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Potamotelses':            (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Viridomys':               (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Zapsalis':                (84, 83),   # 加拿大 Milk River 组（U-Pb 84.1–83.6）；单产地属，与单元跨度一致
    'Irenosaurus':             (112, 101),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Tika':                    (99, 95),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Patagosphenos':           (98, 94),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Theretairus':             (155, 143),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Priacodon':               (155, 143),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Diablophis':              (150, 143),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Paleollanosaurus':        (228, 203),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Deltadectes':             (208, 201),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Oenosaurus':              (150, 145),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Sphenofontis':            (153, 149),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Vadasaurus':              (153, 149),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Sulestes':                (94, 90),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Aspanlestes':             (94, 90),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Barbatodon':              (72, 66),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Nidophis':                (72, 66),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Australophis':            (73, 66),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Shokawa':                 (132, 126),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Pachystropheus':          (206, 201),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Coeruleodraco':           (161, 155),   # 按类群补缺批次：组跨度（PBDB 阶粗格已收窄）
    'Itapeuasaurus':       (100, 94),   # 南美核对批次 8b：按组跨度
    'Coringasuchus':       (100, 94),   # 南美核对批次 8b：按组跨度
    'Caririsuchus':        (116, 113),   # 南美核对批次 8b：按组跨度
    'Cearachelys':         (116, 113),   # 南美核对批次 8b：按组跨度
    'Brasilemys':          (116, 113),   # 南美核对批次 8b：按组跨度
    'Caririemys':          (116, 113),   # 南美核对批次 8b：按组跨度
    'Roxochelys':          (85, 80),   # 南美核对批次 8b：按组跨度
    'Kuruleufenia':        (72, 68),   # 南美核对批次 8b：按组跨度
    'Lajasvenator':        (137, 133),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Burkesuchus':         (149, 143),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Thanatosdrakon':      (90, 85),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Promastodonsaurus':   (231, 225),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Pseudotherium':       (231, 225),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Taytalura':           (231, 225),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Cryptobicuspidon':    (125, 113),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Neokotus':            (125, 113),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Baalemys':            (90, 86),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Patagosuchus':        (90, 86),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Portezueloemys':      (90, 86),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Itapecuruemys':       (120, 107),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Banguela':            (116, 113),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Arthurdactylus':      (120, 113),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Caupedactylus':       (120, 113),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Lacusovagus':         (120, 113),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Kaririavis':          (120, 113),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Aphaurosuchus':       (85, 80),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Caryonosuchus':       (85, 80),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Roxochampsa':         (85, 80),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Boipeba':             (85, 80),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Brasilestes':         (85, 80),   # 南美核对批次 8：按组跨度（PBDB 单条记录，阶粗格已收窄）
    'Dianchungosaurus':    (200, 193),  # 禄丰组（赫塘—辛涅缪尔）；PBDB 199.5–192.9
    'Dianosuchus':         (200, 193),  # 同上
    'Dianzhongia':         (200, 193),  # 同上
    'Kunminia':            (200, 193),  # 同上
    'Lufengia':            (200, 193),  # 同上
    'Phyllodontosuchus':   (200, 193),  # 同上
    'Platyognathus':       (200, 193),  # 同上
    'Yunnanodon':          (200, 193),  # 同上
    'Gresslyosaurus':      (211, 205),  # Knollenmergel（诺利）；PBDB 211.18–205.7
    'Thomasia':            (206, 201),  # 瑞替阶；PBDB 205.7–201.4
    'Elachistosuchus':     (206, 201),  # 同上
    'Gerrothorax':         (227, 206),  # 格陵兰弗莱明峡湾组（诺利）；PBDB 227.3–205.7
    'Arcticodactylus':     (227, 206),  # 同上
    'Cryptochersis':       (227, 206),  # 同上
    'Ypomonetikochelys':   (227, 206),  # 同上
    'Kuehneotherium':      (206, 201),  # 格陵兰 Ørsted Dal 段（瑞替）；PBDB 205.7–201.4
    'Brachyzostrodon':     (206, 201),  # 同上
    'Haramiyavia':         (206, 201),  # 同上
    'Mitredon':            (206, 201),  # 同上
    'Lisowicia':           (208, 201),  # 波兰 Zbąszynek 组（瑞替）
    'Smok':                (208, 201),  # 同上
    'Paulodon':            (130, 125),  # 卡马里利亚斯组（巴列姆）
    'Zavacephale':         (115, 100),  # 呼仁都赫组（阿普特—阿尔布）
    'Obelignathus':        (77, 70),    # 爬行动物粘土与砂岩组（坎潘—马斯特里赫特）
    'Newtonsaurus':        (208, 201),  # 利尔斯托克组（瑞替）
    'Ahvaytum':            (232, 228),  # 波波阿吉组（卡尼期）
    'Huayracursor':        (232, 228),  # 圣多明戈组（晚卡尼期）；Nature 原文给 ~230 Ma
    'Nanotyrannus':        (68, 66),    # Lance 组 + 地狱溪组（马斯特里赫特）；N. lancensis 正模产 Lance，2025 年新种 N. lethaeus 产地狱溪
    'Dzharacursor':        (94, 90),    # 比塞克提组（土仑）；PBDB 93.9–89.8
    'Enigmacursor':        (155, 148),  # 莫里森组（启莫里—提通）；PBDB 154.8–143.1 是阶粗格，按组跨度写
    'Istiorachis':         (130, 125),  # 韦塞克斯组（巴列姆）；PBDB 132.6–121.4 是阶粗格
    'Manipulonyx':         (72, 66),    # 奈梅格特组（马斯特里赫特）
    'Petrustitan':         (72, 66),    # Sînpetru 组（马斯特里赫特）；PBDB 72.2–66
    'Utetitan':            (72, 66),    # North Horn / Black Peaks / 可能 Javelina 组（马斯特里赫特）
    'Pattisaura':          (228, 218),  # 库珀峡谷组（多库姆群，奥蒂斯考尔期）
    # 2026 批次 2：哈采格盆地（罗马尼亚 72–66）
    'Ferenceratops': (72, 66), 'Kryptohadros': (72, 66),
    # 2026 批次 2：特雷姆组（西班牙 68–66）
    'Synorerpeton': (68, 66),
    # 2026 批次 2：印度（上默莱里 220–208 / 德干插层 68–66）
    'Primisuchus': (220, 208), 'Gokakelys': (66, 62),
    # 2026 批次 2：钦利组 Sonsela 段（美国 213–208）
    'Sonselasuchus': (213, 208),
    # 2026 批次 2：赣州河口组（江西 72–66）
    'Xenodontolacerta': (72, 66),
    # 2026 批次 1：九佛堂组（辽西 120–118）
    'Archetheridium': (120, 118), 'Dongoconodon': (120, 118), 'Norellraptor': (120, 118),
    # 2026 批次 1：莫里森组（美国西部 156–148）
    'Dystrophaeus': (158, 155), 'Eilenodon': (155, 143),
    # 2026 批次 1：恐龙公园 / 老人 / 地狱溪
    'Cryptarcus': (77, 74), 'Tromerosaurus': (79, 77), 'Infernogallus': (68, 66),
    # 2026 批次 1：英国早白垩（韦塞克斯 130–125 / 威尔登 135–128）
    'Invictibellatrix': (126, 121), 'Calamosaurus': (126, 120), 'Paludohadros': (135, 128),
    # 批次 6：单产地属取组跨度
    'Dornraptor':         (199, 193),   # 兽脚类
    'Iberospinus':        (126, 121),   # 兽脚类
    'Cariocecus':         (126, 121),   # 鸟脚类
    'Issi':               (227, 206),   # 蜥脚类
    'Caletodraco':        (100, 94),   # 兽脚类
    'Erectopus':           (126, 110),   # 葡萄牙 Papo Seco 组 126–121 + 法国 La Penthiève 层（模式种产地，阿尔布 113–110）
    'Pendraig':            (215, 201),   # 裂隙充填诺利—瑞替（Spiekman et al. 2021 与 Everything Dinosaur 均给 215–201）；PBDB 的 237–227 是卡尼阶粗格
    # 批次 5：亚洛瓦奇组 86–84（塔吉克斯坦）
    'Kansaignathus': (86, 84), 'Kulbeckia': (86, 84), 'Tadzhikosuchus': (86, 84),
    # 批次 5：巴拉班赛组 166–162（吉尔吉斯）
    'Alpkarakush': (166, 162), 'Changetisaurus': (166, 162), 'Ferganasaurus': (166, 162), 'Ferganobatrachus': (166, 162), 'Ferganocephale': (166, 162), 'Ferganodon': (166, 162), 'Kokartus': (166, 162), 'Peipehsuchus': (166, 162), 'Tashkumyrodon': (166, 162), 'Toxocheloides': (166, 162),
    # 批次 5：乌拉素海组 94–90（内蒙古）
    'Sinocephale': (94, 90),
    # 批次 5：阿苏组 113–100（巴西）
    'Tiamat': (113, 100),
    # 批次 5：库塞尔组 84–72（埃及）
    'Igai': (84, 72), 'Mansourasaurus': (84, 72), 'Wahasuchus': (84, 72), 'Khargachelys': (84, 72),
    # 批次 5：奥勒德阿卜杜恩 70–66（摩洛哥）
    'Ajnabia': (70, 66), 'Minqaria': (70, 66), 'Taleta': (67, 66), 'Chenanisaurus': (70, 66), 'Phosphatotitan': (70, 66), 'Phosphatodraco': (70, 66), 'Tethydraco': (70, 66), 'Barbaridactylus': (70, 66), 'Alcione': (70, 66), 'Simurghia': (70, 66), 'Pachyvaranus': (70, 66),
    # 批次 5：圣玛丽亚组（挂靠）
    'Amanasaurus': (237, 227),
    'Shaochilong':         (94, 90),   # 巴西批遗漏的 RANGE：一直有性状与双名，缺年代所以从未出场
    # 批次 4：单产地属取组跨度（7 个单元，见 docs/规划-2021-2024新属.md）
    # 老人组 79–77
    'Albertadromeus': (79, 77), 'Coronosaurus': (78, 77), 'Gremlin': (78, 77), 'Plesiolophus': (78, 77), 'Spinops': (79, 77), 'Wendiceratops': (78, 77),
    # 刘易斯维尔组 96–94（appl）
    'Ampelognathus': (96, 94), 'Protohadros': (96, 94), 'Deltasuchus': (96, 94), 'Scolomastax': (96, 94), 'Woodbinesuchus': (96, 95), 'Flexomornis': (96, 95), 'Gehennachelys': (96, 94), 'Pleurochayah': (96, 94),
    # 其余北美 / 南非
    'Rativates': (77, 75), 'Nevadadromeus': (100, 96), 'Sierraceratops': (74, 72), 'Labocania': (74, 72), 'Alexornis': (74, 72), 'Bravoceratops': (72, 66), 'Wellnhopterus': (70, 66), 'Iyuku': (137, 132), 'Nqwebasaurus': (137, 132), 'Paranthodon': (137, 132),
    # ── 瑞士 Reuchenette 组（启莫里 157–149）─────────────────────
    'Amanzia':             (155, 152),
    'Jurassichelon':       (152, 149),
    'Portlandemys':        (152, 143),
    # ── 印度拉梅塔组（马斯特里赫特 70–66）────────────────────────
    'Indosaurus':          (70, 66),
    'Indosuchus':          (70, 66),
    'Rahiolisaurus':       (70, 66),
    'Lametasaurus':        (70, 66),
    'Laevisuchus':         (70, 66),
    'Jainosaurus':         (70, 66),
    'Carteremys':          (70, 66),
    'Jainemys':            (70, 66),
    'Sanajeh':             (70, 66),
    # ── 巴基斯坦维塔克里组（马斯特里赫特 70–66）──────────────────
    'Pakisaurus':          (70, 66),
    'Imrankhanhero':       (70, 66),
    'Ikqaumishan':         (70, 66),
    'Qaikshaheen':         (70, 66),
    # ── 马达加斯加 Isalo II（中三叠 241–227）─────────────────────
    'Isalorhynchus':       (241, 227),
    'Dadadon':             (241, 227),
    'Kongonaphon':         (241, 227),
    'Mambachiton':         (241, 227),
    # ── 英国韦塞克斯组（巴列姆 130–125）──────────────────────────
    'Brighstoneus':        (130, 125),
    'Ceratosuchops':       (130, 125),
    'Riparovenator':       (130, 125),
    'Eotyrannus':          (130, 125),
    'Vectiraptor':         (130, 125),
    'Vectipelta':          (130, 125),
    'Yaverlandia':         (130, 125),
    'Ornithopsis':         (130, 125),
    'Caulkicephalus':      (130, 125),
    'Wightia':             (130, 125),
    'Uktenadactylus':    (130, 125),  # **真值 130–100**（英国 Wessex + 美国德州 Paw Paw）；Paw Paw 无单元
    'Coloborhynchus':      (130, 125),
    'Anteophthalmosuchus': (130, 110),  # 维塞克斯 130–125 + 贝尔尼萨 130–125 + 西班牙 Escucha 组（阿普特—阿尔布约 115–110）；旧值只取了前两地,
    'Koumpiodontosuchus':  (130, 125),
    'Wesserpeton':         (130, 125),
    'Yaverlestes':         (130, 125),
    # ── 德国索伦霍芬（启莫里—提通 152–149）──────────────────────
    'Ardeosaurus':         (152, 149),
    'Bavarisaurus':        (152, 149),
    'Eichstaettisaurus':   (152, 149),
    'Schoenesmahl':        (152, 149),
    'Leptosaurus':         (152, 149),
    'Pleurosaurus':        (152, 149),
    'Alligatorellus':      (152, 149),
    'Eurysternum':         (152, 145),  # Painten（152–149）+ Solnhofen / Mörnsheim / 阿根廷 Vaca Muerta（149–145）,
    'Parachelys':          (152, 149),
    'Solnhofia':           (152, 149),
    'Idiochelys':          (152, 149),
    'Palaeomedusa':        (152, 149),
    'Juravenator':         (152, 149),
    'Ardeadactylus':       (152, 149),
    'Aurorazhdarcho':      (152, 149),
    'Ctenochasma':         (152, 149),
    'Cycnorhamphus':       (152, 149),
    'Gnathosaurus':        (152, 149),
    # ── 葡萄牙洛里尼扬组（启莫里—提通 152–148）与比利时伯尼萨尔 ─────
    'Draconyx':            (152, 148),
    'Eousdryosaurus':      (152, 148),
    'Lusotitan':           (152, 148),
    'Zby':                 (152, 148),
    'Lusitanisuchus':      (152, 148),
    'Selenemys':           (152, 148),
    'Bernardodon':         (152, 148),
    'Ecprepaulax':         (152, 148),
    'Iberodon':            (152, 148),
    'Pinheirodon':         (152, 148),
    'Portopinheirodon':    (152, 148),
    'Chitracephalus':      (130, 125),   # 比利时 Sainte-Barbe Clays，巴列姆
    # ── 阿根廷查尼亚雷斯组（拉丁 236–233）／巴西卡图里塔组（诺利 225–216）──
    'Brasilitherium':      (225, 216),
    'Minicynodon':         (225, 216),
    'Cargninia':           (225, 216),
    'Clevosaurus':         (225, 200),  # 巴西 Caturrita 225–216 + 加拿大 McCoy Brook 201–200 + 中国禄丰 200（属级并集）
    'Lanceirosphenodon':   (225, 216),
    'Microsphenodon':      (225, 216),
    'Macrocollum':         (225, 216),
    'Maehary':             (225, 216),
    'Soturnia':            (225, 216),
    # ── 巴西圣玛丽亚组（卡尼 233–228）──────────────────────────
    'Prestosuchus':           (242, 227),   # 圣玛丽亚组 7 条记录跨两个组合带；PBDB 里另有 201.4 的晚期记录不计（属级用巴西材料）——属级区间本应跨两个组合带，旧值 (233,228) 是单元跨度
    'Decuriasuchus':          (242, 227),   # 圣玛丽亚组内跨 Dinodontosaurus 带与 Hyperodapedon 带；PBDB 247–227.3——属级区间本应跨两个组合带，旧值 (233,228) 是单元跨度
    'Dagasuchus':          (233, 228),
    'Dynamosuchus':        (233, 228),
    'Aetobarbakinoides':   (233, 228),
    'Polesinesuchus':      (233, 228),
    'Luangwa':             (241, 227),  # 属级并集：赞比亚 Ntawere 247–241.5 + 纳米比亚 Omingonde + 巴西圣玛丽亚到 227
    'Menadon':             (237, 227),  # 属级并集：马达加斯加 Isalo II 237–227 + 巴西圣玛丽亚到 227
    'Gomphodontosuchus':   (233, 228),
    'Kryptobaatar':         (80, 75),    # 蒙古 Djadokhta，坎潘期
    'Nemegtbaatar':         (75, 68),    # 蒙古 Barun Goyot—Nemegt，坎潘—马斯特里赫特
    'Repenomamus':          (125, 122),  # 燕辽义县组，阿普特期
    'Sinodelphys':          (125, 122),  # 燕辽义县组，阿普特期
    'Spinolestes':          (130, 125),  # 西班牙，巴列姆期
    'Ukhaatherium':         (80, 75),    # 蒙古 Djadokhta，坎潘期
    'Vincelestes':          (130, 125),  # 阿根廷 La Amarga，巴列姆期
    'Volaticotherium':      (161, 158),  # 燕辽髫髻山组，牛津期
    'Yanoconodon':          (125, 122),  # 燕辽义县组，阿普特期
    'Zalambdalestes':       (80, 75),    # 蒙古 Djadokhta，坎潘期
    'Zhangheotherium':      (125, 122),  # 燕辽义县组，阿普特期

    # ══ 鸟类补全（2026-11-14）═══════════════════════════════════
    'Baminornis':           (150, 148),  # 福建政和，提通期
    'Cathayornis':          (122, 120),  # 燕辽九佛堂组，阿普特期
    'Concornis':            (130, 125),  # 西班牙 Las Hoyas，巴列姆期
    'Iberomesornis':        (130, 125),  # 西班牙 Las Hoyas，巴列姆期
    'Jeholornis':           (125, 122),  # 燕辽义县组，阿普特期
    'Jindongornipes':       (130, 100),  # 足迹属：早白垩鸟类足迹
    'Koreanaornis':         (130, 100),  # 足迹属：早白垩鸟类足迹
    'Sapeornis':            (122, 120),  # 燕辽九佛堂组，阿普特期
    'Vegavis':              (68, 66),    # 南极 Lopez de Bertodano，马斯特里赫特末期
    'Yanornis':             (122, 120),  # 燕辽九佛堂组，阿普特期

    # ══ 离龙类补全（2026-11-14）═════════════════════════════════
    'Champsosaurus':        (77, 66),    # 北美，坎潘—马斯特里赫特
    'Cteniogenys':          (155, 145),  # 欧洲，钦莫利—提通期
    'Hyphalosaurus':        (125, 122),  # 燕辽义县组，阿普特期
    'Ikechosaurus':         (130, 120),  # 中国 / 蒙古，巴列姆—阿普特
    'Khurendukhosaurus':    (137, 100),  # 蒙古 Murtoi 组 137–133 + Khuren Dukh 组 110–100（原 130–120 两头都不全）
    'Monjurosuchus':        (125, 122),  # 辽宁，阿普特期
    'Philydrosaurus':       (125, 122),  # 燕辽义县组，阿普特期
    'Simoedosaurus':        (66, 60),    # 欧洲 / 北美，古新世
    'Tchoiria':             (125, 120),  # 蒙古，阿普特期

    # ══ 龟类补全（2026-11-14）═══════════════════════════════════
    'Adocus':               (77, 66),    # 北美，坎潘—马斯特里赫特
    'Baena':                (77, 66),    # 北美，坎潘—马斯特里赫特
    'Kallokibotion':        (72, 66),    # 罗马尼亚 Hațeg，坎潘—马斯特里赫特
    'Kayentachelys':        (196, 190),  # 美国 Kayenta 组，辛涅缪尔期
    'Nanhsiungchelys':      (70.6, 66),  # 南雄盆地马斯特里赫特（enwiki taxobox 70.6–66.043）
    # ══ 亚洲第四辑：义县组鸟类 ══════════════════════════════════════════
    'Archaeorhynchus':     (125, 120),      # 义县组（enwiki 125–120）
    'Changchengornis':     (124.6, 124.6),  # 义县组（enwiki 124.6）
    'Dalingheornis':       (122, 122),      # 大王杖子段（enwiki 122）
    'Eoenantiornis':       (124.6, 124.6),  # 义县组（enwiki 124.6）
    'Eogranivora':         (125, 125),      # 义县组（enwiki 125）
    'Grabauornis':         (125, 125),      # 义县组（enwiki 125）
    'Hongshanornis':       (124.6, 122),    # 尖山沟—大王杖子（enwiki 124.6–122）
    'Jixiangornis':        (124.5, 124.5),  # 义县组（enwiki 124.5）
    'Junornis':            (126, 122),      # 义县组（enwiki 126，earliest 130/latest 122）
    'Liaoningornis':       (124.6, 124.6),  # 四合屯（enwiki 124.6）
    'Longicrusavis':       (122, 122),      # 大王杖子段（enwiki 122）
    'Longirostravis':      (125, 125),      # 义县组中上部（enwiki 125）
    'Shanweiniao':         (122, 122),      # 大王杖子段（enwiki 122）
    'Tianyuornis':         (125.5, 122.5),  # 义县组（enwiki 125.45–122.46）
    'Xinghaiornis':        (125, 125),      # 义县组（enwiki 125）
    'Zhongornis':          (122, 122),      # 凌源（enwiki 122）
    'Abitusavis':          (125, 113),      # 义县组，阿普特期（125–113）
    'Gretcheniao':         (125, 125),      # 义县组，巴列姆期（enwiki Barremian）
    # ══ 亚洲第五辑：义县组哺乳类与翼龙 ══════════════════════════════════
    'Acristatherium':      (125, 125),      # 陆家屯段（enwiki 125）
    'Ambolestes':          (126, 125),      # 义县组（enwiki 126；取陆家屯段 126–125，避免落到 128 帧）
    'Anebodon':            (125, 125),      # 陆家屯段（PBDB）
    'Chaoyangodens':       (124.6, 122.2),  # 大王杖子段（enwiki 124.6–122.2）
    'Juchilestes':         (123.2, 123.2),  # 陆家屯段（enwiki 123.2±1.0）
    'Maotherium':          (124.6, 124.6),  # 尖山沟段（enwiki 124.6）
    'Meemannodon':         (125, 125),      # 陆家屯段（PBDB）
    'Ningchengodon':       (125, 125),      # 陆家屯段（PBDB）
    'Sinobaatar':          (124, 122),      # 大王杖子段（另有阜新组的两个种，不入本单元）
    'Beipiaopterus':       (124.6, 124.6),  # 义县组（enwiki 124.6）
    'Boreopterus':         (124.6, 124.6),  # 义县组（enwiki 124.6）
    'Cathayopterus':       (122, 122),      # 义县组（enwiki 122）
    'Dendrorhynchoides':   (124.6, 124.6),  # 义县组（enwiki 124.6）
    'Elanodactylus':       (125.8, 119.6),  # 义县组（enwiki 125.77–119.57）
    'Eopteranodon':        (124.6, 124.6),  # 义县组（enwiki 124.6）
    'Eosipterus':          (124.6, 124.6),  # 义县组（enwiki 124.6）
    'Feilongus':           (124.6, 124.6),  # 义县组（enwiki 124.6）
    'Gegepterus':          (124.6, 124.6),  # 义县组（enwiki 124.6）
    'Gladocephaloideus':   (121, 121),      # 金刚山段（enwiki 121）
    'Haopterus':           (124.6, 124.6),  # 义县组（enwiki 124.6）
    'Moganopterus':        (124.5, 124.5),  # 义县组（enwiki 124.5）
    'Ningchengopterus':    (130, 122),      # 宁城义县组（enwiki 130–122）
    'Pterofiltrus':        (125, 125),      # 义县组（enwiki 125）
    'Yixianopterus':       (124.6, 124.6),  # 金刚山段（enwiki 124.6）
    # ══ 亚洲第六辑：义县组有鳞类与龟 ════════════════════════════════════
    'Liaoningolacerta':    (125, 121),      # 义县组（PBDB 125.8–119.6，取本组区间）
    'Liushusaurus':        (125, 121),      # 义县组
    'Xianglong':           (126, 124),      # 朱城子段，巴列姆期（enwiki Barremian）
    'Manchurochelys':      (125, 121),      # 尖山沟—金刚山段
    'Ordosemys':           (125, 121),      # 尖山沟段（本属另有两个更晚/更早的种，见报告）
    'Xiaochelys':          (125, 121),      # 宁城义县组
    # ══ 亚洲第七辑：九佛堂组反鸟类 ══════════════════════════════════════
    'Alethoalaornis':      (120, 120),      # 九佛堂组（PBDB 121.4–113.2）
    'Bohaiornis':          (120, 120),      # 九佛堂组（enwiki 120）
    'Boluochia':           (120, 120),      # 波罗赤（enwiki 120）
    'Brevirostruavis':     (120, 113),      # 九佛堂组（enwiki 120–113）
    'Chiappeavis':         (120, 120),      # 建昌（enwiki 120）
    'Chongmingia':         (121, 113),      # 朝阳（enwiki 121.4–113.0）
    'Chromeornis':         (120, 120),      # 九佛堂组（enwiki 120）
    'Cratonavis':          (120, 120),      # 九佛堂组（enwiki 120）
    'Dapingfangornis':     (120, 120),      # 大平房（enwiki 120）
    'Eocathayornis':       (120, 120),      # 波罗赤（enwiki 120）
    'Fortunguavis':        (120, 120),      # 九佛堂组（阿普特期）
    'Gracilornis':         (120, 113),      # 朝阳（enwiki 记 110，PBDB 121.4–113.2；取与本单元相交段）
    'Houornis':            (120, 120),      # 九佛堂组（enwiki 120）
    'Huoshanornis':        (120, 120),      # 朝阳（enwiki 120）
    'Imparavis':           (120, 120),      # 九佛堂组（enwiki 120）
    'Longipteryx':         (120, 120),      # 朝阳（enwiki 120）
    'Longusunguis':        (120, 120),      # 九佛堂组（enwiki 120.3）
    'Monoenantiornis':     (120, 120),      # 四合当（早白垩）
    'Parabohaiornis':      (120, 120),      # 九佛堂组（enwiki 120.3）
    'Pengornis':           (120, 120),      # 大平房（enwiki 120）
    'Piscivorenantiornis': (120, 120),      # 九佛堂组（PBDB 121.4–113.2）
    'Pterygornis':         (120, 120),      # 大平房（阿普特期）
    'Rapaxavis':           (121, 113),      # 九佛堂组（enwiki 记 113，PBDB 121.4–113.2）
    'Xiangornis':          (120, 120),      # 大平房（阿普特期 120）
    'Yangavis':            (120, 120),      # 九佛堂组（阿普特期）
    'Yuanchuavis':         (120, 113),      # 九佛堂组（enwiki 120–113）
    'Yuanjiawaornis':      (120, 120),      # 九佛堂组（早白垩）
    'Zhouornis':           (120, 120),      # 九佛堂组（阿普特期）
    # ══ 亚洲第八辑：九佛堂组非鸟脊椎 ════════════════════════════════════
    'Chaoyangopterus':     (120, 120),      # 大平房（enwiki 120）
    'Eoazhdarcho':         (120, 120),      # 朝阳（enwiki 120）
    'Forfexopterus':       (121, 119),      # 九佛堂组（enwiki 121–119）
    'Guidraco':            (120, 120),      # 九佛堂组（enwiki 120）
    'Hongshanopterus':     (120, 120),      # 大平房（阿普特期）
    'Ikrandraco':          (120, 120),      # 九佛堂组（enwiki 120）
    'Jidapterus':          (122, 120),      # 朝阳（原文 122.1；取 122–120 以与本单元相交）
    'Liaoningopterus':     (120, 120),      # 朝阳（enwiki 120）
    'Liaoxipterus':        (120, 120),      # 朝阳（enwiki 120）
    'Linlongopterus':      (120, 120),      # 九佛堂组（enwiki 120）
    'Shenzhoupterus':      (120, 120),      # 九佛堂组（enwiki 120）
    'Vesperopterylus':     (122, 120),      # 喇嘛洞（原文 122.1；取 122–120 以与本单元相交）
    'Jeholochelys':        (120, 120),      # 四合当（早白垩）
    'Liaochelys':          (120, 120),      # 喇嘛洞（早白垩）
    'Perochelys':          (120, 120),      # 喇嘛洞（阿普特期）
    'Indrasaurus':         (120, 120),      # 九佛堂组（enwiki 120）
    'Liaoxisaurus':        (120, 120),      # 朝阳（早白垩）
    'Lactodens':           (120, 113),      # 九佛堂组（PBDB 121.4–113.2）
    'Liaoconodon':         (120, 120),      # 小台子（enwiki 120）
    # ══ 亚洲第十辑：九佛堂组今鸟型类与收尾 ══════════════════════════════
    'Juehuaornis':         (122, 118),      # 九佛堂组，原文单点 122.1；取组跨度 122–118 以与本单元（后移 2 Myr）相交
    'Chaoyangia':          (120, 120),      # 九佛堂组（enwiki 120）
    'Iteravis':            (125, 120),      # 九佛堂组（enwiki ~125–120）
    'Jianchangornis':      (120, 120),      # 九佛堂组（enwiki 120）
    'Mengciusornis':       (120, 118),      # 九佛堂组，阿普第期（取与本单元相交段）
    'Parahongshanornis':   (120, 120),      # 元家洼（enwiki 120）
    'Piscivoravis':        (120, 120),      # 九佛堂组（enwiki 120）
    'Schizooura':          (120, 120),      # 九佛堂组（enwiki 120）
    'Shuilingornis':       (120, 118),      # 建昌，阿普第期（取与本单元相交段）
    'Similiyanornis':      (120, 118),      # 九佛堂组，阿普第期
    'Songlingornis':       (120, 120),      # 九佛堂组（enwiki 120）
    'Yixianornis':         (120, 120),      # 朝阳（enwiki 120）
    'Gansus':              (121, 113),      # 下沟组（属型）+ 九佛堂组（G. zheni）；PBDB 121.4–113.2
    'Kunpengornis':        (120, 118),      # 九佛堂组，阿普第期
    'Zhongjianornis':      (120, 120),      # 建昌（enwiki 120）
    'Largirostrornis':     (120, 120),      # 九佛堂组（原文 120.3±0.7）
    'Longchengornis':      (120, 120),      # 九佛堂组（enwiki 120）
    'Linyiornis':          (120, 118),      # 九佛堂组，早白垩（取与本单元相交段）
    'Musivavis':           (122, 118.9),    # 九佛堂组（enwiki 122–118.9）
    'Neobohaiornis':       (120, 118),      # 喇嘛洞，阿普第期约 119
    'Parapengornis':       (120, 120),      # 凌源（enwiki 120）
    'Sinornis':            (120, 120),      # 朝阳（enwiki 120）
    'Shangyang':           (120, 120),      # 九佛堂组（PBDB 121.4–113.2）
    'Kompsornis':          (120, 120),      # 九佛堂组（enwiki 120）
    'Neimengornis':        (120, 118),      # 九佛堂组，阿普第期
    # ══ 蒙古第一辑：奈梅格特组 ══════════════════════════════════════════
    'Adasaurus':           (72, 66),        # 奈梅格特组，马斯特里赫特
    'Anserimimus':         (72, 66),        # 奈梅格特组，马斯特里赫特
    'Avimimus':            (72, 66),        # 奈梅格特组，马斯特里赫特
    'Bagaraatan':          (72, 66),        # 奈梅格特组，马斯特里赫特
    'Borogovia':           (72, 66),        # 奈梅格特组，马斯特里赫特
    'Elmisaurus':          (72, 66),        # 奈梅格特组（enwiki 单点 70）
    'Gobiraptor':          (72, 70),        # 奈梅格特组（enwiki 72–70）
    'Nemegtomaia':         (75, 66),   # 属级并集：巴伦戈约特 75–71 + 奈梅格特 71–66；原只写 72–70，只覆盖奈梅格特中段
    'Nemegtonykus':        (72, 66),        # 奈梅格特组，马斯特里赫特
    'Oksoko':              (72, 66),        # 奈梅格特组，马斯特里赫特
    'Rinchenia':           (72, 66),        # 奈梅格特组，马斯特里赫特
    'Saurornithoides':     (85, 66),   # 扎多赫塔 + 奈梅格特（PBDB 100.5–66）；旧值 (75,71) 只取扎多赫塔
    'Tochisaurus':         (72, 66),        # 奈梅格特组，马斯特里赫特
    'Zanabazar':           (72, 66),        # 奈梅格特组，马斯特里赫特
    'Barsboldia':          (72, 66),        # 奈梅格特组，马斯特里赫特
    'Homalocephale':       (72, 66),        # 奈梅格特组，马斯特里赫特
    'Prenocephale':        (72, 66),        # 奈梅格特组，马斯特里赫特
    'Gravemys':            (83.6, 66),      # 巴伦戈约特组 + 奈梅格特组（PBDB）
    'Kuhnemys':            (100.5, 66),     # 巴彦希雷组 + 奈梅格特组（属级跨早白垩—晚白垩）
    'Mongolemys':          (119, 66),       # Dzunbain 组（早白垩）+ 奈梅格特组
    'Mongolochelys':       (72, 66),        # 奈梅格特组，马斯特里赫特
    'Nemegtemys':          (72, 66),        # 奈梅格特组，马斯特里赫特
    'Altanulia':           (99.6, 65.5),    # 奈梅格特组（PBDB 跨格，取原始记录）
    'Buginbaatar':         (70, 70),        # Bügiyn Tsav，早马斯特里赫特（enwiki 70）
    'Gobipteryx':          (84, 66),   # 扎多赫塔 + 奈梅格特（PBDB 83.6–66）；旧值 (75,71) 只取扎多赫塔
    'Gurilynia':           (70, 66),        # Gurilyn Tsav（enwiki 70–66）
    'Teviornis':           (70, 70),        # 奈梅格特组（enwiki 70）
    'Brodavis':            (80.5, 66),      # B. mongoliensis 在奈梅格特组；属级含北美 Campanian 的种
    # ══ 蒙古第二辑：扎多赫塔组 ══════════════════════════════════════════
    'Aepyornithomimus':    (75, 71),        # 扎多赫塔组（坎潘 75）
    'Almas':               (75, 71),        # Ukhaa Tolgod（enwiki 75–71）
    'Archaeornithoides':   (75, 75),        # 扎多赫塔组（enwiki 单点 75）
    'Gobivenator':         (72, 72),        # 扎多赫塔组（enwiki 72）
    'Halszkaraptor':       (75, 71),        # 扎多赫塔组（enwiki 75–71）
    'Khaan':               (75, 71),        # Ukhaa Tolgod（enwiki 75–71）
    'Mahakala':            (80, 75),        # 扎多赫塔组（enwiki 单点 75，正文约 80）
    'Shri':                (75, 71),        # 巴伦戈约特 + 扎多赫塔（属级覆盖两个种）
    'Tsaagan':             (75, 75),        # 扎多赫塔组（enwiki 单点 75）
    'Haya':                (85.7, 72.2),    # Javkhlant + 扎多赫塔（enwiki Santonian–Campanian）
    'Udanoceratops':       (75, 71),        # 扎多赫塔组（坎潘期）
    'Eopinacosaurus':      (75, 71),        # 巴彦满达呼 + 扎多赫塔（enwiki 75–71）
    'Artzosuchus':         (75, 71),        # Üüden Sair（坎潘期）
    'Gobiosuchus':         (75, 71),        # Bayn Dzak（早坎潘）
    'Shamosuchus':         (83.6, 71),      # 扎多赫塔 + Iren Dabasu + Udurchukan
    'Zaraasuchus':         (75, 71),        # Zos 峡谷（晚白垩）
    'Zosuchus':            (75, 71),        # Zos 峡谷（晚白垩）
    'Hanbogdemys':         (100.5, 72.2),   # 巴彦希雷 + 扎多赫塔（属级）
    'Zangerlia':           (83.6, 72.2),    # 扎多赫塔组（PBDB）
    'Gobiates':(120, 66),  # PBDB 119.6–66（26 条，蒙古—哈萨克广布）      # 扎多赫塔 + 巴伦戈约特（PBDB）
    'Apsaravis':           (78, 71),        # Ukhaa Tolgod（enwiki 单点 78；撑成组跨度以与 75–71 相交）
    'Elsornis':            (80, 71),        # Togrogiin Shiree（enwiki 单点 80；撑成组跨度以与 75–71 相交）
    # ══ 蒙古第三辑：巴彦希雷组 ══════════════════════════════════════════
    'Achillobator':        (96, 89),        # 森诺曼—康尼亚克（enwiki 96–89）
    'Amtocephale':         (96, 89),        # 森诺曼—康尼亚克（enwiki 96–89.6）
    'Bayshinoryctes':      (96, 89),        # PBDB 93.9–83.6 取与本组相交段
    'Duonychus':           (96, 90),        # 森诺曼—早康尼亚克（enwiki 96–90）
    'Enigmosaurus':        (96, 89),        # 森诺曼—土伦（enwiki 96–89）
    'Erketu':              (96, 89),        # enwiki 96–89
    'Erlikosaurus':        (96, 89),        # enwiki 96–89
    'Garudimimus':         (96, 89),        # enwiki 96–89
    'Gobiapalone':         (96, 89),        # PBDB 取与本组相交段
    'Gobihadros':          (96, 83.6),      # enwiki 96–83.6
    'Graciliceratops':     (96, 89),        # enwiki 96–89
    'Khankhuuluu':         (92, 86),        # 土伦—桑托期
    'Kharakhutulia':       (96, 89),        # PBDB 取与本组相交段
    'Kizylkumemys':        (120, 89),       # 亚洲广布：泰国 Khok Kruat 组（模式种 K. khoratensis，阿普特）→ 乌兹别克（塞诺曼—土伦）。旧值 (96,89) 只取了拜音希雷段，把模式产地排除了
    'Lindholmemys':(100, 66),  # PBDB 100.5–66（19 条，蒙古—哈萨克广布），旧值只取了 Bostobe 一段        # 巴彦希雷 + 巴伦戈约特
    'Paragravemys':        (96, 89),        # PBDB 取与本组相交段
    'Paralligator':        (96, 70),        # 森诺曼—马斯特里赫特（enwiki 96–70）
    'Segnosaurus':         (96, 86),        # enwiki 102–86，取与本组相交段
    'Talarurus':           (96, 89),        # enwiki 96–89
    'Tsagandelta':         (96, 86),        # enwiki 102–86，取与本组相交段
    'Tsagantegia':         (92, 86),        # enwiki 92–86
    # ══ 蒙古第四辑：扎多赫塔组微体动物群 ══════════════════════════════════
    # 单个属的年代一律取组跨度 75–71（Dashzeveg et al. 2005）；原文给单点或旧框架的属见注释。
    'Kol':                 (75, 71),        # Ukhaa Tolgod（enwiki 单点 75）
    'Adamisaurus':         (75, 71),        # 扎多赫塔组
    'Aiolosaurus':         (75, 71),        # 扎多赫塔组（enwiki 单点 80，按组年代记）
    'Bainguis':            (75, 71),        # 扎多赫塔组
    'Carusia':             (75, 71),        # 扎多赫塔 + 巴伦戈约特
    'Cherminotus':         (75, 71),        # 扎多赫塔组（enwiki 单点 75）
    'Conicodontosaurus':   (75, 71),        # 扎多赫塔组
    'Ctenomastax':         (75, 71),        # Ukhaa Tolgod
    'Eoxanta':             (75, 71),        # 扎多赫塔组
    'Estesia':             (75, 71),        # Ukhaa Tolgod（enwiki 75–71）
    'Flaviagama':          (75, 71),        # 扎多赫塔组
    'Gilmoreteius':        (75, 71),        # 扎多赫塔 + 巴伦戈约特
    'Globaura':            (75, 71),        # Ukhaa Tolgod
    'Gobekko':             (75, 71),        # 扎多赫塔组（enwiki 单点 75）
    'Gobiderma':           (75, 71),        # 扎多赫塔组
    'Gobinatus':           (75, 71),        # 扎多赫塔组
    'Gurvansaurus':        (75, 71),        # 扎多赫塔组
    'Isodontosaurus':      (75, 71),        # 扎多赫塔组
    'Mimeosaurus':         (75, 71),        # 扎多赫塔 + 巴伦戈约特（enwiki 84.9–70.6，取与本单元相交段）
    'Myrmecodaptria':      (75, 71),        # Ukhaa Tolgod
    'Ovoo':                (75, 71),        # 扎多赫塔组（enwiki 单点 80，按组年代记）
    'Parmeosaurus':        (75, 71),        # 扎多赫塔组
    'Phrynosomimus':       (75, 71),        # 扎多赫塔组
    'Pleurodontagama':     (75, 71),        # Khermeen Tsav
    'Priscagama':          (75, 71),        # 扎多赫塔 + 巴伦戈约特
    'Saichangurvel':       (75, 71),        # Ukhaa Tolgod
    'Shinisauroides':      (75, 71),        # 扎多赫塔组
    'Slavoia':(120, 66),  # PBDB 119.6–66（8 条，蒙古 Baruungoyot 至 Bostobe）        # 扎多赫塔 + 巴伦戈约特（属级另含早白垩记录，见注释）
    'Tchingisaurus':       (75, 71),        # 扎多赫塔组
    'Telmasaurus':         (75, 71),        # 扎多赫塔 + 巴伦戈约特（enwiki 80–71）
    'Temujinia':           (75, 71),        # Ukhaa Tolgod
    'Xihaina':             (75, 71),        # 扎多赫塔组
    'Zapsosaurus':         (75, 71),        # 扎多赫塔组
    'Asiatherium':         (75, 71),        # 扎多赫塔组（enwiki 单点 83.6，按组年代记）
    'Barunlestes':         (75, 71),        # 扎多赫塔组
    'Bulganbaatar':        (75, 71),        # 扎多赫塔组（enwiki 84–81 为旧年代框架）
    'Chulsanbaatar':       (84.9, 70.6),    # 扎多赫塔 + 巴伦戈约特（enwiki 原值）
    'Deltatheroides':      (75, 71),        # 扎多赫塔组
    'Djadochtatherium':    (75, 71),        # 扎多赫塔 + 巴伦戈约特
    'Hyotheridium':        (75, 71),        # 扎多赫塔组（enwiki ?晚圣通—早坎潘，按组年代记）
    'Kamptobaatar':        (75, 71),        # 扎多赫塔组
    'Kennalestes':         (75, 71),        # 扎多赫塔 + 巴彦满达呼
    'Maelestes':           (75, 71),        # 扎多赫塔组（enwiki 71–75）
    'Mangasbaatar':        (75, 71),        # 扎多赫塔组
    'Sloanbaatar':         (75, 71),        # 扎多赫塔组
    'Tombaatar':           (75, 71),        # Ukhaa Tolgod
    # ══ 清理占位符补入的真实属 ══════════════════════════════════════════
    'Compsognathus':       (151, 145),      # 索伦霍芬 / Canjuers（原文 150.8–145；外扩到 151 才能落到 148 帧，窗口 145.5–150.5）
    'Nanuqsaurus':         (73, 66),        # Prince Creek（enwiki 单点 73；撑到组跨度）
    'Alaskacephale':       (70, 69),        # Prince Creek（enwiki 70–69）
    'Unnuakomys':          (69, 66),        # Prince Creek（enwiki 单点 69；撑到组跨度）
    'Catopsbaatar':        (72, 70),        # 巴伦戈约特组（enwiki 单点 72）
    # ══ 蒙古第五辑：巴伦戈约特组 ══════════════════════════════════════
    # 单产地属一律取组跨度 75–71（Dashzeveg et al. 2005）；原文给别的值的见注释。
    'Breviceratops':       (75, 71),
    'Ceratonykus':         (75, 71),        # 原文 taxobox 记 Maastrichtian，实产 Baruungoyot（坎潘）
    'Harenadraco':         (75, 71),        # 原文单点 72
    'Hollanda':            (75, 71),        # Khermeen Tsav（原文 75）
    'Hulsanpes':           (75, 72),        # 原文 75–72
    'Jaculinykus':         (75, 71),        # 原文 72–71
    'Khulsanurus':         (75, 71),        # Khulsan（坎潘期）
    'Kuru':                (75, 71),        # 原文 72–71
    'Natovenator':         (75, 71),        # 原文 72–71
    'Ondogurvel':          (75, 71),        # 原文单点 72.1
    'Parvicursor':         (75, 71),        # 原文单点 72
    'Quaesitosaurus':      (75, 71),        # 原文 72–66，取与本组相交段
    'Saichania':           (75, 71),        # 原文 taxobox 记 Maastrichtian，实产 Baruungoyot
    'Tylocephale':         (75, 71),        # 同上
    'Gobipipus':           (80, 71),        # 原文 80–76；撑到组跨度以与本单元相交
    'Nessovbaatar':        (84.9, 70.6),    # 原文 84.9–70.6
    'Zofialestes':         (75, 71),
    'Altanteius':          (75, 71),
    'Aprisaurus':          (75, 71),
    'Barungoia':           (75, 71),
    'Campedosaurus':       (75, 71),
    'Chamaeleognathus':    (75, 71),
    'Cherminsaurus':       (75, 71),
    'Cretagama':           (75, 71),
    'Cyclurasia':          (75, 71),
    'Darchansaurus':       (75, 71),
    'Desertiguana':        (75, 71),
    'Erdenetesaurus':      (75, 71),
    'Gladidenagama':       (75, 71),
    'Gobileon':            (75, 71),
    'Igua':                (75, 71),
    'Mongolochamops':      (75, 71),
    'Morunasius':          (75, 71),
    'Parameiva':           (75, 71),
    'Paravaranus':         (75, 71),
    'Polrussia':           (75, 71),
    'Prodenteia':          (75, 71),
    'Proplatynotia':       (75, 71),        # 原文单点 75
    'Pyramicephalosaurus': (75, 71),        # PBDB 83.5–70.6 取与本组相交段
    'Saniwides':           (75, 71),
    'Tuberocephalosaurus': (75, 71),
    'Otwayemys':            (115, 108),  # 澳洲，阿普特—阿尔布
    'Plesiochelys':        (165, 145),   # 欧洲 + 中亚；Balabansai 组有 165.3–161.5 的记录（PBDB），旧值 (155,145) 只取欧洲晚侏罗
    'Sinemys':              (130, 120),  # 中国，巴列姆—阿普特
    'Xinjiangchelys':       (168, 149),  # 石树沟群 168–160 + 齐古组（X. qiguensis 158–149）；旧值 160 起把模式产地的齐古组排除了

    # ══ 硬骨鱼 / 软骨鱼补全（2026-11-14）══════════════════════════

    # ══ 两栖类 / 坚蜥类 / 三列齿兽 / 有鳞类 / 二齿兽 / 劳氏鳄 / 植龙 ══
    'Beelzebufo':           (72, 66),    # 马达加斯加 Maevarano，坎潘—马斯特里赫特
    'Chunerpeton':          (165, 160),  # 内蒙古道虎沟（九龙山组，165–160 Ma）；道虎沟生物群的标志性有尾类
    'Liaobatrachus':        (125, 122),  # 燕辽义县组，阿普特期
    'Desmatosuchus':        (221, 210),  # 美国 Chinle，诺利期
    'Stagonolepis':         (221, 206),  # 苏格兰 Lossiemouth，卡尼—诺利期
    'Typothorax':           (216, 203),  # 美国 Chinle，诺利—瑞替期
    'Bienotherium':         (200, 190),  # 云南禄丰，赫塘—辛涅缪尔
    'Kayentatherium':       (196, 190),  # 美国 Kayenta 组，辛涅缪尔期
    'Dalinghosaurus':       (125, 122),  # 燕辽义县组，阿普特期
    'Yabeinosaurus':        (125, 122),  # 燕辽义县组，阿普特期
    'Dinodontosaurus':        (242, 227),   # 圣玛丽亚组 16 条记录跨两个组合带；PBDB 241.5–227.3——属级区间本应跨两个组合带，旧值 (233,228) 是单元跨度
    'Ischigualastia':       (231, 229),  # 阿根廷 Ischigualasto，卡尼期
    'Postosuchus':          (227, 210),  # 美国 Chinle / Dockum，诺利期
    'Smilosuchus':          (221, 205),  # 美国 Chinle，诺利期

    # ── 中国肯氏兽动物群（中三叠安尼期—拉丁期，247–242 Ma）──────────

    # ── 三叠纪伪鳄类 / 宽额鲵类 ────────────────────────────────
    'Rutiodon':              (228.0, 213.0),  # 北美钦利组等，卡尼—诺利
    'Pseudopalatus':         (223.0, 213.0),  # 北美西南，诺利期，吻部具装饰性脊
    'Leptosuchus':           (228.0, 215.0),  # 北美，卡尼期，植龙科基干
    'Angistorhinus':         (232.0, 220.0),  # 北美+摩洛哥，卡尼期
    'Nicrosaurus':           (216.0, 203.0),  # 西欧 Stubensandstein，诺利期
    'Mystriosuchus':         (216.0, 208.0),  # 西欧，诺利期，吻极细长、半水生
    'Saurosuchus':           (231.0, 225.0),  # 阿根廷伊斯基瓜拉斯托组，卡尼期，劳氏鳄类最早的大体型掠食者
    'Fasolasuchus':          (227.0, 213.0),  # 阿根廷 Los Colorados 组，诺利期，已知最大的劳氏鳄类之一
    'Rauisuchus':            (233.0, 228.0),  # 巴西，卡尼期
    'Teratosaurus':          (215.0, 203.0),  # 德国 Stubensandstein，诺利期
    'Poposaurus':            (228.0, 215.0),  # 北美，卡尼—诺利期，两足行走的劳氏鳄类
    'Aetosaurus':            (216.0, 203.0),  # 德国，诺利期，坚蜥类里体型最小的一类
    'Paratypothorax':        (223.0, 208.0),  # 北美+西欧，诺利期
    'Longosuchus':           (228.0, 220.0),  # 北美+摩洛哥，卡尼期
    'Scutarx':               (223.0, 213.0),  # 北美钦利组，诺利期
    'Ornithosuchus':         (233.0, 228.0),  # 苏格兰 Lossiemouth，卡尼期，两足
    'Riojasuchus':           (227.0, 213.0),  # 阿根廷，诺利期
    'Venaticosuchus':        (233.0, 228.0),  # 阿根廷伊斯基瓜拉斯托组，卡尼期
    'Metoposaurus':          (227.0, 208.0),  # 西欧，诺利期，宽额鲵科模式属

    # ── 离片椎类 / 干群无足类 ──────────────────────────────────
    'Chinlestegophis':     (220.0, 210.0),  # Pardo et al. 2017 PNAS——科罗拉多钦利组卡尼期干群无足类
    'Eocaecilia':          (195.0, 183.0),  # Jenkins & Walsh 1993；San Mauro et al. 2014——亚利桑那卡延塔组，最早的无足类之一
    'Cyclotosaurus':       (216.0, 203.0),  # Schoch 2013 JSP——德国诺利期大型离片椎类
    'Plagiosaurus':        (216.0, 203.0),  # Schoch 2013 JSP——德国诺利期 Stereospondyli

    # ── 晚侏罗冈瓦纳（Cañadón Calcáreo / Tendaguru）─────────────────
    'Tehuelchesaurus':     (160.0, 150.0),  # 阿根廷丘布特省 Cañadón Calcáreo 组，Oxfordian–Tithonian；圆顶龙科，体长约 15 m、估重 9 t（Paul 2010）
    'Brachytrachelopan':   (160.0, 150.0),  # 同组；叉龙科，体长不足 10 m，颈长为其他叉龙科的 60%，专食 1–2 m 高植被
    'Almadasuchus':        (179, 170),  # 阿根廷卡尼亚东阿斯法尔托组下部（Toarcian，179–170 Ma）；不取整组 179–165，避免与生物群窗口同值
    'Dysalotosaurus':      (152.0, 145.0),  # 坦桑尼亚敦达古鲁组上启莫里阶；橡树龙科，体长 2.5 m、80 kg（Paul 2016），数千件标本产自同一骨床
    'Tendaguria':          (152.0, 145.0),  # 同组；体长约 20 m，神经棘几乎消失，系统位置未定（或多孔椎龙类、或图里亚龙类）
    'Ostafrikasaurus':     (152.0, 145.0),  # 同组上恐龙段；仅一颗 4.9 cm 牙齿，齿冠具厚锯齿与 11 条舌面隆突，是最早的棘龙科记录
    'Australodocus':       (152.0, 145.0),  # 同组；梁龙科，体长 17 m、4 t，冈瓦纳唯一确切的晚侏罗梁龙科

    # ── 澳大利亚 / 西非（侏罗—早白垩）─────────────────────────────
    'Rhoetosaurus':        (168.0, 160.0),  # 昆士兰 Walloon Coal Measures（Bathonian–Callovian）；体长 12–15 m，澳洲已知最完整的中生代蜥脚类骨架，也是澳洲最古老的恐龙之一
    'Ozraptor':            (171.0, 168.0),  # 西澳 Colalura 砂岩（Bajocian，约 170 Ma）；正模仅一段胫骨远端（8×4 cm），推测体长 2 m，可能是最古老的阿贝力龙超科
    'Koolasuchus':         (125.0, 118.0),  # 维多利亚 Strzelecki 群（Aptian，约 120 Ma）；小嘴螈科，体长 3–5 m，离片椎类最后的孑遗，极地冷水河流中的伏击者
    'Minmi':               (115.0, 105.0),  # 昆士兰 Bungil 组（Aptian–Albian）；南半球第一个被命名的甲龙，体长 2–3 m，背部骨甲与尾侧棘刺
    'Muttaburrasaurus':    (107.0, 103.0),  # 昆士兰 Mackunda 组（Albian）；体长 7–8 m，中空突起的鼻部可能用于发声，澳洲最完整的恐龙骨架之一
    'Jobaria':             (167.0, 161.0),  # 尼日尔 Tiourarén 组（Bathonian–Oxfordian，2009 年修正）；体长 21.3 m、22.4 t，标本完整度 95%，脊椎构造原始、无鞭状尾
    'Afrovenator':         (167.0, 161.0),  # 同组；体长 8 m，斑龙科，头骨近乎完整，牙齿 5 cm，前肢三爪
    'Spinostropheus':     (167.0, 164.0),  # Tiourarén 组，尼日尔

    # ── 北美（莫里森 / Cloverly / 恐龙公园）────────────────────────
    'Coelurus':            (155.0, 148.0),  # 莫里森组；体长 2.4 m、20 kg，尾椎中空（属名本义），莫里森组第一种被命名的小型兽脚类（Marsh 1879）
    'Marshosaurus':        (155.0, 152.0),  # 莫里森组克利夫兰-劳埃德采石场；头骨长 60 cm、体长 5–6 m，皮亚尼兹基龙科（Madsen 1976；Benson 2009）
    'Stokesosaurus':       (156.0, 148.0),  # 莫里森组；已知材料仅两件肠骨，泛暴龙类，与始暴龙近缘（Madsen 1974；Brusatte & Carr 2016）
    'Hesperosaurus':       (156.0, 150.0),  # 莫里森组下部第 1 地层带；体长 6–7 m、2–3 t，背板比剑龙低而长，保存了首个剑龙类背板角质鞘印痕（Carpenter et al. 2001）
    'Tanycolagreus':       (153.0, 148.0),  # 莫里森组；体长约 3.3 m，前肢相对长，原始虚骨龙类（Carpenter et al. 2005）
    'Sauropelta':          (115.0, 108.0),  # Cloverly 组；体长 5 m，结节龙科最早且最原始的成员之一，肩部具大型骨棘，尾长占体长近一半（Ostrom 1970；Carpenter 1984）
    'Chasmosaurus':        (77.0, 75.0),  # 恐龙公园组；体长 5–6 m、3.6 t，头盾具两对大孔，开角龙亚科的模式属（Lambe 1914）
    'Struthiomimus':       (77.0, 66.0),  # 恐龙公园组—地狱溪组；体长 4 m，似鸟龙科，后肢胫骨长于股骨，奔跑速度估计可达 50 km/h（Osborn 1912）

    # ── 北美知名动物群补遗 ──────────────────────────────────────
    'Vancleavea':          (228.0, 210.0),  # 钦利组；体长 1.2–3.9 m，全身覆骨质鳞甲、尾部有 30 片高骨板组成竖鳍，半水生（Long & Murry 1995；Nesbitt et al. 2009）
    'Machaeroprosopus':    (223.0, 208.0),  # 钦利组；体长可达 8 m，鼻部有刀状骨质冠，是钦利组最常见的植龙之一（Long & Murry 1995）
    'Oligokyphus':         (195.0, 183.0),  # 卡延塔组；三瘤齿兽科，体长约 50 cm，仍保留退化的方骨—方轭骨关节，不是哺乳类（Hennig 1922）
    'Fruitadens':          (155.0, 148.0),  # 莫里森组；体长 65–75 cm、500–750 g，已知最小的鸟臀目恐龙之一，异齿龙科（Butler et al. 2010）
    'Nanosaurus':          (155.0, 148.0),  # 莫里森组；体长约 1.2 m，二足善跑，分类长期混乱（曾归入 Othnielia/Nanosaurus 多名）（Marsh 1877；Carpenter & Galton 2018）
    'Lambeosaurus':        (76.0, 74.0),  # 恐龙公园组；体长 9–15 m，头冠呈斧状前倾，冠内鼻管位于前部（Parks 1923）
    'Stegoceras':          (77.0, 74.0),  # 恐龙公园组；体长 2 m，颅顶穹隆厚达 7 cm，肿头龙类的模式属（Lambe 1902）
    'Panoplosaurus':       (77.0, 74.0),  # 恐龙公园组；体长 5–7 m，结节龙科，肩部有大片融合骨甲（Lambe 1919）
    'Anodontosaurus':      (77, 68),  # 恐龙公园组至马蹄谷组；体长 5 m，尾槌宽扁，正模因保存破损被误认为「无齿」（Sternberg 1929；Penkalski 2018）
    'Bambiraptor':         (80.0, 74.0),  # 双药组；体长 0.7 m、2 kg，驰龙科，脑容量/体型比为已知恐龙最大，标本完整度 95%（Burnham et al. 2000）
    'Achelousaurus':       (76.0, 74.0),  # 双药组最上层；体长 6 m，鼻部为骨质隆起而非角，头盾顶端一对短角，厚鼻龙族（Sampson 1996）
    'Gryposaurus':         (80.0, 74.0),  # 双药组—恐龙公园组；体长 8–9 m，鼻部拱起呈钩状，鸭嘴龙科（Lambe 1914）
    'Kritosaurus':         (80, 73),   # 柯特兰组 + Judith River；PBDB 85.7–66，旧值 (75,73) 偏新导致 78 帧落窗外
    'Sphaerotholus':       (76.0, 66.0),  # 柯特兰组 De-na-zin 段（S. goodwini，76–73 Ma）至地狱溪组（S. buchholtzae，68–66 Ma）；属级取并集（Williamson & Carr 2002）
    'Microvenator':        (115.0, 108.0),  # Cloverly 组；体长 1.2 m（未成年个体），已知最原始的窃蛋龙类，1933 年 Brown 因混入恐爪龙牙齿误称「巨齿龙」（Ostrom 1970）
    'Zephyrosaurus':       (115.0, 108.0),  # Cloverly 组；体长 1.8 m，棱齿龙类，可能营穴居（Sues 1980）
    'Aquilops':            (108.0, 104.0),  # Cloverly 组；颅骨仅 84 mm（幼体），估成体体长 60 cm、1.5 kg，美洲最早的确切新角龙类（Farke et al. 2014）
    'Hippodraco':          (137, 133),  # Yellow Cat 段（137–132.6）；原写 130–124
    'Iguanacolossus':      (139, 133),  # Yellow Cat 段（139.1–132.6）；原写 130–124
    'Revueltosaurus':      (223.0, 210.0),  # 钦利组；牙齿与早期鸟臀目几乎无法区分，长期被当成三叠纪鸟臀目恐龙，2004 年找到完整骨骼后改归镶嵌踝类主龙（Hunt 1989；Parker et al. 2005）
    'Mymoorapelta':        (155.0, 148.0),  # 莫里森组第 4–5 地层带；体长 2.7 m，已知最早的甲龙类之一，与怪嘴龙并列（Kirkland & Carpenter 1994）
    'Koparion':            (155.0, 148.0),  # 莫里森组；仅一枚牙齿，齿冠似解剖刀，伤齿龙科，是該科最古老的记录之一（Chure 1994）
    'Yurgovuchia':         (139, 133),  # Yellow Cat 段（139.1–132.6）；原写 130–124
    'Moabosaurus':         (137, 133),  # Yellow Cat 段（137–132.6）；原写 128–122
    'Martharaptor':        (137, 133),  # Yellow Cat 段（137–132.6）；原写 130–124
    'Nedcolbertia':        (137, 133),  # Yellow Cat 段（137–132.6）；原写 130–124
    'Atrociraptor':        (76.0, 71.0),  # 马蹄谷组；驰龙科，头骨粗壮、牙齿深锯齿，2022 年研究认为适合攻击大型猎物（Currie & Varricchio 2004）
    'Scolosaurus':         (77.0, 74.0),  # 恐龙公园组下部；体长 6 m，尾槌圆锥形、肩部有大棘刺，长期被误当成包头龙（Nopcsa 1928；Penkalski 2013）
    'Dakotaraptor':        (67.0, 66.0),  # 地狱溪组；体长 5 m，已知最大的驰龙类之一，尺骨有羽茎瘤，证明大型驰龙前肢长飞羽（DePalma et al. 2015）
    'Acheroraptor':        (67.0, 66.0),  # 地狱溪组；仅上颌骨与齿骨，已知最晚的驰龙类之一，与达科塔盗龙同期（Evans et al. 2013）
    'Alphadon':            (79, 66),   # 北美西部，坎潘早期—马斯特里赫特；Judith River 有 13 条记录（PBDB 83.6–72.2），旧值 (75,66) 偏新
    'Bistahieversor':      (75.0, 73.0),  # 柯特兰组；体长 9 m，北美最完整的基干暴龙类颅骨，64 颗牙、眼上有额外开孔（Carr & Williamson 2010）
    'Ziapelta':            (74.0, 72.0),  # 柯特兰组猎人冲积段；体长 4.6–6.1 m，以新墨西哥齐亚族的太阳图腾命名（Arbour et al. 2014）
    'Bisticeratops':       (75.0, 73.0),  # 柯特兰组；体长 5 m，开角龙亚科，头骨上有暴龙类咬痕且部分愈合（Dalman et al. 2022）
    'Ojoceratops':         (70.0, 66.0),  # 奥霍阿拉莫组；外形极似三角龙，方形颈盾，鳞状骨是自衍征（Sullivan & Lucas 2010）
    'Glyptodontopelta':    (69.0, 66.0),  # 奥霍阿拉莫组；仅皮内成骨，结节龙科，属名意为「雕齿兽的装甲」（Ford 2000；Burns 2008）

    # ── 南美（三叠纪—白垩纪，逐属独立年代）───────────────────────────
    'Exaeretodon':           (233.0, 205.0),  # 横齿兽科
    'Hyperodapedon':         (231, 206),  # 喙头龙目；全球卡尼—诺利。旧值 (231,225) 只覆盖卡尼期，把印度默莱里组上段的诺利记录排除了
    'Chiniquodon':           (233.0, 221.0),  # 奇尼瓜齿兽科
    'Massetognathus':        (233.0, 221.0),  # 横齿兽科
    'Coloradisaurus':        (227.0, 213.0),  # 大椎龙科
    'Lessemsaurus':          (227.0, 213.0),  # 黑丘龙科
    'Zupaysaurus':           (213.0, 208.0),  # 新兽脚类
    'Gnathovorax':           (233.0, 230.0),  # 艾雷拉龙科
    'Pampadromaeus':         (233.0, 230.0),  # 基干蜥脚形类
    'Sacisaurus':            (226.0, 223.0),  # 西里龙科
    'Brasilodon':               (226, 216),  # 巴西南里奥格兰德州卡图里塔组（诺利期）；原文即含 Brasilitherium 区间
    'Riograndia':            (226.0, 221.0),  # 三棱齿兽科
    'Jachaleria':            (227.0, 216.0),  # 史达勒克兽科
    'Mussaurus':             (215.0, 205.0),  # 板龙科
    'Patagosaurus':          (175.0, 168.0),  # 鲸龙科
    'Piatnitzkysaurus':      (170.0, 165.0),  # 皮亚尼兹基龙科
    'Eoabelisaurus':         (179.0, 176.0),  # 阿贝力龙科
    'Bagualia':              (179.0, 174.0),  # 真蜥脚类
    'Manidens':              (172.0, 167.0),  # 畸齿龙科
    'Condorraptor':          (175.0, 170.0),  # 皮亚尼兹基龙科
    'Volkheimeria':          (175.0, 165.0),  # 真蜥脚类
    'Asfaltovenator':        (180.0, 176.0),  # 异特龙超科
    'Amargasaurus':          (129.0, 125.0),  # 叉龙科
    'Zapalasaurus':          (130.0, 125.0),  # 雷巴齐斯龙科
    'Mapusaurus':            (97.0, 93.0),  # 鲨齿龙科
    'Skorpiovenator':        (95.0, 93.0),  # 阿贝力龙科
    'Cathartesaura':         (96.0, 94.0),  # 雷巴齐斯龙科
    'Limaysaurus':           (99.0, 95.0),  # 雷巴齐斯龙科
    'Ekrixinatosaurus':      (99.0, 97.0),  # 阿贝力龙科
    'Megaraptor':            (91.0, 88.0),  # 大盗龙科
    'Antarctosaurus':        (85.0, 80.0),  # 南极龙科
    'Rocasaurus':           (73, 66),   # 艾伦组 73–66（中坎潘—马斯特里赫特）；旧值 (78,73) 整体偏老 5 Myr
    'Panamericansaurus':    (73, 66),   # 艾伦组 73–66（中坎潘—马斯特里赫特）；旧值 (78,73) 整体偏老 5 Myr
    'Patagopelta':           (73.0, 68.0),  # 副甲龙类
    'Aucasaurus':            (85.0, 80.0),  # 阿贝力龙科
    'Koleken':               (71.0, 68.0),  # 阿贝力龙科
    'Baurutitan':            (72.0, 68.0),  # 岩盔龙类
    'Uberabatitan':          (71.0, 66.0),  # 岩盔龙类
    'Maxakalisaurus':        (85.0, 80.0),  # 风神龙族
    'Trigonosaurus':         (72.0, 68.0),  # 岩盔龙类
    'Aeolosaurus':           (83.0, 70.0),  # 风神龙族模式属
    'Gondwanatitan':         (85.0, 80.0),  # 风神龙族
    'Mariliasuchus':         (85.0, 70.0),  # 诺托鳄类
    'Uruguaysuchus':         (100, 90),   # 乌拉圭吉琼组（Pol et al. 2014 称 middle Cretaceous）；PBDB 的 100.5–83.6 是阶粗格
    'Adamantinasuchus':      (85.0, 80.0),  # 诺托鳄类

    # ── 南美第二批（逐属独立年代）───────────────────────────────
    'Sanjuansaurus':         (231.0, 228.0),  # 艾雷拉龙科
    'Adeopapposaurus':       (199.0, 190.0),  # 大椎龙科
    'Allkaruen':             (180, 169),  # 双型齿翼龙类
    'Bajadasaurus':          (140.0, 134.0),  # 叉龙科
    'Leinkupal':             (137.0, 134.0),  # 梁龙亚科
    'Ninjatitan':            (140.0, 134.0),  # 泰坦巨龙形类
    'Amargatitanis':         (130.0, 125.0),  # 泰坦巨龙类
    'Ligabueino':            (130.0, 125.0),  # 阿贝力龙超科
    'Agustinia':             (116.0, 100.0),  # 雷巴齐斯龙科
    'Rayososaurus':          (116.0, 110.0),  # 雷巴齐斯龙科
    'Tyrannotitan':          (110.0, 100.0),  # 鲨齿龙科
    'Chubutisaurus':         (110.0, 100.0),  # 泰坦巨龙形类
    'Santanadactylus':       (115.0, 108.0),  # 翼手龙类
    'Tupandactylus':         (112.0, 108.0),  # 古神翼龙科
    'Thalassodromeus':       (110.0, 108.0),  # 掠海翼龙科
    'Buitreraptor':          (97.0, 93.0),  # 驰龙科
    'Najash':                (95.0, 93.0),  # 基干蛇类
    'Gualicho':              (94.0, 91.0),  # 坚尾龙类
    'Caiuajara':           (125, 113),   # 早白垩阿普特—阿尔布（Goio-Erê 组）；旧值 (85,80) 是 2014 年论文的桑托阶定年，已修正
    'Alvarezsaurus':         (86.0, 83.0),  # 阿瓦拉慈龙科
    'Patagopteryx':          (85.0, 80.0),  # 真鸟类
    'Neuquenornis':          (85.0, 83.0),  # 反鸟亚纲
    'Dinilysia':             (85.0, 80.0),  # 恐蛇科
    'Comahuesuchus':         (86.0, 84.0),  # 诺托鳄类
    'Lomasuchus':            (88.0, 84.0),  # 佩罗鳄科
    'Wargosuchus':           (86.0, 84.0),  # 包鲁鳄科
    'Patagonykus':           (86.0, 84.0),  # 阿瓦拉慈龙科
    'Bonatitan':            (73, 66),   # 艾伦组 73–66（中坎潘—马斯特里赫特）；旧值 (78,73) 整体偏老 5 Myr
    'Willinakaqe':          (73, 66),   # 艾伦组 73–66（中坎潘—马斯特里赫特）；旧值 (78,73) 整体偏老 5 Myr
    'Lapampasaurus':        (73, 66),   # 艾伦组 73–66（中坎潘—马斯特里赫特）；旧值 (78,73) 整体偏老 5 Myr
    'Bonapartenykus':       (73, 66),   # 艾伦组 73–66（中坎潘—马斯特里赫特）；旧值 (78,73) 整体偏老 5 Myr
    'Bonapartesaurus':       (80.0, 70.0),  # 鸭嘴龙科
    'Aerotitan':             (70.0, 66.0),  # 神龙翼龙科
    'Limenavis':             (70.0, 66.0),  # 扇尾类
    'Enantiornis':           (70.0, 66.0),  # 反鸟亚纲
    'Soroavisaurus':         (70.0, 66.0),  # 反鸟亚纲鸟龙鸟科
    'Pycnonemosaurus':       (72.0, 70.0),  # 阿贝力龙科
    'Stratiotosuchus':       (90.0, 80.0),  # 包鲁鳄科
    'Campinasuchus':         (90.0, 80.0),  # 包鲁鳄科
    'Gondwanasuchus':        (90.0, 80.0),  # 包鲁鳄科
    'Aplestosuchus':         (90.0, 80.0),  # 包鲁鳄科
    'Pissarrachampsa':       (70.0, 66.0),  # 包鲁鳄科
    'Peirosaurus':           (72.0, 66.0),  # 佩罗鳄科
    'Uberabasuchus':         (72.0, 66.0),  # 佩罗鳄科

    # ── 南美第三批（逐属独立年代）───────────────────────────────
    'Cearadactylus':         (115.0, 108.0),  # 鸟掌翼龙科
    'Brasileodactylus':      (115.0, 108.0),  # 鸟掌翼龙科
    'Unwindia':              (115.0, 108.0),  # 枪嘴翼龙科
    'Bicentenaria':          (97.0, 93.0),  # 虚骨龙类
    'Alnashetri':            (97.0, 93.0),  # 阿瓦拉慈龙超科
    'Priosphenodon':         (97.0, 93.0),  # 楔齿蜥类
    'Oxalaia':               (100.0, 94.0),  # 棘龙科
    'Overosaurus':           (86, 80),  # 阿根廷阿纳克莱托组（86–80 Ma）；泰坦巨龙类
    'Neuquenraptor':         (90.0, 88.0),  # 驰龙科半鸟亚科
    'Madtsoia':             (90, 66),   # 尼日尔 In Beceten（89.8–83.6）+ 马达加斯加 + 阿根廷；旧值只取末白垩段
    'Patagomaia':            (72.0, 68.0),  # 哺乳形类
    'Maip':                  (72.0, 68.0),  # 大盗龙科
    'Isasicursor':           (72.0, 68.0),  # 薄板类
    'Nullotitan':            (72.0, 68.0),  # 泰坦巨龙类
    'Secernosaurus':        (75, 66),   # 艾伦组 73–66（中坎潘—马斯特里赫特）；旧值 (78,73) 整体偏老 5 Myr
    'Talenkauen':            (70.0, 66.0),  # 薄板类
    'Maaradactylus':         (115.0, 108.0),  # 鸟掌翼龙科
    'Faxinalipterus':        (226.0, 216.0),  # 三叠纪的翼龙形类
    'Coloniatherium':        (72.0, 68.0),  # 干群兽类（南贼兽类）
    'Reigitherium':          (72.0, 68.0),  # 干群兽类
    'Aoniraptor':            (96.0, 91.0),  # 大盗龙类
    'Ilokelesia':            (97.0, 93.0),  # 阿贝力龙科
    'Choconsaurus':          (97.0, 93.0),  # 泰坦巨龙类
    'Taurovenator':          (97.0, 93.0),  # 鲨齿龙科
    'Viavenator':            (86.0, 84.0),  # 阿贝力龙科
    'Tratayenia':            (86.0, 84.0),  # 大盗龙科
    'Barreirosuchus':        (90.0, 80.0),  # 包鲁鳄科
    'Caipirasuchus':         (90.0, 80.0),  # 泥炭鳄科
    'Notobatrachus':         (184, 165),  # 原始蛙类
    'Prochelidella':         (119, 66),  # 蛇颈龟科；**属级区间是 5 个种的并集**——P. cerrobarcinae 119.6–113.2（丘布特 Cerro Barcino，模式种）、P. buitreraensis 110.1–106.3、P. argentinae 100.5–89.8、P. portezuelae 93.9–85.7、P. palomoi 83.6–72.2，另有未定种到 66；旧值 (96,80) 只写了 Bajo Barreal + Anacleto 两处
    'Yaminuechelys':         (84, 66),  # 阿根廷 Anacleto / Dorotea（桑托 84–72）+ La Colonia / Allen（马斯特里赫特 72–66）；Salamanca 为古新世，网格外,  # 蛇颈龟科
    'Arackar':               (80.0, 66.0),  # 岩盔龙类
    'Quilmesaurus':         (73, 66),   # 艾伦组 73–66（中坎潘—马斯特里赫特）；旧值 (78,73) 整体偏老 5 Myr
    'Huallasaurus':          (72.0, 68.0),  # 鸭嘴龙科
    'Kelumapusaura':        (73, 66),   # 艾伦组 73–66（中坎潘—马斯特里赫特）；旧值 (78,73) 整体偏老 5 Myr
    'Gonkoken':              (72.0, 68.0),  # 基干鸭嘴龙类
    'Menucocelsior':        (73, 66),   # 艾伦组 73–66（中坎潘—马斯特里赫特）；旧值 (78,73) 整体偏老 5 Myr

    # ── 南美晚三叠世小型类群 ────────────────────────────────────
    'Bagualosaurus':         (233.0, 228.0),  # 蜥脚形类
    'Nhandumirim':           (233.0, 228.0),  # 蜥脚形类
    'Probainognathus':       (233.0, 221.0),  # 新颌兽类
    'Teyumbaita':            (225.0, 216.0),  # 喙头龙类
    'Prozostrodon':          (226.0, 216.0),  # 巴西齿兽科
    'Siriusgnathus':         (226.0, 216.0),  # 横齿兽科

    # ── 南极 / 南美第四批（逐属独立年代）───────────────────────────
    'Morrosaurus':           (72.0, 66.0),  # 南极詹姆斯罗斯岛雪丘岛组
    'Imperobator':           (71.0, 70.0),  # 同组 Cape Lamb 段
    'Dreadnoughtus':         (75.0, 70.0),  # 阿根廷圣克鲁斯省垒丘组
    'Puertasaurus':          (70.0, 66.0),  # 阿根廷巴塔哥尼亚帕里艾克组
    'Saltasaurus':           (75.0, 70.0),  # 阿根廷萨尔塔省 Lecho 组
    'Mendozasaurus':         (89.0, 86.0),  # 阿根廷门多萨省
    'Tapuiasaurus':          (120.0, 115.0),  # 巴西米纳斯吉拉斯州 Quiricó 组
    'Brasilotitan':          (72.0, 70.0),  # 巴西圣保罗州 Adamantina 组
    'Pellegrinisaurus':     (73, 66),   # 艾伦组 73–66（中坎潘—马斯特里赫特）；旧值 (78,73) 整体偏老 5 Myr
    'Lavocatisaurus':        (125.0, 115.0),  # 阿根廷内乌肯省雷尤守组
    'Pilmatueia':            (137.0, 134.0),  # 阿根廷内乌肯省穆里辛科组
    'Notocolossus':          (87.0, 84.0),  # 阿根廷门多萨省 Cerro Barcino 组
    'Adamantisaurus':        (90.0, 80.0),  # 巴西圣保罗州 Adamantina 组
    'Atacamatitan':          (80.0, 70.0),  # 智利安托法加斯塔大区 Tolar 组
    'Narambuenatitan':       (80.0, 75.0),  # 阿根廷内乌肯省内乌肯群
    'Petrobrasaurus':        (90.0, 85.0),  # 阿根廷内乌肯省 Plottier 组
    'Barrosasaurus':         (80.0, 75.0),  # 阿根廷内乌肯省阿纳克莱托组
    'Malarguesaurus':        (90.0, 86.0),  # 阿根廷门多萨省 Sierra de Reyes 组
    'Gasparinisaura':        (84.0, 72.0),  # 阿根廷内格罗河省内乌肯群
    'Anabisetia':            (94.0, 90.0),  # 阿根廷内乌肯省波特苏埃洛组
    'Macrogryphosaurus':     (90.0, 86.0),  # 阿根廷内乌肯省波特苏埃洛组
    'Notohypsilophodon':     (100.0, 90.0),  # 阿根廷丘布特省
    'Mahuidacursor':         (86.0, 80.0),  # 阿根廷内格罗河省 Bajo de la Carpa 组
    'Orkoraptor':            (76.0, 70.0),  # 阿根廷圣克鲁斯省垒丘组
    'Austrocheirus':         (75.0, 70.0),  # 同垒丘组
    'Achillesaurus':         (86.0, 84.0),  # 阿根廷内格罗河省 Bajo de la Carpa 组
    'Ixalerpeton':           (233.0, 228.0),  # 巴西圣玛丽亚组
    'Yacarerani':            (92.0, 86.0),  # 玻利维亚 Cajones 组
    'Cronopio':              (97.0, 93.0),  # 阿根廷内格罗河省坎德勒罗斯组
    'Mesungulatum':          (72.0, 66.0),  # 阿根廷内格罗河省洛斯阿拉米托斯组
    'Gondwanatherium':       (72.0, 66.0),  # 同组
    'Ferugliotherium':       (78, 66),  # 阿根廷洛斯阿拉米托斯组（坎潘—马斯特里赫特）；多瘤齿兽类，冈瓦纳少数记录之一
    'Argentoconodon':        (179.0, 178.0),  # 阿根廷丘布特省卡尼亚东阿斯法托组
    'Yungavolucris':         (70.0, 66.0),  # 阿根廷萨尔塔省 Lecho 组 El Brete 产地
    'Lectavis':              (70.0, 66.0),  # 同 El Brete 产地
    'Martinavis':            (70.0, 66.0),  # 同 El Brete 产地，另见法国与北美同期地层
    'Alamitornis':           (75.0, 66.0),  # 阿根廷内格罗河省洛斯阿拉米托斯组（坎潘—马斯特里赫特）

    # ── 巴西补遗 ────────────────────────────────────────────────
    'Irritator':             (113.0, 110.0),  # 巴西塞阿拉州罗穆阿尔多组
    'Santanaraptor':         (113.0, 110.0),  # 同组
    'Vespersaurus':          (86.0, 80.0),  # 巴西巴拉那州里约巴拉那组
    'Berthasaura':           (121.0, 113.0),  # 巴西巴拉那州戈约埃雷组
    'Itasuchus':             (72.0, 66.0),  # 巴西米纳斯吉拉斯州乌贝拉巴附近
    'Pepesuchus':            (85.0, 66.0),  # 巴西圣保罗州包鲁群
    'Morrinhosuchus':        (72.0, 68.0),  # 巴西圣保罗州 Adamantina 组
    'Baurubatrachus':        (72.0, 66.0),  # 巴西米纳斯吉拉斯州 Adamantina 组
    'Uberabatrachus':        (72.0, 66.0),  # 巴西米纳斯吉拉斯州乌贝拉巴组

    # ── 三叠纪 Chañares / 白垩纪泰坦巨龙 ──────────────────────────
    'Cerritosaurus':         (228.0, 216.0),  # 巴西圣玛丽亚组
    'Proterochampsa':        (237.0, 216.0),  # 阿根廷伊斯基瓜拉斯托组与巴西 Santa Maria 组
    'Sillosuchus':           (235.0, 221.0),  # 阿根廷圣胡安省伊斯基瓜拉斯托组
    'Austroposeidon':        (72.0, 66.0),  # 巴西圣保罗州包鲁群
    'Rinconsaurus':          (86.0, 83.0),  # 阿根廷内乌肯省下篷组
    'Muyelensaurus':         (87.0, 85.0),  # 阿根廷内乌肯省
    'Quetecsaurus':          (94.0, 90.0),  # 阿根廷门多萨省内乌肯盆地利桑德罗山组
    'Sarmientosaurus':       (100.0, 90.0),  # 阿根廷丘布特省
    'Drusilasaura':          (96.0, 94.0),  # 阿根廷圣克鲁斯省 Bajo Barreal 组
    'Baalsaurus':            (80.0, 75.0),  # 阿根廷内乌肯省
    'Tachiraptor':           (201.0, 200.0),  # 委内瑞拉塔奇拉州拉金塔组
    'Spectrovenator':        (125.0, 118.0),  # 巴西米纳斯吉拉斯州基里科组
    'Tietasaura':           (137, 125),   # 巴西巴伊亚 Marfim 组（贝里亚斯—豪特里维）；PBDB 137.1–125.8，旧值 (130,125) 偏窄
    'Montealtosuchus':       (90.0, 83.0),  # 巴西圣保罗州 Adamantina 组
    'Cynodontosuchus':       (90.0, 80.0),  # 阿根廷内乌肯省
    'Bretesuchus':           (70.0, 66.0),  # 阿根廷萨尔塔省莱乔组 El Brete 产地
    'Candidodon':            (115.0, 110.0),  # 巴西马拉尼昂州 Itapecuru 组
    'Keresdrakon':           (125.0, 115.0),  # 巴西巴拉那州戈约埃雷组
    'Patagoniaemys':         (75.0, 70.0),  # 阿根廷丘布特省 La Colonia 组
    'Cambaremys':            (70.0, 66.0),  # 巴西米纳斯吉拉斯州
    'Botucaraitherium':      (226.0, 216.0),  # 巴西卡图里塔组
    'Irajatherium':          (226.0, 216.0),  # 同组

    # ── 智利龙 / 拉金塔龙 / 蜥蜴 ──────────────────────────────
    'Chilesaurus':           (148.0, 146.0),  # 智利伊瓦涅斯将军艾森大区托基组
    'Laquintasaura':         (201.0, 200.0),  # 委内瑞拉塔奇拉州拉金塔组
    'Leyesaurus':            (199.0, 190.0),  # 阿根廷圣胡安省
    'Tijubina':              (120.0, 115.0),  # 巴西阿拉里皮盆地克拉图组
    'Calanguban':            (120.0, 115.0),  # 同组
    'Aymberedactylus':       (115.0, 110.0),  # 巴西塞阿拉州克拉图组
    'Brasiliguana':          (90.0, 80.0),  # 巴西圣保罗州 Adamantina 组

    # ── 南美第五批 ────────────────────────────────────────────
    'Trucidocynodon':        (230.0, 228.0),  # 巴西圣玛丽亚组上段（Paleorrota，Agudo）
    'Alemoatherium':         (233.0, 228.0),  # 同组
    'Santacruzgnathus':      (233.0, 228.0),  # 同组
    'Torukjara':             (125.0, 115.0),  # 巴西巴拉那州「翼龙坟场」（凯瓦群里奥巴拉那组）
    'Kariridraco':           (115.0, 110.0),  # 巴西塞阿拉州罗穆阿尔多组
    'Mirischia':             (110.0, 108.0),  # 巴西阿拉里佩盆地桑塔纳群
    'Cratoavis':             (120.0, 115.0),  # 巴西阿拉里佩盆地克拉图组
    'Antarcticavis':         (71.0, 70.0),  # 南极詹姆斯罗斯岛雪丘岛组 Cape Lamb 段
    'Yatenavis':             (70.0, 66.0),  # 同组
    'Bonapartemys':          (96, 91),  # 阿根廷巴霍巴雷阿尔组（96–91 Ma）；贝氏龟类
    'Linderochelys':         (90, 85),   # 内乌肯群普洛蒂耶组，晚土仑—科尼亚克（de la Fuente et al. 2007）；**旧值 (150,145) 是错的**——那是把它当成了丘布特 Baños 组的龟，实际产内乌肯盆地

    # ── 南美第六批 ────────────────────────────────────────────
    'Elemgasem':             (97.0, 95.0),  # 阿根廷内乌肯省坎德勒罗斯组
    'Guemesia':              (75.0, 70.0),  # 阿根廷萨尔塔省洛斯布兰基托斯组
    'Thanos':                (86.0, 83.0),  # 巴西圣保罗州 São José do Rio Preto 组
    'Meraxes':               (95.0, 93.0),  # 阿根廷内乌肯省乌因库尔组
    'Titanomachya':          (68.0, 66.0),  # 阿根廷丘布特省拉科洛尼亚组
    'Orretherium':           (74.0, 72.0),  # 智利麦哲伦-智利南极大区多罗特亚组
    'Austrotriconodon':      (75.0, 70.0),  # 阿根廷内格罗河省洛斯阿拉米托斯组
    'Condorodon':            (179.0, 178.0),  # 阿根廷丘布特省卡尼亚东阿斯法托组
    'Magallanodon':        (72, 68),   # 阿根廷乔里洛组（马斯特里赫特）；旧值 (74,72) 比组老，导致它在 68 帧的窗口外
    'Stegouros':             (74.9, 71.7),  # 智利多罗特亚组，坎潘阶

    # ── 南美第七批 ────────────────────────────────────────────
    'Xenotarsosaurus':       (96.0, 91.0),  # 阿根廷丘布特省巴霍巴雷阿尔组
    'Aniksosaurus':          (96.0, 91.0),  # 同组
    'Epachthosaurus':        (96.0, 91.0),  # 同组
    'Katepensaurus':         (96.0, 91.0),  # 同组
    'Campylodoniscus':       (96.0, 91.0),  # 同组
    'Argyrosaurus':          (75.0, 70.0),  # 阿根廷丘布特省拉戈科尔韦瓦皮组
    'Elaltitan':             (75.0, 70.0),  # 同组
    'Chakisaurus':           (97.0, 94.0),  # 阿根廷内格罗河省乌因库尔组下部
    'Astigmasaura':          (97.0, 94.0),  # 同组 El Orejano 产地
    'Bustingorrytitan':      (97.0, 94.0),  # 同组
    'Chucarosaurus':         (97.0, 94.0),  # 同组
    'Overoraptor':           (97.0, 94.0),  # 同组
    'Tralkasaurus':          (97.0, 94.0),  # 同组
    'Huinculsaurus':         (97.0, 94.0),  # 同组
    'Andesaurus':            (99.0, 96.0),  # 阿根廷内乌肯省坎德勒罗斯组
    'Nopcsaspondylus':       (99.0, 96.0),  # 同组
    'Jakapil':               (99.0, 96.0),  # 同组
    'Campananeyen':          (99.0, 96.0),  # 同组
    'Avitabatrachus':        (99.0, 96.0),  # 同组
    'Chadititan':            (80.0, 78.0),  # 阿根廷内格罗河省阿纳克莱托组
    'Pitekunsaurus':         (83.0, 80.0),  # 同组
    'Vitosaura':             (84, 72),  # 阿根廷拉里奥哈省洛斯利亚诺斯组（坎潘阶）
    'Llukalkan':             (88.0, 83.0),  # 阿根廷内乌肯省巴霍德拉卡尔帕组
    'Diuqin':                (88.0, 83.0),  # 同组
    'Traukutitan':           (88.0, 83.0),  # 同组
    'Pamparaptor':           (90.0, 88.0),  # 阿根廷内乌肯省波特苏埃洛组
    'Argentinadraco':        (90.0, 88.0),  # 同组
    'Kaijutitan':            (89.0, 86.0),  # 阿根廷内乌肯省巴罗萨山组（早科尼亚克阶）
    'Pehuenchesuchus':       (88.0, 83.0),  # 阿根廷内乌肯省
    'Niebla':                (72.0, 66.0),  # 阿根廷内格罗河省艾伦组顶部（马斯特里赫特阶）
    'Gasparinisuchus':       (90.0, 83.0),  # 巴西米纳斯吉拉斯州阿达曼蒂纳组
    'Arrudatitan':           (90.0, 83.0),  # 同组
    'Labidiosuchus':         (72.0, 66.0),  # 巴西米纳斯吉拉斯州马拉利亚组
    'Peiropemys':            (72.0, 66.0),  # 同组
    'Pricemys':              (72.0, 66.0),  # 同组
    'Pristiguana':           (72.0, 66.0),  # 同组
    'Gueragama':             (125.0, 115.0),  # 巴西巴拉那州戈约埃雷组「翼龙坟场」
    'Araripedactylus':       (115.0, 110.0),  # 巴西塞阿拉州桑塔纳群
    'Ludodactylus':          (115.0, 110.0),  # 同群
    'Barbosania':            (115.0, 110.0),  # 同群
    'Chubutemys':            (118.0, 108.0),  # 阿根廷丘布特省塞罗巴尔西诺组
    'Yeutherium':            (74.0, 72.0),  # 智利多罗特亚组（坎潘阶）
    'Udelartitan':           (90.0, 85.0),  # 乌拉圭派桑杜省吉琼组
    'Mesetasaurus':          (86.0, 72.0),  # 同组
    'Padillasaurus':         (130.0, 125.0),  # 哥伦比亚博亚卡省帕哈组
    'Noterpeton':            (72.0, 68.0),  # 玻利维亚埃尔莫利诺组 Pajcha Pata 产地
    'Saltenia':              (70.0, 66.0),  # 阿根廷萨尔塔省莱乔组
    'Argentodites':          (73.0, 66.0),  # 阿根廷丘布特省拉科洛尼亚组
    'Elbretornis':           (70.0, 66.0),  # 阿根廷萨尔塔省莱乔组 El Brete 产地
    'Powellvenator':         (227.0, 213.0),  # 阿根廷拉里奥哈省洛斯彩色组
    'Coloradisuchus':        (227.0, 213.0),  # 同组
    'Hemiprotosuchus':       (227.0, 213.0),  # 同组
    'Pseudhesperosuchus':    (227.0, 213.0),  # 同组
    'Neoaetosauroides':      (227.0, 213.0),  # 同组
    'Olkasuchus':            (227.0, 213.0),  # 同组
    'Chaliminia':            (227.0, 213.0),  # 同组
    'Tessellatia':           (227.0, 213.0),  # 同组
    'Palaeochersis':         (227.0, 213.0),  # 同组
    'Trialestes':            (231.0, 227.0),  # 阿根廷圣胡安省伊斯基瓜拉斯托组
    'Aetosauroides':         (231.0, 227.0),  # 同组
    'Ignotosaurus':          (231.0, 227.0),  # 同组
    'Incertovenator':        (231.0, 227.0),  # 同组
    'Diegocanis':            (231.0, 227.0),  # 同组
    'Ecteninion':            (231.0, 227.0),  # 同组
    'Pseudochampsa':         (231.0, 227.0),  # 同组
    'Therioherpeton':        (233.0, 228.0),  # 巴西圣玛丽亚组
    'Aleodon':                (247, 227),   # 坦桑尼亚 Manda 组（拉丁尼）+ 巴西圣玛丽亚组；PBDB 247–227.3——属级区间本应跨两个组合带，旧值 (233,228) 是单元跨度
    'Melkamter':             (179.0, 178.0),  # 阿根廷丘布特省卡尼亚东阿斯法托组
    'Sphenocondor':          (179.0, 178.0),  # 同组
    'Asfaltomylos':          (179.0, 178.0),  # 同组
    'Aardonyx':              (199.0, 190.0),  # 南非自由州埃利奥特组
    'Antetonitrus':          (215.0, 201.0),  # 南非卡鲁盆地下埃利奥特组
    'Chindesaurus':          (221.0, 210.0),  # 美国亚利桑那州钦利组
    'Emausaurus':            (183.0, 180.0),  # 德国梅克伦堡早侏罗世
    'Kayentavenator':        (200, 184),  # 美国亚利桑那州卡岩塔组
    'Segisaurus':            (193, 175),  # 同组
    'Euskelosaurus':         (221.0, 201.0),  # 南非与莱索托上三叠统
    'Blikanasaurus':         (221.0, 210.0),  # 南非开普省下埃利奥特组
    'Camelotia':             (209.0, 201.0),  # 英国萨默塞特郡与南威尔士上三叠统

    # ── 南美第八批 ────────────────────────────────────────────
    'Ingentia':            (227, 206),  # 阿根廷圣胡安省克夫拉达德尔巴罗组（诺利晚期—瑞替期）
    'Amygdalodon':         (179.0, 175.0),  # 阿根廷丘布特省塞罗卡内雷罗组（托阿尔期）
    'Genyodectes':         (118.0, 108.0),  # 阿根廷丘布特省塞罗巴尔西诺组（阿普特—阿尔布期）
    'Emiliasaura':         (137.0, 134.0),  # 阿根廷内乌肯省穆里辛科组（凡蓝今期）
    'Cienciargentina':     (97.0, 94.0),  # 阿根廷内格罗河省乌因库尔组
    'Inawentu':            (88.0, 83.0),  # 阿根廷内乌肯省巴霍德拉卡尔帕组（桑托期）
    'Bravasaurus':         (75.0, 70.0),  # 阿根廷拉里奥哈省谢纳加德尔里奥瓦科组（坎潘—马斯特里赫特）
    'Rinconraptor':        (86.0, 83.0),  # 同组（桑托期）
    'Noasaurus':           (70.0, 66.0),  # 阿根廷萨尔塔省莱乔组（马斯特里赫特）
    'Velocisaurus':        (88.0, 83.0),  # 同组（桑托期）
    'Amazonsaurus':        (120.0, 110.0),  # 巴西马拉尼昂州伊塔佩库鲁组（阿普特—阿尔布期）
    'Dasosaurus':          (121.0, 113.0),  # 同组（阿普特期）
    'Aratasaurus':         (115.0, 113.0),  # 巴西塞阿拉州罗穆阿尔多组
    'Ibirania':            (86.0, 83.0),  # 巴西圣保罗州 São José do Rio Preto 组
    'Caieiria':            (72.0, 66.0),  # 巴西米纳斯吉拉斯州 Serra da Galga 组（马斯特里赫特）
    'Kurupi':              (72.0, 66.0),  # 同组（马斯特里赫特）
    'Ypupiara':            (72.0, 66.0),  # 同组（马斯特里赫特）
    'Navaornis':           (85.0, 75.0),  # 巴西圣保罗州阿达曼蒂纳组（桑托晚期—坎潘早期）
    'Tametara':            (85.0, 75.0),  # 同组同产地
    'Kank':                (72.0, 68.0),  # 阿根廷圣克鲁斯省乔里洛组（马斯特里赫特）
    'Kostensuchus':        (72.0, 68.0),  # 同组
    'Kookne':              (72.0, 68.0),  # 同组
    'Notosphenos':         (72.0, 68.0),  # 同组
    'Rionegrophis':        (72.0, 68.0),  # 同组
    'Patagorhynchus':      (72.0, 68.0),  # 同组
    'Yeneen':              (86.0, 83.0),  # 阿根廷内乌肯省巴霍德拉卡尔帕组（桑托期）

    # ── 南美第九批 ────────────────────────────────────────────
    'Joaquinraptor':       (70.0, 66.0),  # 阿根廷丘布特省拉戈科尔韦瓦皮组（马斯特里赫特）
    'Galgadraco':          (72.0, 66.0),  # 巴西米纳斯吉拉斯州 Serra da Galga 组（马斯特里赫特）
    'Bakiribu':            (115.0, 110.0),  # 巴西塞阿拉州罗穆阿尔多组（阿普特—阿尔布期）
    'Spathagnathus':       (152, 149),  # 索伦霍芬 Brunn 采石场（晚启莫里）；PBDB 152.2–149.2
    'Tsogtopteryx':        (94, 88),    # 巴彦希雷组（土仑—桑托）
    'Gobiazhdarcho':       (94, 88),    # 同上
    'Garudapterus':        (129, 121),  # 呵叻群 Phra Pong（豪特里夫—巴列姆），与 Sao Khua 组大致同期
    'Nipponopterus':       (94, 90),    # 三船群上部（土仑—科尼亚克）
    'Antusuchus':          (99.0, 96.0),  # 阿根廷内格罗河省坎德勒罗斯组（森诺曼期）
    'Epoidesuchus':        (83.0, 72.0),  # 巴西圣保罗州阿达曼蒂娜组（坎潘—马斯特里赫特）
    'Ibirasuchus':         (86.0, 83.0),  # 巴西圣保罗州 São José do Rio Preto 组（桑托期）
    'Amabilis':            (86.0, 83.0),  # 同组
    'Colhuehuapisuchus':   (72.0, 66.0),  # 阿根廷丘布特省（马斯特里赫特）
    'Dinevenator':         (75.0, 73.0),  # 美国新墨西哥州柯特兰组（坎潘期）
    'Nyana':               (221.0, 210.0),  # 南非下艾略特组（诺利期）

    # ── 南美第十批 ────────────────────────────────────────────
    'Lamarqueavis':        (73.0, 66.0),  # 阿根廷内格罗河省艾伦组（坎潘中期—马斯特里赫特）
    'Alamitophis':         (85.0, 66.0),  # 阿根廷内格罗河省洛斯阿拉米托斯组—艾伦组
    'Patagoniophis':       (73.0, 66.0),  # 阿根廷内格罗河省艾伦组
    'Paleoteius':          (73.0, 66.0),  # 同组
    'Iaremys':             (73.0, 66.0),  # 同组
    'Trapalcochelys':      (73.0, 66.0),  # 同组
    'Amargasuchus':        (130.0, 120.0),  # 阿根廷内乌肯省拉阿马尔加组（巴列姆—阿普特早期）
    'Laplatasaurus':       (83.0, 80.0),  # 阿根廷内乌肯省阿纳克莱托组（坎潘期）
    'Kaikaifilusaurus':    (110.0, 100.0),  # 阿根廷丘布特省塞罗巴尔西诺组（阿普特—阿尔布期）
    'Barcinosuchus':       (118.0, 110.0),  # 同组
    'Alamitosphenos':      (75.0, 66.0),  # 阿根廷内格罗河省洛斯阿拉米托斯组
    'Kawasphenodon':       (75.0, 66.0),  # 同组
    'Leonardus':           (75.0, 66.0),  # 同组
    'Bondesius':           (75.0, 66.0),  # 同组
    'Casamiquelia':        (75.0, 66.0),  # 同组
    'Groebertherium':           (75, 66),  # 阿根廷内格罗河省洛斯阿拉米托斯组（坎潘期）；Rougier et al. 2021 把 Alamitherium、Barberenia、Brandonia 列为次异名
    'Paraungulatum':       (75.0, 66.0),  # 同组
    'Rougiertherium':      (75.0, 66.0),  # 同组
    'Aerosteon':           (83.0, 80.0),  # 阿根廷内乌肯省阿纳克莱托组（坎潘期）

    # ── 南美第十一批 ──────────────────────────────────────────
    'Calvarichelys':       (73.0, 66.0),  # 阿根廷丘布特省拉科洛尼亚组（马斯特里赫特）
    'Notopolytheles':      (73.0, 66.0),  # 同组
    'Eomadtsoia':          (73.0, 66.0),  # 同组
    'Araripemys':          (120.0, 112.0),  # 巴西塞阿拉州克拉图组（阿普特期）
    'Susisuchus':          (120.0, 112.0),  # 同组
    'Anaschisma':               (223, 208),  # 北美钦利组/石化森林（诺利期）；Koskinonodon 与 Apachesaurus 区间并集
    'Tatankacephalus':     (109, 108),  # 美国蒙大拿克洛弗利组中段，U-Pb 108.7–108.3 Ma
    'Rugocaudia':          (110, 107),  # 美国蒙大拿克洛弗利组，阿尔布期 108.5 Ma
    'Astroconodon':        (112, 94),  # 北美早白垩—晚白垩（Patterson 1951；Kielan-Jaworowska et al. 2004）
    'Janumys':             (105, 94),  # 美国犹他雪松山组，阿尔布—森诺曼界线
    'Montanalestes':       (113, 100),  # 美国蒙大拿克洛弗利组（Cifelli 1999）
    'Naomichelys':         (125, 72),  # 北美阿普特—坎潘期
    'Ptilotodon':          (125, 100),  # 安特勒斯组 + 克洛弗利组，阿普特—阿尔布期
    'Albanerpeton':        (115, 66),  # 白垩纪段（阿普特—马斯特里赫特）；新生代延续至 2 Ma 不计
    'Scotiophryne':        (121, 66),  # PBDB taxon 37108，22 条记录，121.4–66 Ma（阶级）
    'Ostrombatrachos':     (121, 100),  # PBDB taxon 262605，1 条记录，121.4–100.5 Ma（阶级）
    'Corviconodon':        (110, 94),  # PBDB taxon 39738，7 条记录，110.1–93.9 Ma（阶级）
    'Paracimexomys':       (121, 66),  # PBDB taxon 39736，66 条记录，121.4–66 Ma（阶级）
    'Bryceomys':           (121, 72),  # PBDB taxon 39739，20 条记录，121.4–72.2 Ma（阶级）
    'Atokatheridium':      (121, 100),  # PBDB taxon 39744，2 条记录，121.4–100.5 Ma（阶级）
    'Oklatheridium':       (121, 94),  # PBDB taxon 39746，9 条记录，121.4–93.9 Ma（阶级）
    'Argaliatherium':      (110, 94),  # PBDB taxon 39745，1 条记录，110.1–93.9 Ma（阶级）
    'Pappotherium':        (120, 94),  # PBDB taxon 39743，7 条记录，119.6–93.9 Ma（阶级）
    'Paramacellodus':      (168, 94),  # PBDB taxon 37910，24 条记录，168.2–93.9 Ma（阶级）
    'Glyptops':            (155, 72),  # PBDB taxon 37619，52 条记录，154.8–72.2 Ma（阶级）
    'Animantarx':          (121, 100),  # PBDB taxon 63718，121.4–100.5 Ma（阶级）
    'Cedarpelta':          (121, 100),  # PBDB taxon 63720，3 条记录，121.4–100.5 Ma
    'Eolambia':            (121, 94),  # PBDB taxon 64264，12 条记录，121.4–93.9 Ma
    'Fona':                (100, 94),  # PBDB taxon 474896，3 条记录，100.5–93.9 Ma（森诺曼）
    'Iani':                (100, 94),  # PBDB taxon 474899，100.5–93.9 Ma；Zanno et al. 2023
    'Peloroplites':        (121, 100),  # PBDB taxon 136796，121.4–100.5 Ma
    'Planicoxa':           (121, 113),  # PBDB taxon 64260，121.4–113.2 Ma
    'Mierasaurus':         (139, 133),  # PBDB taxon 363022，139.1–132.6 Ma（Yellow Cat 段）
    'Abydosaurus':         (100, 94),  # PBDB taxon 169940，100.5–93.9 Ma
    'Brontomerus':         (121, 100),  # PBDB taxon 172067，121.4–100.5 Ma
    'Venenosaurus':        (121, 113),  # PBDB taxon 64324，121.4–113.2 Ma
    'Siats':               (100, 94),  # PBDB taxon 261461，100.5–93.9 Ma
    'Moros':               (100, 94),  # PBDB taxon 372061，100.5–93.9 Ma；正模约 96.4 Ma
    'Cedrorestes':         (137, 133),  # PBDB 137.05–132.6 Ma（Yellow Cat 段，巴列姆期）
    'Hoplitosaurus':       (121, 113),  # PBDB taxon 38849，121.4–113.2 Ma
    'Dakotasuchus':        (100, 94),  # PBDB taxon 38358，100.5–93.9 Ma
    'Toxolophosaurus':     (137, 100),  # PBDB taxon 37830，137.05–100.5 Ma
    'Cifelliodon':         (137, 133),  # PBDB taxon 371146，137.05–132.6 Ma（Yellow Cat 段）
    'Jugulator':           (100, 94),  # PBDB taxon 39741，100.5–93.9 Ma
    'Kosmoceratops':       (76, 75),  # 维基 taxobox fossil_range 76.0–75.9；开帕罗维茨组
    'Utahceratops':        (76, 75),  # 76.4–75.5 Ma；开帕罗维茨组
    'Nasutoceratops':      (76, 75),  # 76.0–75.5 Ma；开帕罗维茨组
    'Teratophoneus':       (76, 75),  # 76.5–75.5 Ma；开帕罗维茨组
    'Talos':               (76, 75),  # 约 76 Ma；开帕罗维茨组
    'Akainacephalus':      (76, 75),  # 76.26 Ma；开帕罗维茨组
    'Hagryphus':           (76, 75),  # 75.95 Ma；开帕罗维茨组
    'Mirarce':             (76, 74),  # 76–74.1 Ma；开帕罗维茨组
    'Arvinachelys':        (76, 75),  # 约 76 Ma；开帕罗维茨组
    'Aenigmadelphys':      (76, 74),  # 无独立条目；取开帕罗维茨组年龄 76.6–74.1（Roberts et al. 2013）
    'Varalphadon':         (100, 72),  # PBDB taxon 39995，15 条记录，森诺曼—坎潘 100.5–72.2 Ma
    'Lutemys':             (76, 74),  # 无独立条目；取开帕罗维茨组年龄
    'Eotriceratops':       (69, 68),  # 68.8 Ma；马蹄谷组
    'Anchiceratops':       (73, 68),  # 73–68 Ma（维基 taxobox）；PBDB 7 条记录 83.6–66
    'Arrhinoceratops':     (71, 70),  # 70.6–70 Ma；马蹄谷组
    'Albertavenator':      (72, 71),  # 71.5–71 Ma；马蹄谷组
    'Apatoraptor':         (74, 73),  # 约 74 Ma；马蹄谷组
    'Epichirostenotes':    (72, 71),  # 约 72 Ma；马蹄谷组
    'Parksosaurus':        (70, 69),  # 70–69.5 Ma；马蹄谷组
    'Montanoceratops':     (71, 70),  # 约 70 Ma；圣玛丽河组/马蹄谷组
    'Dromiceiomimus':      (74, 69),  # 73.5–68.5 Ma；马蹄谷组
    'Zuul':                (76, 75),  # 约 75 Ma；朱迪思河组
    'Lokiceratops':        (78, 77),  # 约 78.1 Ma；朱迪思河组
    'Medusaceratops':      (78, 77),  # 约 77.5 Ma；朱迪思河组
    'Albertaceratops':     (78, 77),  # 约 77.5 Ma；奥尔德曼组/朱迪思河组
    'Avaceratops':         (77, 76),  # 约 77 Ma；朱迪思河组
    'Spiclypeus':          (76, 75),  # 76.24–75.21 Ma；朱迪思河组
    'Furcatoceratops':     (76, 75),  # 75.9–75.3 Ma；朱迪思河组
    'Probrachylophosaurus': (80, 75),  # 属级并集：加拿大 Foremost 组 80.45–79 + 美国蒙大拿 Judith River 组 78–75.5；旧值 (80,79) 只覆盖 Foremost，与 bt_judith_river（78–75）不相交 → 从未出场
    'Agujaceratops':       (78, 73),  # taxobox 约 77 Ma；两种跨 77–73，阿古哈组
    'Angulomastacator':    (77, 76),  # 76.6 Ma；阿古哈组上页岩段
    'Aquilarhinus':        (80, 76),  # 坎潘期；阿古哈组下页岩段
    'Malefica':            (82, 77),  # 81.5–76.9 Ma；阿古哈组
    'Yehuecauhceratops':   (73, 72),  # 约 72 Ma；Cerro del Pueblo 组
    'Chupacabrachelys':    (78, 74),  # 坎潘期；阿古哈组
    'Yelmochelys':         (84, 72),  # PBDB 6 条记录，83.6–72.2 Ma（阶级）
    'Gallolestes':         (84, 72),  # PBDB taxon 90832，2 条记录，83.6–72.2 Ma
    'Paleomolops':         (84, 72),  # PBDB taxon 45732，1 条记录，83.6–72.2 Ma
    'Catactegenys':        (78, 74),  # 坎潘晚期；阿古哈组 Terlingua 动物群
    'Basilemys':           (100, 66),  # PBDB 128 条记录，100.5–66 Ma
    'Meniscoessus':        (86, 66),  # PBDB 165 条记录，85.7–66 Ma
    'Cimexomys':           (86, 66),  # PBDB 56 条记录，85.7–63.4 Ma；本库截到 66
    'Cimolodon':           (106, 66),  # PBDB 133 条记录，106.3–60.9 Ma；本库截到 66
    'Mesodma':             (100, 66),  # PBDB 254 条记录，100.5–57.5 Ma；本库截到 66
    'Compsemys':           (86, 66),  # PBDB 167 条记录，85.7–56 Ma；本库截到 66
    'Odaxosaurus':         (94, 66),  # PBDB 65 条记录，93.9–37 Ma；本库截到 66
    'Scapherpeton':        (90, 66),  # PBDB 171 条记录，89.8–57.5 Ma；本库截到 66
    'Aspideretoides':      (84, 66),  # PBDB 48 条记录，83.6–56 Ma；本库截到 66
    'Neurankylus':         (90, 66),  # PBDB 70 条记录，89.8–60.9 Ma；本库截到 66
    'Leptochamops':        (90, 66),  # PBDB 43 条记录，89.8–66 Ma
    'Cimolomys':           (86, 66),  # PBDB 93 条记录，85.7–66 Ma
    'Turgidodon':          (84, 66),  # PBDB 66 条记录，83.6–66 Ma
    'Chamops':             (94, 66),  # PBDB 33 条记录，93.9–56 Ma；本库截到 66
    'Parasaniwa':          (84, 66),  # PBDB 28 条记录，83.6–66 Ma
    'Denazinemys':         (84, 66),  # PBDB 78 条记录，83.6–66 Ma
    'Thescelus':           (84, 66),  # PBDB 13 条记录，83.6–66 Ma
    'Helopanoplia':        (84, 66),  # PBDB 70 条记录，83.6–66 Ma
    'Essonodon':           (84, 66),  # PBDB 23 条记录，83.6–66 Ma；体重据 Williamson et al. 2016
    'Cimolestes':          (84, 66),  # PBDB 43 条记录，83.6–56 Ma；本库截到 66
    'Ahshislepelta':       (75, 74),  # 74.5 Ma；柯特兰组 Hunter Wash 段
    'Ahshislesaurus':      (75, 74),  # 约 75.02 Ma；柯特兰组 Hunter Wash 段
    'Anasazisaurus':       (75, 74),  # 约 74 Ma；柯特兰组 Farmington 段
    'Naashoibitosaurus':   (74, 73),  # 约 73 Ma；柯特兰组
    'Navajoceratops':      (75, 73),  # 75.0–73.4 Ma；柯特兰组 Hunter Wash 段
    'Terminocavus':        (75, 74),  # 75.0–74.6 Ma；柯特兰组
    'Nodocephalosaurus':   (74, 72),  # 73.49–72 Ma；柯特兰组 De-na-zin 段
    'Navajodactylus':      (76, 74),  # 75.56–74.44 Ma；柯特兰组/恐龙公园组
    'Denazinosuchus':      (85, 71),  # 84.9–70.6 Ma；柯特兰组
    'Torosaurus':          (68, 66),  # 68–66 Ma；马斯特里赫特
    'Xenovenator':         (74, 72),  # 74–72 Ma；柯特兰组
    'Boremys':             (84, 66),  # 坎潘—普埃尔坎；本库截到 66
    'Scabremys':           (84, 72),  # PBDB 2 条记录，83.6–72.2 Ma（阶级）
    'Acristavus':          (80, 78),  # 约 79 Ma；双药组/瓦萨奇组
    'Brontotholus':        (76, 75),  # 75.5–75.3 Ma；双药组
    'Cerasinops':          (80, 77),  # 80.2–77 Ma；双药组/奥尔德曼组
    'Oohkotokia':          (75, 74),  # 约 74 Ma；双药组
    'Prenoceratops':       (75, 74),  # 约 74.3 Ma；双药组/奥尔德曼组
    'Stellasaurus':        (76, 75),  # 约 75.2 Ma；双药组
    'Montanazhdarcho':     (75, 74),  # 约 74 Ma；双药组
    'Borealosuchus':       (71, 66),  # 70.6–47.8 Ma；本库截到 66
    'Stenonychosaurus':    (76, 66),  # 76–66 Ma；恐龙公园组/兰斯组
    'Pectinodon':          (67, 66),  # 67–66 Ma；兰斯组/地狱溪组
    'Prodiplocynodon':     (70, 66),  # 70–66 Ma；兰斯组
    'Batodon':             (84, 66),  # 坎潘—马斯特里赫特；PBDB 3 条记录
    'Clemensodon':         (72, 66),  # 马斯特里赫特；PBDB taxon 39835
    'Gypsonictops':        (84, 66),  # PBDB 22 条记录，坎潘—马斯特里赫特；本库截到 66
    'Leptalestes':         (84, 66),  # PBDB 12 条记录；本库截到 66
    'Nanocuris':           (72, 66),  # 美国兰斯组与地狱溪组（72–66 Ma）；三角齿兽类
    'Pediomys':            (84, 66),  # PBDB 10 条记录；本库截到 66
    'Protalphadon':        (100, 66),  # 99.6–66 Ma；PBDB 3 条记录
    'Protungulatum':       (71, 66),  # 70.6–63.8 Ma；本库截到 66
    'Allacodon':           (72, 66),  # PBDB taxon 39832，8 条记录；马斯特里赫特
    'Delphodon':           (72, 66),  # PBDB taxon 40224，4 条记录；马斯特里赫特
    'Glasbius':            (72, 66),  # PBDB taxon 39922，3 条记录；马斯特里赫特
    'Nortedelphys':        (72, 66),  # PBDB taxon 39930，5 条记录；马斯特里赫特
    'Protolambda':         (84, 66),  # PBDB 17 条记录；本库截到 66
    'Obamadon':            (67, 66),  # 约 66 Ma；兰斯组/地狱溪组
    'Palaeosaniwa':        (71, 66),  # 70.6–66 Ma
    'Paraderma':           (72, 66),  # PBDB 5 条记录；马斯特里赫特
    'Socognathus':         (84, 66),  # 83.5–66 Ma
    'Meniscognathus':      (72, 66),  # PBDB taxon 38214，7 条记录；马斯特里赫特
    'Contogenys':          (72, 66),  # PBDB taxon 38230，1 条记录；马斯特里赫特
    'Habrosaurus':         (85, 66),  # 84.9–58.7 Ma；PBDB 15 条记录；本库截到 66
    'Opisthotriton':       (84, 66),  # 84–64 Ma；PBDB 9 条记录；本库截到 66
    'Prodesmodon':         (71, 66),  # 70.6–63.3 Ma；PBDB 14 条记录；本库截到 66
    'Ceramornis':          (68, 66),  # 马斯特里赫特，约 66 Ma
    'Cimolopteryx':        (68, 66),  # 68–66 Ma
    'Torotix':             (67, 66),  # 66.9–66 Ma
    'Eubaena':             (72, 66),  # PBDB taxon 37645，4 条记录；马斯特里赫特
    'Hayemys':             (72, 66),  # PBDB taxon 37647，1 条记录；马斯特里赫特
    'Stygiochelys':        (72, 66),  # PBDB taxon 37650，2 条记录；马斯特里赫特

    # ── 弗鲁特兰组（圣胡安盆地，晚坎潘 75.5–74.5 Ma）──────────────
    'Titanoceratops':      (75, 74),  # 74.5–73.7 Ma（Longrich 2011：上弗鲁特兰组或下柯特兰组，采坑已失）；取整到整 Myr
    'Gilmoremys':          (75, 66),  # G. gettyspherensis 75.5–74.5 Ma（弗鲁特兰组）；模式种 G. lancensis 马斯特里赫特 67–66 Ma（兰斯组/地狱溪组），属级取并集
    'Paronychodon':        (98, 66),  # 牙形分类单元：穆森图奇特段（森诺曼，98–95）有三篇独立记录——Fiorillo 1999、Garrison et al.、Avrahami et al. 2018；模式种 P. lacustris 出自朱迪思河组。原写 75–66 偏窄
    'Richardoestesia':     (98, 66),  # 牙形分类单元：穆森图奇特段的 R. isosceles 由 Garrison et al.、Avrahami et al. 2018、Frederickson et al. 2018（兽脚类生态位分化）分别记录；原写 77–66 偏窄
    'Coniophis':           (94, 34),  # 土伦—普里阿邦（维基 taxobox 94–34 Ma）；属级为废纸篓分类单元，弗鲁特兰组的种为 C. cosgriffi。本库时间轴到 66 Ma 截断

    # ── 圣胡安盆地第七批（柯特兰组 / Naashoibito 段）──────────────
    'Bistius':             (75, 73),  # 柯特兰组 Hunter Wash 段（晚坎潘）；PBDB 仅 1 条记录，阶级区间 83.6–72.2 Ma 过宽，取段界
    'Chedighaii':          (84, 74),  # 维基 taxobox 83.6–74.0 Ma（坎潘）；正模出自柯特兰组 Hunter Wash 段，另有 Cerro del Pueblo 与 Tar Heel 组记录
    'Kimbetohia':          (75, 63),  # 柯特兰组（坎潘末）经纳西米恩托组延至普埃尔坎；本库出场到 66 为止
    'Hoplochelys':         (78, 66),  # 坎潘（柯特兰/阿古哈/Cerro del Pueblo）—古新世（North Horn/Black Peaks）；本库截到 66
    'Dineobellator':       (70, 66),  # 奥霍阿拉莫组 Naashoibito 段（马斯特里赫特）；PBDB 阶级区间 72.2–66 Ma，取段界
    'Peneteius':           (78, 66),  # 开帕罗维茨/阿古哈/奥霍阿拉莫/地狱溪（坎潘—马斯特里赫特）；PBDB 12 条记录

    # ── 恐龙公园组（Belly River 群上部，76.5–75 Ma）──────────────
    'Cryodrakon':          (77, 74),  # 76.7–74.3 Ma（Hone et al. 2019，维基 taxobox 同）；取整
    'Vagaceratops':        (76, 75),  # 恐龙公园组上段，约 76 Ma（Sampson et al. 2010）
    'Dyoplosaurus':        (77, 75),  # 76.5–75 Ma（Arbour et al. 2009）
    'Platypelta':          (78, 76),  # 77.5–76.5 Ma（Penkalski 2018）
    'Unescoceratops':      (77, 75),  # 76.5–75 Ma（Ryan et al. 2012）
    'Foraminacephale':     (77, 73),  # 恐龙公园组—奥尔德曼组，77–73 Ma（Schott & Evans 2016）
    'Latenivenatrix':      (76, 75),  # 约 75.5 Ma（van der Reest & Currie 2017）
    'Hesperonychus':       (77, 75),  # 76.5–75 Ma（Longrich & Currie 2009）
    'Chirostenotes':       (77, 75),  # 76.5–75 Ma
    'Caenagnathus':        (76, 75),  # 约 75.5 Ma（Sternberg 1940；Funston 2020 修订）
    'Citipes':             (77, 75),  # 76.9–75.8 Ma（Funston 2020）
    'Axestemys':           (78, 66),  # 坎潘—始新世；本库截到 66
    'Judithemys':          (77, 75),  # 77.0–75.5 Ma（Parham & Hutchison 2003）
    'Plesiobaena':         (78, 74),  # Belly River 群（坎潘）
    'Lophochelys':         (78, 74),  # 恐龙公园组（坎潘）；PBDB 阶级区间 83.6–72.2
    'Eodelphis':           (78, 75),  # 坎潘（83.5–75 Ma）；恐龙公园组与朱迪思河组
    'Paranyctoides':       (84, 75),  # 桑托期—坎潘期（Fox 1979；北美记录止于坎潘）
    'Palintropus':         (77, 66),  # 恐龙公园组 76.5–75 Ma 至兰斯组 66 Ma
    'Gerontoseps':         (77, 75),  # 恐龙公园组（坎潘）；PBDB 记录
    'Glyptogenys':         (77, 75),  # 恐龙公园组（坎潘）；PBDB 记录
    'Orthrioscincus':      (77, 75),  # 恐龙公园组（坎潘）；PBDB 记录
    'Sphenosiagon':        (77, 75),  # 恐龙公园组（坎潘）；PBDB 记录
    'Hensonbatrachus':     (77, 75),  # 恐龙公园组（坎潘）；PBDB 记录
    'Tyrrellbatrachus':    (77, 75),  # 恐龙公园组（坎潘）；PBDB 记录
    'Lisserpeton':         (77, 66),  # 恐龙公园组—兰斯组（坎潘—马斯特里赫特）
    'Judiceratops':        (78, 77),  # 朱迪思河组，78–77.5 Ma（Longrich 2013）
    'Aquiladelphis':       (86, 74),  # Milk River 85.7–83.6 至朱迪思河组 78–76（本库截到 74）
    'Filikomys':           (78, 74),  # 朱迪思河/奥尔德曼/双药组（坎潘）
    'Ectocentrocristus':   (78, 74),  # 朱迪思河组（坎潘）；PBDB 阶级区间 83.6–72.2
    'Falepetrus':          (78, 74),  # 朱迪思河组与 Mesaverde 组（坎潘）
    'Nezpercius':          (78, 74),  # 朱迪思河组与 Wahweap 组（坎潘）
    'Labrodioctes':        (78, 74),  # 朱迪思河组（坎潘）
    'Hutchemys':           (78, 60),  # 开帕罗维茨组（约 76–74）至古新世 Fort Union 组；本库出场到 66
    'Palaeoscincosaurus':  (78, 63),  # 开帕罗维茨组（坎潘）至 Denver 组（普埃尔坎）
    'Avitotherium':        (78, 74),  # 开帕罗维茨组（坎潘）
    'Bothriagenys':        (100, 74),  # 雪松山组（阿尔布）—开帕罗维茨组/阿古哈组（坎潘）
    'Iqualadelphis':       (86, 74),  # Milk River 组（桑托）—开帕罗维茨组（坎潘）
    'Symmetrodontoides':   (90, 74),  # Straight Cliffs 组（土伦）—开帕罗维茨组（坎潘）
    'Theatonius':          (78, 66),  # 开帕罗维茨组—兰斯组
    'Tripennaculus':       (78, 66),  # 开帕罗维茨组—Frenchman 组

    # ── 多库姆群（得州—新墨西哥，晚三叠）────────────────────────────
    # 按维基 taxobox 的 fossil_range；卡尼期起算的属（Trilophosaurus、
    # Spinosuchus 原为 237–208.5）本库时间轴起于 228，按惯例截到 228 并注明。
    'Trilophosaurus':      (228, 209),  # 卡尼—诺利（237–208.5），本库起于 228 截断
    'Shuvosaurus':         (220, 212),  # taxobox 220–219；库珀峡谷组上部记录延到 212
    'Dromomeron':          (220, 212),  # 220–211.9（Irmis et al. 2007；Nesbitt et al. 2009）
    'Lucianovenator':      (227, 208),  # 克夫拉达德尔巴罗组，诺利期（Martínez & Apaldetti 2017）
    'Sphenotitan':         (227, 208),  # 克夫拉达德尔巴罗组，诺利期（Martínez et al. 2013）
    'Technosaurus':        (212, 208),  # 约 210 Ma（Cooper Canyon 组）
    'Calyptosuchus':       (221, 217),  # 诺利中期约 219
    'Garzapelta':          (227, 209),  # 诺利期
    'Apachesaurus':        (227, 209),  # 晚三叠（钦利—多库姆）
    'Paleorhinus':         (221, 206),  # 221.5–205.6
    'Wannia':              (228, 220),  # 230–220，本库起于 228 截断
    'Libognathus':         (227, 209),  # 晚三叠（Post Quarry）
    'Argodicynodon':       (227, 209),  # 诺利期
    'Adelobasileus':       (225, 220),  # 卡尼期 225–220
    'Caseosaurus':         (221, 212),  # 221.5–212
    'Spinosuchus':         (228, 209),  # 卡尼—诺利（237–208.5），本库起于 228 截断
    'Sierritasuchus':      (227, 209),  # 晚三叠（Tecovas 组）
    'Tecovasaurus':        (221, 212),  # 221.5–212

    # ── 卡延塔组扩容（早侏罗）────────────────────────────────────
    'Calsoyasuchus':       (197, 190),  # 辛涅缪尔—普林斯巴赫，约 196.5（Tykoski et al. 2002）
    'Eopneumatosuchus':    (197, 183),  # taxobox 196.5–183.0
    'Kayentasuchus':       (197, 190),  # 辛涅缪尔—普林斯巴赫
    'Dinnebitodon':        (192, 186),  # taxobox ~189
    'Dinnetherium':        (197, 183),  # taxobox 196.5–183
    'Navajosphenodon':     (197, 190),  # 辛涅缪尔—普林斯巴赫
    'Prosalirus':          (195, 183),  # taxobox 195.2–182.7
    'Rhamphinion':         (197, 183),  # taxobox 196.5–183.0
    'Megapnosaurus':       (199, 183),  # 模式种在非洲（199–188），北美 M. kayentakatae 到卡延塔组顶（183）；属级取并集

    # ── 钦利组补缺（晚三叠）──────────────────────────────────────
    'Daemonosaurus':       (208, 202),  # 瑞替期（Sues et al. 2011）
    'Effigia':             (208, 202),  # 瑞替期
    'Tawa':                (218, 212),  # taxobox ~215；Hayden 采石场
    'Vivaron':             (215, 209),  # 诺利中期约 212（Lessner et al. 2016）
    'Eucoelophysis':       (215, 209),  # 诺利中期约 212
    'Kwanasaurus':         (220, 212),  # 诺利期
    'Acaenasuchus':        (228, 217),  # taxobox 228–216.5
    'Adamanasuchus':       (222, 217),  # taxobox 222–216.5
    'Rioarribasuchus':     (218, 207),  # Chinle 组 Sonsela + Petrified Forest 段（原 228–220 是 PBDB 阶粗格 227.3–205.7 的粗读）
    'Protome':             (222, 206),  # taxobox 221.5–205.6
    'Rugarhynchos':        (222, 218),  # 诺利中期约 220
    'Syntomiprosopus':     (222, 216),  # 诺利期约 219
    'Tecovasuchus':        (228, 209),  # taxobox 231.4–205；本库起于 228 截断
    'Skybalonyx':          (223, 220),  # taxobox 223–220
    'Ancistronychus':      (218, 213),  # Chinle 组 Sonsela 段（模式产地）；原 228–220 是 PBDB 阶粗格
    'Avicranium':          (213, 203),  # taxobox 213–203
    'Drepanosaurus':       (228, 209),  # 晚三叠（意大利 + 北美钦利组）
    'Funcusvermis':        (223, 218),  # taxobox 223–218
    'Kataigidodon':        (223, 219),  # 诺利期约 221
    'Microzemiotes':       (222, 216),  # 诺利中期
    'Whitakersaurus':      (208, 201),  # taxobox 208–201
    'Redondasaurus':       (215, 202),  # 诺利晚期—瑞替期
    'Pravusuchus':         (228, 209),  # taxobox 228–209
    'Stenomyti':           (220, 212),  # 晚三叠，Eagle Basin
    'Camposaurus':         (220, 216),  # taxobox 220–216.5
    'Krzyzanowskisaurus':  (222, 202),  # taxobox 221.5–201.6

    # ── 穆森图奇特段（森诺曼 98–95）──────────────────────────────
    # PBDB 的 eag/lag 是阶级格（100.5–93.9），段本身约 98.5–95，按段取；
    # 只在本段产出的记 (98,95)，另有更晚记录的按并集写。
    'Adelodelphys':        (98, 95),   # 仅穆森图奇特段
    'Culicolestes':        (98, 95),
    'Dakotadens':          (98, 95),   # 穆森图奇特 + Naturita 组
    'Kokopellia':          (98, 95),
    'Sinbadelphys':        (98, 95),
    'Spalacolestes':       (98, 95),   # 穆森图奇特 + Iron Springs 组
    'Ameribaatar':         (98, 95),
    'Primaderma':          (98, 95),
    'Harmodontosaurus':    (98, 95),
    'Dimekodontosaurus':   (98, 95),
    'Pariadens':           (98, 72),   # 延到 Iron Springs 组（坎潘）
    'Dicothodon':          (98, 72),   # Straight Cliffs + 墨西哥 El Gallo
    'Hypostylos':          (98, 72),   # 阿古哈组 Abajo Shale 段
    'Bicuspidon':          (98, 66),    # 另产摩洛哥与匈牙利，最晚到马斯特里赫特
    'Spalacotheridium':    (98, 84),   # Straight Cliffs + Eagle 组（桑托期）
    'Cedaromys':           (98, 72),   # 延到 Wahweap 组
    # ── 摩洛哥克萨尔梅特利利（145.06–141，阶级格即实际跨度）────────────
    # PBDB 的 eag/lag 落在贝里阿斯阶内（145.06–141），本身就是一段而不是
    # 单点。本组全部只在该产地出现，故区间一致；不向外扩——外扩会让 20 个
    # 微体属铺满整个早白垩，而它们在别处一件也没有。
    'Afriquiamus':         (145, 141),
    'Atlasodon':           (145, 141),
    'Denisodon':           (145, 141),
    'Donodon':             (145, 141),
    'Dyskritodon':         (182, 140),   # 属级并集：印度科塔组上段 D. indicus（182–174）+ 摩洛哥 Ksar Metlili D. amazighi（145–140）；单产地属按产地记，这是**本库唯一跨印—非两地的 30 g 哺乳形类**
    'Hahnodon':            (145, 141),
    'Hypomylos':           (145, 141),
    'Ichthyoconodon':      (145, 141),
    'Microderson':         (145, 141),
    'Minimus':             (145, 141),
    'Peramus':             (145, 141),   # 英国 Purbeck 记录落在同阶，不必延长
    'Thereuodon':          (145, 141),
    'Tribotherium':        (145, 141),
    'Anoualerpeton':     (168, 141),  # 属级并集：**模式种 A. priscus 产英国 Forest Marble（巴通 168–166）** + 摩洛哥 Ksar Metlili（A. unicus 145–141）；同上
    'Aygroua':             (145, 141),
    'Rubricacaecilia':     (145, 141),
    'Tarratosaurus':       (145, 141),
    'Tingitana':           (145, 141),
    # ── 美国兰斯组补遗（30 属）────────────────────────────────────
    # 成见：PBDB 的 72.2–66 是马斯特里赫特阶级格，不是属的真实跨度。
    # 属若另有更早或更晚的记录，按并集写；跨 K-Pg 的一律截到 66（同 Basilemys）。
    'Altacreodus':         (72, 66),   # 原 Cimolestes magnus
    'Camptomus':           (72, 66),
    'Hatcheritherium':     (72, 66),
    'Neoplagiaulax':       (72, 66),   # 真实存续到 56，截到 66
    'Parikimys':           (72, 66),
    'Paressonodon':        (72, 66),
    'Telacodon':           (72, 66),
    'Cedrobaena':          (72, 66),   # 真实到 57.5，截到 66
    'Emarginachelys':      (72, 66),   # 真实到 63.4，截到 66
    'Osteopygis':          (84, 66),   # PBDB 83.6 起，真实到 33.9
    'Plastomenus':         (84, 66),   # PBDB 83.6 起，真实到 37
    'Eopelobates':         (86, 66),   # PBDB 85.7 起，真实到 3.5（欧洲续存）
    'Palaeobatrachus':     (72, 66),   # 欧洲续存到 0.8，本库只取北美段
    'Paradiscoglossus':    (72, 66),
    'Piceoerpeton':        (72, 66),   # 真实到 51
    'Cemeterius':          (72, 66),
    'Colpodontosaurus':    (86, 66),   # PBDB 85.7 起（坎潘）
    'Estescincosaurus':    (72, 66),
    'Exostinus':           (84, 66),   # PBDB 83.6 起，真实到 31.8
    'Haptosphenus':        (84, 66),   # PBDB 83.6 起
    'Lamiasaurus':         (72, 66),
    'Litakis':             (84, 66),   # PBDB 83.6 起
    'Lonchisaurus':        (72, 66),
    'Pariguana':           (72, 66),
    'Doratodon':           (86, 66),   # PBDB 85.7 起，真实到 56
    'Graculavus':          (72, 66),   # 真实到 61.7
    'Lonchodytes':         (72, 66),
    'Potamornis':          (72, 66),
    'Dryptosaurus':        (76, 66),   # PBDB 的 113–66 含早期误归；Navesink 组 70–66
    'Nodosaurus':          (100, 66),  # 正模产 Frontier 组（100.5–93.9），兰斯组为未定种
    # ── 加拿大斯科拉德组补遗（7 属）──────────────────────────────
    'Albertosuchus':       (72, 66),
    'Alostera':            (84, 66),   # PBDB 83.6 起（坎潘）
    'Ambilestes':          (72, 66),   # 真实到 63.4，截到 66
    'Protochelydra':       (84, 66),   # PBDB 83.6 起，真实到 48.1
    'Schowalteria':        (72, 66),
    'Scollardius':         (72, 66),
    'Stypodontosaurus':    (72, 66),
    # ── 美国地狱溪组补遗（26 属）────────────────────────────────
    # 跨 K-Pg 的一律截到 66（同 Basilemys）；另有更早记录的按并集写。
    'Anzu':                (72, 66),
    'Albertonykus':        (72, 66),
    'Trierarchuncus':      (72, 66),
    'Eoneophron':          (72, 66),
    'Platytholus':         (72, 66),
    'Avisaurus':           (72, 66),
    'Wakinyantanka':       (72, 66),
    'Infernodrakon':       (72, 66),
    'Protocaiman':         (72, 66),   # 真实到 61.7，截到 66
    'Gamerabaena':         (72, 66),
    'Palatobaena':         (72, 66),   # 真实到 51.1
    'Peckemys':            (72, 66),
    'Saxochelys':          (72, 66),
    'Tullochelys':         (72, 66),
    'Paranecturus':        (72, 66),
    'Proamphiuma':         (84, 66),   # PBDB 83.6 起
    'Cerberophis':         (72, 66),
    'Baioconodon':         (72, 66),   # 真实到 60.9
    'Mimatuta':            (72, 66),
    'Oxyprimus':           (72, 66),   # 真实到 57.5
    'Paleoungulatum':      (72, 66),
    'Procerberus':         (72, 66),   # 真实到 60.9
    'Stygimys':            (84, 66),   # PBDB 83.6 起，真实到 60.9
    'Thlaeodon':           (72, 66),
    'Thylacodon':          (72, 66),
    'Valenopsalis':        (72, 66),
    'Rukwatitan':          (100, 95),   # Mtuka 段（森诺曼）
    'Rukwasuchus':         (100, 95),   # Mtuka 段
    'Shingopana':          (74, 71),    # Namba 段
    'Galulatherium':       (74, 71),    # Namba 段
    'Uriash':              (72, 66),   # 2024–2025 新属
    'Asiatyrannus':        (72, 66),   # 2024–2025 新属
    'Ardetosaurus':        (152, 148),   # 2024–2025 新属
    'Athenar':             (152, 148),   # 2024–2025 新属
    'Sidersaura':          (99, 94),   # 2024–2025 新属
    'Lishulong':           (201, 190),   # 2024–2025 新属
    'Comptonatus':         (130, 125),   # 2024–2025 新属
    'Hesperonyx':          (152, 148),   # 2024–2025 新属
    'Vectidromeus':        (130, 125),   # 2024–2025 新属
    'Anteavis':            (231, 225),   # 2024–2025 新属
    'Ophiussasuchus':      (152, 148),   # 2024–2025 新属
    'Kuttysuchus':         (227, 206),   # 印度下达马拉姆组（诺利中晚期，可延至瑞替）；旧值 (228,215) 是按阶粗格估的，与产地层的年代不符（Haldar, Ray & Bandyopadhyay 2025, JVP e2439533）
    'Parvosuchus':            (242, 227),   # PBDB 241.5–227.3，产 Dinodontosaurus 带上部——属级区间本应跨两个组合带，旧值 (233,228) 是单元跨度
    'Schultzsuchus':       (233, 228),   # 2024–2025 新属
    'Tainrakuasuchus':     (233, 228),   # 2024–2025 新属
    'Thikarisuchus':       (95, 90),   # 2024–2025 新属
    'Thilastikosuchus':    (120, 115),   # 2024–2025 新属
    'Megalosaurus':        (168, 128),   # Stonesfield 168–166 为正模，Wealden 的材料为未定种
    'Becklespinax':        (139, 132),
    'Ornithodesmus':       (133, 128),
    'Barilium':            (140, 133),
    'Hypselospinus':       (140, 132),
    'Valdosaurus':         (155, 119),   # 英国 Wealden + 西班牙 Villar del Arzobispo（154.8–143.1）；旧值 (140,128) 偏新
    'Hylaeosaurus':        (140, 132),
    'Pelorosaurus':        (145, 125),
    'Haestasaurus':        (140, 133),
    'Lonchodraco':         (140, 125),
    'Hulkepholis':         (140, 133),
    'Brodiechelys':        (140, 132),
    'Helochelydra':        (140, 125),
    'Hylaeochelys':        (140, 125),
    'Pleurosternon':       (150, 125),
    'Tretosternon':        (140, 125),
    'Dorsetisaurus':       (150, 125),
    'Aegialodon':          (140, 132),
    'Laolestes':           (150, 132),
    'Loxaulax':            (140, 132),
    'Spalacotherium':      (150, 125),
    'Albionbaatar':        (143, 139),
    'Amblotherium':        (143, 139),
    'Apricosiren':         (143, 139),
    'Becklesius':          (143, 139),
    'Bolodon':             (143, 139),
    'Celtedens':           (143, 139),
    'Chunnelodon':         (143, 139),
    'Ctenacodon':          (141, 139),
    'Dorsetodon':          (143, 139),
    'Durlstodon':          (141, 139),
    'Durlstotherium':      (141, 139),
    'Durotrigia':          (143, 139),
    'Echinodon':           (143, 139),
    'Gerhardodon':         (143, 139),
    'Homoeosaurus':      (143, 139),  # **真值 152–139**（德国 Solnhofen + 英国 Purbeck）；Solnhofen 段库内无 Homoeosaurus 的挂靠单元，扩了只加 fill
    'Kouriogenys':         (141, 139),
    'Magnimus':            (143, 139),
    'Novaculadon':         (143, 139),
    'Nuthetes':            (143, 139),
    'Opisthias':           (141, 139),
    'Owenodon':            (141, 139),
    'Parasaurillus':       (143, 139),
    'Parviraptor':         (141, 113),  # 英国 Purbeck（141–139）+ 西西伯利亚 Ilek 组（126–113）
    'Peraiocynodon':       (143, 139),
    'Peramuroides':        (141, 139),
    'Peraspalax':          (143, 139),
    'Phascolestes':        (143, 139),
    'Plagiaulax':          (141, 139),
    'Pseudosaurillus':     (143, 139),
    'Purbicella':          (141, 139),
    'Saurillus':           (141, 139),
    'Sunnybatrachus':      (143, 139),
    'Sunnyodon':           (143, 139),
    'Taupezia':            (139, 137),
    'Tinodon':             (143, 139),
    'Tongemys':            (141, 139),
    'Tribactonodon':       (139, 137),
    'Triconodon':          (143, 139),
    'Trioracodon':         (143, 139),
    'Turiasaurus':         (155, 143),
    'Losillasaurus':       (155, 143),
    'Galvesaurus':         (152, 145),
    'Aragosaurus':         (155, 143),
    'Oblitosaurus':        (152, 143),
    'Riodevemys':          (152, 143),
    'Azendohsaurus':       (237, 227),
    'Arganasuchus':        (237, 227),
    'Diodorus':            (237, 227),
    'Moghreberia':         (237, 227),
    'Parasuchus':          (237, 227),
    'Almasaurus':          (237, 227),
    'Dutuitosaurus':       (237, 227),
    'Atlasaurus':          (168, 165),
    'Adratiklit':          (168, 161),
    'Spicomellus':         (168, 161),
    'Thyreosaurus':        (168, 161),
    'Siderops':            (193, 175),

    # 新疆准噶尔石树沟群（164–157）新增 7 属；均为属级全球首末现。
    'Annemys':             (168, 143),   # Itat 组（巴通，西伯利亚）最早 → 蒙古 Shar Teg（提塘）最晚
    'Dsungarodon':         (161, 149),
    'Junggarsuchus':       (165, 161),
    'Klamelia':            (165, 161),
    'Kryptodrakon':        (161, 155),
    'Sericipterus':        (161, 155),
    'Yuanotherium':        (161, 155),
    # 新疆准噶尔齐古组（158–149）新增 3 属
    'Nominosuchus':        (158, 143),
    'Sineleutherus':       (168, 149),
    'Tegotherium':         (161, 143),
    # 新疆准噶尔吐谷鲁群连木沁组（130–119）新增 5 属。
    # 该组只有「早白垩」这一级精度（PBDB 粗格 137–100），与库内同层其余属
    # （Wuerhosaurus 130–124、Tugulusaurus 125–119、Dsungaripterus 125–120）取齐。
    'Dracochelys':         (130, 119),
    'Edentosuchus':        (130, 119),
    'Gobiops':             (130, 119),
    'Lonchognathosaurus':  (130, 119),
    'Noripterus':          (130, 119),
    # 新疆哈密胜金口组（125–115）新增 1 属
    'Hamipterus':          (125, 115),
    # 印度默莱里组（下段卡尼 237–227 / 上段诺利 220–208）新增 9 属
    'Alwalkeria':          (227, 220),
    'Malerisaurus':        (237, 206),
    'Panthasaurus':        (227, 220),
    'Jaklapallisaurus':    (220, 208),
    'Nambalia':            (220, 208),
    'Maleriraptor':        (220, 208),
    'Kranosaura':          (220, 208),
    'Compsocerops':        (237, 220),
    'Kuttycephalus':       (220, 208),
    # 印度德干插层（68–66）新增 8 属
    'Deccanolestes':       (70, 66),
    'Sahnitherium':        (70, 66),
    'Kharmerungulatum':    (70, 66),
    'Bharattherium':       (70, 66),
    'Dakshina':            (70, 66),
    'Avashishta':          (68, 66),
    'Indobatrachus':       (70, 66),
    'Kurmademys':          (70, 66),
    # 印度达马拉姆组（下段 217–206 / 上段 201–193）新增 3 属
    'Venkatasuchus':       (217, 206),
    'Lamplughsaura':       (201, 193),
    'Pradhania':           (201, 193),
    # 泰国呵叻高原：Sao Khua 组（126–121）6 属 + 普卡东组（150–132）8 属
    'Phuwiangvenator':     (126, 121),
    'Vayuraptor':          (126, 121),
    'Siamosuchus':         (126, 121),
    'Varanosuchus':        (126, 121),
    'Isanemys':            (126, 121),
    'Protoshachemys':      (126, 121),
    'Chalawan':            (149, 137),
    'Indosinosuchus':      (150, 132),
    'Kalasinemys':         (149, 137),
    'Phunoichelys':        (149, 137),
    'Yakemys':             (149, 137),
    'Basilochelys':        (149, 137),
    'Minimocursor':        (149, 137),
    'Uragasaurus':         (149, 137),
    # 泰国 Khok Kruat 组（121–112）新增 7 属
    'Khoratosuchus':       (121, 112),
    'Nagatitan':           (121, 112),
    'Ratchasimasaurus':    (121, 112),
    'Siamodon':            (121, 112),
    'Siamraptor':          (121, 112),
    'Sirindhorna':         (121, 112),
    'Shachemys':           (121, 72),  # Khok Kruat 121–112（模式种）+ 中亚 Yalovach/Bostobe/Syuksyuk（桑托—坎潘 86–72）+ Bissekty（土伦—科尼亚克 94–90）；阿杜龟科属级跨度长,
    # 西西伯利亚 Ilek 组（126–113）新增 18 属
    'Sibirotitan':         (126, 113),
    'Kiyacursor':          (121, 113),
    'Xenocretosuchus':     (143, 113),   # 雅库特 Batylykh 组 Teete（143–121）+ 西西伯利亚 Ilek 组（126–113）
    'Kyasuchus':           (126, 113),
    'Tagarosuchus':        (126, 113),
    'Kiyatriton':          (126, 113),
    'Ilekia':              (126, 113),
    'Shestakovia':         (126, 113),
    'Kiyatherium':         (126, 113),
    'Kemchugia':           (126, 113),
    'Acinacodus':          (121, 113),
    'Baidabatyr':          (126, 113),
    'Yermakia':            (121, 113),
    'Sibirotherium':       (121, 113),
    'Evgenavis':           (126, 113),
    'Mystiornis':          (121, 113),
    # 哈萨克斯坦 Bostobe 组（86–72）新增 16 属
    'Aralosaurus':         (86, 72),
    'Batyrosaurus':        (86, 72),
    'Aralazhdarcho':       (86, 72),
    'Samrukia':            (86, 72),
    'Kansajsuchus':        (86, 72),
    'Zholsuchus':          (86, 72),
    'Khunnuchelys':        (94, 72),
    'Anatolemys':          (86, 72),
    'Bishara':             (86, 72),
    'Eoscapherpeton':      (86, 72),
    'Parazhelestes':       (94, 72),
    'Zhalmouzia':          (86, 72),
    # 雅库特 Batylykh 组 Teete（138–125）新增 4 属
    'Cryoharamiya':        (138, 125),
    'Sangarotherium':      (138, 125),
    'Khorotherium':        (138, 125),
    'Kulgeriherpeton':     (138, 125),
}
