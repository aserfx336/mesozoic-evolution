# -*- coding: utf-8 -*-
"""给每个块补经度：地图层的第一块砖。

问题：模型的块只有「离岸距离 d0」与「纬度」，**没有经度**。
      能画一条剖面，画不了一张地图。

经度从哪儿来，有两种都不完美的取法：

  A. 直接用 GPlates 给的块级经度（data/paleo_blocks_v113.json）。
     对「今天还在它中生代那个板块上」的块（北美、非洲、南美、欧洲）是对的。
     对增生地体（华北、华南、塔里木、西缅、印太…）是错的——GPlates 的板块
     划分是现代的，它会把华北放在欧亚的位置上。这和纬度的三类失效是同一个病因。

  B. 用「地体整体经度 + 块在离岸轴上的偏移」。
     地体整体经度取该地体所有块 GPlates 值的中位——即使偏，也是整块地
     一起偏，地图上不会撕裂。块间的相对位置由 d0 换算：1° 经度 =
     111.32·cos(φ) km。

这里选 B，理由不是它更准，是它**错得一致**：一块地内部不会自相矛盾，
而 A 会让同地体的两块在图上交叉。

一条纪律：经度只用来画图与算「谁挨着谁」，**不参与气候计算**。
气候仍走「块 × 纬度带 × 内陆度」那套，因为 d0 是读出来的距离，
比经纬度的欧氏距离更接近「水汽要走多远」。

用法：
  python tools/geocoord.py            # 打印每块的 lon/lat 与自检
  python tools/geocoord.py --emit     # 生成 world_model.BLOCK_LON 表
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import world_model as G          # noqa: E402

# v2.119 起与底图统一；v2.159 底图换 Matthews2016，这张表跟着换。
# 由 tools/probe_model_switch.py 生成（本地 .rot 重建，不走 GWS）。
import world_model as _W  # noqa: E402
PALEO = os.path.join(ROOT, 'data',
                     'paleo_blocks_matthews2016.json'
                     if getattr(_W, 'BASE_MODEL', 'paleomap') != 'paleomap'
                     else 'paleo_blocks_paleomap.json')
# 旧表只留给「与 PALEOMAP 对照」的脚本。
PALEO_OLD = os.path.join(ROOT, 'data', 'paleo_blocks_paleomap.json')

# ── 谁能用 GPlates 的经度，谁不能 ─────────────────────────────────────
# 经度比纬度更不禁得起「增生地体」这一刀：GPlates 把华北当欧亚，228 Ma
# 给 135°E，而同一片里西伯利亚给 26°E——两块地差了 109°，把一个大陆
# 撕成两半。所以东亚这一组统一挂在**西伯利亚**上：
#
#   古经度 = 西伯利亚该片的 GPlates 经度 + （现代经度 − 西伯利亚现代经度）
#
# 组内的相对位置用现代值（亚洲块体自中生代以来相对位置变化不大），
# 组的整体位置用 GPlates。不是精确复原，是「错得一致」——同一组里
# 不会自相矛盾，地图上不会撕裂。经度只用于画图与相邻关系，**不参与气候**。
GROUP = {
    'laur_w': 'gp', 'laur_e': 'gp', 'gond_w': 'gp', 'gond_c': 'gp',
    'indi': 'gp', 'aus': 'gp', 'anta': 'gp', 'sibe': 'gp', 'cimm': 'gp',
    'nchi': 'sibe', 'schi': 'sibe', 'jp': 'sibe', 'indo': 'sibe',
    'tarim': 'sibe', 'jung': 'sibe', 'sibu': 'sibe', 'amur': 'sibe',
}
MODERN_LON = {'nchi': 115.0, 'schi': 110.0, 'jp': 138.0, 'indo': 105.0,
              'tarim': 83.0, 'jung': 86.0, 'sibu': 97.0, 'amur': 110.0}
CARRIER = 'sibe'
CARRIER_LON = 75.0

# d0 增大时，经度往哪边走。默认往东（迎风岸在西：泛大洋、特提斯西段）。
# 非洲是反的：它的迎风岸在**东**（印度洋那一侧），d0 增大意味着往西走。
# 这一条不定，南大西洋的两侧会互相推开——Sergipe 与几内亚湾在阿普特期
# 本该只隔 500–800 km，按默认方向算出来是 3 100 km。
LON_DIR = {'gond_c': -1.0, 'aus': -1.0, 'anta': +1.0, 'indi': +1.0}

# 换算：1° 经度在纬度 φ 上的长度
def km_per_deg(lat):
    return 111.32 * max(0.15, math.cos(math.radians(min(abs(lat), 80.0))))


def terrane_lon():
    """每个地体 11 片的参考经度。`GROUP` 说谁用 GPlates、谁挂在西伯利亚上。"""
    """每个地体 11 片的参考经度：该地体所有块 GPlates 经度的中位。

    中位而不是平均：个别采样点跨了板块边界会给离谱值（`afgh` 的代表点
    极差 71°），中位不被它带跑。
    """
    P = json.load(open(PALEO, encoding='utf-8'))['blocks']
    ns = len(G.SLICES)
    out = {}
    for tid, bs in G.BLOCKS.items():
        for si in range(ns):
            vals = []
            for b in bs:
                p = P.get(b[0])
                if p and p['lon'][si] is not None:
                    vals.append(p['lon'][si])
            if vals:
                vals.sort()
                out.setdefault(tid, [None] * ns)[si] = round(vals[len(vals) // 2], 2)
    carrier = out.get(CARRIER)
    for tid, g in GROUP.items():
        if g != 'sibe' or tid == CARRIER:
            continue
        if carrier is None:
            out[tid] = [MODERN_LON.get(tid, 100.0)] * ns
            continue
        off = MODERN_LON.get(tid, CARRIER_LON) - CARRIER_LON
        out[tid] = [round(c + off, 2) if c is not None else None for c in carrier]
    for tid in out:
        if out[tid] and all(x is None for x in out[tid]):
            out[tid] = [MODERN_LON.get(tid, 100.0)] * ns
    return out


MODERN_FALLBACK = {'jung': 86.0, 'hida': 137.0, 'tet': 136.0,
                   'khor': 102.0, 'anna': 105.0}

# 载体：这一组块在中生代跟着哪块地一起走，以及那块地的现代经度。
#   'csib'   中亚西伯利亚（东亚一组的载体）
#   'congo'  刚果（基梅里的载体——二叠—三叠纪它从冈瓦纳北缘裂出去）
CARRIER_OF = {}
for _t in ('nchi', 'schi', 'jp', 'indo', 'tarim', 'jung', 'sibu', 'amur'):
    CARRIER_OF[_t] = 'csib'
CARRIER_OF['cimm'] = 'congo'
CARRIER_MODERN = {'csib': 100.0, 'congo': 22.0}

# 经度在 183 Ma 以前没有洋底磁条带做约束，MATTHEWS2016 的欧亚旋转是外推的：
# 它让西伯利亚相对非洲在 240→190 Ma 之间摆了 68° 经度（2 600 km 东西向），
# 而两块都在 Pangaea 里、中间只隔特提斯。别的板块同期只摆 4–9°。
# 所以载体的经度在 183 以前**冻结在 183 的值**——纬度不冻（那是古地磁约束的，
# 228→183 北美从 3°N 到 24°N 是真事）。这是本文件唯一一处人工改动。
# v2.159：**关掉**。这条冻结的理由是「183 Ma 以前 PALEOMAP 的欧亚经度是外推的
# （240→190 摆了 68°），而古地磁对它没有约束」。换到 Matthews2016 之后这个
# 理由不成立了——M16 的经度来自它自己的绝对框架，没有那个 68° 的摆动；
# 而且冻结之后块不再跟岸线走（岸线是逐帧严格旋转的），实测 1668 个格里
# 964 个落海（58%，原来是 19%）。所以置 None。
FREEZE_UNTIL = 3 if getattr(_W, 'BASE_MODEL', 'paleomap') == 'paleomap' else None


def smooth(v, w=(1.0, 2.0, 1.0)):
    """3 点加权滑动平均，端点用 2 点。与 reanchor.smooth 同一支滤波器。

    平滑不破坏刚体性：同一板块的两块经度序列只差一个常数，线性滤波
    严格保留这个常数，板块内部的相对距离一位小数都不变。
    """
    n = len(v)
    out = []
    for i in range(n):
        if i in (0, n - 1):
            # 端点不平滑。3 点滤波在端点只能退化成 2 点，会把 228 的值
            # 拉向 215（实测北美内部相对距离因此虚增 5.8%）。端点本身
            # 没有 stage 边界的问题——边界都在中间。
            out.append(v[i])
            continue
        acc = wt = 0.0
        for k, wk in ((-1, w[0]), (0, w[1]), (1, w[2])):
            j = i + k
            if 0 <= j < n and v[j] is not None:
                acc += wk * v[j]
                wt += wk
        out.append(round(acc / wt, 2) if wt else None)
    return out


def _paleo():
    return json.load(open(PALEO, encoding='utf-8'))['blocks']


def modern_lon():
    """每块的**现代**经度：它的 2–3 个采样点的中位。只用于相对位置与图幅。"""
    import reanchor as R
    out = {}
    for t, b in G.BL:
        pts = R.PTS.get(b[0]) or []
        if pts:
            xs = sorted(p[0] for p in pts)
            out[b[0]] = xs[len(xs) // 2]
        else:
            out[b[0]] = MODERN_FALLBACK.get(b[0])
    return out


def _median_series(P, blocks, ns):
    """一组块逐片的经度中位；某片全缺就返回 None。"""
    out = []
    for si in range(ns):
        v = sorted(P[b]['lon'][si] for b in blocks
                   if b in P and P[b]['lon'][si] is not None)
        out.append(round(v[len(v) // 2], 2) if v else None)
    return out


def lon_between(a, b, t):
    """两个经度之间的插值：走短弧。

    跨 180° 的块（太平洋那几条）直接线性插会绕地球一圈——`at_phase`
    只对纬度安全，经度必须自己处理这一条。
    """
    if a is None or b is None:
        return a if a is not None else b
    d = b - a
    while d > 180.0:
        d -= 360.0
    while d < -180.0:
        d += 360.0
    return ((a + d * t + 180.0) % 360.0) - 180.0


def block_lon():
    """每块 11 片的经度。

    v2.116 的做法是 `地体中位 + (现代经度 − 地体平均现代经度)`，它丢掉了
    刚体性：阿巴拉契亚与西北非在 228→168 Ma（大西洋还没开）之间"靠近"了
    476 km。那不是地质，是算法。

    v2.117 起：
      · 采信 GPlates 的地体 → **逐块用它自己的古经度**（经纬同源，刚体）
      · 增生地体 → 载体那一块的古经度 + 现代经度偏移（组内刚体平移）
      · 200 Ma 以前载体的经度冻结在 183 Ma 的值（见 FREEZE_UNTIL）
    """
    P = _paleo()
    ML = modern_lon()
    ns = len(G.SLICES)
    out = {}

    def frozen(v):
        v = smooth(v)
        if FREEZE_UNTIL is not None:
            for i in range(min(FREEZE_UNTIL, ns)):
                v[i] = v[FREEZE_UNTIL]
        return v

    carriers = {}
    for bid, m in CARRIER_MODERN.items():
        carriers[bid] = frozen(P[bid]['lon'])

    for tid, bs in G.BLOCKS.items():
        ids = [b[0] for b in bs]
        for bid in ids:
            # v2.142：东亚六块走刚体表。经度与纬度必须同源——
            # 之前纬度换成刚体、经度还留着 PALEOMAP 的逐块值，
            # 等于又拼出一个混血点，只是换了个拼法。
            _t = getattr(G, 'TPWTAB', {}).get(bid)
            if _t is not None:
                out[bid] = list(_t['lon'])
                continue
            _f = getattr(G, 'FIXTAB', {}).get(bid)
            if _f is not None:
                out[bid] = list(_f['lon'])
                continue
            _r = getattr(G, 'RIGID', {}).get(bid)
            if _r is not None:
                out[bid] = list(_r['lon'])
                continue
            raw = P.get(bid, {}).get('lon', [None] * ns)
            n_ok = len([x for x in raw if x is not None])
            if n_ok >= ns - 2:
                # v2.121：**逐块判**，不再按地体整组判。
                # 以前只要是东亚一组就一律走载体，理由是「GPlates 把它当欧亚」。
                # 但那件事影响的是**纬度**（换成古地磁锚点解决），经度上
                # 它反而更对：欧亚的旋转本来就是刚体旋转，逐块算等于让
                # 每块按自己在该旋转里的位置走，比「载体 + 现代偏移」准。
                out[bid] = frozen(raw)
                continue
            car = CARRIER_OF.get(tid, 'csib')
            base = carriers[car]
            cm = CARRIER_MODERN[car]
            off = (ML.get(bid) if ML.get(bid) is not None else cm) - cm
            out[bid] = [None if c is None else round(c + off, 2) for c in base]
    return out


def extent(bid, tid, si):
    """块在图上占的框：(半宽 km, 半长 km)。"""
    lo, hi = G.SPAN[(tid, bid)]
    a = 0.5 * (hi - lo)
    t = dict((x[0], x) for x in G.TERRANES)[tid]
    b = 0.5 * t[3] * G.BLI[(tid, bid)][6] * 111.32
    return a, b


def report(verbose=True):
    """自检：同片内**跨地体**的两块，包围盒相交的对数。

    Pangaea 时期这个数本来就该高——228 Ma 阿巴拉契亚与亚马逊是拼着的。
    所以这个数不是「错误计数」，是「拼合度」的温度计；真正的外部检验
    在 drift() 里。
    """
    LON = block_lon()
    lat = {x[0]: [G.block_lat(t, x[0], si) for si in range(len(G.SLICES))]
           for t, x in G.BL}
    tid = {x[0]: t for t, x in G.BL}
    bad = []
    ids = [x[0] for _, x in G.BL]
    for si in range(len(G.SLICES)):
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = ids[i], ids[j]
                if tid[a] == tid[b]:
                    continue
                p1, p2 = lat[a][si], lat[b][si]
                dx = abs(LON[a][si] - LON[b][si]) * km_per_deg(0.5 * (p1 + p2))
                dy = abs(p1 - p2) * 111.32
                a1, b1 = extent(a, tid[a], si)
                a2, b2 = extent(b, tid[b], si)
                if (a1 + a2) - dx > 0 and (b1 + b2) - dy > 0:
                    bad.append((G.SLICES[si].ma, a, b, round(dx), round(dy),
                                round(a1 + a2), round(b1 + b2)))
    if verbose:
        from collections import Counter
        c = Counter(x[0] for x in bad)
        print('包围盒相交（拼合度的温度计，不是错误计数）：')
        print('  ' + '  '.join('%d:%d' % (s.ma, c.get(s.ma, 0)) for s in G.SLICES))
    return bad


# ══ 大陆漂移检验：已搬到 tools/driftcheck.py ═══════════════════════════
# 原来这里有三个用「块」当共轭对的距离门槛，判据是拍的，且和块的大小
# 混在一起。v2.117 换成 tools/driftcheck.py：
#   A. 源头——GPlates 按点重建真共轭点（Newark/Argana、Sergipe/Gabon、
#      Deccan/Madagascar），判拼合期恒定与打开增量；
#   B. 地图层——同样的构造用块算，判我们的算法有没有保住刚体性。
# 那八条才是经度的外部判据。这里只留一句提示，避免两套门槛打架。


def drift_note():
    print('大陆漂移检验见 tools/driftcheck.py（7 条：源头 3 + 地图层 4）')


def emit():
    LON = block_lon()
    print('# ── 由 tools/geocoord.py --emit 生成 ────────────────────────')
    print('BLOCK_LON = {')
    for t, b in G.BL:
        v = LON[b[0]]
        print("    '%s': [%s]," % (b[0], ', '.join('%.1f' % x for x in v)))
    print('}')


if __name__ == '__main__':
    if '--emit' in sys.argv:
        emit()
    else:
        report()
        drift_note()
