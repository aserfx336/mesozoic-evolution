/* Mesozoic Evolution - 5-Slot Pre-Game Passive Genetic Code Module
 * Exposes window.MESO_GENES and registers as 'genetic-code' on window.MESO_MODULES.
 * Headless-safe: all DOM operations are guarded for Node VM environments.
 */
(function (root) {
  'use strict';

  var STORAGE_KEY = 'meso.genes.v1';

  var SLOTS = [
    {
      id: 'metabolism',
      index: 1,
      code: '01',
      name: '代谢槽',
      enName: 'METABOLISM',
      role: 'EP 经济',
      desc: '调节初始进化点储备、全局演化点产出与灾后余烬返还节奏。'
    },
    {
      id: 'dispersal',
      index: 2,
      code: '02',
      name: '扩散槽',
      enName: 'DISPERSAL',
      role: '地理迁徙',
      desc: '改写跨区扩张成本、陆桥迁徙范围、小体型跨海筏漂与危机避难流速。'
    },
    {
      id: 'mutation',
      index: 3,
      code: '03',
      name: '变异槽',
      enName: 'MUTATION',
      role: '演化树规则',
      desc: '强化自然正向变异、解锁节点替换／缩体返点或放宽体型跨档步幅。'
    },
    {
      id: 'resistance',
      index: 4,
      code: '04',
      name: '抗性槽',
      enName: 'RESISTANCE',
      role: '气候特化',
      desc: '抵消荒漠干旱折减、拓展极夜耐寒下限或抬升全生境基础适配地板。'
    },
    {
      id: 'survival',
      index: 5,
      code: '05',
      name: '底牌槽',
      enName: 'SURVIVAL',
      role: '支系与抗灾',
      desc: '加快辐射分家成种、压低最小存活种群死线或削减地质灾变瞬时杀伤。'
    }
  ];

  var GENES = [
    /* Slot 1: metabolism */
    {
      id: 'burst_rad',
      slot: 'metabolism',
      name: '爆发辐射',
      enName: 'Burst Radiation',
      defaultUnlocked: true,
      unlockRule: null,
      unlockHint: '初始解锁',
      tags: ['初始 EP +18', 'EP 速率 −8%'],
      desc: '开局立即获得额外 +18 EP 抢占早期关键性状，但全局 EP 获取速率下调 8%。',
      modifiers: { startEpBonus: 18, epRateMul: 0.92 }
    },
    {
      id: 'steady_cat',
      slot: 'metabolism',
      name: '稳态催化',
      enName: 'Steady Catalysis',
      defaultUnlocked: false,
      unlockRule: { runsCompleted: 1, achievements: 2 },
      unlockHint: '完成 1 局游戏或达成 2 项成就解锁',
      tags: ['EP 速率 +12%'],
      desc: '全程基础进化点产出倍率提升至 1.12×，稳步驱动中后期高阶性状与文明路线。',
      modifiers: { epRateMul: 1.12 }
    },
    {
      id: 'ash_ember',
      slot: 'metabolism',
      name: '灾后余烬',
      enName: 'Ash & Ember',
      defaultUnlocked: false,
      unlockRule: { crisesSurvived: 1 },
      unlockHint: '熬过任意 1 次大灭绝危机解锁',
      tags: ['过灾额外 +12 EP'],
      desc: '每次熬过大灭绝危机额外获得 +12 EP，遭遇非致命局地绝迹时同步返还一半余烬 EP。',
      modifiers: { crisisSurviveEpBonus: 12 }
    },

    /* Slot 2: dispersal */
    {
      id: 'land_pioneer',
      slot: 'dispersal',
      name: '陆桥先锋',
      enName: 'Landbridge Pioneer',
      defaultUnlocked: true,
      unlockRule: null,
      unlockHint: '初始解锁',
      tags: ['扩张开销 −25%', '扩散距离 +35%'],
      desc: '跨区扩张进化点开销降至 0.75×，陆地扩散可达距离上限拓展至 1.35×。',
      modifiers: { expandCostMul: 0.75, dispCapMul: 1.35 }
    },
    {
      id: 'island_raft',
      slot: 'dispersal',
      name: '岛屿筏漂',
      enName: 'Island Rafting',
      defaultUnlocked: false,
      unlockRule: { runsCompleted: 1, achievements: 3 },
      unlockHint: '完成 1 局游戏或达成 3 项成就解锁',
      tags: ['≤25 kg 跨海登岛'],
      desc: '物种体重不超过 25 kg 时可借漂木与洋流跨海漂流，直接登陆孤立岛屿与新大陆。',
      modifiers: { overseasSmallMaxKg: 25 }
    },
    {
      id: 'refuge_path',
      slot: 'dispersal',
      name: '避难寻路',
      enName: 'Refuge Pathfinding',
      defaultUnlocked: false,
      unlockRule: { crisesSurvived: 2 },
      unlockHint: '累计熬过 2 次大灭绝危机解锁',
      tags: ['危机扩张 −45%', '危机迁徙 ×2.0'],
      desc: '大灭绝窗口期间扩张开销降至 0.55×，种群向避难区的自然迁徙流速翻倍。',
      modifiers: { crisisExpandCostMul: 0.55, crisisDisperseFlowMul: 2.0 }
    },

    /* Slot 3: mutation */
    {
      id: 'pheno_plast',
      slot: 'mutation',
      name: '表型可塑',
      enName: 'Phenotypic Plasticity',
      defaultUnlocked: true,
      unlockRule: null,
      unlockHint: '初始解锁',
      tags: ['正向变异 +50%'],
      desc: '自然正向变异触发概率提升至 1.50×，并提高单局自然变异上限。',
      modifiers: { mutationRateMul: 1.5 }
    },
    {
      id: 'atavism_refund',
      slot: 'mutation',
      name: '退化返点',
      enName: 'Atavism Refund',
      defaultUnlocked: false,
      unlockRule: { runsCompleted: 1, achievements: 4 },
      unlockHint: '完成 1 局游戏或达成 4 项成就解锁',
      tags: ['替换／降档返还 50% EP'],
      desc: '替换互斥系列节点或主动缩体降档时，返还前序节点 50% 已花费 EP，支持终局紧急缩体求生。',
      modifiers: { refundRatio: 0.5 }
    },
    {
      id: 'tier_leap',
      slot: 'mutation',
      name: '跨档跃迁',
      enName: 'Mass Tier Leap',
      defaultUnlocked: false,
      unlockRule: { maxMassKg: 500, achievements: 5 },
      unlockHint: '单局体型达到 500 kg 或达成 5 项成就解锁',
      tags: ['体型跨 2 档', '体型开销 −15%'],
      desc: '体型档位单次最多跨越 2 档直达目标体格，且全部体型档位演化开销降至 0.85×。',
      modifiers: { maxTierStep: 2, tierCostMul: 0.85 }
    },

    /* Slot 4: resistance */
    {
      id: 'arid_tol',
      slot: 'resistance',
      name: '旱地耐受',
      enName: 'Arid Tolerance',
      defaultUnlocked: true,
      unlockRule: null,
      unlockHint: '初始解锁',
      tags: ['荒漠干旱惩罚 −25%'],
      desc: '荒漠与副热带雨影区的植被干旱折减减轻 25%，干燥内陆仍可维持稳定种群。',
      modifiers: { aridPenaltyMul: 0.75 }
    },
    {
      id: 'polar_warm',
      slot: 'resistance',
      name: '极夜恒温',
      enName: 'Polar Thermostasis',
      defaultUnlocked: false,
      unlockRule: { achievements: 2 },
      unlockHint: '达成 2 项演化成就解锁',
      tags: ['耐寒下限 −3.0℃'],
      desc: '物种适温冷端容忍额外拓宽 3.0℃，显著改善高纬极夜与永冬冰室中的生存效率。',
      modifiers: { coldShiftC: 3.0 }
    },
    {
      id: 'extremophile',
      slot: 'resistance',
      name: '广谱适应',
      enName: 'Extremophile',
      defaultUnlocked: false,
      unlockRule: { crisesSurvived: 3 },
      unlockHint: '累计熬过 3 次大灭绝危机解锁',
      tags: ['全生境底线 +10%'],
      desc: '所有非零生境与温度适应度下限抬升 +0.10，大幅减少生态绝对死地。',
      modifiers: { habFloorBonus: 0.1 }
    },

    /* Slot 5: survival */
    {
      id: 'clade_split',
      slot: 'survival',
      name: '辐射分家',
      enName: 'Adaptive Cladogenesis',
      defaultUnlocked: true,
      unlockRule: null,
      unlockHint: '初始解锁',
      tags: ['成种冷却 −30%', '每表亲 +3% EP'],
      desc: '支系分化冷却缩短至 0.70×，场上每存活 1 支表亲支系额外提供 +3% EP 获取加成（最高 5 支）。',
      modifiers: { divergeCdMul: 0.7, branchEpBonusPerKin: 0.03 }
    },
    {
      id: 'dormant_buffer',
      slot: 'survival',
      name: '濒危假死',
      enName: 'Dormant Buffer',
      defaultUnlocked: false,
      unlockRule: { achievements: 3 },
      unlockHint: '达成 3 项演化成就解锁',
      tags: ['最小存活种群线 −40%'],
      desc: '区域与全局最小存活种群判定线压低至 0.60×，极度濒危时仍保留翻盘喘息窗口。',
      modifiers: { mvpMul: 0.6 }
    },
    {
      id: 'shock_damp',
      slot: 'survival',
      name: '休克缓冲',
      enName: 'Crisis Shock Damper',
      defaultUnlocked: false,
      unlockRule: { survivedKpg: true, achievements: 5 },
      unlockHint: '熬过 K-Pg 大灭绝或达成 5 项成就解锁',
      tags: ['灾变直接杀伤 −15%'],
      desc: '火山灰、有毒气体、紫外线与野火造成的瞬时环境压制削减 15%（0.85×）。',
      modifiers: { pressDampMul: 0.85 }
    }
  ];

  var RUN_MODS_DEFAULT = {
    startEpBonus: 0,
    epRateMul: 1,
    crisisSurviveEpBonus: 0,
    expandCostMul: 1,
    crisisExpandCostMul: 1,
    dispCapMul: 1,
    overseasSmallMaxKg: 0,
    seaBarrierMul: 1,
    crisisDisperseFlowMul: 1,
    mutationRateMul: 1,
    refundRatio: 0,
    maxTierStep: 1,
    tierCostMul: 1,
    aridPenaltyMul: 1,
    coldShiftC: 0,
    globalTempOffsetC: 0,
    habFloorBonus: 0,
    divergeCdMul: 1,
    branchEpBonusPerKin: 0,
    mvpMul: 1,
    pressDampMul: 1,
    globalWetOffset: 0,
    diseaseMul: 1,
    giantMassPenaltyAboveKg: 0,
    giantPenaltyMul: 1,
    smallIslandBonusBelowKg: 0,
    smallBonusMul: 1,
    cretaceousHerbToothReqAfterMa: 0,
    disableKpgImpact: false,
    crisisSeverityMul: 1
  };

  var MOD_BOUNDS = {
    startEpBonus: [-200, 500],
    epRateMul: [0.05, 10],
    crisisSurviveEpBonus: [0, 200],
    expandCostMul: [0.1, 5],
    crisisExpandCostMul: [0.1, 5],
    dispCapMul: [0.1, 20],
    overseasSmallMaxKg: [0, 1e6],
    seaBarrierMul: [0.1, 20],
    crisisDisperseFlowMul: [0.1, 10],
    mutationRateMul: [0, 10],
    refundRatio: [0, 1],
    maxTierStep: [1, 10],
    tierCostMul: [0.1, 5],
    aridPenaltyMul: [0, 3],
    coldShiftC: [-20, 30],
    globalTempOffsetC: [-30, 30],
    habFloorBonus: [-0.5, 1],
    divergeCdMul: [0.1, 5],
    branchEpBonusPerKin: [0, 1],
    mvpMul: [0, 5],
    pressDampMul: [0, 5],
    globalWetOffset: [-1, 1],
    diseaseMul: [0, 5],
    giantMassPenaltyAboveKg: [0, 1e6],
    giantPenaltyMul: [0.05, 3],
    smallIslandBonusBelowKg: [0, 1e6],
    smallBonusMul: [0.1, 5],
    cretaceousHerbToothReqAfterMa: [0, 230],
    crisisSeverityMul: [0, 5]
  };

  var MUL_KEYS = {
    epRateMul: true,
    expandCostMul: true,
    crisisExpandCostMul: true,
    dispCapMul: true,
    seaBarrierMul: true,
    crisisDisperseFlowMul: true,
    mutationRateMul: true,
    tierCostMul: true,
    aridPenaltyMul: true,
    divergeCdMul: true,
    mvpMul: true,
    pressDampMul: true,
    diseaseMul: true,
    giantPenaltyMul: true,
    smallBonusMul: true,
    crisisSeverityMul: true
  };

  var ADD_KEYS = {
    startEpBonus: true,
    crisisSurviveEpBonus: true,
    coldShiftC: true,
    globalTempOffsetC: true,
    habFloorBonus: true,
    branchEpBonusPerKin: true,
    globalWetOffset: true,
    refundRatio: true
  };

  var MAX_KEYS = {
    maxTierStep: true,
    overseasSmallMaxKg: true,
    smallIslandBonusBelowKg: true,
    cretaceousHerbToothReqAfterMa: true
  };

  var MIN_POSITIVE_KEYS = {
    giantMassPenaltyAboveKg: true
  };

  var CLADE_FALLBACK_NAMES = {
    thero: { n: '兽脚类', s: 'THEROPODA' },
    ornith: { n: '鸟臀目', s: 'ORNITHISCHIA' },
    sauro: { n: '蜥脚类', s: 'SAUROPODA' },
    pseudo: { n: '假鳄类', s: 'PSEUDOSUCHIA' },
    ptero: { n: '翼龙类', s: 'PTEROSAURIA' },
    mammal: { n: '哺乳形类', s: 'MAMMALIAFORMES' }
  };

  var DIET_LABELS = {
    carn: '肉食',
    herb: '植食',
    omni: '杂食',
    pisc: '鱼食',
    insect: '虫食'
  };

  var FALLBACK_DIFF_PRESETS = [
    { id: 'explore', name: '探索生态', modifiers: { epRateMul: 1.35, crisisSeverityMul: 0.7, mvpMul: 0.65 } },
    { id: 'standard', name: '真实演化', modifiers: { epRateMul: 1.0, crisisSeverityMul: 1.0, mvpMul: 1.0 } },
    { id: 'extinction', name: '严苛灭绝', modifiers: { epRateMul: 0.85, crisisSeverityMul: 1.35, mvpMul: 1.35 } }
  ];

  var SLOT_BY_ID = Object.create(null);
  var SLOT_IDS = [];
  for (var si = 0; si < SLOTS.length; si++) {
    SLOT_BY_ID[SLOTS[si].id] = SLOTS[si];
    SLOT_IDS.push(SLOTS[si].id);
  }

  var GENE_BY_ID = Object.create(null);
  var DEFAULT_UNLOCKED = [];
  for (var gi = 0; gi < GENES.length; gi++) {
    GENE_BY_ID[GENES[gi].id] = GENES[gi];
    if (GENES[gi].defaultUnlocked) DEFAULT_UNLOCKED.push(GENES[gi].id);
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

  function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
  }

  function emptySelected() {
    var sel = {};
    for (var i = 0; i < SLOT_IDS.length; i++) {
      sel[SLOT_IDS[i]] = null;
    }
    return sel;
  }

  function emptyState() {
    return {
      version: 1,
      unlockAll: false,
      selected: emptySelected(),
      unlocked: DEFAULT_UNLOCKED.slice(),
      stats: {
        runsCompleted: 0,
        crisesSurvived: 0,
        maxMassKg: 0,
        survivedKpg: false
      }
    };
  }

  function addUnique(arr, val) {
    if (arr.indexOf(val) >= 0) return false;
    arr.push(val);
    return true;
  }

  function loadState() {
    var st = emptyState();
    var raw = storeGet(STORAGE_KEY);
    if (!raw || typeof raw !== 'string') return st;
    try {
      var p = JSON.parse(raw);
      if (!p || typeof p !== 'object') return st;
      st.unlockAll = !!p.unlockAll;
      if (Array.isArray(p.unlocked)) {
        for (var ui = 0; ui < p.unlocked.length; ui++) {
          var uid = p.unlocked[ui];
          if (typeof uid === 'string' && GENE_BY_ID[uid]) {
            addUnique(st.unlocked, uid);
          }
        }
      }
      if (p.stats && typeof p.stats === 'object') {
        if (typeof p.stats.runsCompleted === 'number' && isFinite(p.stats.runsCompleted) && p.stats.runsCompleted >= 0) {
          st.stats.runsCompleted = Math.floor(p.stats.runsCompleted);
        }
        if (typeof p.stats.crisesSurvived === 'number' && isFinite(p.stats.crisesSurvived) && p.stats.crisesSurvived >= 0) {
          st.stats.crisesSurvived = Math.floor(p.stats.crisesSurvived);
        }
        if (typeof p.stats.maxMassKg === 'number' && isFinite(p.stats.maxMassKg) && p.stats.maxMassKg >= 0) {
          st.stats.maxMassKg = round4(p.stats.maxMassKg);
        }
        st.stats.survivedKpg = !!p.stats.survivedKpg;
      }
      if (p.selected && typeof p.selected === 'object') {
        for (var i = 0; i < SLOT_IDS.length; i++) {
          var sid = SLOT_IDS[i];
          var gid = p.selected[sid];
          if (typeof gid === 'string' && GENE_BY_ID[gid] && GENE_BY_ID[gid].slot === sid) {
            if (st.unlockAll || st.unlocked.indexOf(gid) >= 0 || GENE_BY_ID[gid].defaultUnlocked) {
              st.selected[sid] = gid;
            }
          }
        }
      }
    } catch (_) {}
    return st;
  }

  var state = loadState();
  var focusedSlot = SLOT_IDS[0];
  var lastPrepCtx = null;
  var unsubs = [];
  var lastFallbackCrisisMul = 1;
  var applyingFallbackCrisis = false;
  var destroyed = false;

  function persist() {
    try {
      storeSet(STORAGE_KEY, JSON.stringify({
        version: 1,
        unlockAll: state.unlockAll,
        selected: Object.assign({}, state.selected),
        unlocked: state.unlocked.slice(),
        stats: Object.assign({}, state.stats)
      }));
    } catch (_) {}
  }

  function readCodexMetrics() {
    var out = { runsCompleted: 0, achievements: 0, survivedKpg: false };
    try {
      if (root.MESO_CODEX && typeof root.MESO_CODEX.getProfile === 'function') {
        var prof = root.MESO_CODEX.getProfile();
        if (prof && typeof prof === 'object') {
          if (typeof prof.runsCompleted === 'number' && isFinite(prof.runsCompleted)) {
            out.runsCompleted = Math.max(0, Math.floor(prof.runsCompleted));
          }
          if (typeof prof.unlockedAchievementCount === 'number' && isFinite(prof.unlockedAchievementCount)) {
            out.achievements = Math.max(0, Math.floor(prof.unlockedAchievementCount));
          } else if (Array.isArray(prof.unlockedAchievements)) {
            out.achievements = prof.unlockedAchievements.length;
          }
          if (Array.isArray(prof.unlockedEndings) && prof.unlockedEndings.indexOf('kpg_survivor') >= 0) {
            out.survivedKpg = true;
          }
        }
      }
    } catch (_) {}
    return out;
  }

  function getStats() {
    var codex = readCodexMetrics();
    return {
      runsCompleted: Math.max(state.stats.runsCompleted, codex.runsCompleted),
      crisesSurvived: state.stats.crisesSurvived,
      maxMassKg: state.stats.maxMassKg,
      survivedKpg: !!(state.stats.survivedKpg || codex.survivedKpg),
      achievements: codex.achievements
    };
  }

  function isNaturallyUnlocked(id) {
    var g = GENE_BY_ID[id];
    if (!g) return false;
    return !!(g.defaultUnlocked || state.unlocked.indexOf(id) >= 0);
  }

  function isUnlocked(id) {
    var g = GENE_BY_ID[id];
    if (!g) return false;
    return !!(state.unlockAll || g.defaultUnlocked || state.unlocked.indexOf(id) >= 0);
  }

  function isUnlockAll() {
    return !!state.unlockAll;
  }

  function checkRuleSatisfied(rule, stats) {
    if (!rule) return true;
    if (typeof rule.runsCompleted === 'number' && stats.runsCompleted >= rule.runsCompleted) return true;
    if (typeof rule.achievements === 'number' && stats.achievements >= rule.achievements) return true;
    if (typeof rule.crisesSurvived === 'number' && stats.crisesSurvived >= rule.crisesSurvived) return true;
    if (typeof rule.maxMassKg === 'number' && stats.maxMassKg >= rule.maxMassKg) return true;
    if (rule.survivedKpg && stats.survivedKpg) return true;
    return false;
  }

  function evaluateUnlocks(opts) {
    var stats = getStats();
    var newly = [];
    for (var i = 0; i < GENES.length; i++) {
      var g = GENES[i];
      if (isNaturallyUnlocked(g.id)) continue;
      if (checkRuleSatisfied(g.unlockRule, stats)) {
        addUnique(state.unlocked, g.id);
        newly.push(g.id);
      }
    }
    if (newly.length > 0) {
      persist();
      for (var ni = 0; ni < newly.length; ni++) {
        var gid = newly[ni];
        var geneObj = enrichGene(GENE_BY_ID[gid]);
        emit('genes:unlock', { id: gid, gene: geneObj, unlocked: state.unlocked.slice() });
        if (!(opts && opts.silentToast)) {
          try {
            if (root.MESO_API && typeof root.MESO_API.getState === 'function' &&
                root.MESO_API.getState().phase === 'play' &&
                typeof root.MESO_API.toast === 'function') {
              root.MESO_API.toast(
                '解锁祖征基因：<b>' + escapeHtml(geneObj.name) + '</b><small>' +
                escapeHtml(SLOT_BY_ID[geneObj.slot].name) + '   下局开局前可装配</small>',
                'mut'
              );
            }
          } catch (_) {}
        }
      }
    }
    return newly;
  }

  function unlockGene(id) {
    if (!GENE_BY_ID[id]) return false;
    var added = addUnique(state.unlocked, id);
    if (added) {
      persist();
      emit('genes:unlock', { id: id, gene: enrichGene(GENE_BY_ID[id]), unlocked: state.unlocked.slice() });
      rerenderPrepIfOpen();
    }
    return true;
  }

  function unlockAll(flag) {
    state.unlockAll = !!flag;
    if (!state.unlockAll) {
      for (var i = 0; i < SLOT_IDS.length; i++) {
        var sid = SLOT_IDS[i];
        var gid = state.selected[sid];
        if (gid && !isNaturallyUnlocked(gid)) {
          state.selected[sid] = null;
        }
      }
    }
    persist();
    if (isMenuPhase()) {
      applyToGame();
    }
    emit('genes:unlockAll', { unlockAll: state.unlockAll, selected: getSelected() });
    rerenderPrepIfOpen();
    return state.unlockAll;
  }

  function enrichGene(raw) {
    if (!raw) return null;
    return {
      id: raw.id,
      slot: raw.slot,
      name: tr('genes.' + raw.id + '.name', raw.name),
      enName: raw.enName,
      defaultUnlocked: !!raw.defaultUnlocked,
      unlocked: isUnlocked(raw.id),
      unlockedNaturally: isNaturallyUnlocked(raw.id),
      unlockRule: raw.unlockRule ? Object.assign({}, raw.unlockRule) : null,
      unlockHint: tr('genes.' + raw.id + '.unlockHint', raw.unlockHint),
      tags: Array.isArray(raw.tags) ? raw.tags.slice() : [],
      desc: tr('genes.' + raw.id + '.desc', raw.desc),
      modifiers: Object.assign({}, raw.modifiers),
      selected: state.selected[raw.slot] === raw.id
    };
  }

  function getGene(id) {
    return GENE_BY_ID[id] ? enrichGene(GENE_BY_ID[id]) : null;
  }

  function getGenes() {
    var out = [];
    for (var i = 0; i < GENES.length; i++) {
      out.push(enrichGene(GENES[i]));
    }
    return out;
  }

  function getSlots() {
    var out = [];
    for (var i = 0; i < SLOTS.length; i++) {
      var s = SLOTS[i];
      var slotGenes = [];
      for (var j = 0; j < GENES.length; j++) {
        if (GENES[j].slot === s.id) {
          slotGenes.push(enrichGene(GENES[j]));
        }
      }
      out.push({
        id: s.id,
        index: s.index,
        code: s.code,
        name: tr('genes.slot.' + s.id + '.name', s.name),
        enName: s.enName,
        role: tr('genes.slot.' + s.id + '.role', s.role),
        desc: tr('genes.slot.' + s.id + '.desc', s.desc),
        selectedId: state.selected[s.id] || null,
        selectedGene: state.selected[s.id] ? enrichGene(GENE_BY_ID[state.selected[s.id]]) : null,
        genes: slotGenes
      });
    }
    return out;
  }

  function getSelected() {
    return Object.assign({}, state.selected);
  }

  function getSelectedIds() {
    var out = [];
    for (var i = 0; i < SLOT_IDS.length; i++) {
      var gid = state.selected[SLOT_IDS[i]];
      if (gid && GENE_BY_ID[gid]) out.push(gid);
    }
    return out;
  }

  function isMenuPhase() {
    try {
      if (root.MESO_API && typeof root.MESO_API.getState === 'function') {
        var ph = root.MESO_API.getState().phase;
        return ph === 'intro' || ph === 'menu' || ph === 'pick';
      }
    } catch (_) {}
    return true;
  }

  function mergeModifierBlock(acc, mods) {
    if (!mods || typeof mods !== 'object') return;
    var keys = Object.keys(mods);
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i];
      var v = mods[k];
      if (k === 'disableKpgImpact') {
        acc.disableKpgImpact = Boolean(acc.disableKpgImpact || v);
        continue;
      }
      if (typeof v !== 'number' || !isFinite(v)) continue;
      if (MUL_KEYS[k]) {
        acc[k] = round4(acc[k] * v);
      } else if (ADD_KEYS[k]) {
        acc[k] = round4(acc[k] + v);
      } else if (MAX_KEYS[k]) {
        acc[k] = Math.max(acc[k], v);
      } else if (MIN_POSITIVE_KEYS[k]) {
        if (v > 0) {
          acc[k] = acc[k] > 0 ? Math.min(acc[k], v) : v;
        }
      }
    }
  }

  function resolveScenarioMods(scenarioInput) {
    if (scenarioInput && typeof scenarioInput === 'object') {
      return Object.assign({}, scenarioInput);
    }
    try {
      if (root.MESO_SCENARIOS) {
        if (typeof scenarioInput === 'string' && typeof root.MESO_SCENARIOS.getModifiers === 'function') {
          return root.MESO_SCENARIOS.getModifiers(scenarioInput);
        }
        if (scenarioInput === undefined && typeof root.MESO_SCENARIOS.getActiveModifiers === 'function') {
          return root.MESO_SCENARIOS.getActiveModifiers();
        }
      }
    } catch (_) {}
    return {};
  }

  function computeCombinedModifiers(geneIds, scenarioInput) {
    var acc = Object.assign({}, RUN_MODS_DEFAULT);
    var ids = Array.isArray(geneIds) ? geneIds : getSelectedIds();

    // Enforce slot mutual exclusion cleanly (last gene for a slot wins if caller passes array).
    var bySlot = Object.create(null);
    for (var i = 0; i < ids.length; i++) {
      var gid = ids[i];
      var g = GENE_BY_ID[gid];
      if (g) bySlot[g.slot] = g;
    }

    for (var si = 0; si < SLOT_IDS.length; si++) {
      var equipped = bySlot[SLOT_IDS[si]];
      if (equipped && equipped.modifiers) {
        mergeModifierBlock(acc, equipped.modifiers);
      }
    }

    var scenMods = resolveScenarioMods(scenarioInput);
    mergeModifierBlock(acc, scenMods);

    var bKeys = Object.keys(MOD_BOUNDS);
    for (var bi = 0; bi < bKeys.length; bi++) {
      var bk = bKeys[bi];
      var bounds = MOD_BOUNDS[bk];
      acc[bk] = round4(clamp(acc[bk], bounds[0], bounds[1]));
    }
    return acc;
  }

  function syncCrisisSeverityFallback(scenMul) {
    if (!root.MESO_API || typeof root.MESO_API.setDifficultyModifiers !== 'function') return;
    if (scenMul === 1 && lastFallbackCrisisMul === 1) return;
    var base = null;
    try {
      if (root.MESO_DIFFICULTY && typeof root.MESO_DIFFICULTY.getActive === 'function') {
        var ad = root.MESO_DIFFICULTY.getActive();
        if (ad && ad.modifiers) base = Object.assign({}, ad.modifiers);
      }
    } catch (_) {}
    if (!base) {
      var cur = (typeof root.MESO_API.getDifficultyModifiers === 'function')
        ? root.MESO_API.getDifficultyModifiers()
        : { epRateMul: 1, crisisSeverityMul: 1, mvpMul: 1 };
      var prev = lastFallbackCrisisMul > 0 ? lastFallbackCrisisMul : 1;
      base = {
        epRateMul: cur.epRateMul,
        crisisSeverityMul: round4(cur.crisisSeverityMul / prev),
        mvpMul: cur.mvpMul
      };
    }
    lastFallbackCrisisMul = scenMul;
    applyingFallbackCrisis = true;
    try {
      root.MESO_API.setDifficultyModifiers({
        epRateMul: base.epRateMul,
        crisisSeverityMul: clamp(round4(base.crisisSeverityMul * scenMul), 0, 5),
        mvpMul: base.mvpMul
      });
    } finally {
      applyingFallbackCrisis = false;
    }
  }

  function getActiveScenarioId(overrideId) {
    if (typeof overrideId === 'string' && overrideId) return overrideId;
    try {
      if (root.MESO_SCENARIOS && typeof root.MESO_SCENARIOS.getActiveId === 'function') {
        return root.MESO_SCENARIOS.getActiveId();
      }
    } catch (_) {}
    try {
      if (root.MESO_API && typeof root.MESO_API.getScenario === 'function') {
        return root.MESO_API.getScenario() || 'standard';
      }
    } catch (_) {}
    return 'standard';
  }

  function applyToGame(opts) {
    var options = (opts && typeof opts === 'object') ? opts : {};
    var geneIds = Array.isArray(options.geneIds) ? options.geneIds.slice(0, 5) : getSelectedIds();
    var scenarioId = getActiveScenarioId(options.scenarioId);
    var scenInput = options.scenarioModifiers !== undefined ? options.scenarioModifiers : scenarioId;
    var combined = computeCombinedModifiers(geneIds, scenInput);

    if (root.MESO_API) {
      try {
        if (typeof root.MESO_API.setScenario === 'function') {
          root.MESO_API.setScenario(scenarioId);
        }
        if (typeof root.MESO_API.setGenes === 'function') {
          root.MESO_API.setGenes(geneIds);
        }
        if (typeof root.MESO_API.setRunModifiers === 'function') {
          var payload = Object.assign({ reset: true, genes: geneIds, scenario: scenarioId }, combined);
          delete payload.crisisSeverityMul;
          root.MESO_API.setRunModifiers(payload);
        }
      } catch (_) {}

      try {
        if (root.MESO_SCENARIOS && typeof root.MESO_SCENARIOS.applyScenarioCrisisModifier === 'function') {
          root.MESO_SCENARIOS.applyScenarioCrisisModifier(combined);
        } else {
          syncCrisisSeverityFallback(combined.crisisSeverityMul);
        }
      } catch (_) {}
    }

    return {
      genes: geneIds.slice(),
      scenario: scenarioId,
      modifiers: combined
    };
  }

  function selectGene(slotOrGeneId, maybeGeneId) {
    var slotId = null;
    var geneId = null;

    if (arguments.length === 1) {
      if (typeof slotOrGeneId === 'string' && GENE_BY_ID[slotOrGeneId]) {
        geneId = slotOrGeneId;
        slotId = GENE_BY_ID[slotOrGeneId].slot;
      } else if (typeof slotOrGeneId === 'string' && SLOT_BY_ID[slotOrGeneId]) {
        slotId = slotOrGeneId;
        geneId = null;
      } else {
        return { ok: false, error: 'invalid_gene' };
      }
    } else {
      slotId = slotOrGeneId;
      geneId = maybeGeneId;
    }

    if (!SLOT_BY_ID[slotId]) {
      return { ok: false, error: 'invalid_slot' };
    }

    if (geneId == null || geneId === '') {
      state.selected[slotId] = null;
      persist();
      var clearedMods = isMenuPhase() ? applyToGame().modifiers : computeCombinedModifiers();
      emit('genes:change', { slot: slotId, geneId: null, selected: getSelected(), ids: getSelectedIds(), modifiers: clearedMods });
      rerenderPrepIfOpen();
      return { ok: true, slot: slotId, geneId: null, selected: getSelected(), modifiers: clearedMods };
    }

    var g = GENE_BY_ID[geneId];
    if (!g || g.slot !== slotId) {
      return { ok: false, error: 'invalid_gene' };
    }
    if (!isUnlocked(geneId)) {
      return { ok: false, error: 'locked', unlockHint: g.unlockHint };
    }

    state.selected[slotId] = geneId;
    persist();
    var mods = isMenuPhase() ? applyToGame().modifiers : computeCombinedModifiers();
    emit('genes:change', { slot: slotId, geneId: geneId, selected: getSelected(), ids: getSelectedIds(), modifiers: mods });
    rerenderPrepIfOpen();
    return { ok: true, slot: slotId, geneId: geneId, selected: getSelected(), modifiers: mods };
  }

  function clearSlot(slotId) {
    return selectGene(slotId, null);
  }

  function clearAll() {
    state.selected = emptySelected();
    persist();
    var mods = isMenuPhase() ? applyToGame().modifiers : computeCombinedModifiers();
    emit('genes:change', { slot: null, geneId: null, selected: getSelected(), ids: getSelectedIds(), modifiers: mods });
    rerenderPrepIfOpen();
    return { ok: true, selected: getSelected(), modifiers: mods };
  }

  function setLoadout(geneIds, opts) {
    var options = (opts && typeof opts === 'object') ? opts : {};
    var next = emptySelected();
    var rejected = [];
    if (Array.isArray(geneIds)) {
      for (var i = 0; i < geneIds.length; i++) {
        var gid = geneIds[i];
        var g = GENE_BY_ID[gid];
        if (!g) {
          rejected.push(gid);
          continue;
        }
        if (!options.ignoreLocks && !isUnlocked(gid)) {
          rejected.push(gid);
          continue;
        }
        next[g.slot] = gid;
      }
    }
    state.selected = next;
    if (options.persist !== false) {
      persist();
    }
    var mods = (options.apply !== false) ? applyToGame().modifiers : computeCombinedModifiers();
    emit('genes:change', { slot: null, geneId: null, selected: getSelected(), ids: getSelectedIds(), modifiers: mods });
    rerenderPrepIfOpen();
    return { ok: rejected.length === 0, selected: getSelected(), ids: getSelectedIds(), rejected: rejected, modifiers: mods };
  }

  function reset() {
    state = emptyState();
    persist();
    applyToGame();
    emit('genes:reset', { selected: getSelected(), unlocked: state.unlocked.slice() });
    rerenderPrepIfOpen();
    return getSelected();
  }

  /* ── Pre-Game Panel Rendering ── */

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

  function getCladeDisplayInfo(cladeId) {
    var cid = cladeId || 'thero';
    var name = (CLADE_FALLBACK_NAMES[cid] && CLADE_FALLBACK_NAMES[cid].n) || cid;
    var latin = (CLADE_FALLBACK_NAMES[cid] && CLADE_FALLBACK_NAMES[cid].s) || cid.toUpperCase();
    var diet = 'carn';
    var intro = '';
    try {
      if (root.MESO_CLADES && typeof root.MESO_CLADES.get === 'function') {
        var def = root.MESO_CLADES.get(cid);
        if (def) {
          if (def.meta && def.meta.n) name = def.meta.n;
          if (def.meta && def.meta.s) latin = def.meta.s;
          if (def.meta && def.meta.intro) intro = def.meta.intro;
          if (def.seedDiet) diet = def.seedDiet;
        }
      }
    } catch (_) {}
    try {
      if (root.MESO_API && typeof root.MESO_API.getActiveClade === 'function') {
        var ac = root.MESO_API.getActiveClade();
        if (ac && ac.id === cid && ac.seedDiet) {
          diet = ac.seedDiet;
        }
      }
    } catch (_) {}
    return {
      id: cid,
      name: name,
      latin: latin,
      dietLabel: DIET_LABELS[diet] || diet,
      intro: intro
    };
  }

  function getScenarioDisplayInfo(scenId) {
    var sid = scenId || getActiveScenarioId();
    try {
      if (root.MESO_SCENARIOS && typeof root.MESO_SCENARIOS.get === 'function') {
        var sc = root.MESO_SCENARIOS.get(sid);
        if (sc) return sc;
      }
    } catch (_) {}
    return {
      id: sid,
      name: sid === 'standard' ? '标准中生代' : sid,
      subtitle: '228–66 Ma 全史诗演化',
      difficultyTag: '标准',
      difficultyLevel: 1,
      official: sid !== 'standard',
      modifiers: {}
    };
  }

  function getDifficultyUiInfo() {
    try {
      if (root.MESO_DIFFICULTY && typeof root.MESO_DIFFICULTY.getPresets === 'function' &&
          typeof root.MESO_DIFFICULTY.getActive === 'function') {
        return {
          hasModule: true,
          presets: root.MESO_DIFFICULTY.getPresets(),
          active: root.MESO_DIFFICULTY.getActive()
        };
      }
    } catch (_) {}
    var activeId = 'standard';
    try {
      if (root.MESO_API && typeof root.MESO_API.getDifficultyModifiers === 'function') {
        var cur = root.MESO_API.getDifficultyModifiers();
        if (cur.epRateMul >= 1.25) activeId = 'explore';
        else if (cur.epRateMul <= 0.9 && cur.mvpMul >= 1.25) activeId = 'extinction';
      }
    } catch (_) {}
    return {
      hasModule: false,
      presets: FALLBACK_DIFF_PRESETS.slice(),
      active: { id: activeId, isCustom: false, name: activeId }
    };
  }

  function summarizeActiveModifiers(mods) {
    var chips = [];
    if (mods.startEpBonus) chips.push('初始 EP ' + (mods.startEpBonus > 0 ? '+' : '') + mods.startEpBonus);
    if (mods.epRateMul !== 1) chips.push('EP 速率 ×' + mods.epRateMul.toFixed(2));
    if (mods.crisisSurviveEpBonus) chips.push('过灾返点 +' + mods.crisisSurviveEpBonus + ' EP');
    if (mods.expandCostMul !== 1) chips.push('扩张开销 ×' + mods.expandCostMul.toFixed(2));
    if (mods.dispCapMul !== 1) chips.push('扩散距离 ×' + mods.dispCapMul.toFixed(2));
    if (mods.overseasSmallMaxKg > 0) chips.push('≤' + mods.overseasSmallMaxKg + ' kg 跨海筏漂');
    if (mods.seaBarrierMul !== 1) chips.push('海峡阻隔 ×' + mods.seaBarrierMul.toFixed(2));
    if (mods.crisisExpandCostMul !== 1) chips.push('危机扩张 ×' + mods.crisisExpandCostMul.toFixed(2));
    if (mods.crisisDisperseFlowMul !== 1) chips.push('危机迁徙 ×' + mods.crisisDisperseFlowMul.toFixed(1));
    if (mods.mutationRateMul !== 1) chips.push('正向变异 ×' + mods.mutationRateMul.toFixed(2));
    if (mods.refundRatio > 0) chips.push('退化返点 ' + Math.round(mods.refundRatio * 100) + '%');
    if (mods.maxTierStep > 1) chips.push('体型可跨 ' + mods.maxTierStep + ' 档');
    if (mods.tierCostMul !== 1) chips.push('体型开销 ×' + mods.tierCostMul.toFixed(2));
    if (mods.aridPenaltyMul !== 1) chips.push('干旱惩罚 ×' + mods.aridPenaltyMul.toFixed(2));
    if (mods.coldShiftC) chips.push('耐寒下限 −' + mods.coldShiftC.toFixed(1) + '℃');
    if (mods.globalTempOffsetC) chips.push('全球气温 ' + (mods.globalTempOffsetC > 0 ? '+' : '') + mods.globalTempOffsetC.toFixed(1) + '℃');
    if (mods.globalWetOffset) chips.push('全球湿度 ' + (mods.globalWetOffset > 0 ? '+' : '') + mods.globalWetOffset.toFixed(2));
    if (mods.habFloorBonus) chips.push('生境底线 +' + Math.round(mods.habFloorBonus * 100) + '%');
    if (mods.divergeCdMul !== 1) chips.push('成种冷却 ×' + mods.divergeCdMul.toFixed(2));
    if (mods.branchEpBonusPerKin) chips.push('每表亲 +' + Math.round(mods.branchEpBonusPerKin * 100) + '% EP');
    if (mods.mvpMul !== 1) chips.push('种群死线 ×' + mods.mvpMul.toFixed(2));
    if (mods.pressDampMul !== 1) chips.push('环境杀伤 ×' + mods.pressDampMul.toFixed(2));
    if (mods.diseaseMul !== 1) chips.push('疫病压力 ×' + mods.diseaseMul.toFixed(2));
    if (mods.giantMassPenaltyAboveKg > 0 && mods.giantPenaltyMul !== 1) {
      chips.push('>' + mods.giantMassPenaltyAboveKg + ' kg 承载 ×' + mods.giantPenaltyMul.toFixed(2));
    }
    if (mods.smallIslandBonusBelowKg > 0 && mods.smallBonusMul !== 1) {
      chips.push('<' + mods.smallIslandBonusBelowKg + ' kg 孤岛 ×' + mods.smallBonusMul.toFixed(2));
    }
    if (mods.cretaceousHerbToothReqAfterMa > 0) {
      chips.push('≤' + mods.cretaceousHerbToothReqAfterMa + ' Ma 植食换牙');
    }
    if (mods.disableKpgImpact) chips.push('跳过 K-Pg 陨石撞击');
    if (mods.crisisSeverityMul !== 1) chips.push('剧本灾变烈度 ×' + mods.crisisSeverityMul.toFixed(2));
    return chips;
  }

  function renderPreGamePanel(ctx) {
    if (!ctx || !ctx.container) return false;
    evaluateUnlocks({ silentToast: true });
    lastPrepCtx = ctx;

    var container = ctx.container;
    var cladeInfo = getCladeDisplayInfo(ctx.cladeId);
    var scenId = getActiveScenarioId(ctx.scenario);
    var scenInfo = getScenarioDisplayInfo(scenId);
    var slots = getSlots();
    var equippedCount = getSelectedIds().length;
    var unlockedCount = 0;
    for (var ui = 0; ui < GENES.length; ui++) {
      if (isUnlocked(GENES[ui].id)) unlockedCount++;
    }
    if (!SLOT_BY_ID[focusedSlot]) focusedSlot = SLOT_IDS[0];

    var combined = computeCombinedModifiers(getSelectedIds(), scenId);
    var modChips = summarizeActiveModifiers(combined);
    var diffInfo = getDifficultyUiInfo();

    var slotsHtml = slots.map(function (slot) {
      var isFocused = slot.id === focusedSlot;
      var eq = slot.selectedGene;
      var bodyHtml = eq
        ? '<div class="meso-gs-slot-gene">' + escapeHtml(eq.name) + '</div>' +
          '<div class="meso-gs-slot-tags">' +
            eq.tags.map(function (t) { return '<span>' + escapeHtml(t) + '</span>'; }).join('') +
          '</div>'
        : '<div class="meso-gs-slot-empty">未装配（点击选配）</div>';

      return (
        '<div class="meso-gs-slot' + (isFocused ? ' is-focus' : '') + (eq ? ' is-filled' : '') + '"' +
          ' role="button" tabindex="0" data-gs-slot="' + escapeHtml(slot.id) + '">' +
          '<div class="meso-gs-slot-in">' +
            '<div class="meso-gs-slot-top">' +
              '<span class="meso-gs-slot-code">' + escapeHtml(slot.code) + '</span>' +
              '<span class="meso-gs-slot-nm">' + escapeHtml(slot.name) + '</span>' +
              (eq
                ? '<button type="button" class="meso-gs-slot-x" data-gs-clear="' + escapeHtml(slot.id) + '" title="清空此槽">×</button>'
                : '<span class="meso-gs-slot-role">' + escapeHtml(slot.role) + '</span>') +
            '</div>' +
            bodyHtml +
          '</div>' +
        '</div>'
      );
    }).join('');

    var activeSlotObj = null;
    for (var fi = 0; fi < slots.length; fi++) {
      if (slots[fi].id === focusedSlot) {
        activeSlotObj = slots[fi];
        break;
      }
    }
    if (!activeSlotObj) activeSlotObj = slots[0];

    var choicesHtml = activeSlotObj.genes.map(function (g) {
      var cls = 'meso-gs-gene-card';
      if (g.selected) cls += ' is-selected';
      if (!g.unlocked) cls += ' is-locked';
      var statusBadge = g.selected
        ? '<span class="meso-gs-gstatus is-on">已装配</span>'
        : g.unlocked
          ? '<span class="meso-gs-gstatus">点击装配</span>'
          : '<span class="meso-gs-gstatus is-lock">未解锁</span>';

      return (
        '<div class="' + cls + '" role="button" tabindex="0"' +
          ' data-gs-gene="' + escapeHtml(g.id) + '" data-gs-gene-slot="' + escapeHtml(g.slot) + '">' +
          '<div class="meso-gs-gene-in">' +
            '<div class="meso-gs-gene-top">' +
              '<div>' +
                '<div class="meso-gs-gene-nm">' + escapeHtml(g.name) + '</div>' +
                '<div class="meso-gs-gene-en">' + escapeHtml(g.enName) + '</div>' +
              '</div>' +
              statusBadge +
            '</div>' +
            '<div class="meso-gs-gene-tags">' +
              g.tags.map(function (t) { return '<span>' + escapeHtml(t) + '</span>'; }).join('') +
            '</div>' +
            '<p class="meso-gs-gene-desc">' + escapeHtml(g.desc) + '</p>' +
            '<div class="meso-gs-gene-hint">' +
              (g.unlocked
                ? (g.unlockedNaturally ? '已解锁' : '沙盒全解锁生效中')
                : ('解锁条件：' + escapeHtml(g.unlockHint))) +
            '</div>' +
          '</div>' +
        '</div>'
      );
    }).join('');

    var diffBtnsHtml = diffInfo.presets.map(function (pr) {
      var on = !diffInfo.active.isCustom && diffInfo.active.id === pr.id;
      return (
        '<button type="button" class="meso-gs-diff-btn' + (on ? ' is-on' : '') + '"' +
          ' data-gs-diff="' + escapeHtml(pr.id) + '">' + escapeHtml(pr.name) + '</button>'
      );
    }).join('');
    if (diffInfo.hasModule) {
      diffBtnsHtml +=
        '<button type="button" class="meso-gs-diff-btn' + (diffInfo.active.isCustom ? ' is-on' : '') + '"' +
          ' data-gs-diff-modal="1">' + (diffInfo.active.isCustom ? '自定义（已启用）' : '沙盒微调') + '</button>';
    }

    var summaryChipsHtml = modChips.length
      ? modChips.map(function (c) { return '<span class="meso-gs-mod-chip">' + escapeHtml(c) + '</span>'; }).join('')
      : '<span class="meso-gs-mod-empty">当前未附加基因或剧本修正（100% 标准原版数值）</span>';

    var html =
      '<div class="meso-gs-wrap meso-gs-prep-wrap">' +
        '<div class="meso-gs-banner">' +
          '<div class="meso-gs-banner-clade">' +
            '<div class="meso-gs-kicker">SELECTED CLADE</div>' +
            '<div class="meso-gs-banner-main">' +
              '<b>' + escapeHtml(cladeInfo.name) + '</b>' +
              '<span>' + escapeHtml(cladeInfo.latin) + '</span>' +
              '<em class="meso-gs-diet-pill">初始' + escapeHtml(cladeInfo.dietLabel) + '</em>' +
            '</div>' +
          '</div>' +
          '<div class="meso-gs-banner-scen">' +
            '<div class="meso-gs-kicker">ACTIVE SCENARIO</div>' +
            '<div class="meso-gs-banner-main">' +
              '<b>' + escapeHtml(scenInfo.name) + '</b>' +
              '<span class="meso-gs-tag meso-gs-tag-lv' + (scenInfo.difficultyLevel || 1) + '">' +
                escapeHtml(scenInfo.difficultyTag || '标准') +
              '</span>' +
              '<button type="button" class="meso-gs-link-btn" data-gs-switch-scen="1">切换剧本</button>' +
            '</div>' +
          '</div>' +
          '<div class="meso-gs-banner-ctrl">' +
            '<button type="button" class="meso-gs-toggle' + (state.unlockAll ? ' is-on' : '') + '"' +
              ' data-gs-unlock-all="1" aria-pressed="' + (state.unlockAll ? 'true' : 'false') + '">' +
              '<span class="meso-gs-toggle-dot"></span>' +
              '<span>沙盒全解锁（' + unlockedCount + ' / ' + GENES.length + '）</span>' +
            '</button>' +
          '</div>' +
        '</div>' +

        '<div class="meso-gs-sec-bar">' +
          '<div class="meso-gs-sec-title">祖征基因谱 <em>ANCESTRAL GENETIC CODE</em></div>' +
          '<div class="meso-gs-sec-meta">已装配 <b>' + equippedCount + ' / 5</b> 槽（点击槽位切换候选被动）</div>' +
        '</div>' +

        '<div class="meso-gs-slots-grid">' + slotsHtml + '</div>' +

        '<div class="meso-gs-tray">' +
          '<div class="meso-gs-tray-hd">' +
            '<div>' +
              '<span class="meso-gs-tray-code">SLOT ' + escapeHtml(activeSlotObj.code) + '</span>' +
              '<b>' + escapeHtml(activeSlotObj.name) + '</b>' +
              '<span class="meso-gs-tray-role">' + escapeHtml(activeSlotObj.role) + '</span>' +
              '<span class="meso-gs-tray-desc">' + escapeHtml(activeSlotObj.desc) + '</span>' +
            '</div>' +
            '<button type="button" class="meso-gs-btn meso-gs-btn-ghost meso-gs-btn-sm"' +
              ' data-gs-clear-focus="' + escapeHtml(activeSlotObj.id) + '">不装配此槽</button>' +
          '</div>' +
          '<div class="meso-gs-gene-grid">' + choicesHtml + '</div>' +
        '</div>' +

        '<div class="meso-gs-bottom">' +
          '<div class="meso-gs-bottom-row">' +
            '<div class="meso-gs-diff-wrap">' +
              '<span class="meso-gs-bottom-lbl">生态难度</span>' +
              '<div class="meso-gs-diff-group">' + diffBtnsHtml + '</div>' +
            '</div>' +
            '<div class="meso-gs-mods-wrap">' +
              '<span class="meso-gs-bottom-lbl">本局生效修正</span>' +
              '<div class="meso-gs-mod-list">' + summaryChipsHtml + '</div>' +
            '</div>' +
          '</div>' +
          '<div class="meso-gs-actions">' +
            '<button type="button" class="meso-gs-btn meso-gs-btn-ghost" data-gs-back="1">← 返回类群</button>' +
            '<button type="button" class="meso-gs-btn meso-gs-btn-ghost" data-gs-clear-all="1">清空全部基因</button>' +
            '<button type="button" class="meso-gs-btn meso-gs-btn-primary meso-gs-start-btn" data-gs-start="1">开始选地 →</button>' +
          '</div>' +
        '</div>' +
      '</div>';

    try {
      container.innerHTML = html;
    } catch (_) {
      return false;
    }

    wirePreGameEvents(container, ctx, scenId);
    return true;
  }

  function wirePreGameEvents(container, ctx, scenId) {
    if (!container || typeof container.querySelectorAll !== 'function') return;
    try {
      var slotEls = container.querySelectorAll('[data-gs-slot]');
      if (slotEls && typeof slotEls.length === 'number') {
        for (var i = 0; i < slotEls.length; i++) {
          (function (el) {
            var sid = readAttr(el, 'data-gs-slot', 'gsSlot');
            if (!sid) return;
            var focusFn = function () {
              focusedSlot = sid;
              playSfx('hover');
              renderPreGamePanel(ctx);
            };
            el.onclick = focusFn;
            if (typeof el.addEventListener === 'function') {
              el.addEventListener('keydown', function (ev) {
                if (ev && (ev.key === 'Enter' || ev.key === ' ')) {
                  if (typeof ev.preventDefault === 'function') ev.preventDefault();
                  focusFn();
                }
              });
            }
          })(slotEls[i]);
        }
      }

      var clearBtns = container.querySelectorAll('[data-gs-clear]');
      if (clearBtns && typeof clearBtns.length === 'number') {
        for (var ci = 0; ci < clearBtns.length; ci++) {
          (function (btn) {
            var sid = readAttr(btn, 'data-gs-clear', 'gsClear');
            if (!sid) return;
            btn.onclick = function (ev) {
              if (ev && typeof ev.stopPropagation === 'function') ev.stopPropagation();
              focusedSlot = sid;
              playSfx('close');
              clearSlot(sid);
            };
          })(clearBtns[ci]);
        }
      }

      var clearFocusBtns = container.querySelectorAll('[data-gs-clear-focus]');
      if (clearFocusBtns && typeof clearFocusBtns.length === 'number') {
        for (var cfi = 0; cfi < clearFocusBtns.length; cfi++) {
          (function (btn) {
            var sid = readAttr(btn, 'data-gs-clear-focus', 'gsClearFocus');
            if (!sid) return;
            btn.onclick = function () {
              playSfx('close');
              clearSlot(sid);
            };
          })(clearFocusBtns[cfi]);
        }
      }

      var geneEls = container.querySelectorAll('[data-gs-gene]');
      if (geneEls && typeof geneEls.length === 'number') {
        for (var gi = 0; gi < geneEls.length; gi++) {
          (function (el) {
            var gid = readAttr(el, 'data-gs-gene', 'gsGene');
            var sid = readAttr(el, 'data-gs-gene-slot', 'gsGeneSlot');
            if (!gid || !sid) return;
            var toggleGene = function () {
              if (!isUnlocked(gid)) {
                playSfx('close');
                return;
              }
              if (state.selected[sid] === gid) {
                playSfx('close');
                clearSlot(sid);
              } else {
                playSfx('select');
                selectGene(sid, gid);
              }
            };
            el.onclick = toggleGene;
            if (typeof el.addEventListener === 'function') {
              el.addEventListener('keydown', function (ev) {
                if (ev && (ev.key === 'Enter' || ev.key === ' ')) {
                  if (typeof ev.preventDefault === 'function') ev.preventDefault();
                  toggleGene();
                }
              });
            }
          })(geneEls[gi]);
        }
      }

      var unlockAllBtns = container.querySelectorAll('[data-gs-unlock-all]');
      if (unlockAllBtns && typeof unlockAllBtns.length === 'number') {
        for (var ui = 0; ui < unlockAllBtns.length; ui++) {
          unlockAllBtns[ui].onclick = function () {
            playSfx('select');
            unlockAll(!state.unlockAll);
          };
        }
      }

      var switchScenBtns = container.querySelectorAll('[data-gs-switch-scen]');
      if (switchScenBtns && typeof switchScenBtns.length === 'number') {
        for (var swi = 0; swi < switchScenBtns.length; swi++) {
          switchScenBtns[swi].onclick = function () {
            playSfx('select');
            if (root.MESO_API && typeof root.MESO_API.openMenuView === 'function') {
              root.MESO_API.openMenuView('scen');
            }
          };
        }
      }

      var diffBtns = container.querySelectorAll('[data-gs-diff]');
      if (diffBtns && typeof diffBtns.length === 'number') {
        for (var di = 0; di < diffBtns.length; di++) {
          (function (btn) {
            var pid = readAttr(btn, 'data-gs-diff', 'gsDiff');
            if (!pid) return;
            btn.onclick = function () {
              playSfx('select');
              if (root.MESO_DIFFICULTY && typeof root.MESO_DIFFICULTY.setPreset === 'function') {
                root.MESO_DIFFICULTY.setPreset(pid);
              } else if (root.MESO_API && typeof root.MESO_API.setDifficultyModifiers === 'function') {
                for (var fi = 0; fi < FALLBACK_DIFF_PRESETS.length; fi++) {
                  if (FALLBACK_DIFF_PRESETS[fi].id === pid) {
                    root.MESO_API.setDifficultyModifiers(FALLBACK_DIFF_PRESETS[fi].modifiers);
                    break;
                  }
                }
              }
              applyToGame({ scenarioId: getActiveScenarioId(scenId) });
              renderPreGamePanel(ctx);
            };
          })(diffBtns[di]);
        }
      }

      var diffModalBtns = container.querySelectorAll('[data-gs-diff-modal]');
      if (diffModalBtns && typeof diffModalBtns.length === 'number') {
        for (var dmi = 0; dmi < diffModalBtns.length; dmi++) {
          diffModalBtns[dmi].onclick = function () {
            playSfx('select');
            if (root.MESO_DIFFICULTY && typeof root.MESO_DIFFICULTY.openModal === 'function') {
              root.MESO_DIFFICULTY.openModal();
            }
          };
        }
      }

      var clearAllBtns = container.querySelectorAll('[data-gs-clear-all]');
      if (clearAllBtns && typeof clearAllBtns.length === 'number') {
        for (var cai = 0; cai < clearAllBtns.length; cai++) {
          clearAllBtns[cai].onclick = function () {
            playSfx('close');
            clearAll();
          };
        }
      }

      var backBtns = container.querySelectorAll('[data-gs-back]');
      if (backBtns && typeof backBtns.length === 'number') {
        for (var bki = 0; bki < backBtns.length; bki++) {
          backBtns[bki].onclick = function () {
            playSfx('close');
            if (typeof ctx.back === 'function') ctx.back();
          };
        }
      }

      var startBtns = container.querySelectorAll('[data-gs-start]');
      if (startBtns && typeof startBtns.length === 'number') {
        for (var sti = 0; sti < startBtns.length; sti++) {
          startBtns[sti].onclick = function () {
            playSfx('confirm');
            applyToGame({ scenarioId: getActiveScenarioId(scenId) });
            if (typeof ctx.startPick === 'function') ctx.startPick();
          };
        }
      }
    } catch (_) {}
  }

  function rerenderPrepIfOpen() {
    if (!lastPrepCtx || !lastPrepCtx.container) return;
    try {
      if (lastPrepCtx.container.classList &&
          typeof lastPrepCtx.container.classList.contains === 'function' &&
          lastPrepCtx.container.classList.contains('hide')) {
        return;
      }
    } catch (_) {}
    renderPreGamePanel(lastPrepCtx);
  }

  function recordMassFromGame() {
    try {
      if (root.MESO_API && typeof root.MESO_API.getState === 'function') {
        var gs = root.MESO_API.getState();
        if (gs && typeof gs.mass === 'number' && isFinite(gs.mass) && gs.mass > state.stats.maxMassKg) {
          state.stats.maxMassKg = round4(gs.mass);
          persist();
          evaluateUnlocks();
        }
      }
    } catch (_) {}
  }

  function syncFromLoadedSave() {
    try {
      if (!root.MESO_API) return;
      var savedGenes = (typeof root.MESO_API.getGenes === 'function') ? root.MESO_API.getGenes() : [];
      var savedScen = (typeof root.MESO_API.getScenario === 'function') ? (root.MESO_API.getScenario() || 'standard') : 'standard';

      if (root.MESO_SCENARIOS && typeof root.MESO_SCENARIOS.setActive === 'function') {
        root.MESO_SCENARIOS.setActive(savedScen, { persist: false, apply: false });
      }
      setLoadout(savedGenes, { ignoreLocks: true, persist: false, apply: false });
      applyToGame({ geneIds: getSelectedIds(), scenarioId: savedScen });
    } catch (_) {}
  }

  function registerWithApi() {
    if (destroyed) return false;
    if (!root.MESO_API || typeof root.MESO_API.registerPreGamePanel !== 'function') {
      return false;
    }
    try {
      root.MESO_API.registerPreGamePanel(renderPreGamePanel);
      return true;
    } catch (_) {
      return false;
    }
  }

  function bindBus() {
    var bus = root.MESO_BUS;
    if (!bus || typeof bus.on !== 'function') return;

    unsubs.push(bus.on('game:init', function () {
      registerWithApi();
      evaluateUnlocks({ silentToast: true });
      if (isMenuPhase()) applyToGame();
    }));

    unsubs.push(bus.on('pick:begin', function () {
      applyToGame();
    }));

    unsubs.push(bus.on('game:start', function () {
      applyToGame();
    }));

    unsubs.push(bus.on('save:load', function () {
      syncFromLoadedSave();
    }));

    unsubs.push(bus.on('crisis:resolve', function (payload) {
      var dirty = false;
      state.stats.crisesSurvived = Math.max(
        state.stats.crisesSurvived + 1,
        (payload && typeof payload.survivedCount === 'number' && isFinite(payload.survivedCount))
          ? Math.floor(payload.survivedCount)
          : 0
      );
      dirty = true;
      if (payload && payload.id === 'kpg') {
        state.stats.survivedKpg = true;
      }
      if (dirty) persist();
      evaluateUnlocks();
    }));

    unsubs.push(bus.on('node:buy', function () {
      recordMassFromGame();
    }));

    unsubs.push(bus.on('frame:advance', function () {
      recordMassFromGame();
    }));

    unsubs.push(bus.on('game:finish', function (payload) {
      state.stats.runsCompleted += 1;
      if (payload && typeof payload.surv === 'number' && isFinite(payload.surv)) {
        state.stats.crisesSurvived = Math.max(state.stats.crisesSurvived, Math.floor(payload.surv));
      }
      if (payload && payload.survivedKpg) {
        state.stats.survivedKpg = true;
      }
      recordMassFromGame();
      persist();
      evaluateUnlocks({ silentToast: true });
    }));

    unsubs.push(bus.on('codex:achievement', function () {
      evaluateUnlocks();
    }));

    unsubs.push(bus.on('codex:update', function () {
      evaluateUnlocks({ silentToast: true });
    }));

    unsubs.push(bus.on('difficulty:change', function () {
      if (!applyingFallbackCrisis) {
        lastFallbackCrisisMul = 1;
      }
    }));

    unsubs.push(bus.on('difficulty:preset', function () {
      rerenderPrepIfOpen();
    }));

    unsubs.push(bus.on('scenarios:change', function (payload) {
      if (lastPrepCtx && payload && typeof payload.id === 'string' && payload.id) {
        lastPrepCtx = Object.assign({}, lastPrepCtx, { scenario: payload.id });
      }
      rerenderPrepIfOpen();
    }));

    unsubs.push(bus.on('i18n:change', function () {
      rerenderPrepIfOpen();
    }));

    unsubs.push(bus.on('i18n:register', function () {
      rerenderPrepIfOpen();
    }));
  }

  function destroy() {
    destroyed = true;
    for (var i = 0; i < unsubs.length; i++) {
      try { unsubs[i](); } catch (_) {}
    }
    unsubs = [];
    lastPrepCtx = null;
    try {
      if (root.MESO_API && typeof root.MESO_API.registerPreGamePanel === 'function') {
        root.MESO_API.registerPreGamePanel(null);
      }
    } catch (_) {}
  }

  var api = {
    STORAGE_KEY: STORAGE_KEY,
    SLOTS: SLOTS.map(function (s) { return Object.assign({}, s); }),
    GENES: GENES.map(function (g) { return Object.assign({}, g, { modifiers: Object.assign({}, g.modifiers) }); }),
    getSlots: getSlots,
    getGenes: getGenes,
    getGene: getGene,
    isUnlocked: isUnlocked,
    isUnlockAll: isUnlockAll,
    unlockAll: unlockAll,
    unlockGene: unlockGene,
    evaluateUnlocks: evaluateUnlocks,
    getStats: getStats,
    getSelected: getSelected,
    getSelectedIds: getSelectedIds,
    selectGene: selectGene,
    clearSlot: clearSlot,
    clearAll: clearAll,
    setLoadout: setLoadout,
    computeCombinedModifiers: computeCombinedModifiers,
    applyToGame: applyToGame,
    renderPreGamePanel: renderPreGamePanel,
    reset: reset,
    destroy: destroy
  };

  registerWithApi();
  bindBus();
  evaluateUnlocks({ silentToast: true });
  if (isMenuPhase()) {
    applyToGame();
  }

  root.MESO_GENES = api;
  if (root.MESO_MODULES && typeof root.MESO_MODULES.register === 'function') {
    root.MESO_MODULES.register('genetic-code', api);
  }
})(typeof window !== 'undefined' ? window : globalThis);
