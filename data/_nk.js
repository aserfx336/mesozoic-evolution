const fs=require('fs'),vm=require('vm');
const html=fs.readFileSync(__dirname + '/_old_risk.html','utf8');
const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
const noop=()=>{};const rafQ=[];const micro=[];
function deepEl(){const fn=function(){return deepEl();};const t=Object.assign(fn,{});const cache={};
return new Proxy(t,{get(o,k){if(Object.prototype.hasOwnProperty.call(o,k))return o[k];
if(k===Symbol.toPrimitive)return()=>'';if(k==='toString')return()=>'';if(k==='length')return 0;
if(k==='valueOf')return()=>0;if(k==='then')return undefined;
if(k==='querySelectorAll')return()=>al();if(k==='querySelector')return()=>deepEl();
if(k===Symbol.iterator)return function*(){};if(typeof k==='string'){if(!cache[k])cache[k]=deepEl();return cache[k];}
return undefined;},set(o,k,v){o[k]=v;return true;},apply(){return deepEl();},has(){return true;}});}
function al(){return new Proxy([],{get(t,k){if(k==='length')return 6;
if(typeof k==='string'&&/^\d+$/.test(k))return deepEl();
if(k==='forEach')return f=>{for(let i=0;i<6;i++)f(deepEl(),i);};return undefined;}});}
const sb={document:deepEl(),console,setTimeout:f=>{micro.push(f);return 0;},clearTimeout:noop,
setInterval:()=>0,clearInterval:noop,requestAnimationFrame:f=>{rafQ.push(f);return rafQ.length;},
cancelAnimationFrame:noop,devicePixelRatio:2,atob:s=>Buffer.from(s,'base64').toString('binary'),
DecompressionStream:undefined,URLSearchParams,performance:{now:()=>Date.now()},
navigator:{userAgent:'node'},location:{search:'?auto=2',href:'file:///x.html'},
localStorage:{getItem:()=>null,setItem:noop},addEventListener:noop,innerWidth:1280,innerHeight:800,
fetch:()=>Promise.reject(new Error('no'))};
sb.document.fonts={ready:{then:f=>{micro.push(()=>f());return{catch:noop};}}};
sb.window=sb;sb.globalThis=sb;sb.self=sb;
sb.Path2D=class{moveTo(){}lineTo(){}closePath(){}rect(){}arc(){}};
sb.document.createElement=()=>deepEl();sb.document.createElementNS=()=>deepEl();
const qc={};sb.document.querySelector=s=>(qc[s]||(qc[s]=deepEl()));
vm.runInContext(scripts.join('\n;\n'),vm.createContext(sb),{filename:'s.js',timeout:60000});
let t=performance.now();
const q=(a,p)=>{if(!a.length)return 0;const b=a.slice().sort((x,y)=>x-y);return b[Math.floor(p*(b.length-1))];};
(async()=>{
  for(let i=0;i<400&&(!sb.__probe||sb.__probe().phase!=='play');i++){
    while(micro.length){try{micro.shift()();}catch(e){}}
    for(let k=0;k<10;k++){const f=rafQ.shift();if(!f)break;t+=16.7;f(t);}
    await new Promise(r=>setImmediate(r));
  }
  const ratios=[];
  for(const ma of [200,180,150,120,90]) for(const tr of [2,4,6,8,9]) for(const diet of ['carn','herb','omni','pisc']){
    sb.__jump(ma); sb.__S.tier=tr; sb.__S.diet=diet;
    for(const rid of sb.__rids()){
      const c=sb.__cell(rid);
      if(c&&c.K>0&&c.N>0) ratios.push(c.N/c.K);
    }
  }
  console.log('样本',ratios.length,'N/K: p10',q(ratios,.1).toFixed(3),'中位',q(ratios,.5).toFixed(3),
    'p90',q(ratios,.9).toFixed(3),'p99',q(ratios,.99).toFixed(3),'>1 的比例',(ratios.filter(x=>x>1).length/ratios.length*100).toFixed(1)+'%');
})();
