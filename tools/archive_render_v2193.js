// 归档：v2.190–v2.193 的帧间插值渲染链（刚体旋转 / 收缩生长 / SDF / WebGL）。
// 2026-10-28 用户否掉了帧间插值（"精度还是 5Ma"），运行时不再注入这一段。
// 保留是为了留档：里面每一个坑（四元数归一化、弧长对应、串环方向、sampler 绑定…）
// 都是量出来的，将来若要重做高分辨率插值，从这里起步比从零开始省事。

// 刚体旋转：真实板块在球面上是绕**欧拉极**转的，不是经纬度上的直线平移。
// 烘出来的每个环带一个单位四元数（int16 ×32767），前端按 R(t)=exp(t·log R)
// 把它转过去——形状严格不变（同板内任意两点的角距恒定），不会"呼吸"。
const D2R=Math.PI/180, R2D=180/Math.PI;
function qdec(v){
  if(!v) return null;
  // **先归一化**。存的是 int16 量化后的四元数 (x,y,z,w)×32767：小转角的
  // w 会被四舍五入到 32767 整，而 x,y,z 还留着几十上百的非零值。直接拿
  // w/32767 当模长用就得到 1.0，acos(1)=0 —— 0.6° 这样的真实转动被整个
  // 吞掉，那一整块板就"不动"了（v2.191 实测 193 Ma 有 56 个环这样冻着）。
  let x=v[0]/32767, y=v[1]/32767, z=v[2]/32767, w=v[3]/32767;
  const n=Math.sqrt(x*x+y*y+z*z+w*w);
  if(!(n>1e-9)) return null;
  x/=n; y/=n; z/=n; w/=n;
  if(w<0){ x=-x; y=-y; z=-z; w=-w; }   // 四元数双覆盖：统一取 w≥0 的那个
  const ang=2*Math.acos(Math.min(1,w));
  if(ang<1e-7) return null;
  const s=Math.sqrt(Math.max(1e-12,1-w*w));
  return {ax:x/s, ay:y/s, az:z/s, ang:ang};
}

// 解码一对：把 A/B 两侧的 int16 经纬度折成**单位向量**，并把
// res = B − R·A（球面弦向量）算好。这两个数组只在换对时算一次，
// 之后每帧只是矩阵乘 + 一个 atan2/asin。
// 为什么先折成三维：经纬度上的 lerp 会改变点间距离（板块被拉伸）；
// 三维里"旋转 + 残差"才是刚体运动，端点又由 res 保证精确落在 B 上。
// 只留最近三对：33 对全解码约 7 MB 内存，而任何时候最多用到相邻两对。
const _PC=new Map();
// ?nocont 关掉插值：用来 A/B 对比"同一帧插值 vs 原生"，也是出问题时的回退开关。
const NO_CONT=location.search.indexOf('nocont')>=0;
// ?sdf 走新的场/位移场渲染（v2.192）。默认关，与旧路径并行对照。
const USE_SDF=location.search.indexOf('sdf')>=0;
// ?gl 走 WebGL 渲染器（v2.193）：陆地/区/区界/选中都由一个片元着色器画。
const USE_GL=location.search.indexOf('gl')>=0;
function pairAt(i){
  if(NO_CONT||!CONT||!CONT.pairs||!CONT.pairs[i]) return null;
  let d=_PC.get(i);
  if(d) return d;
  const p=CONT.pairs[i], L=p.land;
  const A16=b64i16(L.a), R16=b64i16(L.r3), rs=1/(L.rsc||30000);
  const nR=L.n.length;
  let tot=0;
  for(let k=0;k<nR;k++) tot+=L.n[k];
  const ua=new Float64Array(tot*3), res=new Float64Array(tot*3);
  const all=new Float64Array(tot*2);   // A 帧原始经纬度（不规整），见 rotInto
  const rings=[];
  let vo=0;
  for(let k=0;k<nR;k++){
    const n=L.n[k], ra=L.refa[k], su=1/((L.scl&&L.scl[k])||100);
    const q=qdec(L.q&&L.q[k]);
    const i2=vo*2;
    for(let t=0;t<n;t++){
      const lo0=ra+A16[i2+t*2]*su, la0=A16[i2+t*2+1]*su;
      const lo=lo0*D2R, la=la0*D2R;
      const cl=Math.cos(la);
      const v=(vo+t)*3;
      ua[v]=cl*Math.cos(lo); ua[v+1]=cl*Math.sin(lo); ua[v+2]=Math.sin(la);
      all[(vo+t)*2]=lo0; all[(vo+t)*2+1]=la0;
      // 残差是烘好的球面弦向量（tgt − R·A），直接读，不用再算一遍旋转
      res[v]=R16[v]*rs; res[v+1]=R16[v+1]*rs; res[v+2]=R16[v+2]*rs;
    }
    rings.push({n:n, off:vo, q:q, wc:(L.wc&&L.wc[k])?1:0});
    vo+=n;
  }
  // 消失的环（shrink）/ 出现的环（grow）。
  // 配不上对 = 这块地在这一帧不存在（海侵淹没、被拼到别的陆块上）。所以它
  // 该做的是**原地收缩成一个点**，或者从上一帧的位置**长出来**。
  // v2.191 第一版把它塞给"最近那块板的旋转 + 到最近岸线的残差"，结果是整块
  // 陆被拽到另一块陆地上 —— 用户看到的"应该收缩的区变成了漂移、还跟别的
  // 陆地重叠"就是这个。
  const dec=s=>{
    const n=s[1].length/2, v=b64i16(s[1]), su=1/(s[2]||100), ref=s[0];
    const u=new Float64Array(n*3), a=new Float64Array(n*2);
    for(let t=0;t<n;t++){
      const lo0=ref+v[t*2]*su, la0=v[t*2+1]*su;
      const lo=lo0*D2R, la=la0*D2R, cl=Math.cos(la);
      u[t*3]=cl*Math.cos(lo); u[t*3+1]=cl*Math.sin(lo); u[t*3+2]=Math.sin(la);
      a[t*2]=lo0; a[t*2+1]=la0;
    }
    const rv=new Float64Array(n*3);
    if(s[6]){ const r6=b64i16(s[6]); for(let k=0;k<n*3;k++) rv[k]=r6[k]*rs; }
    return {n:n, ua:u, al:a, q:qdec(s[3]), wc:s[4]?1:0, tgt:s[5],
            res:(s[6]?rv:null)};
  };
  const shrink=[], grow=[];
  for(const s of (L.shrink||[])) shrink.push(dec(s));
  for(const s of (L.grow||[])) grow.push(dec(s));
  d={ua:ua, all:all, res:res, rings:rings, shrink:shrink, grow:grow,
     reg:L.reg||null, npair:nR, nshrink:shrink.length};
  _PC.set(i,d);
  if(_PC.size>3){
    for(const k of _PC.keys()){ if(k!==i){ _PC.delete(k); break; } }
  }
  return d;
}
// 复用缓冲：一次转一个环。播放时每秒要跑几十次，不能每次新建数组。
// `out` 太小就换一块新的——**调用方必须用返回值**，不能还引用 _BUF。
let _BUF=new Float64Array(512);
// 单位向量 → 按 q 转 t 倍 → 经纬度（度）。res 为 null 时纯旋转（孤环没有
// B 侧对应点）。t=0 时矩阵是单位阵、残差不加，出来的就是 A 的原始经纬度。
//
// `al` 是这条环在 A 帧里的**原始**经纬度（未经 atan2 规整）。每转完一个点要
// 把它按回 al 所在的那个 360° 分支：`lon += 360·round((al−lon)/360)`。
// 不这么做的后果 v2.191 实测过：atan2 一律给 ±180 内的值，绕极陆带的闭合边
// （"接缝弦"）就从它原来的经度跳到反子午线上，多边形被重新剪了一刀——
// 填充面积整块变样。f=0 本该与原生逐像素相同，当时差到 43%（v2.190 是 0.4%）。
// 按回原分支之后 f=0 精确复现 A，且这个选择随 t 连续变化（每步转角 <12°，
// 不可能跨 180°）。
function rotInto(ua, al, j0, res, n, q, t, out){
  if(out.length<n*2) out=new Float64Array(n*2);
  let m0=1,m1=0,m2=0,m3=0,m4=1,m5=0,m6=0,m7=0,m8=1;
  const a=(q&&q.ang>1e-9)?q.ang*t:0;
  if(a>1e-9){
    const c=Math.cos(a), s=Math.sin(a), C=1-c, x=q.ax, y=q.ay, z=q.az;
    m0=c+x*x*C;   m1=x*y*C-z*s; m2=x*z*C+y*s;
    m3=y*x*C+z*s; m4=c+y*y*C;   m5=y*z*C-x*s;
    m6=z*x*C-y*s; m7=z*y*C+x*s; m8=c+z*z*C;
  }
  // 残差用 **t³** 而不是 t 介入。
  // 残差是"两帧之间真实的形状差"，它必须在 t=1 时全额生效（否则落不到下一帧
  // 上，换帧就跳）。但线性介入意味着从 t=0 起就在拉扯形状，全程都在变形 ——
  // 用户看到的就是"莫名其妙地扭曲"。
  // 改成 t³：t=0.5 时只施加 12.5%，t=0.8 时 51%，t=0.95 时 86%。于是前八成
  // 时间基本是纯刚体旋转，形状差在末尾 0.1 秒里收敛。端点仍然精确。
  const tt=t*t*t;
  const hr=(res&&tt>1e-9);
  const o2=j0*2, o3=j0*3;      // j0 是**顶点**偏移：al/res 各自有 2 / 3 个分量
  for(let i=0;i<n;i++){
    const j=o3+i*3, k=i*2;
    const ax=ua[j], ay=ua[j+1], az=ua[j+2];
    let vx=m0*ax+m1*ay+m2*az, vy=m3*ax+m4*ay+m5*az, vz=m6*ax+m7*ay+m8*az;
    if(hr){ vx+=tt*res[j]; vy+=tt*res[j+1]; vz+=tt*res[j+2]; }
    const d=Math.sqrt(vx*vx+vy*vy+vz*vz)||1;
    const lon=Math.atan2(vy,vx)*R2D, lat=Math.asin(Math.max(-1,Math.min(1,vz/d)))*R2D;
    out[k]=lon+360*Math.round((al[o2+k]-lon)/360);
    out[k+1]=lat;
  }
  return out;
}
// 收缩 / 生长：一条环在两帧之间**出现或消失**时的位置。
// 不是"搬家"，是原地缩放 —— t=1 时所有顶点并成一个点（零面积），
// 或 t=0 时从一个点长出来。两端都精确：t=0 复现 A（生长环零面积）、
// t=1 零面积（生长环就是 B）。
//   shrink: v = (1−t)·R(t)·A + t·c1
//   grow:   v = t·B + (1−t)·c0        （生长环不转：它本来就在 B 的位置上）
function blendInto(ua, al, j0, n, q, t, tgt, grow, out){
  if(out.length<n*2) out=new Float64Array(n*2);
  let m0=1,m1=0,m2=0,m3=0,m4=1,m5=0,m6=0,m7=0,m8=1;
  const a=(grow||!q||q.ang<=1e-9)?0:q.ang*t;
  if(a>1e-9){
    const c=Math.cos(a), s2=Math.sin(a), C=1-c, x=q.ax, y=q.ay, z=q.az;
    m0=c+x*x*C;   m1=x*y*C-z*s2; m2=x*z*C+y*s2;
    m3=y*x*C+z*s2; m4=c+y*y*C;   m5=y*z*C-x*s2;
    m6=z*x*C-y*s2; m7=z*y*C+x*s2; m8=c+z*z*C;
  }
  const w  = grow? t : (1-t);      // 顶点几何的权重
  const wt = 1-w;                  // 目标点的权重
  const o2=j0*2, o3=j0*3;
  const tx=tgt[0], ty=tgt[1], tz=tgt[2];
  for(let i=0;i<n;i++){
    const j=o3+i*3, k=i*2;
    const ax=ua[j], ay=ua[j+1], az=ua[j+2];
    let vx=m0*ax+m1*ay+m2*az, vy=m3*ax+m4*ay+m5*az, vz=m6*ax+m7*ay+m8*az;
    vx=w*vx+wt*tx; vy=w*vy+wt*ty; vz=w*vz+wt*tz;
    const d=Math.sqrt(vx*vx+vy*vy+vz*vz)||1;
    const lon=Math.atan2(vy,vx)*R2D, lat=Math.asin(Math.max(-1,Math.min(1,vz/d)))*R2D;
    out[k]=lon+360*Math.round((al[o2+k]-lon)/360);
    out[k+1]=lat;
  }
  return out;
}

// flat 环（度）→ 当前 Path2D 的若干子路径。跨度跨两圈的只画一份，
// 否则环极的陆带会多出两条竖缝（与 shifts() 同一套判据）。
//
// **不 closePath**（v2.190 的性能发现）：SkPath 是写时复制的，close() 会把
// 当时已经攒下的**全部**点复制一遍——于是 N 个环、V 个顶点就是 O(N·V) 的
// 拷贝。实测 142 个环、7694 点、426 次 closePath：去掉这 426 次，建路径从
// 2.18 ms 掉到 0.31 ms；整条陆地路径（三份平移共 2.3 万点）从 17 ms 掉到
// 3 ms 以内。陆地这条路径只用来 fill/clip，而 fill 与 clip 都会**隐式闭合**
// 子路径（nonzero 规则下与显式闭合逐像素相同），所以这里省得毫无代价。
// 只有需要 **stroke** 的路径（区界、选中描边）才必须真的闭合——描边不会
// 替你收尾，留一段缺口就是一圈亮线的缺口。
function pushRing(p, r, n, wc){
  // 画几份用烘好的 `wc`，**不再按当前坐标现算**（v2.191）。
  // 现算有两个毛病：① 板上一个点转过 349° 那条线，份数就翻，而翻是发生在
  // 动画中途的，画面上就是"突然多出一条竖边"；② t=1 时坐标是"旋转+残差"，
  // 与下一帧原生用的原始坐标不是同一个值，份数一旦不同，端点就整整差一条
  // 陆带（实测端点差异 2% 里的大头就是它）。
  // `wc` 由烘焙按**原始**数据定：1 = 绕极陆带只画一份，0 = 按 ±360 画三份。
  // 与原生 landPath 的判据（原始跨度 >=3490 千分之一度 = 349°）同源。
  const sh=wc?[0]:SHIFT;
  for(const dx of sh){
    p.moveTo(sx(r[0]+dx), sy(r[1]));
    for(let i=2;i<n*2;i+=2) p.lineTo(sx(r[i]+dx), sy(r[i+1]));
  }
}
// 陆地轮廓：每块陆地绕自己的欧拉极转 t 倍，再叠上到 B 的残差（端点精确）。
// 没有插值数据就退回「最近关键帧硬切」。
//
// 缓存（v2.190）：键 = 帧 + f（量化到 1/1024）+ 相机 + 画布。中段一对有
// 6385 个顶点，建一次约 10 ms；而同一个 f 上经常要连画好几遍（换选中区、
// 开合面板、拖滑块松手后的两次 change、窗口 resize）。f 量化到 1/1024
// 是刻意的：5 Myr 一步的位移在 1/1024 上不到 0.1 px，肉眼无差，但让
// 「同一时刻重画」全部命中。Path2D 里的坐标已经把相机烘进去了，所以
// 相机与画布尺寸必须进键，否则平移后还在用旧路径。
let _LPC={key:'', p:null};
// ═══ SDF 陆地场（v2.192）════════════════════════════════════════════════
//
// 为什么换掉"逐环对应 + 逐点残差"：环级对应本身就是病根 —— 相邻两帧的环集合
// 不同（合并/分裂、±26 环）、巨蛇形的大陆按质心配不上对、拐角会被投影切掉。
// 这一层改成欧拉视角：每帧一个标量场（陆地到这里有多远），每块板一个旋转
// （位移场），渲染时把两张场各自沿自己的刚体运动"推"到当前时刻再混合。
//
//   sdf(t) = (1−t)·SDF_A( R_A(−t)·x ) + t·SDF_B( R_B(1−t)·x )
//
// 每条性质都是构造出来的：
//   · 每块板的物质只做刚体运动 → 不可能剪切海岸线（"扭曲"没有生存空间）
//   · t=0 就是 SDF_A、t=1 就是 SDF_B → 两端精确，换帧不跳
//   · 断裂 / 合并由零等值线自然产生 → 不需要环路配对
//
// 成本的关键：**重画时不算三角函数**。每帧预烘两张 0.5° 网格（SDF）和一张
// 1° 网格（位移场），重画时每格只做查表 + 双线性插值。
const SDF_D = 0.5;                    // SDF 网格步长（度）
const SDF_NX = Math.round(360 / SDF_D), SDF_NY = Math.round(180 / SDF_D);
const SDF_N = SDF_NX * SDF_NY;
const FAR = 1200;                     // 远处哨兵：1/100 度 → 12°
const _SDFC = new Map();

function sdfBuild(fi){
  let S = _SDFC.get(fi);
  if(S) return S;
  const F = D.frames[fi];
  const d = new Int16Array(SDF_N);
  const inside = new Uint8Array(SDF_N);

  // ── ① 光栅化：非零绕数扫描线，与前端 fill 同规则（内环是反向的洞）
  // 交点按**小数位置**排，再按格心比较 —— 用整数列号近似会整体偏半格，
  // 那是 1.8 px，f=0 就与原图对不上了。
  const rings = [];
  for(const g of F.land){
    const n = g.length >> 1;
    const lon = new Float32Array(n), lat = new Float32Array(n);
    for(let i = 0; i < n; i++){ lon[i] = g[i*2] / 10; lat[i] = g[i*2+1] / 10; }
    rings.push({n: n, lon: lon, lat: lat});
  }
  const xs = new Float64Array(4096), ds = new Int8Array(4096);
  for(let iy = 0; iy < SDF_NY; iy++){
    const y = -90 + (iy + 0.5) * SDF_D;
    let m = 0;
    for(const r of rings){
      for(let i = 0; i < r.n; i++){
        const j = (i + 1) % r.n;
        const y0 = r.lat[i], y1 = r.lat[j];
        if((y0 <= y) === (y1 <= y)) continue;
        const t = (y - y0) / (y1 - y0);
        if(m >= xs.length) break;
        xs[m] = r.lon[i] + (r.lon[j] - r.lon[i]) * t;
        ds[m] = (y1 > y0) ? 1 : -1;
        m++;
      }
    }
    if(!m) continue;
    // 插入排序：每行只有几十个交点
    for(let i = 1; i < m; i++){
      const kv = xs[i], kd = ds[i];
      let j = i - 1;
      while(j >= 0 && xs[j] > kv){ xs[j+1] = xs[j]; ds[j+1] = ds[j]; j--; }
      xs[j+1] = kv; ds[j+1] = kd;
    }
    let p = 0, w = 0;
    const base = iy * SDF_NX;
    for(let ix = 0; ix < SDF_NX; ix++){
      const xc = -180 + (ix + 0.5) * SDF_D;
      while(p < m && xs[p] < xc){ w += ds[p]; p++; }
      if(w !== 0) inside[base + ix] = 1;
    }
  }

  // ── ② 边界带：给"与四邻异号"的格子算**精确**距离
  // 零等值线只会穿过这些格子之间，所以它们必须准；带外用 chamfer 传到够用。
  const BK = 2;                                   // bucket 边长（度）
  const BNX = Math.round(360 / BK), BNY = Math.round(180 / BK);
  const sarr = [];
  for(const r of rings){
    for(let i = 0; i < r.n; i++){
      const j = (i + 1) % r.n;
      const x0 = r.lon[i], y0 = r.lat[i], x1 = r.lon[j], y1 = r.lat[j];
      if(Math.abs(x1 - x0) > 300) continue;       // 接缝弦是剪口，不是岸
      const bi = Math.min(BNX-1, Math.max(0, Math.floor((x0 + 180) / BK)));
      const bj = Math.min(BNY-1, Math.max(0, Math.floor((y0 + 90) / BK)));
      sarr.push(x0, y0, x1, y1, bi + bj * BNX);
    }
  }
  const ns = sarr.length / 5;
  const bstart = new Int32Array(BNX * BNY + 1);
  for(let k = 0; k < ns; k++) bstart[sarr[k*5+4] + 1]++;
  for(let i = 0; i < BNX * BNY; i++) bstart[i+1] += bstart[i];
  const slot = bstart.slice(0, BNX * BNY);
  const bord = new Int32Array(ns);
  for(let k = 0; k < ns; k++) bord[slot[sarr[k*5+4]]++] = k;

  const segDist = (px, py, k) => {
    const x0 = sarr[k*5], y0 = sarr[k*5+1], x1 = sarr[k*5+2], y1 = sarr[k*5+3];
    const dx = x1 - x0, dy = y1 - y0, L2 = dx*dx + dy*dy;
    let t = L2 > 0 ? ((px - x0) * dx + (py - y0) * dy) / L2 : 0;
    if(t < 0) t = 0; else if(t > 1) t = 1;
    const ax = px - (x0 + dx * t), ay = py - (y0 + dy * t);
    return Math.sqrt(ax*ax + ay*ay);
  };

  for(let i = 0; i < SDF_N; i++) d[i] = inside[i] ? FAR : -FAR;
  for(let iy = 0; iy < SDF_NY; iy++){
    for(let ix = 0; ix < SDF_NX; ix++){
      const i = iy * SDF_NX + ix, s = inside[i];
      const nb = (ix > 0 && inside[i-1] !== s) || (ix < SDF_NX-1 && inside[i+1] !== s)
              || (iy > 0 && inside[i-SDF_NX] !== s) || (iy < SDF_NY-1 && inside[i+SDF_NX] !== s);
      if(!nb) continue;
      const px = -180 + (ix + 0.5) * SDF_D, py = -90 + (iy + 0.5) * SDF_D;
      const bi = Math.floor((px + 180) / BK), bj = Math.floor((py + 90) / BK);
      let best = 1e9;
      for(let bjj = Math.max(0, bj-1); bjj <= Math.min(BNY-1, bj+1); bjj++)
        for(let bii = Math.max(0, bi-1); bii <= Math.min(BNX-1, bi+1); bii++){
          const b = bii + bjj * BNX;
          for(let q = bstart[b]; q < bstart[b+1]; q++){
            const L = segDist(px, py, bord[q]);
            if(L < best) best = L;
          }
        }
      d[i] = Math.round((s ? best : -best) * 100);
    }
  }
  // ── ③ chamfer 补带外：正一遍、反一遍（标准两遍，别在同一遍里混方向）
  const relax = (i, j, w) => {
    if(inside[j] !== inside[i]) return;
    const v = Math.abs(d[j]) + w;
    if(v < Math.abs(d[i])) d[i] = inside[i] ? v : -v;
  };
  for(let iy = 0; iy < SDF_NY; iy++) for(let ix = 0; ix < SDF_NX; ix++){
    const i = iy * SDF_NX + ix;
    if(ix > 0) relax(i, i-1, 100);
    if(iy > 0) relax(i, i-SDF_NX, 100);
  }
  for(let iy = SDF_NY - 1; iy >= 0; iy--) for(let ix = SDF_NX - 1; ix >= 0; ix--){
    const i = iy * SDF_NX + ix;
    if(ix < SDF_NX-1) relax(i, i+1, 100);
    if(iy < SDF_NY-1) relax(i, i+SDF_NX, 100);
  }

  S = {d: d, inside: inside};
  _SDFC.set(fi, S);
  if(_SDFC.size > 3){ for(const k of _SDFC.keys()){ if(k !== fi){ _SDFC.delete(k); break; } } }
  return S;
}

// 双线性采样（单位 1/100 度）。经度环绕，纬度夹边。
function sdfAt(S, lon, lat){
  const d = S.d;
  const fx = (lon + 180) / SDF_D - 0.5, fy = (lat + 90) / SDF_D - 0.5;
  const ix = Math.floor(fx), tx = fx - ix;
  let iy = Math.floor(fy); const ty = fy - iy;
  if(iy < 0) iy = 0; else if(iy > SDF_NY - 2) iy = SDF_NY - 2;
  const i0 = ((ix % SDF_NX) + SDF_NX) % SDF_NX, i1 = (i0 + 1) % SDF_NX;
  const r0 = iy * SDF_NX, r1 = r0 + SDF_NX;
  const a = d[r0+i0], b = d[r0+i1], c = d[r1+i0], e = d[r1+i1];
  return (a + (b - a) * tx) * (1 - ty) + (c + (e - c) * tx) * ty;
}

// ═══ 位移场 + 等值线（v2.192）═══════════════════════════════════════════
//
// 位移场：每块板绕自己的欧拉极转一步，在经纬度上就是一张 Δlon/Δlat 的向量场。
// 按 1° 网格预烘一次，重画时只查表 + 双线性 —— **重画路径上不允许出现三角函数**，
// 那是逐格 atan2 的成本（259k 格 × 2 次 ≈ 60 ms），整页会卡。
//
// 板怎么分：按四元数聚类（骑邻居的环本来就直接共用同一个 q，量化后完全相等），
// 得到 18–50 块板。板的分区用"把环的轮廓按板号刷到网格上，再多源 BFS 传播" ——
// 这样每条海岸的邻域一定是它自己那块板，不会出现 Voronoi 边界切穿大陆、
// 海岸线在两块板的交界处被撕开的情况。
const DSP_D = 1.0, DSP_NX = 360, DSP_NY = 180, DSP_N = DSP_NX * DSP_NY;
const _DSPC = new Map();

function dispBuild(si, P){
  let Dd = _DSPC.get(si);
  if(Dd) return Dd;
  // ── 板聚类：key 用解码后的轴角（骑邻居的环共享同一个 q，量化后相等）
  const groups = new Map();
  const ents = [];
  for(const R of P.rings) ents.push({n: R.n, ua: P.ua, off: R.off, q: R.q});
  for(const s of P.shrink) ents.push({n: s.n, ua: s.ua, off: 0, q: s.q});
  for(const s of P.grow) ents.push({n: s.n, ua: s.ua, off: 0, q: s.q});
  for(const e of ents){
    if(!e.q) continue;
    const k = [e.q.ax, e.q.ay, e.q.az, e.q.ang].map(v => Math.round(v * 1e6)).join(',');
    let g = groups.get(k);
    if(!g){ g = {q: e.q, cen: new Float64Array(3), w: 0}; groups.set(k, g); }
    let cx = 0, cy = 0, cz = 0;
    for(let i = 0; i < e.n; i++){
      const j = (e.off + i) * 3;
      cx += e.ua[j]; cy += e.ua[j+1]; cz += e.ua[j+2];
    }
    const w = e.n;
    g.cen[0] += cx / w * w; g.cen[1] += cy / w * w; g.cen[2] += cz / w * w;
    g.w += w;
  }
  const plates = [];
  for(const g of groups.values()){
    const L = Math.hypot(g.cen[0], g.cen[1], g.cen[2]) || 1;
    plates.push({q: g.q, cen: [g.cen[0]/L, g.cen[1]/L, g.cen[2]/L]});
  }
  // ── 板号刷到网格：把每条环的顶点打进最近的格子，占位为它的板号
  const lab = new Int16Array(DSP_N).fill(-1);
  const entPlate = [];
  {
    let k = 0;
    for(const e of ents){
      if(!e.q){ entPlate.push(-1); continue; }
      const key = [e.q.ax, e.q.ay, e.q.az, e.q.ang].map(v => Math.round(v * 1e6)).join(',');
      // 找到同 key 的板序号
      let idx = -1;
      for(let t = 0; t < plates.length; t++){
        const p = plates[t];
        if([p.q.ax,p.q.ay,p.q.az,p.q.ang].map(v=>Math.round(v*1e6)).join(',') === key){ idx = t; break; }
      }
      entPlate.push(idx);
      for(let i = 0; i < e.n; i++){
        const j = (e.off + i) * 3;
        const vx = e.ua[j], vy = e.ua[j+1], vz = e.ua[j+2];
        const lon = Math.atan2(vy, vx) * 180 / Math.PI, lat = Math.asin(Math.max(-1, Math.min(1, vz))) * 180 / Math.PI;
        const ix = Math.min(DSP_NX - 1, Math.max(0, Math.floor((lon + 180) / DSP_D)));
        const iy = Math.min(DSP_NY - 1, Math.max(0, Math.floor((lat + 90) / DSP_D)));
        if(idx >= 0) lab[iy * DSP_NX + ix] = idx;
      }
      k++;
    }
  }
  // ── 多源 BFS 传播板号
  const q0 = new Int32Array(DSP_N), q1 = new Int32Array(DSP_N);
  let n0 = 0;
  for(let i = 0; i < DSP_N; i++) if(lab[i] >= 0) q0[n0++] = i;
  let cur = q0, nxt = q1, nc = n0;
  while(nc){
    let nn = 0;
    for(let t = 0; t < nc; t++){
      const i = cur[t], L = lab[i];
      const ix = i % DSP_NX, iy = (i - ix) / DSP_NX;
      if(ix > 0 && lab[i-1] < 0){ lab[i-1] = L; nxt[nn++] = i-1; }
      if(ix < DSP_NX-1 && lab[i+1] < 0){ lab[i+1] = L; nxt[nn++] = i+1; }
      if(iy > 0 && lab[i-DSP_NX] < 0){ lab[i-DSP_NX] = L; nxt[nn++] = i-DSP_NX; }
      if(iy < DSP_NY-1 && lab[i+DSP_NX] < 0){ lab[i+DSP_NX] = L; nxt[nn++] = i+DSP_NX; }
    }
    const tmp = cur; cur = nxt; nxt = tmp; nc = nn;
  }
  // ── 逐格算 Δlon/Δlat（全步长的位移，重画时按 t 缩放）
  const fwd = new Int16Array(DSP_N * 2), bwd = new Int16Array(DSP_N * 2);
  const R2D = 180 / Math.PI, D2R = Math.PI / 180;
  for(let iy = 0; iy < DSP_NY; iy++){
    const lat = -90 + (iy + 0.5) * DSP_D;
    const cl = Math.cos(lat * D2R), sl = Math.sin(lat * D2R);
    for(let ix = 0; ix < DSP_NX; ix++){
      const i = iy * DSP_NX + ix;
      const pl = plates[lab[i]];
      const lon = -180 + (ix + 0.5) * DSP_D;
      const ax = cl * Math.cos(lon * D2R), ay = cl * Math.sin(lon * D2R), az = sl;
      if(!pl) continue;
      const a = (pl.q && pl.q.ang > 1e-9) ? pl.q.ang : 0;
      for(let sgn = 0; sgn < 2; sgn++){
        const ang = sgn ? a : -a;                       // sgn=0: 反推（A 侧）；1: 正推（B 侧）
        let ox = ax, oy = ay, oz = az;
        if(a > 1e-9){
          const c = Math.cos(ang), s = Math.sin(ang), C = 1 - c;
          const x = pl.q.ax, y = pl.q.ay, z = pl.q.az;
          const m0=c+x*x*C, m1=x*y*C-z*s, m2=x*z*C+y*s;
          const m3=y*x*C+z*s, m4=c+y*y*C, m5=y*z*C-x*s;
          const m6=z*x*C-y*s, m7=z*y*C+x*s, m8=c+z*z*C;
          ox = m0*ax+m1*ay+m2*az; oy = m3*ax+m4*ay+m5*az; oz = m6*ax+m7*ay+m8*az;
        }
        const lo2 = Math.atan2(oy, ox) * R2D;
        const la2 = Math.asin(Math.max(-1, Math.min(1, oz))) * R2D;
        let dlo = lo2 - lon;
        if(dlo > 180) dlo -= 360; else if(dlo < -180) dlo += 360;
        const arr = sgn ? fwd : bwd;
        arr[i*2]   = Math.round(dlo * 100);
        arr[i*2+1] = Math.round((la2 - lat) * 100);
      }
    }
  }
  Dd = {fwd: fwd, bwd: bwd, nplate: plates.length, plates: plates, labA: lab};
  _DSPC.set(si, Dd);
  if(_DSPC.size > 2){ for(const k of _DSPC.keys()){ if(k !== si){ _DSPC.delete(k); break; } } }
  return Dd;
}

// 双线性取位移（单位 1/100 度），**两个分量一起取** —— 分两次取会在每格多
// 一倍函数调用与数组读，259k 格上那是十几毫秒。结果写进 out[0]/out[1]。
function dispAt(arr, lon, lat, out){
  const fx = (lon + 180) / DSP_D - 0.5, fy = (lat + 90) / DSP_D - 0.5;
  const ix = Math.floor(fx), tx = fx - ix;
  let iy = Math.floor(fy); const ty = fy - iy;
  if(iy < 0) iy = 0; else if(iy > DSP_NY - 2) iy = DSP_NY - 2;
  const i0 = ((ix % DSP_NX) + DSP_NX) % DSP_NX, i1 = (i0 + 1) % DSP_NX;
  const r0 = (iy * DSP_NX + i0) * 2, r1 = (iy * DSP_NX + i1) * 2;
  const r2 = ((iy+1) * DSP_NX + i0) * 2, r3 = ((iy+1) * DSP_NX + i1) * 2;
  const a0 = arr[r0]   + (arr[r1]   - arr[r0])   * tx;
  const b0 = arr[r2]   + (arr[r3]   - arr[r2])   * tx;
  const a1 = arr[r0+1] + (arr[r1+1] - arr[r0+1]) * tx;
  const b1 = arr[r2+1] + (arr[r3+1] - arr[r2+1]) * tx;
  out[0] = a0 + (b0 - a0) * ty;
  out[1] = a1 + (b1 - a1) * ty;
  return out;
}

// ═══ 等值线：从场到可填充的闭合环（v2.192）═════════════════════════════
//
// 填色要求闭合多边形，所以 marching squares 出来的线段必须**串成环**。
// 不能靠 closePath 收口：Path2D 的 closePath 是 SkPath 的整条拷贝（v2.190
// 实测过，O(环数×顶点数)），这里改成显式 lineTo 回起点，几何上是闭合的，
// 填色完全一样。
//
// 方向：每个环先串成无序的环，再用"场在第一个线段左侧的符号"判内外侧并翻转。
// 这样外轮廓与洞自然反向，非零绕数下洞会被扣掉，不必依赖 case 表的方向约定。
const SDF_BUDGET = 320000;            // 一次重画最多算多少格
const _SDFP = {key: '', p: null};

const _dv = [0, 0];
function sdfFieldAt(SA, SB, Dd, lon, lat, t){
  const ta = t, tb = 1 - t;
  let vA, vB;
  if(ta > 1e-6){
    dispAt(Dd.bwd, lon, lat, _dv);
    vA = sdfAt(SA, lon + ta * _dv[0] * 0.01, lat + ta * _dv[1] * 0.01);
  } else vA = sdfAt(SA, lon, lat);
  if(tb > 1e-6){
    dispAt(Dd.fwd, lon, lat, _dv);
    vB = sdfAt(SB, lon + tb * _dv[0] * 0.01, lat + tb * _dv[1] * 0.01);
  } else vB = sdfAt(SB, lon, lat);
  return ta * vA + tb * vB;
}

function sdfLandPath(t){
  const A = si, B = si + 1;
  if(B >= D.frames.length) return null;
  const P = pairAt(A);
  if(!P) return null;
  const key = A + '|' + (t * 1024 | 0) + '|' + cam.k.toFixed(4) + '|'
            + cam.x.toFixed(6) + '|' + cam.y.toFixed(6) + '|' + W + 'x' + H;
  if(_SDFP.key === key) return _SDFP.p;

  const SA = sdfBuild(A), SB = sdfBuild(B), Dd = dispBuild(A, P);
  // ── 可见经纬窗（留 2 格余量）
  const hx = (W / 2) / PD(), hy = (H / 2) / PD();
  let lon0 = cam.x * 360 - 180 - hx - 2, lon1 = cam.x * 360 - 180 + hx + 2;
  let lat0 = 90 - cam.y * 180 - hy - 2, lat1 = 90 - cam.y * 180 + hy + 2;
  lon0 = Math.max(-180, lon0); lon1 = Math.min(180, lon1);
  lat0 = Math.max(-90, lat0); lat1 = Math.min(90, lat1);
  if(lon1 <= lon0 || lat1 <= lat0) return null;
  let step = SDF_D;
  let nx, ny;
  for(;;){
    nx = Math.ceil((lon1 - lon0) / step) + 1;
    ny = Math.ceil((lat1 - lat0) / step) + 1;
    if(nx * ny <= SDF_BUDGET || step > 4) break;
    step *= 1.25;
  }
  // ── 节点取值
  const V = new Float32Array(nx * ny);
  let vmin=1e9, vmax=-1e9;
  for(let j = 0; j < ny; j++){
    const la = lat0 + j * step;
    for(let i = 0; i < nx; i++){
      const vv = sdfFieldAt(SA, SB, Dd, lon0 + i * step, la, t);
      V[j * nx + i] = vv;
      if(vv<vmin) vmin=vv; if(vv>vmax) vmax=vv;
    }
  }
  // ── marching squares：每格取四个角，按"穿越边"配对出线段
  const seg = [];                       // [x0,y0,x1,y1]
  const ex = [0,0,0,0], ey = [0,0,0,0];
  for(let j = 0; j < ny - 1; j++){
    for(let i = 0; i < nx - 1; i++){
      const v00 = V[j*nx+i], v10 = V[j*nx+i+1], v11 = V[(j+1)*nx+i+1], v01 = V[(j+1)*nx+i];
      const s00 = v00 > 0, s10 = v10 > 0, s11 = v11 > 0, s01 = v01 > 0;
      let n = 0;
      if(s00 !== s10){ ex[n] = lon0 + (i + (v00/(v00-v10))) * step; ey[n] = lat0 + j*step; n++; }
      if(s10 !== s11){ ex[n] = lon0 + (i+1)*step; ey[n] = lat0 + (j + (v10/(v10-v11))) * step; n++; }
      if(s11 !== s01){ ex[n] = lon0 + (i + (v01/(v01-v11))) * step; ey[n] = lat0 + (j+1)*step; n++; }
      if(s01 !== s00){ ex[n] = lon0 + i*step; ey[n] = lat0 + (j + (v00/(v00-v01))) * step; n++; }
      const put = (x0, y0, x1, y1) => {
        if(Math.abs(x1-x0) < 1e-9 && Math.abs(y1-y0) < 1e-9) return;   // 零长段不要
        seg.push(x0, y0, x1, y1);
      };
      if(n === 2) put(ex[0], ey[0], ex[1], ey[1]);
      else if(n === 4){ put(ex[0],ey[0],ex[1],ey[1]); put(ex[2],ey[2],ex[3],ey[3]); }
    }
  }
  const ns = seg.length / 4;
  // ── 串环：端点量化到 1e-5 度（≈0.04 px），相邻格算出的同一条边是同一个值
  const EM = new Map();
  const K = (x, y) => Math.round(x * 1e5) + ',' + Math.round(y * 1e5);
  for(let k = 0; k < ns; k++){
    const a = K(seg[k*4], seg[k*4+1]), b = K(seg[k*4+2], seg[k*4+3]);
    let l = EM.get(a); if(!l){ l = []; EM.set(a, l); } l.push(k * 2);
    let r = EM.get(b); if(!r){ r = []; EM.set(b, r); } r.push(k * 2 + 1);
  }
  const used = new Uint8Array(ns);
  const p = new Path2D();
  const fieldAt = (x, y) => sdfFieldAt(SA, SB, Dd, x, y, t);
  let nloop = 0, firstLen = 0, deg1 = 0; const walks=[]; let bigLen=0, bigN=0, broken=0;
  for(const [k2,l2] of EM){ if(l2.length===1) deg1++; }
  for(let k0 = 0; k0 < ns; k0++){
    if(used[k0]) continue;
    used[k0] = 1;
    // 顺着端点走
    const pts = [seg[k0*4], seg[k0*4+1], seg[k0*4+2], seg[k0*4+3]];
    let cx = seg[k0*4+2], cy = seg[k0*4+3];
    const sx0 = seg[k0*4], sy0 = seg[k0*4+1];
    let guard = 0;
    while(guard++ < 200000){
      if(K(cx, cy) === K(sx0, sy0)) break;
      const l = EM.get(K(cx, cy));
      if(!l) break;
      // 选下一段时挑**方向最连续**的那条，不是随便挑一条没走过的。
      // 一个顶点偶尔会连 4 条线段（鞍点：格子四角恰好两两异号，或某个角
      // 的值正好落在 0），随便挑会从一个环窜到另一个环上，串出一个包住
      // 大片海洋的假环（实测就有一个 389 点的假环盖住了北大西洋）。
      const nP = pts.length;
      let ix2 = 1, iy2 = 0;
      if(nP >= 4){
        const px = pts[nP-4], py = pts[nP-3];
        const ddx = cx - px, ddy = cy - py, dl = Math.hypot(ddx, ddy) || 1;
        ix2 = ddx / dl; iy2 = ddy / dl;
      }
      let nk = -1, bestDot = -2, nflip = false;
      for(const e of l){
        const k = e >> 1;
        if(used[k]) continue;
        const atStart = (l === EM.get(K(seg[k*4], seg[k*4+1])));
        const ox = atStart ? seg[k*4+2] : seg[k*4];
        const oy = atStart ? seg[k*4+3] : seg[k*4+1];
        const dx2 = ox - cx, dy2 = oy - cy, dl2 = Math.hypot(dx2, dy2) || 1;
        const dot = (dx2 * ix2 + dy2 * iy2) / dl2;
        if(dot > bestDot){ bestDot = dot; nk = k; nflip = !atStart; }
      }
      if(nk < 0) break;
      used[nk] = 1;
      const ax = nflip ? seg[nk*4] : seg[nk*4+2], ay = nflip ? seg[nk*4+1] : seg[nk*4+3];
      cx = ax; cy = ay;
      pts.push(cx, cy);
    }
    if(!nloop){ firstLen = pts.length/2; }
    if(walks.length<8) walks.push(pts.length/2);
    if(pts.length/2>bigLen) bigLen=pts.length/2;
    if(pts.length/2>100) bigN++;
    if(pts.length < 8) continue;
    // 走断的链：末点离起点还有一大截。用 lineTo 硬收口会画出一条长弦，
    // 把弦和海岸之间整片区域填成陆地 —— 画面上就是一块三角楔形。
    // 宁可少这一小段，也不要凭空造一块陆。断链数目会记在 _SDFDBG 里。
    {
      const nP2 = pts.length;
      const gx = pts[nP2-2] - pts[0], gy = pts[nP2-1] - pts[1];
      if(Math.hypot(gx, gy) > step * 2.5){ broken++; continue; }
    }
    // 用"场在首段左侧"判方向：外侧为正（陆地）
    const dx = pts[2] - pts[0], dy = pts[3] - pts[1];
    const L = Math.hypot(dx, dy) || 1;
    const mx = (pts[0] + pts[2]) / 2 - dy / L * step * 0.4;
    const my = (pts[1] + pts[3]) / 2 + dx / L * step * 0.4;
    const flip = fieldAt(mx, my) < 0;
    p.moveTo(sx(pts[0]), sy(pts[1]));
    const n2 = pts.length / 2;
    if(flip){ for(let q = n2 - 1; q >= 0; q--) p.lineTo(sx(pts[q*2]), sy(pts[q*2+1])); }
    else    { for(let q = 1; q < n2; q++) p.lineTo(sx(pts[q*2]), sy(pts[q*2+1])); }
    p.lineTo(sx(pts[0]), sy(pts[1]));          // 显式闭合，不用 closePath
    nloop++;
  }
  let deg2=0,deg3=0,deg4=0,selfc=0;
  for(const [k2,l2] of EM){ if(l2.length===2)deg2++; else if(l2.length===3)deg3++; else deg4++; }
  for(let k=0;k<ns;k++){ if(K(seg[k*4],seg[k*4+1])===K(seg[k*4+2],seg[k*4+3])) selfc++; }
  window._SDFDBG={nx:nx,ny:ny,step:step,nseg:ns,nloop:nloop,vmin:+vmin.toFixed(1),vmax:+vmax.toFixed(1),
                  deg2:deg2,deg3:deg3,deg4:deg4,selfc:selfc,deg1:deg1,firstLen:firstLen,walks:walks,bigLen:bigLen,bigN:bigN,broken:broken};
  _SDFP.key = key; _SDFP.p = p;
  return p;
}

// ═══ WebGL 渲染（v2.193）════════════════════════════════════════════════
//
// 把"场 + 位移场"搬到 GPU：一次片元就把陆地、陆架晕、岸线暗边、区色、区界、
// 选中高亮全画出来，而且**每块板只做刚体运动**。
//
// 为什么非要 GPU：CPU 版（?sdf）实测 41–85 ms/次重画（12–25 fps），而且 0.5°
// 栅格把岸线抹平了（与矢量版差 10.3% 的像素）。搬上片元之后网格可以做到
// 0.125°（默认机位 0.45 px/纹素），成本只与画布像素数有关、与网格无关。
const GL_D = 0.125;
const GL_NX = Math.round(360 / GL_D), GL_NY = Math.round(180 / GL_D);
const _GLF = new Map();          // 帧号 → {mask, lab}
const _GLTX = new Map();         // 帧号 → {mask, lab} 纹理

const GL_VERT = `#version 300 es
in vec2 aPos;
out vec2 vUv;
void main(){ vUv = aPos*0.5+0.5; gl_Position = vec4(aPos,0.0,1.0); }`;

const GL_FRAG = `#version 300 es
precision highp float;
in vec2 vUv; out vec4 outCol;
uniform sampler2D uMaskA, uMaskB, uLabA, uLabB, uFwd, uBwd, uPal;
uniform vec2 uRes; uniform float uPx; uniform vec2 uCam;
uniform float uT; uniform float uD;
uniform int uSel;
uniform vec3 uOcean, uLand, uShelf, uCoast;

vec2 tx(vec2 ll){ return vec2((ll.x+180.0)/360.0, (ll.y+90.0)/180.0); }

// 位移场：把"绕欧拉极转一步"预烘成经纬度上的 (Δlon,Δlat)，片元里双线性插值
vec2 dispOf(sampler2D t, vec2 ll){
  return texture(t, vec2((ll.x+180.0)/360.0, (ll.y+90.0)/180.0)).rg;
}

void main(){
  // WebGL 的视口原点在左下，vUv.y=0 是**底边**；屏幕坐标是自上而下的，
  // 这里翻一次，否则整张图上下颠倒。
  vec2 px = vec2(vUv.x, 1.0 - vUv.y) * uRes;
  vec2 ll = vec2((px.x - uRes.x*0.5)/uPx + uCam.x*360.0 - 180.0,
                 90.0 - (px.y - uRes.y*0.5)/uPx - uCam.y*180.0);
  if(abs(ll.y) > 90.0){ outCol = vec4(uOcean,1.0); return; }

  float t = uT;
  vec2 llA = ll + dispOf(uBwd, ll) * t;
  vec2 llB = ll + dispOf(uFwd, ll) * (1.0 - t);

  float mA = texture(uMaskA, tx(llA)).r, mB = texture(uMaskB, tx(llB)).r;
  float m  = mix(mA, mB, t);
  float w  = max(fwidth(m)*0.9, 1.0/255.0);
  float land  = smoothstep(0.5-w, 0.5+w, m);
  float shelf = smoothstep(0.5-w*7.0, 0.5-w, m);

  int la = int(floor(texture(uLabA, tx(llA)).r*255.0 + 0.5));
  int lb = int(floor(texture(uLabB, tx(llB)).r*255.0 + 0.5));
  vec3 colA = (la > 0) ? texelFetch(uPal, ivec2(la,0), 0).rgb : uLand;
  vec3 colB = (lb > 0) ? texelFetch(uPal, ivec2(lb,0), 0).rgb : uLand;
  vec3 col = mix(colA, colB, t);

  // 区界：在主导那一侧的采样位置上看邻域区号有没有变。
  // 注意不能写成 (t<0.5)?uLabA:uLabB —— GLSL 不允许对 sampler 这种不透明
  // 类型用三元运算符（编译期就报 ternary operator is not allowed for
  // opaque types），必须写成 if/else。
  // 另外：着色器源码整体是一个 JS 模板字符串，注释里不能出现反引号。
  vec2 sLL; int l0, lx, ly;
  if(t < 0.5){
    sLL = llA; l0 = la;
    lx = int(floor(texture(uLabA, tx(sLL+vec2(uD,0.0))).r*255.0+0.5));
    ly = int(floor(texture(uLabA, tx(sLL+vec2(0.0,uD))).r*255.0+0.5));
  } else {
    sLL = llB; l0 = lb;
    lx = int(floor(texture(uLabB, tx(sLL+vec2(uD,0.0))).r*255.0+0.5));
    ly = int(floor(texture(uLabB, tx(sLL+vec2(0.0,uD))).r*255.0+0.5));
  }
  float edge = (lx != l0 || ly != l0) ? 1.0 : 0.0;

  vec3 outc = mix(uOcean, col, land);
  outc = mix(outc, uShelf, shelf*(1.0-land)*0.5);
  float rim = 1.0 - smoothstep(0.0, w*3.0, abs(m-0.5));
  outc = mix(outc, uCoast, rim*0.7);
  outc = mix(outc, uCoast*0.5, edge*land*0.75);
  if(uSel >= 0 && l0 == uSel) outc = mix(outc, vec3(1.0), 0.10);
  outCol = vec4(outc, 1.0);
}`;

const GL = {ok: false, canvas: null, gl: null, prog: null, quad: null, u: {}, tex: {}};

function glInit(){
  if(GL.gl) return true;
  const cv = document.createElement('canvas');
  const gl = cv.getContext('webgl2', {antialias: false, preserveDrawingBuffer: true});
  if(!gl) return false;
  const mk = (type, src) => {
    const s = gl.createShader(type);
    gl.shaderSource(s, src); gl.compileShader(s);
    if(!gl.getShaderParameter(s, gl.COMPILE_STATUS)){
      console.error('shader', gl.getShaderInfoLog(s)); return null;
    }
    return s;
  };
  const vs = mk(gl.VERTEX_SHADER, GL_VERT), fs = mk(gl.FRAGMENT_SHADER, GL_FRAG);
  if(!vs || !fs) return false;
  const p = gl.createProgram();
  gl.attachShader(p, vs); gl.attachShader(p, fs); gl.linkProgram(p);
  if(!gl.getProgramParameter(p, gl.LINK_STATUS)){
    console.error('link', gl.getProgramInfoLog(p)); return false;
  }
  gl.useProgram(p);
  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(p, 'aPos');
  gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const names = ['uMaskA','uMaskB','uLabA','uLabB','uFwd','uBwd','uPal',
                 'uRes','uPx','uCam','uT','uD','uSel','uOcean','uLand','uShelf','uCoast'];
  const u = {};
  names.forEach((n, i) => { const l = gl.getUniformLocation(p, n); if(l) u[n] = l; });
  ['uMaskA','uMaskB','uLabA','uLabB','uFwd','uBwd','uPal']
    .forEach((n, i) => { if(u[n]) gl.uniform1i(u[n], i); });
  const mkTex = () => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return t; };
  GL.tex.maskA = mkTex(); GL.tex.maskB = mkTex();
  GL.tex.labA  = mkTex(); GL.tex.labB  = mkTex();
  GL.tex.plate = mkTex();
  GL.tex.rot = mkTex(); GL.tex.pal = mkTex();
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  Object.assign(GL, {gl: gl, canvas: cv, prog: p, quad: buf, u: u});
  GL.ok = true;
  return true;
}

// 一帧的覆盖度 + 区号（Canvas2D 光栅化，AA 直接给了边界覆盖率）
function glBuildFrame(fi){
  let F2 = _GLF.get(fi);
  if(F2) return F2;
  const F = D.frames[fi];
  const cv = document.createElement('canvas');
  cv.width = GL_NX; cv.height = GL_NY;
  const g = cv.getContext('2d');
  g.fillStyle = '#000'; g.fillRect(0, 0, GL_NX, GL_NY);
  const P = (lon, lat) => [ (lon + 180) / GL_D, (90 - lat) / GL_D ];
  g.fillStyle = '#fff';
  for(const ring of F.land){
    g.beginPath();
    let q = P(ring[0]/10, ring[1]/10); g.moveTo(q[0], q[1]);
    for(let i = 2; i < ring.length; i += 2){ q = P(ring[i]/10, ring[i+1]/10); g.lineTo(q[0], q[1]); }
    g.fill();
  }
  const mask = g.getImageData(0, 0, GL_NX, GL_NY).data;
  // 区号：每区一色 rgb(id,0,0)，注意 Canvas 的填充是 AA 的，边界处 id 会混，
  // 但区号纹理用 NEAREST 采样，只有正落在 1 纹素缝隙上的点会错，肉眼不可见。
  g.fillStyle = '#000'; g.fillRect(0, 0, GL_NX, GL_NY);
  const ORDER = orderOf(F);
  for(let idx = 0; idx < F.regions.length; idx++){
    const r = F.regions[idx];
    g.fillStyle = 'rgb(' + (idx + 1) + ',0,0)';
    g.beginPath();
    for(const ring of r.rings){
      let q = P(ring[0], ring[1]); g.moveTo(q[0], q[1]);
      for(let i = 2; i < ring.length; i += 2){ q = P(ring[i], ring[i+1]); g.lineTo(q[0], q[1]); }
      g.closePath();
    }
    g.fill();
  }
  const ldat = g.getImageData(0, 0, GL_NX, GL_NY).data;
  const M = new Uint8Array(GL_NX * GL_NY), L = new Uint8Array(GL_NX * GL_NY);
  for(let i = 0, j = 0; i < M.length; i++, j += 4){ M[i] = mask[j]; L[i] = ldat[j]; }
  F2 = {m: M, l: L};
  _GLF.set(fi, F2);
  if(_GLF.size > 3){ for(const k of _GLF.keys()){ if(k !== fi){ _GLF.delete(k); break; } } }
  return F2;
}

function glUploadFrame(fi, slot){
  const F2 = glBuildFrame(fi), gl = GL.gl;
  const put = (tex, data) => { gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, GL_NX, GL_NY, 0, gl.RED, gl.UNSIGNED_BYTE, data); };
  put(GL.tex['mask' + slot], F2.m);
  gl.bindTexture(gl.TEXTURE_2D, GL.tex['lab' + slot]);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
  put(GL.tex['lab' + slot], F2.l);
}

// 每对：板号网格（1°，够用）+ 每块板的 (轴, 角)
function glUploadPair(si, P, Dd){
  const gl = GL.gl;
  // 位移场纹理：1° 网格，(Δlon, Δlat) 单位度，RG32F + 线性插值。
  // 不按"板号 + 旋转矩阵"逐片元算：板号是 1° 网格 BFS 传播出来的，边界横平
  // 竖直，画面上会留下一条条长直线（实测很明显）。位移是平滑量，插值它。
  const upDisp = (tex, arr) => {
    const f = new Float32Array(DSP_N * 2);
    for(let i = 0; i < DSP_N * 2; i++) f[i] = arr[i] * 0.01;
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG32F, DSP_NX, DSP_NY, 0, gl.RG, gl.FLOAT, f);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  };
  upDisp(GL.tex.fwd, Dd.fwd);
  upDisp(GL.tex.bwd, Dd.bwd);
}

// 颜色串 → 0..1 三元组。区色是 hsl(...)，直接拿数字当 r,g,b 会得到一堆乱色
// （实测"北方"的灰被画成了热带的红）。借 Canvas 的 fillStyle 归一化。
const _GCC = document.createElement('canvas').getContext('2d');
function glCol(s){
  if(!s) return [0,0,0];
  if(!(s[0] === '#' && s.length === 7)){
    _GCC.fillStyle = '#000'; _GCC.fillStyle = s; s = _GCC.fillStyle;
  }
  if(s[0] === '#'){
    const v = parseInt(s.slice(1), 16);
    return [((v>>16)&255)/255, ((v>>8)&255)/255, (v&255)/255];
  }
  const m = (s.match(/[\d.]+/g) || [0,0,0]).map(Number);
  return [m[0]/255, m[1]/255, m[2]/255];
}

let _GLPAIR = -1;
function glRender(t, fi){
  if(!glInit()) return false;
  const gl = GL.gl, P = pairAt(fi);
  if(!P) return false;
  const Dd = dispBuild(fi, P);
  if(_GLPAIR !== fi){
    glUploadFrame(fi, 'A'); glUploadFrame(fi + 1, 'B');
    glUploadPair(fi, P, Dd);
    _GLPAIR = fi;
  }
  const F = frame();
  // 调色板：区号 → 填充色
  const pal = new Uint8Array(256 * 4);
  for(let i = 0; i < F.regions.length; i++){
    const c = glCol(fillOf(F.regions[i], i)).map(v => Math.round(v*255));
    pal[(i+1)*4] = c[0]; pal[(i+1)*4+1] = c[1]; pal[(i+1)*4+2] = c[2];
    pal[(i+1)*4+3] = c.length > 3 ? Math.round(c[3]*255) : 255;
  }
  gl.bindTexture(gl.TEXTURE_2D, GL.tex.pal);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 256, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, pal);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);

  if(GL.canvas.width !== W || GL.canvas.height !== H){ GL.canvas.width = W; GL.canvas.height = H; }
  gl.viewport(0, 0, W, H);
  const u = GL.u;
  gl.uniform2f(u.uRes, W, H);
  gl.uniform1f(u.uPx, PD());
  gl.uniform2f(u.uCam, cam.x, cam.y);
  gl.uniform1f(u.uT, t);
  gl.uniform1f(u.uD, GL_D);
  gl.uniform1i(u.uSel, sel ? F.regions.findIndex(r => r.id === sel.id) + 1 : -1);
  gl.uniform3fv(u.uOcean, glCol('#070c12'));
  gl.uniform3fv(u.uLand, glCol(LAND_BASE));
  gl.uniform3fv(u.uShelf, glCol('#6096b2'));
  gl.uniform3fv(u.uCoast, glCol('#03070a'));
  // **必须逐个绑定**：glInit 里只是把 sampler 指到 0..6 号单元，
  // 而上传时所有纹理都落在 0 号单元上；不重绑的话七个 sampler 全在读同一张，
  // 画面上就是"只有海、外加几条竖条纹"。
  const bind = (i, tex) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex); };
  bind(0, GL.tex.maskA); bind(1, GL.tex.maskB);
  bind(2, GL.tex.labA);  bind(3, GL.tex.labB);
  bind(4, GL.tex.fwd);   bind(5, GL.tex.bwd); bind(6, GL.tex.pal);
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  return true;
}

function landPathAt(F, t){
  const P=CONT?pairAt(si):null;
  if(!P) return null;
  const key=si+'|'+(t*1024|0)+'|'+cam.k.toFixed(4)+'|'
    +cam.x.toFixed(6)+'|'+cam.y.toFixed(6)+'|'+W+'x'+H;
  if(_LPC.key===key) return _LPC.p;
  const p=new Path2D();
  let buf=_BUF;
  for(const R of P.rings){
    buf=rotInto(P.ua, P.all, R.off, P.res, R.n, R.q, t, buf);
    pushRing(p, buf, R.n, R.wc);
  }
  // 消失的环（原地收缩成一个点）与出现的环（从上一帧的位置长出来）。
  // 它们也必须进这条路径：不进就进不了裁剪区，那块地就没有区色，露出来是
  // 一条深灰带（133 Ma 北极那条 20° 宽的灰带就是这么来的）。
  for(const s of P.shrink){
    // 大块走"落到下一帧最近岸线"（多对一，合并/分裂用），小块原地收缩
    buf=s.res ? rotInto(s.ua, s.al, 0, s.res, s.n, s.q, t, buf)
              : blendInto(s.ua, s.al, 0, s.n, s.q, t, s.tgt, false, buf);
    pushRing(p, buf, s.n, s.wc);
  }
  for(const s of P.grow){
    buf=blendInto(s.ua, s.al, 0, s.n, s.q, t, s.tgt, true, buf);
    pushRing(p, buf, s.n, s.wc);
  }
  _BUF=buf;
  _LPC.key=key; _LPC.p=p;
  return p;
}

