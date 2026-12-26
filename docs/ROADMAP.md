# 中生代演化 — 开发与发布路线图

> **当前主路线：路线 A（Web 核心架构 → PC 桌面用 Electron 上 Steam / Itch，移动端用 Capacitor 上 Android / iOS）**
> **保留可选项：路线 B（Godot 4 原生引擎迁移，预留目录 `godot/`）**

---

## 一、技术路线定位与边界

### 1. 主路线（路线 A）：为什么继续以 Web 架构为主轴
- 本作核心形态是 **2D 古地理 Canvas 地图 + 高密度策略 UI + SVG 演化树/群落散点图 + 大量精排版中文文本**，HTML/CSS/SVG + Canvas 2D 是天然最优技术栈。
- 现有 `game/` 已经过 430+ 次迭代，保留 Web 架构可 **0 返工继承全部生态仿真、地图渲染与 UI 美术**，直接把精力投入内容补全、AI 重设计与商业化发布。
- **发行形态升级**：正式版不再受限于单文件 `dist/中生代01.html` 的 base64 体积限制，而是以标准资源目录运行（独立音频、完整字体 `.woff2`、独立图片与二进制地图分片）；单文件脚本 `tools/build_standalone.py` 仅保留作“快速发单文件给朋友试玩”的分发方式。

### 2. 保留可选项（路线 B）：Godot 迁移兼容性约束
若未来决定加入大量 3D 地球仪、GPU 着色器演出或骨骼动画而启用 `godot/`，需始终遵守以下**引擎无关数据契约**，确保随时可低成本切换：
1. **所有策划源数据留在 `data/`**：演化树（`nodes_v103.json`）、路线、生态表与文案表不与 HTML/DOM 强绑定。
2. **所有原始美术与音频留在 `assets/`**：剪影部件（`assets/art/dino_parts.json`）、音效（`assets/sfx/*.wav`）、完整 15 首音乐（`assets/audio/*.ogg` + `manifest.json`）与 UI 参考稿（`assets/ui_mock/`）保持原始格式。
3. **古地理分片保持二进制/JSON 通用格式**：`game/map/f00.bin`–`f33.bin` 与 `attrs.json.gz` 均为标准数据结构，Godot 可直接读取。
4. **逻辑与表现逐步解耦**：后续拆模块时，尽量让纯仿真/数值/AI 模块不直接操作 `document` / `window`，便于未来跨引擎移植或做纯逻辑单元测试。

---

## 二、分阶段开发路线（路线 A）

### 阶段 0：工程化与发布地基（已完成雏形，待渐进深化）
- [x] 建立独立 Git 仓库与规范目录结构（`game/`、`data/`、`assets/`、`tools/`、`docs/`、`desktop/`、`mobile/`、`godot/`）
- [x] 原始 15 首 BGM 收归仓库 `assets/audio/`，消除外部硬盘绝对路径依赖
- [x] 建立统一命令入口（`package.json`）与本地无缓存开发服务器（`tools/serve_dev.py`）
- [x] 搭建 Electron 桌面壳脚手架（`desktop/`）与 Capacitor 移动壳预留（`mobile/`）
- [ ] **资源加载从 base64 解耦**：正式态直接读取独立字体 `.woff2`（彻底告别子集缺字）与 `assets/audio/` 全部曲目
- [ ] **渐进拆分 `game/game.js`（当前 12,009 行）**：按 `sim/`（生态与数值）、`ai/`（为 AI 重设计留出干净边界）、`map/`（地图渲染）、`tree/`（演化树）、`events/`（危机与文明）、`audio/`（音画）、`storage/`（存档抽象）拆分，并保持回归测试通过

### 阶段 1：核心体验闭环 & 兽脚类完全体 Demo（目标：可公开试玩 / EA 品质）
- [ ] **AI 与生态互动重设计** *(作者独立规划与主导)*：在干净的 `ai/` 模块边界内落地新的 AI 竞争/演替逻辑
- [ ] **补齐现有美术与音频缺口**：
  - 文明列 17 个节点剪影图（目前生物列 102/102 已齐，仅缺文明列）
  - 4 个大灭绝危机专属插图（`ete / toae / jkle / oae2`）
  - 利用 `assets/audio/` 全部 15 首曲目按年代/危机/文明分段配乐
- [ ] **首局交互式新手引导 + 术语浮窗**：覆盖选点 → 区卡承载力/适温/捕食 → 首个进化节点 → 扩张 → 应对危机
- [ ] **局外留存系统**：
  - 结局图鉴 / 演化档案（历史物种、存续年代、文明结局收集）
  - 成就事件系统（为 Steam 成就预留统一触发接口）
  - 存档抽象层 + JSON 导入/导出（Electron 落本地文件、Web 走 localStorage + 导出备份）
- [ ] **盲测与数值标定**：15–30 人外部盲测，重标定新食性后的判死线与中后期节奏

### 阶段 2：内容扩展 → 正式版 1.0
- [ ] **开放鸟臀类（Ornithischia）与蜥脚类（Sauropoda）**：数据驱动多类群架构 + 差异化核心机制（如蜥脚类巨型化代谢与迁徙、鸟臀类防御与集群植食）+ 专属事件与结局
- [ ] **难度分级与自定义沙盒**：探索 / 标准 / 真实灭绝压力等档位
- [ ] **文案抽离与多语言（i18n）**：先做中英双语，打开 Steam / Itch 海外古生物策略玩家市场

### 阶段 3：多端打包与商业发行
1. **公开试玩期（Web + 免费桌面 Demo）**：
   - Itch.io / 自有站点发 Web Demo，Steam 商店页上线免费 Demo 参加 **Steam 新品节（Next Fest）** 攒愿望单。
2. **PC 正式首发（Electron + Steam）**：
   - 使用 `desktop/` 打包 Windows / macOS（适配 Steam Deck 分辨率与快捷键）。
   - 在 `desktop/preload.js` 接入 `steamworks.js`（Steam 成就、Steam 云存档、Overlay）。
3. **移动端扩展（Capacitor + Android / iOS）**：
   - 基于 `mobile/` 复用同一套 `game/` 源码。
   - 音频补齐 `.m4a` / `.mp3` 以兼容 iOS WKWebView，接入原生文件存档、安全区与物理返回键。

---

## 三、常用命令速查

```powershell
# 本地开发运行（直接加载 game/，无需重新打 13MB 单文件）
npm run dev

# 构建数据 / 部件 / 单文件试玩包（dist/中生代01.html）
npm run build:data
npm run build:parts
npm run build:music
npm run build:standalone

# 一键运行全套校验（字体覆盖 + 内联资源 + 冒烟测试）
npm run check

# PC 桌面端（Electron）启动与打包
npm run desktop:install
npm run desktop:dev
npm run desktop:build
```
