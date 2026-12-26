# -*- coding: utf-8 -*-
"""诊断渲染：把「陆地 / 区 / 幽灵陆地 / 陆表海」四层分开上色。

幽灵陆地 = 岸线说是陆地，但既不属于任何区、也不在水里（`sea` / `wis`）。
它在游戏里就是一块没有任何生物群系的平板色，看起来像「凭空多出来的陆地」。

用法：python312 tools/diag_ghost.py 178 --bbox 30 110 20 75 --w 1100
"""

import json
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                                          # noqa: E402
import shapely                                              # noqa: E402
from shapely.geometry import Polygon                        # noqa: E402
from shapely.ops import unary_union                          # noqa: E402

import carve_epeiric as CE                                  # noqa: E402

OCEAN = (10, 22, 32)
LAND = (86, 96, 88)         # 陆底色：灰绿（区外的陆地才留这个色）
GHOST = (232, 40, 190)      # 幽灵陆地：洋红
SEA = (14, 46, 66)


def union_polys(rings):
    g = None
    for ring in rings or []:
        pts = [(ring[i], ring[i + 1]) for i in range(0, len(ring) - 1, 2)]
        if len(pts) < 3:
            continue
        p = Polygon(pts)
        if not p.is_valid:
            p = p.buffer(0)
        if p.is_empty:
            continue
        g = p if g is None else g.union(p)
    return g


def shifted(g, x0, x1):
    from shapely.affinity import translate
    out = [g]
    if x0 < -150:
        out.append(translate(g, xoff=360))
    if x1 > 150:
        out.append(translate(g, xoff=-360))
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ma = float(sys.argv[1]) if len(sys.argv) > 1 else 178.0
    bbox = (30.0, 110.0, 20.0, 75.0)
    if '--bbox' in sys.argv:
        i = sys.argv.index('--bbox')
        bbox = tuple(float(x) for x in sys.argv[i + 1:i + 5])
    W = 1100
    if '--w' in sys.argv:
        W = int(sys.argv[sys.argv.index('--w') + 1])
    out = os.path.join(CE.ROOT, 'docs', 'tmp-ghost-%g.png' % ma)
    if '--out' in sys.argv:
        out = sys.argv[sys.argv.index('--out') + 1]

    rm = json.load(open(CE.RM, encoding='utf-8'))
    f = min(rm['frames'], key=lambda x: abs(x['ma'] - ma))
    lon0, lon1, lat0, lat1 = bbox
    H = max(60, int(W * (lat1 - lat0) / (lon1 - lon0)))
    xs = lon0 + (np.arange(W) + .5) / W * (lon1 - lon0)
    ys = lat1 - (np.arange(H) + .5) / H * (lat1 - lat0)
    X, Y = np.meshgrid(xs, ys)

    def mask(g):
        if g is None or g.is_empty:
            return np.zeros(X.shape, bool)
        m = np.zeros(X.shape, bool)
        for gg in shifted(g, lon0, lon1):
            m |= shapely.contains_xy(gg, X, Y)
        return m

    img = np.empty((H, W, 3), dtype=np.uint8)
    img[:] = OCEAN

    land = CE.land_geom(f['land'])
    lm = mask(land)
    img[lm] = LAND

    gs = [union_polys(r.get('rings')) for r in f['regions']]
    gs = [g for g in gs if g is not None and not g.is_empty]
    U = unary_union(gs)
    um = mask(U)
    img[um] = (78, 108, 74)

    ghost = land.difference(U)
    wat = None
    for nm in ('wis', 'sea'):
        w = union_polys(f.get(nm))
        if w is not None:
            wat = w if wat is None else wat.union(w)
    if wat is not None:
        ghost = ghost.difference(wat)
    gm = mask(ghost)
    img[gm] = GHOST
    if wat is not None:
        img[mask(wat)] = SEA

    step = 10
    for lon in range(int(np.ceil(lon0 / step)) * step, int(lon1) + 1, step):
        x = int((lon - lon0) / (lon1 - lon0) * W)
        if 0 <= x < W:
            img[:, x] = (img[:, x] * .75 + np.array([60, 74, 74]) * .25).astype(np.uint8)
    for lat in range(int(np.ceil(lat0 / step)) * step, int(lat1) + 1, step):
        y = int((lat1 - lat) / (lat1 - lat0) * H)
        if 0 <= y < H:
            img[y] = (img[y] * .75 + np.array([60, 74, 74]) * .25).astype(np.uint8)

    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += img[y].tobytes()

    def chunk(tag, body):
        return (struct.pack('>I', len(body)) + tag + body
                + struct.pack('>I', zlib.crc32(tag + body) & 0xffffffff))

    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(bytes(raw), 6))
           + chunk(b'IEND', b''))
    open(out, 'wb').write(png)

    garea = ghost.area
    print('%g Ma → %s  %dx%d' % (f['ma'], out, W, H))
    print('窗口内幽灵 %d px / 陆地 %d px' % (int(gm.sum()), int(lm.sum())))
    gb = [g for g in getattr(ghost, 'geoms', [ghost]) if g.area > 0.5]
    gb.sort(key=lambda g: -g.area)
    print('幽灵块 %d 个（>0.5°²），最大 8 个：' % len(gb))
    for g in gb[:8]:
        b = g.bounds
        print('   %7.1f °²  lon %.1f..%.1f  lat %.1f..%.1f' % (g.area, b[0], b[2], b[1], b[3]))


if __name__ == '__main__':
    main()
