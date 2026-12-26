# 大洋洲补遗（二）：Wonthaggi 与 Walloon（PBDB 第 13 轮）

## 一、这轮补的是「已有目录但没清单」的四条

上一轮补了三个新单元。排查时发现库里其实还有三条澳洲目录早就在，**有 taxa、
有落点，却没有清单**——所以从来没进过审计，属数也停在 1–2 个：

| 单元 | 原 taxa | 原窗口 | 问题 |
|---|---|---|---|
| `bt_capeotway` | 5（**含 4 个种级名**） | 115–105 | 窗口偏年轻 10 Myr；种级名违反「catalog 一律属级」 |
| `bt_walloon` | 1 | 168–160 | 只有 Rhoetosaurus，无清单 |
| `bt_colalura` | 1 | 171–166 | 只有 Ozraptor；PBDB 现无可补 |
| `bt_mackunda` | 2 | 110–100 | PBDB 只有 Muttaburrasaurus，无扩充空间 |

这轮把前两条做实，后两条按 PBDB 现状没有可加的属，留原样。

## 二、`bt_capeotway` → Wonthaggi / Strzelecki 群

PBDB 的 Wonthaggi 组在库里存成 `formation="Wonthaggi"`（**带引号**，`fm Wonthaggi`
查不到，要用 `genera(formation='"Wonthaggi"')`）。全表 13 属，剔除 2 条淡水鱼后 11 属。

**新增 5 属**（全部单型，全部只有颌骨/牙齿/一段尺骨）：

| 属 | 体重 | 食性 | 依据 |
|---|---|---|---|
| Ausktribosphenos | 0.01 kg | insect | 齿骨 16 mm、估体长 85 mm，按现生鼩鼽量级（analog） |
| Corriebaatar | 0.08 kg | herb | **澳洲首个多瘤齿兽**，仅一枚第四前臼齿，按白垩纪多瘤齿兽均值（analog） |
| Kryoparvus | 0.005 kg | insect | 同类中最小（analog） |
| Serendipaceratops | 150 kg | herb | **南半球唯一的角龙类记录**，仅一段尺骨，按基干角龙类均值（clade） |
| Teinolophos | 0.04 kg | insect | 综述按齿骨比例估 ≈40 g（species，Flannery et al. 2023） |

同时把窗口从 **115–105 改到 126–119**（Flat Rocks 晚巴列姆—早阿普特），
落点从 113/108 Ma 的 R07 移到 **123/118 Ma 的 R07-b**。

**修掉一处数据错**：原 taxa 里 `Leaellynasaura amicagraphica`、`Atlascopcosaurus loadsi`、
`Timimus hermani`、`Diluvicursor pickeringi` 是**种级名**，违反「catalog 的 taxa 一律属级」
——属级化之后它们才能真正与性状表对上。目录里目前还有 77 条非属级条目，多数是
琥珀内含物、埋藏学条目这类非分类单元（走 `NON_GENUS`），这 4 条是唯一的真错。

## 三、`bt_walloon` → 澳洲唯一的中侏罗陆生单元

PBDB 全表只有 3 属，其中 Changpeipus 是**足迹属**（排除），实际可入库 2 属：

- **Rhoetosaurus**（168–160，原已在库）
- **Garbina**（168–160，新增）——仅知股骨的小型鸟脚类，体重按基干鸟脚类均值 20 kg（clade）

Garbina 在 PBDB 另有 Broome Sandstone（早白垩）的记录，跨度因此显示 174.7–121.4。
本表**只按模式产地**收（Walloon），不采那条存疑记录——否则一个中侏罗的属会被拉到
早白垩，正好踩上「从相邻记录外推年代」这条禁令。

澳洲侏罗系的陆生记录本来就极稀薄：Razorback、Purlawaugh 等单元 PBDB 里几乎全是鱼，
Evergreen 只有离片椎类 *Siderops*。所以这一条补完之后，侏罗纪澳洲仍然只有 2 个属
——这是**实情**，不是漏采。

## 四、验收

| 门槛 | 结果 |
|---|---|
| 清单缺口 | **0**（5 个澳洲单元覆盖率均 100%） |
| 未挂 / 窗口不相交 / 缺年代 / 性状非法 | 0 / 0 / 0 / 0 |
| 新增属进场率 | **6 / 6** |
| 学名自检 | 0 |
| 空区 | 不变 |

规模：TRAITS **1 413**、RANGE **1 109**、双名 **1 198**、物种 **1 371**、节点 **19 287**。
清单单元 **30** 份（南美 14 + 北美 11 + 澳洲 5）。ptable **v80**。

落地帧上的变化：123 Ma 的 R07 有 7 种（原 5），98 Ma 的 R07-c 仍 16 种，
168 Ma 的 R07 3 种（Rhoetosaurus + Garbina + 类比填充）。

## 五、仍缺的（照实写）

- **bt_colalura**（西澳 Colalura 砂岩，171–166）：只有 *Ozraptor*，PBDB 现无其他
  陆生脊椎动物记录，无法扩充。
- **bt_mackunda**（昆士兰 Mackunda 组）：只有 *Muttaburrasaurus*、*Minmi*，
  PBDB 与文献均无更多属。
- **新几内亚 / 新西兰**：中生代陆生脊椎动物记录近乎为零，剩下的多是海生爬行类，
  按约束④不收。
- 闪电岭 2024 年新描述的单孔类（*Dharragarra*、*Opalios*、*Parvopalus*）PBDB 尚未
  收录齐，等库更新。
