/* Mesozoic Evolution - Unified Storage & Save Backup/Transfer Module
 * Exposes window.MESO_STORAGE, registers on window.MESO_MODULES ('storage'),
 * and hooks into window.MESO_API.registerStorageAdapter(...).
 *
 * Supports:
 * - Electron native file IPC (window.MESO_DESKTOP.storage) with sync mirror cache
 * - Browser localStorage fallback + in-memory cache for headless/restricted runtimes
 * - Versioned, checksum-verified save export/import ('mesozoic-save-v2')
 * - 1-click browser/desktop .json backup & restore helpers
 */
(function (root) {
  'use strict';

  var SAVE_FORMAT = 'mesozoic-save-v2';
  var SAVE_VERSION = 2;
  var SAVE_SLOTS = 3;
  var SLOT_PREFIX = 'meso_save_';
  var KNOWN_META_KEYS = [
    'meso_save_1',
    'meso_save_2',
    'meso_save_3',
    'meso.locale.v1',
    'meso.tutorial.v1',
    'meso.codex.v1',
    'meso.difficulty.v1'
  ];

  var cache = Object.create(null);
  var tombstones = Object.create(null);
  var dirtyKeys = Object.create(null);
  var ready = false;
  var hydratingPromise = null;
  var attachedApi = null;

  // ── Pure-JS UTF-8 + FIPS 180-4 SHA-256 (synchronous, zero dependencies) ──

  var SHA256_K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
  ];

  function utf8Bytes(str) {
    var out = [];
    for (var i = 0; i < str.length; i++) {
      var code = str.charCodeAt(i);
      if (code >= 0xd800 && code <= 0xdbff && i + 1 < str.length) {
        var lo = str.charCodeAt(i + 1);
        if (lo >= 0xdc00 && lo <= 0xdfff) {
          code = ((code - 0xd800) << 10) + (lo - 0xdc00) + 0x10000;
          i++;
        }
      }
      if (code < 0x80) {
        out.push(code);
      } else if (code < 0x800) {
        out.push(0xc0 | (code >> 6), 0x80 | (code & 0x3f));
      } else if (code < 0x10000) {
        out.push(
          0xe0 | (code >> 12),
          0x80 | ((code >> 6) & 0x3f),
          0x80 | (code & 0x3f)
        );
      } else {
        out.push(
          0xf0 | (code >> 18),
          0x80 | ((code >> 12) & 0x3f),
          0x80 | ((code >> 6) & 0x3f),
          0x80 | (code & 0x3f)
        );
      }
    }
    return out;
  }

  function rotr(x, n) {
    return (x >>> n) | (x << (32 - n));
  }

  function sha256Hex(str) {
    var bytes = utf8Bytes(String(str));
    var bitLenHi = Math.floor(bytes.length / 0x20000000);
    var bitLenLo = (bytes.length << 3) >>> 0;

    bytes.push(0x80);
    while ((bytes.length % 64) !== 56) bytes.push(0);

    bytes.push(
      (bitLenHi >>> 24) & 0xff,
      (bitLenHi >>> 16) & 0xff,
      (bitLenHi >>> 8) & 0xff,
      bitLenHi & 0xff,
      (bitLenLo >>> 24) & 0xff,
      (bitLenLo >>> 16) & 0xff,
      (bitLenLo >>> 8) & 0xff,
      bitLenLo & 0xff
    );

    var h0 = 0x6a09e667;
    var h1 = 0xbb67ae85;
    var h2 = 0x3c6ef372;
    var h3 = 0xa54ff53a;
    var h4 = 0x510e527f;
    var h5 = 0x9b05688c;
    var h6 = 0x1f83d9ab;
    var h7 = 0x5be0cd19;

    var w = new Array(64);
    for (var offset = 0; offset < bytes.length; offset += 64) {
      var j;
      for (j = 0; j < 16; j++) {
        var base = offset + (j << 2);
        w[j] = (
          ((bytes[base] << 24) |
            (bytes[base + 1] << 16) |
            (bytes[base + 2] << 8) |
            bytes[base + 3]) >>> 0
        );
      }
      for (j = 16; j < 64; j++) {
        var s0 = rotr(w[j - 15], 7) ^ rotr(w[j - 15], 18) ^ (w[j - 15] >>> 3);
        var s1 = rotr(w[j - 2], 17) ^ rotr(w[j - 2], 19) ^ (w[j - 2] >>> 10);
        w[j] = (w[j - 16] + s0 + w[j - 7] + s1) >>> 0;
      }

      var a = h0;
      var b = h1;
      var c = h2;
      var d = h3;
      var e = h4;
      var f = h5;
      var g = h6;
      var h = h7;

      for (j = 0; j < 64; j++) {
        var S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
        var ch = (e & f) ^ ((~e) & g);
        var temp1 = (h + S1 + ch + SHA256_K[j] + w[j]) >>> 0;
        var S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
        var maj = (a & b) ^ (a & c) ^ (b & c);
        var temp2 = (S0 + maj) >>> 0;

        h = g;
        g = f;
        f = e;
        e = (d + temp1) >>> 0;
        d = c;
        c = b;
        b = a;
        a = (temp1 + temp2) >>> 0;
      }

      h0 = (h0 + a) >>> 0;
      h1 = (h1 + b) >>> 0;
      h2 = (h2 + c) >>> 0;
      h3 = (h3 + d) >>> 0;
      h4 = (h4 + e) >>> 0;
      h5 = (h5 + f) >>> 0;
      h6 = (h6 + g) >>> 0;
      h7 = (h7 + h) >>> 0;
    }

    var words = [h0, h1, h2, h3, h4, h5, h6, h7];
    var hex = '';
    for (var k = 0; k < words.length; k++) {
      var part = words[k].toString(16);
      while (part.length < 8) part = '0' + part;
      hex += part;
    }
    return hex;
  }

  function canonicalJson(val) {
    if (val === null) return 'null';
    var t = typeof val;
    if (t === 'boolean') return val ? 'true' : 'false';
    if (t === 'number') return isFinite(val) ? JSON.stringify(val) : 'null';
    if (t === 'string') return JSON.stringify(val);
    if (Array.isArray(val)) {
      var arr = [];
      for (var i = 0; i < val.length; i++) {
        var item = val[i];
        arr.push((item === undefined || typeof item === 'function') ? 'null' : canonicalJson(item));
      }
      return '[' + arr.join(',') + ']';
    }
    if (t === 'object') {
      var keys = Object.keys(val).sort();
      var pairs = [];
      for (var j = 0; j < keys.length; j++) {
        var key = keys[j];
        var v = val[key];
        if (v === undefined || typeof v === 'function') continue;
        pairs.push(JSON.stringify(key) + ':' + canonicalJson(v));
      }
      return '{' + pairs.join(',') + '}';
    }
    return 'null';
  }

  function computeChecksum(payload) {
    return 'sha256:' + sha256Hex(canonicalJson(payload));
  }

  // ── Backend Discovery Helpers ──

  function isThenable(v) {
    return !!(v && (typeof v === 'object' || typeof v === 'function') && typeof v.then === 'function');
  }

  function getDesktopStorage() {
    try {
      if (root && root.MESO_DESKTOP && root.MESO_DESKTOP.storage && typeof root.MESO_DESKTOP.storage === 'object') {
        return root.MESO_DESKTOP.storage;
      }
    } catch (_) {}
    return null;
  }

  function getLocalStorage() {
    try {
      if (root && root.localStorage &&
          typeof root.localStorage.getItem === 'function' &&
          typeof root.localStorage.setItem === 'function') {
        return root.localStorage;
      }
    } catch (_) {}
    try {
      if (typeof localStorage !== 'undefined' && localStorage &&
          typeof localStorage.getItem === 'function' &&
          typeof localStorage.setItem === 'function') {
        return localStorage;
      }
    } catch (_) {}
    return null;
  }

  function pickMethod(obj, names) {
    if (!obj) return null;
    for (var i = 0; i < names.length; i++) {
      if (typeof obj[names[i]] === 'function') return names[i];
    }
    return null;
  }

  function hasSyncDesktop(ds) {
    if (!ds) return false;
    return !!(
      pickMethod(ds, ['getItemSync', 'readSync', 'getSync']) ||
      pickMethod(ds, ['setItemSync', 'writeSync', 'setSync'])
    );
  }

  function getBackend() {
    var ds = getDesktopStorage();
    if (ds) {
      return hasSyncDesktop(ds) ? 'desktop-sync' : 'desktop-async';
    }
    if (getLocalStorage()) return 'localStorage';
    return 'memory';
  }

  function emitBus(event, payload) {
    try {
      if (root && root.MESO_BUS && typeof root.MESO_BUS.emit === 'function') {
        root.MESO_BUS.emit(event, payload);
      }
    } catch (_) {}
  }

  function lsGet(key) {
    var ls = getLocalStorage();
    if (!ls) return null;
    try {
      var val = ls.getItem(key);
      return typeof val === 'string' ? val : null;
    } catch (_) {
      return null;
    }
  }

  function lsSet(key, val) {
    var ls = getLocalStorage();
    if (!ls) return false;
    try {
      ls.setItem(key, val);
      return true;
    } catch (_) {
      return false;
    }
  }

  function lsRemove(key) {
    var ls = getLocalStorage();
    if (!ls) return false;
    try {
      if (typeof ls.removeItem === 'function') ls.removeItem(key);
      return true;
    } catch (_) {
      return false;
    }
  }

  // ── Core Synchronous Key-Value Operations ──

  function desktopReadSync(ds, key) {
    var syncName = pickMethod(ds, ['getItemSync', 'readSync', 'getSync']);
    if (syncName) {
      try {
        var r = ds[syncName](key);
        if (!isThenable(r)) {
          return { sync: true, ok: true, value: (typeof r === 'string' ? r : null) };
        }
      } catch (_) {
        return { sync: true, ok: false, value: null };
      }
    }
    var genName = pickMethod(ds, ['getItem', 'read', 'get']);
    if (genName) {
      try {
        var g = ds[genName](key);
        if (!isThenable(g)) {
          return { sync: true, ok: true, value: (typeof g === 'string' ? g : null) };
        }
        // Async promise returned: hydrate cache once resolved if key not modified locally.
        g.then(function (resolved) {
          if (dirtyKeys[key] || tombstones[key]) return;
          if (typeof resolved === 'string') {
            cache[key] = resolved;
            lsSet(key, resolved);
          }
        }, function () {});
        return { sync: false, ok: true, value: null };
      } catch (_) {
        return { sync: false, ok: false, value: null };
      }
    }
    return { sync: false, ok: false, value: null };
  }

  function desktopWrite(ds, key, val) {
    var syncName = pickMethod(ds, ['setItemSync', 'writeSync', 'setSync']);
    if (syncName) {
      try {
        ds[syncName](key, val);
        return true;
      } catch (_) {
        return false;
      }
    }
    var genName = pickMethod(ds, ['setItem', 'write', 'set']);
    if (genName) {
      try {
        var res = ds[genName](key, val);
        if (isThenable(res)) {
          res.then(function () {}, function () {});
        }
        return true;
      } catch (_) {
        return false;
      }
    }
    return false;
  }

  function desktopRemove(ds, key) {
    var syncName = pickMethod(ds, ['removeItemSync', 'deleteSync', 'removeSync']);
    if (syncName) {
      try {
        ds[syncName](key);
        return true;
      } catch (_) {
        return false;
      }
    }
    var genName = pickMethod(ds, ['removeItem', 'delete', 'remove']);
    if (genName) {
      try {
        var res = ds[genName](key);
        if (isThenable(res)) {
          res.then(function () {}, function () {});
        }
        return true;
      } catch (_) {
        return false;
      }
    }
    return false;
  }

  function getItem(key) {
    if (typeof key !== 'string' || !key) return null;
    if (tombstones[key]) return null;

    var ds = getDesktopStorage();
    if (ds) {
      var res = desktopReadSync(ds, key);
      if (res.sync && res.ok) {
        if (typeof res.value === 'string') {
          cache[key] = res.value;
          return res.value;
        }
        if (Object.prototype.hasOwnProperty.call(cache, key)) {
          delete cache[key];
        }
      }
    }

    if (Object.prototype.hasOwnProperty.call(cache, key)) {
      return cache[key];
    }

    var fromLs = lsGet(key);
    if (typeof fromLs === 'string') {
      cache[key] = fromLs;
      return fromLs;
    }
    return null;
  }

  function setItem(key, value) {
    if (typeof key !== 'string' || !key) return false;
    var str = String(value);
    cache[key] = str;
    delete tombstones[key];
    dirtyKeys[key] = true;

    var ds = getDesktopStorage();
    if (ds) {
      desktopWrite(ds, key, str);
    }
    lsSet(key, str);
    return true;
  }

  function removeItem(key) {
    if (typeof key !== 'string' || !key) return false;
    delete cache[key];
    tombstones[key] = true;
    dirtyKeys[key] = true;

    var ds = getDesktopStorage();
    if (ds) {
      desktopRemove(ds, key);
    }
    lsRemove(key);
    return true;
  }

  function getJson(key, fallback) {
    var raw = getItem(key);
    if (raw == null) return fallback !== undefined ? fallback : null;
    try {
      return JSON.parse(raw);
    } catch (_) {
      return fallback !== undefined ? fallback : null;
    }
  }

  function setJson(key, val) {
    try {
      return setItem(key, JSON.stringify(val));
    } catch (_) {
      return false;
    }
  }

  function hydrateFromLocalStorage() {
    var ls = getLocalStorage();
    if (!ls) return;
    try {
      var len = typeof ls.length === 'number' ? ls.length : 0;
      for (var i = 0; i < len; i++) {
        var k = typeof ls.key === 'function' ? ls.key(i) : null;
        if (!k || dirtyKeys[k] || tombstones[k]) continue;
        if (k.indexOf('meso_') === 0 || k.indexOf('meso.') === 0) {
          var v = ls.getItem(k);
          if (typeof v === 'string') cache[k] = v;
        }
      }
    } catch (_) {}
  }

  function hydrate() {
    hydrateFromLocalStorage();

    var ds = getDesktopStorage();
    if (!ds) {
      ready = true;
      return Promise.resolve(true);
    }

    // 1) Synchronous bulk hydration if provided by Electron preload.
    var allSync = pickMethod(ds, ['getAllSync', 'dumpSync']);
    if (allSync) {
      try {
        var map = ds[allSync]();
        if (map && typeof map === 'object' && !isThenable(map)) {
          var keys = Object.keys(map);
          for (var i = 0; i < keys.length; i++) {
            var k = keys[i];
            if (dirtyKeys[k] || tombstones[k]) continue;
            if (typeof map[k] === 'string') {
              cache[k] = map[k];
              lsSet(k, map[k]);
            }
          }
          ready = true;
          return Promise.resolve(true);
        }
      } catch (_) {}
    }

    var listSync = pickMethod(ds, ['listKeysSync', 'keysSync']);
    var readSync = pickMethod(ds, ['getItemSync', 'readSync', 'getSync']);
    if (readSync) {
      var keyList = KNOWN_META_KEYS.slice();
      if (listSync) {
        try {
          var extra = ds[listSync]();
          if (Array.isArray(extra)) {
            for (var j = 0; j < extra.length; j++) {
              if (typeof extra[j] === 'string' && keyList.indexOf(extra[j]) < 0) {
                keyList.push(extra[j]);
              }
            }
          }
        } catch (_) {}
      }
      for (var m = 0; m < keyList.length; m++) {
        var kk = keyList[m];
        if (dirtyKeys[kk] || tombstones[kk]) continue;
        try {
          var vv = ds[readSync](kk);
          if (typeof vv === 'string') {
            cache[kk] = vv;
            lsSet(kk, vv);
          }
        } catch (_) {}
      }
      ready = true;
      return Promise.resolve(true);
    }

    // 2) Async hydration path for Promise-based Electron IPC bridges.
    if (hydratingPromise) return hydratingPromise;
    hydratingPromise = Promise.resolve().then(function () {
      var allAsync = pickMethod(ds, ['getAll', 'dump']);
      if (allAsync) {
        return Promise.resolve(ds[allAsync]()).then(function (map) {
          if (map && typeof map === 'object') {
            var ks = Object.keys(map);
            for (var i = 0; i < ks.length; i++) {
              var k = ks[i];
              if (dirtyKeys[k] || tombstones[k]) continue;
              if (typeof map[k] === 'string') {
                cache[k] = map[k];
                lsSet(k, map[k]);
              }
            }
          }
        });
      }
      var listAsync = pickMethod(ds, ['listKeys', 'keys']);
      var readAsync = pickMethod(ds, ['getItem', 'read', 'get']);
      if (!readAsync) return;

      var keysPromise = listAsync
        ? Promise.resolve(ds[listAsync]()).catch(function () { return KNOWN_META_KEYS.slice(); })
        : Promise.resolve(KNOWN_META_KEYS.slice());

      return keysPromise.then(function (arr) {
        var merged = KNOWN_META_KEYS.slice();
        if (Array.isArray(arr)) {
          for (var i = 0; i < arr.length; i++) {
            if (typeof arr[i] === 'string' && merged.indexOf(arr[i]) < 0) merged.push(arr[i]);
          }
        }
        return Promise.all(merged.map(function (k) {
          if (dirtyKeys[k] || tombstones[k]) return Promise.resolve();
          return Promise.resolve(ds[readAsync](k)).then(function (v) {
            if (dirtyKeys[k] || tombstones[k]) return;
            if (typeof v === 'string') {
              cache[k] = v;
              lsSet(k, v);
            }
          }).catch(function () {});
        }));
      });
    }).then(function () {
      ready = true;
      emitBus('storage:ready', { backend: getBackend() });
      try {
        if (root && root.MESO_API && typeof root.MESO_API.refreshMenu === 'function') {
          root.MESO_API.refreshMenu();
        }
      } catch (_) {}
      return true;
    }).catch(function () {
      ready = true;
      return false;
    });

    return hydratingPromise;
  }

  // ── Slot Helpers & Validation ──

  function normalizeSlot(slot) {
    if (slot === null || slot === undefined || slot === '') return null;
    var n = Number(slot);
    if (!isFinite(n) || Math.floor(n) !== n) return null;
    if (n < 1 || n > SAVE_SLOTS) return null;
    return n;
  }

  function slotKey(slot) {
    var s = normalizeSlot(slot);
    return SLOT_PREFIX + (s || 1);
  }

  function readSlot(slot) {
    var s = normalizeSlot(slot);
    if (!s) return null;
    return getItem(SLOT_PREFIX + s);
  }

  function writeSlot(slot, str) {
    var s = normalizeSlot(slot);
    if (!s || typeof str !== 'string') return false;
    return setItem(SLOT_PREFIX + s, str);
  }

  function removeSlot(slot) {
    var s = normalizeSlot(slot);
    if (!s) return false;
    return removeItem(SLOT_PREFIX + s);
  }

  function expectedSaveVersion() {
    try {
      if (root && root.MESO_API && typeof root.MESO_API.getVersion === 'function') {
        var ver = root.MESO_API.getVersion();
        if (ver && typeof ver.save === 'number' && isFinite(ver.save)) return ver.save;
      }
    } catch (_) {}
    return SAVE_VERSION;
  }

  function validatePayload(payload) {
    if (!payload || typeof payload !== 'object' || Array.isArray(payload)) {
      return { ok: false, error: 'invalid_payload' };
    }
    var expV = expectedSaveVersion();
    if (payload.v !== expV) {
      return { ok: false, error: 'unsupported_version' };
    }
    if (typeof payload.fp !== 'string' || !payload.fp.trim()) {
      return { ok: false, error: 'invalid_fingerprint' };
    }
    if (typeof payload.t !== 'number' || !isFinite(payload.t) || payload.t < 0) {
      return { ok: false, error: 'invalid_time' };
    }
    if (!Array.isArray(payload.regs) || payload.regs.length === 0) {
      return { ok: false, error: 'empty_regions' };
    }
    for (var i = 0; i < payload.regs.length; i++) {
      var r = payload.regs[i];
      if (!r || typeof r !== 'object' || typeof r.i !== 'string' || !r.i) {
        return { ok: false, error: 'invalid_regions' };
      }
      if (typeof r.n !== 'number' || !isFinite(r.n) || r.n < 0) {
        return { ok: false, error: 'invalid_regions' };
      }
      if (typeof r.b !== 'number' || !isFinite(r.b) || r.b < 0) {
        return { ok: false, error: 'invalid_regions' };
      }
    }
    if (typeof payload.own !== 'string') {
      return { ok: false, error: 'invalid_owned' };
    }
    if (typeof payload.tier !== 'number' || !isFinite(payload.tier) || payload.tier < 0) {
      return { ok: false, error: 'invalid_tier' };
    }
    if (typeof payload.diet !== 'string' || !payload.diet.trim()) {
      return { ok: false, error: 'invalid_diet' };
    }
    if (payload.clade !== undefined && (typeof payload.clade !== 'string' || !payload.clade.trim())) {
      return { ok: false, error: 'invalid_clade' };
    }
    if (payload.br !== undefined && !Array.isArray(payload.br)) {
      return { ok: false, error: 'invalid_branches' };
    }
    return { ok: true };
  }

  function exportSlot(slot, opts) {
    var s = normalizeSlot(slot);
    if (!s) return null;

    var raw = readSlot(s);
    if (!raw || typeof raw !== 'string') return null;

    var payload;
    try {
      payload = JSON.parse(raw);
    } catch (_) {
      return null;
    }

    var check = validatePayload(payload);
    if (!check.ok) return null;

    var wrapper = {
      format: SAVE_FORMAT,
      exportedAt: new Date().toISOString(),
      slot: s,
      checksum: computeChecksum(payload),
      payload: payload
    };

    return opts && opts.pretty
      ? JSON.stringify(wrapper, null, 2)
      : JSON.stringify(wrapper);
  }

  function importSlot(slot, jsonStr) {
    var s = normalizeSlot(slot);
    if (!s) return { ok: false, error: 'invalid_slot' };

    if (typeof jsonStr !== 'string' || !jsonStr.trim()) {
      return { ok: false, error: 'invalid_input' };
    }

    var wrapper;
    try {
      wrapper = JSON.parse(jsonStr);
    } catch (_) {
      return { ok: false, error: 'invalid_json' };
    }

    if (!wrapper || typeof wrapper !== 'object' || Array.isArray(wrapper)) {
      return { ok: false, error: 'invalid_format' };
    }
    if (wrapper.format !== SAVE_FORMAT) {
      return { ok: false, error: 'invalid_format' };
    }
    if (typeof wrapper.checksum !== 'string' || !wrapper.checksum.trim()) {
      return { ok: false, error: 'missing_checksum' };
    }
    if (!wrapper.payload || typeof wrapper.payload !== 'object' || Array.isArray(wrapper.payload)) {
      return { ok: false, error: 'invalid_payload' };
    }

    // Strict tamper check before validating or writing anything.
    var expected = computeChecksum(wrapper.payload);
    if (wrapper.checksum !== expected) {
      return { ok: false, error: 'checksum_mismatch' };
    }

    var check = validatePayload(wrapper.payload);
    if (!check.ok) {
      return { ok: false, error: check.error };
    }

    var payload = wrapper.payload;
    var clade = payload.clade || 'thero';

    // Delegate to MESO_API.importSaveJson when available so clade registry and
    // fingerprint validation match the running game engine before any write occurs.
    if (root && root.MESO_API && typeof root.MESO_API.importSaveJson === 'function') {
      var apiRes;
      try {
        apiRes = root.MESO_API.importSaveJson(s, payload);
      } catch (err) {
        return { ok: false, error: (err && err.message) ? String(err.message) : 'import_failed' };
      }
      if (!apiRes || !apiRes.ok) {
        return { ok: false, error: (apiRes && apiRes.error) || 'import_failed' };
      }
      return {
        ok: true,
        slot: s,
        clade: apiRes.clade || clade,
        ma: apiRes.ma,
        t: payload.t,
        regions: apiRes.regions != null ? apiRes.regions : payload.regs.length,
        checksum: expected
      };
    }

    // Standalone write path (used before game.js boots or in headless unit tests).
    var serialized = JSON.stringify(payload);
    if (!writeSlot(s, serialized) || readSlot(s) !== serialized) {
      return { ok: false, error: 'write_failed' };
    }

    emitBus('save:write', {
      slot: s,
      clade: clade,
      imported: true,
      t: payload.t,
      regions: payload.regs.length,
      size: serialized.length
    });

    return {
      ok: true,
      slot: s,
      clade: clade,
      t: payload.t,
      regions: payload.regs.length,
      checksum: expected
    };
  }

  // ── 1-Click Backup / Restore File Helpers ──

  function defaultBackupFilename(slot) {
    var d = new Date();
    var pad = function (n) { return n < 10 ? '0' + n : String(n); };
    var stamp = d.getFullYear() + pad(d.getMonth() + 1) + pad(d.getDate()) +
      '-' + pad(d.getHours()) + pad(d.getMinutes());
    return 'mesozoic-slot' + slot + '-' + stamp + '.json';
  }

  function downloadSlotFile(slot, filename) {
    var s = normalizeSlot(slot);
    if (!s) return { ok: false, error: 'invalid_slot' };

    var json = exportSlot(s, { pretty: true });
    if (!json) return { ok: false, error: 'empty_or_invalid_slot' };

    var outName = (typeof filename === 'string' && filename.trim())
      ? filename.trim()
      : defaultBackupFilename(s);

    // Native desktop save dialog bridge (optional, provided by Electron preload).
    try {
      if (root && root.MESO_DESKTOP && typeof root.MESO_DESKTOP.showSaveDialog === 'function') {
        var deskPromise = root.MESO_DESKTOP.showSaveDialog({
          defaultPath: outName,
          content: json,
          slot: s
        });
        return { ok: true, slot: s, filename: outName, bytes: json.length, desktop: true, promise: deskPromise };
      }
    } catch (_) {}

    if (typeof document === 'undefined' || !document.createElement ||
        typeof Blob === 'undefined' || typeof URL === 'undefined' ||
        typeof URL.createObjectURL !== 'function') {
      return { ok: false, error: 'no_dom', slot: s, filename: outName, data: json };
    }

    try {
      var blob = new Blob([json], { type: 'application/json;charset=utf-8' });
      var url = URL.createObjectURL(blob);
      var a = document.createElement('a');
      a.href = url;
      a.download = outName;
      a.style.display = 'none';
      if (document.body) document.body.appendChild(a);
      a.click();
      setTimeout(function () {
        try {
          if (a.parentNode) a.parentNode.removeChild(a);
          URL.revokeObjectURL(url);
        } catch (_) {}
      }, 250);
      return { ok: true, slot: s, filename: outName, bytes: json.length };
    } catch (err) {
      return { ok: false, error: (err && err.message) ? String(err.message) : 'download_failed' };
    }
  }

  function readFileAsText(file) {
    if (typeof file === 'string') return Promise.resolve(file);
    if (!file || typeof file !== 'object') {
      return Promise.reject(new Error('invalid_file'));
    }
    if (typeof file.text === 'function') {
      return file.text();
    }
    if (typeof FileReader !== 'undefined') {
      return new Promise(function (resolve, reject) {
        var reader = new FileReader();
        reader.onload = function () { resolve(typeof reader.result === 'string' ? reader.result : ''); };
        reader.onerror = function () { reject(new Error('file_read_failed')); };
        reader.readAsText(file, 'utf-8');
      });
    }
    return Promise.reject(new Error('unsupported_file_reader'));
  }

  function uploadSlotFile(slot, file) {
    var s = normalizeSlot(slot);
    if (!s) return Promise.resolve({ ok: false, error: 'invalid_slot' });

    if (file !== undefined && file !== null) {
      return readFileAsText(file).then(function (text) {
        return importSlot(s, text);
      }).catch(function (err) {
        return { ok: false, error: (err && err.message) ? String(err.message) : 'file_read_failed' };
      });
    }

    // Native desktop open dialog bridge if no File object was passed.
    try {
      if (root && root.MESO_DESKTOP && typeof root.MESO_DESKTOP.showOpenDialog === 'function') {
        return Promise.resolve(root.MESO_DESKTOP.showOpenDialog({ slot: s })).then(function (res) {
          if (!res || res.canceled || res.cancelled) return { ok: false, error: 'cancelled' };
          var text = typeof res === 'string' ? res : (res.content || res.data || '');
          if (!text) return { ok: false, error: 'empty_file' };
          return importSlot(s, text);
        }).catch(function (err) {
          return { ok: false, error: (err && err.message) ? String(err.message) : 'open_dialog_failed' };
        });
      }
    } catch (_) {}

    // Browser file picker fallback when called without a File argument.
    if (typeof document === 'undefined' || !document.createElement) {
      return Promise.resolve({ ok: false, error: 'no_dom' });
    }

    return new Promise(function (resolve) {
      var settled = false;
      var input = document.createElement('input');
      input.type = 'file';
      input.accept = '.json,application/json';
      input.style.display = 'none';

      function finish(result) {
        if (settled) return;
        settled = true;
        try {
          if (input.parentNode) input.parentNode.removeChild(input);
        } catch (_) {}
        resolve(result);
      }

      input.onchange = function () {
        var picked = input.files && input.files[0];
        if (!picked) {
          finish({ ok: false, error: 'cancelled' });
          return;
        }
        readFileAsText(picked).then(function (text) {
          finish(importSlot(s, text));
        }).catch(function (err) {
          finish({ ok: false, error: (err && err.message) ? String(err.message) : 'file_read_failed' });
        });
      };

      input.oncancel = function () {
        finish({ ok: false, error: 'cancelled' });
      };

      if (document.body) document.body.appendChild(input);
      input.click();
    });
  }

  // ── Self-Mounted Save Backup / Transfer Overlay (Headless Safe) ──

  var modalOpen = false;
  var backdropEl = null;
  var dockBtnEl = null;
  var keyHandler = null;
  var statusMsg = '';
  var statusKind = '';

  function hasRealDom() {
    return typeof document !== 'undefined' &&
      !!document &&
      !!document.body &&
      document.body.nodeType === 1 &&
      typeof document.createElement === 'function' &&
      typeof document.body.appendChild === 'function';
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
    dockBtnEl.textContent = tr('dock.storage', '存档');
    dockBtnEl.title = tr('save.modalTitle', '存档备份与导入导出');
    dockBtnEl.classList.toggle('is-active', modalOpen);
  }

  function mountDom() {
    if (!hasRealDom()) return;
    try {
      if (!backdropEl) {
        backdropEl = document.createElement('div');
        backdropEl.className = 'meso-mod-modal-backdrop meso-mod-save-backdrop';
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
        dockBtnEl.setAttribute('data-meso-mod', 'storage');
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
      updateDockBtn();
    } catch (_) {}
  }

  function describeSlot(slot) {
    var meta = null;
    try {
      if (root.MESO_API && typeof root.MESO_API.getSaveSlots === 'function') {
        var all = root.MESO_API.getSaveSlots();
        meta = all && all[slot - 1] ? all[slot - 1] : null;
      }
    } catch (_) {}
    if (!meta) {
      var raw = readSlot(slot);
      if (raw) {
        try {
          var p = JSON.parse(raw);
          var chk = validatePayload(p);
          if (chk.ok) {
            meta = { clade: p.clade || 'thero', ma: null, t: p.t, n: p.regs.length };
          } else {
            meta = { bad: true };
          }
        } catch (_) {
          meta = { bad: true };
        }
      }
    }
    return meta;
  }

  function canSaveInGame() {
    try {
      if (root.MESO_API && typeof root.MESO_API.getState === 'function') {
        var st = root.MESO_API.getState();
        return !!(st && st.phase === 'play' && Array.isArray(st.regions) && st.regions.length > 0);
      }
    } catch (_) {}
    return false;
  }

  function openModal() {
    modalOpen = true;
    statusMsg = '';
    statusKind = '';
    try {
      if (root.MESO_API && typeof root.MESO_API.holdFor === 'function') {
        root.MESO_API.holdFor('storage');
      }
    } catch (_) {}
    if (hasRealDom()) {
      mountDom();
      renderModal();
    }
    return true;
  }

  function closeModal() {
    if (!modalOpen) return false;
    modalOpen = false;
    try {
      if (root.MESO_API && typeof root.MESO_API.releaseFrom === 'function') {
        root.MESO_API.releaseFrom('storage');
      }
    } catch (_) {}
    if (hasRealDom() && backdropEl) {
      backdropEl.classList.remove('is-open');
      backdropEl.setAttribute('aria-hidden', 'true');
    }
    updateDockBtn();
    return true;
  }

  function renderModal() {
    updateDockBtn();
    if (!hasRealDom() || !backdropEl) return;
    backdropEl.classList.toggle('is-open', modalOpen);
    backdropEl.setAttribute('aria-hidden', modalOpen ? 'false' : 'true');
    if (!modalOpen) return;

    var inPlay = canSaveInGame();
    var rows = [];
    for (var s = 1; s <= SAVE_SLOTS; s++) {
      var meta = describeSlot(s);
      var hasValid = !!(meta && !meta.bad);
      var summary = !meta
        ? tr('save.empty', '空')
        : meta.bad
          ? tr('save.versionMismatch', '版本不符')
          : (meta.ma != null ? (meta.ma.toFixed(1) + ' Ma，') : '') + meta.n + ' ' + (tr('save.slotFilled', '{regions}').indexOf('Regions') >= 0 ? 'Regions' : '区') + ' (' + tr('clades.' + (meta.clade || 'thero') + '.name', meta.clade || 'thero') + ')';

      rows.push(
        '<div class="meso-mod-card' + (hasValid ? ' is-unlocked' : '') + '">' +
          '<div class="meso-mod-card-top">' +
            '<b class="meso-mod-card-t">' + escapeHtml(tr('save.slotLabel', '存档 {slot}', { slot: s })) + '</b>' +
            '<span class="meso-mod-card-st">' + escapeHtml(summary) + '</span>' +
          '</div>' +
          '<div class="meso-mod-save-acts">' +
            (inPlay ? '<button type="button" class="meso-mod-btn meso-mod-btn-primary" data-save-write="' + s + '">' + escapeHtml(tr('save.saveCurrent', '存入当前局')) + '</button>' : '') +
            '<button type="button" class="meso-mod-btn" data-save-export="' + s + '"' + (hasValid ? '' : ' disabled') + '>' + escapeHtml(tr('save.export', '导出存档')) + '</button>' +
            '<button type="button" class="meso-mod-btn meso-mod-btn-ghost" data-save-import="' + s + '">' + escapeHtml(tr('save.import', '导入存档')) + '</button>' +
          '</div>' +
        '</div>'
      );
    }

    var statusHtml = statusMsg
      ? '<div class="meso-mod-save-status' + (statusKind === 'bad' ? ' is-bad' : ' is-ok') + '">' + escapeHtml(statusMsg) + '</div>'
      : '';

    backdropEl.innerHTML =
      '<div class="meso-mod-sheet meso-mod-diff">' +
        '<div class="meso-mod-hd">' +
          '<div>' +
            '<div class="meso-mod-kicker">SAVE BACKUP</div>' +
            '<h2 class="meso-mod-title">' + escapeHtml(tr('save.modalTitle', '存档备份与导入导出')) + '</h2>' +
          '</div>' +
          '<button type="button" class="meso-mod-close" data-save-close="1" title="' + escapeHtml(tr('save.close', '关闭')) + '">×</button>' +
        '</div>' +
        '<div class="meso-mod-body">' +
          statusHtml +
          '<div class="meso-mod-list">' + rows.join('') + '</div>' +
        '</div>' +
        '<div class="meso-mod-foot">' +
          '<span class="meso-mod-foot-note">' + escapeHtml(tr('save.footNote', '导出带校验和的 JSON 备份文件，支持跨设备恢复')) + '</span>' +
          '<button type="button" class="meso-mod-btn meso-mod-btn-ghost" data-save-close="1">' + escapeHtml(tr('save.close', '关闭')) + '</button>' +
        '</div>' +
      '</div>';

    var closeBtns = backdropEl.querySelectorAll('[data-save-close]');
    for (var c = 0; c < closeBtns.length; c++) {
      closeBtns[c].onclick = function () { closeModal(); };
    }
    var writeBtns = backdropEl.querySelectorAll('[data-save-write]');
    for (var w = 0; w < writeBtns.length; w++) {
      writeBtns[w].onclick = function () {
        var slot = parseInt(this.getAttribute('data-save-write'), 10);
        var ok = false;
        try {
          if (root.MESO_API && typeof root.MESO_API.writeSlot === 'function') {
            ok = !!root.MESO_API.writeSlot(slot, true);
          }
        } catch (_) {}
        statusKind = ok ? 'ok' : 'bad';
        statusMsg = ok ? tr('save.slotLabel', '存档 {slot}', { slot: slot }) + ' ✓' : tr('save.saveFailed', '存档失败');
        renderModal();
      };
    }
    var expBtns = backdropEl.querySelectorAll('[data-save-export]');
    for (var e = 0; e < expBtns.length; e++) {
      expBtns[e].onclick = function () {
        var slot = parseInt(this.getAttribute('data-save-export'), 10);
        var res = downloadSlotFile(slot);
        statusKind = res && res.ok ? 'ok' : 'bad';
        statusMsg = res && res.ok ? tr('save.exportSuccess', '存档导出成功') : tr('save.noValidSave', '没有可用的存档');
        renderModal();
      };
    }
    var impBtns = backdropEl.querySelectorAll('[data-save-import]');
    for (var im = 0; im < impBtns.length; im++) {
      impBtns[im].onclick = function () {
        var slot = parseInt(this.getAttribute('data-save-import'), 10);
        uploadSlotFile(slot).then(function (res) {
          if (res && res.error === 'cancelled') return;
          statusKind = res && res.ok ? 'ok' : 'bad';
          statusMsg = res && res.ok
            ? tr('save.importSuccess', '存档导入成功')
            : tr('save.importFailed', '存档导入失败') + (res && res.error ? ' (' + res.error + ')' : '');
          renderModal();
        });
      };
    }
  }

  // ── MESO_API Storage Adapter Registration ──

  var storageAdapter = {
    readSlot: readSlot,
    writeSlot: writeSlot,
    removeSlot: removeSlot,
    getItem: getItem,
    setItem: setItem,
    removeItem: removeItem
  };

  function attachApi() {
    if (!root || !root.MESO_API || typeof root.MESO_API.registerStorageAdapter !== 'function') {
      return false;
    }
    if (attachedApi === root.MESO_API) return true;
    attachedApi = root.MESO_API;
    try {
      root.MESO_API.registerStorageAdapter(storageAdapter);
      return true;
    } catch (_) {
      return false;
    }
  }

  var api = {
    FORMAT: SAVE_FORMAT,
    SLOTS: SAVE_SLOTS,
    getItem: getItem,
    setItem: setItem,
    removeItem: removeItem,
    getJson: getJson,
    setJson: setJson,
    slotKey: slotKey,
    readSlot: readSlot,
    writeSlot: writeSlot,
    removeSlot: removeSlot,
    exportSlot: exportSlot,
    importSlot: importSlot,
    downloadSlotFile: downloadSlotFile,
    uploadSlotFile: uploadSlotFile,
    computeChecksum: computeChecksum,
    validatePayload: validatePayload,
    getBackend: getBackend,
    isReady: function () { return ready; },
    hydrate: hydrate,
    attachApi: attachApi,
    openModal: openModal,
    closeModal: closeModal,
    isModalOpen: function () { return modalOpen; }
  };

  hydrate();
  root.MESO_STORAGE = api;

  if (root.MESO_MODULES && typeof root.MESO_MODULES.register === 'function') {
    root.MESO_MODULES.register('storage', api);
  }

  if (!attachApi() && root.MESO_BUS && typeof root.MESO_BUS.on === 'function') {
    root.MESO_BUS.on('game:init', function () { attachApi(); });
  }

  if (root.MESO_BUS && typeof root.MESO_BUS.on === 'function') {
    root.MESO_BUS.on('i18n:change', function () {
      updateDockBtn();
      if (modalOpen) renderModal();
    });
    root.MESO_BUS.on('save:write', function () {
      if (modalOpen) renderModal();
    });
    root.MESO_BUS.on('save:load', function () {
      if (modalOpen) renderModal();
    });
  }

  if (hasRealDom()) {
    mountDom();
  } else if (typeof document !== 'undefined' && document && typeof document.addEventListener === 'function') {
    try {
      document.addEventListener('DOMContentLoaded', mountDom, { once: true });
    } catch (_) {}
  }
})(typeof window !== 'undefined' ? window : globalThis);
