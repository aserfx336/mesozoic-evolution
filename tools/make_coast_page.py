# -*- coding: utf-8 -*-
"""画「华南沿海八点 × 六套模型」的对照图。

数据来自 tools/check_coast_models.py 写出的 data/coast_models.json。
八个点的现代坐标固定，只换旋转——所以图上每条线的长度就是模型分歧。

产物：docs/coast-models.html
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COL = {'PALEOMAP': '#1b5e9e', 'Matth16-pmag': '#41b6c4',
       'Merdith21': '#2e9e6b', 'Matthews16': '#c0392b',
       'Muller19': '#e08214', 'Seton12': '#8c6bb1'}
SLICES = ['200', '150', '100']
W, H, GAP = 336, 274, 12


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    D = json.load(open(os.path.join(ROOT, 'data', 'coast_models.json'),
                       encoding='utf-8'))
    P = D['points']
    mods = list(P[SLICES[0]].keys())

    allp = [c for ma in SLICES for nm in mods for c in P[ma][nm]]
    lo0 = min(c[1] for c in allp) - 4
    lo1 = max(c[1] for c in allp) + 4
    la0 = min(c[2] for c in allp) - 4
    la1 = max(c[2] for c in allp) + 4

    n = len(SLICES)
    tw = 24 + n * (W + GAP)
    th = 104 + H
    o = ['<svg viewBox="0 0 %d %d" width="100%%" role="img">' % (tw, th)]

    for i, ma in enumerate(SLICES):
        x0 = 12 + i * (W + GAP)
        y0 = 92
        s = min(W / (lo1 - lo0), H / (la1 - la0))

        def X(lon, x0=x0, s=s):
            return x0 + W / 2 + (lon - (lo0 + lo1) / 2) * s

        def Y(lat, y0=y0, s=s):
            return y0 + H / 2 - (lat - (la0 + la1) / 2) * s

        o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="3" '
                 'fill="#0d1a26"/>' % (x0, y0, W, H))
        o.append('<g stroke="#1b2c38" stroke-width=".6">')
        for g in range(int(lo0 // 10 * 10), int(lo1) + 1, 10):
            o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d"/>'
                     % (X(g), y0, X(g), y0 + H))
        for g in range(int(la0 // 10 * 10), int(la1) + 1, 10):
            o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f"/>'
                     % (x0, Y(g), x0 + W, Y(g)))
        o.append('</g>')

        # 同一个沿海点，六套模型落在哪
        labels = [c[0] for c in P[ma][mods[0]]]
        for label in labels:
            pts = []
            for nm in mods:
                for c in P[ma][nm]:
                    if c[0] == label:
                        pts.append((nm, c[1], c[2]))
            if len(pts) < 2:
                continue
            xs = [X(p[1]) for p in pts]
            ys = [Y(p[2]) for p in pts]
            a = xs.index(min(xs))
            b = xs.index(max(xs))
            o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" '
                     'stroke="#b9b3a2" stroke-width="1.8" '
                     'stroke-opacity=".7" stroke-linecap="round"/>'
                     % (xs[a], ys[a], xs[b], ys[b]))
            for nm, lo, la in pts:
                o.append('<circle cx="%.1f" cy="%.1f" r="2.8" fill="%s" '
                         'stroke="#0d1a26" stroke-width=".5">'
                         '<title>%s ｜ %s ｜ %.1f°, %.1f°</title></circle>'
                         % (X(lo), Y(la), COL.get(nm, '#999'),
                            nm, label, la, lo))
            # 八个点挤在一小片里，全标会叠成一坨；只标三个角上的代表点
            if label in ('上海', '海口', '南宁'):
                k = max(range(len(pts)), key=lambda j: pts[j][1])
                o.append('<text x="%.1f" y="%.1f" font-size="9" '
                         'fill="#a8bcc6">%s</text>'
                         % (X(pts[k][1]) + 6, Y(pts[k][2]) - 4, label))

        o.append('<text x="%d" y="%d" font-size="12" font-weight="500" '
                 'fill="#cfe0e8">%d Ma</text>' % (x0 + 8, y0 + 18, int(ma)))
        sm = D['points_summary'].get(ma, {})
        if sm:
            o.append('<text x="%d" y="%d" font-size="9.5" fill="#7e959f">'
                     '纬差 %.0f° · 经差 %.0f°</text>'
                     % (x0 + 8, y0 + 32, sm['lat_range'], sm['lon_range']))
    o.append('</svg>')

    lg = ['<div class="lg">']
    for nm in mods:
        lg.append('<span><i style="background:%s"></i>%s</span>'
                  % (COL.get(nm, '#999'), nm))
    lg.append('</div>')

    html = ('''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>华南沿海八点，六套模型</title><style>
body{margin:0;background:#f2eee4;font-family:system-ui,-apple-system,"PingFang SC",sans-serif;
 padding:16px;color:#2e2a24}
.w{background:#faf8f3;border-radius:12px;padding:18px 20px;max-width:1140px;margin:0 auto;
 box-sizing:border-box}
h1{font-size:19px;font-weight:500;margin:0 0 8px}
.sub{font-size:12.5px;line-height:1.75;color:#6b6455;margin:0 0 6px}
b{font-weight:600;color:#3c372e}
.lg{display:flex;gap:14px;flex-wrap:wrap;font-size:11.5px;color:#5a5447;margin:8px 0 10px}
.lg i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;
 vertical-align:-1px}
svg{display:block;width:100%;height:auto}
</style></head><body><div class="w">''')
    html += ('<h1>华南沿海八个点，六套模型把它们摆到哪</h1>'
             '<p class="sub">上海、福州、厦门、香港、广州、海口、台北、南宁——'
             '八个<b>现代坐标固定</b>的沿海点，用六套模型的旋转各转一次。'
             '每个点多出一条线 = 同一块地在不同模型里的位置差；<b>线越长，'
             '说明这个区域越没有共识</b>。三格 200 / 150 / 100 Ma，尺度统一。</p>')
    html += ''.join(lg) + ''.join(o)
    html += ('<p class="sub" style="margin-top:10px">读法：200 Ma 那一格，'
             '同一批点被摊在 <b>60° 经度</b>、<b>27° 纬度</b>的范围里——'
             '从 108°E 到 154°E。PALEOMAP（深蓝）在最西端，'
             'Matthews-pmag（青）与 Merdith21（绿）在最东端，两者几乎重合。'
             '这不是「各有各的误差」，是两派。</p>')
    html += '</div></body></html>'

    p = os.path.join(ROOT, 'docs', 'coast-models.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('已写入 %s（%.0f KB）' % (p, len(html) / 1024.0))


if __name__ == '__main__':
    main()
