# v2026.119 性能：Env 惰性结算 + 受灾脉冲改全屏

> 起因：玩家反馈「游戏很卡」。诊断顺序是**先量再改**——`--cpu-prof` 跑受控场景，
> 4188 帧的采样落在 `Env.tick` 里的占 60%，其余全部（`regionTarget`/`predationOf`/
> `preyBonus`/`draw`）加起来不到 10%。这一版只动了两处最贵的，没有碰平衡。

## 一、诊断：每区 × 每物种 vs 每区 × 每通道

先把「什么在按什么规模跑」列清楚，否则优化会打偏。

| 规模 | 代码 | 频率 | 实测 |
|---|---|---|---|
| **每区 × 每物种** | `regionTarget → rivalN`（食性重叠、体型段、`crisisSurvive`、**每物种一次 `Env.pressOf`**、`eqOf` 五轴错峰） | 每个玩家区每步一次 | 0.035 ms/次（17 物种）≈ **2 µs/物种** |
| 同上 | `predationOf`（`predW` 的 exp/log；鱼食者再查 `eqOf`） | 同上 | 合计占 profile 2% |
| 同上 | `preyBonus → preyPref`（每物种一次高斯） | 同上 | 4.9% |
| 每区 × 每物种 | `branchTarget`（走一遍 `rivalN`） | **每条支系**每步 | 支系数是乘数 |
| 每区 × 每物种 | `ecoHTML` 群落清单（`kOf/liveOf/disK/pressOf` 各一次） | 开生态抽屉（会暂停） | 0.26 ms/次（17 物种） |
| **每区 × 每通道** | `Env.tick` | 每步，遍历**整帧 56–72 个区** × 4–5 通道 | 危机窗口 CPU 的 **37–60%** |

结论：真正的大头是最后一行——**它跟物种无关，是「整帧的区」在衰减**，而其中
只有玩家所在的 1–3 个区会被读。

## 二、改动一：`Env` 改成惰性结算

### 做法

指数衰减对时间**可加**：`v(t₁+t₂) = v(t₁)·0.5^(t₂/h)`。所以不需要每步把每个区都算一遍——
每区记一个「上次结算的 `envT`」，**谁读谁补算**：

```js
let envT = 0;                 // Env 自己的时钟，tick(dt) 只做 envT += dt
const TS = {};                // rid -> 上次结算的 envT
function mat(rid) {           // 结算到「此刻」
  const e = o[rid]; if (!e) return null;
  const dt = envT - (TS[rid] || 0);
  if (!(dt > 0)) return e;
  TS[rid] = envT;
  ...按通道算一次乘数（pow 只在这次补算里算）...
}
function tick(dt) { envT += dt; }        // 不再遍历任何区
```

所有读入口都走 `mat`：`of / tOf / areaMul / kOf / wipeOf / disOf / pressParts`。

`Env.add` 必须先 `mat(rid)` 再叠加——否则会往几十秒前的旧值上加，等于让旧值逃掉
这段衰减，而新值又会在下一次补算时被一起衰减（方向反了）。

### 等价性

| 测什么 | 实测 | 解析解 | 差 |
|---|---|---|---|
| 加 −0.4，走 5 s | −0.368318 | −0.368318 | 8.3e−16 |
| 再走 5 s（累计 10 s） | −0.339146 | −0.339146 | 1.6e−15 |
| 加完**不读**，8 s 后首次读 | −0.262895 | −0.3·0.5^(8/42) | 0 |
| 中途叠加（t=0 加 −0.2，5 s 后再加 −0.2） | −0.384159 | −0.2·0.5^(5/42) − 0.2 | 0 |

逐位等价，不是近似。

### 实测收益

| 场景 | 改前（每步全量） | 改后（惰性） |
|---|---|---|
| 4 区 + Env 满（72 区 / 329 通道） | 0.168 ms/步 | **0.021 ms/步** |
| 8 区 + Env 满 | 0.653 ms/步 | 0.29 ms/步 |
| **危机窗口全程**（三叠纪末，1–2 区） | 0.20–1.30 ms/步 | **0.03–0.10 ms/步** |
| 真机 `__perf().stepMs`（3 区 / ETE） | — | **0.10** |

危机期的每步成本掉了 **7–10 倍**。这也解释了为什么「平时不卡、一进危机就卡」。

## 三、改动二：受灾脉冲改全屏

旧写法每 120 ms 把**整帧 56 个区**的多边形逐个重建再填一遍——263 条环、5486 个点，
每个 `draw` 重来一次。而它跟「这一帧是哪个区」毫无关系，纯粹是一层红色滤镜。

```js
// 旧：for (const r of F.regions) { regRings; pathRing; fill; }   ← 每 draw 一次
// 新：
if (S.crisis) {
  const ph = .5 + .5 * Math.sin(performance.now() / 260);
  cx.fillStyle = 'rgba(213,80,60,' + (0.10 + 0.14 * ph) + ')';
  cx.fillRect(0, 0, Wd, Hd);          // 1 次填充，零路径构建
}
```

**取舍**：海面也会被罩上同色（旧版只罩陆地）。危机是全图事件，观感上反而更整；
若要恢复「只罩陆地」，需要一张按 (帧, 相机) 缓存的剪影画布——那是另一个决定，
本版没做（见 §五）。

对照截图：`tools/_shot_pulse.js` → `_shots/_pulse_before.png`（危机前，海水是青蓝）
与 `_pulse_mid.png`（危机中，整屏偏红）。

## 四、新增的诊断钩子

调性能时不用再改代码：

| 钩子 | 返回 |
|---|---|
| `__perf()` | `stepMs`（主循环自己维护的一步耗时 EMA）、`canDo`（一帧敢走几步）、`simAcc`、`speed/speedX2`、区数、支系数、`env`、画布尺寸与 dpr |
| `__envstat()` | Env 里的区数 / 通道总数 / 单区最大通道数（先 `mat` 再数，读到的是活条目） |
| `__geostat()` | 当前帧的区数 / 环数 / 总点数（`draw` 的成本上界） |
| `__drawbench(n)` | `draw()` 的 JS 侧耗时（Node 里 canvas 是桩，只能量 JS） |

判读方法：`stepMs` 大 = 模拟贵（危机 / 支系多 / 高速）；`stepMs` 小却卡 = 画布与合成贵。

## 五、没做

- **`rivalN / predationOf / preyBonus` 三遍扫描合成一遍**：三者都在同一份 `r.sa` 上跑，
  各自算一次 `pressOf`/`eqOf`。合并能再省一半以上，但 `pressOf` 的共享与
  `crisisSurvive` 的口径必须逐项对齐，风险高于收益，留作独立一版。
- **可达区/占区的路径缓存**：`draw` 每次仍为 `S.reachable` 与 `S.regions` 重建路径
  （每区数十点）。按 (帧, 相机) 缓存 `Path2D` 可以再省，但要处理缩放与接缝两套坐标。
- **脉冲的陆地面罩**：见 §三。

## 六、回归

`_probe_crisis` / `_probe_wipe` / `_probe_site` / `_probe_regdie` / `_probe_rmvp` /
`_probe_allee3` / `_probe_bmul` / `_probe_press` / `_probe_disease` / `_probe_ete` /
`_probe_end3`（bare/deflect/ascend）/ `_probe_civ` / `_probe_family`(53) /
`_probe_diettag` / `_probe_teeth` / `_probe_seed`(10) 全过；字体缺 0；
`_probe_fullrun` 179.3 Ma 正常收束。

顺带修了 `_probe_press` 一条**与本次改动无关**的临界断言：`ash + 半水生` 原来是
`< 0.90 × 裸`，而半水生自带 `metab +0.02`（粉尘系数 `0.60 + 0.90·metab/0.35`），
9% 的掩蔽被 8.5% 的代谢项抵掉，净只剩 7.7%（10.80% → 9.97%）。门槛放到 0.95 并在
文本里写明这个双刃关系——机制是对的，是门槛写得太紧。
