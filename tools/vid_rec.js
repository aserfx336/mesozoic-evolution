// 用 rVFC 逐帧录制，写 PNG + 时间戳 JSON
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9560 + Math.floor(Math.random() * 30);
const [url, outDir, t0, t1] = process.argv.slice(2);
const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
  '--window-size=1400,860', '--force-device-scale-factor=1',
  '--autoplay-policy=no-user-gesture-required',
  '--allow-file-access-from-files', '--disable-web-security',
  `--remote-debugging-port=${PORT}`,
  '--user-data-dir=' + path.join(__dirname, '..', '.cdp-tmp', 'prof2'),
  'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  let t;
  for (let i = 0; i < 40; i++) {
    await sleep(250);
    try {
      const l = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json();
      t = l.find(x => x.type === 'page'); if (t) break;
    } catch (e) { }
  }
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  let id = 0; const pend = new Map();
  const send = (m, p = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method: m, params: p })); });
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m.result); pend.delete(m.id); } };
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable'); await send('Page.enable');
  await send('Page.navigate', { url });
  await sleep(1500);
  const js = `(async()=>{ await __v.meta(); return await __v.record(${t0}, ${t1}); })()`;
  const r = await send('Runtime.evaluate', { expression: js, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) { console.log('ERR', r.exceptionDetails.text, r.exceptionDetails.exception?.description); }
  else {
    const v = r.result.value;
    fs.mkdirSync(outDir, { recursive: true });
    const meta = [];
    v.forEach((f, i) => {
      fs.writeFileSync(path.join(outDir, `c${String(i).padStart(3, '0')}.png`), Buffer.from(f.u.slice(22), 'base64'));
      meta.push({ i, t: +f.t.toFixed(4) });
    });
    fs.writeFileSync(path.join(outDir, 'meta.json'), JSON.stringify(meta, null, 1));
    console.log('录制', v.length, '帧', v[0] && v[0].t, '->', v[v.length - 1] && v[v.length - 1].t);
  }
  ws.close(); chrome.kill(); process.exit(0);
})().catch(e => { console.error(e); chrome.kill(); process.exit(1); });
