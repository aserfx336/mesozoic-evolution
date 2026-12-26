# Mobile Shell (Route A — Capacitor Android / iOS)

本目录预留给**路线 A 第二阶段（移动端发布）**的 Capacitor 工程，复用同一套 [`../game/`](../game/) 源码，不再使用民间“HTML 转 APK”套壳工具。

## 移动端上线前必做适配清单
1. **音频格式兼容（关键）**：iOS 的 WKWebView 不支持 `.ogg` (Opus)。上线 iOS 前需把 [`../assets/audio/`](../assets/audio/) 转出一套 `.m4a` (AAC) 或 `.mp3` 版本，在播放端按平台或双源回落。
2. **原生存储与存档**：接入 `@capacitor/filesystem` 或 `@capacitor/preferences`，避免系统清理 WebView 缓存导致 `localStorage` 丢档。
3. **移动端交互收尾**：
   - 刘海屏 / 底部手势条 `env(safe-area-inset-*)` 适配；
   - 监听安卓物理返回键（优先关闭当前抽屉/生态页/事件卡，再提示退出）；
   - 低端安卓机上实测进化树大 SVG（`#wires`）帧率。

## 后续初始化命令（准备做移动端时执行）

```powershell
cd mobile
npm init -y
npm install @capacitor/core @capacitor/cli @capacitor/android @capacitor/ios
npx cap add android
npx cap add ios
npx cap sync
```
