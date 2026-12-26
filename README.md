# 中生代演化（Mesozoic Evolution）

一个写实向的中生代生态演化模拟游戏。

- **当前开发与发布主路线（路线 A）**：基于 Web 源码持续演进，PC 端通过 **Electron**（`desktop/`）发布 Steam / Itch，移动端通过 **Capacitor**（`mobile/`）发布 Android / iOS，同时保留单文件 HTML 试玩打包。
- **保留可选项（路线 B）**：所有核心源数据（`data/`）、原始美术/音频（`assets/`）与古地理地图分片（`game/map/`）均保持引擎无关格式，预留 `godot/` 目录以支持未来按需迁移至 Godot 4。

详细规划见 [`docs/ROADMAP.md`](docs/ROADMAP.md)，项目防踩坑与规范速查见 [`docs/PROJECT_MEMORY.md`](docs/PROJECT_MEMORY.md)。

## 目录结构

```text
mesozoic-evolution/
├── game/              # 核心 Web 游戏源码与运行时资源（路线 A 主工作区）
│   ├── index.html
│   ├── game.js
│   ├── data/          # 运行时数据 (world.js, tree.js, events.js, ptable.js, parts.js, music.js 等) 与插图
│   └── map/           # 34 帧古地理地图分片 (f00.bin–f33.bin) 与 attrs.json.gz
├── desktop/           # [路线 A] Electron 桌面发行壳（Windows / macOS / Steam）
├── mobile/            # [路线 A] Capacitor 移动端发行预留（Android / iOS）
├── dist/              # 单文件 HTML 试玩产物（已 gitignore，由 build_standalone.py 生成）
├── assets/            # 引擎无关的原始美术/音频资源（路线 A 与路线 B 共用）
│   ├── audio/         # 15 首原始 BGM (.ogg) 与 manifest.json
│   ├── sfx/           # 原始音效文件 (.wav)
│   ├── art/           # 恐龙剪影部件 JSON、编辑器与示意图
│   └── ui_mock/       # UI 原型稿 (.html / .png / .miora)
├── data/              # 引擎无关的核心策划源数据 (nodes_v103.json、theropod_routes_v103.json 等)
│   └── xlsx/          # 策划数值表与文案表
├── tools/             # 构建、开发服务器与自动化校验脚本
├── docs/              # 路线图、工程记忆、历代设计文档与参考资料
│   ├── ROADMAP.md
│   ├── PROJECT_MEMORY.md
│   ├── design/
│   ├── reference/
│   ├── tables/
│   └── CHANGELOG_ARCHIVE.md
├── godot/             # [路线 B · 可选项] 预留的 Godot 4 原生引擎迁移目录
└── package.json       # 统一开发、构建、校验与桌面打包命令入口
```

## 快速开始

在仓库根目录执行：

```powershell
# 1. 本地开发服务器（直接运行 game/，改完即刷新，无需每次打包单文件）
npm run dev

# 2. 打包可双击试玩的单文件 HTML -> dist/中生代01.html
npm run build:standalone

# 3. 跑全套校验（字体覆盖 + 内联资源 + 冒烟测试）
npm run check
```

可选数据构建命令：

```powershell
npm run build:parts    # 从 assets/art/dino_parts.json 重新生成 game/data/parts.js
npm run build:data     # 从 data/ 重新生成 world.js / tree.js / events.js
npm run build:music    # 从 assets/audio/ 重新生成单文件版用的 game/data/music.js
```

桌面端（Electron）运行与打包说明见 [`desktop/README.md`](desktop/README.md)；移动端（Capacitor）说明见 [`mobile/README.md`](mobile/README.md)；Godot 可选迁移说明见 [`godot/README.md`](godot/README.md)。
