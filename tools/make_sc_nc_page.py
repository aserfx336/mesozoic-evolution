# -*- coding: utf-8 -*-
"""画华南—华北相对位置对照：六套模型 + 我们的地图。

一张折线图 + 一张混血偏移条形图。数据全部来自 `data/sc_nc_check.json`，
由 `tools/check_sc_nc.py` 生成——这里只画，不算。
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'sc_nc_check.json')

W, H = 620, 300           # 折线图面板
BW, BH = 320, 300         # 条形图面板
PAD = 18

# 冷色 = 古地磁参考系，暖色 = 地幔参考系；我们的地图用近黑，压在最上面。
COL = {
    'PALEOMAP': '#1b5e9e',
    'Matth16-pmag': '#41b6c4',
    'Merdith21': '#2e9e6b',
    'Matthews16': '#c0392b',
    'Muller19': '#e08214',
    'Seton12': '#8c6bb1',
}
NAME = {
    'PALEOMAP': 'PALEOMAP',
    'Matth16-pmag': 'Matthews16 (pmag)',
    'Merdith21': 'Merdith21',
    'Matthews16': 'Matthews16 (mantle)',
    'Muller19': 'Müller19',
    'Seton12': 'Seton12',
}


def main():
    D = json.load(open(DATA, encoding='utf-8'))
    T = D['times']

    def xy(t):
        # x 轴：228 在左、66 在右
        return (t - T[0]) / (T[-1] - T[0])

    # ── 折线图 ──
    X0, X1 = 52, W - 12
    Y0, Y1 = 18, H - 34
    ymin, ymax = 900, 2700

    def PX(t):
        return X0 + (X1 - X0) * xy(t)

    def PY(v):
        return Y1 - (Y1 - Y0) * (v - ymin) / (ymax - ymin)

    o = ['<svg viewBox="0 0 %d %d" width="100%%" role="img">' % (W, H)]
    o.append('<rect width="%d" height="%d" fill="#fdfcf8"/>' % (W, H))

    # 网格与刻度
    for v in range(1000, 2701, 500):
        y = PY(v)
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e6e1d4" '
                 'stroke-width="1"/>' % (X0, y, X1, y))
        o.append('<text x="%d" y="%.1f" font-size="10" fill="#8a8577" '
                 'text-anchor="end">%d</text>' % (X0 - 6, y + 3.5, v))
    for t in (228, 195, 150, 100, 66):
        x = PX(t)
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#efeade" '
                 'stroke-width="1"/>' % (x, Y0, x, Y1))
        o.append('<text x="%.1f" y="%d" font-size="10" fill="#8a8577" '
                 'text-anchor="middle">%d</text>' % (x, Y1 + 15, t))
    o.append('<text x="%d" y="%d" font-size="10" fill="#8a8577" '
             'text-anchor="middle">Ma</text>' % ((X0 + X1) // 2, Y1 + 29))

    # 缝合带闭合线
    xl = PX(D['lock_from'])
    o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#b9ac8c" '
             'stroke-width="1.2" stroke-dasharray="4 3"/>' % (xl, Y0, xl, Y1))
    o.append('<text x="%.1f" y="%d" font-size="9.5" fill="#8a7a55">'
             '勉略缝合带闭合</text>' % (xl + 4, Y0 + 12))

    # 六套模型
    for nm in ['Matthews16', 'Muller19', 'Seton12', 'Matth16-pmag',
               'Merdith21', 'PALEOMAP']:
        m = D['models'].get(nm)
        if not m:
            continue
        pts = [(PX(int(t)), PY(v['d'])) for t, v in sorted(
            m['vals'].items(), key=lambda kv: -int(kv[0]))]
        d = 'M ' + ' L '.join('%.1f %.1f' % p for p in pts)
        w = 2.2 if nm == 'PALEOMAP' else 1.4
        op = 1 if nm == 'PALEOMAP' else .75
        o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" '
                 'stroke-opacity="%.2f" stroke-linejoin="round"/>'
                 % (d, COL[nm], w, op))

    # PALEOMAP 自身块表（经+纬都取自 PALEOMAP）
    pts = [(PX(r['ma']), PY(r['paleomap'])) for r in D['ours']]
    o.append('<path d="M %s" fill="none" stroke="#1b5e9e" stroke-width="1.6" '
             'stroke-dasharray="5 3"/>'
             % ' L '.join('%.1f %.1f' % p for p in pts))

    # 我们的地图
    pts = [(PX(r['ma']), PY(r['ours'])) for r in D['ours']]
    o.append('<path d="M %s" fill="none" stroke="#2e2a24" stroke-width="2.6" '
             'stroke-linejoin="round"/>'
             % ' L '.join('%.1f %.1f' % p for p in pts))
    for x, y in pts:
        o.append('<circle cx="%.1f" cy="%.1f" r="2.4" fill="#2e2a24"/>' % (x, y))

    o.append('</svg>')

    # ── 条形图：混血偏移 ──
    hyb = D['hybrid']
    RIG6 = {'ordos', 'yanliao', 'jiao', 'sich', 'xia', 'you'}
    groups = [('ANCHOR', '同源\n(ANCHOR 纬)', '#2e9e6b'),
              ('手调', '其余九块\n(手调纬)', '#c0392b')]
    b = ['<svg viewBox="0 0 %d %d" width="100%%" role="img">' % (BW, BH)]
    b.append('<rect width="%d" height="%d" fill="#fdfcf8"/>' % (BW, BH))
    bx0, bx1 = 62, BW - 20
    by0, by1 = 34, BH - 46
    bmax = 900.0

    def BX(v):
        return bx0 + (bx1 - bx0) * min(1.0, v / bmax)

    for v in (0, 300, 600, 900):
        x = BX(v)
        b.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#e6e1d4"/>'
                 % (x, by0, x, by1))
        b.append('<text x="%.1f" y="%d" font-size="10" fill="#8a8577" '
                 'text-anchor="middle">%d</text>' % (x, by1 + 15, v))

    for i, (key, label, col) in enumerate(groups):
        v = [d for h in hyb
             if h['src'] == key and (key != '手调' or h['id'] not in RIG6)
             for d in h['d'][3:] if d]
        v.sort()
        med = v[len(v) // 2] if v else 0
        y = by0 + 40 + i * 96
        b.append('<rect x="%d" y="%.1f" width="%.1f" height="34" rx="2" '
                 'fill="%s" fill-opacity=".85"/>'
                 % (bx0, y, BX(med) - bx0, col))
        b.append('<text x="%d" y="%.1f" font-size="11" fill="#2e2a24" '
                 'text-anchor="end">%s</text>'
                 % (bx0 - 8, y + 15, label.split('\n')[0]))
        b.append('<text x="%d" y="%.1f" font-size="9.5" fill="#8a8577" '
                 'text-anchor="end">%s</text>'
                 % (bx0 - 8, y + 28, label.split('\n')[1]))
        b.append('<text x="%.1f" y="%.1f" font-size="12" font-weight="600" '
                 'fill="%s">%.0f km</text>' % (BX(med) + 8, y + 22, col, med))
        b.append('<text x="%d" y="%.1f" font-size="9.5" fill="#8a8577">'
                 '中位 · %d 个（183 Ma 后）</text>' % (bx0, y + 48, len(v)))

    b.append('<text x="%d" y="%d" font-size="10" fill="#8a8577" '
             'text-anchor="middle">偏移 km</text>'
             % ((bx0 + bx1) // 2, by1 + 29))
    b.append('</svg>')

    # ── 图例与文字 ──
    lg = ['<div class="lg">']
    for nm in ['PALEOMAP', 'Matth16-pmag', 'Merdith21', 'Matthews16',
               'Muller19', 'Seton12']:
        lg.append('<span><i style="background:%s"></i>%s</span>'
                  % (COL[nm], NAME[nm]))
    lg.append('<span><i style="background:#1b5e9e" class="dash"></i>'
              'PALEOMAP 块表（经纬同源）</span>')
    lg.append('<span><i style="background:#2e2a24"></i>我们的地图</span>')
    lg.append('</div>')

    html = '''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>华南—华北相对位置</title><style>
body{margin:0;background:#f2eee4;font-family:system-ui,-apple-system,"PingFang SC",sans-serif;
 padding:16px;color:#2e2a24}
.w{background:#faf8f3;border-radius:12px;padding:18px 20px;max-width:1000px;margin:0 auto;
 box-sizing:border-box}
h1{font-size:19px;font-weight:500;margin:0 0 8px}
h2{font-size:13px;font-weight:500;margin:18px 0 6px;color:#4a463d}
.sub{font-size:12.5px;line-height:1.75;color:#6b6455;margin:0 0 10px}
b{font-weight:600;color:#3c372e}
.lg{display:flex;gap:14px;flex-wrap:wrap;font-size:11.5px;color:#5a5447;margin:4px 0 10px}
.lg i{display:inline-block;width:12px;height:3px;border-radius:2px;margin-right:5px;
 vertical-align:3px}
.lg i.dash{height:0;border-top:2px dashed #1b5e9e;background:none!important;width:14px}
.row{display:flex;gap:20px;flex-wrap:wrap;align-items:flex-start}
.row>div{flex:1 1 320px;min-width:300px}
table{border-collapse:collapse;font-size:12px;margin:6px 0 0;width:100%}
th,td{padding:5px 8px;border-bottom:1px solid #e6e1d4;text-align:left}
th{font-weight:500;color:#8a8577;font-size:11px}
td.n{text-align:right;font-variant-numeric:tabular-nums}
.bad{color:#c0392b}.ok{color:#2e9e6b}
code{font-family:ui-monospace,Menlo,monospace;font-size:11.5px;background:#efece2;
 padding:1px 4px;border-radius:3px}
</style></head><body><div class="w">
<h1>华南离华北有多远：六套模型一致，我们也按住了</h1>
<p class="sub">秦岭—大别缝合带在<b>晚三叠世</b>闭合之后，华南与华北之间再没有洋盆。
所以此后<b>同一个模型内</b>，两块的相对距离必须是一条平线。六套官方模型全部满足——
自 195 Ma 起相对位移<b>严格为 0</b>。我们的块表原来在 195 Ma 之后还滑 385 km，
v2.142 换成刚体表之后是 <b>1 km</b>。</p>
''' + ''.join(lg) + '''
<div class="row"><div>''' + ''.join(o) + '''</div><div>''' + ''.join(b) + '''</div></div>

<h2>三张表读出来的事</h2>
<table>
<tr><th>检验</th><th>结果</th><th>说明</th></tr>
<tr><td>拼合后相对位移（六套模型）</td><td class="ok">全部 0 km</td>
<td>195–66 Ma，两块刚性连接，无一例外</td></tr>
<tr><td>拼合前收敛量</td><td>0–1 755 km</td>
<td>PALEOMAP 777、Müller/Merdith 1 755、Matthews/Seton 0（它们认为 228 Ma 已拼合）</td></tr>
<tr><td>PALEOMAP 在 228 Ma 的中心距</td><td>1 961 km</td>
<td>模型之间 1 203–2 559 km，PALEOMAP 在中间，<b>不是异类</b></td></tr>
<tr><td>我们地图的拼合后极差，改之前</td><td class="bad">385 km</td>
<td>而且 228→183 方向反了：该收敛，却在拉开</td></tr>
<tr><td>我们地图的拼合后极差，改之后</td><td class="ok">1 km</td>
<td>比 PALEOMAP 自己的块表（73 km）还稳</td></tr>
<tr><td>拼合前收敛（改后）</td><td class="ok">613 km</td>
<td>PALEOMAP 是 777；213 Myr 走 613 km ≈ 2.9 cm/yr，勉略洋末期的量级</td></tr>
<tr><td>与 PALEOMAP 块表的距离差</td><td>33–65 km</td>
<td>183 Ma 之后。这点差是<b>故意的</b>：我们保古地磁纬度，PALEOMAP 自己偏北 7–18°</td></tr>
</table>

<h2>结论</h2>
<p class="sub">
<b>1. PALEOMAP 在东亚不算画错。</b>把相对位置单独拎出来看，它和另外五套差不了多少：
拼合前收敛 777 km（约 2.4 cm/yr，正是勉略洋最后闭合的速率），拼合后一模一样地锁死。
那个 60° 经度差是<b>整块平移</b>——真极漂移校没校正、参考系怎么定——不是把华南从华北身上撕下来。<br>
<b>2. 真正的错在我们自己的块表。</b>东亚九个增生地体的<b>经度取自 PALEOMAP、纬度取自手调轨迹</b>。
经度是为「PALEOMAP 的纬度」算的，纬度却换了一个，拼出来的点两套模型都不认——
228 Ma 时离 PALEOMAP 自己的同名块 2 000–2 400 km，中位 708 km。<br>
<b>3. 后果是可测的。</b>两块的中心距在拼合后又动了 600 km，方向还是「越走越近」，
而缝合带早就闭合了。这就是地图上东亚一带看着别扭的根，也解释了 v2.130 记的
「228 Ma 有 20/50 个块中心落在海里」——它们落的是别人家的海。
</p>

<h2>怎么改的（v2.142）</h2>
<p class="sub">
东亚只有六块是「经度取 PALEOMAP、纬度取手调」的混血：华北 ordos/yanliao/jiao、
华南 sich/xia/you。改法不是重调坐标，而是<b>一次旋转</b>：<br>
① 用六块的<b>现代</b>代表点定义刚体（刚体的定义就是「现代几何的旋转像」）；<br>
② 华南再乘 PALEOMAP 给的相对旋转 Q(195)⁻¹·Q(t)——195 Ma 之后它正好是恒等；<br>
③ 求一个 Wahba 旋转，把这具刚体摆到原来那张表的位置上（等权最小二乘）。<br>
于是地体内、地体间的距离<b>恒等于现代值</b>，整体还落在调好的地方。
拟合残差（把三角形状压成刚体时丢掉的那部分）RMS 2.0–3.7°，正是原来被扭曲的量。
</p>

<h2>剩下的账</h2>
<p class="sub">
<b>1. PALEOMAP 在东亚不算画错。</b>相对位置与另外五套一致；那个 60° 经度差是
<b>整块平移</b>（参考系 / 真极漂移），不是把华南从华北身上撕下来。<br>
<b>2. 岸线与古地磁打架，这一轮没解决。</b>PALEOMAP 把东亚岸线画在它自己算的纬度
（228 Ma 约 45°N），古地磁说 20–30°N。块一南移，岸线就留在海里。要让岸线跟着块走，
得重投影 PALEOMAP 的东亚海岸线与 PaleoDEM——那是下一轮。眼下用「吸附到最近的大环，
再不行退回 PALEOMAP 纬度」兜住，六块已无浮在海上的点。<br>
<b>3. 真极移没实现。</b>Hou et al. 2024 的 12° 往返是整个固体地球相对自转轴的转动，
必须所有陆块一起转；只转华北会造出 12° 的假相对运动。
</p>
<p class="sub" style="color:#8a8577">数据：<code>data/sc_nc_check.json</code>；
脚本 <code>tools/check_sc_nc.py</code>。模型来自 <code>repo.gplates.org</code> 六套官方发布。
缝合带时限：Meng &amp; Zhang 1999, <i>Geology</i> 27:123（勉略缝合带，晚三叠世最终拼合）。</p>
</div></body></html>'''

    out = os.path.join(ROOT, 'docs', 'sc-nc.html')
    open(out, 'w', encoding='utf-8').write(html)
    print('→ %s（%.0f KB）' % (out, len(html.encode()) / 1024.0))


if __name__ == '__main__':
    main()
