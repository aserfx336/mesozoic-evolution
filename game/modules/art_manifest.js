/* Mesozoic Evolution - Missing Art Assets Manifest Module
 * Registers the 17 civilization node silhouette icons and 4 crisis 3:1
 * illustrations through window.MESO_API without touching game/game.js.
 */
(function (root) {
  'use strict';

  const VERSION = '1.0.0';

  const CIV_NODE_IDS = Object.freeze([
    '工具使用',
    '火种保存',
    '社会学习',
    '语言',
    '熟食',
    '叙事',
    '文化累积',
    '艺术与葬仪',
    '定居',
    '驯化',
    '冶炼',
    '计数与记录',
    '天象观测',
    '行星防御',
    '深空拦截',
    '计算体',
    '飞升'
  ]);

  const CRISIS_EV_PICS = Object.freeze({
    ete: 'ete',
    toae: 'toae',
    jkle: 'jkle',
    oae2: 'oae2'
  });

  let applied = false;

  function applyManifest(api) {
    const target = api || (root && root.MESO_API);
    if (!target) return false;
    if (typeof target.registerExtraNodeBgs === 'function') {
      target.registerExtraNodeBgs(CIV_NODE_IDS.slice());
    }
    if (typeof target.registerExtraEvPics === 'function') {
      target.registerExtraEvPics(Object.assign({}, CRISIS_EV_PICS));
    }
    applied = true;
    return true;
  }

  const manifestApi = {
    version: VERSION,
    civNodeIds: CIV_NODE_IDS,
    crisisEvPics: CRISIS_EV_PICS,
    apply: applyManifest,
    isApplied: function () {
      return applied;
    }
  };

  if (root) {
    root.MESO_ART_MANIFEST = manifestApi;
  }

  // Apply immediately if game.js has already exposed MESO_API
  if (root && root.MESO_API) {
    applyManifest(root.MESO_API);
  }

  // Also bind to game:init in case this module loads before game.js
  if (root && root.MESO_BUS && typeof root.MESO_BUS.on === 'function') {
    root.MESO_BUS.on('game:init', function () {
      applyManifest(root.MESO_API);
    });
  }

  if (root && root.MESO_MODULES && typeof root.MESO_MODULES.register === 'function') {
    root.MESO_MODULES.register('art-manifest', manifestApi);
  }
})(typeof window !== 'undefined' ? window : globalThis);
