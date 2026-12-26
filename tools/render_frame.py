# -*- coding: utf-8 -*-
"""把 region_map 的某一帧栅格化成 PNG（区填充 + 陆表海 + 落点）。

不用扫描线填环，而是**逐像素判定**：`shapely.contains_xy` 对整张点阵一次算完。
原因：`f['land']` 里有跨 180° 与极点的退化环（3 点、纬度 −91°），按环填会把
整张画布涂成陆地；而绕向也不保证（`与最大环同向=外` 只在单块内成立）。

用法：
    python312 tools/render_frame.py 93 --out docs/tmp-93.png
    python312 tools/render_frame.py 93 --bbox -100 -30 12 72 --w 1300
"""

import json
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                                          # noqa: E402
import shapely                                              # noqa: E402
from shapely.geometry import Point                          # noqa: E402

import carve_epeiric as CE                                  # noqa: E402

ROOT = CE.ROOT
RM = CE.RM

BIOME_C = {
    '寒': (150, 160, 170), '暖温带': (112, 138, 108), '湿': (96, 134, 96),
    '半湿': (132, 148, 100), '干': (178, 152, 104), '热': (150, 122, 88),
}
LAND = (126, 138, 114)
OCEAN = (12, 26, 38)
SEA = (16, 40, 58)


def col_of(prov):
    best = None
    for k, v in BIOME_C.items():
        if prov and k in prov:
            # 长键优先（「半湿」不能被「湿」先命中）
            if best is None or len(k) > len(best[0]):
                best = (k, v)
    base = best[1] if best else LAND
    return tuple(int(base[i] * .65 + LAND[i] * .35) for i in range(3))


def flat(rings):
    return [[(r[i], r[i + 1]) for i in range(0, len(r) - 1, 2)] for r in rings or []]


def union_polys(rings):
    """**按 nonzero 规则**还原（和 canvas 的 `fill('nonzero')` 一致）。

    不能把每个环都当实心多边形 union——那样内环（洞）会被填掉，图上就看不出
    「某区里挖掉一小块」。2026-11-15 就是因为这个口径差，诊断图一直是平的，
    而游戏里能看见方角缺口。
    """
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    outs, hols = [], []
    for pts in flat(rings):
        if len(pts) < 3:
            continue
        p = Polygon(pts)
        if not p.is_valid:
            p = p.buffer(0)
        if p.is_empty:
            continue
        # 绕向：平面 shoelace 的符号
        s = 0.0
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            s += x0 * y1 - x1 * y0
        (outs if s > 0 else hols).append(p)
    if not outs:
        return None
    g = unary_union(outs)
    if hols:
        g = g.difference(unary_union(hols))
    return g


def shifted(g, x0, x1):
    """把几何在经度上平移三份，解决跨 180° 的窗口。"""
    from shapely.affinity import translate
    out = [g]
    if x0 < -150:
        out.append(translate(g, xoff=360))
    if x1 > 150:
        out.append(translate(g, xoff=-360))
    return out


def mask_of(geoms, X, Y):
    m = np.zeros(X.shape, dtype=bool)
    for g in geoms:
        if g is None or g.is_empty:
            continue
        m |= shapely.contains_xy(g, X, Y)
    return m


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ma = float(sys.argv[1]) if len(sys.argv) > 1 else 93.0
    bbox = (-100.0, -30.0, 12.0, 72.0)
    if '--bbox' in sys.argv:
        i = sys.argv.index('--bbox')
        bbox = tuple(float(x) for x in sys.argv[i + 1:i + 5])
    W = 1300
    if '--w' in sys.argv:
        W = int(sys.argv[sys.argv.index('--w') + 1])
    out = os.path.join(ROOT, 'docs', 'tmp-%g.png' % ma)
    if '--out' in sys.argv:
        out = sys.argv[sys.argv.index('--out') + 1]

    src = RM
    if '--src' in sys.argv:
        src = sys.argv[sys.argv.index('--src') + 1]
    rm = json.load(open(src, encoding='utf-8'))
    f = min(rm['frames'], key=lambda x: abs(x['ma'] - ma))
    lon0, lon1, lat0, lat1 = bbox
    H = max(60, int(W * (lat1 - lat0) / (lon1 - lon0)))
    xs = lon0 + (np.arange(W) + .5) / W * (lon1 - lon0)
    ys = lat1 - (np.arange(H) + .5) / H * (lat1 - lat0)
    X, Y = np.meshgrid(xs, ys)

    img = np.empty((H, W, 3), dtype=np.uint8)
    img[:] = OCEAN

    land = CE.land_geom(f['land'])
    lmask = mask_of(shifted(land, lon0, lon1) if land is not None else [],
                    X, Y) if land is not None else np.zeros(X.shape, bool)
    img[lmask] = LAND

    # 逐区上色（只覆盖陆地）
    for r in f['regions']:
        g = union_polys(r.get('rings'))
        if g is None:
            continue
        m = mask_of(shifted(g, lon0, lon1), X, Y) & lmask
        if m.any():
            img[m] = col_of(r.get('prov'))

    # 陆表海：先 wis 后 sea（sea 是最终落盘的，压在上面）
    for nm, col in (('wis', SEA), ('sea', (14, 36, 54))):
        g = union_polys(f.get(nm))
        if g is None:
            continue
        m = mask_of(shifted(g, lon0, lon1), X, Y)
        img[m] = col

    # 描**所有**区的轮廓：看哪一块还有台阶（虚线/描边在游戏里才看得见）
    if '--allout' in sys.argv:
        for r in f['regions']:
            g = union_polys(r.get('rings'))
            if g is None:
                continue
            for gg in shifted(g, lon0, lon1):
                for poly in getattr(gg, 'geoms', [gg]):
                    for ring in [poly.exterior] + list(poly.interiors):
                        cs = list(ring.coords)
                        for i in range(len(cs) - 1):
                            x0, y0 = cs[i]
                            x1, y1 = cs[i + 1]
                            n = int(max(abs(x1 - x0) / (lon1 - lon0),
                                        abs(y1 - y0) / (lat1 - lat0)) * 900) + 1
                            for t in np.linspace(0, 1, n):
                                px = int(((x0 + (x1 - x0) * t) - lon0) / (lon1 - lon0) * W)
                                py = int((lat1 - (y0 + (y1 - y0) * t)) / (lat1 - lat0) * H)
                                if 0 <= px < W and 0 <= py < H:
                                    img[py, px] = (250, 250, 250)

    # 描一个区的轮廓（模拟游戏里「选中/占区」的白圈），用来看边界是不是台阶
    if '--outline' in sys.argv:
        rid = sys.argv[sys.argv.index('--outline') + 1]
        for r in f['regions']:
            if r.get('id') != rid:
                continue
            g = union_polys(r.get('rings'))
            if g is None:
                continue
            for gg in shifted(g, lon0, lon1):
                for poly in getattr(gg, 'geoms', [gg]):
                    for ring in [poly.exterior] + list(poly.interiors):
                        cs = list(ring.coords)
                        for i in range(len(cs) - 1):
                            x0, y0 = cs[i]
                            x1, y1 = cs[i + 1]
                            n = int(max(abs(x1 - x0) / (lon1 - lon0), abs(y1 - y0) / (lat1 - lat0)) * 900) + 1
                            for t in np.linspace(0, 1, n):
                                px = int(((x0 + (x1 - x0) * t) - lon0) / (lon1 - lon0) * W)
                                py = int((lat1 - (y0 + (y1 - y0) * t)) / (lat1 - lat0) * H)
                                for dx in (-1, 0, 1):
                                    for dy in (-1, 0, 1):
                                        xx, yy = px + dx, py + dy
                                        if 0 <= xx < W and 0 <= yy < H:
                                            img[yy, xx] = (240, 244, 240)

    # 经纬网
    step = 10
    for lon in range(int(np.ceil(lon0 / step)) * step, int(lon1) + 1, step):
        x = int((lon - lon0) / (lon1 - lon0) * W)
        if 0 <= x < W:
            img[:, x] = (img[:, x] * 0.7 + np.array([60, 74, 74]) * 0.3).astype(np.uint8)
    for lat in range(int(np.ceil(lat0 / step)) * step, int(lat1) + 1, step):
        y = int((lat1 - lat) / (lat1 - lat0) * H)
        if 0 <= y < H:
            img[y] = (img[y] * 0.7 + np.array([60, 74, 74]) * 0.3).astype(np.uint8)

    # 落点
    npt = 0
    for r in f['regions']:
        for b in (r.get('bio') or []):
            x = int((b[3] - lon0) / (lon1 - lon0) * W)
            y = int((lat1 - b[4]) / (lat1 - lat0) * H)
            if 3 <= x < W - 3 and 3 <= y < H - 3:
                img[y - 2:y + 3, x - 2:x + 3] = (232, 96, 64)
                npt += 1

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
    print('%g Ma → %s  %dx%d  bbox=%s  落点 %d' % (f['ma'], out, W, H, bbox, npt))
    print('横轴 %g→%g，纵轴 %g→%g（古经纬度，网格 10°）' % (lon0, lon1, lat0, lat1))


if __name__ == '__main__':
    main()
