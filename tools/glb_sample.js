// GLB -> 逐帧关节世界坐标（纯 FK，无渲染）
const { parseGlb, readAccessor, M4 } = require('./glb');

function buildHierarchy(g) {
  const j = g.json;
  const parent = new Map();
  const order = [];
  const walk = (ni, p) => {
    parent.set(ni, p);
    order.push(ni);
    for (const c of (j.nodes[ni].children || [])) walk(c, ni);
  };
  for (const r of j.scenes[j.scene || 0].nodes) walk(r, -1);
  return { parent, order };
}

function samplerFor(g, anim, nodeIdx, path) {
  const a = g.json.animations[anim];
  return a.channels.find(c => c.target.node === nodeIdx && c.target.path === path) || null;
}

function sample(g, anim, nodeIdx, path, t, dflt) {
  const ch = samplerFor(g, anim, nodeIdx, path);
  if (!ch) return dflt;
  const s = g.json.animations[anim].samplers[ch.sampler];
  const tin = readAccessor(g, s.input);
  const out = readAccessor(g, s.output);
  const stride = out.length / tin.length;
  const N = path === 'rotation' ? 4 : 3;
  const get = i => Array.from(out.slice(i * stride, i * stride + N));
  if (t <= tin[0]) return get(0);
  if (t >= tin[tin.length - 1]) return get(tin.length - 1);
  let i = 0;
  while (i < tin.length - 2 && tin[i + 1] < t) i++;
  const u = (t - tin[i]) / Math.max(1e-9, tin[i + 1] - tin[i]);
  let A = get(i), B = get(i + 1);
  if (path === 'rotation') {
    if (A[0] * B[0] + A[1] * B[1] + A[2] * B[2] + A[3] * B[3] < 0) B = B.map(v => -v);
    const q = A.map((v, c) => v + (B[c] - v) * u);
    const l = Math.hypot(q[0], q[1], q[2], q[3]) || 1;
    return q.map(v => v / l);
  }
  return A.map((v, c) => v + (B[c] - v) * u);
}

// 世界矩阵：按层级顺序累乘
function worldAt(g, H, anim, t, out) {
  const j = g.json;
  for (const ni of H.order) {
    const n = j.nodes[ni];
    const tr = sample(g, anim, ni, 'translation', t, n.translation || [0, 0, 0]);
    const rot = sample(g, anim, ni, 'rotation', t, n.rotation || [0, 0, 0, 1]);
    const sc = sample(g, anim, ni, 'scale', t, n.scale || [1, 1, 1]);
    let local;
    if (n.matrix) {
      local = new Float64Array(n.matrix);
    } else {
      local = M4.fromTRS(tr, rot, sc);
    }
    const p = H.parent.get(ni);
    out.set(ni, p === -1 ? local : M4.mul(out.get(p), local));
  }
  return out;
}

function extract(glbPath, animName, nFrames) {
  const g = parseGlb(glbPath);
  const j = g.json;
  const anim = j.animations.findIndex(a => a.name === animName);
  if (anim < 0) throw new Error('no anim ' + animName + ', have: ' + j.animations.map(a => a.name));
  const H = buildHierarchy(g);
  const joints = j.skins ? j.skins[0].joints : [];
  const dur = Math.max(...j.animations[anim].samplers.map(s => {
    const a = j.accessors[s.input];
    return a.max ? a.max[0] : 0;
  }));
  const frames = [];
  const cache = new Map();
  for (let f = 0; f < nFrames; f++) {
    const t = dur * f / nFrames;
    worldAt(g, H, anim, t, cache);
    const row = joints.map(ni => M4.pos(cache.get(ni)));
    frames.push(row);
  }
  // 骨长（setup 状态下父子距离，用于判骨长），用 t=0 的世界坐标算
  const bones = joints.map(ni => {
    const p = H.parent.get(ni);
    return {
      name: j.nodes[ni].name,
      parent: p === -1 ? null : j.nodes[p].name,
      nodeIdx: ni,
    };
  });
  // 世界“骨向量”方向：用子节点平均位置估
  const children = new Map();
  for (const ni of joints) {
    const p = H.parent.get(ni);
    if (p !== -1 && joints.includes(p)) {
      if (!children.has(p)) children.set(p, []);
      children.get(p).push(ni);
    }
  }
  const boneVec = joints.map(ni => {
    const cs = children.get(ni) || [];
    if (!cs.length) return null;
    const a = M4.pos(cache.get(ni));
    let s = [0, 0, 0];
    for (const c of cs) { const b = M4.pos(cache.get(c)); s[0] += b[0] - a[0]; s[1] += b[1] - a[1]; s[2] += b[2] - a[2]; }
    s = s.map(v => v / cs.length);
    const L = Math.hypot(...s) || 1;
    return s.map(v => v / L);
  });
  return { dur, fps: nFrames / dur, frames, bones, boneVec, jointCount: joints.length };
}

module.exports = { extract, buildHierarchy, worldAt, parseGlb };

if (require.main === module) {
  const p = process.argv[2] || 'assets/glb/Fox.glb';
  const a = process.argv[3] || 'Walk';
  const N = parseInt(process.argv[4] || '24', 10);
  const r = extract(p, a, N);
  console.log('dur', r.dur.toFixed(3), 'frames', r.frames.length, 'joints', r.jointCount);
  const names = r.bones.map(b => b.name);
  console.log('bones:', names.join(' '));
  const idx = n => names.indexOf(n);
  const pick = ['b_Hip_01', 'b_LeftLeg01_015', 'b_LeftLeg02_016', 'b_LeftFoot01_017', 'b_LeftFoot02_018'];
  console.log('\nframe  ' + pick.map(s => s.replace('b_', '').padEnd(12)).join(''));
  for (let f = 0; f < r.frames.length; f++) {
    console.log(String(f).padStart(4), ' ' + pick.map(n => {
      const i = idx(n); const v = r.frames[f][i];
      return `(${v[0].toFixed(1)},${v[1].toFixed(1)})`.padEnd(12);
    }).join(''));
  }
}
