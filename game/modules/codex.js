/* Mesozoic Evolution - Persistent Codex, Meta-Progression & Achievements Module
 * Exposes window.MESO_CODEX and registers as 'codex' on window.MESO_MODULES.
 * Headless-safe: all DOM mounting is guarded for Node VM environments.
 */
(function (root) {
  'use strict';

  var STORAGE_KEY = 'meso.codex.v1';
  var START_MA = 228.0;
  var MAX_HISTORY = 20;

  var CLADE_NAMES = {
    thero: '兽脚亚目',
    ornith: '鸟臀目',
    sauro: '蜥脚形类',
    pseudo: '假鳄类',
    ptero: '翼龙目',
    mammal: '哺乳形类'
  };

  var ENDING_CATALOG = [
    {
      id: 'kpg_survivor',
      title: '度过了 K-Pg 大灭绝',
      desc: '从三叠纪延续至白垩纪末，熬过小行星撞击的漫长寒冬。'
    },
    {
      id: 'time_survivor',
      title: '活到了 66 Ma',
      desc: '穿越一亿六千万年地质岁月，活到了白垩纪的尽头。'
    },
    {
      id: 'civ_spark',
      title: '文明的火种',
      desc: '累积文化、建立定居并掌握足够知识，留下延续文明的可能。'
    },
    {
      id: 'deflected',
      title: '劫后余生',
      desc: '启动行星防御推偏陨石，在漫长灾后余波中守望星空。'
    },
    {
      id: 'prevented',
      title: '陨石没有撞击',
      desc: '以深空拦截改写撞击轨道，却在庆典之夜迎来意料之外的黑雨。'
    },
    {
      id: 'ascended',
      title: '无尽的尾声',
      desc: '将文明的记忆与乐曲送入无垠宇宙，为中生代画上寂静终曲。'
    },
    {
      id: 'kpg_extinct',
      title: '在 K-Pg 的尘埃中倒下',
      desc: '光照遮蔽与酸雨席卷全球，最后一个个体倒在撞击纪元。'
    },
    {
      id: 'extinct',
      title: '物种灭绝',
      desc: '在气候剧变、竞争挤压或种群崩溃中退出了中生代舞台。'
    }
  ];

  var ACHIEVEMENTS = [
    {
      id: 'first_evolve',
      steamId: 'ACH_FIRST_EVOLVE',
      cat: 'evo',
      title: '首次进化',
      desc: '购买第一个演化节点，迈出适应中生代的第一步。'
    },
    {
      id: 'first_expand',
      steamId: 'ACH_FIRST_EXPAND',
      cat: 'geo',
      title: '跨区迁徙',
      desc: '将种群扩张到新的地理区域，建立第二处栖息地。'
    },
    {
      id: 'take_flight',
      steamId: 'ACH_TAKE_FLIGHT',
      cat: 'evo',
      title: '飞向蓝天',
      desc: '演化出动力飞行或空中捕食能力，征服中生代的天空。'
    },
    {
      id: 'triassic_survivor',
      steamId: 'ACH_TRIASSIC_SURVIVOR',
      cat: 'crisis',
      title: '三叠纪幸存者',
      desc: '熬过三叠纪末大灭绝，带领物种踏入侏罗纪。'
    },
    {
      id: 'jurassic_survivor',
      steamId: 'ACH_JURASSIC_SURVIVOR',
      cat: 'crisis',
      title: '侏罗纪幸存者',
      desc: '穿越侏罗纪末气候转变，进入白垩纪生态舞台。'
    },
    {
      id: 'cretaceous_survivor',
      steamId: 'ACH_CRETACEOUS_SURVIVOR',
      cat: 'crisis',
      title: '白垩纪幸存者',
      desc: '跨越一亿六千万年演化长河，成功延续至中生代尽头。'
    },
    {
      id: 'kpg_witness',
      steamId: 'ACH_KPG_WITNESS',
      cat: 'crisis',
      title: '极盛之寂灭',
      desc: '直面并亲历白垩纪末小行星撞击大灭绝。'
    },
    {
      id: 'star_ascension',
      steamId: 'ACH_STAR_ASCENSION',
      cat: 'civ',
      title: '星海飞升',
      desc: '达成飞升终局，将承载文明记忆的计算体送出大气层。'
    },
    {
      id: 'planet_defender',
      steamId: 'ACH_PLANET_DEFENDER',
      cat: 'civ',
      title: '行星护盾',
      desc: '通过行星防御或深空拦截改写末日陨石的轨迹。'
    },
    {
      id: 'civ_spark',
      steamId: 'ACH_CIV_SPARK',
      cat: 'civ',
      title: '文明曙光',
      desc: '踏上文明演化路线，点燃工具、语言与知识的火种。'
    },
    {
      id: 'ornith_shield',
      steamId: 'ACH_ORNITH_SHIELD',
      cat: 'clade',
      title: '鸟臀之盾',
      desc: '以鸟臀目支系熬过一次大灭绝或走完中生代历程。'
    },
    {
      id: 'titan_shadow',
      steamId: 'ACH_TITAN_SHADOW',
      cat: 'clade',
      title: '泰坦巨影',
      desc: '演化至巨型或超巨型体型，或以蜥脚形类立足中生代。'
    },
    {
      id: 'three_clades',
      steamId: 'ACH_THREE_CLADES',
      cat: 'clade',
      title: '三支大满贯',
      desc: '分别启用兽脚亚目、鸟臀目与蜥脚形类三大演化支系。'
    },
    {
      id: 'apex_empire',
      steamId: 'ACH_APEX_EMPIRE',
      cat: 'geo',
      title: '大陆霸主',
      desc: '单局同时占据 8 个及以上地理区域。'
    },
    {
      id: 'population_boom',
      steamId: 'ACH_POPULATION_BOOM',
      cat: 'geo',
      title: '百万生灵',
      desc: '单局物种总个体数量突破 100 万。'
    },
    {
      id: 'burrow_refuge',
      steamId: 'ACH_BURROW_REFUGE',
      cat: 'crisis',
      title: '地穴余生',
      desc: '在大灭绝期间选择避难所策略并成功存活下来。'
    },
    {
      id: 'iron_will',
      steamId: 'ACH_IRON_WILL',
      cat: 'crisis',
      title: '正面抗衡',
      desc: '在大灭绝期间正面应对危机并成功延续血脉。'
    },
    {
      id: 'master_evolver',
      steamId: 'ACH_MASTER_EVOLVER',
      cat: 'evo',
      title: '演化宗师',
      desc: '单局累计拥有 25 个及以上演化节点。'
    },
    {
      id: 'four_star_legend',
      steamId: 'ACH_FOUR_STAR_LEGEND',
      cat: 'mastery',
      title: '四星传奇',
      desc: '在单局结算中取得满分 4 星的生存与疆域评价。'
    },
    {
      id: 'extinction_challenger',
      steamId: 'ACH_EXTINCTION_CHALLENGER',
      cat: 'mastery',
      title: '严苛生还',
      desc: '在严苛灭绝难度下活过中生代并赢得胜利。'
    }
  ];

  var ACH_BY_ID = Object.create(null);
  for (var ai = 0; ai < ACHIEVEMENTS.length; ai++) {
    ACH_BY_ID[ACHIEVEMENTS[ai].id] = ACHIEVEMENTS[ai];
  }

  var memStore = Object.create(null);

  function storeGet(key) {
    try {
      if (root.MESO_STORAGE && typeof root.MESO_STORAGE.getItem === 'function') {
        return root.MESO_STORAGE.getItem(key);
      }
    } catch (_) {}
    try {
      if (root.localStorage && typeof root.localStorage.getItem === 'function') {
        return root.localStorage.getItem(key);
      }
    } catch (_) {}
    return Object.prototype.hasOwnProperty.call(memStore, key) ? memStore[key] : null;
  }

  function storeSet(key, val) {
    var str = String(val);
    memStore[key] = str;
    try {
      if (root.MESO_STORAGE && typeof root.MESO_STORAGE.setItem === 'function') {
        root.MESO_STORAGE.setItem(key, str);
        return;
      }
    } catch (_) {}
    try {
      if (root.localStorage && typeof root.localStorage.setItem === 'function') {
        root.localStorage.setItem(key, str);
      }
    } catch (_) {}
  }

  function tr(key, fallback, vars) {
    var out = null;
    try {
      if (root.MESO_I18N && typeof root.MESO_I18N.t === 'function') {
        var r1 = root.MESO_I18N.t(key, vars);
        if (typeof r1 === 'string' && r1 && r1 !== key) out = r1;
      } else if (root.MESO_API && typeof root.MESO_API.t === 'function') {
        var r2 = root.MESO_API.t(key, fallback, vars);
        if (typeof r2 === 'string' && r2 && r2 !== key) out = r2;
      }
    } catch (_) {}
    if (out == null) out = fallback;
    if (vars && typeof out === 'string') {
      out = out.replace(/\{([a-zA-Z0-9_]+)\}/g, function (_, k) {
        return Object.prototype.hasOwnProperty.call(vars, k) ? String(vars[k]) : '{' + k + '}';
      });
    }
    return out;
  }

  function hasRealDom() {
    return typeof document !== 'undefined' &&
      !!document &&
      !!document.body &&
      document.body.nodeType === 1 &&
      typeof document.createElement === 'function' &&
      typeof document.body.appendChild === 'function';
  }

  function escapeHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function emptyData() {
    return {
      version: 1,
      runsStarted: 0,
      runsCompleted: 0,
      runsWon: 0,
      playedClades: [],
      wonClades: [],
      bestPeakPop: 0,
      longestSurvivalMa: 0,
      lowestMaReached: START_MA,
      maxRegions: 0,
      bestStars: 0,
      totalNodesBought: 0,
      totalExpansions: 0,
      discoveredMilestones: [],
      unlockedEndings: Object.create(null),
      achievements: Object.create(null),
      history: []
    };
  }

  function loadData() {
    var d = emptyData();
    var raw = storeGet(STORAGE_KEY);
    if (!raw || typeof raw !== 'string') return d;
    try {
      var p = JSON.parse(raw);
      if (!p || typeof p !== 'object') return d;
      var nums = ['runsStarted', 'runsCompleted', 'runsWon', 'bestPeakPop', 'longestSurvivalMa', 'maxRegions', 'bestStars', 'totalNodesBought', 'totalExpansions'];
      for (var i = 0; i < nums.length; i++) {
        var k = nums[i];
        if (typeof p[k] === 'number' && isFinite(p[k]) && p[k] >= 0) d[k] = p[k];
      }
      if (typeof p.lowestMaReached === 'number' && isFinite(p.lowestMaReached)) {
        d.lowestMaReached = Math.max(0, Math.min(START_MA, p.lowestMaReached));
      }
      if (Array.isArray(p.playedClades)) {
        d.playedClades = p.playedClades.filter(function (x) { return typeof x === 'string' && x; });
      }
      if (Array.isArray(p.wonClades)) {
        d.wonClades = p.wonClades.filter(function (x) { return typeof x === 'string' && x; });
      }
      if (Array.isArray(p.discoveredMilestones)) {
        d.discoveredMilestones = p.discoveredMilestones.filter(function (x) { return typeof x === 'string' && x; });
      }
      if (p.unlockedEndings && typeof p.unlockedEndings === 'object') {
        var ek = Object.keys(p.unlockedEndings);
        for (var e = 0; e < ek.length; e++) {
          var eid = ek[e];
          if (p.unlockedEndings[eid] && typeof p.unlockedEndings[eid] === 'object') {
            d.unlockedEndings[eid] = Object.assign({}, p.unlockedEndings[eid]);
          }
        }
      }
      if (p.achievements && typeof p.achievements === 'object') {
        var ak = Object.keys(p.achievements);
        for (var a = 0; a < ak.length; a++) {
          var aid = ak[a];
          if (ACH_BY_ID[aid] && p.achievements[aid] && typeof p.achievements[aid] === 'object') {
            d.achievements[aid] = Object.assign({}, p.achievements[aid]);
          }
        }
      }
      if (Array.isArray(p.history)) {
        d.history = p.history.slice(0, MAX_HISTORY);
      }
    } catch (_) {}
    return d;
  }

  var data = loadData();
  var runCtx = {
    clade: 'thero',
    peakPop: 0,
    maxRegions: 0,
    startMa: START_MA
  };
  var modalOpen = false;
  var activeTab = 'achievements';
  var unsubs = [];
  var backdropEl = null;
  var toastWrapEl = null;
  var dockBtnEl = null;
  var keyHandler = null;
  var toastQueue = [];
  var toastTimer = null;
  var destroyed = false;

  function persist() {
    try {
      var plain = {
        version: 1,
        runsStarted: data.runsStarted,
        runsCompleted: data.runsCompleted,
        runsWon: data.runsWon,
        playedClades: data.playedClades,
        wonClades: data.wonClades,
        bestPeakPop: data.bestPeakPop,
        longestSurvivalMa: data.longestSurvivalMa,
        lowestMaReached: data.lowestMaReached,
        maxRegions: data.maxRegions,
        bestStars: data.bestStars,
        totalNodesBought: data.totalNodesBought,
        totalExpansions: data.totalExpansions,
        discoveredMilestones: data.discoveredMilestones,
        unlockedEndings: Object.assign({}, data.unlockedEndings),
        achievements: Object.assign({}, data.achievements),
        history: data.history
      };
      storeSet(STORAGE_KEY, JSON.stringify(plain));
    } catch (_) {}
  }

  function emit(ev, payload) {
    if (root.MESO_BUS && typeof root.MESO_BUS.emit === 'function') {
      root.MESO_BUS.emit(ev, payload);
    }
  }

  function addUnique(arr, val) {
    if (typeof val !== 'string' || !val) return false;
    if (arr.indexOf(val) >= 0) return false;
    arr.push(val);
    return true;
  }

  function recordMilestone(id) {
    if (addUnique(data.discoveredMilestones, id)) {
      persist();
    }
  }

  function recordClade(cladeId) {
    if (!cladeId || typeof cladeId !== 'string') return;
    runCtx.clade = cladeId;
    var added = addUnique(data.playedClades, cladeId);
    if (added) persist();
    if (
      data.playedClades.indexOf('thero') >= 0 &&
      data.playedClades.indexOf('ornith') >= 0 &&
      data.playedClades.indexOf('sauro') >= 0
    ) {
      unlockAchievement('three_clades', { clade: cladeId });
    }
  }

  function recordPopAndRegions(pop, regCount, ma) {
    var dirty = false;
    if (typeof pop === 'number' && isFinite(pop) && pop > 0) {
      if (pop > runCtx.peakPop) runCtx.peakPop = pop;
      if (pop > data.bestPeakPop) {
        data.bestPeakPop = Math.round(pop);
        dirty = true;
      }
      if (pop >= 1000000) {
        unlockAchievement('population_boom', { clade: runCtx.clade, ma: ma });
      }
    }
    if (typeof regCount === 'number' && isFinite(regCount) && regCount > 0) {
      if (regCount > runCtx.maxRegions) runCtx.maxRegions = regCount;
      if (regCount > data.maxRegions) {
        data.maxRegions = regCount;
        dirty = true;
      }
      if (regCount >= 8) {
        unlockAchievement('apex_empire', { clade: runCtx.clade, ma: ma });
      }
    }
    if (typeof ma === 'number' && isFinite(ma)) {
      var clampedMa = Math.max(0, Math.min(START_MA, ma));
      if (clampedMa < data.lowestMaReached) {
        data.lowestMaReached = Number(clampedMa.toFixed(2));
        dirty = true;
      }
      var span = Number(Math.max(0, runCtx.startMa - clampedMa).toFixed(2));
      if (span > data.longestSurvivalMa) {
        data.longestSurvivalMa = span;
        dirty = true;
      }
    }
    if (dirty) persist();
  }

  function syncFromGameState() {
    try {
      if (root.MESO_API && typeof root.MESO_API.getState === 'function') {
        var gs = root.MESO_API.getState();
        if (gs) {
          recordPopAndRegions(gs.totalN, Array.isArray(gs.regions) ? gs.regions.length : 0, gs.ma);
          if (gs.clade) recordClade(gs.clade);
        }
      }
    } catch (_) {}
  }

  function isExtinctionDifficulty() {
    try {
      if (root.MESO_DIFFICULTY && typeof root.MESO_DIFFICULTY.getActive === 'function') {
        var active = root.MESO_DIFFICULTY.getActive();
        if (active && active.id === 'extinction') return true;
        if (active && active.modifiers && active.modifiers.crisisSeverityMul >= 1.25 && active.modifiers.mvpMul >= 1.25) {
          return true;
        }
      }
    } catch (_) {}
    try {
      if (root.MESO_API && typeof root.MESO_API.getDifficultyModifiers === 'function') {
        var mods = root.MESO_API.getDifficultyModifiers();
        if (mods && mods.crisisSeverityMul >= 1.25 && mods.mvpMul >= 1.25) return true;
      }
    } catch (_) {}
    return false;
  }

  function classifyEnding(payload) {
    if (!payload) return { id: 'extinct', title: '物种灭绝' };
    if (payload.ascended) return { id: 'ascended', title: payload.title || '无尽的尾声' };
    if (payload.prevented) return { id: 'prevented', title: payload.title || '陨石没有撞击' };
    if (payload.deflected) return { id: 'deflected', title: payload.title || '劫后余生' };
    if (payload.civ) return { id: 'civ_spark', title: payload.title || '文明的火种' };
    if (payload.win) {
      if (payload.survivedKpg) {
        return { id: 'kpg_survivor', title: payload.title || '度过了 K-Pg 大灭绝' };
      }
      var standardTitle = payload.title === '活到了 66 Ma' || !payload.title;
      if (!standardTitle && payload.clade && payload.clade !== 'thero') {
        return { id: 'clade_' + payload.clade, title: payload.title };
      }
      return { id: 'time_survivor', title: payload.title || '活到了 66 Ma' };
    }
    if ((payload.ma != null && payload.ma <= 66.3) || (payload.title && payload.title.indexOf('K') >= 0)) {
      return { id: 'kpg_extinct', title: payload.title || '在 K-Pg 的尘埃中倒下' };
    }
    return { id: 'extinct', title: payload.title || '物种灭绝' };
  }

  function formatAchievement(def) {
    var rec = data.achievements[def.id] || null;
    return {
      id: def.id,
      steamId: def.steamId,
      cat: def.cat,
      title: tr('codex.ach.' + def.id + '.title', def.title),
      desc: tr('codex.ach.' + def.id + '.desc', def.desc),
      unlocked: !!rec,
      unlockedAt: rec ? rec.unlockedAt : null,
      clade: rec ? rec.clade : null,
      ma: rec ? rec.ma : null
    };
  }

  function unlockAchievement(id, ctx) {
    var def = ACH_BY_ID[id];
    if (!def) return false;
    if (data.achievements[id]) return false;

    var clade = (ctx && ctx.clade) || runCtx.clade || 'thero';
    var ma = (ctx && typeof ctx.ma === 'number' && isFinite(ctx.ma)) ? Number(ctx.ma.toFixed(1)) : null;
    data.achievements[id] = {
      unlockedAt: Date.now(),
      clade: clade,
      ma: ma
    };
    persist();

    var achObj = formatAchievement(def);
    try {
      if (root.MESO_DESKTOP && typeof root.MESO_DESKTOP.unlockAchievement === 'function') {
        root.MESO_DESKTOP.unlockAchievement(def.steamId);
      }
    } catch (_) {}

    enqueueToast(achObj);
    if (modalOpen) renderModal();
    emit('codex:achievement', { achievement: achObj, profile: getProfile() });
    emit('codex:update', { reason: 'achievement', id: id, profile: getProfile() });
    return true;
  }

  function getAchievements() {
    var list = [];
    for (var i = 0; i < ACHIEVEMENTS.length; i++) {
      list.push(formatAchievement(ACHIEVEMENTS[i]));
    }
    return list;
  }

  function getEndings() {
    var seen = Object.create(null);
    var out = [];
    for (var i = 0; i < ENDING_CATALOG.length; i++) {
      var item = ENDING_CATALOG[i];
      var rec = data.unlockedEndings[item.id] || null;
      seen[item.id] = true;
      out.push({
        id: item.id,
        title: tr('codex.ending.' + item.id + '.title', rec && rec.title ? rec.title : item.title),
        desc: tr('codex.ending.' + item.id + '.desc', item.desc),
        unlocked: !!rec,
        count: rec ? rec.count : 0,
        clade: rec ? rec.clade : null,
        stars: rec ? rec.stars : 0,
        firstAt: rec ? rec.firstAt : null,
        lastAt: rec ? rec.lastAt : null
      });
    }
    var extraKeys = Object.keys(data.unlockedEndings);
    for (var j = 0; j < extraKeys.length; j++) {
      var eid = extraKeys[j];
      if (seen[eid]) continue;
      var ex = data.unlockedEndings[eid];
      out.push({
        id: eid,
        title: ex.title || eid,
        desc: tr('codex.ending.extra.desc', '专属支系结局记录。'),
        unlocked: true,
        count: ex.count || 1,
        clade: ex.clade || null,
        stars: ex.stars || 0,
        firstAt: ex.firstAt || null,
        lastAt: ex.lastAt || null
      });
    }
    return out;
  }

  function getProfile() {
    var achIds = Object.keys(data.achievements);
    var endingIds = Object.keys(data.unlockedEndings);
    return {
      runsStarted: data.runsStarted,
      runsCompleted: data.runsCompleted,
      runsWon: data.runsWon,
      playedClades: data.playedClades.slice(),
      wonClades: data.wonClades.slice(),
      bestPeakPop: data.bestPeakPop,
      longestSurvivalMa: data.longestSurvivalMa,
      lowestMaReached: data.lowestMaReached,
      maxRegions: data.maxRegions,
      bestStars: data.bestStars,
      totalNodesBought: data.totalNodesBought,
      totalExpansions: data.totalExpansions,
      discoveredMilestones: data.discoveredMilestones.slice(),
      unlockedAchievements: achIds,
      unlockedAchievementCount: achIds.length,
      totalAchievements: ACHIEVEMENTS.length,
      unlockedEndings: endingIds,
      unlockedEndingCount: endingIds.length,
      totalEndings: Math.max(ENDING_CATALOG.length, endingIds.length),
      history: data.history.map(function (h) { return Object.assign({}, h); })
    };
  }

  function reset() {
    data = emptyData();
    runCtx = { clade: 'thero', peakPop: 0, maxRegions: 0, startMa: START_MA };
    persist();
    if (modalOpen) renderModal();
    emit('codex:reset', { profile: getProfile() });
    emit('codex:update', { reason: 'reset', profile: getProfile() });
    return getProfile();
  }

  function formatPop(n) {
    if (!n || n <= 0) return '0';
    if (n >= 100000000) return (n / 100000000).toFixed(2) + ' 亿';
    if (n >= 10000) return (n / 10000).toFixed(1) + ' 万';
    return String(Math.round(n));
  }

  function cladeLabel(id) {
    return tr('clade.' + id + '.name', CLADE_NAMES[id] || id);
  }

  function ensureDock() {
    if (!hasRealDom()) return null;
    var dock = document.querySelector('.meso-mod-dock');
    if (!dock) {
      dock = document.createElement('div');
      dock.className = 'meso-mod-dock';
      dock.setAttribute('role', 'toolbar');
      dock.setAttribute('aria-label', '扩展功能');
      document.body.appendChild(dock);
    }
    return dock;
  }

  function mountDom() {
    if (!hasRealDom() || destroyed) return;
    try {
      if (!toastWrapEl) {
        toastWrapEl = document.createElement('div');
        toastWrapEl.className = 'meso-mod-ach-toast-wrap';
        toastWrapEl.setAttribute('aria-live', 'polite');
        document.body.appendChild(toastWrapEl);
      }
      if (!backdropEl) {
        backdropEl = document.createElement('div');
        backdropEl.className = 'meso-mod-modal-backdrop meso-mod-codex-backdrop';
        backdropEl.setAttribute('role', 'dialog');
        backdropEl.setAttribute('aria-modal', 'true');
        backdropEl.setAttribute('aria-hidden', 'true');
        backdropEl.addEventListener('click', function (ev) {
          if (ev.target === backdropEl) closeModal();
        });
        document.body.appendChild(backdropEl);
      }
      var dock = ensureDock();
      if (dock && !dockBtnEl) {
        dockBtnEl = document.createElement('button');
        dockBtnEl.type = 'button';
        dockBtnEl.className = 'meso-mod-dock-btn';
        dockBtnEl.setAttribute('data-meso-mod', 'codex');
        dockBtnEl.title = tr('codex.openTitle', '打开演化档案与成就图录');
        dockBtnEl.textContent = tr('dock.codex', '图录');
        dockBtnEl.addEventListener('click', function () {
          if (modalOpen) closeModal();
          else openModal();
        });
        dock.appendChild(dockBtnEl);
      }
      if (!keyHandler && typeof document.addEventListener === 'function') {
        keyHandler = function (ev) {
          if (modalOpen && ev && ev.key === 'Escape') {
            closeModal();
          }
        };
        document.addEventListener('keydown', keyHandler);
      }
    } catch (_) {}
  }

  function enqueueToast(ach) {
    if (!hasRealDom()) return;
    mountDom();
    toastQueue.push(ach);
    if (!toastTimer) showNextToast();
  }

  function showNextToast() {
    if (!hasRealDom() || !toastWrapEl) {
      toastQueue = [];
      toastTimer = null;
      return;
    }
    if (!toastQueue.length) {
      toastTimer = null;
      return;
    }
    var ach = toastQueue.shift();
    var el = document.createElement('div');
    el.className = 'meso-mod-ach-toast';
    el.innerHTML =
      '<div class="meso-mod-ach-toast-ic">★</div>' +
      '<div class="meso-mod-ach-toast-body">' +
        '<div class="meso-mod-ach-toast-k">' + escapeHtml(tr('codex.achievementUnlocked', '成就解锁')) + '</div>' +
        '<div class="meso-mod-ach-toast-t">' + escapeHtml(ach.title) + '</div>' +
        '<div class="meso-mod-ach-toast-d">' + escapeHtml(ach.desc) + '</div>' +
      '</div>';
    el.addEventListener('click', function () {
      openModal('achievements');
    });
    toastWrapEl.innerHTML = '';
    toastWrapEl.appendChild(el);
    toastTimer = root.setTimeout(function () {
      if (el.parentNode) {
        try { el.parentNode.removeChild(el); } catch (_) {}
      }
      toastTimer = null;
      if (toastQueue.length) showNextToast();
    }, 4200);
  }

  function openModal(tab) {
    if (tab === 'overview' || tab === 'achievements' || tab === 'endings') {
      activeTab = tab;
    }
    modalOpen = true;
    try {
      if (root.MESO_API && typeof root.MESO_API.holdFor === 'function') {
        root.MESO_API.holdFor('codex');
      }
    } catch (_) {}
    if (hasRealDom()) {
      mountDom();
      renderModal();
    }
    emit('codex:modal', { open: true, tab: activeTab });
    return true;
  }

  function closeModal() {
    if (!modalOpen) return false;
    modalOpen = false;
    try {
      if (root.MESO_API && typeof root.MESO_API.releaseFrom === 'function') {
        root.MESO_API.releaseFrom('codex');
      }
    } catch (_) {}
    if (hasRealDom() && backdropEl) {
      backdropEl.classList.remove('is-open');
      backdropEl.setAttribute('aria-hidden', 'true');
    }
    if (dockBtnEl) dockBtnEl.classList.remove('is-active');
    emit('codex:modal', { open: false, tab: activeTab });
    return true;
  }

  function renderModal() {
    if (!hasRealDom() || !backdropEl) return;
    if (dockBtnEl) {
      dockBtnEl.textContent = tr('dock.codex', '图录');
      dockBtnEl.classList.toggle('is-active', modalOpen);
    }
    backdropEl.classList.toggle('is-open', modalOpen);
    backdropEl.setAttribute('aria-hidden', modalOpen ? 'false' : 'true');
    if (!modalOpen) return;

    var prof = getProfile();
    var achs = getAchievements();
    var ends = getEndings();

    var bodyHtml = '';
    if (activeTab === 'overview') {
      var cladesHtml = ['thero', 'ornith', 'sauro'].map(function (cid) {
        var played = prof.playedClades.indexOf(cid) >= 0;
        var won = prof.wonClades.indexOf(cid) >= 0;
        var tag = won ? tr('codex.cladeWon', '已通关') : played ? tr('codex.cladePlayed', '已体验') : tr('codex.cladeLocked', '未启程');
        return '<div class="meso-mod-chip' + (won ? ' is-gold' : played ? ' is-on' : '') + '">' +
          '<span>' + escapeHtml(cladeLabel(cid)) + '</span>' +
          '<em>' + escapeHtml(tag) + '</em>' +
        '</div>';
      }).join('');

      var milesHtml = prof.discoveredMilestones.length
        ? prof.discoveredMilestones.map(function (m) {
            return '<span class="meso-mod-tag">' + escapeHtml(m) + '</span>';
          }).join('')
        : '<div class="meso-mod-empty">' + escapeHtml(tr('codex.noMilestones', '尚未记录演化里程碑。')) + '</div>';

      bodyHtml =
        '<div class="meso-mod-stat-grid">' +
          statCard(tr('codex.stat.runs', '完成局数'), prof.runsCompleted + ' / ' + prof.runsWon + ' 胜') +
          statCard(tr('codex.stat.survival', '最长生存跨度'), prof.longestSurvivalMa.toFixed(1) + ' Myr') +
          statCard(tr('codex.stat.peakPop', '历史峰值种群'), formatPop(prof.bestPeakPop)) +
          statCard(tr('codex.stat.maxRegions', '最大占区规模'), prof.maxRegions + ' 区') +
          statCard(tr('codex.stat.ach', '成就进度'), prof.unlockedAchievementCount + ' / ' + prof.totalAchievements) +
          statCard(tr('codex.stat.endings', '结局收录'), prof.unlockedEndingCount + ' / ' + prof.totalEndings) +
        '</div>' +
        '<div class="meso-mod-sec-hd">' + escapeHtml(tr('codex.sec.clades', '演化支系足迹')) + '</div>' +
        '<div class="meso-mod-chip-row">' + cladesHtml + '</div>' +
        '<div class="meso-mod-sec-hd">' + escapeHtml(tr('codex.sec.milestones', '已发现演化里程碑')) + '</div>' +
        '<div class="meso-mod-tag-wrap">' + milesHtml + '</div>';
    } else if (activeTab === 'endings') {
      bodyHtml = '<div class="meso-mod-list">' + ends.map(function (e) {
        return '<div class="meso-mod-card' + (e.unlocked ? ' is-unlocked' : ' is-locked') + '">' +
          '<div class="meso-mod-card-top">' +
            '<b class="meso-mod-card-t">' + escapeHtml(e.title) + '</b>' +
            '<span class="meso-mod-card-st">' + (e.unlocked ? escapeHtml(tr('codex.unlockedCount', '达成 {n} 次', { n: e.count })) : escapeHtml(tr('codex.locked', '未解锁'))) + '</span>' +
          '</div>' +
          '<div class="meso-mod-card-d">' + escapeHtml(e.desc) + '</div>' +
        '</div>';
      }).join('') + '</div>';
    } else {
      bodyHtml = '<div class="meso-mod-ach-grid">' + achs.map(function (a) {
        var starHtml = a.unlocked
          ? '<span class="meso-mod-star-on">★</span> '
          : '<span class="meso-mod-star-off">★</span> ';
        return '<div class="meso-mod-card' + (a.unlocked ? ' is-unlocked' : ' is-locked') + '">' +
          '<div class="meso-mod-card-top">' +
            '<b class="meso-mod-card-t">' + starHtml + escapeHtml(a.title) + '</b>' +
            '<span class="meso-mod-card-st">' + escapeHtml(a.unlocked ? tr('codex.unlocked', '已解锁') : tr('codex.locked', '未解锁')) + '</span>' +
          '</div>' +
          '<div class="meso-mod-card-d">' + escapeHtml(a.desc) + '</div>' +
        '</div>';
      }).join('') + '</div>';
    }

    backdropEl.innerHTML =
      '<div class="meso-mod-sheet meso-mod-codex">' +
        '<div class="meso-mod-hd">' +
          '<div>' +
            '<div class="meso-mod-kicker">MESOZOIC ARCHIVE</div>' +
            '<h2 class="meso-mod-title">' + escapeHtml(tr('codex.title', '演化图录与成就档案')) + '</h2>' +
          '</div>' +
          '<button type="button" class="meso-mod-close" data-codex-close="1" title="' + escapeHtml(tr('codex.close', '关闭')) + '">×</button>' +
        '</div>' +
        '<div class="meso-mod-tabs">' +
          tabBtn('achievements', tr('codex.achievementsTab', '成就') + ' (' + prof.unlockedAchievementCount + '/' + prof.totalAchievements + ')') +
          tabBtn('endings', tr('codex.endingsTab', '结局') + ' (' + prof.unlockedEndingCount + '/' + prof.totalEndings + ')') +
          tabBtn('overview', tr('codex.statsTab', '统计档案')) +
        '</div>' +
        '<div class="meso-mod-body">' + bodyHtml + '</div>' +
        '<div class="meso-mod-foot">' +
          '<span class="meso-mod-foot-note">' + escapeHtml(tr('codex.footNote', '本地永久记录跨局成就与演化足迹')) + '</span>' +
          '<button type="button" class="meso-mod-btn meso-mod-btn-ghost" data-codex-close="1">' + escapeHtml(tr('codex.close', '关闭')) + '</button>' +
        '</div>' +
      '</div>';

    var closeBtns = backdropEl.querySelectorAll('[data-codex-close]');
    for (var c = 0; c < closeBtns.length; c++) {
      closeBtns[c].onclick = function () { closeModal(); };
    }
    var tabBtns = backdropEl.querySelectorAll('[data-codex-tab]');
    for (var t = 0; t < tabBtns.length; t++) {
      tabBtns[t].onclick = function () {
        activeTab = this.getAttribute('data-codex-tab') || 'achievements';
        renderModal();
      };
    }
  }

  function tabBtn(id, label) {
    return '<button type="button" class="meso-mod-tab' + (activeTab === id ? ' is-on' : '') + '" data-codex-tab="' + id + '">' + escapeHtml(label) + '</button>';
  }

  function statCard(label, value) {
    return '<div class="meso-mod-stat"><div class="meso-mod-stat-l">' + escapeHtml(label) + '</div><div class="meso-mod-stat-v">' + escapeHtml(value) + '</div></div>';
  }

  function bindBus() {
    var bus = root.MESO_BUS;
    if (!bus || typeof bus.on !== 'function') return;

    unsubs.push(bus.on('game:start', function (p) {
      var clade = (p && p.clade) || 'thero';
      var ma = (p && typeof p.ma === 'number' && isFinite(p.ma)) ? p.ma : START_MA;
      runCtx = { clade: clade, peakPop: 0, maxRegions: 1, startMa: ma };
      data.runsStarted += 1;
      recordClade(clade);
      recordPopAndRegions(0, 1, ma);
      syncFromGameState();
      persist();
      emit('codex:update', { reason: 'game:start', profile: getProfile() });
    }));

    unsubs.push(bus.on('frame:advance', function (p) {
      if (!p) return;
      if (p.clade) recordClade(p.clade);
      recordPopAndRegions(p.totalN, p.regions, p.ma);
      if (typeof p.ma === 'number' && isFinite(p.ma)) {
        if (p.ma <= 200.0) {
          recordMilestone('进入侏罗纪');
          unlockAchievement('triassic_survivor', { clade: p.clade, ma: p.ma });
        }
        if (p.ma <= 144.0) {
          recordMilestone('进入白垩纪');
          unlockAchievement('jurassic_survivor', { clade: p.clade, ma: p.ma });
        }
      }
    }));

    unsubs.push(bus.on('node:buy', function (p) {
      if (!p) return;
      var clade = p.clade || runCtx.clade;
      var ma = p.ma;
      var id = p.id || '';
      data.totalNodesBought += 1;
      persist();

      unlockAchievement('first_evolve', { clade: clade, ma: ma });

      if (id === '动力飞行' || id === '空中捕食') {
        recordMilestone('天空演化');
        unlockAchievement('take_flight', { clade: clade, ma: ma });
      }
      if (id === '巨型化' || id === '超巨型化') {
        recordMilestone('巨兽体型');
        unlockAchievement('titan_shadow', { clade: clade, ma: ma });
      }
      if (id === '飞升') {
        recordMilestone('星海飞升');
        unlockAchievement('star_ascension', { clade: clade, ma: ma });
      }
      if (id === '行星防御' || id === '深空拦截') {
        recordMilestone('天体防卫');
        unlockAchievement('planet_defender', { clade: clade, ma: ma });
      }
      if (
        (p.node && p.node.col === '文明') ||
        id === '工具使用' || id === '火种保存' || id === '文化累积' || id === '语言'
      ) {
        recordMilestone('文明初兴');
        unlockAchievement('civ_spark', { clade: clade, ma: ma });
      }
      if (typeof p.ownedCount === 'number' && p.ownedCount >= 25) {
        recordMilestone('演化丰富度');
        unlockAchievement('master_evolver', { clade: clade, ma: ma });
      }
    }));

    unsubs.push(bus.on('region:expand', function (p) {
      if (!p) return;
      var clade = p.clade || runCtx.clade;
      data.totalExpansions += 1;
      persist();
      unlockAchievement('first_expand', { clade: clade, ma: p.ma });
      recordPopAndRegions(0, p.regionsCount, p.ma);
      syncFromGameState();
    }));

    unsubs.push(bus.on('crisis:start', function (p) {
      if (!p) return;
      var clade = p.clade || runCtx.clade;
      if (p.id === 'kpg') {
        recordMilestone('亲历 K-Pg 撞击');
        unlockAchievement('kpg_witness', { clade: clade, ma: p.ma });
      }
    }));

    unsubs.push(bus.on('crisis:resolve', function (p) {
      if (!p) return;
      var clade = p.clade || runCtx.clade;
      var ma = p.ma;
      if (p.id) recordMilestone('度过' + (p.name || p.id));

      if (p.id === 'ete') {
        unlockAchievement('triassic_survivor', { clade: clade, ma: ma });
      } else if (p.id === 'jkle') {
        unlockAchievement('jurassic_survivor', { clade: clade, ma: ma });
      } else if (p.id === 'kpg') {
        unlockAchievement('kpg_witness', { clade: clade, ma: ma });
        unlockAchievement('cretaceous_survivor', { clade: clade, ma: ma });
      }

      if (p.mode === 'refuge') {
        unlockAchievement('burrow_refuge', { clade: clade, ma: ma });
      } else if (p.mode === 'hold') {
        unlockAchievement('iron_will', { clade: clade, ma: ma });
      }

      if (p.deflected || p.prevented) {
        recordMilestone('改写撞击');
        unlockAchievement('planet_defender', { clade: clade, ma: ma });
      }
      if (clade === 'ornith') {
        unlockAchievement('ornith_shield', { clade: clade, ma: ma });
      }
      if (clade === 'sauro') {
        unlockAchievement('titan_shadow', { clade: clade, ma: ma });
      }
    }));

    unsubs.push(bus.on('civ:milestone', function (p) {
      if (!p) return;
      var clade = p.clade || runCtx.clade;
      var ma = p.ma;
      if (p.kind === 'era' && typeof p.era === 'number' && p.era >= 1) {
        recordMilestone('文明纪元 ' + p.era);
        unlockAchievement('civ_spark', { clade: clade, ma: ma });
      } else if (p.kind === 'event' && p.title) {
        recordMilestone(p.title);
      } else if (p.kind === 'doom') {
        if (p.pick === 'c' || p.nodeId === '飞升') {
          unlockAchievement('star_ascension', { clade: clade, ma: ma });
        } else if (p.pick === 'a' || p.pick === 'b' || p.nodeId === '行星防御' || p.nodeId === '深空拦截') {
          unlockAchievement('planet_defender', { clade: clade, ma: ma });
        }
      }
    }));

    unsubs.push(bus.on('game:finish', function (p) {
      if (!p) return;
      var clade = p.clade || runCtx.clade || 'thero';
      var ma = typeof p.ma === 'number' && isFinite(p.ma) ? p.ma : START_MA;
      var win = !!p.win;
      var stars = typeof p.stars === 'number' && isFinite(p.stars) ? p.stars : 0;

      recordClade(clade);
      syncFromGameState();
      recordPopAndRegions(runCtx.peakPop, p.regions || 0, ma);

      data.runsCompleted += 1;
      if (win) {
        data.runsWon += 1;
        addUnique(data.wonClades, clade);
      }
      if (stars > data.bestStars) data.bestStars = stars;

      var ending = classifyEnding(p);
      var prev = data.unlockedEndings[ending.id];
      var now = Date.now();
      data.unlockedEndings[ending.id] = {
        id: ending.id,
        title: ending.title,
        clade: clade,
        ma: Number(ma.toFixed(1)),
        stars: Math.max(stars, prev ? (prev.stars || 0) : 0),
        count: (prev ? (prev.count || 0) : 0) + 1,
        firstAt: prev ? prev.firstAt : now,
        lastAt: now
      };

      var survivalMa = Number(Math.max(0, runCtx.startMa - ma).toFixed(1));
      data.history.unshift({
        clade: clade,
        win: win,
        endingId: ending.id,
        title: ending.title,
        ma: Number(ma.toFixed(1)),
        survivalMa: survivalMa,
        stars: stars,
        regions: p.regions || 0,
        peakPop: Math.round(runCtx.peakPop),
        ownedCount: Array.isArray(p.owned) ? p.owned.length : 0,
        finishedAt: now
      });
      if (data.history.length > MAX_HISTORY) data.history.length = MAX_HISTORY;
      persist();

      if (p.ascended) {
        recordMilestone('星海飞升');
        unlockAchievement('star_ascension', { clade: clade, ma: ma });
      }
      if (p.deflected || p.prevented) {
        recordMilestone('改写撞击');
        unlockAchievement('planet_defender', { clade: clade, ma: ma });
      }
      if (p.civ) {
        recordMilestone('文明传承');
        unlockAchievement('civ_spark', { clade: clade, ma: ma });
      }
      if (p.survivedKpg || p.deflected || p.prevented || ma <= 66.3) {
        unlockAchievement('kpg_witness', { clade: clade, ma: ma });
      }
      if (win && (p.survivedKpg || p.prevented || p.ascended || p.deflected || ma <= 66.1)) {
        recordMilestone('白垩纪幸存');
        unlockAchievement('cretaceous_survivor', { clade: clade, ma: ma });
      }
      if (win && stars >= 4) {
        unlockAchievement('four_star_legend', { clade: clade, ma: ma });
      }
      if (win && isExtinctionDifficulty()) {
        unlockAchievement('extinction_challenger', { clade: clade, ma: ma });
      }
      if (clade === 'ornith' && win) {
        unlockAchievement('ornith_shield', { clade: clade, ma: ma });
      }
      if (clade === 'sauro' && win) {
        unlockAchievement('titan_shadow', { clade: clade, ma: ma });
      }
      if (Array.isArray(p.owned)) {
        if (p.owned.length >= 25) {
          unlockAchievement('master_evolver', { clade: clade, ma: ma });
        }
        if (p.owned.indexOf('动力飞行') >= 0 || p.owned.indexOf('空中捕食') >= 0) {
          unlockAchievement('take_flight', { clade: clade, ma: ma });
        }
        if (p.owned.indexOf('巨型化') >= 0 || p.owned.indexOf('超巨型化') >= 0) {
          unlockAchievement('titan_shadow', { clade: clade, ma: ma });
        }
      }

      if (modalOpen) renderModal();
      emit('codex:update', { reason: 'game:finish', ending: ending, profile: getProfile() });
    }));

    unsubs.push(bus.on('i18n:change', function () {
      if (dockBtnEl) dockBtnEl.textContent = tr('dock.codex', '图录');
      if (modalOpen) renderModal();
    }));
    unsubs.push(bus.on('i18n:register', function () {
      if (dockBtnEl) dockBtnEl.textContent = tr('dock.codex', '图录');
      if (modalOpen) renderModal();
    }));
  }

  function destroy() {
    destroyed = true;
    for (var i = 0; i < unsubs.length; i++) {
      try { unsubs[i](); } catch (_) {}
    }
    unsubs = [];
    if (toastTimer) {
      try { root.clearTimeout(toastTimer); } catch (_) {}
      toastTimer = null;
    }
    if (keyHandler && hasRealDom()) {
      try { document.removeEventListener('keydown', keyHandler); } catch (_) {}
      keyHandler = null;
    }
    if (backdropEl && backdropEl.parentNode) {
      try { backdropEl.parentNode.removeChild(backdropEl); } catch (_) {}
    }
    if (toastWrapEl && toastWrapEl.parentNode) {
      try { toastWrapEl.parentNode.removeChild(toastWrapEl); } catch (_) {}
    }
    if (dockBtnEl && dockBtnEl.parentNode) {
      try { dockBtnEl.parentNode.removeChild(dockBtnEl); } catch (_) {}
    }
    backdropEl = null;
    toastWrapEl = null;
    dockBtnEl = null;
  }

  var api = {
    STORAGE_KEY: STORAGE_KEY,
    getProfile: getProfile,
    getAchievements: getAchievements,
    getEndings: getEndings,
    unlockAchievement: unlockAchievement,
    openModal: openModal,
    closeModal: closeModal,
    isModalOpen: function () { return modalOpen; },
    reset: reset,
    onChange: function (fn) {
      if (root.MESO_BUS && typeof root.MESO_BUS.on === 'function') {
        return root.MESO_BUS.on('codex:update', fn);
      }
      return function () {};
    },
    destroy: destroy
  };

  bindBus();
  if (hasRealDom()) {
    mountDom();
  } else if (typeof document !== 'undefined' && document && typeof document.addEventListener === 'function') {
    try {
      document.addEventListener('DOMContentLoaded', mountDom, { once: true });
    } catch (_) {}
  }

  root.MESO_CODEX = api;
  if (root.MESO_MODULES && typeof root.MESO_MODULES.register === 'function') {
    root.MESO_MODULES.register('codex', api);
  }
})(typeof window !== 'undefined' ? window : globalThis);
