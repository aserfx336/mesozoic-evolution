# -*- coding: utf-8 -*-
"""投影体检：陆地面积会不会被拉伸骗人，画面浪费多少。

三个量：
  A. 面积比 s —— 屏幕上 1 块地 / 球面上同 1 块地。等积投影恒为 1。
  B. 各向异性 b/a —— 同一小块地被拉成多扁的椭圆（1.0 = 不变形）。
  C. 裁到陆地后的占屏率 —— 画布只框住陆地时，多少像素真是陆。
     全球等积投影的这个数都一样（= 陆地占地球 28.6%），所以它量的
     不是投影好坏，是**这世界有多少海要陪着画**。

做法：沿岸撒点，每点取 ±0.25° 小四边形，真面积用球面公式、
屏幕面积用投影后的多边形，比值就是 s。不靠解析式，换实现也骗不了自己。

用法：
  python tools/projcheck.py --ma 120
  python tools/projcheck.py --slices          # 11 片全跑，看哪套投影最稳
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

R = 6371.0
D = 0.25          # 取样四边形半边长（度）
EARTH = 4 * math.pi * R * R     # 地球表面积 km²


# ── 读陆地点 ──────────────────────────────────────────────────────────
def rings(ma, min_area=8.0):
    p = os.path.join(ROOT, 'data', 'coast', '%d-paleomap.json' % ma)
    d = json.load(open(p, encoding='utf-8'))
    out = []
    for f in d['features']:
        r = [(float(x), float(y)) for x, y in f['geometry']['coordinates'][0]]
        if len(r) < 4:
            continue
        s = 0.0
        for i in range(len(r) - 1):
            s += r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1]
        if abs(s) / 2 < min_area:
            continue
        out.append(r)
    return out


def coast_samples(rs, step=8):
    """沿岸等步长取点。海岸线是陆地与海的交界，绕它取点对面积是无偏的。"""
    pts = []
    for r in rs:
        for i in range(0, len(r) - 2, step):
            a, b = r[i], r[i + 1]
            pts.append((0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1])))
    return pts


# ── 投影 ─────────────────────────────────────────────────────────────
def eq_rect(lon, lat, lon0=0.0):
    return math.radians(lon - lon0), math.radians(lat)


def mercator(lon, lat, lon0=0.0):
    la = math.radians(max(-85.0, min(85.0, lat)))
    return math.radians(lon - lon0), math.log(math.tan(math.pi / 4 + la / 2))


def mollweide(lon, lat, lon0=15.0):
    lam = math.radians(((lon - lon0 + 180) % 360) - 180)
    phi = math.radians(max(-89.9, min(89.9, lat)))
    th = phi
    for _ in range(8):
        den = 2 + 2 * math.cos(2 * th)
        if abs(den) < 1e-9:
            break
        th -= (2 * th + math.sin(2 * th) - math.pi * math.sin(phi)) / den
    return 2 * math.sqrt(2) / math.pi * lam * math.cos(th), math.sqrt(2) * math.sin(th)


def robinson(lon, lat, lon0=15.0):
    """Robinson 查表线性插值，表间距 5°。"""
    X = [1.0000, 0.9986, 0.9954, 0.9900, 0.9822, 0.9730, 0.9600, 0.9427,
         0.9216, 0.8962, 0.8679, 0.8350, 0.7986, 0.7597, 0.7186, 0.6732,
         0.6213, 0.5722, 0.5322]
    Y = [0.0000, 0.0620, 0.1240, 0.1860, 0.2480, 0.3100, 0.3720, 0.4340,
         0.4958, 0.5571, 0.6176, 0.6769, 0.7346, 0.7903, 0.8435, 0.8936,
         0.9394, 0.9761, 1.0000]
    lam = math.radians(((lon - lon0 + 180) % 360) - 180)
    a = min(abs(lat), 90.0) / 5.0
    i = min(int(a), 17)
    f = a - i
    x = X[i] + (X[i + 1] - X[i]) * f
    y = Y[i] + (Y[i + 1] - Y[i]) * f
    return 0.8487 * x * lam, 1.3523 * y * (1 if lat >= 0 else -1)


def equal_earth(lon, lat, lon0=15.0):
    """Equal Earth（Šavrič 2018）：等积，形状接近 Robinson。

    公式本身是闭式的（θ 用反三角，不用迭代），这是它比 Mollweide
    省事的地方；等积性质由 y 的导数与 x 的分母严格配对保证。
    """
    A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
    lam = math.radians(((lon - lon0 + 180) % 360) - 180)
    phi = math.radians(max(-89.99, min(89.99, lat)))
    th = math.asin(math.sqrt(3) / 2 * math.sin(phi))
    t2 = th * th
    t6 = t2 * t2 * t2
    t8 = t6 * t2
    x = 2 * math.sqrt(3) * lam * math.cos(th) / \
        (3 * (9 * A4 * t8 + 7 * A3 * t6 + 3 * A2 * t2 + A1))
    y = th * (A1 + A2 * t2 + A3 * t6 + A4 * t8)
    return x, y


def laea(lon, lat, lon0=15.0, lat0=15.0):
    """Lambert 方位等积。切点 (lon0, lat0)。对跖点奇异，返回 None 由上层跳过。"""
    p1 = math.radians(lat0)
    dl = math.radians((((lon - lon0) + 180) % 360) - 180)
    p = math.radians(max(-89.99, min(89.99, lat)))
    den = 1 + math.sin(p1) * math.sin(p) + math.cos(p1) * math.cos(p) * math.cos(dl)
    if den <= 1e-9:                     # 对跖点：投影到半径 2 的圆周，方向不定
        return None
    k = math.sqrt(2.0 / den)
    return k * math.cos(p) * math.sin(dl), k * (math.cos(p1) * math.sin(p) -
                                               math.sin(p1) * math.cos(p) * math.cos(dl))


# ── 指标 ─────────────────────────────────────────────────────────────
def sphere_area(quad):
    s = 0.0
    for i in range(len(quad)):
        lo1, la1 = math.radians(quad[i][0]), math.radians(quad[i][1])
        lo2, la2 = math.radians(quad[(i + 1) % len(quad)][0]), math.radians(quad[(i + 1) % len(quad)][1])
        s += (lo2 - lo1) * (2 + math.sin(la1) + math.sin(la2))
    return abs(s) * R * R / 2


def plane_area(quad):
    s = 0.0
    for i in range(len(quad)):
        x1, y1 = quad[i]
        x2, y2 = quad[(i + 1) % len(quad)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def audit(proj, pts, name, land_km2=None):
    ss, anis = [], []
    area_sum = 0.0
    xs, ys = [], []
    for lon, lat in pts:
        o = proj(lon, lat)
        if o is None:
            continue
        quad = [(lon - D, lat - D), (lon + D, lat - D),
                (lon + D, lat + D), (lon - D, lat + D)]
        pq = [proj(a, b) for a, b in quad]
        if any(q is None for q in pq):
            continue
        pq = [(x - o[0], y - o[1]) for x, y in pq]
        s = plane_area(pq) / sphere_area(quad) * (R * R)
        ss.append(s)
        area_sum += sphere_area(quad) * s
        xs += [x + o[0] for x, y in pq]
        ys += [y + o[1] for x, y in pq]
        ew = 0.5 * (dist(pq[1], pq[0]) + dist(pq[2], pq[3]))
        ns = 0.5 * (dist(pq[3], pq[0]) + dist(pq[2], pq[1]))
        if ew > 1e-12 and ns > 1e-12:
            anis.append(max(ew / ns, ns / ew))
    ss.sort()
    anis.sort()
    bw, bh = max(xs) - min(xs), max(ys) - min(ys)
    # 陆地包围盒在屏幕上有多大；陆地总面积填进去多少
    land = land_km2 if land_km2 else area_sum
    return dict(name=name, n=len(ss),
                s_med=ss[len(ss) // 2],
                s_p01=ss[int(0.01 * (len(ss) - 1))],
                s_p99=ss[int(0.99 * (len(ss) - 1))],
                anis_med=anis[len(anis) // 2],
                anis_p95=anis[int(0.95 * (len(anis) - 1))],
                anis_max=anis[-1],
                eff=land / (bw * bh * R * R) if bw * bh > 0 else 0.0)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if '--slices' in sys.argv:
        mas = [228, 201, 168, 152, 120, 85, 66]
    elif '--ma' in sys.argv:
        mas = [int(sys.argv[sys.argv.index('--ma') + 1])]
    else:
        mas = [120]

    cands = [
        ('等距圆柱', eq_rect),
        ('Web Mercator', mercator),
        ('Mollweide（现用）', mollweide),
        ('Robinson', robinson),
        ('Equal Earth', equal_earth),
        ('LAEA 15E/15N', lambda lo, la: laea(lo, la, 15.0, 15.0)),
        ('LAEA 赤道', lambda lo, la: laea(lo, la, 0.0, 0.0)),
    ]

    for ma in mas:
        rs = rings(ma)
        land_km2 = sum(sphere_area(r) for r in rs if len(r) > 3)
        pts = coast_samples(rs)
        print('\n== %d Ma：%d 个环、%d 个沿岸取样点 ==' % (ma, len(rs), len(pts)))
        print('%-18s %9s %9s %8s %8s %8s'
              % ('', '面积比中位', '面积比P1–P99', '异性中位', '异性P95', '裁到陆占屏'))
        for nm, f in cands:
            r = audit(f, pts, nm, land_km2)
            print('%-18s %9.2f %9s %8.2f %8.2f %7.1f%%'
                  % (nm, r['s_med'], '%.2f–%.2f' % (r['s_p01'], r['s_p99']),
                     r['anis_med'], r['anis_p95'], 100 * r['eff']))
    print('\n面积比 = 屏幕面积 / 球面面积，1.00 是不变。等积投影的中位恒为 1.00。')
    print('异性 = 东西向尺度 / 南北向尺度，1.00 是各向同性（圆还是圆）。')
    print('裁到陆占屏 = 画布只框陆地时，陆地占画布的比例；低就是海占了屏。')


if __name__ == '__main__':
    main()
