// 一次启动 Chrome，逐帧截图（走路循环）→ 交给 mk_gif.py 合成
// 用法: node tools/shot_anim.js <key> <outdir> [frames] [w] [h]
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9700 + Math.floor(Math.random() * 60);
const KEY = (process.argv[2] || 'D').toUpperCase();
const OUT = process.argv[3] || `docs/anim_${KEY}`;
const N = parseInt(process.argv[4] || '24', 10);
const W = parseInt(process.argv[5] || '760', 10);
const H = parseInt(process.argv[6] || '480', 10);
const URL = 'file:///' + path.resolve('prototype-spine-trex.html').replace(/\\/g, '/');

fs.mkdirSync(OUT, { recursive: true });

const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
  `--window-size=${W},${H}`, '--force-device-scale-factor=1',
  `--remote-debugging-port=${PORT}`,
  '--user-data-dir=' + path.resolve('.cdp-tmp-anim'),
  'about:blank'
], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  let target;
  for (let i = 0; i < 60; i++) {
    await sleep(200);
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json();
      target = list.find(x => x.type === 'page');
      if (target) break;
    } catch (e) { }
  }
  if (!target) throw new Error('no chrome target');
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  let id = 0; const pending = new Map();
  const send = (m, p = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method: m, params: p })); });
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m.result); pending.delete(m.id); }
  };
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable');
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: URL });
  await sleep(2600);

  const evalJs = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) console.log('ERR', r.exceptionDetails.text);
    return r.result && r.result.value;
  };
  // 加载基底并关掉 UI 面板（只留画布）
  await evalJs(`__sp.stops(); (function(){document.querySelector('header').style.display='none';
    document.querySelector('footer').style.display='none'; document.getElementById('tag').style.display='none';})(); __sp.loadBase('${KEY}');`);
  const dur = await evalJs(`new Promise(r=>{const t=setInterval(()=>{if(__sp.ready&&__sp.key==='${KEY}'){clearInterval(t);r(__sp.dur);}},100);})`);
  console.log('key', KEY, 'dur', dur);
  await sleep(400);
  for (let f = 0; f < N; f++) {
    const t = dur * f / N;
    await evalJs(`__sp.poseAt(${t.toFixed(5)}); __sp.draw();`);
    await sleep(45);
    const shot = await send('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 0, width: W, height: H, scale: 1 } });
    fs.writeFileSync(path.join(OUT, `f${String(f).padStart(3, '0')}.png`), Buffer.from(shot.data, 'base64'));
  }
  console.log('saved', N, 'frames to', OUT);
  ws.close(); chrome.kill(); process.exit(0);
})().catch(e => { console.error(e); chrome.kill(); process.exit(1); });
