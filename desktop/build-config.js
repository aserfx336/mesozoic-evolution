'use strict';

/**
 * Dynamic electron-builder configuration wrapper.
 *
 * Reads base configuration from desktop/package.json ("build") and conditionally
 * attaches desktop/assets/icon.ico and desktop/assets/icon.png only when present,
 * so builds succeed cleanly both before and after art-assets icons are merged.
 */

const fs = require('fs');
const path = require('path');
const pkg = require('./package.json');

const config = JSON.parse(JSON.stringify(pkg.build || {}));
const assetsDir = path.join(__dirname, 'assets');
const icoPath = path.join(assetsDir, 'icon.ico');
const pngPath = path.join(assetsDir, 'icon.png');

if (fs.existsSync(assetsDir)) {
  config.files = Array.isArray(config.files) ? config.files.slice() : [];
  if (!config.files.includes('assets/**/*')) {
    config.files.push('assets/**/*');
  }
}

if (fs.existsSync(icoPath)) {
  config.win = Object.assign({}, config.win, { icon: 'assets/icon.ico' });
}

// Avoid electron-builder winCodeSign 7z darwin-symlink privilege failures on
// non-elevated Windows machines unless code signing is explicitly configured.
const enableWinSign = Boolean(
  process.env.CSC_LINK ||
  process.env.WIN_CSC_LINK ||
  process.env.ELECTRON_WIN_SIGN === '1'
);
config.win = Object.assign({ signAndEditExecutable: enableWinSign }, config.win);

if (fs.existsSync(pngPath)) {
  config.mac = Object.assign({}, config.mac, { icon: 'assets/icon.png' });
  config.linux = Object.assign({}, config.linux, { icon: 'assets/icon.png' });
}

module.exports = config;
