// 通用截图 + 注入脚本工具
// 用法: node tools/shot.js <url> <out.png> "<js>" [waitMs]
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9350 + Math.floor(Math.random() * 40);
const [url, out, js, waitArg] = process.argv.slice(2);
const wait = parseInt(waitArg || '1200', 10);

const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
  `--window-size=${process.env.WIN||'1300,820'}`, '--force-device-scale-factor=1',
  `--remote-debugging-port=${PORT}`,
  '--user-data-dir=' + path.join(__dirname, '..', '.cdp-tmp'),
  'about:blank'
], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  let t;
  for (let i = 0; i < 40; i++) {
    await sleep(250);
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json();
      t = list.find(x => x.type === 'page');
      if (t) break;
    } catch (e) { }
  }
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  let id = 0; const pending = new Map(); const logs = [];
  const send = (m, p = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method: m, params: p })); });
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m.result); pending.delete(m.id); return; }
    if (m.method === 'Runtime.exceptionThrown') logs.push('[EXC] ' + m.params.exceptionDetails.text + ' ' + (m.params.exceptionDetails.exception?.description || ''));
    // 语法错误不会走 exceptionThrown，只会作为 Log 条目出现（以前这里看不到，
    // 一出解析错误就只剩"页面空白"这一个症状，摸半天）
    if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error')
      logs.push('[LOG] ' + m.params.entry.text + ' @' + (m.params.entry.url || '') + ':' + (m.params.entry.lineNumber || ''));
  };
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable'); await send('Page.enable'); await send('Log.enable');
  // 复用同一个 user-data-dir 会带磁盘缓存：改了 html 却还是旧页面，
  // 症状是"新加的元素在 DOM 里查不到"，看起来像代码没生效。
  await send('Network.enable'); await send('Network.setCacheDisabled', { cacheDisabled: true });
  // `EMU=390,844`：Windows 上 --window-size 有最小宽度（约 500），截不出真手机视口。
  // 走 CDP 的 device metrics 覆盖才能拿到 390×844 这种尺寸（含移动端 UA 与触屏）。
  // `THROTTLE=4`：把 CPU 降速 4 倍，用来近似中低端手机的帧率（headless 是软件光栅，
  // 本来就比真机保守）。不加则全速。
  if (process.env.THROTTLE) {
    await send('Emulation.setCPUThrottlingRate', { rate: Number(process.env.THROTTLE) });
  }
  if (process.env.EMU) {
    const [w, h] = process.env.EMU.split(',').map(Number);
    await send('Emulation.setDeviceMetricsOverride', {
      width: w, height: h, deviceScaleFactor: Number(process.env.EMU_DPR || 2), mobile: true });
    await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
  }
  await send('Page.navigate', { url });
  await sleep(2200);
  if (js) {
    const r = await send('Runtime.evaluate', { expression: js, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) console.log('EVAL ERR:', r.exceptionDetails.text);
    else console.log('EVAL:', JSON.stringify(r.result && r.result.value));
    await sleep(wait);
  }
  // `HOVER=选择器`：强制该元素进入 :hover 状态再截图。
  // `Input.dispatchMouseEvent` 不会刷新 hover（页面没焦点时渲染器不理），
  // 加 class 也模拟不了 :hover——只能用 CDP 的 forcePseudoState。
  if (process.env.HOVER) {
    await send('DOM.enable');
    await send('CSS.enable');
    const doc = await send('DOM.getDocument', { depth: -1 });
    const q = await send('DOM.querySelector', { nodeId: doc.root.nodeId, selector: process.env.HOVER });
    if (q && q.nodeId) {
      await send('CSS.forcePseudoState', { nodeId: q.nodeId, forcedPseudoClasses: ['hover'] });
      await sleep(200);
    } else {
      console.log('HOVER: 选择器没匹配到', process.env.HOVER);
    }
  }
  const shot = await send('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(out, Buffer.from(shot.data, 'base64'));
  console.log('saved', out);
  if (logs.length) console.log(logs.join('\n'));
  ws.close(); chrome.kill(); process.exit(0);
})().catch(e => { console.error(e); chrome.kill(); process.exit(1); });
