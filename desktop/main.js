const { app, BrowserWindow, Menu, protocol, net } = require('electron');
const path = require('path');
const { pathToFileURL } = require('url');

// Register custom app:// scheme as standard/secure so fetch('map/f00.bin'),
// WebAudio, Canvas, and localStorage work identically to http:// without opening a port.
protocol.registerSchemesAsPrivileged([
  {
    scheme: 'app',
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
  // Packaged build reads extraResources/game; dev run reads ../game
  if (app.isPackaged) {
    return path.join(process.resourcesPath, 'game');
  }
  return path.resolve(__dirname, '..', 'game');
}

function registerAppProtocol() {
  const gameRoot = getGameRoot();
  protocol.handle('app', (request) => {
    const u = new URL(request.url);
    let relPath = decodeURIComponent(u.pathname || '/');
    if (relPath === '/' || relPath === '') relPath = '/index.html';

    const resolved = path.resolve(gameRoot, '.' + relPath);
    // Prevent path traversal outside gameRoot
    if (!resolved.startsWith(gameRoot)) {
      return new Response('Forbidden', { status: 403 });
    }
    return net.fetch(pathToFileURL(resolved).toString());
  });
}

function createWindow() {
  const win = new BrowserWindow({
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
  });

  // Keep menu hidden in production; F11 fullscreen and DevTools shortcut still work in dev
  if (app.isPackaged) {
    Menu.setApplicationMenu(null);
  }

  win.loadURL('app://mesozoic/index.html');
}

app.whenReady().then(() => {
  registerAppProtocol();
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
