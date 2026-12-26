// 从 Fox.glb 的 Walk 里抽出侧视 (z,y) 平面的后肢关节角时序 + 躯干/尾节奏
// 输出 data/gait_fox3d.json
const fs = require('fs');
const path = require('path');
const { extract } = require('./glb_sample');

const GLB = process.argv[2] || 'assets/glb/Fox.glb';
const ANIM = process.argv[3] || 'Walk';
const N = 97; // 采样帧数（含首尾），后面按需重采样

const r = extract(GLB, ANIM, N);
const names = r.bones.map(b => b.name);
const idx = n => { const i = names.indexOf(n); if (i < 0) throw new Error('no bone ' + n); return i; };

// 侧视投影：x=前后(z)，y=高度(y)
const P = v => [v[2], v[1]];

const wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a <= -Math.PI) a += 2 * Math.PI; return a; };
// 骨向量角：0 = +z（朝前），π/2 = +y（朝上）。取 atan2(y, z)
const vecAng = (a, b) => Math.atan2(b[1] - a[1], b[0] - a[0]);
const segAng = (F, i1, i2) => vecAng(P(F[i1]), P(F[i2]));

// 链定义（左右各一）
const chains = {
  L: { hip: 'b_LeftLeg01_015', knee: 'b_LeftLeg02_016', ankle: 'b_LeftFoot01_017', toe: 'b_LeftFoot02_018' },
  R: { hip: 'b_RightLeg01_019', knee: 'b_RightLeg02_020', ankle: 'b_RightFoot01_021', toe: 'b_RightFoot02_022' },
};
const torso = { hip: 'b_Hip_01', s1: 'b_Spine01_02', s2: 'b_Spine02_03', neck: 'b_Neck_04', head: 'b_Head_05' };
const tail = ['b_Hip_01', 'b_Tail01_012', 'b_Tail02_013', 'b_Tail03_014'];

const out = { src: path.basename(GLB), anim: ANIM, fps: r.dur ? N / r.dur : 0, n: N, frames: [] };

for (let f = 0; f < N; f++) {
  const F = r.frames[f];
  const rec = { t: r.dur * f / (N - 1) };
  // 躯干俯仰：髋 -> 颈基
  const torsoAng = segAng(F, idx(torso.hip), idx(torso.s1));
  rec.torsoAng = torsoAng;
  rec.spine1 = segAng(F, idx(torso.s1), idx(torso.s2)) - torsoAng;
  rec.spine2 = segAng(F, idx(torso.s2), idx(torso.neck)) - segAng(F, idx(torso.s1), idx(torso.s2));
  rec.neck = segAng(F, idx(torso.neck), idx(torso.head)) - segAng(F, idx(torso.s2), idx(torso.neck));
  // 尾：相对髋->脊柱方向
  rec.tail = [];
  for (let k = 0; k < 3; k++) rec.tail.push(segAng(F, idx(tail[k]), idx(tail[k + 1])));
  // 髋高
  rec.hipY = P(F[idx(torso.hip)])[1];

  for (const s of ['L', 'R']) {
    const c = chains[s];
    const a0 = segAng(F, idx(c.hip), idx(c.knee));
    const a1 = segAng(F, idx(c.knee), idx(c.ankle));
    const a2 = segAng(F, idx(c.ankle), idx(c.toe));
    rec[s] = {
      // 相对角（关节内角）：尺度无关，可直接搬
      hipRel: wrap(a0 - torsoAng),   // 股骨相对躯干
      kneeRel: wrap(a1 - a0),        // 胫骨相对股骨
      ankleRel: wrap(a2 - a1),       // 跖骨相对胫骨
      // 绝对角（调试用）
      abs: [a0, a1, a2],
      // 脚落点（侧视，相对髋）
      toePt: P(F[idx(c.toe)]),
      kneePt: P(F[idx(c.knee)]),
      hipPt: P(F[idx(c.hip)]),
    };
  }
  out.frames.push(rec);
}

// 骨长（用于算世界尺度的参考）
const f0 = r.frames[0];
const dist = (i1, i2) => Math.hypot(...r.frames[0][i1].map((v, c) => v - r.frames[0][i2][c]));
out.L = {
  femur: dist(idx(chains.L.hip), idx(chains.L.knee)),
  tibia: dist(idx(chains.L.knee), idx(chains.L.ankle)),
  meta: dist(idx(chains.L.ankle), idx(chains.L.toe)),
  body: Math.abs(P(f0[idx(torso.head)])[0] - P(f0[idx(tail[3])])[0]),
};

fs.writeFileSync('data/gait_fox3d.json', JSON.stringify(out, null, 1));
console.log('wrote data/gait_fox3d.json  n=', N, 'dur=', r.dur.toFixed(4), 'L=', JSON.stringify(out.L, (k, v) => typeof v === 'number' ? +v.toFixed(2) : v));

// 控制台摘要
const deg = x => (x * 180 / Math.PI).toFixed(1);
console.log('\nframe   hipRel  kneeRel  ankleRel | toe(z,y rel hip)');
for (let f = 0; f < N; f += Math.ceil(N / 16)) {
  const q = out.frames[f], L = q.L;
  const rel = [L.toePt[0] - L.hipPt[0], L.toePt[1] - L.hipPt[1]];
  console.log(String(f).padStart(4), deg(L.hipRel).padStart(8), deg(L.kneeRel).padStart(8), deg(L.ankleRel).padStart(9), '|', rel.map(v => v.toFixed(1).padStart(7)).join(' '));
}
// 循环性检查
const a = out.frames[0].L, b = out.frames[N - 1].L;
console.log('\nloop check: dHip=', (b.hipRel - a.hipRel).toFixed(4), 'dKnee=', (b.kneeRel - a.kneeRel).toFixed(4), 'dAnkle=', (b.ankleRel - a.ankleRel).toFixed(4));
