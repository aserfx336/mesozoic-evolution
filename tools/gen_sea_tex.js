// 生成海面瓦片（512×512 RGB raw）。
// v2026.420：色板改成参照《侏罗纪》地图截图的深海蓝——深 #021d3c / 中 #034171 / 亮 #0270a7，
// 色相 200–211°、饱和度 .96–.99、明度 .24–.66（旧版是 #0d1d2b 的暗青灰，S .70 V .17）。
// v2026.425：用户反馈太亮太艳 → 饱和度 .98→.80、明度整体 ×0.8（深 #0a1c30 / 中 #133f61 / 亮 #1d698f），色相不变。
// 噪声结构与旧版完全一致（同 seed、同 5 层），只换色带映射；逐点映射所以拼接仍然无缝。
// 输出： tools/gen_sea_tex.js <out.rgb>
// 用法： node tools/gen_sea_tex.js .tmp/sea_tile.rgb   （由 gen_map_tex.py 调起）
const fs = require('fs');
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const N=512;
const L=[[2,3,.34],[5,9,.24],[11,24,.20],[22,44,.12],[45,92,.10]];
const sm=t=>t*t*(3-2*t),cl=v=>v<0?0:v>255?255:v|0;
// 三段色带：深海 → 中海 → 亮海（与参考图取样一致）
const C_DEEP=[10,28,48], C_MID=[19,63,97], C_BRIGHT=[29,105,143];
function ramp(t){
  t=Math.max(0,Math.min(1,t));
  if(t<0.5){const u=t*2;return[C_DEEP[0]+(C_MID[0]-C_DEEP[0])*u,C_DEEP[1]+(C_MID[1]-C_DEEP[1])*u,C_DEEP[2]+(C_MID[2]-C_DEEP[2])*u];}
  const u=(t-0.5)*2;return[C_MID[0]+(C_BRIGHT[0]-C_MID[0])*u,C_MID[1]+(C_BRIGHT[1]-C_MID[1])*u,C_MID[2]+(C_BRIGHT[2]-C_MID[2])*u];
}
const rnd=mulberry32(77);
const grids=L.map(([cx,cy])=>{const g=new Float32Array(cx*cy);for(let i=0;i<g.length;i++)g[i]=rnd();return g;});
const buf=Buffer.alloc(N*N*3);
for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  let v=0,tot=0;
  for(let l=0;l<L.length;l++){
    const [cx,cy,w]=L[l],g=grids[l];
    const fx=x/N*cx,fy=y/N*cy;
    const x0=Math.floor(fx)%cx,y0=Math.floor(fy)%cy;
    const x1=(x0+1)%cx,y1=(y0+1)%cy;
    const tx=sm(fx-Math.floor(fx)),ty=sm(fy-Math.floor(fy));
    const a=g[y0*cx+x0],b=g[y0*cx+x1],c=g[y1*cx+x0],d=g[y1*cx+x1];
    v+=w*((a*(1-tx)+b*tx)*(1-ty)+(c*(1-tx)+d*tx)*ty); tot+=w;
  }
  let k=(v/tot-0.5)*2; k=(k<0?-1:1)*Math.pow(Math.abs(k),0.85);
  const t=0.5+k*0.95;                  // 0.86：拉开深浅对比（p5≈深段、p95≈亮段，贴参考图 V .24–.66）
  const c=ramp(t);
  const dd=rnd()-0.5;
  const o=(y*N+x)*3;
  buf[o]=cl(Math.round(c[0]+dd)); buf[o+1]=cl(Math.round(c[1]+dd)); buf[o+2]=cl(Math.round(c[2]+dd));
}
fs.writeFileSync(process.argv[2], buf);
