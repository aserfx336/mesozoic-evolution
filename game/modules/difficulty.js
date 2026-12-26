/* Mesozoic Evolution - Difficulty Presets & Custom Sandbox Modifiers Module
 * Exposes window.MESO_DIFFICULTY and registers as 'difficulty' on window.MESO_MODULES.
 * Headless-safe: all DOM mounting is guarded for Node VM environments.
 */
(function (root) {
  'use strict';

  var STORAGE_KEY = 'meso.difficulty.v1';
  var DEFAULT_PRESET_ID = 'standard';

  var PRESET_DEFS = [
    {
      id: 'explore',
      nameKey: 'difficulty.preset.explore.name',
      descKey: 'difficulty.preset.explore.desc',
      name: '探索生态',
      desc: '更高进化点获取、更温和的灾变与更低灭绝门槛，适合轻松探索演化分支。',
      modifiers: { epRateMul: 1.35, crisisSeverityMul: 0.70, mvpMul: 0.65 }
    },
    {
      id: 'standard',
      nameKey: 'difficulty.preset.standard.name',
      descKey: 'difficulty.preset.standard.desc',
      name: '真实演化',
      desc: '标准中生代生态数值，完整体验物种竞争、板块变迁与大灭绝筛选。',
      modifiers: { epRateMul: 1.0, crisisSeverityMul: 1.0, mvpMul: 1.0 }
    },
    {
      id: 'extinction',
      nameKey: 'difficulty.preset.extinction.name',
      descKey: 'difficulty.preset.extinction.desc',
      name: '严苛灭绝',
      desc: '进化点更加紧缺、灾变更为猛烈且最小种群门槛更高，适合深度生存挑战。',
      modifiers: { epRateMul: 0.85, crisisSeverityMul: 1.30, mvpMul: 1.35 }
    }
  ];

  var PRESET_BY_ID = Object.create(null);
  for (var pi = 0; pi < PRESET_DEFS.length; pi++) {
    PRESET_BY_ID[PRESET_DEFS[pi].id] = PRESET_DEFS[pi];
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

  function clampNum(val, min, max, fallback) {
    if (typeof val !== 'number' || !isFinite(val)) return fallback;
    return Math.round(Math.max(min, Math.min(max, val)) * 100) / 100;
  }

  function sanitizeModifiers(mods, base) {
    var ref = base || PRESET_BY_ID[DEFAULT_PRESET_ID].modifiers;
    var src = (mods && typeof mods === 'object') ? mods : {};
    return {
      epRateMul: clampNum(src.epRateMul, 0.05, 10, ref.epRateMul),
      crisisSeverityMul: clampNum(src.crisisSeverityMul, 0, 5, ref.crisisSeverityMul),
      mvpMul: clampNum(src.mvpMul, 0, 5, ref.mvpMul)
    };
  }

  function loadPersisted() {
    var fallback = {
      version: 1,
      id: DEFAULT_PRESET_ID,
      modifiers: sanitizeModifiers(PRESET_BY_ID[DEFAULT_PRESET_ID].modifiers)
    };
    var raw = storeGet(STORAGE_KEY);
    if (!raw || typeof raw !== 'string') return fallback;
    try {
      var p = JSON.parse(raw);
      if (!p || typeof p !== 'object') return fallback;
      if (p.id === 'custom') {
        return {
          version: 1,
          id: 'custom',
          modifiers: sanitizeModifiers(p.modifiers || p.custom)
        };
      }
      if (typeof p.id === 'string' && PRESET_BY_ID[p.id]) {
        return {
          version: 1,
          id: p.id,
          modifiers: sanitizeModifiers(PRESET_BY_ID[p.id].modifiers)
        };
      }
    } catch (_) {}
    return fallback;
  }

  var state = loadPersisted();
  var modalOpen = false;
  var unsubs = [];
  var backdropEl = null;
  var dockBtnEl = null;
  var keyHandler = null;
  var destroyed = false;

  function persist() {
    try {
      storeSet(STORAGE_KEY, JSON.stringify({
        version: 1,
        id: state.id,
        modifiers: state.modifiers
      }));
    } catch (_) {}
  }

  function emit(ev, payload) {
    if (root.MESO_BUS && typeof root.MESO_BUS.emit === 'function') {
      root.MESO_BUS.emit(ev, payload);
    }
  }

  function applyToGame() {
    try {
      if (root.MESO_API && typeof root.MESO_API.setDifficultyModifiers === 'function') {
        root.MESO_API.setDifficultyModifiers(Object.assign({}, state.modifiers));
        return true;
      }
    } catch (_) {}
    return false;
  }

  function formatPreset(def) {
    return {
      id: def.id,
      nameKey: def.nameKey,
      descKey: def.descKey,
      name: tr(def.nameKey, def.name),
      desc: tr(def.descKey, def.desc),
      modifiers: Object.assign({}, def.modifiers)
    };
  }

  function getPresets() {
    var list = [];
    for (var i = 0; i < PRESET_DEFS.length; i++) {
      list.push(formatPreset(PRESET_DEFS[i]));
    }
    return list;
  }

  function getActive() {
    var isCustom = state.id === 'custom';
    var def = !isCustom ? PRESET_BY_ID[state.id] : null;
    return {
      id: state.id,
      isCustom: isCustom,
      name: def
        ? tr(def.nameKey, def.name)
        : tr('difficulty.preset.custom.name', '自定义沙盒'),
      desc: def
        ? tr(def.descKey, def.desc)
        : tr('difficulty.preset.custom.desc', '自由调节进化点获取、灾变烈度与最小种群门槛。'),
      modifiers: Object.assign({}, state.modifiers)
    };
  }

  function setPreset(id) {
    if (typeof id !== 'string' || !PRESET_BY_ID[id]) return null;
    state.id = id;
    state.modifiers = sanitizeModifiers(PRESET_BY_ID[id].modifiers);
    persist();
    applyToGame();
    var snap = getActive();
    renderModal();
    emit('difficulty:preset', snap);
    return snap;
  }

  function setCustom(mods) {
    if (!mods || typeof mods !== 'object') return null;
    state.id = 'custom';
    state.modifiers = sanitizeModifiers(mods, state.modifiers);
    persist();
    applyToGame();
    var snap = getActive();
    renderModal();
    emit('difficulty:preset', snap);
    return snap;
  }

  function reset() {
    return setPreset(DEFAULT_PRESET_ID);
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
      if (!backdropEl) {
        backdropEl = document.createElement('div');
        backdropEl.className = 'meso-mod-modal-backdrop meso-mod-diff-backdrop';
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
        dockBtnEl.setAttribute('data-meso-mod', 'difficulty');
        dockBtnEl.title = tr('difficulty.openTitle', '难度与沙盒参数设置');
        dockBtnEl.textContent = tr('difficulty.dockLabel', '难度');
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
      updateDockBadge();
    } catch (_) {}
  }

  function updateDockBadge() {
    if (!dockBtnEl) return;
    var active = getActive();
    dockBtnEl.textContent = tr('difficulty.dockLabel', '难度');
    dockBtnEl.title = tr('difficulty.openTitle', '难度与沙盒参数设置') + '：' + active.name;
    dockBtnEl.classList.toggle('is-active', modalOpen);
  }

  function openModal() {
    modalOpen = true;
    try {
      if (root.MESO_API && typeof root.MESO_API.holdFor === 'function') {
        root.MESO_API.holdFor('difficulty');
      }
    } catch (_) {}
    if (hasRealDom()) {
      mountDom();
      renderModal();
    }
    emit('difficulty:modal', { open: true, active: getActive() });
    return true;
  }

  function closeModal() {
    if (!modalOpen) return false;
    modalOpen = false;
    try {
      if (root.MESO_API && typeof root.MESO_API.releaseFrom === 'function') {
        root.MESO_API.releaseFrom('difficulty');
      }
    } catch (_) {}
    if (hasRealDom() && backdropEl) {
      backdropEl.classList.remove('is-open');
      backdropEl.setAttribute('aria-hidden', 'true');
    }
    updateDockBadge();
    emit('difficulty:modal', { open: false, active: getActive() });
    return true;
  }

  function fmtMul(v) {
    return Math.round(v * 100) + '%';
  }

  function renderModal() {
    updateDockBadge();
    if (!hasRealDom() || !backdropEl) return;
    backdropEl.classList.toggle('is-open', modalOpen);
    backdropEl.setAttribute('aria-hidden', modalOpen ? 'false' : 'true');
    if (!modalOpen) return;

    var active = getActive();
    var presets = getPresets();
    var mods = active.modifiers;

    var presetsHtml = presets.map(function (pr) {
      var on = !active.isCustom && active.id === pr.id;
      return '<button type="button" class="meso-mod-preset' + (on ? ' is-on' : '') + '" data-diff-preset="' + pr.id + '">' +
        '<div class="meso-mod-preset-top">' +
          '<b>' + escapeHtml(pr.name) + '</b>' +
          '<span>EP ' + fmtMul(pr.modifiers.epRateMul) + ' ／ 灾变 ' + fmtMul(pr.modifiers.crisisSeverityMul) + ' ／ 死线 ' + fmtMul(pr.modifiers.mvpMul) + '</span>' +
        '</div>' +
        '<div class="meso-mod-preset-d">' + escapeHtml(pr.desc) + '</div>' +
      '</button>';
    }).join('');

    backdropEl.innerHTML =
      '<div class="meso-mod-sheet meso-mod-diff">' +
        '<div class="meso-mod-hd">' +
          '<div>' +
            '<div class="meso-mod-kicker">ECOLOGY DIFFICULTY</div>' +
            '<h2 class="meso-mod-title">' + escapeHtml(tr('difficulty.title', '生态难度与沙盒参数')) + '</h2>' +
          '</div>' +
          '<button type="button" class="meso-mod-close" data-diff-close="1" title="' + escapeHtml(tr('difficulty.close', '关闭')) + '">×</button>' +
        '</div>' +
        '<div class="meso-mod-body">' +
          '<div class="meso-mod-sec-hd">' + escapeHtml(tr('difficulty.sec.presets', '预设模式')) + '</div>' +
          '<div class="meso-mod-preset-list">' + presetsHtml + '</div>' +
          '<div class="meso-mod-sec-hd">' + escapeHtml(tr('difficulty.sec.custom', '自定义沙盒微调')) +
            (active.isCustom ? '<em class="meso-mod-pill-gold">' + escapeHtml(tr('difficulty.customActive', '已启用自定义')) + '</em>' : '') +
          '</div>' +
          '<div class="meso-mod-sliders">' +
            sliderRow('epRateMul', tr('difficulty.slider.ep', '进化点获取倍率'), 0.25, 3.0, 0.05, mods.epRateMul) +
            sliderRow('crisisSeverityMul', tr('difficulty.slider.crisis', '大灭绝灾变烈度'), 0.0, 2.5, 0.05, mods.crisisSeverityMul) +
            sliderRow('mvpMul', tr('difficulty.slider.mvp', '最小存活种群线'), 0.2, 2.5, 0.05, mods.mvpMul) +
          '</div>' +
        '</div>' +
        '<div class="meso-mod-foot">' +
          '<button type="button" class="meso-mod-btn meso-mod-btn-ghost" data-diff-reset="1">' + escapeHtml(tr('difficulty.resetBtn', '恢复真实演化')) + '</button>' +
          '<button type="button" class="meso-mod-btn meso-mod-btn-primary" data-diff-close="1">' + escapeHtml(tr('difficulty.confirmBtn', '应用并返回')) + '</button>' +
        '</div>' +
      '</div>';

    var closeBtns = backdropEl.querySelectorAll('[data-diff-close]');
    for (var c = 0; c < closeBtns.length; c++) {
      closeBtns[c].onclick = function () { closeModal(); };
    }
    var resetBtn = backdropEl.querySelector('[data-diff-reset]');
    if (resetBtn) {
      resetBtn.onclick = function () { reset(); };
    }
    var presetBtns = backdropEl.querySelectorAll('[data-diff-preset]');
    for (var b = 0; b < presetBtns.length; b++) {
      presetBtns[b].onclick = function () {
        setPreset(this.getAttribute('data-diff-preset'));
      };
    }
    var ranges = backdropEl.querySelectorAll('[data-diff-slider]');
    for (var r = 0; r < ranges.length; r++) {
      ranges[r].oninput = function () {
        var key = this.getAttribute('data-diff-slider');
        var val = parseFloat(this.value);
        if (!isFinite(val)) return;
        var nextMods = Object.assign({}, state.modifiers);
        nextMods[key] = val;
        state.id = 'custom';
        state.modifiers = sanitizeModifiers(nextMods, state.modifiers);
        persist();
        applyToGame();
        var outEl = backdropEl.querySelector('[data-diff-val="' + key + '"]');
        if (outEl) outEl.textContent = fmtMul(state.modifiers[key]);
        var pBtns = backdropEl.querySelectorAll('[data-diff-preset]');
        for (var j = 0; j < pBtns.length; j++) pBtns[j].classList.remove('is-on');
        updateDockBadge();
        emit('difficulty:preset', getActive());
      };
    }
  }

  function sliderRow(key, label, min, max, step, val) {
    return '<label class="meso-mod-slider-row">' +
      '<div class="meso-mod-slider-hd">' +
        '<span>' + escapeHtml(label) + '</span>' +
        '<b data-diff-val="' + key + '">' + fmtMul(val) + '</b>' +
      '</div>' +
      '<input class="meso-mod-range" type="range" data-diff-slider="' + key + '" min="' + min + '" max="' + max + '" step="' + step + '" value="' + val + '">' +
    '</label>';
  }

  function bindBus() {
    var bus = root.MESO_BUS;
    if (!bus || typeof bus.on !== 'function') return;

    unsubs.push(bus.on('game:init', function () {
      applyToGame();
    }));
    unsubs.push(bus.on('game:start', function () {
      applyToGame();
    }));
    unsubs.push(bus.on('i18n:change', function () {
      renderModal();
    }));
    unsubs.push(bus.on('i18n:register', function () {
      renderModal();
    }));
  }

  function destroy() {
    destroyed = true;
    for (var i = 0; i < unsubs.length; i++) {
      try { unsubs[i](); } catch (_) {}
    }
    unsubs = [];
    if (keyHandler && hasRealDom()) {
      try { document.removeEventListener('keydown', keyHandler); } catch (_) {}
      keyHandler = null;
    }
    if (backdropEl && backdropEl.parentNode) {
      try { backdropEl.parentNode.removeChild(backdropEl); } catch (_) {}
    }
    if (dockBtnEl && dockBtnEl.parentNode) {
      try { dockBtnEl.parentNode.removeChild(dockBtnEl); } catch (_) {}
    }
    backdropEl = null;
    dockBtnEl = null;
  }

  var api = {
    STORAGE_KEY: STORAGE_KEY,
    DEFAULT_PRESET_ID: DEFAULT_PRESET_ID,
    getPresets: getPresets,
    getActive: getActive,
    setPreset: setPreset,
    setCustom: setCustom,
    reset: reset,
    apply: applyToGame,
    openModal: openModal,
    closeModal: closeModal,
    isModalOpen: function () { return modalOpen; },
    onChange: function (fn) {
      if (root.MESO_BUS && typeof root.MESO_BUS.on === 'function') {
        return root.MESO_BUS.on('difficulty:preset', fn);
      }
      return function () {};
    },
    destroy: destroy
  };

  applyToGame();
  bindBus();
  if (hasRealDom()) {
    mountDom();
  } else if (typeof document !== 'undefined' && document && typeof document.addEventListener === 'function') {
    try {
      document.addEventListener('DOMContentLoaded', mountDom, { once: true });
    } catch (_) {}
  }

  root.MESO_DIFFICULTY = api;
  if (root.MESO_MODULES && typeof root.MESO_MODULES.register === 'function') {
    root.MESO_MODULES.register('difficulty', api);
  }
})(typeof window !== 'undefined' ? window : globalThis);
