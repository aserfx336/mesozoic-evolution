# -*- coding: utf-8 -*-
"""三个关键时刻的块地图（大图 + 地体标注），用来肉眼核对「像不像 Pangaea」。

不是新数据，只换画法：`world-map.html` 是 11 片的小面板，看不清拼合关系。
这里取 228 / 152 / 66 三片，放大，按面积加地体质心标签。
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import ecosystem as E           # noqa: E402
import geocoord as C            # noqa: E402
import world_model as G         # noqa: E402

COL = {'热带雨林': '#1f5c3d', '热带季雨林': '#2f7a4a', '热带旱季林': '#5f9a4e',
       '热带稀树草原': '#b0a04a', '副热带荒漠': '#c9a06a', '温带荒漠': '#c3b184',
       '暖温带混湿林': '#4a8f63', '暖温带混交林': '#4a8f63', '凉温带针叶林': '#7fae8a',
       '常绿阔叶林': '#3f7f57', '暖温带草原': '#b6ae72', '温带草原': '#a8a86a',
       '寒温带针叶林': '#8fb8a0', '苔原': '#b9c9c4', '极地荒漠': '#cfd8d6',
       '冰盖': '#e8eeef'}
ORDER = ['热带雨林', '热带季雨林', '热带旱季林', '常绿阔叶林', '暖温带混交林',
         '凉温带针叶林', '寒温带针叶林', '热带稀树草原', '暖温带草原', '温带草原',
         '副热带荒漠', '温带荒漠', '苔原', '极地荒漠']

# 标签只给面积大的地体；东亚那几个挨得近，用 dy 手工错开。
NAMES = {'laur_w': ('北美', 0), 'gond_c': ('非洲', 0), 'gond_w': ('南美', 0),
         'laur_e': ('欧洲', 0), 'sibe': ('西伯利亚', -12),
         'nchi': ('华北', 2), 'schi': ('华南', 16), 'indi': ('印度', 0),
         'aus': ('澳洲', 0), 'anta': ('南极', 12), 'cimm': ('基梅里', 10),
         'amur': ('蒙古–阿穆尔', 12)}

W, H = 372, 236
LON0, LON1 = -120.0, 180.0


def proj(lon, lat, x0, y0):
    return (x0 + (lon - LON0) / (LON1 - LON0) * W,
            y0 + (90.0 - lat) / 180.0 * H)


def panel(si, x0, y0):
    L = C.block_lon()
    o = ['<rect x="%d" y="%d" width="%d" height="%d" fill="#f7f4ec" '
         'stroke="#ddd6c8" stroke-width="0.6"/>' % (x0, y0, W, H)]
    for lon in range(-120, 181, 60):
        x, _ = proj(lon, 0, x0, y0)
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#e9e3d6" '
                 'stroke-width="0.5"/>' % (x, y0, x, y0 + H))
    for lat in (-60, -30, 0, 30, 60):
        _, y = proj(0, lat, x0, y0)
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" '
                 'stroke-width="0.5" %s/>'
                 % (x0, y, x0 + W, y, '#cfc2a6' if lat == 0 else '#e9e3d6',
                    'stroke-dasharray="3 3"' if lat == 0 else ''))
        o.append('<text x="%d" y="%.1f" font-size="7" fill="#b0a692">%+d°</text>'
                 % (x0 + 2, y - 2, lat))
    for c in [c for c in E.cells(si) if c['band'] == '中']:
        lon, lat = L[c['block']][si], c['lat']
        a, b = C.extent(c['block'], c['terrane'], si)
        rx = a / C.km_per_deg(lat)
        ry = b / 111.32
        cx, cy = proj(lon, lat, x0, y0)
        sx = rx / (LON1 - LON0) * W
        sy = ry / 180.0 * H
        o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" '
                 'fill-opacity="0.86" stroke="#6b6455" stroke-width="0.35"/>'
                 % (cx, cy, max(1.6, sx), max(1.6, sy), COL.get(c['biome'], '#bbb')))
    # 地体质心标签：面积加权
    for tid, bs in G.BLOCKS.items():
        if tid not in NAMES:
            continue
        wsum = sum(b[2] for b in bs)
        la = sum(G.block_lat(tid, b[0], si) * b[2] for b in bs) / wsum
        lo = sum(L[b[0]][si] * b[2] for b in bs) / wsum
        cx, cy = proj(lo, la, x0, y0)
        if not (x0 + 6 < cx < x0 + W - 6 and y0 + 8 < cy < y0 + H - 4):
            continue
        nm, dy = NAMES[tid]
        o.append('<text x="%.1f" y="%.1f" font-size="8.5" fill="#3a352c" '
                 'text-anchor="middle" paint-order="stroke" stroke="#f7f4ec" '
                 'stroke-width="2.4">%s</text>' % (cx, cy + dy, nm))
    o.append('<text x="%d" y="%d" font-size="15" font-weight="500" fill="#2e2a24">'
             '%d Ma</text>' % (x0 + 8, y0 + 20, E.SLICES[si].ma))
    return ''.join(o)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    picks = [0, 5, 10]
    gap, pad = 16, 22
    tw = pad * 2 + len(picks) * W + (len(picks) - 1) * gap
    th = 66 + H + 62
    o = ['<svg viewBox="0 0 %d %d" width="100%%" role="img">' % (tw, th),
         '<rect width="%d" height="%d" fill="#faf8f3"/>' % (tw, th),
         '<text x="%d" y="30" font-size="17" font-weight="500" fill="#2e2a24">'
         '拼合拆开的三步：228 / 152 / 66 Ma</text>' % pad,
         '<text x="%d" y="50" font-size="11.5" fill="#6b6455">'
         '颜色 = 生物群；椭圆 = 块（横半轴由 SPAN、纵半轴由地体 span 给）；'
         '文字 = 地体按面积加权的质心。不是海岸线。</text>' % pad]
    for k, si in enumerate(picks):
        o.append(panel(si, pad + k * (W + gap), 66))
    ly = 66 + H + 20
    x = pad
    for b in ORDER:
        if b not in COL:
            continue
        o.append('<rect x="%d" y="%d" width="10" height="10" rx="2" fill="%s"/>'
                 % (x, ly - 8, COL[b]))
        o.append('<text x="%d" y="%d" font-size="10" fill="#5a5346">%s</text>'
                 % (x + 13, ly, b))
        x += 13 + len(b) * 10.5 + 12
    o.append('</svg>')
    html = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>拼合与拆开 · v2.117</title><style>'
            'body{margin:0;background:#f2eee4;font-family:system-ui,sans-serif;padding:12px}'
            '.w{background:#faf8f3;border-radius:12px;padding:6px;max-width:1220px;'
            'margin:0 auto}svg{width:100%;height:auto;display:block}'
            '</style></head><body><div class="w">' + ''.join(o)
            + '</div></body></html>')
    out = os.path.join(ROOT, 'docs', 'pangaea-check.html')
    open(out, 'w', encoding='utf-8').write(html)
    print('已写入 %s（%.0f KB）' % (out, len(html) / 1024))


if __name__ == '__main__':
    main()
