const { parseGlb } = require('./glb');
const f = process.argv[2] || 'assets/glb/Trex.glb';
const g = parseGlb(f);
const j = g.json;
const a = j.animations.find(x => x.name === 'walk');
console.log('=== walk channels (file', f, ') ===');
const byNode = {};
for (const ch of a.channels) {
  const n = j.nodes[ch.target.node];
  (byNode[n.name] = byNode[n.name] || []).push(ch.target.path);
}
for (const k in byNode) console.log(' ', k.padEnd(16), byNode[k].join(' '));

// 采样每根骨的旋转幅度
console.log('\n=== rotation range over the clip (deg) ===');
const { readAccessor } = require('./glb');
for (const ch of a.channels) {
  if (ch.target.path !== 'rotation') continue;
  const out = readAccessor(g, a.samplers[ch.sampler].output);
  const n = out.length / 4;
  let maxAng = 0;
  for (let i = 1; i < n; i++) {
    // 相对第 0 帧的夹角
    const q0 = [out[0], out[1], out[2], out[3]];
    const q1 = [out[i * 4], out[i * 4 + 1], out[i * 4 + 2], out[i * 4 + 3]];
    const d = Math.abs(q0[0] * q1[0] + q0[1] * q1[1] + q0[2] * q1[2] + q0[3] * q1[3]);
    maxAng = Math.max(maxAng, 2 * Math.acos(Math.min(1, d)) * 180 / Math.PI);
  }
  console.log('  ', j.nodes[ch.target.node].name.padEnd(16), maxAng.toFixed(1), 'deg,', n, 'keys');
}
// 位置通道
console.log('\n=== translation tracks ===');
for (const ch of a.channels) {
  if (ch.target.path !== 'translation') continue;
  const out = readAccessor(g, a.samplers[ch.sampler].output);
  const n = out.length / 3;
  let mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { mn[c] = Math.min(mn[c], out[i * 3 + c]); mx[c] = Math.max(mx[c], out[i * 3 + c]); }
  console.log('  ', j.nodes[ch.target.node].name.padEnd(16), 'range', [0, 1, 2].map(c => (mx[c] - mn[c]).toFixed(3)).join(' '), 'keys', n);
}
