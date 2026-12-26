"""建立证据库 v2：在 v1（74 条）之上补一批全球分布、时间错开的新证据。

设计原则
--------
1. **每条只记两个可独立核实的事实：现代经纬度 + 年代。** 古坐标一律用
   `tools/locate_evidence.py`（同一套 PALEOMAP 旋转）自己算，不抄论文里的
   古坐标——否则等于拿别人的模型去检验我们的地图。
2. **只收能被反驳的。** 「某组有煤」「某组有风成沙丘」「某地有礁」这类，
   错了就是错了；「气候温暖」这类不算证据。
3. **地理上补空白**：v1 里非洲 2 条、印度 1 条、西伯利亚 0、中亚 0、
   南极 1 条。v2 重点补这几块，以及北半球高纬、南美西缘、澳洲内陆。
4. **不重复**：id 与 v1 冲突的条目在合并时按 id 去重。

产物：data/evidence_v2.json
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import locate_evidence as L

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ── 新增条目 ───────────────────────────────────────────────────────────
# 字段：id, kind, name, en, ma(单值) 或 ma_lo/ma_hi, lon, lat, region,
#       facies(岩相/沉积环境), climate(气候指示), grade, source, note
NEW = [
    # ══ 生物群：非洲 ══════════════════════════════════════════════════
    dict(id='bio_elrhaz', kind='biogeo', name='尼日尔 Elrhaz 动物群',
         en='Elrhaz Fm / Gadoufaoua', ma=112, ma_lo=125, ma_hi=112,
         lon=9.5, lat=16.8, region='尼日尔泰内雷', terrane='gond_c',
         facies='河流泛滥平原与辫状河粗砂岩，无煤无蒸发岩',
         climate='热带、季节性干旱', grade='A',
         source='Taquet 1976; Sereno et al. 1998; Sereno & Larsson 2009',
         note='Ouranosaurus、Nigersaurus、Suchomimus、Sarcosuchus；'
              '粗粒沉积几乎无细粒层，指示季节性洪泛'),
    dict(id='bio_bahariya', kind='biogeo', name='埃及 Bahariya 组',
         en='Bahariya Fm', ma=98, ma_lo=100, ma_hi=95,
         lon=28.8, lat=28.4, region='埃及西部沙漠', terrane='gond_c',
         facies='三角洲—潟湖—潮坪砂岩与泥岩，含海相菊石与牡蛎',
         climate='热带海岸、红树林', grade='A',
         source='Stromer 1915–1934; Smith et al. 2001; Kellermann et al. 2025',
         note='Spinosaurus、Carcharodontosaurus、Paralititan；'
              '陆相与海相化石同层，是「岸线位置」的直接证据'),
    # ══ 生物群：印度 ══════════════════════════════════════════════════
    dict(id='bio_lameta', kind='biogeo', name='印度 Lameta 组',
         en='Lameta Fm (Infratrappean)', ma=68, ma_lo=70, ma_hi=66,
         lon=80.0, lat=23.2, region='印度中部', terrane='indi',
         facies='河流—湖泊相黏土、砂岩、钙质古土壤；上覆德干玄武岩',
         climate='半干旱，季节性降水', grade='A',
         source='Mohabey & Udhoji 1993; Brookfield & Sahni 1987',
         note='Isisaurus、Rajasaurus、蜥脚类巢址；'
              '德干喷发前最后一期陆相沉积，位置直接卡住印度 66 Ma 的古纬'),
    dict(id='bio_intertrap', kind='biogeo', name='印度 Intertrappean（Rangapur）',
         en='Intertrappean Beds', ma=67, ma_lo=68, ma_hi=66,
         lon=77.9, lat=17.2, region='印度安得拉邦', terrane='indi',
         facies='玄武岩流间湖相白泥灰岩、黑色燧石、褐泥灰岩',
         climate='热带淡水湖', grade='A',
         source='Rana 1990; Khajuria et al. 1994',
         note='德干熔岩之间的沉积夹层；微脊椎动物与介形虫、轮藻'),
    # ══ 生物群：澳洲 ══════════════════════════════════════════════════
    dict(id='bio_grimancreek', kind='biogeo', name='澳洲 Griman Creek / 闪电岭',
         en='Griman Creek Fm, Lightning Ridge', ma=100, ma_lo=104, ma_hi=98,
         lon=147.8, lat=-29.4, region='澳洲新南威尔士', terrane='aus',
         facies='河流相砂泥岩；化石以蛋白石交代保存',
         climate='高纬温带森林（南洋杉为冠层）', grade='A',
         source='Bell et al. 2019; Poropat et al. 2021 (Lethaia)',
         note='Steropodon（单孔类）、Weewarrasaurus；'
              '文献给古纬 ~60°S，可直接校验我们的旋转'),
    dict(id='bio_winton', kind='biogeo', name='澳洲 Winton 组',
         en='Winton Fm', ma=96, ma_lo=101, ma_hi=92,
         lon=143.0, lat=-22.4, region='澳洲昆士兰', terrane='aus',
         facies='河流泛滥平原细砂岩与泥岩，含薄煤层与铁质砂岩',
         climate='湿润，MAT≈16 °C，MAP 1300–1650 mm', grade='A',
         source='Fletcher et al. 2014; Tucker et al. 2017; Pentland et al. 2022',
         note='Diamantinasaurus、Australovenator；'
              '与同纬度带的 Candeleros（风成沙漠）构成一对强对照'),
    dict(id='bio_candeleros', kind='biogeo', name='阿根廷 Candeleros 组',
         en='Candeleros Fm', ma=98, ma_lo=99, ma_hi=97,
         lon=-69.2, lat=-39.4, region='阿根廷内乌肯', terrane='gond_w',
         facies='风成沙丘砂岩（Kokorkom 沙漠）夹辫状河与古土壤',
         climate='干旱沙漠', grade='A',
         source='Coria et al. 2007; Candeleros Fm 综述（Neuquén Group）',
         note='Giganotosaurus、Jakapil；'
              '与 Winton 几乎同古纬（−47 vs −50）却一湿一干，'
              '正好检验我们的经向湿度格局'),
    dict(id='bio_vacamuerte', kind='biogeo', name='阿根廷 Vaca Muerta 组',
         en='Vaca Muerta Fm', ma=145, ma_lo=150, ma_hi=142,
         lon=-69.5, lat=-38.0, region='阿根廷内乌肯', terrane='gond_w',
         facies='海相黑色泥灰岩与黑色页岩，含菊石与海生爬行动物',
         climate='陆架海、上升流', grade='A',
         source='Kietzmann et al. 2017 (Cretaceous Research 70)',
         note='Caypullisaurus、Herricosaurus；古地磁给出 24° 顺时针旋转'),
    # ══ 生物群：南极 ══════════════════════════════════════════════════
    dict(id='bio_seymour', kind='biogeo', name='南极 Seymour 岛',
         en='López de Bertodano Fm, Seymour Island', ma=68, ma_lo=72, ma_hi=66,
         lon=-56.7, lat=-64.3, region='南极半岛', terrane='anta',
         facies='浅海粉砂质黏土，含陆源孢粉与海相沟鞭藻',
         climate='凉温带雨林，MAT 10–15 °C', grade='A',
         source='Bowman et al. 2014 (PPP 408: 26–47); Bowman et al. 2013',
         note='罗汉松、南山毛榉；文献明确「自白垩纪以来一直在 ~65°S」，'
              '是南半球高纬最硬的一条锚'),
    # ══ 生物群：西伯利亚 / 中亚 ═════════════════════════════════════
    dict(id='bio_ilek', kind='biogeo', name='西伯利亚 Ilek 组（Shestakovo）',
         en='Ilek Fm, Shestakovo', ma=117, ma_lo=121, ma_hi=113,
         lon=88.0, lat=55.9, region='俄罗斯克麦罗沃', terrane='sibe',
         facies='河流—湖泊相黄绿色砂岩、灰绿色粉砂岩、红褐色泥岩',
         climate='温带湿润（"西伯利亚避难所"）', grade='A',
         source='Averianov et al. 2017; Averianov et al. 2024 (Proc. R. Soc. B)',
         note='Sibirotitan、Psittacosaurus sibiricus、Kiyacursor；'
              '亚洲白垩纪最北的陆生脊椎动物群之一'),
    dict(id='bio_madygen', kind='biogeo', name='吉尔吉斯 Madygen 组',
         en='Madygen Fm', ma=228, ma_lo=235, ma_hi=222,
         lon=70.2, lat=40.1, region='吉尔吉斯费尔干纳', terrane='cimm',
         facies='湖相与三角洲相砂岩、泥岩、砾岩，夹薄煤层',
         climate='内陆淡水湖，距最近海岸约 600 km', grade='A',
         source='Shcherbakov 2008; Voigt et al. 2017',
         note='2 万余件昆虫、Sharovipteryx、Longisquama；'
              '鱼牙同位素证明完全淡水且深内陆——直接约束 228 Ma 的岸线距离'),
    dict(id='bio_balabansai', kind='biogeo', name='吉尔吉斯 Balabansai 组',
         en='Balabansai Fm', ma=163, ma_lo=166, ma_hi=161,
         lon=72.2, lat=41.5, region='吉尔吉斯费尔干纳北缘', terrane='cimm',
         facies='河相砂岩与泥岩（费尔干纳盆地北缘）',
         climate='半湿润内陆', grade='A',
         source='Alifanov & Averianov 2003; Rauhut et al. 2024',
         note='Ferganasaurus；中亚中侏罗世少有的陆相脊椎动物点'),
    # ══ 生物群：北美 / 欧洲 ═════════════════════════════════════════
    dict(id='bio_kayenta', kind='biogeo', name='美国 Kayenta 组',
         en='Kayenta Fm', ma=193, ma_lo=199, ma_hi=183,
         lon=-110.6, lat=36.7, region='美国亚利桑那', terrane='laur_w',
         facies='河流—湖泊相粉砂岩与砂岩；钙质古土壤与石膏',
         climate='半干旱，季节性降水', grade='A',
         source='Luttrell 1993; Welles 1984; Marsh & Rowe 2020',
         note='Dilophosaurus、Scutellosaurus、Kayentachelys；'
              '下伏 Wingate 沙丘、上覆 Navajo 沙丘，中间夹这一段「有河」'),
    dict(id='bio_holzmaden', kind='biogeo', name='德国 Holzmaden 波西多尼亚页岩',
         en='Posidonia Shale (Holzmaden)', ma=183, ma_lo=184, ma_hi=179,
         lon=9.5, lat=48.6, region='德国巴登-符腾堡', terrane='laur_e',
         facies='纹层状黑色油页岩与沥青质灰岩，黄铁矿常见',
         climate='陆表海、底层缺氧', grade='A',
         source='Riegraf 1985; Röhl et al. 2001; 综述见 Posidonia Shale',
         note='Stenopterygius 等鱼龙软体保存；与托阿尔期缺氧事件同期'),
    dict(id='bio_newark', kind='biogeo', name='美国纽瓦克超群',
         en='Newark Supergroup', ma=201, ma_lo=231, ma_hi=201,
         lon=-74.2, lat=40.7, region='美国新泽西—弗吉尼亚', terrane='laur_w',
         facies='断陷湖相红层与黑色页岩旋回，顶部被 CAMP 玄武岩覆盖',
         climate='半干旱，米兰科维奇旋回明显', grade='A',
         source='Olsen & Kent 1996; Kent et al. 2017',
         note='湖相旋回直接定年，是天文学调谐的基准剖面；'
              'CAMP 之下就是三叠纪末大灭绝层位'),
    # ══ 岩相：礁 / 蒸发岩 / 风成 / 煤 / 铝土矿 / 磷块岩 / 燧石 / 白垩 ══
    dict(id='lit_dachstein', kind='lithofacies', name='北阿尔卑斯 Dachstein 礁',
         en='Dachstein Reef Limestone', ma=220, ma_lo=227, ma_hi=210,
         lon=13.5, lat=47.5, region='奥地利施泰尔马克', terrane='laur_e',
         facies='珊瑚—海绵障积礁灰岩，厚达千米',
         climate='热带浅海，礁带限于约 30°N–35°S', grade='A',
         source='Flügel & Flügel-Kahler; 礁分布综述（IGCP 458）',
         note='诺利期礁在全球扩展到 30°N–35°S；'
              '这条给出 228–215 Ma「热带」的纬度上限'),
    dict(id='lit_aquilco', kind='lithofacies', name='内乌肯 Auquilco 石膏',
         en='Auquilco Fm evaporites', ma=150, ma_lo=155, ma_hi=147,
         lon=-69.5, lat=-36.5, region='阿根廷内乌肯', terrane='gond_w',
         facies='厚层石膏与硬石膏（萨布哈）',
         climate='干旱带（南半球中纬）', grade='A',
         source='Howell et al. 2005; Palma et al. 2007',
         note='夹在 Los Molles 与 Vaca Muerta 两套海相烃源岩之间，'
              '指示一次短暂的干旱化'),
    dict(id='lit_navajo', kind='lithofacies', name='美国 Navajo 砂岩',
         en='Navajo Sandstone', ma=190, ma_lo=193, ma_hi=183,
         lon=-112.9, lat=37.3, region='美国犹他—亚利桑那', terrane='laur_w',
         facies='大规模交错层理风成沙丘（erg），厚逾百米',
         climate='干旱沙漠（西冈瓦纳型西风带）', grade='A',
         source='Kocurek & Dott 1981; Loope et al. 2001',
         note='紧接 Kayenta 之上；同一地区从「有河」变「纯沙丘」，'
              '是判断 190 Ma 北美西部干旱化的硬证据'),
    dict(id='lit_kansk', kind='lithofacies', name='西伯利亚坎斯克—阿钦斯克煤',
         en='Kansk-Achinsk coal basin', ma=170, ma_lo=180, ma_hi=150,
         lon=92.0, lat=56.0, region='俄罗斯克拉斯诺亚尔斯克', terrane='sibe',
         facies='褐煤与亚烟煤，厚达数十米，夹河湖相碎屑',
         climate='湿润温带（北半球高纬成煤带）', grade='B',
         source='俄罗斯中生代成煤盆地综述',
         note='与同纬度中国鄂尔多斯延安组煤（lit_ordos_168）可对比，'
              '检验「北半球中高纬湿润带」是否连续'),
    dict(id='lit_bauxite_prov', kind='lithofacies', name='法国普罗旺斯铝土矿',
         en='Provence bauxite', ma=120, ma_lo=130, ma_hi=110,
         lon=5.5, lat=43.4, region='法国东南', terrane='laur_e',
         facies='喀斯特面上的铝土矿（红土风化壳）',
         climate='热带—亚热带强淋溶、干湿交替', grade='B',
         source='法国南部白垩纪铝土矿研究综述（Combes 1990 等）',
         note='铝土矿需要强淋溶 + 排水，不能太干；'
              '与同区 Wealden 的煤构成「湿—淋溶」一致性检验'),
    dict(id='lit_phos_mar', kind='lithofacies', name='摩洛哥—西撒哈拉磷块岩',
         en='Moroccan phosphorites', ma=90, ma_lo=100, ma_hi=80,
         lon=-7.5, lat=32.5, region='摩洛哥 Oulad Abdoun', terrane='gond_c',
         facies='海相磷块岩与泥灰岩互层',
         climate='陆架上升流', grade='B',
         source='北非 Phosphorite 综述（Late Cretaceous–Eocene）',
         note='磷块岩主要靠上升流；这给出 90 Ma 北非西岸的洋流条件'),
    dict(id='lit_glendonite_aus', kind='lithofacies', name='澳洲 Eromanga 冰晶石',
         en='Eromanga Basin glendonites', ma=115, ma_lo=125, ma_hi=110,
         lon=141.0, lat=-26.0, region='澳洲昆士兰内陆', terrane='aus',
         facies='冰晶石（ikaite 假象）散布于海相泥岩',
         climate='近冰点（<5 °C）', grade='B',
         source='澳洲博物馆资料；Sheard 1978; 与 lit_vero_135 同类',
         note='ikaite 只在近冰点稳定，是「高纬冷水」的直接矿物证据'),
    dict(id='lit_chalk', kind='lithofacies', name='欧洲白垩（Chalk）',
         en='Chalk Group', ma=85, ma_lo=100, ma_hi=66,
         lon=1.3, lat=51.1, region='英国多佛—德国', terrane='laur_e',
         facies='颗石藻软泥成岩的白垩，含燧石结核',
         climate='温暖陆表海、低陆源输入', grade='A',
         source='Hancock 1975; 白垩系地层综述',
         note='颗石藻繁盛要求水体温暖且低浊；'
              '同时说明此时该区是海不是陆'),
    # ══ 大火成岩省 ════════════════════════════════════════════════════
    dict(id='ev_camp', kind='event', name='中大西洋岩浆省（CAMP）', en='CAMP',
         ma=199, ma_lo=201, ma_hi=197, lon=-7.5, lat=31.0,
         region='摩洛哥—北美—南美—伊比利亚', terrane=None,
         facies='大陆溢流玄武岩、岩床、岩墙群', climate='CO₂ 与 SO₂ 脉冲',
         grade='A', source='Marzoli et al. 1999; Blackburn et al. 2013; '
                            'Ruiz-Martínez et al. 2012 (EPSL)',
         note='面积 1.1×10^7 km²、体积 2.5×10^6 km³；'
              '与三叠纪末大灭绝同期，也是泛大陆裂解的开始'),
    dict(id='ev_karoo_ferrar', kind='event', name='卡鲁—费拉尔', en='Karoo-Ferrar',
         ma=182, ma_lo=184, ma_hi=180, lon=28.0, lat=-30.0,
         region='南非—南极—塔斯曼', terrane=None,
         facies='大陆溢流玄武岩与侵入岩床', climate='CO₂ 脉冲',
         grade='A', source='Duncan et al. 1997; Pálfy & Smith 2000',
         note='体积 >2.5×10^6 km³；与托阿尔期缺氧事件同期'),
    dict(id='ev_parana', kind='event', name='巴拉那—埃滕德卡', en='Paraná-Etendeka',
         ma=134, ma_lo=135.0, ma_hi=132.0, lon=-50.0, lat=-25.0,
         region='巴西南部—纳米比亚', terrane=None,
         facies='大陆溢流玄武岩（低 Ti 与高 Ti 两期）',
         climate='CO₂ 脉冲，可能触发 Weissert 事件',
         grade='A', source='Renne et al. 1992; Rossetti et al. 2018; '
                            'Gomes & Vasconcelos 2021 (Geosci. Front.)',
         note='主期 135.0±0.6 → 133.2±0.3 Ma，仅 1.6–3.0 Myr；'
              '面积 1.5×10^6 km²'),
    dict(id='ev_ontong', kind='event', name='翁通爪哇海台', en='Ontong Java Plateau',
         ma=122, ma_lo=125, ma_hi=120, lon=159.0, lat=-3.0,
         region='西南太平洋', terrane=None,
         facies='大洋溢流玄武岩，厚达 35 km', climate='海底喷发、CO₂',
         grade='A', source='Saunders et al. 1996; Coffin & Eldholm 1994',
         note='面积 1.86×10^6 km²、体积 8.4×10^6 km³，'
              '是地球上最大的火山省——它必须在泛大洋里，不能在陆上'),
    dict(id='ev_halip', kind='event', name='高北极大火成岩省', en='HALIP',
         ma=120, ma_lo=130, ma_hi=95, lon=20.0, lat=80.0,
         region='斯瓦尔巴—法兰士约瑟夫地—北极群岛', terrane=None,
         facies='溢流玄武岩、岩床（Sverdrup 盆地）', climate='CO₂',
         grade='B', source='Tegner et al. 2011; Senger et al. 2014',
         note='130–95 Ma 长期间歇喷发；约束北极地区当时的陆地位置'),
    dict(id='ev_rajmahal', kind='event', name='拉杰马哈尔玄武岩', en='Rajmahal Traps',
         ma=116, ma_lo=118, ma_hi=115, lon=87.5, lat=24.5,
         region='印度东部', terrane=None,
         facies='大陆溢流玄武岩', climate='CO₂',
         grade='B', source='Kent et al. 2002; 印度 Kerguelen 热点综述',
         note='与克格伦热点相关，印度—南极分离的前奏'),
    dict(id='ev_madagascar', kind='event', name='马达加斯加玄武岩', en='Madagascar LIP',
         ma=88, ma_lo=93, ma_hi=88, lon=45.0, lat=-22.0,
         region='马达加斯加', terrane=None,
         facies='溢流玄武岩与岩墙', climate='CO₂',
         grade='B', source='Storey et al. 1995; Torsvik et al. 1998',
         note='印度—马达加斯加分离的直接产物；'
              '与 88 Ma 的海洋缺氧事件同期'),
    dict(id='ev_deccan', kind='event', name='德干玄武岩', en='Deccan Traps',
         ma=66, ma_lo=66.3, ma_hi=65.5, lon=75.0, lat=19.0,
         region='印度西部', terrane=None,
         facies='大陆溢流玄武岩，西部厚度达 2.5 km', climate='CO₂ 与 SO₂',
         grade='A', source='Courtillot et al. 1986; Chenet et al. 2009; '
                            'Schoene et al. 2019',
         note='原始面积 1.5–2.5×10^6 km²；'
              '与 K–Pg 同日寸，但主期在撞击前后各约 0.5 Myr'),
    # ══ 撞击构造 ══════════════════════════════════════════════════════
    dict(id='ev_manicouagan', kind='event', name='曼尼古根撞击', en='Manicouagan',
         ma=214, ma_lo=215, ma_hi=213, lon=-68.7, lat=51.4,
         region='加拿大魁北克', terrane=None,
         facies='撞击熔融岩与冲击石英；现为环形湖', climate='短期尘埃',
         grade='A', source='Hodych & Dunning 1992; Ramezani et al. 2005',
         note='直径约 100 km；与 Rochechouart (~213 Ma) 同期，'
              '但**不是**三叠纪末大灭绝的主因（大灭绝在 ~201.5 Ma）'),
    dict(id='ev_morokweng', kind='event', name='摩洛昆撞击', en='Morokweng',
         ma=145, ma_lo=145.8, ma_hi=144.2, lon=23.5, lat=-26.3,
         region='南非西北省', terrane=None,
         facies='撞击角砾岩与熔融岩，埋于喀拉哈里沙下',
         climate='短期尘埃', grade='A',
         source='Koeberl et al. 1997; Hart et al. 1997; Reimold et al. 1999',
         note='直径 ≥70 km；2006 年钻到 25 cm 的 L 球粒陨石碎块，极罕见'),
    dict(id='ev_mjolnir', kind='event', name='米约尔尼尔撞击', en='MjØlnir',
         ma=143, ma_lo=145, ma_hi=140, lon=29.7, lat=73.8,
         region='挪威巴伦支海', terrane=None,
         facies='海洋撞击坑，被后期沉积覆盖', climate='短期',
         grade='A', source='Dypvik et al. 1996 (Geology 24)',
         note='直径约 40 km；与 Morokweng、Gosses Bluff 构成 ~145 Ma 撞击簇'),
    dict(id='ev_chicxulub', kind='event', name='希克苏鲁伯撞击', en='Chicxulub',
         ma=66, ma_lo=66.1, ma_hi=66.0, lon=-89.5, lat=21.3,
         region='墨西哥尤卡坦', terrane=None,
         facies='撞击角砾岩、冲击石英、球粒；坑径约 180 km',
         climate='撞击冬天、硫酸盐气溶胶', grade='A',
         source='Schulte et al. 2010 (Science 327); Renne et al. 2013',
         note='靶岩是厚层石膏，硫酸盐气溶胶是气候效应的主因'),
    # ══ 缺氧事件 ══════════════════════════════════════════════════════
    dict(id='ev_oae1a', kind='event', name='阿普特早期缺氧事件（Selli）',
         en='OAE 1a / Selli Event', ma=120, ma_lo=121, ma_hi=119,
         lon=12.5, lat=43.0, region='意大利翁布里亚—马尔凯（模式剖面）',
         terrane=None, facies='纹层状黑色页岩（Livello Selli）',
         climate='温室峰、低纬海表 35–40 °C', grade='A',
         source='Jenkyns 2010; Erba et al. 2010; 综述见 Phil. Trans. R. Soc. A 376',
         note='持续约 1.0–1.3 Myr；与翁通爪哇海台就位同期'),
    dict(id='ev_oae2', kind='event', name='森诺曼—土伦缺氧事件（Bonarelli）',
         en='OAE 2 / Bonarelli Event', ma=94, ma_lo=95, ma_hi=93,
         lon=12.5, lat=43.4, region='意大利 Gubbio（模式剖面）',
         terrane=None, facies='1 m 厚黑色页岩（Livello Bonarelli）',
         climate='温室峰、底层水最暖', grade='A',
         source='Schlanger & Jenkyns 1976; Tsikos et al. 2004; '
                'Sageman et al. 2006',
         note='持续约 0.8 Myr（西藏南部高分辨率剖面）；全球性但强度分区'),
    # ══ 古纬度锚点（用文献值，专门校验旋转）═══════════════════════════
    dict(id='anc_indi_kpg', kind='paleolat', name='印度 K–Pg 古纬度（德干古地磁）',
         en='India paleolatitude at K–Pg', ma=66, ma_lo=68, ma_hi=64,
         lon=75.0, lat=19.0, region='印度德干', terrane='indi',
         facies=None, climate=None, grade='A',
         source='Vandamme et al. 1991; Torsvik et al. 2012; '
                '德干后北漂 >50° 反推',
         note='文献值约 −30°S（另有重建给 −10…−20°S，属模型分歧）；'
              '用来直接检验我们这条链在 66 Ma 的印度纬度'),
    dict(id='anc_aus_cenom', kind='paleolat', name='澳洲中白垩古纬度',
         en='Australia Cenomanian paleolatitude', ma=100, ma_lo=105, ma_hi=95,
         lon=147.8, lat=-29.4, region='澳洲东部', terrane='aus',
         facies=None, climate=None, grade='A',
         source='Matthews et al. 2016（古纬网格）; Li & Powell 2001',
         note='文献给闪电岭 ~60°S、Winton ~52°S、维多利亚 ~68°S；'
              '三点在同一条经向梯度上，可同时检验纬度与「南北压缩」'),
    dict(id='anc_anta_kpg', kind='paleolat', name='南极半岛 K–Pg 古纬度',
         en='Antarctic Peninsula paleolatitude', ma=68, ma_lo=72, ma_hi=66,
         lon=-56.7, lat=-64.3, region='南极半岛', terrane='anta',
         facies=None, climate=None, grade='A',
         source='Bowman et al. 2014; Hathway 2000',
         note='文献值 ~65°S，且明确「自白垩纪以来基本未动」'),
    dict(id='anc_eur_mjuras', kind='paleolat', name='中侏罗欧洲纬度梯度',
         en='European Middle Jurassic latitudinal gradient', ma=168,
         ma_lo=174, ma_hi=163, lon=9.0, lat=48.5,
         region='巴黎盆地—东格陵兰', terrane='laur_e',
         facies=None, climate=None, grade='A',
         source='Smith et al. 1981; Callomon & Birkelund 1980; '
                'GEUS 中侏罗综述',
         note='南端特提斯北缘 28°N、东格陵兰 48°N；'
              '碳酸盐台地在南、缺失在北，菊石分三省——'
              '一条同时约束纬度梯度与「同纬不同相」的证据'),
]


EXPECT = {'bio_elrhaz': 'land', 'bio_bahariya': 'coast', 'bio_lameta': 'land', 'bio_intertrap': 'land', 'bio_grimancreek': 'land', 'bio_winton': 'land', 'bio_candeleros': 'land', 'bio_vacamuerte': 'sea', 'bio_seymour': 'sea', 'bio_ilek': 'land', 'bio_madygen': 'land', 'bio_balabansai': 'land', 'bio_kayenta': 'land', 'bio_holzmaden': 'sea', 'bio_newark': 'land', 'lit_dachstein': 'sea', 'lit_aquilco': 'coast', 'lit_navajo': 'land', 'lit_kansk': 'land', 'lit_bauxite_prov': 'land', 'lit_phos_mar': 'sea', 'lit_glendonite_aus': 'sea', 'lit_chalk': 'sea', 'ev_camp': 'land', 'ev_karoo_ferrar': 'land', 'ev_parana': 'land', 'ev_ontong': 'sea', 'ev_halip': 'land', 'ev_rajmahal': 'land', 'ev_madagascar': 'land', 'ev_deccan': 'land', 'ev_manicouagan': 'land', 'ev_morokweng': 'land', 'ev_mjolnir': 'sea', 'ev_chicxulub': 'coast', 'ev_oae1a': 'sea', 'ev_oae2': 'sea', 'anc_indi_kpg': 'skip', 'anc_aus_cenom': 'skip', 'anc_anta_kpg': 'skip', 'anc_eur_mjuras': 'skip'}


def main():
    for it in NEW:
        # expect 是「这条证据要求地图做什么」：陆生落陆、海相落海。
        # 先声明再检验，不能事后按结果改判据。
        it['expect'] = EXPECT[it['id']]
        plo, pla, pid, how = L.paleo(it['lon'], it['lat'], it['ma'])
        it['palon'], it['palat'] = plo, pla
        it['plate_id'], it['loc_method'] = pid, how

    v1p = os.path.join(ROOT, 'data', 'evidence_v1.json')
    v1 = json.load(open(v1p, encoding='utf-8'))
    old = {it['id'] for it in v1['items']}
    add, dup = [], []
    for it in NEW:
        (dup if it['id'] in old else add).append(it)

    items = list(v1['items']) + add
    kinds, grades = {}, {}
    for it in items:
        kinds[it.get('kind')] = kinds.get(it.get('kind'), 0) + 1
        grades[it.get('grade')] = grades.get(it.get('grade'), 0) + 1

    out = {
        'version': 'v2',
        'doc': '证据库。每条只记现代经纬度 + 年代；古坐标由 '
               'tools/locate_evidence.py 用 PALEOMAP 旋转自行计算，'
               '不抄论文古坐标。v1 部分沿用 build_evidence.py。',
        'counts': {'total': len(items), 'kind': kinds, 'grade': grades,
                   'v2_added': len(add), 'dup_skipped': len(dup)},
        'items': items,
    }
    p = os.path.join(ROOT, 'data', 'evidence_v2.json')
    json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False,
              indent=1)

    print('v1 %d 条 + 新增 %d 条（跳过重复 %d）= %d 条 → %s (%.0f KB)'
          % (len(v1['items']), len(add), len(dup), len(items),
             os.path.basename(p), os.path.getsize(p) / 1024.0))
    print('类型：', kinds)
    print('等级：', grades)
    print('\n新增条目古坐标（PALEOMAP 自算）：')
    print('%-26s %6s %7s %7s %7s  %s'
          % ('名称', 'Ma', '现代经', '古经', '古纬', '分配'))
    for it in add:
        print('%-26s %6s %7.1f %7.1f %7.1f  %s'
              % (it['name'][:26], it['ma'], it['lon'], it['palon'],
                 it['palat'], it['loc_method']))


if __name__ == '__main__':
    main()
