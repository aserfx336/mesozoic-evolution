// 分层渲染的性能探针。用法：
//   node tools/shot.js "http://127.0.0.1:8765/region-map-lite.html?v=$RANDOM#133" \
//        /tmp/x.png "$(cat tools/probe_perf.js)" 8000
//
// **URL 上必须带 ?v=<随机>**：Chrome 对 http:// 页面做启发式缓存（本地服务器
// 不发 Cache-Control），不带查询串会一直测到旧页面——这个坑实际踩过，白测三轮。
//
// 数字取多次的**最小值**：最小值最接近真实渲染成本，平均值会被 GC / 调度抬高。
// 每一项绘制后都调 B.flush()（对三个 surface 各 getImageData 1 像素），否则量到
// 的只是"记录绘制命令"的时间——一次 draw 的命令记录 2–3 ms，真正光栅化 15–30 ms，
// 差一个数量级。分层之后主画布上只有 drawImage，只刷它会漏掉图层的开销。
(()=>{ try{
  const M=window.__map, B=M.dbg, L=B.layers;
  const run=(f,n)=>{ let best=1e9;
    for(let k=0;k<(n||6);k++){ const a=performance.now(); f(); B.flush();
      const d=performance.now()-a; if(d<best) best=d; }
    return +best.toFixed(1); };
  M.setTime(133,true); M.draw(); B.flush();
  const base=M.cam.k;
  const o={ size:[B.cv.width,B.cv.height], dpr:B.dpr };
  o.zoom={};
  for(const k of [base, 2, 5, 8]){
    M.cam.k=k; M.draw(); B.flush();
    o.zoom['k'+k] = {
      steady: run(()=>M.draw(), 8),
      zone:   run(()=>{ L[1].key='x'; M.draw(); }, 4),
      base:   run(()=>{ L[0].key='x'; M.draw(); }, 4),
      both:   run(()=>{ L[0].key='x'; L[1].key='x'; M.draw(); }, 4),
    };
  }
  M.cam.k=base; M.draw(); B.flush();
  o.blit2 = run(()=>{ const c=B.cx; c.save(); c.setTransform(1,0,0,1,0,0);
    c.clearRect(0,0,B.cv.width,B.cv.height);
    c.drawImage(L[0].c,0,0); c.drawImage(L[1].c,0,0); c.restore(); }, 8);
  let tog=1;
  o.frameSwitch = run(()=>{ M.setTime(tog?128:133,true); tog^=1; }, 4);
  const F=B.frame(); let n=0;
  for(const idx of B.ORDER) for(const r of F.regions[idx].rings) n+=r.length/2;
  o.zonePts=n; o.regions=F.regions.length;
  return o;
}catch(e){ return 'ERR '+(e&&e.message)+' @'+(e.stack||'').split('\n')[1]; } })()
