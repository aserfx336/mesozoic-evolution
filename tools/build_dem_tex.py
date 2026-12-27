# -*- coding: utf-8 -*-
"""烘焙 GPU 地图用的古高程图集（WebGL 地图渲染器，v2026.5xx）。

输入：data/seaway_m16_z.json（Matthews16 古高程，1°，34 帧 228→66 Ma，RLE，含海深）
输出：game/data/demtex.js —— window.DEMTEX = {cols, rows, cw, ch, w, h, keys, jpg}

编码：
  · 一帧一格，格宽 362（经度左右各多抄 1 列，GPU 双线性采样跨 ±180° 不会串到隔壁格），
    格高 183（南北各多抄 1 行）。6×6 排成 2172×1098 的灰度图集。
  · 灰度值 = 128 + sign(z)·sqrt(|z|)·K（海平面 = 128；近岸 10 m 就有 5 级，
    5000 m 高山 ≈ 241，-6000 m 深海 ≈ 4）。sqrt 让低地/浅海分辨率最高。
  · 先做 σ≈0.8° 的轻微高斯：1° 台阶直接放大会出现方格斜纹，JPEG 也更好压。
  · 灰度 JPEG（无色度），质量 88。浏览器 `Image` 解码后一次 texImage2D 上传，
    换帧不再上传，只换着色器里的两个格子坐标。

用法：python tools/build_dem_tex.py [--q 88] [--check]
"""
import argparse
import base64
import io
import json
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'seaway_m16_z.json')
OUT = os.path.join(ROOT, 'game', 'data', 'demtex.js')
K = 1.6


def gblur(a, s):
    r = int(s * 3 + 1)
    x = np.arange(-r, r + 1, dtype=np.float32)
    k = np.exp(-(x * x) / (2 * s * s)); k /= k.sum()
    # 经向循环、纬向夹边
    a = np.concatenate([a[:, -r:], a, a[:, :r]], axis=1)
    a = np.apply_along_axis(lambda v: np.convolve(v, k, mode='valid'), 1, a)
    a = np.concatenate([np.repeat(a[:1], r, 0), a, np.repeat(a[-1:], r, 0)], axis=0)
    a = np.apply_along_axis(lambda v: np.convolve(v, k, mode='valid'), 0, a)
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--q', type=int, default=88)
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    d = json.load(io.open(SRC, encoding='utf-8'))
    w, h = d['w'], d['h']
    keys = sorted(d['frames'].keys(), key=lambda k: -float(k))
    cols = 6
    rows = (len(keys) + cols - 1) // cols
    cw, ch = w + 2, h + 2
    atlas = np.full((rows * ch, cols * cw), 4, dtype=np.uint8)
    for i, key in enumerate(keys):
        fr = d['frames'][key]
        z = np.zeros(w * h, dtype=np.float32)
        p = 0
        for j in range(0, len(fr), 2):
            z[p:p + fr[j + 1]] = fr[j]
            p += fr[j + 1]
        z = gblur(z.reshape(h, w), 0.8)
        c = 128 + np.sign(z) * np.sqrt(np.abs(z)) * K
        c = np.clip(np.round(c), 1, 255).astype(np.uint8)
        c = np.concatenate([c[:, -1:], c, c[:, :1]], axis=1)
        c = np.concatenate([c[:1], c, c[-1:]], axis=0)
        r0, c0 = (i // cols) * ch, (i % cols) * cw
        atlas[r0:r0 + ch, c0:c0 + cw] = c
    buf = io.BytesIO()
    Image.fromarray(atlas, 'L').save(buf, 'JPEG', quality=a.q, optimize=True, progressive=False)
    jpg = buf.getvalue()
    meta = {'cols': cols, 'rows': rows, 'cw': cw, 'ch': ch, 'w': atlas.shape[1], 'h': atlas.shape[0],
            'k': K, 'keys': [float(k) for k in keys],
            'jpg': 'data:image/jpeg;base64,' + base64.b64encode(jpg).decode('ascii')}
    print('atlas', atlas.shape, 'jpeg', len(jpg), 'bytes')
    if a.check:
        return
    with io.open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write('// 自动生成：tools/build_dem_tex.py（别手改）。GPU 地图的古高程图集，见该脚本头注释。\n')
        f.write('window.DEMTEX=' + json.dumps(meta, separators=(',', ':'), ensure_ascii=False) + ';\n')
    print('wrote', OUT, os.path.getsize(OUT))


if __name__ == '__main__':
    main()
