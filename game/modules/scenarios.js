/* Mesozoic Evolution - Official Challenge Scenarios Module
 * Exposes window.MESO_SCENARIOS and registers as 'scenarios' on window.MESO_MODULES.
 * Headless-safe: all DOM operations are guarded for Node VM environments.
 */
(function (root) {
  'use strict';

  var STORAGE_KEY = 'meso.scenarios.v1';
  var DEFAULT_ID = 'standard';

  var FALLBACK_SCENARIOS = [
    {
      id: 'standard',
      official: false,
      order: 0,
      name: '标准中生代',
      enName: 'Standard Mesozoic',
      subtitle: '228–66 Ma 全史诗演化',
      era: '228–66 Ma',
      difficultyTag: '标准',
      difficultyLevel: 1,
      accent: 'cyan',
      summary: '完整经历三叠纪、侏罗纪与白垩纪 1.62 亿年板块漂移、生态竞逐与 5 场大灭绝筛选，自由构筑任意祖征基因谱。',
      rules: [
        '标准气候、海平面与植被分布，无额外全局环境偏移',
        '完整经历 5 场地质大灭绝，最终直面 66 Ma 小行星撞击',
        '支持全部类群、5 槽祖征基因谱与难度预设组合'
      ],
      modifiers: {}
    },
    {
      id: 'carnian_flood',
      official: true,
      order: 1,
      name: '卡尼期洪积暴雨',
      enName: 'Carnian Pluvial Deluge',
      subtitle: '超级季风与湿地疫潮',
      era: '228–66 Ma',
      difficultyTag: '挑战',
      difficultyLevel: 2,
      accent: 'cyan',
      summary: '持续数百万年的超级季风与洪积暴雨重塑大陆水文：内陆湿润化与雨林扩张带来丰沛进化潜能，但也引爆高烈度疫病与更猛烈的地质灾变。',
      rules: [
        '全球湿度大幅抬升（湿度偏移 +0.35，等效干旱度降低约 18%），森林与水生生境扩张',
        '慢性病与爆发性疫病压力提升至 1.45×',
        '进化点获取倍率 1.10×，大灭绝灾变烈度 1.10×'
      ],
      modifiers: {
        globalWetOffset: 0.35,
        diseaseMul: 1.45,
        epRateMul: 1.1,
        crisisSeverityMul: 1.1
      }
    },
    {
      id: 'archipelago',
      official: true,
      order: 2,
      name: '群岛侏儒与巨人',
      enName: 'Archipelago Dwarfs & Giants',
      subtitle: '高海面孤岛演化法则',
      era: '228–66 Ma',
      difficultyTag: '高难',
      difficultyLevel: 3,
      accent: 'amber',
      summary: '极高海平面将泛大陆切割成星罗棋布的岛链。海峡阻隔大幅抬高，重型巨兽受限于孤岛承载力瓶颈，小型物种则在海岸与岛屿迎来繁盛红利。',
      rules: [
        '海峡扩散阻隔强化至 1.65×（推荐选用岛屿筏漂、飞行或远洋分支）',
        '体重大于 500 kg 的巨兽承载力折减至 0.65×（岛屿侏儒化筛选）',
        '体重低于 25 kg 的小型物种获得 1.25× 孤岛与海岸承载力加成'
      ],
      modifiers: {
        seaBarrierMul: 1.65,
        giantMassPenaltyAboveKg: 500,
        giantPenaltyMul: 0.65,
        smallIslandBonusBelowKg: 25,
        smallBonusMul: 1.25
      }
    },
    {
      id: 'angiosperm_rev',
      official: true,
      order: 3,
      name: '被子植物换牙革命',
      enName: 'Angiosperm Dental Revolution',
      subtitle: '早白垩纪植物大更替',
      era: '228–66 Ma',
      difficultyTag: '挑战',
      difficultyLevel: 2,
      accent: 'moss',
      summary: '自 125 Ma 起被子植物席卷全球、迅速取代旧裸子植物群落。植食支系必须及时完成齿列升级、齿阵演化或拓宽食谱，否则将遭遇严重的取食效率崩塌。',
      rules: [
        '125 Ma 之后，缺少进阶咀嚼／齿阵／广食能力的植食支系取食效率降至 0.72×',
        '全程进化点获取倍率 1.08×，奖励提前布局白垩纪齿系更替',
        '对鸟臀目与蜥脚形类的中后期路线规划构成硬核考验'
      ],
      modifiers: {
        cretaceousHerbToothReqAfterMa: 125,
        epRateMul: 1.08
      }
    },
    {
      id: 'snowball_earth',
      official: true,
      order: 4,
      name: '永冬地球',
      enName: 'Snowball Mesozoic',
      subtitle: '超级冰室提前降临',
      era: '228–66 Ma',
      difficultyTag: '极难',
      difficultyLevel: 4,
      accent: 'ice',
      summary: '超级火山气溶胶与太阳辐射衰减锁死全球热收支，中生代全期均温骤降 6℃。高纬冰盖迅速推进，唯独毛羽隔热、内温代谢与耐寒支系能抢占冰原生态位。',
      rules: [
        '全时期全球地区气温偏移 −6.0℃，高纬寒冷与冰盖覆盖大幅扩张',
        '全程进化点获取倍率 1.12×，助你抢先演化隔热、恒温与耐寒性状',
        '推荐选用极夜恒温或广谱适应被动基因破局'
      ],
      modifiers: {
        globalTempOffsetC: -6.0,
        epRateMul: 1.12
      }
    },
    {
      id: 'no_impact',
      official: true,
      order: 5,
      name: '无陨石平行白垩纪',
      enName: 'No-Impact Parallel Cretaceous',
      subtitle: '失之交臂的希克苏鲁伯',
      era: '228–66 Ma',
      difficultyTag: '变体',
      difficultyLevel: 2,
      accent: 'gold',
      summary: '直径十公里的小行星在深空擦肩而过。没有 K-Pg 撞击清盘，各大中生代支系将在更严苛的最小种群淘汰线下展开纯粹的全球生态霸权与文明竞赛。',
      rules: [
        '取消 66 Ma K-Pg 小行星撞击危机（全程 4 场危机，66 Ma 直接按生态霸权结算）',
        '最小存活种群判定线提高至 1.15×，生态位挤压与种间淘汰更残酷',
        '常规地质危机烈度调整为 0.90×'
      ],
      modifiers: {
        disableKpgImpact: true,
        mvpMul: 1.15,
        crisisSeverityMul: 0.9
      }
    }
  ];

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

  function escapeHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function playSfx(name) {
    try {
      if (root.MESO_API && typeof root.MESO_API.getAudio === 'function') {
        var aud = root.MESO_API.getAudio();
        if (aud && aud.sfx && typeof aud.sfx.play === 'function') {
          aud.sfx.play(name);
        }
      }
    } catch (_) {}
  }

  function emit(ev, payload) {
    try {
      if (root.MESO_BUS && typeof root.MESO_BUS.emit === 'function') {
        root.MESO_BUS.emit(ev, payload);
      }
    } catch (_) {}
  }

  function round4(n) {
    return Math.round(n * 10000) / 10000;
  }

  function getRawCatalog() {
    if (
      root.MESO_SCENARIOS_DATA &&
      Array.isArray(root.MESO_SCENARIOS_DATA.scenarios) &&
      root.MESO_SCENARIOS_DATA.scenarios.length > 0
    ) {
      return root.MESO_SCENARIOS_DATA.scenarios;
    }
    return FALLBACK_SCENARIOS;
  }

  function findRawScenario(id) {
    var list = getRawCatalog();
    for (var i = 0; i < list.length; i++) {
      if (list[i] && list[i].id === id) return list[i];
    }
    return null;
  }

  function emptyState() {
    return {
      version: 1,
      activeId: DEFAULT_ID,
      records: Object.create(null)
    };
  }

  function sanitizeRecord(raw) {
    if (!raw || typeof raw !== 'object') return null;
    var played = (typeof raw.played === 'number' && isFinite(raw.played) && raw.played >= 0) ? Math.floor(raw.played) : 0;
    var wins = (typeof raw.wins === 'number' && isFinite(raw.wins) && raw.wins >= 0) ? Math.floor(raw.wins) : 0;
    var bestStars = (typeof raw.bestStars === 'number' && isFinite(raw.bestStars) && raw.bestStars >= 0) ? Math.min(5, Math.floor(raw.bestStars)) : 0;
    var bestMaxStars = (typeof raw.bestMaxStars === 'number' && isFinite(raw.bestMaxStars) && raw.bestMaxStars >= 4) ? Math.min(5, Math.floor(raw.bestMaxStars)) : 4;
    var bestMa = (typeof raw.bestMa === 'number' && isFinite(raw.bestMa)) ? Number(raw.bestMa.toFixed(1)) : null;
    var bestClade = (typeof raw.bestClade === 'string' && raw.bestClade) ? raw.bestClade : null;
    var lastAt = (typeof raw.lastAt === 'number' && isFinite(raw.lastAt)) ? raw.lastAt : null;
    return {
      played: played,
      wins: wins,
      bestStars: bestStars,
      bestMaxStars: bestMaxStars,
      bestMa: bestMa,
      bestClade: bestClade,
      lastAt: lastAt
    };
  }

  function loadState() {
    var st = emptyState();
    var raw = storeGet(STORAGE_KEY);
    if (!raw || typeof raw !== 'string') return st;
    try {
      var parsed = JSON.parse(raw);
      if (!parsed || typeof parsed !== 'object') return st;
      if (typeof parsed.activeId === 'string' && findRawScenario(parsed.activeId)) {
        st.activeId = parsed.activeId;
      }
      if (parsed.records && typeof parsed.records === 'object') {
        var keys = Object.keys(parsed.records);
        for (var i = 0; i < keys.length; i++) {
          var sid = keys[i];
          if (!findRawScenario(sid)) continue;
          var rec = sanitizeRecord(parsed.records[sid]);
          if (rec) st.records[sid] = rec;
        }
      }
    } catch (_) {}
    return st;
  }

  var state = loadState();
  var unsubs = [];
  var lastPickerCtx = null;
  var lastAppliedCrisisMul = 1;
  var applyingCrisisMod = false;
  var destroyed = false;

  function persist() {
    try {
      var plainRecords = {};
      var keys = Object.keys(state.records);
      for (var i = 0; i < keys.length; i++) {
        plainRecords[keys[i]] = Object.assign({}, state.records[keys[i]]);
      }
      storeSet(STORAGE_KEY, JSON.stringify({
        version: 1,
        activeId: state.activeId,
        records: plainRecords
      }));
    } catch (_) {}
  }

  function cloneRecord(id) {
    var rec = state.records[id];
    if (!rec) {
      return {
        played: 0,
        wins: 0,
        bestStars: 0,
        bestMaxStars: 4,
        bestMa: null,
        bestClade: null,
        lastAt: null
      };
    }
    return Object.assign({}, rec);
  }

  function enrichScenario(raw) {
    if (!raw) return null;
    var rec = cloneRecord(raw.id);
    return {
      id: raw.id,
      official: !!raw.official,
      order: typeof raw.order === 'number' ? raw.order : 0,
      name: tr('scenarios.' + raw.id + '.name', raw.name),
      enName: raw.enName || raw.id,
      subtitle: tr('scenarios.' + raw.id + '.subtitle', raw.subtitle || ''),
      era: raw.era || '228–66 Ma',
      difficultyTag: tr('scenarios.' + raw.id + '.difficultyTag', raw.difficultyTag || ''),
      difficultyLevel: typeof raw.difficultyLevel === 'number' ? raw.difficultyLevel : 1,
      accent: raw.accent || 'cyan',
      summary: tr('scenarios.' + raw.id + '.summary', raw.summary || ''),
      rules: Array.isArray(raw.rules) ? raw.rules.slice() : [],
      modifiers: Object.assign({}, raw.modifiers || {}),
      active: state.activeId === raw.id,
      record: rec
    };
  }

  function list() {
    var catalog = getRawCatalog();
    var out = [];
    for (var i = 0; i < catalog.length; i++) {
      out.push(enrichScenario(catalog[i]));
    }
    return out;
  }

  function get(id) {
    var raw = findRawScenario(id);
    return raw ? enrichScenario(raw) : null;
  }

  function getActiveId() {
    if (!findRawScenario(state.activeId)) {
      state.activeId = DEFAULT_ID;
    }
    return state.activeId;
  }

  function getActive() {
    return get(getActiveId()) || get(DEFAULT_ID);
  }

  function getModifiers(id) {
    var raw = findRawScenario(id || getActiveId());
    if (!raw || !raw.modifiers || typeof raw.modifiers !== 'object') return {};
    return Object.assign({}, raw.modifiers);
  }

  function getActiveModifiers() {
    return getModifiers(getActiveId());
  }

  function getRecord(id) {
    return cloneRecord(id);
  }

  function getRecords() {
    var out = {};
    var catalog = getRawCatalog();
    for (var i = 0; i < catalog.length; i++) {
      var sid = catalog[i].id;
      out[sid] = cloneRecord(sid);
    }
    return out;
  }

  function getOfficialWinCount() {
    var catalog = getRawCatalog();
    var count = 0;
    for (var i = 0; i < catalog.length; i++) {
      var sc = catalog[i];
      if (sc && sc.official && state.records[sc.id] && state.records[sc.id].wins > 0) {
        count++;
      }
    }
    return count;
  }

  /**
   * Synchronizes scenario-level crisisSeverityMul onto MESO_API difficulty
   * modifiers idempotently (reading base difficulty from MESO_DIFFICULTY when
   * available, or reversing lastAppliedCrisisMul when headless/standalone).
   */
  function applyScenarioCrisisModifier(modsOverride) {
    if (!root.MESO_API || typeof root.MESO_API.setDifficultyModifiers !== 'function') {
      return false;
    }
    var mods = (modsOverride && typeof modsOverride === 'object') ? modsOverride : getActiveModifiers();
    var scenMul = (typeof mods.crisisSeverityMul === 'number' && isFinite(mods.crisisSeverityMul))
      ? mods.crisisSeverityMul
      : 1;

    if (scenMul === 1 && lastAppliedCrisisMul === 1) {
      return true;
    }

    var base = null;
    try {
      if (root.MESO_DIFFICULTY && typeof root.MESO_DIFFICULTY.getActive === 'function') {
        var activeDiff = root.MESO_DIFFICULTY.getActive();
        if (activeDiff && activeDiff.modifiers) {
          base = Object.assign({}, activeDiff.modifiers);
        }
      }
    } catch (_) {}

    if (!base) {
      try {
        var cur = (typeof root.MESO_API.getDifficultyModifiers === 'function')
          ? root.MESO_API.getDifficultyModifiers()
          : { epRateMul: 1, crisisSeverityMul: 1, mvpMul: 1 };
        var prevMul = lastAppliedCrisisMul > 0 ? lastAppliedCrisisMul : 1;
        base = {
          epRateMul: cur.epRateMul,
          crisisSeverityMul: round4(cur.crisisSeverityMul / prevMul),
          mvpMul: cur.mvpMul
        };
      } catch (_) {
        base = { epRateMul: 1, crisisSeverityMul: 1, mvpMul: 1 };
      }
    }

    var nextCrisis = Math.max(0, Math.min(5, round4(base.crisisSeverityMul * scenMul)));
    lastAppliedCrisisMul = scenMul;
    applyingCrisisMod = true;
    try {
      root.MESO_API.setDifficultyModifiers({
        epRateMul: base.epRateMul,
        crisisSeverityMul: nextCrisis,
        mvpMul: base.mvpMul
      });
      applyingCrisisMod = false;
      return true;
    } catch (_) {
      applyingCrisisMod = false;
      return false;
    }
  }

  function applyDirectToGame(scenId) {
    var id = findRawScenario(scenId) ? scenId : DEFAULT_ID;
    var mods = getModifiers(id);
    if (root.MESO_API) {
      try {
        if (typeof root.MESO_API.setScenario === 'function') {
          root.MESO_API.setScenario(id);
        }
        if (typeof root.MESO_API.setRunModifiers === 'function') {
          var payload = Object.assign({ reset: true, scenario: id }, mods);
          delete payload.crisisSeverityMul;
          root.MESO_API.setRunModifiers(payload);
        }
      } catch (_) {}
      applyScenarioCrisisModifier(mods);
    }
    return id;
  }

  function setActive(id, opts) {
    var target = (typeof id === 'string' && findRawScenario(id)) ? id : null;
    if (!target) return null;
    var options = (opts && typeof opts === 'object') ? opts : {};
    state.activeId = target;
    if (options.persist !== false) {
      persist();
    }
    if (options.apply !== false) {
      if (root.MESO_GENES && typeof root.MESO_GENES.applyToGame === 'function') {
        try {
          root.MESO_GENES.applyToGame({ scenarioId: target });
        } catch (_) {
          applyDirectToGame(target);
        }
      } else {
        applyDirectToGame(target);
      }
    }
    var active = getActive();
    emit('scenarios:change', { id: target, scenario: active, modifiers: getActiveModifiers() });
    return active;
  }

  function recordFinish(payload) {
    if (!payload || typeof payload !== 'object') return null;
    var sid = (typeof payload.scenario === 'string' && findRawScenario(payload.scenario))
      ? payload.scenario
      : getActiveId();
    var rec = state.records[sid] || {
      played: 0,
      wins: 0,
      bestStars: 0,
      bestMaxStars: 4,
      bestMa: null,
      bestClade: null,
      lastAt: null
    };

    rec.played += 1;
    var win = !!payload.win;
    var stars = 0;
    if (typeof payload.stars5 === 'number' && isFinite(payload.stars5)) {
      stars = Math.max(stars, Math.floor(payload.stars5));
    }
    if (typeof payload.stars === 'number' && isFinite(payload.stars)) {
      stars = Math.max(stars, Math.floor(payload.stars));
    }
    stars = Math.max(0, Math.min(5, stars));

    var maxStars = Math.max(
      rec.bestMaxStars || 4,
      (typeof payload.maxStars === 'number' && isFinite(payload.maxStars)) ? Math.floor(payload.maxStars) : 4,
      stars > 4 ? 5 : 4
    );
    rec.bestMaxStars = Math.min(5, maxStars);

    if (win) {
      rec.wins += 1;
      if (stars >= rec.bestStars) {
        rec.bestStars = stars;
        if (typeof payload.clade === 'string' && payload.clade) {
          rec.bestClade = payload.clade;
        }
      }
    } else if (rec.wins === 0 && stars > rec.bestStars) {
      rec.bestStars = stars;
    }

    if (typeof payload.ma === 'number' && isFinite(payload.ma)) {
      var maRounded = Number(payload.ma.toFixed(1));
      if (rec.bestMa == null || maRounded < rec.bestMa) {
        rec.bestMa = maRounded;
      }
    }
    rec.lastAt = Date.now();
    state.records[sid] = rec;
    persist();

    var snap = cloneRecord(sid);
    emit('scenarios:record', { id: sid, win: win, stars: stars, record: snap });
    return snap;
  }

  function resetRecords() {
    state.records = Object.create(null);
    persist();
    emit('scenarios:reset', { activeId: state.activeId, records: getRecords() });
    return getRecords();
  }

  function reset() {
    state = emptyState();
    persist();
    setActive(DEFAULT_ID, { persist: false });
    return getActive();
  }

  function formatStarsHtml(stars, maxStars) {
    var total = Math.max(4, Math.min(5, maxStars || 4));
    var earned = Math.max(0, Math.min(total, stars || 0));
    var html = '';
    for (var i = 0; i < total; i++) {
      html += '<span class="' + (i < earned ? 'meso-gs-star-on' : 'meso-gs-star-off') + '">★</span>';
    }
    return html;
  }

  function readAttr(el, attrName, dataKey) {
    if (!el) return null;
    try {
      if (typeof el.getAttribute === 'function') {
        var v = el.getAttribute(attrName);
        if (v != null && v !== '') return String(v);
      }
    } catch (_) {}
    try {
      if (el.dataset && dataKey && el.dataset[dataKey] != null) {
        return String(el.dataset[dataKey]);
      }
    } catch (_) {}
    return null;
  }

  function renderPicker(ctx) {
    if (!ctx || !ctx.container) return false;
    lastPickerCtx = ctx;
    var container = ctx.container;
    var currentId = (typeof ctx.scenario === 'string' && findRawScenario(ctx.scenario))
      ? ctx.scenario
      : getActiveId();
    state.activeId = currentId;

    var items = list();
    var officialTotal = 0;
    for (var oi = 0; oi < items.length; oi++) {
      if (items[oi].official) officialTotal++;
    }
    var officialWins = getOfficialWinCount();

    var cardsHtml = items.map(function (sc) {
      var isOn = sc.id === currentId;
      var rec = sc.record;
      var won = rec.wins > 0;
      var medalHtml;
      if (won) {
        medalHtml =
          '<span class="meso-gs-medal is-won" title="最高通关评级">' +
            formatStarsHtml(rec.bestStars, rec.bestMaxStars) +
            '<em>已通关 ' + rec.wins + ' 次</em>' +
          '</span>';
      } else if (rec.played > 0) {
        medalHtml =
          '<span class="meso-gs-medal is-tried">' +
            '已尝试 ' + rec.played + ' 次' +
          '</span>';
      } else {
        medalHtml =
          '<span class="meso-gs-medal">' +
            escapeHtml(sc.official ? '未通关' : '标准战役') +
          '</span>';
      }

      var rulesHtml = sc.rules.map(function (r) {
        return '<li>' + escapeHtml(r) + '</li>';
      }).join('');

      return (
        '<div class="meso-gs-scen-card meso-gs-accent-' + escapeHtml(sc.accent) +
          (isOn ? ' is-selected' : '') + (won ? ' is-cleared' : '') + '"' +
          ' role="button" tabindex="0" data-gs-scen="' + escapeHtml(sc.id) + '">' +
          '<div class="meso-gs-scen-in">' +
            '<div class="meso-gs-scen-top">' +
              '<span class="meso-gs-tag meso-gs-tag-lv' + sc.difficultyLevel + '">' + escapeHtml(sc.difficultyTag) + '</span>' +
              '<span class="meso-gs-era">' + escapeHtml(sc.era) + '</span>' +
              medalHtml +
            '</div>' +
            '<div class="meso-gs-scen-head">' +
              '<h3>' + escapeHtml(sc.name) + '</h3>' +
              '<div class="meso-gs-scen-sub">' + escapeHtml(sc.subtitle) + '</div>' +
              '<div class="meso-gs-scen-en">' + escapeHtml(sc.enName) + '</div>' +
            '</div>' +
            '<div class="meso-gs-rule"></div>' +
            '<p class="meso-gs-scen-desc">' + escapeHtml(sc.summary) + '</p>' +
            '<ul class="meso-gs-rules">' + rulesHtml + '</ul>' +
            '<div class="meso-gs-scen-foot">' +
              '<span class="meso-gs-scen-cta">' +
                (isOn ? '当前已选 ／ 点击继续选类群 →' : '选择此剧本并继续 →') +
              '</span>' +
            '</div>' +
          '</div>' +
        '</div>'
      );
    }).join('');

    var html =
      '<div class="meso-gs-wrap meso-gs-scen-wrap">' +
        '<div class="meso-gs-hd">' +
          '<div class="meso-gs-hd-left">' +
            '<div class="meso-gs-kicker">OFFICIAL CHALLENGE SCENARIOS</div>' +
            '<div class="meso-gs-hd-title">' + escapeHtml(tr('scenarios.pickerTitle', '选择演化剧本与世界规则')) + '</div>' +
            '<div class="meso-gs-hd-sub">' + escapeHtml(tr('scenarios.pickerSub', '任选标准战役或 5 套官方高复玩规则变体，选定后将进入类群选择与 5 槽祖征基因谱配置。')) + '</div>' +
          '</div>' +
          '<div class="meso-gs-hd-stats">' +
            '<span class="meso-gs-pill">' +
              '官方剧本通关 <b>' + officialWins + ' / ' + officialTotal + '</b>' +
            '</span>' +
          '</div>' +
        '</div>' +
        '<div class="meso-gs-scen-grid">' + cardsHtml + '</div>' +
        '<div class="meso-gs-foot-bar">' +
          '<button type="button" class="meso-gs-btn meso-gs-btn-ghost" data-gs-scen-back="1">← 返回主菜单</button>' +
          '<span class="meso-gs-foot-hint">点击任意剧本卡片立即生效并前往类群矩阵</span>' +
        '</div>' +
      '</div>';

    try {
      container.innerHTML = html;
    } catch (_) {
      return false;
    }

    try {
      if (typeof container.querySelectorAll === 'function') {
        var cards = container.querySelectorAll('[data-gs-scen]');
        if (cards && typeof cards.length === 'number') {
          for (var ci = 0; ci < cards.length; ci++) {
            (function (el) {
              var sid = readAttr(el, 'data-gs-scen', 'gsScen');
              if (!sid) return;
              var choose = function () {
                setActive(sid);
                playSfx('select');
                if (typeof ctx.selectAndContinue === 'function') {
                  ctx.selectAndContinue(sid);
                }
              };
              el.onclick = choose;
              if (typeof el.addEventListener === 'function') {
                el.addEventListener('keydown', function (ev) {
                  if (ev && (ev.key === 'Enter' || ev.key === ' ')) {
                    if (typeof ev.preventDefault === 'function') ev.preventDefault();
                    choose();
                  }
                });
              }
            })(cards[ci]);
          }
        }
        var backBtns = container.querySelectorAll('[data-gs-scen-back]');
        if (backBtns && typeof backBtns.length === 'number') {
          for (var bi = 0; bi < backBtns.length; bi++) {
            backBtns[bi].onclick = function () {
              playSfx('close');
              if (typeof ctx.back === 'function') ctx.back();
            };
          }
        }
      }
    } catch (_) {}

    return true;
  }

  function registerWithApi() {
    if (destroyed) return false;
    if (!root.MESO_API || typeof root.MESO_API.registerScenarioPicker !== 'function') {
      return false;
    }
    try {
      root.MESO_API.registerScenarioPicker(renderPicker);
      return true;
    } catch (_) {
      return false;
    }
  }

  function syncFromGameState() {
    try {
      if (root.MESO_API && typeof root.MESO_API.getState === 'function') {
        var gs = root.MESO_API.getState();
        if (gs && (gs.phase === 'intro' || gs.phase === 'menu' || gs.phase === 'pick')) {
          if (root.MESO_GENES && typeof root.MESO_GENES.applyToGame === 'function') {
            root.MESO_GENES.applyToGame({ scenarioId: getActiveId() });
          } else {
            applyDirectToGame(getActiveId());
          }
        }
      }
    } catch (_) {}
  }

  function bindBus() {
    var bus = root.MESO_BUS;
    if (!bus || typeof bus.on !== 'function') return;

    unsubs.push(bus.on('game:init', function () {
      registerWithApi();
      syncFromGameState();
    }));

    unsubs.push(bus.on('game:start', function () {
      applyScenarioCrisisModifier();
    }));

    unsubs.push(bus.on('difficulty:change', function () {
      if (!applyingCrisisMod) {
        lastAppliedCrisisMul = 1;
      }
    }));

    unsubs.push(bus.on('difficulty:preset', function () {
      applyScenarioCrisisModifier();
    }));

    unsubs.push(bus.on('game:finish', function (payload) {
      recordFinish(payload);
    }));

    unsubs.push(bus.on('save:load', function () {
      try {
        if (root.MESO_API && typeof root.MESO_API.getScenario === 'function') {
          var loadedId = root.MESO_API.getScenario();
          state.activeId = (typeof loadedId === 'string' && findRawScenario(loadedId))
            ? loadedId
            : DEFAULT_ID;
          if (!root.MESO_GENES) {
            applyDirectToGame(state.activeId);
          } else {
            applyScenarioCrisisModifier(getModifiers(state.activeId));
          }
        }
      } catch (_) {}
    }));

    unsubs.push(bus.on('i18n:change', function () {
      if (lastPickerCtx && lastPickerCtx.container) {
        renderPicker(lastPickerCtx);
      }
    }));

    unsubs.push(bus.on('i18n:register', function () {
      if (lastPickerCtx && lastPickerCtx.container) {
        renderPicker(lastPickerCtx);
      }
    }));
  }

  function destroy() {
    destroyed = true;
    for (var i = 0; i < unsubs.length; i++) {
      try { unsubs[i](); } catch (_) {}
    }
    unsubs = [];
    lastPickerCtx = null;
    try {
      if (root.MESO_API && typeof root.MESO_API.registerScenarioPicker === 'function') {
        root.MESO_API.registerScenarioPicker(null);
      }
    } catch (_) {}
  }

  var api = {
    STORAGE_KEY: STORAGE_KEY,
    DEFAULT_ID: DEFAULT_ID,
    list: list,
    getAll: list,
    get: get,
    getActiveId: getActiveId,
    getActive: getActive,
    setActive: setActive,
    getModifiers: getModifiers,
    getActiveModifiers: getActiveModifiers,
    getRecord: getRecord,
    getRecords: getRecords,
    getOfficialWinCount: getOfficialWinCount,
    recordFinish: recordFinish,
    resetRecords: resetRecords,
    reset: reset,
    renderPicker: renderPicker,
    applyScenarioCrisisModifier: applyScenarioCrisisModifier,
    destroy: destroy
  };

  registerWithApi();
  bindBus();
  syncFromGameState();

  root.MESO_SCENARIOS = api;
  if (root.MESO_MODULES && typeof root.MESO_MODULES.register === 'function') {
    root.MESO_MODULES.register('scenarios', api);
  }
})(typeof window !== 'undefined' ? window : globalThis);
