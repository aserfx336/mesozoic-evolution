# -*- coding: utf-8 -*-
"""极简 PNG 读写（环境里没有 PIL）。只支持 8 位 RGB/RGBA、非隔行。"""
import struct
import zlib


def read(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n', '不是 PNG'
    i = 8
    idat = b''
    W = H = bd = ct = 0
    while i < len(d):
        ln = struct.unpack('>I', d[i:i + 4])[0]
        tag = d[i + 4:i + 8]
        body = d[i + 8:i + 8 + ln]
        if tag == b'IHDR':
            W, H, bd, ct = struct.unpack('>IIBB', body[:10])
        elif tag == b'IDAT':
            idat += body
        i += 12 + ln
    assert bd == 8 and ct in (2, 6), '只支持 8 位 RGB(A)'
    ch = 3 if ct == 2 else 4
    raw = zlib.decompress(idat)
    stride = W * ch
    out = bytearray(W * H * ch)
    prev = bytearray(stride)
    p = 0
    for y in range(H):
        f = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if f == 1:
            for x in range(ch, stride):
                line[x] = (line[x] + line[x - ch]) & 0xff
        elif f == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 0xff
        elif f == 3:
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 0xff
        elif f == 4:
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                b = prev[x]
                c = prev[x - ch] if x >= ch else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 0xff
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return W, H, ch, bytes(out)


def px(img, x, y):
    W, H, ch, buf = img
    o = (y * W + x) * ch
    return tuple(buf[o:o + 3])
