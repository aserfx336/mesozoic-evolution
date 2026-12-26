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

// When signAndEditExecutable is false (non-elevated Windows without winCodeSign),
// embed desktop/assets/icon.ico into the built Windows .exe PE icon group using
// resedit (already bundled with electron-builder) so Windows Explorer displays
// the real game icon without requiring winCodeSign symlink privileges.
if (fs.existsSync(icoPath) && !enableWinSign) {
  config.afterPack = async function embedWindowsIcon(context) {
    if (!context || context.electronPlatformName !== 'win32') return;
    const productName = (context.packager && context.packager.appInfo && context.packager.appInfo.productFilename) ||
      (pkg.build && pkg.build.productName) || 'MesozoicEvolution';
    const exePath = path.join(context.appOutDir, productName + '.exe');
    if (!fs.existsSync(exePath)) return;
    let ResEdit;
    try {
      ResEdit = require('resedit');
    } catch (_) {
      return;
    }
    const exeData = fs.readFileSync(exePath);
    const exe = ResEdit.NtExecutable.from(exeData, { ignoreCert: true });
    const res = ResEdit.NtExecutableResource.from(exe);
    const iconFile = ResEdit.Data.IconFile.from(fs.readFileSync(icoPath));
    const groups = ResEdit.Resource.IconGroupEntry.fromEntries(res.entries);
    const iconId = (groups && groups.length && groups[0].id) ? groups[0].id : 1;
    const lang = (groups && groups.length && groups[0].lang != null) ? groups[0].lang : 1033;
    ResEdit.Resource.IconGroupEntry.replaceIconsForResource(
      res.entries,
      iconId,
      lang,
      iconFile.icons.map((item) => item.data)
    );
    res.outputResource(exe);
    const outBuf = Buffer.from(exe.generate());
    fs.writeFileSync(exePath, outBuf);
    console.log('  • embedded Windows PE icon from assets/icon.ico into', path.basename(exePath));
  };
}

module.exports = config;
