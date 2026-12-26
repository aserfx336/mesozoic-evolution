# -*- coding: utf-8 -*-
"""球面旋转的小工具：矩阵、轴角、Wahba 拟合。

三个脚本共用（`build_ea_shift.py`、`pack_seaway.py`、`build_eastasia_rigid.py`），
所以单独放一个文件，避免各写一份再对不上。

约定：全部用**单位向量**。经纬度 ↔ 向量的换算在 `vec` / `lonlat`，
不做任何投影——投影是画图的事。
"""

import math

import numpy as np

R_EARTH = 6371.0


def vec(lon, lat):
    lo, la = math.radians(lon), math.radians(lat)
    return np.array([math.cos(la) * math.cos(lo),
                     math.cos(la) * math.sin(lo),
                     math.sin(la)])


def lonlat(v):
    v = np.asarray(v, dtype=float)
    n = np.linalg.norm(v)
    if n < 1e-12:
        return 0.0, 0.0
    v = v / n
    return (math.degrees(math.atan2(v[1], v[0])),
            math.degrees(math.asin(max(-1.0, min(1.0, v[2])))))


def axis_angle(axis, deg):
    """绕 axis 转 deg 度的旋转矩阵（罗德里格斯公式）。"""
    a = np.asarray(axis, dtype=float)
    a = a / np.linalg.norm(a)
    th = math.radians(deg)
    K = np.array([[0, -a[2], a[1]],
                  [a[2], 0, -a[0]],
                  [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * (K @ K)


def mat_from_pygplates(fr):
    """pyGPlates 的 FiniteRotation → 3×3 矩阵。

    没有直接接口，所以对三个基向量各作用一次再拼列。
    """
    m = np.zeros((3, 3))
    for i in range(3):
        e = np.zeros(3)
        e[i] = 1.0
        p = fr * _pt(e)
        x, y, z = p.to_xyz()
        m[0, i], m[1, i], m[2, i] = x, y, z
    return m


def _pt(v):
    import pygplates
    return pygplates.PointOnSphere(float(v[0]), float(v[1]), float(v[2]))


def wahba(u, v, w=None):
    """求旋转 R，使 Σ wᵢ|R·uᵢ − vᵢ|² 最小。u、v 为单位向量。"""
    if w is None:
        w = np.ones(len(u))
    H = np.zeros((3, 3))
    for a, b, wi in zip(u, v, w):
        H += wi * np.outer(a, b)
    U, S, Vt = np.linalg.svd(H)
    d = float(np.sign(np.linalg.det(Vt.T @ U.T)))
    R = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T
    res = [math.degrees(math.acos(max(-1, min(1, float(np.dot(R @ a, b))))))
           for a, b in zip(u, v)]
    return R, res


def angle_between(a, b):
    return math.degrees(math.acos(max(-1, min(1, float(np.dot(a, b))))))


def rotation_angle(R):
    """旋转矩阵对应的转角（度）。"""
    t = (np.trace(R) - 1.0) / 2.0
    return math.degrees(math.acos(max(-1.0, min(1.0, t))))


def solve_axis_angle(axis, apply_fn, target, lo=-30.0, hi=30.0, it=42):
    """求转角 θ，使 apply_fn(θ) 最接近 target（标量）。二分。

    `apply_fn(θ)` 返回一个标量。用在「绕某轴转多少度能让华北落到目标纬度」。
    """
    f = lambda th: apply_fn(th) - target
    flo, fhi = f(lo), f(hi)
    if flo * fhi > 0:
        # 区间内没变号：取端点里更近的那个
        return lo if abs(flo) < abs(fhi) else hi
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if flo * fm <= 0:
            hi, fhi = mid, fm
        else:
            lo, flo = mid, fm
    return 0.5 * (lo + hi)
