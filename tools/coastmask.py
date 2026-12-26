# -*- coding: utf-8 -*-
"""把矢量岸线栅格化成 1° 陆海掩膜（与前端同一套环、同一套判据）。

为什么单独写一个模块：判据（`check_*_vs_*.py`）和图
（`make_game_map_cont.py`）必须用同一个「哪里是陆」的定义，否则查的是
另一张图。之前每个脚本各写一遍射线法，v2.144 就出过「漏闭合边」的
bug——只在某个脚本里修了，别的没修。

算法：**逐纬度扫描线填充**，不是逐点射线。三个理由：
  · 绕极环（南极、北极的环）在逐点射线法里会退化：查询点解缠到哪一支
    全看环的第一个点，结果极点附近判海；
  · 环的经度常被整体平移到 [150, 510]，逐点取模会在日界线处跳 360°；
  · 扫描线只要「哪些边跨过这条纬线」，与整环平移无关，跨日界线也自然成立
    （跨线环在 seam 处有两次交点，间距 360°，填出来正好一整圈）。

用法：
    m = coastmask.land_mask(148)      # (181, 360) 布尔，行 0 = 90°N
"""

import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

W, H = 360, 181
LON = np.arange(-180, 180, dtype=float)
LAT = np.arange(90, -91, -1, dtype=float)

_M = None
_GAP = None


def _load():
    global _M, _GAP
    if _M is None:
        _M = json.load(open(os.path.join(ROOT, 'data', 'coast_morph_v2.json'),
                            encoding='utf-8'))
    if _GAP is None:
        p = os.path.join(ROOT, 'data', 'land_gap_v1.json')
        _GAP = json.load(open(p, encoding='utf-8'))['gaps'] if os.path.exists(p) else {}
    return _M, _GAP


def frames():
    return [int(t) for t in _load()[0]['times']]


def rings_at(ma):
    """该帧的全部环：常规岸线 + 极冠环（caps）+ 极区缺口（gaps）。"""
    M, GAP = _load()
    T = M['times']
    i = T.index(ma) if ma in T else min(range(len(T)), key=lambda k: abs(T[k] - ma))
    out = []
    for r in M['rings']:
        j = i - r['s']
        if not (0 <= j < len(r['p'])):
            continue
        p = r['p'][j]
        out.append([(p[k] / 10.0, p[k + 1] / 10.0) for k in range(0, len(p), 2)])
    for q in M.get('caps', {}).get(str(T[i]), []):
        out.append([(q[k] / 10.0, q[k + 1] / 10.0) for k in range(0, len(q), 2)])
    for q in GAP.get(str(T[i]), []):
        out.append([(q[k], q[k + 1]) for k in range(0, len(q), 2)])
    # v2.163：生物群证据补的陆地（见 tools/build_biota_patches.py）
    _lp = os.path.join(ROOT, 'data', 'land_patch_v1.json')
    if os.path.exists(_lp):
        _d = _PATCH if _PATCH is not None else json.load(open(_lp, encoding='utf-8'))
        for ring in _d.get('at', {}).get(str(T[i]), []):
            out.append([(q[0], q[1]) for q in ring])
    return out


def unwrap(pts):
    """顺次解缠：每个点调到与上一个点相差不超过 180°。"""
    out = [pts[0]]
    for x, y in pts[1:]:
        px = out[-1][0]
        while x - px > 180.0:
            x -= 360.0
        while x - px < -180.0:
            x += 360.0
        out.append((x, y))
    return out


def _fill_ring(m, pts):
    pts = unwrap(pts)
    xs = np.array([p[0] for p in pts])
    ys = np.array([p[1] for p in pts])
    n = len(pts)
    r0 = max(0, int(np.floor(90.0 - ys.max())))
    r1 = min(H - 1, int(np.ceil(90.0 - ys.min())))
    if r1 < r0:
        return
    circumpolar = (xs.max() - xs.min()) >= 340.0
    for r in range(r0, r1 + 1):
        la = LAT[r]
        # 这条纬线上的交点
        y1 = ys
        y2 = np.roll(ys, -1)
        x1 = xs
        x2 = np.roll(xs, -1)
        cross = (y1 > la) != (y2 > la)
        if not cross.any():
            if circumpolar:
                # 极点侧那一半：整行都在环内
                poleward = (la > ys.max()) if (la > 0) else (la < ys.min())
                if poleward:
                    m[r, :] = True
            continue
        xi = (x2[cross] - x1[cross]) * (la - y1[cross]) / (y2[cross] - y1[cross]) + x1[cross]
        xi = np.sort(xi)
        row = np.zeros(W, dtype=bool)
        for sh in (-360.0, 0.0, 360.0):
            par = np.searchsorted(xi, LON + sh) % 2 == 1
            row |= par
        if circumpolar and (la > ys.max() or la < ys.min()):
            row[:] = True
        m[r, :] |= row


def mask_from_rings(rs):
    m = np.zeros((H, W), dtype=bool)
    for r in rs:
        if len(r) < 3:
            continue
        _fill_ring(m, r)
    return m


_cache = {}
_PATCH = None


def land_mask(ma):
    if ma not in _cache:
        _cache[ma] = mask_from_rings(rings_at(ma))
    return _cache[ma]


def at(m, lon, lat):
    return bool(m[int(round(90 - lat)) % H, int(round((lon + 180) % 360)) % W])


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    tests = [(93, 0, -89.5, '南极点'), (93, 105, 30, '华南'),
             (228, 20, -60, '冈瓦纳南部'), (66, 0, 0, '赤道大西洋'),
             (183, 19.5, 32.5, '特提斯菊石区'), (148, 45, 45, '俄罗斯台地'),
             (148, 26.5, 69, '斯瓦尔巴'), (118, -49, -61.5, '威德尔'),
             (98, 13, 20, '厚壳蛤')]
    for ma, lo, la, nm in tests:
        print('%3d Ma %-10s (%6.1f,%5.1f) 岸线判陆=%s'
              % (ma, nm, lo, la, at(land_mask(ma), lo, la)))
    for ma in (228, 183, 148, 118, 93, 66):
        m = land_mask(ma)
        print('%3d Ma 环 %3d 陆地 %5d 格（%.0f%%）'
              % (ma, len(rings_at(ma)), m.sum(), 100.0 * m.mean()))
