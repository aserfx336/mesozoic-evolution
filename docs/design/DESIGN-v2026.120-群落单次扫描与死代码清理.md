# v2026.120 群落单次扫描 + 死代码清理

> 上一版（`DESIGN-v2026.119`）把 `Env.tick` 改成惰性结算，危机期每步 0.20–1.30 → 0.03–0.10 ms。
> 这一版处理它旁边那条线：`r.sa`（一个区的物种表）被**扫了三遍**。同时按作者要求，
> 把几轮优化留下的残存代码逐个审过、删净。

## 一、三遍扫描合成一遍

| 原来 | 算什么 | 每物种读的字段 |
|---|---|---|
| `rivalN` | 竞争生物量 `B` | 名 / 数量 / 体重 / 食性 + `pressOf` + `eqOf` |
| `predationOf` | 捕食压力 `pr`（down/up/计数） | 名 / 体重 / 食性 + `predW` +（鱼食者）`eqOf` |
| `preyBonus` | 猎物构成（可食份额、会反抗的份额） | 名 / 数量 / 体重 + `preyPref` |

三者读的是同一组字段。现在由 `scanSpecies(rid, r, o)` 一遍出三份结果，`o` 里用
`wantB / wantPr / wantPy` 选要哪几份（支系只要 `B`，面板只要 `pr`）。

### 唯一的技术障碍：`preyBonus` 依赖 `pr.down`

`down` 由肉食/植食**计数比**决定，要等循环结束才算得出来；而猎物那一份里
`w = 1 − (1−down)·pref` 每个物种都要用。用代数恒等式把 `down` 提出来：

```
w = 1 − (1−down)·pref
Σbio·w        = S0 − (1−down)·S1     (S0=Σbio, S1=Σbio·pref)
Σbio·pref·w   = S1 − (1−down)·S2     (S2=Σbio·pref²)
Σbio·gauss·w  = G0 − (1−down)·G1
```

循环里只累加与 `down` 无关的四个和，出循环后一次代入。数学上恒等，只差浮点重结合。

### 等价性证据（不是"看着一样"）

`tools/_probe_scan_golden.js` 把 `regionTarget` 的全部产物（`N / B / pr.*`）按
**34 帧 × 3 体型档 × 2 食性 × 2 构筑 × 全帧所有区**导出，改动前后逐值比对：

```
记录 20 484 条　标量 348 228 个　差异 0（12 位有效数字）
```

## 二、实测：这不是一次速度优化

危机态（三叠纪末、Env 满 56 区/224 通道、15 物种），`regionTarget` 单次：

| 版本 | 3 次取样 |
|---|---|
| 合并前（三个专用循环） | 0.0426 / 0.0430 / 0.0446 ms |
| 合并后（一个循环三种分支） | 0.0449 / 0.0433 / 0.0488 ms |

**在噪声内，甚至略慢。** 原因是一个循环体里塞三种分支，V8 的类型反馈与寄存器分配不如
三个各自专用的循环。中途试过两处补救（`eqOf` 按需查、食性级缓存 `pressOf`/`dietOverlap`），
把差距压回噪声，但没有翻盘。

结论要写清楚：**这一版的收益是结构，不是速度。**

- 一份字段只读一次，三个结果同源，不会各自漂移；
- `preyParts`（诊断）不再有第四份循环体，直接复用原始和；
- 三个死参数、一个重复常量、一处系数不一致被清掉（见 §三）。

如果哪天要真的从这条线里抠速度，方向是**把 `pressOf` / `crisisSurvive` 变成按
(区, 食性) 的预算表**，而不是继续合循环——那要动危机期的标定，属于独立一版。

## 三、审过并删掉的残存代码

| 位置 | 删了什么 | 为什么是死的 |
|---|---|---|
| `predationOf(rid, r, myN)` | 第三参数 `myN` | 签名接进来，正文一次都没读。11 个调用点一起清 |
| `rivalN(r, m, owned, …)` | 第三参数 `owned` | 函数体里 `const own = owned \|\| S.owned` 赋值后从未被读 |
| `pressParts(rid, diet, mass, owned)` | 第三参数 `mass` | 正文一次没读；体型那一维由危机段的 `bands/hardKill` 收税（注释原本就这么写） |
| `Env` 导出 | `_ts` | 惰性结算引入，但没有任何消费者 |
| `fireEvent` | `meMass` | 只剩声明，两处使用随 `pressOf` 改签名一起消失 |
| `preyParts` | 自己那份 `for...in` 循环 | 与 `preyBonus` 逐行重复；改调 `scanSpecies(wantPy)` |
| `predationOf` / `regionTarget` | 两份内联的零压力对象 | 合并成 `PRED_ZERO` 常量（原来两份字段顺序还不一样） |
| `preyParts.forageMul` | `0.30` → `0.24` | 诊断显示 0.30，`preyBonus` 实际用 0.24；`__four` 读它会读错 |
| `Env.tick` | 逐区衰减循环 | v2026.119 已改成 `envT += dt`，这里只保留结论 |
| `draw()` 受灾脉冲 | 整帧 56 区逐个 `pathRing`+`fill` | v2026.119 已改成一次 `fillRect` |
| `__ev()` | `Object.keys(Env._o).length` | 惰性衰减下会数到"没人读过"的原始条目，改成先 `mat` 再数 |

函数级扫描（"只定义、从未被调用"）现在只剩 `loop`（经 `requestAnimationFrame` 引用）与
`openTimeline`（挂在 `#evBtn.onclick`）——都不是死代码。

## 四、回归

`_probe_press` / `_probe_crisis` / `_probe_wipe` / `_probe_site` / `_probe_regdie` /
`_probe_rmvp` / `_probe_allee3` / `_probe_bmul` / `_probe_disease` / `_probe_ete` /
`_probe_end3`（bare/deflect/ascend）/ `_probe_civ` / `_probe_family`(53) /
`_probe_diettag` / `_probe_teeth` / `_probe_seed`(10) / `_probe_all` / `_probe_axes` 全过；
字体缺 0；`_probe_scan_golden` 348 228 个标量 0 差异。

## 五、没做

- `trySqueeze`（挤死竞争者）也扫 `r.sa`，判据与 `rivalN` 同源但结论不同（飞行轴不参与），
  没有并进 `scanSpecies`——它是**玩家动作**触发的，不在每步路径上。
- `competitorsOf2`（卡片里的竞争者清单）同理，开卡片时才跑。
- 危机期 `pressOf` 的按食性预算表（见 §二结尾）。
