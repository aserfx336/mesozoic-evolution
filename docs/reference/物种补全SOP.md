# 物种补全 SOP（v1.1，2026-11-15 定稿；v1.1 把「显示学名」升为第五项必备字段）

这份文件是流程契约。以后每一轮"补物种"都必须按它走，不许凭记忆、按类群扫维基。
偏离流程的产出视为无效。

---

## 0. 旧流程为什么失败

前八轮的实际做法是：**按类群想 → 搜维基词条 → 加属 → 挂生物群**。四个结构性缺陷：

| 缺陷 | 后果 |
|---|---|
| 维基是**沉淀存量**，更新滞后 1–2 年 | 2024 年后的新种几乎全漏（Joaquinraptor、Tametara、Navaornis 都是第九轮才补进来） |
| 按**类群**搜，不按**产地单元**搜 | 冷门类群（龟、鳄、蛇、哺乳类）系统性缺失；同一层位的其余动物永远想不起来 |
| 没有**清单基线**，不知道"应该有多少" | 补了半天无法判断是否补全，也无法复现 |
| 加完不检查**是否真的进场** | 38 个属挂在错误的生物群上，永远不出现（Ischigualastia 挂到洛斯彩色组，231–229 Ma 全部落空） |

结论：搜索的目标不是"再想几个名字"，而是**建立可核对的清单差集**。

---

## 1. 六步流程（每轮固定）

### 第 1 步：列单元
把 228–66 Ma 切成**化石单元**（组/群/产地），不是切类群。每个单元一行：
`unit_id / 中文名 / 年代窗口 / 古地理区 / 代表文献`。

判据：有陆生或空中脊椎动物实体化石、年代窗口与 228–66 Ma 相交。
一个组跨两个阶就按段拆（例：Candeleros 99–96 与 Huincul 97–94 合成一个单元但两者年代各写）。

### 第 2 步：抄清单（**逐字**，不改写）
为每个单元建 `data/fauna_sheets/<unit_id>.txt`，头部写来源、年代、区，
正文把该单元**最新一份综述或动物群表**的属名逐行抄下来。

- 一个单元一份清单，**不许两个组混一份**（混了就没法判断该挂哪个生物群）
- 头部字段：`unit / zh / ma / region / source / note`；非本地单元加 `scope: non-local`
- `indet. / cf. / sp. / ?` 一律不抄（无法入库），但要在 `# note` 里记一句"另有 N 条未定属记录"
- 超出范围的（淡水鱼、海生爬行类、现生属）前面加 `~`，只作记录不入库
- 来源必须是**最新**的：综述 > 地层专论 > 新种索引站 > 维基动物群表

### 第 3 步：跑差集
```
python tools/species_audit.py
```
输出五类问题，全部要清零：

1. 清单里有、库里没有的属 → **要补**
2. 有性状有年代但没挂任何生物群 → 永不进场，**要挂**
3. 属区间与所挂生物群窗口不相交 → 挂错了，**要改挂**
4. 有性状但缺独立年代 → **要补年代**
5. 单元覆盖率 < 100%

### 第 4 步：核证每个新属
五件事，缺一不可：

| 字段 | 要求 | 禁止 |
|---|---|---|
| 年代 | 属级区间 `[lo, hi]`，写进 `range_manual.py`，附**原始描述或最新修订**的引文 | 从生物群 `ma` 反推；从相邻属外推 |
| 食性 | `herb/carn/insect/pisc/omni`，按**解剖证据**（齿列、胃内容物、颌关节） | 按类群默认值批量赋 |
| 体重 | 成年均值，两位有效数字 | 取最大标本；`%d` 截断小数（踩过：0.2 kg 被写成 0，`0**负指数` 直接崩） |
| 生态位 | `aquatic/volant/arboreal/burrow/nocturnal` 仅在**有直接证据或强类群推断**时标 | 见水生就标 aquatic |
| 显示学名 | 模式种双名写进 `tools/type_species.py`；查不到就留空并在报告里说明（§2.2） | 按最知名种填；无据硬凑；照抄页面错拼 |

### 第 5 步：挂靠（三处同写）
```
biota_catalog.json      taxa 里加属名
biota_regions_v1.json   at = [帧, 区号, 方法, 距离, 经度, 纬度]
region_map_v1.json      region['bio'] 追加 [biota_regions 序号, "in", 0, lon, lat]
```
新单元另需在 catalog 建条目。**索引指向 biota_regions 的序号，不是 catalog 的序号**（踩过）。

挂完立刻跑 `species_audit.py --fix`：它按清单把属补挂到该单元的生物群，不靠手写。

### 第 6 步：验收（不过不许交付）

| 门槛 | 判据 |
|---|---|
| 年代越界 | 0（容差 = 半帧 2.6 Myr，逐节点双向核验） |
| 帧外属 | 0（`hi − 2.5 > 228` 的属一律删，原文存档到 `docs/帧外物种存档.md`） |
| 缺口报告 | 前五类全空，覆盖率 100% |
| 解绑检查 | 宽窗（>10 Myr）配对 **0**；低优先条目逐条抽查过 |
| 五字段 | 性状非法 **0**；新属的年代/食性/体重/生态位均有引文，显示学名有双名或写明留空理由 |
| 进场率 | 新增属 ≥ 85% 实际出现在至少一帧；未进场的必须在报告里点名并说明是被物种数上限截掉 |
| 空区 | 不得比上一轮增加 |
| 非本地 | 单独成表，不与本地覆盖率混算 |
| 中文名 | 查不到主流译名就留空，不许按词源硬造 |
| 显示学名 | 本轮新增属 **100%** 有双名或已写明留空理由；全局覆盖率不得低于上一轮 |
| 学名自检 | `type_species.py` 两项自检均为 0：学名首词 ≠ 属名、学名对应的属不在库内 |

---

## 1.5 四条硬约束（每轮逐条过，缺一条就不许交付）

### 约束一：五个字段必须来自文献，一个都不能省

每个新属入库时必须同时具备下列五项，且每项都能追到出处：

| 字段 | 落地位置 | 判据 | 反例 |
|---|---|---|---|
| **生存年代** `[lo, hi]` | `range_manual.py` | 原始描述或最新修订给出的属级区间 | 抄生物群的 `ma`；按"同层位其他属"外推 |
| **食性** | `TRAITS[g][2]` | 齿列形态、颌关节、胃内容物、粪化石 | 兽脚类一律 carn、鸟脚类一律 herb |
| **体重** | `TRAITS[g][1]` | 成年个体均值，两位有效数字 | 取最大标本；估不出来就按最近缘属标 `clade` 而不是留空 |
| **特殊生态位** | `ECONICHE` | 骨骼形态（内耳、肢骨比例、皮膜印痕）+ 沉积环境 | 见"水"就标 aquatic；见"翼"就标 volant 不看证据 |
| **显示学名** | `tools/type_species.py` | 该属的模式种双名（详见 §2.2） | 按"最知名种"填；没有可靠模式种硬凑一个；照抄页面错拼 |

生态位只在**有直接证据或强类群推断**时才写，可叠加：`aquatic / volant / arboreal / burrow / nocturnal`。
没有证据就不写——空着比写错好，写错会直接改掉竞争与灭绝模型的结果。

审计工具第七类检查前四项的取值合法性（食性、觅食层、可靠度、体重必须为正）；
显示学名由 `tools/type_species.py` 的自检兜底（学名首词必须等于属名、属必须在库内）。
字段齐全但取值可疑的，由人工在报告里点名。

**显示学名和另外四项一样，是入库时就要一并写的，不是事后补的装饰。**
新属加进 `guild_traits.py` 的那一次提交里，`type_species.py` 就要有对应条目，
或者有明确的"留空理由"（§2.2 五条口径）。

### 约束二：进场退场时间与生物群**解绑**

- 属的进场（hi）与退场（lo）**只用属级区间**，与它挂在哪个生物群、那个生物群的 `ma` 是多少**无关**。
- 同一个属挂多个生物群时，仍然只有**一份**区间。生物群只回答"它在哪儿"，不回答"它活多久"。
- 生物群 `ma` 只是地理锚点，用于把 taxa 放到帧上；禁止反向拿它当属年代。

**可执行判据**：`species_audit.py` 第六类会列出"属区间与所挂生物群 `ma` 逐位相同"的配对。

| 分级 | 判据 | 处理 |
|---|---|---|
| 高优先 | 生物群窗口 **> 10 Myr** 且区间完全相同 | 几乎不可能是巧合，必须回原始描述改掉 |
| 低优先 | 窗口 ≤ 10 Myr | 该属仅产自该组时相同区间正常，逐条抽查 |

截至 2026-11-15：南美七个单元**宽窗 0 例**；全库 53 例宽窗全部落在早期中国区块（`bt_cn_*`）
与北美两个单元，列入后续轮次逐条修正，不许留着当"已解绑"。

### 约束三：不是本地的物种，照实收，但必须标出来

找到的属如果不属于当前单元/地区（例如核对南美时顺手查到的北美、南非、欧洲属），
**照样入库**，但遵守三条：

1. 清单文件头加 `# scope: non-local`，报告里单列一行，不与本地单元混算覆盖率
2. 地理锚点必须是它**真实的产地单元**，不许挂到附近"差不多"的生物群上凑数
3. 年代仍按它自己的原始描述写，不受宿主单元影响

反之，**超出玩法范围的不加**：淡水鱼、海生爬行类（蛇颈龙、沧鱼龙、沧龙）、现生属
（如延续至今的 *Calyptocephalella*）、以及生存区间整体落在 228–66 Ma 之外的属。
清单里用 `~` 前缀记一笔，报告里注明"按范围排除"，不入库。

### 约束四：一次只动一个单元

改数据的最小单位是**单元**，不是"类群"也不是"整库"。一个单元改完立刻跑
`species_audit.py` + `guild.py`，确认没有把别处的窗口带歪，再动下一个。
跨单元批量改年代是历次事故的来源（例：`bt_lago_colhue` 从 75–70 改到 75–66，
必须同时核该组全部属的区间）。

---

## 2. 来源分级

| 级 | 来源 | 用法 |
|---|---|---|
| **S** | **PBDB（Paleobiology Database）** `tools/pbdb.py` | **清单的唯一主源**。`formation=X` 一次拉全表，比维基动物群表全 3–10 倍；属级首末现取全球 max(eag)/min(lag)。详见 `docs/PBDB与GBDB接入.md` |
| **A** | `novataxa.blogspot.com`、原始描述论文、Ameghiniana / JSAMES / Cretaceous Research 目录 | **必查**。按"年 + 地区"检索，抓 1–2 年内的新种 |
| **B** | 地层专论、`dinodata.de`（按年归档新种 PDF）、`dinossaurosesquecidos.com`（巴西逐属长文）、`dinochecker`（属级年代） | 核证与补年代 |
| **C** | 维基/镜像的"Paleobiota of X Formation"、属级名录（List of South American dinosaurs） | **只做基线索引**，不做最终依据 |
| **D** | 新闻稿（sci.news、everythingdinosaur、dinorealm） | 只取体型/层位数字，必须回到论文核对 |

检索必须**三语**：英文（`new species Argentina Cretaceous`）、葡语（`nova espécie Cretáceo Bauru`）、
西语（`nueva especie Cretácico Patagonia`）。只搜英文会漏掉巴西和阿根廷本地报道。

`fossil.fandom.com` 全站被 WebFetch 拦，只能靠搜索引擎索引间接取内容——不是首选。

**PBDB 的两条硬边界**（2026-11-15 加，接入时踩过）：

1. **清单直接采信，年代只作校验。** PBDB 的 `eag`/`lag` 是**阶（stage）级年代格**，不是属的实测年龄。
   克洛弗利组真实 115–104 Ma（U-Pb），PBDB 给 121.4–100.5。写进 `range_manual.py` 时取整到
   整数 Myr 并在注释里注明「PBDB taxon NNNNN，M 条记录，X–Y Ma（阶级）」。
2. **必须把高阶元滤掉。** `Anura`、`Testudines`、`Mammalia`、`Titanosauridae` 也带 `tna` 字段，
   当属收进去会造出一堆「未定属」垃圾。判据：`rnk == 5` 才是属；单复数类群名一律跳过。

GBDB（南古所）**没有 REST 接口**，本机 curl 到 `geobiodiversity.com` 的 TLS 也不通，
只能用 WebFetch 人工看——中国区块做抽查可以，不能作为批量数据源。

### 2.1 中文名的唯一核证顺序（2026-11-15 加，血泪）

拉丁名对了，中文名错了一样算错。**按下表从上往下查，查到即停；五级都查不到就留空**。

| 级 | 来源 | 例 |
|---|---|---|
| ① | 中文维基条目（有独立条目 → 标题就是译名） | Placerias → 扁肯氏兽、Dinodontosaurus → 恐齿龙兽 |
| ② | 维基数据 zh 标签（**批量接口**，一次查 6 个属，见下） | Siriusgnathus → 天狼颔兽 |
| ③ | 百度百科 / 搜狗百科 / 中国大百科全书（zgbk.com） | Massetognathus → 啮颌兽、Chiniquodon → 奇尼瓜齿兽 |
| ④ | 中文专业期刊（《古脊椎动物学报》PDF 全文里的译名） | Therioherpeton → 兽鳄、Probainognathus → 原搓颌兽 |
| ⑤ | 留空（前端自动回退拉丁名） | Tessellatia、Trucidocynodon、Ecteninion… |

**批量查 zh 标签**（比一个个搜快一个数量级，`titles` 用 `|` 连）：

```
https://www.wikidata.org/w/api.php?action=wbgetentities&sites=enwiki
  &titles=A|B|C|D|E|F&props=labels|sitelinks&languages=zh|en&format=json
```

**绝对禁止**：把英文维基首句机翻的结果当译名（"Exaeretodon is an extinct genus" → 异齿兽），
或按词源自己拼（Probainognathus "progressive jaw" → 进阶颌兽）。这两条坑都踩过。

**查完必须做两件事**：
1. 前端 zh 映射反查重名 —— `node -e "…require('./docs/play/data/world.js')…"`（TRAITS 内部查重抓不到跨层重复）
2. 撞名处理：同名两属时，用维基数据的 zh 标签区分（Theriosuchus 野兽鳄 vs Therioherpeton 兽鳄）

### 2.2 显示学名：属级实体 + 模式种（`tools/type_species.py`）

**这是每个新属入库时的第五项必备字段**（§1.5 约束一），2026-11-15 起执行。

实体永远是**属**——年代、中文译名、清单、生物群挂靠全部以属为单位；
只有**显示**升到种：

```
冕齿兽 Exaeretodon argentinus
```

#### 为什么实体不改种（三条硬理由，防止以后动摇）

1. **中文译名的标准单位是属。** 中文维基、百度百科的条目都叫「XX属」（冕齿兽属、啮颌兽属、
   扁肯氏兽属）。种级中文名只存在于少数名种（霸王龙的「雷克斯」、阿根廷冕齿兽）。
   改成种级，中文列会大面积空掉，比现在更难看。
2. **年代数据本身就是属级的。** 文献给的是「*Massetognathus* 235–221.5 Ma」这种属级区间，
   种级区间大多没有独立出处。改成种级等于必须凭空把属的区间拆给几个种，直接违反 §1.5 约束一。
3. **属种混存会产出同名两行。** `Vegavis` 与 `Vegavis iaai`、`Juramaia sinensis` 同时在库里，
   前端就画两行「维加鸟」。这个坑踩过，清理过一次（`docs/学名双名第二批.md`）。

#### 抓取方法

镜像 API 加 `rvsection=0`（只取含 taxobox 的首段），一批 8 条：

```
https://us-wikipedia.com/w/api.php?action=query&prop=revisions&rvslots=main
  &rvprop=content&rvsection=0&titles=A|B|C|D|E|F|G|H&format=json
```

- 不加 `rvsection=0` 会整页返回、被截断，一批只拿到 1–2 条
- `en.wikipedia.org` 的 API 与 `wikiwand` 在本机都不通，只有 `us-wikipedia.com` 这个镜像可用
- 提示词写「只输出 8 行纯文本，严禁输出 JSON」，约六成请求直接给干净结果；
  其余会把 JSON 吐回来，但字段可读，逐条抠即可，**不必重抓**

#### 五条口径

| # | 情形 | 处理 | 例子 |
|---|---|---|---|
| 1 | taxobox 记的是**原始组合** | 按现行组合改写 | `Ceratops horridus` → *Triceratops horridus*；`Megalosaurus saharicus` → *Carcharodontosaurus saharicus* |
| 2 | 模式种**不是**最知名种 | 照录模式种，不换成名种 | 梁龙 *Diplodocus longus* 现在是存疑名，但它就是模式种 |
| 3 | 模式种**已废弃**（次异名/被占用） | 不收，退回属名 | *Dinodontosaurus* 的 type 记作 *D. oliveirai*，那是 *D. tener* 的次异名 |
| 4 | 单型属的页面**重定向到种名页** | 重定向目标就是双名，最省事的一类 | *Wulong* → *Wulong bohaiensis*、*Cronopio* → *Cronopio dentiacutus*、*Amabilis* → *Amabilis uchoensis* |
| 5 | 属名是**消歧义页** | 加限定词重抓 | `Baena (turtle)`、`Wulong (dinosaur)`、`Mei long`、`Tapejara wellnhoferi` |

#### 留空（不是"忘了填"，是结论）

**查不到可靠模式种就不写，前端 `sciName()` 取 `WORLD.sci[属] || 属`，自动退回属名。**
不猜、不批量补、不按"最知名种"凑。留空有且只有四类理由，必须在报告里点名：

| 理由 | 例子 |
|---|---|
| 页面缺 taxobox（只有一两句描述） | *Bashansaurus*、*Sinamia*、*Noterpeton*、*Eomadtsoia* |
| 维基没有独立条目 | *Iaremys*、*Otwayemys*、*Mesungulatum*、*Kotatherium* |
| 页面列了多个种但**没标**哪个是模式种 | *Prochelidella*、*Yaminuechelys*、*Priosphenodon* |
| 页面本身**拼错**了种加词 | *Bienotherium* 页面写 `yuannanese`，正确是 *yunnanense*——不照抄错拼 |

另：遗迹属（*Grallator*、*Iguanodontipus*、*Sauropodopus*、*Jindongornipes*）只有模式标本号，
没有 `type_species` 字段，天然没有双名，不算留空。

#### 自检（每次改完必跑）

```bash
# 两条硬检查：学名首词必须等于属名、学名对应的属必须在库内
python - <<'EOF'
import sys; sys.path.insert(0,'tools')
import type_species as TS, guild_traits as GT
print('前缀不符', [(k,v) for k,v in TS.TYPE_SPECIES.items() if v.split()[0]!=k])
print('库外属', [k for k in TS.TYPE_SPECIES if k not in GT.TRAITS])
EOF

# 覆盖率（物种数 / 有双名的属数）
node -e "global.window={};require('./docs/play/data/world.js');
const W=window.WORLD,sci=W.sci||{},tot=Object.keys(W.zh||{}).length;
console.log(tot, Object.keys(sci).length, (Object.keys(sci).length*100/tot).toFixed(0)+'%');"
```

两项自检必须都是 **0**。

#### 新增一个属时，按这个顺序写（照抄执行）

```
1. guild_traits.py      TRAITS 加一行（中文名/体重/食性/觅食层/类群/可靠度 + 出处注释）
2. range_manual.py      RANGE 加一行（属级区间 + 出处注释，不许抄生物群 ma）
3. guild_traits.py      ECONICHE 有证据才加（可叠 aquatic/volant/arboreal/burrow/nocturnal）
4. type_species.py      TYPE_SPECIES 加一行（模式种双名 + 出处），查不到就跳过并在报告里写明理由
5. biota_catalog.json   该单元 taxa 里加属名（一律属级，不加种名）
6. python tools/species_audit.py --fix    按清单补挂，别手写
7. python tools/guild.py && python tools/export_guild_web.py && python tools/build_play.py
8. 自检：双名首词 == 属名、属都在库内、越界 0、空区不增加
```

第 4 步最容易漏——漏了不会报错，只是前端少显示一截。**它是必做项，不是可选项。**

#### 现况（2026-11-15）

`TYPE_SPECIES` 981 条 / 1058 个出场物种 = **93%**。恐龙类已清完（能查到的全有双名），
鳄形类、兽孔类、坚蜥类、离龙类、劳氏鳄类、主龙形类 100%；剩下 8% 全部是上表四类留空。
明细见 `docs/学名双名第二批.md`。

---

---

## 3. 命令

```bash
python tools/species_audit.py            # 差集 + 写 docs/物种缺口报告.md
python tools/species_audit.py --fix      # 按清单补挂到生物群
python tools/guild.py                    # 共存模型
python tools/export_guild_web.py         # 前端数据
python tools/build_play.py               # 玩法数据
python tools/build_player_table_mp.py    # 玩家表（改了内容必须升 version 再算，否则读旧缓存）
python tools/build_standalone.py         # 打包 中生代.html
```

`build_player_table_mp.py` 的缓存键只认 `midx + 版本号`。数据变了不升版本会静默读旧表——
每轮加完物种，`'|vNN'` 必须 +1。

---

## 4. 每轮交付的固定结构

1. **单元覆盖率表**（直接贴 `docs/物种缺口报告.md` 第一节，本地与非本地分列）
2. **新增属表**：属 / **显示学名（模式种）** / 中文名 / 类群 / 层位 / 区间 / 食性 / 特殊生态位 /
   一句硬事实（带引文）。双名留空的，在该行注明四类理由之一
3. **解绑自检**：宽窗配对是否 0；改过的区间逐条说明为什么改
4. **修了哪些错**：哪一轮挂错、哪一处年代口径改过
5. **验收数字**：节点数、越界、帧外、空区、进场率、**双名覆盖率（本轮新增属 100% 有双名或写明留空理由）**
6. **下一轮的缺口**：报告里还没清零的类别

---

## 5. 已知失败模式（照单子躲）

| 症状 | 原因 | 处理 |
|---|---|---|
| 某个属从不出现在任何一帧 | 挂到了窗口不相交的生物群 | `species_audit.py` 第三类 |
| 加了几十个属但地图上没变化 | 被区内物种数上限截掉 | **先查这个区是不是把两片地揉在了一起**——`tools/split_regions.py` 按块切（2026-11-15 切了 52 处），不要再去调 `OWN_CAP`。上限现在叫 `OWN_CAP_ABS = 160`，是纯性能护栏（见 `docs/区域切分-阿巴拉契亚与西部内陆.md`） |
| 单一物种铺满整个大陆 | 该单元只挂了一个大植食者，别的层位有空档 | 补该层位真实物种，不是调参数 |
| 中文名离谱 | 按词源硬造 | 查不到就留空，前端回退拉丁名 |
| 中文名是机翻 | 把英文维基首句直译当译名（Exaeretodon → 异齿兽） | 见 §2.1 五级核证，一级都不许跳 |
| 同一个中文名两行 | 种级条目（`Xxx yyyi`）与属级条目并存 | catalog 一律属级；`split(' ')[0]` 在库就归并 |
| 学名写成最出名那个种 | 拿"最知名种"当模式种（如给三角龙填 *T. horridus* 之外的名字） | 只认 taxobox 的 `type_species`，见 §2.2 口径 2 |
| 学名是废名或错拼 | 照抄了 taxobox 的原始组合、次异名或页面错字（*Bienotherium* 的 `yuannanese`） | 现名改写；错拼不抄，留空，见 §2.2 口径 1/3 |
| 年代整体偏 10 Myr | 采信了单一来源的 MDA（最大沉积年龄） | 见第 6 节 |
| 帧外物种占着库 | 时间轴起点 228 Ma，早于它的属永远进不了场 | 删，原文进 `docs/帧外物种存档.md` |
| 新属加了、挂了、也进了物种池，却始终不出现在任何一帧 | `intake.solve_groups` 的 `is_attested` 把它判成「不可确证」→ N < MVP 即淘汰。判据是 `ev=='own' and 属级名`（`guild_traits.NON_GENUS`）；**不要**再拿 `conf` 当记录粒度的代理（`conf` 是体重可靠度，2026-11-15 修过，翻车记录见 `docs/模型修正-is_attested.md`） | 先查 `guild_v1.json` 里该区 `dropped` 是否点名；再看它的 `conf`。若确实是属级记录，问题在判据而不在数据 |
| 一个区挂着三四条互不相干的动物群 | 区跨了块：`appl`（阿巴拉契亚—湾岸）与 `cord`/`wint`（西部内陆）隔着海道，却是同一个「亚热带·半湿」区 | 跑 `python312 tools/split_regions.py --dry` 看候选，`--write` 切开；切完必须删 `data/corridor_v1.json` 再重建（走廊是几何量）。**别按生物群切**——区表口径是「地 + 气候」，同一套动物群本来就该占好几个区 |
| 新单元建了但物种没进场 | 新单元与既有单元落在**同一帧同一区**（5 Myr 网格分不开，如弗鲁特兰 76–74 与柯特兰 75–73 都落到 73），物种池按 `_biota_dist` 排序，新单元的属排在后面被上限或求解器削掉 | 两处都列：该属若确实也产自既有单元，就同时写进两个 catalog 的 taxa（弗鲁特兰批里 *Paronychodon*、*Gilmoremys*、*Richardoestesia* 都是这么处理的） |

---

## 6. 年代口径的三条硬规矩

1. **属级年代唯一权威**是 `range_manual.py`（+ `cn_species.RANGE`）。生物群 `ma` 只是地理锚点，
   不许拿来当属的年代。
2. **单一来源不改全局**。例：Maniel et al. 2026 用凝灰岩 U-Pb 把 Candeleros/Huincul 重定到
   111/106 Ma，与传统森诺曼 99–94 差 10 Myr。MDA 只能给下界、再循环锆石会拉老，且与既有
   Ar-Ar/U-Pb 冲突——**不采用**。要改必须有两篇独立研究复现，并整体重排内乌肯群年代链。
3. **一改就全改**。某个组的 `ma` 变了，该组所有属的区间要重新核一遍，并重跑验收。
   例：`bt_lago_colhue` 由 75–70 改为 75–66，是因为 Joaquinraptor 与 Colhuehuapisuchus
   都出自该组上部。

---

*本文件变更需在 `docs/` 留一次记录，并同步 `MEMORY.md` 的"维护约定"一节。*
