# -*- coding: utf-8 -*-
"""给地图算出每个时刻「大洋的名字该贴在哪」。

地图上一直只有陆地，没有洋。玩家看到一大片蓝，但不知道自己面对的是
特提斯还是泛大洋——而这恰恰是中生代地理最有信息量的一件事
（特提斯在关、大西洋在开、印度洋在生）。

做法：不给洋画边界（那需要洋壳等时线，我们没有），只给**标签位置**：
  1. 每个洋由两侧的地体定义（中央大西洋 = 北美↔非洲，特提斯 = 印度↔基梅里）；
  2. 取两者质心的球面中点；
  3. 若中点落在陆上（两侧刚好拼在一起），沿连线找最近的海点；
  4. 距离太近（<1 200 km）就不标——那还不是洋，是一条缝。

泛大洋单独处理：取全部陆地质心的**对跖点**，再吸到海上。

输出：`data/ocean_labels_v1.json`
"""

import json
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import world_model as G                  # noqa: E402
import geocoord as C                     # noqa: E402
import check_map_vs_evidence as E        # noqa: E402

OUT = os.path.join(ROOT, 'data', 'ocean_labels_v1.json')
MORPH = os.path.join(ROOT, 'data', 'coast_morph_v2.json')

# 名字, 两侧地体（None = 泛大洋）, 最小间距 km, 起始 Ma, 纬度范围
# 纬度范围是硬约束：特提斯是低纬东西向大洋，印度洋在南半球，北方海在高纬。
# 没有它，两侧质心中点会在拼接期落到陆上或错的海域——228 Ma 的"特提斯"
# 曾被标到 21°S（那是冈瓦纳内部），183 Ma 的"印度洋"标在印度—澳洲之间
# （那时两块还连着）。
OCEANS = [
    ('特提斯洋', ('gond_c', 'laur_e'), 1200, 228, -5, 35),
    ('中央大西洋', ('laur_w', 'gond_c'), 1500, 190, 2, 45),
    ('南大西洋', ('gond_w', 'gond_c'), 1500, 130, -45, 0),
    ('印度洋', ('indi', 'aus'), 2500, 135, -65, -8),
    ('北方海', ('sibe', 'laur_e'), 2500, 170, 62, 86),
    ('泛大洋', None, 0, 228, -60, 60),
]


def vec(lon, lat):
    lo, la = math.radians(lon), math.radians(lat)
    return np.array([math.cos(la) * math.cos(lo),
                     math.cos(la) * math.sin(lo), math.sin(la)])


def lonlat(v):
    v = v / np.linalg.norm(v)
    return (math.degrees(math.atan2(v[1], v[0])),
            math.degrees(math.asin(max(-1.0, min(1.0, v[2])))))


def cen(tid, si):
    bs = [b[1][0] for b in G.BL if b[0] == tid]
    vs = [vec(C.block_lon()[b][si], G.block_lat(tid, b, si))
          for b in bs if C.block_lon()[b][si] is not None]
    return lonlat(sum(vs)) if vs else None


def is_sea(rs, lon, lat):
    return not any(E.inside(rs, lon + d, lat) for d in (0, 360, -360))


def snap_to_sea(rs, a, b, la_min=-90, la_max=90):
    """在两侧地体之间找一块**开阔**的海放标签。

    先沿 a→b 取 9 个点，再以它们为心做 5 圈 × 12 方向的外扩。
    每个候选打分：周围 8 个方向 2° 处有几个是海（0–8）。
    取分数最高的；同分取离中点近的。
    **不用硬门槛**——特提斯在 66 Ma 只剩几百公里宽，硬要求"四周全是海"
    会把整条洋都判掉（实测 228–152 Ma 一个标签都出不来）。
    """
    va, vb = vec(*a), vec(*b)
    ang = math.acos(max(-1.0, min(1.0, float(np.dot(va, vb)))))
    base = []
    for f in (0.5, 0.45, 0.55, 0.4, 0.6, 0.35, 0.65, 0.3, 0.7):
        v = (math.sin((1 - f) * ang) * va + math.sin(f * ang) * vb) / \
            max(1e-9, math.sin(ang))
        base.append(lonlat(v))

    cands = list(base)
    for r in (3, 6, 9, 12, 16):
        for k in range(12):
            th = math.radians(k * 30)
            for c in base:
                cands.append((c[0] + r * math.cos(th),
                              c[1] + r * math.sin(th)))

    best, best_score = None, -1
    for lo, la in cands:
        lo = ((lo + 180) % 360) - 180
        if not (la_min <= la <= la_max):
            continue
        if not is_sea(rs, lo, la):
            continue
        score = sum(1 for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2),
                                     (1.4, 1.4), (-1.4, 1.4),
                                     (1.4, -1.4), (-1.4, -1.4))
                    if is_sea(rs, lo + dx, la + dy))
        if score > best_score:
            best, best_score = (lo, la), score
    return best


def meridian_sea(rs, lons, lat0, lat1, step=1.0):
    """沿某条经线找最长的一段连续海，返回 (lon, 中点纬度, 长度 km)。

    特提斯是**东西向长条**，用"两侧地体质心中点"标不准：非洲质心在 2.7°E、
    欧洲在 19.6°E，中点落在 13°E、13°N——那是撒哈拉，228 Ma 的特提斯在
    45°E 以东。改成沿经线扫：特提斯就是"劳亚南缘与冈瓦纳北缘之间的那片海"，
    在固定经度上量它多宽、中心在哪，比质心中点可靠得多。
    """
    best = None
    for lon in lons:
        run, cur, start = 0, 0, None
        for k in range(int((lat1 - lat0) / step) + 1):
            la = lat0 + k * step
            if is_sea(rs, lon, la):
                if start is None:
                    start = la
                cur += step
                if cur > run:
                    run = cur
                    best = (lon, start + cur / 2, cur * 111.19)
            else:
                cur, start = 0, None
    return best


def main():
    M = json.load(open(MORPH, encoding='utf-8'))
    times = [s.ma for s in G.SLICES]
    out = {}
    for si, t in enumerate(times):
        rs = E.rings_at(M, float(t))
        rows = []
        # 泛大洋：陆地质心的对跖点
        c = cen('laur_w', si)
        allc = [cen(tid, si) for tid in ('laur_w', 'laur_e', 'sibe', 'nchi',
                                        'schi', 'gond_w', 'gond_c', 'indi',
                                        'aus', 'anta', 'cimm')]
        allc = [x for x in allc if x]
        m = lonlat(sum(vec(*x) for x in allc))
        anti = (m[0] + 180 if m[0] < 0 else m[0] - 180, -m[1])
        if is_sea(rs, *anti):
            rows.append({'zh': '泛大洋', 'lon': round(anti[0], 1),
                         'lat': round(anti[1], 1)})
        # 特提斯走经线扫描，不用质心中点（理由见 meridian_sea 的说明）
        mt = meridian_sea(rs, (30, 40, 50, 60, 70), -10, 40)
        if mt and mt[2] > 500:
            rows.append({'zh': '特提斯洋', 'lon': round(mt[0], 1),
                         'lat': round(mt[1], 1)})

        for name, pair, mind, ma_min, la_min, la_max in OCEANS:
            if pair is None or name == '特提斯洋':
                continue
            if t > ma_min:
                continue
            a, b = cen(pair[0], si), cen(pair[1], si)
            if not a or not b:
                continue
            va, vb = vec(*a), vec(*b)
            ang = math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(va, vb))))))
            dist = ang * 111.19
            if dist < mind:
                continue
            mid = lonlat(va + vb)
            if not (la_min <= mid[1] <= la_max) or not is_sea(rs, *mid):
                mid = snap_to_sea(rs, a, b, la_min, la_max)
            if mid is None or not (la_min <= mid[1] <= la_max):
                continue
            rows.append({'zh': name, 'lon': round(mid[0], 1),
                         'lat': round(mid[1], 1)})
        out[str(t)] = rows

    json.dump({'_doc': '每个时刻的洋名标签位置。两侧地体质心中点，落陆则沿连线吸到海上。',
               'times': times, 'labels': out},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for t in times:
        print('%3d Ma  %s' % (t, '、'.join('%s(%+.0f,%+.0f)'
              % (r['zh'], r['lon'], r['lat']) for r in out[str(t)])))
    print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()
