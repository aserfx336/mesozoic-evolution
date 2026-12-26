// 最小 GLB 解析器（无依赖）
const fs = require('fs');

function parseGlb(p) {
  const buf = fs.readFileSync(p);
  if (buf.readUInt32LE(0) !== 0x46546C67) throw new Error('not glb');
  const len = buf.readUInt32LE(8);
  let off = 12, json = null, bin = null;
  while (off < len) {
    const clen = buf.readUInt32LE(off);
    const ctype = buf.readUInt32LE(off + 4);
    const data = buf.slice(off + 8, off + 8 + clen);
    if (ctype === 0x4E4F534A) json = JSON.parse(data.toString('utf8'));
    else if (ctype === 0x004E4942) bin = data;
    off += 8 + clen;
  }
  return { json, bin };
}

const CT = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
const NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };

function readAccessor(g, idx) {
  const { json, bin } = g;
  const acc = json.accessors[idx];
  const n = NC[acc.type], T = CT[acc.componentType];
  const out = new Float64Array(acc.count * n);
  if (acc.bufferView === undefined) return out;
  const bv = json.bufferViews[acc.bufferView];
  const base = (bv.byteOffset || 0) + (acc.byteOffset || 0);
  const stride = bv.byteStride || n * T.BYTES_PER_ELEMENT;
  const dv = new DataView(bin.buffer, bin.byteOffset + base, Math.min(bin.byteLength - base, acc.count * stride));
  for (let i = 0; i < acc.count; i++) {
    for (let c = 0; c < n; c++) {
      const o = i * stride + c * T.BYTES_PER_ELEMENT;
      let v;
      switch (acc.componentType) {
        case 5126: v = dv.getFloat32(o, true); break;
        case 5123: v = dv.getUint16(o, true); break;
        case 5121: v = dv.getUint8(o); break;
        case 5122: v = dv.getInt16(o, true); break;
        case 5120: v = dv.getInt8(o); break;
        case 5125: v = dv.getUint32(o, true); break;
      }
      out[i * n + c] = v;
    }
  }
  if (acc.normalized) {
    const d = acc.componentType === 5123 ? 65535 : 255;
    for (let i = 0; i < out.length; i++) out[i] /= d;
  }
  return out;
}

// ---- mat4 (column-major, glTF 约定) ----
const M4 = {
  id: () => new Float64Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]),
  mul(a, b) {
    const o = new Float64Array(16);
    for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
      let s = 0;
      for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k];
      o[c * 4 + r] = s;
    }
    return o;
  },
  fromTRS(t, q, s) {
    const [x, y, z, w] = q;
    const x2 = x + x, y2 = y + y, z2 = z + z;
    const xx = x * x2, xy = x * y2, xz = x * z2;
    const yy = y * y2, yz = y * z2, zz = z * z2;
    const wx = w * x2, wy = w * y2, wz = w * z2;
    return new Float64Array([
      (1 - (yy + zz)) * s[0], (xy + wz) * s[0], (xz - wy) * s[0], 0,
      (xy - wz) * s[1], (1 - (xx + zz)) * s[1], (yz + wx) * s[1], 0,
      (xz + wy) * s[2], (yz - wx) * s[2], (1 - (xx + yy)) * s[2], 0,
      t[0], t[1], t[2], 1,
    ]);
  },
  pos(m) { return [m[12], m[13], m[14]]; },
};

// 采样动画轨道：找到 channel，在时间 t 线性插值
function sampleTrack(g, ch, t) {
  const samp = g.json.animations[ch._anim].samplers[ch.sampler];
  const tin = readAccessor(g, samp.input);
  const out = readAccessor(g, samp.output);
  const n = samp.interpolation === 'CUBICSPLINE' ? 3 : 1;
  const stride = out.length / tin.length;
  if (t <= tin[0]) return Array.from(out.slice(0, stride));
  if (t >= tin[tin.length - 1]) return Array.from(out.slice((tin.length - 1) * stride, tin.length * stride));
  let i = 0;
  while (i < tin.length - 2 && tin[i + 1] < t) i++;
  const t0 = tin[i], t1 = tin[i + 1];
  const u = (t - t0) / Math.max(1e-9, t1 - t0);
  const a = (i * stride), b = ((i + 1) * stride);
  const o = [];
  for (let c = 0; c < stride; c++) o.push(out[a + c] + (out[b + c] - out[a + c]) * u);
  if (n === 3) { /* 忽略切线，线性近似 */ }
  return o;
}

module.exports = { parseGlb, readAccessor, M4, sampleTrack, NC };
