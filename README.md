# 中生代演化（Mesozoic Evolution）

一个写实向的中生代生态演化模拟游戏（目前为可运行的 Web 原型，后续计划迁移至 Godot 等正式引擎开发）。

## 目录结构

```text
mesozoic-evolution/
├── game/              # 当前可玩的 Web 原型源码与运行时资源
│   ├── index.html
│   ├── game.js
│   ├── data/          # 打包后的运行时数据 (world.js, tree.js, events.js, parts.js, music.js 等) 与插图
│   └── map/           # 34 帧古地理地图分片 (f00.bin–f33.bin) 与 attrs.json.gz
├── dist/              # 单文件打包产物（已 gitignore，通过 build_standalone.py 生成）
├── assets/            # 原始美术/音频资源（后续 Godot 工程可直接复用）
│   ├── sfx/           # 音效文件 (.wav)
│   ├── art/           # 恐龙剪影部件 JSON、编辑器与示意图
│   └── ui_mock/       # UI 原型稿 (.html / .png / .miora)
├── data/              # 核心源数据 (nodes_v103.json、theropod_routes_v103.json 等)
│   └── xlsx/          # 策划数值表与文案表
├── tools/             # 构建与数据处理脚本
├── docs/
│   ├── design/        # 历代设计文档 (DESIGN-*.md)
│   ├── reference/     # 算法状态、生物群索引与背景设定
│   ├── tables/        # 均衡表与文案表备份
│   └── CHANGELOG_ARCHIVE.md  # 原原型阶段的完整迭代记录
└── godot/             # 预留的 Godot 工程目录
```

## 快速构建与运行（Web 原型）

在仓库根目录执行：

```powershell
# 1. （可选）从 assets/art/dino_parts.json 重新生成部件数据
python tools/build_parts.py

# 2. （可选）从 data/ 重新生成运行时数据 (world.js / tree.js / events.js)
python tools/build_play.py

# 3. 打包为可双击运行的单文件 HTML -> dist/中生代01.html
python tools/build_standalone.py
```

打包完成后，直接用浏览器打开 `dist/中生代01.html` 即可游玩。

## 后续 Godot 迁移说明

核心规则与数据已与 Web 表现层解耦：
- 演化树与数值源数据：`data/nodes_v103.json`、`data/theropod_routes_v103.json`、`data/xlsx/`
- 美术与剪影部件：`assets/art/dino_parts.json`
- 音效与UI稿：`assets/sfx/`、`assets/ui_mock/`
- 地图分片：`game/map/`

新建 Godot 工程时可直接放在 `godot/` 目录下，按需引用上述数据与资源。
