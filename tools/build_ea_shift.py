# -*- coding: utf-8 -*-
"""把东亚海岸线按刚体表重投影，并叠上真极移；同时输出两套旋转给 DEM 与块表用。

要解决的是 v2.142 留下的那条账：PALEOMAP 把东亚岸线画在它自己算的纬度
（228 Ma 约 45°N），古地磁说 20–30°N。块移到古地磁位置以后，岸线留在海里。

两个旋转，含义不同，必须分开看：

  ΔR（按板块）——「PALEOMAP 把这块放错了多少」。
      由刚体表反解：让 PALEOMAP 的三块旋转像最贴近刚体表的三块（Wahba）。
      只对 604（华北）/ 611（华南）生效，其余板块原样。

  R_tpw（全局）——「整个固体地球相对自转轴转了多少」。
      真极移：Hou et al. 2024 (Nat Commun) 的晚侏罗世往返。
      轴取论文给的 (0°N, 11°E)；转角不直接取论文的角度（那是华北的古纬度
      变化量，不是球面转角），而是解一个 θ 使华北的纬度变化量对上：
      155→147 南移 12°（1.5°/Myr），147→141 北返 10°（1.6°/Myr），135 回到 0。
      **全局**——所有板块、所有岸线、所有块一起转。只转华北会造出 12° 的假相对运动。

用法：
    python tools/build_ea_shift.py --probe      # 只跑一片，看耗时
    python tools/build_ea_shift.py              # 34 片全跑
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

import rotlib as RL                 # noqa: E402
import world_model as G             # noqa: E402
import geocoord as C                # noqa: E402
import reanchor as R                # noqa: E402

ROT = os.path.join(ROOT, 'data', 'pmm', 'Rotations', 'PALEOMAP_PlateModel.rot')
COAST = os.path.join(ROOT, 'data', 'pmm', 'Coastlines',
                     'PALEOMAP_coastlines.gpmlz')
OUTDIR = os.path.join(ROOT, 'data', 'coast_ea')
ROTOUT = os.path.join(ROOT, 'data', 'ea_rot_v1.json')

NORTH = ['ordos', 'yanliao', 'jiao']
SOUTH = ['sich', 'xia', 'you']
PID_N, PID_S = 604, 611            # 华北 / 华南 在 PALEOMAP 里的板块号

# 东亚不是一个板块。PALEOMAP 把这块拼贴体拆成十来个小板，按 228 Ma 的旋转
# 相似性归组（与 604 差 <12° 的算华北组，与 611 差 <12° 的算华南组）：
#   华北组 602 604 609 610 614 628 631 637
#   华南组 603 605 611
# 只搬 604/611 会让其余小板的岸线留在原地，画面上东亚被切成几片。
# v2.146：加上巽他拼贴体 615/616/619（印支—Sibumasu—巽他）。
# 不加的下场是：华南被 ΔR 搬走 2 100 km，印支留在原地，松马缝合带
# （240 Ma 前就闭合）被撕开一道 3 000 km 的假海——v2.145 用文献库查出来的。
# 三块跟着华南组走**同一个** Mv@M_ea：刚体，相对位置不变。
EA_PIDS = [602, 603, 604, 605, 609, 610, 611, 614, 628, 631, 637,
           615, 616, 619]

# 真极移的纬度日程：按 Hou et al. 2024 的观测值，不是球面转角
TPW_SCHED = [(228, 0.0), (155, 0.0), (147, -12.0), (141, -2.0), (135, 0.0),
             (66, 0.0)]
TPW_AXIS = RL.vec(11.0, 0.0)       # 论文：轴在（现代）西非，0°N, 11°E


# 方位角：华北相对华南的逆时针旋转
# Uno et al. 2003 (GJI 154:801)：早侏罗以来 NCB 相对 SCB 逆时针 12°–32°，
#   并称早侏罗世是「碰撞引发的旋转高峰」；Huang et al. 2008 给晚三叠—中侏罗
#   NCB/SCB 反向旋转 35°/42°。取 12–32 的中值 22° 作相对量，
#   按 42:35 分给两块（NCB 12°、SCB 10°），200→150 Ma 线性加载。
VERT = {'north': (200.0, 150.0, 12.0), 'south': (200.0, 150.0, -10.0)}


def vert_angle(ma, key):
    a, b, ang = VERT[key]
    if ma >= a:
        return 0.0
    if ma <= b:
        return ang
    return ang * (a - ma) / (a - b)


def grid():
    return list(range(228, 67, -5)) + [66]


def tpw_lat(ma):
    """该时刻真极移造成的纬度偏移（度，负=南）。按日程线性内插。"""
    for (a, va), (b, vb) in zip(TPW_SCHED, TPW_SCHED[1:]):
        if b <= ma <= a:
            f = (a - ma) / (a - b) if a != b else 0.0
            return va + (vb - va) * f
    return 0.0


_THETA = {}


def theta_at(ma):
    """真极移的球面转角（度）。**按 11 片解，再插值到 34 帧。**

    为什么不直接按 34 帧解：块表与气候只有 11 片，岸线有 34 帧。若岸线按
    34 帧的日程转 12°、块表只有 11 片，147 Ma 的谷底会落在采样点之间，
    块跟不上岸——岸沉下去、点留在原地，又变成一次错位。
    所以两头都用同一张 θ(t)：11 片上解，中间线性插。
    代价是表不出 −12°，只能表出跨 152 的那一档（约 −4.5°）。
    """
    if not _THETA:
        _solve_theta_table()
    T = [s.ma for s in G.SLICES]
    if ma >= T[0]:
        return _THETA[T[0]]
    if ma <= T[-1]:
        return _THETA[T[-1]]
    for i in range(len(T) - 1):
        if T[i] >= ma >= T[i + 1]:
            f = (T[i] - ma) / (T[i] - T[i + 1])
            return _THETA[T[i]] + (_THETA[T[i + 1]] - _THETA[T[i]]) * f
    return 0.0


def _solve_theta_table():
    if not G.RIGID:
        # 纯模型模式：θ 本来是解「华北落到日程纬度」得来的，没有刚体表就没有锚
        for sl in G.SLICES:
            _THETA[sl.ma] = 0.0
        return
    for sl in G.SLICES:
        ma = sl.ma
        nc = sum(rigid_at(b, ma) for b in NORTH)
        nc = nc / np.linalg.norm(nc)
        base = RL.lonlat(nc)[1]
        want = base + tpw_lat(ma)
        th = 0.0
        if abs(tpw_lat(ma)) > 1e-9:
            th = RL.solve_axis_angle(
                TPW_AXIS,
                lambda x, c=nc: RL.lonlat(RL.axis_angle(TPW_AXIS, x) @ c)[1],
                want)
        _THETA[ma] = th


def rigid_at(bid, ma):
    """刚体表在任意时刻的位置（按 11 片线性内插到向量，再归一）。"""
    T = [s.ma for s in G.SLICES]
    blk = G.RIGID[bid]
    if ma >= T[0]:
        i0 = i1 = 0
        f = 0.0
    elif ma <= T[-1]:
        i0 = i1 = len(T) - 1
        f = 0.0
    else:
        i0 = 0
        while i0 < len(T) - 1 and T[i0 + 1] > ma:
            i0 += 1
        i1 = i0 + 1
        f = (T[i0] - ma) / (T[i0] - T[i1])
    a = RL.vec(blk['lon'][i0], blk['lat'][i0])
    b = RL.vec(blk['lon'][i1], blk['lat'][i1])
    v = a + (b - a) * f
    return v / np.linalg.norm(v)


def main():
    probe = '--probe' in sys.argv
    times = grid()[:1] if probe else grid()
    os.makedirs(OUTDIR, exist_ok=True)

    rot = pygplates.RotationModel(ROT)
    feats = list(pygplates.FeatureCollection(COAST))

    # 现代方向（刚体的定义）
    mod = {}
    for b in NORTH + SOUTH:
        pts = R.PTS[b]
        s = sum(RL.vec(lon, lat) for lon, lat in pts)
        mod[b] = s / np.linalg.norm(s)

    # 预先把每个要素的板块号记下来，重建时不用再问
    pid_of = [f.get_reconstruction_plate_id() for f in feats]

    out = {}
    t0 = time.time()
    for ti, ma in enumerate(times):
        # ── ΔR：把 PALEOMAP 的**质心**搬到刚体表的质心（最小旋转，不加扭转）──
        # 不用 Wahba 拟合三块：形状差会被摊成扭转，整块板被甩出去。
        # 华北与华南**用同一个** ΔR（与 build_eastasia_rigid 里「一对只用一个
        # 旋转」对应）。分开算会让两块岸线各走各的，缝合带被撕开。
        src = sum(RL.mat_from_pygplates(rot.get_rotation(ma, pid)) @ mod[b]
                  for pid, ids in ((PID_N, NORTH), (PID_S, SOUTH))
                  for b in ids)
        src = src / np.linalg.norm(src)
        tgt = sum(rigid_at(b, ma) for b in NORTH + SOUTH)
        tgt = tgt / np.linalg.norm(tgt)
        ax = np.cross(src, tgt)
        n = np.linalg.norm(ax)
        ang = math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(src, tgt))))))
        M_ea = RL.axis_angle(ax / n, ang) if n > 1e-9 else np.eye(3)

        # 方位角：绕各自质心的竖轴转。轴过质心 → 质心不动 → 两块的中心距不变，
        # 变的只是朝向。这正是「相对位移为 0、但方位没建模」那一块的补丁。
        dR = {}
        for tag, ids in (('north', NORTH), ('south', SOUTH)):
            c = sum(rigid_at(b, ma) for b in ids)
            c = c / np.linalg.norm(c)
            Mv = RL.axis_angle(c, vert_angle(ma, tag))
            grp = [602, 609, 610, 614, 628, 631, 637, 604] if tag == 'north' \
                else [603, 605, 611, 615, 616, 619]
            for pid in grp:
                dR[pid] = Mv @ M_ea

        # ── R_tpw：解转角，使华北的纬度变化量对上日程 ──
        theta = theta_at(ma)
        Rtpw = RL.axis_angle(TPW_AXIS, theta)

        nc = sum(rigid_at(b, ma) for b in NORTH)
        nc = nc / np.linalg.norm(nc)
        base_lat = RL.lonlat(nc)[1]

        # ── 重建 + 变换 + 写出 ──
        rec = []
        pygplates.reconstruct(feats, rot, rec, ma)
        body = []
        for r in rec:
            g = r.get_reconstructed_geometry()
            pid = r.get_feature().get_reconstruction_plate_id()
            M = dR.get(pid)
            rings = []
            nrings = 1 + (g.get_number_of_interior_rings()
                          if hasattr(g, 'get_number_of_interior_rings') else 0)
            for k in range(nrings):
                pts = (g.get_exterior_ring_points() if k == 0
                       else g.get_interior_ring_points(k - 1))
                ring = []
                for p in pts:
                    lat, lon = p.to_lat_lon()
                    v = RL.vec(lon, lat)
                    if M is not None:
                        v = M @ v
                    v = Rtpw @ v
                    lo, la = RL.lonlat(v)
                    ring.append([round(lo, 4), round(la, 4)])
                if len(ring) >= 4:
                    rings.append(ring)
            if rings:
                body.append({'type': 'Feature',
                             'geometry': {'type': 'Polygon',
                                          'coordinates': rings}})
        fn = os.path.join(OUTDIR, '%d-paleomap.json' % ma)
        json.dump({'type': 'FeatureCollection', 'features': body},
                  open(fn, 'w', encoding='utf-8'),
                  ensure_ascii=False, separators=(',', ':'))
        out[str(ma)] = dict(
            theta=round(theta, 4), tpw_lat=round(tpw_lat(ma), 2),
            dR={str(k): v.round(9).tolist() for k, v in dR.items()},
            n_feat=len(body))
        print('%3d Ma  面 %4d  θ=%6.2f°  Δlat=%5.1f°  ΔR(604)=%5.2f°  ΔR(611)=%5.2f°  (%.0fs)'
              % (ma, len(body), theta, tpw_lat(ma),
                 RL.rotation_angle(dR[PID_N]), RL.rotation_angle(dR[PID_S]),
                 time.time() - t0))

    if not probe:
        json.dump({'_doc': '东亚岸线重投影用的旋转：ΔR 按板块、R_tpw 全局（轴 0N/11E）。',
                   'tpw_axis_lonlat': [11.0, 0.0],
                   'tpw_schedule': TPW_SCHED,
                   'frames': out},
                  open(ROTOUT, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('\n→ %s（%.1f 分钟）' % (ROTOUT, (time.time() - t0) / 60))


if __name__ == '__main__':
    main()
