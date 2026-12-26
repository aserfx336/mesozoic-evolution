# -*- coding: utf-8 -*-
"""瘟疫公司风（jurassic-pc）地图样式样本：卫星质感 + 深蓝海 + 海岸辉光 + 蓝色调。

用法：py tools/_map_styles2.py
输出：tools/_style_samples/s1_satellite.png / s2_satellite_soft.png / s3_satellite_flat.png
"""
import io
import json
import os
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tools', '_style_samples')
W, H = 1600, 800


# ── 分片解码（同 _map_styles.py）─────────────────────────────────
def decode_shard(path):
    buf = open(path, 'rb').read()
    nR, nU, nL, sc = struct.unpack_from('<HHHH', buf, 4)
    p = [16]

    def rd():
        n = sh = 0
        while True:
            b = buf[p[0]]; p[0] += 1
            n += (b & 0x7F) << sh; sh += 7
            if not (b & 0x80):
                return n

    def rdz():
        v = rd(); return -((v + 1) >> 1) if (v & 1) else (v >> 1)

    def shape(cnt):
        return [[rd() for _ in range(rd())] for _ in range(cnt)]

    rS, uS = shape(nR), shape(nU)
    lS = [rd() for _ in range(nL)]
    pS = shape(rd())
    co = []

    def ring(n):
        x0, y0 = struct.unpack_from('<hh', buf, p[0]); p[0] += 4
        px, py = x0, y0
        st = len(co); co.append((px / sc, py / sc))
        for _ in range(n - 1):
            px += rdz(); py += rdz(); co.append((px / sc, py / sc))
        return co[st:]

    return {'regions': [[ring(n) for n in g] for g in rS],
            'units': [[ring(n) for n in g] for g in uS],
            'land': [ring(n) for n in lS],
            'patches': [[ring(n) for n in g] for g in pS]}


def px(lon): return (lon + 180.0) / 360.0 * W
def py(lat): return (90.0 - lat) / 180.0 * H


def ring_xy(ring): return [(px(x), py(y)) for x, y in ring]


def draw_poly(dr, rings, fill=None, outline=None, width=1):
    for ring in rings:
        pts = ring_xy(ring)
        if len(pts) >= 3:
            dr.polygon(pts, fill=fill, outline=outline, width=width)


def land_mask(geo, size=(W, H)):
    m = Image.new('L', size, 0)
    d = ImageDraw.Draw(m)
    sx, sy = size[0] / W, size[1] / H
    for ring in geo['land']:
        pts = [(x * sx, y * sy) for x, y in ring_xy(ring)]
        if len(pts) >= 3:
            d.polygon(pts, fill=255)
    for g in geo['patches']:
        for ring in g:
            pts = [(x * sx, y * sy) for x, y in ring_xy(ring)]
            if len(pts) >= 3:
                d.polygon(pts, fill=255)
    return m


# ── 程序化地形贴图 ────────────────────────────────────────────────
def _value_noise(w, h, cells, rng):
    g = rng.random((cells + 1, cells * 2 + 1)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32) / 255.0


def fbm(w, h, seed=0, octaves=6, base=4):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), dtype=np.float32)
    amp, tot = 1.0, 0.0
    c = base
    for _ in range(octaves):
        out += amp * _value_noise(w, h, c, rng)
        tot += amp
        amp *= 0.52
        c *= 2
    return out / tot


def ridged(n):
    return 1.0 - np.abs(n * 2.0 - 1.0)


def shade_from(elev, strength=2.2):
    gy, gx = np.gradient(elev)
    nx, ny = -gx * strength * 60, -gy * strength * 60
    nz = np.ones_like(elev)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    L = np.array([-0.55, 0.45, 0.70]); L /= np.linalg.norm(L)
    s = (nx * L[0] + ny * L[1] + nz * L[2]) / ln
    return np.clip(s, 0, 1)


def climate_tint(lat_abs):
    """|lat| → 颜色。热带深绿、副热带黄褐、温带绿、寒带灰褐、极地白。"""
    stops = [(0, (44, 76, 42)), (12, (50, 84, 44)), (22, (98, 104, 56)),
             (32, (112, 108, 64)), (45, (72, 96, 60)), (58, (92, 98, 82)),
             (70, (132, 134, 122)), (80, (186, 190, 186)), (90, (232, 236, 238))]
    out = np.zeros(lat_abs.shape + (3,), dtype=np.float32)
    for i in range(len(stops) - 1):
        a0, c0 = stops[i]; a1, c1 = stops[i + 1]
        sel = (lat_abs >= a0) & (lat_abs <= a1)
        t = np.clip((lat_abs - a0) / max(1e-6, a1 - a0), 0, 1)
        seg = np.array(c0, np.float32) + (np.array(c1, np.float32) - np.array(c0, np.float32)) * t[..., None]
        out = np.where(sel[..., None], seg, out)
    return out


def terrain_texture(seed=5):
    e1 = fbm(W, H, seed=seed, octaves=7, base=4)
    e2 = ridged(fbm(W, H, seed=seed + 11, octaves=7, base=8))
    e3 = ridged(fbm(W, H, seed=seed + 23, octaves=5, base=24))
    elev = 0.54 * e1 + 0.32 * e2 + 0.14 * e3
    sh = shade_from(elev, 1.5)
    lat = np.abs(np.linspace(90, -90, H))[:, None].repeat(W, axis=1)
    base = climate_tint(lat)
    # 高程：低地压暗一点、高地提亮（雪线只在高纬）
    hi = np.clip((elev - 0.55) / 0.45, 0, 1)
    base = base * (0.88 + 0.40 * hi)[..., None]
    base = base * (0.70 + 0.55 * sh)[..., None]
    # 高纬雪线
    snow = np.clip((lat - 68) / 12, 0, 1) * np.clip((elev - 0.50) / 0.35, 0, 1)
    base = base * (1 - snow[..., None]) + np.array([236, 240, 244], np.float32) * snow[..., None]
    return np.clip(base, 0, 255)


# ── 三种成品 ──────────────────────────────────────────────────────
def sea_layer(deep=(6, 16, 27), shallow=(14, 38, 58)):
    yy = np.linspace(0, 1, H)[:, None].repeat(W, axis=1)
    return np.array(deep, np.float32) + (np.array(shallow, np.float32) - np.array(deep, np.float32)) * (1 - yy)[..., None]


def vignette(img, strength=0.55):
    yy, xx = np.mgrid[0:H, 0:W]
    cx, cy = W / 2, H / 2
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2) / 1.414
    v = 1 - strength * np.clip(r * 1.25 - 0.25, 0, 1) ** 1.6
    return img * v[..., None]


def render(geo, tex, shelf=True, grade=True, glow=True):
    img = sea_layer()
    # 大陆架：三圈描边（海面上）
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if shelf:
        for wdt, col in [(40, (26, 70, 96, 70)), (24, (34, 88, 116, 80)), (11, (44, 108, 138, 90))]:
            for ring in geo['land']:
                pts = ring_xy(ring)
                if len(pts) >= 3:
                    d.line(pts + [pts[0]], fill=col, width=wdt, joint='curve')
        img = Image.alpha_composite(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA'), layer)
        img = np.asarray(img.convert('RGB'), dtype=np.float32)
    mask = land_mask(geo)
    m = np.asarray(mask, dtype=np.float32)[..., None] / 255.0
    img = img * (1 - m) + tex * m
    # 海岸辉光：岸线描白，再模糊叠一层
    if glow:
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dg = ImageDraw.Draw(g)
        for ring in geo['land']:
            pts = ring_xy(ring)
            if len(pts) >= 3:
                dg.line(pts + [pts[0]], fill=(170, 220, 236, 100), width=2)
        for gp in geo['patches']:
            for ring in gp:
                pts = ring_xy(ring)
                if len(pts) >= 3:
                    dg.line(pts + [pts[0]], fill=(140, 200, 220, 90), width=2)
        base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
        sharp = Image.alpha_composite(base, g)
        soft = np.asarray(g.filter(ImageFilter.GaussianBlur(5)), dtype=np.float32)
        arr = np.asarray(sharp.convert('RGB'), dtype=np.float32)
        a = soft[..., 3:4] / 255.0 * 0.40
        arr = arr * (1 - a) + soft[..., :3] * a
        img = arr
    # 蓝色调 + 压暗 + 暗角
    if grade:
        img = img * np.array([0.86, 0.97, 1.06], np.float32)
        img = img * 0.92 + np.array([10, 26, 42], np.float32) * 0.16
    img = vignette(img)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def main():
    ma_list = None
    s = io.open(os.path.join(ROOT, 'game/data/world.js'), encoding='utf-8').read()
    j = json.loads(s[s.index('=') + 1:].rstrip().rstrip(';'))
    ma_list = [f['ma'] for f in j['frames']]
    fi = min(range(len(ma_list)), key=lambda i: abs(ma_list[i] - 150))
    print('帧 %d：%.0f Ma' % (fi, ma_list[fi]))
    geo = decode_shard(os.path.join(ROOT, 'game/map/f%02d.bin' % fi))
    tex = terrain_texture()
    os.makedirs(OUT, exist_ok=True)
    outs = [('s1_satellite', render(geo, tex, shelf=True, grade=True, glow=True)),
            ('s2_satellite_soft', render(geo, tex, shelf=True, grade=False, glow=True)),
            ('s3_satellite_flat', render(geo, tex, shelf=False, grade=False, glow=False))]
    for name, im in outs:
        im.save(os.path.join(OUT, name + '.png'))
        print('  写出', name)
    sheet = Image.new('RGB', (W, H), (0, 0, 0))
    for i, (_, im) in enumerate(outs):
        sheet.paste(im.resize((W // 2, H // 2), Image.LANCZOS), ((i % 2) * W // 2, (i // 2) * H // 2))
    sheet.save(os.path.join(OUT, 's0_sheet.png'))


if __name__ == '__main__':
    main()
