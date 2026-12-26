/* Mesozoic Evolution - Bilingual Localization (zh-CN / en-US) Module
 * Exposes window.MESO_I18N, registers on window.MESO_MODULES ('i18n'),
 * and registers with window.MESO_API.registerI18n(...).
 *
 * Translates UI strings, 119 Theropod nodes, crises, endings, and live DOM text
 * without mutating internal Chinese node IDs used by game logic and save bitsets.
 */
(function (root) {
  'use strict';

  var STORAGE_KEY = 'meso.locale.v1';
  var DEFAULT_LOCALE = 'zh-CN';
  var SUPPORTED = ['zh-CN', 'en-US'];

  var currentLocale = DEFAULT_LOCALE;
  var customData = null;
  var lookupCacheLocale = null;
  var lookupCacheDataRef = null;
  var zhToLocaleMap = null;
  var attachedApi = null;

  // Store original Chinese strings per DOM node so zh-CN <-> en-US toggling is lossless.
  var origTextMap = typeof WeakMap === 'function' ? new WeakMap() : null;
  var origAttrMap = typeof WeakMap === 'function' ? new WeakMap() : null;

  var SKIP_TAGS = {
    SCRIPT: true,
    STYLE: true,
    NOSCRIPT: true,
    SVG: true,
    TITLE: false
  };

  function getData() {
    if (customData && typeof customData === 'object') return customData;
    if (root && root.MESO_I18N_DATA && typeof root.MESO_I18N_DATA === 'object') {
      return root.MESO_I18N_DATA;
    }
    return {};
  }

  function normalizeLocale(loc) {
    if (typeof loc !== 'string') return null;
    var s = loc.trim();
    if (!s) return null;
    var low = s.toLowerCase();
    if (low === 'zh-cn' || low === 'zh' || low === 'zh-hans') return 'zh-CN';
    if (low === 'en-us' || low === 'en' || low === 'en-gb') return 'en-US';
    return null;
  }

  function readPersistedLocale() {
    try {
      if (root && root.MESO_STORAGE && typeof root.MESO_STORAGE.getItem === 'function') {
        var v = root.MESO_STORAGE.getItem(STORAGE_KEY);
        var norm = normalizeLocale(v);
        if (norm) return norm;
      }
    } catch (_) {}
    try {
      if (root && root.localStorage && typeof root.localStorage.getItem === 'function') {
        var v2 = root.localStorage.getItem(STORAGE_KEY);
        var norm2 = normalizeLocale(v2);
        if (norm2) return norm2;
      }
    } catch (_) {}
    return DEFAULT_LOCALE;
  }

  function persistLocale(loc) {
    try {
      if (root && root.MESO_STORAGE && typeof root.MESO_STORAGE.setItem === 'function') {
        root.MESO_STORAGE.setItem(STORAGE_KEY, loc);
        return true;
      }
    } catch (_) {}
    try {
      if (root && root.localStorage && typeof root.localStorage.setItem === 'function') {
        root.localStorage.setItem(STORAGE_KEY, loc);
        return true;
      }
    } catch (_) {}
    return false;
  }

  function emitBus(event, payload) {
    try {
      if (root && root.MESO_BUS && typeof root.MESO_BUS.emit === 'function') {
        root.MESO_BUS.emit(event, payload);
      }
    } catch (_) {}
  }

  function lookupPath(bundle, key) {
    if (!bundle || typeof bundle !== 'object' || typeof key !== 'string' || !key) {
      return undefined;
    }
    if (Object.prototype.hasOwnProperty.call(bundle, key) && typeof bundle[key] === 'string') {
      return bundle[key];
    }
    var parts = key.split('.');
    var cur = bundle;
    for (var i = 0; i < parts.length; i++) {
      if (!cur || typeof cur !== 'object') return undefined;
      if (!Object.prototype.hasOwnProperty.call(cur, parts[i])) return undefined;
      cur = cur[parts[i]];
    }
    return typeof cur === 'string' ? cur : undefined;
  }

  function interpolate(str, vars) {
    if (!vars || typeof vars !== 'object' || typeof str !== 'string') return str;
    return str.replace(/\{([a-zA-Z0-9_]+)\}/g, function (match, name) {
      if (Object.prototype.hasOwnProperty.call(vars, name) && vars[name] !== undefined && vars[name] !== null) {
        return String(vars[name]);
      }
      return match;
    });
  }

  /**
   * Translates a dot-key. Supports both calling styles:
   * - t(key, varsObj)
   * - t(key, fallbackStr, varsObj)   [MESO_API.registerI18n contract]
   */
  function t(key, varsOrFallback, maybeVars) {
    if (typeof key !== 'string' || !key) return '';

    var fallback;
    var vars = null;
    if (typeof varsOrFallback === 'string') {
      fallback = varsOrFallback;
      if (maybeVars && typeof maybeVars === 'object') vars = maybeVars;
    } else if (varsOrFallback && typeof varsOrFallback === 'object') {
      vars = varsOrFallback;
    }

    var data = getData();
    var primary = data[currentLocale];
    var val = lookupPath(primary, key);

    if (val === undefined && currentLocale !== DEFAULT_LOCALE) {
      val = lookupPath(data[DEFAULT_LOCALE], key);
    }
    if (val === undefined) {
      val = fallback !== undefined ? fallback : key;
    }
    return interpolate(val, vars);
  }

  function translateNode(id, field) {
    var key = typeof id === 'string' ? id : '';
    var data = getData();
    var locNodes = data[currentLocale] && data[currentLocale].nodes;
    var zhNodes = data[DEFAULT_LOCALE] && data[DEFAULT_LOCALE].nodes;
    var entry = (locNodes && Object.prototype.hasOwnProperty.call(locNodes, key))
      ? locNodes[key]
      : null;
    var zhEntry = (zhNodes && Object.prototype.hasOwnProperty.call(zhNodes, key))
      ? zhNodes[key]
      : null;

    var found = !!(entry || zhEntry);
    var name = (entry && entry.name) || (zhEntry && zhEntry.name) || key;
    var summary = (entry && entry.summary) || (zhEntry && zhEntry.summary) || '';

    if (field === 'name') return name;
    if (field === 'summary') return summary;

    return {
      id: key,
      name: name,
      summary: summary,
      found: found,
      toString: function () { return this.name; }
    };
  }

  function translateCrisis(id, field) {
    var key = typeof id === 'string' ? id : '';
    var data = getData();
    var locCrises = data[currentLocale] && data[currentLocale].crises;
    var zhCrises = data[DEFAULT_LOCALE] && data[DEFAULT_LOCALE].crises;
    var entry = (locCrises && Object.prototype.hasOwnProperty.call(locCrises, key))
      ? locCrises[key]
      : null;
    var zhEntry = (zhCrises && Object.prototype.hasOwnProperty.call(zhCrises, key))
      ? zhCrises[key]
      : null;

    var found = !!(entry || zhEntry);
    var title = (entry && entry.title) || (zhEntry && zhEntry.title) || key;
    var summary = (entry && entry.summary) || (zhEntry && zhEntry.summary) || '';

    if (field === 'title') return title;
    if (field === 'summary') return summary;

    return {
      id: key,
      title: title,
      summary: summary,
      found: found,
      toString: function () { return this.title; }
    };
  }

  function translateEnding(id) {
    if (typeof id !== 'string' || !id) return '';
    return t('endings.' + id, id);
  }

  // ── Fast Chinese-to-Active-Locale Lookup Table ──

  function indexPair(zhObj, locObj, map) {
    if (!zhObj || !locObj || typeof zhObj !== 'object' || typeof locObj !== 'object') return;
    var keys = Object.keys(zhObj);
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i];
      var zv = zhObj[k];
      var lv = locObj[k];
      if (typeof zv === 'string' && typeof lv === 'string') {
        if (zv && zv.indexOf('{') < 0 && !Object.prototype.hasOwnProperty.call(map, zv)) {
          map[zv] = lv;
        }
      } else if (zv && lv && typeof zv === 'object' && typeof lv === 'object') {
        indexPair(zv, lv, map);
      }
    }
  }

  function getLookupMap() {
    var data = getData();
    if (zhToLocaleMap && lookupCacheLocale === currentLocale && lookupCacheDataRef === data) {
      return zhToLocaleMap;
    }
    var map = Object.create(null);
    var zh = data[DEFAULT_LOCALE];
    var loc = data[currentLocale];
    if (zh && loc) {
      indexPair(zh, loc, map);
      // Also map internal Chinese node IDs directly to localized node display names.
      if (loc.nodes && typeof loc.nodes === 'object') {
        var nids = Object.keys(loc.nodes);
        for (var i = 0; i < nids.length; i++) {
          var nid = nids[i];
          var entry = loc.nodes[nid];
          if (entry && typeof entry.name === 'string' && !Object.prototype.hasOwnProperty.call(map, nid)) {
            map[nid] = entry.name;
          }
        }
      }
    }
    zhToLocaleMap = map;
    lookupCacheLocale = currentLocale;
    lookupCacheDataRef = data;
    return map;
  }

  function translateDynamicEn(trimmed, map) {
    var m;

    // Save slot labels: "存档 1：空" / "存档 1：版本不符" / "存档 1：189.8 Ma，2 区"
    m = /^存档\s*(\d+)：(.+)$/.exec(trimmed);
    if (m) {
      var slotNum = m[1];
      var tail = m[2];
      if (tail === '空') return 'Save Slot ' + slotNum + ': Empty';
      if (tail === '版本不符') return 'Save Slot ' + slotNum + ': Version Mismatch';
      var maRegs = /^([\d.]+\s*Ma)，(\d+)\s*区$/.exec(tail);
      if (maRegs) {
        return 'Save Slot ' + slotNum + ': ' + maRegs[1] + ', ' + maRegs[2] +
          (maRegs[2] === '1' ? ' Region' : ' Regions');
      }
      return 'Save Slot ' + slotNum + ': ' + tail;
    }

    // Overwrite prompt: "覆盖存档 1？"
    m = /^覆盖存档\s*(\d+)？$/.exec(trimmed);
    if (m) return 'Overwrite Save Slot ' + m[1] + '?';

    // Load button title: "有 2 个存档"
    m = /^有\s*(\d+)\s*个存档$/.exec(trimmed);
    if (m) return m[1] + (m[1] === '1' ? ' save available' : ' saves available');

    // News count: "12 条"
    m = /^(\d+)\s*条$/.exec(trimmed);
    if (m) return m[1] + (m[1] === '1' ? ' entry' : ' entries');

    // Expand button: "扩张  12 EP"
    m = /^扩张(\s+)(\d+\s*EP)$/.exec(trimmed);
    if (m) return 'Expand' + m[1] + m[2];

    // Region card title: "R02 温带森林"
    m = /^(R\d+(?:-[a-z0-9]+)?)\s+(.+)$/i.exec(trimmed);
    if (m && Object.prototype.hasOwnProperty.call(map, m[2])) {
      return m[1] + ' ' + map[m[2]];
    }

    // Period + epoch header: "三叠纪  诺利期"
    m = /^([^\s]+)(\s+)([^\s]+)$/.exec(trimmed);
    if (m && Object.prototype.hasOwnProperty.call(map, m[1]) && Object.prototype.hasOwnProperty.call(map, m[3])) {
      return map[m[1]] + m[2] + map[m[3]];
    }

    // Crisis countdown: "距三叠纪末大灭绝还剩 3 分 12 秒"
    m = /^距(.+?)还剩\s*(\d+)\s*分\s*(\d+)\s*秒$/.exec(trimmed);
    if (m) {
      var evName = Object.prototype.hasOwnProperty.call(map, m[1]) ? map[m[1]] : m[1];
      return evName + ' in ' + m[2] + 'm ' + m[3] + 's';
    }

    // Refugia percentage: "避难所 35%"
    m = /^避难所\s*(\d+%)$/.exec(trimmed);
    if (m) return 'Refugia ' + m[1];

    // Community header: "群落（14 种）"
    m = /^群落（(\d+)\s*种）$/.exec(trimmed);
    if (m) return 'Ecological Community (' + m[1] + ' species)';

    return null;
  }

  function translateText(rawZh) {
    if (typeof rawZh !== 'string') return '';
    if (!rawZh || currentLocale === DEFAULT_LOCALE) return rawZh;

    var map = getLookupMap();
    if (Object.prototype.hasOwnProperty.call(map, rawZh)) {
      return map[rawZh];
    }

    var leadMatch = /^(\s*)([\s\S]*?)(\s*)$/.exec(rawZh);
    if (!leadMatch) return rawZh;
    var lead = leadMatch[1];
    var core = leadMatch[2];
    var trail = leadMatch[3];
    if (!core) return rawZh;

    if (Object.prototype.hasOwnProperty.call(map, core)) {
      return lead + map[core] + trail;
    }

    if (currentLocale === 'en-US') {
      var dyn = translateDynamicEn(core, map);
      if (dyn !== null) return lead + dyn + trail;
    }

    return rawZh;
  }

  // ── Live DOM Application (Headless Safe, Lossless Roundtrip) ──

  function getOrigAttrRecord(el) {
    if (!origAttrMap) return null;
    var rec = origAttrMap.get(el);
    if (!rec) {
      rec = Object.create(null);
      origAttrMap.set(el, rec);
    }
    return rec;
  }

  function applyElementAttributes(el) {
    if (!el || typeof el.getAttribute !== 'function') return 0;
    var count = 0;

    var dataKey = el.getAttribute('data-i18n');
    if (typeof dataKey === 'string' && dataKey) {
      el.textContent = t(dataKey);
      count++;
    }

    var titleKey = el.getAttribute('data-i18n-title');
    if (typeof titleKey === 'string' && titleKey) {
      el.setAttribute('title', t(titleKey));
      count++;
    } else {
      var titleVal = el.getAttribute('title');
      if (typeof titleVal === 'string' && titleVal) {
        var recT = getOrigAttrRecord(el);
        var origT = recT ? (recT.title !== undefined ? recT.title : (recT.title = titleVal)) : titleVal;
        var nextT = translateText(origT);
        if (nextT !== titleVal) {
          el.setAttribute('title', nextT);
          count++;
        }
      }
    }

    var ariaKey = el.getAttribute('data-i18n-aria');
    if (typeof ariaKey === 'string' && ariaKey) {
      el.setAttribute('aria-label', t(ariaKey));
      count++;
    } else {
      var ariaVal = el.getAttribute('aria-label');
      if (typeof ariaVal === 'string' && ariaVal) {
        var recA = getOrigAttrRecord(el);
        var origA = recA ? (recA.aria !== undefined ? recA.aria : (recA.aria = ariaVal)) : ariaVal;
        var nextA = translateText(origA);
        if (nextA !== ariaVal) {
          el.setAttribute('aria-label', nextA);
          count++;
        }
      }
    }

    var phKey = el.getAttribute('data-i18n-placeholder');
    if (typeof phKey === 'string' && phKey) {
      el.setAttribute('placeholder', t(phKey));
      count++;
    }

    return count;
  }

  function walkDom(node) {
    if (!node) return 0;
    var changed = 0;

    // Text node (nodeType === 3)
    if (node.nodeType === 3) {
      var cur = node.nodeValue;
      if (typeof cur === 'string' && cur.trim()) {
        var orig = origTextMap
          ? (origTextMap.has(node) ? origTextMap.get(node) : (origTextMap.set(node, cur), cur))
          : cur;
        var next = translateText(orig);
        if (next !== cur) {
          node.nodeValue = next;
          changed++;
        }
      }
      return changed;
    }

    // Element node (nodeType === 1) or Document (nodeType === 9)
    if (node.nodeType === 1) {
      var tag = typeof node.tagName === 'string' ? node.tagName.toUpperCase() : '';
      if (SKIP_TAGS[tag]) return 0;

      var rawDataKey = typeof node.getAttribute === 'function' ? node.getAttribute('data-i18n') : null;
      var hasDataKey = typeof rawDataKey === 'string' && !!rawDataKey;
      changed += applyElementAttributes(node);
      if (hasDataKey) return changed;
    }

    var children = node.childNodes;
    if (children && children.length) {
      for (var i = 0; i < children.length; i++) {
        changed += walkDom(children[i]);
      }
    }
    return changed;
  }

  function applyDom(targetRoot) {
    if (typeof document === 'undefined' || !document) return 0;
    var scope = targetRoot || document;
    var changed = 0;

    if (scope === document) {
      try {
        if (document.documentElement) {
          document.documentElement.lang = currentLocale;
        }
        var docTitle = t('app.pageTitle');
        if (docTitle && docTitle !== 'app.pageTitle') {
          document.title = docTitle;
        }
      } catch (_) {}
      if (document.body) {
        changed += walkDom(document.body);
      }
      return changed;
    }

    return walkDom(scope);
  }

  // ── Locale State Management ──

  function getLocale() {
    return currentLocale;
  }

  function setLocale(locale, opts) {
    var next = normalizeLocale(locale);
    if (!next) return false;

    var prev = currentLocale;
    currentLocale = next;
    zhToLocaleMap = null;
    lookupCacheLocale = null;

    if (!(opts && opts.persist === false)) {
      persistLocale(next);
    }

    if (!(opts && opts.applyDom === false) && typeof document !== 'undefined') {
      try { applyDom(document); } catch (_) {}
    }

    if (prev !== next || (opts && opts.forceEmit)) {
      emitBus('i18n:change', { locale: next, prevLocale: prev });
    }
    return true;
  }

  function loadData(data) {
    if (data && typeof data === 'object') {
      customData = data;
      zhToLocaleMap = null;
      lookupCacheLocale = null;
      lookupCacheDataRef = null;
      return true;
    }
    return false;
  }

  var dockBtnEl = null;

  function hasRealDom() {
    return typeof document !== 'undefined' &&
      !!document &&
      !!document.body &&
      document.body.nodeType === 1 &&
      typeof document.createElement === 'function' &&
      typeof document.body.appendChild === 'function';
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

  function updateDockBtn() {
    if (!dockBtnEl) return;
    dockBtnEl.textContent = currentLocale === 'en-US' ? '中文' : 'EN';
    dockBtnEl.title = t('dock.langTitle', currentLocale === 'en-US' ? 'Switch Language (EN / 中文)' : '切换界面语言（中 / EN）');
    dockBtnEl.classList.toggle('is-active', currentLocale === 'en-US');
  }

  function mountDom() {
    if (!hasRealDom() || dockBtnEl) return;
    try {
      var dock = ensureDock();
      if (!dock) return;
      dockBtnEl = document.createElement('button');
      dockBtnEl.type = 'button';
      dockBtnEl.className = 'meso-mod-dock-btn';
      dockBtnEl.setAttribute('data-meso-mod', 'i18n');
      dockBtnEl.addEventListener('click', function () {
        toggleLocale();
      });
      dock.appendChild(dockBtnEl);
      updateDockBtn();
    } catch (_) {}
  }

  function toggleLocale() {
    var next = currentLocale === 'en-US' ? 'zh-CN' : 'en-US';
    setLocale(next);
    return currentLocale;
  }

  // ── Registration with MESO_MODULES & MESO_API ──

  var api = {
    t: t,
    translateNode: translateNode,
    translateCrisis: translateCrisis,
    translateEnding: translateEnding,
    translateText: translateText,
    getLocale: getLocale,
    setLocale: setLocale,
    toggleLocale: toggleLocale,
    getLang: getLocale,
    setLang: setLocale,
    getSupportedLocales: function () { return SUPPORTED.slice(); },
    applyDom: applyDom,
    loadData: loadData,
    STORAGE_KEY: STORAGE_KEY
  };

  function attachApi() {
    if (!root || !root.MESO_API || typeof root.MESO_API.registerI18n !== 'function') {
      return false;
    }
    if (attachedApi === root.MESO_API) return true;
    attachedApi = root.MESO_API;
    try {
      root.MESO_API.registerI18n(api);
      return true;
    } catch (_) {
      return false;
    }
  }

  currentLocale = readPersistedLocale();
  root.MESO_I18N = api;

  if (root.MESO_MODULES && typeof root.MESO_MODULES.register === 'function') {
    root.MESO_MODULES.register('i18n', api);
  }

  attachApi();

  if (root.MESO_BUS && typeof root.MESO_BUS.on === 'function') {
    var reapplyIfNonDefault = function () {
      attachApi();
      updateDockBtn();
      if (currentLocale !== DEFAULT_LOCALE && hasRealDom()) {
        try { applyDom(document); } catch (_) {}
      }
    };
    root.MESO_BUS.on('game:init', reapplyIfNonDefault);
    root.MESO_BUS.on('menu:open', reapplyIfNonDefault);
    root.MESO_BUS.on('pick:begin', reapplyIfNonDefault);
    root.MESO_BUS.on('game:start', reapplyIfNonDefault);
    root.MESO_BUS.on('i18n:change', function () { updateDockBtn(); });
  }

  if (hasRealDom()) {
    mountDom();
  } else if (typeof document !== 'undefined' && document && typeof document.addEventListener === 'function') {
    try {
      document.addEventListener('DOMContentLoaded', mountDom, { once: true });
    } catch (_) {}
  }
})(typeof window !== 'undefined' ? window : globalThis);
