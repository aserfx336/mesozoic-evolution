// 从 <video> 逐帧截图：返回 dataURL 数组，逐个写 PNG
// 用法: node tools/vid_grab.js <pageUrl> <outPrefix> "<js 返回数组>" [waitMs]
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9500 + Math.floor(Math.random() * 40);
const [url, prefix, js, waitArg] = process.argv.slice(2);
const wait = parseInt(waitArg || '1500', 10);

const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
  `--window-size=${process.env.WIN || '1400,860'}`, '--force-device-scale-factor=1',
  '--autoplay-policy=no-user-gesture-required',
  '--allow-file-access-from-files', '--disable-web-security',
  `--remote-debugging-port=${PORT}`,
  '--user-data-dir=' + path.join(__dirname, '..', '.cdp-tmp', 'prof'),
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
  let id = 0; const pending = new Map();
  const send = (m, p = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method: m, params: p })); });
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m.result); pending.delete(m.id); }
  };
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable'); await send('Page.enable');
  await send('Page.navigate', { url });
  await sleep(wait);
  const r = await send('Runtime.evaluate', { expression: js, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) {
    console.log('EVAL ERR:', r.exceptionDetails.text, r.exceptionDetails.exception?.description || '');
  } else {
    const v = r.result && r.result.value;
    if (Array.isArray(v)) {
      v.forEach((s, i) => {
        if (typeof s === 'string' && s.startsWith('data:image/png;base64,')) {
          const f = `${prefix}${i}.png`;
          fs.writeFileSync(f, Buffer.from(s.slice(22), 'base64'));
        }
      });
      console.log('saved', v.length, 'frames ->', prefix + 'N.png');
    } else {
      console.log('EVAL:', JSON.stringify(v));
    }
  }
  ws.close(); chrome.kill(); process.exit(0);
})().catch(e => { console.error(e); chrome.kill(); process.exit(1); });
