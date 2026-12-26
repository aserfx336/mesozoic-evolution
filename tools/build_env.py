# -*- coding: utf-8 -*-
"""把生物群产地读成**生境期望**：这一处当时应该多湿。

为什么单独一层
──────────────
文献库里 `biota` 的 `constrains` 是一句话（策展人从原文摘的），里面有环境
信息但没结构化。直接拿关键词去扫是不行的——实测 152 组里只有 31 组提到
环境，而其中一半是**对比句**（「与扎多赫塔的沙丘环境形成对照」「说明当时
华北不是沙漠」），扫出来正好反了。所以这一层是**人工判读**。

两级依据，分开记
────────────────
`basis` 只有两个值，判据与台账都按它分层统计：

  quote      文献库那一句里**直接说了**干湿（把原句抄在 why 里，可逐条回查）
  formation  那一句没说，依据是**这套地层的岩性通识**（红层+钙质结核、
             风成砂岩、含煤系、湖相灰岩……）。地层岩性本身是气候证据，
             但它比一句话弱一档——所以标出来，谁都可以只信 quote 那一层。

四档，都对着 Holdridge 的湿度省与 Walter 的干旱月定义写：

  arid      P ≤ 450，biome ∈ {干旱荒漠, 半干旱疏林, 地中海灌丛}
  semiarid  P 200–900，biome ∈ {上面三项, 热带旱季林}
  humid     P ≥ 750，biome ∈ {雨林, 季雨林, 常绿阔叶, 暖温带混交, 凉温带针叶}
  wetland   只要不是荒漠（湖泊、潟湖、三角洲、河泛平原——证明有水，不证明多雨）

`arid` 为什么收「地中海灌丛」：这套 biome 里**没有冷荒漠**（戈壁、柴达木
那种「降水 100–400 mm 但年均温 5–10 °C」的类型），中纬的干会落到地中海
灌丛。判据该认这个差，而不是逼模型编一个不存在的 biome。

**不判温度**：温度那一侧已有 34 条气候点与古纬度判据，这里只管水。

用法：python tools/build_env.py      → data/env_v1.json
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'env_v1.json')

# id → (档, 依据级别, 依据)。why 里凡是引号内的都是文献库 `constrains`
# 或 `note` 的原话；标【地层】的是岩性通识。
ENV = {
    # ══ 干旱：风成砂 ═══════════════════════════════════════════════
    ('bt_djadochta', 'arid', 'quote'):
        '「埋藏于风成砂中，是『亚洲内陆干旱带』的生物证据」——风成砂是最硬'
        '的干旱证据：沙粒要被搬运，就得有长干季',

    # ══ 半干旱：红层 + 钙质古土壤 + 季节性 ═════════════════════════
    ('bt_morrison_paleosol', 'semiarid', 'quote'):
        '「钙质古土壤（calcrete）指示年降水 300–700 mm 的季节性干旱」——'
        '原文直接给了区间',
    ('bt_morrison_plant', 'semiarid', 'quote'):
        '「蕨类—苏铁—松柏的低分异度组合，与同层的钙质古土壤一起指示'
        '半干旱季节性气候」',
    ('bt_morrison_dino', 'semiarid', 'quote'): '同莫里森组，与上两条同层',
    ('bt_ischigualasto', 'semiarid', 'quote'):
        '「碳同位素显示当时是季风性半干旱」',
    ('bt_chinle', 'semiarid', 'quote'):
        '「与南美的同期组合差异明显，说明低纬干旱带起了隔离作用」——'
        '钦利组本身是红层 + 钙质层',
    ('bt_kayenta', 'semiarid', 'quote'):
        '凯恩塔组与钦利组同属 Glen Canyon 群的红层序列（同一条干旱带）',
    ('bt_wealden_flora', 'semiarid', 'quote'):
        '「亚热带蕨类—苏铁组合，指示季节性干湿」',
    ('bt_wealden_dino', 'semiarid', 'formation'):
        '【地层】威尔登群是季节性干湿的河泛平原：古土壤以钙质结核与'
        '铁质斑块为主，与同一层位的植物群（上一条）互证',
    ('bt_wessex', 'semiarid', 'quote'):
        '「它的炭屑层说明周围有野火（季节性干旱的旁证）」',
    ('bt_nemegt', 'semiarid', 'quote'):
        '「河流—泛滥平原环境，与扎多赫塔的沙丘环境形成对照：同地区 '
        '10 Myr 内从干变湿」——比扎多赫塔湿，但仍是季节性',
    ('bt_solnhofen_lagerstaette', 'semiarid', 'quote'):
        '「它的存在要求周围是干旱台地（无陆源）」——潟湖本身是水，'
        '判的是它周围',
    ('bt_solnhofen_plants', 'semiarid', 'quote'):
        '「低分异度的掌鳞杉—苏铁组合，与『干旱台地 + 无陆源输入』的'
        '沉积学结论一致」——掌鳞杉科（Classopollis）是干热指示',
    ('bt_tendaguru_plants', 'semiarid', 'quote'):
        '「以掌鳞杉科与真蕨为主，Classopollis 高值；说明东非当时是'
        '季节性干旱的低纬海岸」',
    ('bt_eggs_china', 'semiarid', 'quote'):
        '「半干旱红层环境中有大量恐龙繁殖」',
    ('bt_brazil_bauru', 'semiarid', 'quote'):
        '「巴西晚白垩是半干旱的河泛平原」',
    ('bt_ukhaa_tolgod', 'semiarid', 'quote'):
        '「把『戈壁晚白垩是多沙丘 + 季节性水系』钉住」——有沙丘也有水，'
        '所以是 semiarid 不是 arid',
    ('bt_oviraptor_nest', 'semiarid', 'formation'):
        '【地层】窃蛋龙巢产在扎多赫塔—奈梅格特之间的风成—河湖过渡层，'
        '与上一条同一片戈壁',
    ('bt_khermeen_tsav', 'semiarid', 'formation'):
        '【地层】巴伦戈约特组以风成砂岩为主，夹薄层钙质古土壤；'
        '与扎多赫塔同属戈壁干旱带，但比它稍湿',
    ('bt_lufeng', 'semiarid', 'formation'):
        '【地层】禄丰组是紫红色泥岩夹钙质结核与砂岩的红层，'
        '典型半干旱季节性泛滥平原',
    ('bt_shaximiao', 'semiarid', 'formation'):
        '【地层】下沙溪庙组以紫红色泥岩为主、夹透镜状砂岩，'
        '钙质结核常见——与禄丰同一套红层气候',
    ('bt_loscolorados', 'semiarid', 'formation'):
        '【地层】洛斯科罗拉多组是红色河泛平原（含钙质层与风成夹层），'
        '比其下的伊斯基瓜拉斯托更干',
    ('bt_lameta', 'semiarid', 'formation'):
        '【地层】拉梅塔组以河流相砂岩夹钙质古土壤为主，'
        '德干玄武岩喷发前是季节性干旱的低地',
    ('bt_phu_kradung', 'semiarid', 'formation'):
        '【地层】呵叻群的红色砂岩与钙质结核是东南亚早白垩的典型'
        '季节性干旱陆相层',
    ('bt_clarens_eggs', 'semiarid', 'formation'):
        '【地层】克拉伦斯组下部是河泛平原、上部转风成砂岩——'
        '蛋窝在河流相段，所以记 semiarid 而不是 arid',
    ('bt_lourinha', 'semiarid', 'formation'):
        '【地层】洛里尼扬组是红层与钙质古土壤的旋回，'
        '与莫里森同一套季节性气候',
    ('bt_cloverly', 'semiarid', 'formation'):
        '【地层】克洛弗利组以钙质古土壤与红层为主，'
        '西部内陆海道首次海侵之前的干旱泛滥平原',

    # ══ 湿润：煤、湿热林、湖相 ═════════════════════════════════════
    ('bt_damodar', 'humid', 'quote'): '「含煤层」——煤要全年积水',
    ('bt_yima', 'humid', 'quote'):
        '「与煤层共生；说明当时华北不是沙漠」——这一条正是为反驳'
        '「华北当时是沙漠」写的',
    ('bt_yuanmou', 'humid', 'quote'):
        '「Coniopteris—Nilssonia 组合，指示温暖湿润」',
    ('bt_fergana', 'humid', 'quote'):
        '「中亚的侏罗纪含煤盆地植物群：说明中亚当时是湿润的河湖低地，'
        '不是沙漠」',
    ('bt_molteno', 'humid', 'quote'): '「河泛平原上的蕨类—种子蕨林」',
    ('bt_yixian', 'humid', 'quote'):
        '「热河生物群的核心层位」——湖相、含煤线与油页岩，'
        '东亚早白垩的湿润低地',
    ('bt_jiufotang', 'humid', 'quote'): '九佛堂组与义县组同属热河群湖相序列',
    ('bt_jehol_insect', 'humid', 'quote'): '「热河湖相的三联化石」',
    ('bt_jehol_fish', 'humid', 'quote'): '「热河层的标志化石…东亚湖相地层」',
    ('bt_jehol_bird', 'humid', 'quote'): '热河群湖相',
    ('bt_jehol_mammal', 'humid', 'quote'): '热河群湖相',
    ('bt_jehol_angiosperm', 'humid', 'quote'):
        '「Archaefructus…水生、无花瓣」——水生被子植物，湖沼',
    ('bt_daohugou_insect', 'humid', 'quote'):
        '「燕辽生物群的昆虫组合」——与热河同属一套湖相—河湖沉积',
    ('bt_daohugou_salamander', 'humid', 'quote'):
        '「Chunerpeton（蝾螈）…同层还有滑翔哺乳与半水生哺乳」',
    ('bt_myanmar_amber', 'humid', 'quote'): '「说明东南亚当时是湿热岛弧林」',
    ('bt_myanmar_ant', 'humid', 'quote'):
        '「它同时给『东南亚当时是湿热林』一个独立证据」',
    ('bt_lebanon_amber', 'humid', 'quote'): '「热带—亚热带海岸林」',
    ('bt_amber_iberia', 'humid', 'quote'): '「指示湿热的海岸林」',
    ('bt_newjersey_amber', 'humid', 'quote'):
        '「土伦期的琥珀…与欧洲同期琥珀群共有属」——琥珀林需成林',
    ('bt_amber_charentes', 'humid', 'formation'):
        '【地层】琥珀是树脂在**成林的湿润**环境里才大量堆积的；'
        '夏朗德琥珀含大量被子植物花粉，属欧洲白垩纪琥珀林体系',
    ('bt_lauraceae_amber', 'humid', 'formation'):
        '【地层】同缅甸琥珀林；三维花朵能保存，说明是原地树脂埋藏',
    ('bt_chubut', 'humid', 'quote'):
        '「Dicroidium—本内苏铁组合」——冈瓦纳温带湿润植物群',
    ('bt_vega', 'humid', 'quote'):
        '「南洋杉—假山毛榉林」——假山毛榉（Nothofagus）是湿润温带林的优势属',
    ('bt_vega_bird', 'humid', 'quote'): '同维加岛，与上一条同一片林',
    ('bt_angiosperm_origin', 'humid', 'quote'):
        '「它的扩散要求陆桥与低纬湿润带同时存在」',
    ('bt_dinosaur_park', 'humid', 'formation'):
        '【地层】恐龙公园组是海岸平原的河泛平原与沼泽，'
        '被子植物与蕨类混生——北美晚白垩最湿的一档',
    ('bt_hellcreek_dino', 'humid', 'formation'):
        '【地层】地狱溪组是温暖湿润的洪泛平原（含泥炭与淡水碳酸盐），'
        '与上一条同属西部内陆海道东岸的低地',
    ('bt_anzu', 'humid', 'formation'): '【地层】同地狱溪组',
    ('bt_hellcreek_plant', 'humid', 'formation'): '【地层】同地狱溪组',

    # ══ 湿地：只排除荒漠 ═══════════════════════════════════════════
    ('bt_santana', 'wetland', 'quote'): '「潟湖—河口环境」',
    ('bt_santana_fish', 'wetland', 'quote'): '「潟湖—海湾的原地埋藏」',
    ('bt_santana_pterosaur', 'wetland', 'quote'): '桑塔纳组，同上',
    ('bt_tendaguru_dino', 'wetland', 'quote'): '「潮坪—潟湖边缘的堆积」',
    ('bt_tendaguru_bonebed', 'wetland', 'quote'):
        '「它的沉积环境说明东非当时是浅海边缘的低地，不是内陆」',
    ('bt_kemkem', 'wetland', 'quote'): '「河口—滨岸的鱼类富集层」',
    ('bt_kemkem_vertebrate', 'wetland', 'quote'): '「河流—三角洲的富集层」',
    ('bt_spinosaurus_aquatic', 'wetland', 'quote'):
        '「说明当时的北非是河网密布的低地，不是沙漠腹地」',
    ('bt_solnhofen_archaeopteryx', 'wetland', 'quote'):
        '「全部来自索伦霍芬的潟湖相」',
    ('bt_solnhofen_rhamphorhynchus', 'wetland', 'formation'):
        '【地层】同索伦霍芬潟湖（静水、盐度分层、缺氧的碳酸盐潟湖）',

    ('bt_cerin', 'wetland', 'quote'): '「潟湖—台地环境」',
    ('bt_pietraroja', 'wetland', 'quote'): '「台地—潟湖环境」',
    ('bt_purbeck', 'wetland', 'quote'): '「淡水—潟湖层」',
    ('bt_las_hoyas', 'wetland', 'formation'):
        '【地层】拉斯奥亚斯是喀斯特湖（静水碳酸盐）堆积，'
        '与热河同类型的湖相 Konservat-Lagerstätte',
    ('bt_crato', 'wetland', 'quote'):
        '「克拉图的湖相灰岩…与桑塔纳组同属一个盆地，但环境更偏陆相」',
    ('bt_charophyte', 'wetland', 'quote'):
        '「轮藻是淡水—微咸水的指示…欧洲当时是大片低地湖泊与潟湖，'
        '不是沙漠」',
    ('bt_charophytes_cret', 'wetland', 'quote'):
        '「轮藻—介形虫组合指示淡水—微咸水湖泊」',
    ('bt_ostracod', 'wetland', 'quote'):
        '「Cypridea…说明当时存在大量陆相湖泊与河流」',
    ('bt_tetori', 'wetland', 'quote'): '「陆相—河口层」',
    ('bt_bahariya_dino', 'wetland', 'quote'): '「北非滨岸—河口的大型兽脚类组合」',
    ('bt_wadi_milk', 'wetland', 'quote'):
        '「说明撒哈拉—苏丹当时是一条连片低地」',
    ('bt_kota', 'wetland', 'quote'): '「印度早侏罗是河湖低地」',
    ('bt_shishugou', 'wetland', 'formation'):
        '【地层】石树沟组是灰绿色泥岩夹凝灰岩的湖相—河湖相，'
        '与准噶尔含煤的西山窑组上下相接',
    ('bt_karatau', 'wetland', 'formation'):
        '【地层】卡拉套的昆虫产在淡水湖相灰岩（纸片状灰岩）里，'
        '是湖盆而非干旱沙丘',
    ('bt_broome_tracks', 'wetland', 'quote'):
        '「说明澳北在当时是潮坪—潟湖低地」',
    ('bt_korean_hammer', 'wetland', 'quote'):
        '「东亚早白垩湖岸鸟类群集」——足迹成群出现在湖岸泥坪',
    ('bt_chaoyang_eggs', 'wetland', 'quote'):
        '「它说明湖岸阶地是恐龙的繁殖场所」',
    ('bt_jehol_lizard', 'wetland', 'quote'):
        '「它们把『湖岸—林下有完整的小型脊椎动物群落』补上」',
    ('bt_jehol_taphonomy', 'wetland', 'quote'):
        '「火山灰快速埋藏 + 湖底缺氧」——缺氧的湖底',
    ('bt_montsec', 'wetland', 'quote'):
        '「蛋窝与轮藻说明南欧当时是季节性湖泊低地」',
    ('bt_maevarano', 'wetland', 'formation'):
        '【地层】马埃瓦拉诺组是河流—三角洲相（含淡水鱼与鳄类），'
        '马达加斯加西北的滨海低地',
    ('bt_tanis', 'wetland', 'quote'):
        '「K-Pg 界线当天的涌浪堆积」——河道里的滞留沉积',
    ('bt_tracks_gobi', 'wetland', 'quote'):
        '「说明当时有湖岸低地」——足迹保存在湖岸泥坪上',
    ('bt_erlian', 'wetland', 'quote'):
        '「说明戈壁—内蒙古当时是连片低地，没有海峡」',
    ('bt_two_medicine', 'wetland', 'formation'):
        '【地层】双药组是火山灰夹湖相—河泛平原，巢群在湖边阶地上',
    ('bt_horseshoe_canyon', 'wetland', 'formation'):
        '【地层】马蹄谷组是河泛平原砂岩与泥岩，骨床在河道滞留沉积里',
    ('bt_isalo', 'wetland', 'formation'):
        '【地层】伊萨洛组是河流相砂岩夹植物层，马达加斯加中西部的低地',
    ('bt_jiayin', 'wetland', 'formation'):
        '【地层】嘉荫群是河湖相砂泥岩，黑龙江边的低地',
    ('bt_lourinha_turtle', 'semiarid', 'formation'):
        '【地层】同洛里尼扬组（红层与钙质古土壤旋回），与上面的恐龙条目同层',
    ('bt_tendaguru_theropod', 'wetland', 'formation'):
        '【地层】兽脚类产在与骨床同一套潮坪—潟湖边缘的层位（见 '
        'bt_tendaguru_bonebed），所以按水体记，不按周围的干台地记',
    ('bt_cedar_mountain', 'semiarid', 'formation'):
        '【地层】雪松山组以钙质古土壤与红绿杂色泥岩为主，'
        '西部内陆海道扩张前的干旱泛滥平原',
    ('bt_cerro_barcino', 'wetland', 'formation'):
        '【地层】塞罗巴尔西诺组是河流相火山碎屑岩夹古土壤，'
        '「南美南部当时是连片低地」的落脚点',
    ('bt_winton_dino', 'semiarid', 'formation'):
        '【地层】温顿组含大量蒙脱石与钙质古土壤（vertisol），'
        '是强季节性干湿的泛滥平原',
}

# 152 组里剩下的这些**不能判**（或不该用降水判）。逐条给理由，
# 否则「没判」和「判不了」混在一起，等于把账含糊过去。
#   polar   极区：约束是温度/无冰，不是水分
#   belt    是分区或带，不是一个点（ref 只是代表点）
#   route   扩散路线：约束的是连通性，不是当地气候
#   age     年代学/埋藏学：不指示水分
#   mixed   多产地合并成一条
#   flora   植物群只给区系归属，没给干湿
SKIP = {
    'bt_hanson': ('polar', '横贯南极 75–80°S：这条的证据是「有森林、无霜轮」，'
                           '约束温度不约束降水'),
    'bt_hanson_plant': ('polar', '同上，硅化木年轮无霜轮'),
    'bt_mount_kirkpatrick': ('polar', '南纬 80° 的恐龙：证明极区有陆，不指示湿度'),
    'bt_antarctic_dino': ('polar', '南极 65–70°S：同上'),
    'bt_lightning_ridge': ('polar', '澳东南高纬，证据点是「冷温带动物群」'),
    'bt_eumeralla': ('polar', '南纬 70–75°，证据点是「能越冬」'),
    'bt_classopollis': ('belt', '低纬干旱带的高值带，不是一个点'),
    'bg_realm_palyno': ('belt', '孢粉分区界线'),
    'bg_realm_plant_jur': ('belt', '植物区系界线（40–45°N）'),
    'bg_realm_dino_laurasia': ('belt', '两大陆动物区'),
    'bg_realm_dino_gondwana': ('belt', '两大陆动物区'),
    'bg_realm_ostracod': ('belt', '非海相介形虫分区'),
    'bg_realm_charophyte': ('belt', '轮藻分区'),
    'bt_dinosaur_global': ('belt', '全球分布，没有单点'),
    'bt_coprolite': ('mixed', '粪化石/胃内容物横跨 150–66 Ma 与多个产地'),
    'bt_mammal_jurassic': ('mixed', '燕辽—石树沟合并成一条'),
    'bt_multituberculate': ('route', '多瘤齿兽的扩散路线'),
    'bt_ceratopsian_asia': ('route', '角龙的亚洲→北美路线'),
    'bt_hadrosaur_route': ('route', '鸭嘴龙的白令双向扩散'),
    'bt_sauropod_gondwana': ('route', '泰坦龙的南美—南极—澳洲路线'),
    'bg_beringia': ('route', '白令陆桥（距离判据，不是气候）'),
    'bt_jehol_geochron': ('age', '凝灰岩年代'),
    'bt_morrison_age': ('age', '凝灰岩年代'),
    'bt_burmese_age': ('age', '锆石 U-Pb 年代'),
    'bt_jehol_isotope': ('age', '氧同位素给的是**温度**（10–12 °C），'
                                '不是降水；而且它已被当作「冷冬大陆性」的'
                                '温度证据用于气候判据'),
    'bt_eromanga_flora': ('flora', '与海相层互层，只说「陆上仍有植被」'),
    'bt_boreal_plants_jur': ('flora', '北方温带植物区，只给区系'),
    'bt_gondwana_flora2': ('flora', '冈瓦纳植物区系，只给连通性'),
    'bt_hateg': ('insular', '哈采格是特提斯北岸的孤岛：这条证据是岛屿侏儒化，'
                            '讲的是面积与隔离，不是湿度'),
    'bt_jehol_pterosaur': ('other', '这条讲翼膜保存与空中生态位分异，不涉及水分'),
    'bt_nusplingen': ('sea', '海绵礁—潟湖相（海百合、鲨类），是海底不是陆地：'
                             '归陆海判据管'),
}

BAND = {
    'arid': ((0, 450),
             {'干旱荒漠', '半干旱疏林', '地中海灌丛', '寒荒漠'}),
    'semiarid': ((200, 900),
                 {'干旱荒漠', '半干旱疏林', '地中海灌丛', '热带旱季林',
                  '寒荒漠'}),
    'humid': ((750, 4000),
              {'热带雨林', '热带季雨林', '常绿阔叶林', '暖温带混交林',
               '凉温带针叶林', '冷温带湿润林'}),
    'wetland': (None, {'热带雨林', '热带季雨林', '常绿阔叶林', '暖温带混交林',
                       '凉温带针叶林', '冷温带湿润林', '地中海灌丛',
                       '半干旱疏林'}),
}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(os.path.join(ROOT, 'data', 'lit_db_v2.json'),
                         encoding='utf-8'))
    ids = {it['id'] for it in lit['items']}
    meta = {it['id']: it for it in lit['items']}
    grouped = {}
    for (k, env, basis), why in ENV.items():
        grouped[k] = (env, basis, why)

    miss = [k for k in grouped if k not in ids]
    if miss:
        print('⚠ 这些 id 在库里不存在：%s' % miss)

    out = {}
    for k, (env, basis, why) in grouped.items():
        if k not in ids:
            continue
        lo, ok = BAND[env]
        it = meta[k]
        out[k] = dict(env=env, basis=basis, why=why,
                      P=(list(lo) if lo else None),
                      biomes=sorted(ok),
                      zh=it['zh'], ma=it['ma'],
                      group=it.get('group'), habitat=it.get('habitat') or 'land')

    from collections import Counter
    land = [v for v in out.values() if v['habitat'] == 'land']
    sea = [v for v in out.values() if v['habitat'] != 'land']
    print('生境期望：%d 条（陆生 %d，海生 %d）' % (len(out), len(land), len(sea)))
    print('  档：' + '  '.join('%s %d' % (x, n) for x, n in
                              Counter(v['env'] for v in out.values()).most_common()))
    print('  依据：' + '  '.join('%s %d' % (x, n) for x, n in
                              Counter(v['basis'] for v in out.values()).most_common()))
    skip = {k: dict(code=v[0], why=v[1]) for k, v in SKIP.items() if k in ids}
    # 海生的产地一律不判降水：它们的「对不对」是「在不在水里」，已由
    # 陆海判据管。这里自动补上，免得 20 条海生条目看起来像漏判。
    for it in lit['items']:
        if (it['kind'] == 'biota' and it.get('ref')
                and it.get('habitat') == 'marine' and it['id'] not in out):
            skip.setdefault(it['id'], dict(
                code='sea', why='海生：由陆海判据判「在不在水里」，不判降水'))
    nb = [it for it in lit['items']
          if it['kind'] == 'biota' and it.get('ref') and it['id'] not in out
          and it['id'] not in skip]
    print('  不能判的 %d 组（逐条给理由），剩下 %d 组没交代：%s'
          % (len(skip), len(nb), [x['id'] for x in nb]))
    print('  理由分布：' + '  '.join('%s %d' % (x, n) for x, n in
                                  Counter(v['code'] for v in skip.values()).most_common()))
    json.dump({'_doc': '生物群产地的生境期望（人工判读，逐条附依据）。'
                       'basis=quote 是文献库原句，formation 是地层岩性通识。',
               'classes': {k: dict(P=(list(v[0]) if v[0] else None),
                                   biomes=sorted(v[1]))
                           for k, v in BAND.items()},
               'items': out, 'skipped': skip},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→ %s' % OUT)


if __name__ == '__main__':
    main()
