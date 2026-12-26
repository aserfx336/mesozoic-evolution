# -*- coding: utf-8 -*-
"""把 PaleoDEM 切成「深海 / 陆表海 / 陆地」三层，打包给前端。

数据：PALEOMAP PaleoDEM（Scotese & Wright 2018），1°×1°，每 5 Myr 一帧，
     高程已经是在**古坐标**下，不需要再转。

分界：elev > 0 陆地；−200 < elev ≤ 0 陆表海；≤ −200 深海。
      200 m 这个门槛是「陆架坡折」的常用近似，也是 Scotese 图集里浅海着色的下界。

v2.143 起这一层要跟着海岸线一起动，否则「陆地在 A、浅海在 B」：

  1. **按板块搬**：604（华北）/ 611（华南）的格点按 ΔR 搬走。
     原处清成深海（那是特提斯洋面），落点写回原值；离散化留的洞用邻域补。
  2. **全局转**：整张图乘 R_tpw（真极移），与海岸线、块表用同一个矩阵。

两套旋转都读 `data/ea_rot_v1.json`（由 `build_ea_shift.py` 生成）。
没有那个文件时自动退回「不平移」的旧行为。

产物：data/seaway_v2.json（有旋转时）/ seaway_v1.json（无旋转时）
"""

import json
import math
import os
import sys

import numpy as np
import pygplates

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import build_seaway as B          # noqa: E402
import rotlib as RL               # noqa: E402

EA = os.path.join(ROOT, 'data', 'ea_rot_v1.json')
OUT_S = os.path.join(ROOT, 'data', 'seaway_v2.json')
OUT_0 = os.path.join(ROOT, 'data', 'seaway_v1.json')
ROT = os.path.join(ROOT, 'data', 'pmm', 'Rotations', 'PALEOMAP_PlateModel.rot')
STATIC = os.path.join(ROOT, 'data', 'pmm', 'StaticPolygons',
                      'PALEOMAP_PlatePolygons.gpml')

# 与 build_ea_shift.EA_PIDS 一致：东亚拼贴体的 11 个小板
EA_PIDS = [602, 603, 604, 605, 609, 610, 611, 614, 628, 631, 637,
           615, 616, 619]

OURS = [228, 223, 218, 213, 208, 203, 198, 193, 188, 183, 178, 173,
        168, 163, 158, 153, 148, 143, 138, 133, 128, 123, 118, 113,
        108, 103, 98, 93, 88, 83, 78, 73, 68, 66]

NLON, NLAT = B.NLON, B.NLAT

# 输出格点的单位向量，全局只算一次
_lon = np.arange(-180, 180, dtype=float)
_lat = np.arange(90, -91, -1, dtype=float)
_LO, _LA = np.meshgrid(_lon, _lat)
_LO, _LA = np.radians(_LO), np.radians(_LA)
_V = np.stack([np.cos(_LA) * np.cos(_LO),
               np.cos(_LA) * np.sin(_LO),
               np.sin(_LA)]).reshape(3, -1)


def nearest_dem(ma):
    return int(round(ma / 5.0) * 5)


def classify(g):
    """返回 0=深海 1=浅海 2=陆地 的字节数组（行 0 = 90°N）。"""
    out = bytearray(NLON * NLAT)
    for r in range(NLAT):
        base = r * NLON
        row = g[r]
        for c in range(NLON):
            z = row[c]
            if z is None:
                out[base + c] = 0
            elif z > 0:
                out[base + c] = 2
            elif z > B.SHALLOW:
                out[base + c] = 1
            else:
                out[base + c] = 0
    return out


def warp(buf, M):
    """按 M 重采样：out[p] = src[M⁻¹·p]，最近邻。整张图一次向量化算完。"""
    src = np.frombuffer(bytes(buf), dtype=np.uint8).reshape(NLAT, NLON)
    q = M.T @ _V
    lo = np.degrees(np.arctan2(q[1], q[0]))
    la = np.degrees(np.arcsin(np.clip(q[2], -1.0, 1.0)))
    cc = (np.rint(lo).astype(np.int32) + 180) % NLON
    rr = np.clip(np.rint(90.0 - la).astype(np.int32), 0, NLAT - 1)
    return src[rr, cc].astype(np.uint8).tobytes()


def plate_mask(rec_polys):
    """把重建后的多边形栅格化成布尔网格（格心落在面内为真）。"""
    m = np.zeros((NLAT, NLON), dtype=bool)
    for poly in rec_polys:
        # PointOnSphere 没有 get_longitude/get_latitude，要 to_lat_lon()（返回 lat, lon）
        pts = [q.to_lat_lon() for q in poly.get_exterior_ring_points()]
        lo = [lon for lat, lon in pts]
        la = [lat for lat, lon in pts]
        c0 = max(0, int(math.floor(min(lo) + 180)))
        c1 = min(NLON - 1, int(math.ceil(max(lo) + 180)))
        r0 = max(0, int(math.floor(90 - max(la))))
        r1 = min(NLAT - 1, int(math.ceil(90 - min(la))))
        if c1 < c0 or r1 < r0:
            continue
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                if m[r, c]:
                    continue
                p = pygplates.PointOnSphere(90.0 - r, c - 180.0)
                if poly.is_point_in_polygon(p):
                    m[r, c] = True
    return m


def move_region(buf, M, mask):
    """把 mask 内的格按 M 搬走。原处清深海，落点写回。"""
    src = np.frombuffer(bytes(buf), dtype=np.uint8).reshape(NLAT, NLON)
    out = src.copy()
    out[mask] = 0                                  # 原处：洋面
    rr, cc = np.nonzero(mask)
    if not len(rr):
        return buf, 0
    v = _V[:, rr * NLON + cc]                      # 3×n
    q = M @ v
    lo = np.degrees(np.arctan2(q[1], q[0]))
    la = np.degrees(np.arcsin(np.clip(q[2], -1.0, 1.0)))
    tc = (np.rint(lo).astype(np.int32) + 180) % NLON
    tr = np.clip(np.rint(90.0 - la).astype(np.int32), 0, NLAT - 1)
    out[tr, tc] = src[rr, cc]
    return out.tobytes(), int(len(rr))


def fill_holes(buf, rounds=2):
    """离散化会在新位置留单格空洞：用 8 邻域里最多的非零值填。"""
    a = np.frombuffer(bytes(buf), dtype=np.uint8).reshape(NLAT, NLON).copy()
    for _ in range(rounds):
        zero = a == 0
        if not zero.any():
            break
        pad = np.pad(a, 1, mode='edge')
        vals = np.stack([pad[1 + dr:1 + dr + NLAT, 1 + dc:1 + dc + NLON]
                         for dr in (-1, 0, 1) for dc in (-1, 0, 1)])
        cand = np.where(vals > 0, vals, 0)
        cnt = np.stack([(cand == k).sum(axis=0) for k in (1, 2)])
        best = np.argmax(cnt, axis=0) + 1
        has = cnt.max(axis=0) > 0
        a[zero & has] = best[zero & has]
    return a.tobytes()


def rle(buf):
    """游程编码：[值, 长度, 值, 长度, …]。全图 6.5 万格，RLE 后约 2–4 千段。"""
    out = []
    prev = buf[0]
    n = 1
    for v in buf[1:]:
        if v == prev:
            n += 1
        else:
            out.append(prev)
            out.append(n)
            prev = v
            n = 1
    out.append(prev)
    out.append(n)
    return out


def _tpw(fr):
    """从帧记录里还原全局 TPW 矩阵（只存了 θ 与轴）。"""
    return RL.axis_angle(RL.vec(11.0, 0.0), fr['theta'])


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    shifted = os.path.exists(EA) and '--no-shift' not in sys.argv
    rots = json.load(open(EA, encoding='utf-8'))['frames'] if shifted else {}
    rot = pygplates.RotationModel(ROT) if shifted else None
    statics = list(pygplates.FeatureCollection(STATIC)) if shifted else []

    def plate_polys(pid, ma):
        sel = [f for f in statics
               if f.get_reconstruction_plate_id() == pid]
        if not sel:
            return []
        rec = []
        pygplates.reconstruct(sel, rot, rec, ma)
        return [r.get_reconstructed_geometry() for r in rec
                if hasattr(r.get_reconstructed_geometry(),
                           'get_exterior_ring_points')]

    frames, meta = {}, []
    for ma in OURS:
        dem = nearest_dem(ma)
        g = B.load_frame(dem)
        if g is None:
            print('%3d Ma → DEM %3d 缺帧' % (ma, dem))
            continue
        buf = classify(g)
        moved = 0
        theta = None
        if shifted and str(ma) in rots:
            fr = rots[str(ma)]
            for pid in EA_PIDS:
                M = np.array(fr['dR'][str(pid)], dtype=float)
                m = plate_mask(plate_polys(pid, ma))
                buf, n = move_region(buf, M, m)
                moved += n
            buf = fill_holes(buf)
            buf = warp(buf, _tpw(fr))
            theta = fr['theta']
        sh = sum(1 for v in buf if v == 1)
        frames[str(ma)] = rle(buf)
        meta.append((ma, dem, sh, moved))
        print('%3d Ma → DEM %3d  浅海 %5d（%.0f%%）  搬移 %4d 格  θ=%s'
              % (ma, dem, sh, 100.0 * sh / (NLON * NLAT), moved,
                 '—' if theta is None else '%.2f' % theta))

    out = OUT_S if shifted else OUT_0
    data = {
        '_doc': '陆表海图层。PALEOMAP PaleoDEM（Scotese & Wright 2018），1°。'
                '3 值：0=深海 1=陆表海(0~-200m) 2=陆地。RLE 编码，'
                '行序从 90°N 到 -90°S，列从 -180°E 起。'
                + ('v2.143 起已按板块重投影东亚、并叠加真极移。' if shifted else ''),
        'w': NLON, 'h': NLAT, 'shallow': B.SHALLOW,
        'rle': True, 'shifted': bool(shifted),
        'pairs': meta,
        'frames': frames,
    }
    json.dump(data, open(out, 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print('\n→ %s（%.0f KB，%d 帧）'
          % (out, os.path.getsize(out) / 1024.0, len(frames)))


if __name__ == '__main__':
    main()
