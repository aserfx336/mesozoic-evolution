// 把 Fox.glb 的真实步态重定向到剪影骨架
//
// 三个关键决定：
// 1) 用**脚轨迹 + 2-bone IK**，不是关节角。关节角法在短腿上会把腿折爆。
// 2) 远侧腿 = 近侧腿平移半个周期。Fox 是四足侧序列 walk，左右后腿相位差 0.41；
//    两足兽脚类必须严格 0.5，否则看起来像瘸。
// 3) 躯干起伏用 Fox 的髋高曲线驱动（与腿同步），不能沿用旧的那套 36 帧轨迹——
//    帧数对不上会让身体前 36 帧动、后面卡死。
const fs = require('fs');
const K = (process.argv[2] || 'D').toUpperCase();
const SWING = parseFloat(process.argv[3] || '0.85');
const LIFT = parseFloat(process.argv[4] || '1.00');

const sk = JSON.parse(fs.readFileSync(`data/skeleton_${K}.json`, 'utf8'));
const fox = JSON.parse(fs.readFileSync('data/gait_fox3d.json', 'utf8'));
const allOld = JSON.parse(fs.readFileSync('data/gait_frames.json', 'utf8'));
const old = allOld[K];
if (!old) throw new Error('no old gait for ' + K);
const gy = old.gy;

const leg = sk.legs[0];
const Y = p => [p[0], gy - p[1]];
const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];

const A = leg.root, B = leg.knee, C = leg.ankle, D = leg.toe;
const L1 = dist(A, B);
const L2 = dist(B, C);
const L3 = dist(C, D);
const L23 = dist(B, D);          // 胫+跖合并（走路时接近共线）
const REACH = L1 + L23;

const foxLeg = fox.L.femur + fox.L.tibia + fox.L.meta;
const N = fox.frames.length;

// 狐狸的脚相对髋轨迹
const relL = fox.frames.map(fr => [fr.L.toePt[0] - fr.L.hipPt[0], fr.L.toePt[1] - fr.L.hipPt[1]]);
const mean = arr => arr.reduce((s, v) => s + v, 0) / arr.length;
const mL = [mean(relL.map(v => v[0])), mean(relL.map(v => v[1]))];
const hipY = fox.frames.map(f => f.hipY);
const mHipY = mean(hipY);

const footMid = [D[0], 0.006];    // 略离地，否则摆动期抬脚被 clamp 吃掉
const oldN = old.frames.length;

function solve(hip, toeT) {
  let dx = toeT[0] - hip[0], dy = toeT[1] - hip[1];
  let d = Math.hypot(dx, dy);
  const dmax = REACH * 0.995, dmin = Math.abs(L1 - L23) * 1.05 + 1e-4;
  if (d > dmax) { const s = dmax / d; dx *= s; dy *= s; d = dmax; }
  if (d < dmin) { const s = dmin / Math.max(d, 1e-6); dx *= s; dy *= s; d = dmin; }
  let c = (L1 * L1 + d * d - L23 * L23) / (2 * L1 * d);
  c = Math.max(-1, Math.min(1, c));
  const base = Math.atan2(dy, dx);
  // 膝的方向要跟**剪影 setup 的腿形**一致，否则骨骼相对网格转太多，网格被撕。
  // D 的 setup 是 root(0.638,.226)→knee(0.595,.136)→ankle(0.638,.023)，
  // 即膝在髋后下方 —— base - acos 才是这个解。换成 +acos 会让膝盖跑到前面，
  // 偏离蒙皮时的骨位 0.078，整条大腿被拧断。
  const thigh = base - Math.acos(c);
  const knee = add(hip, [Math.cos(thigh) * L1, Math.sin(thigh) * L1]);
  // 踝：从脚沿 knee→foot 反推 L3，保证跖骨长度精确
  const ux = (toeT[0] - knee[0]), uy = (toeT[1] - knee[1]);
  const ul = Math.hypot(ux, uy) || 1;
  const ankle = [toeT[0] - ux / ul * L3, toeT[1] - uy / ul * L3];
  return { hip, knee, ankle, foot: toeT, thigh, reach: Math.hypot(toeT[0] - hip[0], toeT[1] - hip[1]) };
}

const out = { gy, dur: fox.frames[N - 1].t, src: 'Fox.glb/Walk', leg: old.leg, frames: [] };

for (let f = 0; f < N; f++) {
  // 躯干：旧数据循环重采样（保持视频量到的俯仰/尾摆），y 换成 Fox 的髋高
  const of = old.frames[Math.round(f * oldN / N) % oldN];
  const rec = { stride: of.stride || 0, crouch: of.crouch || 0 };
  rec.j = JSON.parse(JSON.stringify(of.j));

  const hipBase = Y(of.j.hip);
  const dh = (hipY[f] - mHipY) * (REACH / foxLeg);   // 身体起伏，按腿长比例
  const hip = [hipBase[0], hipBase[1] + dh];
  rec.j.hip = Y(hip);

  const sides = [
    ['near', 0],
    ['far', Math.floor(N / 2)],      // 严格半周期
  ];
  for (const [dest, shift] of sides) {
    const i = (f + shift) % N;
    const scale = REACH / foxLeg;
    const tx = footMid[0] + (relL[i][0] - mL[0]) * scale * SWING;
    const ty = footMid[1] + (relL[i][1] - mL[1]) * scale * LIFT;
    const tyC = Math.max(0, Math.min(hip[1] - L1 * 0.45, ty));
    const s = solve(hip, [tx, tyC]);
    rec[dest] = { hip: s.hip, knee: s.knee, ankle: s.ankle, foot: s.foot };   // 世界坐标（画图用）
    if (dest === 'near') {
      rec.j.knee = Y(s.knee); rec.j.ankle = Y(s.ankle); rec.j.foot = Y(s.foot);
    } else {
      rec.farW = { hip: s.hip, knee: s.knee, ankle: s.ankle, foot: s.foot };
      rec.far = { hip: Y(s.hip), knee: Y(s.knee), ankle: Y(s.ankle), foot: Y(s.foot) };  // 图像坐标（python 用）
    }
  }
  out.frames.push(rec);
}

// 诊断
const nr = out.frames.map(f => f.near);
const fx = nr.map(p => p.foot[0]), fy = nr.map(p => p.foot[1]);
const kx = nr.map(p => p.knee[0]), ky = nr.map(p => p.knee[1]);
console.log(`K=${K}  SWING=${SWING} LIFT=${LIFT}`);
console.log(`骨长 股${L1.toFixed(3)} 胫${L2.toFixed(3)} 跖${L3.toFixed(3)} | 合并胫跖${L23.toFixed(3)} 可达${REACH.toFixed(3)} 髋高${nr[0].hip[1].toFixed(3)}`);
console.log(`髋->脚 ${Math.hypot(D[0] - A[0], A[1]).toFixed(3)}  膝弯余量 ${(REACH - Math.hypot(D[0] - A[0], A[1])).toFixed(3)}`);
console.log(`脚 x ${Math.min(...fx).toFixed(3)}..${Math.max(...fx).toFixed(3)} 行程 ${(Math.max(...fx) - Math.min(...fx)).toFixed(3)}`);
console.log(`抬脚 ${(Math.max(...fy) - Math.min(...fy)).toFixed(3)} = 髋高 ${((Math.max(...fy) - Math.min(...fy)) / nr[0].hip[1] * 100).toFixed(0)}%`);
console.log(`膝 y ${Math.min(...ky).toFixed(3)}..${Math.max(...ky).toFixed(3)} 摆动 ${(Math.max(...ky) - Math.min(...ky)).toFixed(3)}`);
const thr = Math.min(...fy) + 0.004;
console.log(`duty ${(fy.filter(v => v < thr).length / fy.length).toFixed(2)}`);
console.log(`旧帧数 ${oldN} -> 新 ${N}`);

fs.writeFileSync(`data/gait_fox_${K}.json`, JSON.stringify(out));
console.log('wrote data/gait_fox_' + K + '.json');
