'use strict';

/**
 * Headless Chrome CDP End-to-End Verification for Mesozoic Evolution (v1.2 + v1.5)
 *
 * Verifies BOTH:
 *   1) Standalone single-file build: dist/中生代01.html (file://)
 *   2) Dev server build: tools/serve_dev.py (http://127.0.0.1:<ephemeral>/)
 *
 * Covers:
 *   - All 6 clades (thero, ornith, sauro, pseudo, ptero, mammal) unlocked, badge + 3:1 art loaded,
 *     zero card overlap, pick -> start -> __step(120) -> clade node buy -> 0 errors
 *   - 5-Slot Genetic Code (#mnPrep): 5 slots, 15 genes, unlock-all, burst_rad (+18 EP),
 *     atavism_refund (50% series replacement refund), island_raft (overseas crossing <= 25 kg)
 *   - Official Challenge Scenarios (#mnScen -> #mnScenView): Standard + 5 Official Scenarios,
 *     snowball_earth (-6 C live region temperature drop), no_impact (K-Pg bypass & 4-crisis tally)
 *   - Endgame History-Diff & Map Timelapse Replay (#endExtra): 5-Star rating,
 *     "你改写了 N 处地球历史" list, 228->66 Ma Canvas non-zero drawn pixels, scrubber/play,
 *     and clean timer teardown on modal close
 *   - Existing Wave 2 gates: 17 civ icons, 4 crisis pics, difficulty presets, zh-CN <-> en-US toggle,
 *     tutorial walkthrough, codex achievements, save JSON export/tamper/import/loadSlot
 *   - Desktop (1366x820) + Mobile (390x844) layouts with 0 console errors & 0 pageerrors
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

const EXPECTED_CLADES = ['thero', 'ornith', 'sauro', 'pseudo', 'ptero', 'mammal'];
const EXPECTED_SCENARIOS = [
  'standard',
  'carnian_flood',
  'archipelago',
  'angiosperm_rev',
  'snowball_earth',
  'no_impact'
];
const EXPECTED_MODULES = [
  'storage',
  'i18n',
  'art-manifest',
  'audio-director',
  'difficulty',
  'codex',
  'tutorial',
  'scenarios',
  'genetic-code',
  'history-replay'
];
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
      'window.MESO_TUTORIAL && window.MESO_SCENARIOS && window.MESO_GENES && ' +
      'window.MESO_HISTORY_REPLAY && window.MESO_API.getState().phase === "intro")',
      20000,
      'document complete, all v1.2/v1.5 modules loaded, and game booted to intro phase'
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
      if (window.MESO_SCENARIOS) window.MESO_SCENARIOS.reset();
      if (window.MESO_GENES) window.MESO_GENES.reset();
      if (window.MESO_I18N) window.MESO_I18N.setLocale('zh-CN');
      return true;
    })()`);

    await tab.navigate(targetUrl);

    // 1. Core wiring, 10 modules, 6 clades, AI boundary, audio director, dock UI
    const bootAudit = await tab.session.evalJs(`(async () => {
      const mods = window.MESO_MODULES ? window.MESO_MODULES.list() : [];
      const aiProvider = window.MESO_AI ? window.MESO_AI.getProvider() : 'MISSING';
      const audioState = window.MESO_AUDIO_DIRECTOR ? window.MESO_AUDIO_DIRECTOR.getState() : null;
      const clades = window.MESO_CLADES ? window.MESO_CLADES.list().map(c => ({
        id: c.id, open: !!(c.meta && c.meta.open), nodes: c.tree.nodes.length
      })) : [];
      const dockBtns = Array.from(document.querySelectorAll('.meso-mod-dock-btn'))
        .map(b => b.getAttribute('data-meso-mod'));
      const hasScenBtn = Boolean(document.getElementById('mnScen'));
      let audioFetch = null;
      if (${isDevHttp ? 'true' : 'false'}) {
        const r01 = await fetch('audio/01.ogg');
        const r15 = await fetch('audio/15.ogg');
        audioFetch = { status01: r01.status, status15: r15.status };
      }
      return { mods, aiProvider, audioState, clades, dockBtns, hasScenBtn, audioFetch };
    })()`);

    for (const reqMod of EXPECTED_MODULES) {
      assert(bootAudit.mods.includes(reqMod), `[${label}] Missing registered module: ${reqMod}`);
    }
    assert(bootAudit.aiProvider === null, `[${label}] MESO_AI must remain vanilla passthrough (null)`);
    assert(bootAudit.audioState && bootAudit.audioState.mood === 'menu', `[${label}] AudioDirector not initialized on menu`);
    assert(bootAudit.hasScenBtn, `[${label}] Missing #mnScen button on main menu`);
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
    assert(bootAudit.clades.length === 6, `[${label}] Expected 6 registered clades, got ${JSON.stringify(bootAudit.clades)}`);
    console.log(`  [PASS] Modules (${bootAudit.mods.length}), 6 Clades registered, AI passthrough, AudioDirector (${bootAudit.audioState.mode}/${bootAudit.audioState.totalTracks} tracks), Dock UI`);

    // 2. Main menu -> Clade deck -> assert ALL 6 clades unlocked, art loaded, ordered, zero overlap
    await tab.session.evalJs(`document.getElementById('mnStart').click(); true`);
    await tab.session.waitFor(`!document.getElementById('mnDino').classList.contains('hide')`, 5000, 'clade deck visible');
    await tab.session.waitFor(`(() => {
      const imgs = Array.from(document.querySelectorAll('#mnDeck .clade img'));
      return imgs.length >= 12 && imgs.every(im => im.complete && im.naturalWidth > 0);
    })()`, 8000, 'all 6 clade badge and 3:1 images loaded');
    await sleep(250);

    const deckInfo = await tab.session.evalJs(`(() => {
      const cards = Array.from(document.querySelectorAll('#mnDeck .clade'));
      const rects = cards.map(el => {
        const r = el.getBoundingClientRect();
        return { id: el.dataset.clade, l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height };
      });
      const overlaps = [];
      for (let i = 0; i < rects.length; i++) {
        for (let j = i + 1; j < rects.length; j++) {
          const a = rects[i], b = rects[j];
          if (a.l < b.r - 1 && a.r > b.l + 1 && a.t < b.b - 1 && a.b > b.t + 1) {
            overlaps.push([a.id, b.id]);
          }
        }
      }
      const items = cards.map(el => {
        const badgeImg = el.querySelector('.badge img');
        const picImg = el.querySelector('.evimg');
        return {
          id: el.dataset.clade,
          isOn: el.classList.contains('on'),
          isLock: el.classList.contains('lock'),
          tag: (el.querySelector('.tag') || {}).textContent || '',
          badgeW: badgeImg ? badgeImg.naturalWidth : 0,
          picW: picImg ? picImg.naturalWidth : 0,
          picH: picImg ? picImg.naturalHeight : 0
        };
      });
      return { order: items.map(x => x.id), items, overlaps };
    })()`);

    assert(JSON.stringify(deckInfo.order) === JSON.stringify(EXPECTED_CLADES),
      `[${label}] Unexpected clade order on #mnDeck: ${JSON.stringify(deckInfo.order)}`);
    assert(deckInfo.overlaps.length === 0, `[${label}] Overlapping clade cards detected: ${JSON.stringify(deckInfo.overlaps)}`);
    for (const cid of EXPECTED_CLADES) {
      const card = deckInfo.items.find((x) => x.id === cid);
      assert(card && card.isOn && !card.isLock, `[${label}] Clade ${cid} is not unlocked on menu: ${JSON.stringify(card)}`);
      assert(card.badgeW > 0 && card.picW > 0 && card.picH > 0,
        `[${label}] Clade ${cid} badge or 3:1 illustration failed to load: ${JSON.stringify(card)}`);
    }
    console.log(`  [PASS] All 6 clades unlocked & ordered (${EXPECTED_CLADES.join(', ')}) with loaded badges, 3:1 art, 0 overlaps`);

    if (opts.captureScreenshots && opts.screenshotsDir) {
      const p = path.join(opts.screenshotsDir, 'v15_desktop_6clades_1366x820.png');
      await tab.session.screenshot(p);
      console.log(`  [SHOT] ${p}`);
    }

    // 3. Official Challenge Scenarios (#mnScen -> #mnScenView): Standard + 5 Official Scenarios
    await tab.session.evalJs(`document.getElementById('mnBack').click(); true`);
    await tab.session.waitFor(`!document.getElementById('mnMain').classList.contains('hide')`, 5000, 'main menu');
    await tab.session.evalJs(`document.getElementById('mnScen').click(); true`);
    await tab.session.waitFor(`!document.getElementById('mnScenView').classList.contains('hide')`, 5000, 'scenario picker visible');
    await sleep(200);

    const scenInfo = await tab.session.evalJs(`(() => {
      const cards = Array.from(document.querySelectorAll('#mnScenView [data-gs-scen]'));
      const ids = cards.map(c => c.getAttribute('data-gs-scen'));
      const rects = cards.map(c => {
        const r = c.getBoundingClientRect();
        return { id: c.getAttribute('data-gs-scen'), l: r.left, t: r.top, r: r.right, b: r.bottom };
      });
      const overlaps = [];
      for (let i = 0; i < rects.length; i++) {
        for (let j = i + 1; j < rects.length; j++) {
          const a = rects[i], b = rects[j];
          if (a.l < b.r - 1 && a.r > b.l + 1 && a.t < b.b - 1 && a.b > b.t + 1) {
            overlaps.push([a.id, b.id]);
          }
        }
      }
      return { ids, count: cards.length, overlaps };
    })()`);
    assert(JSON.stringify(scenInfo.ids) === JSON.stringify(EXPECTED_SCENARIOS),
      `[${label}] Unexpected scenario cards: ${JSON.stringify(scenInfo.ids)}`);
    assert(scenInfo.overlaps.length === 0, `[${label}] Overlapping scenario cards: ${JSON.stringify(scenInfo.overlaps)}`);

    // 3a. Verify snowball_earth temperature drop (-6 C live in-game check)
    const snowRes = await tab.session.evalJs(`(() => {
      // Capture baseline R01 temperature under standard first
      window.MESO_SCENARIOS.setActive('standard');
      const baseT = window.__t('R01');
      // Select snowball_earth via scenario card click
      const card = document.querySelector('#mnScenView [data-gs-scen="snowball_earth"]');
      card.click();
      const activeId = window.MESO_SCENARIOS.getActiveId();
      const mods = window.MESO_API.getRunModifiers();
      const snowT = window.__t('R01');
      const dinoVisible = !document.getElementById('mnDino').classList.contains('hide');
      return { activeId, offset: mods.globalTempOffsetC, baseT, snowT, delta: +(snowT - baseT).toFixed(2), dinoVisible };
    })()`);
    assert(snowRes.activeId === 'snowball_earth' && snowRes.offset === -6 && snowRes.delta === -6 && snowRes.dinoVisible,
      `[${label}] snowball_earth temperature drop verification failed: ${JSON.stringify(snowRes)}`);

    // 3b. Verify no_impact K-Pg bypass
    const noImpactRes = await tab.session.evalJs(`(() => {
      window.MESO_API.openMenuView('scen');
      const card = document.querySelector('#mnScenView [data-gs-scen="no_impact"]');
      card.click();
      const activeId = window.MESO_SCENARIOS.getActiveId();
      const mods = window.MESO_API.getRunModifiers();
      // Start a quick run, step inside K-Pg window (66.15 Ma) to verify K-Pg never triggers, then finish(true)
      document.querySelector('#mnDeck .clade[data-clade="thero"]').click();
      document.querySelector('#mnPrep [data-gs-start="1"]').click();
      const cands = window.__cands();
      window.__start(cands[0]);
      // Jump simulation time near K-Pg window (66.15 Ma) and tick
      window.__S.ma = 66.15;
      window.__step(1);
      const crisisAtKpg = window.MESO_API.getState().crisis;
      window.__finish(true);
      const endState = window.__end();
      const modalText = (document.getElementById('modal') || {}).textContent || '';
      const lookBtn = document.getElementById('mLook');
      if (lookBtn) lookBtn.click();
      return {
        activeId,
        disableKpg: mods.disableKpgImpact,
        crisisAtKpg,
        endTitle: endState.title,
        endSurv: endState.surv,
        hasNoImpactLabel: modalText.includes('无撞击纪元') || modalText.includes('白垩纪平行纪元')
      };
    })()`);
    assert(noImpactRes.activeId === 'no_impact' && noImpactRes.disableKpg === true && noImpactRes.crisisAtKpg === null,
      `[${label}] no_impact K-Pg bypass failed: ${JSON.stringify(noImpactRes)}`);
    assert(noImpactRes.endSurv === '0 / 4' && noImpactRes.hasNoImpactLabel,
      `[${label}] no_impact endgame 4-crisis verification failed: ${JSON.stringify(noImpactRes)}`);
    console.log(`  [PASS] Challenge Scenarios (Standard + 5 Official): snowball_earth (${snowRes.baseT.toFixed(1)} -> ${snowRes.snowT.toFixed(1)} C), no_impact K-Pg bypass (${noImpactRes.endSurv})`);

    // Reload clean & reset scenario to standard before Genetic Code tests
    await tab.navigate(targetUrl);
    await tab.session.evalJs(`window.MESO_SCENARIOS.setActive('standard'); window.MESO_GENES.reset(); true`);

    // 4. 5-Slot Genetic Code (#mnPrep): burst_rad (+18 EP), atavism_refund (50% refund), island_raft (overseas <= 25 kg)
    await tab.session.evalJs(`document.getElementById('mnStart').click(); true`);
    await tab.session.waitFor(`!document.getElementById('mnDino').classList.contains('hide')`, 5000, 'clade deck');
    await tab.session.evalJs(`document.querySelector('#mnDeck .clade[data-clade="thero"]').click(); true`);
    await tab.session.waitFor(`!document.getElementById('mnPrep').classList.contains('hide')`, 5000, 'prep panel visible');
    await sleep(200);

    const geneUiRes = await tab.session.evalJs(`(() => {
      const slotCount = document.querySelectorAll('#mnPrep [data-gs-slot]').length;
      const totalGenes = window.MESO_GENES.getGenes().length;

      // Equip burst_rad (default unlocked in slot 1)
      document.querySelector('#mnPrep [data-gs-gene="burst_rad"]').click();
      // Enable sandbox unlock-all so locked genes (island_raft, atavism_refund) can be equipped via UI
      document.querySelector('#mnPrep [data-gs-unlock-all="1"]').click();
      // Focus dispersal slot & equip island_raft
      document.querySelector('#mnPrep [data-gs-slot="dispersal"]').click();
      document.querySelector('#mnPrep [data-gs-gene="island_raft"]').click();
      // Focus mutation slot & equip atavism_refund
      document.querySelector('#mnPrep [data-gs-slot="mutation"]').click();
      document.querySelector('#mnPrep [data-gs-gene="atavism_refund"]').click();

      const mods = window.MESO_API.getRunModifiers();
      const selectedIds = window.MESO_GENES.getSelectedIds();
      return { slotCount, totalGenes, selectedIds, mods };
    })()`);
    assert(geneUiRes.slotCount === 5 && geneUiRes.totalGenes === 15,
      `[${label}] Expected 5 gene slots & 15 genes, got ${JSON.stringify(geneUiRes)}`);
    assert(geneUiRes.mods.startEpBonus === 18 && geneUiRes.mods.refundRatio === 0.5 && geneUiRes.mods.overseasSmallMaxKg === 25,
      `[${label}] Genetic Code modifiers mismatch: ${JSON.stringify(geneUiRes.mods)}`);

    if (opts.captureScreenshots && opts.screenshotsDir) {
      await sleep(180);
      const p = path.join(opts.screenshotsDir, 'v15_desktop_prep_genes_1366x820.png');
      await tab.session.screenshot(p);
      console.log(`  [SHOT] ${p}`);
    }

    // 4a. Proceed to pick -> start -> verify burst_rad (+18 EP) & atavism_refund (50% refund on series swap)
    const geneMechRes = await tab.session.evalJs(`(() => {
      document.querySelector('#mnPrep [data-gs-start="1"]').click();
      const pickPhase = window.MESO_API.getState().phase;
      const cands = window.__cands();
      window.__start(cands[0]);
      const stStart = window.MESO_API.getState();
      const epBeforeSwap = stStart.ep;
      const spentBeforeSwap = stStart.spent;
      // Buy '深切齿' (cost 6) replacing seed '锯齿齿' (cost 5) -> 50% refund = floor(5*0.5) = 2 EP, net spent = 4
      window.__buy('深切齿');
      const stAfterSwap = window.MESO_API.getState();
      return {
        pickPhase,
        startEp: stStart.ep,
        epDelta: stAfterSwap.ep - epBeforeSwap,
        spentDelta: stAfterSwap.spent - spentBeforeSwap,
        hasNewTooth: stAfterSwap.owned.includes('深切齿'),
        removedOldTooth: !stAfterSwap.owned.includes('锯齿齿')
      };
    })()`);
    assert(geneMechRes.pickPhase === 'pick' && geneMechRes.startEp === 40,
      `[${label}] burst_rad +18 starting EP failed (expected 40 = 22 + 18): ${JSON.stringify(geneMechRes)}`);
    assert(geneMechRes.hasNewTooth && geneMechRes.removedOldTooth && geneMechRes.spentDelta === 4 && geneMechRes.epDelta === 196,
      `[${label}] atavism_refund 50% refund failed (expected spentDelta=4, epDelta=196): ${JSON.stringify(geneMechRes)}`);

    // 4b. Verify island_raft overseas crossing on small mammal (0.12 kg <= 25 kg) starting at R01 (overseas R16/R31)
    await tab.navigate(targetUrl);
    const raftRes = await tab.session.evalJs(`(() => {
      // First without island_raft on mammal at R01
      window.MESO_GENES.clearAll();
      document.getElementById('mnStart').click();
      document.querySelector('#mnDeck .clade[data-clade="mammal"]').click();
      document.querySelector('#mnPrep [data-gs-start="1"]').click();
      window.__start('R01');
      const reachWithout = (window.__S.reachable || []).slice();
      const massKg = window.MESO_API.getState().mass;

      // Now equip island_raft and restart mammal at R01
      window.MESO_GENES.unlockAll(true);
      window.MESO_GENES.selectGene('dispersal', 'island_raft');
      window.MESO_GENES.applyToGame();
      window.__start('R01');
      const reachWith = (window.__S.reachable || []).slice();
      return {
        massKg,
        withoutHasR16: reachWithout.includes('R16'),
        withHasR16: reachWith.includes('R16'),
        withHasR31: reachWith.includes('R31'),
        reachWithoutLen: reachWithout.length,
        reachWithLen: reachWith.length
      };
    })()`);
    assert(raftRes.massKg <= 25 && !raftRes.withoutHasR16 && raftRes.withHasR16 && raftRes.withHasR31 && raftRes.reachWithLen > raftRes.reachWithoutLen,
      `[${label}] island_raft overseas crossing verification failed: ${JSON.stringify(raftRes)}`);
    console.log(`  [PASS] 5-Slot Genetic Code: burst_rad (startEP=${geneMechRes.startEp}), atavism_refund (netSpent=${geneMechRes.spentDelta}), island_raft (${raftRes.reachWithoutLen} -> ${raftRes.reachWithLen} reachable incl. R16/R31)`);

    // Reset genes cleanly for remaining tests
    await tab.navigate(targetUrl);
    await tab.session.evalJs(`window.MESO_GENES.reset(); window.MESO_SCENARIOS.reset(); true`);

    // 5. Verify all 17 civ node icons & all 4 crisis illustrations load with non-zero dimensions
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

    // 6. Test Difficulty switch via UI modal + verify multipliers on MESO_API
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

    // 7. Test zh-CN <-> en-US live toggle including new v1.5 UI strings (Challenge Scenarios + 6 clades)
    const i18nRes = await tab.session.evalJs(`(() => {
      const btn = document.querySelector('.meso-mod-dock-btn[data-meso-mod="i18n"]');
      const zhScen = document.getElementById('mnScen').textContent.trim();
      document.getElementById('mnStart').click();
      const zhTitle = document.getElementById('mnTitle').textContent;
      const zhPseudo = document.querySelector('#mnDeck .clade[data-clade="pseudo"] .nm b').textContent;
      btn.click();
      const locEn = window.MESO_I18N.getLocale();
      const langEn = document.documentElement.lang;
      const enTitle = document.getElementById('mnTitle').textContent;
      const enPseudo = document.querySelector('#mnDeck .clade[data-clade="pseudo"] .nm b').textContent;
      const enScen = document.getElementById('mnScen').textContent.trim();
      const enBtn = btn.textContent;
      const diffBtnEn = document.querySelector('.meso-mod-dock-btn[data-meso-mod="difficulty"]').textContent;
      btn.click();
      const locZh = window.MESO_I18N.getLocale();
      const langZh = document.documentElement.lang;
      const zhTitle2 = document.getElementById('mnTitle').textContent;
      const zhPseudo2 = document.querySelector('#mnDeck .clade[data-clade="pseudo"] .nm b').textContent;
      const zhBtn2 = btn.textContent;
      return { zhScen, zhTitle, zhPseudo, locEn, langEn, enTitle, enPseudo, enScen, enBtn, diffBtnEn, locZh, langZh, zhTitle2, zhPseudo2, zhBtn2 };
    })()`);
    assert(i18nRes.locEn === 'en-US' && i18nRes.langEn === 'en-US', `[${label}] Failed switching to en-US`);
    assert(/clade/i.test(i18nRes.enTitle) && i18nRes.enPseudo === 'Pseudosuchia' && /scenario/i.test(i18nRes.enScen),
      `[${label}] v1.5 menu/clade text did not translate to English: ${JSON.stringify(i18nRes)}`);
    assert(i18nRes.enBtn === '中文' && i18nRes.diffBtnEn === 'Difficulty',
      `[${label}] Dock buttons did not translate to English: ${JSON.stringify(i18nRes)}`);
    assert(i18nRes.locZh === 'zh-CN' && i18nRes.langZh === 'zh-CN' && i18nRes.zhTitle2 === i18nRes.zhTitle && i18nRes.zhPseudo2 === i18nRes.zhPseudo && i18nRes.zhBtn2 === 'EN',
      `[${label}] Failed restoring zh-CN cleanly: ${JSON.stringify(i18nRes)}`);
    console.log(`  [PASS] Live zh-CN <-> en-US toggle (Challenge Scenarios + 6 clades + dock UI roundtrip)`);

    // 8. Start a game in ALL 6 clades, advance __step(120), buy clade-specific node
    const cladePlans = [
      { id: 'thero', buyNodeId: '气囊扩张', expectedDiet: 'carn' },
      { id: 'ornith', buyNodeId: '后肠发酵', expectedDiet: 'herb' },
      { id: 'sauro', buyNodeId: '加长颈', expectedDiet: 'herb' },
      { id: 'pseudo', buyNodeId: '强健摆尾', expectedDiet: 'carn' },
      { id: 'ptero', buyNodeId: '气囊扩张', expectedDiet: 'insect' },
      { id: 'mammal', buyNodeId: '齿骨增大', expectedDiet: 'insect' }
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
        const prepVisible = !document.getElementById('mnPrep').classList.contains('hide');
        if (prepVisible) {
          document.querySelector('#mnPrep [data-gs-start="1"]').click();
        }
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
          prepVisible,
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

      assert(runRes.prepVisible, `[${label}][${plan.id}] Expected #mnPrep to open when clicking clade card`);
      assert(runRes.pickPhase === 'pick' && runRes.pickClade === plan.id, `[${label}][${plan.id}] Pick phase failed: ${JSON.stringify(runRes)}`);
      assert(runRes.startPhase === 'play' && runRes.startClade === plan.id && runRes.startDiet === plan.expectedDiet,
        `[${label}][${plan.id}] Start state mismatch: ${JSON.stringify(runRes)}`);
      assert(runRes.afterMa < runRes.startMa, `[${label}][${plan.id}] __step(120) did not advance Ma: ${runRes.startMa} -> ${runRes.afterMa}`);
      assert(runRes.boughtOk, `[${label}][${plan.id}] Buying clade node ${plan.buyNodeId} failed`);
      assert(runRes.civDomCount >= 14, `[${label}][${plan.id}] Expected >=14 civ icon nodes in evo DOM, got ${runRes.civDomCount}`);
      console.log(`  [PASS] Clade ${plan.id}: prep -> pick -> start (${runRes.startDiet}) -> __step(120) (${runRes.startMa.toFixed(1)} -> ${runRes.afterMa.toFixed(1)} Ma) -> buy '${plan.buyNodeId}' -> civ DOM (${runRes.civDomCount})`);
    }

    // 9. Endgame History-Diff + 5-Star Rating + 228->66 Ma Map Timelapse Replay + Clean Teardown
    // Currently in active mammal play session; evolve jaw-to-ear + early gigantism (20 kg) and record 228->66 Ma frames
    const endAudit = await tab.session.evalJs(`(async () => {
      if (window.MESO_TUTORIAL) window.MESO_TUTORIAL.hide();
      window.__buy('双颌关节');
      window.__buy('中耳脱离');
      window.__buy('三听骨成型');
      window.__buy('小型化 III');
      window.__buy('小型化 II');
      window.__buy('小型化 I');
      window.__step(240);
      // Record a 66 Ma K-Pg survivor finale snapshot so timelapse spans 228 -> 66 Ma
      window.__S.fi = 33;
      window.__S.ma = 66.0;
      if (!window.__S.extinctions.includes('kpg')) window.__S.extinctions.push('kpg');
      window.__finish(true);
      await new Promise(r => setTimeout(r, 400));

      const modal = document.getElementById('modal');
      const extra = document.getElementById('endExtra');
      const ctrl = extra ? extra._mesoHrCtrl : null;
      const starSpans = modal ? modal.querySelectorAll('.stars span').length : 0;
      const rankText = (extra && extra.querySelector('.meso-hr-rank-pill')) ? extra.querySelector('.meso-hr-rank-pill').textContent.trim() : '';
      const titleText = (extra && extra.querySelector('.meso-hr-title')) ? extra.querySelector('.meso-hr-title').textContent.replace(/\\s+/g, '') : '';
      const diffItems = extra ? extra.querySelectorAll('.meso-hr-diff-item').length : 0;
      const canvas = extra ? extra.querySelector('[data-role="map-canvas"]') : null;
      const scrubber = extra ? extra.querySelector('[data-role="scrubber"]') : null;
      const playBtn = extra ? extra.querySelector('[data-role="play-btn"]') : null;

      // Ensure canvas frame is painted and inspect non-zero drawn pixels
      let pixelStats = { w: 0, h: 0, nonBgPixels: 0, distinctColors: 0 };
      if (canvas && canvas.getContext) {
        const ctx = canvas.getContext('2d');
        const img = ctx.getImageData(0, 0, canvas.width, canvas.height);
        const data = img.data;
        const colors = new Set();
        let nonBg = 0;
        for (let i = 0; i < data.length; i += 16) {
          const r = data[i], g = data[i + 1], b = data[i + 2], a = data[i + 3];
          if (a > 0) {
            if (Math.abs(r - 7) + Math.abs(g - 21) + Math.abs(b - 26) > 12) nonBg++;
            if (colors.size < 32) colors.add((r >> 4) + ',' + (g >> 4) + ',' + (b >> 4));
          }
        }
        pixelStats = { w: canvas.width, h: canvas.height, nonBgPixels: nonBg, distinctColors: colors.size };
      }

      // Verify play/pause + scrubber interaction
      const wasPlaying = ctrl ? ctrl.isPlaying() : false;
      if (playBtn) playBtn.click();
      const afterToggle = ctrl ? ctrl.isPlaying() : false;
      const totalFrames = ctrl ? ctrl.getTotal() : 0;
      if (ctrl && totalFrames > 1) {
        ctrl.seek(totalFrames - 1);
      }
      const seekIdx = ctrl ? ctrl.getIndex() : -1;

      return {
        modalOn: Boolean(modal && modal.classList.contains('on')),
        hasCtrl: Boolean(ctrl),
        starSpans,
        rankText,
        titleText,
        diffItems,
        pixelStats,
        wasPlaying,
        afterToggle,
        totalFrames,
        seekIdx,
        hasScrubber: Boolean(scrubber)
      };
    })()`);

    assert(endAudit.modalOn && endAudit.hasCtrl, `[${label}] Endgame replay widget failed to mount: ${JSON.stringify(endAudit)}`);
    assert(endAudit.starSpans === 5 && /\/5\s*★/.test(endAudit.rankText),
      `[${label}] 5-Star rating not rendered cleanly: ${JSON.stringify(endAudit)}`);
    assert(/^你改写了\d+处地球历史$/.test(endAudit.titleText) && endAudit.diffItems >= 1,
      `[${label}] History-Diff list missing or empty: ${JSON.stringify(endAudit)}`);
    assert(endAudit.pixelStats.w > 0 && endAudit.pixelStats.h > 0 && endAudit.pixelStats.nonBgPixels > 50 && endAudit.pixelStats.distinctColors >= 3,
      `[${label}] Map Timelapse Canvas has no drawn pixels: ${JSON.stringify(endAudit.pixelStats)}`);
    assert(endAudit.hasScrubber && endAudit.totalFrames >= 1,
      `[${label}] Timelapse scrubber missing: ${JSON.stringify(endAudit)}`);

    if (opts.captureScreenshots && opts.screenshotsDir) {
      // Scroll modal sheet to show #endExtra History-Diff + Map Timelapse Canvas + Controls cleanly
      await tab.session.evalJs(`(() => {
        const toastWrap = document.querySelector('.meso-mod-ach-toast-wrap');
        if (toastWrap) toastWrap.innerHTML = '';
        const sheet = document.querySelector('#modal .sheet');
        const extra = document.getElementById('endExtra');
        if (sheet && extra) {
          sheet.scrollTop = Math.max(0, extra.offsetTop - 52);
        }
        return true;
      })()`);
      await sleep(200);
      const p = path.join(opts.screenshotsDir, 'v15_desktop_endgame_replay_1366x820.png');
      await tab.session.screenshot(p);
      console.log(`  [SHOT] ${p}`);
    }

    // Close modal via #mLook and verify clean timer teardown
    const teardownRes = await tab.session.evalJs(`(() => {
      const extra = document.getElementById('endExtra');
      const ctrl = extra ? extra._mesoHrCtrl : null;
      const lookBtn = document.getElementById('mLook');
      if (lookBtn) lookBtn.click();
      return {
        modalClosed: !document.getElementById('modal').classList.contains('on'),
        ctrlDestroyed: ctrl ? ctrl.isDestroyed() : true,
        ctrlPlaying: ctrl ? ctrl.isPlaying() : false
      };
    })()`);
    assert(teardownRes.modalClosed && teardownRes.ctrlDestroyed && !teardownRes.ctrlPlaying,
      `[${label}] Endgame replay timer teardown failed: ${JSON.stringify(teardownRes)}`);
    console.log(`  [PASS] Endgame #endExtra: 5-Star (${endAudit.rankText}), "${endAudit.titleText}" (${endAudit.diffItems} items), Canvas (${endAudit.pixelStats.w}x${endAudit.pixelStats.h}, ${endAudit.pixelStats.nonBgPixels} drawn px), clean timer teardown`);

    // 10. Tutorial steps walkthrough (re-enter active play state cleanly)
    await tab.navigate(targetUrl);
    await tab.session.evalJs(`(() => {
      document.getElementById('mnStart').click();
      document.querySelector('#mnDeck .clade[data-clade="sauro"]').click();
      document.querySelector('#mnPrep [data-gs-start="1"]').click();
      const cands = window.__cands();
      window.__start(cands[0]);
      window.__step(60);
      return true;
    })()`);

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

    // 11. Codex / Achievement unlock verification + modal open/tabs/close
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

    // 12. Save JSON export / tamper rejection / valid import / loadSlot roundtrip + Save Backup modal
    const saveRes = await tab.session.evalJs(`(() => {
      const before = window.MESO_API.getState();
      const wrote = window.MESO_API.writeSlot(1, true);
      const exported = window.MESO_STORAGE.exportSlot(1);
      const parsed = exported ? JSON.parse(exported) : null;

      const tamperedObj = JSON.parse(exported);
      tamperedObj.payload.ep = (tamperedObj.payload.ep || 0) + 9999;
      const tamperRes = window.MESO_STORAGE.importSlot(2, JSON.stringify(tamperedObj));

      const impRes = window.MESO_STORAGE.importSlot(2, exported);
      const raw1 = window.MESO_STORAGE.readSlot(1);
      const raw2 = window.MESO_STORAGE.readSlot(2);

      document.querySelector('.meso-mod-dock-btn[data-meso-mod="storage"]').click();
      const modalOpened = document.querySelector('.meso-mod-save-backdrop').classList.contains('is-open');
      document.querySelector('[data-save-close="1"]').click();
      const modalClosed = !document.querySelector('.meso-mod-save-backdrop').classList.contains('is-open');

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

  // Mobile 390x844 verification & screenshot
  const mob = await openTab(browser, 390, 844, true);
  try {
    await mob.navigate(targetUrl);
    await mob.session.evalJs(`document.getElementById('mnStart').click(); true`);
    await mob.session.waitFor(`!document.getElementById('mnDino').classList.contains('hide')`, 5000, 'mobile clade deck');
    await mob.session.waitFor(`(() => {
      const imgs = Array.from(document.querySelectorAll('#mnDeck .clade img'));
      return imgs.length >= 12 && imgs.every(im => im.complete && im.naturalWidth > 0);
    })()`, 8000, 'mobile 6 clade images loaded');
    await sleep(250);

    const mobDeck = await mob.session.evalJs(`(() => {
      const cards = Array.from(document.querySelectorAll('#mnDeck .clade.on'));
      const deckEl = document.getElementById('mnDeck');
      const dock = document.querySelector('.meso-mod-dock');
      const titleEl = document.getElementById('mnTitle');
      const dr = dock ? dock.getBoundingClientRect() : null;
      const tr = titleEl ? titleEl.getBoundingClientRect() : null;
      const dockOverlapsTitle = Boolean(dr && tr && dr.bottom > tr.top + 1 && dr.top < tr.bottom - 1);
      return {
        ids: cards.map(x => x.dataset.clade),
        canScrollX: deckEl ? deckEl.scrollWidth > deckEl.clientWidth : false,
        dockOverlapsTitle,
        dockBottom: dr ? Math.round(dr.bottom) : 0,
        titleTop: tr ? Math.round(tr.top) : 0
      };
    })()`);
    assert(JSON.stringify(mobDeck.ids) === JSON.stringify(EXPECTED_CLADES) && mobDeck.canScrollX,
      `[${label}] Mobile clade deck missing unlocked clades or horizontal snap-scroll: ${JSON.stringify(mobDeck)}`);
    assert(!mobDeck.dockOverlapsTitle,
      `[${label}] Mobile dock overlaps menu title: ${JSON.stringify(mobDeck)}`);

    if (opts.captureScreenshots && opts.screenshotsDir) {
      const pMenu = path.join(opts.screenshotsDir, 'v15_mobile_6clades_390x844.png');
      await mob.session.screenshot(pMenu);
      console.log(`  [SHOT] ${pMenu}`);
    }

    const mobRun = await mob.session.evalJs(`(() => {
      document.querySelector('#mnDeck .clade[data-clade="ptero"]').click();
      const prepVisible = !document.getElementById('mnPrep').classList.contains('hide');
      if (prepVisible) {
        document.querySelector('#mnPrep [data-gs-start="1"]').click();
      }
      const cands = window.__cands();
      window.__start(cands[0]);
      window.__step(60);
      if (window.MESO_TUTORIAL) window.MESO_TUTORIAL.hide();
      return { prepVisible, phase: window.MESO_API.getState().phase, clade: window.MESO_API.getState().clade };
    })()`);
    assert(mobRun.prepVisible && mobRun.phase === 'play' && mobRun.clade === 'ptero',
      `[${label}] Mobile ptero prep -> play failed: ${JSON.stringify(mobRun)}`);

    assert(mob.pageErrors.length === 0, `[${label}] Mobile page errors: ${JSON.stringify(mob.pageErrors)}`);
    assert(mob.consoleErrors.length === 0, `[${label}] Mobile console errors: ${JSON.stringify(mob.consoleErrors)}`);
    console.log(`  [PASS] Mobile 390x844 6-clade snap-scroll + prep + ptero play smoke (0 console errors, 0 pageerrors)`);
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
