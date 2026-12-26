# 新闻栏接入设计（v2026.290 草案）

> 2026-12-16 更新：新闻库已整体换为新版 127 条（编号 N001–N127，权重全部 0.1，旧 309 条全部退出；存档版本升至 2，旧档在启动时清理）。下文是 v2026.290 接入时的历史记录，交互与面板结构仍可参考，具体条数与示例字段已过时。

目标：把 `docs/新闻文案池.xlsx` 的 309 条接进现有的 `#newsbar`，并且做到
**可点开、点开不暂停、本局不重复、有历史与时间戳**。

---

## 0 现状（必须先说清）

| 已有 | 位置 | 现状 |
|---|---|---|
| `#newsbar` 滚动条 | index.html 1475 | 已存在（v2026.175），但 `pointer-events:none`，**点不了** |
| `showNews(html)` | game.js 4042 | 一条一条滚，62 px/s，滚的时候再调用返回 `false` |
| `tickNews(dt)` | game.js 4060 | 在 `advance()` 里，按**仿真秒**计冷却；55–100 s 一条；消息只有一条 Q 群广告 |
| `#modal` + `.sheet` | index.html 1581 | 事件卡面板（四角方块 + 28px 方格底 + 头带），**本身不暂停**，是调用处 `holdFor()` 停的 |
| `PERIOD` / `EPOCH` | game.js 821 | 时期与期的边界表，可直接拿来判当前时期 |

结论：**滚动与样式不用重做，要补的是数据、抽取器、记录、面板、可点性。**

---

## 1 数据层：`data/news.js`

新增生成脚本 `tools/build_news.py`，从 xlsx 出：

```js
window.NEWS = [
  { id:'G06', p:'通用', a:228, b:66, g:'地质', w:0.06,
    t:'河在平地上绕来绕去，凹岸越冲越深，凸岸越堆越高，最后自己把自己截断，留下一个月牙形的死水。',
    trig:'' },
  { id:'K32', p:'白垩纪', a:112, b:110, g:'鳄形类', w:0.10, t:'一头年轻的恐龙下河喝水……', trig:'' },
  …
];
```

- 体量：8794 个汉字 ≈ **40 KB**，对 11 MB 的成品可忽略。
- 构建时校验（缺一条就报错）：`id` 唯一、`t` 非空、`a > b`、`w ∈ {0.06,0.10}`、`trig` 在
  `arid_*|salt_apt|sea_*|anox_*|vol_*|fire_o2|imp_manic` 白名单内、逗号 ≤ 3。
- `p:'通用'` 的 26 条（地质）**不受时期过滤**，只看时间与触发。

---

## 2 抽取器

### 2.1 候选集

```js
function newsPool() {
  const per = periodOf(S.ma);              // 复用 PERIOD
  const t = S.news.seen;                   // Set
  return NEWS.filter(n =>
    n.a >= S.ma && n.b <= S.ma &&          // 时间窗（Ma 越大越老，注意方向）
    (n.p === '通用' || n.p === per) &&
    (!n.trig || trigLive(n.trig)) &&
    !t.has(n.id));
}
```

### 2.2 不重复：加权洗牌袋

只靠 `Math.random()` + `seen` 会有「最后剩三条迟迟抽不到」的尾巴，所以用袋子：

- 建袋：候选集里每条按权重放份数（地质 3 份、其余 5 份），整袋 `shuffle`。
- 抽：`pop()` 一个 id，**把所有同 id 的份全部删掉**，然后写 `seen`。
- 袋空 → 重建；重建后仍空 → 本局看完，静音直到下个时期。

这样一局里同一条**不可能出现两次**，同时不会出现「三千次抽不中最后一条」。

### 2.3 触发条件怎么判「正在发生」

现在没有现成的「事件进行中」状态（`Env` 只有衰减中的压力值）。最省事的做法：
在 `showEventBanner()` 里顺手记一笔。

```js
// showEventBanner 末尾
if (e.id) S.evWin[e.id] = S.t + EV_WIN;   // EV_WIN = 45 仿真秒
// trigLive('arid_*') → Object.keys(S.evWin).some(k => k.startsWith('arid_') && S.evWin[k] > S.t)
```

45 秒 ≈ 横幅 7 秒 + 压力衰减到半衰的时间，够「火山灰」在喷发后几分钟里被念出来。

---

## 3 冷却

| 参数 | 值 | 理由 |
|---|---|---|
| 首条 | 开局后 **10–14 s** | 现在 12 s，保持手感 |
| 间隔 | **24–40 s（真实秒）** | 一局 12–20 分钟 ≈ 20–30 条，覆盖率 ~8%，不至于满屏 |
| 让位 | `#evb.on` 或新闻正在滚 → 顺延 3 s 再试 | 两条横幅叠在一起最难看 |
| 计时基准 | **真实秒**（`dtReal`），不是仿真秒 | 现在是仿真秒，8× 速度下等于 4 秒一条，会刷屏 |

参数写成常量 `NEWS_GAP = [24, 40]`，探针可改，方便调。

暂停时不抽（`if (S.phase!=='play' || S.paused) return;`）——时间没走，新闻也不该来。

---

## 4 记录（本局历史）

```js
S.news = {
  seen: [],                 // 见过的 id（存档要存，读档不重播）
  bag:  [],                 // 当前袋子（不存，读档重建）
  log:  [],                 // [{ id, ma, ep, g, t }]，新→旧
  next: 10,                 // 冷却计时
};
```

- `log` 上限 **60** 条，超出丢最旧的（面板不会无限长）。
- 时间戳同时存 `ma`（228.0）与 `ep`（诺利期 / 晚侏罗 / 晚白垩世，从 `EPOCH` 取）。
- 进存档；`possess()` 换物种**不清**（还是同一局）。

---

## 5 面板

### 5.1 DOM

复用 `.sheet`（事件卡那套四角方块 + 方格底 + 头带），**新开一层**，不抢 `#modal`：

```html
<div id="newsp" aria-hidden="true">
  <div class="sheet np">
    <h2>本局新闻 <small id="npcnt">0 条</small></h2>
    <button class="ex" id="newspX" title="关闭（Esc）">×</button>
    <div class="nplist" id="nplist"></div>
  </div>
</div>
```

```css
#newsp{position:absolute;inset:0;z-index:31;display:none;
  align-items:center;justify-content:center;padding:20px;
  background:rgba(4,7,10,.72)}          /* 比事件卡 .86 淡：要能看见背后的地图在动 */
#newsp.on{display:flex}
.np{max-width:560px}
```

### 5.2 行

```
 228.0    │ 一条 …… 文案 ……
   Ma      │
```

- `grid-template-columns: 56px 3px 1fr; gap:10px`
- 时间戳：`font:500 9.5px var(--mono)`，右对齐，`Ma` 小一号淡一档。
- 类群色条：3px 宽，颜色取 `#newsbar` 那套类群色的同一张表。
- 正文：11.5px / 1.65，颜色 `--dim`。
- **顺序：新在上**（像聊天记录），顶部标「按时间倒序」。
- 纪元变化处插一条细线小标题：`· 三叠纪 ·`（用 `EPOCH`）；只在不暂停的列表里用，不额外分组。

### 5.3 空态

`还没有新闻。开局十来秒后开始播报。`

---

## 6 交互

| 动作 | 行为 |
|---|---|
| 点 `#newsbar` | 打开面板。`#newsbar` 改 `pointer-events:auto`、`cursor:pointer`、`title="查看本局新闻（不会暂停）"`；hover 边框从 `.40` 提到 `.55` |
| 面板打开 | **不暂停**：不调 `setPaused`、不调 `holdFor`，`advance()` 照跑 |
| 关闭 | `×` / `Esc` / 点遮罩空白 |
| 键盘 | `Esc` 链插在 `evo`/`eco` 之后、`closeCard()` 之前 |
| 未读 | 面板关着时来新条目，`#newsbar` 右上角加一个小青点（3px），打开即消 |

不做「点条目跳转」——条目没有可跳的目标，点了只是看。

---

## 7 探针

```
__news()            本局 log（按时间正序）
__newsPick()        强制抽一条并播（跳过冷却，用于截图）
__newsSeen()        seen 的 id 数组
__newsPanel(1|0)    开关面板
__newsForce(n)      连续抽 n 条，验证「无重复 / 触发条件不越界」
```

---

## 8 验收

1. `__newsForce(400)` 后 `log` 里 **id 无重复**；`seen` 长度 = 出现条数。
2. 无 `arid_*` 事件时连续抽 1000 次，`arid_*` 条目出现 **0** 次。
3. 面板打开 30 s，`S.ma` 继续下降（不暂停）。
4. 8× 速度下 60 s 真实时间只出 1–3 条（不刷屏）。
5. 存档 → 读档 → 之前见过的条目不再出现。
6. 手机 390×844：面板 94vw，行不折行错位；时间戳列不挤压正文。

---

## 9 已定（2026-12-08 作者拍板，全部落地）

| 项 | 定稿 |
|---|---|
| 频率 | **15–25 秒**一条（真实秒），约 50 条/局 |
| 顺序 | 新的在上，纪元变化插小标题 |
| 滚动时长 | **不封顶**，仍按字宽 /62 px/s |
| 未读提示 | **不做** |

## 10 实现落点（v2026.290）

| 文件 | 改动 |
|---|---|
| `tools/build_news.py` | 新增。xlsx → `docs/play/data/news.js`（309 条，53 KB）。改表后必跑 |
| `docs/play/data/news.js` | 生成物，别手改 |
| `docs/play/index.html` | `#newsbar` 改 `pointer-events:auto` + hover；新增 `#newsp` 面板 DOM 与 CSS；引入 `data/news.js` |
| `docs/play/game.js` | 新闻系统重写（`NEWS_DB` / `NEWSX` / `newsFillBag` / `newsPick` / `tickNews` / 面板）；`S._evWin`；`showEventBanner` 记窗口；`frameStep` 用真实秒推进；Esc 链；`__start` 探针 |
| `tools/build_standalone.py` | 数据内联列表加 `news` |

面板：`z-index 31`，遮罩 `rgba(4,7,10,.72)`，`.sheet` 复用，行 `54px | 3px | 1fr`。

探针：`__news / __newsSeen / __newsPick / __newsForce / __newsPanel / __start`。

实测：42 s 出 2 条（含开局传讯）；面板开 3 s，`S.ma` 走 0.6 Myr（不暂停）；
`__newsForce(400)` 在 228 Ma 抽干 53 条、重复 0、带触发条件的条目泄漏 0；
打开 `arid_*` 窗口后 5 条干旱类条目入场。
