#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""纯 Python PNG 缩放（无 PIL）。仅用于把对照图压到可交给视觉模型的尺寸。"""
import sys, zlib, struct

def read_png(p):
    d = open(p, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n'
    i, idat, w, h, bd, ct = 8, b'', 0, 0, 8, 6
    plte = None
    while i < len(d):
        ln = struct.unpack('>I', d[i:i+4])[0]
        typ = d[i+4:i+8]
        body = d[i+8:i+8+ln]
        if typ == b'IHDR':
            w, h, bd, ct = struct.unpack('>IIBB', body[:10])
        elif typ == b'IDAT':
            idat += body
        elif typ == b'PLTE':
            plte = body
        elif typ == b'IEND':
            break
        i += 12 + ln
    assert bd == 8, 'only 8-bit'
    nch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(idat)
    stride = w * nch
    out = bytearray(h * stride)
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        ft = raw[pos]; pos += 1
        line = bytearray(raw[pos:pos+stride]); pos += stride
        if ft == 1:
            for x in range(nch, stride):
                line[x] = (line[x] + line[x-nch]) & 255
        elif ft == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif ft == 3:
            for x in range(stride):
                a = line[x-nch] if x >= nch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif ft == 4:
            for x in range(stride):
                a = line[x-nch] if x >= nch else 0
                b = prev[x]
                c = prev[x-nch] if x >= nch else 0
                pp = a + b - c
                pa, pb, pc = abs(pp-a), abs(pp-b), abs(pp-c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        out[y*stride:(y+1)*stride] = line
        prev = line
    # 统一成 RGBA
    if ct == 6:
        px = out
    else:
        px = bytearray(w*h*4)
        for y in range(h):
            for x in range(w):
                s = (y*w+x)*nch
                o = (y*w+x)*4
                if ct == 2:
                    px[o:o+3] = out[s:s+3]; px[o+3] = 255
                elif ct == 0:
                    v = out[s]; px[o:o+3] = bytes([v, v, v]); px[o+3] = 255
                elif ct == 3:
                    idx = out[s]; px[o:o+3] = plte[idx*3:idx*3+3]; px[o+3] = 255
                elif ct == 4:
                    v = out[s]; px[o:o+3] = bytes([v, v, v]); px[o+3] = out[s+1]
    return w, h, px

def write_png(p, w, h, px):
    raw = bytearray()
    stride = w*4
    for y in range(h):
        raw.append(0)
        raw += px[y*stride:(y+1)*stride]
    def chunk(t, b):
        return struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t+b) & 0xffffffff)
    out = b'\x89PNG\r\n\x1a\n'
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
    out += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    out += chunk(b'IEND', b'')
    open(p, 'wb').write(out)

def main():
    src, dst, mw = sys.argv[1], sys.argv[2], int(sys.argv[3])
    w, h, px = read_png(src)
    k = max(1, int(round(w / mw)))
    nw, nh = w // k, h // k
    op = bytearray(nw*nh*4)
    for y in range(nh):
        sy = y * k
        for x in range(nw):
            sx = x * k
            # 块平均，避免细线丢失
            r = g = b = a = 0
            for dy in range(k):
                base = ((sy+dy)*w + sx)*4
                for dx in range(k):
                    o = base + dx*4
                    r += px[o]; g += px[o+1]; b += px[o+2]; a += px[o+3]
            n = k*k
            o = (y*nw+x)*4
            op[o] = r//n; op[o+1] = g//n; op[o+2] = b//n; op[o+3] = a//n
    write_png(dst, nw, nh, op)
    import os
    print(f'{w}x{h} -> {nw}x{nh}  {os.path.getsize(src)} -> {os.path.getsize(dst)} bytes')

if __name__ == '__main__':
    main()
