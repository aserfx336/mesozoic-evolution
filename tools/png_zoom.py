#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""整数倍最近邻放大 + 裁剪，用来把局部看得更清（png_scale 只能缩）。

用法: python tools/png_zoom.py <src> <dst> <x0> <y0> <x1> <y1> <k>
"""
import sys

from png_scale import read_png, write_png


def main():
    src, dst = sys.argv[1], sys.argv[2]
    x0, y0, x1, y1, k = (int(v) for v in sys.argv[3:8])
    w, h, px = read_png(src)
    x1, y1 = min(x1, w), min(y1, h)
    W, H = (x1 - x0) * k, (y1 - y0) * k
    out = bytearray(W * H * 4)
    for y in range(H):
        sy = y0 + y // k
        for x in range(W):
            sx = x0 + x // k
            s = (sy * w + sx) * 4
            o = (y * W + x) * 4
            out[o:o + 4] = px[s:s + 4]
    write_png(dst, W, H, out)
    print(f'{src} [{x0},{y0},{x1},{y1}] x{k} -> {W}x{H}')


if __name__ == '__main__':
    main()
