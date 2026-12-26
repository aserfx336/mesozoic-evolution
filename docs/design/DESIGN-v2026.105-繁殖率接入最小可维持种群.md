# DESIGN v2026.105 · 繁殖率接进最小可维持种群（已落地）

> 目标（你提的三条）：① 每个区按面积有自己的最小可维持种群；② 长期低于它就在当地灭绝（机制不变）；
> ③ **繁殖率可以把这条线下压**——更小的种群也能维持。
>
> 落地版本把 v2026.96 那套「地板 ×rFloor、判线 ÷rFloor」的双通道**收敛成一条线**，
> 顺手删掉了藏在 `ALLEE_FRAC` 里的 2× 倍数。

## 一、旧代码哪里坏了

v2026.96 的写法：

```
mvpOf     = base × rFloor            // 面板「下限」，也是 N 的地板
mvpAllee  = base ÷ min(1.6, rFloor)  // 判残群用
判死线     = 2 × mvpAllee
```

同一个 `r` 走了两条反向通道，后果两条：

| 症状 | 数值 |
|---|---|
| 买了繁殖率，**面板上的下限反而涨** | r 满时 `rFloor=3.48` ⇒ 下限 3.48×base |
| **判死线被地板盖住，残群对高 r 完全失效** | 判线 1.25×base < 地板 3.48×base，`N` 永远在线上面 |

`r=0` 时两者等价（地板 base、判线 2×base），所以问题只在「投入了 r」的局里出现——
正好是玩家最在意的那种局。

## 二、新模型：一条线，繁殖率做除法

```
base(区) = max(N_ABS_MIN=800, min(1000×面积, 0.20×K))
下限 line  = base × MVP_LINE_MUL(2.0) ÷ rMvp
N 地板 floor = line × MVP_FLOOR_REL(0.5)

rMvp = min(2.40, 1 + 1.00·Σr + 0.35·showIdx)
```

- **为什么除**：Allee 效应说的是「一次相遇能留下几个后代」。高 r 的物种在更稀的密度下仍能配上对，
  它需要的最小可维持种群更小。乘上去等于说「繁殖力强反而需要更多人才能活」，与生态学相反。
- **为什么装饰也进（0.35）**：性选择的作用点就是配偶获取，那是 Allee 的分子；只是它比纯粹的生活史
  参数（r）弱一档，所以给 0.35 而不是 1.0。
- **为什么封顶 2.40**：门槛最多压到 42%，别让高 r 对残群免疫，也给以后再加 r 节点留余量。
- **为什么地板是线的一半**：判死线以下到地板之间留一段「已经低于线、还在往下掉」的缓冲，
  玩家看得到倒计时（`lowT`），而不是一步跳到 0。

## 三、标定（r=0 必须逐值不变）

| 构筑 | rMvp | 下限 | 旧值 | 地板 | 旧值 |
|---|---|---|---|---|---|
| 裸身 | 1.00 | 2.00·base | 2.00·base | 1.00·base | 1.00·base |
| 纯 r 三件（巢域守卫/群居/孵卵） | 1.16 | 1.72·base | 1.56·base | 0.86·base | 1.68·base |
| 全树正 r（11 个） | 1.92 | 1.04·base | 1.25·base（被地板挡住） | 0.52·base | 1.91·base |
| ＋装饰（4 个纯展示） | 2.08 | 0.96·base | 1.25·base（被地板挡住） | 0.48·base | 3.48·base |

`r=0` 一行完全对齐，这是回归的标定锚点（`_probe_mvp` 守）。

**行为验证**（`_probe_rmvp` ③，228 Ma 的 R04，0.87× 下限）：

- 不买 r：跑 3.4 Myr → 散掉，`S.gone.why='density'`
- 买齐 r＋装饰：同区 → 2.50× 下限 → 同样的 3.4 Myr 仍在

这就是你要的「繁殖率把最小可维持种群压下去」。

## 四、改了哪些地方

| 位置 | 改动 |
|---|---|
| 常量 | 删 `ALLEE_FRAC` / `ALLEE_R_CAP` / `R_SHOW_FLOOR` / `rFloor()`；加 `MVP_LINE_MUL` / `MVP_FLOOR_REL` / `MVP_R_CAP` / `R_MVP_R` / `R_MVP_SHOW` / `rMvp()` / `mvpFloorOf()` |
| `mvpOf` | 由「base × rFloor」改「base × 2 ÷ rMvp」，参数 `flMul` → `rm`（传 rMvp，省掉每区重算） |
| `mvpAllee` | **删除**，三个调用点全改 `mvpOf`（判死线＝下限，不再有第二套数） |
| `advance` | `line` 判死、`floor` 做地板；残群计时改成 `s.N < line`；挤死门槛改 `s.N >= floor` |
| `settleFrame` | 换帧拉近改 `mvpFloorOf`（原来用 mvpOf＝旧 base，数值不变） |
| 生态面板 | 「可维持下限」直接显示 `line`；残群提示改成「密度 x× · 残群，N Myr 后绝迹」；倍率提示从「已按繁殖率 ÷1.60」改成「繁殖率让它低了 X%」 |
| `findStart` | `c.N < mvpOf(...)`（原 `ALLEE_FRAC × mvpAllee`，数值不变） |
| 迁徙/分化、支系 bfloor、落地人口 | 全改 `mvpFloorOf`（要的是「站住」，不是判死线） |
| 钩子 | `__mvp()` → `{line, floor, rMvp, ratio}`（删 `mvp`/`allee`）；`__rrec()` 的 `floorMul` → `rMvp`；`__show()` 的 `floor` → `rMvp` |

**保留但语义变了**：面板那一行「恢复 ×1.36　下限 8,140」里的数字现在就是判死线。
以前显示的是 base（判死线的**一半**），玩家看到「密度 1.0×」其实早就该死了——这是顺手修掉的误导。

## 五、探针

- 新增 `tools/_probe_rmvp.js`：rMvp 单调性/封顶/装饰权重、每区 `line ÷ rMvp` 一致性、
  地板 ≤ 线的一半、**同一块地「不买 r 死 / 买 r 活」的行为对照**。
- 改期望：`_probe_allee2.js`（阈值 2.5/2/3 → 1.25/1/1.5）、`_probe_allee3.js`（判线 2× → 1×）、
  `_probe_mvp.js` / `_probe_karea.js` / `_probe_temp.js` / `_probe_cold.js` / `_probe_show2.js` /
  `_probe_show.js` / `_probe_flight.js`（字段 `mvp`→`line`、`floor`→`rMvp`，`_probe_show` ① 的
  「羽冠风险 −0.008」期望已过期——risk 移出 `EFF_W` 后不进 fitb，改成期望 0）。
- 全绿：`rmvp / mvp / allee2 / allee3 / regdie / show / show2 / flight / temp / cold / karea /
  nodes / family(53) / sell / series / diettag / knowgate(10) / excl(59) / civ / mut /
  end3(bare|ascend|prevent|deflect) / seed(10) / pitch(13) / glide(9) / horn3`；`bmul` 前 1/2 = 2.457。

## 六、留给你调的两个旋钮

| 常量 | 现值 | 作用 |
|---|---|---|
| `R_MVP_SHOW` | 0.35 | 装饰的权重。设 0 = 只认纯 r，那装饰只剩恢复速度与落地人口两条通道 |
| `MVP_R_CAP` | 2.40 | 门槛最多压到 1/2.4 = 42% |

`MVP_FLOOR_REL=0.5` 定的是「低于线多少才开始计时」，调大更严（更快灭绝），调小更宽容。
