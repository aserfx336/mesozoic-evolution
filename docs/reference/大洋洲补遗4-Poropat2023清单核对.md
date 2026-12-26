# 大洋洲补遗（四）：用 Poropat et al. 2023 全国清单做一次总核对

日期：2026-11-15　来源：Poropat, Bell, Hart, Salisbury & Kear 2023,
*An annotated checklist of Australian Mesozoic tetrapods*, Alcheringa 47(2):129–205,
DOI 10.1080/03115518.2023.2228367（开放获取）

---

## 一、为什么这份清单比 PBDB 更适合做「完成度」判据

前几轮澳洲全靠 PBDB `formation=` 拉表。PBDB 的问题是**只有采集记录、没有「什么是有效种」**：
存疑名、次异名、还没正式命名的「indet.」全混在一条条记录里，没法回答「澳洲到底有多少个
命名属、我们漏了谁」。

这份清单是 **auFNSL（Australian Fossil National Species List）** 的第一篇正式名录，
口径正好相反：**只收 2022 年底以前正式命名的 111 个种**，每个种都给模式标本号、
产地、年代、完整异名表，另附 12 张按年代排列的产出清单（附录表 A1–A12）。
所以它适合当**基线**：拿它的属表对库，差集就是真缺口。

获取方式（本机 `diva-portal` 502，UNSW 镜像可用）：

```
https://unsworks.unsw.edu.au/bitstreams/fcc5ce9a-84fb-4eff-aee2-3e25c98b99f5/download
```

PDF 15.9 MB / 79 页，用 `pypdf` 提全文（364 k 字符）到 `data/refs/poropat2023.txt`，
再逐表解析。**这份 PDF 与全文留在 `data/refs/`，以后核澳洲可直接查，不用重下。**

## 二、核对结果

| 类群（附录表） | 命名属 | 库里已有 | 本轮新增 | 排除 |
|---|---|---|---|---|
| 离片椎类（A1 + Koolasuchus） | 31 | 1（Koolasuchus） | 0 | 28 在窗口外（Induan–Anisian）、**2 见 §四** |
| 海生爬行类（A3 鱼龙、A5 蛇颈龙） | 9 | 0 | 0 | **9 全排除**（约束④） |
| 有鳞类（A4） | 1（*Clidastes*，沧龙） | 0 | 0 | **1 排除**（海生） |
| 龟（A6） | 6 | 2（Otwayemys、Spoochelys） | 0 | 3 海龟（Notochelone、Cratochelone、Bouliachelys）、1 存疑（Chelycarapookus） |
| 基干主龙类（A7） | 3 | 0 | 0 | 3 在窗口外（早三叠） |
| 鳄形类（A8） | 2 | 2（Isisfordia、Confractosuchus） | 0 | — |
| 翼龙（A9） | 4 | 1（Ferrodraco） | **3** | — |
| 恐龙（A10） | 26 | 23 | **1** | 2 存疑（Kakuru、Walgettosuchus） |
| 哺乳类（A11） | 10 | 10 | 0 | — |
| 遗迹化石（A12） | 15 | 0 | 0 | **15 全排除**（遗迹属无模式种） |

**结论：澳洲陆生/飞行四足动物的命名属，库里的覆盖率已经接近满格。**
缺的只有 4 个，全部来自 **Toolebuc 段**——此前没人碰过，因为那是个海相层。

## 三、新增 4 属（Toolebuc 段，Rolling Downs 群，晚阿尔布 104–100）

| 属 | 显示学名 | 中文名 | 体重 | 区间 | 食性 | 依据 |
|---|---|---|---|---|---|---|
| Nanantius | *N. eos* | — | 0.2 kg | 104–100 | insect | 仅一件胫跗骨（QM F12992）；**2026 年 Tenuicruris 命名前，它是澳洲白垩纪唯一的鸟类属**；反鸟类，体重按小型反鸟类外推（Molnar 1986） |
| Aussiedraco | *A. molnari* | 澳洲翼龙 | 5 kg | 105–104 | pisc | 仅一件齿骨前段，先后被归入 *Ornithocheirus* / *Anhanguera* / *Lonchodectes*，2011 年才独立；现归 Targaryendraconidae，齿骨无脊、齿槽指示上下颌交错咬合（Kellner et al. 2011；Pêgas et al. 2019） |
| Mythunga | *M. camara* | 迷图加翼龙 | 10 kg | 104–100 | pisc | 仅部分头骨（QM F18896），鸟掌翼龙类，与 *Ferrodraco* 近缘；部分作者视为存疑名，但清单按有效命名种收录（Molnar & Thulborn 2008） |
| Thapunngaka | *T. shawi* | — | 25 kg | 104–100 | pisc | **澳洲已知最大的翼龙**，仅前颌骨与齿骨碎片，翼展估计约 7 m；鸟掌翼龙类，吻部有低矮骨脊（Richards, Stumkat & Salisbury 2021） |

四个都是飞行类群，**不是海生爬行类**，所以不触约束④——它们只是**化石产在海相层里**。

### 挂在哪条生物群：Why 不新建 `bt_toolebuc`

Rolling Downs 群自下而上是 **Wilgunya → Allaru 泥岩 → Toolebuc 组 → Mackunda 组**，
Toolebuc 本来就**属于**这个群。上一轮已经把 Allaru 并进 `bt_mackunda`（理由是 5 Myr
帧网格分不开），这一轮把 Toolebuc 一并纳入，口径完全一致，不用新建单元、也不用动区序。

`bt_mackunda` 因此改名与改写：

- `zh`：Rolling Downs 群（**Toolebuc + Allaru + Mackunda**，昆士兰，早白垩）
- `constrains`/`source` 补上 Poropat et al. 2023，`detail` 加一条「Toolebuc 段」
- 清单里用 `~` 记了 12 个排除项，其中 **11 个是海生类群**（*Kronosaurus*、
  *Platypterygius*、*Umoonasaurus*、*Opallionectes*、*Leptocleidus*、*Eiectus*、
  *Eromangasaurus*、*Woolungasaurus* 八个蛇颈龙/鱼龙，加上原鳍龟科的 *Notochelone* /
  *Cratochelone* / *Bouliachelys* 三个海龟），另有 *Kakuru*（嵌名）

## 四、清单里有、但这轮**没有**入的 3 个（要说清理由）

1. **Siderops kehli**（Evergreen 组，早侏罗，昆士兰东南）——澳洲唯一确切的侏罗纪离片椎类，
   正模 QM F7882 是关节保存的头骨+躯干，是该类群「冈瓦纳残存」的关键化石。
   **没有入的原因不是数据不够，是库里没有对应的生物群**：澳洲侏罗纪只有 `bt_walloon`
   （168–160）与 `bt_colalura`（约 170），前者在昆士兰中部、后者在西澳，都不是
   Evergreen 组（普连斯巴哈期—托阿尔期，约 190–180）。要收它必须先建 `bt_evergreen`。
2. **Austropelor wadleyi**（Marburg 组，早侏罗，布里斯班河）——同样缺生物群；且正模
   只是一段下颌支，**体重与食性都无据**，按约束① 本来也不能入。
3. **Chelycarapookus arcuatus**（Eumeralla 组，早阿尔布）——清单自己记作
   *Testudinata incertae sedis*，正模仅甲片。无可核体重与生态位，与 *Kakuru*、
   *Walgettosuchus* 同口径排除，已写进 `bt_eumeralla` 清单的 `~` 行。

## 五、验收

| 门槛 | 结果 |
|---|---|
| 清单缺口 | **0**（9 个澳洲单元覆盖率均 100%；`bt_mackunda` 从 4 属增到 8 属） |
| 未挂 / 窗口不相交 / 缺年代 / 性状非法 | 0 / 0 / 0 / 0 |
| 宽窗配对（>10 Myr 且逐位相同） | 53，不变 |
| 显示学名自检（首词≠属名 / 属不在库） | 0 / 0 |
| 新增属进场率 | **4 / 4 = 100%**（103 Ma 的 R07 全部 `own`） |
| 空区 | 53，不变 |
| 中文名重名 | 0 |

规模：TRAITS **1436** / RANGE **1132** / 双名 **1221** / 物种 **1394** / 节点 **19 404**
（−1，被区内物种数上限挤掉一个借调项）/ 清单单元 **32** / ptable **v83**。

落地效果：**103 Ma 的 R07**（澳东北 Eromanga）现在 9 种——木他龙、敏迷龙、昆巴拉龙、
澳洲龙、Timimus，加上澳洲翼龙、迷图加翼龙、*Thapunngaka*（中文名留空）与 Nanantius。
这是澳洲白垩纪第一次在同一帧里同时有植食恐龙、兽脚类、翼龙与鸟。

## 六、下一轮候选

1. **建 `bt_evergreen`（早侏罗，昆士兰东南）**，收 Siderops——顺带把澳洲侏罗纪的空档
   从「只有两个单元」补到三个。
2. **Tenuicruris piscanexum**（White et al. 2026, JVP）——清单之后才发表的澳洲第二种
   白垩纪鸟，产自 Toolebuc 段，可直接挂进 `bt_mackunda` 那条单元。
3. 清单本身 2022 年封口，**2023 年后的澳洲新属**只能靠 novataxa / 原始描述补：
   已知有 *Haliskia*（2024，Toolebuc 翼龙）、闪电岭三种单孔类（*Dharragarra*、
   *Opalios*、*Parvopalus*，2024）。
