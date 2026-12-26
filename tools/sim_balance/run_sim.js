#!/usr/bin/env node
'use strict';

// Headless Monte-Carlo Balance Simulator for Mesozoic Evolution (228 Ma -> 66 Ma).
// Runs real game engine scripts from dist/中生代01.html inside an isolated Node VM
// with parallel worker_threads, deterministic per-run PRNG seeds, authentic legal
// player policies, full crisis/MVP/EP/civilization telemetry, and a static 34-frame
// x 11-tier x 5-diet MVP density audit.

const fs = require('fs');
const path = require('path');
const vm = require('vm');
const os = require('os');
const { execFileSync } = require('child_process');
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads');

const REPO_ROOT = path.resolve(__dirname, '..', '..');
const DIST_HTML = path.join(REPO_ROOT, 'dist', '中生代01.html');
const DEFAULT_OUT = path.join(__dirname, 'last_run.json');

// Matches game/modules/difficulty.js presets verbatim.
const DIFFICULTIES = {
  explore: { id: 'explore', label: 'Explore', mods: { epRateMul: 1.35, crisisSeverityMul: 0.70, mvpMul: 0.65 } },
  standard: { id: 'standard', label: 'Standard', mods: { epRateMul: 1.00, crisisSeverityMul: 1.00, mvpMul: 1.00 } },
  extinction: { id: 'extinction', label: 'Extinction', mods: { epRateMul: 0.85, crisisSeverityMul: 1.30, mvpMul: 1.35 } },
};

const CRISIS_IDS = ['ete', 'toae', 'jkle', 'oae2', 'kpg'];
const ERA_MARKS = [200, 150, 100, 66.3, 66.0];
const TIER_IDS = [
  '小型化 V', '小型化 IV', '小型化 III', '小型化 II', '小型化 I',
  '轻度小型化', '中型化', '半吨化', '大型化', '巨型化', '超巨型化',
];
const REF_DENS_CURRENT = [
  3.54e8, 7.06e7, 1.96e7, 7.65e6, 6.40e5, 4.24e4,
  1.23e4, 1.06e4, 8.41e3, 1.34e4, 1.06e4,
];

const PLAYSTYLES = {
  passive: {
    id: 'passive',
    label: 'Passive Baseline (No Buy / No Expand)',
    maxRegions: 1,
    expandReserve: 9999,
    acceptDiverge: false,
    useEndangerRescue: false,
    crisisStrategy: 'hold_only',
    wishlist: [],
    tierGates: {},
  },
  apex_carnivore: {
    id: 'apex_carnivore',
    label: 'Apex Carnivore (Large Theropod)',
    targetTier: 9, // 5000 kg (巨型化)
    maxRegions: 11,
    expandReserve: 10,
    expandFirstUntil: 4,
    acceptDiverge: true,
    useEndangerRescue: true,
    crisisStrategy: 'smart',
    wishlist: [
      '气囊扩张', '颌力强化', '深切齿', '绒羽', '洞穴栖息', '加长小腿', '奔跑足',
      '中型化', '头骨加固', '深颌短脸', '半吨化', '皮内成骨', '大型化',
      '巨型头骨', '实心鼻骨', '碎骨齿', '宽大张口', '长骨气腔化', '伏击猎手',
      '巢域守卫', '群居', '免疫强化', '迁徙', '皮肤色素', '储水组织', '散热调节',
      '背脊', '骨盆气腔', '大脑化', '嗅觉增强', '巨型化', '前肢退化', '加长尾',
    ],
    tierGates: {
      '中型化': { minRegions: 2, maxMa: 205 },
      '半吨化': { minRegions: 3, maxMa: 185 },
      '大型化': { minRegions: 3, maxMa: 165 },
      '巨型化': { minRegions: 4, maxMa: 130 },
    },
  },
  omnivore_adapt: {
    id: 'omnivore_adapt',
    label: 'Adaptable Omnivore (Small-Med Generalist)',
    targetTier: 4, // 20 kg (小型化 I)
    maxRegions: 12,
    expandReserve: 10,
    expandFirstUntil: 5,
    acceptDiverge: true,
    useEndangerRescue: true,
    crisisStrategy: 'smart',
    wishlist: [
      '气囊扩张', '绒羽', '洞穴栖息', '细尖弯齿', '颌力强化', '食性拓宽',
      '巢域守卫', '群居', '孵卵行为', '免疫强化', '迁徙',
      '皮肤色素', '储水组织', '散热调节', '大脑化', '视觉增强',
      '加长小腿', '奔跑足', '长腿', '三指手', '前肢强化',
      '长骨气腔化', '骨盆气腔', '小型化 I', '掘穴', '背脊',
      '头骨加固', '短尾', '尾综骨', '追击猎手', '协同围猎',
    ],
    tierGates: {
      '小型化 I': { minRegions: 3, maxMa: 160 },
    },
  },
  herbivore_therizino: {
    id: 'herbivore_therizino',
    label: 'Herbivore (Therizinosaur Archetype)',
    targetTier: 7, // 500 kg (半吨化)
    maxRegions: 12,
    expandReserve: 10,
    expandFirstUntil: 4,
    acceptDiverge: true,
    useEndangerRescue: true,
    crisisStrategy: 'smart',
    wishlist: [
      '叶状齿', '气囊扩张', '绒羽', '洞穴栖息', '巨型前爪', '加长颈',
      '三指手', '前肢延长', '前肢强化', '巢域守卫', '群居', '孵卵行为',
      '免疫强化', '迁徙', '皮肤色素', '储水组织', '散热调节',
      '长骨气腔化', '骨盆气腔', '颌力强化', '头骨加固', '背脊',
      '加长小腿', '奔跑足', '大脑化', '中型化', '皮内成骨', '半吨化',
    ],
    tierGates: {
      '中型化': { minRegions: 4, maxMa: 165 },
      '半吨化': { minRegions: 5, maxMa: 125 },
    },
  },
  semi_aquatic_pisc: {
    id: 'semi_aquatic_pisc',
    label: 'Semi-Aquatic Piscivore (Spinosaurid Archetype)',
    targetTier: 8, // 1500 kg (大型化)
    maxRegions: 11,
    expandReserve: 10,
    expandFirstUntil: 4,
    acceptDiverge: true,
    useEndangerRescue: true,
    crisisStrategy: 'smart',
    wishlist: [
      '半水生', '圆锥齿', '气囊扩张', '绒羽', '狭长颅', '加长颈',
      '加长尾', '背脊', '颌力强化', '头骨加固', '三指手', '前肢强化',
      '巨型前爪', '近身压制', '巢域守卫', '群居', '免疫强化', '迁徙',
      '皮肤色素', '储水组织', '散热调节', '长骨气腔化', '骨盆气腔',
      '伏击猎手', '中型化', '皮内成骨', '半吨化', '大型化',
    ],
    tierGates: {
      '中型化': { minRegions: 3, maxMa: 175 },
      '半吨化': { minRegions: 4, maxMa: 145 },
      '大型化': { minRegions: 5, maxMa: 115 },
    },
  },
  avian_flight: {
    id: 'avian_flight',
    label: 'Avian Flight (Small-Body Powered Flight)',
    targetTier: 2, // 0.84 kg (小型化 III)
    maxRegions: 12,
    expandReserve: 10,
    expandFirstUntil: 4,
    acceptDiverge: true,
    useEndangerRescue: true,
    crisisStrategy: 'smart',
    wishlist: [
      '气囊扩张', '绒羽', '洞穴栖息', '细尖弯齿', '三指手', '半月腕骨',
      '半翼', '短尾', '前肢延长', '飞羽',
      '小型化 I', '小型化 II', '小型化 III', '动力飞行',
      '空中捕食', '悬垂栖息', '轻化颅骨', '短高颅',
      '视觉增强', '抓握足', '树栖', '巢域守卫', '群居', '孵卵行为',
      '免疫强化', '迁徙', '皮肤色素', '储水组织', '散热调节',
      '尾综骨', '不对称尾羽', '尾羽扇', '大脑化', '长骨气腔化', '骨盆气腔',
    ],
    tierGates: {
      '小型化 I': { minRegions: 2, maxMa: 205 },
      '小型化 II': { minRegions: 3, maxMa: 180 },
      '小型化 III': { minRegions: 3, maxMa: 155 },
    },
  },
  civ_rush: {
    id: 'civ_rush',
    label: 'Civilization Rush (Tech / K-Pg Deflection)',
    targetTier: 4, // 20 kg (小型化 I, <=120 kg safe for civ & K-Pg)
    maxRegions: 11,
    expandReserve: 9,
    expandFirstUntil: 6,
    acceptDiverge: true,
    useEndangerRescue: true,
    crisisStrategy: 'smart',
    knowledgeWishlist: ['计数与记录', '天象观测', '计算体'],
    wishlist: [
      // Phase 1: survival + EP engine + civ prerequisites
      '气囊扩张', '绒羽', '洞穴栖息', '巢域守卫', '群居', '孵卵行为',
      '免疫强化', '迁徙', '大脑化', '神经元微型化', '三指手', '半月腕骨', '对握三指',
      // Phase 2: EP-priced civilization tree
      '工具使用', '社会学习', '火种保存', '语言', '叙事', '文化累积',
      '艺术与葬仪', '冶炼', '定居', '驯化',
      // Phase 3: secondary survival & K-Pg mass insurance
      '颌力强化', '食性拓宽', '熟食', '皮肤色素', '储水组织', '散热调节',
      '小型化 I', '长骨气腔化', '骨盆气腔', '加长小腿', '奔跑足',
    ],
    tierGates: {
      '小型化 I': { minRegions: 4, maxMa: 100 },
    },
  },
};

function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function stripTags(html) {
  return String(html || '').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();
}

function parseModalHtml(html) {
  const s = String(html || '');
  let title = '';
  const tt = s.match(/<span class="tt">([\s\S]*?)<\/span>/);
  const h2 = s.match(/<h2[^>]*>([\s\S]*?)<\/h2>/);
  if (tt) title = stripTags(tt[1]);
  else if (h2) title = stripTags(h2[1]);

  const evopts = [];
  const optRe = /<div class="evopt([^"]*)" data-k="(\d+)">([\s\S]*?)<\/div>/g;
  let m;
  while ((m = optRe.exec(s)) !== null) {
    const cls = m[1] || '';
    evopts.push({
      kind: 'evopt',
      k: parseInt(m[2], 10),
      dataset: { k: m[2] },
      disabled: /\boff\b/.test(cls),
      primary: /\bprimary\b/.test(cls),
      text: stripTags(m[3]),
      onclick: null,
    });
  }

  const buttons = [];
  const btnRe = /<button([^>]*)>([\s\S]*?)<\/button>/g;
  while ((m = btnRe.exec(s)) !== null) {
    const attrs = m[1] || '';
    const idM = attrs.match(/\bid="([^"]+)"/);
    const doM = attrs.match(/\bdata-do="([^"]+)"/);
    const dis = /\bdisabled\b/.test(attrs);
    buttons.push({
      kind: 'button',
      id: idM ? idM[1] : null,
      dataset: doM ? { do: doM[1] } : {},
      disabled: dis,
      text: stripTags(m[2]),
      onclick: null,
    });
  }

  return { title, evopts, buttons, raw: s };
}

function createDeepEl() {
  const fn = function () { return createDeepEl(); };
  const target = Object.assign(fn, {});
  const cache = {};
  return new Proxy(target, {
    get(o, k) {
      if (Object.prototype.hasOwnProperty.call(o, k)) return o[k];
      if (k === Symbol.toPrimitive) return () => '';
      if (k === 'toString') return () => '';
      if (k === 'length') return 0;
      if (k === 'valueOf') return () => 0;
      if (k === 'then') return undefined;
      if (k === 'querySelectorAll') return () => [];
      if (k === 'querySelector') return () => createDeepEl();
      if (k === Symbol.iterator) return function* () {};
      if (typeof k === 'string') {
        if (!cache[k]) cache[k] = createDeepEl();
        return cache[k];
      }
      return undefined;
    },
    set(o, k, v) { o[k] = v; return true; },
    apply() { return createDeepEl(); },
    has() { return true; },
  });
}

function createModalEl(onModalState) {
  let state = { open: false, title: '', evopts: [], buttons: [], raw: '' };
  const classes = new Set();
  const sheet = {
    querySelectorAll(sel) {
      if (sel === '.evopt') return state.evopts;
      if (sel === 'button') return state.buttons;
      return [];
    },
    querySelector(sel) {
      if (sel && sel.startsWith('#')) {
        const id = sel.slice(1);
        const found = state.buttons.find(b => b.id === id);
        if (found) return found;
      }
      return createDeepEl();
    },
  };

  const el = {
    style: {},
    dataset: {},
    classList: {
      add(c) { classes.add(c); if (c === 'on') state.open = true; },
      remove(c) { classes.delete(c); if (c === 'on') state.open = false; },
      toggle(c, f) {
        const on = f === undefined ? !classes.has(c) : !!f;
        if (on) classes.add(c); else classes.delete(c);
        if (c === 'on') state.open = on;
      },
      contains(c) { return classes.has(c); },
    },
    get innerHTML() { return state.raw; },
    set innerHTML(val) {
      const s = String(val || '');
      if (!s) {
        state = { open: false, title: '', evopts: [], buttons: [], raw: '' };
      } else {
        const parsed = parseModalHtml(s);
        state = { open: true, ...parsed };
      }
      if (onModalState) onModalState(state);
    },
    querySelector(sel) {
      if (sel === '.sheet') return sheet;
      return sheet.querySelector(sel);
    },
    querySelectorAll(sel) { return sheet.querySelectorAll(sel); },
    addEventListener() {},
    setAttribute() {},
    remove() {},
  };

  return { el, getState: () => state };
}

async function bootVm(scripts) {
  const noop = () => {};
  const rafQ = [];
  const micro = [];
  let perfNow = 1000;
  let perfBump = 0;
  let rng = mulberry32(1);

  let modalState = { open: false, title: '', evopts: [], buttons: [], raw: '' };
  const modalBox = createModalEl(st => { modalState = st; });
  const qc = { '#modal': modalBox.el };

  const sb = {
    document: createDeepEl(),
    console: { log: noop, warn: noop, error: noop },
    setTimeout: f => { micro.push(f); return micro.length; },
    clearTimeout: noop,
    setInterval: () => 0,
    clearInterval: noop,
    requestAnimationFrame: f => { rafQ.push(f); return rafQ.length; },
    cancelAnimationFrame: noop,
    devicePixelRatio: 1,
    atob: s => Buffer.from(s, 'base64').toString('binary'),
    btoa: s => Buffer.from(s, 'binary').toString('base64'),
    DecompressionStream: undefined,
    URLSearchParams,
    performance: { now: () => { perfNow += perfBump; return perfNow; } },
    navigator: { userAgent: 'node-balance-sim' },
    location: { search: '?auto=1', href: 'file:///sim.html', pathname: '/sim.html', hash: '', reload: noop },
    localStorage: { getItem: () => null, setItem: noop, removeItem: noop },
    addEventListener: noop,
    innerWidth: 1200,
    innerHeight: 700,
    fetch: () => Promise.reject(new Error('no fetch in headless VM')),
  };
  sb.document.fonts = { ready: { then: f => { micro.push(() => f()); return { catch: noop }; } } };
  sb.window = sb;
  sb.globalThis = sb;
  sb.self = sb;
  sb.Path2D = class Path2D { moveTo() {} lineTo() {} closePath() {} rect() {} arc() {} };
  sb.document.createElement = () => createDeepEl();
  sb.document.createElementNS = () => createDeepEl();
  sb.document.getElementById = id => (qc['#' + id] || (qc['#' + id] = createDeepEl()));
  sb.document.querySelector = sel => (qc[sel] || (qc[sel] = createDeepEl()));

  const ctx = vm.createContext(sb);
  sb.__simRng = () => rng();
  vm.runInContext('Math.random = function() { return __simRng(); };', ctx);
  vm.runInContext(scripts.join('\n;\n'), ctx, { filename: 'standalone.js', timeout: 60000 });

  for (let i = 0; i < 200 && (!sb.__S || sb.__S.phase !== 'pick'); i++) {
    while (micro.length) { try { micro.shift()(); } catch (_) {} }
    await new Promise(r => setImmediate(r));
  }
  if (!sb.__S || sb.__S.phase !== 'pick') {
    throw new Error('VM failed to boot into pick phase (phase=' + (sb.__S && sb.__S.phase) + ')');
  }

  const cands = sb.__cands();
  const candMeta = {};
  const baseSnaps = {};

  // Build clean t=0 save snapshots for every starting candidate region.
  const seedOwned = [...sb.__S.owned];
  const seedTier = sb.__S.tier;
  const seedDiet = sb.__S.diet;
  const seedEp = sb.__S.ep;

  for (const rid of cands) {
    sb.MESO_API.setDifficultyModifiers(null);
    const S = sb.__S;
    S.t = 0; S.ma = 228; S.fi = 0;
    S.ep = seedEp; S.epAcc = 0; S.spent = 0; S.epRate = 0;
    S.know = 0; S.knowAll = 0; S.knowRate = 0; S.kSpent = 0;
    S.tier = seedTier; S.trim = 0; S.diet = seedDiet;
    S.owned = new Set(seedOwned);
    S.mutGot = new Set(); S.mutN = 0;
    S.regions = []; S.branches = [];
    S.crisis = null; S.crisisMode = null; S._ev = null;
    S._hardKill = null; S._hardFor = null; S._evWin = {};
    S.deflected = false; S.prevented = false; S.ascended = false; S.endangered = false;
    S.gone = {}; S.extinctions = [];
    S.civSeen = new Set(); S.civNext = {};
    S.doom = { phase: 'idle', pick: null };
    S.dbg = false; S.bot = 0; S.paused = false; S.pauseBy = null;
    sb.__bump();
    sb.__envreset();
    sb.__start(rid);
    while (micro.length) { try { micro.shift()(); } catch (_) {} }
    const mvp0 = sb.__mvp(rid);
    const fit0 = sb.__fit(rid);
    candMeta[rid] = {
      rid,
      biome: fit0 ? fit0.bio : 'unknown',
      area: mvp0 ? mvp0.area : 0,
      initN: mvp0 ? mvp0.tN : 0,
      initLine: mvp0 ? mvp0.line : 0,
      initRatio: mvp0 ? mvp0.ratio : 0,
    };
    const snap = sb.__save.pack();
    delete snap.evq;
    baseSnaps[rid] = JSON.stringify(snap);
  }

  // Set evoOpen=true once via #evoBtn so frameStep skips expensive headless HUD/canvas rendering
  // without altering simulation math or polluting RNG with draw() calls.
  let evoSkipEnabled = false;
  function enableHudSkip() {
    if (evoSkipEnabled) return;
    const btn = sb.document.querySelector('#evoBtn');
    if (btn && typeof btn.onclick === 'function') {
      try {
        btn.onclick();
        sb.__S.paused = false;
        sb.__S.pauseBy = null;
        evoSkipEnabled = true;
      } catch (_) {}
    }
  }

  function flushMicro() {
    let guard = 0;
    while (micro.length && guard++ < 500) {
      try { micro.shift()(); } catch (_) {}
    }
  }

  function stepViaFrame(dtSec) {
    // frameStep uses simAcc += dtReal * S.speed * SPEED_X2 (SPEED_X2 = 2), capped at 0.5s.
    // With perfBump = 15ms, stepMs converges > 10ms -> canDo = 1 -> single advance(dtSec).
    perfBump = 15;
    sb.__S.speed = 1;
    const cb = rafQ[rafQ.length - 1];
    rafQ.length = 0;
    if (!cb) {
      // Fallback to exact __step if rAF queue emptied.
      perfBump = 0;
      sb.__step(dtSec);
      flushMicro();
      return;
    }
    perfNow += (dtSec / 2) * 1000;
    cb(perfNow);
    flushMicro();
  }

  function stepExact(dtSec) {
    perfBump = 0;
    sb.__step(dtSec);
    flushMicro();
  }

  return {
    sb,
    cands,
    candMeta,
    baseSnaps,
    getModal: () => modalState,
    setSeed: s => { rng = mulberry32(s); },
    enableHudSkip,
    flushMicro,
    stepViaFrame,
    stepExact,
    resetToRun(rid, diffMods, seed) {
      rng = mulberry32(seed);
      sb.MESO_API.setDifficultyModifiers(diffMods);
      modalBox.el.innerHTML = '';
      modalBox.el.classList.remove('on');
      sb.__save.apply(JSON.parse(baseSnaps[rid]));
      const S = sb.__S;
      S.dbg = false;
      S.bot = 0;
      S._bt = 0;
      S.epRate = 0;
      S.knowRate = 0;
      S._ev = null;
      S.paused = false;
      S.pauseBy = null;
      S.speed = 1;
      flushMicro();
      enableHudSkip();
      S.paused = false;
      S.pauseBy = null;
    },
  };
}

function classifyEnding(fin, S) {
  if (fin.ascended || S.ascended) return 'ascended';
  if (fin.prevented || S.prevented) return 'prevented';
  if (fin.deflected || S.deflected) return 'deflected';
  if (fin.civ) return 'civ_spark';
  if (fin.win) return 'kpg_survivor';
  if (S.crisis && S.crisis.id) return 'extinct_' + S.crisis.id;
  return 'extinct_noncrisis';
}

function runSingleSimulation(env, job, stepMode) {
  const { sb } = env;
  const policy = PLAYSTYLES[job.playstyle];
  const diff = DIFFICULTIES[job.difficulty];

  env.resetToRun(job.startRegion, diff.mods, job.seed);
  const S = sb.__S;
  const bus = sb.MESO_BUS;

  // Telemetry state for this run.
  const eraSnapshots = {};
  const eraTargets = ERA_MARKS.slice();
  const crisisRecords = {};
  let activeCrisisRec = null;
  let endangeredTriggers = 0;
  let branchesCreated = 0;
  let possessCount = 0;
  let firstExtinctionMa = null;
  let firstExtinctionCause = null;
  let firstExtinctionCrisis = null;
  let maxRegions = S.regions.length;
  let maxFracHeld = 0;
  let maxAreaHeld = 0;
  let peakTotalN = S.regions.reduce((a, r) => a + r.N, 0);
  let minMvpLiveRatio = Infinity;
  let nodesBought = 0;
  let expansionsDone = 0;
  let cultureMa = null;
  let settlementMa = null;
  let astronomyMa = null;
  let computerMa = null;
  let doomSeen = false;
  let doomAvailable = [];
  let doomPicked = null;
  let knowAtKpg = 0;
  let finishPayload = null;
  let goneSeen = new Set();
  const everOwned = new Set(S.owned);
  let hasPoweredFlight = false;
  const regionDeaths = { densityCrisis: 0, densityNonCrisis: 0, wipe: 0, kpg: 0, total: 0 };

  function recordNewRegionDeaths() {
    const g = S.gone || {};
    for (const rid of Object.keys(g)) {
      if (goneSeen.has(rid)) continue;
      goneSeen.add(rid);
      const why = g[rid] && g[rid].why;
      regionDeaths.total++;
      if (why === 'density') {
        if (S.crisis) regionDeaths.densityCrisis++;
        else regionDeaths.densityNonCrisis++;
      } else if (why === 'kpg') {
        regionDeaths.kpg++;
      } else {
        regionDeaths.wipe++;
      }
    }
  }

  function snapshotEra(mark) {
    const st = sb.MESO_API.getState();
    const earnedEp = Math.floor(st.ep + st.spent);
    eraSnapshots[String(mark)] = {
      ma: +st.ma.toFixed(2),
      ep: Math.floor(st.ep),
      spent: Math.floor(st.spent),
      earnedEp,
      epRate: +st.epRate.toFixed(4),
      regions: st.regions.length,
      fracHeld: +(st.fracHeld * 100).toFixed(2),
      owned: st.owned.length,
      tier: st.tier,
      mass: st.mass,
      diet: st.diet,
      totalN: Math.round(st.totalN),
      know: Math.floor(st.know),
      knowAll: Math.floor(st.knowAll),
      civEra: st.civEra,
    };
  }

  const unsubs = [];
  unsubs.push(bus.on('crisis:start', p => {
    const st = sb.MESO_API.getState();
    if (p.id === 'kpg') knowAtKpg = Math.floor(st.know);
    activeCrisisRec = {
      id: p.id,
      entered: true,
      startMa: +st.ma.toFixed(2),
      startN: Math.round(st.totalN),
      startRegions: st.regions.length,
      startMass: st.mass,
      startDiet: st.diet,
      startTier: st.tier,
      mode: null,
      resolved: false,
      diedInCrisis: false,
      endN: 0,
      endRegions: 0,
      retention: 0,
      deflected: false,
      prevented: false,
      bonusEp: 0,
      densityLostRegions: 0,
      wipeLostRegions: 0,
      _densityStart: regionDeaths.densityCrisis,
      _wipeStart: regionDeaths.wipe + regionDeaths.kpg,
    };
    crisisRecords[p.id] = activeCrisisRec;
  }));

  unsubs.push(bus.on('crisis:resolve', p => {
    recordNewRegionDeaths();
    const st = sb.MESO_API.getState();
    const rec = crisisRecords[p.id] || activeCrisisRec;
    if (rec) {
      rec.resolved = true;
      rec.mode = p.mode || rec.mode;
      rec.deflected = !!p.deflected;
      rec.prevented = !!p.prevented;
      rec.bonusEp = p.bonus || 0;
      rec.endN = Math.round(st.totalN);
      rec.endRegions = st.regions.length;
      rec.retention = rec.startN > 0 ? +(rec.endN / rec.startN).toFixed(4) : 0;
      rec.densityLostRegions = regionDeaths.densityCrisis - rec._densityStart;
      rec.wipeLostRegions = (regionDeaths.wipe + regionDeaths.kpg) - rec._wipeStart;
    }
    activeCrisisRec = null;
  }));

  unsubs.push(bus.on('node:buy', p => {
    nodesBought++;
    everOwned.add(p.id);
    if (p.id === '动力飞行') hasPoweredFlight = true;
    if (p.id === '文化累积' && cultureMa === null) cultureMa = +p.ma.toFixed(1);
    if (p.id === '定居' && settlementMa === null) settlementMa = +p.ma.toFixed(1);
    if (p.id === '天象观测' && astronomyMa === null) astronomyMa = +p.ma.toFixed(1);
    if (p.id === '计算体' && computerMa === null) computerMa = +p.ma.toFixed(1);
  }));

  unsubs.push(bus.on('region:expand', () => {
    expansionsDone++;
  }));

  unsubs.push(bus.on('game:finish', p => {
    recordNewRegionDeaths();
    finishPayload = p;
    if (!p.win && activeCrisisRec && !activeCrisisRec.resolved) {
      activeCrisisRec.diedInCrisis = true;
      activeCrisisRec.endN = 0;
      activeCrisisRec.endRegions = 0;
      activeCrisisRec.retention = 0;
      activeCrisisRec.densityLostRegions = regionDeaths.densityCrisis - activeCrisisRec._densityStart;
      activeCrisisRec.wipeLostRegions = (regionDeaths.wipe + regionDeaths.kpg) - activeCrisisRec._wipeStart;
    }
    if (!p.win && firstExtinctionMa === null) {
      firstExtinctionMa = +p.ma.toFixed(2);
      firstExtinctionCause = p.why || 'unknown';
      firstExtinctionCrisis = S.crisis ? S.crisis.id : null;
    }
  }));

  function handleModals() {
    let guard = 0;
    while (guard++ < 10) {
      if (S.phase !== 'play') break;
      const m = env.getModal();
      if (!m || !m.open) {
        if (S.paused && S.phase === 'play') { S.paused = false; S.pauseBy = null; }
        break;
      }

      const title = m.title || '';

      // 1) K-Pg Pre-Doom Civilization Choice
      if (title === '末日将临') {
        doomSeen = true;
        knowAtKpg = Math.floor(S.know);
        const pickKeys = ['a', 'b', 'c', 'd'];
        doomAvailable = m.evopts
          .filter(o => !o.disabled && typeof o.onclick === 'function')
          .map(o => pickKeys[o.k] || String(o.k));
        // Priority: c (飞升 150K) -> a (深空拦截 135K) -> b (行星防御 55K) -> d (do nothing)
        const order = [2, 0, 1, 3];
        let chosen = null;
        for (const k of order) {
          const opt = m.evopts.find(o => o.k === k && !o.disabled && typeof o.onclick === 'function');
          if (opt) { chosen = opt; break; }
        }
        if (chosen) {
          doomPicked = pickKeys[chosen.k] || 'd';
          chosen.onclick();
          continue;
        }
      }

      // 2) Doom Echo confirmation
      if (title === '回音') {
        const opt = m.evopts.find(o => typeof o.onclick === 'function');
        if (opt) { opt.onclick(); continue; }
      }

      // 3) Endangered Warning
      if (title === '你的物种濒临灭绝') {
        endangeredTriggers++;
        const wantIdx = policy.useEndangerRescue ? 0 : (m.evopts.length > 1 ? 1 : 0);
        const opt = m.evopts.find(o => o.k === wantIdx && typeof o.onclick === 'function')
          || m.evopts.find(o => typeof o.onclick === 'function');
        if (opt) { opt.onclick(); continue; }
      }

      // 4) Branch Divergence
      if (title === '支系分化') {
        const wantIdx = policy.acceptDiverge ? 0 : 1;
        const opt = m.evopts.find(o => o.k === wantIdx && typeof o.onclick === 'function');
        if (opt) {
          if (wantIdx === 0) branchesCreated++;
          opt.onclick();
          continue;
        }
      }

      // 5) Main Extinction -> Possess Branch
      if (title === '你的主线物种灭绝了') {
        if (firstExtinctionMa === null) {
          firstExtinctionMa = +S.ma.toFixed(2);
          firstExtinctionCause = 'branch_possess_triggered';
          firstExtinctionCrisis = S.crisis ? S.crisis.id : null;
        }
        if (policy.acceptDiverge && m.evopts.length > 0 && typeof m.evopts[0].onclick === 'function') {
          possessCount++;
          m.evopts[0].onclick();
          continue;
        }
        const dieBtn = m.buttons.find(b => b.id === 'mDie' && typeof b.onclick === 'function');
        if (dieBtn) { dieBtn.onclick(); continue; }
      }

      // 6) Crisis Decision Card
      if (S.crisis && S.pauseBy === 'crisis') {
        let wantIdx = 2; // hold
        if (policy.crisisStrategy === 'smart') {
          const refugeOpt = m.evopts.find(o => o.k === 0 && !o.disabled && typeof o.onclick === 'function');
          const shedOpt = m.evopts.find(o => o.k === 1 && !o.disabled && typeof o.onclick === 'function');
          if (refugeOpt) wantIdx = 0;
          else if (shedOpt && S.regions.length >= 3 && (S.crisis.id === 'ete' || S.crisis.id === 'kpg' || S.crisis.id === 'oae2')) wantIdx = 1;
          else wantIdx = 2;
        }
        const opt = m.evopts.find(o => o.k === wantIdx && !o.disabled && typeof o.onclick === 'function')
          || m.evopts.find(o => !o.disabled && typeof o.onclick === 'function');
        if (opt) {
          if (activeCrisisRec) activeCrisisRec.mode = ['refuge', 'shed', 'hold'][opt.k] || 'hold';
          opt.onclick();
          continue;
        }
      }

      // 7) Tier confirmation modal
      if (title.startsWith('跨到「')) {
        const yesBtn = m.buttons.find(b => b.dataset && b.dataset.do === '1' && typeof b.onclick === 'function');
        if (yesBtn) { yesBtn.onclick(); continue; }
      }

      // 8) Any single-option narrative / civ card
      if (m.evopts.length > 0) {
        const opt = m.evopts.find(o => !o.disabled && typeof o.onclick === 'function');
        if (opt) { opt.onclick(); continue; }
      }
      if (m.buttons.length > 0) {
        const btn = m.buttons.find(b => !b.disabled && typeof b.onclick === 'function');
        if (btn) { btn.onclick(); continue; }
      }

      // Safety unstick
      S.paused = false; S.pauseBy = null;
      break;
    }
  }

  function isSafeTierStep(targetTier) {
    if (!S.regions.length) return false;
    let viable = 0;
    for (const r of S.regions) {
      const c = sb.__cell(r.id, S.diet, targetTier);
      if (c && c.N > 0) viable++;
    }
    return viable >= Math.ceil(S.regions.length * 0.5);
  }

  function tryLegalBuy(id) {
    if (everOwned.has(id)) return false;
    const info = sb.__node(id);
    if (!info || info.owned || !info.can || !info.can.ok) return false;

    // Gate mass-tier steps monotonically toward policy.targetTier, plus timing & niche safety.
    if (info.tierOf !== null && info.tierOf !== S.tier) {
      if (policy.targetTier != null) {
        const curDist = Math.abs(S.tier - policy.targetTier);
        const nextDist = Math.abs(info.tierOf - policy.targetTier);
        if (nextDist >= curDist) return false;
      }
      const gate = policy.tierGates && policy.tierGates[id];
      if (gate) {
        if (gate.minRegions && S.regions.length < gate.minRegions) return false;
        if (gate.maxMa && S.ma > gate.maxMa) return false;
      }
      if (!isSafeTierStep(info.tierOf)) return false;
    }

    const prevCount = S.owned.size;
    const prevTier = S.tier;
    S.ep -= 200;
    sb.__buy(id);
    handleModals();
    return S.owned.size !== prevCount || S.tier !== prevTier;
  }

  function tryLegalExpand() {
    if (S.crisis) return false;
    if (S.regions.length >= policy.maxRegions) return false;
    const reach = S.reachable || [];
    if (!reach.length) return false;

    let best = null;
    for (const rid of reach) {
      const area = sb.__area(rid);
      if (!(area > 0)) continue;
      const mvp = sb.__mvp(rid);
      if (!mvp || !mvp.viable || mvp.ratio < 1.25) continue;
      const cost = sb.__cost(rid);
      if (!(cost > 0) || S.ep < cost) continue;
      const score = (area / cost) * Math.min(2.5, Math.sqrt(mvp.ratio));
      if (!best || score > best.score) best = { rid, cost, score };
    }
    if (!best) return false;

    const beforeLen = S.regions.length;
    const epBefore = S.ep;
    const spentBefore = S.spent;
    sb.__expand(best.rid);
    if (S.regions.length > beforeLen) {
      S.ep = epBefore - best.cost + 3;
      S.spent = spentBefore + best.cost;
      return true;
    }
    S.ep = epBefore;
    return false;
  }

  function runPolicyDecision() {
    if (policy.id === 'passive' || S.phase !== 'play') return;

    // 1) Spend Knowledge on civ tech immediately when available (never competes with EP).
    if (policy.knowledgeWishlist && S.know > 0) {
      for (const kid of policy.knowledgeWishlist) {
        if (tryLegalBuy(kid)) break;
      }
    }

    // 2) Early expansion wave before filling non-essential traits.
    const wantExpandNow = !S.crisis && S.regions.length < (policy.expandFirstUntil || 4);
    if (wantExpandNow && tryLegalExpand()) return;

    // 3) Buy highest-priority affordable node from wishlist (keep expansion reserve while small).
    const reserve = (!S.crisis && S.regions.length < Math.min(policy.maxRegions, 8))
      ? (policy.expandReserve || 10) : 0;

    for (const nid of policy.wishlist) {
      if (everOwned.has(nid)) continue;
      const info = sb.__node(nid);
      if (!info || info.owned || !info.can || !info.can.ok) continue;
      const price = info.can.price || 0;
      const isCriticalSurvival = nid === '洞穴栖息' || nid === '绒羽' || nid === '气囊扩张' || nid === '半水生' || nid === '叶状齿';
      if (!S.crisis && !isCriticalSurvival && S.regions.length < policy.maxRegions && (S.ep - price) < reserve) {
        continue;
      }
      if (tryLegalBuy(nid)) return;
    }

    // 4) Otherwise expand further up to maxRegions.
    tryLegalExpand();
  }

  // Initial exact __step settle (0.5s) to guarantee engine warmup, then main simulation loop.
  env.stepExact(0.5);
  handleModals();

  let decisionAcc = 0;
  let guardTicks = 0;
  const MAX_TICKS = 120000;

  while (S.phase === 'play' && guardTicks++ < MAX_TICKS) {
    handleModals();
    if (S.phase !== 'play') break;

    const inCrisis = !!S.crisis;
    let dt;
    if (stepMode === 'exact') {
      dt = 1.0;
      env.stepExact(dt);
    } else if (stepMode === 'fast') {
      dt = 0.5;
      env.stepViaFrame(dt);
    } else {
      // hybrid (default): 0.5s outside crisis, 0.1s inside crisis (matches game ?ff= resolution)
      dt = inCrisis ? 0.1 : 0.5;
      env.stepViaFrame(dt);
    }

    handleModals();
    recordNewRegionDeaths();

    // Era milestone snapshots
    while (eraTargets.length && S.ma <= eraTargets[0]) {
      snapshotEra(eraTargets.shift());
    }

    // Live peak & MVP tracking (sample every ~4s or during crisis)
    decisionAcc += dt;
    if (decisionAcc >= 4.0) {
      decisionAcc = 0;
      if (S.regions.length > maxRegions) maxRegions = S.regions.length;
      const fh = sb.__f();
      if (fh > maxFracHeld) maxFracHeld = fh;
      const ah = sb.__area ? S.regions.reduce((a, r) => a + sb.__area(r.id), 0) : 0;
      if (ah > maxAreaHeld) maxAreaHeld = ah;
      const tot = S.regions.reduce((a, r) => a + r.N, 0);
      if (tot > peakTotalN) peakTotalN = tot;
      for (const r of S.regions) {
        const mv = sb.__mvp(r.id);
        if (mv && mv.live > 0 && mv.live < minMvpLiveRatio) minMvpLiveRatio = mv.live;
      }
      runPolicyDecision();
      handleModals();
    }
  }

  // Final snapshot if ended before 66.0 Ma or right at 66.0 Ma.
  recordNewRegionDeaths();
  if (!eraSnapshots['66'] && S.ma <= 66.05) snapshotEra(66.0);

  for (const off of unsubs) off();

  const finalState = sb.MESO_API.getState();
  const fin = finishPayload || {
    win: finalState.ma <= 66.05 && finalState.regions.length > 0,
    why: finalState.regions.length ? '' : 'extinct',
    title: '',
    stars: 0,
    civ: false,
    deflected: finalState.deflected,
    prevented: finalState.prevented,
    ascended: finalState.ascended,
  };

  // Strip private underscore helpers from crisis records.
  const cleanCrises = {};
  for (const cid of CRISIS_IDS) {
    const rec = crisisRecords[cid];
    if (rec) {
      const { _densityStart, _wipeStart, ...rest } = rec;
      cleanCrises[cid] = rest;
    }
  }

  const earnedEpFinal = Math.floor(finalState.ep + finalState.spent);

  return {
    playstyle: job.playstyle,
    difficulty: job.difficulty,
    startRegion: job.startRegion,
    seed: job.seed,
    win: !!fin.win,
    survivedNoPossess: !!fin.win && possessCount === 0,
    ending: classifyEnding(fin, S),
    endingTitle: fin.title || '',
    extinctionMa: fin.win ? null : +finalState.ma.toFixed(2),
    extinctionCause: fin.win ? null : (fin.why || firstExtinctionCause || 'unknown'),
    firstExtinctionMa,
    firstExtinctionCause,
    firstExtinctionCrisis,
    finalMa: +finalState.ma.toFixed(2),
    finalT: Math.round(finalState.t),
    stars: fin.stars || 0,
    finalEp: Math.floor(finalState.ep),
    spentEp: Math.floor(finalState.spent),
    earnedEp: earnedEpFinal,
    finalRegions: finalState.regions.length,
    maxRegions,
    maxFracHeld: +(maxFracHeld * 100).toFixed(2),
    maxAreaHeld: +maxAreaHeld.toFixed(2),
    peakTotalN: Math.round(peakTotalN),
    finalOwned: finalState.owned.length,
    nodesBought,
    expansionsDone,
    finalTier: finalState.tier,
    finalTierId: finalState.tierId,
    finalMass: finalState.mass,
    finalDiet: finalState.diet,
    hasPoweredFlight,
    family: finalState.family || '',
    extinctionsSurvived: finalState.extinctions.slice(),
    crises: cleanCrises,
    eraSnapshots,
    mvp: {
      regionDeaths,
      endangeredTriggers,
      minMvpLiveRatio: isFinite(minMvpLiveRatio) ? +minMvpLiveRatio.toFixed(3) : null,
      hitGlobalMvp500: !fin.win && String(fin.why || '').includes('500'),
    },
    branches: {
      created: branchesCreated,
      possessCount,
    },
    civ: {
      civEra: finalState.civEra,
      reachedCulture: cultureMa !== null,
      cultureMa,
      reachedSettlement: settlementMa !== null,
      settlementMa,
      reachedAstronomy: astronomyMa !== null,
      astronomyMa,
      reachedComputer: computerMa !== null,
      computerMa,
      knowFinal: Math.floor(finalState.know),
      knowAll: Math.floor(finalState.knowAll),
      knowAtKpg,
      civEnding: !!fin.civ,
      doomSeen,
      doomAvailable,
      doomPicked,
      deflected: !!fin.deflected,
      prevented: !!fin.prevented,
      ascended: !!fin.ascended,
    },
  };
}

// Static 34-frame x 11-tier x 5-diet MVP Density Audit under the current (new) diet system.
function runStaticMvpAudit(env) {
  const { sb } = env;
  const startRid = env.cands[0];
  env.resetToRun(startRid, DIFFICULTIES.standard.mods, 99999);
  const S = sb.__S;

  const dietProfiles = [
    { id: 'carn', nodes: ['僵直尾', '三趾承重', '锯齿齿', '上颌窗'] },
    { id: 'herb', nodes: ['僵直尾', '三趾承重', '叶状齿', '上颌窗'] },
    { id: 'omni', nodes: ['僵直尾', '三趾承重', '细尖弯齿', '上颌窗', '颌力强化', '食性拓宽'] },
    { id: 'pisc', nodes: ['僵直尾', '三趾承重', '圆锥齿', '上颌窗', '半水生'] },
    { id: 'insect', nodes: ['僵直尾', '三趾承重', '锯齿齿', '上颌窗', '食虫专精'] },
  ];

  // Sample 12 evenly spaced geological frames from 228 Ma to 66 Ma (fast & representative).
  const frameMas = [228, 214, 200, 184, 170, 155, 145, 130, 115, 100, 84, 66.5];

  const tierStats = {};
  const dietStats = {};

  function quantile(sorted, q) {
    if (!sorted.length) return 0;
    const idx = Math.min(sorted.length - 1, Math.max(0, Math.floor((sorted.length - 1) * q)));
    return sorted[idx];
  }

  for (const dp of dietProfiles) {
    dietStats[dp.id] = { cells: 0, viable: 0, underLine: 0, ratios: [], densities: [] };
  }
  for (let t = 0; t < TIER_IDS.length; t++) {
    tierStats[t] = {
      tier: t,
      tierId: TIER_IDS[t],
      refDensCurrent: REF_DENS_CURRENT[t],
      carnDensities: [],
      allDietDensities: [],
      carnRatios: [],
      allRatios: [],
      carnCells: 0,
      carnUnderLine: 0,
      allCells: 0,
      allUnderLine: 0,
    };
  }

  for (const ma of frameMas) {
    sb.__envreset();
    sb.__jump(ma);
    const rids = sb.__rids();

    for (const dp of dietProfiles) {
      for (let t = 0; t < TIER_IDS.length; t++) {
        // Insectivore specialization node has maxMass=25 kg (tiers 0..4 only)
        if (dp.id === 'insect' && t > 4) continue;
        S.tier = t;
        S.owned = new Set(dp.nodes.concat([TIER_IDS[t]]));
        sb.__bump();
        sb.__diet();

        for (const rid of rids) {
          const area = sb.__area(rid);
          if (!(area > 0)) continue;
          const mv = sb.__mvp(rid);
          if (!mv || !mv.line) continue;

          dietStats[dp.id].cells++;
          tierStats[t].allCells++;
          if (dp.id === 'carn') tierStats[t].carnCells++;

          if (mv.viable && mv.tN > 0) {
            dietStats[dp.id].viable++;
            const dens = mv.tN / Math.max(area, 0.2);
            const ratio = mv.tN / mv.line;
            dietStats[dp.id].ratios.push(ratio);
            dietStats[dp.id].densities.push(dens);
            tierStats[t].allDietDensities.push(dens);
            tierStats[t].allRatios.push(ratio);
            if (dp.id === 'carn') {
              tierStats[t].carnDensities.push(dens);
              tierStats[t].carnRatios.push(ratio);
            }
            if (ratio < 1.0) {
              dietStats[dp.id].underLine++;
              tierStats[t].allUnderLine++;
              if (dp.id === 'carn') tierStats[t].carnUnderLine++;
            }
          } else {
            dietStats[dp.id].underLine++;
            tierStats[t].allUnderLine++;
            if (dp.id === 'carn') tierStats[t].carnUnderLine++;
          }
        }
      }
    }
  }

  const byTier = [];
  for (let t = 0; t < TIER_IDS.length; t++) {
    const ts = tierStats[t];
    ts.carnDensities.sort((a, b) => a - b);
    ts.allDietDensities.sort((a, b) => a - b);
    ts.carnRatios.sort((a, b) => a - b);
    ts.allRatios.sort((a, b) => a - b);
    const carnMed = quantile(ts.carnDensities, 0.5);
    const allMed = quantile(ts.allDietDensities, 0.5);
    byTier.push({
      tier: t,
      tierId: ts.tierId,
      refDensCurrent: ts.refDensCurrent,
      carnMedianDens: Math.round(carnMed),
      allDietMedianDens: Math.round(allMed),
      driftRatioCarn: ts.refDensCurrent > 0 ? +(carnMed / ts.refDensCurrent).toFixed(3) : null,
      driftRatioAll: ts.refDensCurrent > 0 ? +(allMed / ts.refDensCurrent).toFixed(3) : null,
      carnRatioP10: +quantile(ts.carnRatios, 0.1).toFixed(2),
      carnRatioP50: +quantile(ts.carnRatios, 0.5).toFixed(2),
      carnRatioP90: +quantile(ts.carnRatios, 0.9).toFixed(2),
      allRatioP10: +quantile(ts.allRatios, 0.1).toFixed(2),
      allRatioP50: +quantile(ts.allRatios, 0.5).toFixed(2),
      allRatioP90: +quantile(ts.allRatios, 0.9).toFixed(2),
      carnUnderLinePct: ts.carnCells > 0 ? +(100 * ts.carnUnderLine / ts.carnCells).toFixed(1) : 0,
      allUnderLinePct: ts.allCells > 0 ? +(100 * ts.allUnderLine / ts.allCells).toFixed(1) : 0,
    });
  }

  const byDiet = {};
  for (const dp of dietProfiles) {
    const ds = dietStats[dp.id];
    ds.ratios.sort((a, b) => a - b);
    byDiet[dp.id] = {
      cells: ds.cells,
      viablePct: ds.cells > 0 ? +(100 * ds.viable / ds.cells).toFixed(1) : 0,
      underLinePct: ds.cells > 0 ? +(100 * ds.underLine / ds.cells).toFixed(1) : 0,
      ratioP10: +quantile(ds.ratios, 0.1).toFixed(2),
      ratioP50: +quantile(ds.ratios, 0.5).toFixed(2),
      ratioP90: +quantile(ds.ratios, 0.9).toFixed(2),
    };
  }

  return { sampledFrames: frameMas, byTier, byDiet };
}

// Worker thread entry point
if (!isMainThread) {
  (async () => {
    const { scripts, jobs, stepMode, doStaticAudit, doExactCrossCheck } = workerData;
    const env = await bootVm(scripts);
    const results = [];
    for (const job of jobs) {
      results.push(runSingleSimulation(env, job, stepMode));
    }
    let staticMvpAudit = null;
    if (doStaticAudit) {
      staticMvpAudit = runStaticMvpAudit(env);
    }
    let exactCrossCheck = null;
    if (doExactCrossCheck) {
      const checkJob = { playstyle: 'passive', difficulty: 'standard', startRegion: env.cands[0], seed: 20260001 };
      const tA = Date.now();
      const hybridRes = runSingleSimulation(env, checkJob, 'hybrid');
      const hybridMs = Date.now() - tA;
      const tB = Date.now();
      const exactRes = runSingleSimulation(env, checkJob, 'exact');
      const exactMs = Date.now() - tB;
      exactCrossCheck = {
        seed: checkJob.seed,
        startRegion: checkJob.startRegion,
        hybrid: { finalMa: hybridRes.finalMa, earnedEp: hybridRes.earnedEp, ending: hybridRes.ending, ms: hybridMs },
        exact: { finalMa: exactRes.finalMa, earnedEp: exactRes.earnedEp, ending: exactRes.ending, ms: exactMs },
        deltaMa: +Math.abs(hybridRes.finalMa - exactRes.finalMa).toFixed(3),
        deltaEp: Math.abs(hybridRes.earnedEp - exactRes.earnedEp),
      };
    }
    parentPort.postMessage({
      results,
      cands: env.cands,
      candMeta: env.candMeta,
      staticMvpAudit,
      exactCrossCheck,
    });
  })().catch(err => {
    console.error('[worker error]', err);
    process.exit(1);
  });
} else {
  // Main thread entry point
  function parseArgs(argv) {
    const opts = {
      out: DEFAULT_OUT,
      stdout: false,
      quick: false,
      workers: Math.min(10, Math.max(1, os.cpus().length - 2)),
      stepMode: 'hybrid',
      seed: 20261226,
      seedsPerCombo: 3,
      skipMvpAudit: false,
    };
    for (let i = 0; i < argv.length; i++) {
      const a = argv[i];
      if (a === '--stdout') opts.stdout = true;
      else if (a === '--quick') { opts.quick = true; opts.seedsPerCombo = 1; }
      else if (a === '--no-mvp-audit') opts.skipMvpAudit = true;
      else if (a === '--out' && argv[i + 1]) opts.out = path.resolve(argv[++i]);
      else if (a === '--workers' && argv[i + 1]) opts.workers = Math.max(1, parseInt(argv[++i], 10) || 1);
      else if (a === '--step-mode' && argv[i + 1]) opts.stepMode = argv[++i];
      else if (a === '--seed' && argv[i + 1]) opts.seed = parseInt(argv[++i], 10) || 20261226;
      else if (a === '--seeds' && argv[i + 1]) opts.seedsPerCombo = Math.max(1, parseInt(argv[++i], 10) || 3);
    }
    return opts;
  }

  function ensureStandaloneHtml() {
    if (fs.existsSync(DIST_HTML)) return;
    if (!process.argv.includes('--stdout')) {
      console.log('[sim_balance] dist/中生代01.html missing; building via python tools/build_standalone.py...');
    }
    execFileSync('python', [path.join(REPO_ROOT, 'tools', 'build_standalone.py')], {
      cwd: REPO_ROOT,
      stdio: process.argv.includes('--stdout') ? 'ignore' : 'inherit',
    });
    if (!fs.existsSync(DIST_HTML)) {
      throw new Error('Failed to build ' + DIST_HTML);
    }
  }

  async function main() {
    const t0 = Date.now();
    const opts = parseArgs(process.argv.slice(2));
    ensureStandaloneHtml();

    const html = fs.readFileSync(DIST_HTML, 'utf8');
    const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
    if (!scripts.length) throw new Error('No inline <script> blocks found in ' + DIST_HTML);

    // Quick boot probe in worker 0 to discover exact 228 Ma candidate regions, OR read via light probe
    // Better: launch 1 quick boot to grab exact cands, or simply pass all jobs once cands are known!
    const probeEnv = await bootVm(scripts);
    const allCands = probeEnv.cands.slice();
    const candMeta = probeEnv.candMeta;
    const regionsToUse = opts.quick ? allCands.slice(0, 1) : allCands;

    const playstyleIds = Object.keys(PLAYSTYLES);
    const diffIds = Object.keys(DIFFICULTIES);

    const jobs = [];
    let seedCursor = opts.seed;
    for (const pId of playstyleIds) {
      for (const dId of diffIds) {
        for (const rid of regionsToUse) {
          for (let s = 0; s < opts.seedsPerCombo; s++) {
            jobs.push({
              playstyle: pId,
              difficulty: dId,
              startRegion: rid,
              seed: seedCursor++,
            });
          }
        }
      }
    }

    const workerCount = Math.min(opts.workers, jobs.length);
    const buckets = Array.from({ length: workerCount }, () => []);
    jobs.forEach((j, idx) => buckets[idx % workerCount].push(j));

    if (!opts.stdout) {
      console.log(
        `[sim_balance] Running ${jobs.length} full 228->66 Ma simulations ` +
        `(${playstyleIds.length} playstyles x ${diffIds.length} difficulties x ${regionsToUse.length} regions x ${opts.seedsPerCombo} seeds) ` +
        `on ${workerCount} workers (stepMode=${opts.stepMode})...`
      );
    }

    const workerPromises = buckets.map((bucket, idx) => new Promise((resolve, reject) => {
      const w = new Worker(__filename, {
        workerData: {
          scripts,
          jobs: bucket,
          stepMode: opts.stepMode,
          doStaticAudit: idx === 0 && !opts.skipMvpAudit,
          doExactCrossCheck: idx === 0,
        },
      });
      w.on('message', resolve);
      w.on('error', reject);
      w.on('exit', code => {
        if (code !== 0) reject(new Error('Worker exited with code ' + code));
      });
    }));

    const parts = await Promise.all(workerPromises);
    const runs = [];
    let staticMvpAudit = null;
    let exactCrossCheck = null;
    for (const part of parts) {
      for (const r of part.results) runs.push(r);
      if (part.staticMvpAudit) staticMvpAudit = part.staticMvpAudit;
      if (part.exactCrossCheck) exactCrossCheck = part.exactCrossCheck;
    }

    const elapsedMs = Date.now() - t0;

    // Quick high-level rollup for machine consumption (calibrate.py computes full deep stats).
    const totalWins = runs.filter(r => r.win).length;
    const standardRuns = runs.filter(r => r.difficulty === 'standard');
    const standardWins = standardRuns.filter(r => r.win).length;

    const payload = {
      meta: {
        generatedAt: new Date().toISOString(),
        repoVersion: '0.1.0',
        totalRuns: runs.length,
        elapsedMs,
        workers: workerCount,
        stepMode: opts.stepMode,
        baseSeed: opts.seed,
        seedsPerCombo: opts.seedsPerCombo,
        playstyles: Object.values(PLAYSTYLES).map(p => ({ id: p.id, label: p.label })),
        difficulties: DIFFICULTIES,
        startRegions: regionsToUse,
        startRegionMeta: candMeta,
        exactCrossCheck,
      },
      quickSummary: {
        overallSurvivalPct: +(100 * totalWins / Math.max(1, runs.length)).toFixed(1),
        standardSurvivalPct: +(100 * standardWins / Math.max(1, standardRuns.length)).toFixed(1),
      },
      staticMvpAudit,
      runs,
    };

    if (opts.stdout) {
      process.stdout.write(JSON.stringify(payload, null, 2) + '\n');
    } else {
      fs.writeFileSync(opts.out, JSON.stringify(payload, null, 2), 'utf8');
      console.log(
        `[sim_balance] Completed ${runs.length} runs in ${(elapsedMs / 1000).toFixed(1)}s ` +
        `| overall survival=${payload.quickSummary.overallSurvivalPct}% ` +
        `| standard survival=${payload.quickSummary.standardSurvivalPct}%`
      );
      if (exactCrossCheck) {
        console.log(
          `[sim_balance] Step-fidelity check (${exactCrossCheck.startRegion}): ` +
          `hybrid=${exactCrossCheck.hybrid.finalMa}Ma/${exactCrossCheck.hybrid.earnedEp}EP ` +
          `vs exact(__step)=${exactCrossCheck.exact.finalMa}Ma/${exactCrossCheck.exact.earnedEp}EP ` +
          `(delta=${exactCrossCheck.deltaMa}Ma, ${exactCrossCheck.deltaEp}EP)`
        );
      }
      console.log(`[sim_balance] Wrote ${opts.out}`);
    }
  }

  main().catch(err => {
    console.error('[sim_balance] Fatal error:', err && err.stack ? err.stack : err);
    process.exit(1);
  });
}
