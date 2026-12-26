# -*- coding: utf-8 -*-
"""用真海岸线画古地理图（Mollweide 投影），并与参考图对照。

入口：
  python tools/make_paleo_map.py --test 240     # 两套模型并排，用来选模型
  python tools/make_paleo_map.py                # 正式页：11 片 + 五个参考时刻
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import json                     # noqa: E402
import subprocess               # noqa: E402

import ecosystem as E         # noqa: E402
import geocoord as C          # noqa: E402
import paleocoast as PC       # noqa: E402
import world_model as G       # noqa: E402

R = 6371.0
OCEAN = '#cfe2ea'
DEEP = '#b9d4e0'
LAND = '#8f9f74'
LAND2 = '#7d8f66'
EDGE = '#5e6b4d'
SHELF = '#9fc6d6'

# 生物群配色（与 make_pangaea_check.py 同一套）
COL = {'热带雨林': '#1f5c3d', '热带季雨林': '#2f7a4a', '热带旱季林': '#5f9a4e',
       '热带稀树草原': '#b0a04a', '副热带荒漠': '#c9a06a', '温带荒漠': '#c3b184',
       '暖温带混交林': '#4a8f63', '凉温带针叶林': '#7fae8a', '常绿阔叶林': '#3f7f57',
       '暖温带草原': '#b6ae72', '温带草原': '#a8a86a', '寒温带针叶林': '#8fb8a0',
       '苔原': '#b9c9c4', '极地荒漠': '#cfd8d6', '半干旱疏林': '#b9a05f'}

# 标签锚点：现代经纬度。逐片用同一套旋转重建，才和海岸线对得上。
LABELS = [('北美', -100.0, 45.0), ('南美', -60.0, -15.0), ('非洲', 20.0, 0.0),
          ('欧洲', 15.0, 50.0), ('亚洲', 95.0, 55.0), ('印度', 78.0, 22.0),
          ('澳洲', 134.0, -25.0), ('南极', 0.0, -80.0)]
_LBL = {}

W, H = 380, 240           # 单面板像素
LON0 = 15.0               # 投影中心经度


def mollweide(lon, lat, wrap=True):
    """Mollweide。wrap=True 时先把经度折到 ±180；多边形必须传 False。

    为什么：多边形已经解缠过了（跨日界线的环是连续的，经度可能跨 360°），
    再逐点取模会把环折起来——南极就画成一条横带、北极多出一条飞带。
    """
    lam = math.radians(((lon - LON0 + 180) % 360) - 180 if wrap
                       else (lon - LON0))
    phi = math.radians(max(-89.9, min(89.9, lat)))
    th = phi
    for _ in range(8):
        den = 2 + 2 * math.cos(2 * th)
        if abs(den) < 1e-9:
            break
        th -= (2 * th + math.sin(2 * th) - math.pi * math.sin(phi)) / den
    x = 2 * math.sqrt(2) / math.pi * lam * math.cos(th)
    y = math.sqrt(2) * math.sin(th)
    return x / 2.0 * 2.0, y          # x ∈ [-2,2] → 保持


def make_proj(x0, y0, w, h):
    # Mollweide 的 x 范围是 [-2,2]、y 是 [-1,1]，等比缩放
    s = min(w / 4.0, h / 2.0) * 0.98
    cx, cy = x0 + w / 2.0, y0 + h / 2.0

    def proj(lon, lat, wrap=True):
        x, y = mollweide(lon, lat, wrap)
        return cx + x * s, cy - y * s
    return proj


def labels(ma, model):
    """把标签锚点重建到目标时间（同一模型，所以和海岸线同源）。"""
    key = (ma, model)
    if key in _LBL:
        return _LBL[key]
    q = ','.join('%.1f,%.1f' % (lon, lat) for _, lon, lat in LABELS)
    url = ('https://gws.gplates.org/reconstruct/reconstruct_points/'
           '?points=%s&time=%d&model=%s' % (q, ma, model))
    out = []
    for _ in range(3):
        try:
            raw = subprocess.check_output(['curl', '-s', '-m', '40', url],
                                          stderr=subprocess.DEVNULL).decode()
            co = json.loads(raw)['coordinates']
            out = [(nm, c[0], c[1]) for (nm, _, _), c in zip(LABELS, co)]
            break
        except Exception:
            out = []
    _LBL[key] = out
    return out


def panel(ma, model, x0, y0, w=W, h=H, title=None, si=None):
    rings = PC.rings(ma, model)
    proj = make_proj(x0, y0, w, h)
    cid = 'c%d_%d' % (ma, int(x0))
    rx = (min(w / 4.0, h / 2.0)) * 2 * 0.98
    ry = (min(w / 4.0, h / 2.0)) * 0.98
    cx0, cy0 = x0 + w / 2.0, y0 + h / 2.0
    o = ['<g>',
         '<defs><clipPath id="%s"><ellipse cx="%.1f" cy="%.1f" rx="%.1f" '
         'ry="%.1f"/></clipPath></defs>' % (cid, cx0, cy0, rx, ry),
         '<rect x="%d" y="%d" width="%d" height="%d" rx="2" fill="%s"/>'
         % (x0, y0, w, h, DEEP)]
    # 海盆轮廓（Mollweide 的边缘）
    edge = [proj(-180 + i * 5, 0)[0] for i in range(73)]
    o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"/>'
             % (cx0, cy0, rx, ry, OCEAN))
    o.append('<g clip-path="url(#%s)">' % cid)
    # 赤道
    eq = ' '.join('%.1f,%.1f' % proj(lon, 0) for lon in range(-180, 181, 6))
    o.append('<polyline points="%s" fill="none" stroke="#a8c4d2" '
             'stroke-width="0.6" stroke-dasharray="3 3"/>' % eq)
    # 两遍：先画一圈「陆架晕」（同色粗描边），再填陆地。
    # 参考图里大陆看起来比 0 m 海岸线粗一圈，就是因为画的是陆架外缘；
    # 这里用粗描边近似那一圈，顺便把挨得近的块连起来。
    pre = []
    for ring in rings:
        pts = ' '.join('%.1f,%.1f' % proj(lon, lat, False) for lon, lat in ring)
        pre.append('<polygon points="%s" fill="none" stroke="%s" '
                   'stroke-width="5.2" stroke-linejoin="round"/>' % (pts, SHELF))
    o.extend(pre)
    for k, ring in enumerate(rings):
        pts = ' '.join('%.1f,%.1f' % proj(lon, lat, False) for lon, lat in ring)
        o.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="0.5" '
                 'stroke-linejoin="round"/>'
                 % (pts, LAND if k % 3 else LAND2, EDGE))
    if si is not None:
        # 每格一个点，不画椭圆。
        # 椭圆在这里会变成「竖条」——块在离岸轴上是窄的、在纬向上是长的，
        # 画出来像斑马纹，反而看不出分布。点只表达「这一格是什么生物群、在哪」。
        LON = C.block_lon()
        for c in E.cells(si):
            px, py = proj(LON[c['block']][si], c['lat'], False)
            r = 1.6 + 2.4 * (c['area'] / 6.0e5) ** 0.5
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" '
                     'fill-opacity="0.82"/>'
                     % (px, py, max(1.6, min(5.0, r)),
                        COL.get(c['biome'], '#999')))
    for nm, lon, lat in labels(ma, model):
        if not (-180 <= lon <= 180 and -89 < lat < 89):
            continue
        px, py = proj(lon, lat)
        if not (x0 + 12 < px < x0 + w - 12 and y0 + 24 < py < y0 + h - 6):
            continue
        o.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="#2f2a22" '
                 'text-anchor="middle" paint-order="stroke" stroke="#f2f0e6" '
                 'stroke-width="2.4">%s</text>' % (px, py, nm))
    o.append('</g>')
    o.append('<text x="%d" y="%d" font-size="13" font-weight="500" '
             'fill="#2e2a24">%s</text>'
             % (x0 + 8, y0 + 18, title or '%d Ma' % ma))
    o.append('</g>')
    return ''.join(o)


def page(panels, out, caption, cols=3, si=None):
    gap, pad = 14, 20
    rows = (len(panels) + cols - 1) // cols
    tw = pad * 2 + cols * W + (cols - 1) * gap
    th = 76 + rows * H + (rows - 1) * gap + 26
    o = ['<svg viewBox="0 0 %d %d" width="100%%" role="img">' % (tw, th),
         '<rect width="%d" height="%d" fill="#faf8f3"/>' % (tw, th),
         '<text x="%d" y="32" font-size="18" font-weight="500" fill="#2e2a24">'
         '古地理：真海岸线</text>' % pad,
         '<text x="%d" y="52" font-size="11.5" fill="#6b6455">%s</text>'
         % (pad, caption)]
    for i, (ma, model, title) in enumerate(panels):
        r, c = i // cols, i % cols
        o.append(panel(ma, model, pad + c * (W + gap),
                       66 + r * (H + gap), title=title,
                       si=None if si is None else si[i]))
    o.append('</svg>')
    html = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>古地理 · 真海岸线</title><style>'
            'body{margin:0;background:#f2eee4;font-family:system-ui,sans-serif;'
            'padding:12px}.w{background:#faf8f3;border-radius:12px;padding:6px;'
            'max-width:1240px;margin:0 auto}svg{width:100%;height:auto;display:block}'
            '</style></head><body><div class="w">' + ''.join(o)
            + '</div></body></html>')
    open(out, 'w', encoding='utf-8').write(html)
    print('已写入 %s（%.0f KB）' % (out, len(html) / 1024))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if '--test' in sys.argv:
        ma = int(sys.argv[sys.argv.index('--test') + 1])
        PC.fetch(ma, 'matthews2016')
        PC.fetch(ma, 'paleomap')
        page([(ma, 'matthews2016', '%d Ma · MATTHEWS2016' % ma),
              (ma, 'paleomap', '%d Ma · PALEOMAP' % ma)],
             os.path.join(ROOT, 'docs', 'paleo-test.html'),
             '同一时刻、两套旋转模型，同一份海岸线。看哪一套的拼合更像 Pangaea。',
             cols=2)
        return
    if '--biome' in sys.argv:
        picks = [0, 2, 4, 5, 7, 9]          # 228 / 201 / 168 / 152 / 120 / 85
        panels = [(E.SLICES[i].ma, 'paleomap', '%d Ma' % E.SLICES[i].ma, i)
                  for i in picks]
        page([(ma, model, title) for ma, model, title, _ in panels],
             os.path.join(ROOT, 'docs', 'paleo-map-biome.html'),
             'PALEOMAP 海岸线 + 同一套旋转下的 1668 个气候格（按生物群上色）。'
             '同一时刻、同一套锚点——块落在自己的陆地上。',
             cols=3, si=[p[3] for p in panels])
        return
    ref = [240, 200, 160, 120, 80, 50]
    panels = [(ma, 'paleomap', '%d Ma' % ma) for ma in ref]
    page(panels, os.path.join(ROOT, 'docs', 'paleo-map.html'),
         'PALEOMAP 旋转 + GPlates 海岸线（0 m 岸线，外圈淡蓝是陆架晕）。'
         '240 / 200 / 160 / 120 / 80 / 50 Ma——与参考图同一套时刻。'
         '50 Ma 超出气候模型的范围（止于 66 Ma），只作对照。', cols=3)


if __name__ == '__main__':
    main()
