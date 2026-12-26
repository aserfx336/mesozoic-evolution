# -*- coding: utf-8 -*-
"""南美第七批 + 中文名补写（2026-11-14）

做两件事：
1. 把 TRAITS 里 39 条空中文名补上（能查到主流译名的才写，查不到仍留 ''）；
2. 按文献补 85 个属：巴塔哥尼亚 Bajo Barreal / Lago Colhué Huapí、乌因库尔、
   坎德勒罗斯、阿纳克莱托、洛斯利亚诺斯，巴西包鲁群与桑塔纳群，乌拉圭吉琼组，
   智利多罗特亚组，哥伦比亚帕哈组，玻利维亚埃尔莫利诺组，阿根廷三叠系
   （伊斯基瓜拉斯托 / 洛斯彩色 / 查尼亚雷斯），巴西圣玛丽亚组，卡尼亚东阿斯法托组；
   另补 10 个长期缺失的非南美属。

年代一律写在 range_manual.py，与生物群解绑（生物群 ma 只是地理锚点）。
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GT_PATH = os.path.join(HERE, 'guild_traits.py')
RM_PATH = os.path.join(HERE, 'range_manual.py')

# ── 1. 补中文名 ───────────────────────────────────────────────
ZH_FILL = {
    'Maaradactylus':    '',          # 阿拉里佩盆地鸟掌翼龙类，中文无稳定译名
    'Aoniraptor':       '',          # 属名取自阿奥尼肯克人，中文无稳定译名
    'Taurovenator':     '牛猎龙',      # tauro-（公牛）+ -venator（猎手）
    'Caipirasuchus':    '凯皮拉鳄',
    'Notobatrachus':    '南方蛙',
    'Prochelidella':    '原蛇颈龟',
    'Yaminuechelys':    '亚米纽龟',
    'Kelumapusaura':    '凯卢马普龙',
    'Bagualosaurus':    '巴瓜尔龙',
    'Teyumbaita':       '',          # 喙头龙类，中文无稳定译名
    'Siriusgnathus':    '天狼齿兽',
    'Ixalerpeton':      '跃蜥',
    'Ferugliotherium':  '费鲁格利兽',
    'Argentoconodon':   '阿根廷齿兽',
    'Alamitornis':      '阿拉米托鸟',
    'Berthasaura':      '伯莎龙',
    'Baurubatrachus':   '包鲁蛙',
    'Uberabatrachus':   '乌贝拉巴蛙',
    'Pseudolagosuchus': '假兔鳄',
    'Tropidosuchus':    '龙骨鳄',
    'Barberenasuchus':  '巴贝雷纳鳄',
    'Spectrovenator':   '幽灵猎龙',
    'Cynodontosuchus':  '犬齿鳄',
    'Bretesuchus':      '布雷特鳄',
    'Patagoniaemys':    '巴塔哥尼亚龟',
    'Cambaremys':       '坎巴雷龟',
    'Brasilitherium':   '巴西兽',
    'Leyesaurus':       '莱耶龙',
    'Tijubina':         '蒂茹比蜥',
    'Calanguban':       '卡兰古巴蜥',
    'Brasiliguana':     '巴西鬣蜥',
    'Alemoatherium':    '阿莱莫兽',
    'Santacruzgnathus': '圣克鲁斯齿兽',
    'Kariridraco':      '卡里里翼龙',
    'Cratoavis':        '克拉图鸟',
    'Antarcticavis':    '南极鸟',
    'Yatenavis':        '亚特鸟',
    'Bonapartemys':     '博纳帕特龟',
    'Linderochelys':    '林德罗龟',
}

# ── 2. 新属性状 ───────────────────────────────────────────────
# (属名, 中文名, 体重kg, 食性, 觅食层, 类群, 可靠度, 说明)
NEW = [
    # ══ 巴塔哥尼亚：巴霍巴雷阿尔组 / 拉戈科尔韦瓦皮组（森诺曼—马斯特里赫特）══
    ('Xenotarsosaurus', '异踝龙', 500, 'carn', 0, '兽脚类', 'clade',
     '阿根廷丘布特省巴霍巴雷阿尔组；阿贝力龙科，体长约 4.5–5 m，正模为一件背椎与近乎完整的后肢，踝部构造独特（属名即「奇异的踝」）（Bonaparte et al. 1986；Ibiricu et al. 2013）'),
    ('Aniksosaurus', '阿尼科龙', 50, 'carn', 0, '兽脚类', 'clade',
     '同组；基干虚骨龙类，体长约 2 m，至少五具个体同处一个骨床，骨组织学显示均为亚成年，是南美最早的小型兽脚类集群证据（Martínez & Novas 2006；Ibiricu et al. 2013）'),
    ('Epachthosaurus', '沉重龙', 12000, 'herb', 1, '蜥脚类', 'species',
     '同组；岩盔龙类，体长约 15 m、10–12 t，标本 UNPSJB-PV 920 是已知最完整的泰坦巨龙类骨架之一，仅缺颅骨与部分颈尾（Powell 1990；Martínez et al. 2004）'),
    ('Katepensaurus', '卡泰彭龙', 7000, 'herb', 1, '蜥脚类', 'clade',
     '同组；雷巴齐斯龙科，正模含部分颅骨与颅后骨骼，背椎气腔化程度高（Ibiricu et al. 2013）'),
    ('Campylodoniscus', '弯齿龙', 9000, 'herb', 1, '蜥脚类', 'clade',
     '同组；仅一件带七颗牙齿的上颌，齿冠粗壮而弯曲，分类位置存疑，暂置于泰坦巨龙类（von Huene 1929）'),
    ('Argyrosaurus', '银龙', 20000, 'herb', 1, '蜥脚类', 'clade',
     '阿根廷丘布特省拉戈科尔韦瓦皮组（原归巴霍巴雷阿尔组）；银龙科，正模为一只巨型左前肢，估体长 20–30 m、15–20 t（Lydekker 1893；Carballido et al. 2017）'),
    ('Elaltitan', '埃拉尔泰坦龙', 15000, 'herb', 1, '蜥脚类', 'clade',
     '同组；岩盔龙类，体长约 18 m，正模含背椎、骶椎与后肢（Mannion & Otero 2012）'),

    # ══ 乌因库尔组（森诺曼晚期—土伦早期）══════════════════════
    ('Chakisaurus', '原驼龙', 60, 'herb', 1, '鸟脚类', 'clade',
     '阿根廷内格罗河省乌因库尔组；薄板类鸟脚类，是该组首个命名的鸟臀目；多个不同年龄个体同层，前肢无四足行走适应，尾基前凹（Alvarez Nogueira et al. 2024）'),
    ('Astigmasaura', '阿斯提格玛龙', 4000, 'herb', 1, '蜥脚类', 'clade',
     '同组下部 El Orejano 产地；雷巴齐斯龙科，正模为近乎完整且关节相连的骨架，后肢向后屈曲保存（Bellardini et al. 2025）'),
    ('Bustingorrytitan', '布斯廷戈里泰坦龙', 30000, 'herb', 1, '蜥脚类', 'clade',
     '同组；泰坦巨龙类，四件标本，股骨长 2.2 m，估重 25–35 t（Simón & Salgado 2024）'),
    ('Chucarosaurus', '坚毅龙', 25000, 'herb', 1, '蜥脚类', 'clade',
     '同组；巨像龙类，体长约 18 m、高 8 m，肱骨为股骨长的 78%（Agnolín et al. 2023）'),
    ('Overoraptor', '奥韦罗盗龙', 15, 'carn', 0, '兽脚类', 'clade',
     '同组；半鸟龙类，正模含部分前肢与后肢，前肢具羽翼、后肢趾骨比例显示善跑，是半鸟龙类镶嵌演化的关键证据（Motta et al. 2020）'),
    ('Tralkasaurus', '雷霆龙', 300, 'carn', 0, '兽脚类', 'clade',
     '同组；阿贝力龙科中型成员，上颌长 22 cm、耻骨长 35 cm，估体长 4–5 m（Cerroni et al. 2020）'),
    ('Huinculsaurus', '乌因库尔龙', 30, 'omni', 0, '兽脚类', 'clade',
     '同组；西北阿根廷龙科轻巧龙亚科，仅五节椎体，体长 3.4 m，牙齿退化、可能杂食（Baiano et al. 2020）'),

    # ══ 坎德勒罗斯组（森诺曼早期）══════════════════════════════
    ('Andesaurus', '安第斯龙', 15000, 'herb', 1, '蜥脚类', 'clade',
     '阿根廷内乌肯省坎德勒罗斯组；最基干的泰坦巨龙类之一，尾椎双平型，估重 15 t（Calvo & Bonaparte 1991）'),
    ('Nopcsaspondylus', '诺普恰椎龙', 5000, 'herb', 1, '蜥脚类', 'clade',
     '同组；雷巴齐斯龙科，仅一节背椎，椎体气腔构造独特（Apesteguía 2007）'),
    ('Jakapil', '贾卡皮尔龙', 10, 'herb', 0, '甲龙类', 'clade',
     '同组；疑似早期甲龙类，体长约 1.5 m，具多排皮内成骨与叶状齿，是南美极少数侏罗纪之后的基干装甲类（Riguetti et al. 2022）'),
    ('Campananeyen', '坎帕纳内延龙', 3000, 'herb', 1, '蜥脚类', 'clade',
     '同组；雷巴齐斯龙科，正模含高度气腔化的荐前骨骼，是南美气腔化最强的梁龙超科之一（Lerzo et al. 2024）'),
    ('Avitabatrachus', '阿维塔蛙', 0.2, 'insect', 0, '两栖类', 'clade',
     '同组；无尾类负子蟾科，是南美最早的蛙类之一（Báez et al. 2000）'),

    # ══ 内乌肯群上部（科尼亚克—马斯特里赫特）══════════════════
    ('Chadititan', '盐滩泰坦龙', 2000, 'herb', 1, '蜥脚类', 'clade',
     '阿根廷内格罗河省阿纳克莱托组；林孔龙类，体长约 7 m、四肢纤细，与占化石总数九成的淡水龟共生（Agnolín et al. 2025）'),
    ('Vitosaura', '维托龙', 400, 'carn', 0, '兽脚类', 'clade',
     '阿根廷拉里奥哈省洛斯利亚诺斯组；阿贝力龙科，体长 4.5–5.5 m，是该科在阿根廷西北部的记录（Jiménez Velandia et al. 2025）'),
    ('Pitekunsaurus', '皮特昆龙', 5000, 'herb', 1, '蜥脚类', 'clade',
     '同组（阿纳克莱托组）；岩盔龙类，正模含部分颅骨与颅后骨骼（Filippi & Garrido 2008）'),
    ('Llukalkan', '柳卡尔坎龙', 500, 'carn', 0, '兽脚类', 'clade',
     '阿根廷内乌肯省巴霍德拉卡尔帕组；阿贝力龙科，颅骨具独特嵴与血管沟，估体长 5–6 m（Gianechini et al. 2021）'),
    ('Niebla', '迷雾龙', 70, 'carn', 0, '兽脚类', 'species',
     '阿根廷内格罗河省艾伦组顶部；阿贝力龙科，体长 4–4.5 m、约 70 kg，骨组织学显示 9 岁以上已达骨骼成熟，说明小型化是成年体型而非幼体（Aranciaga Rolando et al. 2020）'),
    ('Diuqin', '迪乌钦龙', 10, 'carn', 0, '兽脚类', 'clade',
     '同组（巴霍德拉卡尔帕组）；半鸟龙类，正模含骶骨与部分前肢，是巴塔哥尼亚北部该类群的又一记录（Porfiri et al. 2024）'),
    ('Pamparaptor', '潘帕盗龙', 5, 'carn', 0, '兽脚类', 'clade',
     '阿根廷内乌肯省波特苏埃洛组；小型坚尾龙类，仅知一件近乎完整的足部（Porfiri et al. 2011）'),
    ('Traukutitan', '特劳库泰坦龙', 8000, 'herb', 1, '蜥脚类', 'clade',
     '同组；泰坦巨龙类，正模含 4 节尾椎与部分后肢（Juárez Valieri & Calvo 2011）'),
    ('Kaijutitan', '怪兽巨龙', 15000, 'herb', 1, '蜥脚类', 'clade',
     '阿根廷内乌肯省巴罗萨山组（早科尼亚克阶，约 87 Ma）；泰坦巨龙类，正模含颅骨，前段颈椎神经棘分叉（Filippi et al. 2019）'),
    ('Argentinadraco', '阿根廷龙翼龙', 150, 'carn', 0, '翼龙类', 'clade',
     '同组（波特苏埃洛组）；神龙翼龙科，仅一件下颌联合，下颌腹侧具显著龙骨（Kellner & Calvo 2017）'),
    ('Gasparinisuchus', '加斯帕里尼鳄', 200, 'carn', 0, '鳄形类', 'clade',
     '巴西米纳斯吉拉斯州阿达曼蒂纳组；佩罗萨鳄科，吻部短宽、牙齿粗壮（Martinelli et al. 2012）'),
    ('Pehuenchesuchus', '佩文切鳄', 100, 'carn', 0, '鳄形类', 'clade',
     '阿根廷内乌肯省；西贝鳄类，正模为一件带齿下颌（Turner & Calvo 2005）'),

    # ══ 巴西：包鲁群 / 桑塔纳群 / 戈约埃雷组 ═══════════════════
    ('Arrudatitan', '阿鲁达泰坦龙', 10000, 'herb', 1, '蜥脚类', 'clade',
     '巴西圣保罗州阿达曼蒂纳组；风神龙类，正模含 20 余节尾椎，尾椎前凹后凸（Silva Junior et al. 2021）'),
    ('Labidiosuchus', '唇鳄', 30, 'omni', 0, '鳄形类', 'clade',
     '巴西米纳斯吉拉斯州马拉利亚组；诺托鳄类，前颌骨具一对极长的镊状齿，齿列形态在鳄形类中独一无二（Kellner et al. 2011）'),
    ('Peiropemys', '佩罗龟', 15, 'omni', 0, '龟类', 'clade',
     '同组；Podocnemididae 侧颈龟，甲壳中等厚度（Gaffney et al. 2011）'),
    ('Pricemys', '普里斯龟', 10, 'omni', 0, '龟类', 'clade',
     '同组；Podocnemididae，2011 年据一件颅骨与甲壳命名（Gaffney et al. 2011）'),
    ('Pristiguana', '原始鬣蜥', 0.3, 'insect', 0, '有鳞类', 'clade',
     '巴西米纳斯吉拉斯州马拉利亚组；鬣蜥类，是南美最古老的鬣蜥之一（Estes & Price 1973）'),
    ('Gueragama', '圭拉鬣蜥', 0.2, 'insect', 0, '有鳞类', 'clade',
     '巴西巴拉那州戈约埃雷组「翼龙坟场」；鬣蜥类，与凯瓦神翼龙、伯莎龙同层，说明白垩纪沙漠中已有鳞龙类（Simões et al. 2015）'),
    ('Araripedactylus', '阿拉里佩翼龙', 15, 'pisc', 1, '翼龙类', 'clade',
     '巴西塞阿拉州桑塔纳群；鸟掌翼龙类，仅一件翼掌骨，估翼展 4.5–5 m（Wellnhofer 1977）'),
    ('Ludodactylus', '卢多翼龙', 15, 'pisc', 1, '翼龙类', 'clade',
     '同群；鸟掌翼龙科，兼具头冠与牙齿，正模颅骨几乎完整（Frey et al. 2003）'),
    ('Barbosania', '巴博萨翼龙', 5, 'pisc', 1, '翼龙类', 'clade',
     '同群；鸟掌翼龙科，正模含颅骨与部分颅后骨骼（Elgin & Frey 2011）'),
    ('Chubutemys', '丘布特龟', 30, 'omni', 0, '龟类', 'clade',
     '阿根廷丘布特省塞罗巴尔西诺组；最原始的侧颈龟之一，颅后骨骼保留多项祖征（Gaffney et al. 2007）'),

    # ══ 智利 / 乌拉圭 / 哥伦比亚 / 玻利维亚 ═════════════════════
    ('Yeutherium', '尤氏兽', 0.5, 'omni', 0, '哺乳形类', 'clade',
     '智利多罗特亚组；Reigitheriidae 子午猬类，2025 年据一件上颌命名，是冈瓦纳最南端的子午猬类之一（Chimento et al. 2025）'),
    ('Udelartitan', '乌德拉泰坦龙', 12000, 'herb', 1, '蜥脚类', 'clade',
     '乌拉圭派桑杜省吉琼组；萨尔塔龙超科，体长 15–16 m，正模含 60 节尾椎与蛋壳（Soto et al. 2024）'),
    ('Mesetasaurus', '梅塞塔龙', 15000, 'herb', 1, '蜥脚类', 'clade',
     '同组；风神龙类，2026 年据两节保存极佳的尾椎命名，与乌德拉泰坦龙属不同支系（Soto Núñez et al. 2026）'),
    ('Padillasaurus', '帕迪亚龙', 12000, 'herb', 1, '蜥脚类', 'clade',
     '哥伦比亚博亚卡省帕哈组；腕龙科，是南美唯一的早白垩世腕龙科，也是该海相组中唯一的陆生脊椎动物（Carballido et al. 2015）'),
    ('Noterpeton', '南方螈', 1, 'insect', 0, '两栖类', 'clade',
     '玻利维亚埃尔莫利诺组 Pajcha Pata 产地；Noterpetontidae，兼具无足类与离片椎类特征，是南美少数白垩纪两栖类（Rage et al. 1993）'),
    ('Saltenia', '萨尔塔蛙', 0.1, 'insect', 0, '两栖类', 'clade',
     '阿根廷萨尔塔省莱乔组；负子蟾科，是南美最晚白垩世少数蛙类之一（Reig 1959）'),
    ('Argentodites', '阿根廷兽', 0.05, 'omni', 0, '哺乳形类', 'clade',
     '阿根廷丘布特省拉科洛尼亚组；多瘤齿兽类，仅知臼齿（Kielan-Jaworowska et al. 2007）'),
    ('Elbretornis', '埃尔布雷特鸟', 0.15, 'carn', 0, '鸟类', 'clade',
     '阿根廷萨尔塔省莱乔组 El Brete 产地；反鸟亚纲，仅知肱骨与尺骨（Walker & Dyke 2009）'),

    # ══ 阿根廷三叠系：洛斯彩色组 / 伊斯基瓜拉斯托组 / 查尼亚雷斯组 ══
    ('Powellvenator', '鲍威尔猎龙', 20, 'carn', 0, '兽脚类', 'clade',
     '阿根廷拉里奥哈省洛斯彩色组；腔骨龙类，据两件后肢命名，是诺利期少数兽脚类之一（Ezcurra 2017）'),
    ('Coloradisuchus', '科罗拉多鳄', 30, 'carn', 0, '鳄形类', 'clade',
     '同组；原鳄类，正模含颅骨与下颌，是最晚的三叠纪原鳄类之一（Martínez et al. 2018）'),
    ('Hemiprotosuchus', '半原鳄', 40, 'carn', 0, '鳄形类', 'clade',
     '同组；原鳄类，仅一件颅骨（Bonaparte 1971）'),
    ('Pseudhesperosuchus', '假黄昏鳄', 30, 'carn', 0, '鳄形类', 'clade',
     '同组；喙头鳄类，正模含近乎完整的骨架（Bonaparte 1969）'),
    ('Neoaetosauroides', '新埃托龙', 60, 'herb', 0, '主龙形类', 'clade',
     '同组；链鳄科，吻端上翘、牙齿少而粗，是最晚的埃托龙类之一（Bonaparte 1969）'),
    ('Olkasuchus', '奥尔卡鳄', 100, 'herb', 0, '主龙形类', 'clade',
     '同组；链鳄亚科，2025 年据一件含皮内成骨的躯干骨架命名（Desojo et al. 2025）'),
    ('Chaliminia', '查利米兽', 2, 'carn', 0, '兽孔类', 'clade',
     '同组；三瘤齿兽科，仅知颅骨碎片与牙齿（Bonaparte 1980）'),
    ('Tessellatia', '特塞拉兽', 0.5, 'insect', 0, '兽孔类', 'clade',
     '同组；犬齿兽类，2022 年据一件部分颅骨命名，CT 显示内耳与脑腔形态介于犬齿兽与哺乳形类之间（Martinelli et al. 2022）'),
    ('Palaeochersis', '古龟', 20, 'omni', 0, '龟类', 'clade',
     '同组；最古老的侧颈龟之一，正模含完整甲壳与头骨（Rougier et al. 1995）'),
    ('Trialestes', '特里亚莱斯特鳄', 20, 'carn', 0, '鳄形类', 'clade',
     '阿根廷圣胡安省伊斯基瓜拉斯托组；最早的真鳄形类之一，兼具恐龙式后肢与鳄式踝部（Bonaparte 1982；Novas 1994）'),
    ('Aetosauroides', '似埃托龙', 100, 'omni', 0, '主龙形类', 'clade',
     '同组；埃托龙科，是南美最常见的三叠纪埃托龙类（Casamiquela 1960）'),
    ('Ignotosaurus', '未知龙', 10, 'herb', 0, '恐龙形类', 'clade',
     '同组；西里龙科，仅知部分髂骨与后肢（Martínez et al. 2013）'),
    ('Incertovenator', '不定猎龙', 10, 'carn', 0, '主龙形类', 'clade',
     '同组；鸟颈类主龙，2021 年据一件关联的颈椎与后肢命名（Pacheco et al. 2021）'),
    ('Diegocanis', '迭戈犬兽', 1, 'carn', 0, '兽孔类', 'clade',
     '同组；犬齿兽类，仅知一件带齿的上颌（Martínez et al. 2013）'),
    ('Ecteninion', '埃克特兽', 2, 'carn', 0, '兽孔类', 'clade',
     '同组；犬齿兽类，正模含完整颅骨，是最早的犬齿兽类之一（Martínez et al. 1996）'),
    ('Pseudochampsa', '假鳄', 50, 'pisc', 0, '主龙形类', 'clade',
     '同组；原鳄龙科，正模含近乎完整的骨架，吻部细长、半水生（Trotteyn & Ezcurra 2014）'),
    ('Luperosuchus', '卢佩罗鳄', 300, 'carn', 0, '主龙形类', 'clade',
     '阿根廷拉里奥哈省查尼亚雷斯组；波波龙类，是最大的三叠纪陆生伪鳄类之一（Romer 1971；Nesbitt & Butler 2013）'),
    ('Tarjadia', '塔尔哈迪鳄', 200, 'carn', 0, '主龙形类', 'clade',
     '同组；埃托龙类（或基干伪鳄类），具多排皮内成骨（Arcucci & Marsicano 1998）'),

    # ══ 巴西圣玛丽亚组（卡尼期）════════════════════════════════
    ('Therioherpeton', '兽形兽', 0.5, 'insect', 0, '兽孔类', 'clade',
     '巴西圣玛丽亚组；犬齿兽类，正模含颅骨与下颌，是最早的犬齿兽类之一（Bonaparte & Barberena 1975）'),
    ('Aleodon', '阿莱兽', 5, 'carn', 0, '兽孔类', 'clade',
     '同组；犬齿兽类，具多排臼齿状颊齿（Crompton 1955）'),
    ('Candelariodon', '坎德拉兽', 1, 'insect', 0, '兽孔类', 'clade',
     '同组；犬齿兽类，2011 年据一件下颌命名（Martinelli et al. 2011）'),

    # ══ 卡尼亚东阿斯法托组（托阿尔期，178–179 Ma）══════════════
    ('Melkamter', '梅尔坎特翼龙', 5, 'pisc', 1, '翼龙类', 'clade',
     '阿根廷丘布特省卡尼亚东阿斯法托组；单窗孔类翼龙，2024 年命名，是该类群最早的记录（Fernandes et al. 2024）'),
    ('Sphenocondor', '楔齿蜥', 0.2, 'insect', 0, '喙头类', 'clade',
     '同组；喙头蜥类，仅一件下颌（Apesteguía et al. 2012）'),
    ('Asfaltomylos', '阿斯法托兽', 0.05, 'insect', 0, '哺乳形类', 'clade',
     '同组；Henosferidae，仅知牙齿，是南美最早的哺乳形类之一（Rauhut et al. 2002）'),

    # ══ 非南美的长期空缺（用户允许「符合事实地加」）════════════
    ('Anchisaurus', '安琪龙', 27, 'herb', 0, '蜥脚形类', 'clade',
     '美国康涅狄格州波特兰组；蜥脚形类，体长约 2 m，是最早被命名的北美恐龙之一（Marsh 1885；Yates 2010）'),
    ('Aardonyx', '阿尔多尼克斯龙', 500, 'herb', 0, '蜥脚形类', 'clade',
     '南非自由州埃利奥特组；蜥脚形类，前肢已具部分四足行走特征，是蜥脚类四足化的关键过渡（Yates et al. 2010）'),
    ('Antetonitrus', '安泰龙', 2000, 'herb', 1, '蜥脚形类', 'clade',
     '南非卡鲁盆地下埃利奥特组；最基干的蜥脚类之一，前肢仍保留可抓握的拇指（Yates & Kitching 2003）'),
    ('Chindesaurus', '钦德龙', 50, 'carn', 0, '恐龙形类', 'clade',
     '美国亚利桑那州钦利组；基干恐龙形类，正模含部分椎体与后肢（Long & Murry 1995）'),
    ('Emausaurus', '埃毛龙', 50, 'herb', 0, '甲龙类', 'clade',
     '德国梅克伦堡早侏罗世；基干装甲类，仅知一件颅骨与部分颅后骨骼（Haubold 1990）'),
    ('Kayentavenator', '卡岩塔猎龙', 30, 'carn', 0, '兽脚类', 'clade',
     '美国亚利桑那州卡岩塔组；基干坚尾龙类，正模含部分骨盆与后肢（Gay 2010）'),
    ('Segisaurus', '塞吉龙', 10, 'carn', 0, '兽脚类', 'clade',
     '同组；腔骨龙类，正模含部分骨架，锁骨保存说明兽脚类锁骨普遍存在（Camp 1936；Carrano et al. 2005）'),
    ('Euskelosaurus', '优肢龙', 1000, 'herb', 0, '蜥脚形类', 'clade',
     '南非与莱索托上三叠统；蜥脚形类，股骨粗壮、具四足行走倾向（Huxley 1866）'),
    ('Blikanasaurus', '布利卡纳龙', 500, 'herb', 0, '蜥脚形类', 'clade',
     '南非开普省下埃利奥特组；蜥脚形类，仅知一件后肢，跖骨短粗、趾行程度低（Galton & van Heerden 1985）'),
    ('Camelotia', '卡美洛龙', 1000, 'herb', 0, '蜥脚形类', 'clade',
     '英国萨默塞特郡与南威尔士上三叠统；蜥脚形类，正模含部分颅后骨骼（Galton 1985）'),
]

# ── 3. 属级年代（独立于生物群 ma）─────────────────────────────
RANGES = [
    # 巴塔哥尼亚巴霍巴雷阿尔组（森诺曼中期—土伦晚期）
    ('Xenotarsosaurus', 96.0, 91.0, '阿根廷丘布特省巴霍巴雷阿尔组'),
    ('Aniksosaurus', 96.0, 91.0, '同组'),
    ('Epachthosaurus', 96.0, 91.0, '同组'),
    ('Katepensaurus', 96.0, 91.0, '同组'),
    ('Campylodoniscus', 96.0, 91.0, '同组'),
    ('Argyrosaurus', 75.0, 70.0, '阿根廷丘布特省拉戈科尔韦瓦皮组'),
    ('Elaltitan', 75.0, 70.0, '同组'),
    # 乌因库尔组（森诺曼晚期—土伦早期）
    ('Chakisaurus', 97.0, 94.0, '阿根廷内格罗河省乌因库尔组下部'),
    ('Astigmasaura', 97.0, 94.0, '同组 El Orejano 产地'),
    ('Bustingorrytitan', 97.0, 94.0, '同组'),
    ('Chucarosaurus', 97.0, 94.0, '同组'),
    ('Overoraptor', 97.0, 94.0, '同组'),
    ('Tralkasaurus', 97.0, 94.0, '同组'),
    ('Huinculsaurus', 97.0, 94.0, '同组'),
    # 坎德勒罗斯组（森诺曼早期）
    ('Andesaurus', 99.0, 96.0, '阿根廷内乌肯省坎德勒罗斯组'),
    ('Nopcsaspondylus', 99.0, 96.0, '同组'),
    ('Jakapil', 99.0, 96.0, '同组'),
    ('Campananeyen', 99.0, 96.0, '同组'),
    ('Avitabatrachus', 99.0, 96.0, '同组'),
    # 内乌肯群上部
    ('Chadititan', 80.0, 78.0, '阿根廷内格罗河省阿纳克莱托组'),
    ('Pitekunsaurus', 83.0, 80.0, '同组'),
    ('Vitosaura', 83.0, 72.0, '阿根廷拉里奥哈省洛斯利亚诺斯组（坎潘阶）'),
    ('Llukalkan', 88.0, 83.0, '阿根廷内乌肯省巴霍德拉卡尔帕组'),
    ('Diuqin', 88.0, 83.0, '同组'),
    ('Traukutitan', 88.0, 83.0, '同组'),
    ('Pamparaptor', 90.0, 88.0, '阿根廷内乌肯省波特苏埃洛组'),
    ('Argentinadraco', 90.0, 88.0, '同组'),
    ('Kaijutitan', 89.0, 86.0, '阿根廷内乌肯省巴罗萨山组（早科尼亚克阶）'),
    ('Pehuenchesuchus', 88.0, 83.0, '阿根廷内乌肯省'),
    ('Niebla', 72.0, 66.0, '阿根廷内格罗河省艾伦组顶部（马斯特里赫特阶）'),
    # 巴西
    ('Gasparinisuchus', 90.0, 83.0, '巴西米纳斯吉拉斯州阿达曼蒂纳组'),
    ('Arrudatitan', 90.0, 83.0, '同组'),
    ('Labidiosuchus', 72.0, 66.0, '巴西米纳斯吉拉斯州马拉利亚组'),
    ('Peiropemys', 72.0, 66.0, '同组'),
    ('Pricemys', 72.0, 66.0, '同组'),
    ('Pristiguana', 72.0, 66.0, '同组'),
    ('Gueragama', 125.0, 115.0, '巴西巴拉那州戈约埃雷组「翼龙坟场」'),
    ('Araripedactylus', 115.0, 110.0, '巴西塞阿拉州桑塔纳群'),
    ('Ludodactylus', 115.0, 110.0, '同群'),
    ('Barbosania', 115.0, 110.0, '同群'),
    ('Chubutemys', 118.0, 112.0, '阿根廷丘布特省塞罗巴尔西诺组'),
    # 智利 / 乌拉圭 / 哥伦比亚 / 玻利维亚
    ('Yeutherium', 74.0, 72.0, '智利多罗特亚组（坎潘阶）'),
    ('Udelartitan', 90.0, 85.0, '乌拉圭派桑杜省吉琼组'),
    ('Mesetasaurus', 86.0, 72.0, '同组'),
    ('Padillasaurus', 130.0, 125.0, '哥伦比亚博亚卡省帕哈组'),
    ('Noterpeton', 72.0, 68.0, '玻利维亚埃尔莫利诺组 Pajcha Pata 产地'),
    ('Saltenia', 70.0, 66.0, '阿根廷萨尔塔省莱乔组'),
    ('Argentodites', 73.0, 66.0, '阿根廷丘布特省拉科洛尼亚组'),
    ('Elbretornis', 70.0, 66.0, '阿根廷萨尔塔省莱乔组 El Brete 产地'),
    # 阿根廷三叠系
    ('Powellvenator', 227.0, 213.0, '阿根廷拉里奥哈省洛斯彩色组'),
    ('Coloradisuchus', 227.0, 213.0, '同组'),
    ('Hemiprotosuchus', 227.0, 213.0, '同组'),
    ('Pseudhesperosuchus', 227.0, 213.0, '同组'),
    ('Neoaetosauroides', 227.0, 213.0, '同组'),
    ('Olkasuchus', 227.0, 213.0, '同组'),
    ('Chaliminia', 227.0, 213.0, '同组'),
    ('Tessellatia', 227.0, 213.0, '同组'),
    ('Palaeochersis', 227.0, 213.0, '同组'),
    ('Trialestes', 231.0, 227.0, '阿根廷圣胡安省伊斯基瓜拉斯托组'),
    ('Aetosauroides', 231.0, 227.0, '同组'),
    ('Ignotosaurus', 231.0, 227.0, '同组'),
    ('Incertovenator', 231.0, 227.0, '同组'),
    ('Diegocanis', 231.0, 227.0, '同组'),
    ('Ecteninion', 231.0, 227.0, '同组'),
    ('Pseudochampsa', 231.0, 227.0, '同组'),
    ('Luperosuchus', 236.0, 233.0, '阿根廷拉里奥哈省查尼亚雷斯组'),
    ('Tarjadia', 236.0, 233.0, '同组'),
    # 巴西圣玛丽亚组
    ('Therioherpeton', 233.0, 228.0, '巴西圣玛丽亚组'),
    ('Aleodon', 233.0, 228.0, '同组'),
    ('Candelariodon', 233.0, 228.0, '同组'),
    # 卡尼亚东阿斯法托组（托阿尔期）
    ('Melkamter', 179.0, 178.0, '阿根廷丘布特省卡尼亚东阿斯法托组'),
    ('Sphenocondor', 179.0, 178.0, '同组'),
    ('Asfaltomylos', 179.0, 178.0, '同组'),
    # 非南美
    ('Aardonyx', 199.0, 190.0, '南非自由州埃利奥特组'),
    ('Antetonitrus', 215.0, 201.0, '南非卡鲁盆地下埃利奥特组'),
    ('Chindesaurus', 221.0, 210.0, '美国亚利桑那州钦利组'),
    ('Emausaurus', 183.0, 180.0, '德国梅克伦堡早侏罗世'),
    ('Kayentavenator', 196.0, 183.0, '美国亚利桑那州卡岩塔组'),
    ('Segisaurus', 196.0, 183.0, '同组'),
    ('Euskelosaurus', 221.0, 201.0, '南非与莱索托上三叠统'),
    ('Blikanasaurus', 221.0, 210.0, '南非开普省下埃利奥特组'),
    ('Camelotia', 209.0, 201.0, '英国萨默塞特郡与南威尔士上三叠统'),
]

# ── 4. 生态位标签 ─────────────────────────────────────────────
ECON = {
    'Melkamter': {'volant'}, 'Araripedactylus': {'volant'},
    'Ludodactylus': {'volant'}, 'Barbosania': {'volant'},
    'Argentinadraco': {'volant'}, 'Elbretornis': {'volant', 'arboreal'},
    'Avitabatrachus': {'aquatic'}, 'Noterpeton': {'aquatic'},
    'Saltenia': {'aquatic'},
    'Peiropemys': {'aquatic'}, 'Pricemys': {'aquatic'},
    'Chubutemys': {'aquatic'}, 'Palaeochersis': {'aquatic'},
    'Pseudochampsa': {'aquatic'},
    'Gueragama': {'arboreal'}, 'Pristiguana': {'arboreal'},
    'Argentodites': {'burrow', 'nocturnal'}, 'Asfaltomylos': {'burrow', 'nocturnal'},
    'Yeutherium': {'burrow'}, 'Sphenocondor': {'burrow'},
    'Tijubina': {'arboreal'},
}


def main():
    src = io.open(GT_PATH, encoding='utf-8').read()

    # 4.1 补中文名
    n_zh = 0
    for name, zh in ZH_FILL.items():
        if not zh:
            continue
        pat = re.compile(r"('%s':\s+\()''" % re.escape(name))
        new, k = pat.subn(lambda m: m.group(1) + "'" + zh + "'", src)
        if k:
            src = new
            n_zh += k
    print('中文名补写', n_zh)

    # 4.2 新属性状
    exist = set(re.findall(r"^    '([^']+)':", src, re.M))
    rows = []
    for name, zh, m, g, b, c, conf, note in NEW:
        assert name not in exist, '已存在：' + name
        rows.append("    %-24s (%s, %g, '%s', %d, '%s', '%s'),  # %s"
                    % ("'%s':" % name, "'%s'" % zh, m, g, b, c, conf, note))
    block = ("\n    # ── 南美第七批：巴塔哥尼亚—巴西—乌拉圭—智利—玻利维亚（2026-11-14）──\n"
             "# 年代全部写在 range_manual.py，与生物群解绑；生物群 ma 只当地理锚点用。\n"
             + "\n".join(rows) + "\n")
    marker = "\n}\n\n# ── 科级/类群级节点"
    assert marker in src
    src = src.replace(marker, block + marker, 1)

    # 4.3 生态位
    eco_rows = "\n".join("    %-20s %s," % ("'%s':" % k, '{' + ', '.join(repr(x) for x in sorted(v)) + '}')
                         for k, v in sorted(ECON.items())
                         if "    '%s':" % k not in src.split('ECONICHE.update({')[-1])
    if eco_rows:
        anchor = "    'Cronopio':         {'nocturnal'},"
        assert anchor in src
        src = src.replace(anchor, anchor + "\n    # ── 南美第七批：飞行 / 水生 / 穴居 ──────────────────────\n" + eco_rows, 1)
    print('新增性状', len(rows), '生态位', eco_rows.count('\n') + 1)

    io.open(GT_PATH, 'w', encoding='utf-8', newline='\n').write(src)

    # 4.4 年代
    rm = io.open(RM_PATH, encoding='utf-8').read()
    have = set(re.findall(r"^    '([^']+)':\s+\(\s*[\d.]+,", rm, re.M))
    rrows = []
    for name, lo, hi, note in RANGES:
        assert name not in have, '年代已存在：' + name
        rrows.append("    %-24s (%.1f, %.1f),  # %s" % ("'%s':" % name, lo, hi, note))
    rblock = ("\n    # ── 南美第七批 ────────────────────────────────────────────\n"
              + "\n".join(rrows) + "\n")
    idx = rm.rstrip().rfind('}')
    rm = rm[:idx] + rblock + rm[idx:]
    io.open(RM_PATH, 'w', encoding='utf-8', newline='\n').write(rm)
    print('新增年代', len(rrows))


if __name__ == '__main__':
    main()
