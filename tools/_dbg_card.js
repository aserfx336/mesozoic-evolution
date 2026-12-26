const fs=require('fs'), vm=require('vm');
const html=fs.readFileSync(__dirname+'/../dist/中生代01.html','utf8');
const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
const noop=()=>{}; const rafQ=[]; const micro=[];
function deepEl(){const fn=function(){return deepEl();};const t=Object.assign(fn,{});const cache={};
 return new Proxy(t,{get(o,k){if(Object.prototype.hasOwnProperty.call(o,k))return o[k];
  if(k===Symbol.toPrimitive)return()=>'';if(k==='toString')return()=>'';if(k==='length')return 0;
  if(k==='valueOf')return()=>0;if(k==='then')return undefined;
  if(k==='querySelectorAll')return()=>al();if(k==='querySelector')return()=>deepEl();
  if(k===Symbol.iterator)return function*(){};
  if(typeof k==='string'){if(!cache[k])cache[k]=deepEl();return cache[k];}return undefined;},
  set(o,k,v){o[k]=v;return true;},apply(){return deepEl();},has(){return true;}});}
function al(){return new Proxy([],{get(t,k){if(k==='length')return 6;
 if(typeof k==='string'&&/^\d+$/.test(k))return deepEl();
 if(k==='forEach')return f=>{for(let i=0;i<6;i++)f(deepEl(),i);};return undefined;}});}
const sb={document:deepEl(),console,setTimeout:f=>{micro.push(f);return 0;},clearTimeout:noop,
 setInterval:()=>0,clearInterval:noop,requestAnimationFrame:f=>{rafQ.push(f);return rafQ.length;},
 cancelAnimationFrame:noop,devicePixelRatio:1,atob:s=>Buffer.from(s,'base64').toString('binary'),
 DecompressionStream:undefined,URLSearchParams,performance:{now:()=>Date.now()},
 navigator:{userAgent:'node'},location:{search:'?auto=2',href:'file:///x.html'},
 localStorage:{getItem:()=>null,setItem:noop},addEventListener:noop,innerWidth:1200,innerHeight:700,
 fetch:()=>Promise.reject(new Error('no fetch'))};
sb.document.fonts={ready:{then:f=>{micro.push(()=>f());return {catch:noop};}}};
sb.window=sb;sb.globalThis=sb;sb.self=sb;
sb.Path2D=class{moveTo(){}lineTo(){}closePath(){}rect(){}arc(){}bezierCurveTo(){}quadraticCurveTo(){}ellipse(){}arcTo(){}isPointInPath(){return false;}addPath(){}setTransform(){}save(){}restore(){}translate(){}scale(){}rotate(){}fill(){}stroke(){}fillRect(){}strokeRect(){}clearRect(){}createLinearGradient(){return{addColorStop(){}};}createRadialGradient(){return{addColorStop(){}};}drawImage(){}putImageData(){}getImageData(){return{data:[]};}clip(){}closePath(){}measureText(){return{width:10};}fillText(){}strokeText(){}};
try{ vm.runInContext(scripts.join('\n;\n'), vm.createContext(sb), {filename:'s.js', timeout:60000}); }catch(e){ console.log('LOAD ERR', e.message); }
for(let i=0;i<40&&rafQ.length;i++){try{rafQ.shift()();}catch(e){}}
const id=process.argv[2]||'飞升';
console.log(sb.__drawer(id));
console.log(String(sb.__drawerHTML()).replace(/<[^>]+>/g,'\n').split('\n').filter(x=>x.trim()).join('\n'));
