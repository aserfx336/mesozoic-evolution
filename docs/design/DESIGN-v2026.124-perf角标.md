# v2026.124 `?perf=1` 诊断角标

> 上一版把模拟侧压了 59%，但手机上到底卡在哪，只有真机能回答。这一版只加一个
> 显示。**v2026.124 起默认显示**（`?perf=0` 关），不再需要记参数。不改任何数值。

## 显示什么

```
step 0.39 ms  (canDo 25)
frame 16.7 ms  (60 fps)
draw 2.1 ms
区 12  支系 16  72.0 Ma
```

| 行 | 来源 | 判读 |
|---|---|---|
| `step` | `stepMs`，`advance()` 单步的指数滑动平均 | > 3 ms ⇒ 模拟贵 |
| `canDo` | `STEP_BUDGET_MS / stepMs`，本帧敢走几步 | 被压到 1 ⇒ 时间在欠账 |
| `frame` | 实际帧间隔（`dtReal`，已 clamp 0.25 s）的滑动平均 | 与 fps 是同一个数 |
| `draw` | `draw()` 的 **JS 侧**耗时，不含浏览器光栅化 | 大 ⇒ 画布/路径贵 |

**判据**：`step` 小、`frame` 大 ⇒ 卡在画布或合成；`step` 大 ⇒ 卡在模拟。
2016 手机上的典型读数（推算）：后期 12 区 16 支系 `step` 1.2–2.0 ms、
`frame` 18–25 ms、`draw` 8–15 ms —— 那就该动 `draw()` 的 120 ms 重投影节流，
而不是再优化模拟。

## 实现要点

- **默认开**：没有 `perf` 参数时显示；`?perf=0` 关。但 `?auto=*`（自动跑 / 截图 / 探针）
  默认**关**——那些场景自带 `#dbg` 面板，且角标会污染截图；要在那里面看就显式 `?perf=1`。
- 位置在**左上角**（`left:22px; top:74px`，窄屏 `12/92` + `env(safe-area-inset-top)`）：
  它接手的是原 `.htag.tl`「MESOZOIC / WORLD MAP / SECTOR 04 PANGEA」装饰标签那块——
  那条标签连同 `.htag.tl` 的 CSS 一起删了（无信息量，纯装饰）。
- 窄屏（<720 px）自动缩一号字（10px / padding 5×7 / min-width 132）。
- `PERF_ON` 在文件开头（`dpr` 旁边）求值。**不能放在主循环旁边**：`requestDraw()`
  在 1500 行附近就引用它，`const` 有 TDZ，初始化阶段的那次重绘会直接抛 ReferenceError。
- 关闭时：`perfTick()` 第一行 return，`requestDraw()` 多一次分支。零 DOM、零分配。
- 打开时：每帧两次 `performance.now()`（≈0.1 µs）、每 250 ms 一次 `textContent` 赋值。
- DOM 用 `position:fixed` + `pointer-events:none`，不挡点击；`try/catch` 包住，
  老浏览器或桩里失败也不影响主循环。
- `draw` 的计时包在 `requestDraw` 的 rAF 回调里，只包热路径；直接调 `draw()` 的
  那几处（改尺寸、字体就绪、贴图加载）不计入，它们是一次性的。

## 怎么用

- 默认就显示。嫌它碍眼：`…/中生代01.html?perf=0`，或把文件开头 `PERF_ON` 的默认值改成 `false`。
- 自动跑 / 截图要带上它：`?auto=2&perf=1`。
- 确认这台设备到底开没开：控制台 `__perfOn`（布尔）。原始数据仍是
  `__perf()` / `__envstat()` / `__geostat()` / `__drawbench(n)`。

## 回归

这一版不碰模拟。`_probe_scan_golden`：409 680 标量 0 差异；`_probe_fullrun` 全程无异常；
`_probe_eqmemo` 全过；字体 0 缺字。

四种参数在桩里逐个验过 `__perfOn`：无参数 `true`、`?perf=0` `false`、`?perf=1` `true`、
`?auto=2` `false`。`?perf=1&auto=2` 时角标 2 秒刷新 45 次、无 loop 异常。

