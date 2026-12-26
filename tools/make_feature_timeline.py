# -*- coding: utf-8 -*-
"""把「11 个切片」和「6 个事件」画在同一条时间轴上。

这张图只说一件事：事件的跨度（1–13 Myr）比切片间距（13–20 Myr）小一个量级，
所以它们**不可能**用加切片解决，只能做成运行时叠加。
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import ecosystem as E        # noqa: E402

FEAT = os.path.join(ROOT, 'data', 'features_v1.json')
COL = {'hum': '#2f6b4a', 'anox': '#4a5d7a', 'arid': '#b8874a', 'warm': '#a8503f'}


def kind_of(e):
    d = e['delta']
    if d.get('o2'):
        return 'anox'
    if d.get('P_mul', 1) < 1:
        return 'arid'
    if d.get('P_mul', 1) > 1:
        return 'hum'
    return 'warm'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = json.load(open(FEAT, encoding='utf-8'))
    W, H = 980, 330
    L, R, T = 70, 40, 60
    lo, hi = 240.0, 60.0

    def x(ma):
        return L + (lo - ma) / (lo - hi) * (W - L - R)

    o = ['<svg viewBox="0 0 %d %d" width="100%%" role="img">' % (W, H),
         '<rect width="%d" height="%d" fill="#faf8f3"/>' % (W, H),
         '<text x="%d" y="32" font-size="17" font-weight="500" fill="#2e2a24">'
         '切片与事件：分辨率差一个量级</text>' % L,
         '<text x="%d" y="50" font-size="11.5" fill="#6b6455">'
         '上排是 11 个气候切片（片距 13–20 Myr），下排是 6 个事件（跨度 1–13 Myr）。'
         '事件落在切片之间，加切片解决不了。</text>' % L]

    # 时间轴
    o.append('<line x1="%.1f" y1="96" x2="%.1f" y2="96" stroke="#2e2a24" '
             'stroke-width="1"/>' % (x(lo), x(hi)))
    for ma in range(240, 59, -20):
        o.append('<line x1="%.1f" y1="96" x2="%.1f" y2="102" stroke="#2e2a24"/>' % (x(ma), x(ma)))
        o.append('<text x="%.1f" y="116" font-size="10" fill="#6b6455" '
                 'text-anchor="middle">%d</text>' % (x(ma), ma))
    o.append('<text x="%.1f" y="132" font-size="10" fill="#8a8172" '
             'text-anchor="middle">Ma</text>' % (x(lo) - 34))

    # 切片
    o.append('<text x="%d" y="160" font-size="11" fill="#5a5346">切片</text>' % (L - 58))
    for s in E.SLICES:
        o.append('<line x1="%.1f" y1="146" x2="%.1f" y2="158" stroke="#2e2a24" '
                 'stroke-width="1.4"/>' % (x(s.ma), x(s.ma)))
        o.append('<text x="%.1f" y="170" font-size="8.5" fill="#8a8172" '
                 'text-anchor="middle">%d</text>' % (x(s.ma), s.ma))

    # 事件
    o.append('<text x="%d" y="200" font-size="11" fill="#5a5346">事件</text>' % (L - 58))
    y = 196
    for i, e in enumerate(d['events']):
        y = 186 + i * 22
        c = COL[kind_of(e)]
        x0, x1 = x(e['t0']), x(e['t1'])
        w = max(3.0, x1 - x0)
        if e.get('status') == 'candidate':
            o.append('<rect x="%.1f" y="%d" width="%.1f" height="11" rx="2" '
                     'fill="none" stroke="%s" stroke-dasharray="3 2"/>'
                     % (x0, y - 8, w, c))
        else:
            o.append('<rect x="%.1f" y="%d" width="%.1f" height="11" rx="2" '
                     'fill="%s" fill-opacity=".85"/>' % (x0, y - 8, w, c))
        if x1 > W - 300:
            o.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="#3a352c" '
                     'text-anchor="end">%s</text>'
                     % (x0 - 6, y + 1, e['name']))
        else:
            o.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="#3a352c">%s</text>'
                     % (x1 + 8, y + 1, e['name']))
    # 图例
    ly = H - 18
    lx = L
    for k, name in (('hum', '湿润'), ('anox', '缺氧'), ('arid', '干旱'), ('warm', '升温')):
        o.append('<rect x="%d" y="%d" width="10" height="10" rx="2" fill="%s"/>'
                 % (lx, ly - 8, COL[k]))
        o.append('<text x="%d" y="%d" font-size="10" fill="#5a5346">%s</text>'
                 % (lx + 14, ly, name))
        lx += 14 + len(name) * 11 + 16
    o.append('<text x="%d" y="%d" font-size="10" fill="#8a8172" '
             'text-anchor="end">虚线框 = 候选（未采用）</text>' % (W - R, ly))
    o.append('</svg>')

    html = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>切片与事件</title><style>body{margin:0;background:#f2eee4;'
            'font-family:system-ui,sans-serif;padding:12px}'
            '.w{background:#faf8f3;border-radius:12px;padding:6px;max-width:1040px;'
            'margin:0 auto}svg{width:100%;height:auto;display:block}'
            '</style></head><body><div class="w">' + ''.join(o)
            + '</div></body></html>')
    out = os.path.join(ROOT, 'docs', 'features-timeline.html')
    open(out, 'w', encoding='utf-8').write(html)
    print('已写入 %s' % out)


if __name__ == '__main__':
    main()
