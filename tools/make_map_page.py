# -*- coding: utf-8 -*-
"""把 50 个块画成地图：v2.116 补上经度之后的第一次可视化。

这一版之前，模型能画一条剖面（纬度 × 降水），画不了一张地图——因为块
只有「离岸距离」，没有经度。现在有了（见 tools/geocoord.py），这里做的
第一件事是**把它画出来看看像不像**。

不追求好看：每块是一个椭圆，横轴半宽由 SPAN 给、纵轴半长由地体 span 给，
颜色是生物群。它不是海岸线，是「这块地在这一片占了多大一块、大概在哪」。
真正的海岸线要等有形状数据（或接 GPlates 的多边形）再说。

用法：python tools/make_map_page.py → docs/world-map.html
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import ecosystem as E          # noqa: E402
import geocoord as C           # noqa: E402
import world_model as G        # noqa: E402

COL = {'热带雨林': '#1f5f43', '热带季雨林': '#3d8660', '热带旱季林': '#74a869',
       '常绿阔叶林': '#9cbe79', '暖温带混交林': '#c2cc87', '凉温带针叶林': '#8db0a7',
       '极地针叶林': '#b8cdd2', '地中海灌丛': '#c9a94e', '半干旱疏林': '#d9b26a',
       '干旱荒漠': '#eddcae'}
ORDER = list(COL)
FAM = {'laur_w': 0, 'laur_e': 1, 'sibe': 2, 'nchi': 3, 'schi': 4, 'cimm': 5,
       'tarim': 6, 'jung': 7, 'sibu': 8, 'amur': 9, 'jp': 10, 'indo': 11,
       'gond_w': 12, 'gond_c': 13, 'indi': 14, 'aus': 15, 'anta': 16}


def proj(lon, lat, x0, y0, w, h):
    """等距圆柱，经度 −120…180、纬度 90…−90 铺满面板。"""
    return (x0 + (lon + 120.0) / 300.0 * w, y0 + (90.0 - lat) / 180.0 * h)


def panel(si, x0, y0, w, h):
    LON = C.block_lon()
    o = ['<rect x="%d" y="%d" width="%d" height="%d" fill="#f6f3ec" '
         'stroke="#ddd6c8" stroke-width="0.5"/>' % (x0, y0, w, h)]
    # 经纬网
    for lon in range(-120, 181, 60):
        x, _ = proj(lon, 0, x0, y0, w, h)
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#e6e0d3" '
                 'stroke-width="0.5"/>' % (x, y0, x, y0 + h))
    for lat in range(-60, 61, 30):
        _, y = proj(0, lat, x0, y0, w, h)
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" '
                 'stroke-width="0.5" %s/>'
                 % (x0, y, x0 + w, y, '#d8cbb0' if lat == 0 else '#e6e0d3',
                    'stroke-dasharray="3 3"' if lat == 0 else ''))
    cells = [c for c in E.cells(si) if c['band'] == '中']
    for c in cells:
        bid = c['block']
        lon = LON[bid][si]
        lat = c['lat']
        a, b = C.extent(bid, c['terrane'], si)
        dlon = 1.0 / max(0.20, C.km_per_deg(lat) / 111.32)
        rx = a / C.km_per_deg(lat) * (w / 300.0)
        ry = b / 111.32 * (h / 180.0)
        cx, cy = proj(lon, lat, x0, y0, w, h)
        o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" '
                 'fill-opacity="0.82" stroke="#5a5346" stroke-width="0.4"/>'
                 % (cx, cy, max(2.0, rx), max(2.0, ry), COL[c['biome']]))
    o.append('<text x="%d" y="%d" font-size="12" font-weight="500" fill="#2e2a24">'
             '%d Ma</text>' % (x0 + 6, y0 + 16, E.SLICES[si].ma))
    return ''.join(o)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    W, H = 300, 186
    GAP, PAD = 18, 26
    cols = 3
    rows = (len(E.SLICES) + cols - 1) // cols
    tw = PAD * 2 + cols * W + (cols - 1) * GAP
    th = 74 + rows * H + (rows - 1) * GAP + 56
    o = ['<svg viewBox="0 0 %d %d" width="100%%" role="img">' % (tw, th),
         '<title>11 个切片上的 50 个块</title>',
         '<rect width="%d" height="%d" fill="#faf8f3"/>' % (tw, th),
         '<text x="%d" y="34" font-size="17" font-weight="500" fill="#2e2a24">'
         '11 个切片上的 50 个块</text>' % PAD,
         '<text x="%d" y="56" font-size="12" fill="#6b6455">'
         '横轴经度 −120…180，纵轴 +90…−90。椭圆 = 块（横半轴 SPAN、纵半轴地体 '
         'span），颜色 = 生物群。不是海岸线。v2.117：经度逐块取 GPlates 值。'
         '</text>' % PAD]
    for si in range(len(E.SLICES)):
        r, c = si // cols, si % cols
        x0 = PAD + c * (W + GAP)
        y0 = 74 + r * (H + GAP)
        o.append(panel(si, x0, y0, W, H))
    ly = 74 + rows * (H + GAP) + 8
    x = PAD
    for b in ORDER:
        o.append('<rect x="%d" y="%d" width="11" height="11" rx="2" fill="%s"/>'
                 % (x, ly - 9, COL[b]))
        o.append('<text x="%d" y="%d" font-size="11" fill="#5a5346">%s</text>'
                 % (x + 15, ly, b))
        x += 15 + len(b) * 11 + 14
    o.append('</svg>')
    svg = ''.join(o)
    html = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>中生代块地图 · v2.117</title><style>'
            'body{margin:0;background:#f2eee4;font-family:system-ui,sans-serif;'
            'padding:12px}'
            '.w{background:#faf8f3;border-radius:12px;padding:6px;max-width:1180px;margin:0 auto}'
            'svg{width:100%%;height:auto;display:block}'
            '</style></head><body><div class="w">%s</div></body></html>'
            % (svg,))
    out = os.path.join(ROOT, 'docs', 'world-map.html')
    open(out, 'w', encoding='utf-8').write(html)
    print('已写入 %s（%d 字节）' % (out, os.path.getsize(out)))


if __name__ == '__main__':
    main()
