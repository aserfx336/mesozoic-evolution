# v2026.57 头部三个「角」的骨位与改法（已执行：计划 A）

用户问题：`泪骨角` / `眶上脊` / `眶上角` 三者到底是什么关系。先查事实，再定改法。执行结果见第八节。

## 一、事实：它们是三块不同的骨

| 节点 | 骨 | 位置 | 代表类群 | 现有数据 |
|---|---|---|---|---|
| `泪骨角` | **泪骨** lacrimal | 眼眶**前缘**、眶前孔后上角，朝前上方 | 蛮龙（显著）、巨齿龙、**异特龙**（显著）、角鼻龙（低脊）、中棘龙类（低矮瘤） | `own=['巨齿龙类']`，9 EP |
| `眶上脊` | **眶后骨** postorbital（+泪骨后支） | 眼眶**上缘**，两骨相接处 | 中棘龙类（眶后骨瘤）、阿贝力龙科（普遍横脊） | `own=['中棘龙类']`，8 EP |
| `眶上角` | **额骨** frontal | 眼眶**正上方**、额骨愈合处 | 食肉牛龙（双角）、玛君龙/胜王龙（单穹隆）、奥卡龙（弱突起） | 无 own，12 EP |

证据摘录（都在公开的解剖描述里，可直接复核）：

- Torvosaurus：`The lacrimal bone had a distinctive lacrimal horn on top.` 而 Megalosauridae 的家族级描述是
  `the typical skull roof tends to be much less ornamented ... crests or horns are either very small or absent`
  —— 即泪骨角是**蛮龙这一支**的显著特征，不是全科的。
- Allosaurus 有一对显著的**泪骨角**；Sinraptor 的描述是
  `a low lacrimal horn/boss with prominent rugosity and a well-developed postorbital rugosity forming a modest
  supraorbital protuberance`，并说它与异特龙的泪骨角是**趋同**关系。
- Ceratosaurus 的鉴定特征是 `a rounded midline horn core on the fused nasals **and** horn cores forming a
  dorsal crest on the lacrimals` —— **鼻角与泪骨脊同时存在**，这是「鼻骨 vs 泪骨不是一件事」的直接实证。
- Sinraptor 还有 `a pronounced rough patch, or rugosity, sat on the postorbital bone behind each eye — what
  later authors call a postorbital horn` —— 这就是 `眶上脊` 想讲的那一格。
- Abelisauridae：`The lacrimal and postorbital also met above the orbit, to form a pronounced ridge or brow
  above the eye.` 与 `Carnotaurine abelisaurids commonly had bony projections from the frontals. Carnotaurus
  had two pronounced horns on the frontals ... Majungasaurus and Rajasaurus had a single bony horn or dome,
  projecting upwards from the fused frontals.` —— **同一科里横脊与额骨角并存**。
- 食肉牛龙的角 `formed by the frontal bones`、长约 15 cm、**钝**、外覆角质鞘，功能是种内展示与推顶
  （`no other animal living or extinct is known to hunt using cranial horns`）；它的**不是**鼻角：
  「食肉牛龙的两个角不位于鼻部，而是位于额头上」。
- 还有一条很关键：`The texturization of the skull happened independently from the projections.`
  —— 骨面刻纹（rugosity）与突起是**两条独立的轴**。这也是删掉 `鼻骨隆起` 的旁证：它把「刻纹」当成
  了「突起」来计价。

## 二、三条真实关系

1. **泪骨角 ⊥ 鼻角**：不同骨，角鼻龙两样都有（鼻角 + 泪骨背脊）。
2. **泪骨角 ⊥ 眶上脊**：不同骨，Sinraptor 低矮泪骨瘤 + 眶后骨瘤同时有。
3. **眶上脊 ⊥ 眶上角**：不同骨，**阿贝力龙科同时有**（泪骨-眶后骨横脊 + 额骨角）。

也就是说：三者**在原理上都可以叠**。现有数据里 `眶上脊.excl=['眶上角']` 是唯一一处硬互斥，
而它恰好是**最有实证反例**的那一对。

## 三、现有数据的问题

| 编号 | 问题 | 证据 |
|---|---|---|
| E1 | `眶上脊.excl` 含 `眶上角`，两者被写成互斥 | 阿贝力龙科两者都有（见上） |
| E2 | `眶上角.prev=['角鼻']` —— 要长额骨角，先得买鼻角 | 额骨 ≠ 鼻骨；食肉牛龙没有鼻角。数据里 `食肉牛龙.owned` 真的挂着 `角鼻` |
| E3 | `眶上角.ecoNote`：「同一个动物可以两样都有（**角鼻龙**）」 | 角鼻龙是「鼻角 + **泪骨脊**」，不是额骨角。举例张冠李戴 |
| E4 | `眶上脊.gain` 写的是「**眶后骨与泪骨**在眼眶上缘隆起成一道横向骨脊」（这是阿贝力龙科的形态），`rep` 却给中棘龙类（那是**眶后骨瘤**） | 一格两种骨位，两支各自独立演化，文案没有承认趋同 |
| E5 | 覆盖缺口：**异特龙**有显著泪骨角但没挂；**玛君龙**有额骨穹隆但没挂眶上角 | 见第一节代表类群 |
| E6 | 结构近似（非错误）：`泪骨角`/`眶上脊` 分别是巨齿龙类/中棘龙类**唯一**的 `own`，但两者都是跨支系趋同特征 | 阿贝力龙科、异特龙、角鼻龙都有其中一件 |

## 四、计划 A（推荐）「三块骨，各归各位」

**改动全部落在文案 + 两条协同档 + 两处 routes，不动 `prev` 结构、不动 `own`。**

1. **解互斥**：`眶上脊.excl` 删 `眶上角`；确认 `眶上角.excl` 里的 `眶上脊` 一并删（互斥必须双向清）。
2. **眶上脊收窄成「眶后骨瘤」**：`gain` 去掉「泪骨」表述，改成「眶后骨在眼眶后上缘隆起成瘤与短脊」；
   `rep` 保持 永川龙/中华盗龙 + 始鲨齿龙；`eff` 不动（`showBone+0.12;resist+0.05;metab+0.01`）。
   —— 这样它和 `own=['中棘龙类']` 才对得上。
3. **眶上角承接阿贝力龙科的「横脊 + 额骨角」**：`gain` 开头补「眶后骨与泪骨在它下面相接成一道横脊」；
   `ecoNote` 重写为「鼻角在鼻骨、泪骨角在泪骨前缘、眶上角在**额骨**——三块不同的骨；角鼻龙是鼻角+泪骨脊，
   食肉牛龙是眶上横脊+额骨角」；`rep` 改「食肉牛龙（双角）、玛君龙/胜王龙（单穹隆）、奥卡龙（弱突起）」。
4. **眶上角去前置**：`prev: ['角鼻'] → []`（tier8 空前置，与 `头冠`/`角鼻` 同构）。
5. **协同档两条**（`effByNode` 是**整条重述**、不是叠加；按既有规矩**不带 `diet`**）：
   - `泪骨角` + `角鼻`：「角鼻龙式：鼻角 + 泪骨脊」→ `showBone+0.16;resist+0.03`
   - `眶上脊` + `眶上角`：「横脊托着角」→ `showBone+0.12;resist+0.05;weapon+0.06`
   （`metab` 不必写，`withBaseMetab()` 会从基础 `eff` 补齐。）
6. **泪骨角补趋同**：`rep` 加 异特龙、角鼻龙（低脊）、中棘龙类（低矮瘤）；`gain` 里那句
   「这不是眶上脊」保留，再补一句「与**鼻角**也不是同一块骨」。
7. **routes 两处**（`delta` 按 `owned − diagnosis(所属支系)` 重算；`cost` 是历史累计价、已有 17–47 EP 漂移，
   本轮不追）：
   - `食肉牛龙`：从 `route`/`owned` 去掉 `角鼻`（它没有鼻角）。
   - `玛君龙`：加 `眶上角`（额骨穹隆）。
   - `异特龙`：**不加** `泪骨角` —— 会因 `own=['巨齿龙类']` 把这条路线标成巨齿龙类；改为在 `泪骨角` 的
     `rep`/`ecoNote` 里点名。
8. **卡面统一一句**（`泪骨角` 与 `眶上脊` 的 `ecoNote` 各加）：支系标签是「必要条件」的记账，
   不是「只有这支才有」——这两件都是跨支系趋同。

**为什么推荐 A**：不动 `own` 就不会牵动 189 个物种的归属；不加前置就不会让玩家为了长角被迫绕道别的骨；
三条真实的共存关系都保住了，玩家可以「眼眶上方堆两件」，靠协同档给正反馈而不是靠互斥禁止。

## 五、计划 B（只修事实，最小改动）

1. 删 `眶上脊` ↔ `眶上角` 互斥（双向）。
2. `眶上角.prev: ['角鼻'] → ['眶上脊']`，形成 `上颌窗 → 眶上脊 → 眶上角` 的递进链。
3. 只改 `眶上角.ecoNote` 那处张冠李戴。

**代价**：②会让买这条链的玩家被标「中棘龙类」（`眶上脊.own`），而食肉牛龙是阿贝力龙科；
且「先有横脊才能有角」在玛君龙那种单穹隆上并不成立（它是额骨自己鼓起来的）。

## 六、待决问题（本轮不动，留给下一轮）

1. `泪骨角`/`眶上脊` 用趋同特征当支系 `own`，是这套树的结构近似。要根治得给 巨齿龙类 / 中棘龙类
   换诊断特征（巨齿龙类的真实共有衍征之一是**第一指爪增大**；中棘龙类则几乎只能靠眶后骨瘤本身）——
   需要新增节点或重挂 own，牵动 189 物种，另案评估。
2. `眶上角.excl` 里那串「无手无羽」（三指手/飞羽/腕骨/尾综骨/动力飞行…）实际是**阿贝力龙科的体态锁**，
   挂在「角」上并不贴切。要不要把它挪到 `深颌短脸` 或另立一格，等本轮改完看效果再定。
3. 玛君龙/胜王龙的「单穹隆」与食肉牛龙的「双角」是同一个节点还是两个档？本轮按一格处理（形态变体写进
   `variants`），暂不拆。

## 七、验收口径（执行时用）

- `_probe_excl` 对数应从 60 降到 **59**（少一对），且逐对仍全生效
- `_probe_series` 无变化；`_probe_nodes` 全过
- `_probe_bmul` 前 1/2 不变（协同档只在两者都拥有时生效，不改变单点基线）
- `_probe_show` 只看 ②③④（① 是 v2026.32 之前的旧断言，已知失效）
- `check_font_coverage` 必须 0（这次是重写文案，最容易缺字）
- 改了 routes 之后 `delta` 逐只复核，`clade` 归属不能变

## 八、执行结果（计划 A 已落地）

| 节点 | prev | excl | effByNode |
|---|---|---|---|
| `泪骨角` | `['上颌窗']`（不变） | `[]`（不变） | **新增**：角鼻 → `showBone+0.16;resist+0.03`；兜底 `showBone+0.10;resist+0.03` |
| `眶上脊` | `['上颌窗']`（不变） | **`[]`**（原 `['眶上角']`，已删） | **新增**：眶上角 → `showBone+0.12;resist+0.05;weapon+0.06`；兜底 `showBone+0.12;resist+0.05` |
| `眶上角` | **`[]`**（原 `['角鼻']`） | 13 项（原 14 项，`眶上脊` 已删） | 不变（头骨加固 → 战力 0.20） |

文案三份按骨位重写：`眶上脊` 收窄成「眶后骨瘤」（gain/price/rep 不再提泪骨）；`眶上角` 的 gain 补上
「眶后骨与泪骨在它下面先相接成一道眉棱」，`ecoNote` 改成三块骨的对照，`rep` 补玛君龙/胜王龙/奥卡龙；
`泪骨角` 的 gain 改成四件四块骨，`rep` 补趋同。两处新增 `ecoNote` 说明「支系标签是记账」。
`眶上角` 另加 `variants` 三档：额缘微抬（奥卡龙）→ 单穹隆（玛君龙、胜王龙）→ 双角（食肉牛龙）。

routes：`食肉牛龙` 的 `角鼻` 换成 `眶上脊`（它没有鼻角，但阿贝力龙科的眶上横脊真实存在）；
`玛君龙` 加 `眶上角`（额骨穹隆）。`delta` 按 `[x for x in route if x not in diagnosis(clade)]` 重算
（这个顺序是**路线顺序**，不是 owned 顺序——验证过 8 只物种都能对上）。`cost` 没动：它本来就与
Σ节点价差 17–47 EP（历史累计价），追它会把一批物种的数字一起改。

**验收**

- `_probe_excl`：166 对（原 168）、生效 **59**（原 60），正好少一对
- `_probe_horn3`（新增）：9 条全绿——去前置可买、有脊仍可买角、两条协同档分别在 0.16/0.06、
  四件叠起来展示 0.58 且战力只计一次、三张卡都能开
- `_probe_nodes` / `_probe_series` / `_probe_diettag` 全过；`_probe_bmul` 前 1/2 **2.368** 不变、`bOrphan` 0
- 缺字：新增「穹、胜、麻」三个字，`build_font_subset.py` 重出子集（字形 2303 → **2345**，缺 **0**）；
  `index.html` 898 → 907 KB
- `check_inline_assets` 0 问题；`check_node_bg` 47 张通过；成品 10.4 MB
- `_probe_show` ① 仍是既存失效断言（v2026.32 之前写法），与本次无关

**没做的（仍在第六节待决）**：① `泪骨角`/`眶上脊` 用趋同特征当支系 `own`；② `眶上角.excl` 里
那串「无手无羽」其实是阿贝力龙科的体态锁。
