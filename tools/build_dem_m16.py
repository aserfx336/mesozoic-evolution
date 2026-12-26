# -*- coding: utf-8 -*-
"""PaleoDEM 跟着换模型：把 Scotese 的高程「值」搬到 Matthews2016 的「位置」上。

为什么不能直接用旧的 seaway
--------------------------
`data/seaway_v2.json` 是「PALEOMAP 的古位置 + Scotese 的高程」。换模型之后
岸线走到 M16 的位置，高程还留在 PALEOMAP 的位置——差 5–19°，图纸上就是
「陆地在这、浅海在那」。v2.143 已经为东亚修过一次同样的问题（那次是 ΔR），
这次是整张图。

做法：把高程从「格子」搬到「地壳」
--------------------------------
旧做法把高程当成**屏幕上的格子**的属性：格子在这，就画在这。可高程其实是
**那块地壳**的属性。所以：

  1. 每个现代 1° 格有自己的板号（M16 与 PALEOMAP 各分一次区）；
  2. 它在 Scotese 那一帧里落在哪一格 → 取那一格的高程（这是 Scotese 认为
     这块地壳当时多高：陆表海、深海、冰盖后的回弹都在里面）；
  3. 它在 M16 里落在哪一格 → 把那个高程写到那里（东亚叠 ΔR，全球叠真极移）。

于是高程随板块走，位置由模型定。两者只有一套旋转，不会再打架。

代价：**Scotese 的 1° 格心与我们的格心不重合**，采样是最近邻，边界会差
半格（1° 栅格固有）。这与 v2.156 的浅海补水面是同一个量级的问题，不新增。

产物：data/seaway_m16.json（与 seaway_v2.json 同一格式：3 值 + RLE）

用法：python tools/build_dem_m16.py [--probe]
"""

import json
import math
import os
import sys
import time

import numpy as np
import pygplates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import rotlib as RL                   # noqa: E402
import compare_models as CM           # noqa: E402
import build_seaway as B              # noqa: E402
from build_m16_shift import EA, grid, mat  # noqa: E402

OUT = os.path.join(ROOT, 'data', 'seaway_m16.json')
ZOUT = os.path.join(ROOT, 'data', 'seaway_m16_z.json')
ROT = os.path.join(ROOT, 'data', 'm16_rot_v1.json')

NLON, NLAT = B.NLON, B.NLAT

_lon = np.arange(-180, 180, dtype=float)
_lat = np.arange(90, -91, -1, dtype=float)
_LOd, _LAd = np.meshgrid(_lon, _lat)      # 度（分区要用度）
_LO, _LA = np.radians(_LOd), np.radians(_LAd)
_V = np.stack([np.cos(_LA) * np.cos(_LO),
               np.cos(_LA) * np.sin(_LO),
               np.sin(_LA)], axis=-1).reshape(-1, 3)


def to_idx(lon, lat):
    """经纬度 → 扁平格号（行 0 = 90°N，列 0 = -180°E）。"""
    r = np.clip(np.round(90.0 - lat).astype(int), 0, NLAT - 1)
    c = np.clip(np.round((lon + 180.0) % 360.0).astype(int), 0, NLON - 1)
    return r * NLON + c


def pid_array(mod):
    rot, part = mod
    pts = [pygplates.PointOnSphere(float(la), float(lo))
           for la, lo in zip(_LAd.reshape(-1), _LOd.reshape(-1))]
    out = np.zeros(len(pts), dtype=np.int32)
    for i, p in enumerate(pts):
        r = part.partition_point(p)
        if r is not None:
            out[i] = r.get_feature().get_reconstruction_plate_id()
    return out


def rle(buf):
    out = []
    prev = buf[0]
    n = 1
    for v in buf[1:]:
        if v == prev:
            n += 1
        else:
            out.append(int(prev))
            out.append(int(n))
            prev = v
            n = 1
    out.append(int(prev))
    out.append(int(n))
    return out


def despeckle(a, k=6):
    """3×3 多数滤波，只改「孤格」。

    为什么需要：高程是**逐格**搬的（每个现代格带着自己的值去找新位置），
    两个格会撞到同一格（后写的赢），也会有格落空（由邻域补）。撞与落空
    在陆海边界上就表现成椒盐点——图上是一片豆点。实验过两种替代：
    ①按板块整体搬（pack_seaway 的做法）会撕出整片的假海；②把阈值放宽到
    「4 邻域」会把真实的小陆架抹掉。多数滤波只动那些 8 邻域里 ≥k 个与它
    不同的格子，陆架边界不动。
    """
    g = a.reshape(NLAT, NLON)
    out = g.copy()
    for r in range(1, NLAT - 1):
        for c in range(NLON):
            nb = [g[r - 1, c], g[r + 1, c], g[r, (c - 1) % NLON],
                  g[r, (c + 1) % NLON], g[r - 1, (c - 1) % NLON],
                  g[r - 1, (c + 1) % NLON], g[r + 1, (c - 1) % NLON],
                  g[r + 1, (c + 1) % NLON]]
            same = sum(1 for x in nb if x == g[r, c])
            if same <= 8 - k:
                vals = {}
                for x in nb:
                    vals[x] = vals.get(x, 0) + 1
                out[r, c] = max(vals, key=vals.get)
    return out.reshape(-1)


def fill_i16(a, miss=-1):
    """把哨兵（默认 −1）用最近邻补上，返回 int16 数组。

    这里是 int16 而不是 bytearray：无值要一个负数哨兵。上一版把哨兵
    +1 塞进 uint8 再减回来，结果 255 漏进图层（v=255 既不等于 1 也不等于 2，
    页面当「没有高程」处理，整片陆地变成未知色）。

    高程层传 `miss=-9999`：**不能拿 −1 当哨兵**，−1 m 是合法高程，
    两者一混，整个大洋的高程都会被当成「无值」而被邻域填掉。
    """
    a = np.asarray(a).reshape(NLAT, NLON).copy()
    empty = a <= miss
    for rad in (1, 2, 3, 5):
        if not empty.any():
            break
        for r, c in zip(*np.where(empty)):
            acc = []
            for dr in range(-rad, rad + 1):
                for dc in range(-rad, rad + 1):
                    rr, cc = r + dr, (c + dc) % NLON
                    if 0 <= rr < NLAT and a[rr, cc] > miss:
                        acc.append(a[rr, cc])
            if acc:
                a[r, c] = int(round(float(np.mean(acc))))
                empty[r, c] = False
    a[empty] = 0
    return a.reshape(-1)


def fill(buf):
    """空格（无值）用最近的非空邻格补：3×3、再 5×5。"""
    a = np.frombuffer(buf, dtype=np.uint8).reshape(NLAT, NLON).astype(np.int16)
    empty = a < 0
    for rad in (1, 2, 3, 5):
        if not empty.any():
            break
        for r, c in zip(*np.where(empty)):
            acc = []
            for dr in range(-rad, rad + 1):
                for dc in range(-rad, rad + 1):
                    rr, cc = r + dr, (c + dc) % NLON
                    if 0 <= rr < NLAT and a[rr, cc] >= 0:
                        acc.append(a[rr, cc])
            if acc:
                a[r, c] = int(round(float(np.mean(acc))))
                empty[r, c] = False
    a[a < 0] = 0
    return bytearray(a.astype(np.uint8).tobytes())


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    probe = '--probe' in sys.argv
    frames = grid()[:1] if probe else grid()
    rots = json.load(open(ROT, encoding='utf-8'))
    fr = rots['frames']

    t0 = time.time()
    print('分区：M16 …')
    mp = CM.load('Matthews16', 'matthews2016')
    pid16 = pid_array(mp)
    print('分区：PALEOMAP …（采样 Scotese 的高程用）')
    pidp = pid_array(CM.load('PALEOMAP', ''))
    print('  %d 格，M16 板 %d 个，PALEOMAP 板 %d 个（%.0fs）'
          % (len(pid16), len(set(pid16.tolist())), len(set(pidp.tolist())),
             time.time() - t0))

    rot16 = mp[0]
    rotp = CM.load('PALEOMAP', '')[0]
    out = {}
    zout = {}
    meta = []
    for ma in frames:
        dem = int(round(ma / 5.0) * 5)
        g = B.load_frame(dem)
        if g is None:
            print('  %3d Ma 缺 DEM 帧' % ma)
            continue
        z = np.full(NLAT * NLON, -9999.0)
        for r in range(NLAT):
            row = g[r]
            for c in range(NLON):
                if row[c] is not None:
                    z[r * NLON + c] = row[c]
        # ── 1) 现代格 → Scotese 那一帧的高程 ──
        # 无值哨兵用 −9999，**不能再用 −1**：−1 是合法高程（−1 m），
        # 而第 2 步的判类要问「这个格有没有值」，两者一混就把整个大洋
        # 判成「无值」，随后被 fill_i16 按邻域填成陆地——v2.159 起
        # seaway_v2/v3 里 v==0 一格不剩（60% 的深海变成 88% 的陆地），
        # 就是这里。详见 docs/海侵修复-哨兵与坐标系.md。
        MISSING = -9999.0
        val = np.full(NLAT * NLON, MISSING)
        for pid in np.unique(pidp):
            idx = np.where(pidp == pid)[0]
            M = mat(rotp.get_rotation(ma, int(pid)))
            p = _V[idx] @ M.T
            lon = np.degrees(np.arctan2(p[:, 1], p[:, 0]))
            lat = np.degrees(np.arcsin(np.clip(p[:, 2], -1, 1)))
            v = z[to_idx(lon, lat)]
            val[idx] = np.where(v > -9990, v, MISSING)
        # ── 2) 现代格 → M16 位置（东亚叠 ΔR，全球叠真极移）──
        Rtpw = RL.axis_angle(RL.vec(11.0, 0.0), fr[str(ma)]['theta'])
        M_ea = np.array(fr[str(ma)]['dR_ea'], dtype=float)
        buf = np.full(NLAT * NLON, -1, dtype=np.int16)
        zbuf = np.full(NLAT * NLON, MISSING)
        for pid in np.unique(pid16):
            idx = np.where(pid16 == pid)[0]
            M = mat(rot16.get_rotation(ma, int(pid)))
            if int(pid) in EA:
                M = M_ea @ M
            M = Rtpw @ M
            p = _V[idx] @ M.T
            lon = np.degrees(np.arctan2(p[:, 1], p[:, 0]))
            lat = np.degrees(np.arcsin(np.clip(p[:, 2], -1, 1)))
            dst = to_idx(lon, lat)
            vv = val[idx]
            has = vv > -9990
            cls = np.where(~has, -1,
                           np.where(vv > 0, 2,
                                    np.where(vv > B.SHALLOW, 1, 0)))
            buf[dst] = cls.astype(np.int16)
            zbuf[dst] = np.where(has, vv, MISSING)
        a = fill_i16(buf)
        a = despeckle(a)
        # 搬移后的高程（int16，米）：下游的「低保真」判据要用同一个坐标系，
        # 否则又回到「岸线在 M16、高程在 PALEOMAP」的错位。
        za = fill_i16(zbuf.astype(np.int16), miss=-9999)
        sh = int((a == 1).sum())
        out[str(ma)] = rle(a.astype(np.uint8))
        zout[str(ma)] = rle(za.astype(np.int16))
        meta.append([ma, dem, sh])
        print('  %3d Ma → DEM %3d  深海 %5d 浅海 %5d 陆地 %5d（%.0fs）'
              % (ma, dem, int((a == 0).sum()), sh, int((a == 2).sum()),
                 time.time() - t0))

    if not probe:
        json.dump({'_doc': '陆表海图层（v2.159 换基准模型）。高程取自 PALEOMAP '
                           'PaleoDEM（Scotese & Wright 2018），位置取自 '
                           'Matthews2016：每个现代 1° 格带着自己的高程随板块走。'
                           '3 值：0=深海 1=陆表海 2=陆地。RLE，行 90°N→−90°S。'
                           ' v2.164 修哨兵（−1 → −9999）：此前的 v==0 全被当'
                           '「无值」填成陆地。',
                   'model': 'Matthews16', 'w': NLON, 'h': NLAT,
                   'shallow': B.SHALLOW, 'rle': True, 'pairs': meta,
                   'frames': out},
                  open(OUT, 'w', encoding='utf-8'), ensure_ascii=False,
                  separators=(',', ':'))
        print('\n→ %s（%.0f KB，%d 帧，%.1f 分钟）'
              % (OUT, os.path.getsize(OUT) / 1024.0, len(out),
                 (time.time() - t0) / 60))
        # 搬移后的高程（米）：`build_shelf` 的补片判据要用同一坐标系的高程。
        json.dump({'_doc': '搬移后的高程（米，int16）。与 seaway_m16.json '
                           '同一套位置：现代 1° 格带高程随板块走，叠 ΔR 与真极移。'
                           'RLE，行 90°N→−90°S。',
                   'model': 'Matthews16', 'w': NLON, 'h': NLAT,
                   'rle': True, 'frames': zout},
                  open(ZOUT, 'w', encoding='utf-8'), ensure_ascii=False,
                  separators=(',', ':'))
        print('→ %s（%.0f KB）' % (ZOUT, os.path.getsize(ZOUT) / 1024.0))


if __name__ == '__main__':
    main()
