# -*- coding: utf-8 -*-
"""把 world_model 的输出画成一张可读的图页：docs/world-v105.html。

三张图，各自回答一个问题：
    一  气候带随时间怎么移动（纬度 × 时间的立地矩阵 + 地体轨迹）
    二  连通图怎么碎（每个地体所在簇的大小）
    三  世界变肥还是变瘦（陆地面积 vs 每 km² 承载密度）

配色是固定的一张表，和 DESIGN-v2.105 文档里的表一致。
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world_model as W

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COL = {'热带常湿林': '#2d6a4f', '热带旱季林': '#52a06b', '暖温带混交林': '#8fbf6a',
       '副热带灌丛': '#c9b458', '凉温带针叶林': '#6e9b93', '极地针叶林': '#a8bfc4',
       '半干旱疏林': '#d9b26a', '干旱荒漠': '#e8d5a3'}
ORDER = ['热带常湿林', '热带旱季林', '暖温带混交林', '副热带灌丛',
         '凉温带针叶林', '极地针叶林', '半干旱疏林', '干旱荒漠']

NL = 17
LATS = [80 - 10 * r for r in range(NL)]
NS = len(W.SLICES)


def grid():
    g = []
    for s in W.SLICES:
        col = []
        for la in LATS:
            T, w = W.temp_at(la, s), W.wetness(la, s, 0.5)
            col.append([W.biome_of(T, w), round(T, 1), round(w, 3)])
        g.append(col)
    return g


def clusters(si):
    """每个地体 → (所在簇大小, 簇序号)。

    簇序号按簇内最小地体下标排，所以同一张图里序号相同的点一定是同一块陆。
    只记大小是不够的：183–135 Ma 是 5+5 两块（劳亚／冈瓦纳），
    十行大小全一样，看不出「两块」这件事。
    """
    groups = []
    for t in W.TERRANES:
        if any(t[0] in g for g in groups):
            continue
        groups.append(W.reachable(t[0], si, 0.0))
    groups.sort(key=lambda g: min(W.TI[x] for x in g))
    out = []
    for t in W.TERRANES:
        for k, g in enumerate(groups):
            if t[0] in g:
                out.append((len(g), k))
                break
    return out


def capacity():
    out = []
    for s in W.SLICES:
        cs = W.cells(W.SLICES.index(s))
        land = sum(c['area'] for c in cs)
        n = sum(W.holding(c['biome'], c['area'], 5000.0, '植食', s.ma) for c in cs)
        out.append({'ma': s.ma, 'land': round(land / 1e6, 1),
                    'per': round(land / n, 3), 'dens': round(n / land, 3)})
    return out


def fig1(G):
    X0, X1, Y0, Y1 = 64, 832, 96, 560
    cw, rh = (X1 - X0) / NS, (Y1 - Y0) / float(NL)
    o = ['<svg viewBox="0 0 860 600" role="img">',
         '<title>纬向立地随时间的变化</title>',
         '<rect width="860" height="600" fill="#faf8f3"/>']
    for ci, s in enumerate(W.SLICES):
        o.append('<text x="%.0f" y="84" font-size="12" fill="#6b6453" text-anchor="middle">%d</text>'
                 % (X0 + cw * (ci + .5), s.ma))
    for ci in range(NS):
        col = [g[0] for g in G[ci]]
        r = 0
        while r < NL:
            b = col[r]
            r2 = r
            while r2 + 1 < NL and col[r2 + 1] == b:
                r2 += 1
            tip = '%d Ma · %.0f° · %s · 年均 %.1f °C · 湿润 %.2f' % (
                W.SLICES[ci].ma, LATS[r], b, G[ci][r][1], G[ci][r][2])
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s">'
                     '<title>%s</title></rect>'
                     % (X0 + cw * ci, Y0 + rh * r, cw + .6, rh * (r2 - r + 1) + .6,
                        COL[b], tip))
            r = r2 + 1
    for lab, lat in (('80°N', 80), ('40°N', 40), ('0°', 0), ('40°S', -40), ('80°S', -80)):
        y = Y0 + rh * ((85.0 - lat) / 10.0)
        o.append('<text x="56" y="%.0f" font-size="12" fill="#8a8172" text-anchor="end">%s</text>'
                 % (y + 4, lab))
        if lat == 0:
            o.append('<line x1="64" y1="%.0f" x2="840" y2="%.0f" stroke="#2e2a24" '
                     'stroke-width="1" stroke-dasharray="4 4" opacity=".4"/>' % (y, y))
    for tid, name, c in [('laur_w', '北美', '#22456e'), ('gond_c', '非洲', '#8a4536'),
                         ('indi', '印度', '#6b4f8a'), ('sibe', '西伯利亚', '#31552c')]:
        la = W.TERRANES[W.TI[tid]][4]
        pts = ' '.join('%.0f,%.0f' % (X0 + cw * (i + .5), Y0 + rh * ((85.0 - v) / 10.0) + rh / 2)
                       for i, v in enumerate(la))
        # 不描白边。这条线穿过五种底色，白描边在浅绿上会被读成「另一条白线」，
        # 试过 4/1.8 和 3/2 两种宽度都一样——问题不是宽度，是白边本身太显眼。
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.2"/>' % (pts, c))
        ly = Y0 + rh * ((85.0 - la[-1]) / 10.0) + rh / 2
        o.append('<circle cx="%.0f" cy="%.0f" r="2.6" fill="%s"/>' % (X0 + cw * (NS - .5), ly, c))
        o.append('<text x="%.0f" y="%.0f" font-size="12.5" font-weight="500" fill="%s">%s</text>'
                 % (X0 + cw * (NS - .5) + 8, ly + 4, c, name))
    o.append('</svg>')
    return ''.join(o)


def fig2(CL):
    CX0, CX1, CY0, CY1 = 186, 826, 100, 486
    step = (CX1 - CX0) / float(NS - 1)
    gap = (CY1 - CY0) / float(len(W.TERRANES) - 1)
    o = ['<svg viewBox="0 0 860 580" role="img">',
         '<title>连通簇随时间收缩</title>',
         '<rect width="860" height="580" fill="#faf8f3"/>']
    for i in range(NS):
        o.append('<text x="%.0f" y="88" font-size="12" fill="#6b6453" text-anchor="middle">%d</text>'
                 % (CX0 + step * i, W.SLICES[i].ma))
    for ri, t in enumerate(W.TERRANES):
        y = CY0 + gap * ri
        o.append('<line x1="176" y1="%.1f" x2="840" y2="%.1f" stroke="#e8e1d2" stroke-width="1"/>' % (y, y))
        o.append('<text x="168" y="%.1f" font-size="12" fill="#6b6453" text-anchor="end">%s</text>'
                 % (y + 4, t[1]))
    # 簇按序号上色：同一序号 = 同一块陆。两块并存的切片一眼能看出来。
    PAL = ['#2f5f42', '#9c6b3f', '#4a6b8a', '#7a5f8f', '#8f8a3a']
    for i in range(NS):
        for ri, t in enumerate(W.TERRANES):
            v, k = CL[i][ri]
            r = 4.0 + (v - 1) * 1.60
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f">'
                     '<title>%s · %d Ma · 所在连通簇 %d 个地区（第 %d 块）</title></circle>'
                     % (CX0 + step * i, CY0 + gap * ri, r, PAL[k % len(PAL)],
                        min(.95, .42 + .06 * v), t[1], W.SLICES[i].ma, v, k + 1))
    # 每列脚下写「几块陆」。块数比构成串好读，而且一路单调往上走：
    # 1 1 1 2 2 2 2 4 5 6 6
    for i in range(NS):
        nb = len(set(k for v, k in CL[i]))
        o.append('<text x="%.0f" y="%.0f" font-size="12" fill="#6b6453" text-anchor="middle">%d</text>'
                 % (CX0 + step * i, CY1 + 38, nb))
    o.append('<text x="168" y="%.0f" font-size="11.5" fill="#a89e8c" text-anchor="end">分成几块</text>'
             % (CY1 + 38))
    o.append('</svg>')
    return ''.join(o)


def fig3(CP):
    PX0, PX1, PY0, PY1 = 76, 790, 116, 440
    dm = [c['dens'] for c in CP]
    ld = [c['land'] for c in CP]
    lo, hi = 0.60, 1.60
    lo2, hi2 = 90.0, 140.0

    def yy(v):
        return PY1 - (v - lo) / (hi - lo) * (PY1 - PY0)

    def y2(v):
        return PY1 - (v - lo2) / (hi2 - lo2) * (PY1 - PY0)

    o = ['<svg viewBox="0 0 860 520" role="img">',
         '<title>陆地面积与承载密度</title>',
         '<rect width="860" height="520" fill="#faf8f3"/>']
    bw = (PX1 - PX0) / NS * 0.44
    for i, l in enumerate(ld):
        x = PX0 + (PX1 - PX0) / NS * (i + .5)
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e2d9c5">'
                 '<title>%d Ma · 陆地 %.0f M km²</title></rect>'
                 % (x - bw / 2, y2(l), bw, PY1 - y2(l), W.SLICES[i].ma, l))
    pts = ' '.join('%.1f,%.1f' % (PX0 + (PX1 - PX0) / NS * (i + .5), yy(v))
                   for i, v in enumerate(dm))
    o.append('<polyline points="%s" fill="none" stroke="#3f6b4a" stroke-width="2.6"/>' % pts)
    for i, v in enumerate(dm):
        x = PX0 + (PX1 - PX0) / NS * (i + .5)
        o.append('<circle cx="%.1f" cy="%.1f" r="4" fill="#3f6b4a">'
                 '<title>%d Ma · 每 km² 养 %.2f 只（5 t 当量）</title></circle>'
                 % (x, yy(v), W.SLICES[i].ma, v))
    for g in (0.6, 0.8, 1.0, 1.2, 1.4, 1.6):
        o.append('<line x1="%d" y1="%.0f" x2="%d" y2="%.0f" stroke="#e8e1d2" stroke-width="1"/>'
                 % (PX0, yy(g), PX1, yy(g)))
        o.append('<text x="%d" y="%.0f" font-size="12" fill="#8a8172" text-anchor="end">%.1f</text>'
                 % (PX0 - 10, yy(g) + 4, g))
    for g in (90, 100, 110, 120, 130, 140):
        o.append('<text x="%d" y="%.0f" font-size="12" fill="#b0a692" text-anchor="start">%d</text>'
                 % (PX1 + 12, y2(g) + 4, g))
    for i in range(NS):
        o.append('<text x="%.0f" y="%d" font-size="12" fill="#6b6453" text-anchor="middle">%d</text>'
                 % (PX0 + (PX1 - PX0) / NS * (i + .5), PY1 + 26, W.SLICES[i].ma))
    o.append('<text x="%d" y="%d" font-size="12.5" font-weight="500" fill="#3f6b4a">'
             '每 km² 能养的 5 吨当量</text>' % (PX0, PY0 - 30))
    o.append('<text x="%d" y="%d" font-size="12.5" font-weight="500" fill="#b0a692" '
             'text-anchor="end">陆地面积 M km²</text>' % (PX1, PY0 - 30))
    o.append('</svg>')
    return ''.join(o)


CSS = """*{box-sizing:border-box}body{margin:0;background:#faf8f3;color:#2e2a24;
font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans SC","PingFang SC",sans-serif;
-webkit-font-smoothing:antialiased}
.wrap{max-width:900px;margin:0 auto;padding:64px 32px 96px}
h1{font-size:27px;font-weight:500;margin:0 0 12px;letter-spacing:-.01em}
.sub{font-size:15px;line-height:1.78;color:#6b6453;margin:0;max-width:670px}
.meta{font-size:13px;color:#a89e8c;margin-top:24px;padding-top:18px;border-top:1px solid #e8e1d2}
section{margin-top:68px}
h2{font-size:17px;font-weight:500;margin:0 0 8px;padding-left:12px;border-left:3px solid #3f6b4a}
.cap{font-size:13.5px;line-height:1.72;color:#6b6453;margin:0 0 18px;padding-left:15px;max-width:720px}
svg{width:100%;height:auto;display:block}
table{width:100%;border-collapse:collapse;font-size:13px;margin-top:10px}
th{text-align:right;font-weight:500;color:#8a8172;padding:9px 8px;border-bottom:1.5px solid #d8cfbc;white-space:nowrap}
th:first-child,td:first-child{text-align:left}
td{padding:8px;border-bottom:1px solid #eee7d8;text-align:right;white-space:nowrap}
td.n{text-align:left;color:#8a8172;white-space:normal;font-size:12.5px}
tbody tr:hover{background:#f3efe4}
.legend{display:flex;flex-wrap:wrap;gap:15px;font-size:12.5px;color:#6b6453;margin:16px 0 0;padding-left:15px}
.legend span{display:flex;align-items:center;gap:6px}
.sw{width:12px;height:12px;display:inline-block;border-radius:2px}
.note{font-size:13px;line-height:1.75;color:#6b6453;margin:18px 0 0;padding:15px 18px;
background:#f3efe4;border-radius:8px;border-left:3px solid #d8cfbc}"""


def main():
    G, CL, CP = grid(), [clusters(i) for i in range(NS)], capacity()
    tr = ''
    for i, s in enumerate(W.SLICES):
        tr += ('<tr><td>%d</td><td>%s</td><td>%.1f</td><td>%.1f</td><td>%.2f</td>'
               '<td>%+d</td><td>%.0f%%</td><td>%.2f</td><td class="n">%s</td></tr>'
               % (s.ma, s.name, s.Teq, s.Tpole, s.mon, s.sl, W.exposed(s.sl) * 100,
                  CP[i]['per'], s.note))
    leg = ''.join('<span><i class="sw" style="background:%s"></i>%s</span>' % (COL[b], b)
                  for b in ORDER)
    html = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>中生代世界分区 · v2.105</title><style>%s</style></head><body><div class="wrap">
<h1>把世界切成能算账的块</h1>
<p class="sub">228–66 Ma，11 个时间切片 × 11 个地体 × 3 条纬带。这一层不回答「恐龙长什么样」，
只回答三件事：某段时间、某个地方一年长出多少可吃的东西，以及从这里出发能走到哪里。</p>
<div class="meta">v2.105 · 接在 v2.104 的生态容量之上 · 模型与自检见 tools/world_model.py</div>

<section><h2>一、气候带从纬度上划过</h2>
<p class="cap">纵轴古纬度，横轴时间。色块是立地类型，四条线是四个地体的古纬度轨迹——
地在动，气候带不动，所以同一块地会穿过不同的带。</p>
%s
<div class="legend">%s</div>
<div class="note">赤道带（0–20°）在 228 Ma 是半干旱疏林，中纬（40–60°）是暖温带混交林，
NPP 差 4.3 倍。这不是错误：ITCZ 被季节性地甩到中纬，赤道常年落在信风辐散区。
Rees et al. (2000) 从侏罗纪植物化石看到的正是这个格局——低纬植被稀疏且旱生，
生产力峰值在中纬。等超级大陆散开、季风解体，赤道才在 168 Ma 之后重新变湿。</div></section>

<section><h2>二、一张图怎么碎成六块</h2>
<p class="cap">点是地区。颜色是「第几块陆」，圆的大小是那块陆上有几个地区（只走陆桥，不会跨水）。
228 Ma 全图一个颜色；183 Ma 起分成 5+5 两块——劳亚五个、冈瓦纳五个；
120 Ma 分成三块（欧洲单独一块），66 Ma 碎成六块，最大的那块也只剩四个地区。最后一行是每列分成几块陆：1 1 1 2 2 2 2 3 5 6 6。</p>
%s
<div class="note">183–168 Ma 那一段值得单看：十行的大小全是 5，光看大小像是「没变」，
其实是 Pangaea 刚好裂成两半，两边都数到五。这就是颜色要分开画的原因。
非洲的弧线是整个设定里最好的剧本：从超级大陆的正中心（十个地区全通），
到 100 Ma 只剩自己。现实里正是如此——白垩纪非洲的恐龙和哺乳类都高度特有。
而会飞的物种不在这个图里，它们那一行从头到尾都是十。</div></section>

<section><h2>三、世界变肥了，也变小了</h2>
<p class="cap">柱子是陆地面积（海平面越高，陆架淹得越多），绿线是每平方公里能养的 5 吨当量。
两者在 Cenomanian 分道：陆地被淹到最低的 97 M km²，承载密度却还在往上走。
真正的峰值晚一步——85 Ma 的 1.39，那时陆地已经涨回 102 M km²。</p>
%s
<div class="note">从 228 到 85 Ma，承载密度涨了 66%%（0.84 → 1.39 只/km²）。三条反馈同时起作用：
海侵淹掉最干的低纬陆地、大陆解体让海岸线逼近内陆、被子植物带来草本层与更快周转（+10%%）。
所以「大陆分裂＝世界破碎＝变难」是错的直觉——裂开之后世界更养得起东西，代价只是路断了。</div></section>

<section><h2>四、十一个切片</h2>
<p class="cap">极地那两栏是骨架：135 Ma 的 3 °C 是 Valanginian 冰期痕迹（glendonite 与冰筏碎屑），
100 Ma 的 14 °C 取自 Tarduno et al. (1998) 的 92–86 Ma 实测下限、往 Cenomanian 外推一格——
极地年均 14 °C，意味着南极能长针叶林，没有冰盖。</p>
<table><thead><tr><th>Ma</th><th>期</th><th>赤道 °C</th><th>极地 °C</th><th>季风</th>
<th>海平面</th><th>陆地暴露</th><th>km²/只</th><th>事件</th></tr></thead>
<tbody>%s</tbody></table></section>
</div></body></html>""" % (CSS, fig1(G), leg, fig2(CL), fig3(CP), tr)

    dst = os.path.join(ROOT, 'docs', 'world-v105.html')
    with open(dst, 'w', encoding='utf-8') as f:
        f.write(html)
    print('已写入 docs/world-v105.html（%d 字节）' % len(html))
    print('承载密度 %.2f → %.2f（%+.0f%%）'
          % (CP[0]['dens'], CP[9]['dens'],
             (CP[9]['dens'] / CP[0]['dens'] - 1) * 100))
    return CP


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
