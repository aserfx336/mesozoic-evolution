// 冒烟测试：用极简 DOM 桩把单文件里的三段脚本跑起来，再手动喂几帧。
// 只为抓「白屏 / 启动期异常 / 主循环里引用未定义」，不验证画面。
const fs = require('fs');
const vm = require('vm');

const html = fs.readFileSync(process.argv[2] || 'dist/中生代01.html', 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
if (!scripts.length) { console.error('没找到内联脚本'); process.exit(1); }

const noop = () => {};
const rafQ = [];
const micro = [];

/** 深代理元素：任何属性都能读；未知属性给空函数，写入照收。 */
function deepEl() {
  // 目标是个**函数**：既能当元素（有 .style/.textContent），也能被调用
  // （insertAdjacentHTML、appendChild…），省得一个个补方法。
  const fn = function () { return deepEl(); };
  const t = Object.assign(fn, {});
  const cache = {};
  return new Proxy(t, {
    get(o, k) {
      // 不能用 `k in o`：下面的 has() 恒真，会把一切都判成「有」
      if (Object.prototype.hasOwnProperty.call(o, k)) return o[k];
      if (k === Symbol.toPrimitive) return () => '';
      if (k === 'toString') return () => '';
      if (k === 'length') return 0;
      if (k === 'valueOf') return () => 0;
      if (k === 'then') return undefined;          // 别被当成 thenable
      if (k === 'querySelectorAll') return () => arrayLike();
      if (k === 'querySelector') return () => deepEl();
      if (k === Symbol.iterator) return function* () {};
      if (typeof k === 'string') {
        if (!cache[k]) cache[k] = deepEl();
        return cache[k];
      }
      return undefined;
    },
    set(o, k, v) { o[k] = v; return true; },
    apply() { return deepEl(); },
    has() { return true; },
  });
}
function arrayLike() {
  return new Proxy([], {
    get(t, k) {
      if (k === 'length') return 6;
      if (typeof k === 'string' && /^\d+$/.test(k)) return deepEl();
      if (k === 'forEach') return f => { for (let i = 0; i < 6; i++) f(deepEl(), i); };
      if (k === 'map') return f => [0, 1, 2, 3, 4, 5].map(i => f(deepEl(), i));
      if (k === Symbol.iterator) return function* () { for (let i = 0; i < 6; i++) yield deepEl(); };
      return undefined;
    },
  });
}

const sandbox = {
  document: deepEl(),
  console,
  setTimeout: (f) => { micro.push(f); return 0; },
  clearTimeout: noop, setInterval: () => 0, clearInterval: noop,
  requestAnimationFrame: (f) => { rafQ.push(f); return rafQ.length; },
  cancelAnimationFrame: noop,
  devicePixelRatio: 1,
  atob: (s) => Buffer.from(s, 'base64').toString('binary'),
  DecompressionStream: undefined,
  URLSearchParams,
  performance: { now: () => Date.now() },
  navigator: { userAgent: 'node' },
  // ?auto=2 直接开局：这样 boot() 末尾会 startAt()，主循环才会跑起来
  location: { search: '?auto=2', href: 'file:///x.html' },
  localStorage: { getItem: () => null, setItem: noop },
  addEventListener: noop,
  innerWidth: 1200, innerHeight: 700,
  fetch: () => Promise.reject(new Error('不该走 fetch（单文件应全部内嵌）')),
};
// 字体就绪回调（2026-11-18 新增 @font-face 后 game.js 会等 document.fonts.ready）
sandbox.document.fonts = { ready: { then: f => { micro.push(() => f()); return { catch: noop }; } } };
sandbox.window = sandbox;
sandbox.globalThis = sandbox;
sandbox.self = sandbox;
// 让 deepEl 里的 document 也能 createElement
// Path2D：底图把岸线建成一条路径复用（clip / 描边共四次）。桩里只需要
// 记住"路径被调用过"，所以任何绘制方法都当空操作——真正绘制的部分在 deepEl 里。
sandbox.Path2D = class Path2D {
  constructor(/* 另一条路径 */) {}
  moveTo() {} lineTo() {} closePath() {} rect() {} arc() {}
};
sandbox.document.createElement = () => deepEl();
sandbox.document.createElementNS = () => deepEl();

// querySelector 按选择器缓存：否则每次拿到新桩，读不回 #dbg、也拿不到 #spdseg.onclick
const qcache = {};
sandbox.document.querySelector = (sel) => (qcache[sel] || (qcache[sel] = deepEl()));

const context = vm.createContext(sandbox);
try {
  vm.runInContext(scripts.join('\n;\n'), context, { filename: 'standalone.js', timeout: 60000 });
  console.log('① 三段脚本执行完成（无同步异常）');
} catch (e) {
  console.error('① 脚本抛异常：', e && e.stack ? e.stack.split('\n').slice(0, 6).join('\n') : e);
  process.exit(2);
}

let t = sandbox.performance.now();   // 与 lastT 同源，否则算出来是负的 dt
let frames = 0;
let idle = 0;
const LIMIT = parseInt(process.env.FRAMES || '6', 10);
// SPEED_AT：在第几帧点击 4×（0 表示不切档）。设了它就顺带量一下「档位有没有生效」。
const SPEED_AT = parseInt(process.env.SPEED_AT || '0', 10);
let maA = null, maB = null, frameA = 0;

function maNow() {
  const s = String(sandbox.document.querySelector('#dbg').textContent || '');
  const m = s.match(/([\d.]+)Ma/);
  return m ? parseFloat(m[1]) : null;
}
function clickSpeed(v) {
  const seg = sandbox.document.querySelector('#spdseg');
  if (typeof seg.onclick !== 'function') { console.log('!! #spdseg.onclick 没绑上'); return; }
  seg.onclick({ target: { closest: () => ({ dataset: { sp: String(v) } }) } });
  console.log('④ 切到 ' + v + '×');
}

function pump() {
  while (micro.length) { try { micro.shift()(); } catch (e) { /* 微任务里的桩噪声忽略 */ } }
  if (frames >= LIMIT) {
    console.log('③ 主循环 ' + frames + ' 帧无异常 —— 启动路径通过');
    {
      const dm = maB - maA, df = frames - frameA;
      console.log('⑤ ' + df + ' 帧里年代走了 ' + dm.toFixed(2) + ' Myr'
        + '（' + (dm / df * 1000).toFixed(3) + ' Myr / 千帧）');
    }
    return;
  }
  if (!rafQ.length) {
    // boot() 里还有 await 链，给它几十个 tick；一直空才是真没起来
    if (idle++ < 200) { setImmediate(pump); return; }
    console.log('③ 主循环没有跑起来（rAF 队列一直为空）');
    return;
  }
  const f = rafQ.shift();
  t += 16.7; frames++;
  if (frames === 20) { maA = maNow(); frameA = frames; }
  if (SPEED_AT && frames === SPEED_AT) clickSpeed(4);
  try {
    f(t);
    if (frames % 60 === 0 || frames <= 2) console.log('② 第 ' + frames + ' 帧 ok');
  } catch (e) {
    console.error('② 第 ' + frames + ' 帧异常：', e && e.stack ? e.stack.split('\n').slice(0, 5).join('\n') : e);
    process.exit(3);
  }
  if (frames === LIMIT) maB = maNow();
  setImmediate(pump);
}
setImmediate(pump);
