# -*- coding: utf-8 -*-
"""生成地图底图贴图（地形 + 海洋），写成 game/data/maptex.js。

为什么是贴图而不是运行时算：
  · 分形噪声逐像素算，JS 里做一次要几百毫秒（低端机更久），开机就卡；
  · 贴图只有两张，合起来 ~70 KB，base64 后 ~95 KB；
  · 换帧时只需要 drawImage 一次，动画期零成本。

地形贴图是**等距圆柱**（lon −180..180 → x，lat 90..−90 → y），与游戏里的
sx()/SY() 同一套坐标，所以换帧时只要换陆地蒙版，贴图本身不用重画。

海面（v2026.364）：**烘成 1536×1024 的世界海图（3×2 个 120° 瓦片，横竖都可平铺）**，
WebP 内嵌进 maptex.js。原来是在 game.js 里运行时生成一张 512² 瓦片 + 三层预铺逻辑；
烘死以后渲染和陆地同一条路（drawSeaTex：只贴视口内那块），缩放不再重铺。
像素由 tools/gen_sea_tex.js 用与旧 seaTile() 完全相同的算法/参数（seed 77、SEA_AMP 42、带抖动）产出。
"""
import base64
import io
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'game', 'data', 'maptex.js')
LW, LH = 768, 384           # 地形（1024 只让 2.5× 时略清楚一点，多 35 KB；不值）

# 海色：兜底纯色 + 起伏幅度（v2026.420：兜底色改成参考图的中海蓝 #034171，
# 与 gen_sea_tex.js 的三段色带中段一致（v2026.425：#133f61，降亮降饱和后的中海蓝））。
SEA_BASE = (19, 63, 97)
SEA_AMP = 42                # 旧版色带幅度（v2026.420 起海图走 gen_sea_tex.js 的三段色带，不再用它）
SEA_Q = 85                  # WebP 质量（q80–90 之间；1536×1024 约 36 KB）
SEA_TW, SEA_TH = 512, 512   # 单张 120° 瓦片的像素
SEA_NX, SEA_NY = 3, 2       # 3 列 × 2 行：横向 360°、纵向 240°，两轴都是整周期 → 可无缝平铺


def _vnoise(w, h, cells, rng):
    g = rng.random((cells + 1, cells * 2 + 1)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32) / 255.0


def fbm(w, h, seed, octaves=6, base=4):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot, c = 1.0, 0.0, base
    for _ in range(octaves):
        out += amp * _vnoise(w, h, c, rng)
        tot += amp; amp *= 0.52; c *= 2
    return out / tot


def shade(elev, strength=1.6):
    gy, gx = np.gradient(elev)
    nx, ny = -gx * strength * 40, -gy * strength * 40
    nz = np.ones_like(elev)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    L = np.array([-0.55, 0.45, 0.70]); L /= np.linalg.norm(L)
    return np.clip((nx * L[0] + ny * L[1] + nz * L[2]) / ln, 0, 1)


def pnoise(w, h, cx, cy, rng):
    """横向（x）周期的 value noise，w×h。极地雪线用它做蜿蜒，避免贴图左右接缝处断开。"""
    g = rng.random((cy, cx)).astype(np.float32)
    xs = np.linspace(0, cx, w, endpoint=False)
    ys = np.linspace(0, cy, h, endpoint=False)
    x0 = np.floor(xs).astype(int) % cx; x1 = (x0 + 1) % cx
    tx = xs - np.floor(xs); tx = (tx * tx * (3 - 2 * tx))[None, :]
    y0 = np.floor(ys).astype(int) % cy; y1 = (y0 + 1) % cy
    ty = ys - np.floor(ys); ty = (ty * ty * (3 - 2 * ty))[:, None]
    a = g[y0][:, x0]; b = g[y0][:, x1]; c = g[y1][:, x0]; d = g[y1][:, x1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def climate(lat_abs):
    # v2026.420：色阶参照《侏罗纪》地图截图——热带/温带是暖调草绿（H≈80–105°、S .5–.6、
    # V .35–.47），亚热带荒漠是暖沙金（H≈37–41°、S .47–.51、V .6–.75）。
    # v2026.421：极地不再在 74° 一刀切纯白——高纬色阶只做「苔原→灰白」的底色，
    # 真正的积雪渐变交给 make_land 里带噪声蜿蜒的 pol 混合（54→84° 宽过渡）。
    stops = [(0, (34, 62, 20)), (10, (40, 72, 24)), (18, (102, 94, 48)),
             (24, (168, 138, 90)), (32, (210, 174, 118)), (40, (162, 138, 92)),
             (48, (62, 90, 32)), (58, (74, 98, 38)), (64, (96, 104, 58)),
             (70, (140, 142, 108)), (78, (196, 198, 186)), (84, (234, 236, 234)),
             (90, (242, 244, 242))]
    out = np.zeros(lat_abs.shape + (3,), np.float32)
    for i in range(len(stops) - 1):
        a0, c0 = stops[i]; a1, c1 = stops[i + 1]
        sel = (lat_abs >= a0) & (lat_abs <= a1)
        t = np.clip((lat_abs - a0) / max(1e-6, a1 - a0), 0, 1)
        seg = np.array(c0, np.float32) + (np.array(c1, np.float32) - np.array(c0, np.float32)) * t[..., None]
        out = np.where(sel[..., None], seg, out)
    return out


def make_land():
    e1 = fbm(LW, LH, 5, 7, 4)
    e2 = 1.0 - np.abs(fbm(LW, LH, 16, 7, 8) * 2 - 1)
    e3 = 1.0 - np.abs(fbm(LW, LH, 28, 5, 24) * 2 - 1)
    elev = 0.54 * e1 + 0.32 * e2 + 0.14 * e3
    sh = shade(elev, 1.4)
    lat = np.abs(np.linspace(90, -90, LH))[:, None].repeat(LW, axis=1)
    base = climate(lat)
    # 山体裸岩：高程 0.66→0.79 往暖棕偏（参考图山地是棕黄岩体，不是单纯提亮绿色）
    rock = np.clip((elev - 0.66) / 0.13, 0, 1)
    rock = rock * rock * (3 - 2 * rock)
    rock_col = np.array((150, 128, 90), np.float32)
    base = base * (1 - rock[..., None]) + rock_col * rock[..., None]
    # 高山雪线：0.78→0.88 渐到近白
    snow = np.clip((elev - 0.78) / 0.10, 0, 1)
    snow = snow * snow * (3 - 2 * snow)
    snow_col = np.array((247, 249, 250), np.float32)
    base = base * (1 - snow[..., None]) + snow_col * snow[..., None]
    # 坡向明暗（亮度调制：0.74–1.20，均值≈1.0）
    base = base * (0.74 + 0.46 * sh)[..., None]
    # 颗粒（乘性 ±2.5%）：放在极地积雪混合之前，雪面也带一点颗粒
    grain = 1.0 + (np.random.default_rng(9).random((LH, LW)).astype(np.float32) - 0.5) * 0.05
    base = base * grain[..., None]
    # 极地积雪（v2026.421）：旧版 64→76° 十二度内直接顶到 255，分界是一条笔直的横带。
    # 现在 (a) 过渡拉宽到 54→84°；(b) 雪线纬度用周期噪声扰动 ±8°，边缘蜿蜒不齐；
    # (c) 雪面 = 雪色 × 坡向明暗（0.78–1.04），有地形起伏，不是 255 平涂；
    # (d) 只在 |lat|≥84° 的核心区保留纯白，给「极地是纯白」收口。
    meander = (pnoise(LW, LH, 10, 4, np.random.default_rng(41)) - 0.5) * 13.0 \
            + (pnoise(LW, LH, 26, 8, np.random.default_rng(42)) - 0.5) * 5.0
    pol = np.clip((lat + meander - 54) / 30, 0, 1)
    pol = pol * pol * (3 - 2 * pol)
    snow_surf = snow_col[None, None, :] * (0.78 + 0.26 * sh[..., None])
    snow_surf = np.clip(snow_surf, 0, 255)
    base = base * (1 - pol[..., None]) + snow_surf * pol[..., None]
    core = np.clip((lat - 83) / 5, 0, 1)
    core = core * core * (3 - 2 * core)
    base = base * (1 - core[..., None]) + 255.0 * core[..., None]
    base = np.clip(base, 0, 255)
    return Image.fromarray(base.astype(np.uint8))


def periodic_noise(n, cells, rng):
    """周期性 value noise：格点按 cells 取模，保证左右上下接得上。"""
    g = rng.random((cells, cells)).astype(np.float32)
    xs = np.linspace(0, cells, n, endpoint=False)
    i0 = np.floor(xs).astype(int) % cells
    i1 = (i0 + 1) % cells
    t = xs - np.floor(xs)
    t = t * t * (3 - 2 * t)
    a = g[i0][:, i0]; b = g[i1][:, i0]; c = g[i0][:, i1]; d = g[i1][:, i1]
    tx = t[None, :]; ty = t[:, None]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def b64j(im, q):
    buf = io.BytesIO()
    im.save(buf, format='JPEG', quality=q, optimize=True, progressive=True)
    return base64.b64encode(buf.getvalue()).decode('ascii'), len(buf.getvalue())


def make_sea():
    """调 node 生成 512² 瓦片 → 铺成 3×2 世界海图 → WebP。"""
    js = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_sea_tex.js')
    fd, tmp = tempfile.mkstemp(suffix='.rgb')
    os.close(fd)
    try:
        subprocess.run(['node', js, tmp], check=True)
        raw = open(tmp, 'rb').read()
    finally:
        try: os.remove(tmp)
        except OSError: pass
    tile = Image.frombytes('RGB', (SEA_TW, SEA_TH), raw[:SEA_TW * SEA_TH * 3])
    world = Image.new('RGB', (SEA_TW * SEA_NX, SEA_TH * SEA_NY))
    for j in range(SEA_NY):
        for i in range(SEA_NX):
            world.paste(tile, (i * SEA_TW, j * SEA_TH))
    buf = io.BytesIO()
    world.save(buf, format='WEBP', quality=SEA_Q, method=6)
    return base64.b64encode(buf.getvalue()).decode('ascii'), len(buf.getvalue()), world.size


def main():
    land, sz1 = b64j(make_land(), 66)
    sea, sz2, (sw, sh) = make_sea()
    js = ('// 由 tools/gen_map_tex.py 生成，勿手改。\n'
          'window.MAPTEX={w:%d,h:%d,seaBase:"#%02x%02x%02x",seaW:%d,seaH:%d,'
          'land:"data:image/jpeg;base64,%s",'
          'sea:"data:image/webp;base64,%s"};\n'
          % (LW, LH, SEA_BASE[0], SEA_BASE[1], SEA_BASE[2], sw, sh, land, sea))
    io.open(OUT, 'w', encoding='utf-8').write(js)
    print('地形 %d KB　海图 %d KB（%d×%d WebP q%d）　maptex.js %.0f KB'
          % (sz1 / 1024, sz2 / 1024, sw, sh, SEA_Q, os.path.getsize(OUT) / 1024))


if __name__ == '__main__':
    main()
