'use strict';

/**
 * Optional Steamworks adapter for Mesozoic Evolution desktop builds.
 *
 * Behavior:
 * - Only attempts to load `steamworks.js` when a positive numeric `STEAM_APP_ID`
 *   is provided (via `process.env.STEAM_APP_ID` or `init(appId)`).
 * - Exposes `unlockAchievement(id)`, `syncCloudSave(key, data)`,
 *   `readCloudSave(key)`, and `isSteamActive()`.
 * - Cleanly no-ops with zero errors when Steam or `steamworks.js` is absent.
 */

const CLOUD_PREFIX = 'meso_';

function parseAppId(raw) {
  if (raw === undefined || raw === null || raw === '') return null;
  const n = Number(String(raw).trim());
  if (!Number.isInteger(n) || n <= 0) return null;
  return n;
}

function sanitizeCloudKey(key) {
  if (typeof key !== 'string') return null;
  const cleaned = key.trim().replace(/[^a-zA-Z0-9._-]/g, '_');
  if (!cleaned || cleaned === '.' || cleaned === '..' || cleaned.includes('..')) return null;
  const withPrefix = cleaned.startsWith(CLOUD_PREFIX) ? cleaned : CLOUD_PREFIX + cleaned;
  return withPrefix.endsWith('.json') ? withPrefix : withPrefix + '.json';
}

function createSteamAdapter(options) {
  const opts = options || {};
  const loader = typeof opts.loader === 'function'
    ? opts.loader
    : () => require('steamworks.js');

  let client = null;
  let appId = null;
  let active = false;
  let initialized = false;
  let reason = 'not initialized';

  function init(overrideAppId) {
    const candidate = overrideAppId !== undefined ? overrideAppId : process.env.STEAM_APP_ID;
    const parsedId = parseAppId(candidate);
    initialized = true;
    appId = parsedId;
    client = null;
    active = false;

    if (!parsedId) {
      reason = 'STEAM_APP_ID not configured';
      return false;
    }

    let steamworks = null;
    try {
      steamworks = loader();
    } catch (err) {
      reason = 'steamworks.js not installed: ' + (err && err.message ? err.message : String(err));
      return false;
    }

    if (!steamworks || typeof steamworks.init !== 'function') {
      reason = 'steamworks.js module missing init()';
      return false;
    }

    try {
      const initializedClient = steamworks.init(parsedId);
      if (!initializedClient) {
        reason = 'steamworks.init returned empty client';
        return false;
      }
      client = initializedClient;
      active = true;
      reason = 'ok';
      return true;
    } catch (err) {
      client = null;
      active = false;
      reason = 'steamworks.init failed: ' + (err && err.message ? err.message : String(err));
      return false;
    }
  }

  function isSteamActive() {
    return Boolean(active && client);
  }

  function getAppId() {
    return appId;
  }

  function getStatus() {
    return {
      initialized,
      active: isSteamActive(),
      appId,
      reason
    };
  }

  function unlockAchievement(id) {
    if (typeof id !== 'string' || !id.trim()) {
      return { ok: false, active: isSteamActive(), error: 'invalid achievement id' };
    }
    const cleanId = id.trim();
    if (!isSteamActive()) {
      return { ok: false, active: false, skipped: true, id: cleanId, reason };
    }
    try {
      const ach = client.achievement;
      if (!ach || typeof ach.activate !== 'function') {
        return { ok: false, active: true, id: cleanId, error: 'achievement API unavailable' };
      }
      const activated = ach.activate(cleanId);
      return { ok: Boolean(activated !== false), active: true, id: cleanId };
    } catch (err) {
      return {
        ok: false,
        active: true,
        id: cleanId,
        error: err && err.message ? err.message : String(err)
      };
    }
  }

  function syncCloudSave(key, data) {
    const fileName = sanitizeCloudKey(key);
    if (!fileName) {
      return { ok: false, active: isSteamActive(), error: 'invalid cloud save key' };
    }
    if (!isSteamActive()) {
      return { ok: false, active: false, skipped: true, key, fileName, reason };
    }
    try {
      const cloud = client.cloud;
      if (!cloud || typeof cloud.writeFile !== 'function') {
        return { ok: false, active: true, key, fileName, error: 'cloud API unavailable' };
      }
      if (typeof cloud.isEnabledForApp === 'function' && !cloud.isEnabledForApp()) {
        return { ok: false, active: true, skipped: true, key, fileName, reason: 'steam cloud disabled for app' };
      }
      const payload = typeof data === 'string' ? data : JSON.stringify(data);
      const written = cloud.writeFile(fileName, payload);
      return { ok: Boolean(written !== false), active: true, key, fileName, bytes: Buffer.byteLength(payload, 'utf8') };
    } catch (err) {
      return {
        ok: false,
        active: true,
        key,
        fileName,
        error: err && err.message ? err.message : String(err)
      };
    }
  }

  function readCloudSave(key) {
    const fileName = sanitizeCloudKey(key);
    if (!fileName) {
      return { ok: false, active: isSteamActive(), data: null, error: 'invalid cloud save key' };
    }
    if (!isSteamActive()) {
      return { ok: false, active: false, skipped: true, key, fileName, data: null, reason };
    }
    try {
      const cloud = client.cloud;
      if (!cloud || typeof cloud.readFile !== 'function') {
        return { ok: false, active: true, key, fileName, data: null, error: 'cloud API unavailable' };
      }
      if (typeof cloud.fileExists === 'function' && !cloud.fileExists(fileName)) {
        return { ok: true, active: true, key, fileName, exists: false, data: null };
      }
      const data = cloud.readFile(fileName);
      return { ok: true, active: true, key, fileName, exists: data !== null && data !== undefined, data: data == null ? null : String(data) };
    } catch (err) {
      return {
        ok: false,
        active: true,
        key,
        fileName,
        data: null,
        error: err && err.message ? err.message : String(err)
      };
    }
  }

  return {
    init,
    isSteamActive,
    getAppId,
    getStatus,
    unlockAchievement,
    syncCloudSave,
    readCloudSave
  };
}

const defaultAdapter = createSteamAdapter();

module.exports = {
  init: defaultAdapter.init,
  isSteamActive: defaultAdapter.isSteamActive,
  getAppId: defaultAdapter.getAppId,
  getStatus: defaultAdapter.getStatus,
  unlockAchievement: defaultAdapter.unlockAchievement,
  syncCloudSave: defaultAdapter.syncCloudSave,
  readCloudSave: defaultAdapter.readCloudSave,
  createSteamAdapter
};
