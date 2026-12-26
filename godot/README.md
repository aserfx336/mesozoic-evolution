# Godot Project (Route B — Optional Native Engine Path)

> 当前主开发与发布路线为 **路线 A（Web + Electron PC + Capacitor Mobile）**，详见 [`../docs/ROADMAP.md`](../docs/ROADMAP.md)。
> 本目录作为 **路线 B（可选项）** 保留，供未来若需要大规模 3D 表现、原生着色器演出或彻底脱离 Web 运行时时启用。

## 已保持引擎无关、可直接复用的跨引擎资产
- `../data/`：演化节点（`nodes_v103.json`）、物种路线、生态与文案源数据
- `../assets/art/`：恐龙剪影部件 (`dino_parts.json`) 与参考图
- `../assets/audio/`：15 首原始 BGM (`.ogg`) 与 `manifest.json`
- `../assets/sfx/`：原始音效文件 (`.wav`)
- `../assets/ui_mock/`：UI 参考稿
- `../game/map/`：34 帧古地理地图分片 (`f00.bin`–`f33.bin`) 与属性表 (`attrs.json.gz`)

后续若决定启用路线 B，只需在此目录创建 Godot 4 工程，并按需引用上述数据与资源即可。
