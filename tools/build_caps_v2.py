# -*- coding: utf-8 -*-
"""重建极冠环（caps）——绕极点一圈、含极点顶点的那些环。

为什么要重做
------------
v2.133 的 caps 是 `build_morph.rings_at()` 里挑出来的，但那些环在进入 caps
之前已经过了 `paleocoast.rings()` 的道格拉斯-普克简化。简化是**按经纬度
平面距离**做的：绕极环在平面里是一条横向长带，极点附近的顶点密集而近，
被判为冗余删掉——环还在，但**不再围住极点**。渲染时按「绕极」走扇形填充，
填出来就是一个缺一大块的圆盘。93 Ma 南极西半球整片消失，根因在这里。

做法
----
直接从 `data/coast_ea/<帧>-paleomap.json`（已按板块搬 + 真极移转过）读原始
多边形，不做任何简化，只做：
  1. 判断这个环是否围住极点（在未解缠的经度里做射线法，取 0°/90° 两条经线）
  2. 经度解缠（相邻点差 >180 就 ±360）
  3. 量化到 0.1°，去掉连续重复点
  4. 顶点数上限 720：超过就按**弧长**均匀抽稀（不是按平面距离），
     这样极点段的密度不会被压掉

产物：data/caps_v2.json（34 帧，每帧若干环；没有极冠的帧不出现在表里）

用法：python tools/build_caps_v2.py
"""

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EA = os.environ.get('PALEO_COAST') or os.path.join(ROOT, 'data', 'coast_ea')
# v2.159：底图换模型，帧文件名后缀跟着换
MODEL = os.environ.get('PALEO_MODEL') or 'paleomap'
RAW = os.path.join(ROOT, 'data', 'coast')
OUT = os.path.join(ROOT, 'data', 'caps_v2.json')

MAXN = 720


def frames():
    return list(range(228, 67, -5)) + [66]


def src(ma):
    p = os.path.join(EA, '%d-%s.json' % (ma, MODEL))
    if os.path.exists(p):
        return p
    return os.path.join(RAW, '%d-%s.json' % (ma, MODEL))


def exteriors(path):
    d = json.load(open(path, encoding='utf-8'))
    out = []
    for f in d['features']:
        g = f.get('geometry') or {}
        t = g.get('type')
        polys = ([g['coordinates']] if t == 'Polygon'
                 else g['coordinates'] if t == 'MultiPolygon' else [])
        for poly in polys:
            if not poly:
                continue
            ring = [(float(x), float(y)) for x, y in poly[0]]
            if len(ring) >= 4:
                out.append(ring)
    return out


def unwrap(ring, lon0=0.0):
    out = []
    prev = None
    for lo, la in ring:
        x = lo
        if prev is not None:
            while x - prev > 180.0:
                x -= 360.0
            while x - prev < -180.0:
                x += 360.0
        out.append((x, la))
        prev = x
    return out


def contains(ring, lon, lat):
    k = False
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        if ((y1 > lat) != (y2 > lat)) and \
                (lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1):
            k = not k
    return k


def pole_of(ring):
    """这个环是不是「绕极点一圈」？返回 +1（北）/ -1（南）/ 0。

    不能用射线法判：绕极环在「经度-纬度」平面里根本不是一个闭合多边形——
    它的首尾两点是同一个物理点，经度却差 360°（例如 123 → 491），
    闭合边横着拉过整条纬度带，射线法判出来永远是「不在里面」。

    可靠的判据是**解缠后的首尾经度差**：绕极一圈必然差 ±360（±容差），
    再要求平均纬度在极区。这样 93 Ma 那条 347 点的南极环（123→491）才认得出，
    而横跨日界线的普通大陆环（首尾差几十度）不会被误判。
    """
    n = len(ring)
    lo0 = min(q[0] for q in ring)
    lo1 = max(q[0] for q in ring)
    if lo1 - lo0 < 340:
        return 0
    d = ring[-1][0] - ring[0][0]
    if abs(abs(d) - 360.0) > 25.0:
        return 0
    mlat = sum(q[1] for q in ring) / n
    if abs(mlat) < 55.0:
        return 0
    return 1 if mlat > 0 else -1


def arc_resample(ring, n):
    """按**球面弧长**均匀取 n 个点（保极点段）。"""
    pts = ring[:-1] if ring[0] == ring[-1] else ring
    m = len(pts)
    seg = []
    total = 0.0
    for i in range(m):
        a, b = pts[i], pts[(i + 1) % m]
        d = math.hypot((b[0] - a[0]) * math.cos(math.radians((a[1] + b[1]) / 2)),
                       b[1] - a[1])
        seg.append((total, d, a, b))
        total += d
    if total <= 0:
        return ring
    out = []
    for k in range(n):
        s = total * k / n
        lo, hi = 0, len(seg) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if seg[mid][0] <= s:
                lo = mid
            else:
                hi = mid - 1
        t0, d, a, b = seg[lo]
        f = (s - t0) / d if d > 1e-12 else 0.0
        out.append([round(a[0] + (b[0] - a[0]) * f, 1),
                    round(a[1] + (b[1] - a[1]) * f, 1)])
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    caps, used = {}, 0
    for ma in frames():
        p = src(ma)
        if not os.path.exists(p):
            continue
        rs = []
        for ring in exteriors(p):
            if max(abs(q[1]) for q in ring) < 60:
                continue                      # 高纬都不去，不可能是极冠
            u = unwrap(ring)
            if not pole_of(u):
                continue
            lo0 = min(q[0] for q in u)
            lo1 = max(q[0] for q in u)
            if lo1 - lo0 > 350:
                # 真绕极：首尾要接上（原始环多半已在 ±180 断开）
                pass
            if len(u) > MAXN:
                u = arc_resample(u, MAXN)
            else:
                u = [[round(a, 1), round(b, 1)] for a, b in u]
            # 去掉连续重复点
            q = []
            for a in u:
                if not q or a != q[-1]:
                    q.append(a)
            rs.append([v for a in q for v in a])
            used += 1
        if rs:
            caps[str(ma)] = rs
            print('%3d Ma  极冠环 %d  点数 %s'
                  % (ma, len(rs), [len(r) // 2 for r in rs]))

    js = json.dumps({'_doc': '极冠环（围住极点的海岸线环），取自 data/coast_ea，'
                             '不做平面简化，只按弧长抽稀。坐标×1（度，0.1 精度）。'
                             '由 tools/build_caps_v2.py 生成。',
                     'times': sorted(int(k) for k in caps), 'caps': caps},
                    ensure_ascii=False, separators=(',', ':'))
    open(OUT, 'w', encoding='utf-8').write(js)
    print('\n%d 个极冠环 → %s（%.0f KB）'
          % (used, OUT, os.path.getsize(OUT) / 1024))


if __name__ == '__main__':
    main()
