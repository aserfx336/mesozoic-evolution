/* Mesozoic Evolution - Interactive First-Run Tutorial Module
 * Exposes window.MESO_TUTORIAL and registers as 'tutorial' on window.MESO_MODULES.
 * Headless-safe: all DOM mounting is guarded for Node VM environments.
 */
(function (root) {
  'use strict';

  var STORAGE_KEY = 'meso.tutorial.v1';
  var STEP_DEFS = [
    {
      id: 'pick',
      index: 0,
      titleKey: 'tutorial.steps.pick.title',
      descKey: 'tutorial.steps.pick.desc',
      title: '选定起始陆地',
      desc: '在地图上点击金色候选陆地，决定物种最初的栖息起点。',
      targetSelector: '#c'
    },
    {
      id: 'inspect',
      index: 1,
      titleKey: 'tutorial.steps.inspect.title',
      descKey: 'tutorial.steps.inspect.desc',
      title: '查看区域生态',
      desc: '点击地图区域，观察区卡中的适温、承载力与捕食压力。',
      targetSelector: '#card'
    },
    {
      id: 'evolve',
      index: 2,
      titleKey: 'tutorial.steps.evolve.title',
      descKey: 'tutorial.steps.evolve.desc',
      title: '演化首个形态',
      desc: '打开左下角进化面板，花费 EP 购买你的首个演化节点。',
      targetSelector: '#evoBtn'
    },
    {
      id: 'expand',
      index: 3,
      titleKey: 'tutorial.steps.expand.title',
      descKey: 'tutorial.steps.expand.desc',
      title: '扩张物种疆域',
      desc: '点击相邻的可达区域，在区卡上扩张种群以分散生存风险。',
      targetSelector: '#card'
    },
    {
      id: 'survive',
      index: 4,
      titleKey: 'tutorial.steps.survive.title',
      descKey: 'tutorial.steps.survive.desc',
      title: '调控流速与应对灾变',
      desc: '用顶栏调节时间流速或暂停，准备迎接中生代大灭绝事件。',
      targetSelector: '#spdseg'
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

  function hasDom() {
    return typeof document !== 'undefined' &&
      !!document &&
      !!document.body &&
      typeof document.createElement === 'function' &&
      typeof document.body.appendChild === 'function';
  }

  function hasRealDom() {
    return hasDom() && document.body.nodeType === 1;
  }

  function indexOfStep(stepId) {
    for (var i = 0; i < STEP_DEFS.length; i++) {
      if (STEP_DEFS[i].id === stepId) return i;
    }
    return -1;
  }

  function loadPersisted() {
    var base = {
      version: 1,
      completed: false,
      skipped: false,
      currentIndex: 0,
      doneSteps: [],
      updatedAt: 0
    };
    var raw = storeGet(STORAGE_KEY);
    if (!raw || typeof raw !== 'string') return base;
    try {
      var parsed = JSON.parse(raw);
      if (!parsed || typeof parsed !== 'object') return base;
      base.completed = !!parsed.completed;
      base.skipped = !!parsed.skipped;
      if (typeof parsed.currentIndex === 'number' && isFinite(parsed.currentIndex)) {
        base.currentIndex = Math.max(0, Math.min(STEP_DEFS.length - 1, Math.floor(parsed.currentIndex)));
      }
      if (Array.isArray(parsed.doneSteps)) {
        var clean = [];
        for (var i = 0; i < parsed.doneSteps.length; i++) {
          var sid = parsed.doneSteps[i];
          if (typeof sid === 'string' && indexOfStep(sid) >= 0 && clean.indexOf(sid) < 0) {
            clean.push(sid);
          }
        }
        base.doneSteps = clean;
      }
      if (typeof parsed.updatedAt === 'number' && isFinite(parsed.updatedAt)) {
        base.updatedAt = parsed.updatedAt;
      }
    } catch (_) {}
    return base;
  }

  var state = loadPersisted();
  var visible = false;
  var active = !state.completed && !state.skipped;
  var unsubs = [];
  var cardEl = null;
  var dockBtnEl = null;
  var cardObserver = null;
  var docClickHandler = null;
  var destroyed = false;

  function persist() {
    state.updatedAt = Date.now();
    try {
      storeSet(STORAGE_KEY, JSON.stringify(state));
    } catch (_) {}
  }

  function emit(ev, payload) {
    if (root.MESO_BUS && typeof root.MESO_BUS.emit === 'function') {
      root.MESO_BUS.emit(ev, payload);
    }
  }

  function formatStep(def) {
    if (!def) return null;
    var isDone = state.doneSteps.indexOf(def.id) >= 0;
    var isCur = active && !state.completed && !state.skipped && state.currentIndex === def.index;
    return {
      id: def.id,
      index: def.index,
      titleKey: def.titleKey,
      descKey: def.descKey,
      title: tr(def.titleKey, def.title),
      desc: tr(def.descKey, def.desc),
      targetSelector: def.targetSelector,
      done: isDone,
      active: isCur
    };
  }

  function getSteps() {
    var out = [];
    for (var i = 0; i < STEP_DEFS.length; i++) {
      out.push(formatStep(STEP_DEFS[i]));
    }
    return out;
  }

  function getState() {
    var curDef = STEP_DEFS[state.currentIndex] || null;
    return {
      active: active,
      visible: visible,
      completed: state.completed,
      skipped: state.skipped,
      stepIndex: state.currentIndex,
      stepId: curDef ? curDef.id : null,
      step: formatStep(curDef),
      doneSteps: state.doneSteps.slice(),
      totalSteps: STEP_DEFS.length
    };
  }

  function notifyChange(reason) {
    var snap = getState();
    snap.reason = reason || 'update';
    render();
    emit('tutorial:change', snap);
    return snap;
  }

  function findNextIncompleteIndex(fromIdx) {
    for (var i = Math.max(0, fromIdx); i < STEP_DEFS.length; i++) {
      if (state.doneSteps.indexOf(STEP_DEFS[i].id) < 0) return i;
    }
    return -1;
  }

  function markDoneUpTo(stepIndex) {
    for (var i = 0; i <= stepIndex && i < STEP_DEFS.length; i++) {
      var sid = STEP_DEFS[i].id;
      if (state.doneSteps.indexOf(sid) < 0) {
        state.doneSteps.push(sid);
      }
    }
  }

  function finishTutorial() {
    markDoneUpTo(STEP_DEFS.length - 1);
    state.completed = true;
    state.skipped = false;
    state.currentIndex = STEP_DEFS.length - 1;
    active = false;
    visible = false;
    persist();
    var snap = notifyChange('complete');
    emit('tutorial:complete', snap);
    return snap;
  }

  function completeStep(stepId) {
    if (state.completed || state.skipped) return getState();
    var idx = indexOfStep(stepId);
    if (idx < 0) return getState();
    if (idx < state.currentIndex && state.doneSteps.indexOf(stepId) >= 0) {
      return getState();
    }
    markDoneUpTo(idx);
    var nextIdx = findNextIncompleteIndex(idx + 1);
    if (nextIdx < 0) {
      return finishTutorial();
    }
    state.currentIndex = nextIdx;
    active = true;
    persist();
    return notifyChange('step:' + stepId);
  }

  function next() {
    if (state.completed || state.skipped) return getState();
    var cur = STEP_DEFS[state.currentIndex];
    if (!cur) return finishTutorial();
    return completeStep(cur.id);
  }

  function skip() {
    state.skipped = true;
    active = false;
    visible = false;
    persist();
    var snap = notifyChange('skip');
    emit('tutorial:skip', snap);
    return snap;
  }

  function currentGamePhase() {
    try {
      if (root.MESO_API && typeof root.MESO_API.getState === 'function') {
        var gs = root.MESO_API.getState();
        if (gs && typeof gs.phase === 'string') return gs.phase;
      }
    } catch (_) {}
    return null;
  }

  function start(stepId) {
    state.completed = false;
    state.skipped = false;
    active = true;
    if (typeof stepId === 'string') {
      var idx = indexOfStep(stepId);
      if (idx >= 0) state.currentIndex = idx;
    } else {
      var nextIdx = findNextIncompleteIndex(0);
      state.currentIndex = nextIdx >= 0 ? nextIdx : 0;
    }
    visible = true;
    persist();
    return notifyChange('start');
  }

  function restart() {
    state.completed = false;
    state.skipped = false;
    state.doneSteps = [];
    active = true;
    var phase = currentGamePhase();
    if (phase === 'play') {
      state.doneSteps = ['pick'];
      state.currentIndex = 1;
      visible = true;
    } else if (phase === 'pick') {
      state.currentIndex = 0;
      visible = true;
    } else {
      state.currentIndex = 0;
      visible = phase !== 'menu' && phase !== 'over';
    }
    persist();
    var snap = notifyChange('restart');
    emit('tutorial:restart', snap);
    return snap;
  }

  function show() {
    if (state.completed || state.skipped) return getState();
    visible = true;
    return notifyChange('show');
  }

  function hide() {
    visible = false;
    return notifyChange('hide');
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
      if (!cardEl) {
        cardEl = document.createElement('aside');
        cardEl.className = 'meso-mod-tut';
        cardEl.setAttribute('role', 'region');
        cardEl.setAttribute('aria-live', 'polite');
        cardEl.setAttribute('aria-label', tr('tutorial.label', '新手引导'));
        document.body.appendChild(cardEl);
      }
      var dock = ensureDock();
      if (dock && !dockBtnEl) {
        dockBtnEl = document.createElement('button');
        dockBtnEl.type = 'button';
        dockBtnEl.className = 'meso-mod-dock-btn';
        dockBtnEl.setAttribute('data-meso-mod', 'tutorial');
        dockBtnEl.title = tr('tutorial.replayTitle', '重播新手引导');
        dockBtnEl.textContent = tr('dock.tutorial', '引导');
        dockBtnEl.addEventListener('click', function () {
          if (visible && active) {
            hide();
          } else {
            restart();
          }
        });
        dock.appendChild(dockBtnEl);
      }
      setupInspectWatchers();
      render();
    } catch (_) {}
  }

  function setupInspectWatchers() {
    if (!hasRealDom() || cardObserver) return;
    try {
      var regionCard = document.getElementById('card');
      if (regionCard && typeof MutationObserver === 'function') {
        cardObserver = new MutationObserver(function () {
          if (!active || state.completed || state.skipped) return;
          if (state.currentIndex !== 1) return;
          var shown = regionCard.classList && regionCard.classList.contains('on');
          if (shown) {
            completeStep('inspect');
          }
        });
        cardObserver.observe(regionCard, { attributes: true, attributeFilter: ['class', 'style'] });
      }
      if (!docClickHandler && typeof document.addEventListener === 'function') {
        docClickHandler = function (ev) {
          if (!active || state.completed || state.skipped) return;
          if (state.currentIndex !== 1) return;
          var target = ev && ev.target;
          if (!target) return;
          var rc = document.getElementById('card');
          if (rc && rc.classList && rc.classList.contains('on')) {
            if (target.id === 'c' || (rc.contains && rc.contains(target))) {
              completeStep('inspect');
            }
          }
        };
        document.addEventListener('click', docClickHandler, true);
      }
    } catch (_) {}
  }

  function render() {
    if (!hasRealDom()) return;
    if (dockBtnEl) {
      dockBtnEl.textContent = tr('dock.tutorial', '引导');
      dockBtnEl.title = tr('tutorial.replayTitle', '重播新手引导');
      dockBtnEl.classList.toggle('is-active', !!(visible && active));
    }
    if (!cardEl) return;
    var showCard = !!(visible && active && !state.completed && !state.skipped);
    cardEl.classList.toggle('is-open', showCard);
    cardEl.setAttribute('aria-hidden', showCard ? 'false' : 'true');
    if (!showCard) return;

    var curDef = STEP_DEFS[state.currentIndex] || STEP_DEFS[0];
    var step = formatStep(curDef);
    var isLast = state.currentIndex >= STEP_DEFS.length - 1;
    var headerTag = tr('tutorial.stepProgress', '引导 {cur} / {total}', {
      cur: state.currentIndex + 1,
      total: STEP_DEFS.length
    });
    var nextLabel = isLast
      ? tr('tutorial.done', '完成引导')
      : tr('tutorial.next', '下一步');
    var skipLabel = tr('tutorial.skip', '跳过');

    var pipsHtml = '';
    for (var i = 0; i < STEP_DEFS.length; i++) {
      var cls = 'meso-mod-tut-pip';
      if (state.doneSteps.indexOf(STEP_DEFS[i].id) >= 0) cls += ' is-done';
      else if (i === state.currentIndex) cls += ' is-cur';
      pipsHtml += '<i class="' + cls + '"></i>';
    }

    cardEl.innerHTML =
      '<div class="meso-mod-tut-hd">' +
        '<span class="meso-mod-tut-badge">' + escapeHtml(headerTag) + '</span>' +
        '<div class="meso-mod-tut-pips" aria-hidden="true">' + pipsHtml + '</div>' +
        '<button type="button" class="meso-mod-tut-x" data-tut-act="skip" title="' + escapeHtml(skipLabel) + '">×</button>' +
      '</div>' +
      '<div class="meso-mod-tut-title">' + escapeHtml(step.title) + '</div>' +
      '<div class="meso-mod-tut-desc">' + escapeHtml(step.desc) + '</div>' +
      '<div class="meso-mod-tut-acts">' +
        '<button type="button" class="meso-mod-btn meso-mod-btn-ghost" data-tut-act="skip">' + escapeHtml(skipLabel) + '</button>' +
        '<button type="button" class="meso-mod-btn meso-mod-btn-primary" data-tut-act="next">' + escapeHtml(nextLabel) + '</button>' +
      '</div>';

    var skipBtns = cardEl.querySelectorAll('[data-tut-act="skip"]');
    for (var s = 0; s < skipBtns.length; s++) {
      skipBtns[s].onclick = function () { skip(); };
    }
    var nextBtn = cardEl.querySelector('[data-tut-act="next"]');
    if (nextBtn) {
      nextBtn.onclick = function () { next(); };
    }
  }

  function escapeHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function bindBus() {
    var bus = root.MESO_BUS;
    if (!bus || typeof bus.on !== 'function') return;

    unsubs.push(bus.on('menu:open', function () {
      visible = false;
      render();
    }));

    unsubs.push(bus.on('pick:begin', function () {
      if (state.completed || state.skipped) return;
      active = true;
      if (state.doneSteps.indexOf('pick') < 0) {
        state.currentIndex = 0;
      }
      visible = true;
      persist();
      notifyChange('pick:begin');
    }));

    unsubs.push(bus.on('game:start', function () {
      if (state.completed || state.skipped) return;
      active = true;
      visible = true;
      if (state.doneSteps.indexOf('pick') < 0) {
        completeStep('pick');
      } else {
        notifyChange('game:start');
      }
    }));

    unsubs.push(bus.on('region:inspect', function () {
      if (!active || state.completed || state.skipped) return;
      if (state.currentIndex <= 1) {
        completeStep('inspect');
      }
    }));

    unsubs.push(bus.on('tutorial:inspect', function () {
      if (!active || state.completed || state.skipped) return;
      if (state.currentIndex <= 1) {
        completeStep('inspect');
      }
    }));

    unsubs.push(bus.on('node:buy', function () {
      if (!active || state.completed || state.skipped) return;
      if (state.currentIndex <= 2) {
        completeStep('evolve');
      }
    }));

    unsubs.push(bus.on('region:expand', function () {
      if (!active || state.completed || state.skipped) return;
      if (state.currentIndex <= 3) {
        completeStep('expand');
      }
    }));

    unsubs.push(bus.on('crisis:start', function () {
      if (!active || state.completed || state.skipped) return;
      if (state.currentIndex === 4) {
        completeStep('survive');
      }
    }));

    unsubs.push(bus.on('crisis:resolve', function () {
      if (!active || state.completed || state.skipped) return;
      if (state.currentIndex === 4) {
        completeStep('survive');
      }
    }));

    unsubs.push(bus.on('game:finish', function () {
      visible = false;
      render();
    }));

    unsubs.push(bus.on('i18n:change', function () { render(); }));
    unsubs.push(bus.on('i18n:register', function () { render(); }));
  }

  function destroy() {
    destroyed = true;
    for (var i = 0; i < unsubs.length; i++) {
      try { unsubs[i](); } catch (_) {}
    }
    unsubs = [];
    if (cardObserver) {
      try { cardObserver.disconnect(); } catch (_) {}
      cardObserver = null;
    }
    if (docClickHandler && hasRealDom()) {
      try { document.removeEventListener('click', docClickHandler, true); } catch (_) {}
      docClickHandler = null;
    }
    if (cardEl && cardEl.parentNode) {
      try { cardEl.parentNode.removeChild(cardEl); } catch (_) {}
    }
    if (dockBtnEl && dockBtnEl.parentNode) {
      try { dockBtnEl.parentNode.removeChild(dockBtnEl); } catch (_) {}
    }
    cardEl = null;
    dockBtnEl = null;
  }

  var api = {
    STORAGE_KEY: STORAGE_KEY,
    STEPS: STEP_DEFS.map(function (s) { return Object.assign({}, s); }),
    getSteps: getSteps,
    getState: getState,
    start: start,
    next: next,
    completeStep: completeStep,
    skip: skip,
    restart: restart,
    show: show,
    hide: hide,
    onChange: function (fn) {
      if (root.MESO_BUS && typeof root.MESO_BUS.on === 'function') {
        return root.MESO_BUS.on('tutorial:change', fn);
      }
      return function () {};
    },
    destroy: destroy
  };

  bindBus();
  if (!state.completed && !state.skipped) {
    var initPhase = currentGamePhase();
    if (initPhase === 'pick') {
      active = true;
      visible = true;
    } else if (initPhase === 'play') {
      active = true;
      visible = true;
      if (state.doneSteps.indexOf('pick') < 0) {
        markDoneUpTo(0);
        state.currentIndex = Math.max(1, state.currentIndex);
        persist();
      }
    }
  }
  if (hasRealDom()) {
    mountDom();
  } else if (typeof document !== 'undefined' && document && typeof document.addEventListener === 'function') {
    try {
      document.addEventListener('DOMContentLoaded', mountDom, { once: true });
    } catch (_) {}
  }

  root.MESO_TUTORIAL = api;
  if (root.MESO_MODULES && typeof root.MESO_MODULES.register === 'function') {
    root.MESO_MODULES.register('tutorial', api);
  }
})(typeof window !== 'undefined' ? window : globalThis);
