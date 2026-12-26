'use strict';

const { app, BrowserWindow, Menu, protocol, ipcMain, dialog, shell } = require('electron');
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const { Readable } = require('stream');
const steam = require('./steam_stub');
const pkg = require('./package.json');

const APP_SCHEME = 'app';
const APP_HOST = 'mesozoic';
const MAX_STORAGE_BYTES = 8 * 1024 * 1024;
const MAX_IMPORT_BYTES = 16 * 1024 * 1024;
const STORE_ENVELOPE_VERSION = 1;

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.htm': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.webmanifest': 'application/manifest+json; charset=utf-8',
  '.bin': 'application/octet-stream',
  '.ogg': 'audio/ogg',
  '.oga': 'audio/ogg',
  '.m4a': 'audio/mp4',
  '.mp4': 'audio/mp4',
  '.mp3': 'audio/mpeg',
  '.wav': 'audio/wav',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
  '.woff2': 'font/woff2',
  '.woff': 'font/woff',
  '.ttf': 'font/ttf',
  '.txt': 'text/plain; charset=utf-8',
  '.map': 'application/json; charset=utf-8'
};

// Register custom app:// scheme as standard/secure so fetch('map/f00.bin'),
// streaming <audio src="audio/01.ogg">, WebAudio, Canvas, and localStorage work
// identically to http:// without opening a local network port.
protocol.registerSchemesAsPrivileged([
  {
    scheme: APP_SCHEME,
    privileges: {
      standard: true,
      secure: true,
      supportFetchAPI: true,
      corsEnabled: true,
      stream: true
    }
  }
]);

function getGameRoot() {
  if (app.isPackaged) {
    return path.join(process.resourcesPath, 'game');
  }
  return path.resolve(__dirname, '..', 'game');
}

function getAudioRoot() {
  if (app.isPackaged) {
    return path.join(process.resourcesPath, 'audio');
  }
  return path.resolve(__dirname, '..', 'assets', 'audio');
}

function getSavesDir() {
  const dir = path.join(app.getPath('userData'), 'saves');
  fs.mkdirSync(dir, { recursive: true });
  return dir;
}

function getMimeType(filePath) {
  const ext = path.extname(filePath).toLowerCase();
  return MIME_TYPES[ext] || 'application/octet-stream';
}

function resolveSafePath(rootDir, relSubPath) {
  if (typeof relSubPath !== 'string' || relSubPath.includes('\0')) {
    return null;
  }
  // Normalize slashes and block Windows drive letters or leading path roots
  const normalized = relSubPath.replace(/\\/g, '/').replace(/^\/+/, '');
  if (!normalized || normalized.includes(':')) {
    return null;
  }
  const root = path.resolve(rootDir);
  const candidate = path.resolve(root, normalized);
  const rel = path.relative(root, candidate);
  if (!rel || rel === '..' || rel.startsWith('..' + path.sep) || path.isAbsolute(rel)) {
    return null;
  }
  return candidate;
}

function parseByteRange(rangeHeader, fileSize) {
  if (!rangeHeader || typeof rangeHeader !== 'string') return null;
  const match = /^bytes=(\d*)-(\d*)$/i.exec(rangeHeader.trim());
  if (!match) return { invalid: true };
  if (fileSize <= 0) return { invalid: true };

  const startStr = match[1];
  const endStr = match[2];

  if (startStr === '' && endStr === '') {
    return { invalid: true };
  }

  let start;
  let end;
  if (startStr === '') {
    const suffixLength = parseInt(endStr, 10);
    if (!Number.isFinite(suffixLength) || suffixLength <= 0) {
      return { invalid: true };
    }
    start = Math.max(0, fileSize - suffixLength);
    end = fileSize - 1;
  } else {
    start = parseInt(startStr, 10);
    end = endStr === '' ? fileSize - 1 : Math.min(parseInt(endStr, 10), fileSize - 1);
  }

  if (!Number.isFinite(start) || !Number.isFinite(end) || start < 0 || start >= fileSize || start > end) {
    return { invalid: true };
  }
  return { invalid: false, start, end };
}

function createWebStreamForFile(filePath, streamOpts, signal) {
  const nodeStream = fs.createReadStream(filePath, streamOpts);
  if (signal) {
    if (signal.aborted) {
      nodeStream.destroy();
    } else {
      signal.addEventListener('abort', () => {
        if (!nodeStream.destroyed) nodeStream.destroy();
      }, { once: true });
    }
  }
  return Readable.toWeb(nodeStream);
}

async function serveFileWithRange(filePath, request) {
  let stat;
  try {
    stat = await fs.promises.stat(filePath);
  } catch (err) {
    if (err && (err.code === 'ENOENT' || err.code === 'ENOTDIR')) {
      return new Response('Not Found', { status: 404 });
    }
    return new Response('Internal Server Error', { status: 500 });
  }

  if (!stat.isFile()) {
    return new Response('Not Found', { status: 404 });
  }

  const fileSize = stat.size;
  const baseHeaders = {
    'Content-Type': getMimeType(filePath),
    'Accept-Ranges': 'bytes',
    'Cache-Control': app.isPackaged ? 'public, max-age=3600' : 'no-store'
  };

  if (request.method === 'HEAD') {
    return new Response(null, {
      status: 200,
      headers: Object.assign({}, baseHeaders, { 'Content-Length': String(fileSize) })
    });
  }

  const rangeHeader = request.headers.get('range');
  if (rangeHeader) {
    const parsed = parseByteRange(rangeHeader, fileSize);
    if (!parsed || parsed.invalid) {
      return new Response('Range Not Satisfiable', {
        status: 416,
        headers: { 'Content-Range': 'bytes */' + fileSize }
      });
    }
    const chunkSize = parsed.end - parsed.start + 1;
    const body = createWebStreamForFile(
      filePath,
      { start: parsed.start, end: parsed.end },
      request.signal
    );
    return new Response(body, {
      status: 206,
      headers: Object.assign({}, baseHeaders, {
        'Content-Range': 'bytes ' + parsed.start + '-' + parsed.end + '/' + fileSize,
        'Content-Length': String(chunkSize)
      })
    });
  }

  if (fileSize === 0) {
    return new Response(new Uint8Array(0), {
      status: 200,
      headers: Object.assign({}, baseHeaders, { 'Content-Length': '0' })
    });
  }

  const body = createWebStreamForFile(filePath, undefined, request.signal);
  return new Response(body, {
    status: 200,
    headers: Object.assign({}, baseHeaders, { 'Content-Length': String(fileSize) })
  });
}

function registerAppProtocol() {
  const gameRoot = getGameRoot();
  const audioRoot = getAudioRoot();

  protocol.handle(APP_SCHEME, async (request) => {
    let urlObj;
    try {
      urlObj = new URL(request.url);
    } catch (_) {
      return new Response('Bad Request', { status: 400 });
    }

    if (urlObj.hostname && urlObj.hostname.toLowerCase() !== APP_HOST) {
      return new Response('Forbidden', { status: 403 });
    }

    let decodedPath;
    try {
      decodedPath = decodeURIComponent(urlObj.pathname || '/');
    } catch (_) {
      return new Response('Bad Request', { status: 400 });
    }

    if (decodedPath.includes('\0')) {
      return new Response('Forbidden', { status: 403 });
    }

    // Route 1: app://mesozoic/audio/<file> -> assets/audio/<file> (dev) or resources/audio/<file> (packaged)
    if (decodedPath === '/audio' || decodedPath.startsWith('/audio/')) {
      const audioSubPath = decodedPath.slice('/audio/'.length);
      const targetAudio = resolveSafePath(audioRoot, audioSubPath);
      if (!targetAudio) {
        return new Response('Forbidden', { status: 403 });
      }
      return serveFileWithRange(targetAudio, request);
    }

    // Route 2: app://mesozoic/<path> -> game/<path> (dev) or resources/game/<path> (packaged)
    let gameSubPath = decodedPath;
    if (gameSubPath === '/' || gameSubPath === '') {
      gameSubPath = '/index.html';
    }
    const targetGame = resolveSafePath(gameRoot, gameSubPath);
    if (!targetGame) {
      return new Response('Forbidden', { status: 403 });
    }
    return serveFileWithRange(targetGame, request);
  });
}

// ---------------------------------------------------------------------------
// Native File-Backed Save Storage (atomic temp-file + rename under userData/saves)
// ---------------------------------------------------------------------------

const WINDOWS_RESERVED_NAME = /^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\.|$)/i;

function sanitizeStorageKey(key) {
  if (typeof key !== 'string') return null;
  const trimmed = key.trim();
  if (!trimmed || trimmed.length > 256 || trimmed.includes('\0')) return null;
  return trimmed;
}

function storageFilePath(savesDir, key) {
  if (
    /^[a-z0-9][a-z0-9._-]{0,95}$/.test(key) &&
    !key.includes('..') &&
    !WINDOWS_RESERVED_NAME.test(key)
  ) {
    return path.join(savesDir, key + '.json');
  }
  const hash = crypto.createHash('sha256').update(key, 'utf8').digest('hex').slice(0, 24);
  const safeStem = key.replace(/[^a-zA-Z0-9_-]/g, '_').slice(0, 32) || 'key';
  return path.join(savesDir, 'k_' + safeStem + '_' + hash + '.json');
}

function atomicWriteFileSync(targetPath, content) {
  const dir = path.dirname(targetPath);
  fs.mkdirSync(dir, { recursive: true });
  const suffix = process.pid + '.' + Date.now() + '.' + crypto.randomBytes(4).toString('hex') + '.tmp';
  const tmpPath = path.join(dir, path.basename(targetPath) + '.' + suffix);

  let fd = null;
  try {
    fd = fs.openSync(tmpPath, 'w', 0o600);
    fs.writeFileSync(fd, content, 'utf8');
    try {
      fs.fsyncSync(fd);
    } catch (_) {
      // Some virtual filesystems do not support fsync; continue safely.
    }
    fs.closeSync(fd);
    fd = null;

    let lastErr = null;
    for (let attempt = 0; attempt < 3; attempt++) {
      try {
        fs.renameSync(tmpPath, targetPath);
        lastErr = null;
        break;
      } catch (err) {
        lastErr = err;
        if (err && (err.code === 'EPERM' || err.code === 'EACCES') && attempt < 2) {
          const until = Date.now() + 25 * (attempt + 1);
          while (Date.now() < until) {
            // Brief backoff for transient Windows AV scanner locks during rename.
          }
          continue;
        }
        throw err;
      }
    }
    if (lastErr) throw lastErr;
  } catch (err) {
    if (fd !== null) {
      try { fs.closeSync(fd); } catch (_) {}
    }
    try {
      if (fs.existsSync(tmpPath)) fs.unlinkSync(tmpPath);
    } catch (_) {}
    throw err;
  }
}

function readStorageEntrySync(filePath) {
  let raw;
  try {
    raw = fs.readFileSync(filePath, 'utf8');
  } catch (err) {
    if (err && err.code === 'ENOENT') return null;
    throw err;
  }
  try {
    const parsed = JSON.parse(raw);
    if (
      parsed &&
      typeof parsed === 'object' &&
      parsed.__mesoStore === STORE_ENVELOPE_VERSION &&
      typeof parsed.value === 'string'
    ) {
      return { key: typeof parsed.key === 'string' ? parsed.key : null, value: parsed.value };
    }
  } catch (_) {
    // Allow reading raw plain-text or non-enveloped JSON files placed manually.
  }
  return { key: null, value: raw };
}

function storageGetSync(key) {
  const safeKey = sanitizeStorageKey(key);
  if (!safeKey) return null;
  const filePath = storageFilePath(getSavesDir(), safeKey);
  const entry = readStorageEntrySync(filePath);
  return entry ? entry.value : null;
}

function shouldCloudSyncKey(key) {
  return /^meso_save_\d+$/.test(key) || /^meso\.(codex|difficulty|tutorial|locale)\.v1$/.test(key);
}

function storageSetSync(key, value) {
  const safeKey = sanitizeStorageKey(key);
  if (!safeKey) {
    throw new Error('Invalid storage key');
  }
  if (value === null || value === undefined) {
    return storageRemoveSync(safeKey);
  }
  const strValue = typeof value === 'string' ? value : JSON.stringify(value);
  if (Buffer.byteLength(strValue, 'utf8') > MAX_STORAGE_BYTES) {
    throw new Error('Storage payload exceeds maximum allowed size');
  }
  const envelope = JSON.stringify(
    {
      __mesoStore: STORE_ENVELOPE_VERSION,
      key: safeKey,
      value: strValue,
      updatedAt: new Date().toISOString()
    },
    null,
    2
  );
  const filePath = storageFilePath(getSavesDir(), safeKey);
  atomicWriteFileSync(filePath, envelope);

  if (steam.isSteamActive() && shouldCloudSyncKey(safeKey)) {
    try {
      steam.syncCloudSave(safeKey, strValue);
    } catch (_) {
      // Cloud sync is best-effort and must never fail local saves.
    }
  }
  return true;
}

function storageRemoveSync(key) {
  const safeKey = sanitizeStorageKey(key);
  if (!safeKey) return false;
  const filePath = storageFilePath(getSavesDir(), safeKey);
  try {
    fs.unlinkSync(filePath);
  } catch (err) {
    if (!err || err.code !== 'ENOENT') throw err;
  }
  return true;
}

function storageGetAllSync() {
  const savesDir = getSavesDir();
  const out = {};
  let entries;
  try {
    entries = fs.readdirSync(savesDir, { withFileTypes: true });
  } catch (_) {
    return out;
  }
  for (const dirent of entries) {
    if (!dirent.isFile() || !dirent.name.endsWith('.json')) continue;
    const filePath = path.join(savesDir, dirent.name);
    try {
      const entry = readStorageEntrySync(filePath);
      if (!entry) continue;
      const key = entry.key || dirent.name.slice(0, -'.json'.length);
      out[key] = entry.value;
    } catch (_) {
      // Ignore unreadable individual files rather than blocking all slots.
    }
  }
  return out;
}

function storageListKeysSync() {
  return Object.keys(storageGetAllSync()).sort();
}

// ---------------------------------------------------------------------------
// IPC Registration
// ---------------------------------------------------------------------------

function toggleWindowFullscreen(win) {
  if (!win || win.isDestroyed()) return false;
  const next = !win.isFullScreen();
  win.setFullScreen(next);
  return win.isFullScreen();
}

function sanitizeDialogFilters(filters) {
  if (!Array.isArray(filters) || filters.length === 0) {
    return [
      { name: 'Mesozoic Save JSON', extensions: ['json'] },
      { name: 'All Files', extensions: ['*'] }
    ];
  }
  const clean = [];
  for (const item of filters.slice(0, 8)) {
    if (!item || typeof item.name !== 'string' || !Array.isArray(item.extensions)) continue;
    const exts = item.extensions
      .filter((e) => typeof e === 'string' && /^[a-zA-Z0-9*]{1,12}$/.test(e))
      .slice(0, 12);
    if (exts.length > 0) {
      clean.push({ name: item.name.slice(0, 64), extensions: exts });
    }
  }
  return clean.length > 0 ? clean : [{ name: 'Mesozoic Save JSON', extensions: ['json'] }];
}

function registerIpcHandlers() {
  // App metadata
  ipcMain.handle('meso:app:getInfo', () => ({
    name: pkg.name,
    version: pkg.version,
    isPackaged: app.isPackaged,
    platform: process.platform,
    savesDir: getSavesDir(),
    steam: steam.getStatus()
  }));

  // Async storage IPC
  ipcMain.handle('meso:storage:get', (_event, key) => storageGetSync(key));
  ipcMain.handle('meso:storage:set', (_event, key, value) => {
    storageSetSync(key, value);
    return { ok: true };
  });
  ipcMain.handle('meso:storage:remove', (_event, key) => {
    storageRemoveSync(key);
    return { ok: true };
  });
  ipcMain.handle('meso:storage:list', () => storageListKeysSync());
  ipcMain.handle('meso:storage:getAll', () => storageGetAllSync());
  ipcMain.handle('meso:storage:getDir', () => getSavesDir());

  // Sync storage IPC (for synchronous game.js / storage.js read/write compatibility)
  ipcMain.on('meso:storage:getSync', (event, key) => {
    try {
      event.returnValue = { ok: true, value: storageGetSync(key) };
    } catch (err) {
      event.returnValue = { ok: false, value: null, error: err && err.message ? err.message : String(err) };
    }
  });

  ipcMain.on('meso:storage:setSync', (event, key, value) => {
    try {
      storageSetSync(key, value);
      event.returnValue = { ok: true };
    } catch (err) {
      event.returnValue = { ok: false, error: err && err.message ? err.message : String(err) };
    }
  });

  ipcMain.on('meso:storage:removeSync', (event, key) => {
    try {
      storageRemoveSync(key);
      event.returnValue = { ok: true };
    } catch (err) {
      event.returnValue = { ok: false, error: err && err.message ? err.message : String(err) };
    }
  });

  ipcMain.on('meso:storage:listSync', (event) => {
    try {
      event.returnValue = { ok: true, keys: storageListKeysSync() };
    } catch (err) {
      event.returnValue = { ok: false, keys: [], error: err && err.message ? err.message : String(err) };
    }
  });

  ipcMain.on('meso:storage:getAllSync', (event) => {
    try {
      event.returnValue = { ok: true, data: storageGetAllSync() };
    } catch (err) {
      event.returnValue = { ok: false, data: {}, error: err && err.message ? err.message : String(err) };
    }
  });

  // Fullscreen IPC
  ipcMain.handle('meso:window:toggleFullscreen', (event) => {
    const win = BrowserWindow.fromWebContents(event.sender);
    return toggleWindowFullscreen(win);
  });

  ipcMain.handle('meso:window:setFullscreen', (event, flag) => {
    const win = BrowserWindow.fromWebContents(event.sender);
    if (!win || win.isDestroyed()) return false;
    win.setFullScreen(Boolean(flag));
    return win.isFullScreen();
  });

  ipcMain.handle('meso:window:isFullscreen', (event) => {
    const win = BrowserWindow.fromWebContents(event.sender);
    return Boolean(win && !win.isDestroyed() && win.isFullScreen());
  });

  // Native file dialogs for 1-click save export/import
  ipcMain.handle('meso:dialog:showSaveDialog', async (event, options) => {
    const opts = options && typeof options === 'object' ? options : {};
    const win = BrowserWindow.fromWebContents(event.sender);
    const defaultName = typeof opts.defaultPath === 'string' && opts.defaultPath.trim()
      ? path.basename(opts.defaultPath.trim())
      : 'mesozoic-save.json';

    const dialogOptions = {
      title: typeof opts.title === 'string' && opts.title.trim() ? opts.title.slice(0, 120) : '导出存档',
      defaultPath: path.join(app.getPath('documents'), defaultName),
      filters: sanitizeDialogFilters(opts.filters)
    };

    const result = win
      ? await dialog.showSaveDialog(win, dialogOptions)
      : await dialog.showSaveDialog(dialogOptions);

    if (result.canceled || !result.filePath) {
      return { canceled: true, filePath: null, saved: false };
    }

    let saved = false;
    if (opts.content !== undefined && opts.content !== null) {
      const str = typeof opts.content === 'string' ? opts.content : JSON.stringify(opts.content, null, 2);
      if (Buffer.byteLength(str, 'utf8') > MAX_IMPORT_BYTES) {
        return { canceled: false, filePath: result.filePath, saved: false, error: 'Export content too large' };
      }
      atomicWriteFileSync(result.filePath, str);
      saved = true;
    }

    return { canceled: false, filePath: result.filePath, saved };
  });

  ipcMain.handle('meso:dialog:showOpenDialog', async (event, options) => {
    const opts = options && typeof options === 'object' ? options : {};
    const win = BrowserWindow.fromWebContents(event.sender);
    const dialogOptions = {
      title: typeof opts.title === 'string' && opts.title.trim() ? opts.title.slice(0, 120) : '导入存档',
      defaultPath: app.getPath('documents'),
      filters: sanitizeDialogFilters(opts.filters),
      properties: ['openFile']
    };

    const result = win
      ? await dialog.showOpenDialog(win, dialogOptions)
      : await dialog.showOpenDialog(dialogOptions);

    if (result.canceled || !Array.isArray(result.filePaths) || result.filePaths.length === 0) {
      return { canceled: true, filePaths: [], filePath: null, content: null };
    }

    const chosenPath = result.filePaths[0];
    let content = null;
    if (opts.readContent !== false) {
      const stat = await fs.promises.stat(chosenPath);
      if (stat.size > MAX_IMPORT_BYTES) {
        return {
          canceled: false,
          filePaths: result.filePaths,
          filePath: chosenPath,
          content: null,
          error: 'Selected file exceeds maximum import size (16 MB)'
        };
      }
      content = await fs.promises.readFile(chosenPath, 'utf8');
    }

    return {
      canceled: false,
      filePaths: result.filePaths,
      filePath: chosenPath,
      content
    };
  });

  // Steamworks stub IPC
  ipcMain.handle('meso:steam:isActive', () => steam.isSteamActive());
  ipcMain.handle('meso:steam:status', () => steam.getStatus());
  ipcMain.handle('meso:steam:unlockAchievement', (_event, id) => steam.unlockAchievement(id));
  ipcMain.handle('meso:steam:syncCloudSave', (_event, key, data) => steam.syncCloudSave(key, data));
  ipcMain.handle('meso:steam:readCloudSave', (_event, key) => steam.readCloudSave(key));
}

// ---------------------------------------------------------------------------
// Window Lifecycle
// ---------------------------------------------------------------------------

function resolveWindowIcon() {
  const candidates = process.platform === 'win32'
    ? [path.join(__dirname, 'assets', 'icon.ico'), path.join(__dirname, 'assets', 'icon.png')]
    : [path.join(__dirname, 'assets', 'icon.png')];
  for (const iconPath of candidates) {
    if (fs.existsSync(iconPath)) {
      return iconPath;
    }
  }
  return undefined;
}

function createWindow() {
  const winOpts = {
    width: 1366,
    height: 820,
    minWidth: 960,
    minHeight: 600,
    backgroundColor: '#070e11',
    title: '中生代演化',
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true
    }
  };

  const iconPath = resolveWindowIcon();
  if (iconPath) {
    winOpts.icon = iconPath;
  }

  const win = new BrowserWindow(winOpts);

  // Fullscreen keyboard shortcuts: F11 and Alt+Enter
  win.webContents.on('before-input-event', (event, input) => {
    if (input.type !== 'keyDown') return;
    const isF11 = input.key === 'F11' && !input.control && !input.alt && !input.meta;
    const isAltEnter = input.key === 'Enter' && input.alt && !input.control && !input.meta;
    if (isF11 || isAltEnter) {
      event.preventDefault();
      toggleWindowFullscreen(win);
    }
  });

  win.on('enter-full-screen', () => {
    if (!win.isDestroyed()) {
      win.webContents.send('meso:window:fullscreenChanged', true);
    }
  });

  win.on('leave-full-screen', () => {
    if (!win.isDestroyed()) {
      win.webContents.send('meso:window:fullscreenChanged', false);
    }
  });

  // Restrict external links to OS browser and block unintended top-level navigations
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (typeof url === 'string' && /^https?:\/\//i.test(url)) {
      shell.openExternal(url).catch(() => {});
    }
    return { action: 'deny' };
  });

  win.webContents.on('will-navigate', (event, url) => {
    if (typeof url !== 'string' || !url.startsWith(APP_SCHEME + '://' + APP_HOST + '/')) {
      event.preventDefault();
    }
  });

  if (app.isPackaged) {
    Menu.setApplicationMenu(null);
  }

  win.loadURL(APP_SCHEME + '://' + APP_HOST + '/index.html');
  return win;
}

app.whenReady().then(() => {
  steam.init(process.env.STEAM_APP_ID);
  registerAppProtocol();
  registerIpcHandlers();
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
