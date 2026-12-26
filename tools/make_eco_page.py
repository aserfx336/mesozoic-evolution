# -*- coding: utf-8 -*-
"""把 v2.108 的生态系统输出画成一张图页：docs/world-v108.html。

三张图，各自回答一个问题：
    一  同一纬度，岸上和林子里面差多少（纬度 × 时间 × 三个大陆度档）
    二  岩性带怎么随气候挪（煤 / 蒸发岩 / 风成 / 红层 / 钙质层 的面积份额）
    三  模型说哪儿干，记录说哪儿干（古纬度 × 时间的记录散点 + 模型干旱带）

配色和图例固定，和 DESIGN-v2.108 里的表一致。
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ecosystem as E
import proxies as P

ROOT = os.path.dirname(HERE)

COL = {'热带雨林': '#1f5f43', '热带季雨林': '#3d8660', '热带旱季林': '#74a869',
       '常绿阔叶林': '#9cbe79', '暖温带混交林': '#c2cc87', '凉温带针叶林': '#8db0a7',
       '极地针叶林': '#b8cdd2', '地中海灌丛': '#c9a94e', '半干旱疏林': '#d9b26a',
       '干旱荒漠': '#eddcae'}
ORDER = ['热带雨林', '热带季雨林', '热带旱季林', '常绿阔叶林', '暖温带混交林',
         '凉温带针叶林', '极地针叶林', '地中海灌丛', '半干旱疏林', '干旱荒漠']

NL = 17
LATS = [80 - 10 * r for r in range(NL)]
NS = len(E.SLICES)
BANDS = [('岸带', 0.10, '离海 500 km 内'), ('中带', 0.45, '约 2 000 km'), ('内带', 0.80, '约 4 000 km')]


def grid(inland):
    out = []
    for s in E.SLICES:
        col = []
        for la in LATS:
            wb = E.water_balance(la, s, inland)
            col.append((E.biome_of(wb, la), wb))
        out.append(col)
    return out


def fig1():
    """三块并排的纬度×时间矩阵。"""
    X0, X1 = 104, 806
    RH = 12.0
    PH = NL * RH
    tops = [108, 108 + PH + 62, 108 + 2 * (PH + 62)]
    cw = (X1 - X0) / float(NS)
    H = tops[-1] + PH + 46
    o = ['<svg viewBox="0 0 860 %d" role="img">' % H,
         '<title>同一纬度，岸带与内带的立地差</title>',
         '<rect width="860" height="%d" fill="#faf8f3"/>' % H]
    for bi, (bname, inland, sub) in enumerate(BANDS):
        G = grid(inland)
        y0 = tops[bi]
        o.append('<text x="%d" y="%d" font-size="12.5" font-weight="500" fill="#2e2a24">%s</text>'
                 % (X0, y0 - 22, bname))
        o.append('<text x="%d" y="%d" font-size="11.5" fill="#a89e8c">%s</text>'
                 % (X0 + len(bname) * 13 + 6, y0 - 22, sub))
        for ci, s in enumerate(E.SLICES):
            o.append('<text x="%.0f" y="%d" font-size="10.5" fill="#8a8172" '
                     'text-anchor="middle">%d</text>' % (X0 + cw * (ci + .5), y0 - 6, s.ma))
        for ci in range(NS):
            col = [g[0] for g in G[ci]]
            r = 0
            while r < NL:
                b = col[r]
                r2 = r
                while r2 + 1 < NL and col[r2 + 1] == b:
                    r2 += 1
                wb = G[ci][r][1]
                tip = '%d Ma · %d° · %s · 年均 %.1f °C · %.0f mm · AI %.2f · 旱 %d 月' % (
                    E.SLICES[ci].ma, LATS[r], b, wb['T'], wb['P'], wb['ai'], wb['dry'])
                o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s">'
                         '<title>%s</title></rect>'
                         % (X0 + cw * ci, y0 + RH * r, cw + .4, RH * (r2 - r + 1) + .4,
                            COL[b], tip))
                r = r2 + 1
        if bi == 0:
            for lab, lat in (('80°N', 80), ('40°N', 40), ('0°', 0),
                             ('40°S', -40), ('80°S', -80)):
                y = y0 + RH * ((85.0 - lat) / 10.0)
                o.append('<text x="%d" y="%.0f" font-size="11" fill="#8a8172" '
                         'text-anchor="end">%s</text>' % (X0 - 12, y + 4, lab))
                if lat == 0:
                    o.append('<line x1="%d" y1="%.0f" x2="%d" y2="%.0f" stroke="#2e2a24" '
                             'stroke-width="1" stroke-dasharray="3 3" opacity=".35"/>'
                             % (X0, y, X1, y))
        else:
            for lab, lat in (('40°N', 40), ('0°', 0), ('40°S', -40)):
                y = y0 + RH * ((85.0 - lat) / 10.0)
                o.append('<text x="%d" y="%.0f" font-size="11" fill="#8a8172" '
                         'text-anchor="end">%s</text>' % (X0 - 12, y + 4, lab))
    o.append('</svg>')
    return ''.join(o)


def series():
    """岩性份额 / 全球状态，按 11 片统计。"""
    out = []
    for si in range(NS):
        cs = E.cells(si)
        A = sum(c['area'] for c in cs)
        d = {'ma': E.SLICES[si].ma, 'land': A / 1e6}
        for k in ('煤', '蒸发岩', '风成砂岩', '铝土矿/高岭土', '钙质层', '红层'):
            d[k] = sum(c['area'] for c in cs if c['lith'].get(k)) / A
        d['peat'] = sum(c['peat'] * c['area'] for c in cs) / A
        d['arid'] = sum(c['area'] for c in cs if c['ai'] < 0.5) / A
        d['desert'] = sum(c['area'] for c in cs if c['ai'] < 0.25) / A
        # npp 是 g 干物质·m⁻²·a⁻¹，表头写的是 gC，要除 2（干物质一半是碳）
        d['npp'] = sum(c['npp'] * c['area'] for c in cs) / A / E.GDM_PER_GC
        for k in ('T', 'P', 'pet'):
            d[k] = sum(c[k] * c['area'] for c in cs) / A
        out.append(d)
    return out


def fig2(S):
    """左右两个 y 轴：左边三大块，右边煤/盐/铝土。"""
    H = 430
    Y0, Y1 = 116, 344
    o = ['<svg viewBox="0 0 860 %d" role="img">' % H,
         '<title>气候敏感岩性的面积份额</title>',
         '<rect width="860" height="%d" fill="#faf8f3"/>' % H]
    panels = [(58, 452, [('红层', '#a8503f'), ('风成砂岩', '#c9a05c'),
                         ('钙质层', '#8f8a6a')], 0.45, '三大块', '0 10 20 30 40'),
              (498, 828, [('煤', '#2e2a24'), ('蒸发岩', '#3e7a8c'),
                          ('铝土矿/高岭土', '#b2763a')], 0.17, '细的三项', '0 4 8 12 16')]
    for x0, x1, keys, top_v, title, ticks in panels:
        step = (x1 - x0) / float(NS - 1)
        o.append('<text x="%d" y="%d" font-size="12" font-weight="500" fill="#2e2a24">%s，%% 陆地</text>'
                 % (x0, Y0 - 58, title))
        lx = x0
        for name, c in keys:
            o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2.2"/>'
                     % (lx, Y0 - 36, lx + 14, Y0 - 36, c))
            o.append('<text x="%d" y="%d" font-size="11" fill="#6b6453">%s</text>'
                     % (lx + 18, Y0 - 32, name))
            lx += 26 + len(name) * 11
        for g in [float(x) for x in ticks.split()]:
            y = Y1 - g / 100.0 / top_v * (Y1 - Y0)
            o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e8e1d2"/>'
                     % (x0, y, x1, y))
            o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#b0a692" '
                     'text-anchor="end">%.0f</text>' % (x0 - 6, y + 4, g))
        for name, c in keys:
            pts = ' '.join('%.1f,%.1f' % (x0 + step * i, Y1 - S[i][name] / top_v * (Y1 - Y0))
                           for i in range(NS))
            o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.2"/>'
                     % (pts, c))
            for i in range(NS):
                o.append('<circle cx="%.1f" cy="%.1f" r="3" fill="%s"><title>%s · %d Ma · %.1f%%</title></circle>'
                         % (x0 + step * i, Y1 - S[i][name] / top_v * (Y1 - Y0), c,
                            name, S[i]['ma'], S[i][name] * 100))
        for i in range(NS):
            o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#8a8172" '
                     'text-anchor="middle">%d</text>' % (x0 + step * i, Y1 + 22, S[i]['ma']))
    o.append('</svg>')
    return ''.join(o)


def fig3():
    """记录散点 + 模型干旱带。横轴古纬度，纵轴时间（上旧下新）。"""
    XL, XR = 92, 812
    YT, YB = 92, 452
    o = ['<svg viewBox="0 0 860 520" role="img">',
         '<title>模型干旱带与岩石记录对照</title>',
         '<rect width="860" height="520" fill="#faf8f3"/>']

    def xx(lat):
        return XL + (lat + 80) / 160.0 * (XR - XL)

    rows = {s.ma: i for i, s in enumerate(E.SLICES)}
    gap = (YB - YT) / float(NS - 1)

    def yy(ma):
        return YT + gap * rows[ma]

    def segs(ma, lim):
        s = E.SLICES[rows[ma]]
        out, cur = [], None
        for la in range(-80, 81, 2):
            dry = E.water_balance(la, s, 0.45)['ai'] < lim
            if dry and cur is None:
                cur = la
            if not dry and cur is not None:
                out.append((cur, la - 2))
                cur = None
        if cur is not None:
            out.append((cur, 80))
        return out

    for s in E.SLICES:
        y = yy(s.ma)
        o.append('<line x1="%d" y1="%.0f" x2="%d" y2="%.0f" stroke="#eee7d8"/>'
                 % (XL, y, XR, y))
        for lim, h, op in ((0.50, 16, '.40'), (0.40, 11, '.75')):
            for a, b in segs(s.ma, lim):
                o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%d" fill="#c9bfa8" '
                         'opacity="%s"><title>%d Ma · 模型判 AI&lt;%.2f：%+d° 至 %+d°</title></rect>'
                         % (xx(a), y - h / 2.0, xx(b) - xx(a) + 3, h, op, s.ma, lim, a, b))

    for lat in range(-80, 81, 20):
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#e8e1d2"/>'
                 % (xx(lat), YT - 18, xx(lat), YB + 12))
        o.append('<text x="%.1f" y="%d" font-size="11" fill="#8a8172" '
                 'text-anchor="middle">%+d°</text>' % (xx(lat), YB + 30, lat))
    for s in E.SLICES:
        o.append('<text x="%d" y="%.0f" font-size="10.5" fill="#8a8172" '
                 'text-anchor="end">%d</text>' % (XL - 10, yy(s.ma) + 4, s.ma))

    MARK = {'hit': '#2f6b4a', 'basin': '#c08a3e', 'miss': '#b4553f', 'contra': '#7a2f24'}
    placed = {}
    for r in P.RECORDS:
        o_ = P.evaluate(r)
        # 「记录说有什么」和「记录说没有什么」是两个通道，要分开画：
        # 前者决定标记形状，后者加一圈外环。只用第一个 verdict 会把
        # Seymour 岛画成纯命中，而它恰恰是唯一一条矛盾。
        main = [v for k, v in o_['verdict'].items() if not k.startswith('无')]
        v = main[0]
        contra = any(v2 == 'contra' for k, v2 in o_['verdict'].items()
                     if k.startswith('无'))
        c = MARK[v]
        x = xx(r.lat)
        y0 = yy(r.ma)
        # 同一切片里位置太近的记录往下错开，否则两点重合看不出是两条
        key = r.ma
        used = placed.setdefault(key, [])
        dy = 0.0
        while any(abs(x - ux) < 15 and abs(dy - uy) < 9 for ux, uy in used):
            dy += 10.0
        used.append((x, dy))
        y = y0 + dy
        ai = o_['wb']['ai']
        if v == 'miss':
            o.append('<path d="M%.1f %.1f l7 7 m0 -7 l-7 7" stroke="%s" stroke-width="2.1">'
                     '<title>%s · %d Ma · %+d° · %s 失手（模型 AI %.2f）</title></path>'
                     % (x - 3.5, y - 3.5, c, r.name, r.ma, r.lat, r.has[0], ai))
        elif v == 'basin':
            o.append('<circle cx="%.1f" cy="%.1f" r="4.4" fill="#faf8f3" stroke="%s" '
                     'stroke-width="2"><title>%s · %d Ma · %+d° · %s 需要盆地（模型 AI %.2f）</title></circle>'
                     % (x, y, c, r.name, r.ma, r.lat, r.has[0], ai))
        else:
            rr = 4.6 if v == 'hit' else 5.4
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s">'
                     '<title>%s · %d Ma · %+d° · %s（模型 AI %.2f）</title></circle>'
                     % (x, y, rr, c, r.name, r.ma, r.lat, r.has[0], ai))
        if contra:
            o.append('<circle cx="%.1f" cy="%.1f" r="8.2" fill="none" stroke="#7a2f24" '
                     'stroke-width="1.6" opacity=".9"><title>%s：记录明确说没有，模型说有</title></circle>'
                     % (x, y, r.name))
        if v in ('miss',):
            o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s">%s</text>'
                     % (x + 9, y + 3.5, c, r.name[:14]))
    o.append('</svg>')
    return ''.join(o)


def fig4():
    """228 Ma 的经向剖面：四条曲线 = 两种海 × 岸/内。

    这张图是 v2.109 唯一的正面命题：同一个纬度、同样的离岸距离，
    迎风海是特提斯还是泛大洋，年降水差 20–55%。旧的纬度曲线给不出这条差。
    """
    XL, XR, YT, YB = 96, 776, 92, 372
    PMAX = 2700.0
    o = ['<svg viewBox="0 0 860 430" role="img">',
         '<title>四种立地的年降水随纬度</title>',
         '<rect width="860" height="430" fill="#faf8f3"/>']

    def xx(lat):
        return XL + (lat + 80) / 160.0 * (XR - XL)

    def yy(p):
        return YB - min(p, PMAX) / PMAX * (YB - YT)

    s = E.SLICES[0]
    # 季风带底纹
    o.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" fill="#efe6cf" opacity=".55"/>'
             % (xx(-35), YT, xx(35) - xx(-35), YB - YT))
    o.append('<text x="%.0f" y="%d" font-size="10.5" fill="#b0a692" text-anchor="middle">'
             '季风带 35°S–35°N</text>' % ((xx(-35) + xx(35)) / 2, YB - 8))

    for p in (0, 500, 1000, 1500, 2000, 2500):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e8e1d2"/>'
                 % (XL, yy(p), XR, yy(p)))
        o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#b0a692" '
                 'text-anchor="end">%d</text>' % (XL - 8, yy(p) + 4, p))
    for lat in range(-80, 81, 20):
        o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#8a8172" '
                 'text-anchor="middle">%+d°</text>' % (xx(lat), YB + 20, lat))
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#eee7d8"/>'
                 % (xx(lat), YT, xx(lat), YB))

    CURVES = [
        ('tethys', 0.06, '特提斯岸', '#2f6b4a', 2.4),
        ('pantha', 0.06, '泛大洋岸', '#3e7a8c', 2.0),
        ('tethys', 0.55, '特提斯内陆', '#8a6a2f', 1.7),
        ('pantha', 0.55, '泛大洋内陆', '#a8503f', 1.7),
    ]
    for tid, inl, lab, c, w in CURVES:
        st = E.sea_site(tid, 0, inl)
        pts = []
        for lat in range(-80, 81, 4):
            P = E.precip_ann(lat, s, st['inland'], st['src'], st['shadow'],
                             st['monsea'])
            pts.append('%.1f,%.1f' % (xx(lat), yy(P)))
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%.1f" '
                 'opacity=".92"/>' % (' '.join(pts), c, w))
        o.append('<circle cx="%.1f" cy="%.1f" r="3.2" fill="%s"/>'
                 % (xx(80), yy(E.precip_ann(80, s, st['inland'], st['src'],
                                            st['shadow'], st['monsea'])), c))
        o.append('<text x="%.1f" y="%.1f" font-size="11" fill="%s">%s</text>'
                 % (xx(80) + 8, yy(E.precip_ann(80, s, st['inland'], st['src'],
                                                st['shadow'], st['monsea'])) + 4, c, lab))

    # 20°N 处两种岸的比值
    a = E.sea_site('tethys', 0, 0.06)
    b = E.sea_site('pantha', 0, 0.06)
    pa = E.precip_ann(20, s, a['inland'], a['src'], a['shadow'], a['monsea'])
    pb = E.precip_ann(20, s, b['inland'], b['src'], b['shadow'], b['monsea'])
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#2e2a24" '
             'stroke-width="1" stroke-dasharray="3 3" opacity=".5"/>'
             % (xx(20), yy(pa), xx(20), yy(pb)))
    o.append('<rect x="%.1f" y="%.1f" width="38" height="16" fill="#faf8f3"/>'
             % (xx(20) + 4, (yy(pa) + yy(pb)) / 2 - 11))
    o.append('<text x="%.1f" y="%.1f" font-size="11" fill="#2e2a24">%.2f×</text>'
             % (xx(20) + 7, (yy(pa) + yy(pb)) / 2, pa / pb))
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
.legend{display:flex;flex-wrap:wrap;gap:13px;font-size:12.5px;color:#6b6453;margin:16px 0 0;padding-left:15px}
.legend span{display:flex;align-items:center;gap:6px}
.sw{width:12px;height:12px;display:inline-block;border-radius:2px}
.note{font-size:13px;line-height:1.75;color:#6b6453;margin:18px 0 0;padding:15px 18px;
background:#f3efe4;border-radius:8px;border-left:3px solid #d8cfbc}
.kpi{display:flex;gap:22px;margin:22px 0 0;padding-left:15px}
.kpi div{flex:1 1 0;font-size:12.5px;color:#8a8172;line-height:1.55;min-width:0}
.kpi b{display:block;font-size:21px;font-weight:500;color:#2e2a24;margin-bottom:2px}"""


def sens_rows():
    """复用 sensitivity.py 的旋钮定义，算出页面上那张敏感性表。"""
    import sensitivity as S
    S._snapshot()
    out = []
    for name, setter in S.KNOBS:
        vals = []
        for f in S.FRACS:
            setter(f)
            vals.append(S.recall())
            S._restore()
        out.append((name, vals))
    S._restore()
    return out


def main():
    S = series()
    tr = ''
    for d in S:
        tr += ('<tr><td>%d</td><td>%.0f</td><td>%.1f</td><td>%.0f</td><td>%.0f</td>'
               '<td>%.0f%%</td><td>%.0f%%</td><td>%.1f%%</td><td>%.0f</td></tr>'
               % (d['ma'], d['land'], d['T'], d['P'], d['pet'],
                  d['arid'] * 100, d['desert'] * 100, d['peat'] * 100, d['npp']))
    leg = ''.join('<span><i class="sw" style="background:%s"></i>%s</span>' % (COL[b], b)
                  for b in ORDER)

    # 同一块地穿过气候带。这里用**岸带**那一格，和 ecosystem.py 报告第四节一致；
    # 用 0.45 那个中带档位会得到另一个故事（半干旱疏林一路到底），两边对不上。
    tr2 = ''
    tid, name, area, span, lats = E.GEO.TERRANES[E.GEO.TI['laur_w']]
    for si, s in enumerate(E.SLICES):
        site = [x for x in E.coast_split(area, si, tid) if x[0] == '岸'][0][1]
        c = E.cell(si, tid, name, '中', lats[si], site, '岸')
        tr2 += ('<tr><td>%d</td><td>%s</td><td>%+.0f°</td><td>%.1f</td><td>%.0f</td>'
                '<td>%.2f</td><td>%d</td><td>%.0f</td><td>%s</td></tr>'
                % (s.ma, s.name, c['lat'], c['T'], c['P'], c['ai'], c['dry'],
                   c['canopy'], c['biome']))

    # 各地体的海岸带占比：破碎度 + 陆表海淹没的直接后果
    SL6 = (0, 3, 5, 7, 8, 10)
    tr3 = ''
    for tid, nam, area, span, lats in E.GEO.TERRANES:
        sh = [E._shares(E.coast_split(area, si, tid))[0] for si in SL6]
        sea = E.HYDRO[tid][1][8][0]
        tr3 += ('<tr><td>%s</td><td class="n">%s</td>%s</tr>'
                % (nam, sea, ''.join('<td>%.0f%%</td>' % (100 * v) for v in sh)))

    tr4 = ''
    for claim, kind, got, good in E.patterns(verbose=False):
        tr4 += ('<tr><td class="n">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                % (claim, kind, got, '✓' if good else '✗'))

    tr5 = ''
    for nam, vals in sens_rows():
        base = vals[2]
        cells = ''.join('<td%s>%.1f%%</td>'
                        % (' class="n"' if abs(v - base) > 1e-9 else '', 100 * v)
                        for v in vals)
        tr5 += '<tr><td>%s</td>%s</tr>' % (nam, cells)

    html = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>中生代世界生态系统 · v2.109</title><style>__CSS__</style></head><body><div class="wrap">
<h1>先把海画进去</h1>
<p class="sub">228–66 Ma，11 个切片 × 11 个地体 × 3 条纬带 × 岸/内，726 格。每格 12 组（温度，降水）。
这一层不回答恐龙怎么活，只回答一件事：某时某地，一年下多少毫米、蒸发掉多少、长出来的是什么、能不能成煤。
不含任何动物量。</p>
<div class="meta">v2.109 · 726 格 · 岩石记录对账 82.5% · 格局检验 7/8 · 模型见 tools/ecosystem.py，对账见 tools/proxies.py，敏感性见 tools/sensitivity.py</div>

<div class="kpi">
<div><b>964 mm</b>66 Ma 全球陆地年均降水<br>228 Ma 是 854</div>
<div><b>18%</b>66 Ma 干旱面积（AI&lt;0.5）<br>228 Ma 是 28%</div>
<div><b>4.3%</b>66 Ma 泥炭占陆地<br>现在的地球约 3%</div>
<div><b>82.5%</b>21 条岩石记录对账<br>上一版 65.0%</div>
</div>

<div class="note">v2.109 加的是<b>水从哪来</b>。以前降水只是一个纬度函数，等于假设所有的海都一样。
现在每个地体在每一片上都有自己的迎风海（特提斯 / 泛大洋 / 北方海 / 大西洋 / 印度洋），
每种海送水汽的能力不同；季风只吹在迎风的低纬岸上；地体的破碎度决定它有多少海岸；
海平面高的时候陆表海灌进大陆内部；海岸山脉把水汽拦在岸上。
另外补进第 11 个地体：<b>基梅里</b>（伊朗—阿富汗），没有它，特提斯就只剩北岸。</div>

<section><h2>一、同一纬度，岸上与内陆差一整个生物群系</h2>
<p class="cap">纵轴古纬度，横轴时间，三块是三个大陆度档位：离海 500 km 内、约 2 000 km、约 4 000 km。
色块是立地类型。这一块是<b>参考态</b>——只用纬度与内陆度，不指定迎风海（见第六节）。</p>
__FIG1__
<div class="legend">__LEG__</div>
<div class="note">228 Ma 那一列：岸带从 80°N 到 80°S 全是林；内带在 40°N–40°S 之间断成荒漠，
两侧高纬却仍然是林——不是因为高纬水多，是西风带全年送水，内陆度在高纬本来就被打了折。
30°N 上，岸是 961 mm 的常绿阔叶林，内陆是 207 mm 的荒漠，<b>中间没有过渡带</b>。
等 Pangaea 裂开（看第三、四列），内带的绿连成片：解体这件事对内陆是好事，对岸带几乎没影响。</div></section>

<section><h2>二、岩性带跟着气候挪</h2>
<p class="cap">左图是三块大面积的东西：红层、风成砂岩、钙质层。右图是三项小的：煤、蒸发岩、铝土矿/高岭土。
纵轴是占陆地的面积份额，两个图的比例尺不同（左 45%，右 16%）。</p>
__FIG2__
<div class="note">红层从 30% 掉到 10%（120 Ma），到 66 Ma 又回到 21%；风成从 21% 掉到 5%——
Pangaea 解体带来的湿润化在这两条线上最明显，而白垩纪末的回升是季风退出、副热带高压回到原位。
煤反而在涨（2.9% → 4.3%），因为高纬变暖之后 60–75° 的成煤带被打开了。
蒸发岩在 168 Ma 之后归零，不是模型坏了：白垩纪的盐全部沉在受限盆地里（南大西洋、墨西哥湾），
区域气候根本不支持，那三条记录在对账里单列成「需要盆地」。
铝土/高岭在 100 Ma 冲到 31%，那是森诺曼期的温室顶峰——这个数<b>偏高</b>：它算的是「强风化相」，
不是「有工业价值的铝土矿」，后者连 1% 都不到。</div></section>

<section><h2>三、模型说哪儿干，记录说哪儿干</h2>
<p class="cap">灰带是模型判干旱的纬度段（中带）：浅灰 AI&lt;0.50，深灰 AI&lt;0.40。点是 21 条岩石记录，
横轴是文献给的古纬度。实心绿 = 命中，空心琥珀 = 需要盆地（半票），叉 = 失手；
深红外环 = 记录明确说「没有」某项而模型说有（唯一一条：Seymour 岛无煤）。</p>
__FIG3__
<div class="note">上一版有六条失手，全归到同一句话上：<b>模型里没有「水的来路」</b>。
这一版把来路画进去之后，四条翻过来了——Lunz（特提斯岸的季风）、延安组（华北在特提斯北岸）、
Wingate（科迪勒拉雨影把旱月推到 8）、Dakota（西部内陆海道）。
剩下两条都在南非、都是冈瓦纳内陆：<b>Molteno</b> 要更湿（AI 0.49，煤要 0.60），
<b>Clarens</b> 要更干（AI 0.44，风成要 0.40）。同一块地在 27 Myr 里要朝两个相反的方向改——
这不是两条记录的矛盾，是模型给冈瓦纳内陆的 228→201 干旱化幅度不够。
再往下调就是拿答案改题目，停在这里。</div></section>

<section><h2>四、十一个切片</h2>
<p class="cap">「干旱」是 AI&lt;0.5 的面积份额，「荒漠」是 AI&lt;0.25。两者差得很远——
半干旱疏林占了大头，真正的荒漠从来没超过 12%。</p>
<table><thead><tr><th>Ma</th><th>陆地 Mkm²</th><th>T °C</th><th>P mm</th><th>PET mm</th>
<th>干旱</th><th>荒漠</th><th>泥炭</th><th>NPP gC</th></tr></thead>
<tbody>__TR__</tbody></table></section>

<section><h2>五、气候带从同一块地身上走过</h2>
<p class="cap">劳亚西部（北美）的岸带，纬度随漂移从 30°N 走到 56°N。降水从 816 涨到 1 331 mm（152 Ma），
再回落到 1 216；年均温却在 135 Ma 掉到 15 °C —— 不是纬度造成的，是撞上了 Valanginian 冷幕。</p>
<table><thead><tr><th>Ma</th><th>期</th><th>古纬度</th><th>T °C</th><th>P mm</th>
<th>AI</th><th>旱月</th><th>树高 m</th><th>立地</th></tr></thead>
<tbody>__TR2__</tbody></table>
<div class="note">这块地换了五次立地，三种原因。<b>215–183 Ma 从常绿阔叶林变成热带季雨林</b>，
不是因为它往南走（它在往北走），是生物温度先过了热带线（24.2 → 24.7 °C），
而降水只有 1 000 mm 出头、AI 0.67–0.87，够不上雨林那条线。
<b>135 Ma 变成暖温带混交林</b>，是走到 48°N 正好撞上 Valanginian 冷幕，年均温掉到 15 °C。
<b>120 Ma 又回到常绿阔叶林</b>，它继续北漂到 50°N，但气候回暖盖过了纬度。
<b>66 Ma 最后一次变成混交林</b>，这回是纬度赢了。同一块地，五次改判，没有一次是同一个原因。</div></section>

<section><h2>六、同一个纬度，两种海</h2>
<p class="cap">228 Ma 的年降水随纬度。四条线是「迎风海 × 岸/内」的四种组合：特提斯（低纬贯通暖浅海）
与泛大洋（开阔大洋）送来的水汽不是一个量级，季风也只吹在迎风的那一岸。灰底是模型里的季风带。</p>
__FIG4__
<div class="note">两条岸线在 20° 上差 1.55 倍（1 881 vs 1 215 mm），而两条内陆线几乎重合——
季风是低层越岸流，500 km 就衰减大半，所以「换一片海」这件事只改变岸上，不改变腹地。
这正是 v2.108 卡住的那句话：特提斯的水汽进不了 Pangaea 腹地，但它确实养活了北岸。
<b>同一个纬度上，一边是 Lunz 的煤、一边是 Wingate 的沙丘，模型现在能同时给出这两件事。</b></div></section>

<section><h2>七、海岸带占比：把大陆拆成多少块</h2>
<p class="cap">每块地有多少比例的面积落在离海 450 km 以内。它不是常数——破碎度（欧洲是群岛、
华北是克拉通）和海平面（西部内陆海道、白垩海把海水灌进内陆）一起改它。
一个地体在同一个纬度上「岸多还是内陆多」，决定了它整体偏湿还是偏干。</p>
<table><thead><tr><th>地体</th><th>迎风海（100 Ma）</th><th>228</th><th>183</th><th>152</th><th>120</th><th>100</th><th>66 Ma</th></tr></thead>
<tbody>__TR3__</tbody></table>
<div class="note">欧洲整段中生代都在 86–91%：它不是一块大陆，是一片群岛。这不是修辞，
Ammonitico Rosso、Solnhofen 潟湖、白垩海都是这件事的沉积记录。
北美从 54% 涨到 73%，涨的那一段是西部内陆海道（森诺曼期海平面 +200 m）。
非洲从 36% 到 50%，涨得最慢——它是克拉通，陆架窄，海水灌不深。
<b>小地体天然几乎全是岸</b>：1.8 M km² 的华北半径只有 750 km，450 km 的海岸带就吃掉八成面积。
所以华北、华南没有内陆分异——那是分辨率，不是气候判断。要修就得把地体再切碎。</div></section>

<section><h2>八、八条区域格局，跑之前写好的</h2>
<p class="cap">岩石记录对账查的是单点，天然偏向成煤盆地和蒸发岩盆地——那两类东西一半靠气候、
一半靠构造。所以另立一份：只查区域之间的关系。<b>标「构造」的三条检验的是「参数有没有接上」，
过了只说明代码没写错；标「涌现」的五条检验的是「别处有没有自己长出对的形状」，过了才算证据。</b></p>
<table><thead><tr><th>命题</th><th>性质</th><th>模型给的</th><th>判</th></tr></thead>
<tbody>__TR4__</tbody></table>
<div class="note">七条过，一条没过。<b>没过的第七条值得单说</b>：模型把「&gt;60° 森林份额」的最高点放在
135 Ma，不在 120–66 的窗口里。查下去发现是<b>判据写坏了</b>——分母是全部陆地面积，
于是「陆地漂到高纬去了」会被读成「高纬森林变多了」。真实的数字是：&gt;60° 的陆地
<b>每一片都是 100% 有林</b>，这个份额从头到尾只是高纬陆地面积的镜像。
新的判据应该写成「&gt;60° 陆地有林的比例 ≥95%，全时段无冻原」，那一条模型是过的。
但这一版不改它——改了就是看答案挑指标，留着记在案。<br>
剩下七条里最有意思的是最后一条：<b>地体间降水的极差在 228 Ma 是 12.1 倍，到 100 Ma 只剩 5.5 倍</b>。
没有任何一行代码写「超大陆更不均匀」，它是季风、破碎度、陆表海三者叠出来的。</div></section>

<section><h2>九、参数的敏感性：82.5% 有多脆</h2>
<p class="cap">八个连续参数各自扫 ±20%，再把八个同时随机扰动 ±15% 跑 300 次。一条记录不改、一个门槛不动。</p>
<table><thead><tr><th>旋钮</th><th>−20%</th><th>−10%</th><th>基准</th><th>+10%</th><th>+20%</th></tr></thead>
<tbody>__TR5__</tbody></table>
<div class="note">30 次单旋钮扫描里只有一次改判：特提斯水汽源降到 0.8 时 Lunz 掉出去。300 次联合扰动下，
命中率落在 77.5–82.5%，中位 82.5%，没有一次低于 60%。
<b>其余七个旋钮对命中率完全没有影响</b>——这不是好消息，是记录集分辨率不够：
21 条记录里没有它们的判据。它们只能由第八节那种格局检验和物理量级来约束。
逐条看，唯一一条「卡在判定线上」的是 Lunz（300 次里 194 次没变），其余各条都稳。</div></section>
</div></body></html>"""

    html = (html.replace('__CSS__', CSS).replace('__FIG1__', fig1())
            .replace('__LEG__', leg).replace('__FIG2__', fig2(S))
            .replace('__FIG3__', fig3()).replace('__FIG4__', fig4())
            .replace('__TR__', tr).replace('__TR2__', tr2).replace('__TR3__', tr3)
            .replace('__TR4__', tr4).replace('__TR5__', tr5))
    dst = os.path.join(ROOT, 'docs', 'world-v109.html')
    with open(dst, 'w', encoding='utf-8') as f:
        f.write(html)
    print('已写入 docs/world-v109.html（%d 字节）' % len(html))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
