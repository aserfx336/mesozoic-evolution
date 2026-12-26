# -*- coding: utf-8 -*-
"""两张同机位截图逐像素比。输出差异统计 + 差异热区 + 差异图（红）。"""
import sys
from PIL import Image, ImageChops
import numpy as np

a = Image.open(sys.argv[1]).convert('RGB')
b = Image.open(sys.argv[2]).convert('RGB')
if a.size != b.size:
    print('size differs', a.size, b.size); sys.exit(1)
A = np.asarray(a).astype(int); B = np.asarray(b).astype(int)
d = np.abs(A-B).sum(axis=2)
tot = d.shape[0]*d.shape[1]
for th in (0, 6, 24, 60):
    print('差>%2d：%6d px  %.2f%%' % (th, (d>th).sum(), 100*(d>th).sum()/tot))
# 差异热区：按 64×64 块
h, w = d.shape
bs = 64
blocks = []
for y in range(0, h-bs+1, bs):
    for x in range(0, w-bs+1, bs):
        blocks.append(((d[y:y+bs, x:x+bs] > 24).sum(), x, y))
blocks.sort(reverse=True)
print('最差 8 块（阈值>24 的像素数, x, y）:', blocks[:8])
out = np.zeros((h, w, 3), dtype=np.uint8)
out[..., 0] = np.clip(d*3, 0, 255)
out[..., 1] = (A[...,1]*0.35).astype(np.uint8)
Image.fromarray(out).save(sys.argv[3])
print('saved', sys.argv[3])
