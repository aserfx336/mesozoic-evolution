# -*- coding: utf-8 -*-
"""把 game/ 打包成一个可以直接双击打开的单文件 HTML（输出 dist/中生代01.html）。

为什么需要它：游戏的地图分片是 fetch 加载的，file:// 下会被 CORS 拦掉，
非得起个 http 服务。对"我想发给朋友直接玩一下"的场景，单文件版把 34 帧几何、群落、树、
承载力表、离线烘焙战术全息底图全部内联，双击就开。

体积瘦身（v2026.7xx）：
  · 纯文本大脚本（world / tree / treeorn / treesau / vegg / events / ptdata / news / parts / game.js）与 34 帧 fNN.bin
    全部做 RFC 1951 raw-deflate 9 级压缩，运行时用 2.5 KB 同步纯 JS 解压器还原（不依赖
    DecompressionStream 与 TextDecoder，兼容全部老 Android 第三方 WebView 与 smoke 测试）；
  · data/img/ 中 PNG 剪影做无损 WebP 压缩（像素 100% 比特一致）、JPG 插图转 Q78 WebP，
    并取「原图与 WebP 中更小者」；
  · 已移除旧版 demtex / maptex / mapgl，改内联离线烘焙的 data/mapframes.js。

正式发布（路线 A：Electron 桌面版 / Capacitor 移动版）直接加载 game/ 与独立资源文件，不依赖单文件内联。
"""
import base64
import io
import json
import os
import re
import zlib

try:
    from PIL import Image
except Exception:
    Image = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAY = os.path.join(ROOT, 'game')
OUT = os.path.join(ROOT, 'dist', '中生代01.html')

# 切片真正会走到的帧（228 → 66，34 帧，一直到大灭绝）
FRAMES = [228, 223, 218, 213, 208, 203, 198, 193, 188, 183, 178, 173, 168,
          163, 158, 153, 148, 143, 138, 133, 128, 123, 118, 113, 108, 103,
          98, 93, 88, 83, 78, 73, 68, 66]

# 极简同步纯 JS raw-deflate 解压器 + UTF-8 解码器（零外部依赖，兼容老 WebView 与 Node vm 冒烟桩）
INFLATE_RUNTIME = r"""(function(G){
function b64(s){var b=atob(s),n=b.length,a=new Uint8Array(n);for(var i=0;i<n;i++)a[i]=b.charCodeAt(i);return a;}
function inf(src){
var pos=0,bit=0,bits=0,slen=src.length;
function rd(n){while(bits<n){bit|=src[pos++]<<bits;bits+=8;}var v=bit&((1<<n)-1);bit>>>=n;bits-=n;return v;}
function mkT(lens,off,n){
var cnt=new Int32Array(16),nxt=new Int32Array(16),maxB=0,i,l;
for(i=0;i<n;i++){l=lens[off+i];if(l){cnt[l]++;if(l>maxB)maxB=l;}}
if(!maxB)return{t:new Int32Array(1),m:0,b:0};
var code=0;for(var b=1;b<=maxB;b++){code=(code+cnt[b-1])<<1;nxt[b]=code;}
var sz=1<<maxB,tbl=new Int32Array(sz);
for(i=0;i<n;i++){l=lens[off+i];if(!l)continue;var c=nxt[l]++,r=0;for(var k=0;k<l;k++){r=(r<<1)|(c&1);c>>>=1;}
var step=1<<l,val=(i<<4)|l;for(var j=r;j<sz;j+=step)tbl[j]=val;}
return{t:tbl,m:sz-1,b:maxB};}
function dec(h){while(bits<h.b&&pos<slen){bit|=src[pos++]<<bits;bits+=8;}var v=h.t[bit&h.m],l=v&15;bit>>>=l;bits-=l;return v>>>4;}
var CL=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],
LB=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],
LE=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],
DB=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],
DE=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13],
fl=new Uint8Array(288),fd=new Uint8Array(32),i;
for(i=0;i<144;i++)fl[i]=8;for(i=144;i<256;i++)fl[i]=9;for(i=256;i<280;i++)fl[i]=7;for(i=280;i<288;i++)fl[i]=8;
for(i=0;i<32;i++)fd[i]=5;
var FL=mkT(fl,0,288),FD=mkT(fd,0,32),cap=Math.max(1024,slen*4),out=new Uint8Array(cap),op=0;
function grow(need){if(op+need<=cap)return;while(op+need>cap)cap<<=1;var nw=new Uint8Array(cap);nw.set(out.subarray(0,op));out=nw;}
var fin=0;
while(!fin){
fin=rd(1);var typ=rd(2);
if(typ===0){bit=0;bits=0;var len=src[pos]|(src[pos+1]<<8);pos+=4;grow(len);out.set(src.subarray(pos,pos+len),op);pos+=len;op+=len;}
else{var lt=FL,dt=FD;
if(typ===2){var hl=rd(5)+257,hd=rd(5)+1,hc=rd(4)+4,cl=new Uint8Array(19);
for(i=0;i<hc;i++)cl[CL[i]]=rd(3);var ct=mkT(cl,0,19),ll=new Uint8Array(hl+hd);
for(i=0;i<hl+hd;){var s=dec(ct);if(s<16)ll[i++]=s;else if(s===16){var r=rd(2)+3,pv=ll[i-1];for(var k=0;k<r;k++)ll[i++]=pv;}
else if(s===17){i+=rd(3)+3;}else{i+=rd(7)+11;}}
lt=mkT(ll,0,hl);dt=mkT(ll,hl,hd);}
for(;;){var s=dec(lt);if(s<256){grow(1);out[op++]=s;}else if(s===256)break;
else{var li=s-257,ln=LB[li]+(LE[li]?rd(LE[li]):0),di=dec(dt),ds=DB[di]+(DE[di]?rd(DE[di]):0);
grow(ln);for(var k=0;k<ln;k++){out[op]=out[op-ds];op++;}}}}}
return out.subarray(0,op);}
function utf8(u){
if(typeof TextDecoder!=='undefined')return new TextDecoder('utf-8').decode(u);
var parts=[],ch=[],n=u.length,i=0;
while(i<n){var b=u[i++];
if(b<128)ch.push(b);
else if(b<224)ch.push(((b&31)<<6)|(u[i++]&63));
else if(b<240)ch.push(((b&15)<<12)|((u[i++]&63)<<6)|(u[i++]&63));
else{var cp=(((b&7)<<18)|((u[i++]&63)<<12)|((u[i++]&63)<<6)|(u[i++]&63))-65536;ch.push(55296+(cp>>10),56320+(cp&1023));}
if(ch.length>=16384){parts.push(String.fromCharCode.apply(null,ch));ch.length=0;}}
if(ch.length)parts.push(String.fromCharCode.apply(null,ch));return parts.join('');}
G.__b64=b64;G.__inf=inf;G.__runZ=function(s){(0,eval)(utf8(inf(b64(s))));};
})(window);"""


def read(p):
    return open(p, encoding='utf-8').read()


def deflate_b64(raw_bytes):
    co = zlib.compressobj(9, zlib.DEFLATED, -15)
    comp = co.compress(raw_bytes) + co.flush()
    return base64.b64encode(comp).decode('ascii')


def optimize_img(path):
    ext = os.path.splitext(path)[1].lower()
    raw = open(path, 'rb').read()
    orig_mime = 'image/png' if ext == '.png' else 'image/webp' if ext == '.webp' else 'image/jpeg'
    if ext == '.webp':
        return orig_mime, raw
    try:
        buf = io.BytesIO()
        if ext == '.png':
            im = Image.open(io.BytesIO(raw))
            im.save(buf, format='WEBP', lossless=True, quality=80, method=4)
        else:
            im = Image.open(io.BytesIO(raw)).convert('RGB')
            im.save(buf, format='WEBP', quality=78, method=6)
        wb = buf.getvalue()
        if len(wb) < len(raw):
            return 'image/webp', wb
    except Exception:
        pass
    return orig_mime, raw


def main():
    html = read(os.path.join(PLAY, 'index.html'))

    # 1) 文本数据脚本 → 合并 raw-deflate 压缩内联；已编码二进制脚本（music / mapframes）直接内联
    z_blobs = []
    pt_b64 = ''
    for name in ('world', 'tree', 'treeorn', 'treesau', 'vegg', 'events', 'ptdata', 'news', 'parts'):
        p = os.path.join(PLAY, 'data', name + '.js')
        assert os.path.exists(p), '缺少 data/%s.js' % name
        txt = read(p).strip()
        if name == 'ptdata':
            # 承载力表包：二进制 payload 不留在文本里（base64 文本再 deflate 会多背 ~15%），
            # 单独 raw-deflate + base64 挂到 __PTB，运行时用内联解压器还原（见 game.js ptPackBytes）。
            obj = json.loads(txt[txt.index('{'):txt.rindex('}') + 1])
            pt_b64 = deflate_b64(base64.b64decode(obj['bin']))
            obj['bin'] = ''
            txt = 'window.PT_PACK=' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + ';'
        z_blobs.append(txt)
    z_data_b64 = deflate_b64(('\n;\n'.join(z_blobs)).encode('utf-8'))

    raw_blobs = []
    for name in ('music', 'mapframes'):
        p = os.path.join(PLAY, 'data', name + '.js')
        if not os.path.exists(p):
            assert name == 'music', '缺少 data/%s.js' % name
            print('  跳过 data/music.js（尚未生成，音乐功能会静默禁用）')
            continue
        raw_blobs.append(read(p).strip())

    # 2) 地图分片 → raw-deflate + base64（单帧 ~18 KB，运行时按需 <1ms 解压）
    mp = {}
    for fi in range(len(FRAMES)):
        fn = 'f%02d.bin' % fi
        b = open(os.path.join(PLAY, 'map', fn), 'rb').read()
        mp[fn] = deflate_b64(b)
    maps_js = 'window.__MAPS=' + json.dumps(mp, separators=(',', ':')) + ';'

    # 2.5) 事件卡插图与节点剪影 → data URI（PNG 转无损 WebP，JPG 转 Q78 WebP，取较小者）
    imgs = {}
    imgdir = os.path.join(PLAY, 'data', 'img')
    if os.path.isdir(imgdir):
        for fn in sorted(os.listdir(imgdir)):
            ext = os.path.splitext(fn)[1].lower()
            if ext not in ('.jpg', '.jpeg', '.png', '.webp'):
                continue
            mime, b = optimize_img(os.path.join(imgdir, fn))
            imgs[os.path.splitext(fn)[0]] = 'data:%s;base64,%s' % (mime, base64.b64encode(b).decode('ascii'))
    maps_js += 'window.__IMG=' + json.dumps(imgs, separators=(',', ':')) + ';'
    if pt_b64:
        maps_js += 'window.__PTB=' + json.dumps(pt_b64) + ';'
    print('  插图 %d 张（%.0f KB）' % (len(imgs), sum(len(v) for v in imgs.values()) / 1024))
    print('  压缩数据表：%.0f KB，压缩地图分片：%.0f KB' % (len(z_data_b64) / 1024, len(json.dumps(mp)) / 1024))

    game = read(os.path.join(PLAY, 'game.js'))
    # 3) asset() 先查内联压缩分片表并同步解压
    anchor = 'async function asset(name) {'
    assert game.count(anchor) == 1, 'asset() 注入点不唯一，单文件会打坏'
    game = game.replace(anchor, (
        "const __B64 = window.__MAPS || {};\n"
        "async function asset(name) {\n"
        "  if (__B64[name]) {\n"
        "    const raw = window.__b64(__B64[name]);\n"
        "    if (typeof DecompressionStream !== 'undefined' && typeof Blob !== 'undefined') {\n"
        "      try {\n"
        "        const st = new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate-raw'));\n"
        "        return new Uint8Array(await new Response(st).arrayBuffer());\n"
        "      } catch (e) {}\n"
        "    }\n"
        "    return window.__inf(raw);\n"
        "  }"
    ), 1)
    assert '__B64[name]' in game, '单文件注入失败'
    z_game_b64 = deflate_b64(game.encode('utf-8'))
    print('  压缩主脚本 game.js：%.0f KB' % (len(z_game_b64) / 1024))

    # 4) 换掉 <script src>；同时去掉 [data-ic] 上仅网页版用的相对路径 src（单文件版由 boot() 从 __IMG 填充，避免 file:// 报 404）
    html = re.sub(r'(data-ic="[^"]+")\s+src="data/img/[^"]+"', r'\1', html)
    html = re.sub(r'<script src="data/[a-z]+\.js"></script>\s*', '', html)
    assert '<script src="game.js"></script>' in html, 'index.html 里找不到 game.js 标签'
    bundle = (
        '<script>' + INFLATE_RUNTIME + '\n'
        + 'window.__runZ("' + z_data_b64 + '");</script>\n'
        + '<script>' + '\n'.join(raw_blobs) + '</script>\n'
        + '<script>' + maps_js + '</script>\n'
        + '<script>window.__runZ("' + z_game_b64 + '");</script>'
    )
    html = html.replace('<script src="game.js"></script>', bundle, 1)

    # 仅在打包产物中移除 <style> 内注释以节省 ~55 KB（源文件注释保留不动）
    html = re.sub(
        r'(<style[^>]*>)([\s\S]*?)(</style>)',
        lambda m: m.group(1) + re.sub(r'/\*[\s\S]*?\*/', '', m.group(2)) + m.group(3),
        html,
    )

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(html)
    print('%s  %.2f MB (%d KB)' % (OUT, os.path.getsize(OUT) / 1e6, os.path.getsize(OUT) // 1024))


if __name__ == '__main__':
    main()
