# -*- coding: utf-8 -*-
"""按**打包后的分片**验收「每块地都有归属」——不看源 JSON。

口径（与前端 hitRegion 完全一致）：
  · 陆地 = land 层（岸线）；
  · 归属 = 区环（regions）∪ 补丁（patches）；
  · 无主 = 陆地 − 归属。

顺手报两个数字：
  · `patch%`：有多大比例的陆地是靠补丁层归属的（这些地在前端现在可点、可描边）；
  · `spots`：无主面积 > 0.3 度² 的碎块数（细条不算）。

用法：python312 tools/probe_own_cover.py [--verbose]
"""
import io
import os
import struct
import sys

from shapely.geometry import Polygon, box
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.path.join(ROOT, 'game', 'map')
VERBOSE = '--verbose' in sys.argv


def decode(fn):
    buf = open(fn, 'rb').read()
    assert buf[:4] == b'MZM4', fn
    nR, nU, nL, sc = struct.unpack('<HHHH', buf[4:12])
    total = struct.unpack('<I', buf[12:16])[0]
    p = 16

    def rd():
        nonlocal p
        n = sh = 0
        while True:
            b = buf[p]
            p += 1
            n += (b & 0x7F) << sh
            sh += 7
            if not (b & 0x80):
                return n

    rS = [[rd() for _ in range(rd())] for _ in range(nR)]
    uS = [[rd() for _ in range(rd())] for _ in range(nU)]
    lS = [rd() for _ in range(nL)]
    nP = rd()
    pS = [[rd() for _ in range(rd())] for _ in range(nP)]
    co = [0.0] * (total * 2)
    k = 0

    def ring(n):
        nonlocal p, k
        x0, y0 = struct.unpack('<hh', buf[p:p + 4])
        p += 4
        px, py, st = x0, y0, k
        co[k] = px / sc; co[k + 1] = py / sc; k += 2
        for _ in range(n - 1):
            v = rd(); px += (-(v + 1) // 2 if v & 1 else v >> 1)
            v = rd(); py += (-(v + 1) // 2 if v & 1 else v >> 1)
            co[k] = px / sc; co[k + 1] = py / sc; k += 2
        return co[st:k]

    reg = [[ring(n) for n in pts] for pts in rS]
    for _ in uS:
        for n in _:
            ring(n)
    land = [ring(n) for n in lS]
    pat = [[ring(n) for n in pts] for pts in pS]
    return reg, land, pat


def U(rings):
    out = []
    for q in rings:
        if len(q) < 6:
            continue
        pg = Polygon([(q[i], q[i + 1]) for i in range(0, len(q) - 1, 2)])
        if not pg.is_valid:
            pg = pg.buffer(0)
        if pg.area > 1e-9:
            out.append(pg)
    return unary_union(out) if out else None


MAPBOX = box(-180.0, -90.0, 180.0, 90.0)


def main():
    files = sorted(f for f in os.listdir(MAP) if f.endswith('.bin'))
    worst = []
    for fn in files:
        reg, land, pat = decode(os.path.join(MAP, fn))
        L = U(land)
        if L is None:
            continue
        R = U([r for rr in reg for r in rr]) or Polygon()
        P = U([r for pp in pat for r in pp]) or Polygon()
        # 量的是**画布上**的归属：源数据有环越过 ±180（等距圆柱展开写法），
        # 那部分画在画布外，不该算进"无主"。所以先裁到图幅再用差集。
        Lc = L.intersection(MAPBOX)
        un = Lc.difference(unary_union([R, P]).intersection(MAPBOX))
        comps = [g for g in getattr(un, 'geoms', [un]) if g.area >= 0.3]
        pa = P.intersection(Lc).area
        print('%s  陆地 %7.0f  归属 %7.0f（区环 %6.0f / 补丁 %5.0f = %2.0f%%）  无主 %6.2f 度²  大碎块 %d'
              % (fn, Lc.area, R.union(P).intersection(Lc).area, R.intersection(Lc).area,
                 pa, 100 * pa / max(1e-9, Lc.area), un.area, len(comps)))
        if VERBOSE:
            for g in sorted(comps, key=lambda g: -g.area)[:5]:
                c = g.centroid
                print('      %6.2f 度²  (%.1f, %.1f)' % (g.area, c.x, c.y))
        worst.append((un.area, fn, len(comps)))
    worst.sort(reverse=True)
    print('\n最差 5 帧：', ', '.join('%s %.2f 度²' % (f, a) for a, f, _ in worst[:5]))
    print('全库无主合计 %.2f 度²' % sum(a for a, _, _ in worst))


if __name__ == '__main__':
    main()
