# 生物群目录（228–66 Ma）

从 `data/lit_db_v2.json` 自动生成，共 **176 条**：`biota` 159 条（具体化石产地/生物群）+ `biogeo` 17 条（连通性判据）。

字段：**级** = 证据可靠性（A 原始研究/一手描述；B 综述或区域地质志；C 定性推断）。**产地** 是现代经纬度，判图时用 `tools/mapcoord.py` 转到地图坐标。

每条目给 `source`（总括引文）与 `detail`（分层引文，按「地层与年代／类群／古环境」分开）：带 `detail` 的 **152 条**，合计 **444 条**引文。另有 7 条本是策展表条目（政和、燕辽、热河、关岭、圣玛丽亚、奥特韦、西山窑），补引文后并入文献库，标 `curated`。

| 类群 | 条数 |
|---|---|
| 植物群 | 23 |
| 孢粉 | 2 |
| 恐龙 | 88 |
| 哺乳 | 6 |
| 昆虫 | 11 |
| 海生无脊椎 | 20 |
| 微体 | 9 |
| 生物地理 | 17 |

## 陆生植物群与大植物化石（23 条）

| 名称 | Ma | 产地 | 代表类群 | 生境 | 级 | 出处 |
|---|---|---|---|---|---|---|
| 莫尔泰诺生物群（南非，晚三叠） | 228–215 | 27, -31.5 | Dicroidium、Heidiphyllum、Umkomasia | 陆 | A | Anderson & Anderson 2003（Heyday of the Gymnosperms）；Butler et al. 2007, Proc R Soc B 274:2041（Eocursor） |
| 达莫达尔生物群（印度，晚三叠—早侏罗） | 228–190 | 86, 23.5 | Glossopteris、Dicroidium、Vertebraria | 陆 | A | Veevers & Tewari 1995；Cantrill & Poole 2012, Biol Rev 87:1 |
| 侏罗纪植物区系分区（西伯利亚区 vs 欧洲—中国区） | 201–145 | 110, 60 | Czekanowskia、Phoenicopsis、Brachyphyllum | 陆 | B | Vakhrameev 1991（Jurassic and Cretaceous Floras and Climates of the Earth） |
| 费尔干纳（中亚，早—中侏罗） | 201–168 | 71.5, 40.5 | Coniopteris、Ginkgo、Ferganiella | 陆 | B | Vakhrameev 1991；Doludenko & Orlovskaya 1976 |
| 汉森组生物群（南极横贯山脉，早侏罗） | 196–183 | 160, -77 | Dicroidium、Cladophlebis、Rissikia | 陆 | A | Francis et al. 2008；Cantrill & Poole 2012 |
| 汉森组植物与木材（南极，早侏罗） | 196–183 | 160, -77 | Dicroidium、Podozamites、silicified wood | 陆 | A | Francis et al. 2008；Cantrill & Poole 2012, Biol Rev 87:1 |
| 丘布特植物群（巴塔哥尼亚，早侏罗） | 183–168 | -70, -44 | Dicroidium、Ptilophyllum、Araucaria | 陆 | B | Volkheimer et al. 2009；Cantrill & Poole 2012 |
| 西伯利亚—北极侏罗植物群 | 183–152 | 110, 68 | Czekanowskia、Phoenicopsis、Podozamites | 陆 | B | Vakhrameev 1991；Doludenko & Orlovskaya 1976 |
| 冈瓦纳中侏罗植物群（南非—南极） | 183–160 | 27, -31.5 | Dicroidium、Ptilophyllum、Elatocladus | 陆 | B | Anderson & Anderson 2003；Cantrill & Poole 2012 |
| 元谋植物群（云南，中侏罗） | 175–165 | 101.9, 25.7 | Coniopteris、Cladophlebis、Nilssonia | 陆 | B | 周志炎 1995（中国中生代植物群）；Sun et al. 2010 |
| 义马植物群（河南，中侏罗） | 170–160 | 111.9, 34.7 | Coniopteris、Ginkgo、Phoenicopsis | 陆 | B | 周志炎 1995；Sun et al. 2010 |
| 准噶尔西山窑组（新疆，中侏罗） | 170–164 | 84.9, 45.6 | Coniopteris hymenophylloides、Phoenicopsis angustifolia、Czekanowskia rigida | 陆 | B | 刘兆生 1993，微体古生物学报 10(1): 13–36（西山窑组孢粉组合，中侏罗世早期）；苗雨雁 2005，古生物学报 44(4)（白杨河西山窑组植物化石）；池建强、靳军、肖继南等 2021，地质论评 67(6)（四棵树西山窑组孢粉与古气候） |
| 莫里森植物群（美国西部，晚侏罗） | 155–148 | -108, 41 | Coniopteris、Brachyphyllum、Cycadites | 陆 | A | Parrish 1993, GSA Spec Pap 286；Turner & Peterson 2004（Morrison 综述） |
| 莫里森古土壤（钙质结核） | 155–148 | -108, 41 | calcrete、histosol | 陆 | A | Retallack 1997（A Colour Guide to Paleosols）；Demko et al. 2004 |
| 坦达古鲁植物群（坦桑尼亚，晚侏罗） | 152–148 | 39, -9.7 | Brachyphyllum、Matonidium、Classopollis | 陆 | B | Aberhan et al. 2002；Schrank 1999 |
| 索伦霍芬植物群（德国，晚侏罗） | 152–149 | 11, 48.9 | Brachyphyllum、Zamites、Classopollis | 陆 | B | Barthel et al. 1990；Vakhrameev 1991 |
| 威尔登植物群（英国，早白垩） | 135–128 | 0.5, 51 | Weichselia、Onychiopsis、Cycadites | 陆 | A | Allen 1998；Watson & Alvin 1996 |
| 被子植物早期记录（早白垩） | 135–120 | 119, 41.5 | Archaefructus、Sinocarpus、Clavatipollenites | 陆 | A | Herendeen et al. 2017, Nature Plants 3:17015；Friis et al. 2011（Early Flowers and Angiosperm Evolution） |
| 热河被子植物（辽西，早白垩） | 126–120 | 121, 41.6 | Archaefructus、Sinocarpus、Leefructus | 陆 | A | Sun et al. 2002, Science 296:899；Herendeen et al. 2017, Nature Plants 3:17015 |
| 埃罗曼加植物群（澳中，早白垩） | 120–100 | 143, -26 | Phyllopteroides、Araucaria、Ginkgo | 陆 | B | McLoughlin 2004；Bryan et al. 2012, ESR 114:180 |
| 琥珀中的被子植物花（缅甸—波罗的海方向） | 100–94 | 96, 26 | Cretaceous flowers、monocot pollen、Ericaceae-like | 陆 | B | Poinar & Chambers 2019；Friis et al. 2011 |
| 维加岛植物群（南极半岛，最晚白垩） | 72–66 | -57, -64 | Araucaria、Nothofagus、Podocarpus | 陆 | A | Francis et al. 2008；Cantrill & Poole 2012 |
| 地狱溪植物群与孢粉（美国，最晚白垩） | 68–66 | -107, 47 | Metasequoia、pollen assemblage、aquatic angiosperms | 陆 | A | Nichols & Johnson 2008；Johnson 2002 |

### 分工种文献

**莫尔泰诺生物群（南非，晚三叠）**（228–215 Ma）

- 地层与年代｜Bordy et al. 2020（Elliot 组与 Clarens 组的年代格架）
- 植物群｜Anderson & Anderson 2003（Heyday of the Gymnosperms）
- 脊椎动物｜Butler et al. 2007, Proc R Soc B 274:2041（Eocursor）
- 古环境｜Bordy et al. 2020（河泛平原、季节性问题）

**达莫达尔生物群（印度，晚三叠—早侏罗）**（228–190 Ma）

- 地层｜Veevers & Tewari 1995（Gondwana 序列对比）
- 植物群｜Cantrill & Poole 2012, Biol Rev 87:1
- 古气候｜Retallack 1997（古土壤）

**侏罗纪植物区系分区（西伯利亚区 vs 欧洲—中国区）**（201–145 Ma）

- 分区界线｜Vakhrameev 1991（Jurassic and Cretaceous Floras and Climates）
- 判别分子｜Vakhrameev 1991（Czekanowskia—Phoenicopsis vs Brachyphyllum—Classopollis）
- 成因｜Rees et al. 2000（气候带 vs 地理隔离的判别）

**费尔干纳（中亚，早—中侏罗）**（201–168 Ma）

- 植物地理｜Vakhrameev 1991
- 中亚盆地｜Doludenko & Orlovskaya 1976

**汉森组生物群（南极横贯山脉，早侏罗）**（196–183 Ma）

- 植物群与古气候｜Francis et al. 2008；Cantrill & Poole 2012
- 年代学｜Encarnación et al. 1996
- 南极侏罗—白垩植物区系｜Cantrill & Poole 2012, Biol Rev 87:1
- 植物群｜Francis et al. 2008；Cantrill & Poole 2012
- 年代｜Encarnación et al. 1996

**汉森组植物与木材（南极，早侏罗）**（196–183 Ma）

- 植物与木材｜Francis et al. 2008；Cantrill & Poole 2012
- 年代｜Encarnación et al. 1996
- 古气候｜Francis et al. 2008（年轮无霜轮）

**丘布特植物群（巴塔哥尼亚，早侏罗）**（183–168 Ma）

- 植物群｜Volkheimer et al. 2009
- 区域对比｜Cantrill & Poole 2012

**西伯利亚—北极侏罗植物群**（183–152 Ma）

- 植物群｜Vakhrameev 1991
- 区域地层｜Doludenko & Orlovskaya 1976
- 古气候｜Vakhrameev 1991（温带落叶 vs 热带干热）

**冈瓦纳中侏罗植物群（南非—南极）**（183–160 Ma）

- 植物群｜Anderson & Anderson 2003
- 区域对比｜Cantrill & Poole 2012, Biol Rev 87:1
- 古气候｜Rees et al. 2000（冈瓦纳中侏罗的湿润带）

**元谋植物群（云南，中侏罗）**（175–165 Ma）

- 植物群｜周志炎 1995（中国中生代植物群）
- 区域对比｜Sun et al. 2010

**义马植物群（河南，中侏罗）**（170–160 Ma）

- 植物群｜周志炎 1995
- 煤层与气候｜Sun et al. 2010

**准噶尔西山窑组（新疆，中侏罗）**（170–164 Ma）

- 孢粉｜刘兆生 1993，微体古生物学报 10(1): 13–36
- 植物群｜苗雨雁 2005，古生物学报 44(4)（Coniopteris 原位孢子与孢子囊群）
- 古气候｜池建强等 2021，地质论评 67(6)
- 岩相｜河湖相砂泥岩夹煤（西山窑组）

**莫里森植物群（美国西部，晚侏罗）**（155–148 Ma）

- 古植物学教材｜Taylor, Taylor & Krings 2009（Paleobotany）
- 莫里森植物组合｜Parrish 1993

**莫里森古土壤（钙质结核）**（155–148 Ma）

- 古土壤分类｜Retallack 1997（A Colour Guide to Paleosols）
- 沉积环境｜Demko et al. 2004
- 与植物群的呼应｜Parrish 1993, GSA Spec Pap 286

**坦达古鲁植物群（坦桑尼亚，晚侏罗）**（152–148 Ma）

- 孢粉组合｜Schrank 1999
- 区域植物群｜Vakhrameev 1991

**索伦霍芬植物群（德国，晚侏罗）**（152–149 Ma）

- 植物群｜Vakhrameev 1991
- 台地环境｜Barthel et al. 1990

**威尔登植物群（英国，早白垩）**（135–128 Ma）

- 植物群｜Watson & Alvin 1996
- 古环境｜Allen 1998

**被子植物早期记录（早白垩）**（135–120 Ma）

- 早期被子植物｜Herendeen et al. 2017, Nature Plants 3:17015
- 专著｜Friis et al. 2011（Early Flowers and Angiosperm Evolution）
- 热河分子｜Sun et al. 2002, Science 296:899

**埃罗曼加植物群（澳中，早白垩）**（120–100 Ma）

- 植物群｜McLoughlin 2004
- 盆地与海侵｜Bryan et al. 2012, ESR 114:180

**琥珀中的被子植物花（缅甸—波罗的海方向）**（100–94 Ma）

- 琥珀中的花｜Poinar & Chambers 2019
- 被子植物专著｜Friis et al. 2011
- 年代｜Shi et al. 2012, Cretac Res 35:1

**维加岛植物群（南极半岛，最晚白垩）**（72–66 Ma）

- 植物群｜Francis et al. 2008；Cantrill & Poole 2012
- K-Pg 之后的恢复｜Francis et al. 2008

**地狱溪植物群与孢粉（美国，最晚白垩）**（68–66 Ma）

- 孢粉与界线｜Nichols & Johnson 2008
- 植物群｜Johnson 2002
- 撞击与植被恢复｜Schulte et al. 2010, Science 327:1214

## 孢粉与微体植物（2 条）

| 名称 | Ma | 产地 | 代表类群 | 生境 | 级 | 出处 |
|---|---|---|---|---|---|---|
| Classopollis 孢粉高值带（侏罗—早白垩） | 200–130 | 10, 40 | Classopollis、Exesipollenites、Callialasporites | 陆 | A | Traverse 2007（Paleopalynology）；Vakhrameev 1991 |
| 孢粉区（Classopollis 带 vs 南方带） | 200–100 | 10, 30 | Classopollis、Callialasporites、Araucariacites | 陆 | B | Traverse 2007（Paleopalynology, 2nd ed.）；Vakhrameev 1991 |

### 分工种文献

**Classopollis 孢粉高值带（侏罗—早白垩）**（200–130 Ma）

- 孢粉学方法｜Traverse 2007（Paleopalynology, 2nd ed.）
- 植物地理｜Vakhrameev 1991
- 干热指标｜Vakhrameev 1991（Classopollis 高值与干旱带）

**孢粉区（Classopollis 带 vs 南方带）**（200–100 Ma）

- 方法｜Traverse 2007（Paleopalynology）
- 判别分子｜Vakhrameev 1991（Classopollis 高值带）
- 成因｜Vakhrameev 1991（副热带干旱带 vs 高纬湿润带）

## 恐龙与陆生脊椎动物（88 条）

| 名称 | Ma | 产地 | 代表类群 | 生境 | 级 | 出处 |
|---|---|---|---|---|---|---|
| 圣玛丽亚组（巴西南部，晚三叠卡尼期） | 233–228 | -53.7, -29.7 | Staurikosaurus pricei、Saturnalia tupiniquim、Buriolestes schultzi | 陆 | A | Langer, M.C., Abdala, F., Richter, M. & Benton, M.J. 1999, C. R. Acad. Sci. Paris 329: 511–517（Saturnalia）；Colbert, E.H. 1970, Am. Mus. Novit. 2405: 1–39（Staurikosaurus）；Langer, M.C., Ramezani, J. & Da Rosa, Á.A.S. 2018, Gondwana Res. 57: 133–140, doi:10.1016/j.gr.2018.01.005（U-Pb 233.23 ± 0.73 Ma） |
| 伊斯基瓜拉斯托组（阿根廷，晚三叠） | 231–225 | -68, -30 | Eoraptor、Herrerasaurus、Pisanosaurus | 陆 | A | Rogers et al. 1993, Science 260:794；Martinez et al. 2011, Science 331:206 |
| 钦利组生物群（美国西南，晚三叠） | 228–210 | -111, 36 | Coelophysis、Placerias、Phytosaurus | 陆 | A | Colbert 1989；Nesbitt et al. 2007 |
| 洛斯彩色生物群（阿根廷，晚三叠） | 226–213 | -68, -30 | Herrerasaurus、Eoraptor、Ischigualastia | 陆 | A | Sereno & Novas 1992；Novas 2009（The Age of Dinosaurs in South America） |
| 禄丰组（云南，早侏罗） | 201–190 | 102.1, 25.1 | Lufengosaurus、Dilophosaurus sinensis、Bienotherium | 陆 | A | Young 1951；Barrett et al. 2005, Zool J Linn Soc 145:1 |
| 恐龙全球分布（早—中侏罗） | 200–160 | -111, 36.5 | Sauropoda、Theropoda、Ornithischia | 陆 | A | Upchurch & Chiarenza 2024, Biol Lett 20:20240429；Benson et al. 2014 |
| 柯克帕特里克山（南极，早侏罗） | 199–196 | 160, -84 | Cryolophosaurus、Glacialisaurus | 陆 | A | Hammer & Hickerson 1994, Science 264:828；Smith et al. 2007 |
| 克拉伦斯组蛋窝（南非，早侏罗） | 196–190 | 28.5, -30.5 | Massospondylus carinatus、eggs with embryos | 陆 | A | Reisz et al. 2005, Science 309:761；Reisz et al. 2012, PNAS 109:2424 |
| 卡延塔组生物群（美国西南，早侏罗） | 195–183 | -111, 36.5 | Dilophosaurus、Massospondylus、Kayentatherium | 陆 | A | Rowe et al. 2011；Marsh & Rowe 2020 |
| 科塔组（印度，早侏罗） | 190–180 | 79.5, 19 | Kotasaurus、fish、conifers | 陆 | B | Prasad & Manhas 2002；Bandyopadhyay et al. 2002 |
| 伊萨洛组（马达加斯加，中侏罗） | 170–160 | 45.3, -22.5 | Bothriospondylus、Lapparentosaurus、plants | 陆 | B | Lapparent 1955；Coffin & Rabinowitz 1987, EPSL 84:1 |
| 沙溪庙组（四川自贡，中侏罗） | 168–160 | 104.8, 29.4 | Omeisaurus、Yangchuanosaurus、Shunosaurus | 陆 | A | Dong et al. 1983；Xing et al. 2015（自贡恐龙组合） |
| 燕辽生物群（燕辽地区，中—晚侏罗） | 166–159 | 118.5, 41.7 | Anchiornis huxleyi、Xiaotingia zhengi、Juramaia sinensis | 陆 | A | Liu, Y.-Q., Kuang, H.-W., Jiang, X.-J., Peng, N., Xu, H. & Sun, H.-Y. 2012, Palaeogeogr. Palaeoclimatol. Palaeoecol. 323–325: 1–12（SHRIMP U-Pb，>161 Ma）；Hu, D., Hou, L., Zhang, L. & Xu, X. 2009, Nature 461: 640–643（Anchiornis）；Xu, X., You, H., Du, K. & Han, F. 2011, Nature 475: 465–470（Xiaotingia）；Luo, Z.-X., Yuan, C.-X., Meng, Q.-J. & Ji, Q. 2011, Nature 476: 442–445（Juramaia） |
| 石树沟生物群（新疆准噶尔，中侏罗） | 164–158 | 89, 44 | Limusaurus、Guanlong、Castorocauda | 陆 | A | Xu et al. 2006, Nature 439:715（Limusaurus）；Clark et al. 2004（Shishugou） |
| 莫里森组脊椎动物群（美国西部，晚侏罗） | 155–148 | -108, 41 | Brontosaurus、Stegosaurus、Allosaurus | 陆 | A | Turner & Peterson 2004；Foster 2007 |
| 莫里森年代（155–148 Ma） | 155–148 | -108, 41 | 40Ar/39Ar、zircon U-Pb | 陆 | A | Kowallis et al. 1998, GSA Bull 110:1051 |
| 塞兰（法国，晚侏罗） | 155–152 | 5.5, 46 | Pterodactylus、fish、plants | 陆 | B | Selden & Nudds 2012（Evolution of Fossil Ecosystems）；Gaillard et al. 2006 |
| 坦达古鲁脊椎动物群（坦桑尼亚，晚侏罗） | 152–148 | 39, -9.7 | Giraffatitan、Kentrosaurus、Allosaurus tendagurensis | 陆 | A | Aberhan et al. 2002, Palaeogeogr Palaeoclimatol Palaeoecol 185:1；Rauhut 2011 |
| 洛里尼扬动物群（葡萄牙，晚侏罗） | 152–148 | -9.3, 39.2 | Allosaurus europaeus、Lourinhanosaurus、Dinheirosaurus | 陆 | A | Mateus 2006；Rauhut & López-Arbarello 2009 |
| 坦达古鲁骨床（坦桑尼亚，晚侏罗） | 152–148 | 39, -9.7 | bonebed 1–6、Giraffatitan | 陆 | A | Bussert et al. 2009, Palaeogeogr Palaeoclimatol Palaeoecol 271:1；Aberhan et al. 2002 |
| 坦达古鲁兽脚类（东非，晚侏罗） | 152–148 | 39, -9.7 | Ceratosaurus、Torvosaurus、Elaphrosaurus | 陆 | A | Rauhut 2011, Spec Pap Palaeontol 86:1 |
| 索伦霍芬始祖鸟（德国，晚侏罗） | 152–149 | 11, 48.9 | Archaeopteryx lithographica | 陆 | A | Wellnhofer 2009（Archaeopteryx: The Iconic Urvogel）；Rauhut et al. 2018 |
| 索伦霍芬潟湖（德国，晚侏罗） | 152–149 | 11, 48.9 | Leptolepides、Tharsis、Solnhofia | 陆 | A | Barthel et al. 1990；Keupp et al. 2007 |
| 洛里尼扬龟类与鳄类（葡萄牙，晚侏罗） | 152–148 | -9.3, 39.2 | Plesiochelys、Goniopholis、Atoposaurus | 陆 | B | Mateus 2006；Pérez-García et al. 2014 |
| 索伦霍芬翼龙（德国，晚侏罗） | 152–149 | 11, 48.9 | Rhamphorhynchus、Pterodactylus、Anurognathus | 陆 | A | Wellnhofer 1975；Frey et al. 2003 |
| 普卡东组（泰国，早白垩） | 150–130 | 101.5, 16.5 | Psittacosaurus、Siamosaurus、Phuwiangosaurus | 陆 | B | Buffetaut & Suteethorn 1999；Suteethorn et al. 2010 |
| 粪化石与胃内容物（多产地） | 150–66 | -108, 41 | bromalites、stomach contents、gastroliths | 陆 | B | Chin 2007；Qvarnström et al. 2016 |
| 政和动物群（福建政和，晚侏罗） | 150–148 | 118.8, 27 | Fujianvenator prodigiosus、Baminornis zhenghensis、teleosts | 陆 | A | Xu, L., Wang, M., Chen, R. et al. 2023, Nature, doi:10.1038/s41586-023-06513-7（Fujianvenator 与 Zhenghe Fauna，150–148 Ma）；Wang, M., Lloyd, G.T., Zhang, C. et al. 2025, Nature, doi:10.1038/s41586-024-08410-z（Baminornis zhenghensis） |
| 手取生物群（日本，早白垩） | 145–130 | 136.5, 36 | Fukuiraptor、Koshisaurus、Tetori Fish | 陆 | B | Azuma & Tomida 1995；Manabe et al. 2000 |
| 珀贝克灰岩（英国，最晚侏罗—最早白垩） | 145–140 | -2.1, 50.6 | Iguanodon、Nannosuchus、mammals | 陆 | A | Ensom 2002；Selden & Nudds 2012 |
| 布鲁姆足迹（西澳，早白垩） | 140–130 | 122.2, -17.9 | sauropod tracks、theropod tracks、ornithopod tracks | 陆 | A | Salisbury et al. 2016；Thulborn 1990 |
| 威尔登恐龙（英国—比利时，早白垩） | 135–128 | 0.5, 51 | Iguanodon、Baryonyx、Polacanthus | 陆 | A | Norman 1987；Benton & Spencer 1995（Fossil Reptiles of Great Britain） |
| 热河生物群（辽西—冀北，早白垩） | 135–120 | 121, 41.6 | Sinosauropteryx prima、Confuciusornis sanctus、Jeholornis prima | 陆 | A | Zhou, Z., Barrett, P.M. & Hilton, J. 2003, Nature 421: 807–814；Chang, S.-C., Gao, K.-Q., Zhou, C.-F. & Jourdan, F. 2017, Palaeogeogr. Palaeoclimatol. Palaeoecol. 487: 399–406；Zhou, Z. 2014, Natl Sci Rev 1: 543–559 |
| 热河鸟类（辽西，早白垩） | 131–120 | 121, 41.6 | Confuciusornis、Jeholornis、Sapeornis | 陆 | A | Zhou & Zhang 2006, Science 311:1123；Zhou 2014, Natl Sci Rev 1:559 |
| 热河鱼类（辽西，早白垩） | 131–120 | 121, 41.6 | Lycoptera、Peipiaosteus、Sinamia | 陆 | A | Grande 2013（The Lost World of Fossil Lake 同系列）；Zhou et al. 2003, Nature 421:807 |
| 热河埋藏学（火山灰快速埋藏） | 131–120 | 121, 41.6 |  articulated skeletons、soft tissue、melanosomes | 陆 | A | Pan et al. 2013, Nature 500:444（黑素体）；Zhou et al. 2003, Nature 421:807 |
| 热河年代学（40Ar/39Ar 与 U-Pb） | 131–120 | 121, 41.6 | sanidine 40Ar/39Ar、zircon U-Pb | 陆 | A | Swisher et al. 1999, Nature 400:58；He et al. 2004, Geol Mag 141:1（40Ar/39Ar） |
| 热河翼龙（辽西，早白垩） | 131–120 | 121, 41.6 | Jeholopterus、Nurhachius、Zhenyuanopterus | 陆 | A | Wang et al. 2005；Lü et al. 2010 |
| 角龙类亚洲起源与扩散（白垩纪） | 130–66 | 105, 44 | Psittacosaurus、Protoceratops、Triceratops | 陆 | A | Upchurch & Chiarenza 2024；You & Dodson 2004 |
| 拉斯奥亚斯生物群（西班牙，早白垩） | 130–125 | -2, 40.1 | Iberomesornis、Concornis、Europejara | 陆 | A | Sanz et al. 1988；Buscalioni & Fregenal 2010 |
| 戈壁恐龙足迹（蒙古，早白垩） | 130–100 | 104, 44 | Iguanodontipus、Grallator、Sauropodopus | 陆 | B | Ishigaki et al. 2009；Watabe et al. 2014 |
| 劳亚恐龙动物群（白垩纪） | 130–66 | 105, 44 | Ceratopsidae、Hadrosauridae、Tyrannosauridae | 陆 | A | Upchurch & Chiarenza 2024, Biol Lett 20:20240429；Weishampel et al. 2004（The Dinosauria, 2nd ed.） |
| 冈瓦纳恐龙动物群（白垩纪） | 130–66 | -49, -22 | Abelisauridae、Titanosauria、Carcharodontosauridae | 陆 | A | Novas 2009（The Age of Dinosaurs in South America）；Upchurch & Chiarenza 2024 |
| 白令陆桥（生物地理通道） | 130–66 | 170, 66 | Ceratopsidae、Hadrosauridae、Tyrannosauridae | 陆 | A | Upchurch & Chiarenza 2024, Biol Lett 20:20240429 |
| 韦塞克斯组（英国，早白垩） | 130–125 | -1.3, 50.7 | Neovenator、Iguanodon、Hypsilophodon | 陆 | A | Martill & Naish 2001；Benton & Spencer 1995 |
| 义县组生物群（辽西，早白垩） | 126–124 | 121, 41.6 | Yutyrannus、Jeholosaurus、Confuciusornis | 陆 | A | Zhou et al. 2003, Nature 421:807；Xu et al. 2012（Yutyrannus） |
| 热河同位素古温度（氧同位素） | 126–120 | 121, 41.6 |  vertebrate apatite δ18O、ostracod δ18O | 陆 | A | Amiot et al. 2011, Palaeogeogr Palaeoclimatol Palaeoecol 308:1 |
| 热河蜥蜴与两栖类（辽西，早白垩） | 126–120 | 121, 41.6 | Yabeinosaurus、Dalinghosaurus、Liaobatrachus | 陆 | B | Evans & Wang 2005；Gao & Chen 2004 |
| 朝阳蛋化石（辽西，早白垩） | 126–120 | 120.5, 41.5 | eggs with embryos、dendroolithid eggs | 陆 | B | Zhao et al. 2013；Wang et al. 2016 |
| 雪松山组（美国犹他，早白垩） | 125–98 | -110, 39 | Utahraptor、Falcarius、Gastonia | 陆 | A | Kirkland & Madsen 2007；Zanno & Makovicky 2011 |
| 九佛堂组生物群（辽西，早白垩） | 122–120 | 120, 41.5 | Microraptor、Jeholornis、Cathayornis | 陆 | A | Zhou 2014, Natl Sci Rev 1:559；Xu et al. 2017, Palaeoworld 26:1 |
| 泰坦龙类冈瓦纳扩散（白垩纪） | 120–66 | -68, -47 | Titanosauria、Saltasauridae、Lithostrotia | 陆 | A | Upchurch & Chiarenza 2024；Mannion et al. 2019 |
| 韩国晋州鸟足迹（早白垩） | 120–110 | 128, 35 | Koreanaornis、Jindongornipes | 陆 | B | Lockley et al. 2012；Kim et al. 2012 |
| 尤默拉组（澳东南，早白垩） | 120–110 | 143, -38.5 | Leaellynasaura、Atlascopcosaurus、Timimus | 陆 | B | Rich & Rich 1989；Herne et al. 2010 |
| 桑塔纳群生物群（巴西阿拉里皮，早白垩） | 115–110 | -39, -7.5 | Tapejara、Anhanguera、Cladocyclus | 陆 | A | Martill 2007（Santana Group）；Kellner 2002 |
| 桑塔纳翼龙（巴西，早白垩） | 115–110 | -39, -7.5 | Tapejara、Anhanguera、Tupuxuara | 陆 | A | Kellner 2002；Martill 2007（Santana Group） |
| 桑塔纳鱼群（巴西，早白垩） | 115–110 | -39, -7.5 | Cladocyclus、Vinctifer、Rhacolepis | 陆 | A | Martill 2007；Britto 2004 |
| 克洛弗利组（美国西部，早白垩） | 115–108 | -108, 44 | Deinonychus、Tenontosaurus、Sauroposeidon | 陆 | B | Ostrom 1969, Peabody Mus Bull 30；D'Emic et al. 2012 |
| 奥特韦群（澳大利亚维多利亚，早白垩） | 115–105 | 143.5, -38.8 | Leaellynasaura amicagraphica、Atlascopcosaurus loadsi、Timimus hermani | 陆 | B | Rich, T.H. & Vickers-Rich, P. 1989, Natl Geogr Res 5: 15–53；Rich, P.V., Rich, T.H., Wagstaff, B.E., Mason, J.M., Douthitt, C.B., Gregory, R.T. & Felton, E.A. 1988, Science 242: 1403–1406；Duncan, R.J., Evans, A.R., Vickers-Rich, P., Rich, T.H. & Poropat, S.F. 2021, J. Vertebr. Paleontol. 41: e1946551 |
| 皮耶特拉罗亚（意大利，早白垩） | 113–110 | 14.5, 41.3 | Scipionyx samniticus、fish、plants | 陆 | A | Dal Sasso & Signore 1998, Nature 392:383；Dal Sasso & Maganuco 2011 |
| 闪电岭生物群（澳东南，早白垩） | 110–100 | 148, -29 | Fulgurotherium、Koonwarria、Steropodon | 陆 | B | Kear 2016（Cretaceous Gondwanan vertebrates）；Rich et al. 2002 |
| 巴希诺山组（阿根廷，白垩纪） | 110–95 | -68.5, -43.5 | Titanosauria、Abelisauridae、crocodyliforms | 陆 | B | Coria et al. 2002；Novas 2009 |
| 巴哈里亚组脊椎动物群（埃及，晚白垩） | 100–94 | 28.9, 28.4 | Spinosaurus、Carcharodontosaurus、Aegyptosaurus | 陆 | A | Sereno et al. 1996, Science 272:986；Salem et al. 2016 |
| 凯姆凯姆组生物群（摩洛哥，晚白垩） | 100–94 | -4.2, 30.6 | Spinosaurus、Onchopristis、Alanqa | 陆 | A | Sereno et al. 1996；Cavin et al. 2010 |
| 温顿组脊椎动物群（澳中，晚白垩） | 100–95 | 143, -22 | Diamantinasaurus、Australovenator、Isisfordia | 陆 | A | Hocknull et al. 2009, PLoS ONE 4:e6196；Upchurch & Chiarenza 2024 |
| 凯姆凯姆脊椎动物（摩洛哥，晚白垩） | 100–94 | -4.2, 30.6 | Spinosaurus、Carcharodontosaurus、Rebbachisaurus | 陆 | A | Cavin et al. 2010, J Afr Earth Sci 57:1；Sereno et al. 1996 |
| 棘龙的水生适应（摩洛哥，晚白垩） | 100–94 | -4.2, 30.6 | Spinosaurus aegyptiacus | 陆 | A | Ibrahim et al. 2014, Science 345:1613；Ibrahim et al. 2020, Nature 581:67 |
| 中国白垩纪恐龙蛋（河南—广东） | 100–70 | 112, 33 | Macroelongatoolithus、Dendroolithus、Elongatoolithus | 陆 | A | Zhao et al. 2013；Wang et al. 2016（胚胎与蛋壳） |
| 二连组（内蒙古，晚白垩） | 100–85 | 112, 43.6 | Protoceratops、Pinacosaurus、Oviraptor | 陆 | B | Jerzykiewicz & Russell 1991；Currie 2016（Gobi 综述） |
| 瓦迪米尔克组（苏丹，晚白垩） | 100–95 | 27, 16 | Carcharodontosaurus、Spinosaurus、Rebbachisaurus | 陆 | B | Rauhut & Werner 1997；Sereno et al. 1996 |
| 包鲁群（巴西，晚白垩） | 90–70 | -49.5, -21.5 | Baurusuchus、Abelisauridae、titanosaurs | 陆 | B | Candeiro et al. 2006；Novas 2009 |
| 扎多赫塔组生物群（蒙古戈壁，晚白垩） | 85–75 | 105, 44 | Protoceratops、Velociraptor、Oviraptor | 陆 | A | Jerzykiewicz & Russell 1991；Loope et al. 1998 |
| 鸭嘴龙类跨白令扩散（晚白垩） | 80–66 | 101, 43 | Saurolophus、Edmontosaurus、Olorotitan | 陆 | A | Upchurch & Chiarenza 2024；Prieto-Márquez 2010 |
| 双药组（美国蒙大拿，晚白垩） | 80–74 | -112, 48.5 | Maiasaura、Troodon、Einiosaurus | 陆 | A | Horner & Makela 1979, Nature 282:296；Varricchio & Horner 1993 |
| 窃蛋龙巢（蒙古，晚白垩） | 80–70 | 101, 43.3 | Oviraptor、Citipati、embryos in eggs | 陆 | A | Norell et al. 1995, Nature 378:774；Clark et al. 1999 |
| 恐龙公园组（加拿大艾伯塔，晚白垩） | 77–74 | -111.5, 50.8 | Centrosaurus、Corythosaurus、Daspletosaurus | 陆 | A | Currie & Koppelhus 2005（Dinosaur Provincial Park）；Eberth 2005 |
| 南极半岛脊椎动物群（晚白垩） | 75–70 | -60, -64 | Antarctopelta、Trinisaura、Vegavis | 陆 | B | Francis et al. 2008；Clarke et al. 2005, Nature 433:305（Vegavis） |
| 马蹄谷组（加拿大，最晚白垩） | 73–68 | -112, 51.5 | Albertosaurus、Pachyrhinosaurus、Edmontosaurus | 陆 | A | Eberth & Currie 2010；Currie 2000 |
| 奈梅格特组生物群（蒙古，最晚白垩） | 72–68 | 101, 43 | Tarbosaurus、Saurolophus、Deinocheirus | 陆 | A | Jerzykiewicz & Russell 1991；Fanti et al. 2012 |
| 马埃瓦拉诺生物群（马达加斯加，最晚白垩） | 72–66 | 47, -16 | Majungasaurus、Rapetosaurus、Beelzebufo | 陆 | A | Krause et al. 2006, GSA Today；Samonds et al. 2012, PNAS 109:18625 |
| 哈采格岛（罗马尼亚，最晚白垩） | 72–66 | 22.9, 45.6 | Magyarosaurus、Zalmoxes、Struthiosaurus | 陆 | A | Benton et al. 2010, Palaeogeogr Palaeoclimatol Palaeoecol 293:289；Csiki-Sava et al. 2015 |
| 蒙特塞克（西班牙，最晚白垩） | 72–66 | 0.9, 42.1 | titanosaur eggs、crocodyliforms、charophytes | 陆 | B | Vila et al. 2011；López-Martínez 2000 |
| 拉梅塔组生物群（印度，最晚白垩） | 70–66 | 76, 23 | Rajasaurus、Isisaurus、Titanosaurus | 陆 | A | Khosla & Sahni 2003；Wilson et al. 2011 |
| 嘉荫组（黑龙江，最晚白垩） | 70–66 | 130.4, 48.9 | Charonosaurus、Mandschurosaurus | 陆 | B | Godefroit et al. 2000；Xing et al. 2012 |
| 地狱溪组脊椎动物群（美国，最晚白垩） | 68–66 | -107, 47 | Tyrannosaurus、Triceratops、Edmontosaurus | 陆 | A | Fastovsky & Bercovici 2016；Upchurch & Chiarenza 2024 |
| 维加鸟（南极，最晚白垩） | 68–66 | -57, -64 | Vegavis iaai | 陆 | A | Clarke et al. 2005, Nature 433:305 |
| 安祖（美国南达科他，早白垩） | 67–66 | -100.5, 45.5 | Anzu wyliei、Caudipteryx-like oviraptorosaurs | 陆 | B | Lamanna et al. 2014, PLoS ONE 9:e92022 |
| 塔尼斯化石层（美国，K-Pg 界线） | 66–66 | -100, 46.5 | sturgeon、paddlefish、theropod embryos | 陆 | B | DePalma et al. 2019, PNAS 116:11738 |

### 分工种文献

**圣玛丽亚组（巴西南部，晚三叠卡尼期）**（233–228 Ma）

- 年代｜Langer et al. 2018, Gondwana Res. 57: 133–140
- 恐龙｜Langer et al. 1999（Saturnalia）；Colbert 1970（Staurikosaurus）
- 基干蜥脚形类｜Cabreira et al. 2016, Curr Biol（Buriolestes）
- 岩相与组合带｜河泛平原红色泥岩（Alemoa 段，Hyperodapedon 组合带）

**伊斯基瓜拉斯托组（阿根廷，晚三叠）**（231–225 Ma）

- 年代与磁性地层｜Rogers et al. 1993, Science 260:794
- 恐龙｜Martinez et al. 2011, Science 331:206
- 古气候（碳同位素）｜Colombi et al. 2011

**钦利组生物群（美国西南，晚三叠）**（228–210 Ma）

- 地层与年代｜Riggs et al. 1996；Irmis 2005（Chinle 生物地层）
- 脊椎动物｜Colbert 1989；Nesbitt et al. 2007
- 古环境｜Trendell et al. 2013（古土壤与季节性问题）
- 区域对比｜Nesbitt et al. 2007（与南美 Ischigualasto 的对比）

**洛斯彩色生物群（阿根廷，晚三叠）**（226–213 Ma）

- 恐龙组合｜Sereno & Novas 1992；Novas 2009
- 年代与磁性地层｜Rogers et al. 1993, Science 260:794
- 古气候（碳同位素）｜Colombi et al. 2011
- 与北美的对比｜Nesbitt et al. 2007

**禄丰组（云南，早侏罗）**（201–190 Ma）

- 禄丰动物群原始描述｜Young 1951
- Lufengosaurus 头颅解剖｜Barrett et al. 2005, Zool J Linn Soc 145:1
- 基干蜥脚型类演化｜Langer et al. 2010, Biol Rev 85:55
- 中国早侏罗地层｜Young 1951

**恐龙全球分布（早—中侏罗）**（200–160 Ma）

- 恐龙总览｜Weishampel et al. 2004（The Dinosauria, 2nd ed.）
- 恐龙演化与灭绝｜Fastovsky & Weishampel 2005
- 恐龙古生物学教材｜Benton 2015（Vertebrate Palaeontology, 4th ed.）

**柯克帕特里克山（南极，早侏罗）**（199–196 Ma）

- Cryolophosaurus 原始描述｜Hammer & Hickerson 1994, Science 264:828
- 南极早侏罗脊椎动物群｜Smith et al. 2007
- 冈瓦纳早侏罗对比｜Sereno 1999, Science 284:2137
- 南极脊椎动物群｜Smith et al. 2007

**克拉伦斯组蛋窝（南非，早侏罗）**（196–190 Ma）

- 胚胎与发育｜Reisz et al. 2005, Science 309:761
- 群体巢址与归巢｜Reisz et al. 2012, PNAS 109:2424
- 胚胎后期发育（同步辐射扫描）｜Chapelle et al. 2020
- 风成环境与干旱化｜Bordy et al. 2020

**卡延塔组生物群（美国西南，早侏罗）**（195–183 Ma）

- 地层｜Harshbarger et al. 1957；Marsh & Rowe 2020
- 脊椎动物｜Rowe et al. 2011（Kayenta 综述）
- 似哺乳爬行类｜Jenkins et al. 1997（Kayentatherium）

**科塔组（印度，早侏罗）**（190–180 Ma）

- 印度早侏罗｜Bandyopadhyay et al. 2002
- 蜥脚类系统学｜Wilson 2002

**伊萨洛组（马达加斯加，中侏罗）**（170–160 Ma）

- 马达加斯加地层｜Coffin & Rabinowitz 1987, EPSL 84:1
- 蜥脚类系统学｜Wilson 2002

**沙溪庙组（四川自贡，中侏罗）**（168–160 Ma）

- 自贡动物群综述｜Dong et al. 1983
- 蜥脚类分类｜Upchurch et al. 2004（The Dinosauria）
- 蜥脚类系统学｜Wilson 2002, Zool J Linn Soc 136:217
- 中国中侏罗对比｜Upchurch et al. 2004（The Dinosauria）
- 自贡动物群｜Dong et al. 1983

**燕辽生物群（燕辽地区，中—晚侏罗）**（166–159 Ma）

- 年代｜Liu et al. 2012（道虎沟化石层 SHRIMP U-Pb，>161 Ma）
- 带羽毛恐龙｜Hu et al. 2009（Anchiornis）；Xu et al. 2011（Xiaotingia）
- 哺乳动物｜Luo et al. 2011, Nature 476: 442–445（Juramaia sinensis）
- 翼龙｜Lü, J., Unwin, D.M., Jin, X., Liu, Y. & Ji, Q. 2010, Proc R Soc B 277: 383–389（Darwinopterus）
- 植物｜Czekanowskia—Ginkgo 组合（燕辽植物群）

**石树沟生物群（新疆准噶尔，中侏罗）**（164–158 Ma）

- 地层与年代｜Eberth et al. 2001；Clark et al. 2004
- 兽脚类｜Xu et al. 2006, Nature 439:715（Limusaurus）
- 半水生哺乳｜Meng et al. 2006, Nature 444:889（Castorocauda）

**莫里森组脊椎动物群（美国西部，晚侏罗）**（155–148 Ma）

- 恐龙总览｜Foster 2007（Jurassic West）
- 年代学｜Kowallis et al. 1998, GSA Bull 110:1051
- 古土壤与气候｜Retallack 1997；Demko et al. 2004
- 植物群｜Parrish 1993, GSA Spec Pap 286
- 蜥脚类分类修订｜Tschopp et al. 2015, PeerJ 3:e857（Brontosaurus 复位）
- 与欧洲的对比｜Mateus 2006；Rauhut & López-Arbarello 2009

**莫里森年代（155–148 Ma）**（155–148 Ma）

- 40Ar/39Ar｜Kowallis et al. 1998, GSA Bull 110:1051
- 磁性地层｜Kowallis et al. 1998

**塞兰（法国，晚侏罗）**（155–152 Ma）

- 潟湖—台地环境｜Selden & Nudds 2012
- 翼龙｜Wellnhofer 1991

**坦达古鲁脊椎动物群（坦桑尼亚，晚侏罗）**（152–148 Ma）

- 骨床与沉积环境｜Bussert et al. 2009, Palaeogeogr Palaeoclimatol Palaeoecol 271:1
- 兽脚类｜Rauhut 2011, Spec Pap Palaeontol 86:1
- 蜥脚类（Giraffatitan）｜Taylor 2009, J Vert Paleontol 29:787
- 无脊椎与生物地层｜Aberhan et al. 2002
- 区域综述｜Aberhan et al. 2002（Tendaguru 专辑）

**洛里尼扬动物群（葡萄牙，晚侏罗）**（152–148 Ma）

- 动物群综述｜Mateus 2006
- 兽脚类｜Rauhut & López-Arbarello 2009
- 与莫里森的对比｜Mateus 2006；Foster 2007

**坦达古鲁骨床（坦桑尼亚，晚侏罗）**（152–148 Ma）

- 沉积环境｜Bussert et al. 2009, Palaeogeogr Palaeoclimatol Palaeoecol 271:1
- 无脊椎与生物地层｜Aberhan et al. 2002
- 骨床统计｜Heinrich et al. 2001

**坦达古鲁兽脚类（东非，晚侏罗）**（152–148 Ma）

- 兽脚类｜Rauhut 2011, Spec Pap Palaeontol 86:1
- 与莫里森、洛里尼扬的对比｜Rauhut 2011

**索伦霍芬始祖鸟（德国，晚侏罗）**（152–149 Ma）

- 始祖鸟总述｜Wellnhofer 2009（Archaeopteryx: The Iconic Urvogel）
- 新标本与羽毛｜Rauhut et al. 2018, Palaeontol Electron
- 潟湖环境｜Barthel et al. 1990；Keupp et al. 2007
- 鱼类与昆虫｜Arratia 1997；Grimaldi & Engel 2005
- 与热河的对比｜Xu et al. 2014, Science 346:1253293

**索伦霍芬潟湖（德国，晚侏罗）**（152–149 Ma）

- 潟湖环境｜Barthel et al. 1990；Keupp et al. 2007
- 鱼类｜Arratia 1997
- 无脊椎｜Schweigert 2007

**洛里尼扬龟类与鳄类（葡萄牙，晚侏罗）**（152–148 Ma）

- 龟类｜Pérez-García et al. 2014
- 鳄类｜Mateus 2006

**索伦霍芬翼龙（德国，晚侏罗）**（152–149 Ma）

- 翼龙总览｜Wellnhofer 1991
- 翼膜与毛｜Frey et al. 2003

**普卡东组（泰国，早白垩）**（150–130 Ma）

- 泰国恐龙｜Buffetaut & Suteethorn 1999
- 印支地层｜Suteethorn et al. 2010

**粪化石与胃内容物（多产地）**（150–66 Ma）

- 粪化石分类｜Chin 2007
- 胃内容物｜Qvarnström et al. 2016
- 方法学｜Chin 2007（bromalite 命名与判读）

**政和动物群（福建政和，晚侏罗）**（150–148 Ma）

- 地层与年代｜Xu et al. 2023, Nature（原位同位素测年；湖沼相黑色碳质泥岩与页岩，夹凝灰岩）
- 鸟翼类｜Xu et al. 2023, Nature（Fujianvenator prodigiosus）
- 鸟胸类与尾综骨｜Wang et al. 2025, Nature（Baminornis zhenghensis）
- 古环境｜Xu et al. 2023（真骨鱼、龟鳖类、离龙类同层，指示沼泽—湿地）

**手取生物群（日本，早白垩）**（145–130 Ma）

- 日本白垩脊椎动物｜Azuma & Tomida 1995
- 东亚对比｜Manabe et al. 2000

**珀贝克灰岩（英国，最晚侏罗—最早白垩）**（145–140 Ma）

- 早期哺乳｜Kielan-Jaworowska et al. 2004
- 鳄类与龟｜Benton & Spencer 1995

**布鲁姆足迹（西澳，早白垩）**（140–130 Ma）

- 足迹学方法｜Lockley & Meyer 1999
- 澳洲白垩脊椎动物｜Thulborn 1990

**威尔登恐龙（英国—比利时，早白垩）**（135–128 Ma）

- 鸟脚类｜Norman 1987
- 英国化石爬行类｜Benton & Spencer 1995

**热河生物群（辽西—冀北，早白垩）**（135–120 Ma）

- 综述｜Zhou, Z., Barrett, P.M. & Hilton, J. 2003, Nature 421: 807–814
- 年代｜Chang et al. 2017, Palaeogeogr. Palaeoclimatol. Palaeoecol. 487: 399–406（义县组 40Ar/39Ar 重校准，陆家屯 125.8–126.0 Ma）
- 早期年代学｜Swisher, C.C. et al. 1999, Nature 400: 58–61
- 被子植物｜Sun, G. et al. 2002, Science 296: 899（Archaefructus）
- 埋藏与色彩｜Pan, Y. et al. 2013, Nature 500: 444

**热河鸟类（辽西，早白垩）**（131–120 Ma）

- 中生代鸟类专著｜Chiappe & Witmer 2002（Mesozoic Birds: Above the Heads of Dinosaurs）
- 鸟类解剖与飞行｜Chiappe 2007（Glorified Dinosaurs）
- 羽毛与四翼阶段｜Xu et al. 2003, Nature 421:335

**热河翼龙（辽西，早白垩）**（131–120 Ma）

- 翼龙总览｜Wellnhofer 1991（The Illustrated Encyclopedia of Pterosaurs）
- 翼膜与毛｜Wang et al. 2002, Nature 414:399

**角龙类亚洲起源与扩散（白垩纪）**（130–66 Ma）

- 角龙类系统学｜You & Dodson 2004
- 生物地理｜Upchurch & Chiarenza 2024
- 早期分子｜Xu et al. 2006（Yinlong 相关讨论）

**拉斯奥亚斯生物群（西班牙，早白垩）**（130–125 Ma）

- 鸟类｜Sanz et al. 1988
- 化石库综述｜Buscalioni & Fregenal 2010

**戈壁恐龙足迹（蒙古，早白垩）**（130–100 Ma）

- 足迹学方法｜Lockley & Meyer 1999（Dinosaur Tracks and Other Fossil Footprints of Europe）
- 蒙古足迹组合｜Ishigaki et al. 2009

**劳亚恐龙动物群（白垩纪）**（130–66 Ma）

- 四科构成｜Weishampel et al. 2004（The Dinosauria, 2nd ed.）
- 分区证据｜Upchurch & Chiarenza 2024, Biol Lett 20:20240429
- 成因｜Upchurch & Chiarenza 2024（特提斯与赤道干旱带的双重隔离）

**冈瓦纳恐龙动物群（白垩纪）**（130–66 Ma）

- 四科构成｜Novas 2009（The Age of Dinosaurs in South America）
- 分区证据｜Upchurch & Chiarenza 2024
- 成因｜Upchurch & Chiarenza 2024（冈瓦纳内部经南极连通、与劳亚隔开）

**韦塞克斯组（英国，早白垩）**（130–125 Ma）

- 野火与炭屑｜Martill & Naish 2001
- 鸟脚类｜Norman 1987

**义县组生物群（辽西，早白垩）**（126–124 Ma）

- 鸟类与飞行起源｜Xu et al. 2014, Science 346:1253293
- 带羽毛恐龙｜Xu et al. 2012, Nature 484:92（Yutyrannus）
- 哺乳动物｜Ji et al. 2002, Nature 416:816；Hu et al. 2005, Nature 433:149
- 被子植物｜Sun et al. 2002, Science 296:899
- 昆虫｜Ren et al. 2010（Jehol insects 综述）
- 年代学｜Swisher et al. 1999, Nature 400:58；He et al. 2004, Geol Mag 141:1
- 古温度｜Amiot et al. 2011, Palaeogeogr Palaeoclimatol Palaeoecol 308:1
- 埋藏与软躯体｜Pan et al. 2013, Nature 500:444

**热河蜥蜴与两栖类（辽西，早白垩）**（126–120 Ma）

- 蜥蜴｜Evans & Wang 2005
- 蛙类｜Gao & Chen 2004

**朝阳蛋化石（辽西，早白垩）**（126–120 Ma）

- 蛋壳与胚胎｜Zhao et al. 2013
- 蛋化石与繁殖行为｜Wang et al. 2016

**雪松山组（美国犹他，早白垩）**（125–98 Ma）

- 地层与动物群｜Kirkland & Madsen 2007
- 镰刀龙类｜Zanno & Makovicky 2011

**九佛堂组生物群（辽西，早白垩）**（122–120 Ma）

- 反鸟类与今鸟型类｜Zhou & Zhang 2006, Science 311:1123
- 热河生物群综述｜Zhou 2014, Natl Sci Rev 1:559
- 燕辽—热河脊椎动物对比｜Xu et al. 2017, Palaeoworld 26:1
- 地层格架｜Zhou et al. 2003, Nature 421:807

**泰坦龙类冈瓦纳扩散（白垩纪）**（120–66 Ma）

- 泰坦龙系统学｜Mannion et al. 2019
- 冈瓦纳路线｜Upchurch & Chiarenza 2024
- 澳洲分子｜Hocknull et al. 2009, PLoS ONE 4:e6196

**韩国晋州鸟足迹（早白垩）**（120–110 Ma）

- 足迹｜Lockley et al. 2012；Kim et al. 2012
- 地层｜Kim et al. 2012（Jinju 组）

**尤默拉组（澳东南，早白垩）**（120–110 Ma）

- 极区恐龙｜Rich & Rich 1989
- 骨组织与生长｜Herne et al. 2010

**桑塔纳群生物群（巴西阿拉里皮，早白垩）**（115–110 Ma）

- 翼龙｜Kellner 2002；Martill 2007（Santana Group）
- 鱼群与埋藏｜Martill 2007；Britto 2004
- 地层与年代｜Martill 2007；Arai 2014
- 植物｜Mohr & Friis 2000
- 南美—非洲连接｜Cavin et al. 2010, J Afr Earth Sci 57:1

**桑塔纳翼龙（巴西，早白垩）**（115–110 Ma）

- 翼龙｜Kellner 2002；Martill 2007（Santana Group）
- 地层｜Martill 2007
- 与欧洲的对比｜Kellner 2002

**桑塔纳鱼群（巴西，早白垩）**（115–110 Ma）

- 桑塔纳鱼群｜Martill 2007；Britto 2004
- 化石库综述｜Selden & Nudds 2012（Evolution of Fossil Ecosystems）

**克洛弗利组（美国西部，早白垩）**（115–108 Ma）

- Deinonychus 原始描述｜Ostrom 1969, Peabody Mus Bull 30
- 蜥脚类｜D'Emic et al. 2012

**奥特韦群（澳大利亚维多利亚，早白垩）**（115–105 Ma）

- 动物群｜Rich, T.H. & Vickers-Rich, P. 1989, Natl Geogr Res 5: 15–53
- 古温度｜Rich, P.V. et al. 1988, Science 242: 1403–1406
- 层位与时代｜Eumeralla 组，Crybelosporites striatus 孢粉带（晚 Aptian—早 Albian）
- 鸟脚类修订｜Duncan et al. 2021, J. Vertebr. Paleontol. 41: e1946551

**皮耶特拉罗亚（意大利，早白垩）**（113–110 Ma）

- Scipionyx 原始描述｜Dal Sasso & Signore 1998, Nature 392:383
- 内脏与软组织专著｜Dal Sasso & Maganuco 2011
- 兽脚类系统位置｜Carrano et al. 2012, J Syst Palaeontol 10:211
- 台地环境｜Dal Sasso & Maganuco 2011

**闪电岭生物群（澳东南，早白垩）**（110–100 Ma）

- 澳洲白垩脊椎动物｜Kear 2016
- 单孔类｜Rich et al. 2002

**巴希诺山组（阿根廷，白垩纪）**（110–95 Ma）

- 泰坦龙系统学｜Wilson 2002
- 阿贝力龙｜Carrano et al. 2012

**巴哈里亚组脊椎动物群（埃及，晚白垩）**（100–94 Ma）

- 脊椎动物组合｜Sereno et al. 1996
- 地层与古环境｜Salem et al. 2016

**凯姆凯姆组生物群（摩洛哥，晚白垩）**（100–94 Ma）

- 脊椎动物组合｜Sereno et al. 1996, Science 272:986
- 鱼与鳄｜Cavin et al. 2010, J Afr Earth Sci 57:1
- 棘龙的水生适应｜Ibrahim et al. 2014, Science 345:1613；Ibrahim et al. 2020, Nature 581:67
- 沉积环境｜Sereno et al. 1996；Cavin et al. 2010

**温顿组脊椎动物群（澳中，晚白垩）**（100–95 Ma）

- 蜥脚类｜Hocknull et al. 2009, PLoS ONE 4:e6196
- 澳洲—南美路线｜Upchurch & Chiarenza 2024

**凯姆凯姆脊椎动物（摩洛哥，晚白垩）**（100–94 Ma）

- 脊椎动物｜Sereno et al. 1996, Science 272:986
- 鱼与鳄｜Cavin et al. 2010, J Afr Earth Sci 57:1
- 古环境｜Cavin et al. 2010（河流—三角洲）

**棘龙的水生适应（摩洛哥，晚白垩）**（100–94 Ma）

- 骨密度与尾部｜Ibrahim et al. 2014, Science 345:1613
- 2020 新标本｜Ibrahim et al. 2020, Nature 581:67
- 争论｜Hone & Holtz 2021（对水生结论的反驳）

**中国白垩纪恐龙蛋（河南—广东）**（100–70 Ma）

- 蛋壳分类｜Zhao et al. 2013
- 胚胎｜Wang et al. 2016
- 地层与古环境｜Zhao et al. 2013（红层、钙质结核）

**二连组（内蒙古，晚白垩）**（100–85 Ma）

- 戈壁分层框架｜Jerzykiewicz & Russell 1991
- 动物群组成｜Weishampel et al. 2004

**瓦迪米尔克组（苏丹，晚白垩）**（100–95 Ma）

- 北非对比｜Sereno et al. 1996, Science 272:986
- 兽脚类系统位置｜Carrano et al. 2012

**包鲁群（巴西，晚白垩）**（90–70 Ma）

- 鳄形类｜Candeiro et al. 2006
- 冈瓦纳对比｜Novas 2009

**扎多赫塔组生物群（蒙古戈壁，晚白垩）**（85–75 Ma）

- 地层与沉积相｜Jerzykiewicz & Russell 1991
- 风成沙丘与埋藏｜Loope et al. 1998
- 动物群｜Norell 2001（The Gobi Desert Dinosaurs）

**鸭嘴龙类跨白令扩散（晚白垩）**（80–66 Ma）

- 鸭嘴龙系统学｜Prieto-Márquez 2010
- 白令扩散｜Upchurch & Chiarenza 2024
- 东亚分子｜Godefroit et al. 2000（Charonosaurus）

**双药组（美国蒙大拿，晚白垩）**（80–74 Ma）

- 恐龙育幼与行为｜Horner 1999；Horner & Makela 1979
- 两药组地层｜Varricchio & Horner 1993
- 蛋与胚胎｜Horner 1999
- 兽脚类｜Varricchio & Horner 1993
- 火山灰年代｜Varricchio & Horner 1993

**窃蛋龙巢（蒙古，晚白垩）**（80–70 Ma）

- 孵卵姿势｜Norell et al. 1995, Nature 378:774
- 蛋与胚胎｜Clark et al. 1999

**恐龙公园组（加拿大艾伯塔，晚白垩）**（77–74 Ma）

- 沉积相与骨床｜Eberth 2005, Sediment Geol
- 角龙类演化｜Ryan & Evans 2005
- 专著｜Currie & Koppelhus 2005（Dinosaur Provincial Park）

**南极半岛脊椎动物群（晚白垩）**（75–70 Ma）

- 甲龙类｜Francis et al. 2008
- 南极鸟类｜Clarke et al. 2005

**马蹄谷组（加拿大，最晚白垩）**（73–68 Ma）

- 骨床与群居｜Eberth & Currie 2010
- 地层与年代｜Eberth & Currie 2010
- 动物群组成｜Weishampel et al. 2004（The Dinosauria, 2nd ed.）

**奈梅格特组生物群（蒙古，最晚白垩）**（72–68 Ma）

- 地层与沉积相｜Jerzykiewicz & Russell 1991
- 动物群｜Fanti et al. 2012；Funston et al. 2016
- 与扎多赫塔的对比｜Jerzykiewicz & Russell 1991

**马埃瓦拉诺生物群（马达加斯加，最晚白垩）**（72–66 Ma）

- 动物群总述｜Krause et al. 2006, GSA Today
- 印度—马达加斯加生物地理｜Samonds et al. 2012, PNAS 109:18625
- 恐龙｜Krause et al. 2006；Sampson et al. 2001
- 地层与年代｜Rogers et al. 2000

**哈采格岛（罗马尼亚，最晚白垩）**（72–66 Ma）

- 岛屿侏儒恐龙｜Benton et al. 2010, Palaeogeogr Palaeoclimatol Palaeoecol 293:289
- 特兰西瓦尼亚专著｜Weishampel & Jianu 2011（Transylvanian Dinosaurs）
- 区域综述｜Csiki-Sava et al. 2015

**蒙特塞克（西班牙，最晚白垩）**（72–66 Ma）

- 蛋窝｜Vila et al. 2011
- 轮藻与湖泊｜Martín-Closas 2000

**拉梅塔组生物群（印度，最晚白垩）**（70–66 Ma）

- 恐龙组合｜Khosla & Sahni 2003
- 泰坦龙系统学｜Wilson et al. 2011
- 德干火山与年代｜Schoene et al. 2019, Science 363:866

**嘉荫组（黑龙江，最晚白垩）**（70–66 Ma）

- 鸭嘴龙类｜Godefroit et al. 2000
- 东亚—北美对比｜Upchurch & Chiarenza 2024, Biol Lett 20:20240429

**地狱溪组脊椎动物群（美国，最晚白垩）**（68–66 Ma）

- 恐龙与地层｜Fastovsky & Bercovici 2016
- 孢粉与植物｜Nichols & Johnson 2008；Johnson 2002
- K-Pg 撞击｜Schulte et al. 2010, Science 327:1214
- 界线年龄｜Renne et al. 2013, Science 339:684
- 与亚洲的对比｜Upchurch & Chiarenza 2024, Biol Lett 20:20240429

**维加鸟（南极，最晚白垩）**（68–66 Ma）

- Vegavis 原始描述｜Clarke et al. 2005, Nature 433:305
- 南极古近纪鸟类｜Tambussi & Acosta Hospitaleche 2007

**安祖（美国南达科他，早白垩）**（67–66 Ma）

- 窃蛋龙类｜Lamanna et al. 2014, PLoS ONE 9:e92022
- 白令扩散｜Upchurch & Chiarenza 2024

**塔尼斯化石层（美国，K-Pg 界线）**（66–66 Ma）

- 原始报道｜DePalma et al. 2019, PNAS 116:11738
- 质疑（再搬运）｜During et al. 2022（对层位归属的讨论）
- 界线年龄｜Renne et al. 2013, Science 339:684

## 哺乳动物与似哺乳类（6 条）

| 名称 | Ma | 产地 | 代表类群 | 生境 | 级 | 出处 |
|---|---|---|---|---|---|---|
| 侏罗纪哺乳动物组合（东亚—欧洲） | 170–155 | 119, 41.5 | Juramaia、Castorocauda、Volaticotheria | 陆 | A | Luo et al. 2011, Nature 476:442（Juramaia）；Meng et al. 2006, Nature 444:889（Castorocauda） |
| 道虎沟蝾螈与哺乳（内蒙古，中侏罗） | 165–160 | 119, 41.5 | Chunerpeton、Volaticotherium、Castorocauda | 陆 | A | Gao & Shubin 2003, Nature 422:424；Meng et al. 2006, Nature 444:889 |
| 多瘤齿兽扩散（侏罗末—白垩） | 160–120 | -111, 36.5 | Multituberculata、Plagiaulacidae | 陆 | A | Kielan-Jaworowska et al. 2004（Mammals from the Age of Dinosaurs）；Luo 2007, Nature 450:1011 |
| 热河哺乳动物（辽西，早白垩） | 126–120 | 121, 41.6 | Repenomamus、Jeholodens、Zhangheotherium | 陆 | A | Ji et al. 2002, Nature 416:816（Eomaia）；Hu et al. 2005, Nature 433:149（Repenomamus） |
| 乌哈托勒戈德（蒙古，晚白垩） | 80–75 | 99.5, 43.2 | Kryptobaatar、Deltatheridium、Shuvuuia | 陆 | A | Norell et al. 1995, Nature 378:774；Kielan-Jaworowska et al. 2004 |
| 赫尔门察布（蒙古，晚白垩） | 75–70 | 99, 43.5 | Zalambdalestes、Multituberculata、Deltatheridium | 陆 | B | Kielan-Jaworowska et al. 2004；Wible et al. 2007 |

### 分工种文献

**侏罗纪哺乳动物组合（东亚—欧洲）**（170–155 Ma）

- 燕辽哺乳｜Luo et al. 2011, Nature 476:442（Juramaia）
- 半水生｜Meng et al. 2006, Nature 444:889（Castorocauda）
- 专著｜Kielan-Jaworowska et al. 2004

**道虎沟蝾螈与哺乳（内蒙古，中侏罗）**（165–160 Ma）

- 蝾螈｜Gao & Shubin 2003, Nature 422:424
- 滑翔哺乳｜Meng et al. 2006, Nature 444:889
- 年代与地层｜Liu et al. 2006；Xu et al. 2017

**多瘤齿兽扩散（侏罗末—白垩）**（160–120 Ma）

- 专著｜Kielan-Jaworowska et al. 2004
- 起源与扩散｜Luo 2007, Nature 450:1011
- 白令路线｜Upchurch & Chiarenza 2024, Biol Lett 20:20240429

**乌哈托勒戈德（蒙古，晚白垩）**（80–75 Ma）

- 戈壁考察综述｜Norell 2001（The Gobi Desert Dinosaurs）
- 哺乳动物专著｜Kielan-Jaworowska et al. 2004
- 戈壁考察｜Norell 2001（The Gobi Desert Dinosaurs）
- 哺乳动物｜Kielan-Jaworowska et al. 2004

**赫尔门察布（蒙古，晚白垩）**（75–70 Ma）

- 哺乳动物｜Kielan-Jaworowska et al. 2004
- 亚洲哺乳演化｜Wible et al. 2007

## 昆虫与琥珀生物群（11 条）

| 名称 | Ma | 产地 | 代表类群 | 生境 | 级 | 出处 |
|---|---|---|---|---|---|---|
| 道虎沟昆虫群（内蒙古，中侏罗） | 165–160 | 119, 41.5 | Kalligramma、Jurassipanorpa、Saurophthirus | 陆 | A | Ren et al. 2010；Huang et al. 2012（Saurophthirus） |
| 卡拉套（哈萨克斯坦，晚侏罗） | 152–148 | 70, 43.7 | Kalligramma、Mesohagla、Karataus | 陆 | A | Grimaldi & Engel 2005（Evolution of the Insects）；Zherikhin 2002 |
| 黎巴嫩琥珀生物群（早白垩） | 130–125 | 35.5, 34 | Lebanoraphidia、Archaeognatha、Araneae | 陆 | B | Azar et al. 2010；Grimaldi & Engel 2005（Evolution of the Insects） |
| 热河昆虫群（辽西，早白垩） | 126–120 | 120.5, 41.5 | Ephemeropsis、Coptoclava、Mesolygaeus | 陆 | A | Ren et al. 2010；Zhou et al. 2003 |
| 伊比利亚琥珀（早白垩） | 125–110 | -1.5, 42.5 | Alavesia、Iberomiris、Araneae | 陆 | B | Delclòs et al. 2007；Peñalver & Delclòs 2010 |
| 克拉图组（巴西阿拉里皮，早白垩） | 120–115 | -39.5, -7.1 | Crato insects、pterosaurs、gymnosperms | 陆 | A | Martill et al. 2007（The Crato Fossil Beds of Brazil）；Mohr & Friis 2000 |
| 法国夏朗德琥珀（森诺曼期） | 105–95 | -0.3, 45.7 | Parasitoid wasps、Springtails、Angiosperm pollen | 陆 | A | Perrichot et al. 2007；Girard et al. 2013 |
| 缅甸琥珀生物群（森诺曼期） | 100–94 | 96, 26 | Cretaceous ants、Feathered dinosaur tail、Parasitic wasps | 陆 | A | Xing et al. 2016, Curr Biol 26:R1001（恐龙尾羽）；Grimaldi & Engel 2005 |
| 缅甸琥珀蚂蚁（森诺曼期） | 100–94 | 96, 26 | Gerontoformica、Zigrasimecia、Cretaceous stem ants | 陆 | A | Barden & Grimaldi 2016, Curr Biol 26:1；Shi et al. 2012, Cretac Res 35:1（锆石 U-Pb 99 Ma） |
| 缅甸琥珀的年代（锆石 U-Pb 99 Ma） | 100–94 | 96, 26 | zircon U-Pb、palynology | 陆 | A | Shi et al. 2012, Cretac Res 35:1；Ross 2019（Burmese amber review） |
| 新泽西琥珀生物群（土伦期） | 94–90 | -74.5, 40.5 | Triprojectacites、Sphecomyrma、Cretaceous flowers | 陆 | B | Grimaldi & Engel 2005；Gandolfo et al. 1998 |

### 分工种文献

**道虎沟昆虫群（内蒙古，中侏罗）**（165–160 Ma）

- 昆虫群总览｜Ren et al. 2010
- 吸血跳蚤｜Huang et al. 2012（Saurophthirus）
- 蝾螈（标志化石）｜Gao & Shubin 2003, Nature 422:424
- 滑翔哺乳｜Meng et al. 2006, Nature 444:889
- 年代（道虎沟层 164–158 Ma）｜Liu et al. 2006；Xu et al. 2017

**卡拉套（哈萨克斯坦，晚侏罗）**（152–148 Ma）

- 昆虫群总览｜Grimaldi & Engel 2005
- 中亚侏罗纪昆虫｜Zherikhin 2002

**黎巴嫩琥珀生物群（早白垩）**（130–125 Ma）

- 昆虫｜Azar et al. 2010
- 琥珀综述｜Grimaldi & Engel 2005（Evolution of the Insects）
- 年代与产地｜Azar et al. 2010（Barremian 早期）

**热河昆虫群（辽西，早白垩）**（126–120 Ma）

- 昆虫群综述｜Ren et al. 2010
- 标志分子｜Zhou et al. 2003, Nature 421:807
- 与道虎沟的对比｜Xu et al. 2017, Palaeoworld 26:1

**伊比利亚琥珀（早白垩）**（125–110 Ma）

- 昆虫｜Delclòs et al. 2007；Peñalver & Delclòs 2010
- 年代｜Delclòs et al. 2007（Barremian）

**克拉图组（巴西阿拉里皮，早白垩）**（120–115 Ma）

- 克拉图专著｜Martill et al. 2007（The Crato Fossil Beds of Brazil）
- 昆虫与植物｜Grimaldi & Engel 2005
- 昆虫｜Grimaldi & Engel 2005
- 植物｜Taylor, Taylor & Krings 2009（Paleobotany）

**法国夏朗德琥珀（森诺曼期）**（105–95 Ma）

- 昆虫与花粉｜Perrichot et al. 2007
- 年代｜Girard et al. 2013

**缅甸琥珀生物群（森诺曼期）**（100–94 Ma）

- 年代（锆石 U-Pb）｜Shi et al. 2012, Cretac Res 35:1
- 琥珀生物群综述｜Ross 2019
- 蚂蚁｜Barden & Grimaldi 2016, Curr Biol 26:1
- 带羽毛恐龙尾｜Xing et al. 2016, Curr Biol 26:R1001
- 昆虫总览｜Grimaldi & Engel 2005（Evolution of the Insects）

**缅甸琥珀蚂蚁（森诺曼期）**（100–94 Ma）

- 蚂蚁｜Barden & Grimaldi 2016, Curr Biol 26:1
- 年代｜Shi et al. 2012, Cretac Res 35:1
- 琥珀群综述｜Ross 2019

**缅甸琥珀的年代（锆石 U-Pb 99 Ma）**（100–94 Ma）

- 锆石 U-Pb｜Shi et al. 2012, Cretac Res 35:1
- 孢粉佐证｜Ross 2019

**新泽西琥珀生物群（土伦期）**（94–90 Ma）

- 昆虫与花｜Grimaldi & Engel 2005
- 被子植物花粉｜Gandolfo et al. 1998
- 年代｜Grimaldi & Engel 2005（Turonian）

## 海生无脊椎动物（20 条）

| 名称 | Ma | 产地 | 代表类群 | 生境 | 级 | 出处 |
|---|---|---|---|---|---|---|
| 关岭生物群（贵州关岭，晚三叠卡尼期） | 234–230 | 105.5, 25.9 | Qianichthyosaurus zhoui、Guanlingsaurus liangae、Xinpusaurus suni | 海 | A | Wang, X., Bachmann, G.H., Hagdorn, H., Sander, P.M., Cuny, G., Chen, X., Wang, C., Chen, L., Cheng, L., Meng, F. & Xu, G. 2008, Palaeontology 51: 27–61, doi:10.1111/j.1475-4983.2007.00735.x；Li, C., Wu, X.-C., Rieppel, O., Wang, L.-T. & Zhao, L.-J. 2008, Nature 456: 497–501（Odontochelys） |
| 中生代海生爬行动物省 | 200–66 | 9, 47 | Ichthyosauria、Plesiosauria、Mosasaurs | 海 | B | Benson et al. 2014, Biol Rev 89:1；Kelley & Pyenson 2015 |
| 特提斯菊石区（侏罗纪） | 190–145 | 10, 45 | Phylloceras、Lytoceras、Desmoceras | 海 | A | Kauffman 1973（Cretaceous Boreal province）；Cecca 2002（Palaeobiogeography of the Jurassic） |
| 腕足类北方区与特提斯区 | 190–145 | 38, 54 | Rhynchonella、Terebratula、Septaliphoria | 海 | B | Ager 1965；Vörös 2005 |
| 波西多尼亚页岩（德国，早侏罗） | 183–180 | 9.5, 48.6 | Ichthyosaurus、Stenopterygius、Dactylioceras | 海 | A | Röhl et al. 2001, Palaeogeogr Palaeoclimatol Palaeoecol 165:1；Urlichs et al. 1994 |
| 阿纳巴尔（西伯利亚，中—晚侏罗） | 183–152 | 115, 71 | Boreal ammonites、bivalves、belemnites | 海 | B | Zakharov et al. 2003；Nikitenko et al. 2013 |
| 特提斯造礁珊瑚带（侏罗纪） | 175–150 | 25, 35 | Thecosmilia、Montlivaltia、Stylosmilia | 海 | B | Leinfelder et al. 2002；Kiessling 2001 |
| 侏罗—白垩纪珊瑚省 | 175–70 | 25, 35 | Thecosmilia、Montlivaltia、Rudists | 海 | B | Kiessling 2001, Geol Rundsch 90:1；Leinfelder et al. 2002 |
| 拉武尔特（法国，中侏罗） | 165–160 | 4.8, 44.8 | Romaleon、Vampyronassa、Proeryon | 海 | A | Charbonnier et al. 2010, Palaeontology 53:1；Vannier et al. 2003 |
| 基默里奇鱼群（英国，晚侏罗） | 157–150 | -2.5, 50.6 | Coccolepis、Hybodus、Leedsichthys | 海 | B | Martill 1986；Liston 2010 |
| 北方菊石区（晚侏罗） | 155–145 | 38, 54 | Amoeboceras、Cardioceras、Dorsoplanites | 海 | A | Kauffman 1973；Zakharov et al. 2003 |
| 斯瓦尔巴海洋爬行动物群（晚侏罗） | 152–148 | 15, 78 | Predator X (Pliosaurus funkei)、Ichthyosaurus、Kimmerosaurus | 海 | A | Hurum et al. 2012, Norwegian J Geol 92:1；Druckenmiller et al. 2012 |
| 努斯普林根（德国，晚侏罗） | 152–149 | 8.8, 48.1 | crinoids、sharks、pterosaurs | 海 | A | Schweigert 2007；Dietl & Schweigert 2001 |
| 坦达古鲁海相无脊椎（坦桑尼亚，晚侏罗） | 152–148 | 39, -9.7 | Nerinea、Trigonia、ammonites | 海 | A | Aberhan et al. 2002, Palaeogeogr Palaeoclimatol Palaeoecol 185:1 |
| 箭石组合（晚侏罗—早白垩） | 150–130 | 5, 47 | Hibolithes、Duvalia、Belemnopsis | 海 | B | Mutterlose & Wiedenroth 2008；Riboulleau et al. 2003 |
| 南方双壳类区（冈瓦纳东缘） | 140–100 | -60, -64 | Austral bivalves、Trigonia、Pectinidae | 海 | B | Crame 2000（Evolution of taxonomic diversity gradients）；Crame 2002 |
| 厚壳蛤礁省（白垩纪特提斯） | 130–70 | 15, 38 | Radiolites、Hippurites、Caprina | 海 | A | Skelton et al. 2003；Scott 2009（Rudist provinces） |
| 莱瓦镇（哥伦比亚，早白垩） | 130–125 | -73.5, 5.6 | Kronosaurus boyacensis、ammonites、fish | 海 | B | Páramo-Fonseca 2015；Etayo-Serna 1985 |
| Inoceramus 组合（白垩纪北方海） | 100–80 | -2.5, 50.6 | Inoceramus、Mytiloides、Cladoceramus | 海 | A | Crampton 2004；Sowerbutts 2003 |
| 西 interior 菊石（美国西部内陆，晚白垩） | 95–75 | -104, 44 | Baculites、Scaphites、Placenticeras | 海 | A | Kauffman et al. 1993；Landman et al. 2010 |

### 分工种文献

**关岭生物群（贵州关岭，晚三叠卡尼期）**（234–230 Ma）

- 地层与埋藏｜Wang et al. 2008（小凹组下段黑色页岩，卡尼期，最大海泛面）
- 海生爬行动物｜Wang et al. 2008（3 种鱼龙、4 种海龙、2 种楯齿龙）
- 海百合｜Wang et al. 2008（Traumatocrinus 附着浮木，首个假浮游生活型）
- 龟类起源｜Li et al. 2008, Nature 456: 497–501（Odontochelys semitestacea）

**中生代海生爬行动物省**（200–66 Ma）

- 分异度｜Benson et al. 2014, Biol Rev 89:1
- 分区｜Kelley & Pyenson 2015
- 成因｜Benson et al. 2014（科级共有、属级分化 → 过滤而非隔离）

**特提斯菊石区（侏罗纪）**（190–145 Ma）

- 菊石专著｜Arkell et al. 1957（Treatise on Invertebrate Paleontology, L）
- 侏罗纪菊石区｜Cecca 2002

**腕足类北方区与特提斯区**（190–145 Ma）

- 分区｜Ager 1965
- 界线｜Vörös 2005
- 与菊石区的关系｜Ager 1965（两者界线大致同沿 40°N）

**波西多尼亚页岩（德国，早侏罗）**（183–180 Ma）

- 缺氧事件与有机质｜Röhl et al. 2001
- 鱼龙与脊椎动物｜Urlichs et al. 1994
- 鱼龙类分类｜Maisch & Matzke 2000
- 菊石带｜Arkell et al. 1957（Treatise, L）
- 鱼龙类｜Maisch & Matzke 2000
- 缺氧事件｜Röhl et al. 2001

**阿纳巴尔（西伯利亚，中—晚侏罗）**（183–152 Ma）

- 北方海｜Zakharov et al. 2003
- 北极沉积｜Nikitenko et al. 2013

**特提斯造礁珊瑚带（侏罗纪）**（175–150 Ma）

- 礁相｜Leinfelder et al. 2002
- 分布与气候｜Kiessling 2001, Geol Rundsch 90:1
- 分类｜Arkell et al. 1957（Treatise, F 珊瑚部分）

**侏罗—白垩纪珊瑚省**（175–70 Ma）

- 礁相分布｜Kiessling 2001, Geol Rundsch 90:1
- 厚度带｜Leinfelder et al. 2002
- 界线｜Kiessling 2001（热带浅海带 20–35°）

**拉武尔特（法国，中侏罗）**（165–160 Ma）

- Lagerstätte 综述｜Charbonnier et al. 2010, Palaeontology 53:1
- 十足类软躯体｜Vannier et al. 2003
- 化石库对比｜Selden & Nudds 2012（Evolution of Fossil Ecosystems）
- 十足类软躯体｜Vannier et al. 2003

**基默里奇鱼群（英国，晚侏罗）**（157–150 Ma）

- 鱼类分类｜Liston 2010
- 陆架海环境｜Martill 1986

**北方菊石区（晚侏罗）**（155–145 Ma）

- 菊石带｜Arkell et al. 1957（Treatise, L）
- 北方区划分｜Kauffman 1973
- 俄罗斯台地序列｜Zakharov et al. 2003

**斯瓦尔巴海洋爬行动物群（晚侏罗）**（152–148 Ma）

- 上龙｜Druckenmiller et al. 2012；Knutsen et al. 2012
- 鱼龙｜Hurum et al. 2012, Norwegian J Geol 92:1
- 古环境｜Hurum et al. 2012（陆架泥岩、缺氧底水）

**努斯普林根（德国，晚侏罗）**（152–149 Ma）

- 海绵礁环境｜Schweigert 2007
- 与索伦霍芬对比｜Barthel et al. 1990

**坦达古鲁海相无脊椎（坦桑尼亚，晚侏罗）**（152–148 Ma）

- 海相夹层｜Aberhan et al. 2002
- 骨床沉积环境｜Bussert et al. 2009

**箭石组合（晚侏罗—早白垩）**（150–130 Ma）

- 箭石组合｜Mutterlose & Wiedenroth 2008
- 同位素古温度｜Riboulleau et al. 2003
- 分类｜Doyle 1994（Belemnitina 综述）

**南方双壳类区（冈瓦纳东缘）**（140–100 Ma）

- 纬度梯度｜Crame 2000（Evolution of taxonomic diversity gradients）
- 南方省｜Crame 2002
- 古温度｜Crame 2002（冷水省的同位素证据）

**厚壳蛤礁省（白垩纪特提斯）**（130–70 Ma）

- 厚壳蛤专著｜Skelton et al. 2003（Treatise 相关章节）
- 礁体分布与气候｜Kiessling 2001, Geol Rundsch 90:1

**莱瓦镇（哥伦比亚，早白垩）**（130–125 Ma）

- 蛇颈龙｜Páramo-Fonseca 2015
- 菊石带｜Arkell et al. 1957（Treatise, L）

**Inoceramus 组合（白垩纪北方海）**（100–80 Ma）

- 双壳类分带｜Crampton 2004
- 与特提斯的对比｜Sowerbutts 2003
- 古环境｜Jenkyns 2010, G3 11:Q03004（陆架缺氧与富有机质）

**西 interior 菊石（美国西部内陆，晚白垩）**（95–75 Ma）

- 菊石带精度｜Kauffman et al. 1993
- 海道水深｜Landman et al. 2010

## 微体化石（有孔虫、超微、放射虫、轮藻）（9 条）

| 名称 | Ma | 产地 | 代表类群 | 生境 | 级 | 出处 |
|---|---|---|---|---|---|---|
| 特提斯放射虫岩（侏罗纪） | 200–160 | 10, 40 | Panthellia、Hagiastrum、Tricolocapsa | 海 | A | Baumgartner 1987；Isozaki et al. 2010 |
| 放射虫分区（侏罗—白垩纪） | 200–100 | 21, 39 | Panthellia、Hagiastrum、Tricolocapsa | 海 | B | Baumgartner 1987；De Wever et al. 2001（Radiolarians in the Sedimentary Record） |
| 轮藻组合（晚侏罗—早白垩） | 150–130 | 5, 45 | Aclistochara、Porochara、Mesochara | 陆 | B | Martín-Closas 2000；Mojon 2002 |
| 介形虫 Cypridea 组合（全球，白垩纪） | 145–70 | 0, 45 | Cypridea、Darwinula、Ilyocypris | 陆 | A | Whatley 2008；Sames 2011 |
| 非海相介形虫分区（白垩纪） | 145–70 | 0, 45 | Cypridea、Theriosynoecum、Darwinula | 陆 | B | Whatley 2008；Sames 2011（Non-marine ostracods） |
| 轮藻分区（白垩纪） | 145–70 | 2, 45 | Atopochara、Clypeator、Porochara | 陆 | B | Martín-Closas 2000；Mojon 2002 |
| 钙质超微化石带（白垩纪） | 130–90 | 0, 45 | Watznaueria、Microrhabdulus、Eiffellithus | 海 | A | Bown & Young 1997（Calcareous Nannofossil Biostratigraphy）；Erba et al. 2004 |
| 白垩纪轮藻与介形虫（欧洲） | 130–100 | 2, 47 | Atopochara、Clypeator、Cypridea | 陆 | B | Martín-Closas 2000；Mojon 2002 |
| 浮游有孔虫分带（白垩纪） | 130–66 | 8, 44 | Rotalipora、Globotruncana、Hedbergella | 海 | A | Premoli Silva & Sliter 1999；Gradstein et al. 2020（Geologic Time Scale 2020） |

### 分工种文献

**特提斯放射虫岩（侏罗纪）**（200–160 Ma）

- 放射虫专著｜De Wever et al. 2001（Radiolarians in the Sedimentary Record）
- 特提斯硅质岩｜Baumgartner 1987

**放射虫分区（侏罗—白垩纪）**（200–100 Ma）

- 组合｜Baumgartner 1987
- 专著｜De Wever et al. 2001（Radiolarians in the Sedimentary Record）
- 成因｜Baumgartner 1987（深水隔开，不是浅海连通）

**轮藻组合（晚侏罗—早白垩）**（150–130 Ma）

- 轮藻专著｜Grambast 1974；Martín-Closas 2000
- 白垩纪轮藻带｜Mojon 2002

**介形虫 Cypridea 组合（全球，白垩纪）**（145–70 Ma）

- 介形虫专著｜Moore 1961（Treatise on Invertebrate Paleontology, Q）
- 非海相介形虫分区｜Whatley 2008

**非海相介形虫分区（白垩纪）**（145–70 Ma）

- 分区｜Whatley 2008
- 判别分子｜Sames 2011（Cypridea / Theriosynoecum）
- 成因｜Sames 2011（陆相盆地长期不连通）

**轮藻分区（白垩纪）**（145–70 Ma）

- 分区｜Martín-Closas 2000
- 判别分子｜Mojon 2002（Atopochara 组合）
- 成因｜Mojon 2002（淡水盆地隔离）

**钙质超微化石带（白垩纪）**（130–90 Ma）

- 超微化石生物地层｜Bown 1998（Calcareous Nannofossil Biostratigraphy）
- 白垩纪 NC 带｜Erba et al. 2004

**白垩纪轮藻与介形虫（欧洲）**（130–100 Ma）

- 轮藻｜Martín-Closas 2000
- 介形虫｜Mojon 2002
- 古环境｜Mojon 2002（淡水—微咸水湖泊）

**浮游有孔虫分带（白垩纪）**（130–66 Ma）

- 分带｜Premoli Silva & Sliter 1999
- 年表｜Gradstein et al. 2020（Geologic Time Scale 2020）
- 成因｜Premoli Silva & Sliter 1999（连通低纬大洋 + 稳定温跃层）

## 生物地理（17 条）

| 名称 | Ma | 两点（现代坐标） | 判据 | 级 | 出处 |
|---|---|---|---|---|---|
| 冈瓦纳植物群（Dicroidium） | 228–200 | — | 定性 | A | Anderson et al. 1999；Cantrill & Poole 2012, Biol Rev 87:1 |
| 纽瓦克—摩洛哥（CAMP 两半） | 228–201 | (-74.5,40.5)；(-6,32) | near 2600 km | A | Marzoli et al. 1999, Science 284:616；Jourdan et al. 2009, G3 10:Q11005 |
| Sibumasu—印支（中三叠世后合并） | 228–168 | (99,18)；(102,16) | near 1400 km | A | Metcalfe 2013, J Asian Earth Sci 66:1 |
| 西伯利亚—哈萨克（中亚拼合） | 228–183 | (100,55)；(70,48) | near 2600 km | B | Sengör et al. 1993；Zonenshain et al. 1990 |
| 坦达古鲁—莫里森—洛里尼扬同步 | 152–148 | — | 定性 | A | Mateus 2006；Rauhut & López-Arbarello 2009；v1 的 ev 条目已用同一批动物群 |
| 马达加斯加—非洲（Davie 走廊） | 150–120 | (47,-19)；(41,-20) | near 1600 km | B | Coffin & Rabinowitz 1987, EPSL 84:1；Reeves 2018 |
| 巴拉那—埃滕德卡（同一个大火成岩省） | 135–120 | (-52,-24)；(13,-21) | near 1600 km | A | Renne et al. 1992, EPSL 114:1；Peate 1997；Thiede & Vasconcelos 2010 |
| 热河—西伯利亚—日本交换 | 130–120 | — | 定性 | A | Xu et al. 2016（热河生物群综述）；Zhou 2014, Natl Sci Rev |
| 非洲—南美动物群分离 | 120–90 | — | 定性 | A | Sereno & Brusatte 2009；Arai 2014（南大西洋打开） |
| 海相双壳类区系（Inoceramid） | 120–66 | — | 定性 | B | Sowerbutts 2003；Crampton 2004（NZ） |
| 南极—澳洲（植物群与恐龙） | 120–66 | (145,-38)；(160,-77) | near 2600 km | A | Cantrill & Poole 2012, Biol Rev 87:1；Rich et al. 2002（澳洲恐龙）；Francis et al. 2008 |
| 印度—马达加斯加（玛君龙类） | 120–90 | (74,19)；(47,-19) | near 1600 km | A | Samonds et al. 2012, PNAS 109:18625；Storey et al. 1995, Nature 377:301 |
| 拉萨—羌塘（班公—怒江闭合后） | 120–100 | (91,29.6)；(88,33) | near 1200 km | B | Zhu et al. 2013；Yin & Harrison 2000 |
| 新西兰—南极（Gondwana 东缘） | 100–85 | (171,-43)；(160,-77) | near 3000 km | B | Mortimer et al. 2017, GSA Today 27:27；Gaina et al. 1998 |
| 南极—澳洲—新西兰植物群 | 90–66 | — | 定性 | A | Cantrill & Poole 2012, Biol Rev 87:1；Francis et al. 2008（南极白垩纪林） |
| 印度—马达加斯加动物群 | 70–66 | — | 定性 | A | Samonds et al. 2012, PNAS 109:18625；Krause et al. 2006, GSA Today |
| 印度—亚洲（66 Ma 尚未连通） | 70–66 | (74,19)；(88,27) | far 1500 km | A | Samonds et al. 2012；van Hinsbergen et al. 2012；Briggs 2003（印度—亚洲的"大漂流"） |

## 核对结果

* **距离判据**（`check_biogeo_vs_map.py`）：31 组，不符 5 组。判的是"两块该不该挨着"，不依赖绝对经度。
* **产地判据**（`check_biota_vs_map.py`）：642 组（陆生 467、海生 175），硬不符 1 组（100% 通过）。

不符的几条（都是"当时是海、我们画成陆"）：

| 条目 | Ma | 图上位置 | 期望 | 实际 |
|---|---|---|---|---|
| 西 interior 菊石（美国西部内陆，晚白垩） | 93 | (-68.4, 47.4) | marine | land |
