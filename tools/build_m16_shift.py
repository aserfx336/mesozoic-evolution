# -*- coding: utf-8 -*-
"""Matthews2016 岸线重投影：本地重建 + ΔR（东亚）+ 真极移。

为什么不用 GWS 下载的岸线
------------------------
`gws.gplates.org/reconstruct/coastlines` 只回几何，**不带板块号**（features 里
没有 properties）。没有板块号就没法只给东亚加 ΔR——那会把整张图一起转。
所以改成：拿我们一直在用的那份现代岸线（PALEOMAP_coastlines.gpmlz，带板号），
**只换旋转模型**：板号按 M16 的静态多边形重新分区，旋转用本地 M16 的 .rot。

这么做还有一个好处：**形状一个顶点都没变，变的只有位置**。换模型这件事
本来就该只动位置——如果形状也变了，就分不清哪部分是模型差、哪部分是数据差。

ΔR 只作用于东亚拼贴体（601 华北 / 602 华南 + 中南半岛 / 日本 / 台湾那一组）。
理由与 v2.142 相同：M16 也不认华北的古地磁（168 Ma 给 47.6°，文献 37.5°），
所以刚体表 + ΔR 这套机制保留，只是数值从 19° 重算成 11°。

产物：
  data/coast_m16_ea/<帧>.json     重投影后的岸线（34 帧）
  data/m16_rot_v1.json            每帧的 ΔR、θ、板号分区缓存

用法：python tools/build_m16_shift.py [--probe]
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
import world_model as G               # noqa: E402
import reanchor as R                  # noqa: E402
import compare_models as CM           # noqa: E402
import m16ea                          # noqa: E402
from build_ea_shift import TPW_AXIS, tpw_lat, theta_at  # noqa: E402

COAST = os.path.join(ROOT, 'data', 'pmm', 'Coastlines', 'PALEOMAP_coastlines.gpmlz')
OUTDIR = os.path.join(ROOT, 'data', 'coast_m16_ea')
ROTOUT = os.path.join(ROOT, 'data', 'm16_rot_v1.json')
PIDCACHE = os.path.join(ROOT, 'data', 'm16_pid_map.json')

# 跟着 ΔR 走的 M16 板：中国 + 中南半岛 + 日本 + 台湾/吕宋。
# 不含 580（塔里木）、609/616（青藏）、401/430/450–468（西伯利亚/哈萨克）、
# 901（太平洋）——它们在 M16 里的位置本来就接近我们的表。
EA = [601, 602, 603, 604, 607, 612, 613, 614, 619, 621, 623, 624, 625,
      626, 627, 629, 630, 631, 636, 647, 648, 649, 657, 659, 673, 737,
      7250, 60201, 60301, 60302, 60401, 60402, 60403, 60404, 60405, 60406,
      64701, 67301]
NORTH = ['ordos', 'yanliao', 'jiao']
SOUTH = ['sich', 'xia', 'you']


def grid():
    return list(range(228, 67, -5)) + [66]


def rigid_at(bid, ma):
    T = [s.ma for s in G.SLICES]
    blk = G.RIGID.get(bid)
    if blk is None:
        return None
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


def mat(q):
    m = np.zeros((3, 3))
    for i in range(3):
        e = np.zeros(3)
        e[i] = 1.0
        p = q * pygplates.PointOnSphere(float(e[0]), float(e[1]), float(e[2]))
        x, y, z = p.to_xyz()
        m[0, i], m[1, i], m[2, i] = x, y, z
    return m


def pid_of_features(part):
    """每个要素 → M16 板号（取第一个环的代表点，失败则用要素里最后一个）。"""
    cache = {}
    if os.path.exists(PIDCACHE):
        try:
            cache = json.load(open(PIDCACHE, encoding='utf-8'))
        except Exception:
            cache = {}
    return cache


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    probe = '--probe' in sys.argv
    times = grid()[:1] if probe else grid()
    os.makedirs(OUTDIR, exist_ok=True)
    mod = CM.load('Matthews16', 'matthews2016')
    if mod is None:
        raise SystemExit('载入 Matthews2016 失败')
    rot, part = mod
    feats = list(pygplates.FeatureCollection(COAST))

    # ── 现代几何 + 每要素的 M16 板号（只算一次，落盘） ──
    cache = {}
    if os.path.exists(PIDCACHE):
        cache = json.load(open(PIDCACHE, encoding='utf-8'))
    polys = []
    changed = 0
    for fi, f in enumerate(feats):
        old = f.get_reconstruction_plate_id()
        g = f.get_geometry()
        if not hasattr(g, 'get_exterior_ring_points'):
            continue
        ring = [(p.to_lat_lon()[1], p.to_lat_lon()[0])
                for p in g.get_exterior_ring_points()]
        if not ring:
            continue
        key = str(fi)
        pid = cache.get(key)
        if pid is None:
            # 多点投票：单点会落在板缝的另一侧
            votes = {}
            for k in (0, len(ring) // 3, 2 * len(ring) // 3):
                lo, la = ring[k]
                r = part.partition_point(pygplates.PointOnSphere(la, lo))
                if r is None:
                    continue
                v = r.get_feature().get_reconstruction_plate_id()
                votes[v] = votes.get(v, 0) + 1
            pid = max(votes, key=votes.get) if votes else old
            cache[key] = pid
            changed += 1
        polys.append((pid, old, ring))
    json.dump(cache, open(PIDCACHE, 'w', encoding='utf-8'))
    print('要素 %d，M16 分区 %d 个（其余沿用旧板号）'
          % (len(polys), sum(1 for v in cache.values())))

    # 现代方向（刚体表的定义）
    out = {}
    t0 = time.time()
    for ma in times:
        # ── ΔR：M16 的拼贴体位置 → 刚体表位置 ──
        # 没有刚体表（纯模型模式）→ ΔR 就是恒等
        vs, tg = [], []
        for b in NORTH + SOUTH:
            rb = rigid_at(b, ma)
            if rb is None:
                continue
            tg.append(rb)
            for lo, la in R.PTS[b]:
                r = part.partition_point(pygplates.PointOnSphere(la, lo))
                if r is None:
                    continue
                pid = r.get_feature().get_reconstruction_plate_id()
                vs.append(mat(rot.get_rotation(ma, pid)) @ RL.vec(lo, la))
        if not vs or not tg:
            src = tgt = np.array([1.0, 0.0, 0.0])
        else:
            src = np.sum(vs, axis=0)
            src /= np.linalg.norm(src)
            tgt = sum(tg)
            tgt /= np.linalg.norm(tgt)
        ax = np.cross(src, tgt)
        n = np.linalg.norm(ax)
        ang = math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(src, tgt))))))
        M = RL.axis_angle(ax / n, ang) if n > 1e-9 else np.eye(3)

        theta = theta_at(ma)
        Rtpw = RL.axis_angle(TPW_AXIS, theta)

        # 每板的旋转矩阵：M16 × (ΔR 若在拼贴体)
        Rpid = {}
        body = []
        for pid, old, ring in polys:
            if pid not in Rpid:
                Rp = mat(rot.get_rotation(ma, pid))
                if m16ea.in_ea(pid):
                    Rp = M @ Rp
                Rpid[pid] = Rtpw @ Rp
            Rp = Rpid[pid]
            pts = []
            for lo, la in ring:
                lo2, la2 = RL.lonlat(Rp @ RL.vec(lo, la))
                pts.append([round(lo2, 3), round(la2, 3)])
            if len(pts) >= 4:
                body.append({'type': 'Feature',
                             'geometry': {'type': 'Polygon', 'coordinates': [pts]}})
        json.dump({'type': 'FeatureCollection', 'features': body},
                  open(os.path.join(OUTDIR, '%d-matthews2016.json' % ma), 'w',
                       encoding='utf-8'), ensure_ascii=False,
                  separators=(',', ':'))
        out[str(ma)] = dict(theta=round(theta, 4), tpw_lat=round(tpw_lat(ma), 2),
                            dR_ea=M.round(9).tolist(), n_feat=len(body))
        print('%3d Ma  面 %4d  θ=%6.2f°  ΔR=%5.2f°  (%.0fs)'
              % (ma, len(body), theta, RL.rotation_angle(M), time.time() - t0))

    if not probe:
        json.dump({'_doc': 'M16 岸线重投影：本地重建（板号按 M16 静态多边形重分区），'
                           'ΔR 只作用于东亚拼贴体，R_tpw 全局（0N/11E）。',
                   'model': 'Matthews16', 'tpw_axis_lonlat': [11.0, 0.0],
                   'ea_pids': EA, 'frames': out},
                  open(ROTOUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('\n→ %s（%.1f 分钟）' % (ROTOUT, (time.time() - t0) / 60))


if __name__ == '__main__':
    main()
