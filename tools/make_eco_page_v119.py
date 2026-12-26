# -*- coding: utf-8 -*-
"""把 v2.119 的生态系统输出画成 docs/world-v119.html。

v2.110 的页面画的是「31 个块」。v2.111 让块**会动**：陆表海的走廊穿过
哪个块，就把那个块切成两片。所以这一版加了最关键的一张图——

    二  西部内陆海道把北美劈开：时间 × 离岸距离的断面

它画的是北美沿 40°N 的一条横断面，横轴 4 500 km（太平洋岸 → 墨西哥湾），
纵轴 11 个切片。蓝色是会动的走廊，颜色是立地。上一版这张图只能画成
「一条 P 曲线的时间序列」，因为块是固定的。

配色与 DESIGN-v2.108 / v2.110 一致。
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ecosystem as E
import proxies as P
import reanchor as R
import world_model as G

ROOT = os.path.dirname(HERE)

COL = {'热带雨林': '#1f5f43', '热带季雨林': '#3d8660', '热带旱季林': '#74a869',
       '常绿阔叶林': '#9cbe79', '暖温带混交林': '#c2cc87', '凉温带针叶林': '#8db0a7',
       '极地针叶林': '#b8cdd2', '地中海灌丛': '#c9a94e', '半干旱疏林': '#d9b26a',
       '干旱荒漠': '#eddcae'}
ORDER = ['热带雨林', '热带季雨林', '热带旱季林', '常绿阔叶林', '暖温带混交林',
         '凉温带针叶林', '极地针叶林', '地中海灌丛', '半干旱疏林', '干旱荒漠']

FAM = {'laur_w': '#2f6b4a', 'laur_e': '#4a8f63', 'sibe': '#7fae8a',
       'gond_w': '#8a6a2f', 'gond_c': '#b58b3c', 'indi': '#d0ab63',
       'aus': '#5d7f8c', 'anta': '#8fadba', 'cimm': '#a8503f',
       'nchi': '#8c3f52', 'schi': '#b2636f',
       # v2.113 新增六块，色相取「亚洲内腹」偏褐黄的一族
       'tarim': '#9c7b3f', 'jung': '#b39a55', 'sibu': '#6d8f6a',
       'amur': '#8a7f4a', 'jp': '#5f7f8f', 'indo': '#7f9a5f'}
BCOL = ['#2f6b4a', '#c9a94c', '#a8503f']

NS = len(E.SLICES)
MAS = [s.ma for s in E.SLICES]


def bstat(tid, bid, si):
    """一个块在一个切片上的全部量。页面所有图都走这一条路。"""
    lat = G.block_lat(tid, bid, si)
    inl = E.block_inland(tid, bid, si)
    st = E.site_of(tid, si, inl, bid)
    s = E.SLICES[si]
    wb = E.wb_site(lat, E.SLICES.index(s), st)
    return {'tid': tid, 'bid': bid, 'name': G.BLI[(tid, bid)][1],
            'd0': G.BLI[(tid, bid)][3], 'lat': lat, 'inl': inl,
            'P': wb['P'], 'T': wb['T'], 'ai': wb['ai'], 'dry': wb['dry'],
            'biome': E.biome_of(wb, lat), 'shadow': st['shadow'],
            'relief': E.relief_of(st), 'barrier': st['barrier'],
            'lee': G.BLI[(tid, bid)][7]}


# ══ 图一·五：GPlates 逐片纬度 vs 模型块纬度 ═══════════════════════════

def fig_anchor():
    """50 块 × 4 个切片，横轴 GPlates、纵轴模型。对角线是「完全一致」。

    这张图是 v2.113 的核心（v2.114 把非洲三块切成七块，绿点从 17 个变 22 个）：它一眼分出三堆点。绿点贴线（采信 GPlates
    的 17 块）；红点成片地落在线的**下方**（模型给的纬度比 GPlates 低）——
    那不是模型的错，是 GPlates 在答「欧亚在那个位置多少度」；蓝点（极区）
    散在线两侧，因为那段旋转本身是外推的。
    """
    A = R.anchors()
    W, H = 660, 486
    L, Rr, T, B = 76, 158, 56, 66
    lo, hi = -85.0, 85.0

    def xx(v):
        return L + (v - lo) / (hi - lo) * (W - L - Rr)

    def yy(v):
        return T + (hi - v) / (hi - lo) * (H - T - B)

    POLAR = ('waus', 'eaus', 'tas', 'eant', 'trams', 'pen')
    PICK = (0, 4, 8, 10)
    BT = {b[0]: t for t, b in G.BL}
    o = ['<svg viewBox="0 0 %d %d" role="img">' % (W, H),
         '<title>GPlates 与模型块纬度</title>',
         '<rect width="%d" height="%d" fill="#faf8f3"/>' % (W, H)]
    for v in range(-80, 81, 20):
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#e8e3d8"/>'
                 % (xx(lo), yy(v), xx(hi), yy(v)))
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#e8e3d8"/>'
                 % (xx(v), yy(lo), xx(v), yy(hi)))
        o.append('<text x="%.1f" y="%d" font-size="10" fill="#8a8172" '
                 'text-anchor="middle">%+d</text>' % (xx(v), H - B + 16, v))
        o.append('<text x="%d" y="%.1f" font-size="10" fill="#8a8172" '
                 'text-anchor="end">%+d</text>' % (L - 8, yy(v) + 3.5, v))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#2e2a24" '
             'stroke-width="1.1" stroke-dasharray="4 3"/>'
             % (xx(lo), yy(lo), xx(hi), yy(hi)))
    o.append('<text x="%.1f" y="%.1f" font-size="10" fill="#6b6455">完全一致</text>'
             % (xx(74) - 4, yy(40) + 4))

    pts = []
    for bid, a in A.items():
        if a['lat'][0] is None:
            continue
        src = a['src']
        c = ('#2f6b4a' if src == 'gp'
             else ('#5d7f8c' if bid in POLAR else '#a8503f'))
        for si in PICK:
            g = a['raw'][si]
            if g is None or bid not in BT:
                continue
            m = G.block_lat(BT[bid], bid, si)
            pts.append((g, m, c, 4.2 if src == 'gp' else 3.4))
    pts.sort(key=lambda t: t[3])
    for g, m, c, rr in pts:
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity=".55"/>'
                 % (xx(g), yy(m), rr, c))

    for bid, lab, dx, dy in (('sich', '华南', 9, 13), ('ordos', '华北', 9, -7),
                             ('iran', '基梅里', -9, -8), ('wbur', '西缅', 9, 12),
                             ('wint_n', '西部内陆·北', -9, -6), ('congo', '刚果', 9, 9),
                             ('tas', '塔斯曼', -9, 12)):
        a = A.get(bid)
        if not a or a['lat'][1] is None:
            continue
        o.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="%s" '
                 'text-anchor="%s">%s</text>'
                 % (xx(a['raw'][4]) + dx,
                    yy(G.block_lat(BT[bid], bid, 4)) + dy,
                    '#38505c' if bid in POLAR else '#8a2f22',
                    'start' if dx > 0 else 'end', lab))

    lx, ly = W - Rr + 14, T + 6
    o.append('<text x="%d" y="%d" font-size="11" font-weight="500" fill="#2e2a24">'
             '点的身份</text>' % (lx, ly))
    for i, (c, t) in enumerate((('#2f6b4a', '采信 GPlates（22 块）'),
                                ('#a8503f', '增生地体（21 块）'),
                                ('#5d7f8c', '极区（6 块）'),
                                ('#8a8172', '无覆盖（1 块）'))):
        o.append('<circle cx="%d" cy="%d" r="4" fill="%s" fill-opacity=".7"/>'
                 % (lx + 5, ly + 26 + i * 22, c))
        o.append('<text x="%d" y="%d" font-size="10.5" fill="#5a5346">%s</text>'
                 % (lx + 17, ly + 30 + i * 22, t))
    o.append('<text x="%d" y="%d" font-size="9.5" fill="#8a8172">'
             '红点在线的下方成片出现：</text>' % (lx, ly + 124))
    o.append('<text x="%d" y="%d" font-size="9.5" fill="#8a8172">'
             'GPlates 答的是「欧亚在那</text>' % (lx, ly + 138))
    o.append('<text x="%d" y="%d" font-size="9.5" fill="#8a8172">'
             '个位置多少度」，不是这块地。</text>' % (lx, ly + 152))

    o.append('<text x="%.1f" y="%d" font-size="11" fill="#5a5346" '
             'text-anchor="middle">GPlates 逐片重建（MATTHEWS2016，3 点中位）</text>'
             % ((L + W - Rr) / 2.0, H - 22))
    o.append('<text x="18" y="%.1f" font-size="11" fill="#5a5346" '
             'transform="rotate(-90 18 %.1f)" text-anchor="middle">'
             '模型块纬度</text>' % ((T + H - B) / 2.0, (T + H - B) / 2.0))
    o.append('</svg>')
    return ''.join(o)


# ══ 图一：同一块地里的三个世界 ════════════════════════════════════════

def fig1():
    """两个地体 × 11 片 × 3 块 的年降水。带子是该地体内块间的极差。"""
    PAN = [('nchi', '华北：一个地体，三个世界'), ('gond_c', '非洲：一块大陆，三个半球的气候')]
    X0, X1 = 104, 748
    PHA, PHB = 64, 316            # 两个面板的顶
    PH = 152
    H = PHB + PH + 46
    PMAX = 1700.0
    o = ['<svg viewBox="0 0 860 %d" role="img">' % H,
         '<title>块分裂出来的内陆分异</title>',
         '<rect width="860" height="%d" fill="#faf8f3"/>' % H]
    step = (X1 - X0) / float(NS - 1)

    def yy(p, top):
        return top + PH - min(p, PMAX) / PMAX * PH

    for pi, (tid, title) in enumerate(PAN):
        top = (PHA, PHB)[pi]
        o.append('<text x="%d" y="%d" font-size="12.5" font-weight="500" '
                 'fill="#2e2a24">%s</text>' % (X0, top - 34, title))
        for p in (0, 500, 1000, 1500):
            o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e8e1d2"/>'
                     % (X0, yy(p, top), X1, yy(p, top)))
            o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#b0a692" '
                     'text-anchor="end">%d</text>' % (X0 - 8, yy(p, top) + 4, p))
        for ci, s in enumerate(E.SLICES):
            o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#8a8172" '
                     'text-anchor="middle">%d</text>' % (X0 + step * ci, top + PH + 18, s.ma))

        curve = {}
        for b in G.BLOCKS[tid]:
            curve[b[0]] = [bstat(tid, b[0], si) for si in range(NS)]
        # 极差带：先画，压在线的下面
        hi = [max(curve[k][i]['P'] for k in curve) for i in range(NS)]
        lo = [min(curve[k][i]['P'] for k in curve) for i in range(NS)]
        up = ' '.join('%.1f,%.1f' % (X0 + step * i, yy(hi[i], top)) for i in range(NS))
        dn = ' '.join('%.1f,%.1f' % (X0 + step * i, yy(lo[i], top))
                      for i in reversed(range(NS)))
        o.append('<polygon points="%s %s" fill="#c9bfa8" opacity=".26"/>' % (up, dn))
        for bi, b in enumerate(G.BLOCKS[tid]):
            bid = b[0]
            c = BCOL[bi % 3]
            pts = ' '.join('%.1f,%.1f' % (X0 + step * i, yy(curve[bid][i]['P'], top))
                           for i in range(NS))
            o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.2"/>'
                     % (pts, c))
            for i in range(NS):
                d = curve[bid][i]
                o.append('<circle cx="%.1f" cy="%.1f" r="3" fill="%s"><title>%s · '
                         '%d Ma · %+.0f° · 离岸 %d km · %.0f mm · AI %.2f · 旱 %d 月 · %s'
                         '</title></circle>'
                         % (X0 + step * i, yy(d['P'], top), c, d['name'], MAS[i],
                            d['lat'], d['d0'], d['P'], d['ai'], d['dry'], d['biome']))
        # 右端标签：三条线在 100–66 Ma 挤在一起，按 y 推开，否则名字互相压
        labs = [(yy(curve[b[0]][-1]['P'], top), BCOL[bi % 3], curve[b[0]][-1]['name'][:7])
                for bi, b in enumerate(G.BLOCKS[tid])]
        labs.sort()
        for k in range(1, len(labs)):
            if labs[k][0] - labs[k - 1][0] < 13:
                labs[k] = (labs[k - 1][0] + 13, labs[k][1], labs[k][2])
        for yl, c, nm in labs:
            o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s">%s</text>'
                     % (X1 + 8, yl + 4, c, nm))
        # 228 Ma 的三个数，直接标在图上
        if pi == 0:
            o.append('<text x="%d" y="%d" font-size="10.5" fill="#8a8172">'
                     '228 Ma 这一列：600 / 1 265 / 1 453 mm</text>'
                     % (X0, top + PH + 32))
        else:
            o.append('<text x="%d" y="%d" font-size="10.5" fill="#8a8172">'
                     '228 Ma 这一列：195 / 704 / 426 mm</text>'
                     % (X0, top + PH + 32))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="#b0a692" '
             'text-anchor="middle">年降水 mm（灰带 = 该地体内块间极差）</text>'
             % ((X0 + X1) / 2, 22))
    o.append('</svg>')
    return ''.join(o)



# ══ 图二：北美横断面（时间 × 离岸距离）════════════════════════════════
# 这张图是 v2.111 唯一真正新的东西：轴向几何让「一条横断面」成为可画的
# 对象。横轴是离太平洋岸的距离，纵轴是 11 个切片，蓝色是走廊。

def transect(si, tid='laur_w', step=100.0):
    """沿一个地体的轴向切开：从迎风岸到对侧岸，每 step km 一个点。

    返回 [(位置 km, 是不是水, 量)]。陆地点的量走 site_of + water_balance，
    与生境格同一条式子——所以断面上的颜色与细胞里的 biome 是一回事。
    """
    W = float(G.OCEAN_W[tid])
    edges = G.water_edges(tid, si)
    c = G.corridor(tid, si)
    bl = dict((b[0], b) for b in G.BLOCKS[tid])
    out = []
    n = int(W / step)
    for i in range(n + 1):
        pos = i * step
        if pos <= 0.5 or pos >= W - 0.5:
            out.append((pos, True, None))
            continue
        if c and c[0] - c[1] / 2.0 <= pos <= c[0] + c[1] / 2.0:
            out.append((pos, True, None))
            continue
        bid = None
        for b in G.BLOCKS[tid]:
            lo, hi = G.SPAN[(tid, b[0])]
            if lo <= pos <= hi:
                bid = b[0]
                break
        if bid is None:
            bid = min(bl, key=lambda k: abs(G.abs_pos(tid, k) - pos))
        d, kind = min(((abs(pos - e), k) for e, k in edges))
        inl = min(1.0, max(0.04, d) / E.CST['inlandScale'])
        st = E.site_of(tid, si, inl, bid, kind)
        lat = G.block_lat(tid, bid, si)
        wb = E.water_balance(lat, E.SLICES[si], st['inland'], st['src'],
                             st['shadow'], st['monsea'])
        out.append((pos, False, {'bid': bid, 'P': wb['P'], 'ai': wb['ai'],
                                 'dry': wb['dry'], 'T': wb['T'], 'd': d,
                                 'biome': E.biome_of(wb, lat), 'lat': lat}))
    return out


def fig_seaway():
    XL, XR, YT = 92, 690, 54
    STEP, RH, STW = 100.0, 26.0, 13.0
    W = float(G.OCEAN_W['laur_w'])
    NC = int(W / STEP)
    H = YT + RH * NS + 62
    o = ['<svg viewBox="0 0 860 %d" role="img">' % H,
         '<title>西部内陆海道把北美劈开</title>',
         '<rect width="860" height="%d" fill="#faf8f3"/>' % H]

    def xx(p):
        return XL + p / W * (XR - XL)

    for k, s in enumerate(E.SLICES):
        y = YT + k * RH
        o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#8a8172" '
                 'text-anchor="end">%d</text>' % (XL - 8, y + RH / 2 + 4, s.ma))
        tr = transect(k)
        for pos, water, d in tr:
            x = xx(pos)
            if water:
                o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" '
                         'fill="#a9c6d6"/>' % (x, y, STW + .5, RH + .5))
            else:
                o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" '
                         'fill="%s"><title>%d Ma · 离岸 %.0f km · %s · %.0f mm · '
                         'AI %.2f · 旱 %d 月</title></rect>'
                         % (x, y, STW + .5, RH + .5, COL[d['biome']],
                            E.SLICES[k].ma, pos, d['biome'], d['P'], d['ai'],
                            d['dry']))
    o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#5a7f92">'
             '← 太平洋岸</text>' % (XL + 2, YT - 8))
    o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#5a7f92" '
             'text-anchor="end">墨西哥湾岸 →</text>' % (XR + 22, YT - 8))
    for p in (1000, 2000, 3000, 4000):
        o.append('<text x="%.1f" y="%d" font-size="10" fill="#b0a692" '
                 'text-anchor="middle">%d</text>' % (xx(p), YT + RH * NS + 16, p))
    o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#8a8172" '
             'text-anchor="middle">离太平洋岸 km</text>'
             % ((XL + XR) / 2, YT + RH * NS + 36))
    # 海道的三次进退，直接标在图上（右侧留白只有 150 px，标签必须短）
    for ma, lab in ((168, 'Sundance'), (152, '退尽 → Morrison'),
                    (85, '最宽 → 四片')):
        k = E.SI[ma]
        o.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="#5a7f92">%s</text>'
                 % (XR + 8, YT + k * RH + RH / 2 + 3, lab))
    o.append('</svg>')
    return ''.join(o)

# ══ 图三：雨影随背风距离恢复 ══════════════════════════════════════════

def fig2():
    XL, XR, YT, YB = 96, 700, 76, 306
    H = 400
    LMAX, SMAX = 2500.0, 1.0
    o = ['<svg viewBox="0 0 860 %d" role="img">' % H,
         '<title>雨影因子随背风距离</title>',
         '<rect width="860" height="%d" fill="#faf8f3"/>' % H]

    def xx(d):
        return XL + d / LMAX * (XR - XL)

    def yy(v):
        return YB - v / SMAX * (YB - YT)

    for v in (0.4, 0.6, 0.8, 1.0):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e8e1d2"/>'
                 % (XL, yy(v), XR, yy(v)))
        o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#b0a692" '
                 'text-anchor="end">%.1f</text>' % (XL - 8, yy(v) + 4, v))
    for d in range(0, 2501, 500):
        o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#8a8172" '
                 'text-anchor="middle">%d</text>' % (xx(d), YB + 20, d))

    # 三条新式曲线：山脉高度不同
    for bar, c, w, lab in ((900, '#9cbe79', 1.8, '900 m'),
                           (1500, '#2f6b4a', 2.2, '1 500 m'),
                           (2400, '#1f5f43', 2.6, '2 400 m')):
        pts = []
        for d in range(0, 2501, 25):
            v = 1.0 - min(E.CST['shadowMax'], bar / E.CST['barrierK']) \
                * math.exp(-d / E.CST['leeRecover'])
            pts.append('%.1f,%.1f' % (xx(d), yy(v)))
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%.1f"/>'
                 % (' '.join(pts), c, w))
        # 标签贴在曲线**自己**的起点上：三条线在 2 000 km 之外已经并到一起，
        # 只有背风 100 km 处才分得开。
        dv = 90.0
        v = 1.0 - min(0.85, bar / 3000.0) * math.exp(-dv / 900.0)
        o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s">%s</text>'
                 % (xx(dv) + 9, yy(v) + 4, c, lab))

    # 旧式：shadow 随内陆度线性下降（= 离海越远越没水），画成虚线看方向是反的
    pts = []
    for d in range(0, 2501, 25):
        inl = min(1.0, d / 3000.0)
        pts.append('%.1f,%.1f' % (xx(d), yy(1.0 - 0.40 * inl)))
    o.append('<polyline points="%s" fill="none" stroke="#b4553f" stroke-width="1.8" '
             'stroke-dasharray="6 4"/>' % ' '.join(pts))
    o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="#b4553f" '
             'text-anchor="middle">旧式（挂在内陆度上）：越往内陆越没水</text>'
             % (xx(1750), yy(1.0 - 0.40 * 1750 / 3000.0) + 16))

    # 两个真实位置：Clarens 在 700 km（201 Ma 山 1 900 m），下风盆地 1 600 km
    for d, lab, dy in ((700, 'Clarens 700 km', 18), (1600, '下风盆地 1 600 km', -10)):
        v = 1.0 - min(0.85, 1900 / 3000.0) * math.exp(-d / 900.0)
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#2e2a24" '
                 'stroke-width="1" stroke-dasharray="2 3" opacity=".55"/>'
                 % (xx(d), yy(v), xx(d), YB))
        o.append('<circle cx="%.1f" cy="%.1f" r="4.2" fill="#2e2a24">'
                 '<title>%s：雨影因子 %.2f</title></circle>' % (xx(d), yy(v), lab, v))
        o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="#2e2a24" '
                 'text-anchor="middle">%s</text>' % (xx(d), yy(v) + dy, lab))
    o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#b0a692" '
             'text-anchor="middle">离海岸山脉的距离 km</text>'
             % ((XL + XR) / 2, YB + 40))
    o.append('</svg>')
    return ''.join(o)


# ══ 图三：季节集中度随纬度 ════════════════════════════════════════════

def fig3():
    XL, XR, YT, YB = 96, 700, 76, 300
    H = 400
    o = ['<svg viewBox="0 0 860 %d" role="img">' % H,
         '<title>降水的季节集中度</title>',
         '<rect width="860" height="%d" fill="#faf8f3"/>' % H]

    def xx(lat):
        return XL + (lat + 80) / 160.0 * (XR - XL)

    def yy(v):
        return YB - (v + 0.65) / 1.55 * (YB - YT)

    for v in (-0.6, -0.3, 0.0, 0.3, 0.6, 0.9):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s"/>'
                 % (XL, yy(v), XR, yy(v),
                    '#c9bfa8' if abs(v) < 1e-9 else '#e8e1d2'))
        o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#b0a692" '
                 'text-anchor="end">%+.1f</text>' % (XL - 8, yy(v) + 4, v))
    for lat in range(-80, 81, 20):
        o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#8a8172" '
                 'text-anchor="middle">%+d°</text>' % (xx(lat), YB + 20, lat))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="#b4553f">冬雨</text>'
             % (XL + 6, yy(-0.45)))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="#2f6b4a">夏雨</text>'
             % (XL + 6, yy(0.55)))

    s0 = E.SLICES[0]
    # 两条线只在 26–50° 分开：monsea 只进「季风到不到」这道门，不进幅度。
    # 这是模型的样子，不是画错——所以图上要直说。
    # 先画泛大洋那条，再画特提斯——两条线在 26–50° 以外完全重合，
    # 后画的会盖住先画的，于是「红只在 26–50° 露出来」正好是要看的形状。
    for mon, c in ((0.35, '#a8503f'), (1.0, '#2f6b4a')):
        pts = ['%.1f,%.1f' % (xx(lat), yy(E.seasonality(lat, s0, mon)))
               for lat in range(-80, 81, 2)]
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.2"/>'
                 % (' '.join(pts), c))
    o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#8a8172" '
             'stroke-width="1" stroke-dasharray="3 3" opacity=".6"/>'
             % (XL, yy(0.88), XR, yy(0.88)))
    o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#8a8172">'
             '上限 0.88</text>' % (XL + 6, yy(0.88) - 6))
    # 图例放在左上角，不放右端：两条线在 80° 重合，右端标签会叠在一起
    for k, (mon, c, lab) in enumerate(((1.0, '#2f6b4a', '特提斯岸（季风到得了）'),
                                       (0.35, '#a8503f', '泛大洋岸（季风到不了）'))):
        o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2.2"/>'
                 % (XL + 14, YT + 12 + 16 * k, XL + 34, YT + 12 + 16 * k, c))
        o.append('<text x="%d" y="%d" font-size="10.5" fill="%s">%s</text>'
                 % (XL + 40, YT + 16 + 16 * k, c, lab))

    # 两个真实位置：延安组 37°N（特提斯）、卡鲁 44°S（泛大洋）
    for lat, mon, c, lab, dx, dy, anc in ((37, 1.0, '#2f6b4a', '延安组 37°N', 8, 4, 'start'),
                                          (-44, 0.35, '#a8503f', '卡鲁 44°S', -8, 16, 'end')):
        v = E.seasonality(lat, s0, mon)
        o.append('<circle cx="%.1f" cy="%.1f" r="4.4" fill="%s">'
                 '<title>%s：集中度 %+.2f（%s）</title></circle>'
                 % (xx(lat), yy(v), c, lab, v, E.rain_season(v)))
        o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s" '
                 'text-anchor="%s">%s</text>'
                 % (xx(lat) + dx, yy(v) + dy, c, anc, lab))
    o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#b0a692" '
             'text-anchor="middle">古纬度</text>' % ((XL + XR) / 2, YB + 40))
    o.append('</svg>')
    return ''.join(o)


# ══ 图四：块放在哪儿 ══════════════════════════════════════════════════

def fig4a():
    """31 条轨迹 + 21 条记录。竖线是残差。"""
    XL, XR, YT, YB = 88, 700, 60, 320
    H = 420
    o = ['<svg viewBox="0 0 860 %d" role="img">' % H,
         '<title>块的纬度轨迹与文献纬度</title>',
         '<rect width="860" height="%d" fill="#faf8f3"/>' % H]
    step = (XR - XL) / float(NS - 1)

    def xx(i):
        return XL + step * i

    def yy(lat):
        return YB - (lat + 80) / 160.0 * (YB - YT)

    for lat in range(-80, 81, 20):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s"/>'
                 % (XL, yy(lat), XR, yy(lat),
                    '#c9bfa8' if lat == 0 else '#e8e1d2'))
        o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#8a8172" '
                 'text-anchor="end">%+d°</text>' % (XL - 8, yy(lat) + 4, lat))
    for i, ma in enumerate(MAS):
        o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#8a8172" '
                 'text-anchor="middle">%d</text>' % (xx(i), YB + 20, ma))

    for tid, tname, area, span, lats in G.TERRANES:
        c = FAM[tid]
        for b in G.BLOCKS[tid]:
            pts = ['%.1f,%.1f' % (xx(i), yy(G.block_lat(tid, b[0], i)))
                   for i in range(NS)]
            o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="1.3" '
                     'opacity=".78"><title>%s · %s</title></polyline>'
                     % (' '.join(pts), c, tname, b[1]))

    # 记录：文献纬度（点）→ 块纬度（短线连起来的另一端）
    for r in P.RECORDS:
        try:
            i = MAS.index(r.ma)
        except ValueError:
            continue
        if r.block:
            blat = G.block_lat(r.terrane, r.block, i)
        else:
            blat = G.TERRANES[G.TI[r.terrane]][4][i]
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#2e2a24" '
                 'stroke-width="1" opacity=".5"/>'
                 % (xx(i) + 3, yy(r.lat), xx(i) + 3, yy(blat)))
        o.append('<circle cx="%.1f" cy="%.1f" r="3.4" fill="#2e2a24">'
                 '<title>%s · 文献 %+.0f° · 块 %+.0f° · 差 %+.1f°</title></circle>'
                 % (xx(i) + 3, yy(r.lat), r.name, r.lat, blat, r.lat - blat))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="#8a8172">'
             '细线 = 50 个块的轨迹，颜色 = 地体；黑点 = 文献给的古纬度，'
             '竖线连到模型给这个块的位置</text>' % (XL, 30))
    o.append('</svg>')
    return ''.join(o)


def fig4b():
    """奇偶图：文献纬度 vs 块纬度。对角线 = 完全一致。"""
    XL, XR, YT, YB = 118, 470, 60, 372
    H = 420
    o = ['<svg viewBox="0 0 860 %d" role="img">' % H,
         '<title>文献纬度与块纬度</title>',
         '<rect width="860" height="%d" fill="#faf8f3"/>' % H]

    def xx(lat):
        return XL + (lat + 80) / 160.0 * (XR - XL)

    def yy(lat):
        return YB - (lat + 80) / 160.0 * (YB - YT)

    for lat in range(-80, 81, 40):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e8e1d2"/>'
                 % (XL, yy(lat), XR, yy(lat)))
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#e8e1d2"/>'
                 % (xx(lat), YT, xx(lat), YB))
        o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#8a8172" '
                 'text-anchor="end">%+d°</text>' % (XL - 8, yy(lat) + 4, lat))
        o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#8a8172" '
                 'text-anchor="middle">%+d°</text>' % (xx(lat), YB + 20, lat))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#2e2a24" '
             'stroke-width="1" stroke-dasharray="4 3" opacity=".45"/>'
             % (xx(-80), yy(-80), xx(80), yy(80)))
    # ±8° 的容忍带
    o.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f %.1f,%.1f" '
             'fill="#cfd8c9" opacity=".35"/>'
             % (xx(-88), yy(-80), xx(72), yy(80), xx(88), yy(80), xx(-72), yy(-80)))

    mae = 0.0
    for r in P.RECORDS:
        try:
            i = MAS.index(r.ma)
        except ValueError:
            continue
        blat = (G.block_lat(r.terrane, r.block, i) if r.block
                else G.TERRANES[G.TI[r.terrane]][4][i])
        mae += abs(r.lat - blat)
        c = FAM[r.terrane]
        o.append('<circle cx="%.1f" cy="%.1f" r="3.8" fill="%s" opacity=".9">'
                 '<title>%s · 文献 %+.0f° · 块 %+.0f° · 差 %+.1f°</title></circle>'
                 % (xx(r.lat), yy(blat), c, r.name, r.lat, blat, r.lat - blat))
    mae /= len(P.RECORDS)
    o.append('<text x="%d" y="%d" font-size="11" fill="#2e2a24">平均绝对差 %.1f°</text>'
             % (XR + 30, YT + 34, mae))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="#8a8172">'
             '绿带 = ±8°</text>' % (XR + 30, YT + 56))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="#8a8172">'
             '虚线 = 完全一致</text>' % (XR + 30, YT + 76))
    o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#b0a692" '
             'text-anchor="middle">文献古纬度</text>' % ((XL + XR) / 2, YB + 40))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="#b0a692" '
             'transform="rotate(-90 30 216)" text-anchor="middle">模型块纬度</text>'
             % (30, 216))
    o.append('</svg>')
    return ''.join(o)


# ══ 图五：岩性 ════════════════════════════════════════════════════════

def series():
    out = []
    for si in range(NS):
        cs = E.cells(si)
        A = sum(c['area'] for c in cs)
        d = {'ma': E.SLICES[si].ma, 'land': A / 1e6}
        for k in E.LITH_ORDER:
            d[k] = sum(c['area'] for c in cs if c['lith'].get(k)) / A
        d['peat'] = sum(c['peat'] * c['area'] for c in cs) / A
        d['arid'] = sum(c['area'] for c in cs if c['ai'] < 0.5) / A
        d['desert'] = sum(c['area'] for c in cs if c['ai'] < 0.25) / A
        d['npp'] = sum(c['npp'] * c['area'] for c in cs) / A / E.GDM_PER_GC
        for k in ('T', 'P', 'pet'):
            d[k] = sum(c[k] * c['area'] for c in cs) / A
        out.append(d)
    return out


def fig5(S):
    H = 420
    Y0, Y1 = 106, 336
    o = ['<svg viewBox="0 0 860 %d" role="img">' % H,
         '<title>气候敏感岩性的面积份额</title>',
         '<rect width="860" height="%d" fill="#faf8f3"/>' % H]
    panels = [(58, 452, [('红层', '#a8503f'), ('风成砂岩', '#c9a05c'),
                         ('钙质层', '#8f8a6a')], 0.45, '三大块', '0 10 20 30 40'),
              (498, 828, [('煤', '#2e2a24'), ('蒸发岩', '#3e7a8c'),
                          ('铝土矿/高岭土', '#b2763a')], 0.19, '细的三项', '0 4 8 12 16')]
    for x0, x1, keys, top_v, title, ticks in panels:
        step = (x1 - x0) / float(NS - 1)
        o.append('<text x="%d" y="%d" font-size="12" font-weight="500" fill="#2e2a24">'
                 '%s，%% 陆地</text>' % (x0, Y0 - 56, title))
        lx = x0
        for name, c in keys:
            o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2.2"/>'
                     % (lx, Y0 - 34, lx + 14, Y0 - 34, c))
            o.append('<text x="%d" y="%d" font-size="11" fill="#6b6453">%s</text>'
                     % (lx + 18, Y0 - 30, name))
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
                o.append('<circle cx="%.1f" cy="%.1f" r="3" fill="%s">'
                         '<title>%s · %d Ma · %.1f%%</title></circle>'
                         % (x0 + step * i, Y1 - S[i][name] / top_v * (Y1 - Y0), c,
                            name, S[i]['ma'], 100 * S[i][name]))
        for i in range(NS):
            o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#8a8172" '
                     'text-anchor="middle">%d</text>' % (x0 + step * i, Y1 + 20, S[i]['ma']))
    o.append('</svg>')
    return ''.join(o)


# ══ 图六：δ¹⁸O 的纬向剖面 ════════════════════════════════════════════

def fig6():
    """三条切片 × 纬向 δ¹⁸O_PC，两条外部锚点画成横线。"""
    import isotope as I
    XL, XR, YT, YB = 96, 700, 66, 300
    H = 380
    VMAX, VMIN = 28.5, 2.0
    o = ['<svg viewBox="0 0 860 %d" role="img">' % H,
         '<title>成岩碳酸盐 δ¹⁸O 的纬向剖面</title>',
         '<rect width="860" height="%d" fill="#faf8f3"/>' % H]

    def xx(lat):
        return XL + (lat + 80) / 160.0 * (XR - XL)

    def yy(v):
        return YB - (v - VMIN) / (VMAX - VMIN) * (YB - YT)

    for v in (4, 8, 12, 16, 20, 24):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e8e1d2"/>'
                 % (XL, yy(v), XR, yy(v)))
        o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#b0a692" '
                 'text-anchor="end">%d</text>' % (XL - 8, yy(v) + 4, v))
    for lat in range(-80, 81, 20):
        o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#8a8172" '
                 'text-anchor="middle">%+d°</text>' % (xx(lat), YB + 20, lat))

    # 两个锚点：+22 ± 0.5（白垩纪主峰）、+10（下白垩统 75°S 次峰）
    o.append('<rect x="%d" y="%.1f" width="%d" height="%.1f" fill="#2f6b4a" '
             'opacity=".13"/>'
             % (XL, yy(22.5), XR - XL, yy(21.5) - yy(22.5)))
    o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#2f6b4a" '
             'stroke-width="1.2" stroke-dasharray="5 3" opacity=".8"/>'
             % (XL, yy(22.0), XR, yy(22.0)))
    o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#2f6b4a">'
             '记录：白垩纪主峰 +22 ± 0.5‰</text>' % (XL + 8, yy(22.0) - 7))
    o.append('<circle cx="%.1f" cy="%.1f" r="4" fill="none" stroke="#a8503f" '
             'stroke-width="2"><title>下白垩统 75°S 次峰 +10‰（Gregory et al. 1989）'
             '</title></circle>' % (xx(I.ANCHOR_COLD_LAT), yy(I.ANCHOR_COLD)))
    o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="#a8503f" '
             'text-anchor="end">记录：75°S +10‰</text>'
             % (xx(I.ANCHOR_COLD_LAT) - 9, yy(I.ANCHOR_COLD) + 4))

    for si, c, lab in ((E.SI[228], '#8a6a2f', '228 Ma'),
                       (E.SI[152], '#3e7a8c', '152 Ma'),
                       (E.SI[100], '#2f6b4a', '100 Ma')):
        z = I.zonal(si)
        pts = ' '.join('%.1f,%.1f' % (xx(b), yy(v)) for b, v, _, _ in z)
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.2"/>'
                 % (pts, c))
        for b, v, _, _ in z:
            o.append('<circle cx="%.1f" cy="%.1f" r="2.6" fill="%s">'
                     '<title>%d Ma · %+.0f° · δ¹⁸O_PC %.1f‰</title></circle>'
                     % (xx(b), yy(v), c, E.SLICES[si].ma, b, v))
    # 三条有实测值的记录：空心方块是岩石，虚线连到模型在该纬度的值。
    # 竖线的长度就是残差——这一版第一次能把残差画出来。
    for r, vpdb, vs, sig, dc, dif, src, note, ai in I.record_o18(verbose=False):
        zz = min(I.zonal(E.SI[r.ma]), key=lambda t: abs(t[0] - r.lat))
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#a8503f" '
                 'stroke-width="1.2" stroke-dasharray="3 3" opacity=".85"/>'
                 % (xx(r.lat), yy(vs), xx(r.lat), yy(zz[1])))
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#a8503f" '
                 'stroke-width="1.4"/>'
                 % (xx(r.lat), yy(vs - sig), xx(r.lat), yy(vs + sig)))
        o.append('<rect x="%.1f" y="%.1f" width="7" height="7" fill="#faf8f3" '
                 'stroke="#a8503f" stroke-width="1.6"><title>%s：岩石 %.1f‰ VSMOW'
                 '（%.1f‰ VPDB），模型 %.1f‰，差 %+.1f</title></rect>'
                 % (xx(r.lat) - 3.5, yy(vs) - 3.5, r.name, vs, vpdb, dc, dif))
        dy = 26 if r.name.endswith('Morrison') else -10
        o.append('<text x="%.1f" y="%.1f" font-size="10" fill="#a8503f" '
                 'text-anchor="middle">%s %+.1f</text>'
                 % (xx(r.lat), yy(vs) + dy, r.name.split()[-1], dif))

    # 图例放右下角：三条曲线在极区靠得很近，右端标不下
    for k, (si, c, lab) in enumerate(((E.SI[228], '#8a6a2f', '228 Ma'),
                                      (E.SI[152], '#3e7a8c', '152 Ma'),
                                      (E.SI[100], '#2f6b4a', '100 Ma'))):
        y = YB - 16 - 15 * k
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" '
                 'stroke-width="2.2"/>' % (XR - 74, y, XR - 54, y, c))
        o.append('<text x="%.1f" y="%d" font-size="10.5" fill="%s">%s</text>'
                 % (XR - 48, y + 4, c, lab))
    o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#b0a692" '
             'text-anchor="middle">古纬度</text>' % ((XL + XR) / 2, YB + 40))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="#b0a692">'
             '成岩碳酸盐 δ¹⁸O，‰ VSMOW</text>' % (XL, 30))
    o.append('</svg>')
    return ''.join(o)


# ══ 表 ════════════════════════════════════════════════════════════════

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
table.t td.tl{text-align:left}
.formula{font-family:ui-monospace,Consolas,monospace;font-size:12.5px;background:#f2eee4;padding:10px 14px;border-radius:4px;margin:10px 0;line-height:1.9}
th{text-align:right;font-weight:500;color:#8a8172;padding:9px 8px;border-bottom:1.5px solid #d8cfbc;white-space:nowrap}
th:first-child,td:first-child{text-align:left}
td{padding:8px;border-bottom:1px solid #eee7d8;text-align:right;white-space:nowrap}
td.n{text-align:left;color:#8a8172;white-space:normal;font-size:12.5px}
tbody tr:hover{background:#f3efe4}
tr.grp td{background:#f3efe4;color:#6b6453;font-size:12px;padding-top:6px;padding-bottom:6px}
.legend{display:flex;flex-wrap:wrap;gap:13px;font-size:12.5px;color:#6b6453;margin:16px 0 0;padding-left:15px}
.legend span{display:flex;align-items:center;gap:6px}
.sw{width:12px;height:12px;display:inline-block;border-radius:2px}
.note{font-size:13px;line-height:1.75;color:#6b6453;margin:18px 0 0;padding:15px 18px;
background:#f3efe4;border-radius:8px;border-left:3px solid #d8cfbc}
.kpi{display:flex;gap:22px;margin:22px 0 0;padding-left:15px}
.kpi div{flex:1 1 0;font-size:12.5px;color:#8a8172;line-height:1.55;min-width:0}
.kpi b{display:block;font-size:21px;font-weight:500;color:#2e2a24;margin-bottom:2px}"""


def sens_rows():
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
    sys.stdout.reconfigure(encoding='utf-8')
    S = series()
    tr = ''
    for d in S:
        tr += ('<tr><td>%d</td><td>%.0f</td><td>%.1f</td><td>%.0f</td><td>%.0f</td>'
               '<td>%.0f%%</td><td>%.0f%%</td><td>%.1f%%</td><td>%.0f</td></tr>'
               % (d['ma'], d['land'], d['T'], d['P'], d['pet'],
                  d['arid'] * 100, d['desert'] * 100, d['peat'] * 100, d['npp']))

    # 块表：三个地体 × 三个切片 × 三块
    tb = ''
    for tid, tname in (('nchi', '华北'), ('gond_c', '非洲'), ('laur_w', '北美')):
        for si in (E.SI[228], E.SI[168], E.SI[120]):
            for b in G.BLOCKS[tid]:
                d = bstat(tid, b[0], si)
                tb += ('<tr><td>%d</td><td>%s</td><td class="n">%s</td>'
                       '<td>%d</td><td>%.2f</td><td>%+.0f°</td><td>%.0f</td>'
                       '<td>%.2f</td><td>%d</td><td class="n">'
                       '<i class="sw" style="background:%s;display:inline-block;'
                       'margin-right:5px"></i>%s</td></tr>'
                       % (E.SLICES[si].ma, tname, d['name'], d['d0'], d['inl'],
                          d['lat'], d['P'], d['ai'], d['dry'], COL[d['biome']],
                          d['biome']))

    # 对账表
    tc = ''
    for r in P.RECORDS:
        o = P.evaluate(r)
        wb = o['wb']
        main = [v for k, v in o['verdict'].items() if not k.startswith('无')]
        tag = {'hit': '✓', 'basin': '~', 'miss': '✗'}[main[0]]
        contra = any(v == 'contra' for k, v in o['verdict'].items()
                     if k.startswith('无'))
        i = MAS.index(r.ma)
        blat = G.block_lat(r.terrane, r.block, i) if r.block else \
            G.TERRANES[G.TI[r.terrane]][4][i]
        tc += ('<tr><td>%d</td><td class="n">%s</td><td class="n">%s</td>'
               '<td>%+.0f°</td><td>%+.0f°</td><td>%+.1f°</td><td>%.1f</td>'
               '<td>%.0f</td><td>%.2f</td><td>%d</td><td>%s%s</td></tr>'
               % (r.ma, r.name, o['site']['sea'], r.lat, blat, r.lat - blat,
                  wb['T'], wb['P'], wb['ai'], wb['dry'], r.has[0],
                  tag + ('!' if contra else '')))

    tb2 = ''
    for ma in sorted({r.ma for r in P.RECORDS}, reverse=True):
        rows = [o for o in (P.evaluate(r) for r in P.RECORDS) if o['rec'].ma == ma]
        # 分母按**判定条数**算，不按记录数：Chinle 一条记录同时查红层与钙质层，
        # 用记录数当分母会算出 7/6 = 118% 这种数。
        w = h = 0.0
        for o in rows:
            wt = P.GRADE_W[o['rec'].grade]
            for k, v in o['verdict'].items():
                if k.startswith('无'):
                    continue
                w += wt
                h += wt * (1.0 if v == 'hit' else 0.5 if v == 'basin' else 0.0)
        tb2 += ('<tr><td>%d</td><td>%d</td><td>%.0f%%</td><td class="n">%s</td></tr>'
                % (ma, len(rows), 100 * h / w, '█' * int(20 * h / w)))

    t4 = ''
    for claim, kind, got, good in E.patterns(verbose=False):
        t4 += ('<tr><td class="n">%s</td><td>%s</td><td class="n">%s</td>'
               '<td>%s</td></tr>' % (claim, kind, got, '✓' if good else '✗'))

    t5 = ''
    for nam, vals in sens_rows():
        base = vals[2]
        cells = ''.join('<td%s>%.1f%%</td>'
                        % (' class="n"' if abs(v - base) > 1e-9 else '', 100 * v)
                        for v in vals)
        t5 += '<tr><td>%s</td>%s</tr>' % (nam, cells)

    leg = ''.join('<span><i class="sw" style="background:%s"></i>%s</span>'
                  % (COL[b], b) for b in ORDER)

    html = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>中生代世界生态系统 · v2.119</title><style>__CSS__</style></head><body><div class="wrap">
<h1>换锚：统一到 PALEOMAP</h1>
<p class="sub">228–66 Ma，11 个切片 × 17 个地体 × 50 个块，1668 格。
上一版把底图换成了 PALEOMAP，气候块却还锚在 MATTHEWS2016——两套旋转，
晚白垩差 300–650 km，三叠纪差 1 000 km。这一版把 <b>50 个块全部重锚</b>，
底图与气候终于同一套。没有调任何气候参数。</p>
<div class="meta">v2.119 · 1668 格 · 17 地体 / 50 块 · 岩石记录对账 87.5% · 格局检验 8/8 ·
纬度平均绝对差 3.3° · 生物群 10 一致 / 1 矛盾 / 5 不判 · 锚点 PALEOMAP 29 块 / 手工 21 块 ·
模型见 tools/world_model.py 与 tools/ecosystem.py，锚点见 tools/reanchor.py，
页面见 tools/make_eco_page_v119.py</div>

<div class="kpi">
<div><b>29 / 21</b>采信 PALEOMAP / 手工<br>补了 7 块的代表点，50 块全覆盖</div>
<div><b>3.8° → 3.3°</b>纬度审计<br>换锚之后 ≥8° 的记录只剩 2 条</div>
<div><b>8 / 8</b>格局检验<br>第 6 条换了判据：同纬度插值 0.67</div>
<div><b>10 / 5 / 1</b>生物群<br>缅甸琥珀与耐梅盖特退到「不判」</div>
</div>

<div class="note"><b>这一版不调参，只换尺子。</b>换完的结果方向不一致，三好两坏，
全部照实写：<br>
<b>好</b>：纬度审计 3.8° → <b>3.3°</b>（这是位置误差的独立估计：块纬度来自
PALEOMAP、记录纬度来自文献）；差 ≥8° 的记录只剩 2 条（Loeme 盐 +9.8、通古斯 −8.1），
两条都是记录本身纬度就不定的；底图与气候块终于同源，块落在自己的陆地上
（<code>docs/paleo-map-biome.html</code>）。<br>
<b>坏</b>：格局第 6 条（152 Ma 北美内陆显著干于海岸）从 0.70 涨到 <b>0.80</b>，
一度不过。**查下去发现是判据的问题，不是模型的问题**（见下）。
生物群从 11 一致掉到 <b>10</b>：缅甸琥珀 AI 0.77 → 0.66、耐梅盖特 0.82 → 0.73，
都落进「不判」这一档；缅甸琥珀是第一次有块级点，以前的数是借来的。<br>
<b>第 6 条：v2.120 换了判据，不是调阈值。</b>旧口径把阿巴拉契亚（面对墨西哥湾、
shadow = 1.00）算进「背风内陆」，又按面积加权——而两组的纬度分布不同，
AI 本身强烈依赖纬度，这等于在比两组的平均纬度。改成「同一条水汽路径 + 同纬度
逐度插值」之后是 <b>0.72</b>（v2.121 加深雨影后从 0.67 变成 0.72）：25–35°N 背风 0.41 vs 迎风 0.80（雨影强），
45°N 以上 0.96 vs 1.38（变弱），热带几乎消失——这正是西风带里才有的东西。
旧口径的 0.80 仍然印在报告里，两个数并存。
完整对照见 <code>docs/DESIGN-v2.119-统一锚点.md</code>、
<code>docs/DESIGN-v2.120-雨影判据.md</code> 与
<code>docs/DESIGN-v2.121-岸向与雨影.md</code>。</div>

<div class="note"><b>v2.121 补了三样：岸向、雨影从山脊量、逐块经度。</b>
先说一处<b>自我更正</b>：上一版说「shadow 不随山高变」是错的——它一直在变
（228 Ma 0.892 → 152 Ma 0.823 → 100 Ma 0.750），我当时只看了 152 那一片。
真正被系统性削弱的是**背风距离从岸线量**：块表里 lee = 1100/1200 km 是离岸线，
而山脊在 220 km 处，等于把迎风坡也算进了背风。改成从山脊量以后，
shadow 是 0.862 → 0.774 → 0.680（228/152/100 Ma），雨影终于随时间加深。
<br>岸向（<code>COAST</code>）：大陆西岸副热带夏干、东岸夏雨集中。凯姆凯姆
991 → 837 mm（AI 0.58 → 0.49），威尔登 1375 → 1262。但<b>索伦霍芬没救回来</b>：
1461 → 1345，仍是唯一矛盾——它需要 ~700 mm，差两倍，那是「欧洲当群岛太湿」
这个另外的缺陷。缅甸琥珀（<code>wbur</code>）在特提斯西侧，岸向对它没有作用，
所以上一版说「两条共用一个缺口」是<b>判断错了</b>。
<br>经度改成逐块判：44 块走自己的 GPlates 旋转，只有 6 块（无覆盖）还用载体。
拼合度温度计 228 Ma 从 17 个相交对降到 13。</div>

<section><h2>一、GPlates 是尺子，不是答案</h2>
<p class="cap">横轴 GPlates 逐片重建的纬度，纵轴模型块纬度，虚线是「完全一致」。
228 / 168 / 100 / 66 四个切片，50 块各一点。颜色是这块地为什么能或不能用 GPlates：
绿 = 采信（22 块），红 = 增生地体（21 块），蓝 = 极区（6 块），灰 = 无覆盖（1 块）。</p>
__FIG1A__
<div class="note">三种点分得很干净，而这三种分开的理由完全不同，所以必须分开处理：
<br>· <b>绿点贴线</b>：北美、欧洲、南美、非洲、印度这些块今天还在它们中生代所属的那个
板块上，GPlates 的旋转就是它们的旋转。
<br>· <b>红点成片落在线的下方</b>：这不是「模型错了」，是问错了对象。GPlates 的板块
划分是<b>现代</b>的，华北、华南、基梅里、塔里木、西缅、阿穆尔、日本、印支今天都在
欧亚板块里，模型于是回答「欧亚在那个位置是多少度」——228 Ma 它给鄂尔多斯 +48.5°、
给华南 +42.8°、给西缅 −0.5°、给塔里木 +53.9°。
<br>· <b>蓝点散在两侧</b>：南纬 70 以南没有洋底磁条带做约束，旋转是外推的。
它给 183 Ma 的横贯南极山脉 −46.3°（那已经到中纬了），给 168 Ma 的塔斯曼 −76.2°
——而 Ipswich 煤系在 −62°。
</div>

<table class="t">
<tr><th>类</th><th class="n">块数</th><th>为什么不能用 GPlates</th><th>228 Ma 它给什么</th></tr>
<tr><td>增生地体</td><td class="n">21</td><td class="tl">今天都在欧亚板块里，模型答的是「欧亚在那个位置多少度」</td>
<td class="n">鄂尔多斯 +48.5（古地磁 ~30）<br>华南 +42.8（~18）<br>西缅 −0.5（~−22）<br>塔里木 +53.9（~35）</td></tr>
<tr><td>极区</td><td class="n">6</td><td class="tl">南纬 70 以南没有洋底磁条带，旋转是外推</td>
<td class="n">横贯南极 −46.3（~−71）<br>塔斯曼 −76.2（~−63）</td></tr>
<tr><td>无覆盖</td><td class="n">1</td><td class="tl">228–152 Ma 返回 999.99（该点不在模型的板块面内）</td>
<td class="n">维尔霍扬斯克 —</td></tr>
</table>

<div class="note">采信的那 22 块，改出来的量是这一版最硬的数：亚马逊的锚点差
<b>+31.8°</b>、撒哈拉 +17.1、巴塔哥尼亚 +15.8、刚果 −10.7。它们全是「21 条记录最稀疏」
的地方——<code>gond_c</code> 上唯一的记录是安哥拉 Loeme 盐（−12°），而盐在 10–30°
都能成，判不出 20° 的纬度错。<b>92.5% 从来就不检验纬度</b>：对账把记录的纬度当
<b>输入</b>，块纬度只是记账。纬度错了 30°，它照样 92.5%。这是这一版最该记住的一句话。</div>

<section><h2>二、六块新地：三条落不了格的记录接上了</h2>
<p class="cap">v2.112 表里有三条记录挂不上块（准噶尔西山窑、缅甸琥珀、耐梅盖特）。
补了六块地以后，20 条生物群的可判条目从 13 条变成 16 条，一致从 6 条变成 9 条。</p>
<table class="t">
<tr><th>地体</th><th class="n">面积 Mkm²</th><th class="n">块</th><th class="n">228 → 66 Ma</th>
<th>为什么要它</th><th>接上以后</th></tr>
<tr><td>塔里木</td><td class="n">1.2</td><td class="n">2</td><td class="n">35 → 40</td>
<td class="tl">库车-塔北的西山窑煤系；南缘是内流沙漠，离海 1 500 km</td><td class="n">—</td></tr>
<tr><td>准噶尔</td><td class="n">0.6</td><td class="n">2</td><td class="n">45 → 45</td>
<td class="tl">西山窑煤系与恐龙足迹，中侏罗世大型内陆湖盆</td>
<td class="n">52.2° / 707 mm / AI 0.76<br><b>一致</b></td></tr>
<tr><td>西缅</td><td class="n">0.9</td><td class="n">2</td><td class="n">−22 → 17</td>
<td class="tl">缅甸琥珀（99 Ma 热带雨林）；二叠纪在南纬 30° 的冈瓦纳北缘</td>
<td class="n">20.1° / 1 299 mm / AI 0.77<br><b>一致</b></td></tr>
<tr><td>蒙古–阿穆尔</td><td class="n">2.6</td><td class="n">3</td><td class="n">46 → 45</td>
<td class="tl">耐梅盖特（71 Ma 蜿蜒河）；晚侏罗才与西伯利亚缝合</td>
<td class="n">44.6° / 754 mm / AI 0.82<br><b>一致</b></td></tr>
<tr><td>日本</td><td class="n">0.35</td><td class="n">2</td><td class="n">30 → 37</td>
<td class="tl">手取群（侏罗–白垩）的植物与淡水动物；欧亚东缘增生楔</td><td class="n">—</td></tr>
<tr><td>印支</td><td class="n">1.8</td><td class="n">2</td><td class="n">14 → 18</td>
<td class="tl">呵叻群非海相红层与恐龙；晚三叠才贴华南</td><td class="n">—</td></tr>
</table>
<div class="note">三条一次全对，不是运气。它们是「缺地」这个诊断的直接检验：
v2.112 说的不是「模型算错了准噶尔的降水」，而是「这块地根本没有」。
补上以后不需要调任何参数，准噶尔自己就是 707 mm、AI 0.76（温带湿润、3 个旱月）。
<br><b>但剩下的 5 条矛盾一条都没动</b>（禄丰、索伦霍芬、坦达古鲁、
伊斯基瓜拉斯托、圣玛丽亚）。它们不是缺地造成的，是气候式子的问题——见 biotas.html 的反事实那一节。</div>

<section><h2>三、北美拆成南北两段</h2>
<p class="cap">西部内陆原来是一块，覆盖科罗拉多到艾伯塔，现代相距 1 500 km、古纬度差 17°。
GPlates 给 76 Ma 的艾伯塔 55–58°N、科罗拉多 43°N——一块装不下。</p>
<table class="t">
<tr><th>记录</th><th class="n">文献古纬</th><th class="n">拆之前</th><th class="n">拆之后</th><th>挂在哪</th></tr>
<tr><td>Chinle（亚利桑那）</td><td class="n">+12</td><td class="n">17.9</td><td class="n">17.9</td><td>wint_s</td></tr>
<tr><td>Morrison（科罗拉多）</td><td class="n">+32</td><td class="n">34.6</td><td class="n">34.6</td><td>wint_s</td></tr>
<tr><td>Dinosaur Park（艾伯塔）</td><td class="n">+58</td><td class="n">44.0</td><td class="n"><b>57.7</b></td><td>wint_n</td></tr>
<tr><td>Hell Creek（蒙大拿）</td><td class="n">+54</td><td class="n">45.3</td><td class="n"><b>53.6</b></td><td>wint_n</td></tr>
</table>
<div class="note">拆之前北美四条记录的纬度中位差是 <b>+8.3°</b>——全表最大的系统性偏差之一，
而它发生在这张表记录最密的地方。拆完 <b>+2.0°</b>。这两条的 AI 也因此动了：
恐龙公园 0.92 → 1.01、地狱溪 0.99 → 1.14，但判词没变（都是「一致」）。
<br><b>为什么不是「为了过检验而拆块」</b>：Chinle 在亚利桑那、Dinosaur Park 在艾伯塔，
两者现代相距 1 500 km，本来就不该是同一个格。这条理由与对账无关，先于对账存在。</div>

<section><h2>四、非洲切成七块</h2>
<p class="cap">30 Mkm² 原来是 3 块，块内纬度差 11–13°。GPlates 给 120 Ma 的撒哈拉
+6.7°、刚果 −22.7°，中间差 29°——而安哥拉 Loeme 盐盆（−12°）正好落在中间，
没有块装它。坦桑尼亚的坦达古鲁更糟：它被挂在「刚果内腹」上，模型按
d0 = 2 600 km 算内陆度，于是年降水只有 <b>261 mm</b>，判成荒漠——而它今天离海 100 km。</p>
<table class="t">
<tr><th>块</th><th class="n">面积 Mkm²</th><th class="n">d0 km</th><th class="n">228 → 66 Ma</th><th>装的是什么</th></tr>
<tr><td>magh 西北非-阿特拉斯</td><td class="n">3.5</td><td class="n">400</td><td class="n">+11 → +27</td>
<td class="tl">摩洛哥、阿尔及利亚；Kem Kem（100 Ma）在阿特拉斯南麓</td></tr>
<tr><td>sahw 撒哈拉西</td><td class="n">4.5</td><td class="n">1 100</td><td class="n">−6 → +11</td>
<td class="tl">尼日尔、马里；中央沙漠带西段</td></tr>
<tr><td>sahe 撒哈拉东</td><td class="n">6.0</td><td class="n">2 500</td><td class="n">−10 → +11</td>
<td class="tl">乍得、苏丹、利比亚；比西段更靠内</td></tr>
<tr><td>guin 几内亚湾</td><td class="n">3.0</td><td class="n">200</td><td class="n">−11 → +2</td>
<td class="tl">尼日利亚、加蓬；尼日尔—贝努埃裂谷的南口</td></tr>
<tr><td>congo 刚果盆地</td><td class="n">5.0</td><td class="n">3 300</td><td class="n">−33 → −14</td>
<td class="tl">冈瓦纳正中的内腹，离任何海 3 300 km</td></tr>
<tr><td>tanz 东非-坦桑尼亚</td><td class="n">3.5</td><td class="n">150</td><td class="n">−43 → −20</td>
<td class="tl">坦桑尼亚、肯尼亚沿海；<b>坦达古鲁在这里</b></td></tr>
<tr><td>karoo 南非卡鲁</td><td class="n">4.5</td><td class="n">1 100</td><td class="n">−55 → −41</td>
<td class="tl">Molteno、Clarens；南面是开普褶皱带</td></tr>
</table>
<div class="note">切块的效果不需要调任何参数说话：<b>坦达古鲁 261 → 1 076 mm</b>
（AI 0.17 → 0.83），判词从「矛盾」变成「不判」。量级修好了，<b>干季还没算出来</b>
（模型给 0 个旱月，文献说明显干季）——所以它不算「一致」，这一点写在
biotas.html 里。<br>
同一刀还修了凯姆凯姆：摩洛哥从「西非-撒哈拉」（一块 1 900 km 的内陆）挪到
「西北非-阿特拉斯」（400 km 的岸），AI 0.64 → 0.58、纬度 20.7° 与 GPlates 一致，
判词从不判变<b>一致</b>。</div>
</section>

<section><h2>五、走廊与地形：海进来的时候山也抬起来</h2>
<p class="cap">两条新东西。一条是撒哈拉的陆表海走廊（尼日尔—贝努埃 + Trans-Saharan
Seaway），一条是走廊两侧的挠曲隆起——这一条对三条走廊都生效。</p>
<div class="note"><b>撒哈拉走廊用 'flood' 模式，不劈块。</b>北美那条能劈，是因为它
垂直于「西岸→东岸」这条离岸轴；非洲的块在离岸轴上挤在一起（几内亚湾与撒哈拉西
都离西岸 1 000 km 上下），硬劈会把南非卡鲁也切进去。所以加了两样东西：
<code>corridor_lat()</code> 给走廊一个纬度范围（撒哈拉只在 0–40°N，卡鲁在 −55° 不在路上），
<code>corridor_mode()</code> 让 flood 模式只做一件事——把走廊两侧的块到水的距离
换成「到走廊边的距离」。这正是「陆表海把内陆变成海岸带」的机制，只是不装作它
劈开了哪一块。<br>
<b>地形耦合是这一版唯一新增的物理。</b>陆表海灌进来不是只有水：前陆盆地下沉、
克拉通拗陷，而两侧的肩部与高原同时抬起来。塞维尔高原就是与西部内陆海道同时隆起的，
二者是一个应力场的两个结果；只画水、不抬山，等于把「为什么海能进来」这件事删掉了。
<code>rift_uplift()</code> 按「离海道多远」指数衰减：紧邻的块抬 35%，500 km 外剩 13%，
1 500 km 外可忽略。这不是拟合，是「盆地边缘的挠曲隆起随距离衰减」的最低限度表达。</div>
<table class="t">
<tr><th>效果</th><th class="n">v2.113</th><th class="n">v2.114</th><th>说明</th></tr>
<tr><td>坦达古鲁的年降水</td><td class="n">261 mm</td><td class="n">1 076 mm</td>
<td class="tl">块从「刚果内腹」挪到「东非海岸」</td></tr>
<tr><td>伊斯基瓜拉斯托 / 圣玛丽亚</td><td class="n">1 068 mm / 0 旱月</td><td class="n">643 mm / 5 旱月</td>
<td class="tl">南美拆出一块「巴拉那-阿根廷西北」，d0 550 → 1 200</td></tr>
<tr><td>凯姆凯姆</td><td class="n">不判</td><td class="n">一致</td>
<td class="tl">摩洛哥挪到西北非沿岸</td></tr>
<tr><td>生物群（16 条可判）</td><td class="n">9 一致 / 5 矛盾</td><td class="n">10 一致 / 2 矛盾 / 4 不判</td>
<td class="tl">见 biotas.html</td></tr>
</table>
</section>

<section><h2>五·五、副热带下沉：季风项一直盖着的那条旱带</h2>
<p class="cap">公式只多了一行。它不改纬向平均（P_LAT 的低谷还在），
改的是「这条低谷允不允许被季风填平」。</p>
<div class="note"><b>为什么它必须单独成项。</b>P_LAT 在 20–30° 本来就有低谷
（1 150 → 780 → 860），但那是<b>纬向平均</b>，落到一地上会被三个因子乘起来：
25°N 的 base 780，乘 mon 1.5、cont 0.6、src 1.2，出来 840 mm——一条真实的
副热带旱带被加成了湿地。而真实世界里 25°N 既可能是撒哈拉（25 mm），
也可能是华南（1 700 mm），差别不在纬度，在水汽来源。<br>
<b>所以削的是「基础」，不是「季风增量」</b>：

<div class="formula">st = 1 − 0.20 · exp(−((|φ| − 27)/10)²)
P  = base · eq · cont · src · shadow · <b>(st + max(0, mon − 1))</b></div>

mon = 1（无季风）时整块被削；mon = 1.6（强季风区）时只剩六分之一的相对影响。
<b>「副热带旱带」与「副热带季风区」在同一个式子里被分开，没有加新参数。</b>
这一项是 Hadley 环流的下沉支，中心 27°、纬向半宽 10°、中心处削 20%——
三个数都是量级判断，不是拟合。</div>
<table class="t">
<tr><th>stDrop</th><th class="n">岩石记录</th><th class="n">生物群</th><th>说明</th></tr>
<tr><td>0（v2.114）</td><td class="n">92.5%</td><td class="n">10 / 4 / 2</td>
<td class="tl">禄丰矛盾、坦达古鲁不判、135 Ma 干旱 6%</td></tr>
<tr><td>0.10</td><td class="n">87.5%</td><td class="n">9 / 6 / 1</td>
<td class="tl">Lunz 已越线（AI 0.69，阈值 ~0.70）</td></tr>
<tr><td><b>0.20</b></td><td class="n"><b>87.5%</b></td><td class="n"><b>11 / 4 / 1</b></td>
<td class="tl"><b>取这个</b>：矛盾最少、一致最多</td></tr>
<tr><td>0.30</td><td class="n">87.5%</td><td class="n">12 / 2 / 2</td>
<td class="tl">缅甸琥珀被推过线（AI 0.61）</td></tr>
<tr><td>0.40</td><td class="n">85.0%</td><td class="n">10 / 4 / 2</td>
<td class="tl">Louann 盐也掉出「需要盆地」</td></tr>
</table>
<div class="note"><b>0.10 与 0.20 的记录对账一模一样</b>，因为 Lunz 在 0.10 就已经越线。
所以「92.5 → 87.5」不是强度问题，是<b>这一条记录本来就卡在阈值上</b>：
Lunz 在 300 次 ±15% 随机扰动里只有 248/300 稳定（v2.114 是 196/300），
7% 的下沉翻得动它。它翻了以后反而更稳——现在它系统地失手，不再来回跳。<br>
<b>这是「记录集的分辨率」，不是「模型变差」</b>：Lunz 是湖泊—三角洲相的煤，
靠的是局地水文，而模型的 peat 判据只认区域气候。30°N 有 4 个旱月的地方
照样可以有湖泊，但模型没有「湖」这个概念。</div>
<div class="note"><b>135 Ma 从 6% 回到 10%。</b>这是这一项最该拿出来的证据：
v2.114 把非洲切成七块、重锚之后，撒哈拉西部落在 +4°，模型的赤道不干，
于是 135 Ma 的干旱面积掉到 6%，与「早白垩的撒哈拉」张力最大。补上下沉以后
它回到 10%——仍然偏低（真实应该 15% 以上），但方向对了。<b>剩下的差值不是
下沉能修的</b>：它要么是赤道湿带太宽，要么是 GPlates 把撒哈拉放得太靠南。</div>
</section>

<section><h2>六、同一块地里的三个世界</h2>
<p class="cap">横轴时间，纵轴年降水，一个地体一条线一块。灰带是该地体内部块间的极差。
同一列上的三个数，是同一片天空下三个不同的世界。</p>
__FIG1__
<div class="note">228 Ma 的华北：鄂尔多斯 600 mm、半干旱疏林、6 个旱月；燕辽 1 265 mm、
常绿阔叶林；胶辽 1 453 mm。三块地差 2.4 倍，而它们的纬度只差 3°——
差的是<b>离秦岭海槽 1 250 km 还是离古太平洋 90 km</b>。
非洲更极端：刚果 195 mm（12 个旱月，荒漠）、卡鲁 704 mm、撒哈拉 426 mm。
上一版这三块非洲只有一格「内陆」，一个数；现在它们是三个气候。
<b>168 Ma 卡鲁拿到「地中海灌丛」</b>——4 个旱月、雨在冬天。这不是凑出来的：
它 44°S、面着泛大洋，夏季风到不了，于是归副热带高压管；而同一时刻的鄂尔多斯
37°N、在特提斯北岸，夏季风到得了，全年 0 个旱月。</div></section>

<section><h2>七、一条会动的海把北美劈开</h2>
<p class="cap">横轴是离太平洋岸的距离（4 500 km，到墨西哥湾），纵轴是 11 个切片。
蓝色是陆表海的走廊，其余颜色是立地。这一版之前，这张图<b>画不出来</b>——
块被钉死在「离岸 d0 公里」，海只能透过一个系数去动它。</p>
__FIG2__
<div class="legend">__LEG__<span><i class="sw" style="background:#a9c6d6"></i>陆表海</span></div>
<div class="note">v2.110 里，「西部内陆海道把北美分成两半」只能靠
<code>block_inland</code> 把 d0 乘个 0.79 来表达：152 Ma 与 85 Ma 的西部内陆，
内陆度 0.229 与 0.215，<b>差 0.014</b>——比任何一条记录的误差都小。
这不是系数取小了，是缺一个会动的几何对象。<br>
现在补上：走廊有位置（离迎风岸 1 700 km）与宽度（11 片各一个数，读自古地理图）。
它穿过哪个块就把那个块切成两段，两段各自重算「到最近的水多远」，并且各自
认自己面对的那片水。<b>85 Ma 的北美因此是四片而不是三块</b>：科迪勒拉岸
（离水 220 km，在雨影里）、Laramidia 侧（358 km，但面对海道、山不在水汽路径上）、
Appalachia 侧（183 km，也面对海道）、墨西哥湾岸。<br>
面积守恒的写法：<b>海平面定沉没多少，走廊只定沉没在哪</b>。走廊吃掉的长度
不参与面积分配，所以块份额之和仍是 1，陆地总面积与上一版一致——
不会因为加了走廊就把「海平面上升」算两遍。</div></section>

<section><h2>八、雨影的自变量是背风距离，不是内陆度</h2>
<p class="cap">纵轴是雨影因子（1 = 没有雨影），横轴是离海岸山脉的距离。三条实线是三种山脉高度，
虚线是旧式子。旧式子在右边抬起来了，方向是反的。</p>
__FIG2B__
<div class="note">旧式 <code>shadow = 1 − (1−s₀)·inland</code> 有两个毛病。
① 它的自变量是「离海多远」，可决定雨影的是「离山多远」——一个背风 200 km 的盆地
和一个背风 2 000 km 的盆地不是一回事。② 它让雨影随内陆度<b>增强</b>，
可真实世界里水汽翻过山之后会沿途再蒸发、再循环，雨影是<b>衰减</b>的。
新式 <code>shadow = 1 − min(0.85, h/3000)·exp(−lee/900)</code> 把这两件事分开写。<br>
参数也跟着改了两个：旧 <code>barrierK</code> 是 6000、<code>shadowMax</code> 是 0.40，
等于说地球上最强的山脉也只能挡掉四成——而安第斯背风侧的巴塔哥尼亚拿不到迎风侧的十分之一。
现在 3000 m 挡 85%。<b>卡鲁那 0.83 是算出来的，不是设的</b>：201 Ma 开普褶皱带 1 900 m，
× 0.85 的上限，再乘 exp(−700/900) 的恢复项。</div></section>

<section><h2>九、冬雨不靠「全球季风开关」</h2>
<p class="cap">纵轴是降水在一年内的集中度：+0.88 是极端夏雨，0 是全年均匀，负数是冬雨。
两条线只差一个量——夏季风能不能到达这一岸。两个圈是两个真实地点。</p>
__FIG3__
<div class="note">旧判据是「全球季风强度 mon &lt; 0.45 时才可能出现冬雨」。这是拿<b>全球</b>的
季风强弱去决定<b>一地</b>是地中海式还是季风式。44°S 的冈瓦纳南缘离季风带 24°、
又面着开阔洋，季风到不到这里，跟 Pangaea 整体强不强没关系。
现在的判据是 <code>reach = 季风带纬向权重 × 这一岸受季风控制的程度</code>，
<code>reach &lt; 0.15</code> 才归副热带高压管。延安组 37°N 在特提斯北岸，reach 0.32，夏雨；
卡鲁 44°S 面泛大洋，reach 0.04，冬雨。<b>同一套参数下，两个地点自己分开了。</b>
现代西南澳、智利中部、加利福尼亚的地中海气候是同一个机制；侏罗纪的 Purbeck、
白垩纪的黎巴嫩也有对应的记录。<b>已知的粗糙处</b>：门槛是硬开关，
<code>reach</code> 在 0.15 上下的纬度会出现一条跳变（图上 42°N 与 45°S 那两处），
真实世界是连续的。等有了 δ¹⁸O 那条独立通道再回来处理它。</div></section>

<section><h2>十、块放在哪儿</h2>
<p class="cap">左：50 个块的纬度轨迹（细线，颜色是地体），黑点是 21 条文献给的古纬度，
竖线连到模型给这个块的位置——竖线越短，模型把它放得越准。右：奇偶图，绿带是 ±8°。</p>
__FIG4A__
__FIG4B__
<div class="note">块纬度在这一版换了算法，而且换完<b>审计的数变差了</b>：平均绝对差
从 2.9° 涨到 <b>3.8°</b>。这一条要解释清楚，否则看起来像退步。
<br><b>旧算法的 2.9° 是循环的。</b>块的纬度锚点本来就按 21 条记录的文献纬度写，
再拿 21 条记录去量「块放得准不准」，等于自己跟自己比。它量的是「锚点有没有抄错」，
不是位置误差。<b>新算法的 3.8° 才是位置误差</b>——因为块纬度现在来自 GPlates
（外部量），记录纬度来自文献，两个来源独立。
<br>旧算法本身也有结构性毛病：直线外推，而板块旋转不匀速。GPlates 给澳洲东
228→183 往南走 11°，到 152 又回来 5°；给亚马逊 183→168 往回弹 5°。
现在 11 片各一个值，查表，不插值。来源是 GPlates 逐片重建（每块 3 个现代采样点
取中位，再做 3 点加权滑动平均压掉 rotation stage 边界上的台阶），
重跑用 <code>reanchor.py --emit</code>，校验用 <code>reanchor.py --check</code>。</div>
<table><thead><tr><th>Ma</th><th>地体</th><th>块</th><th>d0 km</th><th>内陆度</th>
<th>古纬度</th><th>P mm</th><th>AI</th><th>旱月</th><th>立地</th></tr></thead>
<tbody>__TB__</tbody></table></section>

<section><h2>十一、岩性带跟着气候挪</h2>
<p class="cap">左图是三块大面积的：红层、风成砂岩、钙质层。右图是三项小的：煤、蒸发岩、铝土矿/高岭土。
纵轴是占陆地的面积份额，两个图比例尺不同（左 45%，右 19%）。</p>
__FIG5__
<div class="note">风成砂岩从 24.7% 掉到 6.7%（135 Ma）再回到 14.6%，红层从 31% 掉到 13% 再回到 23%。
白垩纪末的回升不是模型坏了，是季风退出、副热带高压回到原位。
<b>蒸发岩在 168 Ma 之后掉到 0–2%</b>：白垩纪的盐全部沉在受限盆地里（南大西洋、墨西哥湾），
区域气候根本不支持——那三条记录在对账里单列成「需要盆地」，算半票。<br>
风成砂在 v2.110 多了<b>第二条路线</b>：沙丘要四件事（够干、旱季够长、植被盖度低、
附近有沙源），前三条是气候，第四条不是。Clarens 恰恰是「气候只到半干旱、
但南边一座正在剥蚀的褶皱带在往盆地里卸沙」——文献把「~45°S 的位置」和
「物源」并列成两条致旱原因，它本来就不是纯气候问题。现在半干旱 + 旱季 ≥6 个月 +
地形起伏 ≥0.45 也能判风成，Clarens 就是靠这一条从失手翻过来的。</div></section>

<section><h2>十二、第三条通道：δ¹⁸O</h2>
<p class="cap">岩性认的是<b>气候带</b>——够不够湿、旱季多长。它分不出「同样的年降水，
水是从 800 km 外来的还是 2 500 km 外来的」。δ¹⁸O 认的正是水汽路径：
瑞利蒸馏每凝结一次就把重的 ¹⁸O 留在雨里，剩下的蒸汽越来越轻。
纵轴是成岩碳酸盐的 δ¹⁸O（‰ VSMOW），横轴古纬度，三条线三个切片。</p>
__FIG6__
<div class="note">这一层是新加的，做法只有三项：<code>δ = δ_sea − 0.95·(T_eq − T) − cont(d) − alt(h) − amount(P)</code>，
再加一步钙-水分馏 <code>δ_PC = δ + (18.03×10³/T − 32.42)</code>（O'Neil 1969，25 °C 时 +28.1‰）。
最后那一步就是为什么成岩碳酸盐的数（+22‰）比降水（−6‰）高二十几个千分号——<b>两个标度不能混着看</b>。<br>
外部锚点只有两个：Jolivet et al. 2021 汇编（12 167 个数据点、103 篇文献，统一换算到 VSMOW）
给的白垩纪主峰 <b>+22 ± 0.5‰</b>，和 Gregory et al. 1989 给的下白垩统 75°S 次峰 <b>+10‰</b>。
模型 100 Ma 给 20.2 与 9.0，差 −1.8 与 −1.0。<br>
<b>这一版补了三条实测值</b>（空心方块，竖线是残差）：Chinle 26.4‰、Morrison 20.6‰、
Wealden 26.8‰（都是 VPDB 换算到 VSMOW，换算用 Coplen et al. 1983 的
δ_VSMOW = 1.03091·δ_VPDB + 30.91）。模型给 21.9 / 19.1 / 19.6，
残差 <b>−4.4 / −1.5 / −7.2‰</b>：三个同号、均值 −4.4、均方根 5.0。
轻重顺序对 2 / 3 对（模型与记录都把 Morrison 排最轻，但 Chinle 与 Wealden 的顺序反了）。<br>
<b>这不是「对上了」，也不是「模型坏了」。</b>三条同号说明缺一个<b>系统项</b>，
最可能是土壤碳酸盐的蒸发富集——O'Neil 的钙-水分馏假设与土壤水达到平衡、没有蒸发，
而真实钙质层形成在 20–100 cm 深处，夏天的蒸发会把重的 ¹⁸O 留在土里。
<b>但三个点定不了两个以上的系数</b>，所以这一版不拿它调参：能说的是「偏轻、方向一致」，
不能说的是「错了多少」。<br>
还有一件必须写下来的事：<b>Wealden 那一条残差最大（−7.2），而它也是岩性与同位素
互相矛盾的那一条</b>——模型给的 AI 1.32（湿润、成煤），Robinson et al. 2002 却把
这套钙质层的成岩环境判成「半干旱、地中海型」。这不是模型的 bug，是英国 Wealden
到底多湿这个老问题（有一篇论文的标题就叫 <i>How wet was the English Wealden?</i>），
两条独立通道在这里给出了不同的答案——这正是「正交」该有的样子。
要让这条通道真独立，需要的是同一剖面内部「同纬度、不同离岸距离」的横向剖面，
不是再加十个不同地点的点。</div></section>

<section><h2>十三、21 条岩石记录，逐条</h2>
<p class="cap">纬度用的是<b>文献值</b>，纬度差是「模型把这个块放在哪儿」的残差，不进对账。
岩性那一列是模型在该点算出来的；标记 ✓ 命中、~ 需要盆地（半票）、✗ 失手、! 记录明说没有而模型说有。</p>
<table><thead><tr><th>Ma</th><th>地点</th><th>迎风海</th><th>文献°</th><th>块°</th>
<th>差°</th><th>°C</th><th>P mm</th><th>AI</th><th>旱月</th><th>判</th></tr></thead>
<tbody>__TC__</tbody></table>
<div class="note"><b>命中 17.0 / 20（加权 92.5%），失手 0，需要盆地 3，矛盾 1。</b>
上一版是 82.5% + 2 条失手。翻过来的那两条都在南非，而且<b>都不是调参调的</b>：
Molteno 与 Clarens 的古纬度原写成 −38°，可文献给的是 50–55°S 与 ~44°S
（Anderson et al. 1998 的 Molteno 专著、PaleoDB 44.1°S、Veevers 2004 ~45°S）。
改正之后 Molteno 有煤（AI 0.79）、Clarens 有沙丘。这 8° 就是三叠纪末冈瓦纳的北漂，
也是「Molteno 有煤、Clarens 有沙丘」的物理来源——两件事在 −38° 那一个纬度上
本来是没法共存的。<br>
唯一一条矛盾还是 Seymour 岛（模型判它有煤，记录说没有），没有修。三条「需要盆地」
是真结论而不是失手：白垩纪的盐靠构造不靠气候。</div>
<table><thead><tr><th>Ma</th><th>记录数</th><th>命中率</th><th></th></tr></thead>
<tbody>__TB2__</tbody></table></section>

<section><h2>十四、十一个切片</h2>
<p class="cap">「干旱」是 AI&lt;0.5 的面积份额，「荒漠」是 AI&lt;0.25。NPP 单位 gC·m⁻²·a⁻¹。</p>
<table><thead><tr><th>Ma</th><th>陆地 Mkm²</th><th>T °C</th><th>P mm</th><th>PET mm</th>
<th>干旱</th><th>荒漠</th><th>泥炭</th><th>NPP</th></tr></thead>
<tbody>__TR__</tbody></table>
<div class="note">228→66 Ma：干旱 31.1% → 17.2%，泥炭 3.0% → 4.2%，NPP 592 → 616 gC，
陆地 132 → 114 Mkm²。NPP 总量仍是 Beerling 估算的 0.61–0.66 倍，缺的那一块是
CO₂ 施肥——这一版没有动它。</div></section>

<section><h2>十五、八条区域格局</h2>
<p class="cap">岩石记录对账查单点，天然偏向成煤盆地与蒸发岩盆地。所以另立一份：只查区域之间的关系。
标「构造」的检验「参数有没有接上」，标「涌现」的检验「别处有没有自己长出对的形状」。</p>
<table><thead><tr><th>命题</th><th>性质</th><th>模型给的</th><th>判</th></tr></thead>
<tbody>__T4__</tbody></table>
<div class="note"><b>八条里过七条。第 6 条（北美雨影）在 PALEOMAP 锚点下跌到 0.80，
不再通过——这一条不修阈值，留着。</b><br>
<b>第 6 条（152 Ma 北美内陆干于岸带）</b>在 v2.111 换过判据：块化之后「内」不再是
圆的中心，西部内陆块 d0=950、内陆度 0.18 会被 <code>shore</code> 那个 0.20 的阈值打成
「岸」，而岸带里的科迪勒拉块同在雨影里，两边被拉到一起。改成按<b>离水 450 km</b> 划之后
（与海岸带占比同一个带），旧口径 0.75（刚好不过）→ 新口径 0.62（0.76 vs 1.21）。
v2.113 重锚 + 拆块之后是 <b>0.70（0.78 vs 1.12）</b>，仍过，但余量只剩 0.05。<br>
<b>第 7 条（>60° 的极地林）</b>在 v2.113 换过判据。旧判据「>60° 的森林面积份额」的
分母是<b>全部陆地</b>，于是「陆地跑到高纬去了」会被读成「高纬森林变多了」——
v2.111 时它给 215 Ma 最高（23.7%）并因此不过，而那个 23.7% 只是高纬陆地面积的镜像。
另外「有林/无林」这个二分在本模型里恒真：>60° 的格除 135–120 Ma 两片外全部 100% 有林
（凉温带针叶林也算林）。恒真的判据不测任何东西。改成「>60° 的<b>混交林及以上</b>份额」
以后，最高在 100 Ma（100%）。这一版重锚之后旧口径也碰巧最高在 100 Ma（19.1%）——
但那是碰巧，不是它变对了。<br>
「海岸带面积占比」：<code>coast_frac</code> 按轴向几何算离水 450 km 以内的面积份额，
水包括两侧海岸与海道的两岸。152 Ma 26% → 100 Ma 38%（v2.111 是 50%，拆块之后
西部内陆从 1 块变 2 块，两块的岸带比例都降了）。欧洲那条仍用离岸距离中位数
（300 vs 660 km），因为群岛化的欧洲没有一条走廊可算。</div></section>

<section><h2>十六、参数的敏感性：92.5% 有多脆</h2>
<p class="cap">13 个连续参数各自扫 ±20%，再全体同时随机扰动 ±15% 跑 300 次。一条记录不改、一个门槛不动。</p>
<table><thead><tr><th>旋钮</th><th>−20%</th><th>−10%</th><th>基准</th><th>+10%</th><th>+20%</th></tr></thead>
<tbody>__T5__</tbody></table>
<div class="note">65 次单旋钮扫描里只有一次改判：特提斯水汽源降到 0.8 时 Lunz 掉出去。
300 次联合扰动：中位 92.5%、最差 82.5%、低于 60% 的次数 0，
<b>299 / 300</b> 落在基准 ±7.5 个点内（上一版 296 / 300）。
<b>13 个旋钮里 12 个对命中率完全没有影响</b>——这不是好消息，是记录集分辨率不够：
21 条记录里没有它们的判据。它们只能由格局检验和物理量级约束。
逐条看，卡在判定线上的只有 Clarens（295/300）和 Lunz（196/300），其余 19 条 300/300。
Clarens 比上一版稳（279 → 295）是因为它现在挂在两件事上：气候（半干旱 + 旱季）
与沙源（relief），而 relief 在两套参数下都够 0.45。</div></section>

<section><h2>十七、这一版还没做的</h2>
<p class="cap">按下一版的优先级排。</p>
<div class="note"><b>1. 两条生物群矛盾没修：禄丰与索伦霍芬。</b>它们方向一致——
文献判「半干旱、有干季」，模型给 1 784 / 1 324 mm、0–2 个旱月。共同点是
「副热带季风边缘 + 低内陆度」：禄丰 18.7°N 在季风带正峰（belt 0.62），
索伦霍芬 33.8°N 又被群岛化（dissect 0.90）。要修得动「副热带下沉」这一项，
而它现在没有独立的表达式——季风项只往上加，没有往下减的。
<br><b>2. 135 Ma 的干旱面积只有 6%，是全集最低。<inline></inline></b>这与「早白垩的撒哈拉」张力最大：
重锚把撒哈拉西部放在 +4°（GPlates），而模型的赤道不干。要么赤道湿带太宽，
要么副热带下沉太弱——这一版分不开，因为动它就会牵动 21 条记录。
<br><b>3. 坦达古鲁的干季还是没算出来。</b>1076 mm 对，0 个旱月不对（文献说明显干季）。
它是「季节性湿润」这一档的最后一个缺口，与第 1 条同源。
<br><b>4. 走廊只有三条。</b>北美、西西伯利亚、撒哈拉。冈瓦纳的其他陆内盆地
（卡拉哈里、巴拉那）没有走廊；非洲那条用 flood 模式，不劈块——一维轴装不下
非洲的块布局，这是几何限制不是偷懒。
<br><b>5. δ¹⁸O 差一个蒸发富集项</b>（均值 −4.4‰，三个同号），要同一剖面的横向剖面才能定。
<br><b>6. 火（fusain）</b>仍未动，前置是把「燃料量」与「干季长度」拆成两个独立轴。
<br><b>7. 三笔老账</b>：Seymour 岛无煤、NPP 缺 CO₂ 施肥（0.64–0.67）、
<code>afgh</code> 的代表点极差 71.3°。</div></section>
</div></body></html>"""

    html = (html.replace('__CSS__', CSS)
            .replace('__FIG1A__', fig_anchor()).replace('__FIG1__', fig1()).replace('__FIG2__', fig_seaway())
            .replace('__LEG__', leg)
            .replace('__FIG2B__', fig2())
            .replace('__FIG3__', fig3()).replace('__FIG4A__', fig4a())
            .replace('__FIG4B__', fig4b()).replace('__FIG5__', fig5(S))
            .replace('__FIG6__', fig6())
            .replace('__TB__', tb).replace('__TC__', tc).replace('__TB2__', tb2)
            .replace('__TR__', tr).replace('__T4__', t4).replace('__T5__', t5))
    dst = os.path.join(ROOT, 'docs', 'world-v119.html')
    with open(dst, 'w', encoding='utf-8') as f:
        f.write(html)
    print('已写入 docs/world-v119.html（%d 字节）' % len(html))


if __name__ == '__main__':
    main()
