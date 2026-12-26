// 从 prototype-sil-walk.html 里把 13 张基底的**逐帧关节位置**抽出来，
// 存成 data/gait_frames.json，供 tools/gen_spine_export.py 烘成 Spine 时间线。
//
// 为什么要绕浏览器这一圈：步态在画布版里已经调好了（真实曲线 + 2-bone IK + 锁脚 +
// 抬脚跟），那是一套依赖 centerLeg / fixLeg / legAxis 的几何流程，Python 里重写一遍
// 必然出现两套结果。这里直接取它的输出，Spine 版和画布版就永远是同一个动作。
//
// 用法: node tools/dump_gait_frames.js [帧数]
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9520 + Math.floor(Math.random() * 40);
const ROOT = path.join(__dirname, '..');
const N = parseInt(process.argv[2] || '36', 10);
const OUT = path.join(ROOT, 'data', 'gait_frames.json');

const chrome = spawn(CHROME, [
  '--headless=new', '--no-sandbox', '--hide-scrollbars', '--use-gl=angle',
  '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
  '--window-size=1200,800', '--force-device-scale-factor=1',
  `--remote-debugging-port=${PORT}`,
  '--user-data-dir=' + path.join(ROOT, '.cdp-tmp'),
  'about:blank',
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
  await send('Page.navigate', { url: 'file:///' + path.join(ROOT, 'prototype-sil-walk.html').replace(/\\/g, '/') });
  await sleep(2600);

  const js = `
  (function(){
    const N = ${N};
    const out = {};
    const keys = ['hip','knee','ankle','foot','tailB','tailM','tailT','snout','occip','neckB','back','neckU','knee'];
    for (const arch of Object.keys(__walk.RIGS)) {
      const M = __walk.rigOf(arch);
      const frames = [];
      for (let f = 0; f < N; f++) {
        const G = __walk.gait(M, f / N, __walk.OPT);
        const j = {};
        for (const k of keys) if (G.K[k]) j[k] = [ +G.K[k][0].toFixed(5), +G.K[k][1].toFixed(5) ];
        const far = {};
        for (const k of ['hip','knee','ankle','foot']) if (G.far[k]) far[k] = [ +G.far[k][0].toFixed(5), +G.far[k][1].toFixed(5) ];
        frames.push({ j, far, stride: +G.stride.toFixed(5), crouch: +G.crouch.toFixed(5) });
      }
      out[arch] = { gy: __walk.RIGS[arch].gy, leg: M.leg, frames };
    }
    return JSON.stringify(out);
  })()`;

  const r = await send('Runtime.evaluate', { expression: js, returnByValue: true });
  if (r.exceptionDetails) { console.error('ERR', r.exceptionDetails.text, r.exceptionDetails.exception && r.exceptionDetails.exception.description); chrome.kill(); process.exit(1); }
  const data = r.result.value;
  fs.writeFileSync(OUT, data);
  const j = JSON.parse(data);
  const k = Object.keys(j);
  console.log('写入', OUT, (data.length / 1024).toFixed(0) + 'KB');
  console.log('基底', k.length, k.join(' '));
  for (const a of k.slice(0, 2)) {
    console.log(' ', a, 'leg', JSON.stringify(j[a].leg), 'frames', j[a].frames.length);
  }
  ws.close(); chrome.kill(); process.exit(0);
})().catch(e => { console.error(e); chrome.kill(); process.exit(1); });
