# Desktop Shell (Route A — Electron / Steam)

本目录是**路线 A（PC 桌面发布）**的 Electron 外壳工程，直接加载上层 [`../game/`](../game/)，无需修改游戏源码，也不依赖单文件 HTML 的 base64 内联。

## 设计要点
- 通过 Electron 自定义安全协议 `app://mesozoic/` 直接映射到 `game/`，因此 `fetch('map/f00.bin')`、WebAudio、Canvas 2D 与 `localStorage` 可原样运行，不占本地端口、无 `file://` CORS 报错。
- 固定内置 Chromium 内核，确保 Windows / macOS / Steam Deck 上 CSS `clip-path`、`-webkit-mask`、`.ogg` 音乐表现一致。
- [`preload.js`](preload.js) 预留了 `window.MESO_DESKTOP` 桥接入口，后续接本地文件存档、`steamworks.js`（成就 / 云存档 / Overlay）时只需扩展此处。

## 启动与打包

```powershell
# 首次安装依赖（在仓库根目录执行）
npm run desktop:install

# 桌面开发运行（直接加载 ../game）
npm run desktop:dev

# 打包 Windows / macOS 安装包 -> desktop/release/
npm run desktop:build
```

> 正式打包前记得在 `desktop/` 下补充应用图标（如 `icon.ico` / `icon.icns`），并在 `desktop/package.json` 的 `build.win.icon` / `build.mac.icon` 指定路径。
