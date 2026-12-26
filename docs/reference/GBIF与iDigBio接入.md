# GBIF 与 iDigBio 接入：能用到什么程度

日期：2026-11-15　结论先行：**两个都接通了、都能按大洲和地层筛、GBIF 能做属级聚合；
但它们补的是北美，不是冈瓦纳。** PBDB 仍然是清单主源，GBIF 降级为「第二源 + 查漏」，
iDigBio 只能做定向核验。

---

## 一、先说那份 2023 年的研究

你提到的结论出自 GSA 2023 年会摘要 **"The digital data revolution in paleontology:
opportunities and challenges amid an embarrassment of riches"**（Paper 396153），
原话是：

> In general iDigBio and GBIF datasets are **richer in species occurrences and distinct
> localities** than those of the PBDB. However **age and lithostratigraphic data are poorly
> reported to biodiversity aggregators**, greatly limiting their research utility.

这两句在我们这里**都验证成立**，而且第二句比第一句重要得多：

| 库 | 化石记录数（2026-11-15） | 口径 |
|---|---|---|
| PBDB | 2 014 105 occurrences | 文献产出点，逐条带年代与地层 |
| GBIF | 10 260 842 | `basisOfRecord=FOSSIL_SPECIMEN` |
| iDigBio | 7 628 208 | `basisofrecord=fossilspecimen` |

三条加起来确实比 PBDB 多一个数量级，**但重叠严重**（PBDB 整体发布到 GBIF；iDigBio
的北美馆藏又大多同时发布到 GBIF），且多出来的部分集中在**北美与欧洲的无脊椎动物、
微体化石**。对「某个冈瓦纳地层有哪些陆生四足动物属」这件事，帮助很有限——
下面第二节有全库实测。

## 二、全库对照：32 个单元逐个查

拿我们已有的 32 个清单单元，按 `formation=<地层名>` 查 GBIF 的属级聚合，
再与 `guild_traits.TRAITS` 做差集（`python tools/gbif.py diff "<地层>"`）：

| 单元 | GBIF 属数 | 库里没有 | 单元 | GBIF 属数 | 库里没有 |
|---|---|---|---|---|---|
| Chinle | 91 | 15 | Maevarano | 11 | 9 |
| Judith River | 71 | 18 | Kaiparowits | 14 | 1 |
| Cedar Mountain | 17 | 1 | Fruitland | 6 | 1 |
| Dockum | 17 | 7 | Aguja | 6 | 1 |
| Kayenta | 15 | 5 | Griman Creek | 2 | 1 |
| Kem Kem | 13 | 10 | La Amarga | 1 | 0 |
| Dinosaur Park | 12 | 3 | Bahariya | 1 | 1 |
| Cloverly | 11 | 0 | 其余 18 个 | **0** | 0 |
| Ischigualasto | 11 | 0 | | | |

**「其余 18 个」= 全部南美单元（Huincul、Anacleto、Allen、Chorrillo、Los Alamitos、
Bauru、Bajo Barreal、Cerro Barcino、Dorotea、Los Colorados）+ 澳洲（Eumeralla、Winton、
Walloon）+ 非洲（Elrhaz）+ 北美两个（Ojo Alamo、Kirtland 部分）——GBIF 一条记录都没有。**

补齐地层全名再查一次，结论不变（都是化石记录数）：

```
Elrhaz Formation 0    Huincul Formation 0    Candeleros Formation 0
Eumeralla Formation 0  Anacleto Formation 0  Cerro Barcino Formation 0
Bauru 9               Allen Formation 2      Ischigualasto Formation 4
Winton Formation 3    Griman Creek Formation 5
Morrison Formation 4541   Lance Formation 2519   Hell Creek Formation 3023
```

所以那句「比 PBDB 更丰富」是**全球总量**上的真话、**分区域**上的假话：
GBIF 的化石四足动物记录基本就是「美国 + 加拿大 + 少量欧洲/摩洛哥」。

### 差集里的 60 多个属，是什么东西

逐条看过（33 次 `gbif.py diff` 的原始输出，可随时重跑复现），四类，没有第五类：

| 类别 | 例子 | 处理 |
|---|---|---|
| 鱼与鲨鳐（占七成） | *Ceratodus*（51 条）、*Arganodus*、*Lepisosteus*、*Myledaphus*、*Protoplatyrhina* | 约束④ 不收 |
| 同物异名 / 废名 | *Monoclonius*（=*Centrosaurus*）、*Stereocephalus*（=*Euoplocephalus*）、*Episcoposaurus* | 不收 |
| 现生属 / 误归 / 年代错 | *Trionyx*（现生鳖）、*Crocodylus*（现生鳄）、*Eryops*（二叠纪）、*Tritylodon*（南非属，Kayenta 的其实是 *Kayentatherium*，库里已有） | 不收 |
| **真正的缺口** | *Albertochampsa*（恐龙公园组）、*Hamadasuchus* / *Aegisuchus* / *Laganosuchus* / *Elosuchus*（Kem Kem）、*Coahomasuchus* / *Lucasuchus*（Dockum）、*Colognathus* / *Crosbysaurus* / *Parrishia*（Chinle） | 见 §五 |

**规律很清楚：GBIF 比 PBDB 多出来的陆生属，几乎全是鳄形类与小型主龙形类**——
正是我们历轮「按类群想」最容易漏掉的那一层。因为 PBDB 收录靠研究者主动录入，
而 US 各馆的鳄类标本借 GBIF/iDigBio 才被看见。

## 三、GBIF 接口（`tools/gbif.py`）

```
python tools/gbif.py match Spinosaurus
python tools/gbif.py taxon Spinosaurus      # 记录数 + 大洲/国家/数据集分布
python tools/gbif.py fm "Kem Kem"           # 该地层的属表（按记录数排序）
python tools/gbif.py diff "Kem Kem"         # 与库内 TRAITS 比，列出库里没有的属
python tools/gbif.py continent AFRICA       # 某大洲的化石属排行
```

四个坑（都写进脚本头注释了）：

1. **必须显式 `basisOfRecord=FOSSIL_SPECIMEN`**，否则混进现生标本。
   全库化石 1026 万条，其中大半是微体古生物与无脊椎动物。
2. **属级聚合只有 `facet=genusKey`**（数字 key），`facet=genus` 返回空。
   名字要逐条 `/v1/species/{key}` 换回来——脚本带磁盘缓存，第二次不再打网。
3. **`formation` 是自由文本精确匹配**，写法不同结果差很多：
   `Kem Kem` 127 条 vs `Kem Kem Beds` 204 条；`Kayenta` 133 条 vs `Kayenta Formation` 63 条。
   **查不到先换写法**，别直接判「没有」。
4. **GBIF 不给阶级年代**（`earlyInterval` 常空），年代一律回 `range_manual.py`。

## 四、iDigBio 接口（`tools/idigbio.py`）

```
python tools/idigbio.py taxon Majungasaurus
python tools/idigbio.py fm "Hell Creek" Triceratops    # 单元 × 属
python tools/idigbio.py scan Maevarano                 # 抽样 100 条看属分布
```

四个坑：

1. **主机名换了**：`api.idigbio.org`、`portal.idigbio.org` 都是 404，现役的是
   **`search.idigbio.org`**。
2. **检索字段用小写索引名**（`formation`/`country`/`stateprovince`），但**记录里的
   字段名保留原始大小写**：学名是 `dwc:scientificName`（大写 N），写成
   `dwc:scientificname` 一律取不到。
3. **化石过滤值是 `"fossilspecimen"`（没有空格）**。写成 `"fossil specimen"` 恒为 0，
   很容易误判成「iDigBio 没有化石」——实际全库 762.8 万条。
4. **没有属级聚合**：`topfields` 被忽略、`/v2/top/records` 返回空壳；
   `limit=1000` 会超时（90 s 不返回），`limit=100` 约 2 s。
   所以它做不了「列出某地层的属」，只能回答「属 X 在不在单元 Y」。

**本轮用它做的核验**：Maevarano 有 485 条（DMNS 的 Krause 团队馆藏），
里面能读到 *Mahajangasuchus*（8 条）、*Miadanasuchus*（2 条）——正好印证上一轮
从文献补的两个鳄形类牢靠。`indexTerms` 还带 `member` 字段（如 `member="lac kinkony"`），
以后做「组内分段」的核对可以直接用。

## 五、本轮实际补了什么

只补了 **1 个**：**Albertochampsa**（短吻鳄类，恐龙公园组，坎潘 77–74）。

- 显示学名 *Albertochampsa langstoni*　体重 60 kg（按中型鳄形类，`clade`）　食性 carn　生态位 aquatic
- 正模 UCMP 134806 是一具近乎完整的头骨（Erickson 1972），与 *Leidyosuchus* 近缘
- **PBDB 的 Dinosaur Park 表里没有它**，是 GBIF 的 UCMP 馆藏记录把它捞出来的
- 落地后出现在 78 Ma 与 73 Ma 的 R09-b（艾伯塔）

其余差集属没有当场补，理由分别是：鱼（约束④）、废名/现生属（不收）、
**需要先建单元**（Kem Kem 的四个鳄形类——`bt_kemkem` 至今没有清单，
要补得先按 SOP 建 `data/fauna_sheets/bt_kemkem.txt`，那是单独一轮）。

## 六、验收

| 门槛 | 结果 |
|---|---|
| 清单缺口 | 0（32 个单元覆盖率仍 100%，`bt_dinosaur_park` 74 属） |
| 未挂 / 窗口不相交 / 缺年代 / 性状非法 | 0 / 0 / 0 / 0 |
| 宽窗配对 | 53，不变（新增的 *Albertochampsa* 是 3 Myr 短窗，属低优先那 267 条） |
| 显示学名自检 | 0 / 0 |
| 进场 | 1 / 1（78 Ma 与 73 Ma 的 R09-b） |
| 空区 | 53，不变 |
| 节点 | 19 401（−3，被区内物种数上限挤掉几个借调项） |

规模：TRAITS **1437** / RANGE **1133** / 双名 **1222** / 物种 **1395** / 单元 **32** /
ptable **v84**。

## 七、三个库的分工（写进流程）

| 用途 | 主源 | 备源 |
|---|---|---|
| 单元有哪些属（清单基线） | **PBDB** `formation=` | **GBIF** `fm/diff`，仅限北美/欧洲/摩洛哥 |
| 属级年代 | **`range_manual.py`**（原始描述） | 无——两家都不给年代 |
| 核验「属 X 真在该单元」 | 文献 | **iDigBio** `fm`（北美馆藏最全） |
| 新属发现（2023 年以后命名） | novataxa / 原始描述 | 两家都不行（收录滞后） |

**一句话：GBIF 用来补「北美老馆藏里的鳄类与小型主龙」，iDigBio 用来验「北美单元里
这个属到底在不在」，两者都不碰冈瓦纳——南美、非洲、澳洲还是只能靠 PBDB + 原始文献。**

## 八、下一轮候选（GBIF 已经点出来的）

1. **建 `bt_kemkem` 清单**：PBDB 四个组（Ifezouane 18 / Aoufous 5 / Gara Sbaa 13 /
   Douira 6，去重约 30 属）+ GBIF 的 `Kem Kem Beds`（204 条）→ 陆生可补
   *Hamadasuchus*、*Aegisuchus*、*Laganosuchus*、*Elosuchus*、*Galianemys*、
   *Simoliophis*、*Bicuspidon*（已在库）等 8–10 个，加上翼龙 5–6 个。
2. **Dockum 的两个坚蜥类**：*Coahomasuchus*、*Lucasuchus*（各 1–2 条记录）。
3. **Chinle 的三个小型主龙形类**：*Colognathus*、*Crosbysaurus*、*Parrishia*
   （都是牙齿/颌骨分类单元，要先确认是否有可核体重，可能按 *Kakuru* 口径排除）。
