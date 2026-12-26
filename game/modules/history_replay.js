/* Mesozoic Evolution - Endgame History-Diff Report, 228->66 Ma Timelapse Replay & 1-5 Star Rating
 * Exposes window.MESO_HISTORY_REPLAY, registers as 'history-replay' on window.MESO_MODULES,
 * and registers an endgame enhancer via window.MESO_API.registerEndgameEnhancer(...).
 * Headless-safe: all DOM and Canvas operations are guarded for Node VM environments.
 */
(function (root) {
  'use strict';

  var VERSION = '1.2.0';
  var CANVAS_W = 460;
  var CANVAS_H = 210;
  var SPARK_W = 460;
  var SPARK_H = 80;
  var PLAY_INTERVAL_MS = 400; // ~2.5 frames/sec
  var AREA_1 = 0.12;
  var AREA_2 = 0.17;
  var KNOW_GOAL = 90;

  var CLADE_LABELS = {
    thero: '兽脚类',
    ornith: '鸟臀目',
    sauro: '蜥脚类',
    pseudo: '伪鳄类',
    ptero: '翼龙类',
    mammal: '哺乳形类'
  };

  var DIET_LABELS = {
    carn: '肉食',
    herb: '植食',
    omni: '杂食',
    pisc: '鱼食',
    insect: '虫食'
  };

  var CRISIS_LABELS = {
    ete: '三叠纪末大灭绝',
    toae: '托阿尔期缺氧',
    jkle: '侏罗纪末转变',
    oae2: '森诺曼—土伦缺氧',
    kpg: 'K–Pg 撞击'
  };

  var SCENARIO_LABELS = {
    standard: '标准中生代',
    carnian_pluvial: '卡尼期洪积暴雨',
    carnian_flood: '卡尼期洪积暴雨',
    island_dwarfs: '群岛侏儒与巨人',
    angiosperm_revolution: '被子植物革命',
    angiosperm_rev: '被子植物革命',
    snowball_earth: '永冬地球',
    no_impact: '无陨石平行白垩纪'
  };

  var activeController = null;
  var enhancerRegistered = false;
  var busHooksAttached = false;

  // ── Basic Helpers ──────────────────────────────────────────────────────────

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function num(v, fallback) {
    return typeof v === 'number' && isFinite(v) ? v : fallback;
  }

  function escapeHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function tr(key, fallback, vars) {
    var out = null;
    try {
      if (root && root.MESO_I18N && typeof root.MESO_I18N.t === 'function') {
        var r1 = root.MESO_I18N.t(key, vars);
        if (typeof r1 === 'string' && r1 && r1 !== key) out = r1;
      } else if (root && root.MESO_API && typeof root.MESO_API.t === 'function') {
        var r2 = root.MESO_API.t(key, fallback, vars);
        if (typeof r2 === 'string' && r2 && r2 !== key) out = r2;
      }
    } catch (_) {}
    if (out == null) out = fallback;
    if (vars && typeof out === 'string') {
      out = out.replace(/\{([a-zA-Z0-9_]+)\}/g, function (m, k) {
        return Object.prototype.hasOwnProperty.call(vars, k) && vars[k] != null ? String(vars[k]) : m;
      });
    }
    return out;
  }

  function fmtN(n) {
    var v = Math.max(0, num(n, 0));
    if (v >= 1e8) return (v / 1e8).toFixed(2) + ' 亿';
    if (v >= 1e4) return (v / 1e4).toFixed(v >= 1e6 ? 0 : 1) + ' 万';
    return String(Math.round(v));
  }

  function fmtKg(v) {
    var m = Math.max(0.001, num(v, 1));
    if (m >= 1000) {
      return (m / 1000).toFixed(m >= 10000 ? 0 : 1).replace(/\.0$/, '') + ' t';
    }
    if (m >= 1) {
      return (+m.toFixed(m >= 100 ? 0 : 1)) + ' kg';
    }
    return Math.round(m * 1000) + ' g';
  }

  function fmtPct(v) {
    return (100 * clamp(num(v, 0), 0, 1)).toFixed(1) + '%';
  }

  function periodOfMa(ma) {
    var m = num(ma, 228);
    if (m > 201.3) return tr('periods.triassic', '三叠纪');
    if (m > 145.0) return tr('periods.jurassic', '侏罗纪');
    return tr('periods.cretaceous', '白垩纪');
  }

  function extractFamilyName(fam) {
    if (!fam) return '';
    if (typeof fam === 'string') return fam;
    if (typeof fam === 'object' && typeof fam.name === 'string') return fam.name;
    return '';
  }

  function collectOwnedSet(summary, state) {
    var out = new Set();
    function addAll(src) {
      if (!src) return;
      if (typeof src.forEach === 'function') {
        src.forEach(function (v) { if (typeof v === 'string' && v) out.add(v); });
      } else if (Array.isArray(src)) {
        for (var i = 0; i < src.length; i++) {
          if (typeof src[i] === 'string' && src[i]) out.add(src[i]);
        }
      }
    }
    if (summary) addAll(summary.owned);
    if (state) addAll(state.owned);
    return out;
  }

  function ownedMatches(ownedSet, regex) {
    if (!ownedSet || !regex) return false;
    var found = false;
    ownedSet.forEach(function (id) {
      if (!found && regex.test(id)) found = true;
    });
    return found;
  }

  function extractRegionIds(regions) {
    if (!Array.isArray(regions)) return [];
    var out = [];
    for (var i = 0; i < regions.length; i++) {
      var r = regions[i];
      if (typeof r === 'string' && r) out.push(r);
      else if (r && typeof r === 'object' && typeof r.id === 'string' && r.id) out.push(r.id);
    }
    return out;
  }

  function estimateFiFromMa(ma) {
    var m = num(ma, 228);
    var frames = root && root.WORLD && Array.isArray(root.WORLD.frames) ? root.WORLD.frames : null;
    if (frames && frames.length) {
      var bestIdx = 0;
      var bestDist = Infinity;
      for (var i = 0; i < frames.length; i++) {
        var d = Math.abs(num(frames[i].ma, 228) - m);
        if (d < bestDist) { bestDist = d; bestIdx = i; }
      }
      return bestIdx;
    }
    return clamp(Math.round(((228 - m) / (228 - 66)) * 33), 0, 33);
  }

  function normalizeHistory(history, summary, state) {
    var list = Array.isArray(history) ? history : [];
    var byFi = Object.create(null);
    var out = [];
    for (var i = 0; i < list.length; i++) {
      var s = list[i];
      if (!s || typeof s !== 'object') continue;
      var fi = clamp(Math.round(num(s.fi, estimateFiFromMa(s.ma))), 0, 33);
      var snap = {
        fi: fi,
        ma: num(s.ma, 228 - (fi / 33) * 162),
        regs: extractRegionIds(s.regs),
        n: Math.max(0, num(s.n, 0)),
        ep: Math.max(0, num(s.ep, 0)),
        spent: Math.max(0, num(s.spent, 0)),
        tier: num(s.tier, 5),
        mass: Math.max(0.001, num(s.mass, 50)),
        diet: typeof s.diet === 'string' && s.diet ? s.diet : 'carn',
        fam: extractFamilyName(s.fam),
        crisis: typeof s.crisis === 'string' && s.crisis ? s.crisis : null
      };
      if (byFi[fi] !== undefined) {
        var prev = out[byFi[fi]];
        if (!snap.crisis && prev && prev.crisis) snap.crisis = prev.crisis;
        out[byFi[fi]] = snap;
      } else {
        byFi[fi] = out.length;
        out.push(snap);
      }
    }
    out.sort(function (a, b) { return a.fi - b.fi; });
    if (!out.length) {
      var sum = summary || {};
      var st = state || {};
      var ma = num(sum.ma, num(st.ma, 228));
      var fallbackFi = st.fi != null ? clamp(Math.round(num(st.fi, 0)), 0, 33) : estimateFiFromMa(ma);
      out.push({
        fi: fallbackFi,
        ma: ma,
        regs: extractRegionIds(st.regions),
        n: Math.max(0, num(st.totalN, 0)),
        ep: Math.max(0, num(st.ep, 0)),
        spent: Math.max(0, num(sum.spent, num(st.spent, 0))),
        tier: num(st.tier, 5),
        mass: Math.max(0.001, num(st.mass, num(sum.mass, 50))),
        diet: (typeof st.diet === 'string' && st.diet) ? st.diet : (typeof sum.diet === 'string' && sum.diet ? sum.diet : 'carn'),
        fam: extractFamilyName(sum.family) || extractFamilyName(st.family) || CLADE_LABELS[sum.clade || st.clade || 'thero'] || '',
        crisis: (st.crisis && st.crisis.id) || null
      });
    }
    return out;
  }

  // ── Paleogeography Lookup Helpers ──────────────────────────────────────────

  function lookupRegionMeta(fi, rid) {
    if (!rid) return null;
    var frames = root && root.WORLD && Array.isArray(root.WORLD.frames) ? root.WORLD.frames : null;
    if (frames && frames.length) {
      var f = frames[clamp(fi | 0, 0, frames.length - 1)];
      if (f && Array.isArray(f.regions)) {
        for (var i = 0; i < f.regions.length; i++) {
          if (f.regions[i].i === rid) return f.regions[i];
        }
      }
      for (var k = frames.length - 1; k >= 0; k--) {
        var fr = frames[k];
        if (!fr || !Array.isArray(fr.regions)) continue;
        for (var j = 0; j < fr.regions.length; j++) {
          if (fr.regions[j].i === rid) return fr.regions[j];
        }
      }
    }
    // Lightweight fallback mapping when WORLD is absent in isolated unit tests
    if (/^(R05|R23|R25|R42)\b/.test(rid)) return { i: rid, te: '南极', T: 8.5 };
    if (/^(R03|R02-c)\b/.test(rid)) return { i: rid, te: '西伯利亚 中亚', T: 7.5 };
    if (/^R07\b/.test(rid)) return { i: rid, te: '澳大利亚', T: 14.0 };
    if (/^R11\b/.test(rid)) return { i: rid, te: '印度 马达加斯加', T: 22.0 };
    if (/^(R01|R09)\b/.test(rid)) return { i: rid, te: '劳亚西部 北美', T: 20.0 };
    if (/^R10\b/.test(rid)) return { i: rid, te: '劳亚东部 欧洲', T: 19.0 };
    if (/^R04\b/.test(rid)) return { i: rid, te: '冈瓦纳中部 非洲', T: 26.0 };
    if (/^(R12|R60)\b/.test(rid)) return { i: rid, te: '冈瓦纳西部 南美', T: 24.0 };
    if (/^R86\b/.test(rid)) return { i: rid, te: '日本', T: 19.0 };
    return null;
  }

  function classifyContinent(meta) {
    var te = meta && typeof meta.te === 'string' ? meta.te : '';
    if (!te) return null;
    if (te.indexOf('南极') >= 0) return { id: 'antarctica', name: '南极', hemi: 'S', isolated: true, polar: true };
    if (te.indexOf('澳大利亚') >= 0) return { id: 'australia', name: '澳大利亚', hemi: 'S', isolated: true, polar: false };
    if (te.indexOf('印度') >= 0 || te.indexOf('马达加斯加') >= 0) return { id: 'india', name: '印度与马达加斯加', hemi: 'S', isolated: true, polar: false };
    if (te.indexOf('非洲') >= 0) return { id: 'africa', name: '非洲', hemi: 'S', isolated: false, polar: false };
    if (te.indexOf('南美') >= 0) return { id: 'south_america', name: '南美', hemi: 'S', isolated: false, polar: false };
    if (te.indexOf('北美') >= 0) return { id: 'north_america', name: '北美', hemi: 'N', isolated: false, polar: false };
    if (te.indexOf('欧洲') >= 0) return { id: 'europe', name: '欧洲', hemi: 'N', isolated: false, polar: false };
    if (te.indexOf('西伯利亚') >= 0 || te.indexOf('中亚') >= 0) return { id: 'siberia', name: '西伯利亚与中亚', hemi: 'N', isolated: false, polar: false };
    if (te.indexOf('日本') >= 0) return { id: 'east_asia', name: '东亚与日本', hemi: 'N', isolated: true, polar: false };
    if (te.indexOf('华北') >= 0 || te.indexOf('华南') >= 0 || te.indexOf('蒙古') >= 0 || te.indexOf('塔里木') >= 0 || te.indexOf('准噶尔') >= 0 || te.indexOf('印支') >= 0 || te.indexOf('西缅') >= 0) {
      return { id: 'east_asia', name: '东亚', hemi: 'N', isolated: false, polar: false };
    }
    if (te.indexOf('基梅里') >= 0) return { id: 'cimmeria', name: '基梅里板块', hemi: 'N', isolated: false, polar: false };
    return null;
  }

  function analyzeGeoFootprint(snaps, state) {
    var peakRegions = 0;
    var finalRegions = 0;
    var polarPlaces = [];
    var polarSet = Object.create(null);
    var contAll = Object.create(null);
    var contPost = Object.create(null);
    var hemiPostN = false;
    var hemiPostS = false;
    var isolatedPost = [];
    var isoSet = Object.create(null);

    function inspectList(fi, ma, rids) {
      if (!Array.isArray(rids)) return;
      if (rids.length > peakRegions) peakRegions = rids.length;
      for (var i = 0; i < rids.length; i++) {
        var rid = rids[i];
        var meta = lookupRegionMeta(fi, rid);
        if (!meta) continue;
        var c = classifyContinent(meta);
        var isCold = (meta.T != null && meta.T <= 9.8) || (c && c.polar);
        if (isCold && !polarSet[rid]) {
          polarSet[rid] = true;
          polarPlaces.push((c ? c.name : meta.te || rid) + '（' + rid + '）');
        }
        if (c) {
          contAll[c.id] = c.name;
          if (ma <= 170) {
            contPost[c.id] = c.name;
            if (c.hemi === 'N') hemiPostN = true;
            if (c.hemi === 'S') hemiPostS = true;
          }
          if (ma <= 145 && c.isolated && !isoSet[c.name]) {
            isoSet[c.name] = true;
            isolatedPost.push(c.name);
          }
        }
      }
    }

    for (var i = 0; i < snaps.length; i++) {
      inspectList(snaps[i].fi, snaps[i].ma, snaps[i].regs);
    }
    if (snaps.length) {
      finalRegions = snaps[snaps.length - 1].regs.length;
    }
    if (state && Array.isArray(state.regions)) {
      var stRids = extractRegionIds(state.regions);
      if (stRids.length > finalRegions) finalRegions = stRids.length;
      var stFi = state.fi != null ? state.fi : estimateFiFromMa(state.ma);
      inspectList(stFi, num(state.ma, 66), stRids);
    }

    return {
      peakRegions: peakRegions,
      finalRegions: finalRegions,
      polarCount: polarPlaces.length,
      polarPlaces: polarPlaces,
      continentsAll: Object.keys(contAll).map(function (k) { return contAll[k]; }),
      continentsPost: Object.keys(contPost).map(function (k) { return contPost[k]; }),
      bridgedHemispheres: hemiPostN && hemiPostS,
      isolatedPost: isolatedPost
    };
  }

  function normalizeScenarioId(summary, state) {
    var raw = (summary && summary.scenario) || (state && state.scenario) || 'standard';
    var mods = (state && state.runModifiers) || (summary && summary.runModifiers) || {};
    var s = String(raw || 'standard').trim().toLowerCase();
    if (s === 'no_impact' || s === 'no_kpg' || s === 'parallel_cretaceous' || s === 'asteroid_miss' || s.indexOf('无陨石') >= 0) {
      return 'no_impact';
    }
    if (s === 'snowball_earth' || s === 'snowball' || s === 'eternal_winter' || s === 'ice_age' || s.indexOf('永冬') >= 0) {
      return 'snowball_earth';
    }
    if (s === 'carnian_pluvial' || s === 'carnian_flood' || s === 'carnian_deluge' || s === 'pluvial' || s.indexOf('洪积') >= 0) {
      return 'carnian_pluvial';
    }
    if (s === 'island_dwarfs' || s === 'island_dwarf' || s === 'island_world' || s === 'archipelago' || s === 'island_rule' || s.indexOf('群岛') >= 0) {
      return 'island_dwarfs';
    }
    if (s === 'angiosperm_revolution' || s === 'angiosperm_rev' || s === 'angio_rev' || s === 'angiosperm' || s.indexOf('被子植物') >= 0) {
      return 'angiosperm_revolution';
    }
    if (s === 'standard') {
      if (mods.disableKpgImpact || (summary && summary.noKpg)) return 'no_impact';
      if (num(mods.globalTempOffsetC, 0) <= -5) return 'snowball_earth';
      if (num(mods.globalWetOffset, 0) >= 0.2) return 'carnian_pluvial';
      if (num(mods.smallIslandBonusBelowKg, 0) > 0 && num(mods.seaBarrierMul, 1) >= 1.3) return 'island_dwarfs';
      if (num(mods.cretaceousHerbToothReqAfterMa, 0) > 0) return 'angiosperm_revolution';
    }
    return s || 'standard';
  }

  function getActiveCladeCaps(cladeId) {
    try {
      if (root && root.MESO_CLADES && typeof root.MESO_CLADES.get === 'function') {
        var def = root.MESO_CLADES.get(cladeId);
        if (def && def.capabilities) return def.capabilities;
      }
      if (root && root.MESO_API && typeof root.MESO_API.getActiveClade === 'function') {
        var act = root.MESO_API.getActiveClade();
        if (act && act.id === cladeId && act.capabilities) return act.capabilities;
      }
    } catch (_) {}
    return {};
  }

  // ── Paleontological Counterfactual Engine ──────────────────────────────────

  var RULE_CATALOG = [
    { id: 'dino_nonavian_kpg', category: 'clade' },
    { id: 'dino_megafauna_defiance', category: 'clade' },
    { id: 'sauro_island_dwarf_breakthrough', category: 'clade' },
    { id: 'ornith_herb_timeline_shift', category: 'clade' },
    { id: 'pseudo_ete_defiance', category: 'clade' },
    { id: 'pseudo_thalattosuchia_past_130', category: 'clade' },
    { id: 'pseudo_mesozoic_supremacy', category: 'clade' },
    { id: 'ptero_kpg_survival', category: 'clade' },
    { id: 'ptero_terrestrial_megafauna', category: 'clade' },
    { id: 'ptero_avian_resistance', category: 'clade' },
    { id: 'mammal_early_gigantism', category: 'clade' },
    { id: 'mammal_kpg_cenozoic_takeover', category: 'clade' },
    { id: 'mammal_synapsid_milestone', category: 'clade' },
    { id: 'civ_mesozoic_awakening', category: 'civ' },
    { id: 'civ_kpg_intervention', category: 'civ' },
    { id: 'multi_lineage_radiation', category: 'geo' },
    { id: 'polar_colonization', category: 'geo' },
    { id: 'trans_oceanic_dispersal', category: 'geo' },
    { id: 'full_crisis_gauntlet', category: 'crisis' },
    { id: 'official_scenario_rewrite', category: 'scenario' },
    { id: 'early_evolutionary_anomaly', category: 'clade' }
  ];

  function evaluateHistoryDiff(summary, history, state) {
    var sum = summary && typeof summary === 'object' ? summary : {};
    var st = state && typeof state === 'object' ? state : {};
    var snaps = normalizeHistory(history, sum, st);
    var owned = collectOwnedSet(sum, st);
    var clade = String(sum.clade || st.clade || 'thero');
    var scenario = normalizeScenarioId(sum, st);
    var mods = (st.runModifiers && typeof st.runModifiers === 'object') ? st.runModifiers :
               ((sum.runModifiers && typeof sum.runModifiers === 'object') ? sum.runModifiers : {});
    var caps = getActiveCladeCaps(clade);

    var win = !!sum.win;
    var finalMa = num(sum.ma, snaps.length ? snaps[snaps.length - 1].ma : num(st.ma, 228));
    var startMa = snaps.length ? snaps[0].ma : 228;
    var lastSnap = snaps.length ? snaps[snaps.length - 1] : null;
    var famName = extractFamilyName(sum.family) || extractFamilyName(st.family) || (lastSnap && lastSnap.fam) || CLADE_LABELS[clade] || '中生代支系';
    var diet = (typeof st.diet === 'string' && st.diet) || (lastSnap && lastSnap.diet) || (typeof sum.diet === 'string' && sum.diet) || 'carn';

    var extinctions = Array.isArray(st.extinctions) ? st.extinctions.slice() : [];
    var surv = Math.max(num(sum.surv, 0), extinctions.length);
    var survivedKpg = !!(sum.survivedKpg || extinctions.indexOf('kpg') >= 0);
    var noKpg = !!(sum.noKpg || mods.disableKpgImpact || scenario === 'no_impact');
    var deflected = !!(sum.deflected || st.deflected);
    var prevented = !!(sum.prevented || st.prevented);
    var ascended = !!(sum.ascended || st.ascended);
    var know = Math.max(num(sum.know, 0), num(st.knowAll, 0), num(st.know, 0));
    var civEra = num(st.civEra, 0);
    var civ = !!(sum.civ || (owned.has('文化累积') && owned.has('定居') && (know >= KNOW_GOAL || win)));
    var branches = Math.max(num(sum.branches, 0), Array.isArray(st.branches) ? st.branches.length : 0);
    var mutCount = Array.isArray(sum.mutGot) ? sum.mutGot.length : (Array.isArray(st.mutGot) ? st.mutGot.length : 0);
    var fracHeld = Math.max(num(sum.fracHeld, 0), num(st.fracHeld, 0));

    var peakMass = num(st.mass, num(sum.mass, 0));
    var finalMass = num(st.mass, num(sum.mass, lastSnap ? lastSnap.mass : 50));
    var minMassAfter145 = Infinity;
    var firstMammalGiantMa = null;
    var allFamText = famName;
    for (var i = 0; i < snaps.length; i++) {
      var sn = snaps[i];
      if (sn.mass > peakMass) peakMass = sn.mass;
      if (sn.ma <= 145 && sn.mass < minMassAfter145) minMassAfter145 = sn.mass;
      if (clade === 'mammal' && sn.mass >= 10 && firstMammalGiantMa === null) firstMammalGiantMa = sn.ma;
      if (sn.fam) allFamText += ' ' + sn.fam;
    }
    if (finalMass > peakMass) peakMass = finalMass;

    var geo = analyzeGeoFootprint(snaps, st);
    var finalRegions = Math.max(num(sum.regions, 0), geo.finalRegions);

    var crossedKpg = !!(win && (survivedKpg || prevented || deflected || ascended || noKpg || finalMa <= 66.5));
    var hasFlight = owned.has('动力飞行') || ownedMatches(owned, /膜翼展飞|动力飞行|主动扑翼|长距滑翔|高空滑翔|弹射起飞|动态滑翔|短尾翼手龙/) ||
      (Array.isArray(caps.flightNodes) && caps.flightNodes.some(function (id) { return owned.has(id); }));
    var hasMarine = ownedMatches(owned, /海鳄|远洋鳍肢|化鳍|尾鳍|尾椎下弯|盐\u817a|流线|地蜥鳄|狭蜥鳄|海生|鳍肢|Thalattosuch|Metriorhynch/i) ||
      /海鳄|地蜥鳄|狭蜥鳄|真蜥鳄|Thalattosuch|Metriorhynch|Teleosaur/i.test(allFamText) ||
      (Array.isArray(caps.marineNodes) && caps.marineNodes.some(function (id) { return owned.has(id); }));
    var survivedColdShock = !!(
      (extinctions.indexOf('jkle') >= 0 || finalMa <= 143) && (scenario === 'snowball_earth' || num(mods.globalTempOffsetC, 0) <= -4 || geo.polarCount > 0)
    ) || !!(win && (scenario === 'snowball_earth' || num(mods.globalTempOffsetC, 0) <= -4));

    var items = [];
    var usedIds = Object.create(null);
    function pushItem(id, headline, detail, impact, category) {
      if (usedIds[id]) return;
      usedIds[id] = true;
      items.push({
        id: id,
        headline: headline,
        detail: detail,
        impact: impact === 'major' ? 'major' : 'notable',
        category: category || 'clade'
      });
    }

    // 1. Non-avian dinosaurs (thero / ornith / sauro) crossing K-Pg into Cenozoic
    if ((clade === 'thero' || clade === 'ornith' || clade === 'sauro') && crossedKpg) {
      if (clade === 'thero' && hasFlight && finalMass <= 5) {
        pushItem(
          'dino_nonavian_kpg',
          tr('historyReplay.rules.theroAvianKpg.hl', '平行飞羽兽脚支系跨入新生代天空'),
          tr('historyReplay.rules.theroAvianKpg.det', '真实化石记录中仅冠群鸟类度过 66 Ma 撞击；你的 {fam}（{mass}）携独立飞行演化支占领 {regs} 个地区，重塑新生代空中格局。', {
            fam: famName, mass: fmtKg(finalMass), regs: finalRegions
          }),
          'major', 'clade'
        );
      } else if (clade === 'thero') {
        pushItem(
          'dino_nonavian_kpg',
          tr('historyReplay.rules.theroKpg.hl', '非鸟兽脚类跨越 K–Pg 步入新生代'),
          tr('historyReplay.rules.theroKpg.det', '史实白垩纪末大灭绝清除了所有非鸟兽脚恐龙；你的 {fam} 以 {mass} 体量延续过 66 Ma，将恐龙王朝延展进古近纪。', {
            fam: famName, mass: fmtKg(finalMass)
          }),
          'major', 'clade'
        );
      } else if (clade === 'ornith') {
        pushItem(
          'dino_nonavian_kpg',
          tr('historyReplay.rules.ornithKpg.hl', '鸟臀目恐龙未在白垩纪末绝迹'),
          tr('historyReplay.rules.ornithKpg.det', '真实历史中角龙、鸭嘴龙与甲龙等整个鸟臀目在 66 Ma 全灭；本局 {fam} 穿越末日并保留 {regs} 处栖息地，改写陆地植食霸权。', {
            fam: famName, regs: finalRegions
          }),
          'major', 'clade'
        );
      } else {
        pushItem(
          'dino_nonavian_kpg',
          tr('historyReplay.rules.sauroKpg.hl', '蜥脚类巨龙血脉延入新生代'),
          tr('historyReplay.rules.sauroKpg.det', '真实地层里最后一批泰坦巨龙止步于白垩纪末；本局 {fam}（终局 {mass}）成功跨过 66 Ma，令长颈巨兽时代继续回响。', {
            fam: famName, mass: fmtKg(finalMass)
          }),
          'major', 'clade'
        );
      }
    }

    // 2. Giant sauropods / megatheropods / giant ornithischians defying K-Pg or extreme cooling
    var isGiantSauro = clade === 'sauro' && (peakMass >= 5000 || finalMass >= 5000 || ownedMatches(owned, /泰坦巨化|超巨型化/));
    var isMegaThero = clade === 'thero' && (peakMass >= 1500 || finalMass >= 1500 || ownedMatches(owned, /超巨型化|巨型化/));
    var isGiantOrnith = clade === 'ornith' && (peakMass >= 3000 || finalMass >= 3000 || ownedMatches(owned, /超巨型化|巨型化/));
    if ((isGiantSauro || isMegaThero || isGiantOrnith) && (crossedKpg && finalMass >= 1000)) {
      pushItem(
        'dino_megafauna_defiance',
        tr('historyReplay.rules.dinoMegaKpg.hl', '吨级巨型恐龙打破白垩纪末体型清洗定律'),
        tr('historyReplay.rules.dinoMegaKpg.det', '史实 K–Pg 撞击后陆地上几乎没有超过 25 kg 的四足动物幸存；你的 {fam} 以 {mass} 庞大身躯硬扛末日并存活至 66 Ma 之后。', {
          fam: famName, mass: fmtKg(finalMass)
        }),
        'major', 'clade'
      );
    } else if ((isGiantSauro || isMegaThero || isGiantOrnith) && survivedColdShock) {
      pushItem(
        'dino_megafauna_defiance',
        tr('historyReplay.rules.dinoMegaCold.hl', '巨型恐龙扛过极寒气候冲击'),
        tr('historyReplay.rules.dinoMegaCold.det', '峰值体量高达 {mass} 的 {fam} 穿越严寒气候或极地冬季，打破巨型主龙依赖暖湿温室的传统认知。', {
          fam: famName, mass: fmtKg(peakMass)
        }),
        'notable', 'clade'
      );
    }

    // 3. Sauropod island dwarfism breakthrough
    if (clade === 'sauro' && (owned.has('岛屿侏儒化') || (finalMa <= 145 && minMassAfter145 <= 80))) {
      pushItem(
        'sauro_island_dwarf_breakthrough',
        tr('historyReplay.rules.sauroDwarf.hl', '蜥脚类以侏儒化策略逆转巨体宿命'),
        tr('historyReplay.rules.sauroDwarf.det', '史实欧罗巴龙与马扎尔龙终究困死于中生代孤岛；你的蜥脚支系主动压缩体量至 {mass}，以低能耗路线改写巨龙命运。', {
          mass: fmtKg(Math.min(finalMass, minMassAfter145))
        }),
        crossedKpg ? 'major' : 'notable', 'clade'
      );
    }

    // 4. Ornithischian stegosaur survival past Early Cretaceous / herbivore shift
    if (clade === 'ornith') {
      var isStego = owned.has('背排骨板') || owned.has('四刺尾棘') || /剑龙|华阳龙/.test(allFamText);
      if (isStego && finalMa <= 122) {
        var stegoExtra = Math.max(1, Math.round(125 - Math.min(125, finalMa)));
        pushItem(
          'ornith_herb_timeline_shift',
          tr('historyReplay.rules.ornithStego.hl', '剑龙系装甲支越过早白垩灭绝线（多延续 {myr} Myr）', { myr: stegoExtra }),
          tr('historyReplay.rules.ornithStego.det', '史实剑龙类在约 125 Ma 早白垩世衰亡退出舞台；本局背板装甲支系一路坚持至 {ma} Ma，多延续了 {myr} 百万年。', {
            ma: finalMa.toFixed(1), myr: stegoExtra
          }),
          stegoExtra >= 40 ? 'major' : 'notable', 'clade'
        );
      } else if (finalMa <= 110 && ownedMatches(owned, /齿列电池|剪切齿列|全身骨甲|鼻角与眉角|高冠磨齿/)) {
        pushItem(
          'ornith_herb_timeline_shift',
          tr('historyReplay.rules.ornithHerb.hl', '重装与高效咀嚼鸟臀类主导白垩纪林野'),
          tr('historyReplay.rules.ornithHerb.det', '{fam} 凭借先进齿列或重装防线在 {ma} Ma 时稳占 {regs} 个地理区块，重构陆地植食食物网。', {
            fam: famName, ma: finalMa.toFixed(1), regs: finalRegions
          }),
          'notable', 'clade'
        );
      }
    }

    // 5. Pseudosuchia Rauisuchia / Aetosauria / Phytosauria surviving 201 Ma End-Triassic Extinction
    if (clade === 'pseudo' && (finalMa < 200.5 || extinctions.indexOf('ete') >= 0 || win)) {
      var extraPastEte = Math.max(1, Math.round(201.4 - Math.min(201.4, finalMa)));
      var isAeto = ownedMatches(owned, /坚蜥|背甲植食|\u94f2吻|植食伪鳄|甲背植食|Aetosaur/i) ||
        /坚蜥|链鳄|锹鳞|Aetosaur/i.test(allFamText) || diet === 'herb';
      var isRaui = ownedMatches(owned, /劳氏鳄|波波龙|直立四足|柱状直立|巨颌掠食|顶级掠食|Rauisuch|Postosuch/i) ||
        /劳氏鳄|波斯特鳄|法索拉鳄|蜥鳄|波波龙|Rauisuch|Poposaur/i.test(allFamText) ||
        (diet === 'carn' && !hasMarine && peakMass >= 120);
      var isPhyto = ownedMatches(owned, /植龙|长吻鱼食|Phytosaur/i) || /植龙|狂齿鳄|Phytosaur/i.test(allFamText);

      if (isAeto) {
        pushItem(
          'pseudo_ete_defiance',
          tr('historyReplay.rules.pseudoAeto.hl', '坚蜥类未在三叠纪末灭绝（多延续 {myr} Myr）', { myr: extraPastEte }),
          tr('historyReplay.rules.pseudoAeto.det', '史实 201.4 Ma 三叠纪末大灭绝彻底清除了植食背甲坚蜥类；你的 {fam} 闯过火山冬天，延续至 {ma} Ma，多存活 {myr} 百万年。', {
            fam: famName, ma: finalMa.toFixed(1), myr: extraPastEte
          }),
          'major', 'clade'
        );
      } else if (isRaui) {
        pushItem(
          'pseudo_ete_defiance',
          tr('historyReplay.rules.pseudoRaui.hl', '劳氏鳄陆生霸主跨越 201 Ma 大灭绝（多延续 {myr} Myr）', { myr: extraPastEte }),
          tr('historyReplay.rules.pseudoRaui.det', '真实历史中劳氏鳄类在三叠纪末全灭才将陆地让给恐龙；你的 {fam} 硬扛 CAMP 火山灾变延续至 {ma} Ma，阻击了恐龙独霸之路。', {
            fam: famName, ma: finalMa.toFixed(1), myr: extraPastEte
          }),
          'major', 'clade'
        );
      } else if (isPhyto) {
        pushItem(
          'pseudo_ete_defiance',
          tr('historyReplay.rules.pseudoPhyto.hl', '植龙支系跨越三叠纪末灭绝线（多延续 {myr} Myr）', { myr: extraPastEte }),
          tr('historyReplay.rules.pseudoPhyto.det', '史实植龙类止步于 201 Ma 界线；本局 {fam} 延续至 {ma} Ma，长期保有大型水岸掠食者席位。', {
            fam: famName, ma: finalMa.toFixed(1), myr: extraPastEte
          }),
          'major', 'clade'
        );
      } else {
        pushItem(
          'pseudo_ete_defiance',
          tr('historyReplay.rules.pseudoEte.hl', '伪鳄类跨越三叠纪末清洗并重塑陆海生态（延续 {myr} Myr）', { myr: extraPastEte }),
          tr('historyReplay.rules.pseudoEte.det', '201.4 Ma 三叠纪末大灭绝曾令绝大多数伪鳄退场；你的 {fam} 不仅幸存，更将伪鳄血脉推进至 {ma} Ma。', {
            fam: famName, ma: finalMa.toFixed(1), myr: extraPastEte
          }),
          'major', 'clade'
        );
      }
    }

    // 6. Thalattosuchia marine crocs surviving past their 130 Ma Early Cretaceous extinction deadline
    if (clade === 'pseudo' && hasMarine && (finalMa < 129.5 || win)) {
      var extraPast130 = Math.max(1, Math.round(130 - Math.min(130, finalMa)));
      pushItem(
        'pseudo_thalattosuchia_past_130',
        tr('historyReplay.rules.pseudoMarine.hl', '海鳄支突破早白垩 130 Ma 死线（多延续 {myr} Myr）', { myr: extraPast130 }),
        tr('historyReplay.rules.pseudoMarine.det', '史实海鳄类（真蜥鳄与地蜥鳄）在约 130 Ma 早白垩世灭绝，从未见过晚白垩世；你的海洋伪鳄坚持至 {ma} Ma，多延续 {myr} 百万年。', {
          ma: finalMa.toFixed(1), myr: extraPast130
        }),
        'major', 'clade'
      );
    }

    // 7. Pseudosuchia broad continental supremacy into Cretaceous / K-Pg
    if (clade === 'pseudo' && (win || finalMa <= 100) && (fracHeld >= 0.10 || geo.peakRegions >= 4 || peakMass >= 300)) {
      pushItem(
        'pseudo_mesozoic_supremacy',
        tr('historyReplay.rules.pseudoSupremacy.hl', '鳄型主龙守住大陆级版图而非退缩河岸'),
        tr('historyReplay.rules.pseudoSupremacy.det', '不同于现代鳄类局促于热带湿地，你的伪鳄支系峰值扩张至 {peak} 个地理区，在白垩纪生态竞争中与恐龙并立抗衡。', {
          peak: Math.max(geo.peakRegions, finalRegions)
        }),
        'notable', 'clade'
      );
    }

    // 8. Pterosauria surviving K-Pg
    if (clade === 'ptero' && crossedKpg) {
      pushItem(
        'ptero_kpg_survival',
        tr('historyReplay.rules.pteroKpg.hl', '翼龙目跨越 K–Pg 大灭绝存续至今'),
        tr('historyReplay.rules.pteroKpg.det', '真实化石记录中所有翼龙科均在 66 Ma 彻底灭绝；你的 {fam}（终局 {mass}）撑过撞击寒冬，让第四指膜翼继续飞翔于新生代天空。', {
          fam: famName, mass: fmtKg(finalMass)
        }),
        'major', 'clade'
      );
    }

    // 9. Pterosauria dominating terrestrial megafauna / giant soaring niches
    var isGiantPtero = clade === 'ptero' && (
      peakMass >= 100 || finalMass >= 100 ||
      ownedMatches(owned, /风神|神龙翼龙|陆行|陆地掠食|四足漫步|巨型滑翔|巨翼|超巨翼|长颈掠食|Azhdarch/i) ||
      /神龙翼龙|风神|哈特兹哥|Azhdarch/i.test(allFamText)
    );
    if (isGiantPtero) {
      pushItem(
        'ptero_terrestrial_megafauna',
        tr('historyReplay.rules.pteroMega.hl', '巨型翼龙夺取陆地大型掠食与高空滑翔双生态位'),
        tr('historyReplay.rules.pteroMega.det', '你的翼龙支系达到 {mass} 级巨型体量（{fam}），既能跨洋滑翔，又能在陆地以四足漫步压制中小型脊椎动物群落。', {
          mass: fmtKg(peakMass), fam: famName
        }),
        'major', 'clade'
      );
    }

    // 10. Small/medium Pterosaurs resisting Cretaceous avian displacement
    if (clade === 'ptero' && finalMa <= 105 && (finalMass <= 20 || ownedMatches(owned, /林栖|喙嘴龙|食虫|夜行|小型|蛙嘴/))) {
      pushItem(
        'ptero_avian_resistance',
        tr('historyReplay.rules.pteroAvian.hl', '中小型翼龙顶住白垩纪鸟翼类竞争挤压'),
        tr('historyReplay.rules.pteroAvian.det', '史实晚白垩世鸟类几乎挤空了 20 kg 以下的小型翼龙生态位；本局 {fam} 在 {ma} Ma 仍保有 {mass} 轻巧身形与空中领地。', {
          fam: famName, ma: finalMa.toFixed(1), mass: fmtKg(finalMass)
        }),
        'notable', 'clade'
      );
    }

    // 11. Mammaliaformes early Mesozoic gigantism (>10 kg Repenomamus+ breakthrough)
    if (clade === 'mammal' && (peakMass >= 10 || finalMass >= 10 || ownedMatches(owned, /爬兽|掠龙|大型化|中型化|巨型化|昼行突破/))) {
      var breakMa = firstMammalGiantMa != null ? firstMammalGiantMa : finalMa;
      if (peakMass >= 50) {
        pushItem(
          'mammal_early_gigantism',
          tr('historyReplay.rules.mammalMega.hl', '哺乳形类在中生代提前实现大型化突破'),
          tr('historyReplay.rules.mammalMega.det', '史实整个中生代最大哺乳类爬兽仅十余公斤，直到 K–Pg 后才出现大型兽类；你的 {fam} 在 {ma} Ma 便冲上 {mass}，改写合弓演化节奏。', {
            fam: famName, ma: breakMa.toFixed(1), mass: fmtKg(peakMass)
          }),
          'major', 'clade'
        );
      } else {
        pushItem(
          'mammal_early_gigantism',
          tr('historyReplay.rules.mammalRepeno.hl', '中生代哺乳类跨过十公斤爬兽级体型上限'),
          tr('historyReplay.rules.mammalRepeno.det', '在大型主龙压制下，你的 {fam} 于 {ma} Ma 突破 {mass} 体量，打破中生代合弓纲只能充当鼠类大小的刻板剧本。', {
            fam: famName, ma: breakMa.toFixed(1), mass: fmtKg(peakMass)
          }),
          'major', 'clade'
        );
      }
    }

    // 12. Mammaliaformes K-Pg Cenozoic Takeover
    if (clade === 'mammal' && crossedKpg) {
      var bigTakeover = fracHeld >= 0.10 || finalRegions >= 4 || peakMass >= 10;
      pushItem(
        'mammal_kpg_cenozoic_takeover',
        bigTakeover
          ? tr('historyReplay.rules.mammalTakeover.hl', '哺乳形类在 K–Pg 界线率先接管新生代大陆')
          : tr('historyReplay.rules.mammalSurvive.hl', '合弓血脉完成一亿六千万年潜伏步入新生代'),
        tr('historyReplay.rules.mammalTakeover.det', '穿越主龙称霸的三叠纪至白垩纪后，你的 {fam} 在 66 Ma 坐拥 {regs} 个地区（有效疆域 {frac}），开启提前加速的哺乳动物纪元。', {
          fam: famName, regs: finalRegions, frac: fmtPct(fracHeld)
        }),
        'major', 'clade'
      );
    }

    // 13. Mammaliaformes Tritylodontid survival or jaw-to-ear milestone
    if (clade === 'mammal') {
      var isTritylo = ownedMatches(owned, /三列齿|犬齿兽|异齿磨/) || /三列齿|卞氏兽|卡岩兽/.test(allFamText);
      if (isTritylo && finalMa <= 112) {
        var extraTri = Math.max(1, Math.round(115 - Math.min(115, finalMa)));
        pushItem(
          'mammal_synapsid_milestone',
          tr('historyReplay.rules.mammalTritylo.hl', '三列齿兽支超越早白垩灭绝线（多延续 {myr} Myr）', { myr: extraTri }),
          tr('historyReplay.rules.mammalTritylo.det', '史实非哺乳犬齿兽三列齿类在早白垩世后彻底消失；本局该古合弓支系延续至 {ma} Ma，多存活 {myr} 百万年。', {
            ma: finalMa.toFixed(1), myr: extraTri
          }),
          extraTri >= 35 ? 'major' : 'notable', 'clade'
        );
      } else if (ownedMatches(owned, /三听骨|中耳脱离|真兽|\u80ce生|\u80ce盘|夜行瓶颈|\u8188肌|毛发|毛被/)) {
        pushItem(
          'mammal_synapsid_milestone',
          tr('historyReplay.rules.mammalAnat.hl', '精密听骨与恒温代谢确立全纬适应优势'),
          tr('historyReplay.rules.mammalAnat.det', '{fam} 完成中耳与内温关键演化链，在主龙阴影下维持了跨越多个地质纪的稳健种群。', {
            fam: famName
          }),
          'notable', 'clade'
        );
      }
    }

    // 14. Active Mesozoic Civilization rewriting Earth's cognitive timeline
    if (civ || (owned.has('文化累积') && owned.has('定居')) || know >= KNOW_GOAL || civEra >= 3) {
      pushItem(
        'civ_mesozoic_awakening',
        tr('historyReplay.rules.civAwaken.hl', '高智文明比人类史实提前六千六百万年诞生'),
        tr('historyReplay.rules.civAwaken.det', '你的 {clade} 支系（{fam}）在中生代实现文化累积与稳定定居，累计知识达 {know}，彻底改写地球高智生命时间线。', {
          clade: CLADE_LABELS[clade] || clade, fam: famName, know: Math.round(know)
        }),
        'major', 'civ'
      );
    }

    // 15. Planetary Deflection / Deep-Space Interception / Ascension
    if (ascended) {
      pushItem(
        'civ_kpg_intervention',
        tr('historyReplay.rules.civAscend.hl', '中生代星海飞升留驻无尽尾声'),
        tr('historyReplay.rules.civAscend.det', '在 66 Ma 撞击降临之前，你的文明将承载全部历史与乐谱的计算体送出大气层，随后主动消隐于地质记录之外。'),
        'major', 'civ'
      );
    } else if (prevented) {
      pushItem(
        'civ_kpg_intervention',
        tr('historyReplay.rules.civPrevent.hl', '深空拦截改写希克苏鲁伯小行星轨道'),
        tr('historyReplay.rules.civPrevent.det', '本应终结白垩纪的十公里陨石被深空撞击阵列推离地球轨道，66 Ma 大撞击在你的时间线中从未落向地表。'),
        'major', 'civ'
      );
    } else if (deflected) {
      pushItem(
        'civ_kpg_intervention',
        tr('historyReplay.rules.civDeflect.hl', '行星防御偏转灭世陨石落点'),
        tr('historyReplay.rules.civDeflect.det', '通过行星级轨道偏转工程，你的文明避开了陆架直击，用互助网络带领物种熬过撞击余波。'),
        'major', 'civ'
      );
    }

    // 16. Multi-lineage adaptive radiation (3+ cousin branches surviving)
    if (branches >= 3) {
      pushItem(
        'multi_lineage_radiation',
        tr('historyReplay.rules.radiation.hl', '多支系自适应辐射共塑中生代群落（{n} 支表亲存续）', { n: branches }),
        tr('historyReplay.rules.radiation.det', '演化并非孤枝独行：截至 {ma} Ma，共有 {n} 支由你分化出的表亲支系在各地协同演替，形成繁荣的演化树冠。', {
          ma: finalMa.toFixed(1), n: branches
        }),
        branches >= 5 ? 'major' : 'notable', 'geo'
      );
    }

    // 17. Polar / high-latitude cold colonization
    if (geo.polarCount > 0) {
      pushItem(
        'polar_colonization',
        tr('historyReplay.rules.polar.hl', '极地与高纬冷林进驻拓展生命温区边界'),
        tr('historyReplay.rules.polar.det', '你的物种足迹踏入高纬寒区或古南极陆块（{places}），在极夜与低温考验下建立了稳定群落。', {
          places: geo.polarPlaces.slice(0, 3).join('、')
        }),
        'notable', 'geo'
      );
    }

    // 18. Trans-oceanic dispersal across separated paleocontinents
    if (geo.continentsPost.length >= 3 || geo.bridgedHemispheres || geo.isolatedPost.length >= 1) {
      var contList = (geo.continentsPost.length ? geo.continentsPost : geo.continentsAll).slice(0, 4).join('、');
      pushItem(
        'trans_oceanic_dispersal',
        tr('historyReplay.rules.oceanDispersal.hl', '跨洋扩散打破泛大陆裂解后的地理隔离'),
        tr('historyReplay.rules.oceanDispersal.det', '泛大陆解体后，你的物种跨越特提斯洋或大西洋海障，连通 {list} 等 {n} 大古板块。', {
          list: contList || '多处大陆',
          n: Math.max(geo.continentsPost.length, geo.continentsAll.length, 2)
        }),
        geo.continentsPost.length >= 4 ? 'major' : 'notable', 'geo'
      );
    }

    // 19. All mass extinctions gauntlet survived
    if (surv >= 5 || (noKpg && win && surv >= 4)) {
      pushItem(
        'full_crisis_gauntlet',
        tr('historyReplay.rules.allCrises.hl', '零断代穿越全周期地质大灭绝考验'),
        tr('historyReplay.rules.allCrises.det', '从三叠纪末火山寒冬、托阿尔期缺氧、侏罗纪末降温到白垩纪末大考，本局连续熬过 {n} 轮全球实筛。', {
          n: surv
        }),
        'major', 'crisis'
      );
    }

    // 20. Official Challenge Scenario triumphs & deviations
    if (scenario !== 'standard') {
      var scenImpact = win ? 'major' : 'notable';
      if (scenario === 'snowball_earth') {
        pushItem(
          'official_scenario_rewrite',
          win
            ? tr('historyReplay.rules.scenSnowWin.hl', '永冬地球剧本通关：冰室中生代幸存传奇')
            : tr('historyReplay.rules.scenSnowTry.hl', '在提前降临的永冬冰室中开拓极寒避难所'),
          tr('historyReplay.rules.scenSnow.det', '史实中生代以温暖温室著称；本局在全周期剧烈降温的永冬剧本下坚持至 {ma} Ma，重塑生命抗寒极限。', {
            ma: finalMa.toFixed(1)
          }),
          scenImpact, 'scenario'
        );
      } else if (scenario === 'no_impact') {
        pushItem(
          'official_scenario_rewrite',
          tr('historyReplay.rules.scenNoImpact.hl', '无陨石平行时间线：白垩纪生态王朝延续'),
          tr('historyReplay.rules.scenNoImpact.det', '在希克苏鲁伯小行星错身而过的平行白垩纪里，你的 {fam} 以有效疆域 {frac} 完成 66 Ma 生态霸权角逐。', {
            fam: famName, frac: fmtPct(fracHeld)
          }),
          scenImpact, 'scenario'
        );
      } else if (scenario === 'carnian_pluvial') {
        pushItem(
          'official_scenario_rewrite',
          tr('historyReplay.rules.scenPluvial.hl', '卡尼期洪积暴雨改写早期湿润生态演替'),
          tr('historyReplay.rules.scenPluvial.det', '在长达数百万年的全球季风暴雨与水系扩张中，你的支系抓住湿润窗口完成早期扩张（终局 {ma} Ma）。', {
            ma: finalMa.toFixed(1)
          }),
          scenImpact, 'scenario'
        );
      } else if (scenario === 'island_dwarfs') {
        pushItem(
          'official_scenario_rewrite',
          tr('historyReplay.rules.scenIsland.hl', '群岛法则世界：隔离岛屿重塑演化尺度'),
          tr('historyReplay.rules.scenIsland.det', '高海平面将大陆切为群岛，你的 {fam}（终局 {mass}）在海峡隔离与岛屿演化法则下闯出独特生路。', {
            fam: famName, mass: fmtKg(finalMass)
          }),
          scenImpact, 'scenario'
        );
      } else if (scenario === 'angiosperm_revolution') {
        pushItem(
          'official_scenario_rewrite',
          tr('historyReplay.rules.scenAngio.hl', '被子植物革命浪潮下的食性突围'),
          tr('historyReplay.rules.scenAngio.det', '当古老裸子植物迅速退潮、开花植物席卷大陆时，你的支系完成食性适应并延续至 {ma} Ma。', {
            ma: finalMa.toFixed(1)
          }),
          scenImpact, 'scenario'
        );
      } else {
        pushItem(
          'official_scenario_rewrite',
          tr('historyReplay.rules.scenOther.hl', '特种挑战剧本改写中生代演替曲线'),
          tr('historyReplay.rules.scenOther.det', '在「{scen}」特殊规则下，你的 {fam} 穿越危机坚持至 {ma} Ma。', {
            scen: SCENARIO_LABELS[scenario] || scenario, fam: famName, ma: finalMa.toFixed(1)
          }),
          scenImpact, 'scenario'
        );
      }
    }

    // 21. Fallback for meaningful mid-run evolutionary anomalies (only when none of the above triggered)
    var spanMyr = Math.max(0, Math.round(startMa - finalMa));
    if (!items.length && (surv >= 1 || spanMyr >= 45 || geo.peakRegions >= 4 || mutCount >= 3)) {
      pushItem(
        'early_evolutionary_anomaly',
        tr('historyReplay.rules.earlyAnomaly.hl', '中生代地层中留下 {myr} Myr 非典型演化记录', { myr: Math.max(1, spanMyr) }),
        tr('historyReplay.rules.earlyAnomaly.det', '尽管未能走完整个中生代，{fam} 仍渡过 {surv} 次危机筛选并最高占据 {peak} 个区域，在地层中刻下独一无二的化石偏离。', {
          fam: famName, surv: surv, peak: Math.max(1, geo.peakRegions)
        }),
        'notable', 'clade'
      );
    }

    // Deterministic priority: major rewrites first, preserving rule declaration order within tier
    items.sort(function (a, b) {
      if (a.impact !== b.impact) return a.impact === 'major' ? -1 : 1;
      return 0;
    });

    var majorCount = 0;
    for (var m = 0; m < items.length; m++) {
      if (items[m].impact === 'major') majorCount++;
    }
    var notableCount = items.length - majorCount;

    return {
      count: items.length,
      majorCount: majorCount,
      notableCount: notableCount,
      title: tr('historyReplay.diffHeadline', '你改写了 {n} 处地球历史', { n: items.length }),
      subtitle: items.length > 0
        ? tr('historyReplay.diffSummary', '重大改写 {major} 处 ／ 显著偏离 {notable} 处', { major: majorCount, notable: notableCount })
        : tr('historyReplay.diffEmptyShort', '演化轨迹贴近真实化石记录基线'),
      clade: clade,
      scenario: scenario,
      peakRegions: Math.max(geo.peakRegions, finalRegions),
      items: items
    };
  }

  // ── 1-5 Star Bio-Evolution Rating ──────────────────────────────────────────

  function computeFiveStarRating(summary, diff, state) {
    var sum = summary && typeof summary === 'object' ? summary : {};
    var st = state && typeof state === 'object' ? state : {};
    var histDiff = (diff && typeof diff === 'object' && Array.isArray(diff.items))
      ? diff
      : evaluateHistoryDiff(sum, null, st);

    var win = !!sum.win;
    var finalMa = num(sum.ma, num(st.ma, 228));
    var extinctions = Array.isArray(st.extinctions) ? st.extinctions : [];
    var surv = Math.max(num(sum.surv, 0), extinctions.length);
    var survivedKpg = !!(sum.survivedKpg || extinctions.indexOf('kpg') >= 0);
    var mods = (st.runModifiers && typeof st.runModifiers === 'object') ? st.runModifiers :
               ((sum.runModifiers && typeof sum.runModifiers === 'object') ? sum.runModifiers : {});
    var diffMods = (st.difficulty && typeof st.difficulty === 'object') ? st.difficulty : {};
    var scenario = normalizeScenarioId(sum, st);
    var noKpg = !!(sum.noKpg || mods.disableKpgImpact || scenario === 'no_impact');
    var deflected = !!(sum.deflected || st.deflected);
    var prevented = !!(sum.prevented || st.prevented);
    var ascended = !!(sum.ascended || st.ascended);
    var know = Math.max(num(sum.know, 0), num(st.knowAll, 0), num(st.know, 0));
    var owned = collectOwnedSet(sum, st);
    var civ = !!(sum.civ || (win && owned.has('文化累积') && owned.has('定居') && know >= KNOW_GOAL));

    var fracHeld = Math.max(num(sum.fracHeld, 0), num(st.fracHeld, 0));
    var realFrac = Math.max(num(sum.realFrac, 0), num(st.realFrac, 0));
    var finalRegions = Math.max(num(sum.regions, 0), Array.isArray(st.regions) ? st.regions.length : 0);
    var peakRegions = Math.max(finalRegions, num(histDiff.peakRegions, 0));
    var branches = Math.max(num(sum.branches, 0), Array.isArray(st.branches) ? st.branches.length : 0);
    var starSurvOrig = num(sum.starSurv, 0);
    var starAreaOrig = num(sum.starArea, 0);

    // Pillar 1: Survival (0..2)
    var pSurvival = 0;
    if (win && (survivedKpg || prevented || ascended || noKpg || finalMa <= 66.5 || starSurvOrig >= 2)) {
      pSurvival = 2;
    } else if (win || surv >= 2 || finalMa <= 145 || starSurvOrig >= 1) {
      pSurvival = 1;
    }

    // Pillar 2: Peak / Final Territory (0..1)
    var pTerritory = (fracHeld >= AREA_1 || realFrac >= 0.14 || starAreaOrig >= 1 || peakRegions >= 6 || finalRegions >= 5) ? 1 : 0;

    // Pillar 3: History Rewrite Impact / Clade Mastery (0..1)
    var pMastery = (histDiff.majorCount >= 1 || histDiff.count >= 3 || owned.size >= 20 || (owned.size >= 14 && branches >= 2)) ? 1 : 0;

    // Pillar 4: Crisis / Scenario / Civ Excellence (0..1)
    var pExcellence = (
      civ || deflected || prevented || ascended ||
      (win && scenario !== 'standard') ||
      surv >= 5 ||
      (win && noKpg && surv >= 4) ||
      (win && fracHeld >= AREA_2 && surv >= 3) ||
      (win && num(diffMods.crisisSeverityMul, 1) >= 1.25) ||
      (branches >= 3 && surv >= 3)
    ) ? 1 : 0;

    var rawTotal = pSurvival + pTerritory + pMastery + pExcellence;
    var stars = win ? clamp(rawTotal, 1, 5) : clamp(rawTotal, 0, 4);

    var rankLabels = [
      tr('historyReplay.rank.0', '陨落支系'),
      tr('historyReplay.rank.1', '化石残章'),
      tr('historyReplay.rank.2', '支系留痕'),
      tr('historyReplay.rank.3', '时代幸存'),
      tr('historyReplay.rank.4', '演化霸主'),
      tr('historyReplay.rank.5', '纪元重塑')
    ];
    var grades = ['D', 'C', 'B', 'A', 'S', 'S+'];

    var pillars = [
      {
        id: 'survival',
        score: pSurvival,
        max: 2,
        label: tr('historyReplay.pillar.survival', '存续跨度'),
        detail: win ? (finalMa.toFixed(1) + ' Ma 通关') : (surv + ' 次实筛 ／ ' + finalMa.toFixed(1) + ' Ma')
      },
      {
        id: 'territory',
        score: pTerritory,
        max: 1,
        label: tr('historyReplay.pillar.territory', '疆域版图'),
        detail: fmtPct(fracHeld) + ' ／ 峰 ' + peakRegions + ' 区'
      },
      {
        id: 'mastery',
        score: pMastery,
        max: 1,
        label: tr('historyReplay.pillar.mastery', '历史改写'),
        detail: histDiff.count + ' 处改写 ／ ' + owned.size + ' 节点'
      },
      {
        id: 'excellence',
        score: pExcellence,
        max: 1,
        label: tr('historyReplay.pillar.excellence', '危机壮举'),
        detail: ascended ? '星海飞升' : prevented ? '深空拦截' : deflected ? '行星防御' : civ ? '中生代文明'
          : (scenario !== 'standard' ? (SCENARIO_LABELS[scenario] || '特种剧本') : (surv + ' 次实筛'))
      }
    ];

    return {
      stars: stars,
      maxStars: 5,
      grade: grades[stars] || 'C',
      rankLabel: rankLabels[stars] || rankLabels[0],
      breakdown: {
        survival: pillars[0],
        territory: pillars[1],
        mastery: pillars[2],
        excellence: pillars[3]
      },
      pillars: pillars
    };
  }

  // ── Inline SVG Dual Sparkline Builder ──────────────────────────────────────

  function buildSparklineModel(snaps) {
    var padL = 12;
    var padR = 12;
    var padT = 12;
    var padB = 18;
    var plotW = SPARK_W - padL - padR;
    var plotH = SPARK_H - padT - padB;
    var n = snaps.length;

    var logNs = [];
    var regCounts = [];
    var maxLog = 1;
    var minLog = Infinity;
    var maxReg = 1;
    var peakN = 0;

    for (var i = 0; i < n; i++) {
      var pop = Math.max(0, num(snaps[i].n, 0));
      var ln = pop > 0 ? Math.log(pop) / Math.LN10 : 0;
      var rc = Array.isArray(snaps[i].regs) ? snaps[i].regs.length : 0;
      logNs.push(ln);
      regCounts.push(rc);
      if (ln > maxLog) maxLog = ln;
      if (ln < minLog) minLog = ln;
      if (rc > maxReg) maxReg = rc;
      if (pop > peakN) peakN = pop;
    }
    if (!isFinite(minLog)) minLog = 0;
    if (maxLog - minLog < 0.8) {
      minLog = Math.max(0, maxLog - 1.2);
    }

    var points = [];
    for (var j = 0; j < n; j++) {
      var fracX = n > 1 ? j / (n - 1) : 0.5;
      var x = padL + fracX * plotW;
      var fracPop = clamp((logNs[j] - minLog) / Math.max(0.001, maxLog - minLog), 0, 1);
      var fracReg = clamp(regCounts[j] / Math.max(1, maxReg), 0, 1);
      var yPop = padT + (1 - fracPop) * plotH;
      var yReg = padT + (1 - fracReg) * plotH;
      points.push({
        idx: j,
        x: +x.toFixed(1),
        yPop: +yPop.toFixed(1),
        yReg: +yReg.toFixed(1),
        crisis: snaps[j].crisis || null
      });
    }

    var popPoly = points.map(function (p) { return p.x + ',' + p.yPop; }).join(' ');
    var regPoly = points.map(function (p) { return p.x + ',' + p.yReg; }).join(' ');
    var baseY = padT + plotH;
    var areaPath = points.length
      ? 'M ' + points[0].x + ' ' + baseY +
        points.map(function (p) { return ' L ' + p.x + ' ' + p.yPop; }).join('') +
        ' L ' + points[points.length - 1].x + ' ' + baseY + ' Z'
      : '';

    var crisisLines = '';
    for (var c = 0; c < points.length; c++) {
      if (points[c].crisis) {
        crisisLines += '<line x1="' + points[c].x + '" x2="' + points[c].x + '" y1="' + padT + '" y2="' + baseY +
          '" stroke="#f08070" stroke-width="1" stroke-dasharray="2 2" stroke-opacity="0.58"/>';
      }
    }

    var startMaStr = snaps.length ? snaps[0].ma.toFixed(1) + ' Ma' : '228.0 Ma';
    var endMaStr = snaps.length ? snaps[snaps.length - 1].ma.toFixed(1) + ' Ma' : '66.0 Ma';
    var firstPt = points[0] || { x: padL, yPop: baseY, yReg: baseY };

    var svgHtml =
      '<svg class="meso-hr-spark-svg" data-role="spark-svg" viewBox="0 0 ' + SPARK_W + ' ' + SPARK_H + '" role="img" aria-label="种群规模与占领区数时间曲线">' +
      '<line x1="' + padL + '" x2="' + (SPARK_W - padR) + '" y1="' + padT + '" y2="' + padT + '" stroke="rgba(120,230,190,0.10)" stroke-width="1"/>' +
      '<line x1="' + padL + '" x2="' + (SPARK_W - padR) + '" y1="' + (+(padT + plotH * 0.5).toFixed(1)) + '" y2="' + (+(padT + plotH * 0.5).toFixed(1)) + '" stroke="rgba(120,230,190,0.08)" stroke-width="1" stroke-dasharray="3 3"/>' +
      '<line x1="' + padL + '" x2="' + (SPARK_W - padR) + '" y1="' + baseY + '" y2="' + baseY + '" stroke="rgba(120,230,190,0.18)" stroke-width="1"/>' +
      crisisLines +
      (areaPath ? '<path d="' + areaPath + '" fill="rgba(120,230,190,0.14)"/>' : '') +
      (points.length > 1 ? '<polyline fill="none" stroke="#78e6be" stroke-width="1.8" stroke-linejoin="round" points="' + popPoly + '"/>' : '') +
      (points.length > 1 ? '<polyline fill="none" stroke="#e0b164" stroke-width="1.5" stroke-linejoin="round" stroke-dasharray="4 2" points="' + regPoly + '"/>' : '') +
      '<line data-role="spark-cursor" x1="' + firstPt.x + '" x2="' + firstPt.x + '" y1="' + (padT - 3) + '" y2="' + (baseY + 2) + '" stroke="#eefaf4" stroke-width="1.2" stroke-opacity="0.82"/>' +
      '<circle data-role="spark-dot-pop" cx="' + firstPt.x + '" cy="' + firstPt.yPop + '" r="3.2" fill="#78e6be" stroke="#061013" stroke-width="1"/>' +
      '<circle data-role="spark-dot-reg" cx="' + firstPt.x + '" cy="' + firstPt.yReg + '" r="2.8" fill="#e0b164" stroke="#061013" stroke-width="1"/>' +
      '<text x="' + padL + '" y="' + (SPARK_H - 3) + '" fill="#7fa392" font-size="9" font-family="ui-monospace,Consolas,monospace">' + escapeHtml(startMaStr) + '</text>' +
      '<text x="' + (SPARK_W - padR) + '" y="' + (SPARK_H - 3) + '" fill="#7fa392" font-size="9" text-anchor="end" font-family="ui-monospace,Consolas,monospace">' + escapeHtml(endMaStr) + '</text>' +
      '</svg>';

    return {
      points: points,
      peakN: peakN,
      peakRegions: maxReg,
      padL: padL,
      plotW: plotW,
      svgHtml: svgHtml
    };
  }

  // ── Canvas Renderer Bridge ─────────────────────────────────────────────────

  function renderCanvasFrame(canvas, snap, extraOpts) {
    if (!canvas || !snap) return { ok: false, reason: 'missing_args' };
    var dpr = 1;
    try {
      if (root && typeof root.devicePixelRatio === 'number' && root.devicePixelRatio > 1) {
        dpr = Math.min(2, root.devicePixelRatio);
      }
    } catch (_) {}

    var ctx = null;
    try {
      if (typeof canvas.getContext === 'function') ctx = canvas.getContext('2d');
    } catch (_) {}

    var canScale = !!(ctx && typeof ctx.setTransform === 'function' && dpr > 1);
    var targetW = canScale ? Math.round(CANVAS_W * dpr) : CANVAS_W;
    var targetH = canScale ? Math.round(CANVAS_H * dpr) : CANVAS_H;
    try {
      if (canvas.width !== targetW) canvas.width = targetW;
      if (canvas.height !== targetH) canvas.height = targetH;
      if (ctx && typeof ctx.setTransform === 'function') {
        if (canScale) ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        else ctx.setTransform(1, 0, 0, 1, 0, 0);
      }
    } catch (_) {}

    var isCrisis = !!snap.crisis;
    var drawOpts = {
      width: CANVAS_W,
      height: CANVAS_H,
      highlightColor: '#78e6be',
      goldAccent: '#e0b164',
      occFill: isCrisis ? 'rgba(224,177,100,0.74)' : 'rgba(120,230,190,0.68)',
      occStroke: '#e0b164',
      accent: isCrisis ? 'gold' : 'cyan',
      showLabel: true,
      autoLoad: !(extraOpts && extraOpts.autoLoad === false)
    };
    if (extraOpts && typeof extraOpts.onReady === 'function') {
      drawOpts.onReady = extraOpts.onReady;
    }

    try {
      if (root && root.MESO_API && typeof root.MESO_API.drawMiniMapFrame === 'function') {
        return root.MESO_API.drawMiniMapFrame(canvas, snap.fi, snap.regs, drawOpts);
      }
    } catch (_) {}

    // Headless or standalone fallback when MESO_API.drawMiniMapFrame is absent
    try {
      if (ctx) {
        ctx.fillStyle = '#07151a';
        if (typeof ctx.fillRect === 'function') ctx.fillRect(0, 0, CANVAS_W, CANVAS_H);
        ctx.fillStyle = 'rgba(220,248,236,0.86)';
        if (typeof ctx.fillText === 'function') {
          ctx.fillText(snap.ma.toFixed(1) + ' Ma  (' + snap.regs.length + ' 区)', 10, 18);
        }
      }
    } catch (_) {}
    return { ok: true, fi: snap.fi, ma: snap.ma, usedGeo: false, occupiedCount: snap.regs.length, fallback: true };
  }

  // ── Timer & DOM Helpers ────────────────────────────────────────────────────

  function setIntervalSafe(fn, ms) {
    var setter = (root && typeof root.setInterval === 'function') ? root.setInterval :
      (typeof setInterval === 'function' ? setInterval : null);
    if (!setter) return null;
    var handle = setter(fn, ms);
    try {
      if (handle && typeof handle.unref === 'function') handle.unref();
    } catch (_) {}
    return handle;
  }

  function clearIntervalSafe(handle) {
    if (handle == null) return;
    var clearer = (root && typeof root.clearInterval === 'function') ? root.clearInterval :
      (typeof clearInterval === 'function' ? clearInterval : null);
    if (clearer) {
      try { clearer(handle); } catch (_) {}
    }
  }

  function safeQuery(el, sel) {
    try {
      if (el && typeof el.querySelector === 'function') return el.querySelector(sel);
    } catch (_) {}
    return null;
  }

  function safeSetAttr(el, k, v) {
    try {
      if (el && typeof el.setAttribute === 'function') el.setAttribute(k, String(v));
    } catch (_) {}
  }

  function safeSetText(el, txt) {
    try {
      if (el) el.textContent = String(txt == null ? '' : txt);
    } catch (_) {}
  }

  function bindTeardownOnButton(btn, onClose) {
    if (!btn || typeof btn !== 'object') return function () {};
    var boundListener = false;
    try {
      if (typeof btn.addEventListener === 'function') {
        btn.addEventListener('click', onClose);
        boundListener = true;
      }
    } catch (_) {}
    var prevClick = typeof btn.onclick === 'function' ? btn.onclick : null;
    var wrapped = null;
    if (prevClick && !prevClick._mesoHrWrapped) {
      wrapped = function (ev) {
        try { onClose(); } catch (_) {}
        return prevClick.call(this, ev);
      };
      wrapped._mesoHrWrapped = true;
      try { btn.onclick = wrapped; } catch (_) {}
    }
    return function () {
      if (boundListener) {
        try {
          if (typeof btn.removeEventListener === 'function') btn.removeEventListener('click', onClose);
        } catch (_) {}
      }
      if (wrapped && btn.onclick === wrapped) {
        try { btn.onclick = prevClick; } catch (_) {}
      }
    };
  }

  // ── Replay Widget Mount ────────────────────────────────────────────────────

  function mountReplayWidget(container, history, summary, state, opts) {
    var opt = opts && typeof opts === 'object' ? opts : {};
    var sum = summary && typeof summary === 'object' ? summary : {};
    var st = state && typeof state === 'object' ? state : {};
    var snaps = normalizeHistory(history, sum, st);
    var diff = (opt.diff && Array.isArray(opt.diff.items)) ? opt.diff : evaluateHistoryDiff(sum, snaps, st);
    var rating = (opt.rating && typeof opt.rating.stars === 'number') ? opt.rating : computeFiveStarRating(sum, diff, st);

    // Destroy any previously mounted widget on this container
    try {
      if (container && container._mesoHrCtrl && typeof container._mesoHrCtrl.destroy === 'function') {
        container._mesoHrCtrl.destroy();
      }
    } catch (_) {}

    var spark = buildSparklineModel(snaps);
    var curIdx = 0;
    var playing = false;
    var timer = null;
    var destroyed = false;
    var observer = null;
    var unbinders = [];
    var currentView = 'all';

    // Headless no-container fallback: return full working controller without DOM
    if (!container || typeof container !== 'object') {
      var dryCtrl = {
        diff: diff,
        rating: rating,
        getIndex: function () { return curIdx; },
        getTotal: function () { return snaps.length; },
        isPlaying: function () { return playing; },
        renderFrame: function (idx) {
          curIdx = clamp(idx | 0, 0, Math.max(0, snaps.length - 1));
          return snaps[curIdx] || null;
        },
        seek: function (idx) { return dryCtrl.renderFrame(idx); },
        play: function () {
          if (destroyed || snaps.length <= 1 || playing) return false;
          playing = true;
          timer = setIntervalSafe(function () {
            if (destroyed) { dryCtrl.destroy(); return; }
            curIdx = (curIdx + 1) % snaps.length;
          }, PLAY_INTERVAL_MS);
          return true;
        },
        pause: function () {
          playing = false;
          clearIntervalSafe(timer);
          timer = null;
        },
        destroy: function () {
          destroyed = true;
          dryCtrl.pause();
        }
      };
      return dryCtrl;
    }

    // Build HTML sections
    var pillarsHtml = '';
    for (var p = 0; p < rating.pillars.length; p++) {
      var pil = rating.pillars[p];
      var cls = pil.score >= pil.max ? ' is-full' : (pil.score > 0 ? ' is-part' : '');
      pillarsHtml +=
        '<div class="meso-hr-pillar' + cls + '">' +
          '<div class="meso-hr-pillar-top">' +
            '<span class="meso-hr-pillar-lbl">' + escapeHtml(pil.label) + '</span>' +
            '<span class="meso-hr-pillar-val">' + pil.score + '/' + pil.max + '</span>' +
          '</div>' +
          '<div class="meso-hr-pillar-sub">' + escapeHtml(pil.detail) + '</div>' +
        '</div>';
    }

    var diffItemsHtml = '';
    if (diff.items.length) {
      for (var d = 0; d < diff.items.length; d++) {
        var it = diff.items[d];
        var isMajor = it.impact === 'major';
        var tagTxt = isMajor
          ? tr('historyReplay.tag.major', '重大改写')
          : tr('historyReplay.tag.notable', '显著偏离');
        diffItemsHtml +=
          '<div class="meso-hr-diff-item' + (isMajor ? ' is-major' : '') + '" data-rule-id="' + escapeHtml(it.id) + '">' +
            '<div class="meso-hr-diff-top">' +
              '<span class="meso-hr-diff-hl">' + escapeHtml(it.headline) + '</span>' +
              '<span class="meso-hr-diff-tag">' + escapeHtml(tagTxt) + '</span>' +
            '</div>' +
            '<div class="meso-hr-diff-det">' + escapeHtml(it.detail) + '</div>' +
          '</div>';
      }
    } else {
      diffItemsHtml =
        '<div class="meso-hr-diff-empty">' +
          escapeHtml(tr('historyReplay.diffEmptyBody', '本局演化尚未偏离真实化石记录基线。试着延续更长年代、改变体型策略或进入新生代。')) +
        '</div>';
    }

    var maxIdx = Math.max(0, snaps.length - 1);
    var html =
      '<div class="meso-hr-wrap" data-role="hr-root">' +
        '<div class="meso-hr-hd">' +
          '<div class="meso-hr-hd-left">' +
            '<div class="meso-hr-kicker">HISTORY DIFF &amp; TIMELAPSE</div>' +
            '<h3 class="meso-hr-title">' + escapeHtml(tr('historyReplay.diffTitlePre', '你改写了')) +
              '<em>' + diff.count + '</em>' +
              escapeHtml(tr('historyReplay.diffTitlePost', '处地球历史')) +
            '</h3>' +
          '</div>' +
          '<div class="meso-hr-hd-right">' +
            '<span class="meso-hr-rank-pill"><b>' + rating.stars + '/5 ★</b><span>' + escapeHtml(rating.rankLabel) + '</span></span>' +
          '</div>' +
        '</div>' +
        '<div class="meso-hr-pillars">' + pillarsHtml + '</div>' +
        '<div class="meso-hr-tabs" role="tablist">' +
          '<button type="button" class="meso-hr-tab is-on" data-tab="all">' + escapeHtml(tr('historyReplay.tab.all', '完整战报')) + '</button>' +
          '<button type="button" class="meso-hr-tab" data-tab="diff">' + escapeHtml(tr('historyReplay.tab.diff', '历史改写')) + ' (' + diff.count + ')</button>' +
          '<button type="button" class="meso-hr-tab" data-tab="replay">' + escapeHtml(tr('historyReplay.tab.replay', '领地回放')) + '</button>' +
        '</div>' +
        '<div class="meso-hr-sec" data-sec="diff">' +
          '<div class="meso-hr-sec-hd">' +
            '<span>' + escapeHtml(tr('historyReplay.secDiff', '古生物史实对照')) + '</span>' +
            '<span class="meso-hr-sec-meta">' + escapeHtml(diff.subtitle) + '</span>' +
          '</div>' +
          '<div class="meso-hr-diff-list">' + diffItemsHtml + '</div>' +
        '</div>' +
        '<div class="meso-hr-sec" data-sec="replay">' +
          '<div class="meso-hr-sec-hd">' +
            '<span>' + escapeHtml(tr('historyReplay.secReplay', '古地理领地回放（228 → 66 Ma）')) + '</span>' +
            '<span class="meso-hr-sec-meta" data-role="frame-era">228.0 Ma</span>' +
          '</div>' +
          '<div class="meso-hr-canvas-box">' +
            '<canvas class="meso-hr-canvas" data-role="map-canvas" width="' + CANVAS_W + '" height="' + CANVAS_H + '"></canvas>' +
            '<span class="meso-hr-crisis-badge is-hidden" data-role="crisis-badge"></span>' +
          '</div>' +
          '<div class="meso-hr-ctrl-bar">' +
            '<button type="button" class="meso-hr-play-btn" data-role="play-btn">' + escapeHtml(tr('historyReplay.btnPlay', '▶ 播放')) + '</button>' +
            '<input type="range" class="meso-hr-scrubber" data-role="scrubber" min="0" max="' + maxIdx + '" step="1" value="0" aria-label="年代回放滑块">' +
            '<span class="meso-hr-step-lbl" data-role="step-lbl">1 / ' + snaps.length + '</span>' +
          '</div>' +
          '<div class="meso-hr-readout">' +
            '<div class="meso-hr-stat"><div class="meso-hr-stat-k">' + escapeHtml(tr('historyReplay.lblMa', '年代')) + '</div><div class="meso-hr-stat-v is-gold" data-role="rd-ma">—</div></div>' +
            '<div class="meso-hr-stat"><div class="meso-hr-stat-k">' + escapeHtml(tr('historyReplay.lblRegs', '占领区数')) + '</div><div class="meso-hr-stat-v is-cyan" data-role="rd-regs">—</div></div>' +
            '<div class="meso-hr-stat"><div class="meso-hr-stat-k">' + escapeHtml(tr('historyReplay.lblPop', '种群规模')) + '</div><div class="meso-hr-stat-v" data-role="rd-pop">—</div></div>' +
            '<div class="meso-hr-stat"><div class="meso-hr-stat-k">' + escapeHtml(tr('historyReplay.lblForm', '类群形态')) + '</div><div class="meso-hr-stat-v" data-role="rd-form">—</div></div>' +
          '</div>' +
          '<div class="meso-hr-spark-box">' +
            '<div class="meso-hr-spark-hd">' +
              '<div class="meso-hr-spark-leg">' +
                '<span class="meso-hr-leg-item"><i class="meso-hr-swatch is-pop"></i>' + escapeHtml(tr('historyReplay.legPop', '种群 (log10 N)')) + '</span>' +
                '<span class="meso-hr-leg-item"><i class="meso-hr-swatch is-reg"></i>' + escapeHtml(tr('historyReplay.legReg', '占领区数')) + '</span>' +
                '<span class="meso-hr-leg-item"><i class="meso-hr-swatch is-cris"></i>' + escapeHtml(tr('historyReplay.legCris', '大灭绝')) + '</span>' +
              '</div>' +
              '<span class="meso-hr-spark-peak">' + escapeHtml(tr('historyReplay.peakLbl', '峰值 {pop} ／ {regs} 区', {
                pop: fmtN(spark.peakN), regs: spark.peakRegions
              })) + '</span>' +
            '</div>' +
            spark.svgHtml +
          '</div>' +
        '</div>' +
      '</div>';

    try {
      container.innerHTML = html;
    } catch (_) {}

    var canvas = safeQuery(container, '[data-role="map-canvas"]');
    var playBtn = safeQuery(container, '[data-role="play-btn"]');
    var scrubber = safeQuery(container, '[data-role="scrubber"]');
    var stepLbl = safeQuery(container, '[data-role="step-lbl"]');
    var eraLbl = safeQuery(container, '[data-role="frame-era"]');
    var crisisBadge = safeQuery(container, '[data-role="crisis-badge"]');
    var rdMa = safeQuery(container, '[data-role="rd-ma"]');
    var rdRegs = safeQuery(container, '[data-role="rd-regs"]');
    var rdPop = safeQuery(container, '[data-role="rd-pop"]');
    var rdForm = safeQuery(container, '[data-role="rd-form"]');
    var sparkSvg = safeQuery(container, '[data-role="spark-svg"]');
    var sparkCursor = safeQuery(container, '[data-role="spark-cursor"]');
    var sparkDotPop = safeQuery(container, '[data-role="spark-dot-pop"]');
    var sparkDotReg = safeQuery(container, '[data-role="spark-dot-reg"]');
    var secDiff = safeQuery(container, '[data-sec="diff"]');
    var secReplay = safeQuery(container, '[data-sec="replay"]');

    function updatePlayBtnUi() {
      if (!playBtn) return;
      safeSetText(playBtn, playing
        ? tr('historyReplay.btnPause', '❚❚ 暂停')
        : tr('historyReplay.btnPlay', '▶ 播放'));
      try {
        if (playBtn.classList) {
          if (playing) playBtn.classList.add('is-playing');
          else playBtn.classList.remove('is-playing');
        }
      } catch (_) {}
    }

    function setView(tab) {
      currentView = (tab === 'diff' || tab === 'replay') ? tab : 'all';
      try {
        if (secDiff && secDiff.classList) {
          if (currentView === 'replay') secDiff.classList.add('is-hidden');
          else secDiff.classList.remove('is-hidden');
        }
        if (secReplay && secReplay.classList) {
          if (currentView === 'diff') secReplay.classList.add('is-hidden');
          else secReplay.classList.remove('is-hidden');
        }
        if (typeof container.querySelectorAll === 'function') {
          var tabs = container.querySelectorAll('.meso-hr-tab');
          for (var i = 0; i < tabs.length; i++) {
            var tb = tabs[i];
            if (!tb || !tb.classList) continue;
            var key = tb.getAttribute ? tb.getAttribute('data-tab') : (tb.dataset && tb.dataset.tab);
            if (key === currentView) tb.classList.add('is-on');
            else tb.classList.remove('is-on');
          }
        }
      } catch (_) {}
      if (currentView !== 'diff') {
        renderFrame(curIdx);
      }
    }

    function renderFrame(idx) {
      var nextIdx = clamp(idx | 0, 0, maxIdx);
      curIdx = nextIdx;
      var snap = snaps[curIdx];
      if (!snap) return null;

      var drawRes = renderCanvasFrame(canvas, snap, {
        onReady: function (readyFi) {
          if (!destroyed && snaps[curIdx] && snaps[curIdx].fi === readyFi) {
            renderCanvasFrame(canvas, snaps[curIdx], { autoLoad: false });
          }
        }
      });

      try {
        if (scrubber) scrubber.value = String(curIdx);
      } catch (_) {}

      var period = periodOfMa(snap.ma);
      safeSetText(stepLbl, (curIdx + 1) + ' / ' + snaps.length);
      safeSetText(eraLbl, snap.ma.toFixed(1) + ' Ma  ' + period);
      safeSetText(rdMa, snap.ma.toFixed(1) + ' Ma ' + period);
      safeSetText(rdRegs, snap.regs.length + ' 区');
      safeSetText(rdPop, fmtN(snap.n));

      var dietTxt = DIET_LABELS[snap.diet] || snap.diet || '';
      var famTxt = snap.fam || CLADE_LABELS[sum.clade || st.clade || 'thero'] || '';
      var formStr = [famTxt, fmtKg(snap.mass), dietTxt].filter(Boolean).join(' ');
      safeSetText(rdForm, formStr);
      safeSetAttr(rdForm, 'title', formStr);

      if (crisisBadge) {
        if (snap.crisis) {
          safeSetText(crisisBadge, CRISIS_LABELS[snap.crisis] || snap.crisis);
          try { if (crisisBadge.classList) crisisBadge.classList.remove('is-hidden'); } catch (_) {}
        } else {
          safeSetText(crisisBadge, '');
          try { if (crisisBadge.classList) crisisBadge.classList.add('is-hidden'); } catch (_) {}
        }
      }

      var pt = spark.points[curIdx];
      if (pt) {
        safeSetAttr(sparkCursor, 'x1', pt.x);
        safeSetAttr(sparkCursor, 'x2', pt.x);
        safeSetAttr(sparkDotPop, 'cx', pt.x);
        safeSetAttr(sparkDotPop, 'cy', pt.yPop);
        safeSetAttr(sparkDotReg, 'cx', pt.x);
        safeSetAttr(sparkDotReg, 'cy', pt.yReg);
      }

      return { snap: snap, draw: drawRes, index: curIdx };
    }

    function pause() {
      playing = false;
      clearIntervalSafe(timer);
      timer = null;
      updatePlayBtnUi();
    }

    function play() {
      if (destroyed || snaps.length <= 1) return false;
      if (playing && timer != null) return true;
      playing = true;
      updatePlayBtnUi();
      timer = setIntervalSafe(function () {
        if (destroyed) { destroy(); return; }
        if (container && container.isConnected === false) { destroy(); return; }
        var next = (curIdx + 1) % snaps.length;
        renderFrame(next);
      }, PLAY_INTERVAL_MS);
      return true;
    }

    function destroy() {
      if (destroyed) return;
      destroyed = true;
      pause();
      if (observer) {
        try { observer.disconnect(); } catch (_) {}
        observer = null;
      }
      for (var i = 0; i < unbinders.length; i++) {
        try { unbinders[i](); } catch (_) {}
      }
      unbinders = [];
      try {
        if (container && container._mesoHrCtrl === controller) {
          container._mesoHrCtrl = null;
        }
      } catch (_) {}
      if (activeController === controller) {
        activeController = null;
      }
    }

    // Bind UI events safely
    function onEl(el, evName, fn) {
      if (!el || typeof el.addEventListener !== 'function') return;
      try {
        el.addEventListener(evName, fn);
        unbinders.push(function () {
          try { el.removeEventListener(evName, fn); } catch (_) {}
        });
      } catch (_) {}
    }

    onEl(playBtn, 'click', function () {
      if (playing) pause();
      else play();
    });

    var onScrub = function () {
      if (!scrubber) return;
      var val = parseInt(scrubber.value, 10);
      if (isFinite(val)) {
        if (playing) pause();
        renderFrame(val);
      }
    };
    onEl(scrubber, 'input', onScrub);
    onEl(scrubber, 'change', onScrub);

    onEl(sparkSvg, 'click', function (ev) {
      if (!sparkSvg || !snaps.length) return;
      try {
        if (typeof sparkSvg.getBoundingClientRect !== 'function') return;
        var rect = sparkSvg.getBoundingClientRect();
        if (!rect || rect.width <= 0) return;
        var relX = ((ev.clientX - rect.left) / rect.width) * SPARK_W;
        var frac = clamp((relX - spark.padL) / Math.max(1, spark.plotW), 0, 1);
        var targetIdx = Math.round(frac * maxIdx);
        if (playing) pause();
        renderFrame(targetIdx);
      } catch (_) {}
    });

    try {
      if (typeof container.querySelectorAll === 'function') {
        var tabBtns = container.querySelectorAll('.meso-hr-tab');
        for (var t = 0; t < tabBtns.length; t++) {
          (function (tb) {
            onEl(tb, 'click', function () {
              var tabId = tb.getAttribute ? tb.getAttribute('data-tab') : (tb.dataset && tb.dataset.tab);
              setView(tabId);
            });
          })(tabBtns[t]);
        }
      }
    } catch (_) {}

    // Bind modal close teardown (#mLook, #mAgain, #modal MutationObserver, Esc key)
    var modalRoot = opt.modalRoot || null;
    var btnLook = safeQuery(modalRoot, '#mLook') || (typeof document !== 'undefined' ? safeQuery(document, '#mLook') : null);
    var btnAgain = safeQuery(modalRoot, '#mAgain') || (typeof document !== 'undefined' ? safeQuery(document, '#mAgain') : null);
    unbinders.push(bindTeardownOnButton(btnLook, destroy));
    unbinders.push(bindTeardownOnButton(btnAgain, destroy));

    try {
      var modalHost = (typeof document !== 'undefined' && document) ? safeQuery(document, '#modal') : null;
      if (modalHost && typeof MutationObserver === 'function') {
        observer = new MutationObserver(function () {
          var hidden = modalHost.classList && typeof modalHost.classList.contains === 'function' && !modalHost.classList.contains('on');
          var detached = container && container.isConnected === false;
          if (hidden || detached) destroy();
        });
        observer.observe(modalHost, { childList: true, attributes: true, attributeFilter: ['class'] });
      }
    } catch (_) {}

    if (root && typeof root.addEventListener === 'function') {
      var onKey = function (ev) {
        if (ev && ev.key === 'Escape') {
          var mh = (typeof document !== 'undefined' && document) ? safeQuery(document, '#modal') : null;
          if (!mh || (mh.classList && !mh.classList.contains('on')) || (container && container.isConnected === false)) {
            destroy();
          }
        }
      };
      try {
        root.addEventListener('keydown', onKey);
        unbinders.push(function () {
          try { root.removeEventListener('keydown', onKey); } catch (_) {}
        });
      } catch (_) {}
    }

    var controller = {
      diff: diff,
      rating: rating,
      getIndex: function () { return curIdx; },
      getTotal: function () { return snaps.length; },
      isPlaying: function () { return playing; },
      isDestroyed: function () { return destroyed; },
      getView: function () { return currentView; },
      setView: setView,
      renderFrame: renderFrame,
      seek: function (idx) { return renderFrame(idx); },
      play: play,
      pause: pause,
      destroy: destroy
    };

    try { container._mesoHrCtrl = controller; } catch (_) {}
    if (activeController && activeController !== controller) {
      try { activeController.destroy(); } catch (_) {}
    }
    activeController = controller;

    // Initial render at frame 0 (or final frame if autoPlay is off and single frame)
    renderFrame(0);
    updatePlayBtnUi();

    var shouldAutoPlay = opt.autoPlay !== undefined ? !!opt.autoPlay : (snaps.length > 1);
    if (shouldAutoPlay) {
      play();
    }

    return controller;
  }

  // ── Endgame Enhancer Hook ──────────────────────────────────────────────────

  function upgradeModalStars(modalRoot, rating) {
    if (!modalRoot || !rating) return false;
    var starsEl = safeQuery(modalRoot, '.stars');
    if (!starsEl) return false;

    var html = '';
    for (var i = 1; i <= rating.maxStars; i++) {
      html += '<span class="' + (i <= rating.stars ? '' : 'off') + '">★</span>';
    }
    try { starsEl.innerHTML = html; } catch (_) {}

    // Upgrade the immediate star breakdown caption below .stars cleanly
    try {
      var cap = starsEl.nextElementSibling;
      if (cap && cap.classList && cap.classList.contains('sub')) {
        var b = rating.breakdown;
        cap.textContent = rating.stars + ' / ' + rating.maxStars + ' 星　（' +
          b.survival.label + ' ' + b.survival.score + ' ／ ' +
          b.territory.label + ' ' + b.territory.score + ' ／ ' +
          b.mastery.label + ' ' + b.mastery.score + ' ／ ' +
          b.excellence.label + ' ' + b.excellence.score + '）';
      }
    } catch (_) {}
    return true;
  }

  function enhanceEndgame(ctx) {
    if (!ctx || typeof ctx !== 'object') return null;
    var summary = ctx.summary || {};
    var history = Array.isArray(ctx.history) ? ctx.history : [];
    var state = ctx.state || {};
    var diff = evaluateHistoryDiff(summary, history, state);
    var rating = computeFiveStarRating(summary, diff, state);
    if (summary && typeof summary === 'object') {
      summary.stars5 = rating.stars;
    }

    upgradeModalStars(ctx.root, rating);

    var container = ctx.extraEl || safeQuery(ctx.root, '#endExtra');
    return mountReplayWidget(container, history, summary, state, {
      diff: diff,
      rating: rating,
      modalRoot: ctx.root
    });
  }

  function destroyActive() {
    if (activeController && typeof activeController.destroy === 'function') {
      try { activeController.destroy(); } catch (_) {}
    }
    activeController = null;
  }

  function bindRuntime(api) {
    var target = api || (root && root.MESO_API);
    if (!enhancerRegistered && target && typeof target.registerEndgameEnhancer === 'function') {
      target.registerEndgameEnhancer(enhanceEndgame);
      enhancerRegistered = true;
    }
    if (!busHooksAttached && root && root.MESO_BUS && typeof root.MESO_BUS.on === 'function') {
      root.MESO_BUS.on('game:start', destroyActive);
      root.MESO_BUS.on('menu:open', destroyActive);
      root.MESO_BUS.on('save:load', destroyActive);
      busHooksAttached = true;
    }
  }

  var apiObj = {
    version: VERSION,
    CLADE_LABELS: CLADE_LABELS,
    SCENARIO_LABELS: SCENARIO_LABELS,
    CRISIS_LABELS: CRISIS_LABELS,
    listRules: function () { return RULE_CATALOG.slice(); },
    evaluateHistoryDiff: evaluateHistoryDiff,
    computeFiveStarRating: computeFiveStarRating,
    mountReplayWidget: mountReplayWidget,
    enhanceEndgame: enhanceEndgame,
    destroyActive: destroyActive,
    attach: bindRuntime
  };

  if (root) {
    root.MESO_HISTORY_REPLAY = apiObj;
  }

  // Bind immediately if game.js already initialized MESO_API
  if (root && root.MESO_API) {
    bindRuntime(root.MESO_API);
  }

  // Also bind on game:init in case module loads before game.js
  if (root && root.MESO_BUS && typeof root.MESO_BUS.on === 'function') {
    root.MESO_BUS.on('game:init', function () {
      bindRuntime(root.MESO_API);
    });
  }

  if (root && root.MESO_MODULES && typeof root.MESO_MODULES.register === 'function') {
    root.MESO_MODULES.register('history-replay', apiObj);
  }
})(typeof window !== 'undefined' ? window : globalThis);
