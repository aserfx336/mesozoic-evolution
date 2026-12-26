# v2026.28 后期卡顿：主循环的性能修复

手机上玩到后期会卡死。这一版不碰任何数值，只改「怎么算」——所有可观测的输出
（K、N、五轴、猎获、逃脱、繁殖率、通道加成）改动前后**逐位相同**。

---

## 一、症状与量法

复现条件：390×844、DPR 3、90 Ma、121 个节点全点、6 个区（上限 12 个）。

用 `tools/_perf_browser.py` 在真 Chromium 里量 4 秒的 rAF 帧率与仿真推进量：

| 局面 | 旧 | 新 |
|---|---|---|
| 6 区 / 121 节点 / 4× | **6.7 fps**，4 秒只推进 26.6 仿真秒 | **59.8 fps**，32.1 秒（满速） |
| 12 区 / 121 节点 / 4× | **3.4 fps**，13.8 秒 | **60.3 fps**，32.3 秒 |
| Node 侧同局面（纯 JS） | 88.9 ms/帧 | **2.7 ms/帧** |

`tools/_perf_load.js`（Node 里按 rAF 驱动，不含真实 DOM）与
`tools/_perf_browser.py`（真浏览器）两套尺子，互为对照。

---

## 二、根因：四件事，一条是正反馈

### 2.1 每次调用都把整副身体重新解析一遍（占 42%）

`axSum / fitBonus / cursOf / myEco` 的老写法都是：

```js
for (const id of owned) {
  const eff = effOf(n);                    // 选分段
  const re = new RegExp(key + '...(\\d+)'); // 每次新建正则
  while ((hit = re.exec(eff))) ...
}
```

而 `regionTarget` 每区每一步都要问 `fitBonus / preyBonus / vegMatch / tempAt`，
它们又层层调 `senseIdx / jawIdx / forageIdx / cursOf / myEco`。后期
**121 个节点 × 12 个区 × 每帧十几步** ≈ 每帧上百万次正则匹配。

CPU 采样（`--cpu-prof`，111 秒样本）的自身耗时：

```
41.8%  axSum        21.5%  massOf（被 effOf 反复调用）
 7.3%  fitBonus      5.6%  myEco（被 rivalN 每区每步调用）
 3.2%  cursOf
```

### 2.2 落后就补课——这条正反馈是「越玩越卡」的真正形状

```js
while (simAcc >= SIM_STEP && n < 60) { advance(SIM_STEP); ... }
```

一帧跑不动，`simAcc` 就攒到下一帧，下一帧要补的更多，于是更跑不动。手机上的
表现就是「一开始还行，越到后期越像幻灯片」。

### 2.3 面板每帧重算 + 每帧重写 DOM

`paintHUD` 每帧做：`myEco`、`vegFitRid`、`predationOf`、`preyBonus`、`channelFit`、
`rRecover`，外加 **`affordableCount()`（遍历 121 个节点逐个 `canBuy`）**，然后
`innerHTML = ...` 写五个节点。手机上每次 `innerHTML` 都要重新解析 + 布局。

### 2.4 `regionOf` 是线性 find

`FR[fi].regions.find(...)` 扫五十多个区，而它在热路径上每区每步要被问好几次。

---

## 三、改法

### 3.1 两层缓存（`parseEff` + `ownedAgg`）

```js
parseEff(eff)      // 同一条 eff 串只解析一次，落进 EFF_PARSE（一百来条）
ownedAgg()         // S.owned 的合计：各轴净和 + fitBonus 的加权项 + 文明数 + 翼型
```

`ownedAgg` 由一个「代」号 `AX_GEN` 管着：买/退节点、改体型、每步推进、每次刷面板
都会 `bumpAx()`，缓存作废。**另外还校 `S.owned.size`**——读档或调试钩子直接改 Set
时不会 bumpAx，只靠代号会读到上一套身体。

`effOf` 的每节点分段选择也按代缓存（`effByMass` 看体重、`effByNode` 看 owned，
两者都在代的粒度内不变）。

四个消费方全部改成读缓存：

| 函数 | 改动 |
|---|---|
| `axSum(owned, key)` | `owned === S.owned` 时读 `ownedAgg().ax[key]`；支系的 Set 仍走遍历，但用解析好的 token |
| `fitBonus()` | `let b = ownedAgg().b`（口径不变：`EFF_W` 里登记过的轴 × 值，`metab` 反号） |
| `cursOf(owned)` | 同上 |
| `myEco(owned)` | 同上，含翼型取 rank 最大的那个 |

### 3.2 推进预算：落后不补课，改成放大步长

```js
const canDo = clamp(floor(STEP_BUDGET_MS / stepMs), 1, 90);   // 一帧最多花 10 ms 推进
if (need <= canDo) { 按 1/60 走完 }
else              { 压到 canDo 步，每步 dt = simAcc / canDo }
```

关键在 else 这一支：**时间一秒不丢，只是积分变粗**。`advance(dt)` 本来就是按
`dt/tau` 做弛豫、按 `dt` 累 EP，任意 dt 都成立。这样弱机上游戏会「慢放」，
而不是「卡死」，而且不会攒下欠账。

`stepMs` 用指数滑动平均（0.20 权重）跟踪正常一步的耗时，单帧抖动不会把预算一路压低。

### 3.3 面板改成「输入变了才重算」+ 只写变了的文本

右侧生态面板（五轴 / 觅食层 / 立地兑现 / 感知 / 猎获 / 逃脱 / 通道 / 恢复 / 求偶）
**跟时间无关**，只由三件事决定：

| 输入 | 为什么 |
|---|---|
| 节点集（`AX_GEN`） | 买、退、变异、跨档、体型微调都会 +1 |
| 当前帧 `S.fi` | 换帧就换植被与群落，兑现率与猎获跟着变 |
| 选中区 `S.sel` | 「兑现 / 猎获 / 逃脱」都是**这片地**的读数 |

所以用签名比对，而不是定时器：

```js
const ecoKey = AX_GEN + '|' + S.fi + '|' + selRid + '|' + S.diet + '|' + S.tier + '|' + S.trim;
if (ecoKey !== hudEcoKey) { hudEcoKey = ecoKey; 重算并重写 }
```

**第一版用的是 320 ms 定时刷新，那是错的**：玩家站着不动时节点没变、区没换，
这块读数根本不该动；而换了区又必须立刻变——定时器两头都不对。现在零成本
（比一次字符串比较还便宜），且改区后**下一帧**就更新，买完节点也一样。

仍然保留节流的是两块**真的随时间动**的东西，3 Hz：

- `#statline`（区数 / 面积 / 支系 / 总种群 / 繁盛度）——`totalN` 每帧都在变
- 进化角标上的可买数 `affordableCount()`——它跟 EP 走，遍历整棵树逐个 `canBuy`

`setHTML / setTxt` 用 `WeakMap` 记住每个元素上次写的值，相同就不写：`#ma` 一帧里
通常只变 0.0 位，没必要每帧重新解析一次 `innerHTML` 再重排。

### 3.4 `regionOf` 建索引

每帧第一次调用时建 `Map<id, region>` 挂在帧对象上，之后 O(1)。

---

## 四、等价性怎么验的

`tools/_probe_equiv.js`：把新旧两份成品同时加载，逐个状态比对
`fitb / 五轴 / 猎获(frac,fight,base,add) / 逃脱(up,P,P0) / 繁殖(mul,floor) /
通道 / 知识 / N / B / cell(N,K) / 温度兑现`。

覆盖 4 帧 × 3 体型档 × 9 种节点集 × 2 食性 = **216 个状态，差异 0**。

`tools/_probe_cache.js` 单独验作废：买 `大脑化` → `fitb 1.096 → 1.1193`、
感知 `0 → 0.181`；再读一次数值不变（命中缓存）；跨档 6→9→3 数值跟着走。

---

## 五、留给以后的约定

1. **任何直接改 `S.owned` 的地方都要 `bumpAx()`**（`S.owned.clear()` 也算）。
   现在的 9 个修改点都已加上；再加新的（读档、成就赠送）别忘了。
2. **`S.owned.size` 是兜底校验**，不是主路径——别指望它兜住「换一个节点、
   数量不变」的情况。
3. **`stepMs` 只在主循环里更新**。如果以后把 `advance` 搬到 Worker，这套预算要
   一起搬。
4. **bot 的末局 N 本来就不能当验收指标**（见 `DESIGN-v2026.25 §11.4`）；这次
   步长可变，随机抽样次数会随机器快慢变化，末局 N 的方差只会更大。看单节点边际。
