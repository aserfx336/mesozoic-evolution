'use strict';

const { contextBridge, ipcRenderer } = require('electron');

function slotKey(slot) {
  const idx = Number(slot);
  return 'meso_save_' + (Number.isInteger(idx) && idx > 0 ? idx : 1);
}

function getItemSync(key) {
  const res = ipcRenderer.sendSync('meso:storage:getSync', String(key));
  return res && res.ok ? res.value : null;
}

function setItemSync(key, value) {
  const res = ipcRenderer.sendSync('meso:storage:setSync', String(key), value);
  return Boolean(res && res.ok);
}

function removeItemSync(key) {
  const res = ipcRenderer.sendSync('meso:storage:removeSync', String(key));
  return Boolean(res && res.ok);
}

function listKeysSync() {
  const res = ipcRenderer.sendSync('meso:storage:listSync');
  return res && res.ok && Array.isArray(res.keys) ? res.keys : [];
}

function getAllSync() {
  const res = ipcRenderer.sendSync('meso:storage:getAllSync');
  return res && res.ok && res.data && typeof res.data === 'object' ? res.data : {};
}

const storageApi = {
  // Synchronous Storage & MESO_API.registerStorageAdapter compatible methods
  getItem: getItemSync,
  setItem: setItemSync,
  removeItem: removeItemSync,
  readSlot: (slot) => getItemSync(slotKey(slot)),
  writeSlot: (slot, data) => setItemSync(slotKey(slot), data),
  removeSlot: (slot) => removeItemSync(slotKey(slot)),
  getSync: getItemSync,
  setSync: setItemSync,
  removeSync: removeItemSync,
  keys: listKeysSync,
  listKeysSync,
  getAllSync,

  // Async Promise IPC methods
  get: (key) => ipcRenderer.invoke('meso:storage:get', String(key)),
  set: (key, value) => ipcRenderer.invoke('meso:storage:set', String(key), value),
  remove: (key) => ipcRenderer.invoke('meso:storage:remove', String(key)),
  getItemAsync: (key) => ipcRenderer.invoke('meso:storage:get', String(key)),
  setItemAsync: (key, value) => ipcRenderer.invoke('meso:storage:set', String(key), value),
  removeItemAsync: (key) => ipcRenderer.invoke('meso:storage:remove', String(key)),
  listKeys: () => ipcRenderer.invoke('meso:storage:list'),
  getAll: () => ipcRenderer.invoke('meso:storage:getAll'),
  getSavesDir: () => ipcRenderer.invoke('meso:storage:getDir')
};

const steamApi = {
  isActive: () => ipcRenderer.invoke('meso:steam:isActive'),
  getStatus: () => ipcRenderer.invoke('meso:steam:status'),
  unlockAchievement: (id) => ipcRenderer.invoke('meso:steam:unlockAchievement', id),
  syncCloudSave: (key, data) => ipcRenderer.invoke('meso:steam:syncCloudSave', key, data),
  readCloudSave: (key) => ipcRenderer.invoke('meso:steam:readCloudSave', key)
};

contextBridge.exposeInMainWorld('MESO_DESKTOP', {
  platform: process.platform,
  isDesktop: true,
  getAppInfo: () => ipcRenderer.invoke('meso:app:getInfo'),

  // Native file-backed save storage under userData/saves
  storage: storageApi,

  // Fullscreen controls (also bound to F11 and Alt+Enter in main process)
  toggleFullscreen: () => ipcRenderer.invoke('meso:window:toggleFullscreen'),
  setFullscreen: (flag) => ipcRenderer.invoke('meso:window:setFullscreen', Boolean(flag)),
  isFullscreen: () => ipcRenderer.invoke('meso:window:isFullscreen'),
  onFullscreenChange: (callback) => {
    if (typeof callback !== 'function') return () => {};
    const listener = (_event, isFullscreen) => {
      try {
        callback(Boolean(isFullscreen));
      } catch (_) {}
    };
    ipcRenderer.on('meso:window:fullscreenChanged', listener);
    return () => ipcRenderer.removeListener('meso:window:fullscreenChanged', listener);
  },

  // Native dialogs for 1-click save file export/import
  showSaveDialog: (options) => ipcRenderer.invoke('meso:dialog:showSaveDialog', options || {}),
  showOpenDialog: (options) => ipcRenderer.invoke('meso:dialog:showOpenDialog', options || {}),
  exportSaveFile: (content, defaultPath) => ipcRenderer.invoke('meso:dialog:showSaveDialog', {
    defaultPath: defaultPath || 'mesozoic-save.json',
    content
  }),
  importSaveFile: (options) => ipcRenderer.invoke(
    'meso:dialog:showOpenDialog',
    Object.assign({ readContent: true }, options || {})
  ),

  // Optional Steamworks adapter (clean no-op when Steam is absent)
  steam: steamApi,
  isSteamActive: steamApi.isActive,
  unlockAchievement: steamApi.unlockAchievement,
  syncCloudSave: steamApi.syncCloudSave,
  readCloudSave: steamApi.readCloudSave
});
