#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把几张 PNG 裁成同样大小后拼成网格（纯 Python，无 PIL）。
用法: python tools/png_grid.py <dst> <cols> <x0> <y0> <x1> <y1> <src1> <src2> ...
"""
import sys

from png_scale import read_png, write_png


def main():
    dst = sys.argv[1]
    cols = int(sys.argv[2])
    x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
    srcs = sys.argv[7:]
    cw, chh = x1 - x0, y1 - y0
    rows = (len(srcs) + cols - 1) // cols
    W, H = cw * cols, chh * rows
    out = bytearray(b'\xff' * (W * H * 4))
    for i in range(W * H):
        out[i * 4 + 3] = 255
    for i, p in enumerate(srcs):
        w, h, px = read_png(p)
        ox, oy = (i % cols) * cw, (i // cols) * chh
        for y in range(chh):
            sy = y0 + y
            if sy >= h:
                break
            for x in range(cw):
                sx = x0 + x
                if sx >= w:
                    break
                s = (sy * w + sx) * 4
                o = ((oy + y) * W + ox + x) * 4
                out[o:o + 4] = px[s:s + 4]
    write_png(dst, W, H, out)
    print(f'{len(srcs)} 张 → {W}x{H}  {dst}')


if __name__ == '__main__':
    main()
