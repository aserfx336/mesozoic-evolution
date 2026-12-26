# -*- coding: utf-8 -*-
"""把「同一点在不同模型里被摆在哪」画成哑铃图。

每一行是一个地点，横轴是古纬度。同一个点在不同模型里的位置用圆点标出，
用一条线连起来——线越长，说明模型之间越不一致。

这比读表格直观：一眼能看出「欧洲侏罗纪到底在 20°N 还是 40°N」这种事，
在文献里是同时成立的两种说法。

产物：docs/model-spread.html
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

# 与 compare_models.py 的颜色约定一致：同一模型在两张图里同色
# 配色跟着参考系走，不跟着模型走：冷色 = 古地磁参考系，暖色 = 地幔参考系。
# 否则图例是红点却写在「偏冷的一组」里，读图的人会立刻发现不对。
COLORS = {
    'PALEOMAP': '#1b5e9e',       # pmag
    'Matth16-pmag': '#41b6c4',   # pmag
    'Merdith21': '#2e9e6b',      # pmag
    'Matthews16': '#c0392b',     # mantle
    'Muller19': '#e08214',       # mantle
    'Seton12': '#8c6bb1',        # mantle
}
FRAME = {
    'PALEOMAP': 'pmag', 'Matth16-pmag': 'pmag', 'Merdith21': 'pmag',
    'Matthews16': 'mantle', 'Muller19': 'mantle', 'Seton12': 'mantle',
}

W, ROW, PADL, PADR = 860, 34, 168, 96
TOPH = 74


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    D = json.load(open(os.path.join(ROOT, 'data', 'model_compare.json'),
                       encoding='utf-8'))
    pts = D['points']
    mods = [m for m in D['models']]
    H = TOPH + ROW * len(pts) + 58

    # 横轴范围按数据取整
    allv = [v[1] for p in pts for v in p['vals'].values()]
    lo = int(min(allv) // 10 * 10) - 5
    hi = int(max(allv) // 10 * 10) + 5
    X0, X1 = PADL, W - PADR

    def X(lat):
        return X0 + (lat - lo) / float(hi - lo) * (X1 - X0)

    o = ['<svg viewBox="0 0 %d %d" width="100%%" role="img">' % (W, H),
         '<rect width="%d" height="%d" fill="#faf8f3"/>' % (W, H)]

    # 网格与轴
    for g in range(lo, hi + 1, 20):
        x = X(g)
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" '
                 'stroke-width="%.1f"/>'
                 % (x, TOPH - 10, x, TOPH + ROW * len(pts),
                    '#c9c3b2' if g else '#8a8577', 1.2 if g == 0 else .7))
        o.append('<text x="%.1f" y="%d" font-size="9.5" fill="#8a8577" '
                 'text-anchor="middle">%+d°</text>'
                 % (x, TOPH - 16, g))
    o.append('<text x="%d" y="%d" font-size="10" fill="#8a8577" '
             'text-anchor="middle">古纬度（北正南负）</text>'
             % ((X0 + X1) // 2, TOPH - 34))

    for i, p in enumerate(pts):
        y = TOPH + i * ROW + ROW // 2
        vs = [(n, v) for n, v in p['vals'].items() if n in COLORS]
        if not vs:
            continue
        ls = [v[1] for _, v in vs]
        # 连线：跨度过 8° 才画，太小就只显示点
        if max(ls) - min(ls) > 3:
            o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" '
                     'stroke="#c8c2b0" stroke-width="2.2" '
                     'stroke-linecap="round"/>'
                     % (X(min(ls)), y, X(max(ls)), y))
        for n, v in sorted(vs, key=lambda z: z[1][1]):
            c = COLORS[n]
            r = 4.6 if FRAME.get(n) == 'pmag' else 4.6
            o.append('<circle cx="%.1f" cy="%d" r="%.1f" fill="%s" '
                     'stroke="#faf8f3" stroke-width="1.1">'
                     '<title>%s ｜ %s ｜ %.1f°</title></circle>'
                     % (X(v[1]), y, r, c, n, p['name'], v[1]))
        o.append('<text x="%d" y="%d" font-size="11" fill="#2e2a24" '
                 'text-anchor="end">%s</text>' % (PADL - 12, y + 4,
                                                 p['name'][:18]))
        o.append('<text x="%d" y="%d" font-size="9.5" fill="#8a8577" '
                 'text-anchor="end">%d Ma</text>'
                 % (PADL - 12, y + 16, p['ma']))
        o.append('<text x="%d" y="%d" font-size="10" fill="#9a8d76" '
                 '>%+.1f°</text>'
                 % (X1 + 12, y + 4, max(ls) - min(ls)))

    # 「纬差」标题放在最上面一行，避免和最后一个刻度挤在一起
    o.append('<text x="%d" y="%d" font-size="9.5" fill="#8a8577" '
             'text-anchor="middle">纬差</text>' % (X1 + 24, TOPH - 34))
    o.append('</svg>')

    # 图例
    lg = ['<div class="lg">']
    for n in mods:
        if n not in COLORS:
            continue
        lg.append('<span><i style="background:%s"></i>%s <em>%s</em></span>'
                  % (COLORS[n], n, FRAME.get(n, '')))
    lg.append('</div>')

    html = ('''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>同一点在六套模型里的位置</title><style>
body{margin:0;background:#f2eee4;font-family:system-ui,-apple-system,"PingFang SC",sans-serif;
 padding:16px;color:#2e2a24}
.w{background:#faf8f3;border-radius:12px;padding:18px 20px;max-width:940px;margin:0 auto;
 box-sizing:border-box}
h1{font-size:20px;font-weight:500;margin:0 0 8px}
h2{font-size:14px;font-weight:500;margin:20px 0 8px}
.sub{font-size:12.5px;line-height:1.75;color:#6b6455;margin:0 0 6px}
b{font-weight:600;color:#3c372e}
.lg{display:flex;gap:14px;flex-wrap:wrap;font-size:11.5px;color:#5a5447;margin:2px 0 10px}
.lg i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;
 vertical-align:-1px}
.lg em{font-style:normal;color:#9a8d76;font-size:10.5px}
svg{display:block;width:100%;height:auto}
code{font-family:ui-monospace,Menlo,monospace;font-size:11px;background:#efece2;
 padding:1px 4px;border-radius:3px}
</style></head><body><div class="w">''')
    nmodel = len([n for n in mods if n in COLORS])
    html += ('<h1>同一个点，%d 套模型摆在哪儿</h1>' % nmodel) + (
             '<p class="sub">每一行是一个化石点，横轴是<b>古纬度</b>。'
             '同一点在不同模型里的位置用圆点标出，线越长分歧越大。'
             '颜色偏冷的是<b>古地磁参考系</b>，偏暖的是<b>地幔参考系</b>——'
             '参考系不同，量到的不是同一个东西，不能直接比。</p>')
    html += ''.join(lg)
    html += ''.join(o)
    html += ('<h2>看图要知道的三件事</h2>'
             '<p class="sub">1）<b>同一参考系内纬度很稳</b>：PALEOMAP 与 '
             'Matthews 的古地磁版，纬度差中位只有 1.7°。'
             '2）<b>跨参考系立刻散开</b>：加进地幔参考系，纬度差中位 8.3°、最大 22.5°。'
             '3）<b>经度比纬度更不可信</b>：同参考系内经度差中位 10.8°，'
             '因为古地磁只给倾角和偏角，<b>给不出古经度</b>。</p>'
             '<p class="sub">数据：<code>data/model_compare.json</code>，'
             '由 <code>tools/compare_models.py</code> 生成；'
             '模型文件取自 <code>repo.gplates.org</code> 官方仓。</p>')
    html += '</div></body></html>'

    p = os.path.join(ROOT, 'docs', 'model-spread.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('已写入 %s（%.0f KB）' % (p, len(html) / 1024.0))


if __name__ == '__main__':
    main()
