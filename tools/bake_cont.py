# -*- coding: utf-8 -*-
# ⚠️ 已停用（2026-10-28，v2.194）：页面不再读取 region_map_cont_v1.json，
# 时间轴回到 5 Ma 整数步进。这个脚本与其产物留档，是因为里面的判据、阈值、
# 失败模式都是量出来的（见下面长注释）——将来若真有了亚 5 Ma 的板块模型数据，
# 从这里起步比从零写好。**不要再把它接回页面**：中间态没有数据来源这件事，
# 换多少种插值方法都变不出来。
"""把 34 个关键帧烘成「每块陆地一次刚体旋转」：data/region_map_cont_v1.json。

## 为什么不是逐顶点直线插值（v2.190 → v2.191 的返工）

v2.190 的做法是：把相邻两帧的同一个环重采样到同点数，然后**在经纬度上逐顶点
直线 lerp**。跑通了、f=0 也逐像素对得上，但它不是板块运动：

1. **真实板块在球面上是绕欧拉极的刚体旋转**（GPlates 一类模型给的就是每块板
   每段时间的旋转极与角度）。经纬度上的直线 lerp 对应球面上的等角航线，板块
   会被拉伸/挤压——同一块板内两点的距离在插值中间会变。实测拉伸到 5–15%
   （海岸线"呼吸"一次），放大看就是岸线在蠕动而不是整体转过去。
2. 更要命的是**配对**。v2.190 的配对用「平面 shoelace 面积 + 经纬度均值质心」，
   对绕极的环全是垃圾值（一条绕极窄带的平面面积能算成 14700°²、质心跑到极点
   附近），于是这些环全部配不上对，被当成"孤环"**冻结**在原位——
   实测平均 17.8%、最差 56% 的陆地像素在整个 5 Myr 里一动不动，到关键帧瞬移。
3. 配对还会配错：实测 6.4% 的环位移与它 20° 内邻居的位移中位数差 >5°，
   最坏一例在 128→123 里"飞"了 69°——一块大陆横穿整个地图。

**所以这一版把运动学模型换掉**：

- 配对改用**球面量**：单位向量质心 + 球面面积 + 3D 弦距。绕极环不再是特例。
- 每对环用 **Wahba 拟合**出一个旋转 R（这就是"欧拉极 + 转角"），再做 2 轮
  外点剔除。前端按 R(t)=exp(t·log R) 旋转——板块**刚体**转过去，形状一点不变。
- 端点仍然精确：预烘时算出残差 resᵢ = Bᵢ − R·Aᵢ（球面弦向量），前端用
  P(t) = normalize(R(t)·Aᵢ + t·resᵢ)。t=0 是 A，t=1 是 B，中间是"刚体旋转 +
  线性消解的模型间差异"。res 的 RMS 只有 0.5–0.7°，因为两个关键帧本来就是
  同一套模型的两个时刻。
- **配不上对的碎片不再冻结**：把它的旋转设成最近的"好环"的旋转，让它跟着
  那块板走（一个岛、一块飞地、一次分裂出来的碎片，物理上就是这么回事）。
- 拟合出来的转角 >12°（5 Myr 走 12° = 1400 km/Myr，荒谬）或残差 >4° 的环，
  当作**配错对**处理，同样改骑邻居的旋转。这条把"横穿地图"的伪运动堵掉。
- 区层不烘几何：每个区记下它落在**哪条陆地环**里，前端用那条环的同一个 R(t)
  旋转区的顶点。色块因此跟着板块一起转，不再停在上一帧。

坐标存法与 v2.190 相同（每环 ref + int16 偏移 + 每环量化尺度），另加：
每环 4 个 int16 存单位四元数、每个区 1 个 int16 存所属环。

用法：
  python tools/bake_cont.py            # 全量
  python tools/bake_cont.py --limit 3  # 只烘前 3 对，量体积与耗时
"""
import base64
import json
import math
import os
import sys
import time

import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import _probe_cont as P            # noqa: E402

DATA = os.path.join(ROOT, 'data', 'region_map_v1.json')
OUT = os.path.join(ROOT, 'data', 'region_map_cont_v1.json')
VERSION = 'v2.191'

MIN_AREA = 0.2      # 小于这个球面面积（deg²）不配对，直接骑邻居
RSC = 30000.0       # 残差量化：球面弦向量，1/30000 ≈ 0.0019°
MAX_ROT = 12.0      # 单步转角上限（度）。5 Myr 走 12° = 1400 km/Myr，必是配错
MAX_RES = 5.0       # 拟合残差上限（度）。超过说明这两个环不是同一块地
D2R = math.pi / 180.0


# ── 球面基元 ──────────────────────────────────────────────────────────
def uvec(lon, lat):
    lo, la = np.radians(lon), np.radians(lat)
    c = np.cos(la)
    return np.stack([c * np.cos(lo), c * np.sin(lo), np.sin(la)], axis=1)


def sph_area(r):
    """球面多边形面积（deg²）。平面 shoelace 对绕极环会给出 100 倍的垃圾值。"""
    lo = np.radians(r[:, 0])
    la = np.radians(r[:, 1])
    lo2, la2 = np.roll(lo, -1), np.roll(la, -1)
    a = float(((lo2 - lo) * (np.sin(la) + np.sin(la2))).sum()) / 2.0
    return abs(a) / D2R / D2R


def centroid3(u):
    c = u.mean(0)
    n = np.linalg.norm(c)
    return c / n if n > 1e-12 else np.array([0.0, 0.0, 1.0])


def _smooth_ring(a, w):
    """沿环做环形滑动平均（窗口 w 个顶点），a 是 (n, k) 的逐顶点量。

    首尾要接上：环是闭的，用 0 填充会在接缝处留一道缝（那正是最容易被看出
    来的地方）。所以把头尾各复制 w 个再接起来卷。
    """
    n = len(a)
    if w <= 1 or n < 2 * w:
        return a
    k = np.ones(w) / float(w)
    out = np.empty_like(a)
    for c in range(a.shape[1]):
        col = a[:, c]
        ext = np.concatenate([col[-w:], col, col[:w]])
        out[:, c] = np.convolve(ext, k, mode='same')[w:w + n]
    return out


def ang3(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))


# ── 旋转 ──────────────────────────────────────────────────────────────
def wahba(ua, ub):
    """最小二乘刚体旋转：min Σ|R·a − b|²（Kabsch/Wahba）。"""
    H = ub.T @ ua
    U, _, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(U @ Vt))
    if d == 0:
        d = 1.0
    return U @ np.diag([1.0, 1.0, d]) @ Vt


def wahba_robust(ua, ub, rounds=3):
    """带外点剔除的拟合。海岸线在两帧里会被重新采样，少量点本来就不对应。"""
    R = wahba(ua, ub)
    w = np.ones(len(ua), bool)
    for _ in range(rounds):
        r = np.degrees(np.arccos(np.clip(((ua @ R.T) * ub).sum(1), -1, 1)))
        med = float(np.median(r))
        mad = float(np.median(np.abs(r - med)))
        w2 = r < med + 3.0 * max(mad, 0.05)
        if w2.sum() < max(6, int(len(ua) * 0.5)) or (w2 == w).all():
            break
        w = w2
        R = wahba(ua[w], ub[w])
    r = np.degrees(np.arccos(np.clip(((ua @ R.T) * ub).sum(1), -1, 1)))
    ang = math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(R) - 1) / 2))))
    return R, ang, float(np.sqrt((r ** 2).mean()))


def q_of(R):
    """3×3 → 单位四元数 (x,y,z,w)，取 w≥0。"""
    tr = R[0, 0] + R[1, 1] + R[2, 2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        w = 0.25 * s
        x = (R[2, 1] - R[1, 2]) / s
        y = (R[0, 2] - R[2, 0]) / s
        z = (R[1, 0] - R[0, 1]) / s
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = math.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2]) * 2
        w = (R[2, 1] - R[1, 2]) / s
        x = 0.25 * s
        y = (R[0, 1] + R[1, 0]) / s
        z = (R[0, 2] + R[2, 0]) / s
    elif R[1, 1] > R[2, 2]:
        s = math.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2]) * 2
        w = (R[0, 2] - R[2, 0]) / s
        x = (R[0, 1] + R[1, 0]) / s
        y = 0.25 * s
        z = (R[1, 2] + R[2, 1]) / s
    else:
        s = math.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1]) * 2
        w = (R[1, 0] - R[0, 1]) / s
        x = (R[0, 2] + R[2, 0]) / s
        y = (R[1, 2] + R[2, 1]) / s
        z = 0.25 * s
    if w < 0:
        x, y, z, w = -x, -y, -z, -w
    n = math.sqrt(x * x + y * y + z * z + w * w) or 1.0
    return [int(round(v / n * 32767)) for v in (x, y, z, w)]


# ── 编解码 ────────────────────────────────────────────────────────────
def enc(pts, ref, sc=100):
    """(n,2) 度 → int16 flat（经度减 ref，纬度照旧，都 ×sc）。"""
    a = np.empty(pts.shape, dtype=np.float64)
    a[:, 0] = (pts[:, 0] - ref) * sc
    a[:, 1] = pts[:, 1] * sc
    a = np.round(a)
    over = np.abs(a).max() if a.size else 0
    if over > 32767:
        raise ValueError('int16 溢出：%.0f（ref=%.2f, sc=%d）' % (over, ref, sc))
    return a.astype('<i2').flatten()


def sc_for(*arrs):
    """挑量化尺度：int16 要装下全部偏移，精度尽量细。"""
    span = max((float(np.abs(a).max()) if a.size else 0.0) for a in arrs)
    for sc in (100, 50, 25):
        if span * sc <= 32000:
            return sc
    return 25


def b64(arr):
    return base64.b64encode(np.ascontiguousarray(arr, dtype='<i2').tobytes()).decode('ascii')


def norm_ring(r):
    x = np.degrees(np.unwrap(np.radians(r[:, 0])))
    return np.stack([x, r[:, 1]], axis=1)


def span_of(r):
    return float(r[:, 0].max() - r[:, 0].min())


def fold(r, anchor=None):
    """整环沿经度平移 360 的整数倍，把重心挪进 anchor 附近。

    只平移、不逐点绕回：逐点 mod 360 会把原始数据里那条"接缝弦"换到别的经度，
    等于把多边形重新剪了一刀（形状变了，f=0 就与原图对不上）。
    """
    a = float(r[0, 0] if anchor is None else anchor)
    k = float(np.round((a - float(r[:, 0].mean())) / 360.0))
    return np.stack([r[:, 0] + 360.0 * k, r[:, 1]], axis=1)


def ring_len(r):
    return float(np.hypot(np.diff(r[:, 0]), np.diff(r[:, 1])).sum())


def _samp(r, n):
    """重采样到约 n 个点，**形状不变**。

    不用按弧长：折回窗口后接缝弦是一条 359° 的长边，一条边就吃掉三成点数。

    增采样（n>m）必须走「每条边等分加密」这一支，不能按顶点序号重采样：
    `t=linspace(0,m,n)` 落不到整数上，**原来的顶点会被跳过**，相邻两个采样点
    把每个尖角都切掉一角。v2.191 实测过这一角有多大——f=0 本该与原图逐像素
    相同，岸线上却浮出一整圈偏差，133 Ma 差 291 个采样格（0.86%），而且
    环的经度跨度会被切小 0.4°（46.83 vs 47.20），连"环极陆带画几份"的
    判据都可能因此翻边。等分加密保住每一个原顶点，f=0 就真的是 0。

    减采样（n<m，只有超过 2048 点的长环）仍按序号等距取，反正这一档是
    为了控制体积，代价是几个像素的切角。
    """
    m = len(r)
    if n == m:
        return r.copy()
    p = np.vstack([r, r[:1]])
    if n > m:
        q = int(round(n / float(m)))
        if q <= 1:
            return r.copy()          # 差得不多，原样返回，一个点都不动
        t = (np.arange(q, dtype=float) / q)[:, None, None]   # (q,1,1)
        seg = p[:-1] + (p[1:] - p[:-1]) * t                  # (q, m, 2)
        return seg.transpose(1, 0, 2).reshape(-1, 2)
    t = np.linspace(0.0, float(m), n, endpoint=False)
    i0 = np.floor(t).astype(int)
    f = (t - i0)[:, None]
    return p[i0] + (p[i0 + 1] - p[i0]) * f


def align(pa, pb, flip=True):
    """把 pb 滚到与 pa 对应点最近处；flip 时也试反向绕向。

    只按"离质心最近的点"对齐不够：两帧形状差 2–4°，最近点可能落在不同的岬角
    上，逐顶点插值时整条环会拧一圈。这里 64 个起点全试。
    """
    n = len(pa)
    best = (1e18, 0, 1)
    for sgn in ((1, -1) if flip else (1,)):
        q = pb[::-1] if sgn < 0 else pb
        for k in range(n):
            r = np.roll(q, k, axis=0)
            d = float(((pa[:, 0] - r[:, 0]) ** 2 + (pa[:, 1] - r[:, 1]) ** 2).sum())
            if d < best[0]:
                best = (d, k, sgn)
    _, k, sgn = best
    q = pb[::-1] if sgn < 0 else pb
    return np.roll(q, k, axis=0)


# ── 陆地项 ────────────────────────────────────────────────────────────
def land_items(fr):
    out = []
    for ring in fr['land']:
        raw = np.asarray(ring, dtype=float).reshape(-1, 2) / 10.0
        if len(raw) < 3:
            continue
        r = norm_ring(raw)
        ar = sph_area(r)
        if ar <= 0:
            continue
        u = uvec(r[:, 0], r[:, 1])
        # 画几份（1 份还是 ±360 三份）是这条环的**拓扑**属性 —— 它是不是一条
        # 绕极的陆带，而不是它此刻的坐标。必须在这里按**原始**数据定下来：
        # 前端若按旋转后的坐标重算，旋转让跨度滑过 349° 那条线，份数就翻了，
        # 而重算发生在动画中途，画面上就是"突然多出一条竖边"。
        # 原生 landPath 用的也是原始跨度（>=3490 千分之一度），所以 t=0 完全一致。
        wc = 1 if float(raw[:, 0].max() - raw[:, 0].min()) >= 349.0 else 0
        out.append(dict(r=r, raw=raw, ar=ar, u=u, cen=centroid3(u), wc=wc))
    return out


def _match_rms(A_i, B_j, m=96, iters=3):
    """这两个环能不能用**一次刚体旋转**对齐？返回 RMS 残差（度）。

    这是配对唯一正确的判据：板块运动本来就是刚体运动，同一块陆在两帧之间
    一定存在一个旋转把 A 的对到 B 的岸线上；不同陆块怎么转都对不上。

    不用质心（巨蛇形大陆的质心两帧能差 34°），也不用"形状点集最近距离"
    （按顶点序号取点会因帧间顶点密度不同而偏到一头，实测把好配对算成 0.2
    以上）。ICP 用的是"点到折线"的几何最近点，与顶点密度无关。
    """
    ua = uvec(*_sub(A_i['raw'], m).T)
    ub = _ring_u(B_j['raw'])
    ok = _ok_edge(ub)
    tree = cKDTree(ub)
    R = np.eye(3)
    for _ in range(iters):
        tgt, _ = nearest_on_polyline(ua @ R.T, ub, tree, ok)
        R, _, _ = wahba_robust(ua, tgt)
    tgt, _ = nearest_on_polyline(ua @ R.T, ub, tree, ok)
    _, ang, rms = wahba_robust(ua, tgt)
    return rms


def pair_shape(A, B, max_rms=4.2, lo=0.25, hi=4.0, verbose=False):
    """按「刚体对齐残差」升序贪心配对。

    代价 = ICP 残差（度），先算全部候选（面积比在 [lo,hi] 内的），再按残差从
    小到大锁定，已用过的环跳过。最好的配对一定先被锁定。

    为什么不是 linear_sum_assignment（全局最优）：它为**总代价**最优，会牺牲
    掉某一对本来很好的配对去换两对中等的（实测配对数 117 → 98）。
    为什么不是"按面积贪心"：大环先挑，一个中等环抢走别人的对象会连锁把大环
    挤到没有对象（实测 188→183 的最大两块 6577/2579°² 同时配不上，而它们的
    形状差只有 0.2°）—— 配不上的大块会被当成孤环骑到邻居身上，画面上就是
    "整块大陆漂走、压到别的陆地"。
    """
    if not A or not B:
        return []
    bkeys = [_ring_u(b['raw']) for b in B]
    cand = []
    for i in range(len(A)):
        for j in range(len(B)):
            r = A[i]['ar'] / max(B[j]['ar'], 1e-9)
            if r < lo or r > hi:
                continue
            c = _match_rms(A[i], B[j])
            if c < max_rms:
                cand.append((c, i, j))
    cand.sort()
    ua, ub, out = set(), set(), []
    for c, i, j in cand:
        if i in ua or j in ub:
            continue
        ua.add(i)
        ub.add(j)
        out.append((i, j))
    if verbose:
        free = [i for i in range(len(A)) if i not in ua]
        if free:
            big = max(free, key=lambda i: A[i]['ar'])
            best = min((_match_rms(A[big], B[j]), j) for j in range(len(B)))
            print('      最大未配 A%d 面积 %.0f → 最佳候选 B%d 残差 %.2f°'
                  % (big, A[big]['ar'], best[1], best[0]))
    return out


def _sub(r, m=16):
    if len(r) <= m:
        return r
    return r[np.linspace(0, len(r) - 1, m).astype(int)]


def shape_dist(A_i, B_j, m=16):
    """两个环之间的"形状距离"（度）：A 的采样点到 B 采样点集的最近距离中位数。

    质心 + 面积对绕极环失效时用它兜底；也用来验证贪心配对的结果。
    """
    ua = uvec(*_sub(A_i['raw'], m).T)
    ub = uvec(*_sub(B_j['raw'], m).T)
    d = np.degrees(np.arccos(np.clip(ua @ ub.T, -1, 1)))
    # 双向都取中位数再平均：两个环的点数可能不同（短环采样不足 16 点）
    return float(0.5 * (np.median(d.min(1)) + np.median(d.min(0))))


def pair_left(A, B, pr, maxd=3.0):
    """第二遍：贪心漏掉的，用形状距离补配（绕极环、面积突变的大陆）。"""
    ai = {i for i, _ in pr}
    bi = {j for _, j in pr}
    rest_a = [i for i in range(len(A)) if i not in ai and A[i]['ar'] >= MIN_AREA]
    rest_b = [j for j in range(len(B)) if j not in bi and B[j]['ar'] >= MIN_AREA]
    out = []
    for i in rest_a:
        best, bd = -1, 1e9
        for j in rest_b:
            if j in bi:
                continue
            d = shape_dist(A[i], B[j])
            if d < bd:
                best, bd = j, d
        if best >= 0 and bd <= maxd:
            bi.add(best)
            out.append((i, best))
    return out


# ── 几何对应（ICP） ───────────────────────────────────────────────────
# 为什么不能用"按顶点序号对应"：两帧的顶点密度沿轮廓分布不一样（同一段海岸
# 一帧 30 个点、另一帧 90 个），按序号配出来的点周向错开几十个顶点，
# 拟合残差 8–12°，而其实这两条岸线是同一块板刚体转过去的。
# 实测（133→128 的最大环）：按序号 8.60°，几何最近点 0.73°。
# 所以对应关系必须**几何地**求：把每个点投到对方折线上，取最近点。
def _ring_u(r):
    return uvec(r[:, 0], r[:, 1])


def _ok_edge(ub, maxchord=0.9):
    """哪些边可以参与最近点匹配。绕极环的"接缝弦"是一条 359° 的长边，
    把它当岸线去匹配会把整圈的点都吸到那条弦上。"""
    d = np.linalg.norm(np.roll(ub, -1, axis=0) - ub, axis=1)
    return d < maxchord


def nearest_on_polyline(u, ub, tree, ok):
    """u 里每个点 → ub 折线上的最近点（单位向量）。最近顶点起手，再细化两条邻边。"""
    _, idx = tree.query(u)
    m = len(ub)
    best = ub[idx].copy()
    bd = np.linalg.norm(u - best, axis=1)
    for k in (-1, 0):
        e = (idx + k) % m
        a = ub[e]
        b = ub[(e + 1) % m]
        ab = b - a
        L2 = np.maximum((ab * ab).sum(1), 1e-30)
        t = np.clip(((u - a) * ab).sum(1) / L2, 0.0, 1.0)
        p = a + ab * t[:, None]
        nrm = np.maximum(np.linalg.norm(p, axis=1), 1e-30)
        p = p / nrm[:, None]
        dd = np.linalg.norm(u - p, axis=1)
        better = ok[e] & (dd < bd)
        best[better] = p[better]
        bd[better] = dd[better]
    return best, bd


def _arc_param(u):
    """闭合折线的归一化弧长参数（0..1）。"""
    d = np.linalg.norm(np.diff(np.vstack([u, u[:1]]), axis=0), axis=1)
    s = np.concatenate([[0.0], np.cumsum(d)])
    if s[-1] <= 0:
        return np.arange(len(u)) / max(1, len(u))
    return s[:-1] / s[-1]


def _arc_at(u, s, q):
    """在闭合折线 u 上按归一化弧长 q 取点（线性插值后归一化到单位球）。"""
    n = len(u)
    q = np.mod(q, 1.0)
    idx = np.clip(np.searchsorted(s, q, side='right') - 1, 0, n - 1)
    nxt = (idx + 1) % n
    seg = np.where(s[nxt] > s[idx], s[nxt] - s[idx], 1.0)
    t = (q - s[idx]) / seg
    p = u[idx] + (u[nxt] - u[idx]) * t[:, None]
    return p / np.linalg.norm(p, axis=1, keepdims=True)


def _arc_target(ua, ub, R, nshift=48):
    """把 A 的每个顶点按**弧长等比分**投到 B 上，返回 B 上对应的点。

    为什么不用"最近点"当对应（v2.191 返工的关键）：最近点投影会让 B 的**顶点
    落在两个投影点之间**，于是 t=1 的多边形把 B 的每个拐角都切掉一角 ——
    实测 B 顶点到目标多边形的最大距离 2.5–12°，那是 9–43 px，换帧那一刻就是
    肉眼可见的抽动。
    弧长等比对应给出的是 B 的**均匀重采样**：同样的点数、沿轮廓均布，多边形
    几乎就是 B 自己（实测最大距离 1.0–1.3°）。
    相位（起点）试 48 个值取最优；两帧的接缝弦位置不同，所以相位必须搜。
    """
    sa, sb = _arc_param(ua), _arc_param(ub)
    ra = ua @ R.T
    best, bsh = 1e9, 0.0
    for sh in np.linspace(0.0, 1.0, nshift, endpoint=False):
        t2 = _arc_at(ub, sb, sa + sh)
        c = float(np.median(np.arccos(np.clip((ra * t2).sum(1), -1.0, 1.0))))
        if c < best:
            best, bsh = c, sh
    return _arc_at(ub, sb, sa + bsh)


def fit_rigid(pa, pb_raw, iters=4):
    """ICP + Wahba：返回 (R, 转角°, 残差RMS°, res)。

    res = tgt − R·A 是**球面弦向量**（tgt 是 A 的每个点在 B 折线上的最近点）。
    前端 P(t) = normalize(R(t)·A + t·res)：t=0 是 A，t=1 精确落在 B 的轮廓上，
    中间是"刚体旋转 + 线性消解两帧之间的形状差异"。
    """
    ua = _ring_u(pa)
    pbu = _ring_u(pb_raw)
    ok = _ok_edge(pbu)
    tree = cKDTree(pbu)
    R = np.eye(3)
    tgt = pbu
    for _ in range(iters):
        tgt, _ = nearest_on_polyline(ua @ R.T, pbu, tree, ok)
        R, _, _ = wahba_robust(ua, tgt)
    tgt, _ = nearest_on_polyline(ua @ R.T, pbu, tree, ok)
    R, ang, rms = wahba_robust(ua, tgt)
    # 最后一步换用弧长等比对应（见 _arc_target）：端点才能真的落在 B 的轮廓上
    ta = _arc_target(ua, pbu, R)
    R2, ang2, rms2 = wahba_robust(ua, ta)
    if rms2 <= rms * 1.05:          # 用弧长对应重新拟合，残差不变差才采用
        return R2, ang2, rms2, ta - ua @ R2.T
    return R, ang, rms, tgt - ua @ R.T


def rms_after(ua, tgt, R):
    """给定旋转 R，这组点与目标点的残差 RMS（度）。用来比较"自己转"和"跟邻居转"。"""
    r = np.degrees(np.arccos(np.clip(((ua @ R.T) * tgt).sum(1), -1, 1)))
    return float(np.sqrt((r ** 2).mean()))


def pair_forced(A, B, pr, min_area=60.0, max_rms=15.0):
    """大环兜底：面积 ≥ min_area 却还没配上的 A 环，强行配给最像的剩余 B 环。

    为什么需要：环级 1:1 配对处理不了**合并/分裂**（一帧是一整块、下一帧裂成
    两块，或反过来）。实测 203→198 有一块 7405°² 的泛大陆配不上 —— 因为对面
    那一帧的对应物已经被别的小环用掉了。大块陆地不能"收缩消失"，那会整块闪
    一下，所以宁可给它一个不太准的旋转（res 会把它拽到最近的那片岸线上）。
    """
    ai = {i for i, _ in pr}
    bi = {j for _, j in pr}
    rest_a = [i for i in range(len(A)) if i not in ai and A[i]['ar'] >= min_area]
    rest_b = [j for j in range(len(B)) if j not in bi and B[j]['ar'] >= MIN_AREA]
    out = []
    for i in sorted(rest_a, key=lambda i: -A[i]['ar']):
        best, bc = -1, 1e9
        for j in rest_b:
            if j in bi:
                continue
            r = A[i]['ar'] / max(B[j]['ar'], 1e-9)
            if r < 0.15 or r > 6.6:
                continue
            c = _match_rms(A[i], B[j], m=64)
            if c < bc:
                best, bc = j, c
        if best >= 0 and bc < max_rms:
            bi.add(best)
            out.append((i, best))
    return out


def bake_land(fa, fb):
    A, B = land_items(fa), land_items(fb)
    pr = pair_shape(A, B)
    ai = {i for i, _ in pr}
    bi = {j for _, j in pr}

    # ── 第一遍：几何 + 自己的刚体拟合 ──────────────────────────────────
    items = []
    for i, j in pr:
        pa0 = A[i]['raw'].copy()
        pb0 = fold(B[j]['raw'], float(pa0[:, 0].mean()))
        _sd = float(os.environ.get('SUBDIV', '1.0'))
        n = int(min(4096, max(32, _sd * max(len(pa0), len(pb0)))))
        pa = _samp(pa0, n)
        # _samp 增采样是"每条边等分 q 份"，出来的点数不正好是 n，所以实际
        # 点数要回读 —— n / resv / 编码三者必须等长，否则前端解码错位。
        n = len(pa)
        R, ang, resmis, res = fit_rigid(pa, pb0)
        ua = _ring_u(pa)
        cen = centroid3(ua)
        rad = float(np.median(np.degrees(np.arccos(np.clip(ua @ cen, -1, 1)))))
        items.append(dict(i=i, j=j, n=n, pa=pa, ua=ua, R=R, ang=ang, res=resmis,
                          resv=res, cen=cen, rad=rad, q=None, wc=A[i]['wc']))

    # ── 第二遍：要不要用自己的旋转 ────────────────────────────────────
    # 小岛（面积 1–2°²、角半径 <2°）的 Wahba 拟合是**退化**的：绕它自己中心
    # 转 144° 与原位几乎重合（实测残差 0.4°），端点看着对、中间却在原地打转。
    # 判据用模型选择而不是拍阈值——把"邻居的旋转"也套上去比残差，只有自己
    # 明显更好（好一倍）才用自己的。大板块自然赢，小岛自然骑上去。
    order = sorted(range(len(items)), key=lambda k: -items[k]['rad'])
    acc = []          # 已定案的 (cen, R)，只按角半径从大到小往里加
    nride = 0
    for k in order:
        it = items[k]
        own_ok = it['ang'] <= MAX_ROT and it['res'] <= MAX_RES
        if not acc:
            it['q'] = it['R']
        else:
            nb = min(acc, key=lambda a: ang3(it['cen'], a[0]))[1]
            # tgt 是 A 每个点在 B 折线上的最近点；it['resv'] 的定义就是
            # tgt − R_own·A，所以这里把它还原回来，不另算一遍 ICP。
            tgt = it['ua'] @ it['R'].T + it['resv']
            rn = rms_after(it['ua'], tgt, nb)
            if own_ok and it['res'] < 0.5 * rn:
                it['q'] = it['R']
            else:
                it['q'] = nb
                nride += 1
        # **残差必须相对最终选中的 q 重算。**
        # 骑邻居的环（实测约六成）如果沿用「自己拟合的 R」算出的残差，
        # 前端算的是 R_neighbor·A + t·res，t=1 时等于 tgt + (R_nb−R_own)·A
        # ——落不到 B 的轮廓上，差值就是那两块旋转之差：f→1 时板块被整体
        # 推开，同时中途和残差项互相拉扯，边长应变高达 984%（v2.191 实测）。
        # 重算之后 P(1) 恒等于 tgt，与选中哪个 q 无关。
        it['resv'] = it['ua'] @ it['R'].T + it['resv'] - it['ua'] @ it['q'].T
        # ── 残差要沿环平滑（v2.191）
        # 残差的绝大部分不是"形状差"，而是**沿环方向的对应抖动**：最近点投影
        # 在一条长环上可以从这个岬角滑到下一个岬角，相邻两个顶点的 res 差出
        # 好几度，而形状其实一模一样。逐顶点的 res 在 t=0.5 被用掉一半，就成
        # 了岸线上支出来的尖刺（实测长基线应变 30%，单环有一对地标
        # 75.01°→80.44°）。沿环做环形滑动平均把这些抖动抹掉，留下的是真正的
        # 形状差 —— 这部分在 f→1 时**应该**存在，抹掉它反而落不到 B 上。
        _np = int(os.environ.get('SMOOTH', '2'))
        _cf = float(os.environ.get('CLIPK', '4.0'))   # 0 = 关掉收口
        for _ in range(_np):
            it['resv'] = _smooth_ring(it['resv'], max(3, it['n'] // 150))
        # 平滑之后还有极少数真离群（跨海湾、落到接缝弦附近），再做一道宽松的
        # 安全收口。阈值同样按环自身尺度给，绝不硬套全局常数。
        m = np.linalg.norm(it['resv'], axis=1)     # 单位球上的弦长
        med_deg = float(np.degrees(np.median(m))) if m.size else 0.0
        cap = (min(MAX_RES, max(1.2, _cf * med_deg)) if _cf > 0 else 1e9) * D2R
        shrink = np.minimum(1.0, cap / np.maximum(m, 1e-12))
        nclip = int((shrink < 0.999).sum())
        it['clip'] = nclip
        # 收口的代价：f→1 时这些顶点落在离 B 岸线 (m − cap) 的地方
        it['cerr'] = float(np.degrees(m - np.minimum(m, cap)).max()) if m.size else 0.0
        it['resv'] = it['resv'] * shrink[:, None]
        acc.append((it['cen'], it['q']))

    # ── 消失的环 / 出现的环
    #
    # 配对是**一条环对一条环**，但板块会合并、也会分裂：一帧一整块、下一帧
    # 裂成几块。这种情形 1:1 配对必然漏掉一块（实测 203→198 有一块 7405°² 的
    # 泛大陆配不上，对面 198 的对应物已经被别的小环用掉了）。怎么处理它，直接
    # 决定画面上是"整块大陆闪一下消失"还是"漂到别人身上"：
    #
    #   · 大块（面积 ≥ MERGE_AREA）：**落到下一帧全部岸线里最近的那条**上。
    #     这就是天然的"多对一"——每个顶点各自找最近的岸线，于是它会落到
    #     裂开后的那几块上，中间由直边连起来（过渡期看不出来）。
    #     只转不落（v2.191 第一版）会让它整体滑走并压住别的陆地；直接收缩
    #     会让整块大陆消失 —— 两种都不对。
    #   · 小块：真的**原地收缩成一个点**。那块地本来就该没了（海侵淹没），
    #     收缩才是它该做的事。
    #   · 下一帧才出现的环：从上一帧的位置**长出来**。
    #
    # 落点：P(t) = normalize(R(t)·A + t·res)
    # 收缩：P(t) = normalize((1−t)·R(t)·A + t·c1)
    # 生长：P(t) = normalize((1−t)·c0 + t·B)
    # 三者两端都精确：t=0 是 A（生长环零面积），t=1 落回 B（收缩环零面积）。
    MERGE_AREA = float(os.environ.get('MERGE_AREA', '60'))
    goodq = [(it['cen'], it['q']) for it in items]
    goodq_b = [(centroid3(_ring_u(B[it['j']]['raw'])), it['q']) for it in items]

    def _nearq(cen, pool):
        if not pool:
            return np.eye(3)
        return pool[int(np.argmin([ang3(cen, g[0]) for g in pool]))][1]

    # B 侧全部已配对环拼成一条折线，供"大块消失"找最近的岸线
    ball, okall, treeall = None, None, None
    if items:
        segs, lasts, base = [], [], 0
        for it2 in items:
            u2 = _ring_u(B[it2['j']]['raw'])
            segs.append(u2)
            lasts.append(base + len(u2) - 1)
            base += len(u2)
        ball = np.vstack(segs)
        okall = _ok_edge(ball)
        okall[lasts] = False      # 环尾的"前向边"属于下一条环，不能当岸线用
        treeall = cKDTree(ball)

    shrink_src, grow_src = [], []
    for i in range(len(A)):
        if i not in ai:
            shrink_src.append(i)
    for j in range(len(B)):
        if j not in bi:
            grow_src.append(j)

    # 大块先算残差（用"全部岸线"的最近点，多对一）
    _np2 = int(os.environ.get('SMOOTH', '2'))
    solo_res = {}
    for i in shrink_src:
        if A[i]['ar'] < MERGE_AREA or ball is None:
            solo_res[i] = None
            continue
        qq = _nearq(A[i]['cen'], goodq)
        ua = _ring_u(A[i]['raw'])
        tgt, _ = nearest_on_polyline(ua @ qq.T, ball, treeall, okall)
        rv = tgt - ua @ qq.T
        for _ in range(_np2):
            rv = _smooth_ring(rv, max(3, len(rv) // 150))
        m2 = np.linalg.norm(rv, axis=1)
        med2 = float(np.degrees(np.median(m2))) if m2.size else 0.0
        cap2 = (min(MAX_RES, max(1.2, 4.0 * med2)) if float(os.environ.get('CLIPK', '4')) > 0 else 1e9) * D2R
        rv = rv * np.minimum(1.0, cap2 / np.maximum(m2, 1e-12))[:, None]
        solo_res[i] = rv

    ns, refa, scl, qs, cha, chr_, wcs = [], [], [], [], [], [], []
    ring_pts = []
    # 残差是弦向量，尺度按这一对里最大的那个选，别让 int16 回绕
    mxr = max([float(np.abs(it['resv']).max()) for it in items if it['resv'].size]
              + [float(np.abs(rv).max()) for rv in solo_res.values() if rv is not None],
              default=0.0)
    rsc = RSC
    while mxr * rsc > 32000:
        rsc /= 3.0
    for it in items:
        pa = it['pa']
        ra = round(float(pa[0, 0]), 2)
        sc = sc_for(pa[:, 0] - ra)
        ns.append(it['n'])
        wcs.append(int(it['wc']))
        refa.append(ra)
        scl.append(sc)
        cha.append(enc(pa, ra, sc))
        chr_.append(np.round(it['resv'] * rsc).astype('<i2').flatten())
        ang = math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(it['q']) - 1) / 2))))
        qs.append(list(q_of(it['q'])) if ang > 1e-6 else None)
        ring_pts.append(pa)

    # 收缩环 / 生长环出数据。目标点存成 3 个浮点（JSON 里约 20 字节）。
    shrink_a = []
    for i in shrink_src:
        r = A[i]['raw'].copy()
        ref = round(float(r[0, 0]), 2)
        sc = sc_for(r[:, 0] - ref)
        q = _nearq(A[i]['cen'], goodq)
        c1 = q @ A[i]['cen']
        c1 /= max(np.linalg.norm(c1), 1e-12)
        angq = math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(q) - 1) / 2))))
        rv = solo_res.get(i)
        r3 = b64(np.round(rv * rsc).astype('<i2').flatten()) if rv is not None else None
        shrink_a.append([ref, b64(enc(r, ref, sc)), sc,
                         list(q_of(q)) if angq > 1e-6 else None,
                         A[i]['wc'], [round(float(v), 5) for v in c1], r3])
        ring_pts.append(r)

    grow_b = []
    for j in grow_src:
        r = B[j]['raw'].copy()
        ref = round(float(r[0, 0]), 2)
        sc = sc_for(r[:, 0] - ref)
        cenb = centroid3(_ring_u(r))
        q = _nearq(cenb, goodq_b)
        c0 = q.T @ cenb
        c0 /= max(np.linalg.norm(c0), 1e-12)
        angq = math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(q) - 1) / 2))))
        grow_b.append([ref, b64(enc(r, ref, sc)), sc,
                       list(q_of(q)) if angq > 1e-6 else None,
                       B[j]['wc'], [round(float(v), 5) for v in c0]])
        ring_pts.append(r)

    # 区 → 环：每个区找离它采样点最近的陆地环（3D 弦距，绕极环也不会错）
    reg_ring = []
    if 'regions' in fa:
        rp = [uvec(*_sub(p, 12).T) if len(p) > 12 else uvec(*p.T) for p in ring_pts]
        for r in fa['regions']:
            pts = []
            for g in r['rings']:
                q = np.asarray(g, dtype=float).reshape(-1, 2)
                if len(q) >= 3:
                    pts.append(_sub(q, 6))
            if not pts:
                reg_ring.append(-1)
                continue
            up = uvec(*np.vstack(pts).T)
            best, bd = -1, 1e9
            for idx, rv in enumerate(rp):
                d = float(np.degrees(np.arccos(np.clip(up @ rv.T, -1, 1))).min())
                if d < bd:
                    best, bd = idx, d
            reg_ring.append(best)

    return dict(
        n=ns, refa=refa, scl=scl, q=qs, rsc=rsc, wc=wcs,
        a=b64(np.concatenate(cha) if cha else np.zeros(0, '<i2')),
        r3=b64(np.concatenate(chr_) if chr_ else np.zeros(0, '<i2')),
        shrink=shrink_a, grow=grow_b, reg=reg_ring,
        nA=len(A), nB=len(B), npair=len(ns), nride=nride,
        nclip=sum(it.get('clip', 0) for it in items),
        nvert=sum(it['n'] for it in items),
        cerr=max((it.get('cerr', 0.0) for it in items), default=0.0),
    )


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    t0 = time.time()
    D = json.load(open(DATA, encoding='utf-8'))
    F = D['frames']
    lim = None
    for i, a in enumerate(sys.argv):
        if a == '--limit' and i + 1 < len(sys.argv):
            lim = int(sys.argv[i + 1])

    pairs = []
    for i in range(len(F) - 1):
        if lim is not None and i >= lim:
            break
        fa, fb = F[i], F[i + 1]
        land = bake_land(fa, fb)
        pairs.append(dict(maA=fa['ma'], maB=fb['ma'], land=land))
        print('%3d→%3d  陆 %3d/%3d 环  %5d 点  骑邻居 %2d  '
              '收缩 %2d 生长 %2d  收口 %4d  %5.1fs'
              % (fa['ma'], fb['ma'], land['npair'], land['nA'], sum(land['n']),
                 land['nride'], len(land['shrink']), len(land['grow']),
                 land['nclip'], time.time() - t0))

    out = dict(v=VERSION, ma=[f['ma'] for f in F[:len(pairs) + 1]], pairs=pairs)
    js = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    if lim is None:
        json.dump(out, open(OUT, 'w', encoding='utf-8'),
                  ensure_ascii=False, separators=(',', ':'))
    kb = len(js.encode('utf-8')) / 1024
    print('\n%d 对，%.0f KB（%.1f MB）  %.1f 分钟' % (
        len(pairs), kb, kb / 1024, (time.time() - t0) / 60))
    if pairs:
        nv = sum(pairs[len(pairs) // 2]['land']['n'])
        print('中间那一对的插值顶点：%d' % nv)
    if lim is not None:
        print('（--limit %d，未写盘）' % lim)


if __name__ == '__main__':
    main()
