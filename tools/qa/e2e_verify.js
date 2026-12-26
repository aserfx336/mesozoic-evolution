'use strict';

/**
 * Headless Chrome CDP End-to-End Verification for Mesozoic Evolution (Wave 3)
 *
 * Verifies BOTH:
 *   1) Standalone single-file build: dist/中生代01.html (file://)
 *   2) Dev server build: tools/serve_dev.py (http://127.0.0.1:<ephemeral>/)
 *
 * Usage:
 *   node tools/qa/e2e_verify.js
 *   node tools/qa/e2e_verify.js --screenshots-dir <abs-dir>
 */

const fs = require('fs');
const net = require('net');
const os = require('os');
const path = require('path');
const { pathToFileURL } = require('url');
const { spawn } = require('child_process');

const ROOT = path.resolve(__dirname, '..', '..');
const STANDALONE_HTML = path.join(ROOT, 'dist', '中生代01.html');
const SERVE_DEV_PY = path.join(ROOT, 'tools', 'serve_dev.py');

const CIV_NODE_IDS = [
  '工具使用', '火种保存', '社会学习', '语言', '熟食', '叙事',
  '文化累积', '艺术与葬仪', '定居', '驯化', '冶炼', '计数与记录',
  '天象观测', '行星防御', '深空拦截', '计算体', '飞升'
];
const CRISIS_PIC_IDS = ['ete', 'toae', 'jkle', 'oae2'];

function parseArgs(argv) {
  const out = { screenshotsDir: null };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--screenshots-dir' && argv[i + 1]) {
      out.screenshotsDir = path.resolve(argv[i + 1]);
      i++;
    }
  }
  return out;
}

function assert(cond, msg) {
  if (!cond) {
    throw new Error('ASSERTION FAILED: ' + msg);
  }
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

function findBrowserExecutable() {
  const candidates = [
    process.env.CHROME_PATH,
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser'
  ].filter(Boolean);
  for (const p of candidates) {
    if (fs.existsSync(p)) return p;
  }
  throw new Error('Could not find Chrome or Edge executable. Set CHROME_PATH env var.');
}

function getFreePort() {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.unref();
    srv.on('error', reject);
    srv.listen(0, '127.0.0.1', () => {
      const addr = srv.address();
      srv.close(() => resolve(addr.port));
    });
  });
}

async function startDevServer() {
  const port = await getFreePort();
  const proc = spawn('python', [SERVE_DEV_PY, '--host', '127.0.0.1', '--port', String(port)], {
    cwd: ROOT,
    stdio: ['ignore', 'pipe', 'pipe']
  });

  let stderrBuf = '';
  proc.stderr.on('data', (chunk) => { stderrBuf += String(chunk); });

  const baseUrl = `http://127.0.0.1:${port}`;
  const deadline = Date.now() + 15000;
  while (Date.now() < deadline) {
    if (proc.exitCode !== null) {
      throw new Error(`serve_dev.py exited early (${proc.exitCode}): ${stderrBuf}`);
    }
    try {
      const res = await fetch(baseUrl + '/index.html');
      if (res.ok) return { proc, baseUrl };
    } catch (_) {}
    await sleep(150);
  }
  try { proc.kill(); } catch (_) {}
  throw new Error('Timed out waiting for serve_dev.py to respond');
}

async function launchBrowser() {
  const exe = findBrowserExecutable();
  const userDataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'meso-e2e-chrome-'));
  const args = [
    '--headless=new',
    '--disable-gpu',
    '--no-sandbox',
    '--disable-dev-shm-usage',
    '--disable-extensions',
    '--mute-audio',
    '--allow-file-access-from-files',
    '--autoplay-policy=no-user-gesture-required',
    '--remote-debugging-port=0',
    `--user-data-dir=${userDataDir}`,
    'about:blank'
  ];

  const proc = spawn(exe, args, { stdio: ['ignore', 'pipe', 'pipe'] });
  let stderrBuf = '';
  let wsEndpoint = null;

  const wsPromise = new Promise((resolve, reject) => {
    const timer = setTimeout(() => {
      reject(new Error('Timed out waiting for Chrome DevTools WS URL:\n' + stderrBuf));
    }, 20000);

    proc.stderr.on('data', (chunk) => {
      const text = String(chunk);
      stderrBuf += text;
      const m = /DevTools listening on (ws:\/\/[^\s]+)/.exec(stderrBuf);
      if (m && !wsEndpoint) {
        wsEndpoint = m[1];
        clearTimeout(timer);
        resolve(wsEndpoint);
      }
    });

    proc.on('exit', (code) => {
      if (!wsEndpoint) {
        clearTimeout(timer);
        reject(new Error(`Chrome exited early (${code}):\n${stderrBuf}`));
      }
    });
  });

  const browserWsUrl = await wsPromise;
  const httpOrigin = browserWsUrl.replace(/^ws:\/\//, 'http://').replace(/\/devtools\/browser\/.*$/, '');

  async function close() {
    try { proc.kill(); } catch (_) {}
    await sleep(300);
    try { fs.rmSync(userDataDir, { recursive: true, force: true }); } catch (_) {}
  }

  return { proc, browserWsUrl, httpOrigin, close };
}

class CdpSession {
  constructor(wsUrl) {
    this.wsUrl = wsUrl;
    this.ws = null;
    this.nextId = 1;
    this.pending = new Map();
    this.listeners = new Map();
  }

  async connect() {
    await new Promise((resolve, reject) => {
      const ws = new WebSocket(this.wsUrl);
      this.ws = ws;
      ws.addEventListener('open', () => resolve());
      ws.addEventListener('error', (err) => reject(err));
      ws.addEventListener('message', (ev) => {
        let msg;
        try {
          msg = JSON.parse(typeof ev.data === 'string' ? ev.data : String(ev.data));
        } catch (_) {
          return;
        }
        if (msg.id && this.pending.has(msg.id)) {
          const entry = this.pending.get(msg.id);
          this.pending.delete(msg.id);
          if (msg.error) {
            entry.reject(new Error(`CDP ${entry.method}: ${msg.error.message || JSON.stringify(msg.error)}`));
          } else {
            entry.resolve(msg.result);
          }
        } else if (msg.method) {
          const list = this.listeners.get(msg.method);
          if (list) {
            for (const fn of list) {
              try { fn(msg.params); } catch (_) {}
            }
          }
        }
      });
    });
  }

  on(method, fn) {
    if (!this.listeners.has(method)) this.listeners.set(method, []);
    this.listeners.get(method).push(fn);
  }

  once(method, fn) {
    const wrapped = (params) => {
      const list = this.listeners.get(method);
      if (list) {
        const idx = list.indexOf(wrapped);
        if (idx >= 0) list.splice(idx, 1);
      }
      fn(params);
    };
    this.on(method, wrapped);
  }

  send(method, params) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject, method });
      this.ws.send(JSON.stringify({ id, method, params: params || {} }));
    });
  }

  async evalJs(expression) {
    const res = await this.send('Runtime.evaluate', {
      expression,
      awaitPromise: true,
      returnByValue: true
    });
    if (res.exceptionDetails) {
      const desc = (res.exceptionDetails.exception && res.exceptionDetails.exception.description) ||
        res.exceptionDetails.text || 'Runtime evaluation error';
      throw new Error('Page eval threw: ' + desc);
    }
    return res.result ? res.result.value : undefined;
  }

  async waitFor(expression, timeoutMs = 15000, label = expression) {
    const deadline = Date.now() + timeoutMs;
    while (Date.now() < deadline) {
      const val = await this.evalJs(expression);
      if (val) return val;
      await sleep(100);
    }
    throw new Error(`Timed out after ${timeoutMs}ms waiting for: ${label}`);
  }

  async setViewport(width, height, mobile = false) {
    await this.send('Emulation.setDeviceMetricsOverride', {
      width,
      height,
      deviceScaleFactor: mobile ? 2 : 1,
      mobile: !!mobile,
      screenWidth: width,
      screenHeight: height
    });
    await sleep(150);
  }

  async screenshot(filePath) {
    const res = await this.send('Page.captureScreenshot', { format: 'png' });
    fs.mkdirSync(path.dirname(filePath), { recursive: true });
    fs.writeFileSync(filePath, Buffer.from(res.data, 'base64'));
  }

  async close() {
    if (this.ws) {
      try { this.ws.close(); } catch (_) {}
    }
  }
}

async function openTab(browser, width, height, mobile) {
  const target = await fetch(`${browser.httpOrigin}/json/new?about:blank`, { method: 'PUT' }).then((r) => r.json());
  const session = new CdpSession(target.webSocketDebuggerUrl);
  await session.connect();

  const consoleErrors = [];
  const pageErrors = [];
  const networkErrors = [];

  await session.send('Page.enable');
  await session.send('Runtime.enable');
  await session.send('Network.enable');
  await session.setViewport(width, height, mobile);

  session.on('Runtime.exceptionThrown', (params) => {
    const d = params && params.exceptionDetails;
    const msg = (d && d.exception && d.exception.description) || (d && d.text) || JSON.stringify(params);
    pageErrors.push(msg);
  });

  session.on('Runtime.consoleAPICalled', (params) => {
    if (params && params.type === 'error') {
      const text = (params.args || []).map((a) => a.value !== undefined ? String(a.value) : (a.description || a.type)).join(' ');
      consoleErrors.push(text);
    }
  });

  session.on('Network.loadingFailed', (params) => {
    if (params && !params.canceled) {
      networkErrors.push(`${params.type || 'resource'}: ${params.errorText || 'failed'}`);
    }
  });

  async function navigate(url) {
    // Navigate to about:blank and await its loadEventFired first when reloading
    // the exact same URL, so a stale load event cannot resolve the fresh load early.
    const curHref = await session.evalJs('location.href').catch(() => '');
    if (curHref === url) {
      const blankLoaded = new Promise((resolve) => {
        session.once('Page.loadEventFired', () => resolve());
      });
      await session.send('Page.navigate', { url: 'about:blank' });
      await Promise.race([blankLoaded, sleep(5000)]);
      await session.waitFor('location.href === "about:blank"', 5000, 'about:blank reset');
    }
    const loaded = new Promise((resolve) => {
      session.once('Page.loadEventFired', () => resolve());
    });
    await session.send('Page.navigate', { url });
    await Promise.race([loaded, sleep(15000)]);
    await session.waitFor(
      'document.readyState === "complete" && Boolean(' +
      'window.MESO_API && window.MESO_CLADES && window.MESO_MODULES && ' +
      'window.MESO_STORAGE && window.MESO_I18N && window.MESO_ART_MANIFEST && ' +
      'window.MESO_AUDIO_DIRECTOR && window.MESO_DIFFICULTY && window.MESO_CODEX && ' +
      'window.MESO_TUTORIAL && window.MESO_API.getState().phase === "intro")',
      20000,
      'document complete, all Wave 2 modules loaded, and game booted to intro phase'
    );
    await sleep(200);
  }

  async function closeTab() {
    await session.close();
    try {
      await fetch(`${browser.httpOrigin}/json/close/${target.id}`);
    } catch (_) {}
  }

  return { session, consoleErrors, pageErrors, networkErrors, navigate, closeTab };
}

async function runSuiteForTarget(browser, label, targetUrl, opts) {
  const isDevHttp = targetUrl.startsWith('http://');
  console.log(`\n=== E2E Suite [${label}] (${targetUrl}) ===`);

  const tab = await openTab(browser, 1366, 820, false);
  try {
    await tab.navigate(targetUrl);

    // Clear storage cleanly at start so tests are deterministic
    await tab.session.evalJs(`(() => {
      try { localStorage.clear(); } catch (_) {}
      if (window.MESO_CODEX) window.MESO_CODEX.reset();
      if (window.MESO_DIFFICULTY) window.MESO_DIFFICULTY.reset();
      if (window.MESO_I18N) window.MESO_I18N.setLocale('zh-CN');
      return true;
    })()`);

    // Reload once after clearing persisted state so menu/tutorial/difficulty start clean
    await tab.navigate(targetUrl);

    // 1. Core wiring, module registry, AI boundary, audio director
    const bootAudit = await tab.session.evalJs(`(async () => {
      const mods = window.MESO_MODULES ? window.MESO_MODULES.list() : [];
      const aiProvider = window.MESO_AI ? window.MESO_AI.getProvider() : 'MISSING';
      const audioState = window.MESO_AUDIO_DIRECTOR ? window.MESO_AUDIO_DIRECTOR.getState() : null;
      const clades = window.MESO_CLADES ? window.MESO_CLADES.list().map(c => ({
        id: c.id, open: !!(c.meta && c.meta.open), nodes: c.tree.nodes.length
      })) : [];
      const dockBtns = Array.from(document.querySelectorAll('.meso-mod-dock-btn'))
        .map(b => b.getAttribute('data-meso-mod'));
      let audioFetch = null;
      if (${isDevHttp ? 'true' : 'false'}) {
        const r01 = await fetch('audio/01.ogg');
        const r15 = await fetch('audio/15.ogg');
        audioFetch = { status01: r01.status, status15: r15.status };
      }
      return { mods, aiProvider, audioState, clades, dockBtns, audioFetch };
    })()`);

    for (const reqMod of ['storage', 'i18n', 'art-manifest', 'audio-director', 'difficulty', 'codex', 'tutorial']) {
      assert(bootAudit.mods.includes(reqMod), `[${label}] Missing registered module: ${reqMod}`);
    }
    assert(bootAudit.aiProvider === null, `[${label}] MESO_AI must remain vanilla passthrough (null)`);
    assert(bootAudit.audioState && bootAudit.audioState.mood === 'menu', `[${label}] AudioDirector not initialized on menu`);
    if (isDevHttp) {
      assert(bootAudit.audioState.streaming === true, `[${label}] Expected streaming mode on http://`);
      assert(bootAudit.audioState.totalTracks === 15, `[${label}] Expected 15 streaming tracks, got ${bootAudit.audioState.totalTracks}`);
      assert(bootAudit.audioFetch.status01 === 200 && bootAudit.audioFetch.status15 === 200,
        `[${label}] Expected HTTP 200 for audio/01.ogg and audio/15.ogg, got ${JSON.stringify(bootAudit.audioFetch)}`);
    } else {
      assert(bootAudit.audioState.mode === 'embedded', `[${label}] Expected embedded fallback mode on file://`);
    }
    for (const btnId of ['storage', 'i18n', 'difficulty', 'codex', 'tutorial']) {
      assert(bootAudit.dockBtns.includes(btnId), `[${label}] Missing self-mounted dock button: ${btnId}`);
    }
    console.log(`  [PASS] Modules (${bootAudit.mods.length}), AI passthrough, AudioDirector (${bootAudit.audioState.mode}/${bootAudit.audioState.totalTracks} tracks), Dock UI`);

    // 2. Main menu -> Clade deck -> assert ALL 3 clades unlocked & clickable
    await tab.session.evalJs(`document.getElementById('mnStart').click(); true`);
    await tab.session.waitFor(`!document.getElementById('mnDino').classList.contains('hide')`, 5000, 'clade deck visible');
    await sleep(200);

    const deckInfo = await tab.session.evalJs(`(() => {
      return Array.from(document.querySelectorAll('#mnDeck .clade')).map(el => ({
        id: el.dataset.clade,
        isOn: el.classList.contains('on'),
        isLock: el.classList.contains('lock'),
        tag: (el.querySelector('.tag') || {}).textContent || '',
        imgOk: Array.from(el.querySelectorAll('img')).every(im => im.complete && im.naturalWidth > 0)
      }));
    })()`);

    for (const cid of ['thero', 'ornith', 'sauro']) {
      const card = deckInfo.find((x) => x.id === cid);
      assert(card && card.isOn && !card.isLock, `[${label}] Clade ${cid} is not unlocked on menu: ${JSON.stringify(card)}`);
      assert(card.imgOk, `[${label}] Clade ${cid} card images failed to load`);
    }
    console.log(`  [PASS] All 3 clades unlocked and clickable on menu (thero, ornith, sauro)`);

    // Capture desktop menu screenshot showing all 3 unlocked clades
    if (opts.captureScreenshots && opts.screenshotsDir) {
      const p = path.join(opts.screenshotsDir, 'desktop_menu_clades_1366x820.png');
      await tab.session.screenshot(p);
      console.log(`  [SHOT] ${p}`);
    }

    // 3. Verify all 17 civ node icons & all 4 crisis illustrations load with non-zero dimensions
    const artAudit = await tab.session.evalJs(`(async () => {
      const nodeBg = window.MESO_API.registerExtraNodeBgs([]);
      const evPic = window.MESO_API.registerExtraEvPics({});
      const civIds = ${JSON.stringify(CIV_NODE_IDS)};
      const crisisIds = ${JSON.stringify(CRISIS_PIC_IDS)};

      function resolveNodeUrl(k) {
        if (/^data:|^(?:https?:)?\\/|\\.(?:png|jpg|jpeg|webp|svg)$/i.test(k)) return k;
        return (window.__IMG && window.__IMG[k]) || ('data/img/' + k + '.png');
      }
      function resolveEvUrl(k) {
        if (/^data:|^(?:https?:)?\\/|\\.(?:jpg|jpeg|png|webp|svg)$/i.test(k)) return k;
        return (window.__IMG && window.__IMG[k]) || ('data/img/' + k + '.jpg');
      }
      function loadDim(url) {
        return new Promise((resolve) => {
          const im = new Image();
          im.onload = () => resolve({ ok: true, w: im.naturalWidth, h: im.naturalHeight });
          im.onerror = () => resolve({ ok: false, w: 0, h: 0 });
          im.src = url;
        });
      }

      const civResults = [];
      for (const id of civIds) {
        const key = nodeBg[id];
        if (!key) {
          civResults.push({ id, ok: false, reason: 'missing_NODE_BG' });
          continue;
        }
        const dim = await loadDim(resolveNodeUrl(key));
        civResults.push({ id, key, ok: dim.ok && dim.w > 0 && dim.h > 0, w: dim.w, h: dim.h });
      }

      const crisisResults = [];
      for (const id of crisisIds) {
        const key = evPic[id];
        if (!key) {
          crisisResults.push({ id, ok: false, reason: 'missing_EV_PIC' });
          continue;
        }
        const dim = await loadDim(resolveEvUrl(key));
        crisisResults.push({ id, key, ok: dim.ok && dim.w > 0 && dim.h > 0, w: dim.w, h: dim.h });
      }
      return { civResults, crisisResults };
    })()`);

    const badCiv = artAudit.civResults.filter((r) => !r.ok);
    const badCrisis = artAudit.crisisResults.filter((r) => !r.ok);
    assert(badCiv.length === 0, `[${label}] Broken civ icons: ${JSON.stringify(badCiv)}`);
    assert(badCrisis.length === 0, `[${label}] Broken crisis pics: ${JSON.stringify(badCrisis)}`);
    console.log(`  [PASS] All 17 civ node icons (156x156) & 4 crisis illustrations (900x300) resolved with non-zero dimensions`);

    // 4. Test Difficulty switch via UI modal + verify multipliers on MESO_API
    const diffRes = await tab.session.evalJs(`(() => {
      document.querySelector('.meso-mod-dock-btn[data-meso-mod="difficulty"]').click();
      const open1 = document.querySelector('.meso-mod-diff-backdrop').classList.contains('is-open');
      document.querySelector('[data-diff-preset="extinction"]').click();
      const extMods = window.MESO_API.getDifficultyModifiers();
      document.querySelector('[data-diff-preset="explore"]').click();
      const expMods = window.MESO_API.getDifficultyModifiers();
      document.querySelector('[data-diff-reset="1"]').click();
      const stdMods = window.MESO_API.getDifficultyModifiers();
      document.querySelector('[data-diff-close="1"]').click();
      const open2 = document.querySelector('.meso-mod-diff-backdrop').classList.contains('is-open');
      return { open1, open2, extMods, expMods, stdMods };
    })()`);
    assert(diffRes.open1 && !diffRes.open2, `[${label}] Difficulty modal open/close failed`);
    assert(diffRes.extMods.epRateMul === 0.85 && diffRes.extMods.crisisSeverityMul === 1.35 && diffRes.extMods.mvpMul === 1.35,
      `[${label}] Extinction preset mismatch: ${JSON.stringify(diffRes.extMods)}`);
    assert(diffRes.expMods.epRateMul === 1.35 && diffRes.expMods.crisisSeverityMul === 0.7 && diffRes.expMods.mvpMul === 0.65,
      `[${label}] Explore preset mismatch: ${JSON.stringify(diffRes.expMods)}`);
    assert(diffRes.stdMods.epRateMul === 1 && diffRes.stdMods.crisisSeverityMul === 1 && diffRes.stdMods.mvpMul === 1,
      `[${label}] Standard reset mismatch: ${JSON.stringify(diffRes.stdMods)}`);
    console.log(`  [PASS] Difficulty modal & preset switching (explore / standard / extinction)`);

    // 5. Test zh-CN <-> en-US live toggle via dock button
    const i18nRes = await tab.session.evalJs(`(() => {
      const btn = document.querySelector('.meso-mod-dock-btn[data-meso-mod="i18n"]');
      const zhTitle = document.getElementById('mnTitle').textContent;
      const zhBtn = btn.textContent;
      btn.click();
      const locEn = window.MESO_I18N.getLocale();
      const langEn = document.documentElement.lang;
      const enTitle = document.getElementById('mnTitle').textContent;
      const enBtn = btn.textContent;
      const diffBtnEn = document.querySelector('.meso-mod-dock-btn[data-meso-mod="difficulty"]').textContent;
      btn.click();
      const locZh = window.MESO_I18N.getLocale();
      const langZh = document.documentElement.lang;
      const zhTitle2 = document.getElementById('mnTitle').textContent;
      const zhBtn2 = btn.textContent;
      return { zhTitle, zhBtn, locEn, langEn, enTitle, enBtn, diffBtnEn, locZh, langZh, zhTitle2, zhBtn2 };
    })()`);
    assert(i18nRes.locEn === 'en-US' && i18nRes.langEn === 'en-US', `[${label}] Failed switching to en-US`);
    assert(i18nRes.enTitle !== i18nRes.zhTitle && /clade/i.test(i18nRes.enTitle),
      `[${label}] Menu title did not translate to English: ${JSON.stringify(i18nRes)}`);
    assert(i18nRes.enBtn === '中文' && i18nRes.diffBtnEn === 'Difficulty',
      `[${label}] Dock buttons did not translate to English: ${JSON.stringify(i18nRes)}`);
    assert(i18nRes.locZh === 'zh-CN' && i18nRes.langZh === 'zh-CN' && i18nRes.zhTitle2 === i18nRes.zhTitle && i18nRes.zhBtn2 === 'EN',
      `[${label}] Failed restoring zh-CN cleanly: ${JSON.stringify(i18nRes)}`);
    console.log(`  [PASS] Live zh-CN <-> en-US toggle (menu + dock UI roundtrip)`);

    // 6. Start a game in EACH of the 3 clades (thero, ornith, sauro), advance __step(120), buy clade-specific node
    const cladePlans = [
      { id: 'thero', buyNodeId: '气囊扩张', expectedDiet: 'carn' },
      { id: 'ornith', buyNodeId: '后肠发酵', expectedDiet: 'herb' },
      { id: 'sauro', buyNodeId: '加长颈', expectedDiet: 'herb' }
    ];

    for (let idx = 0; idx < cladePlans.length; idx++) {
      const plan = cladePlans[idx];
      if (idx > 0) {
        await tab.navigate(targetUrl);
        await tab.session.evalJs(`document.getElementById('mnStart').click(); true`);
        await tab.session.waitFor(`!document.getElementById('mnDino').classList.contains('hide')`, 5000, 'clade deck');
      }

      const runRes = await tab.session.evalJs(`(async () => {
        const card = document.querySelector('#mnDeck .clade[data-clade="${plan.id}"]');
        if (!card) throw new Error('Clade card not found: ${plan.id}');
        card.click();
        const stPick = window.MESO_API.getState();
        const cands = window.__cands();
        if (!cands || !cands.length) {
          throw new Error('No landing candidates for ${plan.id}: stPick=' + JSON.stringify({
            phase: stPick.phase, clade: stPick.clade, tier: stPick.tier, diet: stPick.diet,
            owned: stPick.owned
          }));
        }
        window.__start(cands[0]);
        const stStart = window.MESO_API.getState();
        window.__step(120);
        const stAfterStep = window.MESO_API.getState();
        window.__buy(${JSON.stringify(plan.buyNodeId)});
        const stAfterBuy = window.MESO_API.getState();

        // Open Evolution tree on 文明 tab to verify DOM renders civ icons cleanly
        document.getElementById('evoBtn').click();
        const civTab = document.querySelector('#evotabs .etab[data-tab="文明"]');
        if (civTab) civTab.click();
        const civDomCount = document.querySelectorAll('#board .n.picn .ic.pic').length;
        document.getElementById('evoX').click();

        return {
          pickPhase: stPick.phase,
          pickClade: stPick.clade,
          candsCount: cands.length,
          startPhase: stStart.phase,
          startClade: stStart.clade,
          startDiet: stStart.diet,
          startMa: stStart.ma,
          afterMa: stAfterStep.ma,
          regionsCount: stAfterStep.regions.length,
          boughtOk: stAfterBuy.owned.includes(${JSON.stringify(plan.buyNodeId)}),
          ownedCount: stAfterBuy.owned.length,
          civDomCount
        };
      })()`);

      assert(runRes.pickPhase === 'pick' && runRes.pickClade === plan.id, `[${label}][${plan.id}] Pick phase failed: ${JSON.stringify(runRes)}`);
      assert(runRes.startPhase === 'play' && runRes.startClade === plan.id && runRes.startDiet === plan.expectedDiet,
        `[${label}][${plan.id}] Start state mismatch: ${JSON.stringify(runRes)}`);
      assert(runRes.afterMa < runRes.startMa, `[${label}][${plan.id}] __step(120) did not advance Ma: ${runRes.startMa} -> ${runRes.afterMa}`);
      assert(runRes.boughtOk, `[${label}][${plan.id}] Buying clade node ${plan.buyNodeId} failed`);
      assert(runRes.civDomCount >= 15, `[${label}][${plan.id}] Expected >=15 civ icon nodes in evo DOM, got ${runRes.civDomCount}`);
      console.log(`  [PASS] Clade ${plan.id}: pick -> start (${runRes.startDiet}) -> __step(120) (${runRes.startMa.toFixed(1)} -> ${runRes.afterMa.toFixed(1)} Ma) -> buy '${plan.buyNodeId}' -> civ icons DOM (${runRes.civDomCount})`);

      // Capture desktop in-game screenshot during Ornithischia run (clean, fresh state)
      if (plan.id === 'ornith' && opts.captureScreenshots && opts.screenshotsDir) {
        await tab.session.evalJs(`if (window.MESO_TUTORIAL) window.MESO_TUTORIAL.hide(); true`);
        await sleep(250);
        const p = path.join(opts.screenshotsDir, 'desktop_ingame_1366x820.png');
        await tab.session.screenshot(p);
        console.log(`  [SHOT] ${p}`);
      }
    }

    // 7. Tutorial steps walkthrough (currently in active Sauropoda play session)
    const tutRes = await tab.session.evalJs(`(() => {
      const s0 = window.MESO_TUTORIAL.restart();
      const cardOpen = document.querySelector('.meso-mod-tut').classList.contains('is-open');
      let cur = s0;
      for (let i = 0; i < 6 && !cur.completed; i++) {
        cur = window.MESO_TUTORIAL.next();
      }
      const cardClosed = !document.querySelector('.meso-mod-tut').classList.contains('is-open');
      return { startIdx: s0.stepIndex, cardOpen, completed: cur.completed, doneLen: cur.doneSteps.length, cardClosed };
    })()`);
    assert(tutRes.cardOpen && tutRes.completed && tutRes.doneLen === 5 && tutRes.cardClosed,
      `[${label}] Tutorial walkthrough failed: ${JSON.stringify(tutRes)}`);
    console.log(`  [PASS] Tutorial 5-step walkthrough & persistence`);

    // 8. Codex / Achievement unlock verification + modal open/tabs/close
    const codexRes = await tab.session.evalJs(`(() => {
      const prof = window.MESO_CODEX.getProfile();
      document.querySelector('.meso-mod-dock-btn[data-meso-mod="codex"]').click();
      const isOpen = document.querySelector('.meso-mod-codex-backdrop').classList.contains('is-open');
      document.querySelector('[data-codex-tab="endings"]').click();
      document.querySelector('[data-codex-tab="overview"]').click();
      document.querySelector('[data-codex-close="1"]').click();
      const isClosed = !document.querySelector('.meso-mod-codex-backdrop').classList.contains('is-open');
      return {
        playedClades: prof.playedClades,
        unlocked: prof.unlockedAchievements,
        runsStarted: prof.runsStarted,
        isOpen,
        isClosed
      };
    })()`);
    assert(codexRes.unlocked.includes('first_evolve'), `[${label}] Expected first_evolve achievement unlocked: ${JSON.stringify(codexRes)}`);
    assert(codexRes.unlocked.includes('three_clades'), `[${label}] Expected three_clades achievement unlocked: ${JSON.stringify(codexRes)}`);
    assert(codexRes.isOpen && codexRes.isClosed, `[${label}] Codex modal open/close failed`);
    console.log(`  [PASS] Codex achievements unlocked (${codexRes.unlocked.join(', ')}) & modal UI`);

    // 9. Save JSON export / tamper rejection / valid import / loadSlot roundtrip + Save Backup modal
    const saveRes = await tab.session.evalJs(`(() => {
      const before = window.MESO_API.getState();
      const wrote = window.MESO_API.writeSlot(1, true);
      const exported = window.MESO_STORAGE.exportSlot(1);
      const parsed = exported ? JSON.parse(exported) : null;

      // Tamper test: alter EP inside payload without updating checksum
      const tamperedObj = JSON.parse(exported);
      tamperedObj.payload.ep = (tamperedObj.payload.ep || 0) + 9999;
      const tamperRes = window.MESO_STORAGE.importSlot(2, JSON.stringify(tamperedObj));

      // Valid import into slot 2
      const impRes = window.MESO_STORAGE.importSlot(2, exported);
      const raw1 = window.MESO_STORAGE.readSlot(1);
      const raw2 = window.MESO_STORAGE.readSlot(2);

      // Open Save Backup modal via dock button and close
      document.querySelector('.meso-mod-dock-btn[data-meso-mod="storage"]').click();
      const modalOpened = document.querySelector('.meso-mod-save-backdrop').classList.contains('is-open');
      document.querySelector('[data-save-close="1"]').click();
      const modalClosed = !document.querySelector('.meso-mod-save-backdrop').classList.contains('is-open');

      // Load back slot 2
      const loaded = window.MESO_API.loadSlot(2);
      const after = window.MESO_API.getState();

      return {
        wrote,
        format: parsed && parsed.format,
        hasSha: Boolean(parsed && typeof parsed.checksum === 'string' && parsed.checksum.startsWith('sha256:')),
        tamperOk: tamperRes && tamperRes.ok === false && tamperRes.error === 'checksum_mismatch',
        impOk: impRes && impRes.ok === true,
        byteEqual: raw1 === raw2,
        modalOpened,
        modalClosed,
        loaded,
        cladeMatch: before.clade === after.clade && after.clade === 'sauro',
        maClose: Math.abs(before.ma - after.ma) < 0.2
      };
    })()`);
    assert(saveRes.wrote && saveRes.format === 'mesozoic-save-v2' && saveRes.hasSha,
      `[${label}] Save export failed: ${JSON.stringify(saveRes)}`);
    assert(saveRes.tamperOk, `[${label}] Tampered save was not rejected: ${JSON.stringify(saveRes)}`);
    assert(saveRes.impOk && saveRes.byteEqual, `[${label}] Valid save import roundtrip failed: ${JSON.stringify(saveRes)}`);
    assert(saveRes.modalOpened && saveRes.modalClosed, `[${label}] Save Backup modal open/close failed`);
    assert(saveRes.loaded && saveRes.cladeMatch && saveRes.maClose, `[${label}] loadSlot(2) restore mismatch: ${JSON.stringify(saveRes)}`);
    console.log(`  [PASS] Save JSON export/tamper-reject/import/loadSlot roundtrip & backup modal`);

    // Assert 0 console errors & 0 pageerrors for desktop run
    assert(tab.pageErrors.length === 0, `[${label}] Page errors detected: ${JSON.stringify(tab.pageErrors)}`);
    assert(tab.consoleErrors.length === 0, `[${label}] Console errors detected: ${JSON.stringify(tab.consoleErrors)}`);
    console.log(`  [PASS] 0 console errors, 0 pageerrors in desktop suite`);
  } finally {
    await tab.closeTab();
  }

  // Mobile 390x844 verification & screenshots (when requested, or always run mobile smoke!)
  const mob = await openTab(browser, 390, 844, true);
  try {
    await mob.navigate(targetUrl);
    await mob.session.evalJs(`document.getElementById('mnStart').click(); true`);
    await mob.session.waitFor(`!document.getElementById('mnDino').classList.contains('hide')`, 5000, 'mobile clade deck');
    await sleep(250);

    const mobDeck = await mob.session.evalJs(`Array.from(document.querySelectorAll('#mnDeck .clade.on')).map(x => x.dataset.clade)`);
    assert(mobDeck.length >= 3, `[${label}] Mobile clade deck missing unlocked clades: ${JSON.stringify(mobDeck)}`);

    if (opts.captureScreenshots && opts.screenshotsDir) {
      const pMenu = path.join(opts.screenshotsDir, 'mobile_menu_clades_390x844.png');
      await mob.session.screenshot(pMenu);
      console.log(`  [SHOT] ${pMenu}`);
    }

    await mob.session.evalJs(`(() => {
      document.querySelector('#mnDeck .clade[data-clade="sauro"]').click();
      const cands = window.__cands();
      window.__start(cands[0]);
      window.__step(60);
      if (window.MESO_TUTORIAL) window.MESO_TUTORIAL.hide();
      return window.MESO_API.getState().phase;
    })()`);
    await sleep(300);

    if (opts.captureScreenshots && opts.screenshotsDir) {
      const pPlay = path.join(opts.screenshotsDir, 'mobile_ingame_390x844.png');
      await mob.session.screenshot(pPlay);
      console.log(`  [SHOT] ${pPlay}`);
    }

    assert(mob.pageErrors.length === 0, `[${label}] Mobile page errors: ${JSON.stringify(mob.pageErrors)}`);
    assert(mob.consoleErrors.length === 0, `[${label}] Mobile console errors: ${JSON.stringify(mob.consoleErrors)}`);
    console.log(`  [PASS] Mobile 390x844 menu + in-game smoke (0 console errors, 0 pageerrors)`);
  } finally {
    await mob.closeTab();
  }
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  assert(fs.existsSync(STANDALONE_HTML), `Missing standalone build: ${STANDALONE_HTML}. Run 'python tools/build_standalone.py' first.`);

  let devServer = null;
  let browser = null;
  try {
    devServer = await startDevServer();
    browser = await launchBrowser();

    const standaloneUrl = pathToFileURL(STANDALONE_HTML).href;
    const devUrl = devServer.baseUrl + '/index.html';

    // Capture screenshots from the dev server (identical UI, full streaming audio active)
    await runSuiteForTarget(browser, 'standalone-file', standaloneUrl, {
      captureScreenshots: false,
      screenshotsDir: args.screenshotsDir
    });
    await runSuiteForTarget(browser, 'dev-server-http', devUrl, {
      captureScreenshots: Boolean(args.screenshotsDir),
      screenshotsDir: args.screenshotsDir
    });

    console.log('\nALL E2E VERIFICATION SUITES PASSED (0 errors).');
  } finally {
    if (browser) await browser.close();
    if (devServer && devServer.proc) {
      try { devServer.proc.kill(); } catch (_) {}
    }
  }
}

main().catch((err) => {
  console.error('\nE2E VERIFICATION FAILED:', err && err.stack ? err.stack : err);
  process.exit(1);
});
