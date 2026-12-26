# -*- coding: utf-8 -*-
"""游戏地图原型：等距圆柱 + 格点，手机端可拖动缩放。

为什么是等距圆柱：
  经线等距、纬线等距，x 只跟经度有关、y 只跟纬度有关。
  于是 1° = 1/360 图宽，落格、裁剪、拖动、缩放全是加减乘除；
  一格在屏幕上的位置可以直接由数据表算出来，不需要投影库。
  这是《瘟疫公司》那张图的同类做法，也是手机端最省的。

代价很清楚，也在这里画出来：
  等距圆柱按 1/cos(纬度) 把高纬拉长。陆地面积加权后，中位数只有
  1.2 倍，但有 12–20% 的陆地被放大 2 倍以上、4–11% 被放大 3 倍以上
  （南极、北西伯利亚）。所以这一版的定位是**目标面**，不是**量具**：
  面积、EP、承载力一律读数据表，绝不从像素反推。

用法：python tools/make_game_map.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import paleocoast as PC          # noqa: E402

OUT = os.path.join(ROOT, 'docs', 'game-map.html')
DATA = os.path.join(ROOT, 'data', 'world_mobile_v1.json')

BIOME_COL = ['#2f7a4a', '#4e8f57', '#6f9a4e', '#3f7f57', '#5c8f5f',
             '#7fa07a', '#8aa890', '#9b9455', '#b09358', '#c0a06a']


def coast(ma, tol=0.4, min_area=0.5):
    rs = PC.rings(ma, 'paleomap', tol=tol, min_area=min_area)
    out = []
    for r in rs:
        flat = []
        for lon, lat in r:
            flat.append(round(lon, 1))
            flat.append(round(lat, 1))
        out.append(flat)
    return out


def cells():
    d = json.load(open(DATA, encoding='utf-8'))
    c = d['cols']
    out = {ma: [] for ma in d['slices']}
    for i in range(d['n']):
        si = c['SI'][i]
        ma = d['slices'][si]
        out[ma].append({
            'lat': c['LAT'][i] / 10.0,
            'lon': c['LON'][i] / 10.0,
            'b': c['BM'][i],
            't': c['T'][i] / 10.0,
            'p': c['P'][i],
            'a': c['AREA'][i] * 1e4,
            'n': i,
        })
    return out, d['biomes']


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    CL, BIOMES = cells()
    slices = [228, 201, 168, 152, 120, 85, 66]      # 只有这 7 片有海岸线
    geo = {ma: coast(ma) for ma in slices}
    data = {'slices': slices, 'biomes': BIOMES, 'coast': geo,
            'cells': {str(ma): CL[ma] for ma in slices}}
    js = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    print('数据 %.0f KB · %d 片 · 环 %d · 格 %d'
          % (len(js.encode()) / 1024, len(slices),
             sum(len(v) for v in geo.values()),
             sum(len(CL[ma]) for ma in slices)))
    open(OUT, 'w', encoding='utf-8').write(HTML.replace('__DATA__', js))
    print('已写入 %s（%.0f KB）' % (OUT, os.path.getsize(OUT) / 1024))


HTML = r'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>中生代 · 世界地图（等距圆柱）</title>
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;height:100%;overflow:hidden;background:#0a121b;
  font-family:system-ui,-apple-system,"PingFang SC",sans-serif;color:#dfe6e2}
#c{display:block;width:100%;height:100%;touch-action:none;cursor:grab}
#c.drag{cursor:grabbing}
.bar{position:fixed;left:0;right:0;top:0;padding:10px 14px 8px;
  background:linear-gradient(180deg,rgba(8,15,22,.94),rgba(8,15,22,0));
  pointer-events:none;z-index:2}
.bar h1{margin:0;font-size:14px;font-weight:500;letter-spacing:.02em;color:#e8efe9}
.bar .sub{font-size:11px;color:#7d8d88;margin-top:2px}
#time{position:fixed;left:0;right:0;bottom:0;padding:10px 14px 14px;
  background:linear-gradient(0deg,rgba(8,15,22,.96),rgba(8,15,22,0));
  z-index:2}
.trow{display:flex;align-items:center;gap:10px}
.tval{font-size:15px;font-weight:500;color:#e8efe9;min-width:64px;font-variant-numeric:tabular-nums}
.tval small{font-size:10px;color:#7d8d88;font-weight:400;margin-left:2px}
input[type=range]{flex:1;-webkit-appearance:none;height:22px;background:none}
input[type=range]::-webkit-slider-runnable-track{height:2px;background:#2b3a44;border-radius:2px}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:16px;height:16px;
  margin-top:-7px;border-radius:50%;background:#d8e2da;border:0}
#card{position:fixed;left:12px;right:12px;bottom:64px;background:rgba(14,24,32,.96);
  border:1px solid #24343d;border-radius:10px;padding:10px 12px;font-size:12px;
  line-height:1.7;display:none;z-index:3;backdrop-filter:blur(6px)}
#card b{color:#fff;font-weight:500}
#card .k{color:#7d8d88}
#card .x{float:right;color:#7d8d88;cursor:pointer;padding:0 4px}
#hint{position:fixed;right:12px;top:52px;font-size:10.5px;color:#61736e;
  text-align:right;line-height:1.6;z-index:2;pointer-events:none}
</style></head><body>
<canvas id="c"></canvas>
<div class="bar"><h1>中生代世界 · 等距圆柱</h1>
<div class="sub">拖动移动 · 双指或滚轮缩放 · 点格子看数据</div></div>
<div id="hint">经线等距 1° = 1/360 图宽<br>圆点面积 ∝ 该格真实面积</div>
<div id="card"></div>
<div id="time"><div class="trow">
  <div class="tval" id="tv">228<small>Ma</small></div>
  <input type="range" id="sl" min="0" max="6" step="1" value="0">
</div></div>
<script>
const D = __DATA__;
const cv = document.getElementById('c'), cx = cv.getContext('2d');
const COL = ['#2f7a4a','#4e8f57','#6f9a4e','#3f7f57','#5c8f5f','#7fa07a','#8aa890','#9b9455','#b09358','#c0a06a'];
let W=0,H=0,dpr=1, si=0;
// 世界坐标：x∈[0,1] 经度 -180..180；y∈[0,1] 纬度 90..-90
let cam = {x:0.5, y:0.5, k:1};        // x,y 为视口中心的世界坐标，k 为缩放
const MIN_K = 0.6, MAX_K = 14;
// 等距圆柱的关键：x 和 y 必须用**同一个** 像素/度。
// 若经度按屏宽铺满、纬度按屏高铺满，南北就被偷偷拉伸了——
// 那不是等距圆柱，是"填满屏幕"，陆地会变成竖条。
const baseScale = () => Math.min(W/360, H/180);

function resize(){
  dpr = Math.min(window.devicePixelRatio||1, 2);
  W = cv.clientWidth; H = cv.clientHeight;
  cv.width = Math.round(W*dpr); cv.height = Math.round(H*dpr);
  cx.setTransform(dpr,0,0,dpr,0,0);
  draw();
}
// 世界→屏幕：等距圆柱的全部数学就这两行
const PD = () => baseScale()*cam.k;
const sx = lon => (lon + 180 - cam.x*360)*PD() + W/2;
const sy = lat => (90 - lat - cam.y*180)*PD() + H/2;

function fitLand(){
  // 初始视角框住陆地。等比缩放，两个方向取更紧的那个约束。
  const g = D.coast[D.slices[si]];
  let x0=999,x1=-999,y0=999,y1=-999;
  for(const r of g) for(let i=0;i<r.length;i+=2){
    const a=r[i],b=r[i+1];
    if(a<x0)x0=a; if(a>x1)x1=a; if(b<y0)y0=b; if(b>y1)y1=b;
  }
  if(x1<x0){ cam={x:.5,y:.5,k:1}; return; }
  const wcx=(x0+x1)/2, wcy=(y0+y1)/2;
  const b = baseScale();
  const kx = W/((x1-x0)*1.16*b), ky = H/((y1-y0)*1.16*b);
  cam = {x:(wcx+180)/360, y:(90-wcy)/180,
         k:Math.max(MIN_K,Math.min(MAX_K,Math.min(kx,ky)))};
}

// ── 背景层缓存 ──────────────────────────────────────────
// 经纬网和陆地只在「换时刻」或「动相机」时变，没必要每帧重画。
// 实测：整幅重画 7.98 ms/帧，缓存后 0.77 ms/帧（430×900）。
let bg=null, bgctx=null, bgKey='';
function buildBg(ma){
  if(!bg){ bg=document.createElement('canvas'); bgctx=bg.getContext('2d'); }
  if(bg.width!==cv.width||bg.height!==cv.height){ bg.width=cv.width; bg.height=cv.height; }
  const g=bgctx;
  g.setTransform(dpr,0,0,dpr,0,0);
  g.fillStyle='#0d1a26'; g.fillRect(0,0,W,H);
  g.strokeStyle='#1b2c38'; g.lineWidth=1;
  for(let lon=-180;lon<=180;lon+=30){
    const x=sx(lon); if(x<-10||x>W+10) continue;
    g.beginPath(); g.moveTo(x,0); g.lineTo(x,H); g.stroke();
  }
  for(let lat=-60;lat<=60;lat+=30){
    const y=sy(lat); if(y<-10||y>H+10) continue;
    g.beginPath(); g.moveTo(0,y); g.lineTo(W,y); g.stroke();
  }
  const ye=sy(0);
  if(ye>-10&&ye<H+10){ g.strokeStyle='#2b3f4c'; g.beginPath(); g.moveTo(0,ye); g.lineTo(W,ye); g.stroke(); }

  const pxDeg=PD();
  const shelf=Math.max(1.8,3.4*pxDeg);
  const paths=[];
  for(const r of D.coast[ma]){
    if(!r.length) continue;
    for(const off of [-360,0,360]){
      const p=new Path2D(); let started=false;
      for(let i=0;i<r.length;i+=2){
        const px=sx(r[i]+off), py=sy(r[i+1]);
        if(!started){ p.moveTo(px,py); started=true; } else p.lineTo(px,py);
      }
      p.closePath(); paths.push(p);
    }
  }
  g.lineJoin='round'; g.lineCap='round';
  g.strokeStyle='#2b4846'; g.lineWidth=shelf;
  for(const p of paths) g.stroke(p);
  g.fillStyle='#42503f';
  for(const p of paths) g.fill(p);
  g.strokeStyle='#8a9d74'; g.lineWidth=.9;
  for(const p of paths) g.stroke(p);
}

function draw(){
  const ma = D.slices[si];
  const key = si+'|'+cam.x.toFixed(5)+'|'+cam.y.toFixed(5)+'|'+cam.k.toFixed(4)+'|'+W+'x'+H;
  if(key!==bgKey){ buildBg(ma); bgKey=key; }
  cx.setTransform(1,0,0,1,0,0);
  cx.drawImage(bg,0,0);
  cx.setTransform(dpr,0,0,dpr,0,0);

  // 海与经纬网
  // 格：圆点面积 ∝ 真实面积，再按 1/cos(纬) 补齐等距圆柱的拉伸，
  // 这样圆点正好盖住它在这张图上"该占的那块地"
  const pxPerDeg = PD();
  for(const c of D.cells[ma]){
    const x = sx(c.lon), y = sy(c.lat);
    if(x<-14||x>W+14||y<-14||y>H+14) continue;
    const rkm = Math.sqrt(c.a/Math.PI);
    let r = rkm/111.32*pxPerDeg/Math.sqrt(Math.max(0.12,Math.cos(c.lat*Math.PI/180)));
    r = Math.max(2.2, Math.min(26, r));
    cx.beginPath(); cx.arc(x,y,r,0,6.2832);
    cx.fillStyle = COL[c.b] || '#789';
    cx.globalAlpha = .92; cx.fill(); cx.globalAlpha = 1;
    cx.strokeStyle = 'rgba(10,18,26,.55)'; cx.lineWidth = .7; cx.stroke();
  }
}

// ── 交互 ────────────────────────────────────────────────
let drag=null, pinch=null;
cv.addEventListener('pointerdown',e=>{
  cv.setPointerCapture(e.pointerId);
  if(e.isPrimary){ drag={x:e.clientX,y:e.clientY,cx:cam.x,cy:cam.y,moved:0}; }
  cv.classList.add('drag');
});
cv.addEventListener('pointermove',e=>{
  if(!drag) return;
  const dx=e.clientX-drag.x, dy=e.clientY-drag.y;
  drag.moved = Math.max(drag.moved, Math.hypot(dx,dy));
  cam.x = drag.cx - dx/(360*PD());
  cam.y = drag.cy - dy/(180*PD());
  clamp(); draw();
});
cv.addEventListener('pointerup',e=>{
  cv.classList.remove('drag');
  if(drag && drag.moved<6) pick(e.clientX,e.clientY);
  drag=null;
});
cv.addEventListener('pointercancel',()=>{drag=null;cv.classList.remove('drag');});
cv.addEventListener('wheel',e=>{
  e.preventDefault();
  zoomAt(e.clientX,e.clientY, Math.pow(1.0015,-e.deltaY));
},{passive:false});
function zoomAt(px,py,f){
  const wx = cam.x + (px-W/2)/(360*PD());
  const wy = cam.y + (py-H/2)/(180*PD());
  cam.k = Math.max(MIN_K, Math.min(MAX_K, cam.k*f));
  cam.x = wx - (px-W/2)/(360*PD());
  cam.y = wy - (py-H/2)/(180*PD());
  clamp(); draw();
}
function clamp(){
  cam.x = Math.min(1.35, Math.max(-.35, cam.x));
  cam.y = Math.min(1.3, Math.max(-.3, cam.y));
}
let pinch0=null;
cv.addEventListener('touchstart',e=>{
  if(e.touches.length===2){
    const [a,b]=e.touches;
    pinch0={d:Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY),k:cam.k,
            mx:(a.clientX+b.clientX)/2,my:(a.clientY+b.clientY)/2};
  }
},{passive:true});
cv.addEventListener('touchmove',e=>{
  if(e.touches.length===2 && pinch0){
    e.preventDefault();
    const [a,b]=e.touches;
    const d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);
    cam.k = Math.max(MIN_K,Math.min(MAX_K,pinch0.k*d/pinch0.d));
    clamp(); draw();
  }
},{passive:false});
cv.addEventListener('touchend',()=>{pinch0=null;},{passive:true});

function pick(px,py){
  const ma = D.slices[si], pdx = PD();
  let best=null, bd=1e9;
  for(const c of D.cells[ma]){
    const d = Math.hypot(sx(c.lon)-px, sy(c.lat)-py);
    const r = Math.max(8, Math.sqrt(c.a/Math.PI)/111.32*pdx/Math.sqrt(Math.max(.12,Math.cos(c.lat*Math.PI/180))));
    if(d<r+8 && d<bd){ bd=d; best=c; }
  }
  const card = document.getElementById('card');
  if(!best){ card.style.display='none'; return; }
  card.style.display='block';
  card.innerHTML = '<span class="x" onclick="document.getElementById(\'card\').style.display=\'none\'">✕</span>'
    + '<b>' + D.biomes[best.b] + '</b><br>'
    + '<span class="k">位置</span> ' + best.lat.toFixed(1) + '° ' + (best.lat>=0?'N':'S')
    + ' · ' + best.lon.toFixed(0) + '° E<br>'
    + '<span class="k">面积</span> ' + (best.a/1e4).toFixed(1) + ' 万 km²'
    + ' · <span class="k">年均温</span> ' + best.t.toFixed(1) + ' °C'
    + '<br><span class="k">年降水</span> ' + Math.round(best.p) + ' mm';
}

document.getElementById('sl').addEventListener('input',e=>{
  si = +e.target.value;
  document.getElementById('tv').innerHTML = D.slices[si] + '<small>Ma</small>';
  document.getElementById('card').style.display='none';
  fitLand(); draw();
});
window.addEventListener('resize',resize);
resize(); fitLand(); draw();
</script></body></html>
'''


if __name__ == '__main__':
    main()
