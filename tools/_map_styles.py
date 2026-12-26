# -*- coding: utf-8 -*-
"""生成地图美化的几种样式样本（不改任何形状）。

用法：
    python tools/_map_styles.py            # 输出 tools/_style_samples/*.png

数据来源：
    game/map/fNN.bin   MZM4 分片（区环 / 陆块环 / 补丁）
    data/seaway_m16_z.json  360×181 的搬移后高程（米，含海底深度）
"""
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tools', '_style_samples')
W, H = 1440, 720          # 2 px / 度

# ── MZM4 解码（镜像 game.js 的 decodeFrame）──────────────────────
def decode_shard(path):
    buf = open(path, 'rb').read()
    if buf[:4] != b'MZM4':
        raise SystemExit('魔数不对：' + path)
    nR, nU, nL, sc = struct.unpack_from('<HHHH', buf, 4)
    total = struct.unpack_from('<I', buf, 12)[0]
    p = [16]

    def rd():
        n = sh = 0
        while True:
            b = buf[p[0]]; p[0] += 1
            n += (b & 0x7F) << sh
            sh += 7
            if not (b & 0x80):
                return n

    def rdz():
        v = rd()
        return -((v + 1) >> 1) if (v & 1) else (v >> 1)

    def shape(cnt):
        out = []
        for _ in range(cnt):
            k = rd()
            out.append([rd() for _ in range(k)])
        return out

    rS, uS = shape(nR), shape(nU)
    lS = [rd() for _ in range(nL)]
    nP = rd()
    pS = shape(nP)

    co = []

    def ring(n):
        x0, y0 = struct.unpack_from('<hh', buf, p[0]); p[0] += 4
        px, py = x0, y0
        st = len(co)
        co.append((px / sc, py / sc))
        for _ in range(n - 1):
            px += rdz(); py += rdz()
            co.append((px / sc, py / sc))
        return co[st:]

    regions = [[ring(n) for n in lens] for lens in rS]
    units = [[ring(n) for n in lens] for lens in uS]
    land = [ring(n) for n in lS]
    patches = [[ring(n) for n in lens] for lens in pS]
    return {'regions': regions, 'units': units, 'land': land, 'patches': patches}


def load_world_frames():
    s = io.open(os.path.join(ROOT, 'game/data/world.js'), encoding='utf-8').read()
    j = json.loads(s[s.index('=') + 1:].rstrip().rstrip(';'))
    return [f['ma'] for f in j['frames']]


def load_z(ma):
    d = json.load(io.open(os.path.join(ROOT, 'data/seaway_m16_z.json'), encoding='utf-8'))
    w, h = d['w'], d['h']
    key = min(d['frames'].keys(), key=lambda k: abs(float(k) - ma))
    fr = d['frames'][key]
    a = np.zeros(w * h, dtype=np.float32)
    p = 0
    for i in range(0, len(fr), 2):
        v, n = fr[i], fr[i + 1]
        a[p:p + n] = v
        p += n
    return a.reshape(h, w), float(key)


# ── 投影：等距圆柱，和游戏里的 sx/SY 一致 ────────────────────────
def px(lon):
    return (lon + 180.0) / 360.0 * W


def py(lat):
    return (90.0 - lat) / 180.0 * H


def ring_xy(ring):
    return [(px(x), py(y)) for x, y in ring]


def draw_poly(dr, rings, fill, outline=None, width=1, dx=0):
    for ring in rings:
        pts = ring_xy(ring)
        if len(pts) < 3:
            continue
        dr.polygon([(x + dx, y) for x, y in pts], fill=fill, outline=outline, width=width)


# ── 基础层 ────────────────────────────────────────────────────────
def dem_layers(z):
    """返回 (高程图 H×W 浮点, 晕渲系数 H×W)。晕渲只做很轻的一层。

    1° 的 DEM 直接求梯度会得到**阶梯状的斜纹**（每个格子是一次线性斜坡），
    所以先放大再高斯模糊，把台阶抹平；竖向夸张压到 3，让地形像"塑形过的"，
    而不是塑料噪点。
    """
    # PIL 的 GaussianBlur 在 'F' 模式上会报错，所以自己做一个可分离的模糊
    m = np.asarray(Image.fromarray(z).resize((W, H), Image.BICUBIC), dtype=np.float32)
    ax = np.arange(-9, 10, dtype=np.float32)
    k = np.exp(-(ax ** 2) / (2 * 3.0 ** 2)); k /= k.sum()
    m = np.apply_along_axis(lambda r: np.convolve(r, k, mode='same'), 1, m)
    m = np.apply_along_axis(lambda c: np.convolve(c, k, mode='same'), 0, m)
    gy, gx = np.gradient(m)
    nx, ny = -gx * 3.0, -gy * 3.0
    nz = np.ones_like(m)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    L = np.array([-0.5, 0.5, 0.7]); L = L / np.linalg.norm(L)
    shade = (nx * L[0] + ny * L[1] + nz * L[2]) / ln
    # 压到 0.72–1.16：宁可平，也别出现"塑料浮雕"
    shade = 0.72 + 0.44 * np.clip((shade - 0.72) / 0.28, 0, 1)
    return m, shade


def lerp_rgb(a, b, t):
    a = np.array(a, dtype=np.float32); b = np.array(b, dtype=np.float32)
    return a + (b - a) * t[..., None]


def hypsometric(m):
    """陆地高程配色：低地绿 → 高原黄褐 → 高山灰白。"""
    t = np.clip(m, 0, 4200) / 4200.0
    stops = [(0.00, (104, 132, 84)), (0.18, (128, 146, 84)), (0.40, (168, 158, 96)),
             (0.62, (192, 168, 118)), (0.82, (206, 194, 170)), (1.00, (238, 238, 236))]
    out = np.zeros(m.shape + (3,), dtype=np.float32)
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        sel = (t >= t0) & (t <= t1)
        k = np.zeros_like(t)
        k[sel] = (t[sel] - t0) / max(1e-6, t1 - t0)
        seg = lerp_rgb(c0, c1, np.clip(k, 0, 1))
        out = np.where(sel[..., None], seg, out)
    return out


def ocean_color(m):
    """海深配色：近岸浅青 → 深海墨蓝。"""
    d = np.clip(-m, 0, 5200) / 5200.0
    shallow = np.array([64, 116, 132], dtype=np.float32)
    deep = np.array([9, 22, 34], dtype=np.float32)
    return deep + (shallow - deep) * (1 - d)[..., None]


def rasterize_land(geo):
    mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(mask)
    for ring in geo['land']:
        pts = ring_xy(ring)
        if len(pts) >= 3:
            d.polygon(pts, fill=255)
            if max(x for x, _ in pts) > 180:
                d.polygon([(x - W, y) for x, y in pts], fill=255)
            if min(x for x, _ in pts) < 180:
                d.polygon([(x + W, y) for x, y in pts], fill=255)
    for g in geo['patches']:
        for ring in g:
            pts = ring_xy(ring)
            if len(pts) >= 3:
                d.polygon(pts, fill=255)
    return np.asarray(mask, dtype=np.float32) / 255.0


def paper_grain(seed=7):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (H // 2, W // 2))
    n = np.asarray(Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype(np.uint8))
                   .resize((W, H), Image.BICUBIC), dtype=np.float32) / 255.0
    return n


# ── 四种样式 ──────────────────────────────────────────────────────
def style_current(geo, z):
    img = Image.new('RGB', (W, H), (11, 25, 34))
    d = ImageDraw.Draw(img)
    draw_poly(d, geo['land'], (111, 138, 106))
    for g in geo['patches']:
        draw_poly(d, g, (111, 138, 106))
    draw_poly(d, geo['land'], None, (58, 74, 58), 2)
    return img


def _mask(geo):
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    for ring in geo['land']:
        pts = ring_xy(ring)
        if len(pts) >= 3:
            d.polygon(pts, fill=255)
    for g in geo['patches']:
        for ring in g:
            pts = ring_xy(ring)
            if len(pts) >= 3:
                d.polygon(pts, fill=255)
    return m


def style_shelf(geo, z):
    """航海图：深海渐变 + 三圈大陆架 + 浅色岸线 + 细纸纹。全部是描边，不用 DEM。"""
    yy = np.linspace(0, 1, H)[:, None].repeat(W, axis=1)
    sea = lerp_rgb((15, 38, 52), (7, 18, 28), yy ** 0.7)
    img = Image.fromarray(np.clip(sea, 0, 255).astype(np.uint8)).convert('RGBA')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # 大陆架：从外到内三圈，越靠岸越亮（画在陆地之前，内侧一半被陆地盖掉）
    for wdt, col in [(26, (40, 88, 106, 52)), (15, (52, 108, 126, 62)), (7, (70, 134, 150, 72))]:
        for ring in geo['land']:
            pts = ring_xy(ring)
            if len(pts) >= 3:
                d.line(pts + [pts[0]], fill=col, width=wdt, joint='curve')
    img = Image.alpha_composite(img, layer)
    # 陆地
    mask = _mask(geo)
    land = np.zeros((H, W, 3), dtype=np.float32)
    for y in range(H):
        t = y / H
        land[y, :, :] = np.array([116 - 14 * t, 142 - 12 * t, 108 - 8 * t])
    solid = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    solid.paste(Image.fromarray(land.astype(np.uint8)), (0, 0), mask)
    img = Image.alpha_composite(img, solid)
    # 岸线：一条浅色细线（航海图的画法），不是黑描边
    d2 = ImageDraw.Draw(img)
    draw_poly(d2, geo['land'], None, (178, 204, 196, 95), 1)
    for g in geo['patches']:
        draw_poly(d2, g, None, (172, 198, 190, 80), 1)
    # 细纸纹
    grain = paper_grain(21)
    arr = np.asarray(img.convert('RGB'), dtype=np.float32)
    arr = arr * (0.97 + 0.05 * grain)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def style_relief(geo, z):
    """浮雕板：陆地外侧投影 + 内侧高光，像压出来的一块板。"""
    yy = np.linspace(0, 1, H)[:, None].repeat(W, axis=1)
    sea = lerp_rgb((10, 22, 30), (6, 14, 20), yy)
    img = Image.fromarray(np.clip(sea, 0, 255).astype(np.uint8)).convert('RGBA')
    mask = _mask(geo)
    # 外阴影：南偏 5 px
    sh = Image.new('L', (W, H), 0)
    sh.paste(mask, (0, 5))
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 120))
    img = Image.alpha_composite(img, Image.composite(shadow, Image.new('RGBA', (W, H), (0, 0, 0, 0)), sh))
    # 陆地
    landc = np.zeros((H, W, 3), dtype=np.float32)
    for y in range(H):
        t = y / H
        landc[y, :, :] = np.array([108 - 12 * t, 132 - 10 * t, 104 - 8 * t])
    solid = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    solid.paste(Image.fromarray(landc.astype(np.uint8)), (0, 0), mask)
    img = Image.alpha_composite(img, solid)
    # 内侧高光：把 mask 向西北缩 2 px，取差集
    inner = Image.new('L', (W, H), 0)
    inner.paste(mask, (-2, -2))
    inner = inner.filter(ImageFilter.GaussianBlur(1.2))
    rim = np.asarray(mask, dtype=np.float32) / 255.0 - np.asarray(inner, dtype=np.float32) / 255.0
    rim = np.clip(rim, 0, 1)
    arr = np.asarray(img.convert('RGB'), dtype=np.float32)
    arr = arr + rim[..., None] * np.array([70, 80, 60], dtype=np.float32)
    # 内侧暗边：向东南缩 2 px
    inner2 = Image.new('L', (W, H), 0)
    inner2.paste(mask, (2, 2))
    inner2 = inner2.filter(ImageFilter.GaussianBlur(1.2))
    rim2 = np.clip(np.asarray(mask, dtype=np.float32) / 255.0 - np.asarray(inner2, dtype=np.float32) / 255.0, 0, 1)
    arr = arr - rim2[..., None] * np.array([46, 46, 40], dtype=np.float32)
    grain = paper_grain(5)
    arr = arr * (0.97 + 0.06 * grain)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def style_parchment(geo, z):
    m, shade = dem_layers(z)
    land = rasterize_land(geo)
    paper = paper_grain(3)
    sea = np.array([182, 160, 120], dtype=np.float32)
    landc = np.array([224, 203, 160], dtype=np.float32) * (0.94 + 0.12 * shade)[..., None]
    out = np.where(land[..., None] > 0.5, landc, sea)
    out = out * (0.94 + 0.08 * paper)[..., None]
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    draw_poly(d, geo['land'], None, (92, 66, 42), 3)
    for g in geo['patches']:
        draw_poly(d, g, None, (110, 82, 54), 1)
    # 边框与内阴影
    edge = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    de = ImageDraw.Draw(edge)
    de.rectangle([6, 6, W - 7, H - 7], outline=(96, 68, 44, 200), width=3)
    de.rectangle([14, 14, W - 15, H - 15], outline=(120, 90, 60, 110), width=1)
    img = Image.alpha_composite(img.convert('RGBA'), edge).convert('RGB')
    return img


def style_minimal(geo, z):
    m, shade = dem_layers(z)
    land = rasterize_land(geo)
    paper = paper_grain(11)
    sea = np.array([16, 32, 44], dtype=np.float32)
    # 陆地：按高程给极淡的层次，主要靠纬度渐变
    h = np.linspace(0, 1, H)[:, None].repeat(W, axis=1)
    landc = lerp_rgb((104, 130, 100), (140, 150, 116), np.clip(h * 1.1, 0, 1))
    landc = landc * (0.92 + 0.16 * shade)[..., None]
    out = np.where(land[..., None] > 0.5, landc, sea)
    out = out * (0.97 + 0.06 * paper)[..., None]
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    # 海岸外发光
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    for ring in geo['land']:
        pts = ring_xy(ring)
        if len(pts) >= 3:
            dg.line(pts + [pts[0]], fill=(150, 210, 200, 70), width=6)
    glow = glow.filter(ImageFilter.GaussianBlur(9))
    img = Image.alpha_composite(img.convert('RGBA'), glow).convert('RGB')
    d = ImageDraw.Draw(img)
    draw_poly(d, geo['land'], None, (40, 58, 52), 2)
    return img


def main():
    ma_list = load_world_frames()
    fi = min(range(len(ma_list)), key=lambda i: abs(ma_list[i] - 150))
    ma = ma_list[fi]
    print('帧 %d：%.0f Ma' % (fi, ma))
    shard = os.path.join(ROOT, 'game/map/f%02d.bin' % fi)
    geo = decode_shard(shard)
    z, zk = load_z(ma)
    print('高程 %s Ma，%d 个区环，%d 条岸线' % (zk, len(geo['regions']), len(geo['land'])))
    os.makedirs(OUT, exist_ok=True)
    for name, fn in [('1_current', style_current), ('2_shelf', style_shelf),
                     ('3_parchment', style_parchment), ('4_relief', style_relief)]:
        img = fn(geo, z)
        p = os.path.join(OUT, name + '.png')
        img.save(p)
        print('  写出', p)
    # 2×2 对照图
    sheet = Image.new('RGB', (W, H), (0, 0, 0))
    for i, name in enumerate(['1_current', '2_shelf', '3_parchment', '4_relief']):
        im = Image.open(os.path.join(OUT, name + '.png')).resize((W // 2, H // 2), Image.LANCZOS)
        sheet.paste(im, ((i % 2) * (W // 2), (i // 2) * (H // 2)))
    sheet.save(os.path.join(OUT, '0_sheet.png'))
    print('  写出', os.path.join(OUT, '0_sheet.png'))


if __name__ == '__main__':
    main()
