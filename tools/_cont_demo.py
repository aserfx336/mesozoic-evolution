# -*- coding: utf-8 -*-
"""帧间连续化的最小原型：硬切 / 交叉淡变 / 顶点插值，三种模式同机位对比。

为什么要做这一页：规划里最没底的一条是「顶点插值到底比淡变好多少」。
两帧之间 30% 的陆格在翻转（见 _probe_cont.py），岸带平均位移 2.3°≈3.4 px，
淡变会在 3 px 的范围内留下双影，插值则是一段连续形变。差别要眼睛看。

取 133→128 Ma 一对帧（变化中等，区数不变），导出：
  · 陆地：>0.2°² 的环按质心＋面积配对，重采样到 64/24/8 点，同拓扑；
          配不上的环单独存，淡入/淡出（拓扑变化只能这么处理）。
  · 区：按质心＋面积配对，每环弧长重采样；配不上的淡入/淡出。
  · 颜色：直接复刻 docs/region-map.html 的 colorOf（belt/idx/frac）。

用法：python tools/_cont_demo.py
产出：docs/cont-demo.html（单文件，数据内嵌）
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import _probe_cont as P  # noqa: E402

DATA = os.path.join(ROOT, 'data', 'region_map_v1.json')
OUT = os.path.join(ROOT, 'docs', 'cont-demo.html')
MA_A, MA_B = 133, 128


def resample(r, n):
    p = P._resample(r, n)
    return None if p is None else p


def align(pa, pb):
    """把 pb 旋到与 pa 对应点最近的位置（并检测绕向是否相反）。

    只按「离质心最近的点」对齐起点是不够的：两帧形状差 2–4°，最近点可能
    落在不同的岬角上，lerp 时整条环会拧一圈，中间帧出现一条自交的细黑缝
    （133→128 的非洲西岸就是这样）。这里对 64 个起点逐一试算距离平方和，
    顺带比较反向绕行——方向相反的话，中间帧会塌成一条线。
    """
    n = len(pa)
    best = (1e18, 0, 1)
    for sgn in (1, -1):
        q = pb[::sgn] if sgn < 0 else pb
        for k in range(n):
            r = np.roll(q, k, axis=0)
            d = ((pa[:, 0] - r[:, 0]) ** 2 + (pa[:, 1] - r[:, 1]) ** 2).sum()
            if d < best[0]:
                best = (d, k, sgn)
    _, k, sgn = best
    q = pb[::sgn] if sgn < 0 else pb
    return np.roll(q, k, axis=0)


def ring_pts(r):
    """按周长给采样点数：大环密、小环疏，避免把 1° 锯齿抹成直线。"""
    d = np.hypot(np.diff(r[:, 0]), np.diff(r[:, 1])).sum()
    n = int(max(10, min(96, d / 0.55)))
    return n


def pair(A, B, maxd=10.0, lo=0.3, hi=3.0):
    order = sorted(range(len(A)), key=lambda i: -A[i][2])
    used, out = set(), []
    for i in order:
        bi, bd = -1, 1e9
        for j in range(len(B)):
            if j in used:
                continue
            dx = abs(A[i][0] - B[j][0])
            if dx > 180:
                dx = 360 - dx
            dx *= math.cos(math.radians((A[i][1] + B[j][1]) / 2))
            d = math.hypot(dx, A[i][1] - B[j][1])
            if d > maxd:
                continue
            r = A[i][2] / max(B[j][2], 1e-9)
            if r < lo or r > hi:
                continue
            if d < bd:
                bi, bd = j, d
        if bi >= 0:
            used.add(bi)
            out.append((i, bi))
    return out


def main():
    D = json.load(open(DATA, encoding='utf-8'))
    fa = next(f for f in D['frames'] if f['ma'] == MA_A)
    fb = next(f for f in D['frames'] if f['ma'] == MA_B)

    # ── 陆地 ────────────────────────────────────────────────────────────
    def land_rings(fr):
        box = []
        for ring in fr['land']:
            r = np.asarray(ring, dtype=float).reshape(-1, 2) / 10.0
            if len(r) < 3:
                continue
            lon, lat, ar = P._cent_area([r.flatten()])
            box.append((lon, lat, ar, r))
        return box

    LA, LB = land_rings(fa), land_rings(fb)
    lp = pair(LA, LB)
    land = []
    for i, j in lp:
        n = 64 if LA[i][2] > 1 else 24 if LA[i][2] > 0.1 else 8
        pa, pb = resample(LA[i][3], n), resample(LB[j][3], n)
        if pa is None or pb is None:
            continue
        land.append([[round(v, 2) for v in pa.flatten()],
                     [round(v, 2) for v in pb.flatten()]])
    ua = [i for i in range(len(LA)) if i not in {a for a, _ in lp}]
    ub = [j for j in range(len(LB)) if j not in {b for _, b in lp}]
    land_a = [[round(v, 2) for v in LA[i][3].flatten()] for i in ua]
    land_b = [[round(v, 2) for v in LB[j][3].flatten()] for j in ub]

    # ── 区 ──────────────────────────────────────────────────────────────
    def reg_set(fr):
        out = []
        for r in fr['regions']:
            rings = []
            for g in r['rings']:
                g = np.asarray(g, dtype=float).reshape(-1, 2)
                if len(g) < 3:
                    continue
                q = resample(g, ring_pts(g))
                if q is not None:
                    rings.append(q)
            if not rings:
                continue
            allp = np.vstack(rings)
            lon, lat, ar = P._cent_area([x.flatten() for x in rings])
            out.append(dict(belt=r['belt'], frac=r['frac'], area=r['area'],
                            rings=rings, c=(lon, lat, ar),
                            lon=lon, lat=lat, ar=ar))
        return out

    RA, RB = reg_set(fa), reg_set(fb)
    rp = pair([(r['lon'], r['lat'], r['ar']) for r in RA],
              [(r['lon'], r['lat'], r['ar']) for r in RB])
    m = {i: j for i, j in rp}
    regs = []
    for i, r in enumerate(RA):
        j = m.get(i)
        rings = []
        k = len(r['rings']) if j is None else min(len(r['rings']), len(RB[j]['rings']))
        for t in range(k):
            pa = r['rings'][t]
            pb = RB[j]['rings'][t] if j is not None else None
            if pb is None or len(pb) != len(pa):
                continue
            pb = align(pa, pb)
            rings.append([[round(v, 2) for v in pa.flatten()],
                          [round(v, 2) for v in pb.flatten()]])
        regs.append(dict(belt=r['belt'], frac=r['frac'], idx=i,
                         fade=1 if j is not None else 0,
                         a=[[round(v, 2) for v in g.flatten()] for g in r['rings']]
                         if j is None else None, rings=rings))
    # B 独有的区：淡入
    for j, r in enumerate(RB):
        if j in {b for _, b in rp}:
            continue
        regs.append(dict(belt=r['belt'], frac=r['frac'], idx=len(RA) + j,
                         fade=-1, b=[[round(v, 2) for v in g.flatten()] for g in r['rings']],
                         rings=[]))

    doc = dict(maA=MA_A, maB=MA_B, land=land, landA=land_a, landB=land_b, regs=regs)
    payload = json.dumps(doc, ensure_ascii=False, separators=(',', ':'))
    html = TEMPLATE.replace('/*__DATA__*/', payload)
    open(OUT, 'w', encoding='utf-8').write(html)
    print('写出 %s  %.0f KB' % (OUT, len(html.encode('utf-8')) / 1024))
    print('陆地 配对 %d 环 / 独有 A %d B %d；区 配对 %d / %d，独有 B %d' % (
        len(land), len(land_a), len(land_b), len(rp), len(RA), len(regs) - len(RA)))
    # 顶点数（插值成本）
    nv = sum(len(x[0]) // 2 for x in land) + \
        sum(len(g[0]) // 2 for r in regs if r['fade'] == 1 for g in r['rings'])
    print('每帧插值顶点 %d（陆地 %d）' % (
        nv, sum(len(x[0]) // 2 for x in land)))


TEMPLATE = r'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>帧间连续化原型 · 133 → 128 Ma</title>
<style>
:root{color-scheme:dark}
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:#070c12;color:#cfe0e6;
  font:14px/1.6 "Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;overflow:hidden}
#cv{display:block;width:100vw;height:100vh}
#hud{position:fixed;left:16px;top:14px;max-width:340px;
  background:rgba(10,18,24,.86);border:1px solid #1d2c34;border-radius:10px;
  padding:12px 14px;backdrop-filter:blur(6px);font-size:12.5px}
#hud b{font-size:14px;color:#e6f2f6}
#hud p{margin:6px 0 0;color:#8fa6b0;font-size:11.5px;line-height:1.55}
#bar{position:fixed;left:16px;right:16px;bottom:14px;display:flex;gap:10px;
  align-items:center;background:rgba(10,18,24,.9);border:1px solid #1d2c34;
  border-radius:10px;padding:10px 14px}
#sl{flex:1;accent-color:#5ec8d8}
button{background:#13232c;color:#cfe0e6;border:1px solid #24363f;border-radius:6px;
  padding:5px 10px;font:inherit;font-size:12px;cursor:pointer}
button.on{background:#1d4a56;border-color:#3d8b9b;color:#eaf7fa}
#perf{font-variant-numeric:tabular-nums;color:#8fa6b0;font-size:11.5px;min-width:96px;text-align:right}
</style></head><body>
<canvas id="cv"></canvas>
<div id="hud">
  <b id="ttl">133 → 128 Ma · 三种插值方式</b>
  <p id="desc"></p>
  <p>灰色是无格陆地／区没盖到的地方；生产页那里有斜纹，本页省了。</p>
</div>
<div id="bar">
  <button id="b0">① 硬切（现状）</button>
  <button id="b1">② 交叉淡变</button>
  <button id="b2" class="on">③ 顶点插值</button>
  <input id="sl" type="range" min="0" max="1000" value="0">
  <button id="play">▶</button>
  <span id="perf">—</span>
</div>
<script>
const D=/*__DATA__*/;
const cv=document.getElementById('cv'), cx=cv.getContext('2d');
let W=0,H=0,dpr=1;
const BELT_H={'热带':14,'亚热带':40,'暖温带':148,'冷温带':200,'北方':210,'极地':262};
function colorOf(belt,idx,frac){
  const h0=BELT_H[belt]??120;
  const h=(h0+((idx*37)%29)-14+360)%360;
  const cool=h0>=190;
  const l=cool?51+(idx%4)*5.5+((frac||0)>0.12?0:3)
             :31+(idx%4)*7.5+((frac||0)>0.12?0:2.5);
  const sa=cool?16+((idx>>2)%3)*5:32+((idx>>2)%3)*8;
  return [h,sa,l];
}
const LAND_BASE='#303c3d';
const MIN_K=.55;
let cam={x:.5,y:.5,k:1};
let mode=2,f=0,timer=null;
const baseScale=()=>Math.min(W/360,H/180);
const PD=()=>baseScale()*cam.k;
const sx=lon=>(lon+180-cam.x*360)*PD()+W/2;
const sy=lat=>(90-lat-cam.y*180)*PD()+H/2;
const SHIFT=[-360,0,360];
function shifts(lo,hi){ return (hi-lo>540)?[0]:SHIFT; }
function ringBox(r){ let lo=1e9,hi=-1e9; for(let i=0;i<r.length;i+=2){ if(r[i]<lo)lo=r[i]; if(r[i]>hi)hi=r[i]; } return [lo,hi]; }

function lerpRing(a,b,t){
  const o=new Array(a.length);
  for(let i=0;i<a.length;i++) o[i]=a[i]+(b[i]-a[i])*t;
  return o;
}
// 把若干环（度，flat）画进当前路径。pts 已经按 ±360 复制过一次，这里只挑份数。
function addRings(rings,alpha,dofill,ctx){
  if(alpha<=0) return;
  ctx.globalAlpha=alpha;
  for(const r of rings){
    const [lo,hi]=ringBox(r);
    for(const dx of shifts(lo,hi)){
      ctx.moveTo(sx(r[0]+dx),sy(r[1]));
      for(let i=2;i<r.length;i+=2) ctx.lineTo(sx(r[i]+dx),sy(r[i+1]));
      ctx.closePath();
    }
  }
}
function landRingsAt(t){
  // 配上的环：插值；独有环：按 t 淡出/淡入（alpha 另算）
  const out=[];
  for(const p of D.land) out.push(lerpRing(p[0],p[1],t));
  return out;
}

function fit(){
  let x0=999,x1=-999,y0=999,y1=-999;
  for(const p of D.land){ const r=p[0];
    for(let i=0;i<r.length;i+=2){
      let a=r[i]; if(a>180)a-=360;
      const b=r[i+1];
      if(a<x0)x0=a; if(a>x1)x1=a; if(b<y0)y0=b; if(b>y1)y1=b;
    }}
  const wcx=(x0+x1)/2, wcy=(y0+y1)/2, b=baseScale();
  cam={x:(wcx+180)/360,y:(90-wcy)/180,
       k:Math.max(MIN_K,Math.min(12,Math.min(W/((x1-x0)*1.12*b),H/((y1-y0)*1.18*b))))};
}

function drawScene(ctx, t){
  ctx.fillStyle='#070c12'; ctx.fillRect(0,0,W,H);
  // 经纬网
  ctx.strokeStyle='#131f27'; ctx.lineWidth=1;
  for(let lon=-180;lon<=180;lon+=30){ const x=sx(lon);
    if(x<-2||x>W+2) continue; ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,H); ctx.stroke(); }
  for(let lat=-60;lat<=60;lat+=30){ const y=sy(lat);
    if(y<-2||y>H+2) continue; ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(W,y); ctx.stroke(); }

  const LR=landRingsAt(t);
  // 陆地底色 + 陆架晕 + 岸线暗边
  ctx.beginPath(); addRings(LR,1,true,ctx);
  // 独有环（拓扑变化）：A 淡出、B 淡入
  for(const r of D.landA) addRings([r],Math.max(0,1-2*t),true,ctx);
  for(const r of D.landB) addRings([r],Math.max(0,2*t-1),true,ctx);
  ctx.save();
  const LP=new Path2D(); // 单独建一份当裁剪路径（fill 与 clip 都要）
  {
    const p=new Path2D();
    const put=(r,al)=>{
      const [lo,hi]=ringBox(r);
      for(const dx of shifts(lo,hi)){
        p.moveTo(sx(r[0]+dx),sy(r[1]));
        for(let i=2;i<r.length;i+=2) p.lineTo(sx(r[i]+dx),sy(r[i+1]));
        p.closePath();
      }
    };
    for(const r of LR) put(r,1);
    for(const r of D.landA) put(r,Math.max(0,1-2*t));
    for(const r of D.landB) put(r,Math.max(0,2*t-1));
    ctx.fillStyle=LAND_BASE;
    ctx.shadowColor='rgba(96,150,178,.20)'; ctx.shadowBlur=Math.min(6,1.2*PD()); ctx.fill(p);
    ctx.shadowColor='rgba(3,7,10,.85)'; ctx.shadowBlur=1.6; ctx.fill(p);
    ctx.shadowBlur=0; ctx.shadowColor='transparent';
    ctx.clip(p);
  }
  // 区：先补缝再填
  const BLEED=Math.max(2,0.7*PD());
  const groups=[];
  for(const r of D.regs){
    if(r.fade===1){
      const rings=r.rings.map(g=>lerpRing(g[0],g[1],t));
      groups.push({rings,alpha:1,belt:r.belt,idx:r.idx,frac:r.frac});
    }else if(r.fade===0){        // A 独有：淡出
      groups.push({rings:r.a,alpha:Math.max(0,1-2*t),belt:r.belt,idx:r.idx,frac:r.frac});
    }else{                       // B 独有：淡入
      groups.push({rings:r.b,alpha:Math.max(0,2*t-1),belt:r.belt,idx:r.idx,frac:r.frac});
    }
  }
  const fill=g=>{ const [h,s,l]=colorOf(g.belt,g.idx,g.frac);
    return `hsl(${h.toFixed(0)},${s.toFixed(0)}%,${l.toFixed(1)}%)`; };
  ctx.lineJoin='round';
  for(const g of groups){ ctx.globalAlpha=g.alpha; ctx.strokeStyle=fill(g);
    ctx.lineWidth=BLEED; ctx.beginPath(); addRings(g.rings,1,false,ctx); ctx.stroke(); }
  for(const g of groups){ ctx.globalAlpha=g.alpha; ctx.fillStyle=fill(g);
    ctx.beginPath(); addRings(g.rings,1,true,ctx); ctx.fill(); }
  ctx.globalAlpha=1;
  ctx.restore();
}

const off=document.createElement('canvas'), oc=off.getContext('2d');
function draw(){
  const t0=performance.now();
  if(mode===0){                       // 硬切
    drawScene(cx, f<0.5?0:1);
  }else if(mode===1){                 // 交叉淡变：两张离屏
    off.width=cv.width; off.height=cv.height;
    oc.setTransform(dpr,0,0,dpr,0,0);
    drawScene(oc,0);
    cx.globalAlpha=1; cx.drawImage(off,0,0,W,H);
    drawScene(oc,1);
    cx.globalAlpha=f; cx.drawImage(off,0,0,W,H); cx.globalAlpha=1;
  }else{                              // 顶点插值
    drawScene(cx,f);
  }
  const ms=performance.now()-t0;
  perf.textContent=ms.toFixed(1)+' ms';
}

function resize(){
  dpr=Math.min(window.devicePixelRatio||1,2);
  W=cv.clientWidth; H=cv.clientHeight;
  cv.width=Math.round(W*dpr); cv.height=Math.round(H*dpr);
  cx.setTransform(dpr,0,0,dpr,0,0);
  fit(); draw();
}
window.addEventListener('resize',resize);

const perf=document.getElementById('perf');
const desc=document.getElementById('desc');
const TXT=[
 '每 420 ms 跳一帧，帧间什么都不画。这是 docs/region-map.html 现在的行为。',
 'A、B 各画一张离屏，按进度混 alpha。成本 2×，岸带 3.4 px 的位移会留下双影。',
 '先按质心＋面积把两帧的环配对、重采样到同点数，逐顶点 lerp。配不上的环只能淡入淡出。'
];
function setMode(m){
  mode=m; f=m===2?f:(f<0.5?0:1);
  ['b0','b1','b2'].forEach((id,i)=>document.getElementById(id).classList.toggle('on',i===m));
  document.getElementById('sl').value=Math.round(f*1000);
  desc.textContent=TXT[m]; draw();
}
['b0','b1','b2'].forEach((id,i)=>document.getElementById(id).onclick=()=>setMode(i));
document.getElementById('sl').oninput=e=>{ f=+e.target.value/1000; draw(); };
document.getElementById('play').onclick=()=>{
  const b=document.getElementById('play');
  if(timer){ clearInterval(timer); timer=null; b.textContent='▶'; return; }
  b.textContent='❚❚';
  if(f>=1) f=0;
  timer=setInterval(()=>{
    f=Math.min(1,f+0.04); document.getElementById('sl').value=Math.round(f*1000); draw();
    if(f>=1){ clearInterval(timer); timer=null; b.textContent='▶'; }
  },60);
};
desc.textContent=TXT[2];
resize();
</script></body></html>'''


if __name__ == '__main__':
    main()
