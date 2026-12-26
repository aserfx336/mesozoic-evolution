# Mobile Shell (Route A — Capacitor Android / iOS)

本目录是**路线 A 第二阶段（移动端发布）**的 Capacitor 原生壳工程，配置于 [`capacitor.config.json`](capacitor.config.json)（`appId: com.mesozoic.evolution`，`webDir: ../game`），复用同一套 [`../game/`](../game/) 源码，不再使用民间“HTML 转 APK”套壳工具。

## 已预置依赖（[`package.json`](package.json)）
- `@capacitor/core` 与 `@capacitor/cli`：原生工程脚手架与资源同步（`cap sync`）。
- `@capacitor/filesystem`：原生文件系统持久化存档，避免移动系统回收 WebView 缓存导致 `localStorage` 丢档。
- `@capacitor/app`：监听应用前后台切换与 Android 物理返回键事件（优先关闭抽屉、生态页或事件卡，再提示退出）。

## 移动端上线前适配清单
1. **音频格式兼容（iOS 关键项）**：iOS 的 WKWebView 不支持 `.ogg`（Opus）。打包 iOS 前执行 `npm run audio:m4a`（调用 `tools/convert_audio_m4a.py`）生成 AAC `.m4a` 音轨，供播放端自动回落。
2. **音频静态资源同步**：若希望移动包内直接离线流式播放全部 15 首曲目，可先运行 `python ../tools/release/pack_web_demo.py` 生成包含 `audio/` 的 `dist/web-demo/`，再将 `capacitor.config.json` 的 `webDir` 指向 `../dist/web-demo` 后执行同步。
3. **移动端交互收尾**：
   - 刘海屏与底部手势条使用 `env(safe-area-inset-*)` 留白；
   - 通过 `@capacitor/app` 接管安卓物理返回键；
   - 在低端安卓机上实测进化树大 SVG（`#wires`）渲染帧率。

## 安装与初始化命令

```powershell
# 在 mobile/ 目录下安装 Capacitor 核心与插件依赖
npm.cmd --prefix mobile install

# 按目标平台添加原生工程（Android / iOS）
npm.cmd --prefix mobile install @capacitor/android
npm.cmd --prefix mobile run cap:add:android

# macOS 上添加 iOS 工程
npm.cmd --prefix mobile install @capacitor/ios
npm.cmd --prefix mobile run cap:add:ios

# 将前端资源与插件配置同步到原生工程
npm.cmd --prefix mobile run cap:sync
```
