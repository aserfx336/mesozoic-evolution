// 诊断：整局跑到第几帧停、为什么停（phase / loopErr / 灭绝）
const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync(__dirname + '/../dist/中生代01.html', 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const noop = () => {}; const rafQ = []; const micro = [];
function deepEl() {
  const fn = function () { return deepEl(); }; const t = Object.assign(fn, {}); const cache = {};
  return new Proxy(t, { get(o, k) {
    if (Object.prototype.hasOwnProperty.call(o, k)) return o[k];
    if (k === Symbol.toPrimitive) return () => ''; if (k === 'toString') return () => '';
    if (k === 'length') return 0; if (k === 'valueOf') return () => 0; if (k === 'then') return undefined;
    if (k === 'querySelectorAll') return () => al(); if (k === 'querySelector') return () => deepEl();
    if (k === Symbol.iterator) return function* () {};
    if (typeof k === 'string') { if (!cache[k]) cache[k] = deepEl(); return cache[k]; }
    return undefined;
  }, set(o, k, v) { o[k] = v; return true; }, apply() { return deepEl(); }, has() { return true; } });
}
function al() { return new Proxy([], { get(t, k) {
  if (k === 'length') return 6; if (typeof k === 'string' && /^\d+$/.test(k)) return deepEl();
  if (k === 'forEach') return f => { for (let i = 0; i < 6; i++) f(deepEl(), i); }; return undefined;
} }); }
const sb = { document: deepEl(), console, setTimeout: f => { micro.push(f); return 0; }, clearTimeout: noop,
  setInterval: () => 0, clearInterval: noop, requestAnimationFrame: f => { rafQ.push(f); return rafQ.length; },
  cancelAnimationFrame: noop, devicePixelRatio: 2, atob: s => Buffer.from(s, 'base64').toString('binary'),
  DecompressionStream: undefined, URLSearchParams, performance: { now: () => Date.now() },
  navigator: { userAgent: 'node' }, location: { search: '?auto=2', href: 'file:///x.html' },
  localStorage: { getItem: () => null, setItem: noop }, addEventListener: noop, innerWidth: 1280, innerHeight: 800,
  fetch: () => Promise.reject(new Error('no fetch')) };
sb.document.fonts = { ready: { then: f => { micro.push(() => f()); return { catch: noop }; } } };
sb.window = sb; sb.globalThis = sb; sb.self = sb;
sb.Path2D = class { moveTo(){} lineTo(){} closePath(){} rect(){} arc(){} };
sb.document.createElement = () => deepEl(); sb.document.createElementNS = () => deepEl();
const qc = {}; sb.document.querySelector = s => (qc[s] || (qc[s] = deepEl()));
vm.runInContext(scripts.join('\n;\n'), vm.createContext(sb), { filename: 's.js', timeout: 60000 });

(async () => {
  for (let i = 0; i < 400 && (!sb.__probe || sb.__probe().phase !== 'play'); i++) {
    while (micro.length) { try { micro.shift()(); } catch (e) {} }
    for (let k = 0; k < 10; k++) { const f = rafQ.shift(); if (!f) break; f(performance.now()); }
    await new Promise(r => setImmediate(r));
  }
  const S = sb.__S;
  console.log('落地：区=' + S.regions.map(r => r.id + '@' + sb.__t(r.id).toFixed(1) + '℃ tf' + sb.__tf(r.id).toFixed(2)).join(' '));
  let cb = rafQ[rafQ.length - 1]; rafQ.length = 0; let t = performance.now();
  for (let i = 0; i < 600 && cb; i++) {
    t += 16.7; cb(t);
    while (micro.length) { try { micro.shift()(); } catch (e) {} }
    cb = rafQ[rafQ.length - 1]; rafQ.length = 0;
    if (i % 50 === 0 || !cb) {
      const p = sb.__probe();
      console.log('帧 ' + i + '  ma=' + p.ma + ' phase=' + p.phase + ' 区=' + p.regions.length +
        ' N=' + p.n + ' err=' + JSON.stringify(sb.__loopErr()));
    }
  }
})();
