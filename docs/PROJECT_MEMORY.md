# 项目工程记忆与防踩坑清单（mesozoic-evolution）

核心细则见 `docs/reference/数值口径速查.md`、`docs/前端规范.md`（若在原归档目录查看 `docs/design/` 或 `docs/CHANGELOG_ARCHIVE.md`）。

## 构建与校验
- 源码在 `game/index.html` 与 `game/game.js`，运行时数据在 `game/data/` 与 `game/map/`。
- 单文件试玩成品 `dist/中生代01.html` 由 `python tools/build_standalone.py` 生成，**不要直接修改成品**。
- `data/nodes_v103.json` 手工维护，不要重跑 `build_v103.py`，只 `n.eff` 生效。
- 改任何文案必跑 `python tools/check_font_coverage.py`（必须 0 缺字）；改内联图必跑 `python tools/check_inline_assets.py game/index.html`；逻辑改动必跑 `node tools/smoke_standalone.js dist/中生代01.html`（或直接 `npm run check`）。
- 原始音乐文件在 `assets/audio/`（15 首 `.ogg` + `manifest.json`），通过 `python tools/pack_music.py` 按需打入单文件版 `game/data/music.js`。
- 调试钩子：进局 `__start(rid)`，定步长推进 `__step(sec)`；真窄屏验证用 390 视口。

## 数值口径与六大坑
- `fitb = (1+取食)(1+可达)/(1+支出)`；中位 0.36 %/EP；护栏 `OWN_CAP_ABS=160`、`B_PAY_FLOOR=.60`；判死线 `.10×REF_DENS×max(面积,.2)÷rMvp`（新食性后待重标定）。
- 六坑：① 加轴必进 `B_INTAKE/B_ACCESS`；② 同名键后写覆盖；③ 分段是重写；④ `vegFitRid/habFit` 缓存键含 diet、别重排乘法；⑤ Env 惰性：`add` 前先 `mat`；⑥ `tempFit` 只在 `cellOf` 乘一次。
- weapon：`W = 1 − e^(−Σ/1.2)`；竞争 `n* = 1 + 0.35W·b/(n+b)`；肉食 ×(1+0.55W)；鱼食 ×(1+0.35W)；防御 `exp(−0.112P(1−0.45W))`。
- 灾害：tox/ash/uv/fire 走 `pressOf`，pop/wipe/hardKill 不可折减；K–Pg 落点 `R09-d`；0 区＝灭绝；`__jump` 不清 Env。`myEco()` 按 `AX_GEN` 缓存只读。

## 节点与食性
- `prev`＝与、`prevOne`＝或；`depth = 1 + max(max(prev), min(prevOne))`，tier = depth；T0/T1 = 6、每层 +2；全树 EP 1003。
- 食性：`f_d = clamp(acc+width, 0, 1)`，最高条 clamp 外 +0.2；`p = f/Σf`；`DIET_BASE` 全 0；`FISH_N_CAP` 逐列 pisc ≤ 2×carn。
- 改节点 id 必须连同 `data/theropod_routes_v103.json` 一起改。系列 `SERIES={tooth:8, skull:3}`；`canBuy` 认 prev/prevOne/excl/cost/maxMass/minMass/体型±1。

## 前端与界面约定
- **进化页滚动性能**：`#wires`（整页大 SVG 连线层）须保持 `will-change:transform;transform:translateZ(0)` 提合成层；`frameStep` 里 `if (!evoOpen)` 才 `paintHUD/requestDraw`。
- 字体栈 `Zalando Sans` 在 `LXGW WenKai` 前；`:root` 两次主题层第 2 处生效；全项目停用「·」分隔符；主题青 `#78e6be`。直改 `S.owned` 后必须调 `bumpAx()`。
- CSS 双层覆盖：`#card`/`#drawer`/`.btn`/`.sheet` 各有两层定义，改样式只改第二层；`background:` 简写会清 `background-image`。
- `#tlbar`：两槽从中间往外长，`--dsz=--dc=28`；窄屏 `#rail top:146px`、`#card top:198px`、`#evb top:142px`。
- 顶栏方钮 `#setBtn/#pauseBtn/#musicBtn` 带 `.kbtn`，暂停态用金边 `rgba(240,206,142,.95)`；选择器需带 `#top`。

## 文明与新闻
- 文明：K 价 推 140 / 拦 220 / 飞 210 互斥，优先级 飞 > 拦 > 推；`epRate = .027(1 + 15f^1.5 + mf)`；结局 `文化累积 && 定居 && K ≥ 90`；`S.ma` 由系统派生不要手改。
- 新闻：`game/data/news.js` 由 `tools/build_news.py` 生成；127 条；冷却 15–25 秒；`#newsp` z-index 31。
