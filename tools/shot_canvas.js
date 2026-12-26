// 画布直出：JS 返回 data:image/png;base64,... 时直接写文件（不受窗口尺寸限制）
// 用法: node tools/shot_canvas.js <url> <out.png> "<js>" [waitMs]
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9450 + Math.floor(Math.random() * 40);
const [url, out, js, waitArg] = process.argv.slice(2);
const wait = parseInt(waitArg || '600', 10);

const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
  `--window-size=${process.env.WIN || '1300,820'}`, '--force-device-scale-factor=1',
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
  };
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable'); await send('Page.enable');
  await send('Page.navigate', { url });
  await sleep(2400);
  const r = await send('Runtime.evaluate', { expression: js, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) {
    console.log('EVAL ERR:', r.exceptionDetails.text, r.exceptionDetails.exception?.description || '');
  } else {
    const v = r.result && r.result.value;
    if (typeof v === 'string' && v.startsWith('data:image/png;base64,')) {
      fs.writeFileSync(out, Buffer.from(v.slice(22), 'base64'));
      console.log('saved', out, fs.statSync(out).size, 'bytes');
    } else {
      console.log('EVAL:', JSON.stringify(v));
    }
  }
  if (logs.length) console.log(logs.join('\n'));
  ws.close(); chrome.kill(); process.exit(0);
})().catch(e => { console.error(e); chrome.kill(); process.exit(1); });
