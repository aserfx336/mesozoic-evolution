// 在浏览器里跑 docs/guild/index.html 的求解路径，把结果写成 JSON，
// 交给 tools/guild_parity.py --check 比对。
// 用法: node tools/_guild_parity.js
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9420 + Math.floor(Math.random() * 40);
const cases = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', '_parity_cases.json'), 'utf8'));

// 在页面里执行：逐案设定帧与区，构出与 niche_test.py 同一份 player 对象
const EXPR = `(() => {
  const out = [];
  const CASES = ${JSON.stringify(cases.map(c => ({
    ma: c.ma, rid: c.rid, mass: c.mass, plant: c.plant, meat: c.meat, fish: c.fish,
    owned: c.owned || []
  })))};
  function guildOf(sh){
    if (sh.fish >= 0.40) return 'pisc';
    if (sh.plant >= 0.50) return 'herb';
    if (sh.meat >= 0.50) return 'carn';
    return 'omni';
  }
  for (const c of CASES){
    const fi = G.frames.reduce((bi,f,i) =>
      Math.abs(f.ma - c.ma) < Math.abs(G.frames[bi].ma - c.ma) ? i : bi, 0);
    const f = G.frames[fi];
    const r = f.regions.find(x => x.id === c.rid);
    if (!r){ out.push(null); continue; }
    state.fi = fi; state.rid = c.rid;
    const area = r.a * 1e6, biome = r.b;
    const comm = commOf(r);
    const diet = {plant:c.plant, meat:c.meat, fish:c.fish};
    const sh = shares(diet);
    const g = guildOf(sh);
    const own = c.owned || [];
    const feats = new Set(own.filter(x => x !== '群居'));
    const p = {name:'player', zh:'玩家', m:c.mass, g, b:c.mass>1000?1:0, diet,
               feats, ng: own.includes('群居') ? 20 : 1, d:0};
    const k = coreK(c.mass, diet, p.feats, biome, area);
    // 玩家默认按**留居**算季节因子——和 niche_test.py 的 one() 一致。
    // 少这一句，两端的玩家承载力差一个 θ，K 对不上。
    p.d = k.d; p.need = k.need;
    p.sea = thetaRes(biome, r.dry || 0); p.K = k.K * p.sea;
    const res = insert(comm, p, biome, area, (r.dry || 0) / 12);
    out.push({
      N: res.N, K: res.K, occ: res.occ, PI: res.PI, phi: res.phi, delta: res.delta,
      status: res.status, mvpShort: res.mvpShort,
      inv: res.inv, hold: res.invHold,
      verdict: res.verdict,
      competitor: res.best ? res.best.zh : null,
      ratio: res.best ? res.best.m / c.mass : null,
      overlap: res.bo, lost: res.lost, released: res.rel,
      playerGuild: g, nComm: r.sp.length, biome
    });
  }
  return JSON.stringify(out);
})()`;

const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
  '--window-size=1300,1200', '--force-device-scale-factor=1',
  `--remote-debugging-port=${PORT}`,
  '--user-data-dir=' + path.join(ROOT, '.cdp-tmp'),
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
  if (!t) throw new Error('拿不到 CDP 页面');
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  let id = 0; const pending = new Map(); const errs = [];
  const send = (m, p = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method: m, params: p })); });
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m.result); pending.delete(m.id); return; }
    if (m.method === 'Runtime.exceptionThrown') errs.push('[EXC] ' + m.params.exceptionDetails.text);
  };
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable'); await send('Page.enable');
  const url = 'file:///' + path.join(ROOT, 'docs', 'guild', 'index.html').replace(/\\/g, '/');
  await send('Page.navigate', { url });
  await sleep(2600);
  const r = await send('Runtime.evaluate',
    { expression: EXPR, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) {
    console.error('页面内报错:', r.exceptionDetails.text,
      (r.exceptionDetails.exception || {}).description || '');
    ws.close(); chrome.kill(); process.exit(1);
  }
  const got = JSON.parse(r.result.value);
  fs.writeFileSync(path.join(ROOT, 'data', '_parity_page.json'),
    JSON.stringify(got, null, 1));
  console.log('写出 data/_parity_page.json（' + got.length + ' 条）');
  if (errs.length) console.log(errs.join('\n'));
  ws.close(); chrome.kill(); process.exit(0);
})().catch(e => { console.error(e); chrome.kill(); process.exit(1); });
