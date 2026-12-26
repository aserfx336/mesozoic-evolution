# -*- coding: utf-8 -*-
"""把证据库画到海岸线上：一眼看出哪条证据被地图顶住了。

六个时刻 × Equal Earth，点按「证据要求的陆/海」与「地图实际给的陆/海」
着色。绿/蓝是过，红/橙是矛盾，灰是不计分。

产物：docs/evidence-map.html
"""

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import check_map_vs_evidence as C

W, H = 372, 196          # 单格
GAP, PAD = 10, 16
SLICES = [228, 183, 145, 120, 95, 66]
A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796


def ee(lon, lat):
    lon = ((lon - 15 + 180) % 360) - 180      # 中心经度取 15°E，与旧图一致
    lam = math.radians(lon)
    phi = math.radians(max(-89.99, min(89.99, lat)))
    th = math.asin(math.sqrt(3) / 2 * math.sin(phi))
    t2 = th * th
    t6, t8 = t2 ** 3, t2 ** 4
    x = 2 * math.sqrt(3) * lam * math.cos(th) / \
        (3 * (9 * A4 * t8 + 7 * A3 * t6 + 3 * A2 * t2 + A1))
    y = th * (A1 + A2 * t2 + A3 * t6 + A4 * t8)
    return x, y


def fit():
    xs, ys = [], []
    for lon in range(-180, 181, 5):
        for lat in (-90, -60, 0, 60, 90):
            x, y = ee(lon, lat)
            xs.append(x)
            ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


XMIN, XMAX, YMIN, YMAX = fit()
S = min(W / (XMAX - XMIN), H / (YMAX - YMIN))
OX = (W - (XMAX - XMIN) * S) / 2
OY = (H - (YMAX - YMIN) * S) / 2


def px(lon, lat):
    x, y = ee(lon, lat)
    return OX + (x - XMIN) * S, OY + (YMAX - y) * S


def panel(M, t, D, x0, y0):
    rs = C.rings_at(M, t)
    o = ['<g transform="translate(%d,%d)">' % (x0, y0),
         '<rect width="%d" height="%d" rx="3" fill="#0d1a26"/>' % (W, H)]
    # 经纬网
    o.append('<g stroke="#1b2c38" stroke-width=".6">')
    for lon in range(-180, 181, 60):
        p = [px(lon, la) for la in range(-88, 89, 4)]
        o.append('<path d="M%s" fill="none"/>'
                 % ' L'.join('%.1f,%.1f' % q for q in p))
    for lat in (-60, -30, 0, 30, 60):
        p = [px(lo, lat) for lo in range(-180, 181, 6)]
        o.append('<path d="M%s" fill="none"/>'
                 % ' L'.join('%.1f,%.1f' % q for q in p))
    o.append('</g>')

    # 陆地：每个环按 0/±360 画三遍（环可能被解缠到 200° 这种位置）
    o.append('<g fill="#42503f" stroke="#8a9d74" stroke-width=".45">')
    for r in rs:
        for off in (-360, 0, 360):
            pts = [px(lo + off, la) for lo, la in r]
            if len(pts) < 3:
                continue
            o.append('<path d="M%s Z"/>'
                     % ' L'.join('%.1f,%.1f' % q for q in pts))
    o.append('</g>')

    # 证据点
    hit = 0
    tot = 0
    for it in D['items']:
        ma, lon, lat, exp = C.pull(it)
        if exp in ('skip', 'coast') or lon is None or ma is None:
            continue
        # 每条证据只画在「离它最近的那个格」里，否则同一个点会在相邻格重复出现。
        if min(SLICES, key=lambda x: abs(x - ma)) != t or abs(ma - t) > 25:
            continue
        on = C.inside(rs, C.norm(lon), lat)
        want_land = (exp == 'land')
        ok = (on == want_land)
        tot += 1
        hit += ok
        if exp == 'land':
            col = '#5fd08a' if ok else '#ef5f5f'
        else:
            col = '#5aa8e8' if ok else '#f0a03a'
        X, Y = px(C.norm(lon), lat)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" '
                 'fill-opacity=".92" stroke="#0d1a26" stroke-width=".7">'
                 '<title>%s｜%d Ma｜%.1f°, %.1f°｜%s</title></circle>'
                 % (X, Y, 3.0 if ok else 3.6, col,
                    it['name'].replace('&', '&amp;'), round(ma), lat, lon,
                    ('陆生·落陆 ✓' if ok else '陆生·落海 ✗') if exp == 'land'
                    else ('海相·落海 ✓' if ok else '海相·落陆 ✗')))

    o.append('<text x="8" y="15" font-size="11.5" font-weight="500" '
             'fill="#cfe0e8">%d Ma</text>' % t)
    o.append('<text x="8" y="28" font-size="9.5" fill="#7e959f">'
             '本格 %d 条 · 命中 %d</text>' % (tot, hit))
    o.append('</g>')
    return ''.join(o), tot, hit


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    M = json.load(open(os.path.join(ROOT, 'data', 'coast_morph_v1.json'),
                       encoding='utf-8'))
    D = json.load(open(os.path.join(ROOT, 'data', 'evidence_v2.json'),
                       encoding='utf-8'))

    cols = 3
    grid_w = PAD * 2 + cols * W + (cols - 1) * GAP
    grid_h = PAD * 2 + 2 * (H + 26) + GAP + 30
    o = ['<svg viewBox="0 0 %d %d" width="100%%" role="img">'
         % (grid_w, grid_h)]

    # 全局口径先算一遍：页面上的总命中率必须和 check 脚本对得上，
    # 不能因为「分格时漏画一条」就变好看。
    gcache, gok, gtot = {}, 0, 0
    for it in D['items']:
        ma, lon, lat, exp = C.pull(it)
        if exp in ('skip', 'coast') or lon is None or ma is None:
            continue
        k = round(ma, 1)
        if k not in gcache:
            gcache[k] = C.rings_at(M, k)
        on = C.inside(gcache[k], C.norm(lon), lat)
        gtot += 1
        gok += (on == (exp == 'land'))

    stats = []
    for i, t in enumerate(SLICES):
        cx = PAD + (i % cols) * (W + GAP)
        cy = PAD + (i // cols) * (H + 26 + GAP)
        svg, tot, hit = panel(M, t, D, cx, cy)
        o.append(svg)
        stats.append((t, tot, hit))
    o.append('</svg>')

    # 失败清单
    bad, coast = [], []
    cache = {}
    for it in D['items']:
        ma, lon, lat, exp = C.pull(it)
        if lon is None or ma is None:
            continue
        if exp == 'coast':
            coast.append((it, ma))
            continue
        if exp == 'skip':
            continue
        k = round(ma, 1)
        if k not in cache:
            cache[k] = C.rings_at(M, k)
        on = C.inside(cache[k], C.norm(lon), lat)
        if on != (exp == 'land'):
            bad.append((it, ma, exp, on))

    rows = []
    for it, ma, exp, on in sorted(bad, key=lambda z: -z[1]):
        # v1 与 v2 字段名不同：古坐标用 pull() 统一取；沉积环境 v2 叫 facies，
        # v1 叫 record（列表）。
        if it.get('facies'):
            fac = it['facies']
        elif it.get('record'):
            fac = '；'.join(it['record'])
        else:
            fac = ''
        _, plon, plat, _ = C.pull(it)
        rows.append(
            '<tr><td>%d</td><td>%s</td><td class="%s">%s</td>'
            '<td>%s</td><td class="r">%.1f°, %.1f°</td><td class="src">%s</td>'
            '</tr>'
            % (round(ma), it['name'],
               'bad' if exp == 'land' else 'warn',
               '陆生 → 落海' if exp == 'land' else '海相 → 落陆',
               fac[:30], plat or 0, plon or 0,
               it.get('source', '')[:46]))

    tot, hit = gtot, gok
    html = ('''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>证据落图对照</title><style>
body{margin:0;background:#f2eee4;font-family:system-ui,-apple-system,"PingFang SC",sans-serif;
 padding:16px;color:#2e2a24}
.w{background:#faf8f3;border-radius:12px;padding:18px 20px;max-width:1240px;margin:0 auto;
 box-sizing:border-box}
h1{font-size:20px;font-weight:500;margin:0 0 8px}
h2{font-size:14px;font-weight:500;margin:22px 0 8px}
.sub{font-size:12.5px;line-height:1.75;color:#6b6455;margin:0 0 10px;max-width:1020px}
b{font-weight:600;color:#3c372e}
.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:11.5px;color:#5a5447;margin:4px 0 12px}
.legend i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;
 vertical-align:-1px}
svg{display:block;width:100%;height:auto}
table{border-collapse:collapse;width:100%;font-size:11.5px;margin-top:6px}
th,td{text-align:left;padding:5px 8px;border-bottom:1px solid #e6e1d4;vertical-align:top}
th{font-weight:500;color:#8a8577;font-size:10.5px}
td.r{text-align:right;font-variant-numeric:tabular-nums}
td.bad{color:#c0392b;font-weight:500}
td.warn{color:#b5762a;font-weight:500}
td.src{color:#8a8577;font-size:10.5px}
code{font-family:ui-monospace,Menlo,monospace;font-size:11px;background:#efece2;
 padding:1px 4px;border-radius:3px}
</style></head><body><div class="w">''')

    html += ('<h1>证据落图对照</h1>'
             '<p class="sub">把证据库里的每一条画到我们画的海岸线上。'
             '点的颜色 = 这条证据「要求的」与地图「给出的」是否一致。'
             '<b>绿</b>=陆生证据落在陆上，<b>蓝</b>=海相证据落在海里（都对）；'
             '<b>红</b>=陆生证据掉进海里，<b>橙</b>=海相证据被画成陆地。'
             '同一条证据只在最接近它的时刻出现（±7 Myr）。合计 %d 条，命中 %d（%.0f%%）。</p>'
             % (tot, hit, 100.0 * hit / max(1, tot)))
    html += ('<div class="legend">'
             '<span><i style="background:#5fd08a"></i>陆生·落陆</span>'
             '<span><i style="background:#5aa8e8"></i>海相·落海</span>'
             '<span><i style="background:#ef5f5f"></i>陆生·落海（矛盾）</span>'
             '<span><i style="background:#f0a03a"></i>海相·落陆（矛盾）</span>'
             '</div>')
    html += ''.join(o)

    html += ('<h2>矛盾清单</h2>'
             '<p class="sub">左栏是年代，第三栏是「证据要求 vs 地图给出」。'
             '「海相 → 落陆」几乎全部指向同一件事：<b>陆表海没有画</b>'
             '（GPlates 岸线是今天的 0 m 岸线旋转，不含当时的陆表海）。'
             '这类不是随机误差，是同一个系统性缺口。</p>'
             '<table><tr><th>Ma</th><th>证据</th><th>判定</th><th>沉积环境</th>'
             '<th class="r">古坐标</th><th>出处</th></tr>'
             + ''.join(rows) + '</table>')

    html += ('<h2>不计分但看着的点</h2><p class="sub">'
             '岸线/三角洲/萨布哈这类本来就压在岸上的证据，落哪边都不算错，'
             '只列出来备查：%s。</p>'
             % '、'.join('%s（%d Ma）' % (it['name'], round(ma))
                        for it, ma in sorted(coast, key=lambda z: -z[1])))
    html += ('<p class="sub">数据：<code>data/evidence_v2.json</code>（%d 条）· '
             '古坐标由 <code>tools/locate_evidence.py</code> 用 PALEOMAP 旋转自算 · '
             '判定由 <code>tools/check_map_vs_evidence.py</code> 给出。</p>'
             % len(D['items']))
    html += '</div></body></html>'

    p = os.path.join(ROOT, 'docs', 'evidence-map.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('已写入 %s（%.0f KB）' % (p, len(html) / 1024.0))
    print('合计 %d 条，命中 %d（%.0f%%）；矛盾 %d 条'
          % (tot, hit, 100.0 * hit / max(1, tot), len(bad)))
    for s in stats:
        print('  %3d Ma：%d 条，命中 %d' % s)


if __name__ == '__main__':
    main()
