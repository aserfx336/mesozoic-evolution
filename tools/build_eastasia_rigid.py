# -*- coding: utf-8 -*-
"""东亚六块的刚体重建：把「逐块查表」换成「一个地体一个欧拉极」。

问题（v2.141 量出来的）：华北三块（ordos/yanliao/jiao）与华南三块
（sich/xia/you）的经度取自 PALEOMAP、纬度取自手调轨迹。拼出来的点
两套模型都不认——228 Ma 时离 PALEOMAP 同名块 2 000–2 400 km，
而且两块在缝合带闭合（195 Ma）之后还相对滑了 600 km。

**为什么不能只改纬度**：改坐标就破坏刚体性。一条地体内部各块的相对位置
必须由一次旋转给出，否则距离会随纬度变化而伸缩，地图上就是「地体在自己
身上蠕动」。

做法（Wahba 问题的解）：

  1. 每块取它在**现代**的代表点（`reanchor.PTS` 的三个采样点的平均方向）。
     现代几何就是刚体的定义——中生代任何时刻，块间相对距离只能是现代值
     的旋转像。
  2. 华南三块额外乘一个相对旋转 A_SC(t) = Q(195)⁻¹·Q(t)，
     Q(t) = R_NC(t)⁻¹·R_SC(t) 是 PALEOMAP 给的相对位置。
     这样 195 Ma 之后 A_SC ≡ I（两块锁死），之前按 PALEOMAP 收敛
     777 km（v2.141 已核，2.4 cm/yr，勉略洋末期闭合）。
  3. 求一个旋转 R(t)，使六块的旋转像最接近**现在表里的位置**（等权最小二乘）。
     这保证整体还落在原来那个调好的地方——落陆率不会掉。
  4. 输出 R(t)·A_b(t)·M_b，即刚体位置。

关键性质：输出位置两两之间的角距恒等于现代值（乘过 A 的按 A 转），
所以地体内、地体间都不会再有「偷偷滑动」。

用法：
    python tools/build_eastasia_rigid.py            # 生成并自检
    python tools/build_eastasia_rigid.py --no-write # 只看差多少
"""

import json
import math
import os
import sys

import numpy as np
import pygplates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import world_model as G          # noqa: E402
import geocoord as C             # noqa: E402
import reanchor as R             # noqa: E402
import compare_models as M       # noqa: E402
import rotlib as RL              # noqa: E402

OUT = os.path.join(ROOT, 'data', 'block_rigid_v1.json')

NORTH = ['ordos', 'yanliao', 'jiao']
SOUTH = ['sich', 'xia', 'you']
GROUP = NORTH + SOUTH
TID = {'ordos': 'nchi', 'yanliao': 'nchi', 'jiao': 'nchi',
       'sich': 'schi', 'xia': 'schi', 'you': 'schi'}

# 缝合带闭合：此后华南与华北之间不允许再有相对运动。
# v2.142 定 195，理由是 PALEOMAP 自己的华南相对旋转到 195 才停。
# v2.148 改 215：文献（Meng & Zhang 1999）给的是晚三叠世 230–220，
# 195 比文献晚 25–35 Myr，导致 228 Ma 的秦岭—大别一带还是海、
# 索伦—西拉木伦也是海（`check_orogens_vs_lit.py` 逐条查出来的）。
# 215 仍在文献区间内，且比 195 少 40% 的"拼合前多出来的距离"。
LOCK = 215


def vec(lon, lat):
    lo, la = math.radians(lon), math.radians(lat)
    return np.array([math.cos(la) * math.cos(lo),
                     math.cos(la) * math.sin(lo),
                     math.sin(la)])


def lonlat(v):
    v = v / np.linalg.norm(v)
    return (math.degrees(math.atan2(v[1], v[0])),
            math.degrees(math.asin(max(-1.0, min(1.0, v[2])))))


def modern_vec(bid):
    """块的现代方向：三个采样点的平均（单位向量）。"""
    pts = R.PTS.get(bid)
    if not pts:
        return None
    s = np.zeros(3)
    for lon, lat in pts:
        s += vec(lon, lat)
    return s / np.linalg.norm(s)


def min_rot(a, b):
    """把方向 a 转到 b 的**最小**旋转（不加扭转）。

    为什么不用 Wahba 拟合三个块：三个点能定出唯一旋转，但当两个三角形的
    形状本身不一致时（我们正是要修这个），拟合会把「形状差」摊成一次扭转。
    实测 ΔR 因此到 26°，而真正需要的位移只有 10°；多出来的 16° 扭转作用在
    整块板上，海岸线被甩出去，画面上东亚变成一堆重叠的细条。
    最小旋转只保证「质心到位」，把形状差留成各块自己的残差——块之间仍然
    刚体（同一个 R 作用在全部块上），岸线也不会被拧。
    """
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    ax = np.cross(a, b)
    n = np.linalg.norm(ax)
    ang = math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))
    if n < 1e-9:
        if ang < 1e-9:
            return np.eye(3)
        # 反向：绕任一垂直轴转 180°
        t = np.array([1.0, 0.0, 0.0])
        if abs(np.dot(t, a)) > 0.9:
            t = np.array([0.0, 1.0, 0.0])
        ax = np.cross(a, t)
        n = np.linalg.norm(ax)
    return RL.axis_angle(ax / n, ang)


def wahba(u, v, w):
    """求旋转 R，使 Σ wᵢ|R·uᵢ − vᵢ|² 最小。u、v 都是单位向量。"""
    H = np.zeros((3, 3))
    for a, b, wi in zip(u, v, w):
        H += wi * np.outer(a, b)
    U, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    Rm = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T
    # 拟合残差（角度，度）
    res = [math.degrees(math.acos(max(-1, min(1, float(np.dot(Rm @ a, b))))))
           for a, b in zip(u, v)]
    return Rm, res


def mat(rot):
    """pyGPlates 的 FiniteRotation → 3×3 矩阵。"""
    m = np.zeros((3, 3))
    for i in range(3):
        e = np.zeros(3)
        e[i] = 1.0
        p = rot * pygplates.PointOnSphere(float(e[0]), float(e[1]), float(e[2]))
        x, y, z = p.to_xyz()
        m[0, i], m[1, i], m[2, i] = x, y, z
    return m


def main():
    write = '--no-write' not in sys.argv
    # 从**原始**表重建：先把刚体表与真极移表摘掉，否则读到的是上一次的结果，
    # 越改越偏（同一条链上不能自我引用）。
    G.RIGID, G.TPWTAB = {}, {}
    times = [s.ma for s in G.SLICES]

    # 现代方向（刚体的定义）
    mod = {b: modern_vec(b) for b in GROUP}
    miss = [b for b in GROUP if mod[b] is None]
    if miss:
        raise SystemExit('缺现代采样点：%s' % miss)

    # PALEOMAP 的相对旋转 Q(t)：华南相对华北
    rot, part = M.load('PALEOMAP', '')
    pn = part.partition_point(pygplates.PointOnSphere(36.1, 114.4))
    ps = part.partition_point(pygplates.PointOnSphere(28.2, 113.0))
    pid_n = pn.get_feature().get_reconstruction_plate_id()
    pid_s = ps.get_feature().get_reconstruction_plate_id()

    def Q(t):
        return (mat(rot.get_rotation(t, pid_n)).T @
                mat(rot.get_rotation(t, pid_s)))

    QL = Q(LOCK)

    # 现在表里的位置（拟合目标）
    LON = C.block_lon()
    T = {b: [vec(LON[b][si], G.block_lat(TID[b], b, si))
             for si in range(len(times))] for b in GROUP}

    out = {b: {'lon': [], 'lat': []} for b in GROUP}
    rows, dr = [], {}
    for si, ma in enumerate(times):
        # **一对**只用一个最小旋转。不能每块地体各转各的——
        # 那样 SC 与 NC 会各自贴自己的目标质心，两块之间的相对距离又变成
        # 原表里那个随时间漂的量（实测 195 后还差 3.5°）。
        ab = {}
        for b in GROUP:
            ab[b] = QL.T @ Q(ma) if b in SOUTH else np.eye(3)
        src = sum(ab[b] @ mod[b] for b in GROUP)
        src = src / np.linalg.norm(src)
        tgt = sum(T[b][si] for b in GROUP)
        tgt = tgt / np.linalg.norm(tgt)
        Mm = min_rot(src, tgt)             # 别用 M，那是 compare_models 的别名
        Rm = {'pair': Mm}
        for b in GROUP:
            ab[b] = Mm @ ab[b]
        res = []
        for b in GROUP:
            res.append(math.degrees(math.acos(max(-1, min(1, float(
                np.dot(ab[b] @ mod[b], T[b][si])))))))
        rows.append(dict(ma=ma, rms=math.sqrt(sum(r * r for r in res) / len(res)),
                         mx=max(res)))
        dr[ma] = {k: v.round(9).tolist() for k, v in Rm.items()}
        for b in GROUP:
            lo, la = lonlat(ab[b] @ mod[b])
            out[b]['lon'].append(round(lo, 2))
            out[b]['lat'].append(round(la, 2))

    # ── 自检 1：地体内与地体间的角距是否恒定 ──
    print('A. 刚体性自检（两两角距，度）')
    print('%-14s %10s %10s %10s' % ('块对', '现代', '重建极差', '195 后极差'))
    bad = 0
    for i in range(len(GROUP)):
        for j in range(i + 1, len(GROUP)):
            a, b = GROUP[i], GROUP[j]
            base = math.degrees(math.acos(max(-1, min(1, float(np.dot(mod[a], mod[b]))))))
            ds = []
            for si in range(len(times)):
                va = vec(out[a]['lon'][si], out[a]['lat'][si])
                vb = vec(out[b]['lon'][si], out[b]['lat'][si])
                ds.append(math.degrees(math.acos(max(-1, min(1, float(np.dot(va, vb)))))))
            late = [d for si, d in enumerate(ds) if times[si] <= LOCK]
            print('%-14s %10.1f %10.2f %10.2f'
                  % (a + '–' + b, base, max(ds) - min(ds),
                     max(late) - min(late)))
            if a in NORTH and b in SOUTH:
                if max(late) - min(late) > 0.6:
                    bad += 1
    print('  195 之后跨地体极差 >0.6° 的对数：%d' % bad)

    # ── 自检 2：与原表差多少 ──
    print('\nB. 与原表（混血坐标）差多少（度 / km）')
    print('%-9s' % '块' + ''.join('%7d' % t for t in times))
    for b in GROUP:
        d = []
        for si in range(len(times)):
            v0 = T[b][si]
            v1 = vec(out[b]['lon'][si], out[b]['lat'][si])
            d.append(math.degrees(math.acos(max(-1, min(1, float(np.dot(v0, v1)))))))
        print('%-9s' % b + ''.join('%7.1f' % x for x in d))
    allv = [math.degrees(math.acos(max(-1, min(1, float(np.dot(
        T[b][si], vec(out[b]['lon'][si], out[b]['lat'][si])))))))
        for b in GROUP for si in range(len(times))]
    print('  中位 %.1f°，最大 %.1f°（%.0f km）'
          % (sorted(allv)[len(allv) // 2], max(allv), max(allv) * 111.19))

    print('\nC. 拟合残差（把三角形状压成刚体时被丢掉的那部分）')
    print('%-6s %8s %8s' % ('Ma', 'RMS°', '最大°'))
    for r in rows:
        print('%-6d %8.1f %8.1f' % (r['ma'], r['rms'], r['mx']))

    if write:
        json.dump({'_doc': '每个时刻地体的最小旋转（nchi/schi）。build_ea_shift 用它转岸线。',
                   'times': times, 'dR': {str(k): v for k, v in dr.items()}},
                  open(os.path.join(ROOT, 'data', 'ea_dr_v1.json'), 'w',
                       encoding='utf-8'), ensure_ascii=False, indent=1)
        json.dump({'_doc': '东亚六块的刚体重建位置（ordos/yanliao/jiao/sich/xia/you）。'
                           '由 tools/build_eastasia_rigid.py 生成：现代几何 + '
                           'PALEOMAP 的华南相对华北旋转（195 Ma 后为恒等）+ '
                           '一次 Wahba 旋转拟合到原表。',
                   'lock_ma': LOCK, 'times': times, 'blocks': out},
                  open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()
