// 数值校验器：把 traits.csv 的形态性状换算成生态参数，并对若干形态型做平衡对比
// 用法: node tools/balance.js
const fs = require('fs');
const path = require('path');

const CSV = path.join(__dirname, '..', 'data', 'traits.csv');
const raw = fs.readFileSync(CSV, 'utf8').replace(/^\uFEFF/, '').split(/\r?\n/);
const head = raw[0].split(',');
const rows = raw.slice(1).filter(l => l.trim()).map(l => {
  // 简单 CSV 解析（note 字段可能含逗号，取前 17 列 + 剩余合并）
  const parts = l.split(',');
  const obj = {};
  head.forEach((h, i) => { obj[h.trim()] = (parts[i] || '').trim(); });
  return obj;
});
const byId = {};
rows.forEach(r => byId[+r.id] = r);

/* ============ 核心换算：形态 → 生态 ============ */
function derive(nodeIds, opts = {}) {
  const nodes = nodeIds.map(id => byId[id]).filter(Boolean);
  const sum = k => nodes.reduce((s, n) => s + (parseFloat(n[k]) || 0), 0);
  const tags = new Set(nodes.map(n => n.tag).filter(Boolean));

  // 1. 体重：开局 0.8 kg，每个体型节点 +0.10~0.25 个数量级
  const logM = Math.log10(opts.baseMass || 0.8) + sum('size');
  let M = Math.min(80000, Math.max(0.3, Math.pow(10, logM)));

  // 2. 代谢：外温 0.30 / 巨型恒温 0.55 / 内温 1.00
  const insulated = tags.has('fur') || tags.has('feather');
  const aerobic = tags.has('airsac');
  const endotherm = insulated && aerobic;
  let kMeta = endotherm ? 1.0 : (M > 2000 ? 0.55 : 0.30);
  const FMR = 0.084 * Math.pow(M, 0.75) * kMeta;          // kg 干物质/日

  // 3. 内禀增长率（每回合）
  const r = Math.min(1.6, Math.max(0.18, 1.55 * Math.pow(M, -0.22) * (1 + sum('r') * 1.2)));

  // 4. 食性宽度 / 取食高度 / 武器化 / 防御
  const B = Math.min(0.60, 0.06 + sum('width'));
  const reach = 0.5 + sum('reach');                        // 米
  const W = Math.min(1.6, sum('weapon') + 0.15 * Math.log10(Math.max(1, M)));
  const def = Math.min(0.80, sum('resist') * 0.8);
  const Ttol = Math.min(26, 6 + sum('temp'));              // ±°C
  const O2 = Math.min(1, 0.30 + sum('o2'));
  const loco = 1 + sum('loco');
  const disp = Math.min(3, 1 + Math.floor(loco / 0.6));     // 扩散格数

  // 5. 承载量：单元 = 3.9e6 km²，NPP 9 t/km²/yr
  const P = (opts.area || 3.9e6) * (opts.npp || 9) * 1000;  // kg 干物质/年
  const diet = opts.diet === undefined ? 0.1 : opts.diet;
  const Elevel = diet < 0.5 ? 0.1 * P : 0.1 * 0.1 * P;      // 10% 定律
  const K = Elevel / (365 * FMR);                            // 个体数
  const bioT = K * M / 1000;                                 // 吨

  // 6. 灾变风险
  const nMass = Math.min(1, Math.max(0, (Math.log10(M) - 0) / 3));
  const risk = Math.max(0.18, Math.min(1.6,
    0.06 + 0.45 * nMass - 0.30 * B
    - (tags.has('fly') ? 0.10 : 0)
    - (tags.has('hide') ? 0.06 : 0)
    + (M > 2000 ? 0.10 : 0)));

  return {
    ids: nodeIds, cost: nodes.reduce((s, n) => s + (+n.cost || 0), 0),
    M, FMR, r, B, reach, W, def, Ttol, O2, loco, disp, K, bioT, risk,
    endotherm: endotherm ? '内温' : (M > 2000 ? '巨型恒温' : '外温'),
    tags: [...tags].join('/'),
  };
}

/* ============ 形态型（给目标节点，自动补齐前置） ============ */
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

const ARCH = [
  { name: '蜥脚型', diet: 0.06, targets: [7, 19, 62, 63] },
  { name: '兽脚大型', diet: 0.95, targets: [3, 31, 55, 67, 20] },
  { name: '甲龙型', diet: 0.08, targets: [3, 8, 17, 18, 30] },
  { name: '鸟型', diet: 0.55, targets: [6, 39, 40, 15, 35] },
  { name: '鱼龙型', diet: 0.90, targets: [2, 61, 29] },
  { name: '小型杂食', diet: 0.50, targets: [32, 35, 65] },
];
ARCH.forEach(a => a.ids = expand(a.targets));

/* ============ 树结构校验 ============ */
function checkPath(name, ids) {
  const set = new Set(ids);
  for (const id of ids) {
    const n = byId[id];
    if (!n) return `${name}: 节点 ${id} 不存在`;
    const prev = n.prev.split('|').filter(x => x && x !== '-1').map(Number);
    if (prev.length && !prev.some(p => set.has(p)))
      return `${name}: 节点 ${id}(${n.name}) 缺少前置 ${prev.join('/')}`;
  }
  return null;
}

/* ============ EP 预算 ============ */
function epBudget() {
  return {
    基础: 60 * 1,
    生物量里程碑: 8 * 2,
    新单元: Math.floor(40 / 3),
    灾变幸存: 4 * 3,
    新营养级: 3 * 2,
  };
}

/* ============ 输出 ============ */
const pad = (s, n) => {
  const w = [...String(s)].reduce((a, c) => a + (c.charCodeAt(0) > 127 ? 2 : 1), 0);
  return String(s) + ' '.repeat(Math.max(0, n - w));
};
const f = (n, d = 1) => Number(n).toFixed(d);

console.log('=== 性状表 ===');
console.log(`节点 ${rows.length} · 总成本 ${rows.reduce((s, r) => s + (+r.cost || 0), 0)} DNA · 分叉点 ${rows.filter(r => r.fork).length}`);

console.log('\n=== 路径合法性 ===');
let bad = 0;
ARCH.forEach(a => { const e = checkPath(a.name, a.ids); if (e) { console.log('  ✗ ' + e); bad++; } });
console.log(bad ? `  共 ${bad} 条路径有问题` : '  全部合法');

console.log('\n=== 食性约束（req） ===');
rows.filter(r => r.req).forEach(r => console.log(`  ${pad(r.name, 6)} ${r.req}   ${r.note}`));

console.log('\n=== 形态型对比（单元 3.9e6 km²，NPP 9 t/km²/yr）===');
console.log(pad('形态型', 12) + pad('EP', 5) + pad('体重', 10) + pad('代谢', 12) + pad('r/回合', 8)
  + pad('食宽', 7) + pad('取食高', 8) + pad('战力', 6) + pad('扩散', 6) + pad('K(个体)', 12) + pad('生物量t', 12) + pad('风险', 6) + '热策略');
for (const a of ARCH) {
  const d = derive(a.ids, { diet: a.diet });
  console.log(
    pad(a.name, 12) + pad(d.cost, 5)
    + pad(d.M >= 1000 ? f(d.M / 1000) + ' t' : f(d.M) + ' kg', 10)
    + pad(f(d.FMR) + ' kg/d', 12) + pad(f(d.r, 2), 8)
    + pad(f(d.B, 2), 7) + pad(f(d.reach) + ' m', 8) + pad(f(d.W, 2), 6)
    + pad(d.disp, 6) + pad(Math.round(d.K).toLocaleString(), 12)
    + pad(Math.round(d.bioT).toLocaleString(), 12) + pad(f(d.risk, 2), 6) + d.endotherm
  );
}

console.log('\n=== EP 预算 ===');
const budget = epBudget();
const total = Object.values(budget).reduce((a, b) => a + b, 0);
Object.entries(budget).forEach(([k, v]) => console.log(`  ${pad(k, 12)}${v}`));
console.log(`  合计 ${total} EP · 全树 452 → 可购买 ${(total / 452 * 100).toFixed(0)}%`);
console.log(`  一条完整主线（约 12 节点）≈ ${ARCH[0].ids.reduce((s, i) => s + (+byId[i].cost || 0), 0)}~${ARCH[1].ids.reduce((s, i) => s + (+byId[i].cost || 0), 0)} EP`);

console.log('\n=== 增长稳定性（单单元，起始 1% K）===');
for (const a of ARCH) {
  const d = derive(a.ids, { diet: a.diet });
  let N = d.K * 0.01, seq = [];
  for (let t = 0; t < 8; t++) {
    // 闭式解：N(t) = K / (1 + ((K-N0)/N0)·e^(-r·dt))，任意 r·dt 都稳定
    N = d.K / (1 + ((d.K - N) / N) * Math.exp(-d.r * 1.5));
    seq.push(Math.round(N));
  }
  console.log(`  ${pad(a.name, 10)}${seq.join(' → ')}   (K=${Math.round(d.K).toLocaleString()})`);
}
