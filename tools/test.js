const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = 9340;
const URL = process.argv[2];
const OUT = process.argv[3];
const TURNS = parseInt(process.argv[4] || '0', 10);
const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
  '--window-size=1440,900', '--force-device-scale-factor=1',
  `--remote-debugging-port=${PORT}`,
  '--user-data-dir=' + path.join(__dirname, '..', '.cdp-profile'),
  'about:blank'
], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  let target;
  for (let i = 0; i < 40; i++) {
    await sleep(250);
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json();
      target = list.find(t => t.type === 'page');
      if (target) break;
    } catch (e) { }
  }
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  let id = 0; const pending = new Map(); const logs = [];
  const send = (m, p = {}) => new Promise(res => { const mid = ++id; pending.set(mid, res); ws.send(JSON.stringify({ id: mid, method: m, params: p })); });
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m.result); pending.delete(m.id); return; }
    if (m.method === 'Runtime.exceptionThrown') {
      const d = m.params.exceptionDetails;
      logs.push('[EXC] ' + d.text + ' ' + (d.exception ? d.exception.description : '') + ' @' + (d.lineNumber ?? ''));
    }
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error')
      logs.push('[ERR] ' + (m.params.args || []).map(a => a.value ?? a.description).join(' '));
  };
  await new Promise(r => { ws.onopen = r; });
  await send('Runtime.enable'); await send('Page.enable');
  await send('Page.navigate', { url: URL });
  await sleep(2500);

  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) return 'EVALERR: ' + r.exceptionDetails.text + ' ' + (r.exceptionDetails.exception?.description || '');
    return r.result ? r.result.value : undefined;
  };
  const shot = async (name) => {
    const r = await send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(OUT, name), Buffer.from(r.data, 'base64'));
  };

  // 选择第一个开局支系
  await ev(`document.querySelectorAll('#cards .card')[1].click()`);
  await sleep(600);
  await shot('01_start.png');

  const BUY = process.env.SMART === '1';
  for (let i = 0; i < TURNS; i++) {
    if (BUY) {
      await ev(`(function(){
        try{
          const sp=S.lineages.find(l=>l.id===S.selectedSp)||S.lineages[0];
          if(!sp) return;
          const order=['brood','mini','tooth','burrow','feather','glide','aquatic','fly'];
          for(const id of order){ const t=TRAIT_MAP[id]; if(!t) continue;
            const cur=lv(sp,id)+(sp.pending[id]||0);
            if(cur<t.max && (!t.req||t.req(sp)) && S.ep>=t.cost){ S.ep-=t.cost; sp.pending[id]=(sp.pending[id]||0)+1; }
          }
        }catch(e){}
      })()`);
    }
    await ev(`document.getElementById('btnNext').click()`);
    await sleep(60);
  }
  if (TURNS > 0) await sleep(400);
  await shot('02_after.png');
  await ev(`document.getElementById('btnTrait').click()`);
  await sleep(400);
  await shot('03_traits.png');
  await ev(`document.getElementById('btnClose').click()`);
  await sleep(200);
  if (await ev(`S.over`)) { await shot('04_end.png'); }

  const state = await ev(`(function(){
    try{
      return JSON.stringify({
        turn:S.turn, ma:+S.ma.toFixed(1), ep:S.ep, lineages:S.lineages.length,
        alive:S.lineages.filter(l=>l.alive).length,
        pops:S.lineages.map(l=>({n:l.name,b:Math.round(bio(l)),c:l.cells})),
        owned:S.everOwned.size, milestone:Math.round(S.milestone),
        log:S.log.slice(0,6).map(e=>e.msg)
      });
    }catch(e){ return 'STATEERR '+e.message; }
  })()`);

  console.log('STATE:', state);
  console.log('LOGS:', logs.slice(0, 20).join('\n') || '(none)');
  ws.close(); chrome.kill(); process.exit(0);
})().catch(e => { console.error(e); chrome.kill(); process.exit(1); });
