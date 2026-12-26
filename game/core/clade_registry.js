/* Mesozoic Evolution - Pluggable Clade Registry
 * Pre-registers default 'thero' from window.TREE and allows dynamic clade registration
 * (e.g. 'ornith', 'sauro') without modifying game/game.js.
 */
(function (root) {
  'use strict';

  var DEFAULT_ID = 'thero';
  var DEFAULT_SEED_TIER = 5;
  var DEFAULT_SEED_NODES = ['僵直尾', '三趾承重', '锯齿齿', '上颌窗'];
  var DEFAULT_SEED_DIET = 'carn';
  var DEFAULT_THERO_META = {
    n: '兽脚类',
    s: 'THEROPODA',
    icon: 'tl_mid',
    pic: 'diverge',
    open: true,
    intro: '蜥臀目下的一个演化支，包含所有鸟类及其恐龙祖先。专性的两足行走者，以肉食为主，也有杂食和植食类群。',
    reps: '异特龙、霸王龙、镰刀龙、义县鸟。'
  };

  function cloneAxesFallback() {
    var base = root.TREE && root.TREE.axes;
    if (!base) {
      return {
        ladders: { coel: [], root: [] },
        axes: { coel: [], root: [] }
      };
    }
    return {
      ladders: {
        coel: (base.ladders && base.ladders.coel) ? base.ladders.coel.slice() : [],
        root: (base.ladders && base.ladders.root) ? base.ladders.root.slice() : []
      },
      axes: {
        coel: (base.axes && base.axes.coel) ? base.axes.coel.map(function (x) { return Object.assign({}, x); }) : [],
        root: (base.axes && base.axes.root) ? base.axes.root.map(function (x) { return Object.assign({}, x); }) : []
      },
      floor: base.floor,
      ceil: base.ceil,
      energy: base.energy,
      trim: base.trim,
      trimFactor: base.trimFactor,
      trimCap: base.trimCap
    };
  }

  function parseMassFromEff(eff) {
    if (typeof eff !== 'string') return null;
    var m = /(?:^|;)\s*mass\s*=\s*([\d.]+)/.exec(eff);
    return m ? parseFloat(m[1]) : null;
  }

  function normalizeTree(rawTree) {
    var baseAxes = cloneAxesFallback();
    if (!rawTree || typeof rawTree !== 'object') {
      return {
        nodes: [],
        axes: baseAxes
      };
    }
    var nodes = Array.isArray(rawTree.nodes) ? rawTree.nodes : [];
    var axes = rawTree.axes ? Object.assign({}, baseAxes, rawTree.axes) : baseAxes;

    if (!axes.ladders) axes.ladders = baseAxes.ladders;
    if (!axes.axes) axes.axes = baseAxes.axes;

    if (Array.isArray(rawTree.massTiers) && rawTree.massTiers.length) {
      var byId = Object.create(null);
      for (var i = 0; i < nodes.length; i++) {
        if (nodes[i] && nodes[i].id) byId[nodes[i].id] = nodes[i];
      }
      var baseCoelAx = Object.create(null);
      for (var j = 0; j < baseAxes.axes.coel.length; j++) {
        var bx = baseAxes.axes.coel[j];
        if (bx && bx.id != null) baseCoelAx[bx.id] = bx;
      }
      var ladderIds = [];
      var ladderAx = [];
      for (var k = 0; k < rawTree.massTiers.length; k++) {
        var entry = rawTree.massTiers[k];
        if (typeof entry === 'string') {
          var matched = baseCoelAx[entry];
          var kg = matched ? matched.kg : parseMassFromEff(byId[entry] && byId[entry].eff);
          if (!(kg > 0)) kg = (baseAxes.axes.coel[k] && baseAxes.axes.coel[k].kg) || 50;
          ladderIds.push(entry);
          ladderAx.push({
            id: entry,
            kg: kg,
            lo: matched ? matched.lo : kg * 0.5,
            hi: matched ? matched.hi : kg * 2.0
          });
        } else if (entry && typeof entry === 'object') {
          var eid = entry.id != null ? String(entry.id) : null;
          var ekg = typeof entry.kg === 'number' ? entry.kg
            : (eid && baseCoelAx[eid] ? baseCoelAx[eid].kg : parseMassFromEff(eid && byId[eid] && byId[eid].eff));
          if (!(ekg > 0)) ekg = (baseAxes.axes.coel[k] && baseAxes.axes.coel[k].kg) || 50;
          ladderIds.push(eid);
          ladderAx.push({
            id: eid,
            kg: ekg,
            lo: typeof entry.lo === 'number' ? entry.lo : ekg * 0.5,
            hi: typeof entry.hi === 'number' ? entry.hi : ekg * 2.0
          });
        }
      }
      axes.ladders = Object.assign({}, axes.ladders, { coel: ladderIds });
      axes.axes = Object.assign({}, axes.axes, { coel: ladderAx });
    }

    var normalized = Object.assign({}, rawTree, {
      nodes: nodes,
      axes: axes
    });
    return normalized;
  }

  function normalizeCapabilities(raw) {
    if (!raw || typeof raw !== 'object') return {};
    var out = {};
    if (Array.isArray(raw.flightNodes)) {
      out.flightNodes = raw.flightNodes.filter(function (x) { return typeof x === 'string' && x; });
    }
    if (typeof raw.innateOverseasCap === 'number' && !isNaN(raw.innateOverseasCap) && raw.innateOverseasCap >= 0) {
      out.innateOverseasCap = raw.innateOverseasCap;
    }
    if (Array.isArray(raw.nocturnalNodes)) {
      out.nocturnalNodes = raw.nocturnalNodes.filter(function (x) { return typeof x === 'string' && x; });
    }
    if (Array.isArray(raw.marineNodes)) {
      out.marineNodes = raw.marineNodes.filter(function (x) { return typeof x === 'string' && x; });
    }
    return out;
  }

  function normalizeClade(def) {
    if (!def || typeof def !== 'object' || typeof def.id !== 'string' || !def.id.trim()) {
      throw new TypeError('[MESO_CLADES] clade definition requires a non-empty string id');
    }
    var id = def.id.trim();
    var metaIn = (def.meta && typeof def.meta === 'object') ? def.meta : {};
    var tree = normalizeTree(def.tree);
    var defaultOpen = tree.nodes.length > 0;
    var meta = {
      n: metaIn.n || id,
      s: metaIn.s || id.toUpperCase(),
      icon: metaIn.icon || '',
      pic: metaIn.pic || 'diverge',
      open: typeof metaIn.open === 'boolean' ? metaIn.open : defaultOpen,
      intro: metaIn.intro || '',
      reps: metaIn.reps || ''
    };
    return {
      id: id,
      meta: meta,
      seedTier: typeof def.seedTier === 'number' ? def.seedTier : DEFAULT_SEED_TIER,
      seedNodes: Array.isArray(def.seedNodes) ? def.seedNodes.slice() : [],
      seedDiet: typeof def.seedDiet === 'string' && def.seedDiet ? def.seedDiet : DEFAULT_SEED_DIET,
      tree: tree,
      routes: def.routes || (def.tree && def.tree.routes) || null,
      events: def.events || null,
      extraEndings: Array.isArray(def.extraEndings) ? def.extraEndings.slice() : [],
      capabilities: normalizeCapabilities(def.capabilities)
    };
  }

  function createCladeRegistry() {
    var clades = Object.create(null);
    var order = [];

    function register(cladeDef) {
      var norm = normalizeClade(cladeDef);
      var exists = Object.prototype.hasOwnProperty.call(clades, norm.id);
      clades[norm.id] = norm;
      if (!exists) order.push(norm.id);
      if (root.MESO_BUS && typeof root.MESO_BUS.emit === 'function') {
        root.MESO_BUS.emit('clade:register', { id: norm.id, clade: norm });
      }
      return norm;
    }

    function ensureDefaultThero() {
      var cur = clades[DEFAULT_ID];
      if (!cur || (!cur.tree.nodes.length && root.TREE && Array.isArray(root.TREE.nodes) && root.TREE.nodes.length)) {
        var treeSrc = root.TREE || { nodes: [] };
        clades[DEFAULT_ID] = normalizeClade({
          id: DEFAULT_ID,
          meta: DEFAULT_THERO_META,
          seedTier: DEFAULT_SEED_TIER,
          seedNodes: DEFAULT_SEED_NODES,
          seedDiet: DEFAULT_SEED_DIET,
          tree: treeSrc,
          routes: null,
          events: null,
          extraEndings: []
        });
        if (order.indexOf(DEFAULT_ID) < 0) order.unshift(DEFAULT_ID);
      }
    }

    function get(id) {
      ensureDefaultThero();
      if (typeof id !== 'string') return null;
      return Object.prototype.hasOwnProperty.call(clades, id) ? clades[id] : null;
    }

    function has(id) {
      ensureDefaultThero();
      return typeof id === 'string' && Object.prototype.hasOwnProperty.call(clades, id);
    }

    function list() {
      ensureDefaultThero();
      return order.map(function (id) { return clades[id]; });
    }

    function getDefaultId() {
      return DEFAULT_ID;
    }

    ensureDefaultThero();

    return {
      register: register,
      get: get,
      has: has,
      list: list,
      getDefaultId: getDefaultId
    };
  }

  if (!root.MESO_CLADES) {
    root.MESO_CLADES = createCladeRegistry();
  }
})(typeof window !== 'undefined' ? window : globalThis);
