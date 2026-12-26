# -*- coding: utf-8 -*-
"""陆地的连通分量：产地在不在「它自己那块陆」上。

为什么需要它
------------
到 v2.162，产地判据只问一句「这一格是不是陆」。于是两种完全不同的情况
被当成一样：

  · 产地落在它自己那块大陆上                    → 对
  · 产地落在一块 3 格宽的孤岛上（同一条海岸线）  → 也判对

后者在图上就是「这个化石在一个不可能有它的地方」——比如热河落在一座
脱离亚洲的小岛上。**位置对不等于陆对。**

判据的形状
----------
对每个陆生产地：

  1. 先按画法算「有效陆地」——岸线环（含极冠环、极区缺口）盖住，
     且没有被浅海（v=1）或挖开的水（v=3）压掉。这与页面上看到的着色一致。
  2. 求连通分量（经度环绕、极点行特殊）。
  3. 取该产地 `blocks` 提示里的块，算出这些块在这一帧的图上位置，
     找它们各自（或最近陆地）的分量。
  4. **产地必须与它自己那块的至少一个分量相同**，否则不符。

两条工程上的让步，都写在这里而不是藏在代码里：

  · **桥 1 格缝**。地图是 1°、岸线简化 0.5°，两大洲之间常常只剩 1 格宽的
    水——那不是海。所以先做一次「8 邻域 ≥6 个是陆就填上」的闭合。
    真正的窄海（莫桑比克海峡 4–5°、红海 2–3°）不受影响。
  · **块点可能在水里**（参考点本来就取在海岸线上）。所以块点先就近
    找 5° 内的陆地，再取分量。

用法：
    python tools/landgraph.py 168          # 打一张连通分量统计表
    python tools/landgraph.py 168 --ascii  # 打粗略的陆地/分量图
"""

import json
import os
import sys
from collections import deque

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

H, W = 181, 360
_CLOSE_K = 6          # 8 邻域里 ≥6 个是陆 → 填上（桥 1 格缝）
_cache = {}


def _frames():
    import check_seaways_vs_lit as S
    return S.load_sw()


def eff_land(t, shelf=True):
    """可通行面：岸线盖住（或浅海）且不是挖开的水。

    `shelf=True`（默认）把**浅海（0~−200 m）算作可通行**。理由：这一层问的是
    「这个产地是不是落在它自己那块陆上」，而陆架不是开阔洋——坦达古鲁本身
    就是潮坪—潟湖相，落在陆架上是对的。挖开的水（v=3）不算：那是我们判定
    「这里是水」的格。

    `shelf=False` 退回「只有陆」的严格版，用来对照。
    """
    import coastmask as C
    base = np.array(C.land_mask(t), dtype=bool)
    _d, frames = _frames()
    import check_seaways_vs_lit as S
    fr = frames[S.frame_key(frames, t)]
    v = np.frombuffer(bytes(fr), dtype=np.uint8).reshape(H, W)
    if shelf:
        base |= (v == 1)
    base &= (v != 3)
    return base


def close_gaps(m, k=_CLOSE_K):
    """填 1 格缝：水格但 8 邻域里 ≥k 个是陆 → 当陆。"""
    out = m.copy()
    land = m.astype(np.uint8)
    nb = (np.roll(land, 1, 0) + np.roll(land, -1, 0)
          + np.roll(land, 1, 1) + np.roll(land, -1, 1)
          + np.roll(np.roll(land, 1, 0), 1, 1) + np.roll(np.roll(land, 1, 0), -1, 1)
          + np.roll(np.roll(land, -1, 0), 1, 1) + np.roll(np.roll(land, -1, 0), -1, 1))
    out[(~m) & (nb >= k)] = True
    return out


def labels(t):
    """连通分量标记。返回 (labels, sizes)。labels[r][c] = 0 表示水。"""
    key = int(t)
    if key in _cache:
        return _cache[key]
    m = close_gaps(eff_land(t))
    lab = np.zeros((H, W), dtype=np.int32)
    sizes = [0]
    cur = 0
    for r0 in range(H):
        for c0 in range(W):
            if not m[r0, c0] or lab[r0, c0]:
                continue
            cur += 1
            n = 0
            dq = deque([(r0, c0)])
            lab[r0, c0] = cur
            while dq:
                r, c = dq.popleft()
                n += 1
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    rr, cc = r + dr, (c + dc) % W
                    if 0 <= rr < H and m[rr, cc] and not lab[rr, cc]:
                        lab[rr, cc] = cur
                        dq.append((rr, cc))
            sizes.append(n)
    _cache[key] = (lab, sizes)
    return lab, sizes


def comp_at(t, lon, lat):
    lab, sizes = labels(t)
    r = int(round(90 - lat))
    c = int(round((lon + 180) % 360)) % W
    if not (0 <= r < H):
        return 0, 0
    k = int(lab[r, c])
    return k, (sizes[k] if k else 0)


def comp_near(t, lon, lat, rad=5.0):
    """最近陆地的分量（块点常常落在海岸线上，先就近找）。"""
    k, s = comp_at(t, lon, lat)
    if k:
        return k, s, 0.0
    best = None
    for dd in range(1, int(rad) + 1):
        for dr in range(-dd, dd + 1):
            for dc in range(-dd, dd + 1):
                if max(abs(dr), abs(dc)) != dd:
                    continue
                k, s = comp_at(t, lon + dc, lat + dr)
                if k:
                    d = (dr * dr + (dc * np.cos(np.radians(lat))) ** 2) ** 0.5
                    if best is None or d < best[0]:
                        best = (d, k, s)
        if best is not None:
            return best[1], best[2], best[0]
    return 0, 0, None


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    t = int(sys.argv[1]) if len(sys.argv) > 1 else 168
    lab, sizes = labels(t)
    order = sorted(range(1, len(sizes)), key=lambda k: -sizes[k])
    print('%d Ma：陆地 %d 格，分量 %d 个' % (t, int((lab > 0).sum()), len(sizes) - 1))
    print('%-6s %8s %s' % ('分量', '格数', '代表位置'))
    for k in order[:12]:
        rr, cc = np.where(lab == k)
        r0, c0 = int(rr[len(rr) // 2]), int(cc[len(cc) // 2])
        print('%-6d %8d  %.0f°E %.0f°N' % (k, sizes[k], c0 - 180, 90 - r0))
    if '--ascii' in sys.argv:
        print()
        for r in range(0, H, 6):
            row = ''
            for c in range(0, W, 4):
                k = lab[r, c]
                row += '.' if k == 0 else (chr(ord('A') + order.index(k))
                                          if k in order[:26] else '*')
            print(row)


if __name__ == '__main__':
    main()
