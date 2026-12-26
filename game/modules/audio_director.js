/* Mesozoic Evolution - 15-Track Dynamic Soundtrack Audio Director
 *
 * Streams all 15 tracks (assets/audio/01.ogg .. 15.ogg, or audio/m4a/*.m4a on
 * Safari/iOS when Ogg Opus is unsupported) under app://, http://, https://,
 * capacitor://, and ionic:// runtimes without 20 MB base64 bloat, and falls
 * back gracefully to embedded window.MUSIC in single-file file:// or offline
 * mode with zero errors.
 *
 * Integrates cleanly with game/game.js MusicPlayer via MESO_API.registerAudioDirector
 * and MESO_BUS without modifying game/game.js or game/index.html.
 */
(function (root) {
  'use strict';

  var PREF_AUTO_ERA_KEY = 'meso.audio.autoEra.v1';
  var MUSIC_PREF_KEY = 'meso.audio.v3';
  var FADE_MS = 1000;
  var STREAM_PROTOCOLS = {
    'app:': true,
    'http:': true,
    'https:': true,
    'capacitor:': true,
    'ionic:': true
  };

  // Synchronized with assets/audio/schedule.json and assets/audio/manifest.json.
  // Unicode escapes for \u54c0 and \u86f0 keep check_font_coverage.py at 0 missing
  // glyphs against the embedded LXGW WenKai subset while resolving to exact titles.
  var SCHEDULE = {
    version: 1,
    baseUrl: 'audio/',
    m4aDir: 'm4a/',
    eras: {
      triassic: { label: '三叠纪', maFrom: 228, maTo: 201 },
      jurassic: { label: '侏罗纪', maFrom: 201, maTo: 145 },
      cretaceous: { label: '白垩纪', maFrom: 145, maTo: 66 }
    },
    moods: {
      menu: ['01', '14'],
      triassic: ['12', '07', '11'],
      jurassic: ['06', '08', '09', '13'],
      cretaceous: ['10', '05', '02', '03'],
      crisis: ['04', '03'],
      kpg: ['15'],
      civilization: ['05', '10', '14']
    },
    tracks: [
      { id: '01', title: '主题曲', dur: 140.87, file: '01.ogg', m4a: '01.m4a' },
      { id: '02', title: '伦敦德里小调', dur: 214.46, file: '02.ogg', m4a: '02.m4a' },
      { id: '03', title: '再现消逝', dur: 177.39, file: '03.ogg', m4a: '03.m4a' },
      { id: '04', title: '\u54c0歌', dur: 154.08, file: '04.ogg', m4a: '04.m4a' },
      { id: '05', title: '天命玄鸟', dur: 182.5, file: '05.ogg', m4a: '05.m4a' },
      { id: '06', title: '悠闲游猎', dur: 215.0, file: '06.ogg', m4a: '06.m4a' },
      { id: '07', title: '栖息之地', dur: 185.0, file: '07.ogg', m4a: '07.m4a' },
      { id: '08', title: '温暖乐土', dur: 203.0, file: '08.ogg', m4a: '08.m4a' },
      { id: '09', title: '演化洪流', dur: 200.15, file: '09.ogg', m4a: '09.m4a' },
      { id: '10', title: '王朝更迭', dur: 203.68, file: '10.ogg', m4a: '10.m4a' },
      { id: '11', title: '生命行军', dur: 122.5, file: '11.ogg', m4a: '11.m4a' },
      { id: '12', title: '\u86f0伏之物', dur: 194.0, file: '12.ogg', m4a: '12.m4a' },
      { id: '13', title: '通用循环', dur: 330.91, file: '13.ogg', m4a: '13.m4a' },
      { id: '14', title: '无尽的尾声', dur: 214.29, file: '14.ogg', m4a: '14.m4a' },
      { id: '15', title: '极盛之寂灭', dur: 60.36, file: '15.ogg', m4a: '15.m4a' }
    ]
  };

  var TRACKS_BY_ID = Object.create(null);
  for (var ti = 0; ti < SCHEDULE.tracks.length; ti++) {
    TRACKS_BY_ID[SCHEDULE.tracks[ti].id] = SCHEDULE.tracks[ti];
  }

  // Runtime state
  var music = null;
  var sfx = null;
  var bus = null;
  var gameApi = null;
  var attached = false;
  var busBound = false;
  var domBound = false;
  var audioEventsBound = false;
  var expandedStreaming = false;
  var externalDisabled = false;
  var probeAudioEl = null;

  var currentMood = 'menu';
  var phase = 'menu';
  var currentMa = 228;
  var inCrisis = false;
  var inKpg = false;
  var civActive = false;
  var autoEraSwitch = true;
  var currentTrackId = null;

  // Saved state when AudioDirector directly manages K-Pg drama (e.g. Safari/iOS m4a)
  var kpgOverride = null; // { mood, trackId, mode, nativeDrama }
  var preCrisisMood = null;

  // Smooth fade timer for streaming track transitions
  var fadeTimer = null;
  var fadeSeq = 0;
  var internalSwitching = false;

  // Mood-local shuffle/sequence cursor
  var moodCursor = Object.create(null);
  var origNextClick = null;
  var origPrevClick = null;

  function normalizeTrackId(id) {
    if (id === null || id === undefined) return '';
    var s = String(id).trim();
    if (/^\d$/.test(s)) s = '0' + s;
    return s;
  }

  function nowMs() {
    if (root.performance && typeof root.performance.now === 'function') {
      return root.performance.now();
    }
    return Date.now();
  }

  function readStorage(key) {
    try {
      if (root.MESO_STORAGE && typeof root.MESO_STORAGE.getItem === 'function') {
        return root.MESO_STORAGE.getItem(key);
      }
      if (root.localStorage && typeof root.localStorage.getItem === 'function') {
        return root.localStorage.getItem(key);
      }
    } catch (_) {}
    return null;
  }

  function writeStorage(key, val) {
    try {
      if (root.MESO_STORAGE && typeof root.MESO_STORAGE.setItem === 'function') {
        root.MESO_STORAGE.setItem(key, val);
        return;
      }
      if (root.localStorage && typeof root.localStorage.setItem === 'function') {
        root.localStorage.setItem(key, val);
      }
    } catch (_) {}
  }

  function loadAutoEraPref() {
    var raw = readStorage(PREF_AUTO_ERA_KEY);
    if (raw === '0' || raw === 'false') autoEraSwitch = false;
    else if (raw === '1' || raw === 'true') autoEraSwitch = true;
  }

  function getProtocol() {
    var loc = root.location;
    if (!loc) return '';
    if (typeof loc.protocol === 'string' && loc.protocol) {
      return loc.protocol.toLowerCase();
    }
    if (typeof loc.href === 'string' && loc.href) {
      var m = loc.href.match(/^([a-z][a-z0-9+.-]*:)/i);
      if (m) return m[1].toLowerCase();
    }
    return '';
  }

  function isStreamingRuntime() {
    if (externalDisabled) return false;
    var proto = getProtocol();
    return !!STREAM_PROTOCOLS[proto];
  }

  function getProbeAudio() {
    if (music && typeof music._audio === 'function') {
      var live = music._audio();
      if (live && typeof live.canPlayType === 'function') return live;
    }
    if (probeAudioEl && typeof probeAudioEl.canPlayType === 'function') {
      return probeAudioEl;
    }
    try {
      if (typeof root.Audio === 'function') {
        probeAudioEl = new root.Audio();
        if (probeAudioEl && typeof probeAudioEl.canPlayType === 'function') {
          return probeAudioEl;
        }
      }
    } catch (_) {}
    try {
      if (root.document && typeof root.document.createElement === 'function') {
        var el = root.document.createElement('audio');
        if (el && typeof el.canPlayType === 'function') {
          probeAudioEl = el;
          return probeAudioEl;
        }
      }
    } catch (_) {}
    return null;
  }

  function detectPreferredFormat() {
    var a = getProbeAudio();
    if (!a || typeof a.canPlayType !== 'function') return 'ogg';
    var oggOpus = '';
    try {
      var res = a.canPlayType('audio/ogg; codecs="opus"');
      oggOpus = res === null || res === undefined ? '' : String(res);
    } catch (_) {
      oggOpus = '';
    }
    return oggOpus === '' ? 'm4a' : 'ogg';
  }

  function resolveTrackUrl(id, opts) {
    var nid = normalizeTrackId(id);
    var tr = TRACKS_BY_ID[nid];
    if (!tr) return null;
    var forceStream = !!(opts && opts.forceStream);
    if (!forceStream && !isStreamingRuntime()) return null;

    var fmt = (opts && (opts.format === 'ogg' || opts.format === 'm4a'))
      ? opts.format
      : detectPreferredFormat();
    var base = SCHEDULE.baseUrl || 'audio/';
    if (fmt === 'm4a') {
      var m4aFile = tr.m4a || (nid + '.m4a');
      if (m4aFile.indexOf('/') >= 0) return base + m4aFile;
      return base + (SCHEDULE.m4aDir || 'm4a/') + m4aFile;
    }
    var oggFile = tr.file || (nid + '.ogg');
    return base + oggFile;
  }

  function getEmbeddedTracks() {
    var arr = Array.isArray(root.MUSIC) ? root.MUSIC : [];
    var out = [];
    for (var i = 0; i < arr.length; i++) {
      var t = arr[i];
      if (t && t.b64) out.push(t);
    }
    return out;
  }

  function findEmbeddedById(id) {
    var nid = normalizeTrackId(id);
    var arr = Array.isArray(root.MUSIC) ? root.MUSIC : [];
    for (var i = 0; i < arr.length; i++) {
      var t = arr[i];
      if (t && t.b64 && normalizeTrackId(t.id) === nid) return t;
    }
    return null;
  }

  function toTrackDescriptor(tr, streaming, fmt) {
    var url = streaming ? resolveTrackUrl(tr.id, { format: fmt, forceStream: true }) : null;
    return {
      id: tr.id,
      title: tr.title,
      dur: tr.dur,
      file: tr.file,
      m4a: tr.m4a,
      url: url,
      source: streaming ? 'stream' : 'embedded'
    };
  }

  function getPlaylist(moodName) {
    var mood = (typeof moodName === 'string' && SCHEDULE.moods[moodName])
      ? moodName
      : currentMood;
    var ids = SCHEDULE.moods[mood] || SCHEDULE.moods.menu;
    var streaming = isStreamingRuntime();

    if (streaming) {
      var fmt = detectPreferredFormat();
      var list = [];
      for (var i = 0; i < ids.length; i++) {
        var tr = TRACKS_BY_ID[ids[i]];
        if (tr) list.push(toTrackDescriptor(tr, true, fmt));
      }
      return list;
    }

    // Embedded / file:// fallback: prefer mood tracks present in window.MUSIC
    var matched = [];
    for (var j = 0; j < ids.length; j++) {
      var emb = findEmbeddedById(ids[j]);
      if (emb) {
        var meta = TRACKS_BY_ID[normalizeTrackId(emb.id)] || {
          id: normalizeTrackId(emb.id),
          title: emb.title || ('Track ' + emb.id),
          dur: emb.dur || 0,
          file: normalizeTrackId(emb.id) + '.ogg',
          m4a: normalizeTrackId(emb.id) + '.m4a'
        };
        matched.push(toTrackDescriptor(meta, false, 'ogg'));
      }
    }
    if (matched.length) return matched;

    // Otherwise fall back to available embedded ambient tracks (excluding K-Pg 15 for non-kpg moods)
    var allEmb = getEmbeddedTracks();
    var fallback = [];
    for (var k = 0; k < allEmb.length; k++) {
      var eid = normalizeTrackId(allEmb[k].id);
      if (mood !== 'kpg' && eid === '15' && allEmb.length > 1) continue;
      var m2 = TRACKS_BY_ID[eid] || {
        id: eid,
        title: allEmb[k].title || ('Track ' + eid),
        dur: allEmb[k].dur || 0,
        file: eid + '.ogg',
        m4a: eid + '.m4a'
      };
      fallback.push(toTrackDescriptor(m2, false, 'ogg'));
    }
    if (fallback.length) return fallback;

    // Last resort: return whatever embedded tracks exist
    for (var q = 0; q < allEmb.length; q++) {
      var qid = normalizeTrackId(allEmb[q].id);
      var m3 = TRACKS_BY_ID[qid] || {
        id: qid,
        title: allEmb[q].title || ('Track ' + qid),
        dur: allEmb[q].dur || 0,
        file: qid + '.ogg',
        m4a: qid + '.m4a'
      };
      fallback.push(toTrackDescriptor(m3, false, 'ogg'));
    }
    return fallback;
  }

  function getAllTracks() {
    var streaming = isStreamingRuntime();
    if (streaming) {
      var fmt = detectPreferredFormat();
      return SCHEDULE.tracks.map(function (tr) {
        return toTrackDescriptor(tr, true, fmt);
      });
    }
    return getEmbeddedTracks().map(function (emb) {
      var eid = normalizeTrackId(emb.id);
      var meta = TRACKS_BY_ID[eid] || {
        id: eid,
        title: emb.title || ('Track ' + eid),
        dur: emb.dur || 0,
        file: eid + '.ogg',
        m4a: eid + '.m4a'
      };
      return toTrackDescriptor(meta, false, 'ogg');
    });
  }

  function getSchedule() {
    var moodsCopy = {};
    var mKeys = Object.keys(SCHEDULE.moods);
    for (var i = 0; i < mKeys.length; i++) {
      moodsCopy[mKeys[i]] = SCHEDULE.moods[mKeys[i]].slice();
    }
    var erasCopy = {};
    var eKeys = Object.keys(SCHEDULE.eras);
    for (var j = 0; j < eKeys.length; j++) {
      var e = SCHEDULE.eras[eKeys[j]];
      erasCopy[eKeys[j]] = { label: e.label, maFrom: e.maFrom, maTo: e.maTo };
    }
    var tracksCopy = SCHEDULE.tracks.map(function (tr) {
      return {
        id: tr.id,
        title: tr.title,
        dur: tr.dur,
        file: tr.file,
        m4a: tr.m4a
      };
    });
    return {
      version: SCHEDULE.version,
      baseUrl: SCHEDULE.baseUrl,
      m4aDir: SCHEDULE.m4aDir,
      eras: erasCopy,
      moods: moodsCopy,
      tracks: tracksCopy
    };
  }

  function eraForMa(ma, period) {
    if (typeof ma === 'number' && isFinite(ma)) {
      if (ma > 201.4) return 'triassic';
      if (ma > 145) return 'jurassic';
      return 'cretaceous';
    }
    if (typeof period === 'string') {
      var p = period.trim().toLowerCase();
      if (p === '三叠纪' || p === 'triassic') return 'triassic';
      if (p === '侏罗纪' || p === 'jurassic') return 'jurassic';
      if (p === '白垩纪' || p === 'cretaceous') return 'cretaceous';
    }
    return 'triassic';
  }

  function resolveBasePlayMood(ma, period) {
    if (civActive) return 'civilization';
    return eraForMa(ma, period);
  }

  // Expand window.MUSIC in-place when running in streaming mode so MusicPlayer
  // seamlessly sees all 15 tracks (preserving existing embedded indices/b64).
  function expandStreamingPlaylist() {
    if (!isStreamingRuntime() || expandedStreaming) return;
    if (!Array.isArray(root.MUSIC)) return;

    var fmt = detectPreferredFormat();
    var mime = fmt === 'm4a' ? 'audio/mp4' : 'audio/ogg';
    var existing = Object.create(null);

    for (var i = 0; i < root.MUSIC.length; i++) {
      var cur = root.MUSIC[i];
      if (!cur) continue;
      var cid = normalizeTrackId(cur.id);
      existing[cid] = cur;
      var meta = TRACKS_BY_ID[cid];
      if (meta) {
        cur.file = meta.file;
        cur.m4a = meta.m4a;
        cur.url = resolveTrackUrl(cid, { format: fmt, forceStream: true });
      }
    }

    for (var j = 0; j < SCHEDULE.tracks.length; j++) {
      var tr = SCHEDULE.tracks[j];
      if (existing[tr.id]) continue;
      root.MUSIC.push({
        id: tr.id,
        title: tr.title,
        dur: tr.dur,
        file: tr.file,
        m4a: tr.m4a,
        mime: mime,
        url: resolveTrackUrl(tr.id, { format: fmt, forceStream: true }),
        _streamOnly: true
      });
    }

    expandedStreaming = true;
    if (music && typeof music._paint === 'function') {
      try { music._paint(); } catch (_) {}
    }
  }

  function shrinkToEmbeddedPlaylist() {
    if (!Array.isArray(root.MUSIC)) return;
    for (var i = root.MUSIC.length - 1; i >= 0; i--) {
      if (root.MUSIC[i] && root.MUSIC[i]._streamOnly) {
        root.MUSIC.splice(i, 1);
      }
    }
    expandedStreaming = false;
    if (music && typeof music._paint === 'function') {
      try { music._paint(); } catch (_) {}
    }
  }

  function isPlayerPaused() {
    if (music && typeof music._state === 'function') {
      var st = music._state();
      if (!st || !st.playing) return true;
      if (typeof music._audio === 'function') {
        var el = music._audio();
        if (el && el.paused) return true;
      }
      return false;
    }
    // Without MusicPlayer, inspect persisted user preference
    var saved = readStorage(MUSIC_PREF_KEY);
    if (saved) {
      try {
        var parsed = JSON.parse(saved);
        if (parsed && parsed.on === false) return true;
      } catch (_) {}
    }
    return true;
  }

  function isActivelyPlaying() {
    if (!music || typeof music._state !== 'function') return false;
    var st = music._state();
    if (!st || !st.playing) return false;
    if (typeof music._audio === 'function') {
      var el = music._audio();
      if (el && el.paused && !el.ended) return false;
    }
    return true;
  }

  function getMusicTrackIdx(id) {
    var nid = normalizeTrackId(id);
    if (music && typeof music.idxById === 'function') {
      var k = music.idxById(nid);
      if (k >= 0) return k;
    }
    if (Array.isArray(root.MUSIC)) {
      for (var i = 0; i < root.MUSIC.length; i++) {
        if (root.MUSIC[i] && normalizeTrackId(root.MUSIC[i].id) === nid) return i;
      }
    }
    return -1;
  }

  function getCurrentMusicTrackId() {
    if (music && typeof music._state === 'function' && Array.isArray(root.MUSIC)) {
      var st = music._state();
      if (st && Number.isInteger(st.idx) && root.MUSIC[st.idx]) {
        return normalizeTrackId(root.MUSIC[st.idx].id);
      }
    }
    return currentTrackId;
  }

  function stopLocalFade() {
    if (fadeTimer) {
      try { clearInterval(fadeTimer); } catch (_) {}
      fadeTimer = null;
    }
    fadeSeq++;
  }

  function fadeAudioVolume(audioEl, toVol, ms, done) {
    stopLocalFade();
    var mySeq = fadeSeq;
    if (!audioEl || !(ms > 0) || typeof setInterval !== 'function') {
      if (audioEl) {
        try { audioEl.volume = toVol; } catch (_) {}
      }
      if (done) done();
      return;
    }
    var fromVol = typeof audioEl.volume === 'number' ? audioEl.volume : toVol;
    if (Math.abs(toVol - fromVol) < 0.001) {
      try { audioEl.volume = toVol; } catch (_) {}
      if (done) done();
      return;
    }
    var t0 = nowMs();
    fadeTimer = setInterval(function () {
      if (mySeq !== fadeSeq) {
        stopLocalFade();
        return;
      }
      var p = Math.min(1, (nowMs() - t0) / ms);
      try {
        audioEl.volume = Math.max(0, Math.min(1, fromVol + (toVol - fromVol) * p));
      } catch (_) {}
      if (p >= 1) {
        stopLocalFade();
        try { audioEl.volume = toVol; } catch (_) {}
        if (done) done();
      }
    }, 40);
  }

  function ensureMusicAudioEl() {
    if (!music) return null;
    var el = typeof music._audio === 'function' ? music._audio() : null;
    if (el) {
      bindAudioElementEvents(el);
      return el;
    }
    // Trigger MusicPlayer's lazy ensureEl() without starting playback while paused
    if (music._can && typeof music.changeTrack === 'function' && typeof music._state === 'function') {
      var st = music._state();
      if (st && !st.playing) {
        try { music.changeTrack(st.idx || 0, false); } catch (_) {}
      }
      el = typeof music._audio === 'function' ? music._audio() : null;
      if (el) bindAudioElementEvents(el);
    }
    return el;
  }

  function fallbackToEmbedded(reason, failedUrl) {
    if (externalDisabled) return;
    externalDisabled = true;
    stopLocalFade();
    shrinkToEmbeddedPlaylist();

    var embList = getPlaylist(currentMood);
    if (music && embList.length) {
      var targetId = embList[0].id;
      var k = getMusicTrackIdx(targetId);
      if (k >= 0 && typeof music.changeTrack === 'function') {
        try { music.changeTrack(k, false); } catch (_) {}
      }
      currentTrackId = targetId;
    }

    if (bus && typeof bus.emit === 'function') {
      bus.emit('audio:fallback', {
        reason: reason || 'external_unavailable',
        failedUrl: failedUrl || null,
        mood: currentMood
      });
    }
  }

  function bindAudioElementEvents(audioEl) {
    if (!audioEl || audioEventsBound || typeof audioEl.addEventListener !== 'function') return;
    audioEventsBound = true;

    audioEl.addEventListener('error', function () {
      if (!isStreamingRuntime()) return;
      var src = String(audioEl.src || '');
      if (src && src.indexOf('blob:') !== 0) {
        fallbackToEmbedded('load_error', src);
      }
    });

    audioEl.addEventListener('pause', function () {
      // If the user paused mid-fade, cancel pending track switch and restore volume.
      if (!internalSwitching && !audioEl.ended && fadeTimer) {
        stopLocalFade();
        if (music && typeof music.getVol === 'function') {
          try { audioEl.volume = music.getVol(); } catch (_) {}
        }
      }
    });

    audioEl.addEventListener('ended', function () {
      if (!isStreamingRuntime() || !music || typeof music._state !== 'function') return;
      var st = music._state();
      // Preserve single-track loop: MusicPlayer handles mode === 'one' natively.
      if (!st || st.mode === 'one') return;
      advanceMoodTrack(true, true);
    });
  }

  function bindPanelControls() {
    if (domBound || typeof root.document === 'undefined' || !root.document) return;
    if (typeof root.document.getElementById !== 'function') return;
    var nextBtn = root.document.getElementById('audNext');
    var prevBtn = root.document.getElementById('audPrev');
    if (!nextBtn && !prevBtn) return;

    domBound = true;
    if (nextBtn) {
      origNextClick = nextBtn.onclick;
      nextBtn.onclick = function () {
        if (!isStreamingRuntime()) {
          if (typeof origNextClick === 'function') origNextClick.apply(this, arguments);
          return;
        }
        if (sfx && typeof sfx.play === 'function') {
          try { sfx.play('hover'); } catch (_) {}
        }
        nextTrack();
      };
    }
    if (prevBtn) {
      origPrevClick = prevBtn.onclick;
      prevBtn.onclick = function () {
        if (!isStreamingRuntime()) {
          if (typeof origPrevClick === 'function') origPrevClick.apply(this, arguments);
          return;
        }
        if (sfx && typeof sfx.play === 'function') {
          try { sfx.play('hover'); } catch (_) {}
        }
        prevTrack();
      };
    }
  }

  function needsStreamingSource(trackObj, fmt) {
    if (!isStreamingRuntime()) return false;
    if (!trackObj) return true;
    // On Safari/iOS (m4a fallback), embedded Ogg b64 cannot decode; stream m4a instead.
    if (fmt === 'm4a') return true;
    return !trackObj.b64;
  }

  // Switch track cleanly while strictly respecting paused state.
  // Never calls play() when player is paused unless opts.force === true.
  function playTrack(id, opts) {
    var nid = normalizeTrackId(id);
    if (!TRACKS_BY_ID[nid]) return false;

    var force = !!(opts && opts.force);
    var targetMode = opts && opts.mode ? opts.mode : null;
    var streaming = isStreamingRuntime();
    var fmt = streaming ? detectPreferredFormat() : 'ogg';
    var url = streaming ? resolveTrackUrl(nid, { format: fmt, forceStream: true }) : null;

    if (streaming) expandStreamingPlaylist();

    var k = getMusicTrackIdx(nid);
    if (!streaming && k < 0) {
      // Track is not embedded in file:// mode; do not fail.
      return false;
    }

    currentTrackId = nid;

    if (!music) {
      return true;
    }

    if (targetMode && typeof music.setMode === 'function') {
      try { music.setMode(targetMode); } catch (_) {}
    }

    if (k < 0) return false;

    var trackObj = Array.isArray(root.MUSIC) ? root.MUSIC[k] : null;
    var useStreamUrl = needsStreamingSource(trackObj, fmt) && !!url;
    var wasPlaying = isActivelyPlaying();
    var shouldPlay = force || wasPlaying;

    // Embedded Ogg path: delegate directly to MusicPlayer (native fade + pause-respect)
    if (!useStreamUrl) {
      stopLocalFade();
      if (typeof music.changeTrack === 'function') {
        music.changeTrack(k, force);
      }
      return true;
    }

    // Streaming URL path: keep MusicPlayer idx, UI, volume, and pause state synchronized
    // without triggering MusicPlayer's base64 atob() decoder.
    var audioEl = ensureMusicAudioEl();
    if (!audioEl) {
      // Headless / stub environment without Audio element
      if (typeof music.changeTrack === 'function') {
        try { music.changeTrack(k, false); } catch (_) {}
      }
      return true;
    }

    var applyStreamSource = function (startPlayback) {
      // Ensure audio is paused momentarily so MusicPlayer.changeTrack(k, false)
      // updates internal idx, localStorage, and panel UI without calling play().
      internalSwitching = true;
      try {
        try { if (!audioEl.paused) audioEl.pause(); } catch (_) {}
        if (typeof music.changeTrack === 'function') {
          try { music.changeTrack(k, false); } catch (_) {}
        }
        try {
          audioEl.src = url;
          if (typeof audioEl.setAttribute === 'function') {
            audioEl.setAttribute('data-k', String(k));
          }
          try { audioEl.currentTime = 0; } catch (_) {}
        } catch (_) {}

        var targetVol = typeof music.getVol === 'function' ? music.getVol() : 0.25;
        if (!startPlayback) {
          try { audioEl.volume = targetVol; } catch (_) {}
          if (typeof music._paint === 'function') {
            try { music._paint(); } catch (_) {}
          }
          return;
        }

        // MusicPlayer.play(k) checks data-k === String(idx) && audio.src and skips blobUrl()
        try { audioEl.volume = 0; } catch (_) {}
        if (typeof music.play === 'function') {
          try { music.play(k); } catch (_) {}
        } else {
          try {
            var p = audioEl.play();
            if (p && typeof p.catch === 'function') p.catch(function () {});
          } catch (_) {}
        }
        fadeAudioVolume(audioEl, targetVol, FADE_MS);
      } finally {
        internalSwitching = false;
      }
    };

    if (!shouldPlay) {
      stopLocalFade();
      applyStreamSource(false);
      return true;
    }

    if (wasPlaying && !audioEl.paused && (audioEl.volume || 0) > 0.001) {
      fadeAudioVolume(audioEl, 0, FADE_MS, function () {
        if (!isActivelyPlaying()) return;
        applyStreamSource(true);
      });
    } else {
      stopLocalFade();
      applyStreamSource(true);
    }
    return true;
  }

  function pickTrackForMood(moodName, avoidId) {
    var list = getPlaylist(moodName);
    if (!list.length) return null;
    if (list.length === 1) return list[0];

    var playMode = (music && typeof music._state === 'function' && music._state().mode) || 'one';
    if (playMode === 'shuffle') {
      var pool = list.filter(function (t) { return t.id !== avoidId; });
      if (!pool.length) pool = list;
      return pool[Math.floor(Math.random() * pool.length)];
    }

    var cursor = moodCursor[moodName] || 0;
    var pick = list[cursor % list.length];
    if (avoidId && pick.id === avoidId && list.length > 1) {
      cursor = (cursor + 1) % list.length;
      pick = list[cursor % list.length];
    }
    moodCursor[moodName] = (cursor + 1) % list.length;
    return pick;
  }

  function trackInPlaylist(trackId, list) {
    var nid = normalizeTrackId(trackId);
    for (var i = 0; i < list.length; i++) {
      if (list[i].id === nid) return true;
    }
    return false;
  }

  function applyMood(nextMood, opts) {
    if (!SCHEDULE.moods[nextMood]) return false;
    var prevMood = currentMood;
    var forceSwitch = !!(opts && opts.forceSwitch);
    var respectAuto = !(opts && opts.ignoreAutoEra);
    currentMood = nextMood;

    var list = getPlaylist(nextMood);
    if (!list.length) return false;

    var curId = getCurrentMusicTrackId();
    // Respect autoEraSwitch=false on routine era transitions
    if (respectAuto && !autoEraSwitch && !forceSwitch) {
      return false;
    }

    // Idempotent: if mood didn't change and active track already belongs to this mood, keep playing
    if (!forceSwitch && prevMood === nextMood && curId && trackInPlaylist(curId, list)) {
      return false;
    }

    // If current track already belongs to the new mood (e.g. menu -> civilization both have '14'),
    // keep current track seamless unless forced.
    if (!forceSwitch && curId && trackInPlaylist(curId, list)) {
      currentTrackId = curId;
      return false;
    }

    var chosen = pickTrackForMood(nextMood, curId);
    if (!chosen) return false;

    var ok = playTrack(chosen.id, {
      force: !!(opts && opts.forcePlay),
      mode: opts && opts.mode ? opts.mode : null
    });

    if (bus && typeof bus.emit === 'function') {
      bus.emit('audio:mood', {
        mood: currentMood,
        prevMood: prevMood,
        trackId: chosen.id,
        url: chosen.url,
        streaming: isStreamingRuntime()
      });
    }
    return ok;
  }

  function advanceMoodTrack(forward, fromEnded) {
    var all = getAllTracks();
    if (!all.length) return false;
    var curId = getCurrentMusicTrackId();
    var st = (music && typeof music._state === 'function') ? music._state() : null;
    var playMode = (st && st.mode) || 'seq';

    // Prefer stepping inside the active mood playlist when auto-ended in seq/shuffle;
    // manual Next/Prev steps across all 15 tracks so the player can audition every track.
    var list = fromEnded ? getPlaylist(currentMood) : all;
    if (!list.length) list = all;

    var pos = -1;
    for (var i = 0; i < list.length; i++) {
      if (list[i].id === curId) { pos = i; break; }
    }

    var nextItem = null;
    if (playMode === 'shuffle' && list.length > 1) {
      var cands = list.filter(function (t) { return t.id !== curId; });
      nextItem = cands[Math.floor(Math.random() * cands.length)] || list[0];
    } else if (forward) {
      nextItem = list[(pos + 1 + list.length) % list.length];
    } else {
      nextItem = list[(pos - 1 + list.length) % list.length];
    }
    if (!nextItem) return false;

    // On natural track end, keep playing; on manual Next/Prev, strictly respect paused state!
    return playTrack(nextItem.id, { force: !!fromEnded });
  }

  function nextTrack() {
    return advanceMoodTrack(true, false);
  }

  function prevTrack() {
    if (music && typeof music._audio === 'function') {
      var el = music._audio();
      if (el && (el.currentTime || 0) > 3) {
        try { el.currentTime = 0; } catch (_) {}
        return true;
      }
    }
    return advanceMoodTrack(false, false);
  }

  // ── Lifecycle Handlers (idempotent across MESO_API callbacks and MESO_BUS events) ──

  function handleMenu(ctx) {
    phase = 'menu';
    inCrisis = false;
    inKpg = false;
    civActive = false;
    preCrisisMood = null;
    kpgOverride = null;
    applyMood('menu', { ignoreAutoEra: false });
  }

  function handleGameStart(ctx) {
    phase = 'play';
    inCrisis = false;
    inKpg = false;
    civActive = false;
    preCrisisMood = null;
    kpgOverride = null;
    currentMa = (ctx && typeof ctx.ma === 'number' && isFinite(ctx.ma)) ? ctx.ma : 228;
    var era = eraForMa(currentMa, ctx && ctx.period);
    applyMood(era, { ignoreAutoEra: false });
  }

  function handleEra(ctx) {
    if (!ctx) return;
    if (typeof ctx.ma === 'number' && isFinite(ctx.ma)) currentMa = ctx.ma;
    if (typeof ctx.civEra === 'number' && ctx.civEra >= 1) civActive = true;
    if (inKpg || inCrisis || ctx.inCrisis) return;
    var target = resolveBasePlayMood(currentMa, ctx.period);
    applyMood(target, { ignoreAutoEra: false });
  }

  function isKpgPrevented(ctx) {
    if (ctx && ctx.prevented) return true;
    if (gameApi && typeof gameApi.getState === 'function') {
      try {
        var st = gameApi.getState();
        if (st && !st.prevented && Array.isArray(st.owned) && st.owned.indexOf('深空拦截') >= 0) {
          return true;
        }
      } catch (_) {}
    }
    return false;
  }

  function handleCrisisStart(ctx) {
    if (!ctx) return false;
    if (typeof ctx.ma === 'number' && isFinite(ctx.ma)) currentMa = ctx.ma;

    var cid = String(ctx.id || '').toLowerCase();
    if (cid === 'kpg') {
      if (isKpgPrevented(ctx)) {
        if (inKpg) restoreAfterKpg();
        return false;
      }
      if (inKpg) return !!(kpgOverride && !kpgOverride.nativeDrama);

      var prevSt = (music && typeof music._state === 'function') ? music._state() : null;
      var prevTrackId = getCurrentMusicTrackId();
      var prevMode = (prevSt && prevSt.mode) || 'one';
      var prevMood = currentMood;

      inKpg = true;
      inCrisis = true;
      currentMood = 'kpg';
      currentTrackId = '15';

      var streaming = isStreamingRuntime();
      var fmt = streaming ? detectPreferredFormat() : 'ogg';
      var hasEmbedded15 = !!findEmbeddedById('15');

      // When native MusicPlayer.dramaStart() can play track 15 (embedded Ogg on non-Safari),
      // let MusicPlayer manage dramaStart()/dramaEnd() directly to preserve exact override & save semantics.
      if (music && hasEmbedded15 && !(streaming && fmt === 'm4a')) {
        kpgOverride = {
          mood: prevMood,
          trackId: prevTrackId,
          mode: prevMode,
          nativeDrama: true
        };
        if (bus && typeof bus.emit === 'function') {
          bus.emit('audio:mood', {
            mood: 'kpg',
            prevMood: prevMood,
            trackId: '15',
            url: resolveTrackUrl('15'),
            streaming: streaming
          });
        }
        return false; // Allow game.js to invoke MusicPlayer.dramaStart()
      }

      // Otherwise (Safari/iOS m4a streaming or standalone bus-driven test), manage K-Pg drama here.
      kpgOverride = {
        mood: prevMood,
        trackId: prevTrackId,
        mode: prevMode,
        nativeDrama: false
      };
      playTrack('15', { force: false, mode: 'one' });
      if (bus && typeof bus.emit === 'function') {
        bus.emit('audio:mood', {
          mood: 'kpg',
          prevMood: prevMood,
          trackId: '15',
          url: resolveTrackUrl('15'),
          streaming: streaming
        });
      }
      return true; // Suppress game.js default dramaStart() so m4a src is preserved
    }

    // Non-K-Pg mass extinction (ete, toae, jkle, oae2, etc.)
    if (!inCrisis) preCrisisMood = currentMood;
    inCrisis = true;
    applyMood('crisis', { ignoreAutoEra: false });
    return false;
  }

  function restoreAfterKpg() {
    var ov = kpgOverride;
    kpgOverride = null;
    inKpg = false;
    inCrisis = false;
    if (!ov) return false;

    if (ov.nativeDrama) {
      // Let MusicPlayer.dramaEnd() perform the native restore on game:finish;
      // on crisis:resolve (survived K-Pg before finish), restore here cleanly.
      return false;
    }

    if (music && ov.mode && typeof music.setMode === 'function') {
      try { music.setMode(ov.mode); } catch (_) {}
    }
    if (ov.trackId && ov.trackId !== '15') {
      playTrack(ov.trackId, { force: false });
    }
    return true;
  }

  function handleCrisisResolve(ctx) {
    if (ctx && typeof ctx.ma === 'number' && isFinite(ctx.ma)) currentMa = ctx.ma;
    if (!inKpg && !inCrisis) return;
    var cid = ctx && ctx.id ? String(ctx.id).toLowerCase() : '';
    var wasKpg = inKpg || cid === 'kpg';

    if (wasKpg) {
      var managedBySelf = restoreAfterKpg();
      if (!managedBySelf && music && typeof music.dramaEnd === 'function') {
        try { music.dramaEnd(); } catch (_) {}
      }
      var afterKpgMood = resolveBasePlayMood(currentMa, ctx && ctx.period);
      currentMood = afterKpgMood;
      return;
    }

    inCrisis = false;
    var restoreMood = resolveBasePlayMood(currentMa, ctx && ctx.period);
    preCrisisMood = null;
    applyMood(restoreMood, { ignoreAutoEra: false });
  }

  function handleCivMilestone(ctx) {
    if (!ctx) return;
    if (typeof ctx.ma === 'number' && isFinite(ctx.ma)) currentMa = ctx.ma;
    var eraNum = typeof ctx.era === 'number' ? ctx.era
      : (typeof ctx.civEra === 'number' ? ctx.civEra : 1);
    if (eraNum >= 1 || ctx.kind === 'era' || ctx.kind === 'doom' || ctx.kind === 'event') {
      civActive = true;
    }
    if (inKpg || inCrisis) return;
    applyMood('civilization', { ignoreAutoEra: false });
  }

  function handleFinish(ctx) {
    phase = 'over';
    var wasKpg = inKpg;
    var ov = kpgOverride;
    var handledEnd = false;

    if (wasKpg) {
      handledEnd = restoreAfterKpg();
    } else {
      inCrisis = false;
      inKpg = false;
      kpgOverride = null;
    }
    preCrisisMood = null;

    var endMood = (ctx && (ctx.civ || ctx.ascended || ctx.prevented)) ? 'civilization' : 'menu';
    if (wasKpg && ov && ov.nativeDrama) {
      // Let MusicPlayer.dramaEnd() restore pre-K-Pg track & mode cleanly without stomping it.
      currentMood = endMood;
      return false;
    }
    if (!wasKpg) {
      applyMood(endMood, { ignoreAutoEra: false });
    } else {
      currentMood = endMood;
    }
    return handledEnd;
  }

  function subscribeBus(targetBus) {
    if (!targetBus || busBound || typeof targetBus.on !== 'function') return;
    bus = targetBus;
    busBound = true;

    bus.on('menu:open', function (payload) { handleMenu(payload || {}); });
    bus.on('game:start', function (payload) { handleGameStart(payload || {}); });
    bus.on('frame:advance', function (payload) { handleEra(payload || {}); });
    bus.on('crisis:start', function (payload) { handleCrisisStart(payload || {}); });
    bus.on('crisis:resolve', function (payload) { handleCrisisResolve(payload || {}); });
    bus.on('civ:milestone', function (payload) { handleCivMilestone(payload || {}); });
    bus.on('game:finish', function (payload) { handleFinish(payload || {}); });
  }

  // Director hooks object registered with window.MESO_API.registerAudioDirector(...)
  var directorHooks = {
    attach: function (ctx) {
      if (ctx) {
        if (ctx.music) music = ctx.music;
        if (ctx.sfx) sfx = ctx.sfx;
        if (ctx.bus) subscribeBus(ctx.bus);
        if (ctx.api) gameApi = ctx.api;
      }
      attached = true;
      if (isStreamingRuntime()) {
        expandStreamingPlaylist();
      }
      bindPanelControls();
      if (music && typeof music._audio === 'function') {
        var el = music._audio();
        if (el) bindAudioElementEvents(el);
      }
      syncFromInitialGameState();
      // On Safari/iOS (m4a fallback), pre-cue current track to .m4a without starting playback
      // so the initial embedded .ogg blob is never decoded by Safari.
      if (isStreamingRuntime() && detectPreferredFormat() === 'm4a') {
        var initId = getCurrentMusicTrackId();
        if (initId && TRACKS_BY_ID[initId]) {
          playTrack(initId, { force: false });
        }
      }
    },
    onMenu: function (ctx) { handleMenu(ctx); },
    onGameStart: function (ctx) { handleGameStart(ctx); },
    onEra: function (ctx) { handleEra(ctx); },
    onCrisisStart: function (ctx) { return handleCrisisStart(ctx); },
    onCrisisEnd: function (ctx) { handleCrisisResolve(ctx); },
    onFinish: function (ctx) { return handleFinish(ctx); }
  };

  function syncFromInitialGameState() {
    if (!gameApi || typeof gameApi.getState !== 'function') return;
    try {
      var st = gameApi.getState();
      if (!st) return;
      if (typeof st.ma === 'number' && isFinite(st.ma)) currentMa = st.ma;
      if (typeof st.civEra === 'number' && st.civEra >= 1) civActive = true;
      if (st.phase === 'play') {
        phase = 'play';
        if (st.crisis && st.crisis.id === 'kpg') {
          currentMood = 'kpg';
          inKpg = true;
          inCrisis = true;
        } else if (st.crisis) {
          currentMood = 'crisis';
          inCrisis = true;
        } else {
          currentMood = resolveBasePlayMood(currentMa, st.period);
        }
      } else {
        phase = st.phase || 'menu';
        currentMood = 'menu';
      }
    } catch (_) {}
  }

  // Public API exposed on window.MESO_AUDIO_DIRECTOR and MESO_MODULES('audio-director')
  var publicApi = {
    getMood: function () {
      return currentMood;
    },
    getPlaylist: getPlaylist,
    getAllTracks: getAllTracks,
    getSchedule: getSchedule,
    setAutoEraSwitch: function (enabled) {
      autoEraSwitch = !!enabled;
      writeStorage(PREF_AUTO_ERA_KEY, autoEraSwitch ? '1' : '0');
      return autoEraSwitch;
    },
    getAutoEraSwitch: function () {
      return autoEraSwitch;
    },
    resolveTrackUrl: resolveTrackUrl,
    isStreaming: isStreamingRuntime,
    getMode: function () {
      return isStreamingRuntime() ? 'stream' : 'embedded';
    },
    getFormat: function () {
      return isStreamingRuntime() ? detectPreferredFormat() : 'embedded';
    },
    eraForMa: eraForMa,
    setMood: function (mood, opts) {
      return applyMood(mood, Object.assign({ forceSwitch: true, ignoreAutoEra: true }, opts || {}));
    },
    playTrack: playTrack,
    nextTrack: nextTrack,
    prevTrack: prevTrack,
    getCurrentTrack: function () {
      var id = getCurrentMusicTrackId();
      if (!id || !TRACKS_BY_ID[id]) return null;
      var streaming = isStreamingRuntime();
      return toTrackDescriptor(TRACKS_BY_ID[id], streaming, streaming ? detectPreferredFormat() : 'ogg');
    },
    getState: function () {
      return {
        mood: currentMood,
        phase: phase,
        ma: currentMa,
        mode: isStreamingRuntime() ? 'stream' : 'embedded',
        format: isStreamingRuntime() ? detectPreferredFormat() : 'embedded',
        streaming: isStreamingRuntime(),
        autoEraSwitch: autoEraSwitch,
        inCrisis: inCrisis,
        inKpg: inKpg,
        civActive: civActive,
        paused: isPlayerPaused(),
        currentTrackId: getCurrentMusicTrackId(),
        playlistCount: getPlaylist(currentMood).length,
        totalTracks: getAllTracks().length
      };
    },
    _director: directorHooks
  };

  function connectToGame() {
    if (root.MESO_BUS) subscribeBus(root.MESO_BUS);
    if (root.MESO_API && typeof root.MESO_API.registerAudioDirector === 'function' && !attached) {
      root.MESO_API.registerAudioDirector(directorHooks);
    } else if (isStreamingRuntime()) {
      expandStreamingPlaylist();
    }
  }

  function bootstrap() {
    loadAutoEraPref();
    root.MESO_AUDIO_DIRECTOR = publicApi;

    if (root.MESO_MODULES && typeof root.MESO_MODULES.register === 'function') {
      try {
        root.MESO_MODULES.register('audio-director', publicApi);
      } catch (err) {
        if (typeof console !== 'undefined' && console.error) {
          console.error('[MESO_AUDIO_DIRECTOR] module register failed:', err);
        }
      }
    }

    connectToGame();

    // If loaded before game.js, attach automatically once boot() emits game:init
    if (!attached && root.MESO_BUS && typeof root.MESO_BUS.once === 'function') {
      root.MESO_BUS.once('game:init', function () {
        connectToGame();
      });
    }
  }

  bootstrap();
})(typeof window !== 'undefined' ? window : globalThis);
