const { contextBridge } = require('electron');

// Minimal desktop bridge placeholder.
// Later milestones can expose native file-based save/load, Steamworks achievements,
// Steam Cloud sync, and fullscreen toggles here without coupling game/ to Node APIs.
contextBridge.exposeInMainWorld('MESO_DESKTOP', {
  platform: process.platform,
  isDesktop: true
});
