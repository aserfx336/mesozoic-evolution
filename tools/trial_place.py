# -*- coding: utf-8 -*-
"""建单元前试算落点：给定 ref 与 ma，逐帧旋转后找包含它的区。不写任何文件。

用法：改文件末尾 CASES 表（name, [lon, lat], ma 较新端, ma 较老端），再 `py tools/trial_place.py`。
注意 ma 参数是 (较小, 较大)——写反会一帧都不输出。
"""
import io, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
import mapcoord as MC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RM = os.path.join(ROOT, 'data', 'region_map_v1.json')


def shoelace(q):
    s = 0.0
    n = len(q) // 2
    for i in range(n):
        j = (i + 1) % n
        s += q[2 * i] * q[2 * j + 1] - q[2 * j] * q[2 * i + 1]
    return 0.5 * s


def build(rec):
    rs = [(q, shoelace(q)) for q in rec['rings']]
    if not rs:
        return None
    sgn = 1 if max(rs, key=lambda t: abs(t[1]))[1] > 0 else -1

    def mk(q):
        p = Polygon([(q[i], q[i + 1]) for i in range(0, len(q) - 1, 2)])
        return p if p.is_valid else p.buffer(0)
    outer = [mk(q) for q, s in rs if s * sgn > 0]
    inner = [mk(q) for q, s in rs if s * sgn < 0]
    u = unary_union([p for p in outer if not p.is_empty])
    if inner:
        u = u.difference(unary_union([p for p in inner if not p.is_empty]))
    return u


def trial(name, ref, lo, hi, blocks=None):
    print('=== %s ref=%s ma=%d-%d' % (name, ref, lo, hi))
    for fr in rm['frames']:
        t = fr['ma']
        if not (lo - 1 <= t <= hi + 1):
            continue
        plon, plat, _ = MC.to_map(ref[0], ref[1], float(t))
        p = Point(plon, plat)
        best, bd = None, 1e9
        for r in fr['regions']:
            g = build(r)
            if g is None:
                continue
            if g.contains(p):
                best, bd = (r['id'], 'in', 0.0), -1
                break
            d = g.distance(p)
            if d < bd:
                bd, best = d, (r['id'], 'near', round(d, 2))
        if best is None or bd > 2.5:
            print('  %3d Ma 落不进（最近 %s 差 %.2f）' % (t, best[0] if best else '?', bd))
        else:
            print('  %3d Ma → %-10s %-4s 古坐标 %.1f, %.1f' % (t, best[0], best[1], plon, plat))


rm = json.load(io.open(RM, encoding='utf-8'))
CASES = [
    ('bt_la_posa', [0.9, 42.1], 66.0, 72.0),
]
for c in CASES:
    trial(*c)
