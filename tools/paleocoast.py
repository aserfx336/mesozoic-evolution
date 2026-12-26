# -*- coding: utf-8 -*-
"""真海岸线：从 GPlates Web Service 取重建后的海岸多边形，简化后画图。

为什么要它：块图（50 个椭圆）只能表达「这块地大概在哪」，表达不了
「大陆长什么样」。v2.117 的三片大图仍然读不出 Pangaea 的轮廓，
所以这一版换成真几何。

数据来源：
  GET /reconstruct/coastlines/?time=<Ma>&model=<model>
  返回 GeoJSON FeatureCollection，多边形是**已重建到目标时间**的。

处理：
  · Douglas–Peucker 简化（容差按度给，默认 0.7°）——原始每片 5 万顶点，
    不简化的话 11 片渲染会卡，而且 0.7° 在这个尺度上看不出来
  · 丢弃面积过小的碎片（< 8 平方度）
  · 经度环绕：把跨 ±180 的多边形拆开，避免画出横贯全图的假边

用法：
  python tools/paleocoast.py --fetch 240 200 160 80 50 --model paleomap
  python tools/paleocoast.py --stats
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# 默认 data/coast；重投影后的岸线放在 data/coast_ea，用环境变量指过去。
COAST = os.environ.get('PALEO_COAST') or os.path.join(ROOT, 'data', 'coast')
BASE = 'https://gws.gplates.org/reconstruct/coastlines/'


def path_for(ma, model):
    return os.path.join(COAST, '%d-%s.json' % (int(round(ma)), model))


def fetch(ma, model):
    os.makedirs(COAST, exist_ok=True)
    p = path_for(ma, model)
    if os.path.exists(p) and os.path.getsize(p) > 50000:
        return p
    url = '%s?time=%d&model=%s' % (BASE, int(round(ma)), model)
    for _ in range(3):
        try:
            subprocess.check_call(['curl', '-s', '-m', '180', url, '-o', p])
            if os.path.getsize(p) > 50000:
                return p
        except Exception:
            pass
    raise RuntimeError('下载失败 %s' % url)


# ── Douglas–Peucker ────────────────────────────────────────────────────
def dp(pts, tol):
    if len(pts) < 3:
        return pts[:]
    # 先按端点连线做垂距，递归
    a, b = pts[0], pts[-1]

    def dist(p):
        if a == b:
            return math.hypot(p[0] - a[0], p[1] - a[1])
        num = abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1]))
        den = math.hypot(b[0] - a[0], b[1] - a[1])
        return num / den

    imax, dmax = 0, 0.0
    for i in range(1, len(pts) - 1):
        d = dist(pts[i])
        if d > dmax:
            imax, dmax = i, d
    if dmax > tol:
        left = dp(pts[:imax + 1], tol)
        right = dp(pts[imax:], tol)
        return left[:-1] + right
    return [a, b]


def area_deg(ring):
    s = 0.0
    for i in range(len(ring) - 1):
        s += ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1]
    return abs(s) / 2.0


def unwrap(ring, lon0):
    """把环的经度解缠到以 lon0 为中心的窗口里，跨 ±180 的多边形就不会横穿全图。"""
    out = [[ring[0][0], ring[0][1]]]
    for lon, lat in ring[1:]:
        prev = out[-1][0]
        while lon - prev > 180:
            lon -= 360
        while lon - prev < -180:
            lon += 360
        out.append([lon, lat])
    # 整体平移，让中位经度落在 lon0±180 之内
    mid = sorted(p[0] for p in out)[len(out) // 2]
    shift = 0
    while mid + shift > lon0 + 180:
        shift -= 360
    while mid + shift < lon0 - 180:
        shift += 360
    if shift:
        for p in out:
            p[0] += shift
    return out


def rings(ma, model, tol=0.7, min_area=8.0, lon0=20.0):
    p = path_for(ma, model)
    d = json.load(open(p, encoding='utf-8'))
    out = []
    for f in d['features']:
        g = f.get('geometry') or {}
        t = g.get('type')
        polys = ([g['coordinates']] if t == 'Polygon'
                 else g['coordinates'] if t == 'MultiPolygon' else [])
        for poly in polys:
            for k, ring in enumerate(poly):
                pts = [(float(x), float(y)) for x, y in ring]
                if len(pts) < 4:
                    continue
                s = dp(pts, tol)
                if len(s) < 4:
                    continue
                if k == 0 and area_deg(s) < min_area:
                    continue
                out.append(unwrap(s, lon0))
    return out


def stats():
    sys.stdout.reconfigure(encoding='utf-8')
    for fn in sorted(os.listdir(COAST)):
        if not fn.endswith('.json'):
            continue
        p = os.path.join(COAST, fn)
        d = json.load(open(p, encoding='utf-8'))
        n = sum(len(f['geometry']['coordinates'][0]) for f in d['features']
                if f['geometry']['type'] == 'Polygon')
        ma = fn.split('-')[0]
        model = fn[len(ma) + 1:-5]
        r = rings(int(ma), model)
        print('%-22s 原始 %5d 面 / %6d 点 → 简化 %4d 环 / %5d 点'
              % (fn, len(d['features']), n, len(r), sum(len(x) for x in r)))


if __name__ == '__main__':
    if '--stats' in sys.argv:
        stats()
    elif '--fetch' in sys.argv:
        i = sys.argv.index('--fetch')
        model = 'paleomap'
        if '--model' in sys.argv:
            model = sys.argv[sys.argv.index('--model') + 1]
        for a in sys.argv[i + 1:]:
            if a.startswith('--'):
                break
            print(fetch(int(a), model))
