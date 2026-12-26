# -*- coding: utf-8 -*-
"""原型：区界怎么磨才不像"低多边形"。

三个变体并排（同一帧、同一块地方，放大 4 倍）：
  A 现状（rings_of 6× + Chaikin 3 + DP 0.5 亚像素）
  B 坐标低通（沿环做高斯卷积，σ 随周长自适应）+ Chaikin 2
  C 更强的低通 + 面积守恒的轻微外扩
只用来选参数，不写正式数据。
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json

import numpy as np
from PIL import Image, ImageDraw

import build_regions as BR
import finecoast as FC
import make_region_map as MR
import timegrid as TG

ma = int(sys.argv[1]) if len(sys.argv) > 1 else 66
fi = TG.FRAMES.index(ma)


def label_map():
    regs, info = BR.frame_regions(fi)
    idx, iso = info['idx'], info['iso']
    K = len(regs)
    V0 = 2 * K
    ridx = np.full(idx.shape, -1, np.int32)
    m = idx >= 0
    nix = max([c['_ix'] for r in regs for c in r['cells']] or [0]) + 1
    lut = np.full(nix, -1, np.int32)
    for ri, r in enumerate(regs):
        for c in r['cells']:
            lut[c['_ix']] = ri
    ridx[m] = lut[idx[m]]
    free = BR.land_mask(ma) & (idx < 0) & (iso < 0)
    visles, vcomps = MR._void_isles(fi, ma, free)
    U = np.full(idx.shape, -1, np.int32)
    U[m] = ridx[m]
    U[iso >= 0] = K + iso[iso >= 0]
    for k, comp in enumerate(vcomps):
        for (a, b) in comp:
            U[a, b] = V0 + k
    L = FC.land(ma, MR.SS)
    sub = MR.upsample_label(U, MR.SS)
    sub[~L] = -1
    sub, _ = MR._bfs_fill(sub, L, maxstep=3 * MR.SS)
    sub = MR._fill_enclosed(sub)
    return sub, K, V0


def ring_perimeter(p):
    q = np.asarray(p, float)
    d = np.hypot(*(np.roll(q, -1, 0) - q).T)
    return float(d.sum())


def lowpass(pts, sigma, passes=2):
    """沿环做高斯卷积（周长方向环形边界）。σ 单位是**环的点**（≈亚像素）。"""
    q = np.array(pts, float)
    if len(q) < 8 or sigma < 0.5:
        return q
    n = len(q)
    rad = int(max(1, round(3 * sigma)))
    k = np.exp(-0.5 * (np.arange(-rad, rad + 1) / sigma) ** 2)
    k /= k.sum()
    for _ in range(passes):
        pad = np.concatenate([q[-rad:], q, q[:rad]])
        q = np.stack([np.convolve(pad[:, 0], k, 'valid'),
                      np.convolve(pad[:, 1], k, 'valid')], 1)
    return q


def deg2px(flat):
    q = np.asarray(flat, float).reshape(-1, 2)
    return np.stack([(q[:, 0] + 180.0) * MR.SS, (90.0 - q[:, 1]) * MR.SS], 1)


def draw_variant(rings, size, scale, tx, ty, mode, ss):
    img = Image.new('RGB', size, (7, 12, 18))
    d = ImageDraw.Draw(img)
    for val, rs in rings.items():
        col = (60 + (val * 37) % 150, 70 + (val * 61) % 140, 60 + (val * 83) % 120)
        for r in rs:
            if mode == 'raw':
                pts = deg2px(r)
                pts = MR.chaikin(pts, 3)
                pts = MR.dp_closed(pts, 0.5)
            elif mode == 'low':
                pts = deg2px(r)
                per = ring_perimeter(pts)
                sig = min(6.0, max(1.2, per / 700.0))
                pts = MR._lowpass(pts, sig)
                pts = MR.chaikin(pts, 2)
                pts = MR.dp_closed(pts, 0.8)
            else:
                pts = deg2px(r)
                per = ring_perimeter(pts)
                sig = np.clip(per / 500.0, 1.5, 12.0)
                pts = lowpass(pts, sig, 3)
                pts = MR.chaikin(pts, 2)
                pts = MR.dp_closed(pts, 1.0)
            xy = [(tx + x * scale, ty + y * scale) for x, y in pts]
            d.polygon(xy, fill=col)
            d.line(xy + [xy[0]], fill=(10, 16, 22), width=1)
    return img


def main():
    sub, K, V0 = label_map()
    rings = MR.shapes_sub(sub)
    # 只保留有像素的标签，避免空虚环
    rings = {k: v for k, v in rings.items() if v}
    # 视窗：地中海—中东，x 0.5..0.68、y 0.30..0.45（细格坐标）
    x0, x1 = int(0.50 * sub.shape[1]), int(0.66 * sub.shape[1])
    y0, y1 = int(0.30 * sub.shape[0]), int(0.44 * sub.shape[0])
    crop = sub[y0:y1, x0:x1]
    scale = 3.0
    size = (int(crop.shape[1] * scale), int(crop.shape[0] * scale))
    out = Image.new('RGB', (size[0], size[1] * 3 + 60), (7, 12, 18))
    dd = ImageDraw.Draw(out)
    for i, mode in enumerate(('raw', 'low', 'strong')):
        im = draw_variant(rings, size, scale, -x0 * scale, -y0 * scale, mode, MR.SS)
        out.paste(im, (0, i * (size[1] + 20) + 20))
        dd.text((8, i * (size[1] + 20) + 6), {'raw': 'A  now',
                                             'low': 'B  lowpass (sigma=perimeter/900)',
                                             'strong': 'C  lowpass (sigma=perimeter/500)'}[mode],
                fill=(230, 220, 180))
    out.save(os.path.join(MR.ROOT, 'docs', '_proto_edge.png'))
    print('saved', out.size)


if __name__ == '__main__':
    main()
