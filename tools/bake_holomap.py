# -*- coding: utf-8 -*-
"""离线烘焙 34 帧「方案 C：战锤 40k 战术全息沙盘图」底图（输出 game/data/mapframes.js）。

把原本运行时昂贵的 2048×1024 SDF 计算、离屏 FBO 地形烘焙与重型噪声着色器全部前移到构建期：
  · 2× 超采样（2048×1024）生成海岸微平滑、欧氏距离场声呐等深阶梯、多向山地浮雕、
    精密地形等高线、冰盖技术斜线、微弱区界与 #78e6be 主题青海岸线；
  · 30° 经纬网与 10° 十字刻度不烘进位图，由运行时 Canvas 2D 在屏幕空间绘制：
    既保证任意缩放都锐利、竖屏两极外无缝延展，又能把 WebP 体积再压低约 20%；
  · 南北两极与东西边缘的海面平滑过渡到纯深青 #061015，竖屏无矩形接缝。

用法：
    python3 tools/bake_holomap.py                 # 默认 1280×640 WebP q=74
    python3 tools/bake_holomap.py --w 1024 --h 512 --q 76
"""
import argparse
import base64
import io
import json
import math
import os
import struct
import time

import cv2
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, 'game')
OUT_JS = os.path.join(GAME, 'data', 'mapframes.js')
OUT_COAST_JS = os.path.join(GAME, 'data', 'mapcoasts.js')

SEA_BG_HEX = '#061015'
SEA_BG_F = np.array([6.0, 16.0, 21.0], dtype=np.float32) / 255.0

BIOME_C = {
    '热带雨林': '#286018', '热带季雨林': '#326a1e', '热带旱季林': '#5c7422',
    '常绿阔叶林': '#3f6a22', '暖温带混交林': '#4d7228', '冷温带湿润林': '#3a6824',
    '凉温带针叶林': '#356020', '极地针叶林': '#4a6832',
    '地中海灌丛': '#767236', '半干旱疏林': '#8e8656',
    '干旱荒漠': '#b89a70', '寒荒漠': '#a89e88',
    '温带森林': '#44722a', '稀树草原': '#887e4c',
    '荒漠': '#b89a70', '温带草原': '#6c7c36',
}


def hex2rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32) / 255.0


def tint_of(r):
    B = r.get('bi')
    if B:
        c = np.zeros(3, dtype=np.float32)
        w = 0.0
        for name, frac in B:
            c += hex2rgb(BIOME_C.get(name, '#6a7852')) * frac
            w += frac
        if w > 0:
            return c / w
    return hex2rgb(BIOME_C.get(r.get('b'), '#6a7852'))


def decode_frame(path):
    buf = open(path, 'rb').read()
    assert buf[:4] == b'MZM4', 'bad magic: ' + path
    nR, nU, nL, sc, _total = struct.unpack_from('<HHHHI', buf, 4)
    p = 16

    def rd():
        nonlocal p
        n, sh = 0, 0
        while True:
            b = buf[p]
            p += 1
            n += (b & 0x7F) << sh
            sh += 7
            if not (b & 0x80):
                return n

    def rdz():
        v = rd()
        return -((v + 1) >> 1) if (v & 1) else (v >> 1)

    rS = [[rd() for _ in range(rd())] for _ in range(nR)]
    uS = [[rd() for _ in range(rd())] for _ in range(nU)]
    lS = [rd() for _ in range(nL)]
    pS = [[rd() for _ in range(rd())] for _ in range(rd())]
    inv = 1.0 / sc

    def ring(n):
        nonlocal p
        x0, y0 = struct.unpack_from('<hh', buf, p)
        p += 4
        pts = np.empty((n, 2), dtype=np.float32)
        px, py = x0, y0
        pts[0] = (px * inv, py * inv)
        for i in range(1, n):
            px += rdz()
            py += rdz()
            pts[i] = (px * inv, py * inv)
        return pts

    return {
        'regions': [[ring(n) for n in pts] for pts in rS],
        'units': [[ring(n) for n in pts] for pts in uS],
        'land': [ring(n) for n in lS],
        'patches': [[ring(n) for n in pts] for pts in pS],
    }


def split_ring(ring):
    if len(ring) < 3:
        return []
    out, cur = [], []
    px = float(ring[0, 0])
    for x, y in ring:
        fx, fy = float(x), float(y)
        if cur and abs(fx - px) > 180.0:
            if len(cur) >= 3:
                out.append(np.array(cur, dtype=np.float32))
            cur = []
        cur.append((max(-180.0, min(180.0, fx)), fy))
        px = fx
    if len(cur) >= 3:
        out.append(np.array(cur, dtype=np.float32))
    return out


def chaikin(pts, iters=1, w=0.20):
    p = pts
    for _ in range(iters):
        p2 = np.roll(p, -1, axis=0)
        out = np.empty((len(p) * 2, 2), dtype=np.float32)
        out[0::2] = (1.0 - w) * p + w * p2
        out[1::2] = w * p + (1.0 - w) * p2
        p = out
    return p


def lerp(a, b, t):
    if np.ndim(t) == 2 and (np.ndim(a) == 3 or np.ndim(b) == 3
                            or (np.ndim(a) == 1 and len(a) == 3)
                            or (np.ndim(b) == 1 and len(b) == 3)):
        t = t[..., None]
    return a * (1.0 - t) + b * t


def enc_varint(buf, v):
    while v >= 0x80:
        buf.append((v & 0x7F) | 0x80)
        v >>= 7
    buf.append(v)


def enc_zz(buf, v):
    enc_varint(buf, (v << 1) ^ (v >> 31))


def encode_coasts(land_bin, eps=0.65):
    cnts, _ = cv2.findContours(land_bin, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    rings = []
    for c in cnts:
        if cv2.contourArea(c) < 6:
            continue
        ap = cv2.approxPolyDP(c, eps, True).reshape(-1, 2)
        if len(ap) < 3:
            continue
        rings.append(ap)
    buf = bytearray()
    enc_varint(buf, len(rings))
    for ap in rings:
        enc_varint(buf, len(ap))
        px, py = int(ap[0, 0]), int(ap[0, 1])
        enc_varint(buf, px)
        enc_varint(buf, py)
        for i in range(1, len(ap)):
            nx, ny = int(ap[i, 0]), int(ap[i, 1])
            enc_zz(buf, nx - px)
            enc_zz(buf, ny - py)
            px, py = nx, ny
    return bytes(buf), len(rings), sum(len(r) for r in rings)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--w', type=int, default=1920)
    ap.add_argument('--h', type=int, default=960)
    ap.add_argument('--q', type=int, default=68)
    args = ap.parse_args()

    t0 = time.time()
    ws = open(os.path.join(GAME, 'data', 'world.js'), encoding='utf-8').read()
    world = json.loads(ws[ws.index('{'):ws.rindex('}') + 1])
    frames_meta = world['frames']

    ds = open(os.path.join(GAME, 'data', 'demtex.js'), encoding='utf-8').read()
    demj = json.loads(ds[ds.index('{'):ds.rindex('}') + 1])
    jpg_bytes = base64.b64decode(demj['jpg'].split(',', 1)[1])
    dem_atlas = np.asarray(Image.open(io.BytesIO(jpg_bytes)).convert('L'), dtype=np.float32)
    dem_cols = demj['cols']
    dem_cw = demj['cw']
    dem_ch = demj['ch']
    dem_keys = demj['keys']

    # 2× 超采样工作画布
    W, H = 2048, 1024
    FW, FH = 512, 256
    lats_f = np.linspace(90.0, -90.0, FH, dtype=np.float32)[:, None]
    T0_f = 27.0 - 0.34 * np.abs(lats_f)

    # 确定性程序山脊细节与极地雪线微扰（跨 34 帧共享同一基底，确保连贯）
    rng = np.random.default_rng(7)

    def smooth_noise(gw, gh):
        g = rng.random((gh, gw)).astype(np.float32)
        return np.clip(cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC), 0.0, 1.0)

    r1 = 1.0 - np.abs(smooth_noise(160, 80) * 2.0 - 1.0)
    r2 = 1.0 - np.abs(smooth_noise(320, 160) * 2.0 - 1.0)
    r3 = 1.0 - np.abs(smooth_noise(640, 320) * 2.0 - 1.0)
    r4 = 1.0 - np.abs(smooth_noise(1024, 512) * 2.0 - 1.0)
    ridge = (r1 ** 1.4) * 0.50 + (r2 ** 1.3) * 0.29 + (r3 ** 1.2) * 0.14 + (r4 ** 1.15) * 0.07
    ice_detail = smooth_noise(220, 110) * 0.65 + ridge * 0.35

    yy, xx = np.mgrid[0:H, 0:W]
    # 边缘平滑过渡掩码：在 ±85° 以外与 ±175° 以外把深海淡入纯 SEA_BG，消除竖屏矩形接缝
    lat_abs = np.abs(90.0 - (yy + 0.5) / H * 180.0)
    lon_abs = np.abs((xx + 0.5) / W * 360.0 - 180.0)
    edge_fade = np.clip((90.0 - lat_abs) / 5.5, 0.0, 1.0) * np.clip((180.0 - lon_abs) / 5.5, 0.0, 1.0)

    def to_px(pts, w=W, h=H):
        out = np.empty_like(pts, dtype=np.int32)
        out[:, 0] = np.round((pts[:, 0] + 180.0) / 360.0 * w).astype(np.int32)
        out[:, 1] = np.round((90.0 - pts[:, 1]) / 180.0 * h).astype(np.int32)
        return out

    def fill_rings(img, rings, val, smooth=False, w=W, h=H):
        polys = []
        for r in rings:
            for sr in split_ring(r):
                if smooth and len(sr) >= 4:
                    sr = chaikin(sr, 1, 0.20)
                polys.append(to_px(sr, w, h))
        if polys:
            cv2.fillPoly(img, polys, val, lineType=cv2.LINE_AA if w == W else cv2.LINE_8)

    seaC_deep = SEA_BG_F
    seaC_mid = np.array([0.038, 0.108, 0.136], dtype=np.float32)
    seaC_sh = np.array([0.068, 0.180, 0.212], dtype=np.float32)

    out_frames = []
    out_coasts = []
    total_raw = 0
    total_coast = 0

    for fi, F in enumerate(frames_meta):
        bin_path = os.path.join(GAME, 'map', 'f%02d.bin' % fi)
        geo = decode_frame(bin_path)

        # 1) 陆地掩码（矢量环 Chaikin 微平滑 + 抗锯齿）
        mask = np.zeros((H, W), dtype=np.uint8)
        fill_rings(mask, geo['land'], 255, smooth=True)
        for pg in geo['patches']:
            if pg:
                fill_rings(mask, pg, 255, smooth=True)
        for rg in geo['regions']:
            fill_rings(mask, rg, 255, smooth=True)
        seas = (F.get('wis') or []) + (F.get('sea') or [])
        if seas:
            s_rings = [np.array(s, dtype=np.float32).reshape(-1, 2) for s in seas]
            fill_rings(mask, s_rings, 0, smooth=True)

        mask_f = cv2.GaussianBlur(mask.astype(np.float32) / 255.0, (0, 0), 0.75)
        land_aa = np.clip((mask_f - 0.45) / 0.14 + 0.5, 0.0, 1.0)
        land_bin = (mask_f >= 0.48).astype(np.uint8)

        dist_sea = cv2.distanceTransform(1 - land_bin, cv2.DIST_L2, 5)
        dist_land = cv2.distanceTransform(land_bin, cv2.DIST_L2, 5)

        # 提取无损矢量海岸线（与 land_bin 像素精确对齐）
        cbuf, cn_r, cn_p = encode_coasts(land_bin, eps=0.65)
        total_coast += len(cbuf)
        out_coasts.append(base64.b64encode(cbuf).decode('ascii'))

        # 2) 气候植被/气温场
        reg_r = np.zeros((FH, FW), dtype=np.float32)
        reg_g = np.zeros((FH, FW), dtype=np.float32)
        reg_b = np.zeros((FH, FW), dtype=np.float32)
        reg_T = np.zeros((FH, FW), dtype=np.float32)
        reg_w = np.zeros((FH, FW), dtype=np.float32)

        for j, r in enumerate(F['regions']):
            polys_all = list(geo['regions'][j]) if j < len(geo['regions']) else []
            if j < len(geo['patches']) and geo['patches'][j]:
                polys_all.extend(geo['patches'][j])
            if not polys_all:
                continue
            tmp = np.zeros((FH, FW), dtype=np.uint8)
            p_sm = [to_px(sr, FW, FH) for ring in polys_all for sr in split_ring(ring)]
            if p_sm:
                cv2.fillPoly(tmp, p_sm, 1)
                m = tmp > 0
                c = tint_of(r)
                T = 20.0 if r.get('T') is None else float(r['T'])
                reg_r[m] = c[0]
                reg_g[m] = c[1]
                reg_b[m] = c[2]
                reg_T[m] = T
                reg_w[m] = 1.0

        for arr in (reg_r, reg_g, reg_b, reg_T, reg_w):
            arr[:] = cv2.GaussianBlur(arr, (0, 0), 5.5)

        w_safe = np.maximum(reg_w, 1e-4)
        f_blend = np.clip(reg_w * 3.0, 0.0, 1.0)
        bio_small = np.stack([
            0.43 + (reg_r / w_safe - 0.43) * f_blend,
            0.50 + (reg_g / w_safe - 0.50) * f_blend,
            0.36 + (reg_b / w_safe - 0.36) * f_blend,
        ], axis=2)
        T_small = T0_f + (reg_T / w_safe - T0_f) * f_blend
        bio = cv2.resize(bio_small, (W, H), interpolation=cv2.INTER_CUBIC)
        T_map = cv2.resize(T_small, (W, H), interpolation=cv2.INTER_CUBIC)

        # 3) 古高程 DEM + 锐利瑞士多光源山影
        ma = F['ma']
        di = min(range(len(dem_keys)), key=lambda k: abs(dem_keys[k] - ma))
        dc, dr = di % dem_cols, di // dem_cols
        dem_raw = dem_atlas[dr * dem_ch + 1:dr * dem_ch + 181, dc * dem_cw + 1:dc * dem_cw + 361]
        e = (dem_raw - 128.0) / 1.6
        z_raw = np.sign(e) * e * e
        z_big = cv2.GaussianBlur(cv2.resize(z_raw, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 1.1)

        plain = 20.0 + np.minimum(dist_land, 45.0) * 3.2
        zz = np.maximum(z_big, plain)
        mtn_w = np.clip((zz - 180.0) / 1400.0, 0.0, 1.0)
        zz_detail = zz + (ridge - 0.45) * 950.0 * (0.16 + 0.84 * mtn_w)

        gy, gx = np.gradient(zz_detail)
        scale_g = 1.0 / 215.0
        gxs, gys = gx * scale_g, gy * scale_g
        nlen = np.sqrt(gxs * gxs + gys * gys + 1.0)

        def hs(az_deg, alt_deg):
            az = math.radians(az_deg)
            alt = math.radians(alt_deg)
            lx = math.cos(alt) * math.sin(az)
            ly = -math.cos(alt) * math.cos(az)
            lz = math.sin(alt)
            return np.clip((-gxs * lx - gys * ly + lz) / nlen, 0.0, 1.0)

        hill_norm = (hs(315, 36) * 0.65 + hs(275, 44) * 0.20 + hs(355, 46) * 0.15) / 0.59
        zz_blur = cv2.GaussianBlur(zz_detail, (0, 0), 3.8)
        curv = np.clip((zz_detail - zz_blur) / 340.0, -0.5, 0.6)

        # 4) 海洋：黑曜石深青 + 声呐大陆架阶梯环
        sea_z = np.minimum(z_big, 0.0)
        sh_step = ((dist_sea < 34).astype(np.float32) * 0.32
                   + (dist_sea < 15).astype(np.float32) * 0.40
                   + (dist_sea < 5).astype(np.float32) * 0.28)
        sh_step = cv2.GaussianBlur(sh_step, (5, 5), 0.9)
        seaC = lerp(seaC_deep, seaC_mid, np.clip((sea_z + 4200.0) / 3400.0, 0.0, 1.0) * 0.72 * edge_fade)
        seaC = lerp(seaC, seaC_sh, sh_step * edge_fade)
        ring1 = np.clip(1.0 - np.abs(dist_sea - 15.0) / 0.90, 0.0, 1.0)
        ring2 = np.clip(1.0 - np.abs(dist_sea - 34.0) / 0.90, 0.0, 1.0)
        seaC = lerp(seaC, np.array([0.28, 0.68, 0.62], dtype=np.float32), (ring1 * 0.36 + ring2 * 0.18) * edge_fade)

        # 5) 陆地：哑光深军绿/板岩褐 + 地形浮雕 + 等高线 + 干净极地冰盖
        # （不含 1px 亮青海岸线与区界——运行时以 2048×1024 无损矢量与高倍率矢量叠加渲染）
        bio_dark = np.array([0.085, 0.155, 0.138], dtype=np.float32) + (
            bio - np.array([0.40, 0.45, 0.30], dtype=np.float32)
        ) * np.array([0.26, 0.22, 0.15], dtype=np.float32)
        bio_dark = np.clip(bio_dark, 0.06, 0.30)
        c_elev = np.clip((zz_detail - 100.0) / 2200.0, 0.0, 1.0)
        cC = bio_dark + c_elev[..., None] * np.array([0.12, 0.17, 0.14], dtype=np.float32)
        cC *= np.clip(0.45 + 0.74 * hill_norm + curv * 0.28, 0.34, 1.46)[..., None]

        contC = np.clip(1.0 - np.abs(((zz_detail + 250.0) % 500.0) - 250.0) / 24.0, 0.0, 1.0) * (zz_detail > 300.0)
        cC = lerp(cC, np.array([0.45, 0.86, 0.74], dtype=np.float32), contC * 0.34)

        ice_field = 2.8 - (T_map + (ice_detail - 0.5) * 6.5) + np.clip((zz_detail - 600.0) / 1200.0, 0.0, 2.0)
        ice_crisp = np.clip(ice_field / 1.6, 0.0, 1.0)
        snow_hi = np.clip((zz_detail + (ice_detail - 0.5) * 450.0 - 2200.0) / 600.0, 0.0, 1.0) * np.clip((16.0 - T_map) / 8.0, 0.0, 1.0)
        wh = np.maximum(ice_crisp, snow_hi)
        cryo_col = np.array([0.58, 0.72, 0.74], dtype=np.float32) * np.clip(0.60 + 0.48 * hill_norm, 0.55, 1.15)[..., None]
        cC = lerp(cC, cryo_col, wh * 0.82)

        # 轻度锐化地形细节 + 沿岸微暗衬托运行时无损青色海岸线
        cC = np.clip(cC * 1.16 - cv2.GaussianBlur(cC, (0, 0), 1.0) * 0.16, 0.0, 1.0)
        shore_rim = np.clip(1.0 - dist_land / 4.0, 0.0, 1.0) * (land_bin > 0)
        cC *= (1.0 - 0.12 * shore_rim)[..., None]

        img = lerp(seaC, cC, land_aa)
        rgb = (np.clip(img, 0.0, 1.0) * 255.0).astype(np.uint8)
        im_out = Image.fromarray(rgb)
        if (args.w, args.h) != (W, H):
            im_out = im_out.resize((args.w, args.h), Image.LANCZOS)
        buf = io.BytesIO()
        im_out.save(buf, format='WEBP', quality=args.q, method=6)
        raw = buf.getvalue()
        total_raw += len(raw)
        out_frames.append('data:image/webp;base64,' + base64.b64encode(raw).decode('ascii'))
        if fi in (0, 10, 20, 33):
            print('  f%02d (%3d Ma): terrain=%.1f KB, coast=%d rings/%d pts/%.1f KB'
                  % (fi, ma, len(raw) / 1024.0, cn_r, cn_p, len(cbuf) / 1024.0))

    payload = {
        'w': args.w,
        'h': args.h,
        'seaBg': SEA_BG_HEX,
        'frames': out_frames,
    }
    js = ('// 由 tools/bake_holomap.py 自动生成，请勿手改。\n'
          'window.MAPFRAMES=' + json.dumps(payload, separators=(',', ':')) + ';\n')
    with open(OUT_JS, 'w', encoding='utf-8') as fh:
        fh.write(js)

    coast_payload = {
        'w': W,
        'h': H,
        'frames': out_coasts,
    }
    coast_js = ('// 由 tools/bake_holomap.py 自动生成，请勿手改。\n'
                'window.MAPCOASTS=' + json.dumps(coast_payload, separators=(',', ':')) + ';\n')
    with open(OUT_COAST_JS, 'w', encoding='utf-8') as fh:
        fh.write(coast_js)

    print('完成 %d 帧 (%dx%d q=%d)：原始 WebP %.1f KB，mapframes.js %.1f KB，mapcoasts.js %.1f KB（原始 %.1f KB），耗时 %.1fs'
          % (len(out_frames), args.w, args.h, args.q, total_raw / 1024.0, len(js) / 1024.0,
             len(coast_js) / 1024.0, total_coast / 1024.0, time.time() - t0))


if __name__ == '__main__':
    main()
