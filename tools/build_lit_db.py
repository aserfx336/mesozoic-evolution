# -*- coding: utf-8 -*-
"""海洋与大陆块的文献库（v1）：228–66 Ma 之间，凡是能约束地图的，收进来。

为什么单独建一份：`data/evidence_v2.json` 收的是**点状**证据（一个化石点、
一处岩相），用来检验「这点落陆还是落海」。它管不了**线状/面状**的东西——
特提斯洋有多宽、大西洋什么时候打开、图尔盖海峡通不通、印度什么时候撞上
亚洲。这些恰恰是地图最容易画错、也最难自查的部分，所以另立一库。

字段约定（给 `tools/check_oceans.py` 读）：
  kind        ocean / gateway / event / kinematics / sea_level / anoxia
  ma          [from, to]，Ma，闭区间
  between     [地体A, 地体B]，通道两侧或洋盆两侧；没有就 None
  states      [[t, 'open'|'closed'|'filter'], ...]，按时间断点给状态
  width_km    [[t, km], ...] 有实测宽度的（特提斯、图尔盖）
  constrains  一句话：它约束地图的哪一层
  source      出处（作者 年, 刊 卷:页, doi）
  grade       A 正文直接给数 / B 由数据反算 / C 只有定性或存在争议

**只收能被反驳的条目。**「气候温暖」这种不收；「某处有蒸发岩」「某年洋壳
开始形成」这类可以收。模型之间的分歧原样保留（`note` 里写清），不取平均
冒充共识——v2.138 已经证明，古经度上取平均等于造假。
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'lit_ocean_v1.json')

I = []


def add(**kw):
    kw.setdefault('between', None)
    kw.setdefault('states', None)
    kw.setdefault('width_km', None)
    kw.setdefault('lonlat', None)
    kw.setdefault('grade', 'B')
    kw.setdefault('note', '')
    I.append(kw)


# ── 一、大洋 ────────────────────────────────────────────────────────
add(id='oc_panthalassa', kind='ocean', zh='泛大洋（古太平洋）',
    en='Panthalassa', ma=[228, 66], grade='A',
    constrains='环绕泛大陆的超级大洋，占表面积一半以上；它的洋中脊起伏直接决定海平面',
    source='Scotese 2021 PALEOMAP; Flament et al. 2022, EPSL 583:117507',
    note='太平洋板块约 190 Ma 在 Farallon–Phoenix–Izanagi 三联点上形成，此后泛大洋'
         '内部才有一级板块边界。我们的地图上它是背景，不画洋壳年龄。')

add(id='oc_paleotethys', kind='ocean', zh='古特提斯洋（残余）',
    en='Paleo-Tethys', ma=[228, 200], grade='B',
    constrains='228 Ma 时只剩伊朗北侧的残余海盆，晚三叠世闭合——这决定了基梅里地体'
               '在开局时**已经贴在欧亚南缘**，不是还在冈瓦纳',
    source='Zagros 综述, Earth-Sci Rev 2023, doi:10.1016/j.earscirev.2023.104502',
    note='这一条直接推翻我们旧块表：伊朗从 −28°N 一路漂到 +38°N，等于把'
         '二叠—三叠纪的古特提斯闭合重演了一遍。')

add(id='oc_neotethys', kind='ocean', zh='新特提斯洋', en='Neo-Tethys',
    ma=[228, 66], grade='A',
    constrains='劳亚与冈瓦纳之间的东西向大洋；宽度、闭合时间决定印度—亚洲碰撞与'
               '特提斯海道（Tethyan gateway）何时消失',
    source='Jiao et al. 2025, JGR Solid Earth, doi:10.1029/2024JB031095；'
           'Middle Jurassic TH, doi:10.1029/2023JB026659',
    width_km=[[174, 3500], [144, 6600], [137, 7000], [120, 7000], [100, 5000], [66, 2500]],
    note='174 Ma 3 500±1 000 km，137 Ma 最大 7 000±1 000 km（平均扩张 10.4 cm/yr），'
         '144–142 Ma 6 600 km。66 Ma 的 2 500 km 是按碰撞时限反推（50 Ma 闭合、'
         '20 cm/yr），属 B 级。')

add(id='oc_mesotethys', kind='ocean', zh='中特提斯（班公—怒江）', en='Meso-Tethys',
    ma=[228, 125], grade='B',
    constrains='拉萨与羌塘之间的洋盆，晚侏罗—早白垩闭合；它决定青藏内部有几条缝合带',
    source='Kapp & DeCelles 2019, GSA Bull; Zhu et al. 2021, Annu Rev',
    note='我们的 17 个地体里没有拉萨与羌塘，这一层目前**画不出来**；'
         'cimm 的 afgh 块兼作藏北，属近似。')

add(id='oc_central_atlantic', kind='ocean', zh='中央大西洋', en='Central Atlantic',
    ma=[190, 66], grade='A',
    constrains='北美与西北非之间；它的打开把泛大陆切成劳亚与冈瓦纳，并让'
               'Hispanic Corridor 成立',
    source='Labails et al. 2010, EPSL 297:355, doi:10.1016/j.epsl.2010.06.030；'
           'Marzoli et al. 2018',
    states=[[228, 'closed'], [201, 'closed'], [190, 'open']],
    note='CAMP 201 Ma 喷发，190 Ma（晚辛涅缪尔期）开始洋壳，最初 20 Myr 只有 0.8 cm/yr，'
         '170 Ma 跳到 1.7 cm/yr。')

add(id='oc_south_atlantic', kind='ocean', zh='南大西洋', en='South Atlantic',
    ma=[140, 66], grade='A',
    constrains='南美与非洲之间；打开时间决定鳄类、鱼类与哺乳类能否跨越大西洋',
    source='Heine, Zoethout & Müller 2013, Solid Earth 4:215, doi:10.5194/se-4-215-2013',
    states=[[228, 'closed'], [140, 'closed'], [120, 'filter'], [103, 'open']],
    note='140 Ma 开始东西向伸展，120.6 Ma 起穿时破裂（北段 Sergipe–Alagoas 最先），'
         'Santos–Benguela 113 Ma，赤道段 103 Ma；83 Ma 才完全张开。')

add(id='oc_indian', kind='ocean', zh='印度洋', en='Indian Ocean',
    ma=[167, 66], grade='A',
    constrains='东冈瓦纳解体后形成的洋盆；决定印度—马达加斯加—塞舌尔—澳洲的分离次序',
    source='Storey 1995; Besse & Courtillot 1988; Gibbons et al. 2013',
    states=[[228, 'closed'], [167, 'filter'], [132, 'open']],
    note='167 Ma 索马里盆地沿 Davie 断裂带张开；132 Ma 东冈瓦纳开始解体；'
         '88 Ma 印度—马达加斯加分开；65 Ma 塞舌尔—印度分开。')

add(id='oc_boreal', kind='ocean', zh='北方海（北极）', en='Boreal Sea',
    ma=[195, 66], grade='B',
    constrains='北极海域；美亚盆地两期张开，决定北方海道与黑页岩相分布',
    source='Grantz et al. 2011, GSL; GEUS aeromagnetic 2020',
    states=[[228, 'closed'], [195, 'filter'], [131, 'open']],
    note='美亚盆地 phase 1 约 195–160 Ma，phase 2 131–127.5 Ma 出现洋中脊；'
         'HALIP 127–89 Ma 把盆地面积减半。')

add(id='oc_protocaribbean', kind='ocean', zh='原加勒比海', en='Proto-Caribbean',
    ma=[160, 66], grade='B',
    constrains='连接西特提斯与东太平洋的海路；决定美洲之间的陆桥何时断开',
    source='Iturralde-Vinent 2004; Gasparini & Iturralde-Vinent 2006',
    states=[[228, 'closed'], [183, 'closed'], [160, 'open']],
    note='牛津期（~160 Ma）才有远洋生物与海生爬行动物记录，之前只是"过滤器"。')

# ── 二、通道与陆表海 ────────────────────────────────────────────────
add(id='gw_hispanic', kind='gateway', zh='西班牙走廊', en='Hispanic Corridor',
    ma=[195, 150], between=['laur_w', 'gond_w'], grade='A',
    states=[[228, 'closed'], [201, 'closed'], [195, 'filter'], [180, 'open']],
    constrains='东太平洋与西特提斯之间唯一的低纬海路；开着才有双壳类与菊石的'
               '跨洋交流',
    source='Aberhan 2001, Palaeogeogr Palaeoclimatol Palaeoecol 165:375, '
           'doi:10.1016/S0031-0182(00)00172-3',
    note='赫塘—辛涅缪尔期是屏障，普林斯巴赫—托阿尔期变成过滤器（只能过少数形态型）。')

add(id='gw_viking', kind='gateway', zh='维京走廊', en='Viking Corridor',
    ma=[195, 150], between=['laur_e', 'laur_w'], grade='B',
    states=[[228, 'closed'], [195, 'open']],
    constrains='北方海与中央大西洋之间的南北向通道，宽数百公里',
    source='Page 2014, Reference Module in Earth Systems; Scotese & Schettino 2017',
    note='早侏罗世打开，位于波罗的地盾与格陵兰之间。')

add(id='gw_turgai', kind='gateway', zh='图尔盖海峡', en='Turgai Strait',
    ma=[170, 66], between=['laur_e', 'sibe'], grade='B',
    states=[[228, 'closed'], [170, 'filter'], [130, 'open']],
    width_km=[[95, 900]],
    constrains='特提斯与北冰洋之间的南北向海道，把欧亚切成东西两半；'
               '它的开闭决定欧洲与亚洲陆生动物何时能互换',
    source='Akhmetiev et al. 2001; Tsekhovsky & Akhmetiev 2003; 俄文文献综述',
    note='起止时间文献分歧大：一说中侏罗（~167 Ma）起，一说晚侏罗；'
         '森诺曼期（95 Ma）最宽 800–1 000 km。始新世—渐新世才最终关闭（本窗口外）。')

add(id='gw_wis', kind='gateway', zh='西部内陆海道', en='Western Interior Seaway',
    ma=[120, 66], between=['wint_n', 'wint_s'], grade='A',
    states=[[228, 'closed'], [168, 'filter'], [152, 'closed'], [120, 'filter'], [100, 'open'],
            [66, 'open']],
    width_km=[[85, 1000]],
    constrains='把北美劈成 Laramidia 与 Appalachia；决定北美恐龙动物群的东西分异',
    source='Kauffman 1984; 我们的 SEAWAY 表（world_model.py）',
    note='168 Ma 的 Sundance 海是前身（只灌到怀俄明），152 Ma 退尽才有 Morrison 河泛平原，'
         '120 Ma 重新海侵，85 Ma 最宽约 1 000 km，66 Ma 退到 Fox Hills 一线。')

add(id='gw_transsahara', kind='gateway', zh='跨撒哈拉海道', en='Trans-Saharan Seaway',
    ma=[100, 66], between=['sahw', 'sahe'], grade='B',
    states=[[228, 'closed'], [100, 'filter'], [85, 'open']],
    constrains='南大西洋与特提斯之间的浅海通道；决定西非与北非的鱼类、鳄类交流',
    source='Barber 1921 起；近年同位素与地层综述',
    note='森诺曼—土伦期从尼日利亚经尼日尔到阿尔及利亚；早白垩的尼日尔—贝努埃'
         '裂谷是它的前身，两者时间接续、位置重叠。')

add(id='gw_mozambique', kind='gateway', zh='莫桑比克通道', en='Mozambique Gateway',
    ma=[159, 130], between=['gond_c', 'mada'], grade='A',
    states=[[228, 'closed'], [159, 'filter'], [130, 'open']],
    constrains='非洲与马达加斯加之间的通道；开于 159 Ma、132–130 Ma 全开',
    source='GSL Special Publications 2025, doi:10.1144/gslspecpub2025-10（通道综述）；'
           'Thiéblemont et al. 2020',
    note='阿普特—阿尔布期才有活跃的洋流。')

add(id='gw_southafrican', kind='gateway', zh='南非通道', en='South African Gateway',
    ma=[130, 114], between=['gond_c', 'anta'], grade='A',
    states=[[228, 'closed'], [130, 'filter'], [114, 'open']],
    constrains='南大西洋与印度洋之间的连接；决定环南极洋流的前身',
    source='Uenzelmann-Neben et al. 2007, 2017; GSL SP 2025 通道综述',
    note='130–120 Ma 开始，114 Ma 连通。')

add(id='gw_equat_atlantic', kind='gateway', zh='赤道大西洋通道', en='Equatorial Atlantic Gateway',
    ma=[117, 100], between=['amaz', 'guin'], grade='A',
    states=[[228, 'closed'], [120, 'closed'], [117, 'filter'], [107, 'open']],
    constrains='北、南大西洋之间的深水连接；决定大西洋经向翻转流的前身',
    source='Dummann et al. 2023; Pérez-Díaz & Eagles 2017; Heine et al. 2013',
    note='117–113 Ma 浅水连通，107 Ma 才到深海；永久深水连接要到坎潘期 84–80 Ma。')

add(id='gw_indian_australian', kind='gateway', zh='印度—澳洲通道',
    en='Indian–Australian Gateway', ma=[145, 130], between=['indi', 'aus'], grade='A',
    states=[[228, 'closed'], [145, 'filter'], [130, 'open']],
    constrains='东冈瓦纳内部第一条打通的通道，把印度洋与太平洋连起来',
    source='Müller et al. 1998; Gibbons et al. 2013; Mantilla et al. 2022',
    note='145/132–130 Ma。')

add(id='gw_tasman', kind='gateway', zh='塔斯曼通道', en='Tasman Gateway',
    ma=[96, 66], between=['aus', 'anta'], grade='A',
    states=[[228, 'closed'], [96, 'filter'], [66, 'closed']],
    constrains='澳洲与南极之间；本窗口内**尚未**打开深水通道（塔斯马尼亚陆桥到 80 Ma，'
               '深海峡要到 38 Ma）',
    source='Quilty 1994; Wilford & Brown 1994; GSL SP 2025',
    note='132 Ma 开始张裂，96 Ma 出现洋壳，但塔斯马尼亚一带直到 80 Ma 仍连着；'
         '深水通道 38 Ma。所以 66 Ma 的图不能画一条贯通海峡。')

add(id='gw_weddell', kind='gateway', zh='威德尔海', en='Weddell Sea',
    ma=[150, 66], between=['anta', 'gond_w'], grade='B',
    states=[[228, 'closed'], [150, 'filter'], [120, 'open']],
    constrains='南极半岛与南美之间；决定冈瓦纳最后一块何时分开',
    source='GSL SP 2025; Eagles & Crame',
    note='威德尔海张开后，南极半岛与南美仍以岛链相连，Drake 深水通道要到 30–40 Ma。')

# ── 三、大火成岩省与事件 ────────────────────────────────────────────
add(id='ev_camp', kind='event', zh='中央大西洋大火成岩省', en='CAMP', ma=[201, 199],
    lonlat=[-30, 25], grade='A',
    constrains='泛大陆裂解的第一枪；它的分布跨四个大洲，可用于校验 201 Ma 的拼合',
    source='Marzoli et al. 2018; Blackburn et al. 2013; Davies et al. 2017',
    note='201.6 Ma 起，60 万年内多期喷发；与三叠纪末大灭绝同期。')

add(id='ev_karoo_ferrar', kind='event', zh='卡鲁—费拉尔', en='Karoo–Ferrar', ma=[183, 180],
    lonlat=[28, -30], grade='A',
    constrains='冈瓦纳内部的第一批裂谷与火山岩；与托阿尔期缺氧同期',
    source='Encarnación et al. 1996; Pálfy & Smith 2000',
    note='南非 Karoo 与南极 Ferrar 是同一事件的两端，可用于校验 183 Ma 时两块相邻。')

add(id='ev_parana', kind='event', zh='巴拉那—埃滕德卡', en='Paraná–Etendeka', ma=[134, 133],
    lonlat=[-52, -25], grade='A',
    constrains='南大西洋打开前的岩浆事件；两端（巴西/纳米比亚）必须拼在一起',
    source='Renne et al. 1992; Heine et al. 2013',
    note='133 Ma，持续约 1 Myr，1.5×10⁶ km³。')

add(id='ev_deccan', kind='event', zh='德干暗色岩', en='Deccan Traps', ma=[67, 65],
    lonlat=[76, 19], grade='A',
    constrains='K–Pg 前后的最大陆上火山事件；其古纬度是印度位置的硬约束',
    source='Sangode et al. 2022, J Earth Syst Sci 131:178, doi:10.1007/s12040-022-01917-x; '
           'Cande & Stegman 2011, Nature 475:47',
    note='古地磁给 ~30°S（Vandamme & Courtillot 1990），但六套模型里五套把印度放在'
         '−19…−25°；这是真极移与板内倾动之争，本库按模型共识取 −21°，并保留争议。')

add(id='ev_halip', kind='event', zh='高北极大火成岩省', en='HALIP', ma=[127, 89],
    lonlat=[-100, 82], grade='B',
    constrains='北极盆地的一半面积由它铺成；决定北极当时是浅海还是深盆',
    source='Grantz et al. 2011; GEUS aeromagnetic 2020; Dockman et al. 2018',
    note='127–89 Ma 多期，Alpha–Mendeleev 脊是它的中心。')

add(id='ev_ontong_java', kind='event', zh='翁通爪哇—马尼希基—希库朗伊',
    en='Ontong Java–Manihiki–Hikurangi', ma=[123, 118], lonlat=[160, -5], grade='A',
    constrains='地球历史上最大的大火成岩省；1.9×10⁶ km²、体积 4.4×10⁷ km³',
    source='Eldholm & Coffin 2000; Kerr 2003, Treatise on Geochemistry 3:537',
    note='121 Ma 主体；它把白垩纪海平面推高（年轻洋壳），也改变泛大洋的板块边界。')

add(id='ev_kerguelen', kind='event', zh='凯尔盖朗—破碎岭', en='Kerguelen–Broken Ridge',
    ma=[118, 86], lonlat=[80, -50], grade='A',
    constrains='印度洋最大的洋底高原；它的两端（凯尔盖朗/破碎岭）被东南印度洋脊分开，'
               '可用于校验印度—南极的分离量',
    source='Eldholm & Coffin 2000; Frey et al. 2000',
    note='南凯尔盖朗 110 Ma、中凯尔盖朗/破碎岭 86 Ma，合计 2.3×10⁶ km²。')

add(id='sep_madagascar_africa', kind='event', zh='马达加斯加脱离非洲',
    en='Madagascar–Africa breakup', ma=[167, 160], lonlat=[42, -18], grade='A',
    constrains='索马里盆地与 Davie 断裂带；此后马达加斯加随非洲一起北移',
    source='Storey 1995; Reeves 2014',
    note='沿 Davie 断裂带右行转换，167 Ma 起。')

add(id='sep_india_madagascar', kind='event', zh='印度—马达加斯加分离',
    en='India–Madagascar breakup', ma=[95, 84], lonlat=[50, -18], grade='A',
    constrains='马斯克林盆地打开；印度此后独自北漂',
    source='Storey 1995; Besse & Courtillot 1988; IODP 科学计划',
    note='84–95 Ma，多数取 88 Ma；84 Ma 马斯克林盆地出现洋壳。')

add(id='sep_seychelles', kind='event', zh='塞舌尔—印度分离', en='Seychelles–India breakup',
    ma=[66, 63], lonlat=[55, 5], grade='A',
    constrains='与德干最大喷发同期；卡尔伯格脊由此开始',
    source='IODP 科学计划；Deccan 文献',
    note='65–66 Ma，裂谷跳到塞舌尔以北。')

add(id='sep_australia_antarctica', kind='event', zh='澳洲—南极分离',
    en='Australia–Antarctica breakup', ma=[132, 80], lonlat=[120, -55], grade='A',
    constrains='东南印度洋脊；132 Ma 起张裂、96 Ma 洋壳、80 Ma 塔斯马尼亚断开',
    source='Quilty 1994; Gibbons et al. 2013; GSL SP 2025',
    note='本窗口内只走到"塔斯马尼亚还连着"，不能画成完全分离。')

add(id='sep_india_australia', kind='event', zh='印度—澳洲分离',
    en='India–Australia breakup', ma=[132, 125], lonlat=[95, -20], grade='B',
    constrains='东冈瓦纳解体的第一步；此后两块各自北移',
    source='Gibbons et al. 2013; Matthews et al. 2016',
    note='132.5–96 Ma 之间穿时。')

# ── 四、运动学与位置约束 ────────────────────────────────────────────
add(id='kin_cimmeria', kind='kinematics', zh='基梅里地体在 228 Ma 已贴欧亚',
    en='Cimmerian accretion', ma=[228, 200], grade='A',
    constrains='伊朗—阿富汗—藏北在开局时的纬度应落在 15–30°N，而不是冈瓦纳的 −28°',
    source='Zagros 综述 2023; Huang et al. 2018, Earth-Sci Rev 186:8',
    note='古特提斯晚三叠世闭合，新特提斯俯冲同时开始；把基梅里写成"从冈瓦纳一路漂来"'
         '是把二叠纪的事搬到了侏罗纪。')

add(id='kin_india_flight', kind='kinematics', zh='印度快速北漂', en='India rapid northward flight',
    ma=[82, 50], grade='A',
    constrains='67–50 Ma 约 20 cm/yr，碰撞后降到 5 cm/yr；地图上必须能在 50 Ma 前后'
               '把印度送到亚洲南缘',
    source='IODP 科学计划（Indian Ocean）；Cande & Stegman 2011',
    note='82–54 Ma 为 anom 34–22 的快速扩张期。')

add(id='kin_india_asia', kind='kinematics', zh='印度—亚洲初始碰撞',
    en='India–Asia collision', ma=[55, 50], grade='A',
    constrains='新特提斯在 50 Ma 前后闭合；66 Ma 时印度北缘到拉萨的距离必须 ≤ 3 000 km',
    source='Bouilhol et al. 2013, EPSL 366:163; Hu et al. 2016',
    note='先撞 Kohistan–Ladakh 弧（~50 Ma），再撞拉萨。')

add(id='kin_zagros', kind='kinematics', zh='扎格罗斯闭合的穿时性',
    en='Zagros closure diachroneity', ma=[66, 20], grade='A',
    constrains='西特提斯（阿拉伯—伊朗之间）在 66 Ma 仍**没有**闭合，'
               '要到始新世—渐新世（北段）与中新世（南段）',
    source='Zagros 综述 2023, Earth-Sci Rev',
    note='所以 66 Ma 的图在伊朗—阿拉伯之间应保留一条海道，不能画成陆桥。')

add(id='kin_neotethys_width', kind='kinematics', zh='新特提斯宽度序列',
    en='Neo-Tethys width', ma=[174, 66], grade='A',
    constrains='174 Ma 3 500 km、137 Ma 7 000 km、66 Ma 约 2 500 km；'
               '用来卡印度—拉萨之间的距离',
    source='doi:10.1029/2023JB026659；doi:10.1029/2024JB031095',
    width_km=[[174, 3500], [144, 6600], [137, 7000], [120, 7000], [100, 5000], [66, 2500]])

add(id='kin_iran_lat66', kind='kinematics', zh='伊朗 66 Ma 在 25–31°N',
    en='Iran paleolatitude at 66 Ma', ma=[66, 66], lonlat=[54, 32], grade='B',
    constrains='六套模型里五套给 24.3–31.0°N（PALEOMAP 给 0.5°N，是离群值）',
    source='本库自算：data/model_compare.json；Matthews 2016 / Merdith 2021 / Müller 2019')
I[-1]['states'] = None

add(id='kin_india_lat66', kind='kinematics', zh='印度 66 Ma 在 −19…−25°',
    en='India paleolatitude at 66 Ma', ma=[66, 66], lonlat=[78, 22], grade='B',
    constrains='六套模型五套给 −18.8…−24.7°；我们旧表 −29.6°，偏南 5–10°',
    source='data/model_compare.json；Sangode et al. 2022')

add(id='kin_antarctica_lat66', kind='kinematics', zh='南极 66 Ma 接近极点',
    en='Antarctica near pole at 66 Ma', ma=[66, 66], lonlat=[0, -80], grade='B',
    constrains='东南极在 66 Ma 应位于 −75° 以南；太靠北会让南极变成温带',
    source='data/model_compare.json')

# ── 五、海平面与缺氧事件 ────────────────────────────────────────────
add(id='sl_turonian', kind='sea_level', zh='土伦期海平面最高点', en='Turonian highstand',
    ma=[94, 89], grade='A',
    constrains='中生代—新生代最高海平面，比今天高 240–250 m；陆表海面积最大',
    source='Haq 2014, Global Planet Change 113:44; MacLeod 2005',
    note='这也是我们把 94.5–93.5 设成慢放段的原因之一。')

add(id='sl_aptian', kind='sea_level', zh='阿普特—阿尔布期高海平面',
    en='Aptian–Albian highstand', ma=[125, 100], grade='A',
    constrains='比今天高 160–170 m；北美与欧洲的陆表海第一次大扩张',
    source='Haq 2014; Flament et al. 2022')

add(id='sl_hauterivian', kind='sea_level', zh='欧特里夫期低点', en='Hauterivian lowstand',
    ma=[133, 130], grade='A',
    constrains='白垩纪最低点，仍比今天高约 75 m',
    source='Haq 2014')

add(id='anox_oae1a', kind='anoxia', zh='OAE1a（塞利事件）', en='OAE1a', ma=[121, 120],
    grade='A', constrains='全球黑色页岩与碳同位素正漂；与翁通爪哇主体同期',
    source='Jenkyns 2010; 本项目 features_v1.json 已有')

add(id='anox_oae2', kind='anoxia', zh='OAE2（博纳雷利事件）', en='OAE2', ma=[94.5, 93.5],
    grade='A', constrains='森诺曼—土伦界线，全球缺氧；时间预算里最慢的一段之一',
    source='Jenkyns 2010; 本项目 features_v1.json 已有')


# ── 六、补充：洋底高原、增生与海平面细节 ────────────────────────────
add(id='plat_caribbean', kind='event', zh='加勒比—哥伦比亚洋底高原',
    en='Caribbean–Colombian Plateau', ma=[95, 88], lonlat=[-75, 5], grade='A',
    constrains='加勒比板块的基底；它的形成把原加勒比海的深度与连通性改了一遍',
    source='Eldholm & Coffin 2000; Kerr 2003, Treatise 3:537',
    note='1.1×10⁶ km²、厚 8–20 km；88 Ma 主体。')

add(id='plat_shatsky', kind='event', zh='沙茨基海隆', en='Shatsky Rise',
    ma=[147, 140], lonlat=[158, 32], grade='A',
    constrains='泛大洋西部的最大洋底高原；它的年龄序列可用于校验太平洋板块的绝对运动',
    source='Eldholm & Coffin 2000; Sager et al. 2016',
    note='0.2×10⁶ km²、厚 10–28 km；147 Ma 起。')

add(id='plat_hess', kind='event', zh='赫斯海隆', en='Hess Rise', ma=[110, 99],
    lonlat=[-170, 35], grade='B',
    constrains='泛大洋中部的洋底高原；与沙茨基一起约束太平洋板块 100 Ma 前的运动',
    source='Eldholm & Coffin 2000',
    note='0.8×10⁶ km²、厚 >15 km；99 Ma。')

add(id='sep_sibumasu_indochina', kind='event', zh='西缅—印支碰撞（古特提斯闭合）',
    en='Sibumasu–Indochina collision', ma=[235, 225], lonlat=[100, 15], grade='B',
    constrains='228 Ma 时西缅（Sibumasu）已与印支拼上；开局地图里两块之间不该有洋',
    source='Metcalfe 2013, J Asian Earth Sci; 本项目 features_v1 的构造注记',
    note='古特提斯在东南亚的分支晚三叠世闭合；此后才是中特提斯（班公—怒江）。')

add(id='kin_lhasa_qiangtang', kind='kinematics', zh='拉萨—羌塘碰撞（班公—怒江闭合）',
    en='Lhasa–Qiangtang collision', ma=[145, 125], grade='B',
    constrains='中特提斯闭合；拉萨此后贴在羌塘南缘，新特提斯才开始在更南边张开',
    source='Kapp & DeCelles 2019; Zhu et al. 2021',
    note='我们的 17 个地体里没有拉萨/羌塘，这一层只能靠 afgh 近似。')

add(id='kin_wrangellia', kind='kinematics', zh='兰格尔地体增生北美',
    en='Wrangellia accretion', ma=[150, 100], lonlat=[-135, 50], grade='B',
    constrains='北美西缘在晚侏罗—早白垩增生；它让北美西岸从被动缘变成活动缘',
    source='Colpron & Nelson 2011; 本项目未建模，只记录',
    note='我们的北美岸线来自 PALEOMAP，不含这些地体，所以西岸形状在这一段偏平滑。')

add(id='sl_kpg', kind='sea_level', zh='K–Pg 海平面骤降', en='K–Pg sea-level fall',
    ma=[66.3, 65.5], grade='A',
    constrains='几万年内降 50–100 m，是白垩纪末陆表海退却的直接原因',
    source='MacLeod 2005; Haq 2014',
    note='时间预算里 66.3–66 这一段慢放到 1.2 kyr/s，正是为了让它看得见。')


def main():
    ids = [x['id'] for x in I]
    assert len(ids) == len(set(ids)), '有重复 id'
    for x in I:
        assert x['ma'][0] >= x['ma'][1], x['id']
        # 允许跨出窗口：德干 67–65、扎格罗斯闭合延续到 20 Ma。
        assert x['ma'][0] <= 235 and x['ma'][1] >= 15, x['id']
    kinds = {}
    for x in I:
        kinds[x['kind']] = kinds.get(x['kind'], 0) + 1
    data = {'_doc': '223–66 Ma 海洋/通道/事件文献库。字段说明见 tools/build_lit_db.py。'
                    '仅收可被反驳的条目；模型分歧留在 note 里。',
            'count': len(I), 'kinds': kinds, 'items': I}
    json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('条目 %d：%s' % (len(I), kinds))
    print('→ %s（%.0f KB）' % (OUT, os.path.getsize(OUT) / 1024.0))


if __name__ == '__main__':
    main()
