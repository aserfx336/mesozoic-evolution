# -*- coding: utf-8 -*-
"""矢量岸线 → 任意倍率的陆掩膜（与 `coastmask` 同一套判据，只是更细）。

为什么要有这个模块
──────────────────
`coastmask.land_mask(ma)` 把矢量岸线栅格化成 **1°** 掩膜，区、格、判据全建在
它上面；`make_region_map` 再把 1° 的归属图放大 6 倍磨圆当海岸线画。于是图上
的海岸线是「1° 方块磨出来的曲线」——不是岸线本身。真实岸线（`coast_morph_v2`
的环，每帧 5 千–6 千顶点）一直躺在数据里没用上。

这里做的就是把这套环按 SS 倍直接栅格化，得到 1/6° 的陆掩膜。判据与
`coastmask._fill_ring` 逐字对应（扫描线、奇偶、环极整行填），所以
`mask(ma, 1)` 与 `land_mask(ma)` **逐格相同**——这是本模块唯一可验证的承诺，
`selfcheck()` 就是拿它当断言。

坐标约定（与 `make_region_map.upsample_label` 一致）
──────────────────────────────────────────────────
放大 S 倍后，细格的格点位在第 (i+0.5)/S − 0.5 个 1° 格处；S=1 时正好是
i，也就是 `land_mask` 采样整数经纬度的那个点。于是 S=1 复原、S=6 细化，
同一句话的两种分辨率。
"""

import numpy as np

import coastmask as CM

H, W = 181, 360


def _rows_span(ys, S):
    return (max(0, int(np.floor((90.0 - ys.max()) * S))),
            min(H * S - 1, int(np.ceil((90.0 - ys.min()) * S))))


def mask(rings, S=1, winding=False, center=False):
    """环集合 → (181S, 360S) 布尔陆掩膜。

    经度是周期的：环常常被整体平移到 [0, 360]，也可能跨 ±180。做法与前端
    一致——每个环在 −360 / 0 / +360 三个相位各画一次，取并集。只对**真的
    贴着接缝**的环做三次（其余环一次就够），否则 34 帧要多花一倍时间。

    `winding=False`（默认）用奇偶判定，与 `coastmask._fill_ring` 逐字对应，
    所以 S=1 与 `land_mask` 逐格相同。`winding=True` 用非零绕数：**画区的时候
    必须用它**——环极的陆带在复制成两圈的栅格上绕两圈才闭合，奇偶判定会把
    整条南极带判成"外面"（实测少一条大陆）。矢量岸线的环不会绕两圈，所以
    陆掩膜仍用奇偶，两边各用各的对。
    """
    R, C = H * S, W * S
    out = np.zeros((R, C), bool)
    off = 0.5 if center else 0.0
    lat = 90.0 - (np.arange(R, dtype=float) + off) / S
    lon = -180.0 + (np.arange(C, dtype=float) + off) / S
    for ring in rings:
        if len(ring) < 3:
            continue
        pts = CM.unwrap([(float(x), float(y)) for x, y in ring])
        xs = np.array([p[0] for p in pts])
        ys = np.array([p[1] for p in pts])
        r0, r1 = _rows_span(ys, S)
        if r1 < r0:
            continue
        circumpolar = (xs.max() - xs.min()) >= 340.0
        x2 = np.roll(xs, -1)
        y2 = np.roll(ys, -1)
        need = (xs.min() < -170.0) or (xs.max() > 170.0)
        for sh in ((-360.0, 0.0, 360.0) if need else (0.0,)):
            xa, xb = xs + sh, x2 + sh
            for r in range(r0, r1 + 1):
                la = lat[r]
                cross = (ys > la) != (y2 > la)
                if not cross.any():
                    if circumpolar and (la > ys.max() if la > 0 else la < ys.min()):
                        out[r, :] = True
                    continue
                xi = ((xb[cross] - xa[cross]) * (la - ys[cross])
                      / (y2[cross] - ys[cross]) + xa[cross])
                # 方向：边往下走 +1、往上走 −1。**非零绕数**，不是奇偶。
                # 环极的陆带在复制成两圈的栅格上会绕两圈才闭合（实测 1817
                # 个顶点、跨 720°）：奇偶判定里被穿四次正好抵消，整条南极带
                # 判成"外面"——图上少了一条大陆。绕数下它还是 2，照样是里。
                if winding:
                    # 非零绕数。**不取模**：环极陆带已经在生成时落到一个
                    # 世界里（见 make_region_map._band_rings），取模反而会把
                    # 它两端的穿越叠在一起、互相抵消。
                    sg = np.where(ys[cross] > y2[cross], 1, -1)
                    o = np.argsort(xi)
                    xx, sg = xi[o], sg[o]
                    pre = np.concatenate(([0], np.cumsum(sg)))
                    k = np.searchsorted(xx, lon + 1e-9, side='right')
                    row = pre[k] != 0
                else:
                    xi.sort()
                    row = np.zeros(C, bool)
                    for kk in (-360.0, 0.0, 360.0):
                        row |= (np.searchsorted(xi, lon + kk + 1e-9) % 2 == 1)
                if circumpolar and (la > ys.max() or la < ys.min()):
                    row[:] = True
                out[r] |= row
    return out


_cache = {}


def land(ma, S=1):
    key = (int(ma), int(S))
    if key not in _cache:
        _cache[key] = mask(CM.rings_at(int(ma)), S)
    return _cache[key]


def selfcheck(ages=(228, 148, 66)):
    """S=1 必须与 `coastmask.land_mask` 逐格相同。"""
    for ma in ages:
        a = land(ma, 1)
        b = CM.land_mask(ma)
        d = int((a != b).sum())
        print('%3d Ma  S=1 陆 %5d  与 land_mask 差 %d 格' % (ma, int(a.sum()), d))
        assert d == 0, '%d Ma 的自建掩膜与 coastmask 不一致：%d 格' % (ma, d)
    print('矢量岸线栅格化：S=1 与 coastmask.land_mask 逐格相同')


if __name__ == '__main__':
    import sys, time
    sys.stdout.reconfigure(encoding='utf-8')
    selfcheck()
    for S in (1, 6):
        t = time.time()
        m = land(66, S)
        print('66 Ma S=%d  %s  陆 %d  %.2fs' % (S, m.shape, int(m.sum()), time.time() - t))
