# -*- coding: utf-8 -*-
"""把剪贴板截图裁一块放大存 PNG（只为看清细节，不进构建链）。

自带 PNG 解码（zlib + 逐行反滤波），因为本机没有 PIL / matplotlib。
用法：python312 tools/crop_png.py 输入.png 输出.png x0 y0 x1 y1 [放大倍数]
"""

import struct
import sys
import zlib

import numpy as np


def read_png(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n'
    p = 8
    w = h = bd = ct = None
    idat = b''
    plte = None
    while p < len(d):
        ln = struct.unpack('>I', d[p:p + 4])[0]
        tag = d[p + 4:p + 8]
        body = d[p + 8:p + 8 + ln]
        p += 12 + ln
        if tag == b'IHDR':
            w, h, bd, ct = struct.unpack('>IIBB', body[:10])
        elif tag == b'IDAT':
            idat += body
        elif tag == b'PLTE':
            plte = body
        elif tag == b'IEND':
            break
    assert bd == 8, '只支持 8 位'
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(idat)
    stride = w * ch
    out = np.zeros((h, stride), dtype=np.uint8)
    prev = np.zeros(stride, dtype=np.uint8)
    q = 0
    for y in range(h):
        ft = raw[q]
        q += 1
        line = np.frombuffer(raw[q:q + stride], dtype=np.uint8).astype(np.int16).copy()
        q += stride
        if ft == 0:
            pass
        elif ft == 1:
            for i in range(ch, stride):
                line[i] = (line[i] + line[i - ch]) & 0xFF
        elif ft == 2:
            line = (line + prev) & 0xFF
        elif ft == 3:
            for i in range(stride):
                a = line[i - ch] if i >= ch else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ft == 4:
            for i in range(stride):
                a = int(line[i - ch]) if i >= ch else 0
                b = int(prev[i])
                c = int(prev[i - ch]) if i >= ch else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y] = line.astype(np.uint8)
        prev = out[y]
    img = out.reshape(h, w, ch)
    if ct == 3:
        pal = np.frombuffer(plte, dtype=np.uint8).reshape(-1, 3)
        img = pal[img[:, :, 0]]
    elif ct == 0:
        img = np.repeat(img, 3, axis=2)
    elif ct == 4:
        img = np.repeat(img[:, :, :1], 3, axis=2)
    return img[:, :, :3]


def write_png(path, img):
    h, w, _ = img.shape
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += img[y].astype(np.uint8).tobytes()

    def chunk(tag, body):
        return (struct.pack('>I', len(body)) + tag + body
                + struct.pack('>I', zlib.crc32(tag + body) & 0xffffffff))

    open(path, 'wb').write(
        b'\x89PNG\r\n\x1a\n'
        + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
        + chunk(b'IDAT', zlib.compress(bytes(raw), 6))
        + chunk(b'IEND', b''))


def main():
    a = sys.argv
    img = read_png(a[1])
    x0, y0, x1, y1 = (int(v) for v in a[3:7])
    k = int(a[7]) if len(a) > 7 else 3
    crop = img[y0:y1, x0:x1]
    big = np.repeat(np.repeat(crop, k, axis=0), k, axis=1)
    write_png(a[2], big)
    print('%s → %s  %dx%d ×%d' % (a[1], a[2], crop.shape[1], crop.shape[0], k))


if __name__ == '__main__':
    main()
