/* ═══════════════════════════════════════════════════════════════════════════
   GPU 地图渲染器（WebGL1，v2026.5xx，「方案 B」）
   ───────────────────────────────────────────────────────────────────────────
   目标：瘟疫公司那种写实地图——深浅分层的海、按气候带上色的光照地形、
   自然边缘的冰盖、漂移的云；岸线在任何缩放下都锐利；换地质帧时岸线平滑形变；
   54 个区的边界 / 占领填色 / 扩张动画全部在 GPU 上画。
   同时：2018 年的手机稳 60 帧、单文件 ≤15 MB。

   为什么这样拆（每一条都对应一个性能约束）：
   · 每帧只画 **一个全屏四边形 + 一批线段四边形**（2 次 draw call），CPU 几乎为零；
     拖动/缩放时不再重建任何路径，也不再整屏 drawImage。
   · 「贵的东西」都在**换帧之前**做完：
       - 每帧的岸线 SDF（有符号距离场，2048×1024）、区编号图、气候场、线段顶点，
         在 Web Worker 里由矢量环精确算出（不阻塞主线程）；
       - 纹理按条带分几帧上传（每帧 ≤512 KB），然后 GPU 一次性把这一帧的
         「光照地形底色」烘进一张世界坐标纹理（render-to-texture，只做一次）。
     真正跨帧那一刻只是把着色器里的混合系数从 0 推到 1（2.4 s 形变）。
   · 高程来自 data/demtex.js（Matthews16 古高程，34 帧打成一张灰度 JPEG 图集，
     ~0.5 MB）。启动时上传一次，换帧不再上传。
   · 云、细节噪声用运行时生成的 256² 可平铺噪声纹理（零文件体积）。
   · 分辨率自适应：后备缓冲最多 ~1.1 Mpx，帧间隔持续超标就降档。
   · 只有画面真的在变时才重画（相机动了、形变中、动画中）；只剩云在飘时降到 30 Hz。

   宿主（game.js）提供 host：
     view()      → { cLon, cLat, pd, W, H }   当前相机（pd = CSS px / 度）
     fi()        → 当前帧索引；maxFi() → 最后一帧
     hidden()    → true 时整屏被盖住（进化页），不画
     frameData(fi) → Promise<{ land, patches, regions, seas, tint(Uint8 n*3), T(Float32 n), dem }>
     state(fi, buf) → 往 buf（128×4 Uint8）写每个区的状态，返回签名字符串
                      R=占领边线不透明度(0=未占) G=可达 B=(保留) A=开局候选
     fx()        → { sel: 选中区在 fi 帧的 j+1, selA, pulse, crisis, clouds }
   失败（无 WebGL / 精度不够 / 纹理尺寸不够 / 上下文丢失）时 create() 返回 null
   或调用 host.onLost()，宿主退回 Canvas2D 渲染器——永远不会白屏。
   ═══════════════════════════════════════════════════════════════════════════ */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;

  const GW = 2048, GH = 1024;        // 岸线 SDF / 区编号 / 地形底色：世界坐标，0.176°/texel
  const FW = 512, FH = 256;          // 气候场（植被色 + 年均温），0.7°/texel，烘焙前先模糊
  const SDF_R = 12;                  // SDF 量程（texel）：±12 ≈ ±2.1°，够画近岸浅水
  const ST_N = 128;                  // 状态纹理宽：区 j 存在第 j+1 格，第 0 格 = 无区
  const STRIP = 128;                 // 每帧上传多少行 SDF（2048×2×128 = 512 KB）
  const MORPH_MS = 2400;

  // ─────────────────────────────────────────────────────────────────────────
  // Worker 里跑的纯函数：矢量环 → SDF + 区编号 + 气候场 + 线段顶点。
  // **不许引用外部变量**：它会被 toString() 塞进 Blob Worker；Worker 起不来时
  // 主线程直接调用同一个函数（结果一致，只是那一下会卡）。
  // ─────────────────────────────────────────────────────────────────────────
  function GEO_PREP(inp) {
    const GW = inp.gw, GH = inp.gh, R = inp.R, FW = inp.fw, FH = inp.fh;
    const R2 = R * R;
    // 环 → 子路径：经度跳变 >180° 处断开（同 game.js 的 pathRing），经度夹到 ±180
    function sub(ring, out) {
      const n = ring.length;
      if (n < 6) return;
      let cur = [], px = ring[0];
      for (let i = 0; i < n; i += 2) {
        const x = ring[i], y = ring[i + 1];
        if (i > 0 && Math.abs(x - px) > 180) { if (cur.length >= 6) out.push(cur); cur = []; }
        cur.push(x < -180 ? -180 : x > 180 ? 180 : x, y);
        px = x;
      }
      if (cur.length >= 6) out.push(cur);
    }
    function subs(rings) { const o = []; if (rings) for (const r of rings) sub(r, o); return o; }
    // 非零绕数扫描线填充（像素中心采样，与 canvas 的 fill('nonzero') 同口径）
    function scan(polys, W, H, cb) {
      const kx = W / 360, ky = H / 180;
      const E = [];
      for (const p of polys) {
        const n = p.length;
        for (let i = 0; i < n; i += 2) {
          const j = (i + 2) % n;
          const x0 = (p[i] + 180) * kx, y0 = (90 - p[i + 1]) * ky;
          const x1 = (p[j] + 180) * kx, y1 = (90 - p[j + 1]) * ky;
          if (y0 === y1) continue;
          if (y0 < y1) E.push(y0, y1, x0, (x1 - x0) / (y1 - y0), 1);
          else E.push(y1, y0, x1, (x0 - x1) / (y0 - y1), -1);
        }
      }
      const ne = E.length / 5;
      if (!ne) return;
      const bucket = new Array(H);
      for (let e = 0; e < ne; e++) {
        const r0 = Math.max(0, Math.ceil(E[e * 5] - 0.5));
        if (r0 >= H) continue;
        (bucket[r0] || (bucket[r0] = [])).push(e);
      }
      let act = [];
      const xs = [], ds = [], ord = [];
      for (let r = 0; r < H; r++) {
        const yc = r + 0.5;
        if (bucket[r]) for (const e of bucket[r]) act.push(e);
        if (!act.length) continue;
        let k = 0;
        xs.length = 0; ds.length = 0;
        for (let a = 0; a < act.length; a++) {
          const e = act[a], b = e * 5;
          if (E[b + 1] <= yc) continue;
          act[k++] = e;
          xs.push(E[b + 2] + (yc - E[b]) * E[b + 3]);
          ds.push(E[b + 4]);
        }
        act.length = k;
        if (!xs.length) continue;
        ord.length = xs.length;
        for (let q = 0; q < xs.length; q++) ord[q] = q;
        ord.sort((p, q) => xs[p] - xs[q]);
        let w = 0, xa = 0;
        for (let q = 0; q < ord.length; q++) {
          const i = ord[q], pw = w;
          w += ds[i];
          if (pw === 0 && w !== 0) xa = xs[i];
          else if (pw !== 0 && w === 0) cb(r, xa, xs[i]);
        }
      }
    }
    function fillTo(arr, W, H, polys, v) {
      scan(polys, W, H, (r, xa, xb) => {
        const x0 = Math.max(0, Math.ceil(xa - 0.5)), x1 = Math.min(W, Math.ceil(xb - 0.5));
        if (x1 > x0) arr.fill(v, r * W + x0, r * W + x1);
      });
    }
    // 补丁「半宽」= 面积/周长（与 game.js patchHalfWidth 一致），≥0.35° 的才参与描边
    function halfW(ring) {
      const n = ring.length; let a = 0, L = 0;
      for (let i = 0; i < n; i += 2) {
        const j = (i + 2) % n;
        a += ring[i] * ring[j + 1] - ring[j] * ring[i + 1];
        L += Math.hypot(ring[j] - ring[i], ring[j + 1] - ring[i + 1]);
      }
      return L > 1e-9 ? Math.abs(a) * 0.5 / L : 1;
    }

    const nReg = inp.regions.length;
    const pLand = subs(inp.land);
    const pPatch = []; for (const g of inp.patches) if (g) for (const r of g) sub(r, pPatch);
    const pRegAll = []; const pReg = [];
    for (let j = 0; j < nReg; j++) { const s = subs(inp.regions[j]); pReg.push(s); for (const q of s) pRegAll.push(q); }
    const pSea = subs(inp.seas);

    // ── 1 陆地掩码：(岸线 ∪ 补丁 ∪ 区环) − 陆表海 ──
    const mask = new Uint8Array(GW * GH);
    fillTo(mask, GW, GH, pLand, 1);
    fillTo(mask, GW, GH, pPatch, 1);
    fillTo(mask, GW, GH, pRegAll, 1);
    if (pSea.length) fillTo(mask, GW, GH, pSea, 0);

    // ── 2 区编号（区环 + 该区全部补丁），不按掩码清零：着色器里本来就乘了陆地覆盖度 ──
    const id = new Uint8Array(GW * GH);
    for (let j = 0; j < nReg && j < 126; j++) {
      const polys = pReg[j].slice();
      const pg = inp.patches[j]; if (pg) for (const r of pg) sub(r, polys);
      fillTo(id, GW, GH, polys, j + 1);
    }

    // ── 3 真岸线段：掩码两侧取值不同的那些边（区与区之间的内部边被筛掉）──
    const kx = GW / 360, ky = GH / 180;
    const mAt = (x, y) => {
      const xi = Math.floor(x), yi = Math.floor(y);
      if (xi < 0 || yi < 0 || xi >= GW || yi >= GH) return 0;
      return mask[yi * GW + xi];
    };
    const coast = [];     // 度：ax, ay, bx, by, 累计长度
    const seen = new Set();
    const consider = polys => {
      for (const p of polys) {
        const n = p.length; let acc = 0;
        for (let i = 0; i < n; i += 2) {
          const j = (i + 2) % n;
          const ax = p[i], ay = p[i + 1], bx = p[j], by = p[j + 1];
          const L = Math.hypot(bx - ax, by - ay);
          if (L < 1e-6) continue;
          const kq = Math.round(ax * 500) + ',' + Math.round(ay * 500) + ',' + Math.round(bx * 500) + ',' + Math.round(by * 500);
          const kr = Math.round(bx * 500) + ',' + Math.round(by * 500) + ',' + Math.round(ax * 500) + ',' + Math.round(ay * 500);
          if (seen.has(kq) || seen.has(kr)) { acc += L; continue; }
          seen.add(kq);
          const mx = ((ax + bx) / 2 + 180) * kx, my = (90 - (ay + by) / 2) * ky;
          // 法线（像素坐标：x 东、y 南），两侧各探 1.1 px
          const tx = (bx - ax) * kx, ty = -(by - ay) * ky, tl = Math.hypot(tx, ty) || 1;
          const ex = -ty / tl, ey = tx / tl;
          const s1 = mAt(mx + ex * 1.1, my + ey * 1.1), s2 = mAt(mx - ex * 1.1, my - ey * 1.1);
          if (s1 !== s2) coast.push(ax, ay, bx, by, acc);
          acc += L;
        }
      }
    };
    consider(pLand); consider(pPatch); consider(pRegAll); consider(pSea);

    // ── 4 精确 SDF：只在岸线段 ±R 范围内求点到线段距离 ──
    const d2 = new Float32Array(GW * GH).fill(R2);
    for (let s = 0; s < coast.length; s += 5) {
      const ax = (coast[s] + 180) * kx, ay = (90 - coast[s + 1]) * ky;
      const bx = (coast[s + 2] + 180) * kx, by = (90 - coast[s + 3]) * ky;
      const dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy || 1e-9;
      const x0 = Math.max(0, Math.floor(Math.min(ax, bx) - R)), x1 = Math.min(GW - 1, Math.ceil(Math.max(ax, bx) + R));
      const y0 = Math.max(0, Math.floor(Math.min(ay, by) - R)), y1 = Math.min(GH - 1, Math.ceil(Math.max(ay, by) + R));
      for (let y = y0; y <= y1; y++) {
        const py = y + 0.5, row = y * GW;
        for (let x = x0; x <= x1; x++) {
          const px = x + 0.5;
          let t = ((px - ax) * dx + (py - ay) * dy) / L2;
          t = t < 0 ? 0 : t > 1 ? 1 : t;
          const ex = ax + t * dx - px, ey = ay + t * dy - py;
          const q = ex * ex + ey * ey;
          if (q < d2[row + x]) d2[row + x] = q;
        }
      }
    }
    const geo = new Uint8Array(GW * GH * 2);
    for (let i = 0, n = GW * GH; i < n; i++) {
      const d = Math.sqrt(d2[i]) / R;
      const v = mask[i] ? d : -d;
      geo[i * 2] = Math.max(0, Math.min(255, Math.round(128 + v * 127)));
      geo[i * 2 + 1] = id[i];
    }

    // ── 5 气候场：区的植被色 + 年均温，归一化模糊（无数据处按纬度兜底）──
    const N = FW * FH;
    const fr = new Float32Array(N), fg = new Float32Array(N), fb = new Float32Array(N), ft = new Float32Array(N), fw = new Float32Array(N);
    const tmp = new Uint8Array(N);
    for (let j = 0; j < nReg; j++) {
      tmp.fill(0);
      const polys = pReg[j].slice();
      const pg = inp.patches[j]; if (pg) for (const r of pg) sub(r, polys);
      fillTo(tmp, FW, FH, polys, 1);
      const cr = inp.tint[j * 3], cg = inp.tint[j * 3 + 1], cb = inp.tint[j * 3 + 2], T = inp.T[j];
      for (let i = 0; i < N; i++) if (tmp[i]) { fr[i] = cr; fg[i] = cg; fb[i] = cb; ft[i] = T; fw[i] = 1; }
    }
    for (let i = 0; i < N; i++) { const w = fw[i]; fr[i] *= w; fg[i] *= w; fb[i] *= w; ft[i] *= w; }
    const blur = (a, rad) => {
      const o = new Float32Array(N), k = 1 / (2 * rad + 1);
      for (let y = 0; y < FH; y++) {               // 横向（经向不循环：地图有边界）
        const row = y * FW; let s = 0;
        for (let x = -rad; x <= rad; x++) s += a[row + Math.max(0, Math.min(FW - 1, x))];
        for (let x = 0; x < FW; x++) {
          o[row + x] = s * k;
          s += a[row + Math.min(FW - 1, x + rad + 1)] - a[row + Math.max(0, x - rad)];
        }
      }
      for (let x = 0; x < FW; x++) {               // 纵向
        let s = 0;
        for (let y = -rad; y <= rad; y++) s += o[Math.max(0, Math.min(FH - 1, y)) * FW + x];
        for (let y = 0; y < FH; y++) {
          a[y * FW + x] = s * k;
          s += o[Math.min(FH - 1, y + rad + 1) * FW + x] - o[Math.max(0, y - rad) * FW + x];
        }
      }
    };
    for (const a of [fr, fg, fb, ft, fw]) { blur(a, 3); blur(a, 3); }
    const field = new Uint8Array(N * 4);
    for (let i = 0; i < N; i++) {
      const w = fw[i];
      const lat = 90 - (Math.floor(i / FW) + 0.5) * 180 / FH;
      const T0 = 27 - 0.34 * Math.abs(lat);
      let r = 111, g = 128, b = 96, T = T0;
      if (w > 1e-3) {
        const f = Math.min(1, w * 3);            // 数据边缘向兜底色平滑过渡
        r = r + (fr[i] / w - r) * f; g = g + (fg[i] / w - g) * f; b = b + (fb[i] / w - b) * f;
        T = T0 + (ft[i] / w - T0) * f;
      }
      field[i * 4] = r; field[i * 4 + 1] = g; field[i * 4 + 2] = b;
      field[i * 4 + 3] = Math.max(0, Math.min(255, Math.round((T + 30) / 70 * 255)));
    }

    // ── 6 线段顶点：区边界（共用边去重，记两侧区号）+ 岸线 ──
    const segMap = new Map();
    const segs = [];      // ax, ay, bx, by, rA, rB, kind, dist
    for (let j = 0; j < nReg && j < 126; j++) {
      const polys = pReg[j].slice();
      const pg = inp.patches[j];
      if (pg) for (const r of pg) if (halfW(r) >= 0.35) sub(r, polys);
      for (const p of polys) {
        const n = p.length; let acc = 0;
        for (let i = 0; i < n; i += 2) {
          const q = (i + 2) % n;
          const ax = p[i], ay = p[i + 1], bx = p[q], by = p[q + 1];
          const L = Math.hypot(bx - ax, by - ay);
          if (L < 1e-6) continue;
          const a1 = Math.round(ax * 1000) + ',' + Math.round(ay * 1000), b1 = Math.round(bx * 1000) + ',' + Math.round(by * 1000);
          const key = a1 < b1 ? a1 + '|' + b1 : b1 + '|' + a1;
          const hit = segMap.get(key);
          if (hit !== undefined) { if (segs[hit + 4] !== j + 1 && !segs[hit + 5]) segs[hit + 5] = j + 1; }
          else { segMap.set(key, segs.length); segs.push(ax, ay, bx, by, j + 1, 0, 0, acc); }
          acc += L;
        }
      }
    }
    for (let s = 0; s < coast.length; s += 5) segs.push(coast[s], coast[s + 1], coast[s + 2], coast[s + 3], 0, 0, 1, coast[s + 4]);
    const nSeg = segs.length / 8;
    const lines = new Float32Array(nSeg * 6 * 10);
    const COR = [0, -1, 1, -1, 1, 1, 0, -1, 1, 1, 0, 1];
    let o = 0;
    for (let s = 0; s < nSeg; s++) {
      const b = s * 8;
      for (let v = 0; v < 6; v++) {
        lines[o++] = segs[b]; lines[o++] = segs[b + 1]; lines[o++] = segs[b + 2]; lines[o++] = segs[b + 3];
        lines[o++] = COR[v * 2]; lines[o++] = COR[v * 2 + 1]; lines[o++] = segs[b + 4]; lines[o++] = segs[b + 5];
        lines[o++] = segs[b + 6]; lines[o++] = segs[b + 7];
      }
    }
    return { fi: inp.fi, job: inp.job, geo, field, lines, nVerts: nSeg * 6 };
  }

  // ─────────────────────────────────────────────────────────────────────────
  // 着色器
  // ─────────────────────────────────────────────────────────────────────────
  const VS_SCREEN = [
    'attribute vec2 a_p;',
    'uniform vec4 u_view;',      // cLon, cLat, 1/pd(度/设备px), 0
    'uniform vec2 u_half;',      // 设备 px 半宽高
    'varying vec2 v_ll, v_sp;',
    'void main(){',
    '  gl_Position = vec4(a_p, 0., 1.); v_sp = a_p;',
    '  v_ll = vec2(u_view.x + a_p.x * u_half.x * u_view.z, u_view.y + a_p.y * u_half.y * u_view.z);',
    '}'].join('\n');

  const FS_SCREEN = [
    'precision highp float;',
    'varying vec2 v_ll, v_sp;',
    'uniform sampler2D u_geoA, u_geoB, u_colA, u_colB, u_dem, u_noise, u_stA, u_stB;',
    'uniform vec4 u_cellA, u_cellB;',
    'uniform float u_m, u_pxTex, u_det, u_t, u_pulse, u_crisis, u_ovA, u_ovB, u_smooth, u_clouds, u_grid, u_pd;',
    'const vec2 GS = vec2(' + GW + '.,' + GH + '.);',
    'const float R = ' + SDF_R + '.;',
    // 海色（v2026.6xx）：参照旧 2D 贴图的「深饱和蓝 + 斑驳暗纹」，比原来的青灰更深更蓝；
    // 浅色只留在大陆架与岸边一小圈，开阔洋面与画布外的「世界之外」是同一种深海色。
    'const vec3 DEEP = vec3(.060,.240,.390), MID = vec3(.080,.295,.450), SHAL = vec3(.170,.395,.490);',
    'float sdfAt(sampler2D g, vec2 uv){ return (texture2D(g, uv).r * 255. - 128.) / 127. * R; }',
    'float demZ(vec4 c, vec2 uv){ float e = (texture2D(u_dem, c.xy + uv * c.zw).r * 255. - 128.) / 1.6; return sign(e) * e * e; }',
    'vec4 stOf(sampler2D st, float id){ return texture2D(st, vec2((id + .5) / ' + ST_N + '., .5)); }',
    'vec4 regionState(sampler2D g, sampler2D st, vec2 uv){',
    '  if (u_smooth < .5) {',
    '    float id = texture2D(g, (floor(uv * GS) + .5) / GS).a * 255.;',
    '    return stOf(st, id);',
    '  }',
    '  vec2 f = uv * GS - .5; vec2 b = floor(f); vec2 w = f - b; vec2 d = 1. / GS; vec2 c = (b + .5) * d;',
    '  vec4 s00 = stOf(st, texture2D(g, c).a * 255.);',
    '  vec4 s10 = stOf(st, texture2D(g, c + vec2(d.x, 0.)).a * 255.);',
    '  vec4 s01 = stOf(st, texture2D(g, c + vec2(0., d.y)).a * 255.);',
    '  vec4 s11 = stOf(st, texture2D(g, c + d).a * 255.);',
    '  return mix(mix(s00, s10, w.x), mix(s01, s11, w.x), w.y);',
    '}',
    'void main(){',
    '  vec2 ll = v_ll;',
    '  vec2 uv = vec2((ll.x + 180.) / 360., (90. - ll.y) / 180.);',
    // 噪声三层、尺度互不成整数比（17×11 / 旋转后的 5.3 / 59），叠起来几乎看不出 256² 平铺的周期
    '  vec4 nz = texture2D(u_noise, ll / vec2(17., 11.));',
    '  vec4 nb = texture2D(u_noise, vec2(ll.x * .8 - ll.y * .6, ll.x * .6 + ll.y * .8) / 5.3 + .31);',
    '  float big = texture2D(u_noise, ll / vec2(47., 12.5) + .53).a;',
    // 洋面斑驳：横向拉长的湍流暗纹（旧 2D 贴图的观感），明暗对比拉开
    '  float mot = nz.r * .40 + nb.r * .14 + big * .46;',
    '  float seaK = .58 + .78 * mot;',
    '  vec3 deep = DEEP * seaK;',
    '  vec3 col = deep;',
    // 世界之外（竖屏时南北两极以外）：不再是另一种颜色——就是同一片深海，边缘 4° 内渐变过去
    '  vec2 ex = max(vec2(0.), max(-uv, uv - 1.)) * vec2(360., 180.);',
    '  float outW = clamp(max(ex.x, ex.y) / 4., 0., 1.);',
    '  if (outW < 1.) {',
    '    uv = clamp(uv, 0., 1.);',
    '    float s = sdfAt(u_geoA, uv);',
    '    float z = demZ(u_cellA, uv);',
    '    vec4 lc = texture2D(u_colA, uv);',
    '    if (u_m > 0.) {',
    '      s = mix(s, sdfAt(u_geoB, uv), u_m);',
    '      z = mix(z, demZ(u_cellB, uv), u_m);',
    '      lc = mix(lc, texture2D(u_colB, uv), u_m);',
    '    }',
    '    float land = clamp(s * u_pxTex + .5, 0., 1.);',
    // 海：深度分层 + 近岸浅水（DEM 浅海 ∪ 岸线距离场）；开阔洋面（< -4200 m）就是 DEEP
    // 深度只轻微提亮（太强会在洋中出现大片浅斑，竖屏时还会把世界带衬成一个亮矩形）；
    // 靠近南北两极边缘 8° 内淡出，和画布外的深海无缝接上
    '    float pe = smoothstep(0., 8., 90. - abs(ll.y));',
    '    vec3 sea = mix(DEEP, MID, smoothstep(-3800., -800., z) * .7 * pe);',
    '    float shelf = smoothstep(-900., -30., z);',
    '    float glow = exp(min(s, 0.) * .85);',
    '    sea = mix(sea, SHAL, clamp(shelf * .42 + glow * .45, 0., 1.));',
    '    sea = mix(sea, SHAL * 1.18, glow * glow * .28);',
    '    sea *= seaK;',
    // 陆：烘好的光照地形 × 运行时细节（两层坡度噪声，放大后才明显）
    '    vec3 lcol = lc.rgb;',
    '    vec2 g = (nz.gb * 2. - 1.) * .7 + (nb.gb * 2. - 1.) * .55;',
    '    lcol *= 1. + dot(g, vec2(-.62, .62)) * (.25 + .75 * u_det) * (.30 + lc.a * .85);',
    '    lcol *= .93 + .14 * nb.r;',
    // 放大后再加一层更细的坡度 + 植被斑驳（只在陆上取样）
    '    if (u_det > 0. && land > 0.) {',
    '      vec4 nf = texture2D(u_noise, ll / 1.37 + .19);',
    '      lcol *= 1. + (dot(nf.gb * 2. - 1., vec2(-.62, .62)) * (.20 + lc.a * .45) + (nf.r - .5) * .16) * u_det;',
    '    }',
    '    col = mix(sea, lcol, land);',
    // 区：占领填色（带溶解扩张动画）、开局候选、可达微光
    '    float ov = 0.;',
    '    vec4 st = vec4(0.);',
    '    if (u_ovA > 0.) { st += regionState(u_geoA, u_stA, uv) * u_ovA; ov += u_ovA; }',
    '    if (u_ovB > 0.) { st += regionState(u_geoB, u_stB, uv) * u_ovB; ov += u_ovB; }',
    '    if (ov > 0.) {',
    '      float occ = clamp(st.r / .3, 0., 1.);',
    '      float n = texture2D(u_noise, ll / 41.).r;',
    '      float rv = st.b * 1.12;',
    '      float rm = smoothstep(n - .06, n, rv);',
    '      float edge = (1. - smoothstep(0., .05, abs(rv - n))) * step(st.b, .995) * occ;',
    // 占领区内沿：区编号 4 邻（≈3.5 px）有别的区 → 在边界，或离岸 3.5 px 内 → 描一圈内发光
    '      float eg = 0.;',
    '      if (occ > 0. && u_ovA > .5) {',
    '        vec2 o = max(1., 3.5 / u_pxTex) / GS;',
    '        float ic = texture2D(u_geoA, (floor(uv * GS) + .5) / GS).a;',
    '        float dn = abs(texture2D(u_geoA, uv + vec2(o.x, 0.)).a - ic) + abs(texture2D(u_geoA, uv - vec2(o.x, 0.)).a - ic)',
    '                 + abs(texture2D(u_geoA, uv + vec2(0., o.y)).a - ic) + abs(texture2D(u_geoA, uv - vec2(0., o.y)).a - ic);',
    '        eg = max(step(.001, dn), 1. - smoothstep(0., 3.5 / u_pxTex, s));',
    '      }',
    '      col = mix(col, vec3(.93, .66, .26), (.30 + .30 * eg) * occ * rm * land);',
    '      col += vec3(1., .80, .42) * edge * .32 * land;',
    '      col = mix(col, vec3(.89, .76, .47), (.20 + .16 * u_pulse) * st.a * land);',
    '      col = mix(col, vec3(.47, .78, .66), .06 * st.g * (1. - occ) * land);',
    '    }',
    '    col = mix(col, deep, outW);',
    '  }',
    // 云（v2026.6xx）：原来两层同向同比例的大团块，竖屏一眼就能看出 118°×74° 的平铺重复。
    // 现在：旋转 + 各向异性拉长的主层、用主层梯度做域扭曲的中层、细碎的第三层；
    // 三层尺度互不成整数比，阈值收紧（覆盖更少、更薄），像瘟疫公司那种稀疏的丝缕。
    '  if (u_clouds > 0.) {',
    '    vec2 w = vec2(u_t * .0011, u_t * .0003);',
    '    vec2 p1 = vec2(ll.x * .92 + ll.y * .39, ll.y * .92 - ll.x * .39) / vec2(71., 37.) + w;',
    '    vec4 q1 = texture2D(u_noise, p1);',
    '    vec2 p2 = (ll + (q1.gb - .5) * 14.) / vec2(29., 17.) + w * 1.6 + .17;',
    '    float c2 = texture2D(u_noise, p2).a;',
    '    float c3 = texture2D(u_noise, ll / vec2(9.7, 6.1) + w * 2.7 + .71).r;',
    // 超大尺度（≈160°）的覆盖率蒙版：有的洋面一大片晴空、有的地方云带成片，打破均匀撒点感
    '    float cm = texture2D(u_noise, vec2(ll.x * .97 - ll.y * .24, ll.y * .97 + ll.x * .24) / vec2(163., 91.) + w * .4 + .41).a;',
    '    float cv = q1.a * .58 + c2 * .36 + c3 * .06 + (cm - .5) * .70;',
    '    float cl = smoothstep(.64, .98, cv);',
    '    col *= 1. - .14 * smoothstep(.58, .94, cv) * u_clouds;',
    '    col = mix(col, vec3(.88, .91, .93) * (.86 + .22 * c3), cl * .44 * u_clouds);',
    '  }',
    // 经纬网 30°
    '  vec2 gd = abs(fract(ll / 30. + .5) - .5) * 30. * u_pd;',
    '  float gg = (1. - smoothstep(.35, 1.1, min(gd.x, gd.y))) * u_grid * step(abs(ll.y), 88.);',
    '  col = mix(col, vec3(.55, .70, .80), gg);',
    '  col = mix(col, vec3(.835, .31, .235), u_crisis);',
    // 暗角（替代 DOM 上的 #vign 全屏叠层，省一层全屏合成）：椭圆 120%×92%，圆心 (50%,38%)
    '  float vd = length((v_sp - vec2(0., .24)) / vec2(2.4, 1.84));',
    '  col = mix(col, vec3(.012, .047, .055), clamp((vd - .38) / .62, 0., 1.) * .62);',
    '  gl_FragColor = vec4(col, 1.);',
    '}'].join('\n');

  // 烘焙：一帧一次，世界坐标 2048×1024，输出「已打光的陆地底色」，a = 归一化高程
  const VS_BAKE = [
    'attribute vec2 a_p;',
    'varying vec2 v_uv;',
    'void main(){ gl_Position = vec4(a_p, 0., 1.); v_uv = a_p * .5 + .5; }'].join('\n');
  // 注意 v_uv.y：FBO 第 0 行在底部（a_p.y=-1）= 纹理第 0 行。所有世界纹理都约定
  // 「第 0 行 = 北纬 90°、uv.y 向南增大」，所以这里 v_uv.y=0 落在第 0 行正好就是北。
  const FS_BAKE = [
    'precision highp float;',
    'varying vec2 v_uv;',
    'uniform sampler2D u_dem, u_field, u_geo, u_noise;',
    'uniform vec4 u_cell;',
    'const float R = ' + SDF_R + '.;',
    'float demZ(vec2 uv){ float e = (texture2D(u_dem, u_cell.xy + uv * u_cell.zw).r * 255. - 128.) / 1.6; return sign(e) * e * e; }',
    'void main(){',
    '  vec2 uv = v_uv;',
    '  vec2 ll = vec2(uv.x * 360. - 180., 90. - uv.y * 180.);',
    '  float s = (texture2D(u_geo, uv).r * 255. - 128.) / 127. * R;',
    '  float z = demZ(uv);',
    '  float plain = 18. + max(s, 0.) * 22.;',              // 矢量是陆、DEM 是海：低平原
    '  float zz = max(z, plain);',
    '  vec2 dd = vec2(1. / 360., 1. / 180.);',
    '  float zr = max(demZ(uv + vec2(dd.x, 0.)), 0.), zl = max(demZ(uv - vec2(dd.x, 0.)), 0.);',
    '  float zs = max(demZ(uv + vec2(0., dd.y)), 0.), zn = max(demZ(uv - vec2(0., dd.y)), 0.);',
    // v2026.6xx 写实化：起伏夸张加大、阴影压得更暗；DEM 只有 ~1°/px，细部靠两层程序化坡度：
    // 「脊状」一层（噪声值过 .5 处梯度翻向 → 沿等值线出山脊/沟谷，像侵蚀过的山体）+ 一层更细的。
    '  float ex = 150. / 222000.;',
    '  vec3 n = normalize(vec3(-(zr - zl) * ex, (zs - zn) * ex, 1.));',  // y 轴朝北
    '  vec4 nz = texture2D(u_noise, ll / 6.5);',
    '  vec4 nf = texture2D(u_noise, ll / 2.3 + .37);',
    '  float rough = .18 + 1.25 * smoothstep(120., 2200., zz);',
    '  vec2 gr = (nz.gb * 2. - 1.) * (nz.r > .5 ? -1. : 1.) + (nf.gb * 2. - 1.) * .55;',
    '  n = normalize(n + vec3(gr.x, -gr.y, 0.) * .30 * rough);',
    '  vec3 L = normalize(vec3(-.62, .62, .50));',
    '  float shade = dot(n, L) / L.z;',
    '  shade = .26 + .76 * clamp(shade, 0., 1.6);',
    // 谷地略暗（四邻均值高于自身 = 凹地），山体有体积
    '  float cav = (zr + zl + zs + zn) * .25 - zz;',
    '  shade *= 1. - clamp(cav / 900., -.12, .18);',
    '  vec4 fd = texture2D(u_field, uv);',
    '  float T = fd.a * 70. - 30.;',
    // 底色：去饱和、压暗、偏橄榄（参照旧 2D 贴图：低地橄榄绿 → 高地黄褐 → 岩石灰褐 → 白雪）
    '  vec3 c = fd.rgb;',
    '  float big = texture2D(u_noise, ll / 38.).r;',
    '  c *= .84 + .30 * big;',
    '  c = max(mix(vec3(dot(c, vec3(.3, .55, .15))), c, .78), 0.);',
    '  c *= vec3(.86, .88, .70);',
    '  c *= .80 + .22 * nf.r;',                                  // 细碎植被斑驳
    '  float hi = smoothstep(450., 2400., zz + (nz.r - .5) * 600.);',
    '  vec3 rock = mix(vec3(.47, .40, .30), vec3(.36, .32, .27), nf.r);',
    '  c = mix(c, rock, hi * .78);',
    '  float nn = texture2D(u_noise, ll / 9.).r;',
    '  float ice = smoothstep(3.5, -3.5, T + (nn - .5) * 7.);',
    '  float snow = smoothstep(2600., 4300., zz + (nn - .5) * 900.) * smoothstep(20., 8., T);',
    '  float wh = max(ice, snow);',
    '  c = mix(c, vec3(.86, .89, .93), wh);',
    // 雪也要有起伏：阴影坡发灰蓝，向阳坡亮白
    '  c *= mix(shade, .58 + .46 * shade, wh);',
    '  gl_FragColor = vec4(clamp(c, 0., 1.), clamp(zz / 4000., 0., 1.));',
    '}'].join('\n');

  const VS_LINE = [
    'attribute vec4 a_seg;',      // lonA latA lonB latB
    'attribute vec4 a_cor;',      // t(0/1) s(-1/1) rA rB
    'attribute vec2 a_kd;',       // kind(0 区 / 1 岸) dist(度)
    'uniform vec4 u_view;',       // cLon cLat pd(设备px/度) 0
    'uniform vec2 u_half;',
    'uniform float u_hw;',
    'varying float v_s, v_d, v_kind;',
    'varying vec2 v_r;',
    'void main(){',
    '  vec2 A = (a_seg.xy - u_view.xy) * u_view.z;',
    '  vec2 B = (a_seg.zw - u_view.xy) * u_view.z;',
    '  vec2 d = B - A; float L = length(d);',
    '  vec2 dir = L > 1e-5 ? d / L : vec2(1., 0.);',
    '  vec2 nr = vec2(-dir.y, dir.x);',
    '  float t = a_cor.x;',
    '  vec2 P = mix(A, B, t) + dir * (t * 2. - 1.) * u_hw * .5 + nr * a_cor.y * u_hw;',
    '  gl_Position = vec4(P / u_half, 0., 1.);',
    '  v_s = a_cor.y * u_hw; v_d = a_kd.y * u_view.z + t * L; v_r = a_cor.zw; v_kind = a_kd.x;',
    '}'].join('\n');

  const FS_LINE = [
    'precision highp float;',
    'varying float v_s, v_d, v_kind;',
    'varying vec2 v_r;',
    'uniform sampler2D u_st;',
    'uniform float u_sel, u_selA, u_pulse, u_alpha, u_px, u_faint;',
    'void styleOf(float r, out vec4 c, out float w, out float dash, out float pri){',
    '  c = vec4(.86, .93, .89, .13 * u_faint); w = .75; dash = 0.; pri = 0.;',
    '  if (r < .5) { c.a = 0.; pri = -1.; return; }',
    '  vec4 st = texture2D(u_st, vec2((r + .5) / ' + ST_N + '., .5));',
    '  if (st.g > 0.) { pri = 1.; dash = 1.; w = .9; c = st.r > 0. ? vec4(.59, .78, .69, .55) : vec4(.47, .75, .63, .92); }',
    '  if (st.r > 0.) { pri = 2.; dash = 0.; w = 1.; c = vec4(.886, .757, .475, st.r); }',
    '  if (st.a > 0.) { pri = 3.; dash = 0.; w = 1.6; c = vec4(.96, .84, .59, .75 + .25 * u_pulse); }',
    '  if (abs(r - u_sel) < .5) { pri = 4.; dash = 0.; w = 1.4; c = vec4(.92, .96, .94, u_selA); }',
    '}',
    'void main(){',
    '  vec4 c; float w, dash, pri;',
    '  if (v_kind > .5) { c = vec4(.82, .93, .95, .22); w = .8; dash = 0.; }',
    '  else {',
    '    vec4 c2; float w2, d2, p2;',
    '    styleOf(v_r.x, c, w, dash, pri);',
    '    styleOf(v_r.y, c2, w2, d2, p2);',
    '    if (p2 > pri) { c = c2; w = w2; dash = d2; }',
    '  }',
    '  float hw = w * u_px * .5;',
    '  float a = clamp(hw + .5 - abs(v_s), 0., 1.);',
    '  if (dash > .5) a *= step(mod(v_d, 8. * u_px), 4. * u_px);',
    '  gl_FragColor = vec4(c.rgb, c.a * a * u_alpha);',
    '}'].join('\n');

  // ─────────────────────────────────────────────────────────────────────────
  // 可平铺噪声（运行时生成，零体积）：R = fbm 细节，GB = R 的梯度，A = 云用的低频 fbm
  // ─────────────────────────────────────────────────────────────────────────
  function makeNoise() {
    const N = 256;
    let seed = 1337;
    const rnd = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const lat = P => { const a = new Float32Array(P * P); for (let i = 0; i < a.length; i++) a[i] = rnd(); return a; };
    const fbm = (periods) => {
      const out = new Float32Array(N * N);
      let amp = 1, tot = 0;
      for (const P of periods) {
        const g = lat(P), s = P / N;
        for (let y = 0; y < N; y++) {
          const fy = y * s, y0 = Math.floor(fy), ty = fy - y0, y1 = (y0 + 1) % P;
          const wy = ty * ty * (3 - 2 * ty);
          for (let x = 0; x < N; x++) {
            const fx = x * s, x0 = Math.floor(fx), tx = fx - x0, x1 = (x0 + 1) % P;
            const wx = tx * tx * (3 - 2 * tx);
            const a = g[y0 * P + x0], b = g[y0 * P + x1], c = g[y1 * P + x0], d = g[y1 * P + x1];
            out[y * N + x] += amp * (a + (b - a) * wx + (c - a) * wy + (a - b - c + d) * wx * wy);
          }
        }
        tot += amp; amp *= 0.5;
      }
      let lo = 1e9, hi = -1e9;
      for (let i = 0; i < out.length; i++) { out[i] /= tot; if (out[i] < lo) lo = out[i]; if (out[i] > hi) hi = out[i]; }
      for (let i = 0; i < out.length; i++) out[i] = (out[i] - lo) / (hi - lo || 1);
      return out;
    };
    const f1 = fbm([8, 16, 32, 64, 128]);
    const f2 = fbm([4, 8, 16, 32, 64]);
    const px = new Uint8Array(N * N * 4);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = y * N + x;
      const gx = f1[y * N + ((x + 1) % N)] - f1[y * N + ((x + N - 1) % N)];
      const gy = f1[((y + 1) % N) * N + x] - f1[((y + N - 1) % N) * N + x];
      px[i * 4] = f1[i] * 255;
      px[i * 4 + 1] = Math.max(0, Math.min(255, 128 + gx * 900));
      px[i * 4 + 2] = Math.max(0, Math.min(255, 128 + gy * 900));
      px[i * 4 + 3] = f2[i] * 255;
    }
    return px;
  }

  // ─────────────────────────────────────────────────────────────────────────
  function create(canvas, host) {
    const q = typeof location !== 'undefined' ? location.search : '';
    if (/[?&]gl=0\b/.test(q)) return null;
    const DEM = window.DEMTEX;
    if (!DEM || !DEM.jpg || typeof Image === 'undefined' || typeof Float32Array === 'undefined') return null;
    let gl = null;
    const attrs = { alpha: false, antialias: false, depth: false, stencil: false, premultipliedAlpha: false,
      preserveDrawingBuffer: false, powerPreference: 'high-performance' };
    try { gl = canvas.getContext('webgl', attrs) || canvas.getContext('experimental-webgl', attrs); } catch (e) { gl = null; }
    if (!gl || typeof gl.createShader !== 'function') return null;
    try {
      const hp = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT);
      if (!hp || hp.precision < 16) return null;            // 片元 highp 不够：坐标吸附会错位
      if (gl.getParameter(gl.MAX_TEXTURE_SIZE) < Math.max(DEM.w, GW)) return null;
      if (gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS) < 8) return null;
    } catch (e) { return null; }

    // ── 程序 ──
    function sh(type, src) {
      const s = gl.createShader(type);
      gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error('shader: ' + gl.getShaderInfoLog(s));
      return s;
    }
    function prog(vs, fs, attrsList) {
      const p = gl.createProgram();
      gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs));
      attrsList.forEach((a, i) => gl.bindAttribLocation(p, i, a));
      gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('link: ' + gl.getProgramInfoLog(p));
      const u = {};
      const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
      for (let i = 0; i < n; i++) { const inf = gl.getActiveUniform(p, i); u[inf.name.replace(/\[0\]$/, '')] = gl.getUniformLocation(p, inf.name); }
      return { p, u };
    }
    let P_SCR, P_BAKE, P_LINE;
    try {
      P_SCR = prog(VS_SCREEN, FS_SCREEN, ['a_p']);
      P_BAKE = prog(VS_BAKE, FS_BAKE, ['a_p']);
      P_LINE = prog(VS_LINE, FS_LINE, ['a_seg', 'a_cor', 'a_kd']);
    } catch (e) { console.warn('[mapgl]', e.message); return null; }

    const quad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]), gl.STATIC_DRAW);

    function tex(w, h, fmt, filter, wrap, data) {
      const t = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filter);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filter);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap);
      gl.texImage2D(gl.TEXTURE_2D, 0, fmt, w, h, 0, fmt, gl.UNSIGNED_BYTE, data || null);
      return t;
    }
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    const noiseTex = tex(256, 256, gl.RGBA, gl.LINEAR, gl.REPEAT, makeNoise());
    let demTex = null, demReady = false;
    const demImg = new Image();
    demImg.onload = () => {
      if (lost) return;
      demTex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, demTex);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, gl.LUMINANCE, gl.UNSIGNED_BYTE, demImg);
      demReady = true;
    };
    demImg.src = DEM.jpg;
    const cellOf = idx => {
      const c = idx % DEM.cols, r = Math.floor(idx / DEM.cols);
      return [(c * DEM.cw + 1) / DEM.w, (r * DEM.ch + 1.5) / DEM.h, 360 / DEM.w, 180 / DEM.h];
    };

    // ── 帧槽：两张（当前显示 + 预备/形变目标）──
    function mkSlot() {
      return {
        fi: -1, st: 'empty', job: 0, dem: 0,
        geoTex: tex(GW, GH, gl.LUMINANCE_ALPHA, gl.LINEAR, gl.CLAMP_TO_EDGE),
        fieldTex: tex(FW, FH, gl.RGBA, gl.LINEAR, gl.CLAMP_TO_EDGE),
        colTex: tex(GW, GH, gl.RGBA, gl.LINEAR, gl.CLAMP_TO_EDGE),
        stTex: tex(ST_N, 1, gl.RGBA, gl.NEAREST, gl.CLAMP_TO_EDGE),
        fbo: null, vbo: gl.createBuffer(), nVerts: 0, data: null, row: 0,
        stBuf: new Uint8Array(ST_N * 4), stSig: '', occPrev: new Uint8Array(ST_N), rv0: new Float64Array(ST_N), fresh: true
      };
    }
    const slots = [mkSlot(), mkSlot()];
    for (const s of slots) {
      s.fbo = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, s.fbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, s.colTex, 0);
      if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) { gl.bindFramebuffer(gl.FRAMEBUFFER, null); return null; }
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);

    // ── Worker（Blob），起不来就主线程 ──
    let worker = null, jobSeq = 0;
    const pendingJobs = new Map();       // job → slot
    try {
      if (typeof Worker !== 'undefined' && typeof Blob !== 'undefined' && typeof URL !== 'undefined') {
        const src = 'var GEO_PREP=' + GEO_PREP.toString() + ';\nonmessage=function(e){var o=GEO_PREP(e.data);' +
          'postMessage(o,[o.geo.buffer,o.field.buffer,o.lines.buffer]);};';
        worker = new Worker(URL.createObjectURL(new Blob([src], { type: 'text/javascript' })));
        worker.onmessage = e => onPrepared(e.data);
        worker.onerror = ev => { try { ev.preventDefault(); } catch (_) {} worker = null; retryPending(); };
      }
    } catch (e) { worker = null; }
    function runPrep(inp) {
      if (worker) { try { worker.postMessage(inp); return; } catch (e) { worker = null; } }
      setTimeout(() => { try { onPrepared(GEO_PREP(inp)); } catch (e) { console.warn('[mapgl] prep', e); } }, 0);
    }
    const lastInp = new Map();
    function retryPending() { for (const [job] of pendingJobs) { const inp = lastInp.get(job); if (inp) runPrep(inp); } }
    function onPrepared(o) {
      const s = pendingJobs.get(o.job);
      pendingJobs.delete(o.job); lastInp.delete(o.job);
      if (!s || s.job !== o.job || lost) return;
      s.data = o; s.row = 0; s.st = 'upload';
    }

    function load(s, fi) {
      s.fi = fi; s.st = 'prep'; s.job = ++jobSeq; s.data = null; s.stSig = ''; s.fresh = true;
      const job = s.job;
      host.frameData(fi).then(d => {
        if (s.job !== job || lost) return;
        s.dem = d.dem;
        const inp = { job, fi, gw: GW, gh: GH, R: SDF_R, fw: FW, fh: FH,
          land: d.land || [], patches: d.patches || [], regions: d.regions || [], seas: d.seas || [],
          tint: d.tint, T: d.T };
        pendingJobs.set(job, s); lastInp.set(job, inp);
        runPrep(inp);
      }).catch(() => { if (s.job === job) { s.st = 'empty'; s.fi = -1; failT = performance.now(); } });
    }

    // 上传/烘焙：每次 rAF 最多推进一步，单步 ≤512 KB
    function pumpUpload(s) {
      const d = s.data;
      if (s.st !== 'upload' || !d) return false;
      if (s.row < GH) {
        const r1 = Math.min(GH, s.row + STRIP);
        gl.bindTexture(gl.TEXTURE_2D, s.geoTex);
        gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, s.row, GW, r1 - s.row, gl.LUMINANCE_ALPHA, gl.UNSIGNED_BYTE,
          d.geo.subarray(s.row * GW * 2, r1 * GW * 2));
        s.row = r1;
        return true;
      }
      if (!demReady) return false;
      gl.bindTexture(gl.TEXTURE_2D, s.fieldTex);
      gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, FW, FH, gl.RGBA, gl.UNSIGNED_BYTE, d.field);
      gl.bindBuffer(gl.ARRAY_BUFFER, s.vbo);
      gl.bufferData(gl.ARRAY_BUFFER, d.lines, gl.STATIC_DRAW);
      s.nVerts = d.nVerts;
      bake(s);
      s.data = null; s.st = 'ready';
      return true;
    }
    function bindTex(unit, t) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); }
    function bake(s) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, s.fbo);
      gl.viewport(0, 0, GW, GH);
      gl.disable(gl.BLEND);
      gl.useProgram(P_BAKE.p);
      bindTex(0, demTex); bindTex(1, s.fieldTex); bindTex(2, s.geoTex); bindTex(3, noiseTex);
      gl.uniform1i(P_BAKE.u.u_dem, 0); gl.uniform1i(P_BAKE.u.u_field, 1);
      gl.uniform1i(P_BAKE.u.u_geo, 2); gl.uniform1i(P_BAKE.u.u_noise, 3);
      gl.uniform4fv(P_BAKE.u.u_cell, cellOf(s.dem));
      gl.bindBuffer(gl.ARRAY_BUFFER, quad);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
      gl.drawArrays(gl.TRIANGLES, 0, 6);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      bufW = -1;     // 视口要重设
    }

    // ── 显示状态 ──
    let cur = null, morph = null, lost = false, raf = 0, failT = -1e9;
    let bufW = -1, bufH = -1, scale = 1, maxScale = 1.5;
    const PX_CAP = 1.15e6;
    let lastSig = '', lastDraw = 0, dtEma = 16.7, slowT = 0, fastT = 0, lastNow = 0;

    function pickSlotFor(fi) { return slots.find(s => s.fi === fi && s.st !== 'empty') || null; }
    function freeSlot() {
      return slots.find(s => s !== cur && (!morph || (s !== morph.a && s !== morph.b))) || null;
    }

    function updState(s, now) {
      const sig = host.state(s.fi, s.stBuf);
      let anim = false;
      // 扩张动画：某区从「未占」变成「已占」→ 记起点，B 通道按 1.1 s 推到 1
      for (let j = 1; j < ST_N; j++) {
        const o = s.stBuf[j * 4] > 0 ? 1 : 0;
        if (o && !s.occPrev[j]) s.rv0[j] = s.fresh ? -1e9 : now;
        s.occPrev[j] = o;
        if (o) {
          const p = Math.min(1, (now - s.rv0[j]) / 1100);
          s.stBuf[j * 4 + 2] = Math.round(p * 255);
          if (p < 1) anim = true;
        } else s.stBuf[j * 4 + 2] = 0;
      }
      s.fresh = false;
      if (sig !== s.stSig || anim || s._anim) {
        s.stSig = sig;
        gl.bindTexture(gl.TEXTURE_2D, s.stTex);
        gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, ST_N, 1, gl.RGBA, gl.UNSIGNED_BYTE, s.stBuf);
        s._anim = anim;
        return true;
      }
      return false;
    }

    function resizeBuf(v) {
      const want = Math.min(maxScale, Math.sqrt(PX_CAP / Math.max(1, v.W * v.H)));
      const sc = Math.max(0.5, Math.min(want, scale));
      const w = Math.max(1, Math.round(v.W * sc)), h = Math.max(1, Math.round(v.H * sc));
      if (w !== canvas.width || h !== canvas.height) { canvas.width = w; canvas.height = h; }
      if (w !== bufW || h !== bufH) { bufW = w; bufH = h; gl.viewport(0, 0, w, h); return true; }
      return false;
    }

    function render(now, v, fx, slotA, slotB, m) {
      const W = bufW, H = bufH;
      const pxs = W / v.W;                         // 设备 px / CSS px
      const pd = v.pd * pxs;                       // 设备 px / 度
      gl.disable(gl.BLEND);
      gl.clearColor(0.03, 0.085, 0.165, 1);
      gl.clear(gl.COLOR_BUFFER_BIT);
      // 屏幕底图
      const U = P_SCR.u;
      gl.useProgram(P_SCR.p);
      const B = slotB || slotA;
      bindTex(0, slotA.geoTex); bindTex(1, B.geoTex); bindTex(2, slotA.colTex); bindTex(3, B.colTex);
      bindTex(4, demTex); bindTex(5, noiseTex); bindTex(6, slotA.stTex); bindTex(7, B.stTex);
      gl.uniform1i(U.u_geoA, 0); gl.uniform1i(U.u_geoB, 1); gl.uniform1i(U.u_colA, 2); gl.uniform1i(U.u_colB, 3);
      gl.uniform1i(U.u_dem, 4); gl.uniform1i(U.u_noise, 5); gl.uniform1i(U.u_stA, 6); gl.uniform1i(U.u_stB, 7);
      gl.uniform4f(U.u_view, v.cLon, v.cLat, 1 / pd, 0);
      gl.uniform2f(U.u_half, W / 2, H / 2);
      gl.uniform4fv(U.u_cellA, cellOf(slotA.dem));
      gl.uniform4fv(U.u_cellB, cellOf(B.dem));
      gl.uniform1f(U.u_m, slotB ? m : 0);
      gl.uniform1f(U.u_pxTex, pd * 360 / GW);
      const k = v.k || 1;
      gl.uniform1f(U.u_det, Math.min(1, Math.max(0, (k - 1.2) / 3)));
      gl.uniform1f(U.u_t, now / 1000);
      gl.uniform1f(U.u_pulse, fx.pulse || 0);
      gl.uniform1f(U.u_crisis, fx.crisis || 0);
      const ovA = slotB ? Math.max(0, 1 - 2 * m) : 1, ovB = slotB ? Math.max(0, 2 * m - 1) : 0;
      gl.uniform1f(U.u_ovA, ovA); gl.uniform1f(U.u_ovB, ovB);
      gl.uniform1f(U.u_smooth, k > 2.2 ? 1 : 0);
      const cl = fx.clouds === false ? 0 : Math.max(0, Math.min(1, 1.1 - (k - 1) * 0.2));
      gl.uniform1f(U.u_clouds, cl);
      gl.uniform1f(U.u_grid, 0.045);
      gl.uniform1f(U.u_pd, pd);
      gl.bindBuffer(gl.ARRAY_BUFFER, quad);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
      gl.disableVertexAttribArray(1); gl.disableVertexAttribArray(2);
      gl.drawArrays(gl.TRIANGLES, 0, 6);
      // 线
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      gl.useProgram(P_LINE.p);
      const L = P_LINE.u;
      gl.uniform4f(L.u_view, v.cLon, v.cLat, pd, 0);
      gl.uniform2f(L.u_half, W / 2, H / 2);
      gl.uniform1f(L.u_hw, 0.9 * pxs + 1);
      gl.uniform1f(L.u_px, pxs);
      gl.uniform1f(L.u_pulse, fx.pulse || 0);
      gl.uniform1f(L.u_faint, Math.max(0.55, Math.min(1, 0.45 + k * 0.25)));
      gl.uniform1i(L.u_st, 0);
      const drawLines = (s, a, sel) => {
        if (!s.nVerts || a <= 0.01) return;
        bindTex(0, s.stTex);
        gl.uniform1f(L.u_alpha, a);
        gl.uniform1f(L.u_sel, sel);
        gl.uniform1f(L.u_selA, fx.selA || 0);
        gl.bindBuffer(gl.ARRAY_BUFFER, s.vbo);
        gl.enableVertexAttribArray(0); gl.enableVertexAttribArray(1); gl.enableVertexAttribArray(2);
        gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 40, 0);
        gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 40, 16);
        gl.vertexAttribPointer(2, 2, gl.FLOAT, false, 40, 32);
        gl.drawArrays(gl.TRIANGLES, 0, s.nVerts);
      };
      if (slotB) {
        drawLines(slotA, (1 - m) * (1 - m), host.selJ(slotA.fi));
        drawLines(slotB, m * m, host.selJ(slotB.fi));
      } else drawLines(slotA, 1, host.selJ(slotA.fi));
      gl.disableVertexAttribArray(1); gl.disableVertexAttribArray(2);
      gl.disable(gl.BLEND);
    }

    function frame(now) {
      raf = requestAnimationFrame(frame);
      if (lost) return;
      const dt = lastNow ? now - lastNow : 16.7;
      lastNow = now;
      let v;
      try {
        if (host.hidden()) { lastSig = ''; return; }
        v = host.view();
      } catch (e) { return; }
      if (!v || !v.W || !v.H) return;
      const fi = host.fi();
      // 1 管线：结果上传 / 烘焙（每帧至多一步）
      let busy = false;
      for (const s of slots) if (s.st === 'upload') { busy = pumpUpload(s) || busy; break; }
      // 2 当前帧
      const tgt = pickSlotFor(fi);
      if (!tgt) {
        const fr = freeSlot();
        if (fr && now - failT > 2000) load(fr, fi);
      } else if (tgt.st === 'ready' && tgt !== cur && !morph) {
        if (!cur) cur = tgt;
        else morph = { a: cur, b: tgt, t0: now };
      }
      // 3 预取下一帧（空闲时）：换帧那一刻它已经烘好，形变立刻开始
      if (!busy && !morph && cur && cur.fi === fi && fi + 1 <= host.maxFi() && now - failT > 2000) {
        const fr = freeSlot();
        if (fr && fr.fi !== fi + 1) load(fr, fi + 1);
      }
      if (!cur) return;
      // 4 形变
      let m = 0;
      if (morph) {
        const u = Math.min(1, (now - morph.t0) / MORPH_MS);
        m = u * u * (3 - 2 * u);
        if (u >= 1) { cur = morph.b; morph = null; m = 0; }
      }
      const resized = resizeBuf(v);
      const fx = host.fx();
      let stCh = updState(cur, now);
      if (morph) stCh = updState(morph.b, now) || stCh;
      const sig = v.cLon + ',' + v.cLat + ',' + v.pd + ',' + bufW + ',' + bufH;
      const animating = !!morph || stCh || resized || sig !== lastSig || !!fx.anim;
      const cloudTick = now - lastDraw > 33;
      if (!animating && !cloudTick) return;
      lastSig = sig;
      lastDraw = now;
      render(now, v, fx, morph ? morph.a : cur, morph ? morph.b : null, m);
      // 5 自适应分辨率：只在「每帧都在画」的时候判（静止时 30 Hz，帧间隔不代表负载）
      if (animating) {
        dtEma += (Math.min(dt, 60) - dtEma) * 0.08;
        if (dtEma > 19.5) { slowT += dt; fastT = 0; } else if (dtEma < 17.2) { fastT += dt; slowT = 0; }
        if (slowT > 1200 && scale > 0.6) { scale = Math.max(0.6, Math.min(scale, bufW / v.W) * 0.85); slowT = 0; }
        if (fastT > 5000 && scale < maxScale) { scale = Math.min(maxScale, scale * 1.12); fastT = 0; }
      }
    }

    canvas.addEventListener('webglcontextlost', e => {
      e.preventDefault(); lost = true; cancelAnimationFrame(raf);
      try { if (worker) worker.terminate(); } catch (_) {}
      try { host.onLost && host.onLost(); } catch (_) {}
    }, false);

    maxScale = Math.min(1.5, window.devicePixelRatio || 1);
    scale = maxScale;
    raf = requestAnimationFrame(frame);
    return {
      ok: true,
      // 当前显示的帧是否已就绪（宿主据此决定首屏是否还要 2D 兜底）
      ready: () => !!cur,
      busy: () => slots.some(s => s.st === 'prep' || s.st === 'upload') || !!morph,
      scale: () => (bufW > 0 && lastNow ? bufW : 0),
      kick: () => { lastSig = ''; },
      destroy: () => { lost = true; cancelAnimationFrame(raf); try { if (worker) worker.terminate(); } catch (_) {} }
    };
  }

  window.MapGL = { create, GEO_PREP };
})();
