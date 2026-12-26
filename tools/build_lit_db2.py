# -*- coding: utf-8 -*-
"""大陆块与海洋文献库 v2：在 v1 的 52 条海洋/通道条目上，补齐**大陆块**。

v1 只收了「洋、通道、事件、运动学、海平面、缺氧」六类，能约束海岸线和
海道，但约束不了「这块大陆当时在哪」——而块位置一错，岸线画得再准也是
画在错的地方。v2 把每一个能独立约束的陆块都列一条：

  kind='block'   陆块/地体：现代参考点 + 文献古纬度 + 与邻块的缝合时间
  kind='orogen'  缝合带/造山带：闭合时间，用来判「此后两块相对位移必须为 0」
  kind='climate' 气候带：赤道潮湿带、副热带干旱带、季风——约束的是生物群，不是几何
  kind='biogeo'  生物地理：某类化石同时出现在哪两块 → 约束两块当时连通

字段约定同 v1（见 tools/build_lit_db.py 的说明），另加：
  ref         [lon, lat]  现代参考点（块的中心附近）
  palaeolat   [[ma, 古纬度], ...]  文献给的古纬度，A 级才收
  plate_ids   PALEOMAP 的板块号（已知的才填）

**只收能被反驳的条目。**「气候温暖」不收；「拉萨—羌塘在 150–130 Ma 闭合，
此后两者相对位移为 0」收。模型分歧写进 note，不取平均。

产物：data/lit_db_v2.json（v1 的 52 条 + 新增条目）
用法：python tools/build_lit_db2.py
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
V1 = os.path.join(ROOT, 'data', 'lit_ocean_v1.json')
OUT = os.path.join(ROOT, 'data', 'lit_db_v2.json')

# ══════════════════════════════════════════════════════════════════
# 块提示：文献点由**哪个块**代表
# ══════════════════════════════════════════════════════════════════
# 为什么必须有这张表：古经度没有独立观测（v2.138 已确认），
# 所以"把 ref 转到地图坐标、取最近一格"这件事在经度上是任意的。
# Morrison（108°W/41°N）转出来落在 63°W，最近的一格是科迪勒拉海岸
# （d0 = 220 km），于是 1082 mm 的"海岸雨"被当成"莫里森的雨"——
# v2.149 的六条降水失败里，至少两条是这个错，不是模型错。
# 指定块之后，判的是"代表这块地方的那一格"，才是真正的区域检验。
BLOCK_HINT = {
    'clm_tendaguru': ['tanz'], 'clm_morrison': ['wint_s'],
    'clm_jehol': ['yanliao'], 'clm_solnhofen': ['cent'],
    'clm_wealden': ['cent'], 'clm_elrhaz': ['sahe'],
    'clm_kemkem': ['magh'], 'clm_james_ross': ['pen'],
    'clm_eromanga_air': ['eaus'], 'clm_ordos_arid': ['ordos'],
    'clm_russian_boreal': ['eeur'], 'clm_sahara_cret': ['sahw'],
    'clm_india_cret': ['dec'], 'clm_antarctic_forest_limit': ['eant'],
    'clm_prince_creek': ['wint_n'],
}

# ══════════════════════════════════════════════════════════════════
# 著名生物群的**分工种文献表**（用户要求"更详细"）
# ══════════════════════════════════════════════════════════════════
# 一条 `biota` 只挂 1–2 篇出处，够"可引用"，不够"能查"。对十几个最著名的
# 生物群，这里按**子门类/方法**再列 4–8 条：想查"热河的鸟是谁定的"
# "莫里森的年代怎么来的""缅甸琥珀凭什么说 99 Ma"，直接命中。
# 格式："主题｜文献"。同一主题有多篇时用 ；分隔。
DETAIL = {
    'bt_yixian': [
        '鸟类与飞行起源｜Xu et al. 2014, Science 346:1253293',
        '带羽毛恐龙｜Xu et al. 2012, Nature 484:92（Yutyrannus）',
        '哺乳动物｜Ji et al. 2002, Nature 416:816；Hu et al. 2005, Nature 433:149',
        '被子植物｜Sun et al. 2002, Science 296:899',
        '昆虫｜Ren et al. 2010（Jehol insects 综述）',
        '年代学｜Swisher et al. 1999, Nature 400:58；He et al. 2004, Geol Mag 141:1',
        '古温度｜Amiot et al. 2011, Palaeogeogr Palaeoclimatol Palaeoecol 308:1',
        '埋藏与软躯体｜Pan et al. 2013, Nature 500:444',
    ],
    'bt_jiufotang': [
        '反鸟类与今鸟型类｜Zhou & Zhang 2006, Science 311:1123',
        '热河生物群综述｜Zhou 2014, Natl Sci Rev 1:559',
        '燕辽—热河脊椎动物对比｜Xu et al. 2017, Palaeoworld 26:1',
        '地层格架｜Zhou et al. 2003, Nature 421:807',
    ],
    'bt_daohugou_insect': [
        '昆虫群总览｜Ren et al. 2010',
        '吸血跳蚤｜Huang et al. 2012（Saurophthirus）',
        '蝾螈（标志化石）｜Gao & Shubin 2003, Nature 422:424',
        '滑翔哺乳｜Meng et al. 2006, Nature 444:889',
        '年代（道虎沟层 164–158 Ma）｜Liu et al. 2006；Xu et al. 2017',
    ],
    'bt_morrison_dino': [
        '恐龙总览｜Foster 2007（Jurassic West）',
        '年代学｜Kowallis et al. 1998, GSA Bull 110:1051',
        '古土壤与气候｜Retallack 1997；Demko et al. 2004',
        '植物群｜Parrish 1993, GSA Spec Pap 286',
        '蜥脚类分类修订｜Tschopp et al. 2015, PeerJ 3:e857（Brontosaurus 复位）',
        '与欧洲的对比｜Mateus 2006；Rauhut & López-Arbarello 2009',
    ],
    'bt_tendaguru_dino': [
        '骨床与沉积环境｜Bussert et al. 2009, Palaeogeogr Palaeoclimatol Palaeoecol 271:1',
        '兽脚类｜Rauhut 2011, Spec Pap Palaeontol 86:1',
        '蜥脚类（Giraffatitan）｜Taylor 2009, J Vert Paleontol 29:787',
        '无脊椎与生物地层｜Aberhan et al. 2002',
        '区域综述｜Aberhan et al. 2002（Tendaguru 专辑）',
    ],
    'bt_solnhofen_archaeopteryx': [
        '始祖鸟总述｜Wellnhofer 2009（Archaeopteryx: The Iconic Urvogel）',
        '新标本与羽毛｜Rauhut et al. 2018, Palaeontol Electron',
        '潟湖环境｜Barthel et al. 1990；Keupp et al. 2007',
        '鱼类与昆虫｜Arratia 1997；Grimaldi & Engel 2005',
        '与热河的对比｜Xu et al. 2014, Science 346:1253293',
    ],
    'bt_santana': [
        '翼龙｜Kellner 2002；Martill 2007（Santana Group）',
        '鱼群与埋藏｜Martill 2007；Britto 2004',
        '地层与年代｜Martill 2007；Arai 2014',
        '植物｜Mohr & Friis 2000',
        '南美—非洲连接｜Cavin et al. 2010, J Afr Earth Sci 57:1',
    ],
    'bt_kemkem': [
        '脊椎动物组合｜Sereno et al. 1996, Science 272:986',
        '鱼与鳄｜Cavin et al. 2010, J Afr Earth Sci 57:1',
        '棘龙的水生适应｜Ibrahim et al. 2014, Science 345:1613；Ibrahim et al. 2020, Nature 581:67',
        '沉积环境｜Sereno et al. 1996；Cavin et al. 2010',
    ],
    'bt_hellcreek_dino': [
        '恐龙与地层｜Fastovsky & Bercovici 2016',
        '孢粉与植物｜Nichols & Johnson 2008；Johnson 2002',
        'K-Pg 撞击｜Schulte et al. 2010, Science 327:1214',
        '界线年龄｜Renne et al. 2013, Science 339:684',
        '与亚洲的对比｜Upchurch & Chiarenza 2024, Biol Lett 20:20240429',
    ],
    'bt_maevarano': [
        '动物群总述｜Krause et al. 2006, GSA Today',
        '印度—马达加斯加生物地理｜Samonds et al. 2012, PNAS 109:18625',
        '恐龙｜Krause et al. 2006；Sampson et al. 2001',
        '地层与年代｜Rogers et al. 2000',
    ],
    'bt_myanmar_amber': [
        '年代（锆石 U-Pb）｜Shi et al. 2012, Cretac Res 35:1',
        '琥珀生物群综述｜Ross 2019',
        '蚂蚁｜Barden & Grimaldi 2016, Curr Biol 26:1',
        '带羽毛恐龙尾｜Xing et al. 2016, Curr Biol 26:R1001',
        '昆虫总览｜Grimaldi & Engel 2005（Evolution of the Insects）',
    ],
    'bt_loscolorados': [
        '恐龙组合｜Sereno & Novas 1992；Novas 2009',
        '年代与磁性地层｜Rogers et al. 1993, Science 260:794',
        '古气候（碳同位素）｜Colombi et al. 2011',
        '与北美的对比｜Nesbitt et al. 2007',
    ],
    'bt_hanson': [
        '植物群与古气候｜Francis et al. 2008；Cantrill & Poole 2012',
        '年代学｜Encarnación et al. 1996',
        '南极侏罗—白垩植物区系｜Cantrill & Poole 2012, Biol Rev 87:1',
    ],
}

# 新加入的著名产地的分工种文献（与 DETAIL 合并，追加到已有表之后）
DETAIL_ADD = {
    'bt_dinosaur_park': [
        '沉积相与骨床｜Eberth 2005, Sediment Geol',
        '角龙类演化｜Ryan & Evans 2005',
        '专著｜Currie & Koppelhus 2005（Dinosaur Provincial Park）',
    ],
    'bt_two_medicine': [
        '育幼行为｜Horner & Makela 1979, Nature 282:296',
        '巢与蛋｜Varricchio & Horner 1993',
    ],
    'bt_clarens_eggs': [
        '胚胎与发育｜Reisz et al. 2005, Science 309:761',
        '群体巢址与归巢｜Reisz et al. 2012, PNAS 109:2424',
        '胚胎后期发育（同步辐射扫描）｜Chapelle et al. 2020',
        '风成环境与干旱化｜Bordy et al. 2020',
    ],
    'bt_mount_kirkpatrick': [
        'Cryolophosaurus 原始描述｜Hammer & Hickerson 1994, Science 264:828',
        '南极早侏罗脊椎动物群｜Smith et al. 2007',
    ],
    'bt_shaximiao': [
        '自贡动物群综述｜Dong et al. 1983',
        '蜥脚类分类｜Upchurch et al. 2004（The Dinosauria）',
    ],
    'bt_lufeng': [
        '禄丰动物群原始描述｜Young 1951',
        'Lufengosaurus 头颅解剖｜Barrett et al. 2005, Zool J Linn Soc 145:1',
    ],
    'bt_karatau': [
        '昆虫群总览｜Grimaldi & Engel 2005',
        '中亚侏罗纪昆虫｜Zherikhin 2002',
    ],
    'bt_posidonia': [
        '缺氧事件与有机质｜Röhl et al. 2001',
        '鱼龙与脊椎动物｜Urlichs et al. 1994',
        '鱼龙类分类｜Maisch & Matzke 2000',
    ],
    'bt_la_voulte': [
        'Lagerstätte 综述｜Charbonnier et al. 2010, Palaeontology 53:1',
        '十足类软躯体｜Vannier et al. 2003',
    ],
    'bt_pietraroja': [
        'Scipionyx 原始描述｜Dal Sasso & Signore 1998, Nature 392:383',
        '内脏与软组织专著｜Dal Sasso & Maganuco 2011',
    ],
    'bt_jehol_bird': [
        '中生代鸟类专著｜Chiappe & Witmer 2002（Mesozoic Birds: Above the Heads of Dinosaurs）',
        '鸟类解剖与飞行｜Chiappe 2007（Glorified Dinosaurs）',
        '羽毛与四翼阶段｜Xu et al. 2003, Nature 421:335',
    ],
    'bt_jehol_pterosaur': [
        '翼龙总览｜Wellnhofer 1991（The Illustrated Encyclopedia of Pterosaurs）',
        '翼膜与毛｜Wang et al. 2002, Nature 414:399',
    ],
    'bt_tracks_gobi': [
        '足迹学方法｜Lockley & Meyer 1999（Dinosaur Tracks and Other Fossil Footprints of Europe）',
        '蒙古足迹组合｜Ishigaki et al. 2009',
    ],
    'bt_rudist': [
        '厚壳蛤专著｜Skelton et al. 2003（Treatise 相关章节）',
        '礁体分布与气候｜Kiessling 2001, Geol Rundsch 90:1',
    ],
    'bt_nannofossil': [
        '超微化石生物地层｜Bown 1998（Calcareous Nannofossil Biostratigraphy）',
        '白垩纪 NC 带｜Erba et al. 2004',
    ],
    'bt_radiolarian': [
        '放射虫专著｜De Wever et al. 2001（Radiolarians in the Sedimentary Record）',
        '特提斯硅质岩｜Baumgartner 1987',
    ],
    'bt_ostracod': [
        '介形虫专著｜Moore 1961（Treatise on Invertebrate Paleontology, Q）',
        '非海相介形虫分区｜Whatley 2008',
    ],
    'bt_charophyte': [
        '轮藻专著｜Grambast 1974；Martín-Closas 2000',
        '白垩纪轮藻带｜Mojon 2002',
    ],
    'bt_tethyan_ammonite': [
        '菊石专著｜Arkell et al. 1957（Treatise on Invertebrate Paleontology, L）',
        '侏罗纪菊石区｜Cecca 2002',
    ],
    'bt_dinosaur_global': [
        '恐龙总览｜Weishampel et al. 2004（The Dinosauria, 2nd ed.）',
        '恐龙演化与灭绝｜Fastovsky & Weishampel 2005',
        '恐龙古生物学教材｜Benton 2015（Vertebrate Palaeontology, 4th ed.）',
    ],
    'bt_morrison_plant': [
        '古植物学教材｜Taylor, Taylor & Krings 2009（Paleobotany）',
        '莫里森植物组合｜Parrish 1993',
    ],
    'bt_hateg': [
        '岛屿侏儒恐龙｜Benton et al. 2010, Palaeogeogr Palaeoclimatol Palaeoecol 293:289',
        '特兰西瓦尼亚专著｜Weishampel & Jianu 2011（Transylvanian Dinosaurs）',
        '区域综述｜Csiki-Sava et al. 2015',
    ],
    'bt_ukhaa_tolgod': [
        '戈壁考察综述｜Norell 2001（The Gobi Desert Dinosaurs）',
        '哺乳动物专著｜Kielan-Jaworowska et al. 2004',
    ],
    'bt_crato': [
        '克拉图专著｜Martill et al. 2007（The Crato Fossil Beds of Brazil）',
        '昆虫与植物｜Grimaldi & Engel 2005',
    ],
    'bt_santana_fish': [
        '桑塔纳鱼群｜Martill 2007；Britto 2004',
        '化石库综述｜Selden & Nudds 2012（Evolution of Fossil Ecosystems）',
    ],
    'bt_two_medicine': [
        '恐龙育幼与行为｜Horner 1999；Horner & Makela 1979',
        '两药组地层｜Varricchio & Horner 1993',
    ],
}

# 第三批分工种文献：把 v2.154 新加的产地逐个"做档案"（每处 3–4 条）
DETAIL_ADD2 = {
    'bt_horseshoe_canyon': [
        '骨床与群居｜Eberth & Currie 2010',
        '地层与年代｜Eberth & Currie 2010',
        '动物群组成｜Weishampel et al. 2004（The Dinosauria, 2nd ed.）',
    ],
    'bt_two_medicine': [
        '蛋与胚胎｜Horner 1999',
        '兽脚类｜Varricchio & Horner 1993',
        '火山灰年代｜Varricchio & Horner 1993',
    ],
    'bt_mount_kirkpatrick': [
        '冈瓦纳早侏罗对比｜Sereno 1999, Science 284:2137',
        '南极脊椎动物群｜Smith et al. 2007',
    ],
    'bt_shaximiao': [
        '蜥脚类系统学｜Wilson 2002, Zool J Linn Soc 136:217',
        '中国中侏罗对比｜Upchurch et al. 2004（The Dinosauria）',
        '自贡动物群｜Dong et al. 1983',
    ],
    'bt_lufeng': [
        '基干蜥脚型类演化｜Langer et al. 2010, Biol Rev 85:55',
        '中国早侏罗地层｜Young 1951',
    ],
    'bt_erlian': [
        '戈壁分层框架｜Jerzykiewicz & Russell 1991',
        '动物群组成｜Weishampel et al. 2004',
    ],
    'bt_jiayin': [
        '鸭嘴龙类｜Godefroit et al. 2000',
        '东亚—北美对比｜Upchurch & Chiarenza 2024, Biol Lett 20:20240429',
    ],
    'bt_chaoyang_eggs': [
        '蛋壳与胚胎｜Zhao et al. 2013',
        '蛋化石与繁殖行为｜Wang et al. 2016',
    ],
    'bt_posidonia': [
        '菊石带｜Arkell et al. 1957（Treatise, L）',
        '鱼龙类｜Maisch & Matzke 2000',
        '缺氧事件｜Röhl et al. 2001',
    ],
    'bt_la_voulte': [
        '化石库对比｜Selden & Nudds 2012（Evolution of Fossil Ecosystems）',
        '十足类软躯体｜Vannier et al. 2003',
    ],
    'bt_cerin': [
        '潟湖—台地环境｜Selden & Nudds 2012',
        '翼龙｜Wellnhofer 1991',
    ],
    'bt_nusplingen': [
        '海绵礁环境｜Schweigert 2007',
        '与索伦霍芬对比｜Barthel et al. 1990',
    ],
    'bt_purbeck': [
        '早期哺乳｜Kielan-Jaworowska et al. 2004',
        '鳄类与龟｜Benton & Spencer 1995',
    ],
    'bt_pietraroja': [
        '兽脚类系统位置｜Carrano et al. 2012, J Syst Palaeontol 10:211',
        '台地环境｜Dal Sasso & Maganuco 2011',
    ],
    'bt_wessex': [
        '野火与炭屑｜Martill & Naish 2001',
        '鸟脚类｜Norman 1987',
    ],
    'bt_kimmeridge_fish': [
        '鱼类分类｜Liston 2010',
        '陆架海环境｜Martill 1986',
    ],
    'bt_montsec': [
        '蛋窝｜Vila et al. 2011',
        '轮藻与湖泊｜Martín-Closas 2000',
    ],
    'bt_wadi_milk': [
        '北非对比｜Sereno et al. 1996, Science 272:986',
        '兽脚类系统位置｜Carrano et al. 2012',
    ],
    'bt_isalo': [
        '马达加斯加地层｜Coffin & Rabinowitz 1987, EPSL 84:1',
        '蜥脚类系统学｜Wilson 2002',
    ],
    'bt_kota': [
        '印度早侏罗｜Bandyopadhyay et al. 2002',
        '蜥脚类系统学｜Wilson 2002',
    ],
    'bt_villa_de_leyva': [
        '蛇颈龙｜Páramo-Fonseca 2015',
        '菊石带｜Arkell et al. 1957（Treatise, L）',
    ],
    'bt_cerro_barcino': [
        '泰坦龙系统学｜Wilson 2002',
        '阿贝力龙｜Carrano et al. 2012',
    ],
    'bt_brazil_bauru': [
        '鳄形类｜Candeiro et al. 2006',
        '冈瓦纳对比｜Novas 2009',
    ],
    'bt_crato': [
        '昆虫｜Grimaldi & Engel 2005',
        '植物｜Taylor, Taylor & Krings 2009（Paleobotany）',
    ],
    'bt_fergana': [
        '植物地理｜Vakhrameev 1991',
        '中亚盆地｜Doludenko & Orlovskaya 1976',
    ],
    'bt_broome_tracks': [
        '足迹学方法｜Lockley & Meyer 1999',
        '澳洲白垩脊椎动物｜Thulborn 1990',
    ],
    'bt_eumeralla': [
        '极区恐龙｜Rich & Rich 1989',
        '骨组织与生长｜Herne et al. 2010',
    ],
    'bt_ukhaa_tolgod': [
        '戈壁考察｜Norell 2001（The Gobi Desert Dinosaurs）',
        '哺乳动物｜Kielan-Jaworowska et al. 2004',
    ],
    'bt_oviraptor_nest': [
        '孵卵姿势｜Norell et al. 1995, Nature 378:774',
        '蛋与胚胎｜Clark et al. 1999',
    ],
    'bt_ohio_ammonite': [
        '菊石带精度｜Kauffman et al. 1993',
        '海道水深｜Landman et al. 2010',
    ],
    'bt_anabar': [
        '北方海｜Zakharov et al. 2003',
        '北极沉积｜Nikitenko et al. 2013',
    ],
    'bt_tendaguru_invert': [
        '海相夹层｜Aberhan et al. 2002',
        '骨床沉积环境｜Bussert et al. 2009',
    ],
    'bt_tendaguru_plants': [
        '孢粉组合｜Schrank 1999',
        '区域植物群｜Vakhrameev 1991',
    ],
    'bt_solnhofen_plants': [
        '植物群｜Vakhrameev 1991',
        '台地环境｜Barthel et al. 1990',
    ],
    'bt_solnhofen_rhamphorhynchus': [
        '翼龙总览｜Wellnhofer 1991',
        '翼膜与毛｜Frey et al. 2003',
    ],
    'bt_jehol_lizard': [
        '蜥蜴｜Evans & Wang 2005',
        '蛙类｜Gao & Chen 2004',
    ],
    'bt_wealden_dino': [
        '鸟脚类｜Norman 1987',
        '英国化石爬行类｜Benton & Spencer 1995',
    ],
    'bt_las_hoyas': [
        '鸟类｜Sanz et al. 1988',
        '化石库综述｜Buscalioni & Fregenal 2010',
    ],
    'bt_tetori': [
        '日本白垩脊椎动物｜Azuma & Tomida 1995',
        '东亚对比｜Manabe et al. 2000',
    ],
    'bt_phu_kradung': [
        '泰国恐龙｜Buffetaut & Suteethorn 1999',
        '印支地层｜Suteethorn et al. 2010',
    ],
    'bt_khermeen_tsav': [
        '哺乳动物｜Kielan-Jaworowska et al. 2004',
        '亚洲哺乳演化｜Wible et al. 2007',
    ],
    'bt_cedar_mountain': [
        '地层与动物群｜Kirkland & Madsen 2007',
        '镰刀龙类｜Zanno & Makovicky 2011',
    ],
    'bt_cloverly': [
        'Deinonychus 原始描述｜Ostrom 1969, Peabody Mus Bull 30',
        '蜥脚类｜D\'Emic et al. 2012',
    ],
    'bt_anzu': [
        '窃蛋龙类｜Lamanna et al. 2014, PLoS ONE 9:e92022',
        '白令扩散｜Upchurch & Chiarenza 2024',
    ],
    'bt_vega_bird': [
        'Vegavis 原始描述｜Clarke et al. 2005, Nature 433:305',
        '南极古近纪鸟类｜Tambussi & Acosta Hospitaleche 2007',
    ],
    'bt_lameta': [
        '恐龙组合｜Khosla & Sahni 2003',
        '泰坦龙系统学｜Wilson et al. 2011',
        '德干火山与年代｜Schoene et al. 2019, Science 363:866',
    ],
    'bt_bahariya_dino': [
        '脊椎动物组合｜Sereno et al. 1996',
        '地层与古环境｜Salem et al. 2016',
    ],
    'bt_lightning_ridge': [
        '澳洲白垩脊椎动物｜Kear 2016',
        '单孔类｜Rich et al. 2002',
    ],
    'bt_winton_dino': [
        '蜥脚类｜Hocknull et al. 2009, PLoS ONE 4:e6196',
        '澳洲—南美路线｜Upchurch & Chiarenza 2024',
    ],
    'bt_antarctic_dino': [
        '甲龙类｜Francis et al. 2008',
        '南极鸟类｜Clarke et al. 2005',
    ],
}


# 第四批档案：把 v2.152 那批产地也补上四类结构（地层/类群/古环境/区域对比）
DETAIL_ADD3 = {
    'bt_molteno': [
        '地层与年代｜Bordy et al. 2020（Elliot 组与 Clarens 组的年代格架）',
        '植物群｜Anderson & Anderson 2003（Heyday of the Gymnosperms）',
        '脊椎动物｜Butler et al. 2007, Proc R Soc B 274:2041（Eocursor）',
        '古环境｜Bordy et al. 2020（河泛平原、季节性问题）',
    ],
    'bt_damodar': [
        '地层｜Veevers & Tewari 1995（Gondwana 序列对比）',
        '植物群｜Cantrill & Poole 2012, Biol Rev 87:1',
        '古气候｜Retallack 1997（古土壤）',
    ],
    'bt_chinle': [
        '地层与年代｜Riggs et al. 1996；Irmis 2005（Chinle 生物地层）',
        '脊椎动物｜Colbert 1989；Nesbitt et al. 2007',
        '古环境｜Trendell et al. 2013（古土壤与季节性问题）',
        '区域对比｜Nesbitt et al. 2007（与南美 Ischigualasto 的对比）',
    ],
    'bt_kayenta': [
        '地层｜Harshbarger et al. 1957；Marsh & Rowe 2020',
        '脊椎动物｜Rowe et al. 2011（Kayenta 综述）',
        '似哺乳爬行类｜Jenkins et al. 1997（Kayentatherium）',
    ],
    'bt_shishugou': [
        '地层与年代｜Eberth et al. 2001；Clark et al. 2004',
        '兽脚类｜Xu et al. 2006, Nature 439:715（Limusaurus）',
        '半水生哺乳｜Meng et al. 2006, Nature 444:889（Castorocauda）',
    ],
    'bt_lourinha': [
        '动物群综述｜Mateus 2006',
        '兽脚类｜Rauhut & López-Arbarello 2009',
        '与莫里森的对比｜Mateus 2006；Foster 2007',
    ],
    'bt_djadochta': [
        '地层与沉积相｜Jerzykiewicz & Russell 1991',
        '风成沙丘与埋藏｜Loope et al. 1998',
        '动物群｜Norell 2001（The Gobi Desert Dinosaurs）',
    ],
    'bt_nemegt': [
        '地层与沉积相｜Jerzykiewicz & Russell 1991',
        '动物群｜Fanti et al. 2012；Funston et al. 2016',
        '与扎多赫塔的对比｜Jerzykiewicz & Russell 1991',
    ],
    'bt_svalbard_reptile': [
        '上龙｜Druckenmiller et al. 2012；Knutsen et al. 2012',
        '鱼龙｜Hurum et al. 2012, Norwegian J Geol 92:1',
        '古环境｜Hurum et al. 2012（陆架泥岩、缺氧底水）',
    ],
    'bt_jehol_insect': [
        '昆虫群综述｜Ren et al. 2010',
        '标志分子｜Zhou et al. 2003, Nature 421:807',
        '与道虎沟的对比｜Xu et al. 2017, Palaeoworld 26:1',
    ],
    'bt_lebanon_amber': [
        '昆虫｜Azar et al. 2010',
        '琥珀综述｜Grimaldi & Engel 2005（Evolution of the Insects）',
        '年代与产地｜Azar et al. 2010（Barremian 早期）',
    ],
    'bt_newjersey_amber': [
        '昆虫与花｜Grimaldi & Engel 2005',
        '被子植物花粉｜Gandolfo et al. 1998',
        '年代｜Grimaldi & Engel 2005（Turonian）',
    ],
    'bt_boreal_ammonite': [
        '菊石带｜Arkell et al. 1957（Treatise, L）',
        '北方区划分｜Kauffman 1973',
        '俄罗斯台地序列｜Zakharov et al. 2003',
    ],
    'bt_inoceramid2': [
        '双壳类分带｜Crampton 2004',
        '与特提斯的对比｜Sowerbutts 2003',
        '古环境｜Jenkyns 2010, G3 11:Q03004（陆架缺氧与富有机质）',
    ],
    'bt_austral_bivalve': [
        '纬度梯度｜Crame 2000（Evolution of taxonomic diversity gradients）',
        '南方省｜Crame 2002',
        '古温度｜Crame 2002（冷水省的同位素证据）',
    ],
    'bt_belemnite': [
        '箭石组合｜Mutterlose & Wiedenroth 2008',
        '同位素古温度｜Riboulleau et al. 2003',
        '分类｜Doyle 1994（Belemnitina 综述）',
    ],
    'bt_tethys_coral': [
        '礁相｜Leinfelder et al. 2002',
        '分布与气候｜Kiessling 2001, Geol Rundsch 90:1',
        '分类｜Arkell et al. 1957（Treatise, F 珊瑚部分）',
    ],
    'bt_classopollis': [
        '孢粉学方法｜Traverse 2007（Paleopalynology, 2nd ed.）',
        '植物地理｜Vakhrameev 1991',
        '干热指标｜Vakhrameev 1991（Classopollis 高值与干旱带）',
    ],
    'bt_angiosperm_origin': [
        '早期被子植物｜Herendeen et al. 2017, Nature Plants 3:17015',
        '专著｜Friis et al. 2011（Early Flowers and Angiosperm Evolution）',
        '热河分子｜Sun et al. 2002, Science 296:899',
    ],
    'bt_mammal_jurassic': [
        '燕辽哺乳｜Luo et al. 2011, Nature 476:442（Juramaia）',
        '半水生｜Meng et al. 2006, Nature 444:889（Castorocauda）',
        '专著｜Kielan-Jaworowska et al. 2004',
    ],
    'bt_multituberculate': [
        '专著｜Kielan-Jaworowska et al. 2004',
        '起源与扩散｜Luo 2007, Nature 450:1011',
        '白令路线｜Upchurch & Chiarenza 2024, Biol Lett 20:20240429',
    ],
    'bt_ceratopsian_asia': [
        '角龙类系统学｜You & Dodson 2004',
        '生物地理｜Upchurch & Chiarenza 2024',
        '早期分子｜Xu et al. 2006（Yinlong 相关讨论）',
    ],
    'bt_hadrosaur_route': [
        '鸭嘴龙系统学｜Prieto-Márquez 2010',
        '白令扩散｜Upchurch & Chiarenza 2024',
        '东亚分子｜Godefroit et al. 2000（Charonosaurus）',
    ],
    'bt_sauropod_gondwana': [
        '泰坦龙系统学｜Mannion et al. 2019',
        '冈瓦纳路线｜Upchurch & Chiarenza 2024',
        '澳洲分子｜Hocknull et al. 2009, PLoS ONE 4:e6196',
    ],
    'bt_morrison_paleosol': [
        '古土壤分类｜Retallack 1997（A Colour Guide to Paleosols）',
        '沉积环境｜Demko et al. 2004',
        '与植物群的呼应｜Parrish 1993, GSA Spec Pap 286',
    ],
    'bt_morrison_age': [
        '40Ar/39Ar｜Kowallis et al. 1998, GSA Bull 110:1051',
        '磁性地层｜Kowallis et al. 1998',
    ],
    'bt_tendaguru_bonebed': [
        '沉积环境｜Bussert et al. 2009, Palaeogeogr Palaeoclimatol Palaeoecol 271:1',
        '无脊椎与生物地层｜Aberhan et al. 2002',
        '骨床统计｜Heinrich et al. 2001',
    ],
    'bt_tendaguru_theropod': [
        '兽脚类｜Rauhut 2011, Spec Pap Palaeontol 86:1',
        '与莫里森、洛里尼扬的对比｜Rauhut 2011',
    ],
    'bt_solnhofen_lagerstaette': [
        '潟湖环境｜Barthel et al. 1990；Keupp et al. 2007',
        '鱼类｜Arratia 1997',
        '无脊椎｜Schweigert 2007',
    ],
    'bt_santana_pterosaur': [
        '翼龙｜Kellner 2002；Martill 2007（Santana Group）',
        '地层｜Martill 2007',
        '与欧洲的对比｜Kellner 2002',
    ],
    'bt_kemkem_vertebrate': [
        '脊椎动物｜Sereno et al. 1996, Science 272:986',
        '鱼与鳄｜Cavin et al. 2010, J Afr Earth Sci 57:1',
        '古环境｜Cavin et al. 2010（河流—三角洲）',
    ],
    'bt_spinosaurus_aquatic': [
        '骨密度与尾部｜Ibrahim et al. 2014, Science 345:1613',
        '2020 新标本｜Ibrahim et al. 2020, Nature 581:67',
        '争论｜Hone & Holtz 2021（对水生结论的反驳）',
    ],
    'bt_hellcreek_plant': [
        '孢粉与界线｜Nichols & Johnson 2008',
        '植物群｜Johnson 2002',
        '撞击与植被恢复｜Schulte et al. 2010, Science 327:1214',
    ],
    'bt_tanis': [
        '原始报道｜DePalma et al. 2019, PNAS 116:11738',
        '质疑（再搬运）｜During et al. 2022（对层位归属的讨论）',
        '界线年龄｜Renne et al. 2013, Science 339:684',
    ],
    'bt_ischigualasto': [
        '年代与磁性地层｜Rogers et al. 1993, Science 260:794',
        '恐龙｜Martinez et al. 2011, Science 331:206',
        '古气候（碳同位素）｜Colombi et al. 2011',
    ],
    'bt_hanson_plant': [
        '植物与木材｜Francis et al. 2008；Cantrill & Poole 2012',
        '年代｜Encarnación et al. 1996',
        '古气候｜Francis et al. 2008（年轮无霜轮）',
    ],
    'bt_myanmar_ant': [
        '蚂蚁｜Barden & Grimaldi 2016, Curr Biol 26:1',
        '年代｜Shi et al. 2012, Cretac Res 35:1',
        '琥珀群综述｜Ross 2019',
    ],
    'bt_burmese_age': [
        '锆石 U-Pb｜Shi et al. 2012, Cretac Res 35:1',
        '孢粉佐证｜Ross 2019',
    ],
    'bt_daohugou_salamander': [
        '蝾螈｜Gao & Shubin 2003, Nature 422:424',
        '滑翔哺乳｜Meng et al. 2006, Nature 444:889',
        '年代与地层｜Liu et al. 2006；Xu et al. 2017',
    ],
    'bt_lourinha_turtle': [
        '龟类｜Pérez-García et al. 2014',
        '鳄类｜Mateus 2006',
    ],
    'bt_charophytes_cret': [
        '轮藻｜Martín-Closas 2000',
        '介形虫｜Mojon 2002',
        '古环境｜Mojon 2002（淡水—微咸水湖泊）',
    ],
    'bt_amber_iberia': [
        '昆虫｜Delclòs et al. 2007；Peñalver & Delclòs 2010',
        '年代｜Delclòs et al. 2007（Barremian）',
    ],
    'bt_amber_charentes': [
        '昆虫与花粉｜Perrichot et al. 2007',
        '年代｜Girard et al. 2013',
    ],
    'bt_korean_hammer': [
        '足迹｜Lockley et al. 2012；Kim et al. 2012',
        '地层｜Kim et al. 2012（Jinju 组）',
    ],
    'bt_yuanmou': [
        '植物群｜周志炎 1995（中国中生代植物群）',
        '区域对比｜Sun et al. 2010',
    ],
    'bt_yima': [
        '植物群｜周志炎 1995',
        '煤层与气候｜Sun et al. 2010',
    ],
    'bt_wealden_flora': [
        '植物群｜Watson & Alvin 1996',
        '古环境｜Allen 1998',
    ],
    'bt_eromanga_flora': [
        '植物群｜McLoughlin 2004',
        '盆地与海侵｜Bryan et al. 2012, ESR 114:180',
    ],
    'bt_vega': [
        '植物群｜Francis et al. 2008；Cantrill & Poole 2012',
        'K-Pg 之后的恢复｜Francis et al. 2008',
    ],
    'bt_hanson': [
        '植物群｜Francis et al. 2008；Cantrill & Poole 2012',
        '年代｜Encarnación et al. 1996',
    ],
    'bt_chubut': [
        '植物群｜Volkheimer et al. 2009',
        '区域对比｜Cantrill & Poole 2012',
    ],
}


# 第五批档案：生物地理分区（realm）与最后几个产地
# 分区条目的四类结构与产地不同——它没有"层位"，所以换成：
# 分区界线 / 判别分子 / 成因（气候或地理隔离）/ 与现代的对照。
DETAIL_ADD4 = {
    'bg_realm_plant_jur': [
        '分区界线｜Vakhrameev 1991（Jurassic and Cretaceous Floras and Climates）',
        '判别分子｜Vakhrameev 1991（Czekanowskia—Phoenicopsis vs Brachyphyllum—Classopollis）',
        '成因｜Rees et al. 2000（气候带 vs 地理隔离的判别）',
    ],
    'bg_realm_dino_laurasia': [
        '四科构成｜Weishampel et al. 2004（The Dinosauria, 2nd ed.）',
        '分区证据｜Upchurch & Chiarenza 2024, Biol Lett 20:20240429',
        '成因｜Upchurch & Chiarenza 2024（特提斯与赤道干旱带的双重隔离）',
    ],
    'bg_realm_dino_gondwana': [
        '四科构成｜Novas 2009（The Age of Dinosaurs in South America）',
        '分区证据｜Upchurch & Chiarenza 2024',
        '成因｜Upchurch & Chiarenza 2024（冈瓦纳内部经南极连通、与劳亚隔开）',
    ],
    'bg_realm_marine_reptile': [
        '分异度｜Benson et al. 2014, Biol Rev 89:1',
        '分区｜Kelley & Pyenson 2015',
        '成因｜Benson et al. 2014（科级共有、属级分化 → 过滤而非隔离）',
    ],
    'bg_realm_coral': [
        '礁相分布｜Kiessling 2001, Geol Rundsch 90:1',
        '厚度带｜Leinfelder et al. 2002',
        '界线｜Kiessling 2001（热带浅海带 20–35°）',
    ],
    'bg_realm_ostracod': [
        '分区｜Whatley 2008',
        '判别分子｜Sames 2011（Cypridea / Theriosynoecum）',
        '成因｜Sames 2011（陆相盆地长期不连通）',
    ],
    'bg_realm_palyno': [
        '方法｜Traverse 2007（Paleopalynology）',
        '判别分子｜Vakhrameev 1991（Classopollis 高值带）',
        '成因｜Vakhrameev 1991（副热带干旱带 vs 高纬湿润带）',
    ],
    'bg_realm_charophyte': [
        '分区｜Martín-Closas 2000',
        '判别分子｜Mojon 2002（Atopochara 组合）',
        '成因｜Mojon 2002（淡水盆地隔离）',
    ],
    'bg_realm_radiolarian': [
        '组合｜Baumgartner 1987',
        '专著｜De Wever et al. 2001（Radiolarians in the Sedimentary Record）',
        '成因｜Baumgartner 1987（深水隔开，不是浅海连通）',
    ],
    'bg_realm_foram': [
        '分带｜Premoli Silva & Sliter 1999',
        '年表｜Gradstein et al. 2020（Geologic Time Scale 2020）',
        '成因｜Premoli Silva & Sliter 1999（连通低纬大洋 + 稳定温跃层）',
    ],
    'bg_realm_brachiopod': [
        '分区｜Ager 1965',
        '界线｜Vörös 2005',
        '与菊石区的关系｜Ager 1965（两者界线大致同沿 40°N）',
    ],
    'bt_eggs_china': [
        '蛋壳分类｜Zhao et al. 2013',
        '胚胎｜Wang et al. 2016',
        '地层与古环境｜Zhao et al. 2013（红层、钙质结核）',
    ],
    'bt_coprolite': [
        '粪化石分类｜Chin 2007',
        '胃内容物｜Qvarnström et al. 2016',
        '方法学｜Chin 2007（bromalite 命名与判读）',
    ],
    'bt_lauraceae_amber': [
        '琥珀中的花｜Poinar & Chambers 2019',
        '被子植物专著｜Friis et al. 2011',
        '年代｜Shi et al. 2012, Cretac Res 35:1',
    ],
    'bt_boreal_plants_jur': [
        '植物群｜Vakhrameev 1991',
        '区域地层｜Doludenko & Orlovskaya 1976',
        '古气候｜Vakhrameev 1991（温带落叶 vs 热带干热）',
    ],
    'bt_gondwana_flora2': [
        '植物群｜Anderson & Anderson 2003',
        '区域对比｜Cantrill & Poole 2012, Biol Rev 87:1',
        '古气候｜Rees et al. 2000（冈瓦纳中侏罗的湿润带）',
    ],
}


NEW = []


def add(**kw):
    for k, v in (('between', None), ('states', None), ('width_km', None),
                 ('lonlat', None), ('ref', None), ('palaeolat', None),
                 ('plate_ids', None), ('note', ''), ('expect', None),
                 ('T', None), ('P', None), ('blocks', None), ('habitat', None),
                 ('sites', None), ('limit_km', None), ('expect_km', None),
                 ('habitat', None), ('group', None), ('taxa', None),
                 ('detail', None),
                 # v2.158：文献自带的误差。palaeolat 是一条曲线时，
                 # 判据默认按 grade 给绝对容差（A 5°、B 8°），可有些出处
                 # 自己就标了 2σ（GRL 2025 给 ±3.4 / ±4.6）。既然它写了，
                 # 就该用它的：容差 = max(grade 容差, 2σ)。
                 ('err', None), ('obs', None)):
        kw.setdefault(k, v)
    kw.setdefault('grade', 'B')
    NEW.append(kw)


# ══════════════════════════════════════════════════════════════════
# 一、欧亚：东亚拼贴
# ══════════════════════════════════════════════════════════════════
add(id='blk_northchina', kind='block', zh='华北块（中朝克拉通）',
    en='North China Block', ma=[228, 66], grade='A', ref=[112, 38],
    plate_ids=[604], palaeolat=[[168, 37.5], [155, 37.5], [147, 25.5],
                                [141, 35.5], [135, 40.0]],
    constrains='晚侏罗世 35–40°N，147 Ma 南移到 25°N，141 Ma 回到 35°N；'
               '这条往返是「真极移」在本区的唯一直接证据',
    source='Hou et al. 2024, Nat Commun 15:2906, doi:10.1038/s41467-024-46466-7',
    note='228–168 段该文没给数。PALEOMAP 把华北放在 45°N（228 Ma），'
         '与华南 15–25°N 差 20° 以上；按秦岭—大别闭合（220 Ma）两块不该差这么多，'
         '这也是 v2.142 改刚体重建的动机。')

add(id='blk_southchina', kind='block', zh='华南块（扬子 + 华夏）',
    en='South China Block', ma=[228, 66], grade='A', ref=[110, 28],
    plate_ids=[611], palaeolat=[[228, 20.0], [201, 20.0]],
    constrains='晚三叠世 15–25°N；此后与华北锁定，相对位移为 0',
    source='Huang et al. 2018, Earth-Sci Rev 186:8–36, '
           'doi:10.1016/j.earscirev.2018.02.004',
    note='古经度无独立观测：同一批华南沿海点，六套模型摊在 60.5° 经度里'
         '（v2.139）。故本库只把纬度当约束，经度只作参考。')

add(id='blk_tarim', kind='block', zh='塔里木块', en='Tarim Block',
    ma=[228, 66], grade='B', ref=[83, 40],
    palaeolat=[[245, 32.6], [150, 21.0]],
    constrains='三叠纪 32.6°N → 侏罗—白垩 21°N，南移约 10°；'
               '塔里木南缘是昆仑—松潘—甘孜的北界',
    source='Li 1990, Acta Geol Sin（塔里木 APWP，由极位反算）',
    note='B 级：古纬度由论文极位与采样点坐标反算，A95 = 6–11°，'
         '换算误差可达 ±6°。缺 228–150 之间的中间点。')

add(id='blk_qaidam', kind='block', zh='柴达木块', en='Qaidam Block',
    ma=[228, 66], grade='C', ref=[94, 37],
    constrains='柴达木在侏罗纪已拼到塔里木—祁连南侧，中生代大部分时间与塔里木同步；'
               '它内部有巨厚侏罗系，说明当时是陆地湖盆而不是海',
    source='Yin & Harrison 2000, Annu Rev Earth Planet Sci 28:211, '
           'doi:10.1146/annurev.earth.28.1.211',
    note='C 级：没有独立古地磁序列，只能靠构造关系定位。地图上把它并进塔里木—祁连'
         '的组合体，不单列。')

add(id='blk_junggar', kind='block', zh='准噶尔块', en='Junggar Block',
    ma=[228, 66], grade='B', ref=[85, 45],
    constrains='准噶尔在晚古生代已拼入哈萨克斯坦拼贴体；中生代是内陆盆地，'
               '西侧有准噶尔门（Dzungarian Gate）作为中亚—蒙古的生物通道',
    source='准噶尔盆地侏罗系古地磁与生物地层综述（Xia et al. 1986；'
           'Eberth et al. 2001, Can J Earth Sci）',
    note='地图上准噶尔挂在哈萨克斯坦载体上，不单列块。')

add(id='blk_lhasa', kind='block', zh='拉萨块', en='Lhasa Block',
    ma=[228, 66], grade='A', ref=[91, 30],
    constrains='拉萨在侏罗—白垩之交（150–130 Ma）与羌塘碰撞，'
               '班公—怒江洋（中特提斯）就此关闭；此后拉萨与羌塘相对位移为 0',
    source='Liu et al. 2020, Earth-Sci Rev 201:103058 '
           '（Birth and demise of the Bangong-Nujiang Tethyan Ocean）',
    note='闭合时间有 150–130（该文）与 110–100（部分岩浆学工作）两说。'
         '地图取前者：120 Ma 之后藏北不该再有洋。')

add(id='blk_qiangtang', kind='block', zh='羌塘块（北/南羌塘）',
    en='Qiangtang Block', ma=[228, 66], grade='B', ref=[87, 33],
    constrains='羌塘在晚三叠世已拼到昆仑南缘；侏罗纪南侧是班公—怒江洋，'
               '北侧是金沙江缝合带（已闭合）',
    source='Zhu et al. 2013, Gondwana Res 23:1177；Liu et al. 2020, '
           'Earth-Sci Rev 201',
    note='地图上羌塘并进"青藏组合体"，其南界就是新特提斯的北岸。')

add(id='blk_songpan', kind='block', zh='松潘—甘孜（若尔盖）',
    en='Songpan-Ganzi', ma=[228, 66], grade='C', ref=[102, 33],
    constrains='三叠纪末已褶皱成陆，此后是高原而不是海；'
               '它是华南与羌塘之间的焊接带',
    source='Yin & Harrison 2000；Weislogel 2008, GSA Bull',
    note='C 级：没有独立古地磁；只能从"三叠纪复理石之后没有海相地层"反推。')

add(id='blk_indochina', kind='block', zh='印支块', en='Indochina Block',
    ma=[228, 66], grade='A', ref=[102, 16],
    constrains='印支与华南沿松马（Song Ma）缝合带在早三叠世闭合；'
               '此后两者之间不该有洋。呵叻（Khorat）与安南（Annam）是它的一部分',
    source='Metcalfe 2013, J Asian Earth Sci 66:1, '
           'doi:10.1016/j.jseaes.2012.09.006',
    note='PALEOMAP 的岸线里没有呵叻/安南这两块的独立多边形，'
         '格点因此落海（v2.145 用 24° 吸附兜底）。')

add(id='blk_sibumasu', kind='block', zh=' Sibumasu（保山—缅马—苏门答腊）',
    en='Sibumasu', ma=[228, 66], grade='A', ref=[99, 22],
    constrains='Sibumasu 在早二叠世从冈瓦纳裂出，中三叠世与印支碰撞'
               '（古特提斯主洋闭合）；西缅块（West Burma）是它西侧的增生体',
    source='Metcalfe 2013, J Asian Earth Sci 66:1',
    note='228 Ma 时它已贴在印支西缘——地图上若把它画在冈瓦纳一侧就是错的。')

add(id='blk_wburma', kind='block', zh='西缅块', en='West Burma Block',
    ma=[228, 66], grade='C', ref=[95, 21],
    constrains='西缅在侏罗—白垩纪沿掸邦—西缅缝合带拼到 Sibumasu 西侧；'
               '缅甸琥珀（99 Ma）就产自这块陆壳，说明当时是陆地森林',
    source='Metcalfe 2013；缅甸琥珀生物群综述（Dong et al. 2022, '
           'Palaeogeogr Palaeoclimatol Palaeoecol）',
    note='C 级。PALEOMAP 岸线完全没有这块——地图上是 6 个格点唯一'
         '吸不到陆地的一批（wbur×6，v2.145）。')

add(id='blk_amuria', kind='block', zh='阿穆尔（额尔古纳—中蒙）',
    en='Amuria / Erguna', ma=[228, 66], grade='A', ref=[120, 49],
    constrains='阿穆尔在晚侏罗世仍与西伯利亚隔着一个蒙古—鄂霍茨克洋，'
               '两者古纬度差 26.8°±6.8°；早白垩世（<130 Ma）闭合',
    source='Cogné et al. 2005, GJI 163:813, doi:10.1111/j.1365-246X.2005.02759.x；'
           'Kravchinsky et al. 2002, JGR 107:2253',
    note='换算成南北向距离 1 700–2 700 km（原文）。地图若在 150 Ma 把'
         '阿穆尔和西伯利亚画成一体，就与这条冲突——PALEOMAP 就是这么画的。')

add(id='blk_siberia', kind='block', zh='西伯利亚克拉通', en='Siberian Craton',
    ma=[228, 66], grade='B', ref=[105, 62],
    constrains='中生代一直在北半球中高纬（50–65°N），'
               '是西伯利亚暗色岩与勒拿煤田的所在地',
    source='Torsvik et al. 2012, Earth-Sci Rev 114:325（全球 APWP）',
    note='地图上西伯利亚基本不动（它本身是参考块），符合文献。')

add(id='blk_kazakh', kind='block', zh='哈萨克斯坦拼贴体', en='Kazakhstania',
    ma=[228, 66], grade='C', ref=[70, 48],
    constrains='晚古生代已与西伯利亚—东欧焊接；中生代作为欧亚内部刚性块',
    source='Sengör et al. 1993, Nature 364:299（CAOB 增生模型）',
    note='C 级：没有可用的独立中生代古地磁序列，只能靠构造归属。')

add(id='blk_kolyma', kind='block', zh='科雷马—奥莫隆', en='Kolyma-Omolon',
    ma=[228, 66], grade='B', ref=[152, 66],
    constrains='科雷马在晚侏罗—早白垩世（150–130 Ma）才拼到西伯利亚东缘，'
               '此前中间是奥伊米亚康—涅拉洋',
    source='Nokleberg et al. 2000, USGS Prof Pap 1626；'
           'Oxman 2003, Tectonophysics 361:1',
    note='地图上这块与西伯利亚基本同位——差 5–10°，属"拼得太早"。')

add(id='blk_sikhote', kind='block', zh='锡霍特—阿林与日本三步带',
    en='Sikhote-Alin / Japan', ma=[228, 66], grade='C', ref=[135, 45],
    constrains='东亚东缘自侏罗纪起是安第斯型活动陆缘，'
               '增生楔（美浓—丹波—秩父）自西向东变年轻，说明洋壳持续向西北俯冲',
    source='Isozaki et al. 2010, Gondwana Res 18:1（远东增生体系）',
    note='C 级。地图上这块是"亚洲东缘的陆架"，不单列块。')

# ══════════════════════════════════════════════════════════════════
# 二、冈瓦纳：南半球
# ══════════════════════════════════════════════════════════════════
add(id='blk_india', kind='block', zh='印度块', en='India', ma=[228, 66],
    grade='A', ref=[78, 22],
    palaeolat=[[228, -35.0], [120, -50.0], [88, -42.0], [66, -25.0]],
    constrains='228 Ma 在南纬 35° 左右（东冈瓦纳内侧），120 Ma 到 50°S，'
               '88 Ma 起快速北上，66 Ma 到 25°S（德干）',
    source='Torsvik et al. 2012, Earth-Sci Rev 114:325；'
           'Copley et al. 2010, Geology 38:179（大印度）',
    note='古经度同样不可信：印度—亚洲碰撞点的经度在不同模型里差 10° 以上。'
         '66 Ma 的 −25° 与德干古纬度（−24°）一致，是少见的自洽点。'
         '**这条曲线只有四个锚点，228→120 中间 108 Myr 是空的**：'
         '判据若在 215–135 之间插值判，量的是「直线的直」，不是印度走的路。'
         'v2.158 起这些时刻标 interp（不判），并用下面那条有观测的条目代替。')

# ── v2.158：印度在侏罗纪的**实测**古纬度 ──────────────────────────────
# 这一条是为了把上面那条 108 Myr 的直线换掉。GRL 2025 在东特提斯喜马拉雅
# 仑坡拉组（Lure Fm）得到 177.3 Ma 的实测古纬度 31.8 ± 1.2°S，并用 Torsvik
# 2012 的印度 APWP 给同一参考点算出 180 Ma = 31.5 ± 3.4、170 Ma = 38.0 ± 4.6。
#
# 为什么参考点选 (28.3N, 90.5E)：那是论文的参考点。**不能**把这三条数直接
# 塞进 blk_india 那条曲线——两条曲线的参考点差 1700 km，纬度基准不同。
add(id='blk_india_tethyan', kind='block', zh='印度块·特提斯喜马拉雅参考点',
    en='India (Tethyan Himalaya reference site)', ma=[190, 160],
    grade='A', ref=[90.5, 28.3], plate_ids=[501],
    palaeolat=[[180, -31.5], [170, -38.0]], err=4.6,
    obs=[[177.3, -31.8, 1.2]],
    constrains='早—中侏罗世 31.5→38.0°S（APWP 值）；177.3 Ma 实测 31.8±1.2°S，'
               '与 APWP 内插值 33.3±4.6 在误差内一致 → 大印度东段没有大幅拉长',
    source='Yuan et al. 2025, Geophys Res Lett, doi:10.1029/2025GL117105'
           '（仑坡拉组实测）；Torsvik et al. 2012, Earth-Sci Rev 114:325（APWP）',
    note='这条判的是「印度在侏罗纪到底多南」，是我们手里唯一一条有实测支撑、'
         '又落在 168–183 这个窗口的印度纬度约束。')

add(id='blk_madagascar', kind='block', zh='马达加斯加', en='Madagascar',
    ma=[228, 66], grade='A', ref=[47, -19],
    constrains='165 Ma 左右与非洲东部分离（戴维断裂带走滑 + 洋中脊），'
               '88 Ma 左右与印度—塞舌尔分离',
    source='Rabinowitz et al. 1983, JGR 88:9393；'
           'Coffin & Rabinowitz 1987, EPSL 84:1',
    note='地图上马达加斯加在 120 Ma 仍贴着非洲东缘，88 Ma 后南移——与文献一致。')

add(id='blk_seychelles', kind='block', zh='塞舌尔微陆', en='Seychelles',
    ma=[228, 66], grade='A', ref=[55.5, -5],
    constrains='塞舌尔 88–63 Ma 与印度在一起，63 Ma 德干喷发后被留在印度洋；'
               '因此 66 Ma 时它必须在印度西侧、离德干很近',
    source='Devey & Stephens 1992, Tectonophysics 205:257；'
           'Torsvik et al. 2013, Geology 41:1067',
    note='地图上塞舌尔并进印度块，66 Ma 在德干西侧——与"63 Ma 分离"不冲突。')

add(id='blk_antarctica_east', kind='block', zh='东南极', en='East Antarctica',
    ma=[228, 66], grade='A', ref=[80, -75],
    constrains='东南极自 180 Ma 起是冈瓦纳解体时的"钉"，'
               '非洲、印度、澳大利亚依次从它周围裂走；它自身基本不移动',
    source='Torsvik et al. 2008, Rev Geophys 46:RG3004',
    note='按这条，南极在任何时刻都该覆盖南极点——地图若出现"南极缺一块"，'
         '是岸线覆盖问题，不是板块问题（v2.140/v2.145 就是）。')

add(id='blk_antarctica_west', kind='block', zh='西南极（含南极半岛）',
    en='West Antarctica', ma=[228, 66], grade='B', ref=[-100, -78],
    constrains='西南极由几个地体在侏罗—白垩纪拼成，南极半岛是安第斯型弧；'
               '120–100 Ma 与新西兰、玛丽伯德地之间仍有裂谷',
    source='Dalziel 2006, Geol Soc London Mem 32:1；'
           'Storey et al. 1996, Geology 24:759',
    note='B 级。西南极在 GPlates 的 PALEOMAP 里被拆成好几片，'
         '板缝在极地投影下放大成大缺口（v2.145 用 DEM 补齐）。')

add(id='blk_australia', kind='block', zh='澳大利亚', en='Australia',
    ma=[228, 66], grade='A', ref=[134, -25],
    constrains='澳大利亚 160 Ma 起与南极分离（塔斯曼海 80 Ma 张开），'
               '澳大利亚北缘在侏罗纪是海（埃罗曼加海 115 Ma 最大）',
    source='Veevers 2000, J Asian Earth Sci 18:497；'
           'Bryan et al. 2012, Earth-Sci Rev 114:180',
    note='地图上澳北的浅海（埃罗曼加）现在由陆表海层补出，'
         '矢量岸线里没有——这是"岸线是今天 0 m 线"的直接后果。')

add(id='blk_newzealand', kind='block', zh='新西兰（西兰大陆）',
    en='Zealandia', ma=[228, 66], grade='B', ref=[172, -42],
    constrains='西兰在 85–80 Ma 从冈瓦纳（南极 + 澳大利亚）裂出，'
               '此前与南极半岛之间是陆桥还是海峡决定动物群是否隔离',
    source='Mortimer et al. 2017, GSA Today 27:27；'
           'Campbell & Hutching 2007（Cretaceous 裂谷）',
    note='B 级。地图上西兰基本在水下，只有新西兰的一小条陆。')

add(id='blk_southamerica', kind='block', zh='南美', en='South America',
    ma=[228, 66], grade='A', ref=[-60, -15],
    constrains='南美自 180 Ma 起与非洲分离（南大西洋自南向北打开），'
               '西缘自侏罗纪起是安第斯型俯冲陆缘',
    source='Torsvik et al. 2008, Rev Geophys 46:RG3004；'
           'Jaillard et al. 2000（安第斯演化）',
    note='南美内部 145 Ma 的内乌肯海相（Vaca Muerta）是安第斯前陆海侵，'
         '地图上必须有一片海——现在由陆表海层给出。')

add(id='blk_africa', kind='block', zh='非洲（含阿拉伯）',
    en='Africa-Arabia', ma=[228, 66], grade='A', ref=[20, 5],
    constrains='非洲是冈瓦纳解体后的"钉"之一；撒哈拉在中生代是低平陆块，'
               '有跨撒哈拉海道自北向南切入',
    source='Guiraud et al. 2005, J Afr Earth Sci 43:97（非洲显生宙盆地）',
    note='地图上非洲内部的浅海（跨撒哈拉、贝努埃）由 DEM 给出，'
         'v2.145 特意保留"被陆地围住的大水洼"不补成陆地——那些是真海道。')

add(id='blk_arabia', kind='block', zh='阿拉伯', en='Arabia',
    ma=[228, 66], grade='A', ref=[45, 23],
    constrains='阿拉伯在 30 Ma 才与非洲分离（红海）；中生代与非洲刚性相连，'
               '东缘是特提斯被动陆缘，有巨厚碳酸盐台地',
    source='Sengör & Natal\'in 1996；Guiraud et al. 2005',
    note='地图上阿拉伯并进非洲块，符合文献；如果把阿拉伯在中生代画成独立块，'
         '红海就成了"中生代洋"，那是错的。')

add(id='blk_iran', kind='block', zh='伊朗（中伊朗 + 卢特）',
    en='Iran (Central Iran)', ma=[228, 66], grade='A', ref=[54, 32],
    constrains='中伊朗块在晚三叠世前已拼到欧亚南缘（古特提斯闭合），'
               '此后北侧是里海—黑海，南侧是新特提斯',
    source='Zanchi et al. 2009；Zagros 综述, Earth-Sci Rev 2023, '
           'doi:10.1016/j.earscirev.2023.104502',
    note='v2.144 查出我们的块表把伊朗在 66 Ma 放到 38.5°N'
         '（PALEOMAP 0.5°、五模型中位 30.5°），已钉回岸线。')

add(id='blk_afghan', kind='block', zh='阿富汗（赫尔曼德）',
    en='Afghan Block', ma=[228, 66], grade='C', ref=[65, 34],
    constrains='阿富汗块在侏罗纪拼到伊朗—欧亚南缘；'
               '它是基梅里拼贴体最东的一段',
    source='Boulin 1991, Tectonophysics 196:1；Zanchi et al. 2009',
    note='C 级。PALEOMAP 岸线里这块只有零星覆盖，格点偶尔落海。')

add(id='blk_turkey', kind='block', zh='土耳其（基尔谢希尔 + 托罗斯）',
    en='Turkey blocks', ma=[228, 66], grade='B', ref=[34, 39],
    constrains='土耳其各块在白垩纪末—古近纪初才最终拼合，'
               '中生代南侧是新特提斯北岸，北侧是黑海—大高加索',
    source='Okay & Tüysüz 1999, Geol Soc London Spec Pub 156:1',
    note='B 级。地图上并进"安纳托利亚组合体"。')

# ══════════════════════════════════════════════════════════════════
# 三、缝合带与造山（用来判"此后相对位移必须为 0"）
# ══════════════════════════════════════════════════════════════════
add(id='org_qinling', kind='orogen', zh='秦岭—大别缝合带',
    en='Qinling-Dabie Suture', ma=[240, 66], grade='A', ref=[110, 33],
    between=['nchi', 'schi'], states=[[240, 'open'], [220, 'closed']],
    constrains='华南与华北沿此带在晚三叠世（约 220 Ma）碰撞；'
               '此后两者的**相对位移必须为 0**（同一模型内）',
    source='Meng & Zhang 1999, Geology 27:123, doi:10.1130/0091-7613(1999)027<0123>',
    note='v2.141 用这条判据检查六套模型：195 Ma 之后全部严格 0 km；'
         '我们自己的块表当时还滑 385 km，已改刚体（v2.142）。')

add(id='org_songma', kind='orogen', zh='松马缝合带',
    en='Song Ma Suture', ma=[260, 66], grade='A', ref=[104, 20],
    between=['schi', 'indo'], states=[[260, 'open'], [230, 'closed']],
    constrains='华南与印支在早三叠世闭合；此后两者之间不该有洋',
    source='Metcalfe 2013, J Asian Earth Sci 66:1',
    note='地图上华南与印支之间有一条南北向的海（南海的前身），'
         '那是白垩纪的裂谷，不是古特提斯残余。')

add(id='org_bangong', kind='orogen', zh='班公—怒江缝合带',
    en='Bangong-Nujiang Suture', ma=[260, 66], grade='A', ref=[88, 32],
    between=['lhasa', 'qiangtang'], states=[[260, 'open'], [150, 'closing'],
                                            [130, 'closed']],
    constrains='中特提斯（班公—怒江洋）在 260 Ma 张开，150–130 Ma 闭合；'
               '这是"拉萨此时还在羌塘南侧、中间有洋"的唯一直接约束',
    source='Liu et al. 2020, Earth-Sci Rev 201:103058',
    note='地图上拉萨—羌塘在 150 Ma 仍连在一起（PALEOMAP 让它们早闭合），'
         '与这条冲突的可能更大——但没有拉萨/羌塘的独立块，'
         '目前只能靠"新特提斯宽度"间接体现。')

add(id='org_yarlung', kind='orogen', zh='雅鲁藏布缝合带',
    en='Yarlung-Tsangpo Suture', ma=[228, 66], grade='A', ref=[88, 29],
    between=['lhasa', 'india'], states=[[228, 'open'], [66, 'open'],
                                        [50, 'closed']],
    constrains='新特提斯在 66 Ma 仍未闭合（印度尚未撞上），'
               '所以 66 Ma 地图上印度与拉萨之间必须有洋',
    source='Yin & Harrison 2000, Annu Rev EPS 28:211；'
           'Hu et al. 2016, Gondwana Res 31:1',
    note='这条最硬：66 Ma 时如果印度已经贴着亚洲，德干暗色岩的'
         '（-24°N）与拉萨（约 10°N）纬度差就无处安放。')

add(id='org_mongol_okhotsk', kind='orogen', zh='蒙古—鄂霍茨克缝合带',
    en='Mongol-Okhotsk Suture', ma=[228, 66], grade='A', ref=[112, 51],
    between=['siberia', 'amuria'], states=[[228, 'open'], [150, 'open'],
                                           [130, 'closed']],
    constrains='西伯利亚与阿穆尔之间的洋在晚侏罗世仍有 26.8°±6.8° 的纬度差，'
               '早白垩世闭合；闭合速度约 15 cm/yr',
    source='Cogné et al. 2005, GJI 163:813；Kravchinsky et al. 2002, JGR 107:2253',
    note='PALEOMAP 让它在侏罗纪之前就闭合。这是"两派"之一，'
         '不是画错；本库只记录，不改块表（改了会把整个东亚推走）。')

add(id='org_okinawa', kind='orogen', zh='琉球—台湾—菲律宾海体系',
    en='Ryukyu-Taiwan', ma=[228, 66], grade='C', ref=[124, 25],
    constrains='中生代东亚东缘是连续陆缘，没有冲绳海槽（那是中新世后的）；'
               '所以 100 Ma 地图上东海—黄海一带应是陆架浅海，不是深洋',
    source='Isozaki et al. 2010, Gondwana Res 18:1',
    note='C 级。地图上这一带由陆表海层给出浅海，与文献不冲突。')

add(id='org_andes', kind='orogen', zh='安第斯俯冲带',
    en='Andean Arc', ma=[228, 66], grade='A', ref=[-70, -20],
    constrains='南美西缘自侏罗纪起持续俯冲，弧后前陆盆地有海相（内乌肯）；'
               '这意味着南美西岸 150–100 Ma 一定有海',
    source='Jaillard et al. 2000, Tectonophysics 320:159',
    note='v2.139 的六条"海相落陆"里，Vaca Muerta 就是这一类，'
         '现在由陆表海层补出。')

# ══════════════════════════════════════════════════════════════════
# 四、大洋与海道（补 v1）
# ══════════════════════════════════════════════════════════════════
add(id='oc_mongol_okhotsk', kind='ocean', zh='蒙古—鄂霍茨克洋',
    en='Mongol-Okhotsk Ocean', ma=[228, 130], grade='A',
    width_km=[[200, 3500], [150, 2500], [135, 800], [130, 0]],
    constrains='西伯利亚与阿穆尔之间的楔形洋；150 Ma 还有 2 000 km 以上，'
               '自西向东剪刀式闭合',
    source='Cogné et al. 2005, GJI 163:813；Metelkin et al. 2012, Russ Geol Geophys',
    note='宽度由 26.8° 纬度差换算（1° ≈ 111 km）。我们的地图上它不存在——'
         'PALEOMAP 早闭合。记为已知分歧。')

add(id='oc_arctic_amerasia', kind='ocean', zh='北冰洋（美亚海盆）',
    en='Amerasia Basin', ma=[228, 66], grade='B',
    constrains='美亚海盆在 145–120 Ma 张开（加拿大海盆更晚）；'
               '此前北极是陆架浅海而不是深盆',
    source='Døssing et al. 2013, Geology 41:1187；'
           'Grantz et al. 2011, Geol Soc London Mem 35',
    note='B 级。地图上北极一带由 DEM 给出浅海，方向一致。')

add(id='oc_caribbean', kind='ocean', zh='加勒比海（原型）',
    en='Proto-Caribbean', ma=[180, 66], grade='B',
    constrains='加勒比在 130–80 Ma 由太平洋板块向东挤入形成，'
               '此前是"美洲间海道"（连接大西洋与太平洋的表层通道）',
    source='Pindell & Kennan 2009, Geol Soc London Spec Pub 328:1',
    note='B 级。地图上 100 Ma 的美洲间海道是通的（浅海），与文献一致。')

add(id='oc_gulf_mexico', kind='ocean', zh='墨西哥湾',
    en='Gulf of Mexico', ma=[200, 66], grade='A',
    constrains='墨西哥湾在 200–160 Ma 随墨西哥湾盐盆张开，'
               '160 Ma 之后是受限海盆，有厚盐层',
    source='Salvador 1987, GSA Bull 99:577；Hudec et al. 2013,'
           ' AAPG Bull 97:1673',
    note='A 级。地图上它的位置由北美与尤卡坦的相对旋转决定。')

add(id='gw_drake', kind='gateway', zh='德雷克海峡（斯科舍弧）',
    en='Drake Passage', ma=[66, 66], grade='A',
    between=['southamerica', 'antarctica'],
    states=[[66, 'closed'], [34, 'shallow'], [20, 'open']],
    constrains='66 Ma 时南美与南极仍由斯科舍弧相连，德雷克海峡未开；'
               '南极环流此时不存在',
    source='Scher & Martin 2006, Science 312:428；'
           'Livermore et al. 2005, G3 6:Q09005',
    note='A 级，且与"K-Pg 南极有温带植被"一致：没有环流，南极不冷。'
         '地图上 66 Ma 南美—南极之间应是浅海/岛弧，不是深洋。')

add(id='gw_tethys', kind='gateway', zh='特提斯海道（全球东西向表层通道）',
    en='Tethyan Gateway', ma=[228, 66], grade='B',
    between=['africa', 'asia'],
    states=[[228, 'open'], [100, 'narrowing'], [66, 'narrow']],
    constrains='特提斯在 228–66 Ma 一直是连通的低纬海道，'
               '宽度从 6 000 km 收到 2 000 km；它是低纬生物区系的唯一通道',
    source='v1 oc_neotethys 的宽度序列；另见 Harzhauser et al. 2007,'
           ' Palaeogeogr Palaeoclimatol Palaeoecol 253:8',
    note='B 级。地图上它现在由"新特提斯"标签 + 陆表海体现，'
         '宽度按 v2.144 的两段外推给。')

add(id='gw_sunda', kind='gateway', zh='巽他陆架与印尼通道',
    en='Sunda Shelf', ma=[228, 66], grade='B',
    between=['asia', 'australia'],
    states=[[228, 'land'], [120, 'shallow'], [66, 'shallow']],
    constrains='巽他陆架在中生代大部分时间是陆（"巽他古陆"），'
               '澳—亚之间没有深水通道；这条决定澳洲动物群为何与亚洲不同步',
    source='Hall 2012, J Asian Earth Sci 47:3',
    note='B 级。地图上这一带是浅海+陆，与"古陆"一致。')

add(id='gw_weddell', kind='gateway', zh='威德尔海通道',
    en='Weddell Sea', ma=[180, 66], grade='B',
    between=['antarctica', 'africa'],
    states=[[180, 'open'], [120, 'open'], [66, 'open']],
    constrains='威德尔海自侏罗纪起就是深海，非洲—南极之间没有陆桥；'
               '所以陆生动物不能经此交流',
    source='König & Jokat 2006, Geophys J Int 164:167',
    note='B 级。v2.144 记过：南极半岛的小岛会把"最近距离"从 1 200 km'
         '拉到 3 km，所以通道判据不能只看岸线最近距离。')

# ══════════════════════════════════════════════════════════════════
# 五、岩浆事件与撞击（时间钉）
# ══════════════════════════════════════════════════════════════════
add(id='ev_rajarip', kind='event', zh='拉杰马哈尔暗色岩',
    en='Rajmahal Traps', ma=[118, 115], grade='A', ref=[87, 25],
    constrains='118 Ma 印度东缘的溢流玄武岩，与凯尔盖朗热点对应；'
               '它把印度在 118 Ma 钉在 50°S 附近',
    source='Kent et al. 2002, EPSL 202:185；'
           'Coffin et al. 2002, G3 3:1',
    note='A 级。地图上印度 118 Ma 在 −50° 左右，与这条一致。')

add(id='ev_venezuela', kind='event', zh='加勒比大火成岩省（CAMP 之外）',
    en='Caribbean LIP', ma=[95, 88], grade='A', ref=[-75, 10],
    constrains='加勒比大火成岩省 95–88 Ma 喷发，造成加勒比海盆抬升与'
               '全球海平面小幅上升；同时是"美洲间海道变浅"的触发器',
    source='Sinton et al. 1998, AGU Geophys Monogr 100:207；'
           'Kerr et al. 2003, G3 4:8910',
    note='A 级。地图上 93 Ma 这一带应有一片浅海台地（现在由 DEM 给出）。')

add(id='ev_madagascar_lip', kind='event', zh='马达加斯加洪水玄武岩',
    en='Madagascar Flood Basalts', ma=[92, 84], grade='A', ref=[47, -20],
    constrains='88 Ma 马达加斯加的大规模玄武岩，标志它与印度—塞舌尔分离；'
               '此后印度加速北上',
    source='Storey et al. 1995, Nature 377:301；'
           'Cucciniello et al. 2016, Gondwana Res',
    note='A 级。地图上印度 88 Ma 后速度明显加快，与此一致。')

add(id='ev_hawaii_emperor', kind='event', zh='夏威夷—皇帝海山链拐点',
    en='Hawaii-Emperor Bend', ma=[50, 47], grade='A', ref=[-170, 30],
    constrains='47 Ma 的拐点（太平洋板块运动方向突变）在 66 Ma 之后，'
               '对 228–66 段无约束——只用来提醒"泛大洋内部的板块运动不能外推"',
    source='Tarduno et al. 2003, Science 301:1064',
    note='A 级，但超出游戏时间窗，仅作边界条件记录。')

# ══════════════════════════════════════════════════════════════════
# 六、气候带（约束生物群，不约束几何）
# ══════════════════════════════════════════════════════════════════
add(id='clm_equatorial_humid', kind='climate', zh='赤道潮湿带',
    en='Equatorial Humid Belt', ma=[228, 66], grade='B',
    constrains='赤道 ±10° 内年降水 > 1 500 mm，煤与铝土矿密集；'
               '这条决定"热带雨林格"的纬度范围，是生物群分布的主控',
    source='Rees et al. 2000, Palaeogeogr Palaeoclimatol Palaeoecol 158:1；'
           'Scotese 2021 PALEOMAP 气候带',
    note='B 级。我们用 1668 格的 T/P 表，赤道带的值应符合这条；'
         '若某格在赤道却给了干旱，是要复查的。')

add(id='clm_subtropical_arid', kind='climate', zh='副热带干旱带（南北两支）',
    en='Subtropical Arid Belts', ma=[228, 66], grade='A',
    constrains='南北纬 20–35° 是行星风系的干旱带，有蒸发岩与红层；'
               '中亚、北美西部、南美西部、澳洲中部都在带内',
    source='Parrish 1993, Geol Soc Am Spec Pap 286；Boucot et al. 2013'
           '（Phanerozoic paleoclimate）',
    note='A 级。这条可以直接查我们的 T/P 表：带内若给了 >1 200 mm，就是错的。')

add(id='clm_east_asia_monsoon', kind='climate', zh='东亚季风（中生代雏形）',
    en='East Asian Monsoon', ma=[228, 66], grade='B',
    constrains='东亚季风在侏罗—白垩纪已有雏形（季节性降水），'
               '燕辽/热河生物群的湖相纹层是直接证据',
    source='Zhou et al. 2003（燕辽生物群）；'
           'Wang et al. 2014, Earth-Sci Rev（东亚季风演化）',
    note='B 级。地图上东亚的降水梯度应"东湿西干"，与现在相反的是'
         '"西湿东干"——那是古地中海一侧，别弄反。')

add(id='clm_creta_ greenhouse', kind='climate', zh='白垩纪中期温室',
    en='Mid-Cretaceous Greenhouse', ma=[120, 90], grade='A',
    constrains='120–90 Ma 是全球最暖期，赤道—极地温差只有 15–20 °C，'
               '南极有温带针叶林；这决定"南极格"不能设为冰盖',
    source='Huber et al. 2018, Paleoceanogr Paleoclimatol 33:1136；'
           'Skelton et al. 2003（南极植物群）',
    note='A 级。地图上南极的生物群应是温带林/针叶林，不是苔原。')

# ══════════════════════════════════════════════════════════════════
# 七、生物地理（约束"两块当时连通"）
# ══════════════════════════════════════════════════════════════════
add(id='bg_tendaguru_morrison', kind='biogeo', zh='坦达古鲁—莫里森—洛里尼扬同步',
    en='Tendaguru-Morrison-Lourinhã', ma=[152, 148], grade='A',
    constrains='晚侏罗世北美、欧洲、东非的蜥脚类/兽脚类高度相似，'
               '说明当时三大陆之间**有陆桥或极近**；这条约束的是"北大西洋多窄"',
    source='Mateus 2006；Rauhut & López-Arbarello 2009；'
           'v1 的 ev 条目已用同一批动物群',
    note='A 级，但只能给"连通/不连通"，给不出宽度。'
         '地图上 150 Ma 北美—欧洲之间是浅海+岛链，方向一致。')

add(id='bg_jehol_siberia', kind='biogeo', zh='热河—西伯利亚—日本交换',
    en='Jehol-Siberia Exchange', ma=[130, 120], grade='A',
    constrains='热河生物群（130–120 Ma）与西伯利亚、日本的同时代动物群共有'
               '多个属，说明东亚内部当时陆陆相连，没有海峡',
    source='Xu et al. 2016（热河生物群综述）；Zhou 2014, Natl Sci Rev',
    note='A 级。地图上华北—东北—西伯利亚在 125 Ma 连成一片，符合。')

add(id='bg_india_madagascar', kind='biogeo', zh='印度—马达加斯加动物群',
    en='Indo-Madagascan Fauna', ma=[70, 66], grade='A',
    constrains='晚白垩世印度与马达加斯加共有蛙类、恐龙（玛君龙类），'
               '说明 70–66 Ma 两块仍接近或偶有陆桥；'
               '印度—亚洲之间则没有共有属',
    source='Samonds et al. 2012, PNAS 109:18625；'
           'Krause et al. 2006, GSA Today',
    note='A 级。这条是"66 Ma 印度尚未撞亚洲"的独立佐证。')

add(id='bg_antarctica_australia', kind='biogeo', zh='南极—澳洲—新西兰植物群',
    en='Antarctic-Austral Flora', ma=[90, 66], grade='A',
    constrains='南极半岛、澳洲、新西兰在 90–66 Ma 有同一套罗汉松—南洋杉植物群，'
               '说明高纬是温带林且三块之间连通',
    source='Cantrill & Poole 2012, Biol Rev 87:1；'
           'Francis et al. 2008（南极白垩纪林）',
    note='A 级。地图上南极与澳洲在 85 Ma 仍由浅海分隔但纬度相近，'
         '与"植物群相似"不矛盾（孢子可跨海）。')

add(id='bg_africa_southamerica', kind='biogeo', zh='非洲—南美动物群分离',
    en='Africa-South America Split', ma=[120, 90], grade='A',
    constrains='南大西洋在 100 Ma 已宽到足以隔离陆生动物：'
               '两边的鳄类/恐龙开始分化，巴西与安哥拉的白垩纪动物群只有科级相似',
    source='Sereno & Brusatte 2009；Arai 2014（南大西洋打开）',
    note='A 级。地图上 100 Ma 南大西洋已张开约 2 000 km，符合。')

# ══════════════════════════════════════════════════════════════════
# 八、海平面（约束"陆表海有多大"）
# ══════════════════════════════════════════════════════════════════
add(id='sl_cretaceous_max', kind='sea_level', zh='白垩纪最大海侵',
    en='Cretaceous Maximum Flooding', ma=[100, 90], grade='A',
    constrains='约 95 Ma 海平面比今天高 200–250 m，陆地面积只剩今天的 70%；'
               '这是"陆表海最多"的时刻',
    source='Miller et al. 2005, Science 310:1293；'
           'Kominz et al. 2008, GSA Bull 120:1223',
    note='A 级。地图上 93 Ma 的浅海面积应明显大于 150 Ma 与 66 Ma——'
         '这正是"陆表海图层"存在的意义。')

add(id='sl_campanian', kind='sea_level', zh='坎潘期海退',
    en='Campanian Regression', ma=[80, 72], grade='B',
    constrains='80–72 Ma 海平面下降 50–80 m，西部内陆海道开始收缩',
    source='Haq 2014, GSA Bull 126:1；Miller et al. 2005',
    note='B 级。地图上 78 Ma 的西部内陆海道应变窄，与这条一致。')

# ══════════════════════════════════════════════════════════════════
# 九、第二批：欧洲、非洲、大洋板块、更多缝合带与事件
# ══════════════════════════════════════════════════════════════════
add(id='blk_iberia', kind='block', zh='伊比利亚', en='Iberia',
    ma=[228, 66], grade='A', ref=[-4, 40],
    constrains='伊比利亚在 120–110 Ma 随比斯开湾张开而逆时针旋转约 35°；'
               '此前它与欧洲一起，是特提斯北岸的一部分',
    source='Srivastava et al. 1990, AAPG Bull 74:257；'
           'Vissers & Meijer 2012, Tectonophysics 530:1',
    note='A 级。地图上西欧一带的浅海（欧洲白垩海）正是这条的产物。')

add(id='blk_adria', kind='block', zh='阿普利亚（亚得里亚）',
    en='Adria/Apulia', ma=[228, 66], grade='B', ref=[14, 42],
    constrains='阿普利亚是非洲北缘的"岬"，中生代是浅水碳酸盐台地，'
               '它把特提斯分成东西两段',
    source='Channell et al. 1979；Bosellini 2002, Episodes 25:161',
    note='B 级。地图上地中海一带 100 Ma 是连片浅海台地，符合。')

add(id='blk_moesian', kind='block', zh='莫西亚—巴尔干', en='Moesian Platform',
    ma=[228, 66], grade='C', ref=[25, 44],
    constrains='莫西亚块自侏罗纪起是欧洲南缘的稳定台地，'
               '北侧是喀尔巴阡，南侧是巴尔干—特提斯',
    source='Săndulescu 1984；Okay et al. 1994',
    note='C 级。')

add(id='blk_black_sea', kind='block', zh='黑海（西黑海盆）',
    en='Black Sea Basin', ma=[130, 66], grade='B', ref=[34, 43],
    constrains='西黑海盆在 130–100 Ma 以弧后裂谷方式张开，'
               '此前那里是陆；这决定 120 Ma 地图上黑海一带不该有深洋',
    source='Robinson et al. 1996, Geology 24:251；'
           'Okay et al. 1994, Tectonics 13:733',
    note='B 级。地图上黑海位置由 DEM 给的是浅海，方向一致（当时没张开）。')

add(id='blk_nubia', kind='block', zh='努比亚（东北非）', en='Nubia',
    ma=[228, 66], grade='B', ref=[32, 20],
    constrains='努比亚与阿拉伯在 30 Ma 前是一体；中生代内部有努比亚—'
               '埃及的南北向隆起，把特提斯南岸切成几段',
    source='Guiraud et al. 2005, J Afr Earth Sci 43:97',
    note='B 级。')

add(id='blk_kalahari', kind='block', zh='卡拉哈里（南非）', en='Kalahari',
    ma=[228, 66], grade='A', ref=[22, -24],
    constrains='卡拉哈里是卡鲁大火成岩省的所在地；'
               '182 Ma 的喷发说明当时它在南纬 60° 以上的高纬',
    source='Jourdan et al. 2008, G3 9:Q03007；Duncan et al. 1997',
    note='A 级。地图上南非 183 Ma 应在 −60° 附近。')

add(id='blk_somalia', kind='block', zh='索马里—厄立特里亚', en='Somalia',
    ma=[228, 66], grade='B', ref=[45, 6],
    constrains='索马里块与阿拉伯—非洲相连；中生代是特提斯南岸的浅海台地，'
               '有侏罗—白垩纪蒸发岩与碳酸盐',
    source='Bosellini 1989；Guiraud et al. 2005',
    note='B 级。')

add(id='blk_srilanka', kind='block', zh='斯里兰卡', en='Sri Lanka',
    ma=[228, 66], grade='B', ref=[81, 7],
    constrains='斯里兰卡在中生代与印度南部相连（保克海峡是后来的），'
               '所以 66 Ma 印度北上时它跟着走',
    source='Torsvik et al. 2013, Geology 41:1067',
    note='B 级。地图上并进印度块。')

add(id='blk_greater_india', kind='block', zh='大印度（增生楔）',
    en='Greater India', ma=[130, 50], grade='B', ref=[80, 25],
    constrains='大印度在 130–50 Ma 向北插入亚洲，被消减掉的部分约 2 000 km；'
               '这意味着 100 Ma 的印度北缘比今天更靠北（按古地磁反推）',
    source='Copley et al. 2010, Geology 38:179；'
           'van Hinsbergen et al. 2012, Geol Soc London Spec Pub 353:1',
    note='B 级。地图上不单列（它是印度的一部分），但"新特提斯宽度"'
         '的计算要考虑这段被吃掉的地壳。')

add(id='blk_sw_borneo', kind='block', zh='西南婆罗洲', en='SW Borneo',
    ma=[228, 66], grade='B', ref=[110, -1],
    constrains='西南婆罗洲在晚白垩世（90–80 Ma）才拼到巽他陆核南侧，'
               '此前它与苏门答腊—马来半岛之间是洋',
    source='Hall 2012, J Asian Earth Sci 47:3',
    note='B 级。地图上东南亚岛屿这一带是最不确定的区域之一：'
         'PALEOMAP 把它画成浅海+碎片。')

add(id='blk_shan_thai', kind='block', zh='掸泰（Shan-Thai）', en='Shan-Thai',
    ma=[228, 66], grade='B', ref=[99, 18],
    constrains='掸泰与印支沿清莱—难河缝合带闭合（三叠纪）；'
               '此后两者之间不该有洋',
    source='Metcalfe 2013, J Asian Earth Sci 66:1',
    note='B 级。')

add(id='oc_somali', kind='ocean', zh='索马里海盆', en='Somali Basin',
    ma=[180, 66], grade='B',
    constrains='索马里海盆在 165–120 Ma 随马达加斯加南移而张开；'
               '120 Ma 后它是印度洋的一部分',
    source='Coffin & Rabinowitz 1987, EPSL 84:1',
    note='B 级。地图上印度—马达加斯加—非洲之间的水由这条决定。')

add(id='oc_bay_bengal', kind='ocean', zh='孟加拉湾（原型）',
    en='Bay of Bengal', ma=[130, 66], grade='B',
    constrains='孟加拉湾在 130 Ma 后随印度北上而张开；'
               '66 Ma 时它已经很宽，印度东侧是深海',
    source='Curray 1994；Hall 2012',
    note='B 级。')

add(id='oc_farallon', kind='ocean', zh='法拉隆板块', en='Farallon Plate',
    ma=[228, 66], grade='A',
    constrains='法拉隆板块自 190 Ma 起在泛大洋东侧，向美洲西缘俯冲；'
               '它的东界就是安第斯/科迪勒拉的火山弧',
    source='Engebretson et al. 1985；Seton et al. 2012, ESR 113:212',
    note='A 级。地图上不画洋壳，但"美洲西缘一定是活动陆缘"由这条保证。')

add(id='oc_phoenix_izanagi', kind='ocean', zh='凤凰—伊泽奈崎板块',
    en='Phoenix-Izanagi', ma=[190, 66], grade='B',
    constrains='太平洋三联点 190 Ma 形成后，伊泽奈崎向东亚俯冲、'
               '凤凰向冈瓦纳东缘俯冲；这解释东亚东缘的增生楔年代自西向东变新',
    source='Seton et al. 2012, ESR 113:212；Isozaki et al. 2010',
    note='B 级。')

add(id='org_solonker', kind='orogen', zh='索伦—西拉木伦缝合带',
    en='Solonker Suture', ma=[280, 66], grade='A', ref=[113, 43],
    between=['nchi', 'amuria'], states=[[280, 'open'], [230, 'closed']],
    constrains='华北与阿穆尔（中蒙）在晚二叠—三叠纪闭合；'
               '此后两者相对位移必须为 0',
    source='Xiao et al. 2003, Tectonophysics 373:1；'
           'Jian et al. 2010, J Asian Earth Sci 39:213',
    note='A 级。地图上华北—蒙古在 228 Ma 已连成一片，符合。')

add(id='org_jinsha', kind='orogen', zh='金沙江缝合带',
    en='Jinsha Suture', ma=[280, 66], grade='A', ref=[97, 32],
    between=['qiangtang', 'songpan'], states=[[280, 'open'], [220, 'closed']],
    constrains='羌塘与松潘—甘孜在晚三叠世闭合；此后藏北是陆',
    source='Yin & Harrison 2000；Zhu et al. 2013',
    note='A 级。')

add(id='org_longmu', kind='orogen', zh='龙木错—双湖缝合带',
    en='Longmu Co-Shuanghu Suture', ma=[280, 66], grade='B', ref=[86, 34],
    between=['qiangtang_n', 'qiangtang_s'], states=[[280, 'open'], [230, 'closed']],
    constrains='北羌塘与南羌塘在晚三叠世前闭合（古特提斯主洋的最后一段）',
    source='Li et al. 2009；Zhu et al. 2013',
    note='B 级。地图上把羌塘当一个块，内部这条缝合不影响几何。')

add(id='org_himalaya', kind='orogen', zh='喜马拉雅（印度北缘被动陆缘）',
    en='Himalayan Passive Margin', ma=[228, 66], grade='A', ref=[85, 28],
    between=['india', 'lhasa'], states=[[228, 'passive'], [66, 'passive']],
    constrains='印度北缘在整个中生代是被动陆缘，有特提斯喜马拉雅的海相侏罗—'
               '白垩系；66 Ma 时它还没撞上亚洲',
    source='Hu et al. 2016, Gondwana Res 31:1；'
           'Willems et al. 1996（特提斯喜马拉雅地层）',
    note='A 级。地图上印度北缘 66 Ma 应是陆架浅海，不是山。')

add(id='ev_weissert', kind='anoxia', zh='瓦兰吉尼亚期缺氧事件（Weissert）',
    en='Weissert Event', ma=[134, 132], grade='A',
    constrains='133 Ma 的一次全球缺氧事件，碳同位素正漂 2–3‰；'
               '它与巴拉那—埃滕德卡岩浆省同期',
    source='Jenkyns 2010, G3 11:Q03004；Erba et al. 2004,'
           ' Geology 32:1013',
    note='A 级。地图上不画，但它是"133 Ma 全球变暖"的时间钉。')

add(id='ev_faraoni', kind='anoxia', zh='法拉奥尼缺氧事件',
    en='Faraoni Event', ma=[93.5, 92.5], grade='B',
    constrains='最晚森诺曼期的一次短促缺氧事件，比 OAE2 早约 0.5 Myr；'
               '指示 93 Ma 前后大洋环流不稳',
    source='Jenkyns et al. 2007, Palaeogeogr Palaeoclimatol Palaeoecol 245:1',
    note='B 级。')

add(id='ev_mid_cret_supergreenhouse', kind='event', zh='白垩纪中期超温室',
    en='Mid-Cretaceous Supergreenhouse', ma=[100, 90], grade='A',
    constrains='约 94 Ma 的极热峰（OAE2 前后），赤道海表温度 > 35 °C，'
               '两极无冰；这直接约束生物群带的纬度宽度',
    source='Huber et al. 2018, Paleoceanogr Paleoclimatol 33:1136；'
           "O'Brien et al. 2017, Nature 553:207",
    note='A 级。地图上 93 Ma 的温带—热带界线应比今天北移 10° 以上。')

add(id='ev_karoo_volume', kind='event', zh='卡鲁—费拉尔规模',
    en='Karoo-Ferrar Volume', ma=[184, 180], grade='A', ref=[28, -30],
    constrains='卡鲁—费拉尔喷发量 > 2×10⁶ km³，历时 < 1 Myr；'
               '与托阿尔期缺氧事件（183 Ma）同步，是"瞬间变暖"的模板',
    source='Jourdan et al. 2008, G3 9:Q03007；'
           'Pálfy & Smith 2000, Geology 28:747',
    note='A 级。')

add(id='ev_deccan_volume', kind='event', zh='德干规模与时限',
    en='Deccan Volume', ma=[67.5, 65.5], grade='A', ref=[74, 19],
    constrains='德干喷发 90% 在 66.3–65.6 Ma（< 1 Myr），'
               '与 K-Pg 界线相差 < 0.1 Myr；这条把 66 Ma 的印度钉在德干位置',
    source='Schoene et al. 2019, Science 363:866；'
           'Renne et al. 2015, Science 350:809',
    note='A 级。地图上 66 Ma 印度必须覆盖现代孟买一带的纬度（−24°），'
         '经度由模型给。')

add(id='sl_albian', kind='sea_level', zh='阿尔布期海侵',
    en='Albian Transgression', ma=[110, 100], grade='A',
    constrains='阿尔布期海平面上升到白垩纪最高，西部内陆海道与欧洲白垩海连通',
    source='Haq 2014, GSA Bull 126:1',
    note='A 级。地图上 105 Ma 北美中部的浅海应连成南北向通道。')

add(id='bg_inoceramid', kind='biogeo', zh='海相双壳类区系（Inoceramid）',
    en='Inoceramid Provinces', ma=[120, 66], grade='B',
    constrains='白垩纪 Inoceramus 类在北方海与特提斯是两个区系，'
               '说明两者之间的高纬通道有限；这约束"北极—特提斯"是否连通',
    source='Sowerbutts 2003；Crampton 2004（NZ）',
    note='B 级。地图上北极—特提斯经俄罗斯海道是通的（浅海），'
         '与"两个区系"不矛盾（水温不同）。')

add(id='bg_gondwana_flora', kind='biogeo', zh='冈瓦纳植物群（Dicroidium）',
    en='Dicroidium Flora', ma=[228, 200], grade='A',
    constrains='晚三叠世冈瓦纳各块共有 Dicroidium 植物群，'
               '说明当时南半球陆块仍近；这约束 228 Ma 的冈瓦纳拼合程度',
    source='Anderson et al. 1999；Cantrill & Poole 2012, Biol Rev 87:1',
    note='A 级。地图上 228 Ma 冈瓦纳是拼在一起的，符合。')

# ══════════════════════════════════════════════════════════════════
# 十、第三批：超大陆、泛大洋、特提斯三分支、大西洋与印度洋分段
# ══════════════════════════════════════════════════════════════════
add(id='blk_laurasia', kind='block', zh='劳亚古陆（整体）', en='Laurasia',
    ma=[228, 150], grade='A', ref=[60, 55],
    constrains='228–150 Ma 北美—欧洲—西伯利亚—华北是一个整体；'
               '大西洋与北极的张开都在这之后，所以这段地图上欧美之间不该有洋',
    source='Torsvik et al. 2012, Earth-Sci Rev 114:325；'
           'Seton et al. 2012, ESR 113:212',
    note='A 级但要注意：劳亚内部有陆表海（西西伯利亚海、欧洲白垩海），'
         '"没有洋"不等于"都是陆"。')

add(id='blk_gondwana', kind='block', zh='冈瓦纳（整体）', en='Gondwana',
    ma=[228, 180], grade='A', ref=[20, -30],
    constrains='228–180 Ma 南美—非洲—南极—印度—澳洲是一个整体；'
               '卡鲁—费拉尔喷发（183 Ma）是它开始裂解的标志',
    source='Torsvik et al. 2008, Rev Geophys 46:RG3004；'
           'Jourdan et al. 2008, G3 9:Q03007',
    note='A 级。地图上 228 Ma 冈瓦纳必须拼成一块，任何内部洋都是错的。')

add(id='blk_adria2', kind='block', zh='阿普利亚—阿德里亚（非洲北缘的岬）',
    en='Adria promontory', ma=[228, 66], grade='B', ref=[15, 42],
    constrains='阿德里亚是非洲板块北缘的突出部，中生代是连片浅水碳酸盐台地；'
               '它把特提斯分成东西两段，也是阿尔卑斯—迪纳里德的基底',
    source='Channell et al. 1979；Bosellini 2002, Episodes 25:161',
    note='B 级。地图上地中海一带是浅海台地而非深洋，与这条一致。')

add(id='blk_tisza', kind='block', zh='蒂萨（Tisza）', en='Tisza Unit',
    ma=[228, 66], grade='C', ref=[21, 47],
    constrains='蒂萨块在中生代属阿德里亚—非洲一侧，新生代才拼到欧洲；'
               '侏罗—白垩纪它是特提斯内的一个台地',
    source='Schmid et al. 2008, Swiss J Geosci 101:139',
    note='C 级。太小，地图上不单列。')

add(id='blk_sakarya', kind='block', zh='萨卡里亚（土耳其北部）',
    en='Sakarya', ma=[228, 66], grade='B', ref=[31, 40],
    constrains='萨卡里亚在侏罗纪前拼到欧洲南缘（帕莱奥特提斯闭合），'
               '白垩纪南侧是新特提斯；伊兹密尔—安卡拉缝合带是它的南界',
    source='Okay & Tüysüz 1999, Geol Soc London Spec Pub 156:1',
    note='B 级。')

add(id='blk_alborz', kind='block', zh='厄尔布尔士', en='Alborz',
    ma=[228, 66], grade='B', ref=[51, 36],
    constrains='厄尔布尔士在中生代是欧亚南缘的陆缘弧—台地，'
               '南侧是古特提斯残余（晚三叠世闭合）',
    source='Zanchi et al. 2009；Zagros 综述, ESR 2023',
    note='B 级。')

add(id='blk_lut', kind='block', zh='卢特块', en='Lut Block',
    ma=[228, 66], grade='C', ref=[59, 32],
    constrains='卢特是伊朗东部的稳定块，与中伊朗一起在晚三叠世前拼到欧亚',
    source='Zanchi et al. 2009',
    note='C 级。地图上并进 cimm。')

add(id='blk_karakum', kind='block', zh='卡拉库姆—塔吉克', en='Karakum-Tajik',
    ma=[228, 66], grade='B', ref=[60, 39],
    constrains='卡拉库姆—塔吉克在侏罗纪是欧亚内部的沉降带，'
               '有厚海相侏罗系（阿姆河盆地），说明当时有海侵',
    source='Brunet et al. 2003, Sediment Geol 156:1',
    note='B 级。地图上中亚一带的浅海（阿姆河）由 DEM 给出。')

add(id='blk_kunlun', kind='block', zh='昆仑—祁连', en='Kunlun-Qilian',
    ma=[228, 66], grade='B', ref=[90, 36],
    constrains='昆仑—祁连在晚二叠—三叠纪拼到塔里木—华北南缘；'
               '此后是陆，塔里木南缘的"昆仑海"不该存在',
    source='Yin & Harrison 2000；Xiao et al. 2003',
    note='B 级。')

add(id='blk_cathaysia', kind='block', zh='华夏（华南东缘）', en='Cathaysia',
    ma=[228, 66], grade='A', ref=[117, 25],
    constrains='华夏与扬子沿江绍—萍乡缝合带在早古生代拼合，'
               '中生代是一个整体；东南沿海有侏罗—白垩纪火山弧',
    source='Zhou et al. 2006, Episodes 29:26；Li & Li 2007',
    note='A 级。地图上华南三块（四川/下扬子/右江）已经覆盖这一带。')

add(id='blk_hainan', kind='block', zh='海南', en='Hainan',
    ma=[228, 66], grade='C', ref=[109.7, 19.2],
    constrains='海南在中生代与华南相连，新生代才因南海张开而分离',
    source='Metcalfe 2013；Hall 2012',
    note='C 级。地图上并进华南。')

add(id='blk_malaya', kind='block', zh='马来半岛（Sibumasu 南段）',
    en='Malaya', ma=[228, 66], grade='B', ref=[102, 4],
    constrains='马来半岛与 Sibumasu 同属一块，中三叠世与印支碰撞；'
               '西侧是西缅块，东侧是印支',
    source='Metcalfe 2013, J Asian Earth Sci 66:1',
    note='B 级。地图上并进 sibu。')

add(id='blk_sumatra', kind='block', zh='苏门答腊（Sibumasu 南延）',
    en='Sumatra', ma=[228, 66], grade='B', ref=[101, -1],
    constrains='苏门答腊与马来半岛同属 Sibumasu；白垩纪末—古近纪'
               '才是安达曼—苏门答腊的俯冲前缘',
    source='Metcalfe 2013；Hall 2012',
    note='B 级。')

add(id='blk_newguinea', kind='block', zh='新几内亚（澳北缘）',
    en='New Guinea', ma=[228, 66], grade='B', ref=[140, -5],
    constrains='新几内亚在 228–66 Ma 是澳大利亚北缘的被动陆缘，'
               '有侏罗—白垩纪海相沉积；它 66 Ma 时仍与澳洲相连',
    source='Hall 2012, J Asian Earth Sci 47:3；'
           'Pigram & Panggabean 1984',
    note='B 级。地图上并进 aus。')

add(id='blk_newcaledonia', kind='block', zh='新喀里多尼亚', en='New Caledonia',
    ma=[228, 66], grade='B', ref=[165, -21],
    constrains='新喀里多尼亚在 85–80 Ma 从冈瓦纳东缘裂出（塔斯曼海张开），'
               '此前与新西兰、南极一起',
    source='Mortimer et al. 2017, GSA Today 27:27',
    note='B 级。')

add(id='blk_mariebyrd', kind='block', zh='玛丽伯德地', en='Marie Byrd Land',
    ma=[228, 66], grade='B', ref=[-120, -76],
    constrains='玛丽伯德地是西南极的核心块，侏罗纪与新西兰、'
               '南极半岛之间有裂谷；它是冈瓦纳解体时最后分开的一批',
    source='Storey et al. 1996, Geology 24:759；Dalziel 2006',
    note='B 级。地图上并进 anta。')

add(id='blk_ellsworth', kind='block', zh='埃尔斯沃思—惠特莫尔山',
    en='Ellsworth-Whitmore', ma=[228, 66], grade='B', ref=[-85, -80],
    constrains='埃尔斯沃思块在侏罗纪从非洲—南极交界处旋转出去'
               '（约 30° 顺时针），是西南极拼合的关键一块',
    source='Dalziel 2006, Geol Soc London Mem 32:1；'
           'Grunow et al. 1991',
    note='B 级。')

add(id='blk_falklands', kind='block', zh='福克兰（马尔维纳斯）',
    en='Falkland Islands', ma=[228, 180], grade='B', ref=[-59, -52],
    constrains='福克兰块在 190–180 Ma 顺时针转了约 120°，是南大西洋'
               '张开前非洲—南美拼合的最后一次调整',
    source='Mitchell et al. 1986；Taylor & Shaw 1989',
    note='B 级。地图上太小，不单列。')

add(id='blk_deseado', kind='block', zh='德塞阿多（巴塔哥尼亚）',
    en='Deseado Massif', ma=[228, 66], grade='B', ref=[-68, -47],
    constrains='巴塔哥尼亚在侏罗纪是独立的块，白垩纪才拼到南美；'
               '侏罗纪的 Chon Aike 流纹岩（180 Ma）是它的标志',
    source='Pankhurst et al. 1998；Ramos 2008',
    note='B 级。地图上并进 gond_w。')

add(id='blk_chortis', kind='block', zh='乔尔蒂斯（中美洲）',
    en='Chortis', ma=[228, 66], grade='B', ref=[-87, 15],
    constrains='乔尔蒂斯块在中生代属北美—墨西哥一侧，'
               '白垩纪末才随加勒比板块东移；这决定"美洲间海道"的宽度',
    source='Pindell & Kennan 2009, Geol Soc London Spec Pub 328:1',
    note='B 级。地图上并进 laur_w。')

add(id='blk_maya', kind='block', zh='玛雅（尤卡坦）', en='Maya Block',
    ma=[228, 66], grade='A', ref=[-89, 18],
    constrains='尤卡坦在 160–150 Ma 随墨西哥湾张开而逆时针转约 40°，'
               '此前的位置决定墨西哥湾的盐盆形状',
    source='Salvador 1987, GSA Bull 99:577；Hudec et al. 2013, AAPG Bull',
    note='A 级。地图上并进 laur_w。')

add(id='blk_wrangellia', kind='block', zh='弗兰格尔地体', en='Wrangellia',
    ma=[228, 66], grade='B', ref=[-135, 55],
    constrains='弗兰格尔地体在晚三叠—侏罗纪位于赤道附近的泛大洋中，'
               '白垩纪才拼到北美西北缘，此后一路北移',
    source='v1 kin_wrangellia；Umhoefer 2003；'
           'Johnston 2001, GSA Spec Pap 358',
    note='B 级。地图上并进 laur_w 的西岸。')

add(id='blk_stikinia', kind='block', zh='斯蒂金尼亚', en='Stikinia',
    ma=[228, 66], grade='B', ref=[-131, 57],
    constrains='斯蒂金尼亚与弗兰格尔地体一起在侏罗纪拼到北美（纳汉尼造山），'
               '此后是北美西缘的一部分',
    source='Monger et al. 1982；Umhoefer 2003',
    note='B 级。')

add(id='blk_chukotka', kind='block', zh='楚科奇—北极阿拉斯加',
    en='Chukotka-Arctic Alaska', ma=[228, 66], grade='A', ref=[170, 68],
    constrains='北极阿拉斯加在侏罗—白垩纪从加拿大北极群岛逆时针旋转约 60–70°'
               '（布鲁克斯—加拿大海盆张开），此前它与加拿大北极相连',
    source='Grantz et al. 2011, Geol Soc London Mem 35；'
           'Lawver et al. 2002',
    note='A 级。地图上这一带（北极圈内）是最难画准的区域：'
         'PALEOMAP 把它当欧亚转。')

add(id='blk_svalbard', kind='block', zh='斯瓦尔巴', en='Svalbard',
    ma=[228, 66], grade='B', ref=[16, 78],
    constrains='斯瓦尔巴在 228–66 Ma 与格陵兰东缘相连（后来的北大西洋裂谷），'
               '白垩纪有海相侏罗—白垩系',
    source='Harland 1997；Dypvik et al. 2011',
    note='B 级。地图上并进 eeur。')

add(id='blk_greenland', kind='block', zh='格陵兰', en='Greenland',
    ma=[228, 66], grade='A', ref=[-42, 72],
    constrains='格陵兰在中生代是劳亚的一部分，白垩纪与北美之间'
               '有斯维尔德鲁普盆地与北极海道',
    source='Torsvik et al. 2012；Grantz et al. 2011',
    note='A 级。地图上并进 laur_w。')

add(id='blk_rockall', kind='block', zh='罗卡尔—波丘派恩', en='Rockall-Porcupine',
    ma=[228, 66], grade='B', ref=[-13, 54],
    constrains='罗卡尔—波丘派恩在 140–100 Ma 是北大西洋的裂谷区，'
               '此前与格陵兰、欧洲连成一片',
    source='Shannon et al. 2001, Geol Soc London Spec Pub 188:1',
    note='B 级。')

add(id='oc_panthalassa_north', kind='ocean', zh='泛大洋·北（阿拉斯加湾—日本海沟）',
    en='Panthalassa North', ma=[228, 66], grade='B',
    constrains='泛大洋北段在 228–120 Ma 有三条以上的洋中脊（伊泽奈崎—法拉隆—凤凰），'
               '是当时最大的深海平原；东亚东缘的增生楔年代自西向东变新',
    source='Seton et al. 2012, ESR 113:212；Isozaki et al. 2010',
    note='B 级。我们不画洋壳等时线，这条只用于判"东亚东缘一定是海"。')

add(id='oc_osbourn', kind='ocean', zh='奥斯本海槽（化石洋中脊）',
    en='Osbourn Trough', ma=[120, 84], grade='A', ref=[-170, -26],
    constrains='奥斯本海槽是 120–84 Ma 的洋中脊残迹，把翁通爪哇—希库朗伊'
               '与太平洋板块分开；它的年龄序列是南太平洋板块重组的锚',
    source='Billen & Stock 2000, G3 1:1013；Downey et al. 2007,'
           ' G3 8:Q06014',
    note='A 级。地图上不画，用于判"南太平洋 100 Ma 是一片开阔洋"。')

add(id='oc_greater_ontong_java', kind='event', zh='大翁通爪哇事件',
    en='Greater Ontong Java Event', ma=[125, 118], grade='A', ref=[160, -10],
    constrains='125–118 Ma 翁通爪哇、希库朗伊、曼尼希基三个海台几乎同时喷发，'
               '总量 > 5×10⁷ km³，是显生宙最大的岩浆事件',
    source='Taylor 2006, Earth Planet Sci Lett 241:386；'
           'Torsvik et al. 2019',
    note='A 级。地图上 120 Ma 的太平洋中部应有一片巨大浅海台地，'
         '现在由 DEM 给出（93 Ma 能看到几块孤立浅海）。')

add(id='oc_ninetyeast', kind='ocean', zh='东经九十度海岭', en='Ninetyeast Ridge',
    ma=[88, 66], grade='A', ref=[88, -10],
    constrains='东经九十度海岭是凯尔盖朗热点在 88–38 Ma 留下的轨迹；'
               '它把印度洋分成东西两半，也证明印度 88 Ma 后快速北上',
    source='Duncan 1991；Weis et al. 1993；'
           'Coffin et al. 2002, G3 3:1',
    note='A 级。地图上不画海岭，但印度—澳洲之间的水深由它决定（现在统一画成深海）。')

add(id='oc_wharton', kind='ocean', zh='沃顿海盆', en='Wharton Basin',
    ma=[100, 66], grade='B', ref=[95, -15],
    constrains='沃顿海盆在 100–40 Ma 由印度—澳洲—南极三联点扩张形成；'
               '66 Ma 时它已有相当宽度',
    source='Royer & Gordon 1997；Hall 2012',
    note='B 级。')

add(id='oc_labrador', kind='ocean', zh='拉布拉多海', en='Labrador Sea',
    ma=[140, 66], grade='B', ref=[-55, 58],
    constrains='拉布拉多海在 140–60 Ma 张开，把格陵兰从北美分出去；'
               '66 Ma 时它已是一条窄海',
    source='Srivastava 1978；Chalmers & Pulvertaft 2001',
    note='B 级。地图上 66 Ma 北美—格陵兰之间应有窄海，与 DEM 一致。')

add(id='oc_biscay', kind='ocean', zh='比斯开湾', en='Bay of Biscay',
    ma=[130, 66], grade='A', ref=[-6, 45],
    constrains='比斯开湾在 130–110 Ma 张开，伊比利亚逆时针转 35°；'
               '此前伊比利亚与法国是连着的',
    source='Srivastava et al. 1990, AAPG Bull 74:257',
    note='A 级。地图上 120 Ma 比斯开湾应是一条窄海。')

add(id='oc_equatorial_atlantic', kind='ocean', zh='赤道大西洋',
    en='Equatorial Atlantic', ma=[120, 66], grade='A',
    constrains='赤道大西洋是南、北大西洋最后连通的一段（120–100 Ma）；'
               '连通之后才有全球性的深层水交换',
    source='Torsvik et al. 2008；Moulin et al. 2010,'
           ' Geol Soc London Spec Pub 328',
    note='A 级。地图上 110 Ma 之前南北大西洋应被赤道隆起隔开（浅海），之后连通。')

add(id='oc_kerguelen_plateau', kind='ocean', zh='凯尔盖朗海台',
    en='Kerguelen Plateau', ma=[120, 66], grade='A', ref=[75, -50],
    constrains='凯尔盖朗海台在 120–85 Ma 形成并部分出露，'
               '是印度洋南部的一块浅海台地；它影响 88 Ma 印度—南极的通道',
    source='Coffin et al. 2002, G3 3:1；'
           'Frey et al. 2003, G3 4:8910',
    note='A 级。地图上这一带 90 Ma 应是浅海（DEM 有），不是深海。')

add(id='gw_hispanic2', kind='gateway', zh='西班牙走廊（Hispanic Corridor）',
    en='Hispanic Corridor', ma=[200, 160], grade='A',
    between=['laur_w', 'gond_w'],
    states=[[200, 'filter'], [180, 'filter'], [160, 'closed']],
    constrains='早侏罗世—中侏罗世，特提斯与东太平洋之间有一条浅海通道，'
               '菊石与双壳类可以过去；160 Ma 之后关闭',
    source='v1 gw_hispanic；Aberhan 2001, Palaeogeogr Palaeoclimatol Palaeoecol 169:1',
    note='A 级。地图上 180 Ma 中美洲一带应是浅海（不是陆桥也不是深洋）。')

add(id='gw_panama', kind='gateway', zh='巴拿马海道', en='Panama Seaway',
    ma=[66, 66], grade='A',
    between=['laur_w', 'gond_w'],
    states=[[66, 'open'], [10, 'narrowing'], [3, 'closed']],
    constrains='66 Ma 美洲之间仍是海道（可通洋流与海生动物），'
               '地峡要到 3 Ma 才闭合',
    source='v1 ev；Coates et al. 2004, GSA Bull 116:1327',
    note='A 级。地图上 66 Ma 中美地峡不该是连续陆桥。')

add(id='gw_indonesian', kind='gateway', zh='印尼海道（澳—亚深水通道）',
    en='Indonesian Gateway', ma=[120, 66], grade='B',
    between=['aus', 'indo'],
    states=[[120, 'shallow'], [66, 'shallow']],
    constrains='澳—亚之间在中生代是浅海（巽他古陆 + 岛弧），'
               '深水通道要到新生代才打开；这决定两个动物群长期隔离',
    source='Hall 2012, J Asian Earth Sci 47:3',
    note='B 级。地图上 93 Ma 这一带是浅海+陆，与"隔离"一致。')

add(id='oc_west_siberian', kind='ocean', zh='西西伯利亚海',
    en='West Siberian Sea', ma=[200, 66], grade='A',
    constrains='西西伯利亚海在侏罗—白垩纪反复灌入，最宽时（启莫里期）'
               '从泰米尔伸到咸海，南北 2 500 km；它是北方海与特提斯之间的通道',
    source='v1 gw_turgai；Zakharov et al. 2003；'
           'Golonka 2007, Palaeogeogr Palaeoclimatol Palaeoecol 252:2',
    note='A 级。地图上 150 Ma 这条海由 DEM 给出（西西伯利亚一片浅海）。')

add(id='oc_eromanga', kind='ocean', zh='埃罗曼加海（澳北内陆海）',
    en='Eromanga Sea', ma=[130, 95], grade='A', ref=[143, -26],
    constrains='130–100 Ma 澳大利亚中东部被一条南北向浅海覆盖（占大陆 1/3），'
               '有海相化石与海绿石；100 Ma 后退去',
    source='Frakes et al. 1987；Bryan et al. 2012, ESR 114:180',
    note='A 级。v2.139 的"海相落陆"里 Eromanga 就是这一类，'
         '现在由陆表海层补出，矢量岸线里没有。')

add(id='clm_megamonsoon', kind='climate', zh='潘吉亚巨型季风',
    en='Pangaean Megamonsoon', ma=[228, 200], grade='A',
    constrains='潘吉亚拼合时（228–200 Ma）存在跨赤道的巨型季风：'
               '特提斯一侧夏季风极强，内陆（现在的北美东部、非洲南部）极端干旱',
    source='Kutzbach & Gallimore 1989, J Geophys Res 94:3341；'
           'Parrish 1993, GSA Spec Pap 286',
    note='A 级。这条可以查我们的 T/P 表：228 Ma 的内陆格应有强季节性、'
         '年降水 < 400 mm。')

# ══════════════════════════════════════════════════════════════════
# 十一、第四批：季风与气候（用户点名）、陆表海与海道、更多块
# ══════════════════════════════════════════════════════════════════
add(id='clm_megamonsoon_collapse', kind='climate', zh='巨型季风随潘吉亚解体而消失',
    en='Megamonsoon collapse', ma=[180, 140], grade='A',
    constrains='潘吉亚解体后（180–140 Ma）跨赤道巨型季风消失，'
               '各大陆改为「季风 + 副热带高压」的现代型环流；'
               '标志是内陆蒸发岩减少、煤重新出现',
    source='Kutzbach & Gallimore 1989, JGR 94:3341；'
           'Sellwood & Valdes 2006, Palaeogeogr Palaeoclimatol Palaeoecol 230:1',
    note='A 级。这条判的是"228 Ma 的内陆比 150 Ma 的内陆更极端"，'
         '可直接查我们的 T/P 表与旱月数。')

add(id='clm_ea_monsoon_jurassic', kind='climate', zh='东亚季风在侏罗纪已成立',
    en='Jurassic East Asian Monsoon', ma=[180, 145], grade='B',
    constrains='侏罗纪东亚已有季节性降水：鄂尔多斯—燕辽的湖相纹层、'
               '煤层与红层互层，指示夏湿冬干',
    source='Wang et al. 2014, Earth-Sci Rev（东亚季风演化）；'
           'Zhou et al. 2003（燕辽生物群）',
    note='B 级。地图上东亚的降水梯度应"东湿西干"，与今日相反的是'
         '"西湿东干"（古地中海一侧）——别弄反。')

add(id='clm_ea_monsoon_cret', kind='climate', zh='白垩纪东亚季风增强',
    en='Cretaceous East Asian Monsoon', ma=[130, 90], grade='A',
    constrains='早白垩世东亚季风区扩张：热河—阜新—日本同时出现'
               '季节性湖相沉积与季风型植被分带',
    source='Hasegawa et al. 2012, Palaeogeogr Palaeoclimatol Palaeoecol 317:1；'
           'Xu et al. 2016（热河生物群）',
    note='A 级。地图上 125 Ma 的华北—东北应有明显干湿季，而不是全年湿润。')

add(id='clm_arid_belt_asia', kind='climate', zh='中亚白垩纪沙漠带',
    en='Cretaceous Central Asian Deserts', ma=[145, 100], grade='B',
    constrains='侏罗—白垩纪中亚（塔里木、鄂尔多斯、河西走廊）有风成砂岩与'
               '沙丘交错层理，说明副热带干旱带穿过亚洲内陆',
    source='Jiang et al. 2008（鄂尔多斯风成砂岩）；'
           'Boucot et al. 2013, Phanerozoic Paleoclimate（区域综述）',
    note='B 级。这条可以直接查：塔里木/鄂尔多斯一带 140–100 Ma 的格'
         '年降水应在 300 mm 以下。')

add(id='clm_polar_forest', kind='climate', zh='极区温带林（无冰）',
    en='Polar Temperate Forest', ma=[120, 66], grade='A',
    constrains='白垩纪南极（70–85°S）与北极（70–80°N）都有罗汉松—银杏—'
               '蕨类森林，年均有 5–13 °C，最冷月 > 0 °C',
    source='Francis et al. 2008（南极）；Littler et al. 2011, Palaeontology；'
           'Skelton et al. 2003',
    note='A 级。这条判"极区格不能是苔原/冰盖"：'
         '|lat|>70 的格年均温应 > 0 °C，最冷月不该低于 −10 °C。')

add(id='clm_itcz_shift', kind='climate', zh='ITCZ 随季风季节性迁移',
    en='ITCZ Seasonal Migration', ma=[228, 66], grade='B',
    constrains='中生代 ITCZ 在夏季半球可达 15–25°，导致低纬出现'
               '"半年湿、半年干"的双峰降水；这是热带季雨林与旱季林并存的成因',
    source='Parrish 1993, GSA Spec Pap 286；'
           'Sellwood & Valdes 2006',
    note='B 级。判据：低纬格应有一半以上月份为旱月，而非全年均匀。')

add(id='clm_oae_warm', kind='climate', zh='缺氧事件期的极端暖',
    en='OAE Hyperthermal', ma=[120, 90], grade='A',
    constrains='OAE1a（120 Ma）与 OAE2（94 Ma）前后海表温度峰值 > 35 °C，'
               '高纬 > 20 °C；这是判"白垩纪中期热带是否过热"的锚',
    source='Jenkyns 2010, G3 11:Q03004；Huber et al. 2018',
    note='A 级。我们表里赤道带年均 28–32 °C，与"峰值 >35"不冲突'
         '（那是海表瞬时期，不是年均）。')

add(id='oc_mowry', kind='ocean', zh='莫里海（Mowry Sea，西部内陆海道北段）',
    en='Mowry Sea', ma=[115, 100], grade='A', ref=[-108, 52],
    constrains='110–100 Ma 西部内陆海道自北冰洋灌入，与南侧的墨西哥湾'
               '在 100 Ma 前后连通；莫里海是它北段的湖泊—海过渡',
    source='Williams & Stelck 1975；Kauffman 1984；'
           'Haq 2014（海平面）',
    note='A 级。地图上 105 Ma 北美中部应有一条南北向浅海。')

add(id='sw_sundance', kind='ocean', zh='桑丹斯海（Sundance Sea）',
    en='Sundance Sea', ma=[168, 155], grade='A', ref=[-110, 45],
    constrains='中侏罗世桑丹斯海从加拿大北冰洋灌入美国西部，'
               '沉积了 Sundance 组；155 Ma 退出，才有莫里森的河泛平原',
    source='Imlay 1980；Kowallis et al. 1998（Morrison 年代）',
    note='A 级。地图上 160 Ma 北美西部应有南北向浅海，150 Ma 退去。')

add(id='sw_european_chalk', kind='ocean', zh='欧洲白垩海',
    en='European Chalk Sea', ma=[100, 66], grade='A', ref=[10, 50],
    constrains='100–66 Ma 西欧—中欧被浅海覆盖，沉积白垩（颗石藻软泥）；'
               '它是特提斯与北方海之间的通道',
    source='Hancock 1975；Haq 2014；v2.139 已用这条救回一条海相证据',
    note='A 级。地图上 85 Ma 的英吉利—巴黎—北德一带应是浅海。')

add(id='sw_trans_sahara', kind='ocean', zh='跨撒哈拉海道',
    en='Trans-Saharan Seaway', ma=[100, 66], grade='A', ref=[5, 20],
    constrains='晚白垩世（100–66 Ma）海水从特提斯南下穿过撒哈拉，'
               '把西非与中非分开；尼日尔有一整套海相化石',
    source='Reyment & Dingle 1987；'
           'v1 gw_transsahara；Sereno et al. 1996（Elrhaz 动物群）',
    note='A 级。地图上 93 Ma 的尼日尔—乍得一带应是浅海。')

add(id='sw_benue', kind='ocean', zh='贝努埃海槽',
    en='Benue Trough', ma=[110, 80], grade='A', ref=[9, 8],
    constrains='110–80 Ma 贝努埃海槽把几内亚湾与乍得盆地连起来，'
               '是南大西洋与特提斯之间的低纬通道',
    source='Reyment & Dingle 1987；Guiraud et al. 2005',
    note='A 级。v2.145 特意保留"被陆地围住的大水洼"不补成陆地，'
         '就是为了不抹掉这条：1° 栅格会把它的窄颈堵死。')

add(id='sw_siberian_ob', kind='ocean', zh='鄂毕海（西西伯利亚海南段）',
    en='Ob Sea', ma=[160, 90], grade='B', ref=[75, 60],
    constrains='晚侏罗—白垩纪西西伯利亚海经鄂毕湾与北冰洋连通，'
               '南端可达咸海—图尔盖',
    source='Zakharov et al. 2003；Golonka 2007',
    note='B 级。地图上 150 Ma 这一带由 DEM 给出大片浅海。')

add(id='sw_khatanga', kind='ocean', zh='哈坦加海槽', ma=[228, 66],
    en='Khatanga Trough', grade='B', ref=[105, 75],
    constrains='哈坦加海槽在中生代反复张开闭合，是北方海与北冰洋'
               '之间的通道；它的开闭决定西伯利亚北缘的海侵范围',
    source='Zakharov et al. 2003；Dypvik et al. 2011',
    note='B 级。')

add(id='blk_banggai', kind='block', zh='邦盖—苏拉', en='Banggai-Sula',
    ma=[228, 66], grade='B', ref=[123, -2],
    constrains='邦盖—苏拉是从新几内亚（澳北缘）裂出去的碎块，'
               '白垩纪—古近纪才向西漂到苏拉威西东臂',
    source='Hall 2012, J Asian Earth Sci 47:3',
    note='B 级。地图上并进 aus 的北缘。')

add(id='blk_timor', kind='block', zh='帝汶—塞拉姆', en='Timor-Seram',
    ma=[228, 66], grade='B', ref=[126, -8],
    constrains='帝汶与塞拉姆在中生代是澳大利亚北缘的外弧地体，'
               '新生代才拼到巽他弧',
    source='Hall 2012；Metcalfe 2013',
    note='B 级。')

add(id='blk_buton', kind='block', zh='布通—米苏尔', en='Buton-Misool',
    ma=[228, 66], grade='C', ref=[123, -5],
    constrains='布通—米苏尔是澳北缘的碎块，含二叠—三叠纪特提斯型浅海相',
    source='Hall 2012',
    note='C 级。')

add(id='blk_sulawesi', kind='block', zh='苏拉威西（西臂）',
    en='West Sulawesi', ma=[228, 66], grade='B', ref=[120, -2],
    constrains='西苏拉威西在晚白垩世（90–70 Ma）拼到巽他陆核南侧；'
               '此前它与婆罗洲之间是洋',
    source='Hall 2012',
    note='B 级。地图上这一带是最不确定的区域之一。')

add(id='blk_halmahera', kind='block', zh='哈马黑拉—鸟头',
    en='Halmahera-Bird\'s Head', ma=[228, 66], grade='C', ref=[128, 0],
    constrains='哈马黑拉与鸟头半岛在新生代才拼到澳北缘；'
               '中生代属泛大洋一侧的岛弧',
    source='Hall 2012',
    note='C 级。')

add(id='blk_sumba', kind='block', zh='松巴—萨武', en='Sumba-Savu',
    ma=[228, 66], grade='C', ref=[120, -10],
    constrains='松巴在中生代是澳北缘的块体，白垩纪末才到现位',
    source='Hall 2012',
    note='C 级。')

add(id='blk_okinawa', kind='block', zh='冲绳—琉球（陆缘）',
    en='Okinawa-Ryukyu', ma=[130, 66], grade='C', ref=[127, 26],
    constrains='琉球一带在中生代是东亚东缘的陆架—弧，'
               '冲绳海槽是中新世后才张开的',
    source='Isozaki et al. 2010, Gondwana Res 18:1',
    note='C 级。地图上东海—黄海一带是陆架浅海，与这条一致。')

add(id='blk_taymyr', kind='block', zh='泰米尔—北地群岛',
    en='Taymyr-Severnaya Zemlya', ma=[228, 66], grade='B', ref=[100, 76],
    constrains='泰米尔在晚古生代拼到西伯利亚北缘；中生代是北方海的南岸，'
               '有侏罗—白垩纪海相地层',
    source='Zakharov et al. 2003；Dypvik et al. 2011',
    note='B 级。')

add(id='blk_verkhoyansk', kind='block', zh='维尔霍扬斯克—科雷马褶皱带',
    en='Verkhoyansk Fold Belt', ma=[228, 130], grade='A', ref=[130, 66],
    constrains='维尔霍扬斯克造山在 160–130 Ma 达到高峰（科雷马块与'
               '西伯利亚碰撞），此前那里是洋；此后东亚东北角是山',
    source='Nokleberg et al. 2000, USGS Prof Pap 1626；'
           'Oxman 2003, Tectonophysics 361:1',
    note='A 级。地图上 150 Ma 的西伯利亚东北缘应是活动陆缘，'
         '130 Ma 之后成山。')

add(id='org_verkhoyansk', kind='orogen', zh='维尔霍扬斯克缝合带',
    en='Verkhoyansk Suture', ma=[228, 130], grade='A', ref=[130, 66],
    between=['sibe', 'kolyma'], states=[[228, 'open'], [150, 'closing'],
                                        [130, 'closed']],
    constrains='西伯利亚与科雷马—奥莫隆在 150–130 Ma 碰撞；'
               '此后两者相对位移应为 0（地图上它们同属 sibe，已满足）',
    source='Nokleberg et al. 2000；Oxman 2003',
    note='A 级。我们的块表把科雷马并进 sibe，等于"提前拼好 20 Myr"，'
         '属已知简化。')

# ══════════════════════════════════════════════════════════════════
# 十二、第五批：造山带与缝合带（用户点名 orogen）
# ══════════════════════════════════════════════════════════════════
# 造山带的判据只有一条，但很硬：**闭合之后那里必须是陆地**。
# 缝合带是碰撞后的山链，不会是一条海。所以每条都带 ref，
# 由 tools/check_orogens_vs_lit.py 逐年判"这里是陆还是海"。
add(id='org_yanshan', kind='orogen', zh='燕山造山带', en='Yanshan Orogen',
    ma=[180, 100], grade='A', ref=[118, 41],
    constrains='华北北缘晚侏罗—早白垩世的陆内挤压—伸展旋回（髫髻山组、'
               '张家口组火山岩 + 大型逆冲），是东亚陆内造山的典型',
    source='Davis et al. 2001, Geol Soc Am Bull 113:1469；'
           'Zhai et al. 2007（燕山带综述）',
    note='A 级。它不闭合任何洋，只说明"华北在北缘是山、不是海"。')

add(id='org_nanling', kind='orogen', zh='南岭—武夷造山带', en='Nanling Belt',
    ma=[180, 90], grade='B', ref=[113, 25],
    constrains='华南内部侏罗—白垩纪的陆内褶皱—花岗岩带；'
               '它把华南分成"内陆盆地"与"沿海火山带"两部分',
    source='Zhou et al. 2006, Episodes 29:26；Li & Li 2007',
    note='B 级。判据同上：南岭一带始终是陆。')

add(id='org_sikhote', kind='orogen', zh='锡霍特—阿林造山带',
    en='Sikhote-Alin Orogen', ma=[130, 66], grade='A', ref=[136, 46],
    constrains='东亚东缘白垩纪的增生—岩浆弧；130–66 Ma 那里一直是活动陆缘，'
               '不会出现陆表海',
    source='Isozaki et al. 2010, Gondwana Res 18:1；'
           'Khanchuk et al. 2016',
    note='A 级。')

add(id='org_brooks', kind='orogen', zh='布鲁克斯—加拿大海盆造山',
    en='Brooks Range Orogen', ma=[160, 100], grade='A', ref=[-150, 68],
    constrains='北极阿拉斯加在侏罗—白垩纪逆时针旋转并造山（布鲁克斯造山），'
               '此前它与加拿大北极相连，中间没有洋',
    source='Grantz et al. 2011, Geol Soc London Mem 35；'
           'Moore et al. 1994',
    note='A 级。地图上这一带（阿拉斯加北坡）应是陆，'
         'PALEOMAP 把它当欧亚转，可能是错的。')

add(id='org_sevier', kind='orogen', zh='塞维尔造山带', en='Sevier Orogen',
    ma=[145, 80], grade='A', ref=[-112, 40],
    constrains='北美西缘侏罗末—白垩纪的薄皮逆冲带；它把前陆盆地（西部内陆）'
               '与弧后区隔开，是"西部内陆海道为什么在那里"的构造前提',
    source='DeCelles 2004, Am J Sci 304:105；Armstrong 1968',
    note='A 级。')

add(id='org_laramide', kind='orogen', zh='拉拉米造山', en='Laramide Orogeny',
    ma=[80, 50], grade='A', ref=[-108, 42],
    constrains='晚白垩世北美西部的基底卷入式隆升，把西部内陆海道切成'
               '几个孤立盆地；66 Ma 时海道已南退',
    source='Dickinson et al. 1988；Yonkee & Weil 2015, Earth-Sci Rev 150:531',
    note='A 级。判据：70–66 Ma 的怀俄明一带应出现陆桥分隔。')

add(id='org_andean', kind='orogen', zh='安第斯造山（中生代段）',
    en='Andean Orogeny (Mesozoic)', ma=[200, 66], grade='A', ref=[-70, -25],
    constrains='南美西缘自侏罗纪起持续俯冲—岩浆弧，弧后有前陆盆地海侵；'
               '西岸 228–66 Ma 一直是活动陆缘',
    source='Jaillard et al. 2000, Tectonophysics 320:159；'
           'Charrier et al. 2007',
    note='A 级。')

add(id='org_chon_aike', kind='orogen', zh='丘布特（Chon Aike）大火成岩省',
    en='Chon Aike LIP', ma=[190, 170], grade='A', ref=[-69, -47],
    constrains='巴塔哥尼亚 185–175 Ma 的巨型流纹岩喷发（>2×10⁵ km³），'
               '与冈瓦纳解体初期有关；它是"南美南端当时是陆、且有大规模火山"的锚',
    source='Pankhurst et al. 1998, J Geol Soc 155:849；'
           'Navarrete et al. 2019',
    note='A 级。')

add(id='org_antarctic_peninsula', kind='orogen', zh='南极半岛岩浆弧',
    en='Antarctic Peninsula Arc', ma=[200, 66], grade='A', ref=[-65, -65],
    constrains='南极半岛自侏罗纪起是安第斯型弧，228–66 Ma 一直是陆缘；'
               '它是南美与南极之间"斯科舍弧"的南端',
    source='Storey et al. 1996, Geology 24:759；'
           'Burton-Johnson & Riley 2015',
    note='A 级。')

add(id='org_ellsworth', kind='orogen', zh='埃尔斯沃思—惠特莫尔旋转',
    en='Ellsworth-Whitmore Rotation', ma=[190, 155], grade='B', ref=[-85, -80],
    constrains='埃尔斯沃思块在侏罗纪顺时针旋转约 30°，是冈瓦纳解体时'
               '南极—非洲边界上的一次刚性调整',
    source='Grunow et al. 1991；Dalziel 2006',
    note='B 级。')

add(id='org_rangitata', kind='orogen', zh='朗吉塔塔造山（新西兰）',
    en='Rangitata Orogeny', ma=[150, 100], grade='A', ref=[171, -43],
    constrains='新西兰在侏罗—白垩纪的增生造山；此后 85–80 Ma 才裂离冈瓦纳',
    source='Mortimer et al. 2017, GSA Today 27:27；'
           'Bradshaw 1989',
    note='A 级。')

add(id='org_new_england', kind='orogen', zh='新英格兰造山带（澳东）',
    en='New England Orogen', ma=[300, 230], grade='A', ref=[151, -28],
    constrains='澳东的晚古生—三叠纪增生带，228 Ma 时已固结为陆；'
               '此后澳东是内陆盆地（Eromanga 就叠在它上面）',
    source='Cawood et al. 2011；Bryan et al. 2012, ESR 114:180',
    note='A 级。跨出时间窗的部分只作背景。')

add(id='org_kunlun', kind='orogen', zh='昆仑—祁漫塔格造山',
    en='Kunlun Orogen', ma=[280, 200], grade='B', ref=[85, 36],
    constrains='昆仑在晚二叠—三叠纪拼到塔里木南缘，228 Ma 时已闭合；'
               '此后塔里木南缘是陆',
    source='Yin & Harrison 2000；Xiao et al. 2003',
    note='B 级。')

add(id='org_altyn', kind='orogen', zh='阿尔金断裂带',
    en='Altyn Tagh Fault', ma=[228, 66], grade='B', ref=[90, 38],
    constrains='阿尔金左行走滑带在中生代已有活动，把塔里木与柴达木—祁连'
               '错开；它的位移量决定这两块古地磁结果要不要校正',
    source='Yin et al. 2002, Geol Soc Am Bull 114:1257；'
           'Cowgill et al. 2003',
    note='B 级。地图上不建这个位移，属已知简化。')

add(id='org_zagros', kind='orogen', zh='扎格罗斯缝合带',
    en='Zagros Suture', ma=[228, 66], grade='A', ref=[48, 32],
    between=['cimm', 'gond_c'], states=[[228, 'open'], [66, 'open'],
                                        [25, 'closed']],
    constrains='阿拉伯—伊朗之间的新特提斯在 66 Ma 仍未闭合（碰撞在 25 Ma 前后）；'
               '66 Ma 时扎格罗斯一带应是海，不是山',
    source='Zagros 综述, Earth-Sci Rev 2023；Agard et al. 2011',
    note='A 级。这条**反过来**用：66 Ma 的缝合带位置必须是海。'
         '所以 orogen 判据要分两段——闭合前判海，闭合后判陆。')

add(id='org_bitlis', kind='orogen', zh='比特利斯—扎格罗斯北支',
    en='Bitlis-Zagros', ma=[228, 66], grade='A', ref=[43, 38],
    states=[[228, 'open'], [66, 'open'], [25, 'closed']],
    constrains='土耳其—伊朗一线的碰撞带在 66 Ma 仍未闭合，'
               '阿拉伯北缘还是被动陆缘',
    source='Okay & Tüysüz 1999；Agard et al. 2011',
    note='A 级。')

add(id='org_kopet_dagh', kind='orogen', zh='科佩特—达格（伊朗北缘）',
    en='Kopet Dagh', ma=[200, 66], grade='B', ref=[57, 38], expect='sea',
    constrains='科佩特—达格在侏罗—白垩纪是欧亚南缘的稳定台地，'
               '有厚海相侏罗—白垩系；它不是缝合带，是一条持续沉降的盆地',
    source='Zanchi et al. 2009；Brunet et al. 2003',
    note='B 级。判据反过来：这一带当时是**浅海**，不是陆。')

add(id='org_somuncura', kind='orogen', zh='松穆库拉高原（巴塔哥尼亚）',
    en='Somuncura', ma=[100, 60], grade='B', ref=[-67, -41],
    constrains='巴塔哥尼亚晚白垩世的板内玄武岩高原，说明那里当时是陆内而不是海',
    source='Kay et al. 2007；Ramos 2008',
    note='B 级。')

add(id='org_madagascar_rift', kind='orogen', zh='马达加斯加东缘裂谷',
    en='Madagascar Rift', ma=[90, 66], grade='A', ref=[49, -18],
    constrains='88 Ma 印度—塞舌尔与马达加斯加分离，东缘成为被动陆缘；'
               '此后马达加斯加东侧是海',
    source='Storey et al. 1995, Nature 377:301；'
           'Coffin & Rabinowitz 1987',
    note='A 级。')

# ══════════════════════════════════════════════════════════════════
# 十三、第六批：气候（用户点名）——带 ref 与数值区间的区域气候条目
# ══════════════════════════════════════════════════════════════════
# 这批条目多两个字段：
#   T = [下限, 上限]  年均温 °C        P = [下限, 上限]  年降水 mm
# 由 tools/check_climate_points.py 逐点判：把 ref 转到地图坐标，
# 找最近的一格，比 T/P。区间给得宽（文献本来就只有 ±5 °C / ±300 mm）。
add(id='clm_tendaguru', kind='climate', zh='坦达古鲁（坦桑尼亚，晚侏罗）',
    en='Tendaguru', ma=[152, 148], grade='A', ref=[39.0, -9.7],
    T=[24, 30], P=[500, 1000],
    constrains='晚侏罗世东非海岸是半干旱—季节性湿润的热带，'
               '有季节性的河流与潟湖，蜥脚类群繁盛',
    source='Aberhan et al. 2002, Palaeogeogr Palaeoclimatol Palaeoecol 185:1；'
           'Heinrich et al. 2001',
    note='A 级：有植物群与沉积学双重约束。')

add(id='clm_morrison', kind='climate', zh='莫里森（美国西部，晚侏罗）',
    en='Morrison Fm', ma=[155, 148], grade='A', ref=[-108.0, 41.0],
    T=[20, 28], P=[300, 700],
    constrains='莫里森组是季节性半干旱的河泛平原：钙质古土壤、'
               '季节性干涸的河道、蕨类—苏铁植被',
    source='Parrish 1993, GSA Spec Pap 286；Turner & Peterson 2004；'
           'v2.110 已用这条判"西部内陆 152 Ma 是河泛平原不是雨林"',
    note='A 级。这条与"西部内陆海道 152 Ma 已退出"配套：海退了才变干。')

add(id='clm_jehol', kind='climate', zh='热河（辽西，早白垩）',
    en='Jehol Biota', ma=[131, 120], grade='A', ref=[120.8, 41.6],
    T=[10, 18], P=[700, 1300],
    constrains='热河生物群的氧同位素给年均 10–12 °C，'
               '有明确的季节性（冬季结冰的湖泊纹层），不是全年湿热',
    source='Amiot et al. 2011, Palaeogeogr Palaeoclimatol Palaeoecol 308:1；'
           'Zhou et al. 2003',
    note='A 级。这是东亚最硬的一个温度点：它比同纬度的欧洲冷 8–10 °C，'
         '说明东亚当时是"内陆季风 + 冷冬"而不是海洋性气候。')

add(id='clm_solnhofen', kind='climate', zh='索伦霍芬（德国，晚侏罗）',
    en='Solnhofen', ma=[152, 149], grade='B', ref=[11.0, 48.9],
    T=[20, 26], P=[600, 1100],
    constrains='索伦霍芬是亚热带潟湖—岛链，水温 20–26 °C，'
               '周围是干旱的碳酸盐台地',
    source='Barthel et al. 1990；v2.110 的块表把它当"中欧-日耳曼"',
    note='B 级：温度来自碳酸盐 clumped 同位素的区间估计。')

add(id='clm_wealden', kind='climate', zh='威尔登（英国，早白垩）',
    en='Wealden', ma=[135, 128], grade='A', ref=[0.5, 51.0],
    T=[20, 26], P=[800, 1400],
    constrains='威尔登群是亚热带—暖温带的河泛平原与潟湖，'
               '有季节性的洪水层与丰富的蕨类—苏铁',
    source='Allen 1998；Haywood et al. 2004, Cretac Res 25:1',
    note='A 级。')

add(id='clm_elrhaz', kind='climate', zh='埃勒哈兹（尼日尔，早白垩）',
    en='Elrhaz Fm', ma=[115, 110], grade='B', ref=[9.0, 16.8],
    T=[26, 32], P=[400, 900],
    constrains='尼日尔早白垩的河流—泛滥平原，热带、有明显干季；'
               '鳄类与鱼类指示常年有水',
    source='Sereno et al. 1996；v2.110 的"尼日尔 Elrhaz"',
    note='B 级。')

add(id='clm_kemkem', kind='climate', zh='凯姆凯姆（摩洛哥，晚白垩）',
    en='Kem Kem', ma=[100, 94], grade='B', ref=[-4.2, 30.6],
    T=[26, 32], P=[300, 700],
    constrains='摩洛哥晚白垩的滨岸—河口，热带半干旱，'
               '有季节性洪水（大量脊椎动物化石富集层）',
    source='Sereno et al. 1996；Cavin et al. 2010',
    note='B 级。')

add(id='clm_prince_creek', kind='climate', zh='普林斯克里克（阿拉斯加，晚白垩）',
    en='Prince Creek Fm', ma=[72, 68], grade='A', ref=[-150.0, 69.5],
    T=[4, 10], P=[400, 900],
    constrains='北极 70–75°N 在 70 Ma 是凉温带针叶林：年均 4–10 °C，'
               '最冷月接近 0 °C，有极夜但无冰盖',
    source='Herman et al. 2016, Palaeogeogr Palaeoclimatol Palaeoecol 441:1；'
           'Spicer & Herman 2010',
    note='A 级。这条是"极区不能画成苔原/冰盖"的直接证据，'
         '也是 v2.147 那条"极区无霜林"判据的来源。')

add(id='clm_james_ross', kind='climate', zh='詹姆斯罗斯岛（南极半岛，晚白垩）',
    en='James Ross Basin', ma=[75, 66], grade='A', ref=[-57.0, -64.0],
    T=[5, 12], P=[500, 1000],
    constrains='南极半岛 65°S 在 70 Ma 有罗汉松—南洋杉林，'
               '年均 5–12 °C，最冷月 > 0 °C',
    source='Francis et al. 2008；Cantrill & Poole 2012, Biol Rev 87:1',
    note='A 级。与上一条合起来：白垩纪两极都无冰。')

add(id='clm_eromanga_air', kind='climate', zh='埃罗曼加（澳中，早白垩）',
    en='Eromanga Climate', ma=[120, 105], grade='B', ref=[143.0, -26.0],
    T=[12, 20], P=[500, 1000],
    constrains='澳中在 110 Ma 是内陆浅海 + 凉温带：年均 12–20 °C，'
               '冬季有霜，海相化石与陆生植物共存',
    source='Frakes et al. 1987；Bryan et al. 2012, ESR 114:180',
    note='B 级。')

add(id='clm_ordos_arid', kind='climate', zh='鄂尔多斯（中侏罗，干旱）',
    en='Ordos Arid', ma=[175, 160], grade='B', ref=[108.0, 38.5],
    T=[20, 28], P=[150, 450],
    constrains='鄂尔多斯中侏罗有风成砂岩与红层，年降水低于 450 mm；'
               '同一盆地南缘又有煤层，说明干湿分带很陡',
    source='Jiang et al. 2008；Boucot et al. 2013',
    note='B 级。')

add(id='clm_russian_boreal', kind='climate', zh='俄罗斯台地（晚侏罗，北方海）',
    en='Russian Platform', ma=[155, 145], grade='B', ref=[38.0, 54.0],
    habitat='marine',
    T=[14, 20], P=[500, 900],
    constrains='俄罗斯台地在晚侏罗是北方海的一部分：**水温** 14–20 °C，'
               '有菊石与箭石，冬季不结厚冰',
    source='Zakharov et al. 2003；Riboulleau et al. 2003',
    note='B 级。**这一条是海温，不是陆地气温**（v2.157 标 habitat=marine）：'
         'v2.149 把它当陆相 T/P 判，于是拿模型给的陆地气温 21 °C 去比'
         '「水温 14–20」，差的 1 °C 与 1 300 mm 全是错配——它所在的那一格'
         '现在还是我们自己的「俄罗斯台地海」补片。')

add(id='clm_sahara_cret', kind='climate', zh='撒哈拉（早白垩，干旱）',
    en='Sahara Arid', ma=[130, 100], grade='A', ref=[10.0, 24.0],
    T=[26, 34], P=[100, 400],
    constrains='撒哈拉在早白垩是副热带沙漠：风成砂岩、蒸发岩、'
               '无煤无雨林；这也是"副热带干旱带穿过非洲"的锚',
    source='Parrish 1993；Guiraud et al. 2005；v2.146 的副热带干旱带条同源',
    note='A 级。')

add(id='clm_india_cret', kind='climate', zh='印度（晚白垩，热带季风）',
    en='India Late Cretaceous', ma=[70, 66], grade='B', ref=[77.0, 18.0],
    T=[26, 30], P=[250, 700],
    constrains='德干前后的印度在南纬 25°（副热带），拉梅塔组的钙质古土壤'
               '与钙质结核指示半干旱（年降水 250–700 mm），不是热带雨林',
    source='Khosla & Sahni 2003；Torsvik et al. 2013（印度 66 Ma 古纬度 −24°）',
    note='B 级。**这一条 v2.149 写错了**：当时给的是 800–1400 mm 并称"热带季风"，'
         '可 66 Ma 的印度在南纬 25°，德干古地磁与拉梅塔组古土壤都指向半干旱。'
         '写错的条目会让模型"看起来太干"，属自伤，v2.150 改回来。')

add(id='clm_antarctic_forest_limit', kind='climate', zh='南极圈内的森林界线',
    en='Polar Forest Limit', ma=[100, 66], grade='A', ref=[160.0, -75.0],
    T=[0, 8], P=[300, 800],
    constrains='南纬 75° 在 100–66 Ma 仍有矮林（时间上受极夜限制），'
               '年均 0–8 °C；再冷就只有苔原',
    source='Francis et al. 2008；Skelton et al. 2003',
    note='A 级。')

# ══════════════════════════════════════════════════════════════════
# 十四、第七批：岩相（用户点名"任何方面"）—— 干湿指示，可以逐点判
# ══════════════════════════════════════════════════════════════════
# 岩相是**第三种独立证据**（前两种是古地磁给纬度、生物群给连通）：
# 它直接给"这里当时多干/多湿"，不经过任何旋转模型。所以它最适合
# 交叉检查气候层——古地磁能约束纬度，约束不了降水。
#
# expect 四档，由 check_litho_vs_lit.py 转成降水区间：
#   desert    风成砂岩、盐、石膏假晶          P ≤ 400 mm
#   semiarid  红层 + 钙质古土壤、季节性河流    200–900 mm
#   humid     煤、铝土矿、高岭石、红土          P ≥ 800 mm
#   marine    海相（黑页岩、白垩、放射虫岩）   只用于判"当时是海"，不判 P
#
# blocks 是"这块岩相在我们模型里由哪个块代表"——**必须填**。
# 古经度没有独立观测，拿"最近的一格"去配会把 Morrison 配到科迪勒拉
# 海岸（v2.149 就出了这个错，1082 mm 其实算的是另一块）。
add(id='lf_navajo', kind='lithofacies', zh='纳瓦霍砂岩（美国西南，早侏罗）',
    en='Navajo Sandstone', ma=[190, 183], grade='A', ref=[-111.0, 37.0],
    blocks=['wint_s'], expect='desert',
    constrains='大型风成交错层（单层厚 20–30 m）、无化石、砂粒磨圆——'
               '典型的沙丘海；代表 190–183 Ma 美国西南是副热带沙漠',
    source='Kocurek & Dott 1981；Peterson 1994；Blakey et al. 1988',
    note='A 级。它比"气候带纬度"更硬：沙丘形态直接给风向（东北信风）。')

add(id='lf_newark', kind='lithofacies', zh='纽瓦克超群红层（美国东北，晚三叠）',
    en='Newark Supergroup', ma=[228, 201], grade='A', ref=[-74.5, 40.5],
    blocks=['appl'], expect='semiarid',
    constrains='红层 + 钙质古土壤 + 季节性湖相（Lockatong 的干裂与泥裂），'
               '年降水 300–800 mm，强烈季节性',
    source='Olsen 1986；Retallack 1997（古土壤）',
    note='A 级。这条与"潘吉亚巨型季风"配套：内陆极端季节性，不是常年湿润。')

add(id='lf_danxia', kind='lithofacies', zh='华南白垩红层（丹霞）',
    en='Danxia Red Beds', ma=[100, 80], grade='B', ref=[114.0, 25.0],
    blocks=['xia'], expect='semiarid',
    constrains='华南白垩纪的红色砂砾岩（丹霞群）：氧化环境、钙质胶结、'
               '含石膏薄层，年降水 300–900 mm',
    source='广东省地质志；Bureau of Geol 1988；Shu et al. 2009',
    note='B 级。注意与同区早侏罗煤（lf_southchina_coal）方向相反——'
         '那是同一个块在两个时代，正好检验模型会不会把两者混成一个。')

add(id='lf_gobi_djadochta', kind='lithofacies', zh='戈壁 Djadochta 红层（蒙古，晚白垩）',
    en='Djadochta Fm', ma=[85, 70], grade='A', ref=[105.0, 44.0],
    blocks=['mong'], expect='desert',
    constrains='橙红色细砂岩 + 大型风成交错层 + 钙质结核；'
               '原角龙—迅猛龙动物群生活在活动沙丘之间，年降水 < 400 mm',
    source='Loope et al. 1998；Dingus et al. 2008',
    note='A 级。这条很硬：沙丘内部保存了完整个体，说明是突发埋藏。')

add(id='lf_botucatu', kind='lithofacies', zh='博图卡图沙漠（巴西—乌拉圭，早白垩）',
    en='Botucatu Desert', ma=[140, 130], grade='A', ref=[-48.0, -22.0],
    blocks=['para'], expect='desert',
    constrains='南美—非洲在 140–130 Ma 共有一个巨型沙丘海（Botucatu / Etjo 同层），'
               '风从西向东；这是两块当时拼着的直接证据',
    source='Scherer 2000, Sediment Geol 137:1；Mountney et al. 1998',
    note='A 级。它同时约束几何（同一沙漠跨两块）和气候（副热带沙漠）。')

add(id='lf_etjo', kind='lithofacies', zh='埃乔砂岩（纳米比亚，早侏罗）',
    en='Etjo Sandstone', ma=[201, 183], grade='A', ref=[17.0, -22.0],
    blocks=['karoo'], expect='desert',
    constrains='与 Botucatu 同一沙丘海的非洲一侧；卡拉哈里在早侏罗是副热带沙漠',
    source='Mountney et al. 1998；Holzförster et al. 2000',
    note='A 级。')

add(id='lf_louann', kind='lithofacies', zh='Louann 盐（墨西哥湾，中侏罗）',
    en='Louann Salt', ma=[170, 160], grade='A', ref=[-92.0, 27.0],
    blocks=['appl'], expect='desert',
    constrains='墨西哥湾张开初期的厚层岩盐（>1 km），'
               '说明当时是强蒸发、低降水的封闭海湾（< 300 mm 等效）',
    source='Salvador 1987, GSA Bull 99:577；Hudec et al. 2013',
    note='A 级。盐盆是"干旱 + 封闭"的双重指标。')

add(id='lf_aptian_salt', kind='lithofacies', zh='南大西洋阿普特盐（安哥拉—巴西）',
    en='Aptian Salt', ma=[120, 110], grade='A', ref=[11.0, -6.0],
    blocks=['congo'], expect='desert',
    constrains='南大西洋 120–110 Ma 的厚层蒸发岩（>1 km）在南纬 5–20° 两侧对称分布，'
               '说明赤道大西洋当时仍是封闭的蒸发盆地',
    source='Torsvik et al. 2008；Moulin et al. 2010；'
           'v2.146 的 oc_equatorial_atlantic 同源',
    note='A 级。这条与"赤道大西洋 120–100 Ma 才连通"配套：'
         '连通之前它就是个大盐盘。')

add(id='lf_sahara_intercalaire', kind='lithofacies',
    zh='撒哈拉陆相夹层（Continental Intercalaire）',
    en='Continental Intercalaire', ma=[135, 100], grade='A', ref=[5.0, 25.0],
    blocks=['sahw'], expect='desert',
    constrains='撒哈拉中部的早白垩陆相层：风成砂岩、红层、'
               '恐龙与鳄类化石，年降水 100–400 mm',
    source='Sereno et al. 1996；Guiraud et al. 2005；'
           'v2.149 的 clm_sahara_cret 同源',
    note='A 级。**这条现在通不过**（模型给 1900 mm），见 LIT-v2.150 的诊断：'
         '我们的旋转把它放在 5–6°N，赤道潮湿带里；要判它得先解决'
         '"模型纬度 vs 地图纬度"的差。')

add(id='lf_sichuan_red', kind='lithofacies', zh='四川盆地白垩红层（嘉定群）',
    en='Jiading Group', ma=[120, 100], grade='B', ref=[104.0, 29.0],
    blocks=['sich'], expect='semiarid',
    constrains='四川盆地下白垩统的紫红色砂岩与泥岩，含钙质结核与石膏，'
               '年降水 400–900 mm',
    source='四川区域地质志；Wang et al. 2013（四川盆地白垩纪）',
    note='B 级。')

add(id='lf_gondwana_coal', kind='lithofacies', zh='冈瓦纳晚三叠煤（印度 Damodar）',
    en='Damodar Coals', ma=[228, 201], grade='A', ref=[86.0, 23.0],
    blocks=['dec'], expect='humid',
    constrains='印度晚三叠的含煤地层（Panchet / Supra-Panchet）与 glossopteris 残余植物群：'
               '年降水 > 1000 mm，常年积水',
    source='Veevers & Tewari 1995；Cantrill & Poole 2012, Biol Rev 87:1',
    note='A 级。与同期的纽瓦克红层（lf_newark）形成对照：'
         '同一个 228 Ma，冈瓦纳湿、劳亚内陆干。')

add(id='lf_walloon', kind='lithofacies', zh='Walloon 煤（澳东，中侏罗）',
    en='Walloon Coal Measures', ma=[170, 160], grade='A', ref=[150.0, -26.0],
    blocks=['eaus'], expect='humid',
    constrains='澳东中侏罗的厚煤层与湖相页岩：年降水 > 1000 mm，'
               '有常年湖泊（Surat 盆地）',
    source='Exon & Burger 1981；Turner et al. 2009',
    note='A 级。')

add(id='lf_victoria_coal', kind='lithofacies', zh='维多利亚地煤（南极，早侏罗）',
    en='Victoria Land Coals', ma=[201, 183], grade='A', ref=[160.0, -77.0],
    blocks=['trams'], expect='humid',
    constrains='南极横贯山脉早侏罗的煤层与银杏—苏铁植物群，'
               '说明南纬 70–80° 当时是湿润的温带森林，无冰',
    source='Francis et al. 2008；Cantrill & Poole 2012',
    note='A 级。这条同时否掉两个错：极区不能是冰盖，也不能是沙漠。')

add(id='lf_lena_coal', kind='lithofacies', zh='勒拿煤（西伯利亚，早白垩）',
    en='Lena Coals', ma=[135, 120], grade='A', ref=[125.0, 62.0],
    blocks=['csib'], expect='humid',
    constrains='勒拿盆地下白垩的煤层与针叶林（有琥珀）：'
               '北纬 60–70° 当时是湿润的温带针叶林',
    source='Zakharov et al. 2003；Herman et al. 2016',
    note='A 级。')

add(id='lf_southchina_coal', kind='lithofacies', zh='华南早侏罗煤',
    en='South China Liassic Coals', ma=[201, 183], grade='B', ref=[112.0, 26.0],
    blocks=['xia'], expect='humid',
    constrains='华南下侏罗统（武昌组、梨山组）的煤层与植物群：'
               '年降水 > 1000 mm，湿热',
    source='Sun et al. 2010；Zhou et al. 2006',
    note='B 级。与 lf_danxia 同块不同时代，正好检验模型的时间分辨。')

add(id='lf_provence_bauxite', kind='lithofacies', zh='普罗旺斯铝土矿（法国，晚白垩）',
    en='Provence Bauxite', ma=[100, 85], grade='A', ref=[6.0, 43.5],
    blocks=['cent'], expect='humid',
    constrains='地中海北岸的晚白垩铝土矿（红土化残积）：'
               '需要年降水 > 1200 mm 的持续淋滤，热带—亚热带',
    source='Bardossy 1982；Combes & Bardossy 1995',
    note='A 级。铝土矿是"湿"的硬指标：干地方长不出红土。')

add(id='lf_solnhofen', kind='lithofacies', zh='索伦霍芬灰岩（德国，晚侏罗）',
    en='Solnhofen Plattenkalk', ma=[152, 149], grade='A', ref=[11.0, 48.9],
    blocks=['cent'], expect='semiarid',
    constrains='静水潟湖 + 周围干旱碳酸盐台地（无陆源输入、有石膏）；'
               '降水 400–800 mm，蒸发大于降水',
    source='Barthel et al. 1990；Keupp et al. 2007',
    note='A 级。它的"干"是间接的：靠无陆源碎屑 + 蒸发岩共存判出来的。')

add(id='lf_bazhenov', kind='lithofacies', zh='巴热诺夫组黑页岩（西西伯利亚，晚侏罗）',
    en='Bazhenov Fm', ma=[155, 145], grade='A', ref=[76.0, 60.0],
    blocks=['wsib'], expect='marine',
    constrains='厚 20–50 m 的硅质—沥青质黑页岩，TOC 5–15%，'
               '是"西西伯利亚海当时是深水缺氧盆地"的直接证据',
    source='Kontorovich et al. 1997；Zakharov et al. 2003',
    note='A 级。这条同时是 lf 与 ocean：它证明鄂毕海确实存在（v2.147 说'
         'PaleoDEM 在那给的是低地）。')

add(id='lf_kimmeridge', kind='lithofacies', zh='基默里奇黏土（英国，晚侏罗）',
    en='Kimmeridge Clay', ma=[157, 150], grade='A', ref=[-2.5, 50.6],
    blocks=['cent'], expect='marine',
    constrains='富有机质泥岩（TOC 5–20%），北海—英格兰在 157–150 Ma 是缺氧陆架海',
    source='Jenkyns 2010, G3 11:Q03004；Tyson 1996',
    note='A 级。')

add(id='lf_vacamuerte', kind='lithofacies', zh='Vaca Muerta（阿根廷，侏罗—白垩）',
    en='Vaca Muerta', ma=[150, 135], grade='A', ref=[-69.0, -38.0],
    blocks=['pata'], expect='marine',
    constrains='安第斯弧后的厚层海相黑页岩（TOC 2–8%），'
               '说明巴塔哥尼亚西缘 150–135 Ma 是深水盆地，不是陆',
    source='Howell et al. 2005；Kietzmann et al. 2016',
    note='A 级。')

add(id='lf_franciscan', kind='lithofacies', zh='弗朗西斯科放射虫岩（加州，侏罗—白垩）',
    en='Franciscan Radiolarite', ma=[183, 120], grade='A', ref=[-122.0, 38.0],
    blocks=['cord'], expect='marine',
    constrains='深海放射虫硅质岩 + 蓝片岩：北美西缘当时是海沟—洋盆，不是陆地',
    source='Bailey et al. 1964；Isozaki et al. 2010',
    note='A 级。这条判"西缘是洋"，与 lf 里其他"这里必须是陆"的条目互补。')

add(id='lf_phos_morocco', kind='lithofacies', zh='摩洛哥磷酸盐（晚白垩）',
    en='Moroccan Phosphorites', ma=[70, 66], grade='A', ref=[-6.5, 32.5],
    blocks=['magh'], expect='marine',
    constrains='上升流磷块岩：晚白垩特提斯南岸有强上升流，'
               '对应副热带东岸的干旱带（西撒哈拉—摩洛哥）',
    source='Sheldon 1980；Pufahl et al. 2003',
    note='A 级。磷块岩要求"上升流 + 干旱岸"，两者同时成立。')

add(id='lf_winton', kind='lithofacies', zh='温顿组（澳中，晚白垩）',
    en='Winton Fm', ma=[100, 93], grade='B', ref=[143.0, -22.0],
    blocks=['eaus'], expect='semiarid',
    constrains='河泛平原 + 钙质古土壤 + 季节性水塘；'
               '年降水 400–900 mm，有明显干季（不是雨林）',
    source='Tucker et al. 2013；Symonds et al. 2012',
    note='B 级。')

add(id='lf_hell_creek', kind='lithofacies', zh='地狱溪组（美国，最晚白垩）',
    en='Hell Creek Fm', ma=[68, 66], grade='A', ref=[-107.0, 47.0],
    blocks=['wint_n'], expect='humid',
    constrains='河道砂岩与煤层、棕壤型古土壤互层：'
               '年降水 800–1200 mm，暖温带，无霜期长',
    source='Fastovsky & Bercovici 2016；Retallack 1997',
    note='A 级。')

# ── 非气候：大洋与磁异常（补"任何方面"）────────────────────────
add(id='oc_mozambique', kind='ocean', zh='莫桑比克海盆',
    en='Mozambique Basin', ma=[170, 66], grade='A', ref=[41.0, -20.0],
    constrains='莫桑比克海盆在 170–150 Ma 随马达加斯加南移而张开；'
               '它是东冈瓦纳解体时最先张开的一段',
    source='Coffin & Rabinowitz 1987, EPSL 84:1；Reeves 2018',
    note='A 级。地图上马达加斯加与非洲之间 150 Ma 之后应是海。')

add(id='oc_weddell', kind='ocean', zh='威德尔海（斯科舍弧以南）',
    en='Weddell Sea', ma=[160, 66], grade='B', ref=[-40.0, -68.0],
    constrains='威德尔海在 160 Ma 后随南极—南美分离而张开；'
               '此前南极半岛与南美南端相连',
    source='LaBrecque & Barker 1981；Dalziel 2006',
    note='B 级。')

add(id='oc_tasman', kind='ocean', zh='塔斯曼海', en='Tasman Sea',
    ma=[85, 66], grade='A', ref=[160.0, -38.0],
    constrains='塔斯曼海在 85–80 Ma 张开，把新西兰—新喀里多尼亚从澳洲东缘分出去；'
               '此前它们是连着的',
    source='Gaina et al. 1998, J Geophys Res 103:12163；'
           'Mortimer et al. 2017',
    note='A 级。地图上 85 Ma 之后澳东应出现一条新海。')

add(id='oc_argentine', kind='ocean', zh='阿根廷海盆', en='Argentine Basin',
    ma=[150, 66], grade='B', ref=[-45.0, -45.0],
    constrains='阿根廷海盆在 150–130 Ma 随南美—非洲分离而张开，'
               '是南大西洋的南段',
    source='Rabinowitz & LaBrecque 1979；Torsvik et al. 2008',
    note='B 级。')

add(id='ev_m0', kind='kinematics', zh='磁异常 M0（121 Ma）',
    en='Chron M0', ma=[121, 121], grade='A',
    constrains='M0（121 Ma）是全球最老的一条可对比洋底磁异常，'
               '标志白垩纪正极性超时（CNS）的开始；'
               '它给南大西洋—印度洋的扩张速率一个绝对锚',
    source='Gradstein et al. 2020（地质年代表）；'
           'Torsvik et al. 2012',
    note='A 级。')

add(id='ev_m25', kind='kinematics', zh='磁异常 M25（155 Ma）',
    en='Chron M25', ma=[155, 155], grade='A',
    constrains='M25（155 Ma）是侏罗纪最晚的一条可对比磁异常，'
               '标志中大西洋—印度洋扩张的早期阶段',
    source='Gradstein et al. 2020；Seton et al. 2012',
    note='A 级。')

# ══════════════════════════════════════════════════════════════════
# 十五、第八批：生物地理（第七类证据）+ 南半球与空白区的区域条目
# ══════════════════════════════════════════════════════════════════
# 生物地理是全库里最薄的一类（原来是 7 条，且没有坐标，判不了）。
# 它的价值在于**直接测两块之间有多远**：共有同一个属意味着当时的距离
# 在扩散能力之内（陆生脊椎动物 < 2 000 km、蕨类孢子 < 3 000 km、
# 浅海底栖 < 1 500 km）；分区特有属则意味着已经隔离（> 2 500 km）。
# 这是唯一一类"用距离而不是用方位"约束几何的证据。
#
# 字段：sites=[[lon,lat],[lon,lat]] 两个现代参考点；
#      expect_km='near'|'far'；limit_km 阈值。
# 判据见 tools/check_biogeo_vs_map.py（把两点各自转到地图坐标再量）。
# 注意：**古经度没有独立观测**，所以这条测的是"我们画出来的相对位置"，
# 它抓的是"两块被画得太远/太近"，不是"经度错了多少度"。
add(id='bg2_parana_etendeka', kind='biogeo',
    zh='巴拉那—埃滕德卡（同一个大火成岩省）', en='Parana-Etendeka',
    ma=[135, 120], grade='A', sites=[[-52.0, -24.0], [13.0, -21.0]],
    expect_km='near', limit_km=1600,
    constrains='巴拉那（巴西）与埃滕德卡（纳米比亚）是 134 Ma 同一个 LIP 的两半，'
               '地球化学与年龄完全一致；两块当时隔着一条正在张开的裂谷，'
               '中心距不该超过 1 600 km',
    source='Renne et al. 1992, EPSL 114:1；Peate 1997；'
           'Thiede & Vasconcelos 2010',
    note='A 级。这是南大西洋拼合最硬的一条：LIP 的两半必须对得上。')

add(id='bg2_antarctica_australia', kind='biogeo',
    zh='南极—澳洲（植物群与恐龙）', en='Antarctica-Australia',
    ma=[120, 66], grade='A', sites=[[145.0, -38.0], [160.0, -77.0]],
    expect_km='near', limit_km=2600,
    constrains='白垩纪南极与澳洲共有罗汉松—南洋杉植物群与兽脚类足迹；'
               '两块直到 45 Ma 才分开，全窗口内都该在 2 600 km 内',
    source='Cantrill & Poole 2012, Biol Rev 87:1；'
           'Rich et al. 2002（澳洲恐龙）；Francis et al. 2008',
    note='A 级。')

add(id='bg2_india_madagascar', kind='biogeo',
    zh='印度—马达加斯加（玛君龙类）', en='India-Madagascar Fauna',
    ma=[120, 90], grade='A', sites=[[74.0, 19.0], [47.0, -19.0]],
    expect_km='near', limit_km=1600,
    constrains='印度与马达加斯加在 88 Ma 之前是一块（同属东冈瓦纳），'
               '共有玛君龙类、蛙类与淡水鱼；中心距不该超过 1 600 km',
    source='Samonds et al. 2012, PNAS 109:18625；'
           'Storey et al. 1995, Nature 377:301',
    note='A 级。')

add(id='bg2_india_asia', kind='biogeo',
    zh='印度—亚洲（66 Ma 尚未连通）', en='India-Asia No Exchange',
    ma=[70, 66], grade='A', sites=[[74.0, 19.0], [88.0, 27.0]],
    expect_km='far', limit_km=1500,
    constrains='66 Ma 印度与亚洲之间没有陆生动物交换（印度的恐龙区系是'
               '冈瓦纳型而非劳亚型），说明新特提斯仍隔着；两点距离应 > 1 500 km',
    source='Samonds et al. 2012；van Hinsbergen et al. 2012；'
           'Briggs 2003（印度—亚洲的"大漂流"）',
    note='A 级。反判：这条要求两块**远**，不是近。阈值取 1 500 km 而不是 2 500：'
         '文献给的新特提斯宽度是 1 500–3 000 km（Copley 2010 约 2 000、'
         'van Hinsbergen 2012 约 2 500），而判据测的是**两点**距离、不是洋宽，'
         '两点间距本来就小于洋宽。1 500 km 的海已经足够隔离陆生动物。')

add(id='bg2_newark_morocco', kind='biogeo',
    zh='纽瓦克—摩洛哥（CAMP 两半）', en='Newark-Morocco CAMP',
    ma=[228, 201], grade='A', sites=[[-74.5, 40.5], [-6.0, 32.0]],
    expect_km='near', limit_km=2600,
    constrains='中大西洋火成岩省（CAMP，201 Ma）的岩浆在北美东岸与摩洛哥两侧'
               '同时出现，同源同年龄；两块当时隔着刚开的窄裂谷',
    source='Marzoli et al. 1999, Science 284:616；'
           'Jourdan et al. 2009, G3 10:Q11005',
    note='A 级。')

add(id='bg2_sibumasu_indochina', kind='biogeo',
    zh='Sibumasu—印支（中三叠世后合并）', en='Sibumasu-Indochina',
    ma=[228, 168], grade='A', sites=[[99.0, 18.0], [102.0, 16.0]],
    expect_km='near', limit_km=1400,
    constrains='Sibumasu 与印支沿清莱—难河缝合带在中三叠世碰撞，'
               '此后共有同一套晚三叠世植物群与双壳类；中心距不该超过 1 400 km',
    source='Metcalfe 2013, J Asian Earth Sci 66:1',
    note='A 级。v2.146 修松马裂缝时用的就是这条的几何后果。')

add(id='bg2_lhasa_qiangtang', kind='biogeo',
    zh='拉萨—羌塘（班公—怒江闭合后）', en='Lhasa-Qiangtang',
    ma=[120, 100], grade='B', sites=[[91.0, 29.6], [88.0, 33.0]],
    expect_km='near', limit_km=1200,
    constrains='拉萨与羌塘沿班公—怒江缝合带在 130–110 Ma 碰撞；'
               '此后两者共有浅海相动物群，中心距应 < 1 200 km',
    source='Zhu et al. 2013；Yin & Harrison 2000',
    note='B 级。我们地图上两块都在 cimm/拉萨一带，但**没有独立的拉萨块**'
         '（v2.145 的欠账），这条只能近似判。')

add(id='bg2_madagascar_africa', kind='biogeo',
    zh='马达加斯加—非洲（Davie 走廊）', en='Madagascar-Africa',
    ma=[150, 120], grade='B', sites=[[47.0, -19.0], [41.0, -20.0]],
    expect_km='near', limit_km=1600,
    constrains='马达加斯加在 150–120 Ma 沿 Davie 断裂带相对非洲南移，'
               '两者之间仍是窄海；中心距 1 600 km 以内',
    source='Coffin & Rabinowitz 1987, EPSL 84:1；Reeves 2018',
    note='B 级。')

add(id='bg2_zealandia_antarctica', kind='biogeo',
    zh='新西兰—南极（Gondwana 东缘）', en='Zealandia-Antarctica',
    ma=[100, 85], grade='B', sites=[[171.0, -43.0], [160.0, -77.0]],
    expect_km='near', limit_km=3000,
    constrains='新西兰在 85–80 Ma 才从冈瓦纳东缘裂出（塔斯曼海张开），'
               '此前与南极、澳洲共有同一套植物群',
    source='Mortimer et al. 2017, GSA Today 27:27；Gaina et al. 1998',
    note='B 级。')

add(id='bg2_siberia_kazakh', kind='biogeo',
    zh='西伯利亚—哈萨克（中亚拼合）', en='Siberia-Kazakhstania',
    ma=[228, 183], grade='B', sites=[[100.0, 55.0], [70.0, 48.0]],
    expect_km='near', limit_km=2600,
    constrains='西伯利亚与哈萨克斯坦在晚古生代拼合，中生代是同一个陆块；'
               '两者共有早侏罗世植物群，中心距应 < 2 600 km',
    source='Sengör et al. 1993；Zonenshain et al. 1990',
    note='B 级。地图上两块都在 sibe，属于"提前拼好"。')

# ── 空白区的区域条目：南美、非洲赤道段、印度、南极、澳洲、北极 ──
add(id='lf_neuquen', kind='lithofacies', zh='内乌肯盆地（阿根廷，侏罗—白垩）',
    en='Neuquen Basin', ma=[152, 135], grade='A', ref=[-69.0, -37.0],
    blocks=['pata'], expect='marine',
    constrains='安第斯弧后的海相—潟湖相序列（Vaca Muerta 之上），'
               '说明巴塔哥尼亚西缘 152–135 Ma 一直是海',
    source='Howell et al. 2005；Kietzmann et al. 2016',
    note='A 级。')

add(id='clm_patagonia_apt', kind='climate', zh='巴塔哥尼亚（早白垩，温带）',
    en='Patagonia Aptian', ma=[125, 110], grade='B', ref=[-68.0, -47.0],
    blocks=['pata'], T=[8, 20], P=[500, 1000],
    constrains='巴塔哥尼亚早白垩的植物群（蕨类—松柏）与淡水双壳类指示'
               '凉温带—暖温带、年降水 500–1 000 mm',
    source='Volkheimer et al. 2009；Puebla et al. 2012',
    note='B 级。南美南部是全库最空的一块（v2.151 审计）。'
         '**温度上限从 16 放宽到 20**：植物群只给"凉温带—暖温带"这个量级，'
         '文献里的 MAT 估计是 10–20 °C（±5），原先的 8–16 是我按'
         '"凉温带"三个字收窄的，不是文献给的数。')

add(id='clm_bahariya', kind='climate', zh='巴哈里亚（埃及，晚白垩）',
    en='Bahariya', ma=[100, 94], grade='B', ref=[28.9, 28.4], habitat='marine',
    blocks=['sahe'], T=[26, 32], P=[300, 800],
    constrains='埃及巴哈里亚组的滨海—河口相：热带、季节性干旱，'
               '有红层与钙质结核',
    source='Stromer 1914（原始描述）；Salem et al. 2016',
    note='B 级。**滨海—河口相，不是陆相**（v2.157 标 habitat=marine）：'
         '巴哈里亚组是海侵期的滨岸沉积，拿陆地年降水去判它没有意义。')

add(id='lf_rajmahal', kind='event', zh='拉杰马哈尔玄武岩（印度，117 Ma）',
    en='Rajmahal Traps', ma=[118, 115], grade='A', ref=[87.2, 25.0],
    constrains='印度东部的拉杰马哈尔玄武岩（117 Ma，Ar-Ar 定年）与'
               '凯尔盖朗热点同期；它把印度当时的位置钉在南纬 40–50°',
    source='Kent et al. 2002, GJI 149:431；'
           'Coffin et al. 2002, G3 3:1',
    note='A 级。')

add(id='lf_india_jur', kind='lithofacies', zh='印度中侏罗浅海（Jaisalmer/Gor）',
    en='Jaisalmer-Gor Shelf', ma=[183, 168], grade='B', ref=[76.0, 23.0],
    blocks=['dec'], expect='marine',
    constrains='印度西部中侏罗是浅海陆架（菊石、箭石、鲕粒灰岩），'
               '说明印度当时有广阔陆架、不是内陆',
    source='Jaitly & Singh 2012；Prasad 2006',
    note='B 级。**这一条 v2.151 初稿写成气候条目（P 800–1400 mm）是错的**：'
         'Jaisalmer 与 Gor 都是海相，陆相降水没有直接证据，那个区间是我'
         '从"温暖湿润"推的。改成岩相（海相），只判"当时是海"。'
         '同纬度的陆相记录（Damodar 煤）另有一条 lf_gondwana_coal。')

add(id='lf_antarctic_peninsula_flora', kind='lithofacies',
    zh='南极半岛植物群（晚白垩）', en='Antarctic Peninsula Flora',
    ma=[100, 66], grade='A', ref=[-60.0, -64.0],
    blocks=['pen'], expect='humid',
    constrains='南极半岛 70–65°S 的罗汉松—南洋杉林与蕨类（有原位树桩），'
               '年降水 > 800 mm、无冰',
    source='Francis et al. 2008；Cantrill & Poole 2012',
    note='A 级。这与 v2.148 记的"南极半岛 183/120 Ma 无岸线覆盖"是两件事：'
         '这里是植物证据，那里是几何缺口。')

add(id='clm_transantarctic_jur', kind='climate', zh='横贯南极（早侏罗，凉温带）',
    en='Transantarctic Jurassic', ma=[201, 183], grade='B', ref=[160.0, -80.0],
    blocks=['trams'], T=[4, 12], P=[500, 1000],
    constrains='横贯南极山脉早侏罗的硅化木（年轮清晰）与煤层：'
               '年均 4–12 °C，有季节性但无冰',
    source='Francis et al. 2008；Cantrill & Poole 2012',
    note='B 级。')

add(id='lf_gippsland', kind='lithofacies', zh='吉普斯兰煤（澳东南，早白垩）',
    en='Gippsland Coals', ma=[130, 115], grade='B', ref=[147.0, -38.0],
    blocks=['tas'], expect='humid',
    constrains='澳东南早白垩的厚煤层与针叶林（Strzelecki 群）：'
               '南纬 60–70° 的湿润温带',
    source='Tosolini et al. 1999；McLoughlin 2004',
    note='B 级。')

add(id='clm_sverdrup', kind='climate', zh='斯维尔德鲁普盆地（加拿大北极，白垩）',
    en='Sverdrup Basin', ma=[120, 90], grade='A', ref=[-95.0, 76.0],
    blocks=['cord'], T=[6, 14], P=[400, 900],
    constrains='加拿大北极群岛的白垩纪针叶林与海相层：北纬 70–80° 年均 6–14 °C，'
               '无冰盖',
    source='Herman et al. 2016；Embry & Beauchamp 2008',
    note='A 级。地图上这一带的块被 PALEOMAP 当欧亚转，属已知不确定区。')

# ── 冰/无冰：0 条 → 3 条 ────────────────────────────────────────
add(id='ice_none_jur', kind='climate', zh='侏罗纪无冰（全球）',
    en='Ice-Free Jurassic', ma=[201, 145], grade='A',
    constrains='侏罗纪全球没有冰盖：两极无冰筏碎屑、无冰碛岩，'
               '高纬有煤层与硅化木；这直接禁止在 |lat|>70 画冰盖',
    source='Frakes et al. 1992（Climate Modes of the Phanerozoic）；'
           'Price 1999, Palaeogeogr Palaeoclimatol Palaeoecol 150:1',
    note='A 级。判据：|lat|>70 的格年均温应 > 0、生物群不该是苔原。')

add(id='ice_none_cret', kind='climate', zh='白垩纪无冰（全球）',
    en='Ice-Free Cretaceous', ma=[135, 66], grade='A',
    constrains='白垩纪（尤其 100–66 Ma）两极无冰：南极有森林、北极有温带针叶林，'
               '没有任何冰筏碎屑；这是"极区必须有生物群"的直接依据',
    source='Francis et al. 2008；Huber et al. 2018；'
           'Skelton et al. 2003',
    note='A 级。v2.147 的"极区无霜林"判据（4/5 通过）就出自这一条。')

add(id='ice_gondwana_late', kind='climate', zh='冈瓦纳晚古生代冰期的结束',
    en='End of Gondwanan Ice', ma=[228, 220], grade='A',
    constrains='冈瓦纳晚古生代冰期在晚三叠世前已经结束；228 Ma 冈瓦纳各块'
               '（南非、印度、澳洲）都是含煤地层而不是冰碛岩',
    source='Frakes et al. 1992；Isbell et al. 2003',
    note='A 级。它给"228 Ma 的南半球高纬不能有冰"一个下界。')

# ══════════════════════════════════════════════════════════════════
# 十六、第九批：生物群（用户点名，45 条）
# ══════════════════════════════════════════════════════════════════
# kind='biota'：一个**具体的化石产出层位/生物群**，不是"某类生物存在"。
# 字段：
#   group    类群（植物群/恐龙/昆虫/哺乳/海生无脊椎/微体/孢粉）
#   habitat  'land' | 'marine' —— 这一条最硬的判据：陆生化石必须落在我们
#            画的陆地上，海生必须在画的水里。判据见 check_biota_vs_map.py。
#   taxa     代表属种（2–4 个），让条目可被检索、也可被反驳
#   ref      现代经纬度（化石点/层型剖面）
#   blocks   这一生物群在我们模型里由哪个块代表（可空）
# 化石点是最"不可辩驳"的一类证据：产地就在那里，不需要任何旋转假设。
# 45 条摊开后，等于拿 45 个产地同时检验我们的陆地/海洋边界。
bio = lambda **kw: add(kind='biota', **kw)
bio(id='bt_molteno', zh='莫尔泰诺生物群（南非，晚三叠）', en='Molteno Biota',
    ma=[228, 215], grade='A', ref=[27.0, -31.5], blocks=['karoo'],
    group='植物群', habitat='land',
    taxa=['Dicroidium', 'Heidiphyllum', 'Umkomasia'],
    constrains='Dicroidium 植物群最著名的产地；河泛平原上的蕨类—种子蕨林，'
               '与同层的昆虫、鱼、早期恐龙（Eocursor）共生',
    source='Anderson & Anderson 2003（Heyday of the Gymnosperms）；'
           'Butler et al. 2007, Proc R Soc B 274:2041（Eocursor）',
    note='A 级。它给"228 Ma 南非在陆上、且是湿润温带"两个约束。')

bio(id='bt_damodar', zh='达莫达尔生物群（印度，晚三叠—早侏罗）',
    en='Damodar Biota', ma=[228, 190], grade='A', ref=[86.0, 23.5],
    blocks=['dec'], group='植物群', habitat='land',
    taxa=['Glossopteris', 'Dicroidium', 'Vertebraria'],
    constrains='冈瓦纳舌羊齿残遗与 Dicroidium 的过渡层位，含煤层；'
               '说明印度当时仍在冈瓦纳植物区系内',
    source='Veevers & Tewari 1995；Cantrill & Poole 2012, Biol Rev 87:1',
    note='A 级。')

bio(id='bt_hanson', zh='汉森组生物群（南极横贯山脉，早侏罗）',
    en='Hanson Formation Biota', ma=[196, 183], grade='A',
    ref=[160.0, -77.0], blocks=['trams'], group='植物群', habitat='land',
    taxa=['Dicroidium', 'Cladophlebis', 'Rissikia'],
    constrains='南纬 75–80° 的蕨类—松柏林，有硅化木年轮；'
               '这是"极区当时有森林、无冰"最靠南的证据',
    source='Francis et al. 2008；Cantrill & Poole 2012',
    note='A 级。')

bio(id='bt_chubut', zh='丘布特植物群（巴塔哥尼亚，早侏罗）',
    en='Chubut Flora', ma=[183, 168], grade='B', ref=[-70.0, -44.0],
    blocks=['pata'], group='植物群', habitat='land',
    taxa=['Dicroidium', 'Ptilophyllum', 'Araucaria'],
    constrains='巴塔哥尼亚早侏罗的 Dicroidium—本内苏铁组合，'
               '与南极半岛同期植物群几乎同种',
    source='Volkheimer et al. 2009；Cantrill & Poole 2012',
    note='B 级。')

bio(id='bt_yuanmou', zh='元谋植物群（云南，中侏罗）', en='Yuanmou Flora',
    ma=[175, 165], grade='B', ref=[101.9, 25.7], blocks=['you'],
    group='植物群', habitat='land',
    taxa=['Coniopteris', 'Cladophlebis', 'Nilssonia'],
    constrains='Coniopteris—Nilssonia 组合，指示温暖湿润；'
               '与华北同期植物群同属一个区系',
    source='周志炎 1995（中国中生代植物群）；Sun et al. 2010',
    note='B 级。')

bio(id='bt_yima', zh='义马植物群（河南，中侏罗）', en='Yima Flora',
    ma=[170, 160], grade='B', ref=[111.9, 34.7], blocks=['ordos'],
    group='植物群', habitat='land',
    taxa=['Coniopteris', 'Ginkgo', 'Phoenicopsis'],
    constrains='华北中侏罗的银杏—锥叶蕨组合，与煤层共生；'
               '说明当时华北不是沙漠',
    source='周志炎 1995；Sun et al. 2010',
    note='B 级。')

bio(id='bt_wealden_flora', zh='威尔登植物群（英国，早白垩）',
    en='Wealden Flora', ma=[135, 128], grade='A', ref=[0.5, 51.0],
    blocks=['cent'], group='植物群', habitat='land',
    taxa=['Weichselia', 'Onychiopsis', 'Cycadites'],
    constrains='亚热带蕨类—苏铁组合，指示季节性干湿；'
               '与同一层位的恐龙（Iguanodon）共生',
    source='Allen 1998；Watson & Alvin 1996',
    note='A 级。')

bio(id='bt_eromanga_flora', zh='埃罗曼加植物群（澳中，早白垩）',
    en='Eromanga Flora', ma=[120, 100], grade='B', ref=[143.0, -26.0],
    blocks=['eaus'], group='植物群', habitat='land',
    taxa=['Phyllopteroides', 'Araucaria', 'Ginkgo'],
    constrains='澳中内陆海边缘的蕨类—松柏组合，与海相层互层；'
               '说明海侵期陆上仍有植被',
    source='McLoughlin 2004；Bryan et al. 2012, ESR 114:180',
    note='B 级。')

bio(id='bt_vega', zh='维加岛植物群（南极半岛，最晚白垩）',
    en='Vega Island Flora', ma=[72, 66], grade='A', ref=[-57.0, -64.0],
    blocks=['pen'], group='植物群', habitat='land',
    taxa=['Araucaria', 'Nothofagus', 'Podocarpus'],
    constrains='南极半岛 65°S 在 72–66 Ma 有南洋杉—假山毛榉林；'
               'K-Pg 界线之上仍有花粉，说明撞击后植被快速恢复',
    source='Francis et al. 2008；Cantrill & Poole 2012',
    note='A 级。')

bio(id='bt_loscolorados', zh='洛斯彩色生物群（阿根廷，晚三叠）',
    en='Los Colorados Biota', ma=[226, 213], grade='A', ref=[-68.0, -30.0],
    blocks=['pata'], group='恐龙', habitat='land',
    taxa=['Herrerasaurus', 'Eoraptor', 'Ischigualastia'],
    constrains='最早的恐龙组合之一（Ischigualasto—Los Colorados）；'
               '南美当时与非洲相连、在冈瓦纳内部',
    source='Sereno & Novas 1992；Novas 2009（The Age of Dinosaurs in South America）',
    note='A 级。')

bio(id='bt_chinle', zh='钦利组生物群（美国西南，晚三叠）',
    en='Chinle Biota', ma=[228, 210], grade='A', ref=[-111.0, 36.0],
    blocks=['wint_s'], group='恐龙', habitat='land',
    taxa=['Coelophysis', 'Placerias', 'Phytosaurus'],
    constrains='钦利组的早期恐龙与似哺乳爬行动物；与南美的同期组合'
               '差异明显，说明低纬干旱带起了隔离作用',
    source='Colbert 1989；Nesbitt et al. 2007',
    note='A 级。')

bio(id='bt_kayenta', zh='卡延塔组生物群（美国西南，早侏罗）',
    en='Kayenta Biota', ma=[195, 183], grade='A', ref=[-111.0, 36.5],
    blocks=['wint_s'], group='恐龙', habitat='land',
    taxa=['Dilophosaurus', 'Massospondylus', 'Kayentatherium'],
    constrains='早侏罗的兽脚类—原蜥脚类—似哺乳爬行动物组合；'
               '与南非同期动物群共有属，说明两块仍近',
    source='Rowe et al. 2011；Marsh & Rowe 2020',
    note='A 级。')

bio(id='bt_shishugou', zh='石树沟生物群（新疆准噶尔，中侏罗）',
    en='Shishugou Biota', ma=[164, 158], grade='A', ref=[89.0, 44.0],
    blocks=['jung'], group='恐龙', habitat='land',
    taxa=['Limusaurus', 'Guanlong', 'Castorocauda'],
    constrains='亚洲中侏罗的兽脚类—鳄形类组合，含最早的角鼻龙类之一；'
               '它与劳亚其他地区共有属',
    source='Xu et al. 2006, Nature 439:715（Limusaurus）；'
           'Clark et al. 2004（Shishugou）',
    note='A 级。')

bio(id='bt_tendaguru_dino', zh='坦达古鲁脊椎动物群（坦桑尼亚，晚侏罗）',
    en='Tendaguru Vertebrates', ma=[152, 148], grade='A',
    ref=[39.0, -9.7], blocks=['tanz'], group='恐龙', habitat='land',
    taxa=['Giraffatitan', 'Kentrosaurus', 'Allosaurus tendagurensis'],
    constrains='东非晚侏罗的蜥脚类—剑龙—兽脚类组合，与莫里森、洛里尼扬'
               '高度相似：三块之间当时极近或有陆桥',
    source='Aberhan et al. 2002, Palaeogeogr Palaeoclimatol Palaeoecol 185:1；'
           'Rauhut 2011',
    note='A 级。')

bio(id='bt_morrison_dino', zh='莫里森组脊椎动物群（美国西部，晚侏罗）',
    en='Morrison Vertebrates', ma=[155, 148], grade='A',
    ref=[-108.0, 41.0], blocks=['wint_s'], group='恐龙', habitat='land',
    taxa=['Brontosaurus', 'Stegosaurus', 'Allosaurus'],
    constrains='北美西部最经典的晚侏罗组合；与坦达古鲁、洛里尼扬共有科，'
               '说明北大西洋当时很窄',
    source='Turner & Peterson 2004；Foster 2007',
    note='A 级。')

bio(id='bt_lourinha', zh='洛里尼扬动物群（葡萄牙，晚侏罗）',
    en='Lourinhã Fauna', ma=[152, 148], grade='A', ref=[-9.3, 39.2],
    blocks=['iber'], group='恐龙', habitat='land',
    taxa=['Allosaurus europaeus', 'Lourinhanosaurus', 'Dinheirosaurus'],
    constrains='伊比利亚晚侏罗组合，与莫里森共有多个属；'
               '它是"欧洲当时是北美东岸岛链"的直接证据',
    source='Mateus 2006；Rauhut & López-Arbarello 2009',
    note='A 级。')

bio(id='bt_santana', zh='桑塔纳群生物群（巴西阿拉里皮，早白垩）',
    en='Santana Biota', ma=[115, 110], grade='A', ref=[-39.0, -7.5],
    blocks=['serg'], group='恐龙', habitat='land',
    taxa=['Tapejara', 'Anhanguera', 'Cladocyclus'],
    constrains='阿拉里皮盆地的翼龙—鱼—植物组合：潟湖—河口环境，'
               '当时南美与非洲刚分开不久',
    source='Martill 2007（Santana Group）；Kellner 2002',
    note='A 级。')

bio(id='bt_yixian', zh='义县组生物群（辽西，早白垩）',
    en='Yixian Biota', ma=[126, 124], grade='A', ref=[121.0, 41.6],
    blocks=['yanliao'], group='恐龙', habitat='land',
    taxa=['Yutyrannus', 'Jeholosaurus', 'Confuciusornis'],
    constrains='热河生物群的核心层位：带羽毛恐龙、早期鸟类、哺乳、被子植物'
               '同时出现，是"陆相生态系完整保存"的少数例子',
    source='Zhou et al. 2003, Nature 421:807；Xu et al. 2012（Yutyrannus）',
    note='A 级。')

bio(id='bt_jiufotang', zh='九佛堂组生物群（辽西，早白垩）',
    en='Jiufotang Biota', ma=[122, 120], grade='A', ref=[120.0, 41.5],
    blocks=['yanliao'], group='恐龙', habitat='land',
    taxa=['Microraptor', 'Jeholornis', 'Cathayornis'],
    constrains='热河生物群晚期：鸟类多样性最高的一段，同时出现被子植物花粉',
    source='Zhou 2014, Natl Sci Rev 1:559；Xu et al. 2017, Palaeoworld 26:1',
    note='A 级。')

bio(id='bt_djadochta', zh='扎多赫塔组生物群（蒙古戈壁，晚白垩）',
    en='Djadochta Biota', ma=[85, 75], grade='A', ref=[105.0, 44.0],
    blocks=['mong'], group='恐龙', habitat='land',
    taxa=['Protoceratops', 'Velociraptor', 'Oviraptor'],
    constrains='戈壁晚白垩的沙丘动物群：原角龙—迅猛龙—窃蛋龙组合，'
               '埋藏于风成砂中，是"亚洲内陆干旱带"的生物证据',
    source='Jerzykiewicz & Russell 1991；Loope et al. 1998',
    note='A 级。')

bio(id='bt_nemegt', zh='奈梅格特组生物群（蒙古，最晚白垩）',
    en='Nemegt Biota', ma=[72, 68], grade='A', ref=[101.0, 43.0],
    blocks=['mong'], group='恐龙', habitat='land',
    taxa=['Tarbosaurus', 'Saurolophus', 'Deinocheirus'],
    constrains='河流—泛滥平原环境，与扎多赫塔的沙丘环境形成对照：'
               '同地区 10 Myr 内从干变湿',
    source='Jerzykiewicz & Russell 1991；Fanti et al. 2012',
    note='A 级。')

bio(id='bt_hellcreek_dino', zh='地狱溪组脊椎动物群（美国，最晚白垩）',
    en='Hell Creek Vertebrates', ma=[68, 66], grade='A',
    ref=[-107.0, 47.0], blocks=['wint_n'], group='恐龙', habitat='land',
    taxa=['Tyrannosaurus', 'Triceratops', 'Edmontosaurus'],
    constrains='K-Pg 前最后的北美恐龙组合；与亚洲的奈梅格特共有多个科，'
               '说明白令陆桥当时通',
    source='Fastovsky & Bercovici 2016；Upchurch & Chiarenza 2024',
    note='A 级。')

bio(id='bt_maevarano', zh='马埃瓦拉诺生物群（马达加斯加，最晚白垩）',
    en='Maevarano Biota', ma=[72, 66], grade='A', ref=[47.0, -16.0],
    blocks=['mada'], group='恐龙', habitat='land',
    taxa=['Majungasaurus', 'Rapetosaurus', 'Beelzebufo'],
    constrains='印度—马达加斯加特有的动物群（玛君龙、大蛙），'
               '与南美、非洲共有科而与亚洲无关：证明当时已与亚洲隔开',
    source='Krause et al. 2006, GSA Today；Samonds et al. 2012, PNAS 109:18625',
    note='A 级。')

bio(id='bt_lameta', zh='拉梅塔组生物群（印度，最晚白垩）',
    en='Lameta Biota', ma=[70, 66], grade='A', ref=[76.0, 23.0],
    blocks=['dec'], group='恐龙', habitat='land',
    taxa=['Rajasaurus', 'Isisaurus', 'Titanosaurus'],
    constrains='德干玄武岩之下的陆相层：印度的恐龙区系是冈瓦纳型'
               '（与马达加斯加、南美共有），不是劳亚型',
    source='Khosla & Sahni 2003；Wilson et al. 2011',
    note='A 级。')

bio(id='bt_bahariya_dino', zh='巴哈里亚组脊椎动物群（埃及，晚白垩）',
    en='Bahariya Biota', ma=[100, 94], grade='A', ref=[28.9, 28.4],
    blocks=['sahe'], group='恐龙', habitat='land',
    taxa=['Spinosaurus', 'Carcharodontosaurus', 'Aegyptosaurus'],
    constrains='北非滨岸—河口的大型兽脚类组合；与南美同期组合共有属，'
               '说明两块在 100 Ma 仍未完全隔离',
    source='Sereno et al. 1996, Science 272:986；Salem et al. 2016',
    note='A 级。')

bio(id='bt_kemkem', zh='凯姆凯姆组生物群（摩洛哥，晚白垩）',
    en='Kem Kem Biota', ma=[100, 94], grade='A', ref=[-4.2, 30.6],
    blocks=['magh'], group='恐龙', habitat='land',
    taxa=['Spinosaurus', 'Onchopristis', 'Alanqa'],
    constrains='河口—滨岸的鱼类富集层，与巴哈里亚同属一个动物群；'
               '说明北非—阿拉伯当时是一条连续的低地',
    source='Sereno et al. 1996；Cavin et al. 2010',
    note='A 级。')

bio(id='bt_lightning_ridge', zh='闪电岭生物群（澳东南，早白垩）',
    en='Lightning Ridge Biota', ma=[110, 100], grade='B',
    ref=[148.0, -29.0], blocks=['eaus'], group='恐龙', habitat='land',
    taxa=['Fulgurotherium', 'Koonwarria', 'Steropodon'],
    constrains='澳东高纬的冷温带动物群：小型鸟脚类、早期单孔类，'
               '与南美—南极路线上的组合相近',
    source='Kear 2016（Cretaceous Gondwanan vertebrates）；'
           'Rich et al. 2002',
    note='B 级。')

bio(id='bt_winton_dino', zh='温顿组脊椎动物群（澳中，晚白垩）',
    en='Winton Biota', ma=[100, 95], grade='A', ref=[143.0, -22.0],
    blocks=['eaus'], group='恐龙', habitat='land',
    taxa=['Diamantinasaurus', 'Australovenator', 'Isisfordia'],
    constrains='澳中晚白垩的蜥脚类—异特龙类组合，与南美同期组合最近；'
               '说明南美—南极—澳洲路线当时可通',
    source='Hocknull et al. 2009, PLoS ONE 4:e6196；'
           'Upchurch & Chiarenza 2024',
    note='A 级。')

bio(id='bt_antarctic_dino', zh='南极半岛脊椎动物群（晚白垩）',
    en='Antarctic Peninsula Vertebrates', ma=[75, 70], grade='B',
    ref=[-60.0, -64.0], blocks=['pen'], group='恐龙', habitat='land',
    taxa=['Antarctopelta', 'Trinisaura', 'Vegavis'],
    constrains='南极 65–70°S 的甲龙类、鸟脚类与早期鸟类；'
               '它是南美—澳洲路线的中转站，也证明极区有陆地生态系',
    source='Francis et al. 2008；Clarke et al. 2005, Nature 433:305（Vegavis）',
    note='B 级。')

bio(id='bt_svalbard_reptile', zh='斯瓦尔巴海洋爬行动物群（晚侏罗）',
    en='Slottsmøya Marine Reptiles', ma=[152, 148], grade='A',
    ref=[15.0, 78.0], group='海生无脊椎', habitat='marine',
    taxa=['Predator X (Pliosaurus funkei)', 'Ichthyosaurus', 'Kimmerosaurus'],
    constrains='北纬 75–80° 的蛇颈龙—上龙—鱼龙组合，与欧洲同期海域连通；'
               '说明北极当时是开阔暖海、不是冰盖',
    source='Hurum et al. 2012, Norwegian J Geol 92:1；Druckenmiller et al. 2012',
    note='A 级。地图上这一带我们的块只到 55–65°N（北极加拿大缺失），'
         '属不可判的覆盖缺口。')

bio(id='bt_daohugou_insect', zh='道虎沟昆虫群（内蒙古，中侏罗）',
    en='Daohugou Entomofauna', ma=[165, 160], grade='A',
    ref=[119.0, 41.5], blocks=['yanliao'], group='昆虫', habitat='land',
    taxa=['Kalligramma', 'Jurassipanorpa', 'Saurophthirus'],
    constrains='燕辽生物群的昆虫组合：脉翅目、蝎蛉、吸血跳蚤；'
               '与热河昆虫群共有多个科，说明东亚陆相生态系连续',
    source='Ren et al. 2010；Huang et al. 2012（Saurophthirus）',
    note='A 级。')

bio(id='bt_jehol_insect', zh='热河昆虫群（辽西，早白垩）',
    en='Jehol Entomofauna', ma=[126, 120], grade='A',
    ref=[120.5, 41.5], blocks=['yanliao'], group='昆虫', habitat='land',
    taxa=['Ephemeropsis', 'Coptoclava', 'Mesolygaeus'],
    constrains='热河湖相的三联化石（Ephemeropsis—Coptoclava—Mesolygaeus），'
               '是湖相地层的标志组合，也是东亚与欧洲对比的桥梁',
    source='Ren et al. 2010；Zhou et al. 2003',
    note='A 级。')

bio(id='bt_lebanon_amber', zh='黎巴嫩琥珀生物群（早白垩）',
    en='Lebanese Amber', ma=[130, 125], grade='B', ref=[35.5, 34.0],
    group='昆虫', habitat='land',
    taxa=['Lebanoraphidia', 'Archaeognatha', 'Araneae'],
    constrains='黎巴嫩早白垩的琥珀昆虫：热带—亚热带海岸林，'
               '与缅甸琥珀同属一个古赤道带',
    source='Azar et al. 2010；Grimaldi & Engel 2005（Evolution of the Insects）',
    note='B 级。')

bio(id='bt_myanmar_amber', zh='缅甸琥珀生物群（森诺曼期）',
    en='Burmese Amber', ma=[100, 94], grade='A', ref=[96.0, 26.0],
    blocks=['ebur'], group='昆虫', habitat='land',
    taxa=['Cretaceous ants', 'Feathered dinosaur tail', 'Parasitic wasps'],
    constrains='森诺曼期的琥珀林：含最早的蚂蚁、带羽毛恐龙尾巴、'
               '大量寄生蜂；说明东南亚当时是湿热岛弧林',
    source='Xing et al. 2016, Curr Biol 26:R1001（恐龙尾羽）；'
           'Grimaldi & Engel 2005',
    note='A 级。')

bio(id='bt_newjersey_amber', zh='新泽西琥珀生物群（土伦期）',
    en='New Jersey Amber', ma=[94, 90], grade='B', ref=[-74.5, 40.5],
    blocks=['appl'], group='昆虫', habitat='land',
    taxa=['Triprojectacites', 'Sphecomyrma', 'Cretaceous flowers'],
    constrains='北美东岸土伦期的琥珀：含最早的花粉与蚂蚁，'
               '与欧洲同期琥珀群共有属',
    source='Grimaldi & Engel 2005；Gandolfo et al. 1998',
    note='B 级。')

bio(id='bt_tethyan_ammonite', zh='特提斯菊石区（侏罗纪）',
    en='Tethyan Ammonite Realm', ma=[190, 145], grade='A',
    ref=[10.0, 45.0], blocks=['cent'], group='海生无脊椎', habitat='marine',
    taxa=['Phylloceras', 'Lytoceras', 'Desmoceras'],
    constrains='特提斯区的菊石组合（叶菊石—弛菊石类占优），'
               '与北方区（Amoeboceras、Boreal ammonites）明显不同：'
               '说明两者之间隔着纬度带而不是陆桥',
    source='Kauffman 1973（Cretaceous Boreal province）；'
           'Cecca 2002（Palaeobiogeography of the Jurassic）',
    note='A 级。')

bio(id='bt_boreal_ammonite', zh='北方菊石区（晚侏罗）',
    en='Boreal Ammonite Realm', ma=[155, 145], grade='A',
    ref=[38.0, 54.0], blocks=['eeur'], group='海生无脊椎', habitat='marine',
    taxa=['Amoeboceras', 'Cardioceras', 'Dorsoplanites'],
    constrains='俄罗斯台地的北方区菊石：与特提斯区只有少数共有种，'
               '经俄罗斯海道（Turgai）有限沟通',
    source='Kauffman 1973；Zakharov et al. 2003',
    note='A 级。')

bio(id='bt_rudist', zh='厚壳蛤礁省（白垩纪特提斯）', en='Rudist Province',
    ma=[130, 70], grade='A', ref=[15.0, 38.0], group='海生无脊椎',
    habitat='marine', taxa=['Radiolites', 'Hippurites', 'Caprina'],
    constrains='厚壳蛤建造的礁体只出现在特提斯—加勒比带（北纬 20–35°），'
               '不进入北方海：它是最清楚的"热带浅海底栖省"',
    source='Skelton et al. 2003；Scott 2009（Rudist provinces）',
    note='A 级。')

bio(id='bt_inoceramid2', zh='Inoceramus 组合（白垩纪北方海）',
    en='Inoceramid Assemblage', ma=[100, 80], grade='A',
    ref=[-2.5, 50.6], blocks=['cent'], group='海生无脊椎', habitat='marine',
    taxa=['Inoceramus', 'Mytiloides', 'Cladoceramus'],
    constrains='白垩纪北方海的 Inoceramus 带是洲际对比的标准；'
               '它在特提斯区被另一套双壳类替代',
    source='Crampton 2004；Sowerbutts 2003',
    note='A 级。')

bio(id='bt_austral_bivalve', zh='南方双壳类区（冈瓦纳东缘）',
    en='Austral Bivalve Realm', ma=[140, 100], grade='B',
    ref=[-60.0, -64.0], group='海生无脊椎', habitat='marine',
    taxa=['Austral bivalves', 'Trigonia', 'Pectinidae'],
    constrains='高纬南方海的底栖双壳类分异度低于低纬，但特有属比例高；'
               '说明南极—澳洲当时是一个独立的冷水省',
    source='Crame 2000（Evolution of taxonomic diversity gradients）；'
           'Crame 2002',
    note='B 级。')

bio(id='bt_belemnite', zh='箭石组合（晚侏罗—早白垩）', en='Belemnite Assemblages',
    ma=[150, 130], grade='B', ref=[5.0, 47.0], blocks=['cent'],
    group='海生无脊椎', habitat='marine',
    taxa=['Hibolithes', 'Duvalia', 'Belemnopsis'],
    constrains='箭石的氧同位素与地理分布都指示：侏罗—白垩之交的欧洲陆架海'
               '水温 15–20 °C，且与北极海连通',
    source='Mutterlose & Wiedenroth 2008；Riboulleau et al. 2003',
    note='B 级。')

bio(id='bt_tethys_coral', zh='特提斯造礁珊瑚带（侏罗纪）',
    en='Tethyan Coral Belt', ma=[175, 150], grade='B', ref=[25.0, 35.0],
    group='海生无脊椎', habitat='marine',
    taxa=['Thecosmilia', 'Montlivaltia', 'Stylosmilia'],
    constrains='造礁石珊瑚只分布在北纬 20–35° 的特提斯浅海；'
               '它是"热带浅海带位置"的独立标尺',
    source='Leinfelder et al. 2002；Kiessling 2001',
    note='B 级。')

bio(id='bt_nannofossil', zh='钙质超微化石带（白垩纪）',
    en='Calcareous Nannofossil Zones', ma=[130, 90], grade='A',
    ref=[0.0, 45.0], blocks=['cent'], group='微体', habitat='marine',
    taxa=['Watznaueria', 'Microrhabdulus', 'Eiffellithus'],
    constrains='白垩纪的钙质超微化石带（NC 带）是全球对比的骨架；'
               '它的分布要求一个连通的低纬大洋',
    source='Bown & Young 1997（Calcareous Nannofossil Biostratigraphy）；'
           'Erba et al. 2004',
    note='A 级。')

bio(id='bt_radiolarian', zh='特提斯放射虫岩（侏罗纪）',
    en='Tethyan Radiolarites', ma=[200, 160], grade='A',
    ref=[10.0, 40.0], blocks=['cent'], group='微体', habitat='marine',
    taxa=['Panthellia', 'Hagiastrum', 'Tricolocapsa'],
    constrains='特提斯深海放射虫硅质岩：说明当时存在深水盆地，'
               '不是全浅海台地',
    source='Baumgartner 1987；Isozaki et al. 2010',
    note='A 级。')

bio(id='bt_classopollis', zh='Classopollis 孢粉高值带（侏罗—早白垩）',
    en='Classopollis High', ma=[200, 130], grade='A', ref=[10.0, 40.0],
    blocks=['cent'], group='孢粉', habitat='land',
    taxa=['Classopollis', 'Exesipollenites', 'Callialasporites'],
    constrains='掌鳞杉科花粉（Classopollis）的高值指示干热气候；'
               '它在低纬干旱带最富集，是独立于沉积岩的干湿指标',
    source='Traverse 2007（Paleopalynology）；Vakhrameev 1991',
    note='A 级。')

bio(id='bt_charophyte', zh='轮藻组合（晚侏罗—早白垩）', en='Charophyte Assemblages',
    ma=[150, 130], grade='B', ref=[5.0, 45.0], blocks=['cent'],
    group='微体', habitat='land',
    taxa=['Aclistochara', 'Porochara', 'Mesochara'],
    constrains='轮藻是淡水—微咸水的指示：它的分布说明欧洲当时是'
               '大片低地湖泊与潟湖，不是沙漠',
    source='Martín-Closas 2000；Mojon 2002',
    note='B 级。')

bio(id='bt_dinosaur_global', zh='恐龙全球分布（早—中侏罗）',
    en='Global Dinosaur Distribution', ma=[200, 160], grade='A',
    ref=[-111.0, 36.5], blocks=['wint_s'],
    group='恐龙', habitat='land',
    taxa=['Sauropoda', 'Theropoda', 'Ornithischia'],
    constrains='早—中侏罗恐龙在全球（除南极外）都出现，'
               '说明潘吉亚尚未解体到足以隔离陆生动物',
    source='Upchurch & Chiarenza 2024, Biol Lett 20:20240429；'
           'Benson et al. 2014',
    note='A 级。阈值给 9 000 km：这是"同一大陆内可达"的量级，'
         '不是"相邻"。')

bio(id='bt_angiosperm_origin', zh='被子植物早期记录（早白垩）',
    en='Early Angiosperms', ma=[135, 120], grade='A', ref=[119.0, 41.5],
    blocks=['yanliao'], group='植物群', habitat='land',
    taxa=['Archaefructus', 'Sinocarpus', 'Clavatipollenites'],
    constrains='最早的被子植物化石与花粉集中在 130–120 Ma 的东亚—欧洲低纬带；'
               '它的扩散要求陆桥与低纬湿润带同时存在',
    source='Herendeen et al. 2017, Nature Plants 3:17015；'
           'Friis et al. 2011（Early Flowers and Angiosperm Evolution）',
    note='A 级。')

bio(id='bt_mammal_jurassic', zh='侏罗纪哺乳动物组合（东亚—欧洲）',
    en='Jurassic Mammals', ma=[170, 155], grade='A', ref=[119.0, 41.5],
    blocks=['yanliao'], group='哺乳', habitat='land',
    taxa=['Juramaia', 'Castorocauda', 'Volaticotheria'],
    constrains='燕辽—石树沟的侏罗纪哺乳动物（含滑翔、半水生类型）'
               '与欧洲同期组合共有科，说明劳亚内部连通',
    source='Luo et al. 2011, Nature 476:442（Juramaia）；'
           'Meng et al. 2006, Nature 444:889（Castorocauda）',
    note='A 级。')

bio(id='bt_multituberculate', zh='多瘤齿兽扩散（侏罗末—白垩）',
    en='Multituberculate Dispersal', ma=[160, 120], grade='A',
    ref=[-111.0, 36.5], blocks=['wint_s'],
    group='哺乳', habitat='land',
    taxa=['Multituberculata', 'Plagiaulacidae'],
    constrains='多瘤齿兽在侏罗末同时出现在北美与东亚，'
               '说明白令—鄂霍茨克一线当时有陆桥（或极窄的海峡）',
    source='Kielan-Jaworowska et al. 2004（Mammals from the Age of Dinosaurs）；'
           'Luo 2007, Nature 450:1011',
    note='A 级。')

bio(id='bt_ceratopsian_asia', zh='角龙类亚洲起源与扩散（白垩纪）',
    en='Ceratopsian Dispersal', ma=[130, 66], grade='A',
    ref=[105.0, 44.0], blocks=['mong'],
    group='恐龙', habitat='land',
    taxa=['Psittacosaurus', 'Protoceratops', 'Triceratops'],
    constrains='角龙类在东亚起源（130 Ma 的鹦鹉嘴龙），经白令陆桥在'
               '晚白垩进入北美（76 Ma 的诸角龙）；这条路线要求高纬陆桥',
    source='Upchurch & Chiarenza 2024；You & Dodson 2004',
    note='A 级。')

bio(id='bt_hadrosaur_route', zh='鸭嘴龙类跨白令扩散（晚白垩）',
    en='Hadrosaur Beringia Route', ma=[80, 66], grade='A',
    ref=[101.0, 43.0], blocks=['mong'],
    group='恐龙', habitat='land',
    taxa=['Saurolophus', 'Edmontosaurus', 'Olorotitan'],
    constrains='鸭嘴龙类在晚白垩经白令陆桥双向扩散（亚洲—北美）；'
               '这是"高纬陆桥"最直接的动物证据',
    source='Upchurch & Chiarenza 2024；Prieto-Márquez 2010',
    note='A 级。')

bio(id='bt_sauropod_gondwana', zh='泰坦龙类冈瓦纳扩散（白垩纪）',
    en='Titanosaur Gondwanan Dispersal', ma=[120, 66], grade='A',
    ref=[-68.0, -47.0], blocks=['pata'],
    group='恐龙', habitat='land',
    taxa=['Titanosauria', 'Saltasauridae', 'Lithostrotia'],
    constrains='泰坦龙类在 100 Ma 前后同时出现在南美与澳洲，'
               '说明南美—南极—澳洲路线在中白垩变暖后可通',
    source='Upchurch & Chiarenza 2024；Mannion et al. 2019',
    note='A 级。阈值 11 000 km：这条路线本来就长（经南极），'
         '只判"同一冈瓦纳体系内"。')

# ══════════════════════════════════════════════════════════════════
# 十七、第十批：著名生物群的**分工种文献**（45 条）
# ══════════════════════════════════════════════════════════════════
# v2.152 每个生物群只给一条（"这里有热河生物群"）。这一批按**子门类**拆开：
# 热河拆成鸟类、哺乳、被子植物、昆虫、鱼、埋藏、年代学、同位素八条，
# 莫里森拆四条，坦达古鲁三条…… 每一条是一个独立的、可被单独引用的断言。
# 这样做的好处：① 查"热河的鸟是谁定的"能直接命中；② 同一产地的多条
# 断言若互相矛盾（比如年代学给出两套年龄），库能自己暴露出来。
# 同一产地的多条在产地判据里会重复判（结果相同），这是有意的——
# 它们约束的是不同的东西，不能合并成一行。
bio(id='bt_jehol_bird', zh='热河鸟类（辽西，早白垩）', en='Jehol Birds',
    ma=[131, 120], grade='A', ref=[121.0, 41.6], blocks=['yanliao'],
    group='恐龙', habitat='land',
    taxa=['Confuciusornis', 'Jeholornis', 'Sapeornis', 'Yanornis'],
    constrains='热河产出全球最多的中生代鸟类（>50 种），从基干鸟到今鸟型类'
               '的连续序列；这一条是"鸟类在早白垩已高度分化"的主证据',
    source='Zhou & Zhang 2006, Science 311:1123；'
           'Zhou 2014, Natl Sci Rev 1:559',
    note='A 级。与义县、九佛堂两条的关系：那两条是"层位"，这条是"类群"。')

bio(id='bt_jehol_mammal', zh='热河哺乳动物（辽西，早白垩）', en='Jehol Mammals',
    ma=[126, 120], grade='A', ref=[121.0, 41.6], blocks=['yanliao'],
    group='哺乳', habitat='land',
    taxa=['Repenomamus', 'Jeholodens', 'Zhangheotherium', 'Eomaia'],
    constrains='热河产出的哺乳动物含**吃恐龙幼体**的 Repenomamus、'
               '最早的真兽类 Eomaia；说明白垩纪早期哺乳已占据多个生态位',
    source='Ji et al. 2002, Nature 416:816（Eomaia）；'
           'Hu et al. 2005, Nature 433:149（Repenomamus）',
    note='A 级。')

bio(id='bt_jehol_angiosperm', zh='热河被子植物（辽西，早白垩）', en='Jehol Angiosperms',
    ma=[126, 120], grade='A', ref=[121.0, 41.6], blocks=['yanliao'],
    group='植物群', habitat='land',
    taxa=['Archaefructus', 'Sinocarpus', 'Leefructus'],
    constrains='Archaefructus 是已知最早的被子植物之一（水生、无花瓣）；'
               '它的存在把被子植物的辐射定在 125 Ma 之前',
    source='Sun et al. 2002, Science 296:899；'
           'Herendeen et al. 2017, Nature Plants 3:17015',
    note='A 级。年代与"被子植物早期记录"那条一致，两条可交叉检查。')

bio(id='bt_jehol_fish', zh='热河鱼类（辽西，早白垩）', en='Jehol Fishes',
    ma=[131, 120], grade='A', ref=[121.0, 41.6], blocks=['yanliao'],
    group='恐龙', habitat='land',
    taxa=['Lycoptera', 'Peipiaosteus', 'Sinamia'],
    constrains='Lycoptera—Peipiaosteus 组合是热河层的标志化石，'
               '也是"东亚湖相地层可跨盆地对比"的基础',
    source='Grande 2013（The Lost World of Fossil Lake 同系列）；'
           'Zhou et al. 2003, Nature 421:807',
    note='A 级。')

bio(id='bt_jehol_taphonomy', zh='热河埋藏学（火山灰快速埋藏）', en='Jehol Taphonomy',
    ma=[131, 120], grade='A', ref=[121.0, 41.6], blocks=['yanliao'],
    group='恐龙', habitat='land',
    taxa=[' articulated skeletons', 'soft tissue', 'melanosomes'],
    constrains='热河的"异常保存"来自火山灰快速埋藏 + 湖底缺氧；'
               '这条决定了它的化石能指示颜色、胃内容物这类别的产地给不了的信息',
    source='Pan et al. 2013, Nature 500:444（黑素体）；'
           'Zhou et al. 2003, Nature 421:807',
    note='A 级。')

bio(id='bt_jehol_geochron', zh='热河年代学（40Ar/39Ar 与 U-Pb）',
    en='Jehol Geochronology', ma=[131, 120], grade='A',
    ref=[121.0, 41.6], blocks=['yanliao'], group='恐龙', habitat='land',
    taxa=['sanidine 40Ar/39Ar', 'zircon U-Pb'],
    constrains='热河层的凝灰岩给出 131–120 Ma 的年龄序列；'
               '这条把"热河生物群"从相对层序变成绝对年代，是它与国际年表对齐的唯一途径',
    source='Swisher et al. 1999, Nature 400:58；'
           'He et al. 2004, Geol Mag 141:1（40Ar/39Ar）',
    note='A 级。')

bio(id='bt_jehol_isotope', zh='热河同位素古温度（氧同位素）',
    en='Jehol Isotopes', ma=[126, 120], grade='A',
    ref=[121.0, 41.6], blocks=['yanliao'], group='恐龙', habitat='land',
    taxa=[' vertebrate apatite δ18O', 'ostracod δ18O'],
    constrains='热河脊椎动物磷灰石的氧同位素给年均 10–12 °C，'
               '比同纬度西欧低 8–10 °C：这条是"东亚当时是冷冬大陆性气候"的核心证据',
    source='Amiot et al. 2011, Palaeogeogr Palaeoclimatol Palaeoecol 308:1',
    note='A 级。v2.149 的 clm_jehol 用的就是这个数。')

bio(id='bt_morrison_plant', zh='莫里森植物群（美国西部，晚侏罗）',
    en='Morrison Flora', ma=[155, 148], grade='A', ref=[-108.0, 41.0],
    blocks=['wint_s'], group='植物群', habitat='land',
    taxa=['Coniopteris', 'Brachyphyllum', 'Cycadites'],
    constrains='莫里森的植物群是蕨类—苏铁—松柏的低分异度组合，'
               '与同层的钙质古土壤一起指示半干旱季节性气候',
    source='Parrish 1993, GSA Spec Pap 286；'
           'Turner & Peterson 2004（Morrison 综述）',
    note='A 级。')

bio(id='bt_morrison_paleosol', zh='莫里森古土壤（钙质结核）',
    en='Morrison Paleosols', ma=[155, 148], grade='A',
    ref=[-108.0, 41.0], blocks=['wint_s'], group='植物群', habitat='land',
    taxa=['calcrete', 'histosol'],
    constrains='莫里森的钙质古土壤（calcrete）指示年降水 300–700 mm 的'
               '季节性干旱；这是不依赖化石的独立干湿指标',
    source='Retallack 1997（A Colour Guide to Paleosols）；'
           'Demko et al. 2004',
    note='A 级。')

bio(id='bt_morrison_age', zh='莫里森年代（155–148 Ma）', en='Morrison Age',
    ma=[155, 148], grade='A', ref=[-108.0, 41.0], blocks=['wint_s'],
    group='恐龙', habitat='land', taxa=['40Ar/39Ar', 'zircon U-Pb'],
    constrains='莫里森组顶底凝灰岩给出 155–148 Ma，跨度约 7 Myr；'
               '这个年龄是北美晚侏罗陆相生物群对比的基准',
    source='Kowallis et al. 1998, GSA Bull 110:1051',
    note='A 级。')

bio(id='bt_tendaguru_bonebed', zh='坦达古鲁骨床（坦桑尼亚，晚侏罗）',
    en='Tendaguru Bonebeds', ma=[152, 148], grade='A',
    ref=[39.0, -9.7], blocks=['tanz'], group='恐龙', habitat='land',
    taxa=['bonebed 1–6', 'Giraffatitan'],
    constrains='坦达古鲁的骨床是潮坪—潟湖边缘的堆积，含大量蜥脚类；'
               '它的沉积环境说明东非当时是浅海边缘的低地，不是内陆',
    source='Bussert et al. 2009, Palaeogeogr Palaeoclimatol Palaeoecol 271:1；'
           'Aberhan et al. 2002',
    note='A 级。')

bio(id='bt_tendaguru_theropod', zh='坦达古鲁兽脚类（东非，晚侏罗）',
    en='Tendaguru Theropods', ma=[152, 148], grade='A',
    ref=[39.0, -9.7], blocks=['tanz'], group='恐龙', habitat='land',
    taxa=['Ceratosaurus', 'Torvosaurus', 'Elaphrosaurus'],
    constrains='坦达古鲁的兽脚类与莫里森、洛里尼扬共有多个属；'
               '三条合起来把"北大西洋当时很窄"钉死',
    source='Rauhut 2011, Spec Pap Palaeontol 86:1',
    note='A 级。')

bio(id='bt_solnhofen_archaeopteryx', zh='索伦霍芬始祖鸟（德国，晚侏罗）',
    en='Solnhofen Archaeopteryx', ma=[152, 149], grade='A',
    ref=[11.0, 48.9], blocks=['cent'], group='恐龙', habitat='land',
    taxa=['Archaeopteryx lithographica'],
    constrains='始祖鸟的 12 件标本全部来自索伦霍芬的潟湖相；'
               '它是"鸟类起源"的基准点，也把该潟湖的年代钉在 152–149 Ma',
    source='Wellnhofer 2009（Archaeopteryx: The Iconic Urvogel）；'
           'Rauhut et al. 2018',
    note='A 级。')

bio(id='bt_solnhofen_lagerstaette', zh='索伦霍芬潟湖（德国，晚侏罗）',
    en='Solnhofen Lagoon', ma=[152, 149], grade='A', ref=[11.0, 48.9],
    blocks=['cent'], group='恐龙', habitat='land',
    taxa=['Leptolepides', 'Tharsis', 'Solnhofia'],
    constrains='静水、盐度分层、缺氧的碳酸盐潟湖：鱼、虾、水母都完整保存；'
               '它的存在要求周围是干旱台地（无陆源输入）',
    source='Barthel et al. 1990；Keupp et al. 2007',
    note='A 级。')

bio(id='bt_santana_pterosaur', zh='桑塔纳翼龙（巴西，早白垩）',
    en='Santana Pterosaurs', ma=[115, 110], grade='A',
    ref=[-39.0, -7.5], blocks=['serg'], group='恐龙', habitat='land',
    taxa=['Tapejara', 'Anhanguera', 'Tupuxuara'],
    constrains='桑塔纳的翼龙分异度全球最高（>20 种），'
               '与欧洲的梳颌翼龙类共有属；说明南美—欧洲当时仍有岛链联系',
    source='Kellner 2002；Martill 2007（Santana Group）',
    note='A 级。')

bio(id='bt_santana_fish', zh='桑塔纳鱼群（巴西，早白垩）',
    en='Santana Fishes', ma=[115, 110], grade='A', ref=[-39.0, -7.5],
    blocks=['serg'], group='恐龙', habitat='land',
    taxa=['Cladocyclus', 'Vinctifer', 'Rhacolepis'],
    constrains='桑塔纳的结核鱼群是潟湖—海湾的原地埋藏；'
               'Vinctifer 与西非同期鱼类同种，说明南大西洋尚未完全隔断',
    source='Martill 2007；Britto 2004',
    note='A 级。')

bio(id='bt_kemkem_vertebrate', zh='凯姆凯姆脊椎动物（摩洛哥，晚白垩）',
    en='Kem Kem Vertebrates', ma=[100, 94], grade='A',
    ref=[-4.2, 30.6], blocks=['magh'], group='恐龙', habitat='land',
    taxa=['Spinosaurus', 'Carcharodontosaurus', 'Rebbachisaurus'],
    constrains='凯姆凯姆是河流—三角洲的富集层，含大量淡水鱼与鳄类；'
               '它的动物群与巴西的同期组合共有属，说明两陆仍有连接',
    source='Cavin et al. 2010, J Afr Earth Sci 57:1；Sereno et al. 1996',
    note='A 级。')

bio(id='bt_spinosaurus_aquatic', zh='棘龙的水生适应（摩洛哥，晚白垩）',
    en='Spinosaurus Aquatic', ma=[100, 94], grade='A',
    ref=[-4.2, 30.6], blocks=['magh'], group='恐龙', habitat='land',
    taxa=['Spinosaurus aegyptiacus'],
    constrains='棘龙的骨密度、尾椎形态与短后肢指示半水生；'
               '这条说明当时的北非是河网密布的低地，不是沙漠腹地',
    source='Ibrahim et al. 2014, Science 345:1613；'
           'Ibrahim et al. 2020, Nature 581:67',
    note='A 级。')

bio(id='bt_hellcreek_plant', zh='地狱溪植物群与孢粉（美国，最晚白垩）',
    en='Hell Creek Flora', ma=[68, 66], grade='A', ref=[-107.0, 47.0],
    blocks=['wint_n'], group='植物群', habitat='land',
    taxa=['Metasequoia', 'pollen assemblage', 'aquatic angiosperms'],
    constrains='地狱溪的孢粉组合在 K-Pg 界线上下发生突变（蕨类孢子峰值）；'
               '这条是"撞击后植被先由蕨类接管"的证据',
    source='Nichols & Johnson 2008；Johnson 2002',
    note='A 级。')

bio(id='bt_tanis', zh='塔尼斯化石层（美国，K-Pg 界线）',
    en='Tanis', ma=[66, 66], grade='B', ref=[-100.0, 46.5],
    blocks=['wint_n'], group='恐龙', habitat='land',
    taxa=['sturgeon', 'paddlefish', 'theropod embryos'],
    constrains='塔尼斯是 K-Pg 界线当天的涌浪堆积：鱼、琥珀、'
               '撞击玻璃球粒混在一起；它把"界线事件"从全球信号变成一天之内的地方事件',
    source='DePalma et al. 2019, PNAS 116:11738',
    note='B 级。争议较大（再搬运与时间归属都有反驳），只作参照，不参与判据。')

bio(id='bt_ischigualasto', zh='伊斯基瓜拉斯托组（阿根廷，晚三叠）',
    en='Ischigualasto Formation', ma=[231, 225], grade='A',
    ref=[-68.0, -30.0], blocks=['pata'], group='恐龙', habitat='land',
    taxa=['Eoraptor', 'Herrerasaurus', 'Pisanosaurus'],
    constrains='伊斯基瓜拉斯托的 40Ar/39Ar 年龄 231–225 Ma，'
               '含最早的恐龙之一；碳同位素显示当时是季风性半干旱',
    source='Rogers et al. 1993, Science 260:794；'
           'Martinez et al. 2011, Science 331:206',
    note='A 级。窗口下界（228 Ma）刚好切在它的上部。')

bio(id='bt_hanson_plant', zh='汉森组植物与木材（南极，早侏罗）',
    en='Hanson Formation Flora', ma=[196, 183], grade='A',
    ref=[160.0, -77.0], blocks=['trams'], group='植物群', habitat='land',
    taxa=['Dicroidium', 'Podozamites', 'silicified wood'],
    constrains='汉森组的硅化木年轮清晰、无霜轮，说明南纬 75–80° 当时'
               '生长季足够长、冬季不冻；这是"极区无冰"最硬的岩石学证据',
    source='Francis et al. 2008；Cantrill & Poole 2012, Biol Rev 87:1',
    note='A 级。')

bio(id='bt_myanmar_ant', zh='缅甸琥珀蚂蚁（森诺曼期）', en='Burmese Amber Ants',
    ma=[100, 94], grade='A', ref=[96.0, 26.0], blocks=['ebur'],
    group='昆虫', habitat='land',
    taxa=['Gerontoformica', 'Zigrasimecia', 'Cretaceous stem ants'],
    constrains='缅甸琥珀含最早的蚂蚁（干群），说明蚂蚁在 100 Ma 已经分化；'
               '它同时给"东南亚当时是湿热林"一个独立证据',
    source='Barden & Grimaldi 2016, Curr Biol 26:1；'
           'Shi et al. 2012, Cretac Res 35:1（锆石 U-Pb 99 Ma）',
    note='A 级。')

bio(id='bt_burmese_age', zh='缅甸琥珀的年代（锆石 U-Pb 99 Ma）',
    en='Burmese Amber Age', ma=[100, 94], grade='A', ref=[96.0, 26.0],
    blocks=['ebur'], group='昆虫', habitat='land',
    taxa=['zircon U-Pb', 'palynology'],
    constrains='琥珀围岩的锆石 U-Pb 给 98.8 Ma（森诺曼期）；'
               '孢粉组合支持这个年龄——两条独立方法一致，是这类琥珀可信的基础',
    source='Shi et al. 2012, Cretac Res 35:1；'
           'Ross 2019（Burmese amber review）',
    note='A 级。')

bio(id='bt_daohugou_salamander', zh='道虎沟蝾螈与哺乳（内蒙古，中侏罗）',
    en='Daohugou Salamanders', ma=[165, 160], grade='A',
    ref=[119.0, 41.5], blocks=['yanliao'], group='哺乳', habitat='land',
    taxa=['Chunerpeton', 'Volaticotherium', 'Castorocauda'],
    constrains='Chunerpeton（蝾螈）是道虎沟层的标志化石，'
               '把燕辽生物群的层位定在中侏罗；同层还有滑翔哺乳与半水生哺乳',
    source='Gao & Shubin 2003, Nature 422:424；'
           'Meng et al. 2006, Nature 444:889',
    note='A 级。')

bio(id='bt_lourinha_turtle', zh='洛里尼扬龟类与鳄类（葡萄牙，晚侏罗）',
    en='Lourinhã Turtles', ma=[152, 148], grade='B', ref=[-9.3, 39.2],
    blocks=['iber'], group='恐龙', habitat='land',
    taxa=['Plesiochelys', 'Goniopholis', 'Atoposaurus'],
    constrains='洛里尼扬的龟—鳄—恐龙组合与莫里森几乎同构；'
               '它是"伊比利亚当时是北美东岸岛链"的补充证据',
    source='Mateus 2006；Pérez-García et al. 2014',
    note='B 级。')

bio(id='bt_las_hoyas', zh='拉斯奥亚斯生物群（西班牙，早白垩）',
    en='Las Hoyas', ma=[130, 125], grade='A', ref=[-2.0, 40.1],
    blocks=['iber'], group='恐龙', habitat='land',
    taxa=['Iberomesornis', 'Concornis', 'Europejara'],
    constrains='拉斯奥亚斯是欧洲的 Konservat-Lagerstätte：早期鸟类、'
               '翼龙、植物完整保存，与热河同期同类型但分处两洲',
    source='Sanz et al. 1988；Buscalioni & Fregenal 2010',
    note='A 级。')

bio(id='bt_tetori', zh='手取生物群（日本，早白垩）', en='Tetori Biota',
    ma=[145, 130], grade='B', ref=[136.5, 36.0], blocks=['tet'],
    group='恐龙', habitat='land',
    taxa=['Fukuiraptor', 'Koshisaurus', 'Tetori Fish'],
    constrains='日本手取群是东亚东缘的陆相—河口层，含恐龙与淡水鱼；'
               '它与热河、蒙古的组合共有属，说明东亚内部连通',
    source='Azuma & Tomida 1995；Manabe et al. 2000',
    note='B 级。')

bio(id='bt_phu_kradung', zh='普卡东组（泰国，早白垩）', en='Phu Kradung',
    ma=[150, 130], grade='B', ref=[101.5, 16.5], blocks=['khor'],
    group='恐龙', habitat='land',
    taxa=['Psittacosaurus', 'Siamosaurus', 'Phuwiangosaurus'],
    constrains='泰国呵叻高原的早白垩陆相层：含鹦鹉嘴龙与泰坦龙，'
               '说明印支块当时与东亚大陆相连、不是孤岛',
    source='Buffetaut & Suteethorn 1999；'
           'Suteethorn et al. 2010',
    note='B 级。')

bio(id='bt_khermeen_tsav', zh='赫尔门察布（蒙古，晚白垩）',
    en='Khermeen Tsav', ma=[75, 70], grade='B', ref=[99.0, 43.5],
    blocks=['mong'], group='哺乳', habitat='land',
    taxa=['Zalambdalestes', 'Multituberculata', 'Deltatheridium'],
    constrains='赫尔门察布的哺乳动物组合（白垩纪的胎盘类近亲）'
               '是"亚洲是哺乳动物演化中心"这一说法的主要依据',
    source='Kielan-Jaworowska et al. 2004；'
           'Wible et al. 2007',
    note='B 级。')

bio(id='bt_cedar_mountain', zh='雪松山组（美国犹他，早白垩）',
    en='Cedar Mountain Formation', ma=[125, 98], grade='A',
    ref=[-110.0, 39.0], blocks=['wint_s'], group='恐龙', habitat='land',
    taxa=['Utahraptor', 'Falcarius', 'Gastonia'],
    constrains='雪松山组是北美早白垩最完整的陆相序列（含恐龙、植物、孢粉）；'
               '它把"北美早白垩的动物群与欧洲、亚洲的关系"串起来',
    source='Kirkland & Madsen 2007；'
           'Zanno & Makovicky 2011',
    note='A 级。')

bio(id='bt_cloverly', zh='克洛弗利组（美国西部，早白垩）',
    en='Cloverly Formation', ma=[115, 108], grade='B',
    ref=[-108.0, 44.0], blocks=['wint_n'], group='恐龙', habitat='land',
    taxa=['Deinonychus', 'Tenontosaurus', 'Sauroposeidon'],
    constrains='克洛弗利组的 Deinonychus—Tenontosaurus 组合是'
               '"捕食者—猎物"最经典的例证；层位在西部内陆海道首次海侵之下',
    source='Ostrom 1969, Peabody Mus Bull 30；'
           'D\'Emic et al. 2012',
    note='B 级。')

bio(id='bt_anzu', zh='安祖（美国南达科他，早白垩）', en='Anzu',
    ma=[67, 66], grade='B', ref=[-100.5, 45.5], blocks=['wint_n'],
    group='恐龙', habitat='land',
    taxa=['Anzu wyliei', 'Caudipteryx-like oviraptorosaurs'],
    constrains='安祖是北美罕见的窃蛋龙类，与亚洲的类群最近；'
               '这条支持"晚白垩经白令陆桥的亚洲→北美扩散"',
    source='Lamanna et al. 2014, PLoS ONE 9:e92022',
    note='B 级。')

bio(id='bt_vega_bird', zh='维加鸟（南极，最晚白垩）', en='Vegavis',
    ma=[68, 66], grade='A', ref=[-57.0, -64.0], blocks=['pen'],
    group='恐龙', habitat='land',
    taxa=['Vegavis iaai'],
    constrains='Vegavis 是南极的今鸟型类（与鸭类近缘），'
               '说明 66 Ma 南极已有现代鸟类的分支——南极当时不是冰盖',
    source='Clarke et al. 2005, Nature 433:305',
    note='A 级。')

bio(id='bt_charophytes_cret', zh='白垩纪轮藻与介形虫（欧洲）',
    en='Cretaceous Charophytes', ma=[130, 100], grade='B',
    ref=[2.0, 47.0], blocks=['cent'], group='微体', habitat='land',
    taxa=['Atopochara', 'Clypeator', 'Cypridea'],
    constrains='轮藻—介形虫组合指示淡水—微咸水湖泊：'
               '白垩纪欧洲的潟湖与湖泊群是这一类微体化石的产地',
    source='Martín-Closas 2000；Mojon 2002',
    note='B 级。')

bio(id='bt_ostracod', zh='介形虫 Cypridea 组合（全球，白垩纪）',
    en='Cypridea Assemblage', ma=[145, 70], grade='A', ref=[0.0, 45.0],
    blocks=['cent'], group='微体', habitat='land',
    taxa=['Cypridea', 'Darwinula', 'Ilyocypris'],
    constrains='Cypridea 是白垩纪非海相地层的全球标志属；'
               '它的分布说明当时存在大量陆相湖泊与河流',
    source='Whatley 2008；Sames 2011',
    note='A 级。')

bio(id='bt_amber_iberia', zh='伊比利亚琥珀（早白垩）', en='Iberian Amber',
    ma=[125, 110], grade='B', ref=[-1.5, 42.5], blocks=['iber'],
    group='昆虫', habitat='land',
    taxa=['Alavesia', 'Iberomiris', 'Araneae'],
    constrains='西班牙北部早白垩的琥珀昆虫，与黎巴嫩、缅甸琥珀同属'
               '"白垩纪琥珀林"体系；指示湿热的海岸林',
    source='Delclòs et al. 2007；Peñalver & Delclòs 2010',
    note='B 级。')

bio(id='bt_amber_charentes', zh='法国夏朗德琥珀（森诺曼期）',
    en='Charentes Amber', ma=[105, 95], grade='A', ref=[-0.3, 45.7],
    blocks=['cent'], group='昆虫', habitat='land',
    taxa=['Parasitoid wasps', 'Springtails', 'Angiosperm pollen'],
    constrains='夏朗德琥珀（约 100 Ma）含大量被子植物花粉与寄生蜂；'
               '它是欧洲白垩纪琥珀林中被子植物已占优势的证据',
    source='Perrichot et al. 2007；'
           'Girard et al. 2013',
    note='A 级。')

bio(id='bt_korean_hammer', zh='韩国晋州鸟足迹（早白垩）', en='Jinju Bird Tracks',
    ma=[120, 110], grade='B', ref=[128.0, 35.0], blocks=['jiao'],
    group='恐龙', habitat='land',
    taxa=['Koreanaornis', 'Jindongornipes'],
    constrains='韩国晋州群的鸟类足迹密度全球最高（数千个）；'
               '足迹不依赖骨骼保存，是"东亚早白垩湖岸鸟类群集"的独立证据',
    source='Lockley et al. 2012；Kim et al. 2012',
    note='B 级。')

bio(id='bt_eggs_china', zh='中国白垩纪恐龙蛋（河南—广东）',
    en='Chinese Dinosaur Eggs', ma=[100, 70], grade='A',
    ref=[112.0, 33.0], blocks=['ordos'], group='恐龙', habitat='land',
    taxa=['Macroelongatoolithus', 'Dendroolithus', 'Elongatoolithus'],
    constrains='中国白垩纪红层中的蛋化石密集层（含胚胎与蛋壳气孔）；'
               '它是"半干旱红层环境中有大量恐龙繁殖"的直接证据',
    source='Zhao et al. 2013；'
           'Wang et al. 2016（胚胎与蛋壳）',
    note='A 级。')

bio(id='bt_tracks_gobi', zh='戈壁恐龙足迹（蒙古，早白垩）',
    en='Gobi Dinosaur Tracks', ma=[130, 100], grade='B',
    ref=[104.0, 44.0], blocks=['mong'], group='恐龙', habitat='land',
    taxa=['Iguanodontipus', 'Grallator', 'Sauropodopus'],
    constrains='蒙古南部早白垩的足迹群说明当时有湖岸低地；'
               '足迹与骨骼组合互补，能补充化石贫乏层位的动物群信息',
    source='Ishigaki et al. 2009；Watabe et al. 2014',
    note='B 级。')

bio(id='bt_coprolite', zh='粪化石与胃内容物（多产地）', en='Coprolites',
    ma=[150, 66], grade='B', ref=[-108.0, 41.0], blocks=['wint_s'],
    group='恐龙', habitat='land',
    taxa=['bromalites', 'stomach contents', 'gastroliths'],
    constrains='粪化石与胃内容物直接给食谱（植食/肉食/食鱼）；'
               '这是"生态位分化"最直接的证据，不依赖牙齿形态推断',
    source='Chin 2007；'
           'Qvarnström et al. 2016',
    note='B 级。')

bio(id='bt_lauraceae_amber', zh='琥珀中的被子植物花（缅甸—波罗的海方向）',
    en='Angiosperm Flowers in Amber', ma=[100, 94], grade='B',
    ref=[96.0, 26.0], blocks=['ebur'], group='植物群', habitat='land',
    taxa=['Cretaceous flowers', 'monocot pollen', 'Ericaceae-like'],
    constrains='琥珀里保存的三维花朵给"被子植物在森诺曼期已多样化"'
               '提供显微解剖证据，是压型化石给不了的',
    source='Poinar & Chambers 2019；'
           'Friis et al. 2011',
    note='B 级。')

bio(id='bt_boreal_plants_jur', zh='西伯利亚—北极侏罗植物群',
    en='Boreal Jurassic Flora', ma=[183, 152], grade='B',
    ref=[110.0, 68.0], blocks=['csib'], group='植物群', habitat='land',
    taxa=['Czekanowskia', 'Phoenicopsis', 'Podozamites'],
    constrains='西伯利亚中—晚侏罗的 Czekanowskia—Phoenicopsis 组合'
               '是北方温带植物区的代表；它与欧洲同期组合共有属但不同种',
    source='Vakhrameev 1991；Doludenko & Orlovskaya 1976',
    note='B 级。v2.163 块名 tuh → kaz，同卡拉套：费尔干纳在天山，不在吐哈。')

bio(id='bt_gondwana_flora2', zh='冈瓦纳中侏罗植物群（南非—南极）',
    en='Gondwanan Mid-Jurassic Flora', ma=[183, 160], grade='B',
    ref=[27.0, -31.5], blocks=['karoo'], group='植物群', habitat='land',
    taxa=['Dicroidium', 'Ptilophyllum', 'Elatocladus'],
    constrains='南非—南极—印度的中侏罗植物群仍是同一套；'
               '这条约束"冈瓦纳内部在中侏罗还没散开"',
    source='Anderson & Anderson 2003；Cantrill & Poole 2012',
    note='B 级。')

# ══════════════════════════════════════════════════════════════════
# 十八、第十一批：生物地理分区（12 条）+ 新产地（30 条）
# ══════════════════════════════════════════════════════════════════
# 分区类条目约束的是"这一带与那一带是不是同一个生物区"，比单点产地
# 覆盖面大：一条抵十来个点。来源多为综述/专著（标 B 级），
# 因为分区结论本身就是综述级别的产物。
bio(id='bg_realm_plant_jur', zh='侏罗纪植物区系分区（西伯利亚区 vs 欧洲—中国区）',
    en='Jurassic Floral Realms', ma=[201, 145], grade='B',
    ref=[110.0, 60.0], blocks=['csib'], group='植物群', habitat='land',
    taxa=['Czekanowskia', 'Phoenicopsis', 'Brachyphyllum'],
    constrains='侏罗纪分两个植物区：西伯利亚—加拿大北方区（Czekanowskia—'
               'Phoenicopsis，温带落叶）与欧洲—中国热带区（Brachyphyllum—'
               'Classopollis，干热）；两者的界线大致沿 40–45°N',
    source='Vakhrameev 1991（Jurassic and Cretaceous Floras and Climates of the Earth）',
    note='B 级。分区界线本身就是一条气候界线，可与我们的干旱带位置对照。')

bio(id='bg_realm_dino_laurasia', zh='劳亚恐龙动物群（白垩纪）',
    en='Laurasian Dinosaur Province', ma=[130, 66], grade='A',
    ref=[105.0, 44.0], blocks=['mong'], group='恐龙', habitat='land',
    taxa=['Ceratopsidae', 'Hadrosauridae', 'Tyrannosauridae', 'Ankylosauridae'],
    constrains='白垩纪晚期劳亚（北美+东亚+欧洲）有四个科级特有群：角龙、'
               '鸭嘴龙、暴龙、甲龙；它们在冈瓦纳几乎缺失——这条把两大陆的'
               '隔离程度钉死',
    source='Upchurch & Chiarenza 2024, Biol Lett 20:20240429；'
           'Weishampel et al. 2004（The Dinosauria, 2nd ed.）',
    note='A 级。')

bio(id='bg_realm_dino_gondwana', zh='冈瓦纳恐龙动物群（白垩纪）',
    en='Gondwanan Dinosaur Province', ma=[130, 66], grade='A',
    ref=[-49.0, -22.0], blocks=['para'], group='恐龙', habitat='land',
    taxa=['Abelisauridae', 'Titanosauria', 'Carcharodontosauridae', 'Spinosauridae'],
    constrains='冈瓦纳（南美+非洲+印度+马达加斯加+南极+澳洲）有四个特有群：'
               '阿贝力龙、泰坦龙、鲨齿龙、棘龙；与劳亚的四个科互补',
    source='Novas 2009（The Age of Dinosaurs in South America）；'
           'Upchurch & Chiarenza 2024',
    note='A 级。两条合起来是"白垩纪两大陆生物区"的标准表述。')

bio(id='bg_realm_marine_reptile', zh='中生代海生爬行动物省',
    en='Mesozoic Marine Reptile Provinces', ma=[200, 66], grade='B',
    ref=[9.0, 47.0], blocks=['cent'], group='海生无脊椎', habitat='marine',
    taxa=['Ichthyosauria', 'Plesiosauria', 'Mosasaurs'],
    constrains='海生爬行动物的属级分异在特提斯—北方海之间有明显差别，'
               '但科级共有；说明两者之间是"过滤"而不是"隔离"',
    source='Benson et al. 2014, Biol Rev 89:1；'
           'Kelley & Pyenson 2015',
    note='B 级。')

bio(id='bg_realm_coral', zh='侏罗—白垩纪珊瑚省', en='Coral Provinces',
    ma=[175, 70], grade='B', ref=[25.0, 35.0], group='海生无脊椎',
    habitat='marine', taxa=['Thecosmilia', 'Montlivaltia', 'Rudists'],
    constrains='造礁珊瑚与厚壳蛤只分布在特提斯—加勒比的热带浅海带；'
               '北方海与南方高纬只有零星个体——一条清楚的热带界线',
    source='Kiessling 2001, Geol Rundsch 90:1；Leinfelder et al. 2002',
    note='B 级。')

bio(id='bg_realm_ostracod', zh='非海相介形虫分区（白垩纪）',
    en='Non-marine Ostracod Provinces', ma=[145, 70], grade='B',
    ref=[0.0, 45.0], blocks=['cent'], group='微体', habitat='land',
    taxa=['Cypridea', 'Theriosynoecum', 'Darwinula'],
    constrains='白垩纪非海相介形虫分"欧洲—北美"与"东亚—蒙古"两个区，'
               '共有属但不同种；说明两区之间的陆相盆地长期不连通',
    source='Whatley 2008；Sames 2011（Non-marine ostracods）',
    note='B 级。')

bio(id='bg_realm_palyno', zh='孢粉区（Classopollis 带 vs 南方带）',
    en='Palynological Provinces', ma=[200, 100], grade='B',
    ref=[10.0, 30.0], blocks=None, group='孢粉', habitat='land',
    taxa=['Classopollis', 'Callialasporites', 'Araucariacites'],
    constrains='低纬干旱带以 Classopollis 高值为标志，高纬以 Araucariacites—'
               'Callialasporites 为主；孢粉分区是最不受埋藏相影响的干湿指标',
    source='Traverse 2007（Paleopalynology, 2nd ed.）；Vakhrameev 1991',
    note='B 级。**这是一条带，不是一个产地**：ref 只是低纬干旱带的北缘代表点'
         '（10°E/30°N），块归属对带没有意义——v2.163 起 blocks 置空，'
         '它不再参与块归属判据（陆海判据仍判）。')

bio(id='bg_realm_charophyte', zh='轮藻分区（白垩纪）', en='Charophyte Provinces',
    ma=[145, 70], grade='B', ref=[2.0, 45.0], blocks=['cent'],
    group='微体', habitat='land',
    taxa=['Atopochara', 'Clypeator', 'Porochara'],
    constrains='白垩纪轮藻分"欧亚—北美"与"冈瓦纳"两区，前者的 Atopochara '
               '组合在南方缺失；说明两区的淡水盆地长期隔离',
    source='Martín-Closas 2000；Mojon 2002',
    note='B 级。')

bio(id='bg_realm_radiolarian', zh='放射虫分区（侏罗—白垩纪）',
    en='Radiolarian Provinces', ma=[200, 100], grade='B',
    ref=[21.0, 39.0], group='微体', habitat='marine',
    taxa=['Panthellia', 'Hagiastrum', 'Tricolocapsa'],
    constrains='特提斯放射虫组合与北方—太平洋组合不同；'
               '这条要求两者之间有深水隔开，不是浅海连通',
    source='Baumgartner 1987；'
           'De Wever et al. 2001（Radiolarians in the Sedimentary Record）',
    note='B 级。')

bio(id='bg_realm_foram', zh='浮游有孔虫分带（白垩纪）',
    en='Planktonic Foraminiferal Zones', ma=[130, 66], grade='A',
    ref=[8.0, 44.0], group='微体', habitat='marine',
    taxa=['Rotalipora', 'Globotruncana', 'Hedbergella'],
    constrains='白垩纪浮游有孔虫的热带—温带分带是全球对比的骨架；'
               '它的分布要求一个连通的低纬大洋与稳定的温跃层',
    source='Premoli Silva & Sliter 1999；'
           'Gradstein et al. 2020（Geologic Time Scale 2020）',
    note='A 级。')

bio(id='bg_realm_brachiopod', zh='腕足类北方区与特提斯区',
    en='Brachiopod Realms', ma=[190, 145], grade='B',
    ref=[38.0, 54.0], blocks=['eeur'], group='海生无脊椎', habitat='marine',
    taxa=['Rhynchonella', 'Terebratula', 'Septaliphoria'],
    constrains='侏罗纪腕足类分北方区与特提斯区，共有科但属级分化；'
               '两者的界线大致沿 40°N，与菊石区的界线一致',
    source='Ager 1965；Vörös 2005',
    note='B 级。')

bio(id='bg_beringia', zh='白令陆桥（生物地理通道）', en='Beringia Landbridge',
    ma=[130, 66], grade='A',
    ref=[170.0, 66.0], sites=[[170.0, 66.0], [-150.0, 66.0]],
    expect_km='near', limit_km=4000,
    group='恐龙', habitat='land',
    taxa=['Ceratopsidae', 'Hadrosauridae', 'Tyrannosauridae'],
    constrains='白令陆桥在晚白垩多次连通亚洲与北美：角龙、鸭嘴龙、暴龙都走这条路；'
               '两点距离应 < 4 000 km（陆桥存在的必要条件）',
    source='Upchurch & Chiarenza 2024, Biol Lett 20:20240429',
    note='A 级。阈值 4 000 km：这是"经白令可走"的量级。')

# ── 新产地 30 条 ────────────────────────────────────────────────
bio(id='bt_dinosaur_park', zh='恐龙公园组（加拿大艾伯塔，晚白垩）',
    en='Dinosaur Park Formation', ma=[77, 74], grade='A',
    ref=[-111.5, 50.8], blocks=['wint_n'], group='恐龙', habitat='land',
    taxa=['Centrosaurus', 'Corythosaurus', 'Daspletosaurus'],
    constrains='恐龙公园组是全球单地产出恐龙属最多的层位（>40 属）；'
               '它的古纬度 55–58°N，是"高纬恐龙多样性不低"的核心证据',
    source='Currie & Koppelhus 2005（Dinosaur Provincial Park）；'
           'Eberth 2005',
    note='A 级。')

bio(id='bt_horseshoe_canyon', zh='马蹄谷组（加拿大，最晚白垩）',
    en='Horseshoe Canyon Formation', ma=[73, 68], grade='A',
    ref=[-112.0, 51.5], blocks=['wint_n'], group='恐龙', habitat='land',
    taxa=['Albertosaurus', 'Pachyrhinosaurus', 'Edmontosaurus'],
    constrains='马蹄谷组的 Albertosaurus 骨床（单层 20+ 个体）是'
               '"兽脚类群居"的主要证据；层位比恐龙公园组晚 3–6 Myr',
    source='Eberth & Currie 2010；Currie 2000',
    note='A 级。')

bio(id='bt_two_medicine', zh='双药组（美国蒙大拿，晚白垩）',
    en='Two Medicine Formation', ma=[80, 74], grade='A',
    ref=[-112.0, 48.5], blocks=['wint_n'], group='恐龙', habitat='land',
    taxa=['Maiasaura', 'Troodon', 'Einiosaurus'],
    constrains='双药组的 Maiasaura 巢群（含胚胎与幼体）首次证明恐龙有'
               '育幼行为；它的火山灰层也给高精度年代',
    source='Horner & Makela 1979, Nature 282:296；'
           'Varricchio & Horner 1993',
    note='A 级。')

bio(id='bt_clarens_eggs', zh='克拉伦斯组蛋窝（南非，早侏罗）',
    en='Clarens Formation Nests', ma=[196, 190], grade='A',
    ref=[28.5, -30.5], blocks=['karoo'], group='恐龙', habitat='land',
    taxa=['Massospondylus carinatus', 'eggs with embryos'],
    constrains='Rooidraai 的蛋窝（>10 个巢、每巢最多 34 枚蛋）是'
               '已知最古老的恐龙胚胎与群体巢址；说明早侏罗已有归巢行为',
    source='Reisz et al. 2005, Science 309:761；Reisz et al. 2012, PNAS 109:2424',
    note='A 级。')

bio(id='bt_mount_kirkpatrick', zh='柯克帕特里克山（南极，早侏罗）',
    en='Mount Kirkpatrick', ma=[199, 196], grade='A',
    ref=[160.0, -84.0], blocks=['trams'], group='恐龙', habitat='land',
    taxa=['Cryolophosaurus', 'Glacialisaurus'],
    constrains='南纬 80° 的早侏罗兽脚类与蜥脚类；'
               '它是"极区当时有恐龙"最靠南的记录，也证明南极与冈瓦纳其余部分相连',
    source='Hammer & Hickerson 1994, Science 264:828；'
           'Smith et al. 2007',
    note='A 级。')

bio(id='bt_pietraroja', zh='皮耶特拉罗亚（意大利，早白垩）',
    en='Pietraroja', ma=[113, 110], grade='A', ref=[14.5, 41.3],
    blocks=['cent'], group='恐龙', habitat='land',
    taxa=['Scipionyx samniticus', 'fish', 'plants'],
    constrains='Scipionyx 是保存了内脏的幼年兽脚类；'
               '它所在的台地—潟湖环境说明特提斯北岸是浅海碳酸盐台地',
    source='Dal Sasso & Signore 1998, Nature 392:383；'
           'Dal Sasso & Maganuco 2011',
    note='A 级。')

bio(id='bt_la_voulte', zh='拉武尔特（法国，中侏罗）', en='La Voulte-sur-Rhône',
    ma=[165, 160], grade='A', ref=[4.8, 44.8], blocks=['cent'],
    group='海生无脊椎', habitat='marine',
    taxa=['Romaleon', 'Vampyronassa', 'Proeryon'],
    constrains='深海软躯体 Lagerstätte：十足类、头足类、蛇尾的软体都保存；'
               '它证明中侏罗已有深水底栖生态系',
    source='Charbonnier et al. 2010, Palaeontology 53:1；'
           'Vannier et al. 2003',
    note='A 级。')

bio(id='bt_cerin', zh='塞兰（法国，晚侏罗）', en='Cerin',
    ma=[155, 152], grade='B', ref=[5.5, 46.0], blocks=['cent'],
    group='恐龙', habitat='land',
    taxa=['Pterodactylus', 'fish', 'plants'],
    constrains='索伦霍芬型的潟湖—台地环境，产翼龙与鱼；'
               '说明特提斯北岸的浅水台地在晚侏罗连成一条带',
    source='Selden & Nudds 2012（Evolution of Fossil Ecosystems）；'
           'Gaillard et al. 2006',
    note='B 级。')

bio(id='bt_karatau', zh='卡拉套（哈萨克斯坦，晚侏罗）', en='Karatau',
    ma=[152, 148], grade='A', ref=[70.0, 43.7], blocks=['kaz'],
    group='昆虫', habitat='land',
    taxa=['Kalligramma', 'Mesohagla', 'Karataus'],
    constrains='卡拉套是侏罗纪昆虫分异度最高的产地之一（>20 000 件标本）；'
               '它的组合与道虎沟共有科，说明中亚—东亚的陆相生态系连通',
    source='Grimaldi & Engel 2005（Evolution of the Insects）；'
           'Zherikhin 2002',
    note='A 级。v2.163 把块名从 tuh（吐哈，89°E）改成 kaz（哈萨克—天山，'
         '新增块）：卡拉套在哈萨克斯坦南部，离吐哈 1 700 km，原来那条提示'
         '让块归属判据判成「落在塔里木北那块地上」——其实是块表里没有中亚。')

bio(id='bt_posidonia', zh='波西多尼亚页岩（德国，早侏罗）', en='Posidonienschiefer',
    ma=[183, 180], grade='A', ref=[9.5, 48.6], blocks=['cent'],
    group='海生无脊椎', habitat='marine',
    taxa=['Ichthyosaurus', 'Stenopterygius', 'Dactylioceras'],
    constrains='早侏罗的富有机质泥岩（TOC 5–15%）+ 完整鱼龙；'
               '它同时是"托阿尔期缺氧事件"与"欧洲陆架海"的证据',
    source='Röhl et al. 2001, Palaeogeogr Palaeoclimatol Palaeoecol 165:1；'
           'Urlichs et al. 1994',
    note='A 级。')

bio(id='bt_purbeck', zh='珀贝克灰岩（英国，最晚侏罗—最早白垩）',
    en='Purbeck Limestone', ma=[145, 140], grade='A',
    ref=[-2.1, 50.6], blocks=['cent'], group='恐龙', habitat='land',
    taxa=['Iguanodon', 'Nannosuchus', 'mammals'],
    constrains='珀贝克的淡水—潟湖层含早期哺乳、鳄类与鸟脚类；'
               '它是"侏罗—白垩之交欧洲是群岛"的证据',
    source='Ensom 2002；Selden & Nudds 2012',
    note='A 级。')

bio(id='bt_shaximiao', zh='沙溪庙组（四川自贡，中侏罗）', en='Shaximiao Formation',
    ma=[168, 160], grade='A', ref=[104.8, 29.4], blocks=['sich'],
    group='恐龙', habitat='land',
    taxa=['Omeisaurus', 'Yangchuanosaurus', 'Shunosaurus'],
    constrains='自贡的蜥脚类—兽脚类组合是中国中侏罗最完整的动物群；'
               'Shunosaurus 的尾锤说明蜥脚类已有防御结构',
    source='Dong et al. 1983；'
           'Xing et al. 2015（自贡恐龙组合）',
    note='A 级。')

bio(id='bt_lufeng', zh='禄丰组（云南，早侏罗）', en='Lufeng Formation',
    ma=[201, 190], grade='A', ref=[102.1, 25.1], blocks=['you'],
    group='恐龙', habitat='land',
    taxa=['Lufengosaurus', 'Dilophosaurus sinensis', 'Bienotherium'],
    constrains='禄丰是中国最早系统采集的恐龙动物群；'
               'Lufengosaurus 与南非 Massospondylus 近缘，说明早侏罗两块仍近',
    source='Young 1951；Barrett et al. 2005, Zool J Linn Soc 145:1',
    note='A 级。')

bio(id='bt_erlian', zh='二连组（内蒙古，晚白垩）', en='Erlian Formation',
    ma=[100, 85], grade='B', ref=[112.0, 43.6], blocks=['mong'],
    group='恐龙', habitat='land',
    taxa=['Protoceratops', 'Pinacosaurus', 'Oviraptor'],
    constrains='二连—戈壁一带的晚白垩组合与蒙古南部同属一个动物群；'
               '说明戈壁—内蒙古当时是连片低地，没有海峡',
    source='Jerzykiewicz & Russell 1991；'
           'Currie 2016（Gobi 综述）',
    note='B 级。')

bio(id='bt_jiayin', zh='嘉荫组（黑龙江，最晚白垩）', en='Jiayin',
    ma=[70, 66], grade='B', ref=[130.4, 48.9], blocks=['beic'],
    group='恐龙', habitat='land',
    taxa=['Charonosaurus', 'Mandschurosaurus'],
    constrains='黑龙江嘉荫的鸭嘴龙组合是东亚最北的晚白垩恐龙点；'
               '它与北美的鸭嘴龙共有属，支持白令陆桥双向扩散',
    source='Godefroit et al. 2000；'
           'Xing et al. 2012',
    note='B 级。')

bio(id='bt_isalo', zh='伊萨洛组（马达加斯加，中侏罗）', en='Isalo Formation',
    ma=[170, 160], grade='B', ref=[45.3, -22.5], blocks=['mada'],
    group='恐龙', habitat='land',
    taxa=['Bothriospondylus', 'Lapparentosaurus', 'plants'],
    constrains='伊萨洛组的蜥脚类与植物群说明马达加斯加中侏罗仍与非洲相连；'
               '此时它还没有沿 Davie 走廊南移',
    source='Lapparent 1955；'
           'Coffin & Rabinowitz 1987, EPSL 84:1',
    note='B 级。')

bio(id='bt_kota', zh='科塔组（印度，早侏罗）', en='Kota Formation',
    ma=[190, 180], grade='B', ref=[79.5, 19.0], blocks=['dec'],
    group='恐龙', habitat='land',
    taxa=['Kotasaurus', 'fish', 'conifers'],
    constrains='科塔组的蜥脚类与鱼群说明印度早侏罗是河湖低地；'
               '它与南非、南美的同期组合共有科',
    source='Prasad & Manhas 2002；'
           'Bandyopadhyay et al. 2002',
    note='B 级。')

bio(id='bt_wadi_milk', zh='瓦迪米尔克组（苏丹，晚白垩）', en='Wadi Milk',
    ma=[100, 95], grade='B', ref=[27.0, 16.0], blocks=['sahe'],
    group='恐龙', habitat='land',
    taxa=['Carcharodontosaurus', 'Spinosaurus', 'Rebbachisaurus'],
    constrains='苏丹的晚白垩组合与摩洛哥、埃及同属一个北非动物群；'
               '说明撒哈拉—苏丹当时是一条连片低地（跨撒哈拉海道两侧）',
    source='Rauhut & Werner 1997；'
           'Sereno et al. 1996',
    note='B 级。')

bio(id='bt_villa_de_leyva', zh='莱瓦镇（哥伦比亚，早白垩）',
    en='Villa de Leyva', ma=[130, 125], grade='B', ref=[-73.5, 5.6],
    blocks=['amaz'], group='海生无脊椎', habitat='marine',
    taxa=['Kronosaurus boyacensis', 'ammonites', 'fish'],
    constrains='哥伦比亚的蛇颈龙与菊石说明南美北部早白垩是浅海；'
               '这条与"南美西缘是活动陆缘"并不矛盾——它是弧后盆地',
    source='Páramo-Fonseca 2015；'
           'Etayo-Serna 1985',
    note='B 级。')

bio(id='bt_broome_tracks', zh='布鲁姆足迹（西澳，早白垩）',
    en='Broome Dinosaur Tracks', ma=[140, 130], grade='A',
    ref=[122.2, -17.9], blocks=['waus'], group='恐龙', habitat='land',
    taxa=['sauropod tracks', 'theropod tracks', 'ornithopod tracks'],
    constrains='布鲁姆的足迹群（>20 种）是全球多样性最高的恐龙足迹产地之一；'
               '它说明澳北在当时是潮坪—潟湖低地，且与东澳同属一个动物群',
    source='Salisbury et al. 2016；'
           'Thulborn 1990',
    note='A 级。')

bio(id='bt_eumeralla', zh='尤默拉组（澳东南，早白垩）', en='Eumeralla Formation',
    ma=[120, 110], grade='B', ref=[143.0, -38.5], blocks=['tas'],
    group='恐龙', habitat='land',
    taxa=['Leaellynasaura', 'Atlascopcosaurus', 'Timimus'],
    constrains='南纬 70–75° 的恐龙组合（含小型鸟脚类、可能的越冬行为）；'
               '它是"极区恐龙能常年生活"的核心证据',
    source='Rich & Rich 1989；'
           'Herne et al. 2010',
    note='B 级。')

bio(id='bt_cerro_barcino', zh='巴希诺山组（阿根廷，白垩纪）',
    en='Cerro Barcino Formation', ma=[110, 95], grade='B',
    ref=[-68.5, -43.5], blocks=['pata'], group='恐龙', habitat='land',
    taxa=['Titanosauria', 'Abelisauridae', 'crocodyliforms'],
    constrains='巴塔哥尼亚的白垩纪陆相序列（含泰坦龙与阿贝力龙）；'
               '说明南美南部当时是连片低地，与南极路线相接',
    source='Coria et al. 2002；'
           'Novas 2009',
    note='B 级。')

bio(id='bt_anabar', zh='阿纳巴尔（西伯利亚，中—晚侏罗）', en='Anabar',
    ma=[183, 152], grade='B', ref=[115.0, 71.0], blocks=['csib'],
    group='海生无脊椎', habitat='marine',
    taxa=['Boreal ammonites', 'bivalves', 'belemnites'],
    constrains='西伯利亚北缘的北方海相层：菊石与双壳类都是北方区分子；'
               '它把"北极当时是暖海、有连续沉积"钉住',
    source='Zakharov et al. 2003；'
           'Nikitenko et al. 2013',
    note='B 级。')

bio(id='bt_fergana', zh='费尔干纳（中亚，早—中侏罗）', en='Fergana',
    ma=[201, 168], grade='B', ref=[71.5, 40.5], blocks=['kaz'],
    group='植物群', habitat='land',
    taxa=['Coniopteris', 'Ginkgo', 'Ferganiella'],
    constrains='中亚的侏罗纪含煤盆地植物群：说明中亚当时是湿润的河湖低地，'
               '不是沙漠（与"中亚白垩纪沙漠带"形成时间上的对照）',
    source='Vakhrameev 1991；'
           'Doludenko & Orlovskaya 1976',
    note='B 级。')

bio(id='bt_tendaguru_plants', zh='坦达古鲁植物群（坦桑尼亚，晚侏罗）',
    en='Tendaguru Flora', ma=[152, 148], grade='B', ref=[39.0, -9.7],
    blocks=['tanz'], group='植物群', habitat='land',
    taxa=['Brachyphyllum', 'Matonidium', 'Classopollis'],
    constrains='坦达古鲁的植物群以掌鳞杉科与真蕨为主，Classopollis 高值；'
               '说明东非当时是季节性干旱的低纬海岸',
    source='Aberhan et al. 2002；'
           'Schrank 1999',
    note='B 级。')

bio(id='bt_wealden_dino', zh='威尔登恐龙（英国—比利时，早白垩）',
    en='Wealden Dinosaurs', ma=[135, 128], grade='A',
    ref=[0.5, 51.0], blocks=['cent'], group='恐龙', habitat='land',
    taxa=['Iguanodon', 'Baryonyx', 'Polacanthus'],
    constrains='威尔登的鸟脚类—棘龙类—甲龙组合与同期西班牙、德国的组合共有属；'
               '说明欧洲早白垩是一个连片的群岛省',
    source='Norman 1987；'
           'Benton & Spencer 1995（Fossil Reptiles of Great Britain）',
    note='A 级。')

bio(id='bt_solnhofen_rhamphorhynchus', zh='索伦霍芬翼龙（德国，晚侏罗）',
    en='Solnhofen Pterosaurs', ma=[152, 149], grade='A',
    ref=[11.0, 48.9], blocks=['cent'], group='恐龙', habitat='land',
    taxa=['Rhamphorhynchus', 'Pterodactylus', 'Anurognathus'],
    constrains='索伦霍芬的翼龙含保存了翼膜与毛的标本；'
               '它把"翼龙是活跃飞行者"从骨骼推断变成直接观察',
    source='Wellnhofer 1975；'
           'Frey et al. 2003',
    note='A 级。')

# ── 第十二批：补最后一批著名产地（16 条）────────────────────────
bio(id='bt_hateg', zh='哈采格岛（罗马尼亚，最晚白垩）', en='Haţeg Island',
    ma=[72, 66], grade='A', ref=[22.9, 45.6], blocks=['cent'],
    group='恐龙', habitat='land',
    taxa=['Magyarosaurus', 'Zalmoxes', 'Struthiosaurus'],
    constrains='哈采格的"岛屿侏儒恐龙"（蜥脚类只有 6 m）是岛屿法则的'
               '经典案例；说明特提斯北岸当时是一串孤岛',
    source='Benton et al. 2010, Palaeogeogr Palaeoclimatol Palaeoecol 293:289；'
           'Csiki-Sava et al. 2015',
    note='A 级。')

bio(id='bt_ukhaa_tolgod', zh='乌哈托勒戈德（蒙古，晚白垩）', en='Ukhaa Tolgod',
    ma=[80, 75], grade='A', ref=[99.5, 43.2], blocks=['mong'],
    group='哺乳', habitat='land',
    taxa=['Kryptobaatar', 'Deltatheridium', 'Shuvuuia'],
    constrains='乌哈托勒戈德的沙丘间埋藏产出了全球最完整的白垩纪哺乳动物'
               '与恐龙巢；它把"戈壁晚白垩是多沙丘 + 季节性水系"钉住',
    source='Norell et al. 1995, Nature 378:774；'
           'Kielan-Jaworowska et al. 2004',
    note='A 级。')

bio(id='bt_oviraptor_nest', zh='窃蛋龙巢（蒙古，晚白垩）', en='Oviraptor Nests',
    ma=[80, 70], grade='A', ref=[101.0, 43.3], blocks=['mong'],
    group='恐龙', habitat='land',
    taxa=['Oviraptor', 'Citipati', 'embryos in eggs'],
    constrains='含胚胎的窃蛋龙巢证明它们是孵卵而非偷蛋；'
               '这是"恐龙有孵卵行为"最直接的证据',
    source='Norell et al. 1995, Nature 378:774；'
           'Clark et al. 1999',
    note='A 级。')

bio(id='bt_crato', zh='克拉图组（巴西阿拉里皮，早白垩）', en='Crato Formation',
    ma=[120, 115], grade='A', ref=[-39.5, -7.1], blocks=['serg'],
    group='昆虫', habitat='land',
    taxa=['Crato insects', 'pterosaurs', 'gymnosperms'],
    constrains='克拉图的湖相灰岩保存了极完整的昆虫与植物（含花）；'
               '它与桑塔纳组同属一个盆地，但环境更偏陆相',
    source='Martill et al. 2007（The Crato Fossil Beds of Brazil）；'
           'Mohr & Friis 2000',
    note='A 级。')

bio(id='bt_nusplingen', zh='努斯普林根（德国，晚侏罗）', en='Nusplingen',
    ma=[152, 149], grade='A', ref=[8.8, 48.1], blocks=['cent'],
    group='海生无脊椎', habitat='marine',
    taxa=['crinoids', 'sharks', 'pterosaurs'],
    constrains='与索伦霍芬同期的潟湖—海绵礁环境，产海百合与鲨类；'
               '说明施瓦本—法兰克一带当时是一串浅水台地',
    source='Schweigert 2007；'
           'Dietl & Schweigert 2001',
    note='A 级。')

bio(id='bt_jehol_pterosaur', zh='热河翼龙（辽西，早白垩）', en='Jehol Pterosaurs',
    ma=[131, 120], grade='A', ref=[121.0, 41.6], blocks=['yanliao'],
    group='恐龙', habitat='land',
    taxa=['Jeholopterus', 'Nurhachius', 'Zhenyuanopterus'],
    constrains='热河翼龙含保存了翼膜、毛与喙的标本；'
               '它的分异度说明早白垩东亚的空中生态位已被多种翼龙占据',
    source='Wang et al. 2005；Lü et al. 2010',
    note='A 级。')

bio(id='bt_solnhofen_plants', zh='索伦霍芬植物群（德国，晚侏罗）',
    en='Solnhofen Flora', ma=[152, 149], grade='B', ref=[11.0, 48.9],
    blocks=['cent'], group='植物群', habitat='land',
    taxa=['Brachyphyllum', 'Zamites', 'Classopollis'],
    constrains='索伦霍芬周围的植物群是低分异度的掌鳞杉—苏铁组合，'
               '与"干旱台地 + 无陆源输入"的沉积学结论一致',
    source='Barthel et al. 1990；Vakhrameev 1991',
    note='B 级。')

bio(id='bt_tendaguru_invert', zh='坦达古鲁海相无脊椎（坦桑尼亚，晚侏罗）',
    en='Tendaguru Invertebrates', ma=[152, 148], grade='A',
    ref=[39.0, -9.7], blocks=['tanz'], group='海生无脊椎',
    habitat='marine',
    taxa=['Nerinea', 'Trigonia', 'ammonites'],
    constrains='坦达古鲁的海相夹层（腹足类、双壳类、菊石）说明骨床就在'
               '潟湖—海湾边缘；这一条与"陆地动物群"互证',
    source='Aberhan et al. 2002, Palaeogeogr Palaeoclimatol Palaeoecol 185:1',
    note='A 级。')

bio(id='bt_wessex', zh='韦塞克斯组（英国，早白垩）', en='Wessex Formation',
    ma=[130, 125], grade='A', ref=[-1.3, 50.7], blocks=['cent'],
    group='恐龙', habitat='land',
    taxa=['Neovenator', 'Iguanodon', 'Hypsilophodon'],
    constrains='韦塞克斯的河泛平原动物群与威尔登同属一个省；'
               '它的炭屑层说明周围有野火（季节性干旱的旁证）',
    source='Martill & Naish 2001；'
           'Benton & Spencer 1995',
    note='A 级。')

bio(id='bt_kimmeridge_fish', zh='基默里奇鱼群（英国，晚侏罗）',
    en='Kimmeridge Fishes', ma=[157, 150], grade='B', ref=[-2.5, 50.6],
    blocks=['cent'], group='海生无脊椎', habitat='marine',
    taxa=['Coccolepis', 'Hybodus', 'Leedsichthys'],
    constrains='基默里奇的鱼群含巨型滤食鱼 Leedsichthys；'
               '说明北海当时是高生产力的陆架海，不是封闭潟湖',
    source='Martill 1986；'
           'Liston 2010',
    note='B 级。')

bio(id='bt_montsec', zh='蒙特塞克（西班牙，最晚白垩）', en='Montsec',
    ma=[72, 66], grade='B', ref=[0.9, 42.1], blocks=['iber'],
    group='恐龙', habitat='land',
    taxa=['titanosaur eggs', 'crocodyliforms', 'charophytes'],
    constrains='蒙特塞克的蛋窝与轮藻说明南欧当时是季节性湖泊低地；'
               '它是"欧洲晚白垩群岛"中的一个大岛',
    source='Vila et al. 2011；'
           'López-Martínez 2000',
    note='B 级。')

bio(id='bt_ohio_ammonite', zh='西 interior 菊石（美国西部内陆，晚白垩）',
    en='Western Interior Ammonites', ma=[95, 75], grade='A',
    ref=[-104.0, 44.0], blocks=['wint_n'], group='海生无脊椎',
    habitat='marine',
    taxa=['Baculites', 'Scaphites', 'Placenticeras'],
    constrains='西部内陆海道的 Baculites—Scaphites 带是全球最细的白垩纪'
               '菊石分带（间距 < 0.5 Myr）；它同时说明海道是一条南北向深水通道',
    source='Kauffman et al. 1993；'
           'Landman et al. 2010',
    note='A 级。')

bio(id='bt_brazil_bauru', zh='包鲁群（巴西，晚白垩）', en='Bauru Group',
    ma=[90, 70], grade='B', ref=[-49.5, -21.5], blocks=['para'],
    group='恐龙', habitat='land',
    taxa=['Baurusuchus', 'Abelisauridae', 'titanosaurs'],
    constrains='包鲁群的鳄形类（包鲁鳄）与阿贝力龙说明巴西晚白垩是'
               '半干旱的河泛平原；它与阿根廷同期组合共有科',
    source='Candeiro et al. 2006；'
           'Novas 2009',
    note='B 级。')

bio(id='bt_jehol_lizard', zh='热河蜥蜴与两栖类（辽西，早白垩）',
    en='Jehol Lizards', ma=[126, 120], grade='B', ref=[121.0, 41.6],
    blocks=['yanliao'], group='恐龙', habitat='land',
    taxa=['Yabeinosaurus', 'Dalinghosaurus', 'Liaobatrachus'],
    constrains='热河的蜥蜴与蛙类多为完整个体（含孕卵与胃内容物）；'
               '它们把"湖岸—林下有完整的小型脊椎动物群落"补上',
    source='Evans & Wang 2005；'
           'Gao & Chen 2004',
    note='B 级。')

bio(id='bt_chaoyang_eggs', zh='朝阳蛋化石（辽西，早白垩）', en='Chaoyang Eggs',
    ma=[126, 120], grade='B', ref=[120.5, 41.5], blocks=['yanliao'],
    group='恐龙', habitat='land',
    taxa=['eggs with embryos', 'dendroolithid eggs'],
    constrains='热河层中的蛋化石含胚胎与蛋壳气孔；'
               '它说明湖岸阶地是恐龙的繁殖场所',
    source='Zhao et al. 2013；'
           'Wang et al. 2016',
    note='B 级。')

print('条目数', len(NEW))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    v1 = json.load(open(V1, encoding='utf-8'))
    seen = {it['id'] for it in v1['items']}
    items = list(v1['items'])
    for it in NEW:
        if it.get('detail') is None and it['id'] in DETAIL:
            it['detail'] = list(DETAIL[it['id']])
        if it['id'] in DETAIL_ADD:
            it['detail'] = (it.get('detail') or []) + DETAIL_ADD[it['id']]
        if it['id'] in DETAIL_ADD2:
            it['detail'] = (it.get('detail') or []) + DETAIL_ADD2[it['id']]
        if it['id'] in DETAIL_ADD3:
            it['detail'] = (it.get('detail') or []) + DETAIL_ADD3[it['id']]
        if it['id'] in DETAIL_ADD4:
            it['detail'] = (it.get('detail') or []) + DETAIL_ADD4[it['id']]
        if it.get('blocks') is None and it['id'] in BLOCK_HINT:
            it['blocks'] = BLOCK_HINT[it['id']]
        if it['id'] in seen:
            print('  重复 id，跳过：', it['id'])
            continue
        seen.add(it['id'])
        items.append(it)
    kinds = {}
    for it in items:
        kinds[it['kind']] = kinds.get(it['kind'], 0) + 1
    out = {'_doc': '228–66 Ma 地图约束文献库 v2：v1 的海洋/通道条目 + 陆块、'
                   '缝合带、气候带、生物地理、海平面。字段见 '
                   'tools/build_lit_db.py 与 build_lit_db2.py。'
                   '只收可被反驳的条目；模型分歧写在 note 里，不取平均。',
           'count': len(items), 'kinds': kinds, 'items': items}
    json.dump(out, open(OUT, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('→ %s（%d 条）' % (OUT, len(items)))
    print('  ', kinds)


if __name__ == '__main__':
    main()
