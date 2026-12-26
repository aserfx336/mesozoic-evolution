# Desktop Shell (Route A — Electron / Steam)

本目录是**路线 A（PC 桌面发布）**的 Electron 外壳工程，直接加载上层 [`../game/`](../game/) 与 [`../assets/audio/`](../assets/audio/)，无需修改游戏源码，也不依赖单文件 HTML 的 base64 内联。

## 核心能力
- **自定义安全协议 `app://mesozoic/`**：
  - `app://mesozoic/audio/<file>` 映射到 `../assets/audio/<file>`（开发模式）或 `resources/audio/<file>`（打包模式），内置完整 HTTP `Range` / `206 Partial Content` 流式响应，可原生流式播放并拖拽定位全部 15 首 `.ogg` 原声曲目；
  - 其余路径 `app://mesozoic/<path>` 映射到 `../game/<path>`（开发模式）或 `resources/game/<path>`（打包模式），使用 `path.relative` 严格阻断路径穿越。
- **原生文件存档 IPC（`window.MESO_DESKTOP.storage`）**：
  - 所有存档槽与模块状态键以原子写入（临时文件 + `fsync` + `rename`）安全落盘至 `app.getPath('userData')/saves/`；
  - 同时提供同步 IPC（`getItem` / `setItem` / `removeItem` / `readSlot` / `writeSlot` / `removeSlot`，兼容同步存档读写）与异步 IPC（`get` / `set` / `remove` / `listKeys` / `getAll` / `getSavesDir`）。
- **全屏与一键存档导入导出**：
  - 支持 `F11`、`Alt+Enter` 及 `window.MESO_DESKTOP.toggleFullscreen()` 切换全屏；
  - 提供 `showSaveDialog` / `showOpenDialog` / `exportSaveFile` / `importSaveFile` 原生文件对话框 IPC。
- **可选 Steamworks 适配层（`desktop/steam_stub.js`）**：
  - 仅在配置环境变量 `STEAM_APP_ID` 且安装了可选依赖 `steamworks.js` 时初始化，提供 `unlockAchievement(id)`、`syncCloudSave(key, data)`、`readCloudSave(key)` 与 `isSteamActive()`；
  - 在非 Steam 构建中零报错、零崩溃自动静默空转。
- **条件图标引用（`desktop/build-config.js`）**：
  - 若 `desktop/assets/icon.ico` 或 `desktop/assets/icon.png` 存在，窗口与 `electron-builder` 打包配置会自动挂载；缺省时仍可正常构建。

## 启动与打包

```powershell
# 首次安装依赖
npm.cmd --prefix desktop install

# 桌面开发运行（直接加载 ../game 与 ../assets/audio）
npm.cmd --prefix desktop run start

# 快速构建 Windows 免安装目录 -> desktop/release/win-unpacked/
npm.cmd --prefix desktop run dist:dir

# 构建 Windows 安装包与便携版 -> desktop/release/
npm.cmd --prefix desktop run dist:win

# 构建 macOS DMG（在 macOS 上执行）
npm.cmd --prefix desktop run dist:mac
```
