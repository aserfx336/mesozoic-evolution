"""同一份华南岸线，放进六套模型，看它被搬到哪。

上一轮比的是「论文给的点」，这一轮比「我们自己的岸线几何」：
取 PALEOMAP 海岸线里华南那几段（现代坐标），用六套模型的旋转各转一次。
几何完全相同，只有旋转不同——所以差异全部来自模型，不来自数据。

这直接回答：我们的岸线在华南，是不是也和其他模型差 30°。

产物：docs/coast-models.html、data/coast_models.json
"""

import json
import math
import os
import sys

import pygplates

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import compare_models as M

COAST = os.path.join(ROOT, 'data', 'pmm', 'Coastlines',
                     'PALEOMAP_coastlines.gpmlz')
# 华南—东南沿海的现代包围盒
BOX = (104.0, 126.0, 14.0, 34.0)
# 华南沿海代表点（现代坐标）。用点而不是环：大陆岸线是欧亚那一整条大环，
# 从中截一段容易被板块边界切断；而点不会被切断，位置散布照样说明问题。
PTS = [
    ('上海', 121.5, 31.2), ('福州', 119.3, 26.1), ('厦门', 118.1, 24.5),
    ('香港', 114.2, 22.3), ('广州', 113.3, 23.1), ('海口', 110.3, 20.0),
    ('台北', 121.5, 25.0), ('南宁', 108.4, 22.8),
]
SLICES = [200, 150, 100]


def huanan_rings():
    """取现代坐标落在华南包围盒内的海岸线环，只要够长的。"""
    out = []
    for f in pygplates.FeatureCollection(COAST):
        g = f.get_geometry()
        if not hasattr(g, 'to_lat_lon_point_list'):
            continue
        pts = [(p.get_longitude(), p.get_latitude())
               for p in g.to_lat_lon_point_list()]
        if len(pts) < 12:
            continue
        lo = [p[0] for p in pts]
        la = [p[1] for p in pts]
        if min(lo) < BOX[0] or max(lo) > BOX[1]:
            continue
        if min(la) < BOX[2] or max(la) > BOX[3]:
            continue
        out.append(pts)
    return out


def rotate_ring(model, pts, ma):
    """逐点分区 + 旋转，**只保留主板块那一段**。

    一条环的顶点可能落在几个板块上（岸线是按板块给的，环不保证同块）。
    若把不同板块的点按原顺序连起来，旋转后它们会拉到相隔上千公里的位置上，
    画出几条细长的针——这不是模型分歧，是绘图错误。
    所以先按 plate id 投票，取点数最多的那块，按原始顺序连成一条。
    """
    if model is None:
        return None
    from collections import Counter
    rot, part = model
    got = []
    for i, (lon, lat) in enumerate(pts):
        try:
            r = part.partition_point(pygplates.PointOnSphere(lat, lon))
            if r is None:
                continue
            pid = r.get_feature().get_reconstruction_plate_id()
            q = rot.get_rotation(ma, pid) * pygplates.PointOnSphere(lat, lon)
            qlat, qlon = q.to_lat_lon()
            got.append((i, pid, (((qlon + 180) % 360) - 180), qlat))
        except Exception:
            continue
    if not got:
        return None
    main = Counter(g[1] for g in got).most_common(1)[0][0]
    seq = [(g[2], g[3]) for g in got if g[1] == main]
    return seq if len(seq) >= 3 else None


def centroid(pts):
    x = y = z = 0.0
    for lon, lat in pts:
        lo, la = math.radians(lon), math.radians(lat)
        x += math.cos(la) * math.cos(lo)
        y += math.cos(la) * math.sin(lo)
        z += math.sin(la)
    n = max(1, len(pts))
    x, y, z = x / n, y / n, z / n
    m = math.sqrt(x * x + y * y + z * z)
    if m < 1e-9:
        return 0.0, 0.0
    return (math.degrees(math.atan2(y, x)),
            math.degrees(math.asin(max(-1, min(1, z / m)))))


def gcd(a, b):
    p1, p2 = math.radians(a[1]), math.radians(b[1])
    dl = math.radians(b[0] - a[0])
    c = math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(dl)
    return math.degrees(math.acos(max(-1, min(1, c))))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    rings = huanan_rings()
    print('华南岸线环 %d 个，共 %d 点'
          % (len(rings), sum(len(r) for r in rings)))

    mods = []
    for nm, d, src, rf in M.MODELS:
        m = M.load(nm, d)
        if m:
            mods.append((nm, m, rf))
    print('模型 %d 套\n' % len(mods))

    res = {}
    for ma in SLICES:
        res[ma] = {}
        for nm, m, rf in mods:
            moved = []
            for r in rings:
                q = rotate_ring(m, r, ma)
                if q:
                    moved.append(q)
            res[ma][nm] = dict(rings=moved, frame=rf)

    # 量：每个模型把整组岸线放到哪，彼此隔多远
    print('%-8s %-14s %16s %10s %10s'
          % ('时刻', '模型', '质心(经,纬)', '离 PALEOMAP', '离最近模型'))
    summary = {}
    for ma in SLICES:
        print()
        cents = {}
        for nm, m, rf in mods:
            allpts = [p for r in res[ma][nm]['rings'] for p in r]
            if not allpts:
                continue
            c = centroid(allpts)
            cents[nm] = c
        base = cents.get('PALEOMAP')
        for nm, m, rf in mods:
            if nm not in cents:
                continue
            c = cents[nm]
            d0 = gcd(base, c) * 111.19 if base else 0
            dmin = min((gcd(c, o) * 111.19 for k, o in cents.items()
                        if k != nm), default=0)
            print('%-8d %-14s %8.1f,%7.1f %10.0f %10.0f'
                  % (ma, nm, c[0], c[1], d0, dmin))
        # 全体极差
        lats = [c[1] for c in cents.values()]
        lons = [c[0] for c in cents.values()]
        dmax = max(gcd(a, b) * 111.19 for a in cents.values()
                   for b in cents.values())
        print('  → 纬差 %.1f°，经差 %.1f°，最大相距 %.0f km'
              % (max(lats) - min(lats), max(lons) - min(lons), dmax))
        summary[ma] = dict(centroids=cents, lat_range=max(lats) - min(lats),
                           lon_range=max(lons) - min(lons), dmax=dmax)

    # 点集版：每个沿海点在六套模型下的位置
    pcs = {}
    for ma in SLICES:
        pcs[ma] = {}
        for nm, m, rf in mods:
            rot, part = m
            got = []
            for label, lon, lat in PTS:
                try:
                    r = part.partition_point(pygplates.PointOnSphere(lat, lon))
                    if r is None:
                        continue
                    pid = r.get_feature().get_reconstruction_plate_id()
                    q = rot.get_rotation(ma, pid) * pygplates.PointOnSphere(lat, lon)
                    qlat, qlon = q.to_lat_lon()
                    got.append((label, ((qlon + 180) % 360) - 180, qlat))
                except Exception:
                    continue
            pcs[ma][nm] = got
    summary_pts = {}
    for ma in SLICES:
        cs = [c for nm in pcs[ma] for c in pcs[ma][nm]]
        if cs:
            lons = [c[1] for c in cs]
            lats = [c[2] for c in cs]
            summary_pts[ma] = dict(lat_range=max(lats) - min(lats),
                                   lon_range=max(lons) - min(lons))
            print('  %d Ma 沿海 8 点：纬差 %.1f°，经差 %.1f°'
                  % (ma, summary_pts[ma]['lat_range'],
                     summary_pts[ma]['lon_range']))

    json.dump(dict(rings=[len(r) for r in rings], slices=summary,
                   points=pcs, points_summary=summary_pts,
                   models={nm: rf for nm, _, rf in mods}),
              open(os.path.join(ROOT, 'data', 'coast_models.json'), 'w',
                   encoding='utf-8'), ensure_ascii=False, indent=1,
              default=str)

    # 出图
    page(res, mods, pcs)


def page(res, mods, pcs):
    W, H = 330, 250
    GAP = 12
    n = len(SLICES)
    tw = 24 + n * (W + GAP)
    th = 92 + H + 46
    o = ['<svg viewBox="0 0 %d %d" width="100%%" role="img">' % (tw, th)]

    COL = {'PALEOMAP': '#1b5e9e', 'Matth16-pmag': '#41b6c4',
           'Merdith21': '#2e9e6b', 'Matthews16': '#c0392b',
           'Muller19': '#e08214', 'Seton12': '#8c6bb1'}

    # 统一投影范围（等距圆柱，局部）
    allp = []
    for ma in SLICES:
        for nm in res[ma]:
            for r in res[ma][nm]['rings']:
                allp.extend(r)
    if not allp:
        return
    lo0 = min(p[0] for p in allp) - 3
    lo1 = max(p[0] for p in allp) + 3
    la0 = min(p[1] for p in allp) - 3
    la1 = max(p[1] for p in allp) + 3

    for i, ma in enumerate(SLICES):
        x0 = 12 + i * (W + GAP)
        y0 = 78
        sx = W / (lo1 - lo0)
        sy = H / (la1 - la0)
        s = min(sx, sy)

        def X(lon):
            return x0 + W / 2 + (lon - (lo0 + lo1) / 2) * s

        def Y(lat):
            return y0 + H / 2 - (lat - (la0 + la1) / 2) * s

        o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="3" '
                 'fill="#0d1a26"/>' % (x0, y0, W, H))
        # 网格
        o.append('<g stroke="#1b2c38" stroke-width=".6">')
        for g in range(int(lo0 // 10 * 10), int(lo1) + 1, 10):
            o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d"/>'
                     % (X(g), y0, X(g), y0 + H))
        for g in range(int(la0 // 10 * 10), int(la1) + 1, 10):
            o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f"/>'
                     % (x0, Y(g), x0 + W, Y(g)))
        o.append('</g>')

        for nm in res[ma]:
            for r in res[ma][nm]['rings']:
                d = 'M' + ' L'.join('%.1f,%.1f' % (X(p[0]), Y(p[1]))
                                    for p in r) + ' Z'
                o.append('<path d="%s" fill="none" stroke="%s" '
                         'stroke-width="1.3" stroke-opacity=".95"/>'
                         % (d, COL.get(nm, '#999')))
        o.append('<text x="%d" y="%d" font-size="12" font-weight="500" '
                 'fill="#cfe0e8">%d Ma</text>' % (x0 + 8, y0 + 18, ma))

    o.append('</svg>')

    lg = ['<div class="lg">']
    for nm in res[SLICES[0]]:
        lg.append('<span><i style="background:%s"></i>%s</span>'
                  % (COL.get(nm, '#999'), nm))
    lg.append('</div>')

    html = ('''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<title>同一份华南岸线，六套模型</title><style>
body{margin:0;background:#f2eee4;font-family:system-ui,-apple-system,"PingFang SC",sans-serif;
 padding:16px;color:#2e2a24}
.w{background:#faf8f3;border-radius:12px;padding:18px 20px;max-width:1120px;margin:0 auto;
 box-sizing:border-box}
h1{font-size:19px;font-weight:500;margin:0 0 8px}
.sub{font-size:12.5px;line-height:1.75;color:#6b6455;margin:0 0 6px}
b{font-weight:600;color:#3c372e}
.lg{display:flex;gap:14px;flex-wrap:wrap;font-size:11.5px;color:#5a5447;margin:6px 0 10px}
.lg i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;
 vertical-align:-1px}
svg{display:block;width:100%;height:auto}
</style></head><body><div class="w">''')
    html += ('<h1>同一份华南岸线，六套模型把它搬到哪</h1>'
             '<p class="sub">几何完全相同（都是 PALEOMAP 海岸线里现代坐标落在'
             '华南包围盒内的那几段），只换旋转。所以图上的差异<b>全部来自模型</b>，'
             '不来自数据。三格分别是 200、150、100 Ma。</p>')
    html += ''.join(lg) + ''.join(o) + '</div></body></html>'
    p = os.path.join(ROOT, 'docs', 'coast-models.html')
    open(p, 'w', encoding='utf-8').write(html)
    print('\n→ %s' % p)


if __name__ == '__main__':
    main()
