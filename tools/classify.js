// 分类器 + 食性推导：把形态性状向量映射到主龙类分支与实际肉食占比
// 用法: node tools/classify.js
const fs = require('fs');
const path = require('path');

const DATA = path.join(__dirname, '..', 'data');
function readCsv(name) {
  const raw = fs.readFileSync(path.join(DATA, name), 'utf8').replace(/^\uFEFF/, '').split(/\r?\n/).filter(l => l.trim());
  const head = raw[0].split(',');
  return raw.slice(1).map(line => {
    // 处理引号内的逗号
    const parts = []; let cur = '', q = false;
    for (const ch of line) {
      if (ch === '"') { q = !q; continue; }
      if (ch === ',' && !q) { parts.push(cur); cur = ''; continue; }
      cur += ch;
    }
    parts.push(cur);
    const o = {};
    head.forEach((h, i) => o[h.trim()] = (parts[i] || '').trim());
    return o;
  });
}

const traits = readCsv('traits.csv');
const byId = {}; traits.forEach(t => byId[+t.id] = t);
const clades = readCsv('archosaur_clades.csv');
const cladeById = {}; clades.forEach(c => cladeById[+c.id] = c);

/* ---------- 树的深度 ---------- */
function depth(c) { return c.parent === '0' ? 1 : 1 + depth(cladeById[+c.parent]); }
clades.forEach(c => c.depth = depth(c));

/* ---------- 展开前置 ---------- */
function expand(targets) {
  const set = new Set();
  const walk = id => {
    if (set.has(id) || !byId[id]) return;
    set.add(id);
    byId[id].prev.split('|').filter(x => x && x !== '-1').forEach(p => walk(+p));
  };
  targets.forEach(walk);
  return [...set].sort((a, b) => a - b);
}

/* ---------- 食性推导（牙齿 + 颌部） ---------- */
function dietIndex(ids) {
  const has = id => ids.includes(id) ? 1 : 0;
  const serr = has(67);                       // 锯齿状侧扁齿
  const teeth = has(62);                      // 齿列出现
  const jawPow = has(54) + has(69) + has(71); // 颌骨加固 + 撕咬速度
  const battery = has(63) + has(64);          // 上下颚咬合面 / 齿列
  const beak = has(68);                       // 角质喙
  const gut = has(7) + has(8);                // 发酵腔（拉长/加宽躯体）
  const neck = has(11) + has(19);             // 高位取食
  const plate = has(17) + has(18);            // 骨板/甲
  const claws = has(37) + has(38) + has(42);  // 捕食爪

  const conical = has(61) && teeth;            // 长吻 + 密集锥形齿：鱼食/广义肉食
  const raw = 1.35 * serr + 0.90 * conical + 0.70 * jawPow + 0.45 * claws + 0.15 * teeth
    - 1.40 * battery - 0.90 * beak - 1.20 * gut - 0.50 * neck - 0.30 * plate - 0.20 * has(18);
  let d = 0.02 + 0.96 / (1 + Math.exp(-raw));

  // 无齿又无喙 → 只能取食软组织/小型猎物，判定为不可确定，压到中间值
  let note = '';
  if (!teeth && !beak) { d = Math.min(d, 0.45); note = '无齿无喙，取食方式无法从硬组织判定'; }
  if (serr) note = '锯齿状侧扁齿：典型肉食';
  else if (battery >= 2) note = '上下颌咬合面（齿列）：典型植食处理';
  else if (beak && battery === 1) note = '喙 + 单列齿：混合取食';
  else if (beak) note = '角质喙，可能取食植物/卵/无脊椎动物';

  // 食性宽度：异齿程度 + 颌部多功能性
  const B = Math.max(0.06, Math.min(0.60,
    0.10 + 0.10 * teeth + 0.07 * has(63) + 0.07 * has(64) + 0.06 * beak - 0.06 * serr));

  return { d, B, note, terms: { serr, teeth, jawPow, battery, beak, gut, neck, plate, claws } };
}

/* ---------- 分类：满足硬门槛且最深的节点 ---------- */
function satisfies(clade, ids) {
  if (!clade.hard) return true;
  return clade.hard.split('|').every(tok => {
    const neg = tok.startsWith('!');
    const id = +(neg ? tok.slice(1) : tok);
    if (!byId[id]) return true;
    return neg ? !ids.includes(id) : ids.includes(id);
  });
}
function softScore(clade, ids) {
  if (!clade.soft) return 0;
  let s = 0;
  clade.soft.split(';').forEach(tok => {
    const [id, w] = tok.split(':').map(Number);
    if (ids.includes(id)) s += (w || 0);
  });
  return s;
}
function ancestorsOk(clade, ids) {
  let c = clade;
  while (c && c.parent !== '0') {
    if (!satisfies(c, ids)) return false;
    c = cladeById[+c.parent];
  }
  return true;
}

function classify(ids) {
  // 自顶向下逐层判定：只在当前节点的子节点里比较，避免跨支泄漏
  let cur = cladeById[1];
  const path = [cur];
  let margins = [], hardTotal = 0;

  while (true) {
    const kids = clades.filter(c => +c.parent === +cur.id);
    const scored = kids
      .filter(k => satisfies(k, ids))
      .map(k => ({ k, s: softScore(k, ids), h: (k.hard || '').split('|').filter(Boolean).length }))
      .sort((a, b) => b.s - a.s || b.h - a.h);
    if (!scored.length) break;

    const top = scored[0], second = scored[1] ? scored[1].s : 0;
    const strongHard = top.h >= 2;
    if (!(top.s >= 1 || strongHard)) break;

    margins.push(Math.max(0, (top.s - second) / (top.s + second + 1)));
    hardTotal += top.h;
    cur = top.k;
    path.push(cur);
  }

  const avg = margins.length ? margins.reduce((a, b) => a + b, 0) / margins.length : 0;
  const conf = Math.max(0.25, Math.min(0.97, 0.42 + 0.38 * avg + Math.min(0.18, 0.03 * hardTotal)));
  return { path, leaf: cur, conf, margins };
}

/* ---------- 形态型 ---------- */
const ARCH = [
  { name: '蜥脚型', diet: 0.06, targets: [6, 7, 19, 62, 63] },
  { name: '兽脚大型', diet: 0.95, targets: [6, 3, 31, 55, 67, 20] },
  { name: '甲龙型', diet: 0.08, targets: [6, 3, 8, 17, 18, 22, 30, 62, 63, 64] },
  { name: '鸟型', diet: 0.55, targets: [6, 39, 40, 15, 35] },
  { name: '海生鳄型', diet: 0.90, targets: [61, 29, 62] },
  { name: '小型杂食', diet: 0.50, targets: [32, 35, 65, 62] },
  { name: '剑龙型', diet: 0.08, targets: [6, 13, 17, 19, 62, 63, 64] },
  { name: '鸭嘴龙型', diet: 0.10, targets: [6, 8, 63, 64, 68, 62] },
  { name: '驰龙型', diet: 0.90, targets: [6, 15, 37, 38, 39, 62] },
  { name: '似鸟龙型', diet: 0.40, targets: [6, 68, 34, 44, 62] },
];
const BASELINE = [1, 9];   // 骨骼 + 脊椎：基干主龙类共有，开局免费获得
ARCH.forEach(a => a.ids = expand([...BASELINE, ...a.targets]));

/* ---------- 输出 ---------- */
const pad = (s, n) => {
  const w = [...String(s)].reduce((a, c) => a + (c.charCodeAt(0) > 127 ? 2 : 1), 0);
  return String(s) + ' '.repeat(Math.max(0, n - w));
};
const f = (n, d = 2) => Number(n).toFixed(d);

console.log('=== 分类 + 食性推导 ===\n');
for (const a of ARCH) {
  const r = classify(a.ids);
  const dd = dietIndex(a.ids);
  const label = dd.d < 0.20 ? '植食' : dd.d < 0.40 ? '偏植食' : dd.d < 0.60 ? '杂食' : dd.d < 0.80 ? '偏肉食' : '肉食';
  console.log(`【${a.name}】 EP ${a.ids.reduce((s, i) => s + (+byId[i].cost), 0)} · 节点 ${a.ids.length}`);
  console.log('  分类: ' + (r.path.length ? r.path.map(c => c.name).join(' → ') : '无法归类'));
  console.log(`  置信度 ${(r.conf * 100).toFixed(0)}% · 判定步数 ${r.path.length - 1}`);
  console.log(`  食性: 肉食占比 ${f(dd.d)} → ${label} · 食性宽度 ${f(dd.B)}`);
  console.log(`  依据: ${dd.note}`);
  console.log('');
}

/* ---------- 食性轨迹：从广义主龙类出发，逐个点牙齿/颌部节点 ---------- */
console.log('=== 食性轨迹：同样是"长牙的主龙类"，点什么就变成什么 ===');
const steps = [
  { label: '基线（骨骼+脊椎+嘴+牙齿）', add: [1, 9, 53, 56, 62] },
  { label: '+ 锐化牙齿（锯齿·侧扁）', add: [67] },
  { label: '+ 上颚 + 下颚（咬合面）', add: [63, 64] },
  { label: '+ 喙状变形', add: [68] },
  { label: '+ 加宽躯体（发酵腔）', add: [8] },
];
let acc = [];
for (const st of steps) {
  acc = [...new Set([...acc, ...st.add])];
  const d = dietIndex(acc);
  const kind = d.d < 0.20 ? '植食' : d.d < 0.40 ? '偏植食' : d.d < 0.60 ? '杂食' : d.d < 0.80 ? '偏肉食' : '肉食';
  console.log(`  ${pad(st.label, 30)} 肉食占比 ${f(d.d)} → ${kind}`);
}
console.log('\n  反向：从肉食臂上退回植食，必须同时具备咬合面 + 发酵腔 + 高位取食');
const back = [1, 9, 53, 56, 62, 63, 64, 7, 19];
console.log(`  咬合面 + 加长躯体 + 加长脖子 → ${f(dietIndex(back).d)}`);
