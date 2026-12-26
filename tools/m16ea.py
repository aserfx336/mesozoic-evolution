# -*- coding: utf-8 -*-
"""东亚拼贴体在 Matthews2016 里的板块号，以及 ΔR。

为什么需要这张映射
------------------
v2.142 起东亚走「刚体表 + ΔR」：PALEOMAP 把华北当欧亚转，228 Ma 给 45°N，
古地磁给 20–30°N，于是把整块拼贴体按 ΔR 搬到刚体表的位置。

v2.159 换了基准模型，但这套机制保留——**M16 也不认华北/华南的古地磁**
（168 Ma 它给华北 47.6°，文献 37.5°）。变的只是：ΔR 从 19° 降到 11°，
板块号从 PALEOMAP 的 602–637 换成 M16 的 601/602/6xxxx。

板块号不能按编号猜：两套模型的编号体系不同，M16 把亚洲切得细得多
（60401、61601 这种五位号是子板）。所以按**地理**映射：拿 PALEOMAP 那 14 个
板的现代多边形顶点，逐点问 M16「这里属于哪个板」，收到的号就是拼贴体。

这样做的性质：**旧集合覆盖的空间，新集合照样覆盖**。不多不少，接缝位置不变。

用法：
    python tools/m16ea.py            # 打印映射结果
    python tools/m16ea.py --json     # 写 data/m16_ea_pids.json
"""

import json
import os
import sys

import pygplates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import compare_models as CM          # noqa: E402

OUT = os.path.join(ROOT, 'data', 'm16_ea_pids.json')

# PALEOMAP 里的东亚拼贴体（build_ea_shift.EA_PIDS 的同一份）
OLD = [602, 603, 604, 605, 609, 610, 611, 614, 628, 631, 637, 615, 616, 619]

# PALEOMAP 的静态多边形（拿它的顶点当地理样本点）
PALE_SHP = os.path.join(ROOT, 'data', 'pmm', 'StaticPolygons',
                        'PALEOMAP_PlatePolygons.gpml')


def paleomap_polygons():
    for name in ('PALEOMAP_PlatePolygons.gpml',
                 'PALEOMAP_PlatePolygons.gpmlz',
                 'PALEOMAP_PlatePolygons.shp'):
        p = os.path.join(ROOT, 'data', 'pmm', 'StaticPolygons', name)
        if os.path.exists(p):
            return list(pygplates.FeatureCollection(p))
    raise SystemExit('找不到 PALEOMAP 的静态多边形')


def m16_pids():
    """把旧集合的每个板的多边形顶点逐点问 M16，收所有命中的号。"""
    mod = CM.load('Matthews16', 'matthews2016')
    if mod is None:
        raise SystemExit('载入 Matthews2016 失败')
    _, part = mod
    feats = paleomap_polygons()
    found = {}
    for f in feats:
        pid = f.get_reconstruction_plate_id()
        if pid not in OLD:
            continue
        try:
            g = f.get_geometry()
            pts = list(g.get_exterior_ring_points())
        except Exception:
            continue
        step = max(1, len(pts) // 200)
        for p in pts[::step]:
            la, lo = p.to_lat_lon()
            r = part.partition_point(pygplates.PointOnSphere(la, lo))
            if r is None:
                continue
            np_ = r.get_feature().get_reconstruction_plate_id()
            found.setdefault(pid, set()).add(np_)
    new = sorted(set().union(*found.values())) if found else []
    return found, new


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    found, new = m16_pids()
    print('PALEOMAP 拼贴体板 → M16 板')
    for pid in OLD:
        if pid in found:
            print('  %4d → %s' % (pid, sorted(found[pid])))
        else:
            print('  %4d → （M16 无对应，跳过）' % pid)
    print('\nM16 拼贴体共 %d 个板：' % len(new))
    print('  ' + ' '.join(str(x) for x in new))
    if '--json' in sys.argv:
        json.dump({'_doc': '东亚拼贴体在 M16 里的板块号：拿 PALEOMAP 那 14 个板的'
                           '现代多边形顶点逐点问 M16，收所有命中的号。'
                           'tools/m16ea.py 生成。',
                   'paleomap': OLD, 'map': {str(k): sorted(v) for k, v in found.items()},
                   'm16': new},
                  open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()


# ── v2.159：东亚判定改成**按地理**，点和岸线两边同一套 ────────────────
# 原来岸线按「板号在列表里」判、点按「分区得到的板号在列表里」判，两个判据
# 在边界上不一致：点落在列表外的子板上就不搬，压着它上面的岸线却搬了
# 11°，于是产地落海、格子落海（吸附加倍）。现在两边都问这个函数。
_BOX = (73.0, 145.0, 5.0, 48.0)      # 东亚拼贴体：经度、纬度范围
_CEN = None


def _centroids():
    """M16 每个板的多边形现代质心（经纬度）。只算一次。"""
    global _CEN
    if _CEN is not None:
        return _CEN
    import math
    import numpy as np
    feats = list(pygplates.FeatureCollection(os.path.join(
        ROOT, 'data', 'pmm', 'matthews2016', 'StaticPolygons',
        'PresentDay_StaticPlatePolygons_Matthews.shp')))
    acc = {}
    for f in feats:
        pid = f.get_reconstruction_plate_id()
        try:
            pts = list(f.get_geometry().get_exterior_ring_points())
        except Exception:
            continue
        for p in pts[::max(1, len(pts) // 30)]:
            la, lo = p.to_lat_lon()
            la, lo = math.radians(la), math.radians(lo)
            a = acc.setdefault(pid, [np.zeros(3), 0])
            a[0] += np.array([math.cos(la) * math.cos(lo),
                              math.cos(la) * math.sin(lo), math.sin(la)])
            a[1] += 1
    _CEN = {}
    for pid, (s, n) in acc.items():
        v = s / np.linalg.norm(s)
        _CEN[pid] = (math.degrees(math.atan2(v[1], v[0])),
                     math.degrees(math.asin(v[2])))
    return _CEN


def in_ea(pid):
    """这个 M16 板属不属于东亚拼贴体（按它的现代质心判）。"""
    c = _centroids().get(pid)
    if not c:
        return False
    lon, lat = c
    # pid < 600 的一律不搬：5xx 是印度/塔里木/伊朗/西藏（各自有表或不该跟东亚走），
    # 4xx 是西伯利亚/哈萨克，3xx 是阿拉伯。这一刀比「在框里」更硬，
    # 因为印度 (78°E, 22°N) 和塔里木 (83°E, 40°N) 的质心也在框里。
    return (pid >= 600 and _BOX[0] <= lon <= _BOX[1]
            and _BOX[2] <= lat <= _BOX[3])
