# -*- coding: utf-8 -*-
"""属 → 模式种（拉丁双名），供前端「中文名 + 学名」显示用。

来源
----
英文维基条目 taxobox 的 `type_species` 字段；单物种页（Speciesbox）取 `taxon`
或 `genus` + `species`。2026-11-15 经 us-wikipedia 镜像的 API 批量抓取，
请求加 `rvsection=0`（只取含 taxobox 的首段），每批 8 条——不加这个参数
整页 wikitext 会被截断，一批只能拿到 1–2 条。

规则
----
1. **只写抓得到的**。抓不到就不写，前端自动退回属名。不按词源拼、不按「最有名
   的那个种」猜（这是 2026-11 中文名翻车的同一个坑）。
2. **一律现行组合**。taxobox 若记原始组合（Triceratops 的 type_species 写作
   `Ceratops horridus`），按「属名 + 种加词」重写为 `Triceratops horridus`。
3. **模式种 ≠ 最知名种**。模式种是命名法概念，是次异名或存疑名也照录
   （Diplodocus longus 现为 nomen dubium，但它就是模式种）。
4. 模式种本身是次异名、显示出来会误导的，宁可不收（Dinodontosaurus：enwiki 记
   D. oliveirai，即 D. tener 的次异名）。

扩充方式
--------
按 8 条一批从镜像 API 抓，抓回来逐条贴进来。当前 30 条：20 条兽孔类 + 11 条
高知名度恐龙/翼龙（做显示效果基准）。
"""

TYPE_SPECIES = {
    # ── 兽孔类（20 条，2026-11-15 抓，仅 Dinodontosaurus 未收）────────────────
    'Alemoatherium':      'Alemoatherium huebneri',      # taxobox type_species
    'Aleodon':            'Aleodon brachyrhamphus',      # taxobox type_species（Crompton 1955）
    'Chaliminia':         'Chaliminia musteloides',      # taxobox type_species
    'Chiniquodon':        'Chiniquodon theotonicus',     # taxobox type_species（von Huene 1936）
    'Diegocanis':         'Diegocanis elegans',          # taxobox type_species（Martínez et al. 2013）
    'Ecteninion':         'Ecteninion lunensis',         # taxobox type_species（Martínez et al. 1996）
    'Exaeretodon':        'Exaeretodon argentinus',      # subdivision 标 (type)，原名 Belesodon argentinus
    'Ischigualastia':     'Ischigualastia jenseni',      # taxobox type_species（Cox 1962），单型属
    'Jachaleria':         'Jachaleria colorata',         # taxobox type_species
    'Massetognathus':     'Massetognathus pascuali',     # taxobox type_species（Romer 1967）
    'Oligokyphus':        'Oligokyphus triserialis',     # taxobox type_species
    'Placerias':          'Placerias hesternus',         # Speciesbox genus+species（单型属，Lucas 1904）
    'Probainognathus':    'Probainognathus jenseni',     # taxobox type_species（Romer 1970）
    'Santacruzgnathus':   'Santacruzgnathus abdalai',    # Speciesbox taxon（单型属）
    'Siriusgnathus':      'Siriusgnathus niemeyerorum',  # Speciesbox taxon（单型属）
    'Tessellatia':        'Tessellatia bonapartei',      # Speciesbox genus+species（单型属）
    'Therioherpeton':     'Therioherpeton cargnini',     # Speciesbox taxon（单型属）
    'Trucidocynodon':     'Trucidocynodon riograndensis',# Speciesbox taxon（单型属）
    # Dinodontosaurus：enwiki 记 type_species = D. oliveirai（Romer 1943），
    # 该名是 D. tener 的次异名。照录会显示一个已废弃的种名，故不收。


    # ── 恐龙类第一批（91 条，2026-11-15 抓；跳过 无）─────────────────────
    'Bactrosaurus':        'Bactrosaurus johnsoni',
    'Kelmayisaurus':       'Kelmayisaurus petrolicus',
    'Changzhousaurus':     'Changzhousaurus sinensis',
    'Psittacosaurus':      'Psittacosaurus mongoliensis',
    'Napaisaurus':         'Napaisaurus guangxiensis',
    'Xiangyunloong':       'Xiangyunloong fengming',
    'Siluosaurus':         'Siluosaurus zhanggiani',
    'Zhejiangosaurus':     'Zhejiangosaurus lishuiensis',
    'Tianyuraptor':        'Tianyuraptor ostromi',
    'Taohelong':           'Taohelong jinchengensis',
    'Pulaosaurus':         'Pulaosaurus qinglong',
    'Ruehleia':            'Ruehleia bedheimensis',
    'Ingentia':            'Ingentia prima',
    'Plateosaurus':        'Plateosaurus trossingensis',
    'Huanghetitan':        'Huanghetitan liujiaxiaensis',
    'Archaeocursor':       'Archaeocursor asiaticus',
    'Melanorosaurus':      'Melanorosaurus readi',
    'Euskelosaurus':       'Euskelosaurus browni',
    'Tianchisaurus':       'Tianchisaurus nedegoapeferima',
    'Agilisaurus':         'Agilisaurus louderbacki',
    'Jaxartosaurus':       'Jaxartosaurus aralensis',
    'Mussaurus':           'Mussaurus patagonicus',
    'Eshanosaurus':        'Eshanosaurus deguchiianus',
    'Ganzhousaurus':       'Ganzhousaurus nankangensis',
    'Jinchuanloong':       'Jinchuanloong niedu',
    'Lessemsaurus':        'Lessemsaurus sauropoides',
    'Zizhongosaurus':      'Zizhongosaurus chuanchengensis',
    'Huayangosaurus':      'Huayangosaurus taibaii',
    'Tatisaurus':          'Tatisaurus oehleri',
    'Corythoraptor':       'Corythoraptor jacobsi',
    'Edmontosaurus':       'Edmontosaurus regalis',
    'Antetonitrus':        'Antetonitrus ingenipes',
    'Lingwulong':          'Lingwulong shenqi',
    'Camelotia':           'Camelotia borealis',
    'Aardonyx':            'Aardonyx celestae',
    'Jingshanosaurus':     'Jingshanosaurus xinwaensis',
    'Barapasaurus':        'Barapasaurus tagorei',
    'Kotasaurus':          'Kotasaurus yamanpalliensis',
    'Bagaceratops':        'Bagaceratops rozhdestvenskyi',
    'Liliensternus':       'Liliensternus liliensterni',
    'Chinshakiangosaurus': 'Chinshakiangosaurus chunghoensis',
    'Adeopapposaurus':     'Adeopapposaurus mognai',
    'Leyesaurus':          'Leyesaurus marayensis',
    'Alxasaurus':          'Alxasaurus elesitaiensis',
    'Huashanosaurus':      'Huashanosaurus qini',
    'Jingiella':           'Jingiella dongxingensis',
    'Luoyanggia':          'Luoyanggia liudianensis',
    'Irisosaurus':         'Irisosaurus yimenensis',
    'Microhadrosaurus':    'Microhadrosaurus nanshiungensis',
    'Blikanasaurus':       'Blikanasaurus cromptoni',
    'Coloradisaurus':      'Coloradisaurus brevis',
    'Xiaosaurus':          'Xiaosaurus dashanpensis',
    'Mongolosaurus':       'Mongolosaurus haplodon',
    'Riojasaurus':         'Riojasaurus incertus',
    'Massospondylus':      'Massospondylus carinatus',
    'Yunnanosaurus':       'Yunnanosaurus huangi',
    'Tonganosaurus':       'Tonganosaurus hei',
    'Volkheimeria':        'Volkheimeria chubutensis',
    'Zhongyuansaurus':     'Zhongyuansaurus luoyangensis',
    'Nanningosaurus':      'Nanningosaurus dashiensis',
    'Lufengosaurus':       'Lufengosaurus huenei',
    'Shidaisaurus':        'Shidaisaurus jinae',
    'Tongnanlong':         'Tongnanlong zhimingi',
    'Qianjiangsaurus':     'Qianjiangsaurus changshengi',
    'Chuxiongosaurus':     'Chuxiongosaurus lufengensis',
    'Sanpasaurus':         'Sanpasaurus yaoi',
    'Yuanmouraptor':       'Yuanmouraptor jinshajiangensis',
    'Yuanyanglong':        'Yuanyanglong bainian',
    'Yuxisaurus':          'Yuxisaurus kopchicki',
    'Xixiposaurus':        'Xixiposaurus suni',
    'Yimenosaurus':        'Yimenosaurus youngi',
    'Yizhousaurus':        'Yizhousaurus sunae',
    'Aeolosaurus':         'Aeolosaurus rionegrinus',
    'Lesothosaurus':       'Lesothosaurus diagnosticus',
    'Zigongosaurus':       'Zigongosaurus fuxiensis',
    'Heterodontosaurus':   'Heterodontosaurus tucki',
    'Yantaloong':          'Yantaloong lini',
    'Rhoetosaurus':        'Rhoetosaurus brownei',
    'Analong':             'Analong chuanjieensis',
    'Stegosaurides':       'Stegosaurides excavatus',
    'Dysalotosaurus':      'Dysalotosaurus lettowvorbecki',
    'Powellvenator':       'Powellvenator podocitus',
    'Anhuilong':           'Anhuilong diboensis',
    'Elaphrosaurus':       'Elaphrosaurus bambergi',
    'Adamantisaurus':      'Adamantisaurus mezzalirai',
    'Australodocus':       'Australodocus bohetii',
    'Dicraeosaurus':       'Dicraeosaurus hansemanni',
    'Giraffatitan':        'Giraffatitan brancai',
    'Janenschia':          'Janenschia robusta',
    'Tendaguria':          'Tendaguria tanzaniensis',
    'Tornieria':           'Tornieria africana',


    # ── 恐龙类第二批（93 条，2026-11-15 抓；跳过 无）─────────────────────
    'Agustinia':           'Agustinia ligabuei',
    'Confuciusornis':      'Confuciusornis sanctus',
    'Cryolophosaurus':     'Cryolophosaurus ellioti',
    'Hudiesaurus':         'Hudiesaurus sinojapanorum',
    'Rahonavis':           'Rahonavis ostromi',
    'Rhomaleopakhus':      'Rhomaleopakhus turpanensis',
    'Wudingloong':         'Wudingloong wui',
    'Xingxiulong':         'Xingxiulong chengi',
    'Amygdalodon':         'Amygdalodon patagonicus',
    'Bagualia':            'Bagualia alba',
    'Brachytrachelopan':   'Brachytrachelopan mesai',
    'Chaoyangsaurus':      'Chaoyangsaurus youngi',
    'Chuanjiesaurus':      'Chuanjiesaurus anaensis',
    'Fushanosaurus':       'Fushanosaurus qitaiensis',
    'Tehuelchesaurus':     'Tehuelchesaurus benitezii',
    'Yuzhoulong':          'Yuzhoulong qurenensis',
    'Archaeornithomimus':  'Archaeornithomimus asiaticus',
    'Datonglong':          'Datonglong tianzhenensis',
    'Helioceratops':       'Helioceratops brachygnathus',
    'Kayentavenator':      'Kayentavenator elysiae',
    'Kentrosaurus':        'Kentrosaurus aethiopicus',
    'Mandschurosaurus':    'Mandschurosaurus amurensis',
    'Manidens':            'Manidens condorensis',
    'Scelidosaurus':       'Scelidosaurus harrisonii',
    'Emiliasaura':         'Emiliasaura alessandrii',
    'Euhelopus':           'Euhelopus zdanskyi',
    'Gongbusaurus':        'Gongbusaurus shiyii',
    'Haplocheirus':        'Haplocheirus sollers',
    'Hualianceratops':     'Hualianceratops wucaiwanensis',
    'Patagosaurus':        'Patagosaurus fariasi',
    'Rapetosaurus':        'Rapetosaurus krausei',
    'Tachiraptor':         'Tachiraptor admirabilis',
    'Bajadasaurus':        'Bajadasaurus pronuspinax',
    'Dilophosaurus':       'Dilophosaurus wetherilli',
    'Eomamenchisaurus':    'Eomamenchisaurus yuanmouensis',
    'Huangshanlong':       'Huangshanlong anhuiensis',
    'Jiutaisaurus':        'Jiutaisaurus xidiensis',
    'Nanyangosaurus':      'Nanyangosaurus zhugeii',
    'Segisaurus':          'Segisaurus halli',
    'Xuanhuaceratops':     'Xuanhuaceratops niei',
    'Leinkupal':           'Leinkupal laticauda',
    'Lishulong':           'Lishulong wangi',
    'Morrosaurus':         'Morrosaurus antarcticus',
    'Ninjatitan':          'Ninjatitan zapatai',
    'Pilmatueia':          'Pilmatueia faundezi',
    'Ruyangosaurus':       'Ruyangosaurus giganteus',
    'Sinornithoides':      'Sinornithoides youngi',
    'Alectrosaurus':       'Alectrosaurus olseni',
    'Aorun':               'Aorun zhaoi',
    'Changchunsaurus':     'Changchunsaurus parvus',
    'Chuanqilong':         'Chuanqilong chaoyangensis',
    'Glacialisaurus':      'Glacialisaurus hammeri',
    'Qiupalong':           'Qiupalong henanensis',
    'Rayososaurus':        'Rayososaurus agrioensis',
    'Yunmenglong':         'Yunmenglong ruyangensis',
    'Berthasaura':         'Berthasaura leopoldinae',
    'Bolong':              'Bolong yixianensis',
    'Dasosaurus':          'Dasosaurus tocantinensis',
    'Gongshuilong':        'Gongshuilong fanwei',
    'Graciliraptor':       'Graciliraptor lujiatunensis',
    'Jiangjunosaurus':     'Jiangjunosaurus junggarensis',
    'Tietasaura':          'Tietasaura derbyiana',
    'Afrovenator':         'Afrovenator abakensis',
    'Banji':               'Banji long',
    'Beipiaosaurus':       'Beipiaosaurus inexpectus',
    'Jobaria':             'Jobaria tiguidensis',
    'Lapparentosaurus':    'Lapparentosaurus madagascariensis',
    'Lavocatisaurus':      'Lavocatisaurus agrioensis',
    'Nebulasaurus':        'Nebulasaurus taito',
    'Zupaysaurus':         'Zupaysaurus rougieri',
    'Amargasaurus':        'Amargasaurus cazaui',
    'Amargatitanis':       'Amargatitanis macni',
    'Equijubus':           'Equijubus normani',
    'Erliansaurus':        'Erliansaurus bellamanus',
    'Padillasaurus':       'Padillasaurus leivaensis',
    'Qijianglong':         'Qijianglong guokr',
    'Xianshanosaurus':     'Xianshanosaurus shijiagouensis',
    'Zapalasaurus':        'Zapalasaurus bonapartei',
    'Coelophysis':         'Coelophysis bauri',
    'Daurlong':            'Daurlong wangi',
    'Eocursor':            'Eocursor parvus',
    'Gongpoquansaurus':    'Gongpoquansaurus mazongshanensis',
    'Huaxiazhoulong':      'Huaxiazhoulong shouwen',
    'Sanxiasaurus':        'Sanxiasaurus modaoxiensis',
    'Tanius':              'Tanius sinensis',
    'Auroraceratops':      'Auroraceratops rugosus',
    'Caihong':             'Caihong juji',
    'Dandakosaurus':       'Dandakosaurus indicus',
    # ── 印度科塔组补遗 / 摩洛哥 Toundoute ─────────────────────────
    'Rebbanasaurus':      'Rebbanasaurus jaini',        # 单型（Evans et al. 2001）
    'Bharatagama':        'Bharatagama rebbanensis',    # 单型（Evans et al. 2002）
    'Paikasigudodon':     'Paikasigudodon yadagirii',   # 原 Kotatherium yadagirii（Prasad & Manhas 2002）
    'Trishulotherium':    'Trishulotherium kotaensis',  # 单型（Yadagiri 1984）
    'Nakunodon':          'Nakunodon paikasiensis',     # 单型（Yadagiri 1985）
    'Gondtherium':        'Gondtherium dattai',         # 单型（Prasad & Manhas 2001）
    'Indobaatar':         'Indobaatar zofiae',          # 单型（Parmar et al. 2013）
    'Indochelys':         'Indochelys spatulata',       # 单型（Datta et al. 2000）
    'Tazoudasaurus':      'Tazoudasaurus naimi',        # 单型（Allain et al. 2004）
    'Berberosaurus':      'Berberosaurus liassicus',    # 单型（Allain et al. 2007）
    # ── 西班牙拉斯奥亚斯（130–125）──────────────────────────────
    'Concavenator':        'Concavenator corcovatus',   # 单型（Ortega et al. 2010）
    'Pelecanimimus':       'Pelecanimimus polyodon',   # 单型（Pérez-Moreno et al. 1994）
    'Eoalulavis':          'Eoalulavis hoyasi',   # 单型（Sanz et al. 1996）
    'Crusafontia':         'Crusafontia cuencana',   # 属的模式种（Krebs 1969）
    'Eobaatar':            'Eobaatar hispanicus',   # 属的模式种（Kielan-Jaworowska et al. 1987）
    'Galveodon':           'Galveodon nannothus',   # 单型
    'Hoyalacerta':         'Hoyalacerta sanzi',   # 单型（Evans & Barbadillo 1997）
    'Jucaraseps':          'Jucaraseps grandipes',   # 单型（Bolet & Evans 2012）
    'Meyasaurus':          'Meyasaurus faurai',   # 属的模式种（Vidal 1915）
    'Scandensia':          'Scandensia ciervensis',   # 单型（Evans & Barbadillo 1998）
    'Hoyasemys':           'Hoyasemys jimenezi',   # 单型（Pérez-García et al. 2011）
    'Cassissuchus':        'Cassissuchus sanziui',   # 单型（Buscalioni 2017）
    'Montsecosuchus':      'Montsecosuchus depereti',   # 单型（Buscalioni & Sanz 1988）
    'Sabresuchus':         'Sabresuchus ibericus',   # 单型（Buscalioni et al. 2008）
    'Unasuchus':           'Unasuchus brigidae',   # 单型（Brinkmann 1992）
    'Gracilibatrachus':    'Gracilibatrachus avallei',   # 单型
    'Hylaeobatrachus':     'Hylaeobatrachus croyi',   # 单型（Dollo 1884）
    'Iberobatrachus':      'Iberobatrachus angeloi',   # 单型
    'Valdotriton':         'Valdotriton gracilis',   # 单型（Evans & Milner 1996）
    'Wealdenbatrachus':    'Wealdenbatrachus jucarensis',   # 单型
    # ── 葡萄牙吉马罗塔（155–150）────────────────────────────────
    'Aviatyrannis':        'Aviatyrannis jurassica',   # 单型（Rauhut 2003）
    'Lourinhasaurus':      'Lourinhasaurus alenquerensis',   # 单型（Dantas et al. 1998）
    'Knoetschkesuchus':    'Knoetschkesuchus guimarotae',   # 属的模式种（Schwarz et al. 2017）
    'Lisboasaurus':        'Lisboasaurus estesi',   # 单型（Seiffert 1973）
    'Marmoretta':          'Marmoretta oxoniensis',   # 单型（Evans 1991）
    'Portugalophis':       'Portugalophis lignites',   # 单型（Caldwell et al. 2015）
    'Platychelys':         'Platychelys oberndorferi',   # 属的模式种（Wagner 1853）
    'Peltochelys':         'Peltochelys duchastelii',   # 单型（Dollo 1884）
    'Dryolestes':          'Dryolestes priscus',   # 属的模式种（Marsh 1878）
    'Nanolestes':          'Nanolestes krusati',   # 属的模式种（Martin 2002）
    'Paulchoffatia':       'Paulchoffatia delgadoi',   # 单型（Kühne 1961）

    # ── 英国韦塞克斯组（巴列姆 130–125）──────────────────────────
    'Brighstoneus':        'Brighstoneus simmondsi',   # 单型（Lockwood et al. 2021）
    'Ceratosuchops':       'Ceratosuchops inferodios',   # 单型（Barker et al. 2021）
    'Riparovenator':       'Riparovenator milnerae',   # 单型（Barker et al. 2021）
    'Eotyrannus':          'Eotyrannus lengi',   # 单型（Hutt et al. 2001）
    'Vectiraptor':         'Vectiraptor greeni',   # 单型（Longrich et al. 2021）
    'Vectipelta':          'Vectipelta barretti',   # 单型（Pound et al. 2023）
    'Yaverlandia':         'Yaverlandia bitholus',   # 单型（Galton 1971）
    'Ornithopsis':         'Ornithopsis hulkei',   # 属的模式种（Seeley 1870）
    'Caulkicephalus':      'Caulkicephalus trimicrodon',   # 单型（Steel et al. 2005）
    'Wightia':             'Wightia declivirostris',   # 单型（Martill et al. 2022）
    'Uktenadactylus':      'Uktenadactylus wadleighi',   # 单型（Rodrigues & Kellner 2008）
    'Coloborhynchus':      'Coloborhynchus clavirostris',   # 属的模式种（Owen 1874）
    'Anteophthalmosuchus': 'Anteophthalmosuchus hooleyi',   # 属的模式种（Salisbury & Naish 2011）
    'Koumpiodontosuchus':  'Koumpiodontosuchus aprosdokiti',   # 单型（Sweetman et al. 2015）
    'Wesserpeton':         'Wesserpeton evansae',   # 单型（Sweetman & Gardner 2013）
    'Yaverlestes':         'Yaverlestes gassoni',   # 单型（Sweetman 2008）

    # ── 英国巴通期 Forest Marble / Kilmaluag ──────────────────────
    'Amphitherium':        'Amphitherium prevostii',   # 属的模式种（Broderip 1828）
    'Balnealacerta':       'Balnealacerta silvestris',   # 单型
    'Bellairsia':          'Bellairsia gracilis',   # 单型（Evans 1998）
    'Borealestes':         'Borealestes serendipitus',   # 属的模式种（Waldman & Savage 1972）
    'Cardiodon':           'Cardiodon rugulosus',   # 单型（Owen 1841）
    'Cyrtlatherium':       'Cyrtlatherium canei',   # 单型
    'Eodiscoglossus':      'Eodiscoglossus oxoniensis',   # 本单元种（Evans et al. 1990）
    'Eophis':              'Eophis underwoodi',   # 单型（Caldwell et al. 2015）
    'Hahnotherium':        'Hahnotherium antiquum',   # 单型
    'Kermackodon':         'Kermackodon oxfordensis',   # 单型
    'Krusatodon':          'Krusatodon kirtlingtonensis',   # 单型（Sigogneau-Russell 2003）
    'Marmorerpeton':       'Marmorerpeton freemani',   # 属的模式种（Evans et al. 1988）
    'Oxiella':             'Oxiella tenuis',   # 单型
    'Palaeoxonodon':       'Palaeoxonodon ooliticus',   # 单型（Freeman 1979）
    'Paritatodon':         'Paritatodon kermacki',   # 单型（Martin & Averianov 2010）
    'Phascolotherium':     'Phascolotherium bucklandi',   # 属的模式种（Owen 1838）
    'Simpsonodon':         'Simpsonodon oxfordensis',   # 单型（Kermack et al. 1987）
    'Stereognathus':       'Stereognathus ooliticus',   # 属的模式种（Charlesworth 1855）
    'Stylidens':           'Stylidens hookeri',   # 单型
    'Wareolestes':         'Wareolestes rex',   # 单型（Freeman 1979）
    'Woodeatonia':         'Woodeatonia parva',   # 单型
    'Ceoptera':            'Ceoptera evansae',   # 单型（Martin-Silverstone et al. 2025）
    'Eileanchelys':        'Eileanchelys waldmani',   # 单型（Anquetin et al. 2009）

    'Arginbaatar':         'Arginbaatar dimitrievae',   # 单型（Trofimov 1980）
    'Arguimus':            'Arguimus khosbajari',   # 单型
    'Gobiotheriodon':      'Gobiotheriodon infinitus',   # 单型（原名 Gobiodon，被鱼占用）
    'Hovurlestes':         'Hovurlestes noyon',   # 单型
    'Kielantherium':       'Kielantherium gobiensis',   # 单型（Dashzeveg 1975）
    'Monobaatar':          'Monobaatar mimicus',   # 单型
    'Prokennalestes':      'Prokennalestes minor',   # 属的模式种之一（Kielan-Jaworowska & Dashzeveg 1989）
    'Gurvelus':            'Gurvelus khangaicus',   # 单型
    'Hoburogekko':         'Hoburogekko suchanovi',   # 单型
    'Hodzhakulia':         'Hodzhakulia magna',   # 属的模式种（Nessov 1985）
    'Khereidia':           'Khereidia aptiana',   # 单型
    'Naimanosaurus':       'Naimanosaurus dinosauroaequalis',   # 单型
    'Palaeoxanta':         'Palaeoxanta conicodentata',   # 单型
    'Paradorsetisaurus':   'Paradorsetisaurus postumus',   # 单型
    'Kirgizemys':          'Kirgizemys dmitrievi',   # 属的模式种（Nessov & Khosatzky 1973）
    'Mongolostegus':       'Mongolostegus exspectabilis',   # 单型（Tumanova & Alifanov 2018）
    'Shamosaurus':         'Shamosaurus scutatus',   # 单型（Tumanova 1983）

    # ── 瑞士 Reuchenette 组 ────────────────────────────────────
    'Amanzia':            'Amanzia greppini',        # 单型（Schwarz et al. 2020，原 Cetiosaurus greppini）
    'Jurassichelon':      'Jurassichelon moseri',    # 属的模式种（Joyce et al. 2015）
    'Portlandemys':       'Portlandemys medowelli',  # 属的模式种（Gaffney 1975）

    'Indosaurus':          'Indosaurus matleyi',   # 单型（von Huene & Matley 1933）
    'Indosuchus':          'Indosuchus raptorius',   # 单型（von Huene & Matley 1933）
    'Rahiolisaurus':       'Rahiolisaurus gujaratensis',   # 单型（Novas et al. 2010）
    'Lametasaurus':        'Lametasaurus indicus',   # 单型（Matley 1923）
    'Laevisuchus':         'Laevisuchus indicus',   # 单型（von Huene & Matley 1933）
    'Jainosaurus':         'Jainosaurus septentrionalis',   # 单型（Hunt et al. 1995，原 Titanosaurus septentrionalis）
    'Carteremys':          'Carteremys leithii',   # 单型（Williams 1953）
    'Jainemys':            'Jainemys pisdurensis',   # 单型（Gaffney et al. 2006）
    'Sanajeh':             'Sanajeh indicus',   # 单型（Wilson et al. 2010）

    'Pakisaurus':          'Pakisaurus balochistani',   # 单型（Malkani 2006）
    'Imrankhanhero':       'Imrankhanhero zilefatmi',   # 单型（Malkani 2021）
    'Ikqaumishan':         'Ikqaumishan smqureshi',   # 单型（Malkani 2023）
    'Qaikshaheen':         'Qaikshaheen masoomniazi',   # 单型（Malkani 2023）

    'Isalorhynchus':       'Isalorhynchus genovefae',   # 单型（Whatley 2000）
    'Dadadon':             'Dadadon isaloi',   # 单型（Flynn et al. 2000）
    'Kongonaphon':         'Kongonaphon kely',   # 单型（Kammerer et al. 2020）
    'Mambachiton':         'Mambachiton fiandohana',   # 单型（Nesbitt et al. 2023）

    # ── 德国索伦霍芬与帕因滕（152–149）──────────────────────────
    'Ardeosaurus':         'Ardeosaurus brevipes',   # 属的模式种（Meyer 1860）
    'Bavarisaurus':        'Bavarisaurus macrodactylus',   # 单型（Hoffstetter 1953）
    'Eichstaettisaurus':   'Eichstaettisaurus schroederi',   # 属的模式种（Kuhn 1958）
    'Schoenesmahl':        'Schoenesmahl dyspepsia',   # 单型（Conrad 2018）
    'Leptosaurus':         'Leptosaurus pulchellus',   # 属的模式种（Meyer 1850）
    'Pleurosaurus':        'Pleurosaurus goldfussi',   # 属的模式种（Meyer 1831）
    'Alligatorellus':      'Alligatorellus beaumonti',   # 单型（Gervais 1871）
    'Eurysternum':         'Eurysternum wagleri',   # 属的模式种（Wagner 1861）
    'Parachelys':          'Parachelys eichstaettensis',   # 单型（Meyer 1864）
    'Solnhofia':           'Solnhofia parsonsi',   # 单型（Gaffney 1975）
    'Idiochelys':          'Idiochelys fitzingeri',   # 属的模式种（Meyer 1839）
    'Palaeomedusa':        'Palaeomedusa testa',   # 单型（Meyer 1860）
    'Juravenator':         'Juravenator starki',   # 单型（Göhlich & Chiappe 2006）
    'Ardeadactylus':       'Ardeadactylus longicollum',   # 单型（Bennett 2013，原名 Pterodactylus longicollum）
    'Aurorazhdarcho':      'Aurorazhdarcho micronyx',   # 单型（Frey et al. 2011）
    'Ctenochasma':         'Ctenochasma roemeri',   # 属的模式种（Meyer 1852）
    'Cycnorhamphus':       'Cycnorhamphus suevicus',   # 单型（Seeley 1870）
    'Gnathosaurus':        'Gnathosaurus subulatus',   # 属的模式种（Meyer 1834）

    # ── 葡萄牙洛里尼扬组 / 比利时伯尼萨尔 ─────────────────────────
    'Draconyx':            'Draconyx loureiroi',   # 单型（Mateus & Antunes 2001）
    'Eousdryosaurus':      'Eousdryosaurus nanohallucis',   # 单型（Escaso et al. 2014）
    'Lusotitan':           'Lusotitan atalaiensis',   # 单型（Antunes & Mateus 2003）
    'Zby':                 'Zby atlanticus',   # 单型（Mateus et al. 2014）
    'Lusitanisuchus':      'Lusitanisuchus mitracostatus',   # 单型（Schwarz & Fechner 2004）
    'Selenemys':           'Selenemys lusitanica',   # 单型（Pérez-García & Ortega 2011）
    'Ecprepaulax':         'Ecprepaulax anomala',   # 单型（Hahn & Hahn 1999）
    'Iberodon':            'Iberodon quadrituberculatus',   # 单型（Hahn & Hahn 1999）
    'Chitracephalus':      'Chitracephalus dumonii',   # 单型（Dollo 1884）

    # ── 阿根廷查尼亚雷斯组 / 巴西卡图里塔组 ─────────────────────
    'Brasilitherium':      'Brasilitherium riograndensis',   # 单型（Bonaparte et al. 2003）
    'Minicynodon':         'Minicynodon maieri',   # 单型（Bonaparte et al. 2010）
    'Cargninia':           'Cargninia enigmatica',   # 单型（Bonaparte et al. 2010）
    'Clevosaurus':         'Clevosaurus hudsoni',   # 属的模式种（Swinton 1939）
    'Microsphenodon':      'Microsphenodon bonapartei',   # 单型（Bonaparte & Sues 2006）
    'Macrocollum':         'Macrocollum itaquii',   # 单型（Müller et al. 2018）
    'Maehary':             'Maehary bonapartei',   # 单型（Kellner et al. 2022）
    'Soturnia':            'Soturnia caliodon',   # 单型（Cisneros & Schultz 2003）

    # ── 巴西圣玛丽亚组 ─────────────────────────────────────────
    'Prestosuchus':        'Prestosuchus chiniquensis',   # 属的模式种（von Huene 1942）
    'Decuriasuchus':       'Decuriasuchus quartacolonia',   # 单型（França et al. 2011）
    'Dagasuchus':          'Dagasuchus santacruzensis',   # 单型（Lacerda et al. 2016）
    'Dynamosuchus':        'Dynamosuchus collisensis',   # 单型（Müller et al. 2020）
    'Aetobarbakinoides':   'Aetobarbakinoides brasiliensis',   # 单型（Desojo et al. 2012）
    'Polesinesuchus':      'Polesinesuchus aurelioi',   # 单型（Lacerda et al. 2018）
    'Menadon':             'Menadon besairiei',   # 单型（Flynn et al. 2000）
    'Gomphodontosuchus':   'Gomphodontosuchus brasiliensis',   # 单型（von Huene 1928）
    # Luangwa —— 多型属（L. stemmleri / L. sudanensis），按 §2.2 留空。
    # Elorhynchus / Lanceirosphenodon —— 种名未核到官方来源，按 §2.2 留空。
    # Bernardodon / Pinheirodon / Portopinheirodon —— 多型属或未核到官方 speciesbox，按 §2.2 留空。
    # Saurillodon / Craspedochelys / Guimarotodus / Krebsotherium / Drescheratherium /
    # Kuehneodon / Guimarotodon / Henkelodon / Kielanodon / Meketibolodon / Meketichoffatia /
    # Parachoffatia / Plesiochoffatia / Pseudobolodon / Renatodon / Bathmochoffatia /
    # Proalbionbaatar —— 多型属或未核到官方 speciesbox，按 §2.2 留空。
    # Godavarisaurus / Paikasisaurus / Godavariodon —— 种名未核到官方 speciesbox，按 §2.2 留空。
    'Jianchangosaurus':    'Jianchangosaurus yixianensis',
    'Laquintasaura':       'Laquintasaura venezuelae',
    'Ligabueino':          'Ligabueino andesi',
    'Omeisaurus':          'Omeisaurus junghsiensis',
    'Riojasuchus':         'Riojasuchus tenuisceps',


    # ── 恐龙类第三批（62 条，2026-11-15 抓；跳过 无）─────────────────────
    'Monolophosaurus':     'Monolophosaurus jiangi',
    'Hamititan':           'Hamititan xinjiangensis',
    'Chubutisaurus':       'Chubutisaurus insignis',
    'Tianzhenosaurus':     'Tianzhenosaurus youngi',
    'Antarctopelta':       'Antarctopelta oliveroi',
    'Bellusaurus':         'Bellusaurus sui',
    'Tianyulong':          'Tianyulong confuciusi',
    'Changmiania':         'Changmiania liaoningensis',
    'Gannansaurus':        'Gannansaurus sinensis',
    'Guaibasaurus':        'Guaibasaurus candelariensis',
    'Gongxianosaurus':     'Gongxianosaurus shibeiensis',
    'Tienshanosaurus':     'Tienshanosaurus chitaiensis',
    'Protognathosaurus':   'Protognathosaurus oxyodon',
    'Caudipteryx':         'Caudipteryx zoui',
    'Migmanychion':        'Migmanychion laiyang',
    'Anchisaurus':         'Anchisaurus polyzelus',
    'Arrudatitan':         'Arrudatitan maximus',
    'Camarasaurus':        'Camarasaurus supremus',
    'Gigantoraptor':       'Gigantoraptor erlianensis',
    'Gobisaurus':          'Gobisaurus domoculus',
    'Sauroplites':         'Sauroplites scutiger',
    'Silutitan':           'Silutitan sinensis',
    'Tyrannotitan':        'Tyrannotitan chubutensis',
    'Anchiornis':          'Anchiornis huxleyi',
    'Dongbeititan':        'Dongbeititan dongi',
    'Gilmoreosaurus':      'Gilmoreosaurus mongoliensis',
    'Jintasaurus':         'Jintasaurus meniscus',
    'Limusaurus':          'Limusaurus inextricabilis',
    'Sinosaurus':          'Sinosaurus triassicus',
    'Tapuiasaurus':        'Tapuiasaurus macedoi',
    'Yanbeilong':          'Yanbeilong ultimus',
    'Aegyptosaurus':       'Aegyptosaurus baharijensis',
    'Amazonsaurus':        'Amazonsaurus maranhensis',
    'Eosinopteryx':        'Eosinopteryx brevipenna',
    'Linheraptor':         'Linheraptor exquisitus',
    'Neimongosaurus':      'Neimongosaurus yangi',
    'Paralititan':         'Paralititan stromeri',
    'Rebbachisaurus':      'Rebbachisaurus garasbae',
    'Torvosaurus':         'Torvosaurus tanneri',
    'Austroposeidon':      'Austroposeidon magnificus',
    'Fusuisaurus':         'Fusuisaurus zhaoi',
    'Isisaurus':           'Isisaurus colberti',
    'Santanaraptor':       'Santanaraptor placidus',
    'Serikornis':          'Serikornis sungei',
    'Shishugounykus':      'Shishugounykus inexpectus',
    'Trinisaura':          'Trinisaura santamartaensis',
    'Alnashetri':          'Alnashetri cerropoliciensis',
    'Asiatyrannus':        'Asiatyrannus xui',
    'Baurutitan':          'Baurutitan britoi',
    'Carcharodontosaurus': 'Carcharodontosaurus saharicus',
    'Linhenykus':          'Linhenykus monodactylus',
    'Majungasaurus':       'Majungasaurus crenatissimus',
    'Muttaburrasaurus':    'Muttaburrasaurus langdoni',
    'Penelopognathus':     'Penelopognathus weishampeli',
    'Abrosaurus':          'Abrosaurus dongpoi',
    'Chialingosaurus':     'Chialingosaurus kuani',
    'Daanosaurus':         'Daanosaurus zhangi',
    'Gobititan':           'Gobititan shenzhouensis',
    'Lanzhousaurus':       'Lanzhousaurus magnidens',
    'Titanosaurus':        'Titanosaurus indicus',
    'Vegavis':             'Vegavis iaai',
    'Yatenavis':           'Yatenavis ieujensis',


    # ── 恐龙类第四批（92 条，2026-11-15 抓；跳过 无）─────────────────────
    'Brachiosaurus':       'Brachiosaurus altithorax',
    'Dinheirosaurus':      'Dinheirosaurus lourinhanensis',
    'Klamelisaurus':       'Klamelisaurus gobiensis',
    'Koshisaurus':         'Koshisaurus katsuyama',
    'Liaoceratops':        'Liaoceratops yanzigouensis',
    'Liubangosaurus':      'Liubangosaurus hei',
    'Xunmenglong':         'Xunmenglong yinliangis',
    'Yinlong':             'Yinlong downsi',
    'Archaeoceratops':     'Archaeoceratops oshimai',
    'Bayannurosaurus':     'Bayannurosaurus perfectus',
    'Daxiatitan':          'Daxiatitan binglingi',
    'Deinocheirus':        'Deinocheirus mirificus',
    'Sarahsaurus':         'Sarahsaurus aurifontanalis',
    'Sonidosaurus':        'Sonidosaurus saihangaobiensis',
    'Xinjiangtitan':       'Xinjiangtitan shanshanensis',
    'Yuanmousaurus':       'Yuanmousaurus jiangyiensis',
    'Barosaurus':          'Barosaurus lentus',
    'Brontosaurus':        'Brontosaurus excelsus',
    'Camptosaurus':        'Camptosaurus dispar',
    'Dashanpusaurus':      'Dashanpusaurus dongi',
    'Ostafrikasaurus':     'Ostafrikasaurus crassiserratus',
    'Tuojiangosaurus':     'Tuojiangosaurus multispinus',
    'Yandusaurus':         'Yandusaurus hongheensis',
    'Citipati':            'Citipati osmolskae',
    'Cratoavis':           'Cratoavis cearensis',
    'Dacentrurus':         'Dacentrurus armatus',
    'Datai':               'Datai yingliangis',
    'Fukuivenator':        'Fukuivenator paradoxus',
    'Gallimimus':          'Gallimimus bullatus',
    'Masiakasaurus':       'Masiakasaurus knopfleri',
    'Changyuraptor':       'Changyuraptor yangi',
    'Dongyangosaurus':     'Dongyangosaurus sinensis',
    'Gondwanatitan':       'Gondwanatitan faustoi',
    'Guanlong':            'Guanlong wucaii',
    'Haolong':             'Haolong dongi',
    'Hesperosaurus':       'Hesperosaurus mjosi',
    'Imperobator':         'Imperobator antarcticus',
    'Qiaowanlong':         'Qiaowanlong kangxii',
    'Bagualosaurus':       'Bagualosaurus agudoensis',
    'Baotianmansaurus':    'Baotianmansaurus henanensis',
    'Caieiria':            'Caieiria allocaudata',
    'Ceratosaurus':        'Ceratosaurus nasicornis',
    'Chindesaurus':        'Chindesaurus bryansmalli',
    'Chromogisaurus':      'Chromogisaurus novasi',
    'Liaoningvenator':     'Liaoningvenator curriei',
    'Alioramus':           'Alioramus remotus',
    'Anabisetia':          'Anabisetia saldiviai',
    'Crichtonpelta':       'Crichtonpelta benxiensis',
    'Ibirania':            'Ibirania parva',
    'Microvenator':        'Microvenator celer',
    'Ozraptor':            'Ozraptor subotaii',
    'Probactrosaurus':     'Probactrosaurus gobiensis',
    'Scutellosaurus':      'Scutellosaurus lawleri',
    'Aurornis':            'Aurornis xui',
    'Beishanlong':         'Beishanlong grandis',
    'Cathayornis':         'Cathayornis yandica',
    'Cetiosaurus':         'Cetiosaurus oxoniensis',
    'Datanglong':          'Datanglong guangxiensis',
    'Epidexipteryx':       'Epidexipteryx hui',
    'Fujianvenator':       'Fujianvenator prodigiosus',
    'Nigersaurus':         'Nigersaurus taqueti',
    'Ignotosaurus':        'Ignotosaurus fragilis',
    'Lurdusaurus':         'Lurdusaurus arenatus',
    'Mirischia':           'Mirischia asymmetrica',
    'Ornithomimus':        'Ornithomimus velox',
    'Patagotitan':         'Patagotitan mayorum',
    'Pedopenna':           'Pedopenna daohugouensis',
    'Pinacosaurus':        'Pinacosaurus grangeri',
    'Sauroposeidon':       'Sauroposeidon proteles',
    'Acrocanthosaurus':    'Acrocanthosaurus atokensis',
    'Chungkingosaurus':    'Chungkingosaurus jiangbeiensis',
    'Leshansaurus':        'Leshansaurus qianweiensis',
    'Ouranosaurus':        'Ouranosaurus nigeriensis',
    'Tenontosaurus':       'Tenontosaurus tilletti',
    'Xiaotingia':          'Xiaotingia zhengi',
    'Xiyunykus':           'Xiyunykus pengi',
    'Achelousaurus':       'Achelousaurus horneri',
    'Bambiraptor':         'Bambiraptor feinbergi',
    'Centrosaurus':        'Centrosaurus apertus',
    'Chasmosaurus':        'Chasmosaurus belli',
    'Corythosaurus':       'Corythosaurus casuarius',
    'Diamantinasaurus':    'Diamantinasaurus matildae',
    'Shuangmiaosaurus':    'Shuangmiaosaurus gilmorei',
    'Zephyrosaurus':       'Zephyrosaurus schaffi',
    'Albertosaurus':       'Albertosaurus sarcophagus',
    'Ankylosaurus':        'Ankylosaurus magniventris',
    'Daspletosaurus':      'Daspletosaurus torosus',
    'Dromaeosaurus':       'Dromaeosaurus albertensis',
    'Dryosaurus':          'Dryosaurus altus',
    'Saurolophus':         'Saurolophus osborni',
    'Sinraptor':           'Sinraptor dongi',
    'Unaysaurus':          'Unaysaurus tolentinoi',


    # ── 恐龙类第五批（94 条，2026-11-15 抓；跳过 无）─────────────────────
    'Concornis':           'Concornis lacustris',
    'Fukuiraptor':         'Fukuiraptor kitadaniensis',
    'Fulgurotherium':      'Fulgurotherium australe',
    'Iberomesornis':       'Iberomesornis romerali',
    'Sauropelta':          'Sauropelta edwardsorum',
    'Sinornithomimus':     'Sinornithomimus dongi',
    'Yunganglong':         'Yunganglong datongensis',
    'Zuolong':             'Zuolong salleei',
    'Anodontosaurus':      'Anodontosaurus lambei',
    'Aquilops':            'Aquilops americanus',
    'Beibeilong':          'Beibeilong sinensis',
    'Chilesaurus':         'Chilesaurus diegosuarezi',
    'Euoplocephalus':      'Euoplocephalus tutus',
    'Haplocanthosaurus':   'Haplocanthosaurus priscus',
    'Wintonotitan':        'Wintonotitan wattsi',
    'Zuoyunlong':          'Zuoyunlong huangi',
    'Crichtonsaurus':      'Crichtonsaurus bohlini',
    'Einiosaurus':         'Einiosaurus procurvicornis',
    'Gigantspinosaurus':   'Gigantspinosaurus sichuanensis',
    'Olorotitan':          'Olorotitan arharensis',
    'Parasaurolophus':     'Parasaurolophus walkeri',
    'Rajasaurus':          'Rajasaurus narmadensis',
    'Yangchuanosaurus':    'Yangchuanosaurus shangyouensis',
    'Yingshanosaurus':     'Yingshanosaurus jichuanensis',
    'Edmontonia':          'Edmontonia longiceps',
    'Gorgosaurus':         'Gorgosaurus libratus',
    'Jeholosaurus':        'Jeholosaurus shangyuanensis',
    'Magyarosaurus':       'Magyarosaurus dacus',
    'Nanosaurus':          'Nanosaurus agilis',
    'Navaornis':           'Navaornis hestiae',
    'Qantassaurus':        'Qantassaurus intrepidus',
    'Yongjinglong':        'Yongjinglong datangi',
    'Condorraptor':        'Condorraptor currumili',
    'Heyuannia':           'Heyuannia huangi',
    'Mononykus':           'Mononykus olecranus',
    'Sacisaurus':          'Sacisaurus agudoensis',
    'Struthiosaurus':      'Struthiosaurus austriacus',
    'Telmatosaurus':       'Telmatosaurus transsylvanicus',
    'Yunyangosaurus':      'Yunyangosaurus puanensis',
    'Zalmoxes':            'Zalmoxes robustus',
    'Borealosaurus':       'Borealosaurus wimani',
    'Datousaurus':         'Datousaurus bashanensis',
    'Mamenchisaurus':      'Mamenchisaurus constructus',
    'Suchomimus':          'Suchomimus tenerensis',
    'Suzhousaurus':        'Suzhousaurus megatherioides',
    'Urbacodon':           'Urbacodon itemirensis',
    'Xixiasaurus':         'Xixiasaurus henanensis',
    'Asfaltovenator':      'Asfaltovenator vialidadi',
    'Brasilotitan':        'Brasilotitan nemophagus',
    'Byronosaurus':        'Byronosaurus jaffei',
    'Gonkoken':            'Gonkoken nanoi',
    'Hypacrosaurus':       'Hypacrosaurus altispinus',
    'Jiangxisaurus':       'Jiangxisaurus ganzhouensis',
    'Maxakalisaurus':      'Maxakalisaurus topai',
    'Struthiomimus':       'Struthiomimus altus',
    'Baiyinosaurus':       'Baiyinosaurus baojiensis',
    'Cedarosaurus':        'Cedarosaurus weiskopfae',
    'Eoabelisaurus':       'Eoabelisaurus mefi',
    'Falcarius':           'Falcarius utahensis',
    'Hippodraco':          'Hippodraco scutodens',
    'Iguanacolossus':      'Iguanacolossus fortis',
    'Supersaurus':         'Supersaurus vivianae',
    'Baryonyx':            'Baryonyx walkeri',
    'Drusilasaura':        'Drusilasaura deseadensis',
    'Incisivosaurus':      'Incisivosaurus gauthieri',
    'Jinzhousaurus':       'Jinzhousaurus yangi',
    'Notohypsilophodon':   'Notohypsilophodon comodorensis',
    'Oryctodromeus':       'Oryctodromeus cubicularis',
    'Polacanthus':         'Polacanthus foxii',
    'Sarmientosaurus':     'Sarmientosaurus musacchioi',
    'Alamitornis':         'Alamitornis minutus',
    'Argyrosaurus':        'Argyrosaurus superbus',
    'Atrociraptor':        'Atrociraptor marshalli',
    'Conchoraptor':        'Conchoraptor gracilis',
    'Gryposaurus':         'Gryposaurus notabilis',
    'Huabeisaurus':        'Huabeisaurus allocotus',
    'Jiangxititan':        'Jiangxititan ganzhouensis',
    'Yueosaurus':          'Yueosaurus tiantaiensis',
    'Eodromaeus':          'Eodromaeus murphi',
    'Hexinlusaurus':       'Hexinlusaurus multidens',
    'Hypsilophodon':       'Hypsilophodon foxii',
    'Lingyuanosaurus':     'Lingyuanosaurus sihedangensis',
    'Mantellisaurus':      'Mantellisaurus atherfieldensis',
    'Moabosaurus':         'Moabosaurus utahensis',
    'Mymoorapelta':        'Mymoorapelta maysi',
    'Wuerhosaurus':        'Wuerhosaurus homheni',
    'Achillesaurus':       'Achillesaurus manazzonei',
    'Alvarezsaurus':       'Alvarezsaurus calvoi',
    'Argentinosaurus':     'Argentinosaurus huinculensis',
    'Astigmasaura':        'Astigmasaura genuflexa',
    'Buitreraptor':        'Buitreraptor gonzalezorum',
    'Daliansaurus':        'Daliansaurus liaoningensis',
    'Microceratus':        'Microceratus gobiensis',
    'Xuwulong':            'Xuwulong yueluni',


    # ── 恐龙类第六批（96 条，2026-11-15 抓；跳过 无）─────────────────────
    'Antarctosaurus':      'Antarctosaurus wichmannianus',
    'Arackar':             'Arackar licanantay',
    'Bashunosaurus':       'Bashunosaurus kaijiangensis',
    'Leptoceratops':       'Leptoceratops gracilis',
    'Pachycephalosaurus':  'Pachycephalosaurus grangeri',
    'Panguraptor':         'Panguraptor lufengensis',
    'Sinosauropteryx':     'Sinosauropteryx prima',
    'Tarbosaurus':         'Tarbosaurus baatar',
    'Bustingorrytitan':    'Bustingorrytitan shiva',
    'Cathartesaura':       'Cathartesaura anaerobica',
    'Deinonychus':         'Deinonychus antirrhopus',
    'Gandititan':          'Gandititan cavocaudatus',
    'Irritator':           'Irritator challengeri',
    'Jianianhualong':      'Jianianhualong tengi',
    'Mahuidacursor':       'Mahuidacursor lipanglef',
    'Prosaurolophus':      'Prosaurolophus maximus',
    'Acheroraptor':        'Acheroraptor temertyorum',
    'Aratasaurus':         'Aratasaurus museunacionali',
    'Huadanosaurus':       'Huadanosaurus sinensis',
    'Protoceratops':       'Protoceratops andrewsi',
    'Shenzhousaurus':      'Shenzhousaurus orientalis',
    'Shuvuuia':            'Shuvuuia deserti',
    'Stokesosaurus':       'Stokesosaurus clevelandi',
    'Tugulusaurus':        'Tugulusaurus faciles',
    'Aniksosaurus':        'Aniksosaurus darwini',
    'Atacamatitan':        'Atacamatitan chilensis',
    'Bahariasaurus':       'Bahariasaurus ingens',
    'Brachylophosaurus':   'Brachylophosaurus canadensis',
    'Diuqin':              'Diuqin lechiguanae',
    'Inawentu':            'Inawentu oslatus',
    'Jinbeisaurus':        'Jinbeisaurus wangi',
    'Laplatasaurus':       'Laplatasaurus araukanicus',
    'Charonosaurus':       'Charonosaurus jiayinensis',
    'Kaijiangosaurus':     'Kaijiangosaurus lini',
    'Lambeosaurus':        'Lambeosaurus lambei',
    'Maiasaura':           'Maiasaura peeblesorum',
    'Orodromeus':          'Orodromeus makelai',
    'Panoplosaurus':       'Panoplosaurus mirus',
    'Saurornitholestes':   'Saurornitholestes langstoni',
    'Thescelosaurus':      'Thescelosaurus neglectus',
    'Atlascopcosaurus':    'Atlascopcosaurus loadsi',
    'Kinnareemimus':       'Kinnareemimus khonkaenensis',
    'Koparion':            'Koparion douglassi',
    'Leaellynasaura':      'Leaellynasaura amicagraphica',
    'Lourinhanosaurus':    'Lourinhanosaurus antunesi',
    'Phuwiangosaurus':     'Phuwiangosaurus sirindhornae',
    'Siamosaurus':         'Siamosaurus suteethorni',
    'Sinotyrannus':        'Sinotyrannus kazuoensis',
    'Aerosteon':           'Aerosteon riocoloradensis',
    'Bicentenaria':        'Bicentenaria argentina',
    'Chakisaurus':         'Chakisaurus nekul',
    'Mesetasaurus':        'Mesetasaurus protector',
    'Shantungosaurus':     'Shantungosaurus giganteus',
    'Timimus':             'Timimus hermani',
    'Trigonosaurus':       'Trigonosaurus pricei',
    'Xiongguanlong':       'Xiongguanlong baimoensis',
    'Alamosaurus':         'Alamosaurus sanjuanensis',
    'Amurosaurus':         'Amurosaurus riabinii',
    'Antarcticavis':       'Antarcticavis capelambensis',
    'Glyptodontopelta':    'Glyptodontopelta mimus',
    'Luanchuanraptor':     'Luanchuanraptor henanensis',
    'Micropachycephalosaurus': 'Micropachycephalosaurus hongtuyanensis',
    'Ojoceratops':         'Ojoceratops fowleri',
    'Pachyrhinosaurus':    'Pachyrhinosaurus canadensis',
    'Apatosaurus':         'Apatosaurus ajax',
    'Chuandongocoelurus':  'Chuandongocoelurus primitivus',
    'Coelurus':            'Coelurus fragilis',
    'Gasosaurus':          'Gasosaurus constructus',
    'Gnathovorax':         'Gnathovorax cabreirai',
    'Nankangia':           'Nankangia jiangxiensis',
    'Neovenator':          'Neovenator salerii',
    'Shunosaurus':         'Shunosaurus lii',
    'Andesaurus':          'Andesaurus delgadoi',
    'Aoniraptor':          'Aoniraptor libertatem',
    'Choconsaurus':        'Choconsaurus baileywillisi',
    'Chucarosaurus':       'Chucarosaurus diripienda',
    'Cienciargentina':     'Cienciargentina sanchezi',
    'Hexing':              'Hexing qingyi',
    'Kryptops':            'Kryptops palaios',
    'Siamotyrannus':       'Siamotyrannus isanensis',
    'Bonapartesaurus':     'Bonapartesaurus rionegrensis',
    'Campylodoniscus':     'Campylodoniscus ameghinoi',
    'Chilantaisaurus':     'Chilantaisaurus tashuikouensis',
    'Gasparinisaura':      'Gasparinisaura cincosaltensis',
    'Scolosaurus':         'Scolosaurus cutleri',
    'Wulagasaurus':        'Wulagasaurus dongi',
    'Xixianykus':          'Xixianykus zhangi',
    'Zhanghenglong':       'Zhanghenglong yangchengensis',
    'Elaltitan':           'Elaltitan lilloi',
    'Ischioceratops':      'Ischioceratops zhuchengensis',
    'Joaquinraptor':       'Joaquinraptor casali',
    'Laiyangosaurus':      'Laiyangosaurus youngi',
    'Opisthocoelicaudia':  'Opisthocoelicaudia skarzynskii',
    'Oviraptor':           'Oviraptor philoceratops',
    'Philovenator':        'Philovenator curriei',
    'Sphaerotholus':       'Sphaerotholus goodwini',


    # ── 恐龙类第七批（94 条，2026-11-15 抓；跳过 无）─────────────────────
    'Ambopteryx':          'Ambopteryx longibrachium',
    'Huaxiagnathus':       'Huaxiagnathus orientalis',
    'Huinculsaurus':       'Huinculsaurus montesi',
    'Liaoningotitan':      'Liaoningotitan sinensis',
    'Nemegtosaurus':       'Nemegtosaurus mongoliensis',
    'Spectrovenator':      'Spectrovenator ragei',
    'Utahraptor':          'Utahraptor ostrommaysi',
    'Dongyangopelta':      'Dongyangopelta yangyanensis',
    'Futalognkosaurus':    'Futalognkosaurus dukei',
    'Jinyunpelta':         'Jinyunpelta sinensis',
    'Limaysaurus':         'Limaysaurus tessonei',
    'Mapusaurus':          'Mapusaurus roseae',
    'Overoraptor':         'Overoraptor chimentoi',
    'Pitekunsaurus':       'Pitekunsaurus macayai',
    'Shaochilong':         'Shaochilong maortuensis',
    'Baalsaurus':          'Baalsaurus mansillai',
    'Barrosasaurus':       'Barrosasaurus casamiquelai',
    'Chadititan':          'Chadititan calvoi',
    'Stegoceras':          'Stegoceras validum',
    'Styracosaurus':       'Styracosaurus albertensis',
    'Troodon':             'Troodon formosus',
    'Uberabatitan':        'Uberabatitan ribeiroi',
    'Ypupiara':            'Ypupiara lopai',
    'Bistahieversor':      'Bistahieversor sealeyi',
    'Bisticeratops':       'Bisticeratops froeseorum',
    'Kritosaurus':         'Kritosaurus navajovius',
    'Linhevenator':        'Linhevenator tani',
    'Machairasaurus':      'Machairasaurus leptonychus',
    'Papiliovenator':      'Papiliovenator neimengguensis',
    'Qiupanykus':          'Qiupanykus zhangi',
    'Shanyangosaurus':     'Shanyangosaurus niupanggouensis',
    'Martharaptor':        'Martharaptor greenriverensis',
    'Nanshiungosaurus':    'Nanshiungosaurus brevispinus',
    'Nedcolbertia':        'Nedcolbertia justinhofmanni',
    'Ornitholestes':       'Ornitholestes hermanni',
    'Pampadromaeus':       'Pampadromaeus barberenai',
    'Qianzhousaurus':      'Qianzhousaurus sinensis',
    'Shixinggia':          'Shixinggia oblita',
    'Yurgovuchia':         'Yurgovuchia doellingi',
    'Campananeyen':        'Campananeyen fragilissimus',
    'Epachthosaurus':      'Epachthosaurus sciuttoi',
    'Kayrasaurus':         'Kayrasaurus changliensis',
    'Macrogryphosaurus':   'Macrogryphosaurus gondwanicus',
    'Microraptor':         'Microraptor zhaoianus',
    'Muyelensaurus':       'Muyelensaurus pecheni',
    'Quetecsaurus':        'Quetecsaurus rusconii',
    'Xinjiangovenator':    'Xinjiangovenator parvus',
    'Aucasaurus':          'Aucasaurus garridoi',
    'Jiangshanosaurus':    'Jiangshanosaurus lixianensis',
    'Llukalkan':           'Llukalkan aliocranianus',
    'Narambuenatitan':     'Narambuenatitan palomoi',
    'Pentaceratops':       'Pentaceratops sternbergii',
    'Pycnonemosaurus':     'Pycnonemosaurus nevesi',
    'Zhuchengtitan':       'Zhuchengtitan zangjiazhuangensis',
    'Ziapelta':            'Ziapelta sanjuanensis',
    'Dakotaraptor':        'Dakotaraptor steini',
    'Eoraptor':            'Eoraptor lunensis',
    'Huallasaurus':        'Huallasaurus australis',
    'Isasicursor':         'Isasicursor santacrucensis',
    'Nhandumirim':         'Nhandumirim waldsangae',
    'Pisanosaurus':        'Pisanosaurus mertii',
    'Wulatelong':          'Wulatelong gobiensis',
    'Zhuchengtyrannus':    'Zhuchengtyrannus magnus',
    'Bannykus':            'Bannykus wulatensis',
    'Fruitadens':          'Fruitadens haagarorum',
    'Liaoningosaurus':     'Liaoningosaurus paradoxus',
    'Piatnitzkysaurus':    'Piatnitzkysaurus floresi',
    'Spinostropheus':      'Spinostropheus gautieri',
    'Tanycolagreus':       'Tanycolagreus topwilsoni',
    'Xuanhanosaurus':      'Xuanhanosaurus qilixiaensis',
    'Yutyrannus':          'Yutyrannus huali',
    'Australovenator':     'Australovenator wintonensis',
    'Genyodectes':         'Genyodectes serus',
    'Jakapil':             'Jakapil kaniukura',
    'Jinfengopteryx':      'Jinfengopteryx elegans',
    'Nopcsaspondylus':     'Nopcsaspondylus alarconensis',
    'Oxalaia':             'Oxalaia quilombensis',
    'Ruixinia':            'Ruixinia zhangi',
    'Sinornithosaurus':    'Sinornithosaurus millenii',
    'Deltadromeus':        'Deltadromeus agilis',
    'Elemgasem':           'Elemgasem nubilus',
    'Ilokelesia':          'Ilokelesia aguadagrandensis',
    'Katepensaurus':       'Katepensaurus goicoecheai',
    'Malarguesaurus':      'Malarguesaurus florenciae',
    'Megaraptor':          'Megaraptor namunhuaiquii',
    'Taurovenator':        'Taurovenator violantei',
    'Mendozasaurus':       'Mendozasaurus neguyelap',
    'Patagonykus':         'Patagonykus puertai',
    'Rinconsaurus':        'Rinconsaurus caudamirus',
    'Tratayenia':          'Tratayenia rosalesi',
    'Traukutitan':         'Traukutitan eocaudata',
    'Velocisaurus':        'Velocisaurus unicus',
    'Viavenator':          'Viavenator exxoni',
    'Yeneen':              'Yeneen houssayi',


    # ── 恐龙类第八批（73 条，2026-11-15 抓；跳过 无）─────────────────────
    'Abelisaurus':         'Abelisaurus comahuensis',
    'Austroraptor':        'Austroraptor cabazai',
    'Bonapartenykus':      'Bonapartenykus ultimus',
    'Bonatitan':           'Bonatitan reigi',
    'Koleken':             'Koleken inakayali',
    'Neuquenornis':        'Neuquenornis volans',
    'Secernosaurus':       'Secernosaurus koerneri',
    'Udelartitan':         'Udelartitan celeste',
    'Dinevenator':         'Dinevenator robustus',
    'Enantiornis':         'Enantiornis leali',
    'Patagopelta':         'Patagopelta cristata',
    'Sinoceratops':        'Sinoceratops zhuchengensis',
    'Soroavisaurus':       'Soroavisaurus australis',
    'Tarchia':             'Tarchia kielanae',
    'Willinakaqe':         'Willinakaqe salitralensis',
    'Elbretornis':         'Elbretornis bonapartei',
    'Kookne':              'Kookne yeutensis',
    'Lamarqueavis':        'Lamarqueavis australis',
    'Lectavis':            'Lectavis bretincola',
    'Limenavis':           'Limenavis patagonica',
    'Maip':                'Maip macrothorax',
    'Martinavis':          'Martinavis cruzyensis',
    'Yungavolucris':       'Yungavolucris brevipedalis',
    'Panphagia':           'Panphagia protos',
    'Therizinosaurus':     'Therizinosaurus cheloniformis',
    'Tongtianlong':        'Tongtianlong limosus',
    'Tsintaosaurus':       'Tsintaosaurus spinorhinus',
    'Venaticosuchus':      'Venaticosuchus rusconii',
    'Wannanosaurus':       'Wannanosaurus yansiensis',
    'Zhuchengceratops':    'Zhuchengceratops inexpectus',
    'Jeholornis':          'Jeholornis prima',
    'Marshosaurus':        'Marshosaurus bicentesimus',
    'Mosaiceratops':       'Mosaiceratops azumai',
    'Protarchaeopteryx':   'Protarchaeopteryx robusta',
    'Sanjuansaurus':       'Sanjuansaurus gordilloi',
    'Similicaudipteryx':   'Similicaudipteryx yixianensis',
    'Sinocalliopteryx':    'Sinocalliopteryx gigas',
    'Sinovenator':         'Sinovenator changii',
    'Ekrixinatosaurus':    'Ekrixinatosaurus novasi',
    'Gualicho':            'Gualicho shinyae',
    'Meraxes':             'Meraxes gigas',
    'Sinusonasus':         'Sinusonasus magnodens',
    'Skorpiovenator':      'Skorpiovenator bustingorryi',
    'Unenlagia':           'Unenlagia comahuensis',
    'Zhenyuanlong':        'Zhenyuanlong suni',
    'Neuquenraptor':       'Neuquenraptor argentinus',
    'Notocolossus':        'Notocolossus gonzalezparejasi',
    'Overosaurus':         'Overosaurus paradasorum',
    'Pamparaptor':         'Pamparaptor micros',
    'Patagopteryx':        'Patagopteryx deferrariisi',
    'Petrobrasaurus':      'Petrobrasaurus puestohernandezi',
    'Vespersaurus':        'Vespersaurus paranaensis',
    'Vitosaura':           'Vitosaura colozacani',
    'Austrocheirus':       'Austrocheirus isasii',
    'Bonitasaura':         'Bonitasaura salgadoi',
    'Dreadnoughtus':       'Dreadnoughtus schrani',
    'Guemesia':            'Guemesia ochoai',
    'Neuquensaurus':       'Neuquensaurus australis',
    'Orkoraptor':          'Orkoraptor burkei',
    'Rocasaurus':          'Rocasaurus muniozi',
    'Stegouros':           'Stegouros elengassen',
    'Kelumapusaura':       'Kelumapusaura machi',
    'Lapampasaurus':       'Lapampasaurus cholinoi',
    'Menucocelsior':       'Menucocelsior arriagadai',
    'Panamericansaurus':   'Panamericansaurus schroederi',
    'Pellegrinisaurus':    'Pellegrinisaurus powelli',
    'Quilmesaurus':        'Quilmesaurus curriei',
    'Saltasaurus':         'Saltasaurus loricatus',
    'Velociraptor':        'Velociraptor mongoliensis',
    'Kank':                'Kank australis',
    'Nullotitan':          'Nullotitan glaciaris',
    'Talenkauen':          'Talenkauen santacrucensis',
    'Titanomachya':        'Titanomachya gimenezi',

    'Xingtianosaurus':     'Xingtianosaurus ganqi',   # taxobox type_species（Qiu et al. 2019）


    # ── 翼龙类 + 鳄形类第一批（61 条，2026-11-15 抓；跳过 无）──────────────
    'Aerotitan':           'Aerotitan sudamericanus',
    'Alanqa':              'Alanqa saharica',
    'Allkaruen':           'Allkaruen koi',
    'Anhanguera':          'Anhanguera blittersdorffi',
    'Anurognathus':        'Anurognathus ammoni',
    'Argentinadraco':      'Argentinadraco barrealensis',
    'Aymberedactylus':     'Aymberedactylus cearensis',
    'Azhdarcho':           'Azhdarcho lancicollis',
    'Brasileodactylus':    'Brasileodactylus araripensis',
    'Caiuajara':           'Caiuajara dobruskii',
    'Campylognathoides':   'Campylognathoides zitteli',
    'Darwinopterus':       'Darwinopterus modularis',
    'Dimorphodon':         'Dimorphodon macronyx',
    'Dorygnathus':         'Dorygnathus banthensis',
    'Dsungaripterus':      'Dsungaripterus weii',
    'Eudimorphodon':       'Eudimorphodon ranzii',
    'Europejara':          'Europejara olcadesorum',
    'Faxinalipterus':      'Faxinalipterus minimus',
    'Galgadraco':          'Galgadraco zephyrius',
    'Germanodactylus':     'Germanodactylus cristatus',
    'Hatzegopteryx':       'Hatzegopteryx thambema',
    'Istiodactylus':       'Istiodactylus latidens',
    'Jeholopterus':        'Jeholopterus ningchengensis',
    'Kariridraco':         'Kariridraco dianae',
    'Keresdrakon':         'Keresdrakon vilsoni',
    'Maaradactylus':       'Maaradactylus kellneri',
    'Melkamter':           'Melkamter pateko',
    'Nyctosaurus':         'Nyctosaurus gracilis',
    'Pterodactylus':       'Pterodactylus antiquus',
    'Pterodaustro':        'Pterodaustro guinazui',
    'Quetzalcoatlus':      'Quetzalcoatlus northropi',
    'Rhamphorhynchus':     'Rhamphorhynchus muensteri',
    'Santanadactylus':     'Santanadactylus brasilensis',
    'Scaphognathus':       'Scaphognathus crassirostris',
    'Thalassodromeus':     'Thalassodromeus sethi',
    'Torukjara':           'Torukjara bandeirae',
    'Tropeognathus':       'Tropeognathus mesembrinus',
    'Tupandactylus':       'Tupandactylus imperator',
    'Tupuxuara':           'Tupuxuara longicristatus',
    'Unwindia':            'Unwindia trigonus',
    'Zhejiangopterus':     'Zhejiangopterus linhaiensis',
    'Adamantinasuchus':    'Adamantinasuchus navae',
    'Allodaposuchus':      'Allodaposuchus precedens',
    'Almadasuchus':        'Almadasuchus figarii',
    'Amargasuchus':        'Amargasuchus minor',
    'Aplestosuchus':       'Aplestosuchus sordidus',
    'Araripesuchus':       'Araripesuchus gomesii',
    'Armadillosuchus':     'Armadillosuchus arrudai',
    'Atoposaurus':         'Atoposaurus oberndorferi',
    'Barcinosuchus':       'Barcinosuchus gradilis',
    'Barreirosuchus':      'Barreirosuchus franciscoi',
    'Baurusuchus':         'Baurusuchus pachecoi',
    'Bernissartia':        'Bernissartia fagesii',
    'Brachychampsa':       'Brachychampsa montana',
    'Bretesuchus':         'Bretesuchus bonapartei',
    'Caipirasuchus':       'Caipirasuchus paulistanus',
    'Campinasuchus':       'Campinasuchus dinizi',
    'Candidodon':          'Candidodon itapecuruense',
    'Chimaerasuchus':      'Chimaerasuchus paradoxus',
    'Colhuehuapisuchus':   'Colhuehuapisuchus lunai',
    'Coloradisuchus':      'Coloradisuchus abelini',


    # ── 鳄形类补完（44 条，2026-11-15 抓；跳过 无）──────────────
    'Comahuesuchus':       'Comahuesuchus brachybuccalis',
    'Cynodontosuchus':     'Cynodontosuchus rothi',
    'Deinosuchus':         'Deinosuchus hatcheri',
    'Dibothrosuchus':      'Dibothrosuchus elaphros',
    'Dyrosaurus':          'Dyrosaurus phosphaticus',
    'Epoidesuchus':        'Epoidesuchus tavaresae',
    'Gondwanasuchus':      'Gondwanasuchus scabrosus',
    'Goniopholis':         'Goniopholis crassidens',
    'Hemiprotosuchus':     'Hemiprotosuchus leali',
    'Hesperosuchus':       'Hesperosuchus agilis',
    'Isisfordia':          'Isisfordia duncani',
    'Itasuchus':           'Itasuchus jesuinoi',
    'Kaprosuchus':         'Kaprosuchus saharicus',
    'Labidiosuchus':       'Labidiosuchus amicum',
    'Leidyosuchus':        'Leidyosuchus canadensis',
    'Libycosuchus':        'Libycosuchus brevirostris',
    'Lomasuchus':          'Lomasuchus palpebrosus',
    'Mariliasuchus':       'Mariliasuchus amarali',
    'Uruguaysuchus':       'Uruguaysuchus aznarezi',
    'Montealtosuchus':     'Montealtosuchus arrudacamposi',
    'Morrinhosuchus':      'Morrinhosuchus luziae',
    'Nannosuchus':         'Nannosuchus gracilidens',
    'Neuquensuchus':       'Neuquensuchus universitas',
    'Notosuchus':          'Notosuchus terrestris',
    'Orthosuchus':         'Orthosuchus stormbergi',
    'Pakasuchus':          'Pakasuchus kapilimai',
    'Peirosaurus':         'Peirosaurus torminni',
    'Pepesuchus':          'Pepesuchus deiseae',
    'Pholidosaurus':       'Pholidosaurus schaumburgensis',
    'Pissarrachampsa':     'Pissarrachampsa sera',
    'Protosuchus':         'Protosuchus richardsoni',
    'Pseudhesperosuchus':  'Pseudhesperosuchus jachaleri',
    'Sarcosuchus':         'Sarcosuchus imperator',
    'Simosuchus':          'Simosuchus clarki',
    'Sphagesaurus':        'Sphagesaurus huenei',
    'Sphenosuchus':        'Sphenosuchus acutus',
    'Stratiotosuchus':     'Stratiotosuchus maxhechti',
    'Terminonaris':        'Terminonaris browni',
    'Terrestrisuchus':     'Terrestrisuchus gracilis',
    'Theriosuchus':        'Theriosuchus pusillus',
    'Thoracosaurus':       'Thoracosaurus neocesariensis',
    'Trialestes':          'Trialestes romeri',
    'Uberabasuchus':       'Uberabasuchus terrificus',
    'Wargosuchus':         'Wargosuchus australis',
    'Yacarerani':          'Yacarerani boliviensis',


    # ── 哺乳形类（49 条，2026-11-15 抓；跳过 无）──────────────
    'Akidolestes':         'Akidolestes cifellii',
    'Alphadon':            'Alphadon marshi',
    'Argentoconodon':      'Argentoconodon fariasorum',
    'Argentodites':        'Argentodites coloniensis',
    'Asfaltomylos':        'Asfaltomylos patagonicus',
    'Austrotriconodon':    'Austrotriconodon mckennai',
    'Bondesius':           'Bondesius ferox',
    'Botucaraitherium':    'Botucaraitherium belarminoi',
    'Brasilodon':          'Brasilodon quadrangularis',
    'Castorocauda':        'Castorocauda lutrasimilis',
    'Coloniatherium':      'Coloniatherium cilinskii',
    'Condorodon':          'Condorodon spanios',
    'Deltatheridium':      'Deltatheridium pretrituberculare',
    'Didelphodon':         'Didelphodon vorax',
    'Docodon':             'Docodon striatus',
    'Eomaia':              'Eomaia scansoria',
    'Ferugliotherium':     'Ferugliotherium windhauseni',
    'Fruitafossor':        'Fruitafossor windscheffeli',
    'Gobiconodon':         'Gobiconodon borissiaki',
    'Gondwanatherium':     'Gondwanatherium patagonicum',
    'Groebertherium':      'Groebertherium stipanicici',
    'Hadrocodium':         'Hadrocodium wui',
    'Haldanodon':          'Haldanodon exspectatus',
    'Henkelotherium':      'Henkelotherium guimarotae',
    'Indotherium':         'Indotherium pranhitai',
    'Irajatherium':        'Irajatherium hernandezi',
    'Jeholodens':          'Jeholodens jenkinsi',
    'Juramaia':            'Juramaia sinensis',
    'Kryptobaatar':        'Kryptobaatar dashzevegi',
    'Magallanodon':        'Magallanodon baikashkenke',
    'Megazostrodon':       'Megazostrodon rudnerae',
    'Morganucodon':        'Morganucodon watsoni',
    'Nemegtbaatar':        'Nemegtbaatar gobiensis',
    'Notopolytheles':      'Notopolytheles joelis',
    'Orretherium':         'Orretherium tzen',
    'Patagomaia':          'Patagomaia chainko',
    'Prozostrodon':        'Prozostrodon brasiliensis',
    'Reigitherium':        'Reigitherium bunodontum',
    'Repenomamus':         'Repenomamus robustus',
    'Riograndia':          'Riograndia guaibensis',
    'Sinoconodon':         'Sinoconodon rigneyi',
    'Spinolestes':         'Spinolestes xenarthrosus',
    'Steropodon':          'Steropodon galmani',
    'Ukhaatherium':        'Ukhaatherium nessovi',
    'Vincelestes':         'Vincelestes neuquenianus',
    'Volaticotherium':     'Volaticotherium antiquum',
    'Yeutherium':          'Yeutherium pressor',
    'Zalambdalestes':      'Zalambdalestes lechei',
    'Zhangheotherium':     'Zhangheotherium quinquecuspidens',


    # ── 龟类（13 条，2026-11-15 抓；跳过 无）──────────────
    'Adocus':              'Adocus beatus',
    'Araripemys':          'Araripemys barretoi',
    'Chubutemys':          'Chubutemys copelloi',
    'Kallokibotion':       'Kallokibotion bajazidi',
    'Kayentachelys':       'Kayentachelys aprix',
    'Nanhsiungchelys':     'Nanhsiungchelys wuchingensis',
    'Palaeochersis':       'Palaeochersis talampayensis',
    'Patagoniaemys':       'Patagoniaemys gasparinae',
    'Plesiochelys':        'Plesiochelys etalloni',
    'Proganochelys':       'Proganochelys quenstedtii',
    'Proterochersis':      'Proterochersis robusta',
    'Sinemys':             'Sinemys lens',
    'Xinjiangchelys':      'Xinjiangchelys junggarensis',

    'Amabilis':            'Amabilis uchoensis',   # Amabilis (turtle) 重定向到单型种页
    'Cronopio':            'Cronopio dentiacutus',  # Cronopio (mammal) 重定向到单型种页


    # ── 两栖类 + 有鳞类（19 条，2026-11-15 抓；跳过 无）──────────────
    'Avitabatrachus':      'Avitabatrachus uliana',
    'Baurubatrachus':      'Baurubatrachus pricei',
    'Beelzebufo':          'Beelzebufo ampinga',
    'Chinlestegophis':     'Chinlestegophis jenkinsi',
    'Cyclotosaurus':       'Cyclotosaurus robustus',
    'Eocaecilia':          'Eocaecilia micropodia',
    'Koolasuchus':         'Koolasuchus cleelandi',
    'Liaobatrachus':       'Liaobatrachus grabaui',
    'Metoposaurus':        'Metoposaurus diagnosticus',
    'Notobatrachus':       'Notobatrachus degiustoi',
    'Plagiosaurus':        'Plagiosaurus depressus',
    'Saltenia':            'Saltenia ibanezi',
    'Alamitophis':         'Alamitophis argentinus',
    'Brasiliguana':        'Brasiliguana prudentis',
    'Calanguban':          'Calanguban alamoi',
    'Dalinghosaurus':      'Dalinghosaurus longidigitus',
    'Dinilysia':           'Dinilysia patagonica',
    'Gueragama':           'Gueragama sulamericana',
    'Madtsoia':            'Madtsoia bai',


    # ── 有鳞/植龙/主龙形（22 条，2026-11-15 抓；跳过 无）──────────────
    'Ixalerpeton':         'Ixalerpeton polesinensis',
    'Najash':              'Najash rionegrina',
    'Pristiguana':         'Pristiguana brasiliensis',
    'Revueltosaurus':      'Revueltosaurus callenderi',
    'Sillosuchus':         'Sillosuchus longicervix',
    'Tametara':            'Tametara mirim',
    'Yabeinosaurus':       'Yabeinosaurus tenuis',
    'Angistorhinus':       'Angistorhinus grandis',
    'Leptosuchus':         'Leptosuchus crosbiensis',
    'Machaeroprosopus':    'Machaeroprosopus buceros',
    'Mystriosuchus':       'Mystriosuchus planirostris',
    'Nicrosaurus':         'Nicrosaurus kapffi',
    'Phytosaurus':         'Phytosaurus cylindricodon',
    'Rutiodon':            'Rutiodon carolinensis',
    'Aetosauroides':       'Aetosauroides scagliai',
    'Cerritosaurus':       'Cerritosaurus binsfeldi',
    'Incertovenator':      'Incertovenator longicollum',
    'Neoaetosauroides':    'Neoaetosauroides engaeus',
    'Olkasuchus':          'Olkasuchus walasto',
    'Proterochampsa':      'Proterochampsa barrionuevoi',
    'Smilosuchus':         'Smilosuchus gregorii',


    # ── 坚蜥/离龙/劳氏鳄/喙头龙（23 条，2026-11-15 抓；跳过 无）──────────────
    'Aetosaurus':          'Aetosaurus ferratus',
    'Desmatosuchus':       'Desmatosuchus spurensis',
    'Longosuchus':         'Longosuchus meadei',
    'Paratypothorax':      'Paratypothorax andressi',
    'Pseudochampsa':       'Pseudochampsa ischigualastensis',
    'Scutarx':             'Scutarx deltatylus',
    'Stagonolepis':        'Stagonolepis robertsoni',
    'Vancleavea':          'Vancleavea campi',
    'Typothorax':          'Typothorax coccinarum',
    'Champsosaurus':       'Champsosaurus annectens',
    'Cteniogenys':         'Cteniogenys antiquus',
    'Hyphalosaurus':       'Hyphalosaurus lingyuanensis',
    'Ikechosaurus':        'Ikechosaurus sunailinae',
    'Khurendukhosaurus':   'Khurendukhosaurus orlovi',
    'Simoedosaurus':       'Simoedosaurus lemoinei',
    'Tchoiria':            'Tchoiria namsari',
    'Fasolasuchus':        'Fasolasuchus tenax',
    'Poposaurus':          'Poposaurus gracilis',
    'Postosuchus':         'Postosuchus kirkpatricki',
    'Rauisuchus':          'Rauisuchus tiradentes',
    'Saurosuchus':         'Saurosuchus galilei',
    'Teratosaurus':        'Teratosaurus suevicus',
    'Hyperodapedon':       'Hyperodapedon gordoni',


    # ── 鱼类/喙头蜥/翼龙补漏（14 条，2026-11-15 抓；跳过 无）──────────────
    'Alamitosphenos':      'Alamitosphenos mineri',
    'Kaikaifilusaurus':    'Kaikaifilusaurus calvoi',
    'Sphenocondor':        'Sphenocondor gracilis',
    'Teyumbaita':          'Teyumbaita sulcognathus',
    'Kayentatherium':      'Kayentatherium wellesi',
    'Mei':                 'Mei long',
    'Tapejara':            'Tapejara wellnhoferi',
    'Wulong':              'Wulong bohaiensis',
    'Yulong':              'Yulong mini',
    'Baena':               'Baena arenosa',


    'Minmi':               'Minmi paravertebra',
    'Miragaia':            'Miragaia longicollum',
    'Niebla':              'Niebla antiqua',
    'Gastonia':            'Gastonia burgei',


    'Dilong':              'Dilong paradoxus',
    'Yi':                  'Yi qi',

    'Anaschisma':           'Anaschisma browni',   # Branson, 1905，模式种


    # ── 克洛弗利组（2026-11-15 抓）
    'Tatankacephalus':     'Tatankacephalus cooneyorum',
    'Rugocaudia':          'Rugocaudia cooneyi',
    'Astroconodon':        'Astroconodon denisoni',
    'Janumys':             'Janumys erebos',
    'Montanalestes':       'Montanalestes keeblerorum',
    'Naomichelys':         'Naomichelys speciosa',
    'Ptilotodon':          'Ptilotodon wilsoni',
    'Albanerpeton':        'Albanerpeton inexpectatum',


    # ── 克洛弗利补遗②（2026-11-15 抓）
    'Scotiophryne':        'Scotiophryne pustulosa',
    'Atokatheridium':      'Atokatheridium boreni',
    'Bryceomys':           'Bryceomys fumosus',
    'Glyptops':            'Glyptops ornatus',
    'Pappotherium':        'Pappotherium pattersoni',
    'Paramacellodus':      'Paramacellodus oweni',


    # ── 雪松山组（2026-11-15 抓）
    'Animantarx':          'Animantarx ramaljonesi',
    'Cedarpelta':          'Cedarpelta bilbeyhallorum',
    'Eolambia':            'Eolambia caroljonesa',
    'Fona':                'Fona herzogae',
    'Iani':                'Iani smithi',
    'Peloroplites':        'Peloroplites cedrimontanus',
    'Planicoxa':           'Planicoxa venenica',
    'Mierasaurus':         'Mierasaurus bobyoungi',
    'Abydosaurus':         'Abydosaurus mcintoshi',
    'Brontomerus':         'Brontomerus mcintoshi',
    'Venenosaurus':        'Venenosaurus dicrocei',
    'Siats':               'Siats meekerorum',
    'Moros':               'Moros intrepidus',
    'Cedrorestes':         'Cedrorestes crichtoni',
    'Hoplitosaurus':       'Hoplitosaurus marshi',
    'Dakotasuchus':        'Dakotasuchus kingi',
    'Toxolophosaurus':     'Toxolophosaurus cloudi',
    'Cifelliodon':         'Cifelliodon wahkarmoosuch',
    'Jugulator':           'Jugulator amplissimus',


    # ── R09 第三批（2026-11-15 抓）
    'Kosmoceratops':           'Kosmoceratops richardsoni',
    'Utahceratops':            'Utahceratops gettyi',
    'Nasutoceratops':          'Nasutoceratops titusi',
    'Teratophoneus':           'Teratophoneus curriei',
    'Talos':                   'Talos sampsoni',
    'Akainacephalus':          'Akainacephalus johnsoni',
    'Hagryphus':               'Hagryphus giganteus',
    'Mirarce':                 'Mirarce eatoni',
    'Arvinachelys':            'Arvinachelys goldeni',
    'Varalphadon':             'Varalphadon wahweapensis',
    'Eotriceratops':           'Eotriceratops xerinsularis',
    'Anchiceratops':           'Anchiceratops ornatus',
    'Arrhinoceratops':         'Arrhinoceratops brachyops',
    'Albertavenator':          'Albertavenator curriei',
    'Apatoraptor':             'Apatoraptor pennatus',
    'Epichirostenotes':        'Epichirostenotes curriei',
    'Parksosaurus':            'Parksosaurus warreni',
    'Montanoceratops':         'Montanoceratops cerorhynchus',
    'Dromiceiomimus':          'Dromiceiomimus brevitertius',
    'Zuul':                    'Zuul crurivastator',
    'Lokiceratops':            'Lokiceratops rangiformis',
    'Medusaceratops':          'Medusaceratops lokii',
    'Albertaceratops':         'Albertaceratops nesmoi',
    'Avaceratops':             'Avaceratops lammersi',
    'Spiclypeus':              'Spiclypeus shipporum',
    'Furcatoceratops':         'Furcatoceratops elucidans',
    'Probrachylophosaurus':    'Probrachylophosaurus bergei',


    # ── R09 第四批（2026-11-15 抓）
    'Agujaceratops':           'Agujaceratops mariscalensis',
    'Angulomastacator':        'Angulomastacator daviesi',
    'Aquilarhinus':            'Aquilarhinus palimentus',
    'Malefica':                'Malefica deckerti',
    'Yehuecauhceratops':       'Yehuecauhceratops mudei',
    'Chupacabrachelys':        'Chupacabrachelys complexus',
    'Basilemys':               'Basilemys variolosa',
    'Cimexomys':               'Cimexomys minor',
    'Cimolodon':               'Cimolodon nitidus',
    'Catactegenys':            'Catactegenys solaster',
    'Cimolestes':              'Cimolestes incisus',
    'Essonodon':               'Essonodon browni',
    'Neurankylus':             'Neurankylus eximius',
    'Chamops':                 'Chamops segnis',
    'Cimolomys':               'Cimolomys gracilis',
    'Denazinemys':             'Denazinemys nodosa',
    'Parasaniwa':              'Parasaniwa wyomingensis',
    'Turgidodon':              'Turgidodon praesagus',
    'Compsemys':               'Compsemys victa',
    'Odaxosaurus':             'Odaxosaurus piger',


    # ── R09 第五批（2026-11-15 抓）
    'Ahshislepelta':             'Ahshislepelta minor',
    'Ahshislesaurus':            'Ahshislesaurus wimani',
    'Anasazisaurus':             'Anasazisaurus horneri',
    'Naashoibitosaurus':         'Naashoibitosaurus ostromi',
    'Navajoceratops':            'Navajoceratops sullivani',
    'Terminocavus':              'Terminocavus sealeyi',
    'Nodocephalosaurus':         'Nodocephalosaurus kirtlandensis',
    'Navajodactylus':            'Navajodactylus boerei',
    'Denazinosuchus':            'Denazinosuchus kirtlandicus',
    'Torosaurus':                'Torosaurus latus',
    'Xenovenator':               'Xenovenator espinosai',
    'Acristavus':                'Acristavus gagslarsoni',
    'Brontotholus':              'Brontotholus harmoni',
    'Cerasinops':                'Cerasinops hodgskissi',
    'Oohkotokia':                'Oohkotokia horneri',
    'Prenoceratops':             'Prenoceratops pieganensis',
    'Stellasaurus':              'Stellasaurus ancellae',
    'Montanazhdarcho':           'Montanazhdarcho minor',
    'Stenonychosaurus':          'Stenonychosaurus inequalis',
    'Pectinodon':                'Pectinodon bakkeri',
    'Prodiplocynodon':           'Prodiplocynodon langi',
    'Borealosuchus':             'Borealosuchus sternbergii',


    # ── R09 第六批（2026-11-15 抓）
    'Batodon':                 'Batodon tenuis',
    'Clemensodon':             'Clemensodon megaloba',
    'Nanocuris':               'Nanocuris improvida',
    'Pediomys':                'Pediomys elegans',
    'Protalphadon':            'Protalphadon lulli',
    'Protungulatum':           'Protungulatum donnae',
    'Obamadon':                'Obamadon gracilis',
    'Palaeosaniwa':            'Palaeosaniwa canadensis',
    'Paraderma':               'Paraderma bogerti',
    'Socognathus':             'Socognathus unicuspis',
    'Habrosaurus':             'Habrosaurus dilatus',
    'Prodesmodon':             'Prodesmodon copei',
    'Ceramornis':              'Ceramornis major',
    'Cimolopteryx':            'Cimolopteryx rara',
    'Torotix':                 'Torotix clemensi',

    # ── 弗鲁特兰组（5 条）──────────────────────────────────────────────
    'Titanoceratops':     'Titanoceratops ouranos',      # taxobox type_species（Longrich 2011）
    'Gilmoremys':         'Gilmoremys lancensis',        # taxobox subdivision 标 (type)；原名 Aspideretes lancensis
    'Paronychodon':       'Paronychodon lacustris',      # taxobox type_species（Cope 1876）
    'Richardoestesia':    'Richardoestesia gilmorei',    # taxobox type_species
    'Coniophis':          'Coniophis precedens',         # 正文：the type species is Coniophis precedens（页面正文误拼 precedes，按 Marsh 1892 原名取 precedens）

    # ── 圣胡安盆地第七批（5 条；Hoplochelys / Peneteius 无条目，理由见报告）──
    'Bistius':            'Bistius bondi',               # 单型属；Clemens & Lillegraven 1986 原始描述（无英文维基条目）
    'Chedighaii':         'Chedighaii hutchisoni',       # taxobox type_species（Gaffney et al. 2006）
    'Kimbetohia':         'Kimbetohia campi',            # 正文：The type species, Kimbetohia campi（Simpson 1936）
    'Dineobellator':      'Dineobellator notohesperus',  # taxobox type_species（Jasinski et al. 2020）

    # ── 恐龙公园组（15 条；Axestemys / Lophochelys / Eodelphis 与 7 个微体属留空）──
    'Cryodrakon':         'Cryodrakon boreas',           # speciesbox genus+species（Hone et al. 2019）
    'Vagaceratops':       'Vagaceratops irvinensis',     # speciesbox（原名 Chasmosaurus irvinensis，按现行组合）
    'Dyoplosaurus':       'Dyoplosaurus acutosquameus',  # speciesbox（Parks 1924）
    'Platypelta':         'Platypelta coombsi',          # taxobox type_species（Penkalski 2018）
    'Unescoceratops':     'Unescoceratops koppelhusae',  # speciesbox（Ryan et al. 2012）
    'Foraminacephale':    'Foraminacephale brevis',      # speciesbox（原名 Stegoceras brevis，按现行组合）
    'Latenivenatrix':     'Latenivenatrix mcmasterae',   # taxobox type_species
    'Hesperonychus':      'Hesperonychus elizabethae',   # speciesbox
    'Chirostenotes':      'Chirostenotes pergracilis',   # taxobox type_species
    'Caenagnathus':       'Caenagnathus collinsi',       # speciesbox（Sternberg 1940）
    'Citipes':            'Citipes elegans',             # taxobox 记原始组合 Ornithomimus elegans，按现行组合改写
    'Judithemys':         'Judithemys sukhanovi',        # taxobox type_species
    'Plesiobaena':        'Plesiobaena antiqua',         # taxobox type_species（Lambe 1902）
    'Paranyctoides':      'Paranyctoides sternbergi',    # taxobox type_species（Fox 1979）
    'Palintropus':        'Palintropus retusus',         # speciesbox（原名 Cimolopteryx retusa，按现行组合）
    # ── 朱迪思河组（2 条；其余 5 个微体属无独立条目，留空）──────────
    'Judiceratops':       'Judiceratops tigris',         # speciesbox（Longrich 2013）
    'Filikomys':          'Filikomys primaevus',         # 正文：The type species is F. primaevus（原名 Ptilodus primaevus）
    # ── 开帕罗维茨组（1 条；其余 7 个无独立条目，留空）──────────────
    'Hutchemys':          'Hutchemys rememdium',         # taxobox subdivision 标 (type)（Joyce et al. 2009）
    # ── 多库姆群（16 条，全部有模式种）──────────────────────────────
    'Trilophosaurus':     'Trilophosaurus buettneri',     # taxobox type_species（Case 1928）
    'Shuvosaurus':        'Shuvosaurus inexpectatus',     # speciesbox genus+species（Chatterjee 1993）
    'Dromomeron':         'Dromomeron romeri',            # taxobox type_species（Irmis et al. 2007）
    'Lucianovenator':     'Lucianovenator bonoi',
    'Sphenotitan':        'Sphenotitan leyesi',
    'Technosaurus':       'Technosaurus smalli',          # taxobox type_species（Chatterjee 1984）
    'Calyptosuchus':      'Calyptosuchus wellesi',        # taxobox type_species（Long & Ballew 1985）
    'Garzapelta':         'Garzapelta muelleri',          # speciesbox genus+species（Reyes et al. 2024）
    'Apachesaurus':       'Apachesaurus gregorii',        # taxobox subdivision 唯一物种（Hunt 1993）
    'Paleorhinus':        'Paleorhinus bransoni',         # taxobox type_species（Williston 1904）
    'Wannia':             'Wannia scurriensis',           # taxobox 记原名 Paleorhinus scurriensis，按现行组合
    'Libognathus':        'Libognathus sheddi',           # taxobox type_species（Small 1997）
    'Argodicynodon':      'Argodicynodon boreni',         # speciesbox genus+species（Mueller et al. 2023）
    'Adelobasileus':      'Adelobasileus cromptoni',      # speciesbox genus+species（Lucas & Hunt 1990）
    'Caseosaurus':        'Caseosaurus crosbyensis',      # taxobox type_species（Hunt et al. 1998）
    'Spinosuchus':        'Spinosuchus caseanus',         # taxobox subdivision 标 (type)（von Huene 1932）
    'Sierritasuchus':     'Sierritasuchus macalpini',     # taxobox subdivision 标 (type)（Parker et al. 2008）
    'Tecovasaurus':       'Tecovasaurus murryi',          # taxobox type_species（Hunt & Lucas 1994）
    # ── 卡延塔组扩容（8 条；Megapnosaurus 留空，见下）──────────────
    'Calsoyasuchus':      'Calsoyasuchus valliceps',     # taxobox type_species（Tykoski et al. 2002）
    'Eopneumatosuchus':   'Eopneumatosuchus colberti',   # speciesbox genus+species（Crompton & Smith 1980）
    'Kayentasuchus':      'Kayentasuchus walkeri',       # taxobox type_species 记 K. walkeri（Clark & Sues 2002）
    'Dinnebitodon':       'Dinnebitodon amarali',        # taxobox subdivision 标 (type)（Sues 1986）
    'Dinnetherium':       'Dinnetherium nezorum',        # speciesbox（Jenkins, Crompton & Downs 1983）
    'Navajosphenodon':    'Navajosphenodon sani',        # taxobox type_species（Simões et al. 2022）
    'Prosalirus':         'Prosalirus bitis',            # taxobox type_species（Shubin & Jenkins 1995）
    'Rhamphinion':        'Rhamphinion jenkinsi',        # speciesbox（Padian 1984）
    # Megapnosaurus：模式种 M. rhodesiensis 产自津巴布韦，北美的是 M. kayentakatae。
    # 显示「rhodesiensis」会把卡延塔的动物标成非洲种，按口径留空回退属名。

    # ── 钦利组补缺（26 条，全部有模式种）──────────────────────────
    'Daemonosaurus':      'Daemonosaurus chauliodus',    # speciesbox（Sues et al. 2011）
    'Effigia':            'Effigia okeeffeae',           # taxobox subdivision 标 (type)
    'Tawa':               'Tawa hallae',                 # speciesbox（Nesbitt et al. 2009）
    'Vivaron':            'Vivaron haydeni',             # speciesbox（Lessner et al. 2016）
    'Eucoelophysis':      'Eucoelophysis baldwini',      # speciesbox（Sullivan & Lucas 1999）
    'Kwanasaurus':        'Kwanasaurus williamparkeri',  # taxobox type_species（Martz & Small 2019）
    'Acaenasuchus':       'Acaenasuchus geoffreyi',      # speciesbox（Long & Murry 1995）
    'Adamanasuchus':      'Adamanasuchus eisenhardtae',  # taxobox type_species（Lucas et al. 2007）
    'Rioarribasuchus':    'Rioarribasuchus chamaensis',  # speciesbox（原名 Desmatosuchus chamaensis）
    'Protome':            'Protome batalaria',           # speciesbox（Stocker 2012）
    'Rugarhynchos':       'Rugarhynchos sixmilensis',    # taxobox type_species 记原名 Doswellia sixmilensis，按现行组合
    'Syntomiprosopus':    'Syntomiprosopus sucherorum', # speciesbox（Heckert et al. 2021）
    'Tecovasuchus':       'Tecovasuchus chatterjeei',    # speciesbox（Martz & Small 2006）
    'Skybalonyx':         'Skybalonyx skapter',          # speciesbox（Jenkins et al. 2020）
    'Ancistronychus':     'Ancistronychus paradoxus',    # speciesbox（Gonçalves & Sidor 2019）
    'Avicranium':         'Avicranium renestoi',         # taxobox type_species（Pritchard & Nesbitt 2017）
    'Drepanosaurus':      'Drepanosaurus unguicaudatus', # speciesbox（Pinna 1979）
    'Funcusvermis':       'Funcusvermis gilmorei',       # speciesbox（Kligman et al. 2023）
    'Kataigidodon':       'Kataigidodon venetus',        # speciesbox（Kligman et al. 2020）
    'Microzemiotes':      'Microzemiotes sonselaensis',  # speciesbox（Burch et al. 2024）
    'Whitakersaurus':     'Whitakersaurus bermani',      # speciesbox（Heckert et al. 2008）
    'Redondasaurus':      'Redondasaurus gregorii',      # taxobox subdivision 首列 R. gregorii（Hunt & Lucas 1993）
    'Pravusuchus':        'Pravusuchus hortus',          # taxobox type_species（Stocker 2010）
    'Stenomyti':          'Stenomyti huangae',           # taxobox type_species（Small & Martz 2013）
    'Camposaurus':        'Camposaurus arizonensis',     # taxobox type_species（Hunt et al. 1998）
    'Krzyzanowskisaurus': 'Krzyzanowskisaurus hunti',    # speciesbox 记 K. hunti（原名 Revueltosaurus hunti）
    # ── 穆森图奇特段（2 条；其余 14 个无独立条目，模式种查不到，留空）──
    'Cedaromys':          'Cedaromys bestia',            # taxobox subdivision 标 (type)（Eaton & Cifelli 1991）
    'Ameribaatar':        'Ameribaatar zofiae',          # taxobox 正文：The type species is A. zofiae（Eaton & Cifelli 2001）

    # ── 高知名度基准（11 条）────────────────────────────────────────────────
    'Allosaurus':         'Allosaurus fragilis',         # taxobox type_species
    'Carnotaurus':        'Carnotaurus sastrei',         # Speciesbox genus+species
    'Diplodocus':         'Diplodocus longus',           # taxobox type_species（现 nomen dubium）
    'Giganotosaurus':     'Giganotosaurus carolinii',    # Speciesbox taxon
    'Herrerasaurus':      'Herrerasaurus ischigualastensis',  # Speciesbox taxon
    'Iguanodon':          'Iguanodon bernissartensis',   # taxobox type_species
    'Pteranodon':         'Pteranodon longiceps',        # taxobox type_species
    'Spinosaurus':        'Spinosaurus aegyptiacus',     # taxobox type_species
    'Stegosaurus':        'Stegosaurus stenops',         # taxobox type_species
    'Triceratops':        'Triceratops horridus',        # taxobox 记原始组合 Ceratops horridus，改现行组合
    'Tyrannosaurus':      'Tyrannosaurus rex',           # taxobox type_species

    # ── 大洋洲（澳洲，2026-11-15）─────────────────────────────────────
    # 来源：各属的原始描述，或 PBDB 的种级记录（这 16 个属在库里都只有
    # **一个**种，单型属的模式种无歧义，不需要再猜）。en.wikipedia 本机不可达，
    # 所以这一批没走 taxobox，改用「单型属」这条等价判据。
    'Savannasaurus':      'Savannasaurus elliottorum',   # Poropat et al. 2016，单型
    'Confractosuchus':    'Confractosuchus sauroktonos', # White et al. 2022，单型
    'Ferrodraco':         'Ferrodraco lentoni',          # Pentland et al. 2019，单型
    'Galleonosaurus':     'Galleonosaurus dorisae',      # Herne et al. 2019，单型
    'Bishops':            'Bishops whitmorei',           # Rich et al. 2020，单型
    'Kryoryctes':         'Kryoryctes cadburyi',         # Pridmore et al. 2005，单型
    'Sundrius':           'Sundrius ziegleri',           # Rich et al. 2020，单型
    'Diluvicursor':       'Diluvicursor pickeringi',     # Herne et al. 2018，单型
    'Otwayemys':          'Otwayemys cunicularius',       # Gaffney et al. 1998，单型
    'Fostoria':           'Fostoria dhimbangunmal',      # Bell et al. 2019，单型
    'Rapator':            'Rapator ornitholestoides',    # Molnar 1980，单型
    'Weewarrasaurus':     'Weewarrasaurus pobeni',       # Phil & Bell 2018，单型
    'Kollikodon':         'Kollikodon ritchiei',         # Flannery et al. 1995，单型
    'Stirtodon':          'Stirtodon elizabethae',       # Rich et al. 2020，单型
    'Spoochelys':         'Spoochelys ormondea',         # Smith & Kear 2013，单型
    'Ausktribosphenos':   'Ausktribosphenos nyktos',     # Rich et al. 1997，单型
    'Corriebaatar':       'Corriebaatar marywaltersae',  # Rich et al. 2009，单型
    'Kryoparvus':         'Kryoparvus gerriti',          # Rich et al. 2020，单型
    'Serendipaceratops':  'Serendipaceratops arthurcclarkei',  # Rich & Vickers-Rich 2003，单型
    'Teinolophos':        'Teinolophos trusleri',        # Rich et al. 1999，单型
    'Garbina':            'Garbina roeorum',             # Rich et al. 2020，单型
    'Australotitan':      'Australotitan cooperensis',   # Hocknull et al. 2021，单型
    'Kunbarrasaurus':     'Kunbarrasaurus ieversi',      # Leahy et al. 2015，单型
    'Austrosaurus':       'Austrosaurus mckillopi',      # Longman 1933，单型

    # ── 非洲第一批：马埃瓦拉诺组（2026-11-15 抓，全部单型或 taxobox type_species）──
    'Mahajangasuchus':    'Mahajangasuchus insignis',    # taxobox type_species（Buckley & Brochu 1998）
    'Miadanasuchus':      'Miadanasuchus oblita',        # Speciesbox，原名 Trematochampsa oblita
    'Adinophis':          'Adinophis fisaka',            # 维基无独立条目；Pritchard et al. 2014 原文只一种
    'Indophis':           'Indophis sahnii',             # taxobox type_species —— 模式种是印度的，不是马岛的 I. fanambinana
    'Kelyophis':          'Kelyophis hechti',            # taxobox type_species（Laduke et al. 2010）
    'Menarana':           'Menarana nosymena',           # taxobox type_species（Laduke et al. 2010）
    'Konkasaurus':        'Konkasaurus mahalana',        # Speciesbox（Krause et al. 2003）
    'Kinkonychelys':      'Kinkonychelys rogersi',       # Speciesbox 单一物种（Gaffney et al. 2009）
    'Sahonachelys':       'Sahonachelys mailakavava',    # taxobox type_species（Joyce et al. 2021）
    'Sokatra':            'Sokatra antitra',             # taxobox type_species（Gaffney & Krause 2011）
    'Adalatherium':       'Adalatherium hui',            # Speciesbox（Krause et al. 2020）
    'Vintana':            'Vintana sertichi',            # Speciesbox（Krause et al. 2014）
    'Lavanify':           'Lavanify miolaka',            # Speciesbox（Krause et al. 1997）
    'Vorona':             'Vorona berivotrensis',        # Speciesbox（Forster et al. 1996）
    'Falcatakely':        'Falcatakely forsterae',       # Speciesbox（O'Connor et al. 2020）
    'Albertochampsa':     'Albertochampsa langstoni',  # Erickson 1972，单型；GBIF UCMP 记录核出
    'Vahiny':             'Vahiny depereti',             # taxobox type_species（Curry Rogers & Wilson 2014）

    # ── 大洋洲第四批：Toolebuc 段（2026-11-15 抓）──────────────────────────
    'Nanantius':          'Nanantius eos',               # Speciesbox（Molnar 1986）
    'Aussiedraco':        'Aussiedraco molnari',         # taxobox type_species（Kellner et al. 2011）
    'Mythunga':           'Mythunga camara',             # taxobox type_species（Molnar & Thulborn 2008）
    'Thapunngaka':        'Thapunngaka shawi',           # taxobox type_species（Richards et al. 2021）

    # ── 非洲第二辑：凯姆凯姆群（2026-11-15 抓）────────────────────────────
    'Hamadasuchus':       'Hamadasuchus rebouli',        # taxobox type（Buffetaut 1994）
    'Elosuchus':          'Elosuchus cherifiensis',      # 属型（Lavocat 1955 原为 Thoracosaurus c.）
    'Aegisuchus':         'Aegisuchus witmeri',          # taxobox type（Holliday & Gardner 2012）
    'Laganosuchus':       'Laganosuchus thaumastos',      # taxobox type（Sereno & Larsson 2009）
    # Galianemys —— 页面列 G. whitei / G. emringeri 但未标模式种，按 §2.2 留空
    'Lapparentophis':     'Lapparentophis defrennei',    # taxobox type（Hoffstetter 1959，阿尔及利亚）
    'Norisophis':         'Norisophis begaa',            # Speciesbox（Klein et al. 2017）
    'Oumtkoutia':         'Oumtkoutia anae',             # Speciesbox（Rage & Dutheil 2008）
    'Apatorhamphus':      'Apatorhamphus gyrostega',     # taxobox type（McPhee et al. 2020）
    'Leptostomia':        'Leptostomia begaaensis',      # taxobox type（Smith et al. 2021）
    'Nicorhynchus':       'Nicorhynchus capito',         # taxobox 记原始组合 Ornithocheirus capito，按现行组合改写
    'Rugops':             'Rugops primus',               # Speciesbox（Sereno et al. 2004）
    'Fortignathus':       'Fortignathus felixi',         # Speciesbox（Young et al. 2016；原名 Elosuchus felixi）
    'Tameryraptor':       'Tameryraptor markgrafi',      # Speciesbox（Kellermann et al. 2025）
    'Stomatosuchus':      'Stomatosuchus inermis',       # taxobox type（Stromer 1925）
    'Aegyptosuchus':      'Aegyptosuchus peyeri',        # taxobox type（Stromer 1933）
    'Afromimus':          'Afromimus tenerensis',        # taxobox type（Sereno 2017）
    'Elrhazosaurus':      'Elrhazosaurus nigeriensis',   # Speciesbox（Galton 2009）
    'Eocarcharia':        'Eocarcharia dinops',          # Speciesbox（Sereno & Brusatte 2008）
    'Anatosuchus':        'Anatosuchus minor',           # taxobox type（Sereno et al. 2003）
    'Stolokrosuchus':     'Stolokrosuchus lapparenti',   # taxobox type（Larsson & Gado 2000）
    'Veterupristisaurus': 'Veterupristisaurus milneri',  # Speciesbox（Rauhut 2011）
    'Wamweracaudia':      'Wamweracaudia keranjei',      # Speciesbox（Mannion et al. 2019）
    'Tendaguripterus':    'Tendaguripterus recki',       # Speciesbox（Unwin & Heinrich 1999）
    'Brancatherulum':     'Brancatherulum tendagurense', # Speciesbox（Dietrich 1927）
    'Mnyamawamtuka':      'Mnyamawamtuka moyowamkia',    # Speciesbox（Gorscak & O'Connor 2019）
    'Krebsophis':         'Krebsophis thobanus',         # PBDB 仅一种；原文 Rage & Werner 1999
    'Nubianophis':        'Nubianophis afaahus',         # PBDB 仅一种；原文 Rage & Werner 1999
    'Angustinaripterus':  'Angustinaripterus longicephalus',  # Speciesbox（He et al. 1983）
    'Bashanosaurus':      'Bashanosaurus primitivus',         # Speciesbox（Dai et al. 2022）
    'Sinobrachyops':      'Sinobrachyops placenticephalus',   # Speciesbox（Dong 1985）
    'Sunosuchus':         'Sunosuchus miaoi',                # taxobox type（Young 1948）
    'Protoxinjiangchelys': 'Protoxinjiangchelys salis',       # Speciesbox（Tong et al. 2012）
    'Bienotheroides':     'Bienotheroides wansienensis',     # taxobox type_species（Young 1982）
    'Polistodon':         'Polistodon chuannanensis',        # Speciesbox（He & Cai 1984）
    'Hsisosuchus':        'Hsisosuchus chungkingensis',  # taxobox type（Young & Chow 1953）
    'Sichuanosuchus':     'Sichuanosuchus huidongensis', # taxobox type（Peng 1995）
    'Chengyuchelys':      'Chengyuchelys baenoides',     # 模式种（Young & Chow 1953；重庆自然博物馆正型标本）
    'Hongkongochelys':    'Hongkongochelys yehi',        # 属型种（叶勇 1999）
    'Tienfuchelys':       'Tienfuchelys tzuyangensis',   # 属型种（Young & Chow 1953，PBDB 记 n. gen., n. sp.）
    'Sinaspideretes':     'Sinaspideretes wimani',       # Speciesbox（Young & Chow 1953）
    'Shuotherium':        'Shuotherium dongi',           # taxobox type_species（Chow & Rich 1982）
    'Archaeorhynchus':    'Archaeorhynchus spathula',     # Speciesbox（Zhou & Zhang 2006）
    'Changchengornis':    'Changchengornis hengdaoziensis',  # Speciesbox（Ji et al. 1999）
    'Dalingheornis':      'Dalingheornis liweii',         # Speciesbox（Zhang et al. 2006）
    'Eoenantiornis':      'Eoenantiornis buhleri',        # Speciesbox（Hou et al. 1999）
    'Eogranivora':        'Eogranivora edentulata',       # taxobox type_species（Zheng et al. 2018）
    'Grabauornis':        'Grabauornis lingyuanensis',    # Speciesbox（Dalsätt et al. 2014）
    'Hongshanornis':      'Hongshanornis longicresta',    # Speciesbox（Zhou & Zhang 2005）
    'Jixiangornis':       'Jixiangornis orientalis',      # Speciesbox（Ji et al. 2002）
    'Junornis':           'Junornis houi',                # taxobox type_species（Liu et al. 2017）
    'Liaoningornis':      'Liaoningornis longidigitus',   # Speciesbox（Hou 1997，模式种名经 Hou 更正）
    'Longicrusavis':      'Longicrusavis houi',           # Speciesbox（O'Connor et al. 2010）
    'Longirostravis':     'Longirostravis hani',          # Speciesbox（Hou et al. 2004）
    'Shanweiniao':        'Shanweiniao cooperorum',       # Speciesbox（O'Connor et al. 2009）
    'Tianyuornis':        'Tianyuornis cheni',            # Speciesbox（Zheng et al. 2014）
    'Xinghaiornis':       'Xinghaiornis lini',            # taxobox type_species（Wang et al. 2013）
    'Zhongornis':         'Zhongornis haoae',             # Speciesbox（Gao et al. 2008）
    'Abitusavis':         'Abitusavis lii',               # Speciesbox（Wang et al. 2020）
    'Gretcheniao':        'Gretcheniao sinensis',         # Speciesbox（Chiappe et al. 2019）
    'Acristatherium':     'Acristatherium yanensis',      # taxobox type_species（Hu et al. 2010）
    'Ambolestes':         'Ambolestes zhoui',             # taxobox type_species（Bi et al. 2018）
    'Anebodon':           'Anebodon luoi',                # Speciesbox（Bi et al. 2016）
    'Chaoyangodens':      'Chaoyangodens lii',            # taxobox type_species（Hou & Meng 2014）
    'Juchilestes':        'Juchilestes liaoningensis',    # taxobox type_species（Gao et al. 2010）
    'Maotherium':         'Maotherium sinensis',          # taxobox type_species（Rougier et al. 2003）
    'Meemannodon':        'Meemannodon lujiatunensis',    # PBDB 单一记录（Li & Wang 2007）
    'Ningchengodon':      'Ningchengodon foxi',           # Speciesbox（Zhang et al. 2024）
    'Sinobaatar':         'Sinobaatar lingyuanensis',     # taxobox type_species（Hu & Wang 2002）
    'Beipiaopterus':      'Beipiaopterus chenianus',      # taxobox type_species（Lü 2003）
    'Boreopterus':        'Boreopterus cuiae',            # taxobox type_species（Lü & Ji 2005）
    'Cathayopterus':      'Cathayopterus grabaui',        # taxobox type_species（Wang & Zhou 2006）
    'Dendrorhynchoides':  'Dendrorhynchoides curvidentatus',  # Speciesbox（Ji & Ji 1998，1999 改属名）
    'Elanodactylus':      'Elanodactylus prolatus',       # Speciesbox（Andres & Ji 2008）
    'Eopteranodon':       'Eopteranodon lii',             # taxobox type_species（Lü & Zhang 2005）
    'Eosipterus':         'Eosipterus yangi',             # taxobox type_species（Ji & Ji 1997）
    'Feilongus':          'Feilongus youngi',             # taxobox type_species（Wang et al. 2005）
    'Gegepterus':         'Gegepterus changi',            # taxobox type_species（Wang et al. 2007）
    'Gladocephaloideus':  'Gladocephaloideus jingangshanensis',  # Speciesbox（Lü et al. 2012）
    'Haopterus':          'Haopterus gracilis',           # taxobox type_species（Wang & Lü 2001）
    'Moganopterus':       'Moganopterus zhuianus',        # taxobox type_species（Lü et al. 2012）
    'Ningchengopterus':   'Ningchengopterus liuae',       # taxobox type_species（Lü 2009）
    'Pterofiltrus':       'Pterofiltrus qiui',            # Speciesbox（Jiang & Wang 2011）
    'Yixianopterus':      'Yixianopterus jingangshanensis',   # taxobox type_species（Lü et al. 2006）
    'Liaoningolacerta':   'Liaoningolacerta brevirostra',  # PBDB 单一记录（Evans & Wang 2010 之后）
    'Liushusaurus':       'Liushusaurus acanthocaudata',  # taxobox type_species（Evans & Wang 2010）
    'Xianglong':          'Xianglong zhaoi',              # taxobox type（Li et al. 2007）
    'Manchurochelys':     'Manchurochelys manchoukuoensis',  # taxobox（Endo & Shikama 1942，单型）
    # Ordosemys —— 维基与 PBDB 均未标模式种，按 §2.2 留空
    'Xiaochelys':         'Xiaochelys ningchengensis',    # taxobox type_species（Zhou & Rabi 2015）
    'Alethoalaornis':     'Alethoalaornis agitornis',     # PBDB 单一记录（Li et al. 2007）
    'Bohaiornis':         'Bohaiornis guoi',              # Speciesbox（Hu et al. 2011）
    'Boluochia':          'Boluochia zhengi',             # Speciesbox（Zhou 1995）
    'Brevirostruavis':    'Brevirostruavis macrohyoideus', # Speciesbox（Li et al. 2021）
    'Chiappeavis':        'Chiappeavis magnapremaxillo',  # Speciesbox（O'Connor et al. 2016）
    'Chongmingia':        'Chongmingia zhengi',           # taxobox type_species（Wang et al. 2016）
    'Chromeornis':        'Chromeornis funkyi',           # Speciesbox（O'Connor et al. 2025）
    'Cratonavis':         'Cratonavis zhui',              # Speciesbox（Li et al. 2023）
    'Dapingfangornis':    'Dapingfangornis sentisorhinus', # Speciesbox（Li et al. 2006）
    'Eocathayornis':      'Eocathayornis walkeri',        # Speciesbox（Zhou 2002）
    'Fortunguavis':       'Fortunguavis xiaotaizicus',    # Speciesbox（Wang et al. 2014）
    'Gracilornis':        'Gracilornis jiufotangensis',   # taxobox type（Li & Hou 2011）
    'Houornis':           'Houornis caudatus',            # Speciesbox（Wang & Liu 2015）
    'Huoshanornis':       'Huoshanornis huji',            # Speciesbox（Wang et al. 2010）
    'Imparavis':          'Imparavis attenboroughi',      # Speciesbox（Wang et al. 2024）
    'Longipteryx':        'Longipteryx chaoyangensis',    # Speciesbox（Zhang et al. 2001）
    'Longusunguis':       'Longusunguis kurochkini',      # taxobox type_species（Wang et al. 2014）
    'Monoenantiornis':    'Monoenantiornis sihedangia',   # Speciesbox（Hu & O'Connor 2017）
    'Parabohaiornis':     'Parabohaiornis martini',       # taxobox type_species（Wang et al. 2014）
    'Pengornis':          'Pengornis houi',               # Speciesbox（Zhou, Clarke & Zhang 2008）
    'Piscivorenantiornis': 'Piscivorenantiornis inusitatus',  # taxobox type_species（Wang, Zhou & Sullivan 2016）
    'Pterygornis':        'Pterygornis dapingfangensis',  # Speciesbox（Wang et al. 2016）
    'Rapaxavis':          'Rapaxavis pani',               # Speciesbox（Morschhauser et al. 2009）
    'Xiangornis':         'Xiangornis shenmi',            # taxobox type_species（Hu et al. 2012）
    'Yangavis':           'Yangavis confucii',            # taxobox type_species（Wang & Zhou 2018）
    'Yuanchuavis':        'Yuanchuavis kompsosoura',      # Speciesbox（Wang et al. 2021）
    'Yuanjiawaornis':     'Yuanjiawaornis viriosus',      # taxobox type_species（Hu et al. 2015）
    'Zhouornis':          'Zhouornis hani',               # taxobox type_species（Zhang et al. 2013）
    'Chaoyangopterus':    'Chaoyangopterus zhangi',       # Speciesbox（Wang & Zhou 2003）
    'Eoazhdarcho':        'Eoazhdarcho liaoxiensis',      # Speciesbox（Lü & Ji 2005）
    'Forfexopterus':      'Forfexopterus jeholensis',     # Speciesbox（Jiang et al. 2016）
    'Guidraco':           'Guidraco venator',             # taxobox type_species（Wang et al. 2012）
    'Hongshanopterus':    'Hongshanopterus lacustris',    # Speciesbox（Wang et al. 2008）
    'Ikrandraco':         'Ikrandraco avatar',            # taxobox type_species（Wang et al. 2014）
    'Jidapterus':         'Jidapterus edentus',           # Speciesbox（Dong, Sun & Wu 2003）
    'Liaoningopterus':    'Liaoningopterus gui',          # taxobox type_species（Wang & Zhou 2003）
    'Liaoxipterus':       'Liaoxipterus brachyognathus',  # Speciesbox（Dong & Lü 2005）
    'Linlongopterus':     'Linlongopterus jennyae',       # taxobox type_species（Rodrigues et al. 2015）
    'Shenzhoupterus':     'Shenzhoupterus chaoyangensis', # taxobox type_species（Lü et al. 2008）
    'Vesperopterylus':    'Vesperopterylus lamadongensis',# taxobox type_species（Lü et al. 2017）
    'Jeholochelys':       'Jeholochelys lingyuanensis',   # taxobox（Shao et al. 2018，单型）
    'Liaochelys':         'Liaochelys jianchangensis',    # taxobox type（Zhou 2010）
    'Perochelys':         'Perochelys lamadongensis',     # taxobox type_species（Li et al. 2015）
    'Indrasaurus':        'Indrasaurus wangi',            # Speciesbox（O'Connor et al. 2019）
    'Liaoxisaurus':       'Liaoxisaurus chaoyangensis',   # taxobox type（Gao et al. 2005）
    'Lactodens':          'Lactodens sheni',              # PBDB 单一记录
    'Liaoconodon':        'Liaoconodon hui',              # taxobox type（Meng, Wang & Li 2011）
    'Juehuaornis':        'Juehuaornis zhangi',           # Speciesbox（Wang et al. 2015）
    'Chaoyangia':         'Chaoyangia beishanensis',      # Speciesbox（Hou & Zhang 1993）
    'Iteravis':           'Iteravis huchzermeyeri',       # taxobox type_species（Zhou et al. 2014）
    'Jianchangornis':     'Jianchangornis microdonta',    # Speciesbox（Zhou et al. 2009）
    'Mengciusornis':      'Mengciusornis dentatus',       # Speciesbox（Wang et al. 2019）
    'Parahongshanornis':  'Parahongshanornis chaoyangensis',  # Speciesbox（Li et al. 2011）
    'Piscivoravis':       'Piscivoravis lii',             # Speciesbox（Zhou et al. 2013）
    'Schizooura':         'Schizooura lii',               # Speciesbox（Zhou et al. 2012）
    'Shuilingornis':      'Shuilingornis angelai',        # Speciesbox（Wang et al. 2025）
    'Similiyanornis':     'Similiyanornis brevipectus',   # Speciesbox（Wang et al. 2020）
    'Songlingornis':      'Songlingornis linghensis',     # Speciesbox（Hou 1997）
    'Yixianornis':        'Yixianornis grabaui',          # Speciesbox（Zhou & Zhang 2001）
    'Gansus':             'Gansus yumenensis',            # taxobox type_species（Hou & Liu 1984）
    'Kunpengornis':       'Kunpengornis anhuimusei',      # Speciesbox（Huang et al. 2026）
    'Zhongjianornis':     'Zhongjianornis yangi',         # Speciesbox（Zhou et al. 2010）
    'Largirostrornis':    'Largirostrornis sexdentoris',  # Speciesbox（Hou 1997）
    'Longchengornis':     'Longchengornis sanyanensis',   # Speciesbox（Hou 1997）
    'Linyiornis':         'Linyiornis amoena',            # Speciesbox（Wang et al. 2016）
    'Musivavis':          'Musivavis amabilis',           # Speciesbox（Wang et al. 2022）
    'Neobohaiornis':      'Neobohaiornis lamadongensis',  # Speciesbox（Shen et al. 2024）
    'Parapengornis':      'Parapengornis eurycaudatus',   # Speciesbox（Hu et al. 2015）
    'Sinornis':           'Sinornis santensis',           # Speciesbox（Sereno & Rao 1992）
    'Shangyang':          'Shangyang graciles',           # 原文（王敏、周忠和 2019）
    'Kompsornis':         'Kompsornis longicaudus',       # Speciesbox（Wang et al. 2020）
    'Neimengornis':       'Neimengornis rectusmim',       # Speciesbox（Wang et al. 2021）
    'Adasaurus':          'Adasaurus mongoliensis',       # taxobox type_species（Barsbold 1983）
    'Anserimimus':        'Anserimimus planinychus',      # Speciesbox（Barsbold 1988）
    'Avimimus':           'Avimimus portentosus',         # taxobox type_species（Kurzanov 1981）
    'Bagaraatan':         'Bagaraatan ostromi',           # taxobox type_species（Osmólska 1996）
    'Borogovia':          'Borogovia gracilicrus',        # taxobox type_species（Osmólska 1987）
    'Elmisaurus':         'Elmisaurus rarus',             # Speciesbox（Osmólska 1981）
    'Gobiraptor':         'Gobiraptor minutus',           # Speciesbox（Lee et al. 2019）
    'Nemegtomaia':        'Nemegtomaia barsboldi',        # taxobox type_species（Lü et al. 2004）
    'Nemegtonykus':       'Nemegtonykus citus',           # taxobox type_species（Lee et al. 2019）
    'Oksoko':             'Oksoko avarsan',               # taxobox type_species（Funston et al. 2020）
    'Rinchenia':          'Rinchenia mongoliensis',       # taxobox type_species（Barsbold 1997）
    'Saurornithoides':    'Saurornithoides mongoliensis', # Speciesbox（Osborn 1924）
    'Tochisaurus':        'Tochisaurus nemegtensis',      # Speciesbox（Kurzanov & Osmólska 1991）
    'Zanabazar':          'Zanabazar junior',             # Speciesbox（Norell et al. 2009；原名 Saurornithoides junior）
    'Barsboldia':         'Barsboldia sicinskii',         # taxobox type_species（Maryańska & Osmólska 1981）
    'Homalocephale':      'Homalocephale calathocercos',  # Speciesbox（Maryańska & Osmólska 1974）
    'Prenocephale':       'Prenocephale prenes',          # taxobox type species（Maryańska & Osmólska 1974）
    # Gravemys / Kuhnemys / Mongolemys / Mongolochelys / Nemegtemys / Buginbaatar
    #   —— 维基全无条目，按 §2.2 留空（Nemegtemys 有 zh 标签但 Wikidata 无 sitelink，同留空）
    'Altanulia':          'Altanulia alifanovi',          # taxobox type_species（Gubin 1993）
    'Gobipteryx':         'Gobipteryx minuta',            # Speciesbox（Elżanowski 1974）
    'Gurilynia':          'Gurilynia nessovi',            # Speciesbox（Kurochkin 1999）
    'Teviornis':          'Teviornis gobiensis',          # Speciesbox（Kurochkin et al. 2002）
    'Brodavis':           'Brodavis americanus',          # taxobox type_species（Martin et al. 2012）
    'Aepyornithomimus':   'Aepyornithomimus tugrikinensis',  # taxobox type_species（Chinzorig et al. 2017）
    'Almas':              'Almas ukhaa',                  # taxobox type_species（Pei et al. 2017）
    'Archaeornithoides':  'Archaeornithoides deinosauriscus',  # taxobox type_species（Elzanowski & Wellnhofer 1992）
    'Gobivenator':        'Gobivenator mongoliensis',     # taxobox type_species（Tsuihiji et al. 2014）
    'Halszkaraptor':      'Halszkaraptor escuilliei',     # taxobox type_species（Cau et al. 2017）
    'Khaan':              'Khaan mckennai',               # Speciesbox（Clark et al. 2001）
    'Mahakala':           'Mahakala omnogovae',           # taxobox type_species（Turner et al. 2007）
    'Shri':               'Shri devi',                    # taxobox type_species（Turner et al. 2021）
    'Tsaagan':            'Tsaagan mangas',               # Speciesbox（Norell et al. 2006）
    'Haya':               'Haya griva',                   # Speciesbox（Makovicky et al. 2011）
    'Udanoceratops':      'Udanoceratops tschizhovi',     # Speciesbox（Kurzanov 1992）
    'Eopinacosaurus':     'Eopinacosaurus mephistocephalus',  # taxobox type_species（Penkalski 2026；原名 Pinacosaurus mephistocephalus）
    'Artzosuchus':        'Artzosuchus brachicephalus',   # taxobox type_species（Efimov 1983）
    'Gobiosuchus':        'Gobiosuchus kielanae',         # Speciesbox（Osmólska 1972）
    'Shamosuchus':        'Shamosuchus djadochtaensis',   # taxobox type_species（Mook 1924）
    'Zaraasuchus':        'Zaraasuchus shepardi',         # taxobox type_species（Pol & Norell 2004）
    'Zosuchus':           'Zosuchus davidsonae',          # Speciesbox（Pol & Norell 2004；原名 Z. davidsoni）
    # Hanbogdemys / Zangerlia / Gobiates —— 维基无条目，按 §2.2 留空
    'Apsaravis':          'Apsaravis ukhaana',            # Speciesbox（Norell & Clarke 2001）
    'Elsornis':           'Elsornis keni',                # Speciesbox（Chiappe et al. 2007）
    # Achillobator —— 与 Achillesaurus 的中文名冲突只影响中文名，双名仍有效
    'Achillobator':       'Achillobator giganticus',      # taxobox type_species（Perle et al. 1999）
    'Amtocephale':        'Amtocephale gobiensis',        # taxobox type_species（Watabe et al. 2011）
    # Bayshinoryctes —— 维基无条目，PBDB 只记 B. shuvalovi，按 §2.2 留空
    'Duonychus':          'Duonychus tsogtbaatari',       # Speciesbox（Kobayashi et al. 2025）
    'Enigmosaurus':       'Enigmosaurus mongoliensis',    # taxobox type_species（Barsbold 1983）
    'Erketu':             'Erketu ellisoni',              # taxobox type_species（Ksepka & Norell 2006）
    'Erlikosaurus':       'Erlikosaurus andrewsi',        # taxobox type_species（Barsbold & Perle 1980）
    'Garudimimus':        'Garudimimus brevipes',         # taxobox type_species（Barsbold 1981）
    # Gobiapalone / Kharakhutulia / Kizylkumemys / Lindholmemys / Paragravemys
    #   —— 维基全无条目，按 §2.2 留空
    'Gobihadros':         'Gobihadros mongoliensis',      # taxobox type_species（Tsogtbaatar et al. 2019）
    'Graciliceratops':    'Graciliceratops mongoliensis', # taxobox type_species（Sereno 2000）
    'Khankhuuluu':        'Khankhuuluu mongoliensis',     # Speciesbox（Voris et al. 2025）
    'Paralligator':       'Paralligator gradilifrons',    # taxobox type_species（Konzhukova 1954）
    'Segnosaurus':        'Segnosaurus galbinensis',      # Speciesbox（Perle 1979）
    'Talarurus':          'Talarurus plicatospineus',     # taxobox type_species（Maleev 1952）
    # Tsagandelta —— 维基无中文名，双名有
    'Tsagandelta':        'Tsagandelta dashzevegi',       # Speciesbox（Rougier et al. 2015）
    'Tsagantegia':        'Tsagantegia longicranialis',   # taxobox type_species（Tumanova 1993）
    # ── 蒙古第四辑：扎多赫塔组微体动物群（只有维基有 taxobox 的才写）──────
    'Kol':                'Kol ghuva',                    # Speciesbox（Turner, Nesbitt & Norell 2009）
    'Estesia':            'Estesia mongoliensis',         # Speciesbox（Norell, McKenna & Novacek 1992）
    'Cherminotus':        'Cherminotus longifrons',       # Speciesbox（Borsuk-Białynicka 1984）
    'Telmasaurus':        'Telmasaurus grangeri',         # Speciesbox（Gilmore 1943）
    'Saichangurvel':      'Saichangurvel davidsoni',      # taxobox type_species（Conrad & Norell 2007）
    'Mimeosaurus':        'Mimeosaurus crassus',          # taxobox type_species（Gilmore 1943）
    'Priscagama':         'Priscagama gobiensis',         # taxobox type_species（Borsuk-Białynicka & Moody 1984）
    'Gobiderma':          'Gobiderma pulchrum',           # taxobox type_species（Borsuk-Białynicka 1984）
    'Isodontosaurus':     'Isodontosaurus gracilis',      # taxobox type_species（Gilmore 1943）
    'Carusia':            'Carusia intermedia',           # taxobox 记原始组合 Carolina intermedia，按现行组合改写
    'Myrmecodaptria':     'Myrmecodaptria microphagosa',  # taxobox type_species（Gao & Norell 2000）
    'Pleurodontagama':    'Pleurodontagama aenigmatodes',   # taxobox type_species（Borsuk-Białynicka & Moody 1984）
    'Slavoia':            'Slavoia darevskii',            # taxobox type_species（Sulimski 1984）
    'Aiolosaurus':        'Aiolosaurus oriens',           # Speciesbox（Gao & Norell 2000）
    'Gobekko':            'Gobekko cretacicus',           # taxobox type_species（Borsuk-Białynicka 1990）
    'Ovoo':               'Ovoo gurvel',                  # Speciesbox（Norell, Gao & Conrad 2008）
    # Gilmoreteius / Adamisaurus / Flaviagama / Zapsosaurus / Eoxanta / Bainguis /
    # Conicodontosaurus / Ctenomastax / Tchingisaurus / Temujinia / Gobinatus /
    # Shinisauroides / Xihaina / Parmeosaurus / Globaura / Gurvansaurus
    #   —— 维基无独立条目，按 §2.2 留空
    'Kamptobaatar':       'Kamptobaatar kuczynskii',      # Speciesbox（Kielan-Jaworowska 1970）
    'Chulsanbaatar':      'Chulsanbaatar vulgaris',       # Speciesbox（Kielan-Jaworowska 1974）
    'Djadochtatherium':   'Djadochtatherium matthewi',    # 页面 subdivision 仅 D. matthewi（Simpson 1925）
    'Sloanbaatar':        'Sloanbaatar mirabilis',        # Speciesbox 记 mirabillis（拼写笔误），按原文回改
    'Tombaatar':          'Tombaatar sabuli',             # Speciesbox（Rougier et al. 1997）
    'Compsognathus':      'Compsognathus longipes',      # taxobox type_species（Wagner 1859）
    'Nanuqsaurus':        'Nanuqsaurus hoglundi',        # taxobox type_species（Fiorillo & Tykoski 2014）
    'Alaskacephale':      'Alaskacephale gangloffi',     # Speciesbox（Sullivan 2006）
    'Unnuakomys':         'Unnuakomys hutchisoni',       # taxobox type_species（Eberle et al. 2019）
    'Catopsbaatar':       'Catopsbaatar catopsaloides',  # Speciesbox（Kielan-Jaworowska 1994）
    # ── 蒙古第五辑：巴伦戈约特组（只有维基有 taxobox 的才写）────────────
    'Breviceratops':      'Breviceratops kozlowskii',    # taxobox type_species（Kurzanov 1990）
    'Ceratonykus':        'Ceratonykus oculatus',         # Speciesbox（Alifanov & Barsbold 2009）
    'Harenadraco':        'Harenadraco prima',            # Speciesbox（Lee et al. 2024）
    'Hollanda':           'Hollanda luceria',             # Speciesbox（Bell et al. 2010）
    'Hulsanpes':          'Hulsanpes perlei',             # taxobox type_species（Osmólska 1982）
    'Igua':               'Igua minuta',                  # taxobox type_species（Borsuk-Białynicka & Alifanov 1991）
    'Jaculinykus':        'Jaculinykus yaruui',           # Speciesbox（Kubo et al. 2023）
    'Khulsanurus':        'Khulsanurus magnificus',       # taxobox type_species（Averianov & Lopatin 2022）
    'Kuru':               'Kuru kulla',                   # taxobox type_species（Napoli et al. 2021）
    'Natovenator':        'Natovenator polydontus',       # Speciesbox（Lee et al. 2022）
    'Ondogurvel':         'Ondogurvel alifanovi',         # Speciesbox（Averianov & Lopatin 2022）
    'Parvicursor':        'Parvicursor remotus',          # Speciesbox（Karhu & Rautian 1996）
    'Polrussia':          'Polrussia mongoliensis',       # taxobox type_species（Borsuk-Białynicka & Alifanov 1991）
    'Proplatynotia':      'Proplatynotia longirostrata',  # 页面 subdivision 标 (type)
    'Quaesitosaurus':     'Quaesitosaurus orientalis',    # Speciesbox（Kurzanov & Bannikov 1983）
    'Saichania':          'Saichania chulsanensis',       # Speciesbox（Maryańska 1977）
    'Tylocephale':        'Tylocephale gilmorei',         # Speciesbox（Maryańska & Osmólska 1974）
    'Gobipipus':          'Gobipipus reshetovi',          # taxobox type_species（Kurochkin et al. 2013）
    'Nessovbaatar':       'Nessovbaatar multicostatus',   # 页面 subdivision 仅此一种（Kielan-Jaworowska & Hurum 1997）
    'Desertiguana':       'Desertiguana gobiensis',       # taxobox type_species（Alifanov 2013）
    # Altanteius / Aprisaurus / Barungoia / Campedosaurus / Chamaeleognathus /
    # Cherminsaurus / Cretagama / Cyclurasia / Darchansaurus / Erdenetesaurus /
    # Gladidenagama / Gobileon / Mongolochamops / Morunasius / Parameiva /
    # Paravaranus / Prodenteia / Pyramicephalosaurus / Saniwides / Tuberocephalosaurus /
    # Zofialestes —— 维基无独立条目，按 §2.2 留空
    'Bulganbaatar':       'Bulganbaatar nemegtbaataroides',  # 页面 subdivision 仅此一种
    'Kennalestes':        'Kennalestes gobiensis',        # taxobox type_species（Kielan-Jaworowska 1968）
    'Deltatheroides':     'Deltatheroides cretacicus',    # 页面 subdivision 仅此一种（Gregory & Simpson 1926）
    'Asiatherium':        'Asiatherium reshetovi',        # Speciesbox（Trofimov & Szalay 1994）
    'Maelestes':          'Maelestes gobiensis',          # Speciesbox（Wible et al. 2007）
    'Hyotheridium':       'Hyotheridium dobsoni',         # Speciesbox（Gregory & Simpson 1926）
    # Barunlestes / Mangasbaatar —— 维基无条目，按 §2.2 留空
    # Bashuchelys / Sichuanchelys —— 维基无条目或无 zh 标签，且未核到模式种，按 §2.2 留空
    # Kababisha —— 两个种且未标模式种，按 §2.2 留空
    # Staffia / Tendagurodon / Tendagurutherium —— 维基无独立条目，按 §2.2 留空
    # Francemys / Taquetochelys / Teneremys —— 维基无独立条目，按 §2.2 留空

    # ── 摩洛哥克萨尔梅特利利（145–141）──────────────────────────
    # 全是 1991–2020 年才命名的微体属，几乎没有维基条目。下面都是**单型属**：
    # 属内只有一个种，种名即模式种——这不依赖维基，是命名本身的定义。
    'Afriquiamus':        'Afriquiamus richardfoxi',      # 单型（Lasseron et al. 2020）
    'Atlasodon':          'Atlasodon monbaroni',          # 单型（Lasseron et al. 2020）
    'Denisodon':          'Denisodon moroccensis',        # 单型
    'Donodon':            'Donodon prescriptoris',        # 单型（Sigogneau-Russell 1991）
    'Hahnodon':           'Hahnodon taqueti',             # 单型（Sigogneau-Russell 1991）
    'Ichthyoconodon':     'Ichthyoconodon jaworowskorum', # 单型
    'Microderson':        'Microderson laaroussii',       # 单型（Lasseron et al. 2020）
    'Minimus':            'Minimus richardfoxi',          # 单型（Lasseron et al. 2020）
    'Tribotherium':       'Tribotherium africanum',       # 单型（Sigogneau-Russell 1991）
    'Anoualerpeton':      'Anoualerpeton priscus',        # 两个种，priscus 为先命名者
    'Aygroua':            'Aygroua anoualensis',          # 单型
    'Rubricacaecilia':    'Rubricacaecilia monbaroni',    # 单型
    'Tarratosaurus':      'Tarratosaurus anoualensis',    # 单型（Broschinski & Sigogneau-Russell 1996）
    'Tingitana':          'Tingitana anoualae',           # 单型（Evans & Sigogneau-Russell 1997）
    # Hypomylos（phelizoni / micros）、Dyskritodon（amazighi / indicus）、
    # Peramus（4 种）、Thereuodon（dahmani / taraktes）为多型属，模式种虽可考
    # 但未核到官方 speciesbox，按 §2.2 留空 —— 后端退回属名。

    # ── 美国兰斯组补遗（72–66）──────────────────────────────────
    'Altacreodus':        'Altacreodus magnus',           # 原 Cimolestes magnus 改归，单型
    'Neoplagiaulax':      'Neoplagiaulax eumerus',        # 属的模式种（Cope 1882）
    'Paressonodon':       'Paressonodon nelsoni',         # 单型（Wilson et al. 2010）
    'Osteopygis':         'Osteopygis emarginatus',       # 属的模式种（Cope 1868）
    'Plastomenus':        'Plastomenus thomasii',         # 属的模式种（Cope 1873）
    'Eopelobates':        'Eopelobates anthracinus',      # 属的模式种（Parker 1929）
    'Palaeobatrachus':    'Palaeobatrachus diluvianus',   # 属的模式种（Goldfuss 1831）
    'Cemeterius':         'Cemeterius monstrosus',        # 单型（Longrich et al. 2012）
    'Colpodontosaurus':   'Colpodontosaurus cuspidatus',  # 属的模式种（Estes 1964）
    'Estescincosaurus':   'Estescincosaurus cooki',       # 单型（Longrich et al. 2012）
    'Exostinus':          'Exostinus serratus',           # 属的模式种（Cope 1873）
    'Haptosphenus':       'Haptosphenus placodon',        # 单型（Estes 1965）
    'Lamiasaurus':        'Lamiasaurus ferox',            # 单型（Longrich et al. 2012）
    'Litakis':            'Litakis gilmorei',             # 单型（Estes 1964）
    'Lonchisaurus':       'Lonchisaurus trichurus',       # 单型（Longrich et al. 2012）
    'Pariguana':          'Pariguana lancensis',          # 单型（Longrich et al. 2012）
    'Doratodon':          'Doratodon carcharidens',       # 属的模式种（Bunzel 1871）
    'Graculavus':         'Graculavus velox',             # 属的模式种（Marsh 1872）
    'Lonchodytes':        'Lonchodytes estesi',           # 单型（Brodkorb 1963）
    'Potamornis':         'Potamornis skutchi',           # 单型（Elzanowski et al. 2001）
    'Dryptosaurus':       'Dryptosaurus aquilunguis',     # 单型（Cope 1866，原名 Laelaps）
    'Nodosaurus':         'Nodosaurus textilis',          # 单型（Marsh 1889）
    # Camptomus / Hatcheritherium / Cedrobaena / Emarginachelys / Parikimys /
    # Telacodon / Piceoerpeton / Paradiscoglossus —— 维基无独立条目或未核到
    # 官方 speciesbox，按 §2.2 留空。

    # ── 加拿大斯科拉德组补遗（72–66）────────────────────────────
    'Albertosuchus':      'Albertosuchus knudsenii',      # 单型（Wu 与 Brinkman 与 Fox 2007）
    'Alostera':           'Alostera saskatchewanensis',   # 单型（Fox 1990 年代）
    'Ambilestes':         'Ambilestes cerberoides',       # 单型
    'Protochelydra':      'Protochelydra zangerli',       # 单型（Joyce 2008）
    'Schowalteria':       'Schowalteria clemensi',        # 单型（Fox & Naylor 2003）
    'Scollardius':        'Scollardius propalaeoryctes',  # 单型
    'Stypodontosaurus':   'Stypodontosaurus melletes',    # 单型

    # ── 美国地狱溪组补遗（72–66）──────────────────────────────
    'Anzu':                'Anzu wyliei',   # 单型（Lamanna et al. 2014）
    'Albertonykus':        'Albertonykus borealis',   # 单型（Longrich & Currie 2008）
    'Trierarchuncus':      'Trierarchuncus prairiensis',   # 单型（Funston et al. 2020）
    'Eoneophron':          'Eoneophron infernalis',   # 单型（Atkins-Weltman et al. 2024）
    'Platytholus':         'Platytholus clemensi',   # 单型（McDonald et al. 2023）
    'Avisaurus':           'Avisaurus archibaldi',   # 单型（Brett-Surman & Paul 1985）
    'Wakinyantanka':       'Wakinyantanka styxi',   # 单型（McKean et al. 2025）
    'Infernodrakon':       'Infernodrakon hastacollis',   # 单型（Longrich et al. 2025）
    'Protocaiman':         'Protocaiman peligrensis',   # 单型（Fernández Dumont et al. 2021）
    'Gamerabaena':         'Gamerabaena sonsalla',   # 单型（Lyson & Joyce 2010）
    'Palatobaena':         'Palatobaena bairdi',   # 属的模式种（Gaffney 1972）
    'Saxochelys':          'Saxochelys gilberti',   # 单型（Lyson et al. 2019）
    'Tullochelys':         'Tullochelys montana',   # 单型（Jasinski et al. 2022）
    'Paranecturus':        'Paranecturus garbanii',   # 单型
    'Proamphiuma':         'Proamphiuma cretacea',   # 属的模式种
    'Cerberophis':         'Cerberophis robustus',   # 单型（Longrich et al. 2012）
    'Baioconodon':         'Baioconodon denverensis',   # 属的模式种
    'Mimatuta':            'Mimatuta makpialutae',   # 属的模式种
    'Oxyprimus':           'Oxyprimus erikseni',   # 属的模式种
    'Paleoungulatum':      'Paleoungulatum hooleyi',   # 单型
    'Procerberus':         'Procerberus andesiticus',   # 属的模式种
    'Stygimys':            'Stygimys camptorhiza',   # 属的模式种
    'Valenopsalis':        'Valenopsalis joyneri',   # 单型（Williamson et al. 2016）
    'Rukwatitan':         'Rukwatitan bisepultus',        # 单型（Gorscak et al. 2014）
    'Rukwasuchus':        'Rukwasuchus yajabalijekundu',  # 单型（Sertich 与 O'Connor 2014）
    'Shingopana':         'Shingopana songwensis',        # 单型（Gorscak et al. 2017）
    'Galulatherium':      'Galulatherium jenkinsi',       # 单型（O'Connor et al. 2019）
    'Uriash':              'Uriash kadici',   # 单型（Díez Díaz et al. 2025）
    'Ardetosaurus':        'Ardetosaurus viator',   # 单型（van der Linden et al. 2024）
    'Athenar':             'Athenar bermani',   # 单型（Whitlock et al. 2025）
    'Sidersaura':          'Sidersaura marae',   # 单型（Lerzo et al. 2024）
    'Comptonatus':         'Comptonatus chasei',   # 单型（Lockwood et al. 2024）
    'Hesperonyx':          'Hesperonyx martinhotomasorum',   # 单型（Rotatori et al. 2024）
    'Vectidromeus':        'Vectidromeus insularis',   # 单型（Longrich et al. 2024）
    'Anteavis':            'Anteavis crurilongus',   # 单型（Martínez et al. 2025）
    'Ophiussasuchus':      'Ophiussasuchus paimogonectes',   # 单型（López-Rojas et al. 2024）
    'Kuttysuchus':         'Kuttysuchus minori',   # 单型（Haldar 等 2025）
    'Parvosuchus':         'Parvosuchus aurelioi',   # 单型（Müller 2024）
    'Schultzsuchus':       'Schultzsuchus loricatus',   # 原 Prestosuchus loricatus（von Huene 1938）
    'Tainrakuasuchus':     'Tainrakuasuchus bellator',   # 单型（Müller et al. 2025）
    'Thikarisuchus':       'Thikarisuchus xenodentes',   # 单型（Allen et al. 2025）
    'Thilastikosuchus':    'Thilastikosuchus scutorectangularis',   # 单型（Carvalho et al. 2025）
    'Megalosaurus':        'Megalosaurus bucklandii',   # Buckland 1824，第一个被命名的恐龙
    'Becklespinax':        'Becklespinax altispinax',   # 单型
    'Ornithodesmus':       'Ornithodesmus cluniculus',   # 单型，现归驰龙科
    'Barilium':            'Barilium dawsoni',   # 原 Iguanodon dawsoni
    'Hypselospinus':       'Hypselospinus fittoni',   # 原 Iguanodon fittoni
    'Valdosaurus':         'Valdosaurus canaliculatus',   # 单型
    'Hylaeosaurus':        'Hylaeosaurus armatus',   # 单型，Owen 1842
    'Pelorosaurus':        'Pelorosaurus conybeari',   # 属的模式种
    'Haestasaurus':        'Haestasaurus becklesii',   # 单型，原 Pelorosaurus becklesii
    'Lonchodraco':         'Lonchodraco giganteus',   # 原 Ornithocheirus giganteus
    'Hulkepholis':         'Hulkepholis willetti',   # 属的模式种
    'Brodiechelys':        'Brodiechelys brodiei',   # 单型
    'Helochelydra':        'Helochelydra nopcsai',   # 属的模式种
    'Hylaeochelys':        'Hylaeochelys belli',   # 单型
    'Pleurosternon':       'Pleurosternon bullockii',   # 属的模式种
    'Tretosternon':        'Tretosternon punctatum',   # 单型
    'Dorsetisaurus':       'Dorsetisaurus purbeckensis',   # 单型
    'Aegialodon':          'Aegialodon dawsoni',   # 单型
    'Laolestes':           'Laolestes eminens',   # 属的模式种
    'Loxaulax':            'Loxaulax valdensis',   # 单型
    'Spalacotherium':      'Spalacotherium tricuspidens',   # 属的模式种
    'Albionbaatar':        'Albionbaatar denisae',   # 单型/模式种
    'Apricosiren':         'Apricosiren ensomi',   # 单型/模式种
    'Chunnelodon':         'Chunnelodon alopekodes',   # 单型/模式种
    'Dorsetodon':          'Dorsetodon haysomi',   # 单型/模式种
    'Durlstodon':          'Durlstodon ensomi',   # 单型/模式种
    'Durlstotherium':      'Durlstotherium newmani',   # 单型/模式种
    'Durotrigia':          'Durotrigia triconidens',   # 单型/模式种
    'Echinodon':           'Echinodon becklesii',   # 单型/模式种
    'Gerhardodon':         'Gerhardodon purbeckensis',   # 单型/模式种
    'Kouriogenys':         'Kouriogenys minor',   # 单型/模式种
    'Magnimus':            'Magnimus ensomi',   # 单型/模式种
    'Novaculadon':         'Novaculadon mirabilis',   # 单型/模式种
    'Nuthetes':            'Nuthetes destructor',   # 单型/模式种
    'Opisthias':           'Opisthias rarus',   # 单型/模式种
    'Owenodon':            'Owenodon hoggii',   # 单型/模式种
    'Parasaurillus':       'Parasaurillus pseudobtusus',   # 单型/模式种
    'Parviraptor':         'Parviraptor estesi',   # 单型/模式种
    'Peramuroides':        'Peramuroides tenuiscus',   # 单型/模式种
    'Phascolestes':        'Phascolestes mustelula',   # 单型/模式种
    'Plagiaulax':          'Plagiaulax becklesii',   # 单型/模式种
    'Pseudosaurillus':     'Pseudosaurillus becklesi',   # 单型/模式种
    'Purbicella':          'Purbicella ragei',   # 单型/模式种
    'Sunnybatrachus':      'Sunnybatrachus purbeckensis',   # 单型/模式种
    'Sunnyodon':           'Sunnyodon notleyi',   # 单型/模式种
    'Taupezia':            'Taupezia landeri',   # 单型/模式种
    'Tongemys':            'Tongemys enigmatica',   # 单型/模式种
    'Tribactonodon':       'Tribactonodon bonfieldi',   # 单型/模式种
    'Triconodon':          'Triconodon mordax',   # 单型/模式种
    'Turiasaurus':        'Turiasaurus riodevensis',   # 单型（Royo-Torres et al. 2006）
    'Azendohsaurus':      'Azendohsaurus laaroussii',   # 单型（Dutuit 1972）
    'Arganasuchus':       'Arganasuchus dutuiti',      # 单型（Jalil 1999）
    'Diodorus':           'Diodorus scytobrachion',    # 单型（Kammerer et al. 2012）
    'Moghreberia':        'Moghreberia nmachouensis',  # 单型
    'Parasuchus':         'Parasuchus hislopi',        # 属的模式种（Lydekker 1885）
    'Almasaurus':         'Almasaurus habbazi',        # 单型（Dutuit 1972）
    'Dutuitosaurus':      'Dutuitosaurus ouazzoui',    # 单型（Dutuit 1976）
    'Atlasaurus':         'Atlasaurus imelakei',      # 单型（Monbaron et al. 1999）
    'Adratiklit':         'Adratiklit boulahfa',      # 单型（Maidment et al. 2019）
    'Spicomellus':        'Spicomellus afer',         # 单型（Maidment et al. 2021）
    'Thyreosaurus':       'Thyreosaurus atlasicus',   # 单型（Maidment et al. 2024）
    'Siderops':           'Siderops kehli',           # 单型（Warren & Hutchinson 1983）
    'Losillasaurus':      'Losillasaurus giganteus',   # 单型（Casanovas et al. 2001）
    'Galvesaurus':        'Galvesaurus herreroi',      # 单型
    'Aragosaurus':        'Aragosaurus ischiaticus',   # 单型（Sanz et al. 1987）
    'Oblitosaurus':       'Oblitosaurus bunnueli',     # 单型（Sánchez-Fenollosa et al. 2023）
    'Annemys':          'Annemys latiens',
    'Dsungarodon':      'Dsungarodon zuoi',
    'Junggarsuchus':    'Junggarsuchus sloani',
    'Klamelia':         'Klamelia zhaopengi',
    'Kryptodrakon':     'Kryptodrakon progenitor',
    'Sericipterus':     'Sericipterus wucaiwanensis',
    'Yuanotherium':     'Yuanotherium minor',
    'Saltopus':         'Saltopus elginensis',
    'Scleromochlus':    'Scleromochlus taylori',
    'Erpetosuchus':     'Erpetosuchus granti',
    'Leptopleuron':     'Leptopleuron lacertinum',
    'Brachyrhinodon':   'Brachyrhinodon taylori',
    'Yubaatar':         'Yubaatar zhongyuanensis',
    'Erythrobaatar':    'Erythrobaatar ganensis',
    'Eurycephalosuchus':'Eurycephalosuchus gannanensis',
    'Yechilacerta':     'Yechilacerta yingliangia',
    'Gansubatrachus':   'Gansubatrachus qilianensis',
    'Dzharatitanis':    'Dzharatitanis kingi',
    'Ulughbegsaurus':   'Ulughbegsaurus uzbekistanensis',
    'Dzharaonyx':       'Dzharaonyx eski',
    'Tuebingosaurus':   'Tuebingosaurus maierfritzorum',
    'Transylvanosaurus':'Transylvanosaurus platycephalus',
    'Coahuilasaurus':   'Coahuilasaurus lipani',
    'Tlatolophus':      'Tlatolophus galorum',
    'Latirhinus':       'Latirhinus uitstlani',
    'Velafrons':        'Velafrons coahuilensis',
    'Paraxenisaurus':   'Paraxenisaurus normalensis',
    'Mexidracon':       'Mexidracon longimanus',
    'Menefeeceratops':  'Menefeeceratops sealeyi',
    'Ornatops':         'Ornatops incantatus',
    'Dynamoterror':     'Dynamoterror dynastes',
    'Invictarx':        'Invictarx zephyros',
    'Tamarro':          'Tamarro insperatus',
    'Calvarius':        'Calvarius rapidus',
    'Pararhabdodon':    'Pararhabdodon isonensis',
    'Hypnovenator':     'Hypnovenator matsubaraetoheorum',
    'Sasayamagnomus':   'Sasayamagnomus saegusai',
    'Tambatitanis':     'Tambatitanis amicitiae',
    'Sasayamamylos':    'Sasayamamylos kawaii',
    'Mbiresaurus':      'Mbiresaurus raathi',
    'Musankwa':         'Musankwa sanyatiensis',
    'Protathlitis':     'Protathlitis cinctorrensis',
    'Garumbatitan':     'Garumbatitan morellensis',
    'Morelladon':       'Morelladon beltrani',
    'Vallibonavenatrix':'Vallibonavenatrix cani',
    'Eodortoka':        'Eodortoka morellana',
    'Fylax':                'Fylax thyrakolasus',
    'Rhabdodon':            'Rhabdodon priscus',
    'Portellsaurus':        'Portellsaurus sosbaynati',
    'Qunkasaura':           'Qunkasaura pintiquiniestra',
    'Ampelosaurus':         'Ampelosaurus atacis',
    'Lirainosaurus':        'Lirainosaurus astibiae',
    'Lohuecotitan':         'Lohuecotitan pandafilandi',
    'Foxemys':              'Foxemys mechinorum',
    'Iberoccitanemys':      'Iberoccitanemys convenarum',
    'Musturzabalsuchus':    'Musturzabalsuchus buffetauti',
    'Abditosaurus':         'Abditosaurus kuehnei',
    'Hainina':              'Hainina godfriauxi',
    'Riojavenatrix':        'Riojavenatrix lacustris',
    'Fukuisaurus':          'Fukuisaurus tetoriensis',
    'Fukuititan':           'Fukuititan nipponensis',
    'Fukuipteryx':          'Fukuipteryx prima',
    'Symmetrolestes':       'Symmetrolestes parvus',
    'Tyrannomimus':         'Tyrannomimus fukuiensis',
    'Yamatosaurus':         'Yamatosaurus izanagii',
    'Paralitherizinosaurus':'Paralitherizinosaurus japonicus',
    'Mesodermochelys':      'Mesodermochelys undulatus',
    'Megacauda':             'Megacauda sungei',
    'Yuezhuornis':           'Yuezhuornis yangyuanensis',
    'Rewasaurus':            'Rewasaurus minori',
    'Simonettoia':           'Simonettoia tilaventina',
    'Doolysaurus':           'Doolysaurus huhmini',
    'Foskeia':               'Foskeia pelendonum',
    'Changchunerpeton':      'Changchunerpeton nonganensis',
    'Hintighernia':          'Hintighernia edingerae',
    'Ornithostoma':          'Ornithostoma sedgwicki',
    'Ajkaceratops':          'Ajkaceratops kozmai',
    'Hungarobatrachus':      'Hungarobatrachus szukacsi',
    'Mochlodon':             'Mochlodon suessi',
    'Caenagnathasia':       'Caenagnathasia martinsoni',
    'Augustynolophus':     'Augustynolophus morrisi',
    'Canardia':            'Canardia garonnensis',
    'Normanniasaurus':     'Normanniasaurus genceyi',
    'Tastavinsaurus':      'Tastavinsaurus sanzi',
    'Boreonykus':          'Boreonykus certekorum',
    'Huehuecanauhtlus':    'Huehuecanauhtlus tiquichensis',
    'Crittendenceratops':  'Crittendenceratops krzyzanowskii',
    'Sarcosaurus':         'Sarcosaurus woodi',
    'Balaur':              'Balaur bondoc',
    'Paludititan':         'Paludititan nalatzensis',
    'Lusovenator':         'Lusovenator santosi',
    'Niobrarasaurus':      'Niobrarasaurus coleii',
    'Lophorhothon':        'Lophorhothon atopus',
    'Eotrachodon':         'Eotrachodon orientalis',
    'Texasetes':           'Texasetes pleurohalio',
    'Koreanosaurus':       'Koreanosaurus boseongensis',
    'Kerberosaurus':       'Kerberosaurus manakini',
    'Magnapaulia':         'Magnapaulia laticaudus',
    'Yamaceratops':        'Yamaceratops dorngobiensis',
    'Albinykus':           'Albinykus baatar',
    'Kulindadromeus':      'Kulindadromeus zabaikalicus',
    'Thanatotheristes':    'Thanatotheristes degrootorum',
    'Colepiocephale':      'Colepiocephale lambei',
    'Xenoceratops':        'Xenoceratops foremostensis',
    'Malawisaurus':        'Malawisaurus dixeyi',
    'Karongasaurus':       'Karongasaurus gittelmani',
    'Malawisuchus':        'Malawisuchus mwakasyungutiensis',
    'Eustreptospondylus':  'Eustreptospondylus oxoniensis',
    'Metriacanthosaurus':  'Metriacanthosaurus parkeri',
    'Loricatosaurus':      'Loricatosaurus priscus',
    'Sarcolestes':         'Sarcolestes leedsi',
    'Cetiosauriscus':      'Cetiosauriscus stewarti',
    'Nothronychus':        'Nothronychus mckinleyi',
    'Zuniceratops':        'Zuniceratops christopheri',
    'Suskityrannus':       'Suskityrannus hazelae',
    'Jeyawati':            'Jeyawati rugoculus',
    'Edowa':               'Edowa zuniensis',
    'Asiaceratops':        'Asiaceratops salsopaludalis',
    'Itemirus':            'Itemirus medullaris',
    'Turanoceratops':      'Turanoceratops tardabilis',
    'Hungarosaurus':       'Hungarosaurus tormai',
    'Dracovenator':        'Dracovenator regenti',
    'Ignavusaurus':        'Ignavusaurus rachelis',
    'Archaeodontosaurus':  'Archaeodontosaurus descouensi',
    'Narindasaurus':       'Narindasaurus thevenini',    # 单型（Royo-Torres et al. 2020）
    'Ambondro':            'Ambondro mahabo',            # 单型（Flynn et al. 1999）
    'Razanandrongobe':     'Razanandrongobe sakalavae',  # 单型（Maganuco et al. 2006）
    'Dahalokely':          'Dahalokely tokana',          # 单型（Farke & Sertich 2013）
    'Demandasaurus':       'Demandasaurus darwini',
    'Delapparentia':       'Delapparentia turolensis',
    'Choyrodon':           'Choyrodon barsboldi',
    'Kileskus':            'Kileskus aristotocus',
    'Amphicoelias':        'Amphicoelias altus',
    'Suuwassea':           'Suuwassea emilieae',
    'Acynodon':                'Acynodon adriaticus',
    'Arenysaurus':             'Arenysaurus ardevoli',
    'Arenysuchus':             'Arenysuchus gascabadiolorum',
    'Ogresuchus':              'Ogresuchus furatus',
    'Polysternon':             'Polysternon provinciale',
    'Pyroraptor':              'Pyroraptor olympius',
    'Solemys':                 'Solemys gaudryi',
    'Gettyia':                 'Gettyia gloriae',
    'Leptorhynchos':           'Leptorhynchos gaddisi',
    'Magnuviator':             'Magnuviator ovimonsensis',
    'Piksi':                   'Piksi barbarulna',
    'Rubeosaurus':             'Rubeosaurus ovatus',
    'Adelolophus':             'Adelolophus hutchisoni',
    'Diabloceratops':          'Diabloceratops eatoni',
    'Machairoceratops':        'Machairoceratops cronusi',
    'Lythronax':               'Lythronax argestes',
    'Eoalphadon':              'Eoalphadon clemensi',
    'Iugomortiferum':          'Iugomortiferum thoringtoni',
    'Zygiocuspis':             'Zygiocuspis goldingi',
    'Anmolpakhi':              'Anmolpakhi alleni',
    'Balochisaurus':           'Balochisaurus malkani',
    'Dgkhansaurus':            'Dgkhansaurus maarri',
    'Gspsaurus':               'Gspsaurus pakistani',
    'Induszalim':              'Induszalim bala',
    'Khanazeem':               'Khanazeem saraikistani',
    'Khetranisaurus':          'Khetranisaurus barkhani',
    'Marisaurus':              'Marisaurus jeffi',
    'Nicksaurus':              'Nicksaurus razashahi',
    'Pabwehshi':               'Pabwehshi pakistanensis',
    'Pashtosaurus':            'Pashtosaurus zhobi',
    'Saraikimasoom':           'Saraikimasoom vitakri',
    'Saraikisaurus':           'Saraikisaurus minhui',
    'Sulaimanisaurus':         'Sulaimanisaurus gingerichi',
    'Sulaimanisuchus':         'Sulaimanisuchus kinwai',
    'Vitakridrinda':           'Vitakridrinda sulaimani',
    'Vitakrisaurus':           'Vitakrisaurus saraiki',
    'Lycorhinus':              'Lycorhinus angustidens',
    'Notochampsa':             'Notochampsa istedana',
    'Pedeticosaurus':          'Pedeticosaurus leviseuri',
    'Tritylodontoides':        'Tritylodontoides maximus',
    'Anchistodelphys':         'Anchistodelphys archibaldi',
    'Monocnemodon':            'Monocnemodon syphakos',
    'Utahgenys':               'Utahgenys evansi',
    'Cnodontosaurus':          'Cnodontosaurus suchockii',
    'Stangerochampsa':         'Stangerochampsa mccabei',
    'Proxestops':              'Proxestops silberlingii',
    'Lamiasaura':              'Lamiasaura ferox',
    'Brachyuranochampsa':      'Brachyuranochampsa eversolei',
    'Geminiraptor':            'Geminiraptor suarezarum',
    'Unquillosaurus':      'Unquillosaurus ceibalii',
    'Lamarquesaurus':          'Lamarquesaurus cabazai',
    'Palaeophrynops':          'Palaeophrynops patagonicus',
    'Mariliabatrachus':        'Mariliabatrachus navai',
    'Yuraramirim':             'Yuraramirim montealtensis',
    'Barrosasuchus':           'Barrosasuchus neuquenianus',
    'Kinesuchus':              'Kinesuchus overoi',
    'Lomalatachelys':          'Lomalatachelys neuquina',
    'Microsuchus':             'Microsuchus schilleri',
    'Paleochelco':             'Paleochelco occultato',
    'Olindalacerta':           'Olindalacerta brasiliensis',
    'Tetrapodophis':           'Tetrapodophis amplectus',
    'Coloradosphenodon':       'Coloradosphenodon lahni',
    'Elkanemys':               'Elkanemys caelestis',
    'Bicharracosaurus':        'Bicharracosaurus dionidei',
    'Pandoravenator':          'Pandoravenator fernandezorum',
    'Pachagnathus':            'Pachagnathus benitoi',
    'Waluchelys':              'Waluchelys cavitesta',
    'Yelaphomte':              'Yelaphomte praderioi',
    'Comahuesaurus':           'Comahuesaurus windhauseni',
    'Ligabuesaurus':           'Ligabuesaurus leanzai',
    'Rionegrochelys':          'Rionegrochelys caldieroi',
    'Llanosuchus':             'Llanosuchus tamaensis',
    'Titanochampsa':           'Titanochampsa iorii',
    'Avimaia':                 'Avimaia schweitzerae',
    'Changmachelys':           'Changmachelys bohlini',
    'Changmaornis':            'Changmaornis houi',
    'Dunhuangia':              'Dunhuangia cuii',
    'Feitianius':              'Feitianius paradisi',
    'Jiuquanornis':            'Jiuquanornis niui',
    'Qiliania':                'Qiliania graffini',
    'Yumenornis':              'Yumenornis huangi',
    'Mozomus':                 'Mozomus shikamai',
    'Heishanobaatar':          'Heishanobaatar triangulus',
    'Kielanobaatar':           'Kielanobaatar badaohaoensis',
    'Heishanlestes':           'Heishanlestes changi',
    'Endotherium':             'Endotherium niinomii',
    'Meiconodon':              'Meiconodon lii',
    'Liaobaatar':              'Liaobaatar changi',
    'Passumys':                'Passumys angelli',
    'Infernolestes':           'Infernolestes rougieri',
    'Lakotalestes':            'Lakotalestes luoi',
    'Fumodelphodon':           'Fumodelphodon pulveris',
    'Hoodootherium':           'Hoodootherium praeceps',
    'Scalaridelphys':          'Scalaridelphys aquilana',
    'Huasteconodon':           'Huasteconodon wiblei',
    'Bocaconodon':             'Bocaconodon tamaulipensis',
    'Victoriaconodon':         'Victoriaconodon inaequalis',
    'Solanutherium':           'Solanutherium walshi',
    'Trapalcotherium':         'Trapalcotherium matuastensis',
    'Arariphrynus':            'Arariphrynus placidoi',
    'Eurycephalella':          'Eurycephalella alcinae',
    'Cratia':                  'Cratia gracilis',
    'Cratopipa':               'Cratopipa novaolindensis',
    'Primaevorana':            'Primaevorana cratensis',
    'Alamitherium':            'Alamitherium bishopi',
    'Brandonia':               'Brandonia intermedia',
    'Barberenia':              'Barberenia araujoae',
    'Quirogatherium':          'Quirogatherium major',
    'Shirerpeton':             'Shirerpeton isajii',
    'Hakusanodon':             'Hakusanodon archaeus',
    'Hakusanobaatar':          'Hakusanobaatar matsuoi',
    'Tedoribaatar':            'Tedoribaatar reini',
    'Urupia':                  'Urupia monstrosa',
    'Egoria':                  'Egoria malashichevi',
    'Itatodon':                'Itatodon tatarinovi',
    'Anthracolestes':          'Anthracolestes sergeii',
    'Hutegotherium':           'Hutegotherium yaomingi',
    'Amphibetulimus':          'Amphibetulimus krasnolutskii',
    'Tashtykia':               'Tashtykia primaeva',
    'Tagaria':                 'Tagaria antiqua',
    'Horezmia':                'Horezmia gracile',
    'Bobolestes':              'Bobolestes zenge',
    'Sheikhdzheilia':          'Sheikhdzheilia rezvyii',
    'Eozhelestes':             'Eozhelestes mangit',
    'Oxlestes':                'Oxlestes grandis',
    'Psalodon':                'Psalodon fortis',
    'Glirodon':                'Glirodon grandis',
    'Zofiabaatar':             'Zofiabaatar pulcher',
    'Comotherium':             'Comotherium richi',
    'Euthlastus':              'Euthlastus cordiformis',
    'Melanodon':               'Melanodon oweni',
    'Miccylotyrans':           'Miccylotyrans minimus',
    'Pelicopsis':              'Pelicopsis dubius',
    'Kepolestes':              'Kepolestes coloradensis',
    'Herpetairus':             'Herpetairus arcuatus',
    'Malthacolestes':          'Malthacolestes osborni',
    'Archaeotrigon':           'Archaeotrigon brevimaxillus',
    'Foxraptor':               'Foxraptor atrox',
    'Paurodon':                'Paurodon valens',
    'Tathiodon':               'Tathiodon agilis',
    'Araeodon':                'Araeodon intermissus',
    'Amphidon':                'Amphidon aequicrurius',
    'Enneodon':                'Enneodon affinis',
    'Comodon':                 'Comodon gidleyi',
    'Aploconodon':             'Aploconodon comoensis',
    'Triconolestes':           'Triconolestes curvicuspis',
    'Cifellilestes':           'Cifellilestes ciscoensis',
    'Procerobatrachus':        'Procerobatrachus paulus',
    'Daulestes':               'Daulestes inobservabilis',
    'Zhelestes':               'Zhelestes temirkazyk',
    'Uzbekbaatar':             'Uzbekbaatar kizylkumensis',
    'Eoungulatum':             'Eoungulatum kudukensis',
    'Shalbaatar':              'Shalbaatar bakht',
    'Uchkudukodon':            'Uchkudukodon nessovi',
    'Bulaklestes':             'Bulaklestes kezbe',
    'Sazlestes':               'Sazlestes tis',
    'Ortalestes':              'Ortalestes tostak',
    'Marsasia':                'Marsasia aenigma',
    'Cretasorex':              'Cretasorex arkhangelskyi',
    'Beiyanerpeton':           'Beiyanerpeton jianpingensis',
    'Qinglongtriton':          'Qinglongtriton gangouensis',
    'Linglongtriton':          'Linglongtriton daxishanensis',
    'Xianshou':                'Xianshou linglong',
    'Rugosodon':               'Rugosodon eurasiaticus',
    'Shenshou':                'Shenshou lui',
    'Docofossor':              'Docofossor brachydactylus',
    'Maiopatagium':            'Maiopatagium furculiferum',
    'Vilevolodon':             'Vilevolodon diplomylos',
    'Pseudotribos':            'Pseudotribos robustus',
    'Megaconus':               'Megaconus mammaliaformis',
    'Agilodocodon':            'Agilodocodon scansorius',
    'Mirusodens':              'Mirusodens caii',
    'Arboroharamiya':          'Arboroharamiya fuscus',
    'Adinodon':                'Adinodon pattersoni',
    'Atokasaurus':             'Atokasaurus metarsiodon',
    'Holoclemensia':           'Holoclemensia texana',
    'Kermackia':               'Kermackia texana',
    'Prosiren':                'Prosiren elinorae',
    'Spalacotheroides':        'Spalacotheroides bridwelli',
    'Wannchampsus':            'Wannchampsus kirpachi',
    'Pachycentrata':           'Pachycentrata taqueti',
    'Inbecetenanura':          'Inbecetenanura ragei',
    'Aralobatrachus':          'Aralobatrachus robustus',
    'Kizylkuma':               'Kizylkuma antiqua',
    'Nesovtriton':             'Nesovtriton mynbulakensis',
    'Nukusurus':               'Nukusurus insuetus',
    'Gobiatoides':             'Gobiatoides parvus',
    'Saevesoederberghia':      'Saevesoederberghia egredia',
    'Estesina':                'Estesina elegans',
    'Itemirella':              'Itemirella cretacea',
    'Bissektia':               'Bissektia nana',
    'Paralatonia':             'Paralatonia transylvanica',
    'Hatzegobatrachus':        'Hatzegobatrachus grigorescui',
    'Enneabatrachus':          'Enneabatrachus hechti',
    'Rhadinosteus':            'Rhadinosteus parvus',
    'Iridotriton':             'Iridotriton hechti',
    'Rileymillerus':           'Rileymillerus cosgriffi',
    'Bakonybatrachus':         'Bakonybatrachus fedori',
    'Jeholotriton':            'Jeholotriton paradoxus',
    'Liaoxitriton':            'Liaoxitriton zhongjiani',
    'Acrotholus':              'Acrotholus audeti',
    'Albertatherium':          'Albertatherium primus',
    'Alticonodon':             'Alticonodon lindoei',
    'Aocnodromeus':            'Aocnodromeus corrugatus',
    'Apistodon':               'Apistodon exiguus',
    'Cnephasaurus':            'Cnephasaurus locustivorus',
    'Gilchristosuchus':        'Gilchristosuchus palatinus',
    'Gryphoceratops':          'Gryphoceratops morrisoni',
    'Jimemys':                 'Jimemys glaebosus',
    'Penemabuya':              'Penemabuya antecessor',
    'Picopsis':                'Picopsis pattersoni',
    'Potamotelses':            'Potamotelses aquilensis',
    'Viridomys':               'Viridomys orbatus',
    'Zapsalis':                'Zapsalis abradens',
    'Irenosaurus':             'Irenosaurus egloni',
    'Tika':                    'Tika giacchinoi',
    'Patagosphenos':           'Patagosphenos wataku',
    'Theretairus':             'Theretairus antiquus',
    'Priacodon':               'Priacodon lulli',
    'Diablophis':              'Diablophis gilmorei',
    'Paleollanosaurus':        'Paleollanosaurus fraseri',
    'Deltadectes':             'Deltadectes elvetica',
    'Oenosaurus':              'Oenosaurus muehlheimensis',
    'Sphenofontis':            'Sphenofontis velserae',
    'Vadasaurus':              'Vadasaurus herzogi',
    'Sulestes':                'Sulestes karakshi',
    'Aspanlestes':             'Aspanlestes aptap',
    'Barbatodon':              'Barbatodon oardaensis',
    'Nidophis':                'Nidophis insularis',
    'Australophis':            'Australophis anilioides',
    'Shokawa':                 'Shokawa ikoi',
    'Pachystropheus':          'Pachystropheus rhaeticus',
    'Coeruleodraco':           'Coeruleodraco jurassicus',
    'Itapeuasaurus':       'Itapeuasaurus cajapioensis',
    'Coringasuchus':       'Coringasuchus anisodontis',
    'Caririsuchus':        'Caririsuchus camposi',
    'Cearachelys':         'Cearachelys placidoi',
    'Brasilemys':          'Brasilemys josai',
    'Caririemys':          'Caririemys violetae',
    'Roxochelys':          'Roxochelys wanderleyi',
    'Kuruleufenia':        'Kuruleufenia xenopoides',
    'Lajasvenator':        'Lajasvenator ascheriae',
    'Burkesuchus':         'Burkesuchus mallingrandensis',
    'Thanatosdrakon':      'Thanatosdrakon amaru',
    'Promastodonsaurus':   'Promastodonsaurus bellmani',
    'Pseudotherium':       'Pseudotherium argentinus',
    'Taytalura':           'Taytalura alcoberi',
    'Cryptobicuspidon':    'Cryptobicuspidon pachysymphysealis',
    'Neokotus':            'Neokotus sanfranciscanus',
    'Baalemys':            'Baalemys mansillai',
    'Patagosuchus':        'Patagosuchus anielensis',
    'Portezueloemys':      'Portezueloemys patagonica',
    'Itapecuruemys':       'Itapecuruemys amazonensis',
    'Banguela':            'Banguela oberlii',
    'Arthurdactylus':      'Arthurdactylus conandoylei',
    'Caupedactylus':       'Caupedactylus ybaka',
    'Lacusovagus':         'Lacusovagus magnificens',
    'Kaririavis':          'Kaririavis mater',
    'Aphaurosuchus':       'Aphaurosuchus escharafacies',
    'Caryonosuchus':       'Caryonosuchus pricei',
    'Roxochampsa':         'Roxochampsa paulistanus',
    'Boipeba':             'Boipeba tayasuensis',
    'Brasilestes':         'Brasilestes stardusti',
    'Dianchungosaurus':    'Dianchungosaurus lufengensis',
    'Dianosuchus':         'Dianosuchus changchiawaensis',
    'Dianzhongia':         'Dianzhongia robusta',
    'Kunminia':            'Kunminia minima',
    'Lufengia':            'Lufengia delicata',
    'Phyllodontosuchus':   'Phyllodontosuchus lufengensis',
    'Platyognathus':       'Platyognathus hsui',
    'Yunnanodon':          'Yunnanodon brevirostre',
    'Gresslyosaurus':      'Gresslyosaurus ingens',
    'Thomasia':            'Thomasia antiqua',
    'Elachistosuchus':     'Elachistosuchus huenei',
    'Gerrothorax':         'Gerrothorax pulcherrimus',
    'Arcticodactylus':     'Arcticodactylus cromptonellus',
    'Kuehneotherium':      'Kuehneotherium praecursoris',
    'Brachyzostrodon':     'Brachyzostrodon major',
    'Haramiyavia':         'Haramiyavia clemmenseni',
    'Mitredon':            'Mitredon ctenurellus',
    'Cryptochersis':       'Cryptochersis nielseni',
    'Ypomonetikochelys':   'Ypomonetikochelys kempae',
    'Lisowicia':           'Lisowicia bojani',
    'Smok':                'Smok wawelski',
    'Paulodon':            'Paulodon galvensis',
    'Zavacephale':         'Zavacephale rinpoche',
    'Obelignathus':        'Obelignathus septimanicus',
    'Newtonsaurus':        'Newtonsaurus cambrensis',
    'Ahvaytum':            'Ahvaytum bahndooiveche',
    'Huayracursor':        'Huayracursor jaguensis',
    'Nanotyrannus':        'Nanotyrannus lancensis',
    'Dzharacursor':        'Dzharacursor bissektensis',
    'Enigmacursor':        'Enigmacursor mollyborthwickae',
    'Istiorachis':         'Istiorachis macarthurae',
    'Manipulonyx':         'Manipulonyx reshetovi',
    'Petrustitan':         'Petrustitan hungaricus',
    'Utetitan':            'Utetitan zellaguymondeweyae',
    'Pattisaura':          'Pattisaura gracilis',
    'Spathagnathus':       'Spathagnathus roeperi',
    'Tsogtopteryx':        'Tsogtopteryx mongoliensis',
    'Gobiazhdarcho':       'Gobiazhdarcho burkhantensis',
    'Garudapterus':        'Garudapterus buffetauti',
    'Nipponopterus':       'Nipponopterus mifunensis',
    'Ferenceratops':         'Ferenceratops shqiperorum',
    'Kryptohadros':          'Kryptohadros kallaiae',
    'Synorerpeton':          'Synorerpeton ribagorzana',
    'Primisuchus':           'Primisuchus gillettei',
    'Sonselasuchus':         'Sonselasuchus cedrus',
    'Gokakelys':             'Gokakelys eos',
    'Xenodontolacerta':      'Xenodontolacerta fangi',
    'Archetheridium':        'Archetheridium sinense',
    'Dongoconodon':          'Dongoconodon platycauda',
    'Norellraptor':          'Norellraptor barsboldi',
    'Dystrophaeus':          'Dystrophaeus viaemalae',
    'Eilenodon':             'Eilenodon robustus',
    'Cryptarcus':            'Cryptarcus russelli',
    'Tromerosaurus':         'Tromerosaurus solumons',
    'Infernogallus':         'Infernogallus jamesi',
    'Invictibellatrix':      'Invictibellatrix amberina',
    'Calamosaurus':          'Calamosaurus foxi',
    'Paludohadros':          'Paludohadros proudlovii',
    'Dornraptor':            'Dornraptor normani',
    'Iberospinus':           'Iberospinus natarioi',
    'Cariocecus':            'Cariocecus bocagei',
    'Issi':                  'Issi saaneq',
    'Caletodraco':           'Caletodraco cottardi',
    'Erectopus':            'Erectopus superbus',
    'Pendraig':             'Pendraig milnerae',
    'Kansaignathus':         'Kansaignathus sogdianus',
    'Kulbeckia':             'Kulbeckia kulbecke',
    'Tadzhikosuchus':        'Tadzhikosuchus macrodentis',
    'Alpkarakush':           'Alpkarakush kyrgyzicus',
    'Changetisaurus':        'Changetisaurus nessovi',
    'Ferganasaurus':         'Ferganasaurus verzilini',
    'Ferganobatrachus':      'Ferganobatrachus riabinini',
    'Ferganocephale':        'Ferganocephale adenticulatum',
    'Ferganodon':            'Ferganodon narensis',
    'Kokartus':              'Kokartus honorarius',
    'Peipehsuchus':          'Peipehsuchus teleorhinus',
    'Tashkumyrodon':         'Tashkumyrodon desideratus',
    'Toxocheloides':         'Toxocheloides narynicus',
    'Sinocephale':           'Sinocephale bexelli',
    'Tiamat':                'Tiamat valdecii',
    'Igai':                  'Igai semkhu',
    'Mansourasaurus':        'Mansourasaurus shahinae',
    'Wahasuchus':            'Wahasuchus egyptensis',
    'Khargachelys':          'Khargachelys caironensis',
    'Ajnabia':               'Ajnabia odysseus',
    'Minqaria':              'Minqaria bata',
    'Taleta':                'Taleta taleta',
    'Chenanisaurus':         'Chenanisaurus barbaricus',
    'Phosphatotitan':        'Phosphatotitan khouribgaensis',
    'Phosphatodraco':        'Phosphatodraco mauritanicus',
    'Tethydraco':            'Tethydraco regalis',
    'Barbaridactylus':       'Barbaridactylus grandis',
    'Alcione':               'Alcione elainus',
    'Simurghia':             'Simurghia robusta',
    'Pachyvaranus':          'Pachyvaranus crassispondylus',
    'Amanasaurus':           'Amanasaurus nesbitti',
    'Albertadromeus':        'Albertadromeus syntarsus',
    'Coronosaurus':          'Coronosaurus brinkmani',
    'Gremlin':               'Gremlin slobodorum',
    'Plesiolophus':          'Plesiolophus warnerensis',
    'Spinops':               'Spinops sternbergorum',
    'Wendiceratops':         'Wendiceratops pinhornensis',
    'Rativates':             'Rativates evadens',
    'Ampelognathus':         'Ampelognathus coheni',
    'Protohadros':           'Protohadros byrdi',
    'Deltasuchus':           'Deltasuchus motherali',
    'Scolomastax':           'Scolomastax sahlsteini',
    'Woodbinesuchus':        'Woodbinesuchus byersmauricei',
    'Flexomornis':           'Flexomornis howei',
    'Gehennachelys':         'Gehennachelys mainstreetensis',
    'Pleurochayah':          'Pleurochayah appalachiaensis',
    'Nevadadromeus':         'Nevadadromeus schmitti',
    'Sierraceratops':        'Sierraceratops turneri',
    'Labocania':             'Labocania anomala',
    'Alexornis':             'Alexornis antecedens',
    'Bravoceratops':         'Bravoceratops polyphemus',
    'Wellnhopterus':         'Wellnhopterus brevirostris',
    'Iyuku':                 'Iyuku raathi',
    'Nqwebasaurus':          'Nqwebasaurus thwazi',
    'Paranthodon':           'Paranthodon africanus',
    'Sineleutherus':    'Sineleutherus uyguricus',
    'Dracochelys':      'Dracochelys bicuspis',
    'Edentosuchus':     'Edentosuchus tienshanensis',
    'Gobiops':          'Gobiops desertus',
    'Lonchognathosaurus':'Lonchognathosaurus acutirostris',
    'Noripterus':       'Noripterus complicidens',
    'Hamipterus':       'Hamipterus tianshanensis',
    'Alwalkeria':       'Alwalkeria maleriensis',
    'Malerisaurus':     'Malerisaurus robinsonae',
    'Panthasaurus':     'Panthasaurus maleriensis',
    'Jaklapallisaurus': 'Jaklapallisaurus asymmetrica',
    'Nambalia':         'Nambalia roychowdhurii',
    'Maleriraptor':     'Maleriraptor kuttyi',
    'Kranosaura':       'Kranosaura kuttyi',
    'Compsocerops':     'Compsocerops cosgriffi',
    'Kuttycephalus':    'Kuttycephalus triangularis',
    'Deccanolestes':    'Deccanolestes hislopi',
    'Sahnitherium':     'Sahnitherium rangapurensis',
    'Kharmerungulatum':'Kharmerungulatum vanvaleni',
    'Bharattherium':    'Bharattherium bonapartei',
    'Dakshina':         'Dakshina jederi',
    'Avashishta':       'Avashishta bacharamensis',
    'Indobatrachus':    'Indobatrachus malabaricus',
    'Kurmademys':       'Kurmademys kallamedensis',
    'Venkatasuchus':    'Venkatasuchus armatum',
    'Lamplughsaura':    'Lamplughsaura dharmaramensis',
    'Pradhania':        'Pradhania gracilis',
    'Phuwiangvenator':  'Phuwiangvenator yaemniyomi',
    'Vayuraptor':       'Vayuraptor nongbualamphuensis',
    'Siamosuchus':      'Siamosuchus phuphokensis',
    'Varanosuchus':     'Varanosuchus sakonnakhonensis',
    'Isanemys':         'Isanemys srisuki',
    'Protoshachemys':   'Protoshachemys rubra',
    'Chalawan':         'Chalawan thailandicus',
    'Indosinosuchus':   'Indosinosuchus potamosiamensis',
    'Kalasinemys':      'Kalasinemys prasarttongosothi',
    'Phunoichelys':     'Phunoichelys thirakhupti',
    'Yakemys':          'Yakemys multiporcata',
    'Basilochelys':     'Basilochelys macrobios',
    'Minimocursor':     'Minimocursor phunoiensis',
    'Uragasaurus':      'Uragasaurus kalasinensis',
    'Khoratosuchus':    'Khoratosuchus jintasakuli',
    'Nagatitan':        'Nagatitan chaiyaphumensis',
    'Ratchasimasaurus': 'Ratchasimasaurus suranareae',
    'Siamodon':         'Siamodon nimngami',
    'Siamraptor':       'Siamraptor suwati',
    'Sirindhorna':      'Sirindhorna khoratensis',
    'Sibirotitan':      'Sibirotitan astrosacralis',
    'Kiyacursor':       'Kiyacursor longipes',
    'Xenocretosuchus':  'Xenocretosuchus sibiricus',
    'Evgenavis':        'Evgenavis nobilis',
    'Aralosaurus':      'Aralosaurus tuberiferus',
    'Batyrosaurus':     'Batyrosaurus rozhdestvenskyi',
    'Aralazhdarcho':    'Aralazhdarcho bostobensis',
    'Samrukia':         'Samrukia nessovi',
    'Kansajsuchus':     'Kansajsuchus extensus',
    'Zholsuchus':       'Zholsuchus procerus',
    'Cryoharamiya':     'Cryoharamiya tatarinovi',
    'Kulgeriherpeton':  'Kulgeriherpeton ultimus',
    # Sangarotherium / Khorotherium —— 模式种名未核到官方 speciesbox，按 §2.2 留空。
    # 其余 Bostobe 组属（Khunnuchelys / Anatolemys / Lindholmemys / Adocus /
    # Bishara / Gobiates / Eoscapherpeton / Parazhelestes / Zhalmouzia）
    # —— 模式种名未核到官方 speciesbox，按 §2.2 留空。
    # 其余 Ilek 组属（Kyasuchus / Tagarosuchus / Kiyatriton / Ilekia / Shestakovia /
    # Kiyatherium / Kemchugia / Acinacodus / Baidabatyr / Yermakia / Sibirotherium /
    # Mystiornis）—— 模式种名未核到官方 speciesbox，按 §2.2 留空。
    # Shachemys —— 模式种名未核到官方 speciesbox，按 §2.2 留空


    # Nominosuchus / Tegotherium —— 模式种名未核到官方 speciesbox，按 §2.2 留空
    # Peckemys / Thlaeodon —— PBDB 无种名记录；Thylacodon 为多型属（montanensis / pusillus）
    # 未核到官方 speciesbox —— 三属按 §2.2 留空。
}


def sci_name(genus):
    """属名 → 显示用学名。没有模式种记录就原样返回属名。"""
    return TYPE_SPECIES.get(genus, genus)
