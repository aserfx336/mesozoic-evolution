# -*- coding: utf-8 -*-
"""连续版游戏地图：34 帧海岸线插值 + 11 片气候插值 + 真实时间预算。

投影：**Equal Earth**（等积，形状偏差 P95 1.6–1.8×）。
为什么不是等距圆柱：等距圆柱把南极画成横贯整幅底边的长条，
格子又被 1/cos φ 放大四五倍，玩家点不到自己的物种。
Equal Earth 是等积的，一格在屏幕上就是它真实大小的圆，
南极收敛到底部中央的一团，而不是一条边。

用法：python tools/make_game_map_cont.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import timebudget as TB          # noqa: E402

OUT = os.path.join(ROOT, 'docs', 'game-map-continuous.html')
# v2.143 起优先用重投影后的岸线（东亚按板块搬 + 全局真极移）。
# v1 是没搬过的，留着做对照与回退。
MORPH = os.path.join(ROOT, 'data', 'coast_morph_v2.json')
if not os.path.exists(MORPH):
    MORPH = os.path.join(ROOT, 'data', 'coast_morph_v1.json')
MOBILE = os.path.join(ROOT, 'data', 'world_mobile_v1.json')
# 极区岸线缺口（DEM 陆地 − 岸线并集）。判据层也要读：补出来的陆地
# 必须能接住格点，否则吸附会把点吸到「已经画成陆地、判据里却是海」的地方。
_GAPP = os.path.join(ROOT, 'data', 'land_gap_v1.json')
GAP = json.load(open(_GAPP, encoding='utf-8'))['gaps'] if os.path.exists(_GAPP) else {}


def _inside(rs, lon, lat):
    # 闭合边不能漏（见 check_map_vs_evidence.inside 的说明）：漏了会把
    # 整条向西的带判成陆地，格点因此不吸附、直接画到洋面上。
    for r in rs:
        k = False
        n = len(r)
        for i in range(n):
            x1, y1 = r[i]
            x2, y2 = r[(i + 1) % n]
            if ((y1 > lat) != (y2 > lat)) and \
                    (lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1):
                k = not k
        if k:
            return True
    return False


def _snap(rs, lon, lat, maxdeg=30.0, minpts=20):
    """把点吸到最近的**大陆**岸线顶点。返回 (lon, lat)。

    只在大环上找落点。小环多半是三五点的礁石或碎片，把点吸上去，
    屏幕上看就是一粒绿点浮在开阔海面上——像 bug，其实坐标没错。
    实测东亚六块 21 个落海点里，最近的「岸」有 1/3 在 20 点以下的小环上。
    """
    big = [r for r in rs if len(r) >= minpts]
    if not big:
        big = rs
    best, bx, by = None, lon, lat
    for r in big:
        for x, y in r:
            d = math.hypot((x - lon) * math.cos(math.radians(lat)), y - lat)
            if best is None or d < best:
                best, bx, by = d, x, y
    if best is not None and best <= maxdeg:
        return bx, by
    return lon, lat


_SWC = {}


def dem_land_snap(ma, lon, lat, maxdeg=26.0):
    """把点吸到 DEM 认的陆地上（就近取一格）。

    为什么还需要这一层：wbur（西缅）、khor（呵叻）、anna（安南）、afgh
    这几块在 PALEOMAP 的海岸线里**没有对应的多边形**——它们是特提斯
    拼贴体里的小块，岸线按板块给，这几块没给。于是不管怎么吸附，点都
    落在水里。DEM 是整张图给的，有陆地，就吸过去。

    找不到就原样返回，由自检报出来（宁可报错，不要凭空挪）。
    """
    key = str(int(round(ma / 5.0) * 5))
    if key not in _SWC:
        p = os.path.join(ROOT, 'data', 'seaway_v3.json')
        if not os.path.exists(p):
            p = os.path.join(ROOT, 'data', 'seaway_v2.json')
        _SWC[''] = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
        _SWC['w'] = _SWC[''].get('w') if _SWC[''] else 0
        _SWC['h'] = _SWC[''].get('h') if _SWC[''] else 0
    D = _SWC['']
    if not D:
        return lon, lat
    fr = D['frames'].get(key) or D['frames'].get('66')
    if not fr:
        return lon, lat
    W, H = D['w'], D['h']
    buf = bytearray(W * H)
    pos = 0
    for i in range(0, len(fr), 2):
        buf[pos:pos + fr[i + 1]] = bytes([fr[i]]) * fr[i + 1]
        pos += fr[i + 1]
    best, bx, by = None, lon, lat
    for dlat in range(-int(maxdeg), int(maxdeg) + 1, 2):
        for dlon in range(-int(maxdeg), int(maxdeg) + 1, 2):
            la = lat + dlat
            if not (-89 <= la <= 89):
                continue
            lo = ((lon + dlon + 180) % 360) - 180
            r = int(round(90 - la))
            c = int(round(lo + 180)) % W
            if buf[r * W + c] != 2:
                continue
            dd = math.hypot(dlon * math.cos(math.radians(lat)), dlat)
            if dd <= maxdeg and (best is None or dd < best):
                best, bx, by = dd, lo, la
    return bx, by


def cells_payload(M):
    """格点的**显示位置**单独算。

    气候模型用的纬度是 ANCHOR（手调的，为的是让季风、干旱落在该在的地方），
    海岸线用的是 GPlates。两套位置混用，画出来就有三成格点站在海里——
    这就是「错位」。显示层改用 GPlates 纬度，再吸附到最近的陆地点；
    气候字段（T/P/生物群/面积）一个都不动。
    """
    import world_model as G
    P = json.load(open(os.path.join(ROOT, 'data', 'paleo_blocks_paleomap.json'),
                       encoding='utf-8'))['blocks']
    d = json.load(open(MOBILE, encoding='utf-8'))
    c = d['cols']
    T = M['times']
    def rings_at(ma):
        """该时刻的陆地环（按 5 Myr 关键帧插值，和页面里的算法一致）。"""
        if ma >= T[0]:
            i0, i1, f = 0, 0, 0.0
        elif ma <= T[-1]:
            i0 = i1 = len(T) - 1
            f = 0.0
        else:
            i0 = 0
            while i0 < len(T) - 1 and T[i0 + 1] > ma:
                i0 += 1
            i1 = i0 + 1
            f = (T[i0] - ma) / (T[i0] - T[i1])
        rs = []
        for r in M['rings']:
            a = (i0 - r['s'], i1 - r['s'])
            pa = r['p'][a[0]] if 0 <= a[0] < len(r['p']) else None
            pb = r['p'][a[1]] if 0 <= a[1] < len(r['p']) else None
            q = pa or pb
            if not q:
                continue
            q2 = pb or pa
            rs.append([((q[k] + (q2[k] - q[k]) * f) / 10.0,
                        (q[k + 1] + (q2[k + 1] - q[k + 1]) * f) / 10.0)
                       for k in range(0, len(q), 2)])
        for q in M.get('caps', {}).get(str(T[i0]), []):
            rs.append([(q[k] / 10.0, q[k + 1] / 10.0) for k in range(0, len(q), 2)])
        for q in GAP.get(str(T[i0]), []):
            rs.append([(q[k], q[k + 1]) for k in range(0, len(q), 2)])
        return rs
    by, moved, total = {}, 0, 0
    for i in range(d['n']):
        si = c['SI'][i]
        ma = d['slices'][si]
        key = '%d_%d_%d' % (c['TI'][i], c['BI'][i], c['BD'][i])
        lon = c['LON'][i] / 10.0
        lat = c['LAT'][i] / 10.0
        bid = G.BL[c['BI'][i]][1][0]
        gl = P.get(bid, {}).get('lat', [None] * 11)
        # v2.142：东亚六块改用**模型自己的**纬度。
        # 它们的刚体纬度与 PALEOMAP 的块纬度最多差 18°（215 Ma 的 xia），
        # 若照旧用 P 纬度显示，点会画在 40°N 而气候按 22°N 算——玩家点开
        # 一格看到的数字，和它在地图上的位置对不上。只改这六块，
        # 落陆率 94.0% → 93.6%（少 6 个格），其余块不动。
        if bid not in getattr(G, 'RIGID', {}) and si < len(gl) and gl[si] is not None:
            lat = gl[si]                      # 显示纬度改用 GPlates
        rs = rings_at(ma)
        if rs:
            total += 1
            lon_n = ((lon + 180) % 360) - 180
            if not _inside(rs, lon_n, lat):
                moved += 1
                slon, slat = _snap(rs, lon_n, lat)
                if _inside(rs, slon, slat):
                    lon, lat = slon, slat
                elif bid in getattr(G, 'RIGID', {}) and si < len(gl) and gl[si] is not None:
                    # 刚体位置离岸太远，吸附到大环也救不回来（215 Ma 的 jiao
                    # 就在 11.7°）。退回 PALEOMAP 的纬度：宁可纬度偏 10°，
                    # 也不把点画到开阔洋面上——那看着就是坏图。
                    lon, lat = lon_n, gl[si]
                    if not _inside(rs, lon, lat):
                        lon, lat = _snap(rs, lon, lat)
                else:
                    lon, lat = slon, slat
            else:
                lon = lon_n
        by.setdefault(key, {})[str(ma)] = [
            lon, lat, c['T'][i] / 10.0, c['P'][i], c['BM'][i], c['AREA'][i] * 1e4]
    # 兜底之后仍在水里的：这个数必须是 0，否则页面上就是「点浮在洋面」。
    still = 0
    leftovers = []
    for i in range(d['n']):
        si = c['SI'][i]
        ma = d['slices'][si]
        key = '%d_%d_%d' % (c['TI'][i], c['BI'][i], c['BD'][i])
        p2 = by[key][str(ma)]
        rs = rings_at(ma)
        if not rs:
            continue
        lo = ((p2[0] + 180) % 360) - 180
        if _inside(rs, lo, p2[1]):
            continue
        # 吸附会把点放在岸线**顶点**上，射线法对边界点是模糊的（多半返回 False）。
        # 所以再给 0.2° 的容差，否则这条自检会把一半的吸附点误判成落海。
        near = min((abs(x - lo) * math.cos(math.radians(p2[1]))) ** 2 +
                   (y - p2[1]) ** 2
                   for r in rs for x, y in r) ** 0.5 if rs else 9
        if near > 0.2:
            still += 1
            leftovers.append((G.BL[c['BI'][i]][1][0], ma, round(near, 1)))
    print('格点吸附：%d / %d 落在海里，已吸到最近陆地（%.0f%%）；仍在水里 %d 个'
          % (moved, total, 100.0 * moved / max(1, total), still))
    if leftovers:
        from collections import Counter
        cnt = Counter(b for b, _, _ in leftovers)
        print('  仍在水里的块分布：%s'
              % '、'.join('%s×%d' % (k, v) for k, v in cnt.most_common(8)))
    return d['slices'], d['biomes'], by


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    M = json.load(open(MORPH, encoding='utf-8'))
    slices, biomes, by = cells_payload(M)
    segs = [[s[0], s[1], s[2], s[3]] for s in TB.SEGS]
    # v3 = v2 叠加浅海补水面（值 3 = 挖开的水）。有 v3 就用 v3。
    _sw = None
    for _n in ('seaway_v3.json', 'seaway_v2.json', 'seaway_v1.json'):
        _p = os.path.join(ROOT, 'data', _n)
        if os.path.exists(_p):
            _sw = _p
            break
    SW = json.load(open(_sw, encoding='utf-8'))
    _ol = os.path.join(ROOT, 'data', 'ocean_labels_v1.json')
    OCEAN_LAB = {}
    if os.path.exists(_ol):
        OCEAN_LAB = json.load(open(_ol, encoding='utf-8'))['labels']
    # 极冠环：v2.145 起改用 build_caps_v2 的全分辨率版本。
    # morph 里那份是简化过的，绕极环的极点段被当成冗余删掉，
    # 结果南极西半球整片不见（见 docs/MAP-v2.145）。
    _cap = os.path.join(ROOT, 'data', 'caps_v2.json')
    CAPS, CAPT = {}, []
    if os.path.exists(_cap):
        _c = json.load(open(_cap, encoding='utf-8'))
        CAPS, CAPT = _c['caps'], _c['times']
    # 极区岸线缺口：DEM 说是陆地、岸线并集里没有的那几块（南极西半球）。
    _gap = os.path.join(ROOT, 'data', 'land_gap_v1.json')
    GAPS, GAPT = {}, []
    if os.path.exists(_gap):
        _g = json.load(open(_gap, encoding='utf-8'))
        GAPS, GAPT = _g['gaps'], _g['times']
    # v2.163：生物群证据补的陆地（与判据用同一份文件、同一个画法）
    _lp = os.path.join(ROOT, 'data', 'land_patch_v1.json')
    if os.path.exists(_lp):
        _l = json.load(open(_lp, encoding='utf-8'))
        if not GAPT:
            GAPT = sorted(int(k) for k in _l.get('at', {}))
        for _t, _rings in _l.get('at', {}).items():
            GAPS.setdefault(str(_t), []).extend(_rings)
    data = {'times': M['times'], 'rings': M['rings'], 'caps': CAPS,
            'capT': CAPT, 'gaps': GAPS, 'gapT': GAPT,
            'seaway': {'w': SW['w'], 'h': SW['h'], 'pairs': SW['pairs'],
                       'frames': SW['frames']},
            'oceans': OCEAN_LAB,
            'slices': slices, 'biomes': biomes, 'cells': by,
            'segs': segs, 'total': round(TB.build()[1], 1)}
    js = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    print('数据 %.0f KB · 帧 %d · 链 %d · 格键 %d'
          % (len(js.encode()) / 1024, len(M['times']), len(M['rings']), len(by)))
    open(OUT, 'w', encoding='utf-8').write(HTML.replace('__DATA__', js))
    print('已写入 %s（%.0f KB）' % (OUT, os.path.getsize(OUT) / 1024))


HTML = r'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>中生代 · 连续漂移（Equal Earth）</title>
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;height:100%;overflow:hidden;background:#0a121b;
  font-family:system-ui,-apple-system,"PingFang SC",sans-serif;color:#dfe6e2}
#c{display:block;width:100%;height:100%;touch-action:none;cursor:grab}
#c.drag{cursor:grabbing}
.bar{position:fixed;left:0;right:0;top:0;padding:10px 14px 8px;
  background:linear-gradient(180deg,rgba(8,15,22,.94),rgba(8,15,22,0));
  pointer-events:none;z-index:2}
.bar h1{margin:0;font-size:14px;font-weight:500;color:#e8efe9}
.bar .sub{font-size:11px;color:#7d8d88;margin-top:2px}
.bottom{position:fixed;left:0;right:0;bottom:0;padding:8px 14px 12px;
  background:linear-gradient(0deg,rgba(8,15,22,.97),rgba(8,15,22,0));z-index:2}
.row{display:flex;align-items:center;gap:10px}
.ma{font-size:17px;font-weight:500;color:#eef4ee;min-width:78px;
  font-variant-numeric:tabular-nums}
.ma small{font-size:10px;color:#7d8d88;margin-left:2px}
.seg{font-size:10px;color:#8fa39c;flex:1;text-align:right;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
input[type=range]{width:100%;-webkit-appearance:none;height:24px;background:none;margin:2px 0}
input[type=range]::-webkit-slider-runnable-track{height:2px;background:#2b3a44}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:15px;height:15px;
  margin-top:-6.5px;border-radius:50%;background:#d8e2da;border:0}
.btns{display:flex;gap:8px;align-items:center;margin-top:2px}
.btns.view{margin-top:6px}
.btns.view .lbl{font-size:10px;color:#63767f;margin-right:2px}
button{background:#1b2a33;color:#cfdad4;border:1px solid #2b3c46;border-radius:7px;
  padding:5px 10px;font-size:11px;font-family:inherit}
button.on{background:#2f4a3c;border-color:#3f6350;color:#dff0e4}
#card{position:fixed;left:12px;right:12px;bottom:76px;background:rgba(14,24,32,.96);
  border:1px solid #24343d;border-radius:10px;padding:10px 12px;font-size:12px;
  line-height:1.7;display:none;z-index:3}
#card b{color:#fff;font-weight:500}
#card .k{color:#7d8d88}
</style></head><body>
<canvas id="c"></canvas>
<div class="bar"><h1>中生代 · 连续漂移</h1>
<div class="sub">Equal Earth 等积 · 拖动移动 · 双指缩放 · 点格子看数据</div></div>
<div id="card"></div>
<div class="bottom">
  <div class="row"><div class="ma" id="ma">228.00<small>Ma</small></div>
    <div class="seg" id="seg"></div></div>
  <input type="range" id="sl" min="0" max="1000" step="1" value="0">
  <div class="btns">
    <button id="play">▶ 播放</button>
    <button data-sp="1" class="on">1×</button>
    <button data-sp="10">10×</button>
    <button data-sp="60">60×</button>
    <button id="home">定位</button>
  </div>
  <div class="btns view">
    <span class="lbl">视角</span>
    <button data-m="ee" class="on">世界</button>
    <button data-m="north">北极</button>
    <button data-m="south">南极</button>
    <span class="lbl" style="margin-left:8px">图层</span>
    <button id="oc" class="on">洋名</button>
  </div>
</div>
<script>
const D = __DATA__;
const SEAWAY = D.seaway;
let SHOW_OCEAN = true;
const cv = document.getElementById('c'), cx = cv.getContext('2d');
// 顺序必须与 ecosystem.BIOME_ORDER 一致（v2.167 起 export_mobile 直接引用它，
// 这里仍是手写数组——加了 biome 就一定要在这儿补色，否则颜色会整体错一格）
const COL = ['#2f7a4a','#4e8f57','#6f9a4e','#3f7f57','#5c8f5f','#7fa07a','#8aa890','#9b9455','#b09358','#c0a06a',
             '#2d6b57','#b0a58a'];
const T = D.times, R = D.rings, S = D.slices;
const RAD = Math.PI/180;
let W=0,H=0,dpr=1;

// ── Equal Earth（Šavrič 等, 2018）────────────────────────
// 等积：球面上同样大的一块地，投到平面上面积不变。
// 南极收敛到底部中央，不会像等距圆柱那样横贯整幅底边。
const A1=1.340264, A2=-0.081106, A3=0.000893, A4=0.003796;
const POLE_X = 0.505662*Math.PI;      // 极点线半宽（φ=90 时 x/λ）
const POLE_Y = 1.311439;              // 极点线的 y
function ee(lon, lat){
  const lam = lon*RAD;
  const phi = Math.max(-89.999, Math.min(89.999, lat))*RAD;
  const th = Math.asin(Math.max(-1,Math.min(1, Math.sqrt(3)/2*Math.sin(phi))));
  const t2=th*th, t6=t2*t2*t2, t8=t6*t2;
  const den = A1 + 3*A2*t2 + 7*A3*t6 + 9*A4*t8;
  return [2*Math.sqrt(3)*lam*Math.cos(th)/(3*den),
          th*(A1 + A2*t2 + A3*t6 + A4*t8)];
}
const norm = lon => ((lon + 180) % 360 + 360) % 360 - 180;

// ── 极地视角：南极方位等积（LAEA，切点 -90°）───────────────
// 世界图用 Equal Earth 时，南极必然被压成底部一条窄带——面积没丢，
// 但一格挤在一行里，点不准。切到这个投影，南极变成一整个圆盘。
let MODE = 'ee';          // 'ee' | 'north' | 'south'
function laeaPolar(lon, lat, pole){        // pole = +1 北极 / -1 南极
  const lam = norm(lon)*RAD;
  const phi = Math.max(-89.999, Math.min(89.999, lat))*RAD;
  const k = Math.sqrt(2/(1 + pole*Math.sin(phi)));
  return [k*Math.cos(phi)*Math.sin(lam), -pole*k*Math.cos(phi)*Math.cos(lam)];
}
function proj(lon, lat){
  if(MODE==='north') return laeaPolar(lon, lat, 1);
  if(MODE==='south') return laeaPolar(lon, lat, -1);
  return ee(norm(lon), lat);
}

// 相机：中心在投影坐标里，s = 每单位多少像素
let cam={u:0, v:0, s:60};
const SX=u=>W/2+(u-cam.u)*cam.s;
const SY=v=>H/2-(v-cam.v)*cam.s;

function resize(){
  dpr=Math.min(window.devicePixelRatio||1,2);
  W=cv.clientWidth; H=cv.clientHeight;
  cv.width=Math.round(W*dpr); cv.height=Math.round(H*dpr);
  cx.setTransform(dpr,0,0,dpr,0,0); draw();
}

// ── 时间 ────────────────────────────────────────────────
let ma=228.0, playing=false, speed=1, tPrev=0;
function bracket(){
  if(ma>=T[0]) return [0,0,0];
  if(ma<=T[T.length-1]) return [T.length-1,T.length-1,0];
  let i=0; while(i<T.length-1 && T[i+1]>ma) i++;
  return [i,i+1,(T[i]-ma)/(T[i]-T[i+1])];
}
const idxPts=(r,t)=>{const j=t-r.s; return (j<0||j>=r.p.length)?null:r.p[j];};

// ── 背景层 ──────────────────────────────────────────────
let bg=null,bgx=null,bgKey='',lastMa=null;
function driftPx(){
  if(lastMa===null||lastMa===ma) return 0;
  return Math.abs(lastMa-ma)*50*0.8615*cam.s/6371;
}
// 陆表海：RLE 解成 Uint8Array，按帧缓存（3 值：0 深海 1 浅海 2 陆）
const SWCACHE={};
function seawayBuf(maF){
  const k=String(maF);
  if(SWCACHE[k]!==undefined) return SWCACHE[k];
  const fr=SEAWAY.frames[k];
  if(!fr){ SWCACHE[k]=null; return null; }
  const n=SEAWAY.w*SEAWAY.h, buf=new Uint8Array(n);
  let p=0;
  for(let i=0;i<fr.length;i+=2){
    const v=fr[i], c=fr[i+1];
    buf.fill(v,p,p+c); p+=c;
  }
  SWCACHE[k]=buf; return buf;
}

function buildBg(){
  if(!bg){bg=document.createElement('canvas');bgx=bg.getContext('2d');}
  if(bg.width!==cv.width||bg.height!==cv.height){bg.width=cv.width;bg.height=cv.height;}
  const g=bgx; g.setTransform(dpr,0,0,dpr,0,0);
  g.fillStyle='#0d1a26'; g.fillRect(0,0,W,H);

  // 经纬网（Equal Earth 里纬线是直线，经线是曲线）
  g.strokeStyle='#1b2c38'; g.lineWidth=1;
  for(let lon=-180;lon<=180;lon+=30){
    g.beginPath();
    for(let lat=-90;lat<=90;lat+=5){
      const [u,v]=proj(lon,lat), X=SX(u), Y=SY(v);
      lat===-90?g.moveTo(X,Y):g.lineTo(X,Y);
    }
    g.stroke();
  }
  for(let lat=-60;lat<=60;lat+=30){
    g.beginPath();
    for(let lon=-180;lon<=180;lon+=10){
      const [u,v]=proj(lon,lat), X=SX(u), Y=SY(v);
      lon===-180?g.moveTo(X,Y):g.lineTo(X,Y);
    }
    g.stroke();
  }
  if(MODE!=='ee'){                       // 极地视角画一条赤道圈当外框
    g.strokeStyle='#243844'; g.beginPath();
    for(let lon=-180;lon<=180;lon+=5){
      const [u,v]=proj(lon,0), X=SX(u), Y=SY(v);
      lon===-180?g.moveTo(X,Y):g.lineTo(X,Y);
    }
    g.stroke();
  }

  const [i0,i1,f]=bracket();
  const paths=[];
  const POLE = MODE==='north'?1:(MODE==='south'?-1:0);

  // ── 环 → 投影点列 ───────────────────────────────────────
  // 三件事必须一起做，缺一件就出错：
  //  ① 经度**解缠**。原始环的经度常被整体平移到 [123,491] 这种区间，
  //     逐点取模会在日界线处跳 360°，连出来是一条横贯全图的直线。
  //  ② 极地视角要**按半球裁剪**。不裁，对面半球的环会翻到圆盘上——
  //     v2.144 的北极视角就是整张图变成陆地色。
  //  ③ 裁剪出来的赤道边要**补点**。不补，沿赤道的边在方位投影里走弦线，
  //     从圆盘这头直接切到那头，看起来就是一根辐条。
  function ringLL(pa,pb,sc){
    const s=sc||10, ll=[]; let prev=null;
    for(let k=0;k<pa.length;k+=2){
      const lo=pa[k]/s+((pb[k]/s)-(pa[k]/s))*f;
      const la=pa[k+1]/s+((pb[k+1]/s)-(pa[k+1]/s))*f;
      let x=lo;
      if(prev!==null){
        while(x-prev>180) x-=360;
        while(x-prev<-180) x+=360;
      }
      ll.push([x,la]); prev=x;
    }
    return ll;
  }
  function clipHemi(ll,sgn){
    const out=[], n=ll.length;
    for(let i=0;i<n;i++){
      const a=ll[i], b=ll[(i+1)%n];
      const da=sgn*a[1], db=sgn*b[1];
      if(da>=0) out.push(a);
      if((da>=0)!==(db>=0)){
        const t=da/(da-db);
        out.push([a[0]+(b[0]-a[0])*t, 0]);
      }
    }
    return out;
  }
  // 顶点之间不能走弦线。海岸线的顶点间隔常在 1–5°，插值帧里还会更疏；
  // 在极地投影里，一条 20° 经差的边如果连直线，就会从极点旁边切过去，
  // 填出来是一根从圆心射出的辐条——v2.144 南极那圈「风车」就是这么多来的。
  // 按 2° 加密，经度差大的段沿纬线走（Δlat≈0 时线性插值正好是纬线）。
  function densify(ll){
    const out=[];
    for(let i=0;i<ll.length;i++){
      const a=ll[i], b=ll[(i+1)%ll.length];
      out.push(a);
      const dlo=b[0]-a[0], dla=b[1]-a[1];
      const d=Math.hypot(dlo*Math.cos((a[1]+b[1])/2*RAD), dla);
      if(d>2.0){
        const n=Math.ceil(d/2.0);
        for(let k=1;k<n;k++) out.push([a[0]+dlo*k/n, a[1]+dla*k/n]);
      }
    }
    return out;
  }
  function densifyEq(ll){
    const out=[];
    for(let i=0;i<ll.length;i++){
      const a=ll[i], b=ll[(i+1)%ll.length];
      out.push(a);
      if(a[1]===0 && b[1]===0){
        const d=b[0]-a[0], n=Math.ceil(Math.abs(d)/8);
        for(let k=1;k<n;k++) out.push([a[0]+d*k/n, 0]);
      }
    }
    return out;
  }
  const softs=[];            // 「补出来的陆地」：只填不描边
  function pushRing(pa,pb,sc,soft){
    let ll=densify(ringLL(pa,pb,sc));
    if(ll.length<3) return;
    if(POLE){                                  // ── 极地视角 ──
      ll=densifyEq(clipHemi(ll,POLE));
      if(ll.length<3) return;
      const p=new Path2D(); let st=false;
      for(const q of ll){
        const [u,v]=proj(q[0],q[1]), X=SX(u), Y=SY(v);
        if(!st){p.moveTo(X,Y);st=true;} else p.lineTo(X,Y);
      }
      p.closePath();
      (soft?softs:paths).push(p);
      return;
    }
    // ── 世界图 ──
    // Equal Earth 的 x 随经度线性增长，跨日界线的环必须**整条平移一份**再画，
    // 而不是逐点取模。三份（-360 / 0 / +360）里挑落在画布上的那些。
    let lo0=1e9, lo1=-1e9;
    for(const q of ll){ if(q[0]<lo0)lo0=q[0]; if(q[0]>lo1)lo1=q[0]; }
    const polar=(lo1-lo0)>=340;
    const sgn=(ll[0][1]>=0)?1:-1;
    for(const sh of [-360,0,360]){
      if(lo1+sh<-181 || lo0+sh>181) continue;
      const p=new Path2D(); let st=false;
      if(polar){                               // 绕极环：沿极点线闭合
        const [u0,v0]=ee(ll[0][0]+sh, sgn*89.99);
        p.moveTo(SX(u0),SY(v0)); st=true;
      }
      for(const q of ll){
        const [u,v]=ee(q[0]+sh,q[1]), X=SX(u), Y=SY(v);
        if(!st){p.moveTo(X,Y);st=true;} else p.lineTo(X,Y);
      }
      if(polar){
        const [u1,v1]=ee(ll[ll.length-1][0]+sh, sgn*89.99);
        p.lineTo(SX(u1),SY(v1));
      }
      p.closePath();
      (soft?softs:paths).push(p);
    }
  }

  for(const r of R){
    const a=idxPts(r,i0), b=idxPts(r,i1);
    if(!a&&!b) continue;
    pushRing(a||b, b||a);
  }

  // 极冠环：逐帧照搬，不插值（绕极环插值会填成甜甜圈）。
  // 取最近的一帧——caps 只含有极冠的那些帧。
  if(D.capT && D.capT.length){
    let cf=D.capT[0];
    for(const k of D.capT) if(Math.abs(k-ma)<Math.abs(cf-ma)) cf=k;
    const cs=D.caps[String(cf)]||[];
    for(const cp of cs) pushRing(cp, cp, 1);
  }
  // 极区缺口：同一帧的 DEM 陆地 − 岸线并集，当陆地补齐。
  // 缺口是「一整块」，没有逐帧对应关系，取最近帧。
  if(D.gapT && D.gapT.length){
    let gf=D.gapT[0];
    for(const k of D.gapT) if(Math.abs(k-ma)<Math.abs(gf-ma)) gf=k;
    for(const gp of (D.gaps[String(gf)]||[])) pushRing(gp, gp, 1, true);
  }

  // ── 陆表海 / 挖水：先把要画的格子准备好 ──────────────────
  // 半格修正：栅格的格心在 (c−180, 90−r)，而四边形以前是从格心画到格心+1，
  // 等于整体偏了半格。世界视图上只有 0.45 px，看不出来；但判据按格心取值、
  // 页面按格心绘制，两边必须是同一个格——v2.156 的像素核验就是被这半格
  // 绊住的（莫斯科那一格判海、页面画的是邻格）。
  const swBuf = seawayBuf(T[i0]);
  function swQuads(want, cb){
    if(!swBuf) return;
    const NW=SEAWAY.w, NH=SEAWAY.h;
    for(let r=0;r<NH;r++){
      const lat0=90-r+0.5, lat1=lat0-1, base=r*NW;
      // 极地视角只画本半球；极点相邻行会退化成楔子；82° 以上是高程噪声。
      if(POLE && lat0*POLE <= 0) continue;
      if(lat1 <= -89 || lat0 >= 89) continue;
      if(Math.abs(lat0) > 83) continue;
      // 一段连续的格子不能画成一个大四边形：极地投影下四个角一连就是
      // 蝴蝶结，成了一条从圆盘边缘直插圆心的尖刺。按 1/cosφ 切块，
      // 让每块投影后还是四边形。
      const CHUNK=Math.max(2, Math.min(30, Math.round(1/Math.max(0.03,Math.cos(Math.abs(lat0)*RAD)))));
      let c=0;
      while(c<NW){
        if(swBuf[base+c]!==want){ c++; continue; }
        let c2=c;
        while(c2+1<NW && swBuf[base+c2+1]===want) c2++;
        // 贴着日界线的游程不画。栅格在 seam 处分成两列（±180），极地投影里
        // laeaPolar(±180) 落在同一条半径上、但 atan2 的符号相反，四条边一连
        // 就是一根从圆心射到边缘的楔子——v2.156 南极视角那根蓝线就是它。
        // 这两列只占 0.22% 的经度，世界视图上不到 1 px，跳过没有代价。
        if(c===0 || c2===NW-1){ c=c2+1; continue; }
        for(let c0=c;c0<=c2;c0+=CHUNK){
          const c1=Math.min(c0+CHUNK-1,c2);
          // 经度要夹在 ±180 之内。最东那一格本来覆盖 178.5–180.5，
          // 而 laeaPolar(180.5) 会翻到对侧（= −179.5），四边形因此变成
          // 一根横跨圆盘的细长三角——v2.156 南极视角那根从圆心射出的蓝线
          // 就是这么来的（数据里没有它）。
          cb(Math.max(-179.9, c0-180.5), Math.min(179.9, c1-180+0.5), lat0, lat1);
        }
        c=c2+1;
      }
    }
  }
  function quad(path, lon0, lon1, lat0, lat1){
    const A=proj(lon0,lat0), B=proj(lon1,lat0),
          C=proj(lon1,lat1), Dd=proj(lon0,lat1);
    path.moveTo(SX(A[0]),SY(A[1])); path.lineTo(SX(B[0]),SY(B[1]));
    path.lineTo(SX(C[0]),SY(C[1])); path.lineTo(SX(Dd[0]),SY(Dd[1]));
    path.closePath();
  }
  // 值 3 = 「挖开的水」：岸线判陆、DEM 判深海（见 tools/build_shelf.py）。
  // 两个 PALEOMAP 产品打架时信深海——−3000 m 的格不可能是陆地，
  // 而岸线在特提斯这种窄洋里确实会糊成一片。
  const carPath=new Path2D(); let nCar=0;
  swQuads(3,(a,b,c2,d)=>{ quad(carPath,a,b,c2,d); nCar++; });
  if(nCar){
    const cl=new Path2D();
    cl.rect(-1e5,-1e5,2e5,2e5); cl.addPath(carPath);
    g.save(); g.clip(cl,'evenodd');
  }

  // ── 陆地：先并成一块，再描一次外缘 ─────────────────────
  // 不能逐环描边：GPlates 的海岸线是「每个板块一套」，拼在一起时每块都带
  // 自己的海岸线，放大后就是一堆错开的亮线和裂缝。
  // 顺序：深色外缘（最宽）→ 陆地色外扩（盖住板间缝）→ 填充。
  // 陆地色那两遍比外缘窄，留在外面的就是一圈深色海岸线。
  // 外扩宽度要跟着缩放走：世界视图 1°≈0.9 px 时缝只有 1–2 px，
  // 放大到 5 px/度 时缝能到 5 px，固定宽度盖不住。
  const pxDeg = 0.01503*cam.s;
  const gap = Math.max(1.6, 0.42*pxDeg);
  g.lineJoin='round'; g.lineCap='round';
  g.strokeStyle='#20302e'; g.lineWidth=gap+6.0;
  for(const p of paths) g.stroke(p);
  g.strokeStyle='#42503f'; g.lineWidth=gap+2.6;
  for(const p of paths) g.stroke(p);
  g.strokeStyle='#42503f'; g.lineWidth=gap+0.8;
  for(const p of paths) g.stroke(p);
  g.fillStyle='#42503f';
  for(const p of paths) g.fill(p);
  // 补出来的陆地最后画，**不描边**：它没有真实海岸线（那是岸线缺失的一块），
  // 描边会在极地投影里沿着 ±180° 的退化边画出一条从圆心射出的线。
  // 用陆地色描一圈盖住接缝，边就并进大陆里了。
  if(softs.length){
    g.strokeStyle='#42503f'; g.lineWidth=gap+7.5;
    for(const p of softs) g.stroke(p);
    for(const p of softs) g.fill(p);
  }
  if(nCar) g.restore();

  // ── 陆表海层 ──────────────────────────────────────────────
  // 我们的海岸线是「今天的 0 m 岸线旋转」，不含当时的陆表海——这正是
  // 6 条海相证据（Holzmaden、欧洲白垩、Eromanga…）落在陆上的原因。
  // 这一层把 PALEOMAP PaleoDEM 里 0 ~ −200 m 的格子，加上文献补片
  // （`data/shelf_fix_v1.json`）铺上去，补的就是那个缺口。
  // 半透明：DEM 是 2018 版、旋转是 2021 版，边界差 1–2°，
  // 多出来的一圈看起来正好是陆架。
  if(swBuf){
    g.fillStyle='rgba(46,124,158,0.80)';
    // **逐块 fill**，不能攒成一个 Path2D 再一次 fill。
    // 攒成一条路径时，跨日界线的两个四边形在 nonzero 规则下方向相反，
    // 会把整条直径「抵消」出来——v2.156 的南极视角上那根从圆心射出的
    // 蓝线就是这么来的（数据里没有那根线，路径填充规则造的）。
    swQuads(1,(a,b,c2,d)=>{ g.beginPath(); quad(g,a,b,c2,d); g.fill(); });
  }

  // ── 洋名 ────────────────────────────────────────────────
  // 只标名字不画边界：洋壳等时线我们没有，硬画边界就是编。
  // 位置由 tools/build_ocean_labels.py 按两侧地体算出并验过是海。
  if(SHOW_OCEAN){
    // 洋名只有 11 片（跟气候切片同网格），海岸线有 34 帧。
    // 直接拿 T[i0] 当下标，大部分帧（223、218…）在 D.oceans 里不存在，
    // 标签会整层消失——第一次接进页面时就是这样，一张都没画出来。
    const labKey = S.reduce((p,q)=>Math.abs(q-ma)<Math.abs(p-ma)?q:p, S[0]);
    const lab = D.oceans[String(labKey)] || [];
    g.textAlign='center'; g.textBaseline='middle';
    for(const o of lab){
      // 极地视角只画本半球的洋名。LAEA 会把对面半球压进同一个圆里
      // （r 最大到 2），只按半径裁剪挡不住——66 Ma 南极视角曾把
      // 「中央大西洋」「北方海」画到南半球圆盘上。
      if(MODE==='south' && o.lat > 5) continue;
      if(MODE==='north' && o.lat < -5) continue;
      const [u,v] = proj(o.lon, o.lat);
      const X = SX(u), Y = SY(v);
      if(X<-40||X>W+40||Y<-20||Y>H+20) continue;
      const fs = Math.max(9, Math.min(15, 11 + 2*Math.log2(Math.max(1,cam.s/40))));
      g.font = '500 '+fs.toFixed(1)+'px system-ui,"PingFang SC",sans-serif';
      g.lineWidth = 3.2; g.strokeStyle = 'rgba(8,22,32,.75)';
      g.strokeText(o.zh, X, Y);
      g.fillStyle = 'rgba(150,205,225,.92)';
      g.fillText(o.zh, X, Y);
    }
  }

  if(MODE!=='ee') g.restore();
  lastMa=ma;
}

// ── 格：11 片气候插值。等积投影下，圆点就是真实的圆 ──────
const KM2U = 0.8615/6371;      // 1 km 在投影坐标里的长度
function cellAt(t){
  if(t>=S[0]) return [S[0],S[0],0];
  if(t<=S[S.length-1]) return [S[S.length-1],S[S.length-1],0];
  let i=0; while(i<S.length-1 && S[i+1]>t) i++;
  return [S[i],S[i+1],(S[i]-t)/(S[i]-S[i+1])];
}
function drawCells(){
  const [s0,s1,f]=cellAt(ma), k0=String(s0), k1=String(s1);
  if(MODE!=='ee'){                  // 极地视角：格子和陆地一样裁到赤道圈
    cx.save();
    cx.beginPath(); cx.arc(SX(0),SY(0), 1.0*cam.s, 0, 6.2832); cx.clip();
  }
  for(const key in D.cells){
    const o=D.cells[key], a=o[k0], b=o[k1]||o[k0];
    if(!a||!b) continue;
    const lo=a[0]+(b[0]-a[0])*f, la=a[1]+(b[1]-a[1])*f;
    const [u,v]=proj(lo, la), X=SX(u), Y=SY(v);
    if(X<-20||X>W+20||Y<-20||Y>H+20) continue;
    const area=a[5]+(b[5]-a[5])*f;
    let r=Math.sqrt(area/Math.PI)*KM2U*cam.s;
    r=Math.max(1.5, Math.min(90, r*0.72));
    cx.beginPath(); cx.arc(X,Y,r,0,6.2832);
    cx.fillStyle=COL[f<0.5?a[4]:b[4]]||'#789';
    cx.globalAlpha=.62; cx.fill(); cx.globalAlpha=1;
    cx.strokeStyle='rgba(10,18,26,.35)'; cx.lineWidth=.5; cx.stroke();
  }
  if(MODE!=='ee') cx.restore();
}

function draw(){
  // key 里必须带 MODE：世界图与极地视角的相机数值可能撞上，
  // 只按相机判会让极地视角直接用世界图的背景。
  const key=MODE+'|'+(SHOW_OCEAN?'o':'-')+'|'+Math.round(cam.u*1e4)+'|'+Math.round(cam.v*1e4)+'|'
    +cam.s.toFixed(2)+'|'+W+'x'+H+'|'+Math.round(ma/5);
  if(key!==bgKey || driftPx()>0.7){ buildBg(); bgKey=key; }
  cx.setTransform(1,0,0,1,0,0); cx.drawImage(bg,0,0);
  cx.setTransform(dpr,0,0,dpr,0,0);
  drawCells();
}

// ── 播放：用 timebudget 的段表 ───────────────────────────
function kyrPerSec(t){
  for(const s of D.segs){ if(t<=s[0]&&t>=s[1]) return s[2]; }
  return t>D.segs[0][0]?D.segs[0][2]:D.segs[D.segs.length-1][2];
}
function segName(t){
  for(const s of D.segs){ if(t<=s[0]&&t>=s[1]) return s[3]; }
  return '';
}
function tick(ts){
  if(!playing) return;
  if(!tPrev){tPrev=ts; requestAnimationFrame(tick); return;}
  const dt=Math.min(0.1,(ts-tPrev)/1000); tPrev=ts;
  ma=Math.max(66, ma - kyrPerSec(ma)*dt*speed/1000);
  if(ma<=66){playing=false;document.getElementById('play').textContent='▶ 播放';}
  sync();
}
const sl=document.getElementById('sl'), maEl=document.getElementById('ma'),
      segEl=document.getElementById('seg');
function sync(){
  maEl.innerHTML=ma.toFixed(2)+'<small>Ma</small>';
  segEl.textContent=segName(ma);
  sl.value=Math.round((228-ma)/162*1000);
  document.getElementById('card').style.display='none';
  draw();
}
sl.addEventListener('input',e=>{
  playing=false; document.getElementById('play').textContent='▶ 播放';
  ma=228-(+e.target.value)/1000*162; sync();
});
document.getElementById('play').addEventListener('click',e=>{
  playing=!playing; tPrev=0;
  e.target.textContent=playing?'❚❚ 暂停':'▶ 播放';
  if(playing) requestAnimationFrame(tick);
});
document.querySelectorAll('[data-sp]').forEach(b=>b.addEventListener('click',e=>{
  speed=+e.target.dataset.sp;
  document.querySelectorAll('[data-sp]').forEach(x=>x.classList.remove('on'));
  e.target.classList.add('on');
}));
document.getElementById('home').addEventListener('click',()=>{fitLand();draw();});
document.getElementById('oc').addEventListener('click',e=>{
  SHOW_OCEAN = !SHOW_OCEAN;
  e.target.classList.toggle('on', SHOW_OCEAN);
  bgKey=''; draw();
});
document.querySelectorAll('[data-m]').forEach(b=>b.addEventListener('click',e=>{
  MODE=e.target.dataset.m;
  document.querySelectorAll('[data-m]').forEach(x=>x.classList.remove('on'));
  e.target.classList.add('on');
  fitLand(); draw();
}));

function fitLand(){
  if(MODE!=='ee'){
    const top=60, bottom=150;            // 标题栏 / 控件大概占这些
    const avail=Math.max(120, H-top-bottom);
    const cy=top+avail/2;
    cam.s=Math.min(W, avail)/2 / (Math.SQRT2*1.04);
    cam.u=0;
    cam.v=(cy-H/2)/cam.s;                // 把极点挪到 cy
    return;
  }
  const [i0,i1]=bracket();
  const big=R.slice().sort((a,b)=>b.n-a.n).slice(0,60);
  let u0=1e9,u1=-1e9,v0=1e9,v1=-1e9;
  for(const r of big){
    const a=idxPts(r,i0)||idxPts(r,i1); if(!a) continue;
    for(let k=0;k<a.length;k+=2){
      const [u,v]=proj(a[k]/10, a[k+1]/10);
      if(u<u0)u0=u; if(u>u1)u1=u; if(v<v0)v0=v; if(v>v1)v1=v;
    }
  }
  if(u1<u0){cam={u:0,v:0,s:60};return;}
  cam.u=(u0+u1)/2; cam.v=(v0+v1)/2;
  cam.s=Math.min(W/((u1-u0)*1.12), H/((v1-v0)*1.18));
}

// ── 交互 ────────────────────────────────────────────────
let drag=null;
cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);
  drag={x:e.clientX,y:e.clientY,u:cam.u,v:cam.v,m:0};cv.classList.add('drag');});
cv.addEventListener('pointermove',e=>{
  if(!drag)return;
  const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
  drag.m=Math.max(drag.m,Math.hypot(dx,dy));
  cam.u=drag.u-dx/cam.s; cam.v=drag.v+dy/cam.s;
  draw();
});
cv.addEventListener('pointerup',e=>{
  cv.classList.remove('drag');
  if(drag&&drag.m<6) pick(e.clientX,e.clientY);
  drag=null;
});
cv.addEventListener('pointercancel',()=>{drag=null;cv.classList.remove('drag');});
cv.addEventListener('wheel',e=>{e.preventDefault();zoomAt(e.clientX,e.clientY,Math.pow(1.0015,-e.deltaY));},{passive:false});
function zoomAt(px,py,f){
  const u=cam.u+(px-W/2)/cam.s, v=cam.v-(py-H/2)/cam.s;
  cam.s=Math.max(8,Math.min(4000,cam.s*f));
  cam.u=u-(px-W/2)/cam.s; cam.v=v+(py-H/2)/cam.s;
  draw();
}
let pinch=null;
cv.addEventListener('touchstart',e=>{if(e.touches.length===2){
  const[a,b]=e.touches;pinch={d:Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY),s:cam.s};}},{passive:true});
cv.addEventListener('touchmove',e=>{if(e.touches.length===2&&pinch){e.preventDefault();
  const[a,b]=e.touches,d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);
  cam.s=Math.max(8,Math.min(4000,pinch.s*d/pinch.d));draw();}},{passive:false});
cv.addEventListener('touchend',()=>{pinch=null;},{passive:true});

function pick(px,py){
  const [s0,s1,f]=cellAt(ma), k0=String(s0), k1=String(s1);
  let best=null, bd=1e9;
  for(const key in D.cells){
    const o=D.cells[key], a=o[k0], b=o[k1]||o[k0];
    if(!a||!b) continue;
    const lo=a[0]+(b[0]-a[0])*f, la=a[1]+(b[1]-a[1])*f;
    const [u,v]=proj(lo,la), X=SX(u), Y=SY(v);
    const d=Math.hypot(X-px,Y-py);
    const r=Math.max(11, Math.sqrt((a[5]+(b[5]-a[5])*f)/Math.PI)*KM2U*cam.s);
    if(d<r+10 && d<bd){bd=d; best={lo,la,a,b,f,key};}
  }
  const card=document.getElementById('card');
  if(!best){card.style.display='none';return;}
  const bi=best.f<0.5?best.a[4]:best.b[4];
  const area=best.a[5]+(best.b[5]-best.a[5])*best.f;
  const T_=best.a[2]+(best.b[2]-best.a[2])*best.f;
  const P_=best.a[3]+(best.b[3]-best.a[3])*best.f;
  card.style.display='block';
  card.innerHTML='<b>'+D.biomes[bi]+'</b><br>'
    +'<span class="k">位置</span> '+best.la.toFixed(1)+'° '+(best.la>=0?'N':'S')
    +' · '+best.lo.toFixed(0)+'°<br>'
    +'<span class="k">面积</span> '+(area/1e4).toFixed(1)+' 万 km²'
    +' · <span class="k">年均温</span> '+T_.toFixed(1)+' °C<br>'
    +'<span class="k">年降水</span> '+Math.round(P_)+' mm';
}

window.addEventListener('resize',resize);
resize(); fitLand(); sync();
</script></body></html>
'''


if __name__ == '__main__':
    main()
