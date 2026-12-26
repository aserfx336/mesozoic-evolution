# -*- coding: utf-8 -*-
"""叠加渲染：岸线多边形（`f['land']`）＋ seaway_v3 的判读（1/3/0/2）。

颜色：
  陆地（岸线）          橄榄绿
  v=1 浅海（0~-200 m）  青
  v=3 挖开的水          橙
  v=0 深海              深蓝
  v=2 陆地判读          与岸线一致处看不出来；不一致处（岸线是水、判读是陆）
                        涂成暗绿

用法：
    python312 tools/render_dem_overlay.py 93 --bbox -95 -72 36 54 --w 1000
"""

import json
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                                          # noqa: E402
import shapely                                              # noqa: E402
from shapely.affinity import translate                       # noqa: E402

import carve_epeiric as CE                                   # noqa: E402

C_LAND = (126, 138, 114)
C_SHALLOW = (52, 128, 148)
C_CARVED = (214, 138, 40)
C_DEEP = (12, 26, 38)
C_DEMLAND = (64, 92, 64)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ma = float(sys.argv[1]) if len(sys.argv) > 1 else 93.0
    bbox = (-95.0, -72.0, 36.0, 54.0)
    if '--bbox' in sys.argv:
        i = sys.argv.index('--bbox')
        bbox = tuple(float(x) for x in sys.argv[i + 1:i + 5])
    W = 1000
    if '--w' in sys.argv:
        W = int(sys.argv[sys.argv.index('--w') + 1])
    out = os.path.join(CE.ROOT, 'docs', 'tmp-dem-%g.png' % ma)
    if '--out' in sys.argv:
        out = sys.argv[sys.argv.index('--out') + 1]

    rm = json.load(open(CE.RM, encoding='utf-8'))
    f = min(rm['frames'], key=lambda x: abs(x['ma'] - ma))
    sw = CE.load_sw()
    k = min(sw, key=lambda x: abs(x - f['ma']))
    WW, HH, buf = sw[k]
    arr = np.frombuffer(buf, dtype=np.uint8).reshape(HH, WW)

    lon0, lon1, lat0, lat1 = bbox
    H = max(60, int(W * (lat1 - lat0) / (lon1 - lon0)))
    xs = lon0 + (np.arange(W) + .5) / W * (lon1 - lon0)
    ys = lat1 - (np.arange(H) + .5) / H * (lat1 - lat0)
    X, Y = np.meshgrid(xs, ys)

    img = np.empty((H, W, 3), dtype=np.uint8)
    img[:] = C_DEEP

    # DEM 判读（最近格）
    cc = np.clip(np.rint(X + 180).astype(int), 0, WW - 1)
    rr = np.clip(np.rint(90 - Y).astype(int), 0, HH - 1)
    v = arr[rr, cc]
    img[v == 2] = C_DEMLAND
    img[v == 1] = C_SHALLOW
    img[v == 3] = C_CARVED

    # 岸线陆地
    land = CE.land_geom(f['land'])
    lm = np.zeros(X.shape, dtype=bool)
    for g in ([land] + ([translate(land, xoff=360)] if lon0 < -150 else [])
              + ([translate(land, xoff=-360)] if lon1 > 150 else [])):
        if g is not None and not g.is_empty:
            lm |= shapely.contains_xy(g, X, Y)
    # 岸线轮廓（白）：不填陆地，否则底下的 DEM 判读全被盖住
    edge = np.zeros_like(lm)
    edge[1:-1, :] |= lm[1:-1, :] ^ lm[:-2, :]
    edge[1:-1, :] |= lm[1:-1, :] ^ lm[2:, :]
    edge[:, 1:-1] |= lm[:, 1:-1] ^ lm[:, :-2]
    edge[:, 1:-1] |= lm[:, 1:-1] ^ lm[:, 2:]
    img[edge] = (245, 245, 235)

    # 网格 5°
    for lon in range(int(np.ceil(lon0 / 5)) * 5, int(lon1) + 1, 5):
        x = int((lon - lon0) / (lon1 - lon0) * W)
        if 0 <= x < W:
            img[:, x] = (img[:, x] * .6 + np.array([200, 200, 200]) * .4).astype(np.uint8)
    for lat in range(int(np.ceil(lat0 / 5)) * 5, int(lat1) + 1, 5):
        y = int((lat1 - lat) / (lat1 - lat0) * H)
        if 0 <= y < H:
            img[y] = (img[y] * .6 + np.array([200, 200, 200]) * .4).astype(np.uint8)

    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += img[y].tobytes()

    def chunk(tag, body):
        return (struct.pack('>I', len(body)) + tag + body
                + struct.pack('>I', zlib.crc32(tag + body) & 0xffffffff))

    open(out, 'wb').write(
        b'\x89PNG\r\n\x1a\n'
        + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
        + chunk(b'IDAT', zlib.compress(bytes(raw), 6))
        + chunk(b'IEND', b''))
    print('%g Ma → %s  %dx%d  bbox=%s' % (f['ma'], out, W, H, bbox))
    print('图例：橄榄绿=岸线陆 | 深绿=岸线水但 DEM 判陆 | 青=v1 浅海 | 橙=v3 挖开 | 深蓝=v0 深海')
    print('网格 5°；横轴 %g→%g，纵轴 %g→%g' % (lon0, lon1, lat0, lat1))


if __name__ == '__main__':
    main()
