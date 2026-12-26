# -*- coding: utf-8 -*-
"""块表体检：我们的每一块，离六套官方模型的中位位置有多远。

为什么需要这一层：v2.136 的逐顶点核对只验了**岸线**（PALEOMAP 与我们的简化
几何差 11 km），v2.141/2.142 只验了**东亚六块**的相对位置。整个块表从未
和模型对过——于是出现「伊朗在 66 Ma 被放在 38.5°N，而六套模型都说 25–31°N」
这类问题，没有任何检查会发现。

做法：
  1. 每块拿 `reanchor.PTS` 里的现代参照点（3 个），用六套模型各自的板块
     划分与旋转算出古位置；
  2. 六套里去掉 PALEOMAP（我们的海岸线来自它，不能既当运动员又当裁判），
     取其余五套的**中位**作为基准；
  3. 与我们的 `block_lat` / `block_lon` 比，输出差值表。

口径说明：中位而不是均值——六套里 PALEOMAP 的伊朗是 0.5°N、Matthews 是
31°N，差 30°，均值会被极值拖走；中位对单个离群模型稳健。

输出：`data/block_vs_models_v1.json`，并打印 >8° 的条目。
"""

import json
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import world_model as G          # noqa: E402
import geocoord as C             # noqa: E402
import reanchor as R             # noqa: E402
import compare_models as M       # noqa: E402

import pygplates                 # noqa: E402

OUT = os.path.join(ROOT, 'data', 'block_vs_models_v1.json')
THRESH = 8.0                     # 超过这个就差得不像同一个块了


def vec(lon, lat):
    lo, la = math.radians(lon), math.radians(lat)
    return np.array([math.cos(la) * math.cos(lo),
                     math.cos(la) * math.sin(lo), math.sin(la)])


def lonlat(v):
    v = np.asarray(v, dtype=float)
    v = v / np.linalg.norm(v)
    return (math.degrees(math.atan2(v[1], v[0])),
            math.degrees(math.asin(max(-1.0, min(1.0, v[2])))))


def circ_mean(pts):
    s = sum(vec(lo, la) for lo, la in pts)
    return lonlat(s)


def main():
    models = []
    for nm, d, src, rf in M.MODELS:
        if nm == 'PALEOMAP':
            continue
        m = M.load(nm, d)
        if m:
            models.append((nm, m))
    print('基准模型（不含 PALEOMAP）：%s\n' % '、'.join(n for n, _ in models))

    times = [s.ma for s in G.SLICES]
    LON = C.block_lon()
    recs = []
    for tid, bs in G.BLOCKS.items():
        for b in bs:
            bid = b[0]
            pts = R.PTS.get(bid)
            if not pts:
                continue
            row = {'id': bid, 'terrane': tid, 'd': [], 'ours': []}
            for si, ma in enumerate(times):
                got = []
                for nm, (rot, part) in models:
                    # 一个块用 3 个参照点，取它们在模型里的平均位置
                    acc = []
                    for lon, lat in pts:
                        r = part.partition_point(
                            pygplates.PointOnSphere(lat, lon))
                        if r is None:
                            continue
                        pid = r.get_feature().get_reconstruction_plate_id()
                        q = rot.get_rotation(ma, pid) * \
                            pygplates.PointOnSphere(lat, lon)
                        qla, qlon = q.to_lat_lon()
                        acc.append((((qlon + 180) % 360) - 180, qla))
                    if acc:
                        got.append(circ_mean(acc))
                if not got:
                    row['d'].append(None)
                    row['ours'].append(None)
                    continue
                # 逐纬度/经度取中位（经度按圆周处理）
                lats = sorted(x[1] for x in got)
                med_lat = lats[len(lats) // 2]
                lons = sorted(x[0] for x in got)
                med_lon = lons[len(lons) // 2]
                olo = LON[bid][si]
                ola = G.block_lat(tid, bid, si)
                row['ours'].append([round(olo, 2), round(ola, 2)])
                row['d'].append([round(med_lon, 2), round(med_lat, 2)])
            recs.append(row)

    json.dump({'_doc': '每块的六模型（除 PALEOMAP）中位位置 vs 我们的表。d=[中位经,中位纬]，ours=[经,纬]。',
               'models': [n for n, _ in models], 'times': times,
               'blocks': recs},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    print('%-8s %-6s %8s %8s %8s %8s' % ('块', '地体', '最大纬差', '在哪个时刻', '最大经差', '时刻'))
    bad = []
    for r in recs:
        dl = [(abs(r['ours'][i][1] - r['d'][i][1]), times[i])
              for i in range(len(times))
              if r['d'][i] and r['ours'][i]]
        dn = [(abs(((r['ours'][i][0] - r['d'][i][0] + 180) % 360) - 180), times[i])
              for i in range(len(times))
              if r['d'][i] and r['ours'][i]]
        if not dl:
            continue
        ml, tl = max(dl)
        mn, tn = max(dn)
        flag = '  ←' if ml > THRESH or mn > THRESH * 2 else ''
        print('%-8s %-6s %8.1f %8d %8.1f %8d%s'
              % (r['id'], r['terrane'], ml, tl, mn, tn, flag))
        if ml > THRESH:
            bad.append((ml, r['id'], tl))
    bad.sort(reverse=True)
    print('\n纬度差 >%.0f° 的块（%d 个）：' % (THRESH, len(bad)))
    for ml, bid, tl in bad:
        print('  %-8s 最大 %5.1f°（%d Ma）' % (bid, ml, tl))
    print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()
