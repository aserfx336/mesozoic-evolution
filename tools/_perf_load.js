// 后期负载：跳到 90 Ma、拿满节点、6 区，然后按 rAF 帧推进，量每帧耗时。
// 用法：node tools/_perf_load.js [frame数] [speed]
const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync(process.argv[5] || (__dirname + '/../dist/中生代01.html'), 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const noop = () => {}; const rafQ = []; const micro = [];
function deepEl() {
  const fn = function () { return deepEl(); }; const t = Object.assign(fn, {}); const cache = {};
  return new Proxy(t, {
    get(o, k) {
      if (Object.prototype.hasOwnProperty.call(o, k)) return o[k];
      if (k === Symbol.toPrimitive) return () => ''; if (k === 'toString') return () => '';
      if (k === 'length') return 0; if (k === 'valueOf') return () => 0; if (k === 'then') return undefined;
      if (k === 'querySelectorAll') return () => al(); if (k === 'querySelector') return () => deepEl();
      if (k === Symbol.iterator) return function* () {};
      if (typeof k === 'string') { if (!cache[k]) cache[k] = deepEl(); return cache[k]; }
      return undefined;
    },
    set(o, k, v) { o[k] = v; return true; }, apply() { return deepEl(); }, has() { return true; },
  });
}
function al() {
  return new Proxy([], { get(t, k) {
    if (k === 'length') return 6;
    if (typeof k === 'string' && /^\d+$/.test(k)) return deepEl();
    if (k === 'forEach') return f => { for (let i = 0; i < 6; i++) f(deepEl(), i); };
    return undefined;
  } });
}
const sb = { document: deepEl(), console, setTimeout: f => { micro.push(f); return 0; }, clearTimeout: noop,
  setInterval: () => 0, clearInterval: noop, requestAnimationFrame: f => { rafQ.push(f); return rafQ.length; },
  cancelAnimationFrame: noop, devicePixelRatio: 3, atob: s => Buffer.from(s, 'base64').toString('binary'),
  DecompressionStream: undefined, URLSearchParams,
  performance: { now: () => Number(process.hrtime.bigint() / 1000n) / 1000 },
  navigator: { userAgent: 'node' }, location: { search: '?auto=2', href: 'file:///x.html' },
  localStorage: { getItem: () => null, setItem: noop }, addEventListener: noop, innerWidth: 390, innerHeight: 844,
  fetch: () => Promise.reject(new Error('no fetch')) };
sb.document.fonts = { ready: { then: f => { micro.push(() => f()); return { catch: noop }; } } };
sb.window = sb; sb.globalThis = sb; sb.self = sb;
sb.Path2D = class { moveTo(){} lineTo(){} closePath(){} rect(){} arc(){} };
sb.document.createElement = () => deepEl(); sb.document.createElementNS = () => deepEl();
const qc = {}; sb.document.querySelector = s => (qc[s] || (qc[s] = deepEl()));
vm.runInContext(scripts.join('\n;\n'), vm.createContext(sb), { filename: 's.js', timeout: 60000 });
let t = sb.performance.now();
const NODES = JSON.parse(fs.readFileSync(__dirname + '/../data/nodes_v103.json', 'utf8')).nodes;

(async () => {
  for (let i = 0; i < 400 && (!sb.__probe || sb.__probe().phase !== 'play'); i++) {
    while (micro.length) { try { micro.shift()(); } catch (e) {} }
    for (let k = 0; k < 10; k++) { const f = rafQ.shift(); if (!f) break; t += 16.7; f(t); }
    await new Promise(r => setImmediate(r));
  }
  sb.__jump(90);
  const S = sb.__S;
  const ALL = process.argv[3] === 'half' ? NODES.slice(0, Math.floor(NODES.length / 2)) : NODES;
  for (const n of ALL) S.owned.add(n.id);
  const ids = sb.__rids();
  S.regions.length = 0;
  for (let i = 0; i < Math.min(6, ids.length); i++)
    S.regions.push({ id: ids[i], N: 1e5, B: 1e5, share: 0.5, _domT: 0 });
  S.speed = Number(process.argv[2] || 4);
  sb.__diet();
  // loop 自己会重排 rAF，所以取队列最后一个当驱动
  let cb = rafQ[rafQ.length - 1];
  rafQ.length = 0;
  if (!cb) { console.log('!! 没有待执行的帧'); return; }
  const N = Number(process.argv[4] || 300);
  let worst = 0, tot = 0;
  for (let i = 0; i < N; i++) {
    t += 16.7;
    const t0 = sb.performance.now();
    cb(t);
    const dt = sb.performance.now() - t0;
    while (micro.length) { try { micro.shift()(); } catch (e) {} }
    tot += dt; if (dt > worst) worst = dt;
    cb = rafQ[rafQ.length - 1]; rafQ.length = 0;
    if (!cb) { console.log('!! 第 ' + i + ' 帧后断了'); break; }
  }
  console.log('owned=' + S.owned.size + '  区=' + S.regions.length + '  speed=' + S.speed +
    '  帧数=' + N + '  平均 ' + (tot / N).toFixed(2) + ' ms/帧  最差 ' + worst.toFixed(1) + ' ms');
})();
