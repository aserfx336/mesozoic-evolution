# -*- coding: utf-8 -*-
"""投影对照页：同样的海岸线，五种投影，外加一圈「等半径圆」。

为什么用圆：在球面上画半径 1200 km 的圆，投到平面上还是不是一样大，
一眼就看出来。等积投影里所有圆一样大；Mercator 里高纬的圆会胀成
好几倍——这就是「陆地莫名其妙变大」的来源。

用法：python tools/make_proj_page.py
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import paleocoast as PC          # noqa: E402
import projcheck as P            # noqa: E402

R = 6371.0
W = 370                          # 单幅宽（px）
PAD = 26
GAP = 14
LON0 = 20.0                      # 与 paleocoast.rings 的解缠窗口一致

OCEAN = '#cfe2ea'
DEEP = '#b6d2de'
LAND = '#8f9f74'
LAND2 = '#7d8f66'
EDGE = '#5e6b4d'
CIRC = '#c0553f'

DEG = math.pi / 180.0


def dest(lon, lat, brg, dist_km):
    d = dist_km / R
    p1, l1 = lat * DEG, lon * DEG
    p2 = math.asin(math.sin(p1) * math.cos(d) +
                   math.cos(p1) * math.sin(d) * math.cos(brg))
    l2 = l1 + math.atan2(math.sin(brg) * math.sin(d) * math.cos(p1),
                         math.cos(d) - math.sin(p1) * math.sin(p2))
    return l2 / DEG, p2 / DEG


def circle(lon, lat, rkm=1200.0, n=20):
    return [dest(lon, lat, 2 * math.pi * i / n, rkm) for i in range(n)]


# 这里不用 projcheck 里那批（它们自带 %360 折返），改用「连续经度」版本：
# 环已经解缠到 LON0±180 的窗口里，逐点取模会把跨日界线的环折回来。
def _lam(lon):
    return math.radians(lon - LON0)


def eq_rect(lon, lat):
    return _lam(lon), math.radians(lat)


def mercator(lon, lat):
    la = math.radians(max(-85.0, min(85.0, lat)))
    return _lam(lon), math.log(math.tan(math.pi / 4 + la / 2))


def mollweide(lon, lat):
    lam, phi = _lam(lon), math.radians(max(-89.9, min(89.9, lat)))
    th = phi
    for _ in range(8):
        den = 2 + 2 * math.cos(2 * th)
        if abs(den) < 1e-9:
            break
        th -= (2 * th + math.sin(2 * th) - math.pi * math.sin(phi)) / den
    return 2 * math.sqrt(2) / math.pi * lam * math.cos(th), math.sqrt(2) * math.sin(th)


def robinson(lon, lat):
    X = [1.0000, 0.9986, 0.9954, 0.9900, 0.9822, 0.9730, 0.9600, 0.9427,
         0.9216, 0.8962, 0.8679, 0.8350, 0.7986, 0.7597, 0.7186, 0.6732,
         0.6213, 0.5722, 0.5322]
    Y = [0.0000, 0.0620, 0.1240, 0.1860, 0.2480, 0.3100, 0.3720, 0.4340,
         0.4958, 0.5571, 0.6176, 0.6769, 0.7346, 0.7903, 0.8435, 0.8936,
         0.9394, 0.9761, 1.0000]
    a = min(abs(lat), 90.0) / 5.0
    i = min(int(a), 17)
    f = a - i
    x = X[i] + (X[i + 1] - X[i]) * f
    y = Y[i] + (Y[i + 1] - Y[i]) * f
    return 0.8487 * x * _lam(lon), 1.3523 * y * (1 if lat >= 0 else -1)


def equal_earth(lon, lat):
    A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
    phi = math.radians(max(-89.99, min(89.99, lat)))
    th = math.asin(math.sqrt(3) / 2 * math.sin(phi))
    t2 = th * th
    t6 = t2 * t2 * t2
    t8 = t6 * t2
    x = 2 * math.sqrt(3) * _lam(lon) * math.cos(th) / \
        (3 * (9 * A4 * t8 + 7 * A3 * t6 + 3 * A2 * t2 + A1))
    y = th * (A1 + A2 * t2 + A3 * t6 + A4 * t8)
    return x, y


PROJS = [
    ('Web Mercator', mercator, 72.0, 72.0, '高纬放大，赤道附近还算准'),
    ('等距圆柱', eq_rect, 84.0, 84.0, '经纬度直接当 xy，越到极地越胀'),
    ('Mollweide（现用）', mollweide, 89.0, 90.0, '等积，形状偏扁'),
    ('Robinson', robinson, 89.0, 90.0, '好看，但严格说不是等积'),
    ('Equal Earth', equal_earth, 89.0, 90.0, '等积，形状接近 Robinson'),
]


def fit(proj, latmax):
    """缩放用的包围盒。经度取 LON0±180，与解缠窗口一致。"""
    xs, ys = [], []
    lon = LON0 - 180
    while lon <= LON0 + 180:
        # 用投影真正的南北极值：Mercator 自己会把 ±90 夹到 ±85，
        # 若这里按 ±75 算高度，陆地就会溢出面板。
        for lat in (-89.9, 0, 89.9):
            x, y = proj(lon, lat)
            xs.append(x)
            ys.append(y)
        lon += 6
    return min(xs), max(xs), min(ys), max(ys)


def panel_svg(rings, proj, clip_lat, x0, y0, w):
    xmin, xmax, ymin, ymax = fit(proj, clip_lat)
    s = w / (xmax - xmin)
    h = (ymax - ymin) * s
    cx, cy = x0 + w / 2.0, y0 + h / 2.0

    def pr(lon, lat):
        x, y = proj(lon, lat)
        return cx + x * s, cy - y * s

    cid = 'c%d_%d' % (int(x0), int(y0))
    o = ['<g>',
         '<defs><clipPath id="%s"><rect x="%.1f" y="%.1f" width="%.1f" '
         'height="%.1f"/></clipPath></defs>'
         % (cid, x0, y0, w, h),
         '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s"/>'
         % (x0, y0, w, h, DEEP),
         '<g clip-path="url(#%s)">' % cid]
    # 等半径圆：只画在面板装得下的纬度上
    for lat in range(-60, 61, 30):
        for lon in range(-150, 151, 30):
            pts = [pr(a, b) for a, b in circle(LON0 + lon, lat)]
            if any(abs(y - cy) > h / 2 + 2 for x, y in pts):
                continue
            d = ' '.join('%.1f,%.1f' % p for p in pts)
            o.append('<polygon points="%s" fill="none" stroke="%s" '
                     'stroke-width="0.65" stroke-opacity="0.5"/>' % (d, CIRC))
    for k, r in enumerate(rings):
        pts = [pr(a, b) for a, b in r]
        d = ' '.join('%.1f,%.1f' % p for p in pts)
        o.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="0.45" '
                 'stroke-linejoin="round"/>' % (d, LAND if k % 3 else LAND2, EDGE))
    o.append('</g></g>')
    return ''.join(o), h


_PJ = {'Web Mercator': P.mercator, '等距圆柱': P.eq_rect,
       'Mollweide（现用）': P.mollweide, 'Robinson': P.robinson,
       'Equal Earth': P.equal_earth}


def metrics(ma, name):
    rs = P.rings(ma)
    land = sum(P.sphere_area(r) for r in rs if len(r) > 3)
    return P.audit(_PJ[name], P.coast_samples(rs), name, land)


def page(out):
    rows = [(228, '228 Ma · 泛大陆还连着'), (66, '66 Ma · 大陆已经散开')]
    drawn = []
    for ma, title in rows:
        rings = PC.rings(ma, 'paleomap', tol=0.6)
        hs = [panel_svg(rings, proj, clip, 0, 0, W)[1]
              for _, proj, _, clip, _ in PROJS]
        drawn.append((ma, title, rings, max(hs)))

    tw = PAD * 2 + len(PROJS) * W + (len(PROJS) - 1) * GAP
    th = sum(h + 78 for _, _, _, h in drawn) + 8
    o = ['<svg viewBox="0 0 %d %d" width="100%%" role="img">' % (tw, th),
         '<rect width="%d" height="%d" fill="none"/>' % (tw, th)]

    y = 4
    for ma, title, rings, hmax in drawn:
        o.append('<text x="%d" y="%d" font-size="12" font-weight="500" '
                 'fill="#8a8577">%s</text>' % (PAD, y + 4, title))
        for i, (nm, proj, _, clip, note) in enumerate(PROJS):
            x0 = PAD + i * (W + GAP)
            svg, h = panel_svg(rings, proj, clip, x0, y + 12, W)
            o.append(svg)
            o.append('<text x="%.1f" y="%.1f" font-size="11.5" font-weight="500" '
                     'fill="#2e2a24">%s</text>' % (x0, y + hmax + 26, nm))
            o.append('<text x="%.1f" y="%.1f" font-size="9.8" fill="#6b6455">%s</text>'
                     % (x0, y + hmax + 39, note))
            m = metrics(ma, nm)
            o.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="#8a5a3b">'
                     '面积比 %.2f–%.2f · 形状偏差 P95 %.1f×</text>'
                     % (x0, y + hmax + 52, m['s_p01'], m['s_p99'], m['anis_p95']))
        y += hmax + 78
    o.append('</svg>')

    head = (
        '<div class="hd">'
        '<h1>同一份海岸线，五种投影</h1>'
        '<p class="sub">红圈是球面上真正的等半径圆（半径 1200 km）。<b>圈一样大</b> = 面积没被骗；'
        '<b>高纬的圈胀开</b> = 那块陆地在屏幕上被放大了。五幅的经度跨度相同（360° 经度铺满同宽），'
        '所以左右可以直接比大小。Mercator 截到 ±78°、等距圆柱截到 ±84°，否则高纬会把画布撑爆。</p>'
        '</div>')

    foot = (
        '<div class="ft"><h2>读法</h2><ul>'
        '<li><b>Mercator</b>：赤道附近还行，高纬的圈能胀到 40–70 倍。手机地图的默认选择，在这里是错的。'
        '面积比中位 1.6–3.0×，意味着屏幕上一块地平均比实际大两倍多。</li>'
        '<li><b>等距圆柱</b>：南北向被等比拉长，越往极地越夸张；南极一圈能画成整条横带。'
        '好处是格子好写、索引便宜，坏处是面积完全不能信。</li>'
        '<li><b>Mollweide</b>：面积一分不差（圈一样大），但高纬的圈被压成扁椭圆，形状偏差 P95 到 6×。'
        '这是现在 <code>paleo-map.html</code> 用的那个。</li>'
        '<li><b>Robinson</b>：形状最舒服，可它不是等积——66 Ma 高纬能差到 2×，不能拿它算面积。</li>'
        '<li><b>Equal Earth</b>：同样等积，形状偏差 P95 只有 1.6–1.8×。面积不骗人、形状不走样，两头都占，'
        '公式还是闭式的（不用像 Mollweide 那样迭代）。</li>'
        '</ul>'
        '<p class="sub">数据：<code>data/coast/*-paleomap.json</code>（GPlates 重建海岸线，0 m 岸线）。'
        '指标由 <code>tools/projcheck.py</code> 算：沿岸撒点，每点取 ±0.25° 小四边形，'
        '球面面积对投影面积，比值即面积比。</p></div>')

    html = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>投影对照</title><style>'
            'body{margin:0;background:#f2eee4;'
            'font-family:system-ui,-apple-system,"PingFang SC",sans-serif;padding:16px;color:#2e2a24}'
            '.w{background:#faf8f3;border-radius:12px;padding:18px 20px;'
            'max-width:2140px;margin:0 auto;box-sizing:border-box}'
            '.sc{overflow-x:auto;margin-top:6px}'
            'svg{width:100%;height:auto;display:block;min-width:1320px}'
            'h1{font-size:20px;font-weight:500;margin:0 0 8px}'
            'h2{font-size:14px;font-weight:500;margin:22px 0 8px}'
            '.sub{font-size:12px;line-height:1.7;color:#6b6455;margin:0 0 6px;max-width:1100px}'
            'b{font-weight:600;color:#3c372e}'
            'ul{margin:0;padding-left:18px}li{font-size:12.5px;line-height:1.85;color:#4a463d}'
            'code{font-family:ui-monospace,Menlo,monospace;font-size:11.5px;'
            'background:#efece2;padding:1px 4px;border-radius:3px}'
            '</style></head><body><div class="w">' + head
            + '<div class="sc">' + ''.join(o) + '</div>' + foot + '</div></body></html>')
    open(out, 'w', encoding='utf-8').write(html)
    print('已写入 %s（%.0f KB）' % (out, len(html) / 1024.0))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    page(os.path.join(ROOT, 'docs', 'proj-compare.html'))
