#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""裁切 + 整数倍放大（最近邻），用于把局部放大到看得清。
用法: python tools/png_crop.py <src> <dst> <x0> <y0> <x1> <y1> [scale]
"""
import sys

from png_scale import read_png, write_png


def main():
    src, dst = sys.argv[1], sys.argv[2]
    x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
    k = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    w, h, px = read_png(src)
    x0 = max(0, min(w - 1, x0)); x1 = max(x0 + 1, min(w, x1))
    y0 = max(0, min(h - 1, y0)); y1 = max(y0 + 1, min(h, y1))
    cw, chh = x1 - x0, y1 - y0
    nw, nh = cw * k, chh * k
    op = bytearray(nw * nh * 4)
    for y in range(nh):
        sy = y0 + y // k
        for x in range(nw):
            sx = x0 + x // k
            s = (sy * w + sx) * 4
            o = (y * nw + x) * 4
            op[o:o + 4] = px[s:s + 4]
    write_png(dst, nw, nh, op)
    print(f'{src} {w}x{h} -> crop {cw}x{chh} @({x0},{y0}) -> {nw}x{nh}')


if __name__ == '__main__':
    main()
