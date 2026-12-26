# -*- coding: utf-8 -*-
"""拿文献库去卡地图：每条通道/洋盆，量两块陆地**岸线之间**的最近距离。

为什么不用「质心连线」：那是**洋盆宽度**，不是通道。欧洲与西伯利亚的质心
相距 6 000 km，连线当然跨过大片陆地与海，可图尔盖海峡只是乌拉尔东侧一条
几百公里宽的浅海。按质心连线判，永远判错。

正确的最小定义：**两块陆地海岸线之间的最近距离**。
  1. 取该时刻全部海岸线顶点；
  2. 每个顶点按球面距离归给最近的一个块 → 得到「这块地的岸线」；
  3. 两组的最近距离 = 通道宽度。贴着（≤150 km）就是 closed，张开就是 open。

判据先定死：closed ≤ 150 km，open ≥ 500 km，之间算 filter。
  （Hispanic Corridor 这类窄通道本来就是几百公里，所以 open 的门槛不能设太高。）

输出：`data/ocean_check_v1.json`，打印失败清单。
"""

import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import numpy as np                       # noqa: E402
import world_model as G                  # noqa: E402
import geocoord as C                     # noqa: E402
import check_map_vs_evidence as E        # noqa: E402

_L2 = os.path.join(ROOT, 'data', 'lit_db_v2.json')
LIT = _L2 if os.path.exists(_L2) else os.path.join(ROOT, 'data', 'lit_ocean_v1.json')
MORPH = os.path.join(ROOT, 'data', 'coast_morph_v2.json')
OUT = os.path.join(ROOT, 'data', 'ocean_check_v1.json')
R = 6371.0
OPEN_KM, CLOSED_KM = 500.0, 150.0


def vec(lon, lat):
    lo, la = math.radians(lon), math.radians(lat)
    return np.array([math.cos(la) * math.cos(lo),
                     math.cos(la) * math.sin(lo), math.sin(la)])


def assignment(rs, centers, si):
    """把海岸线顶点按最近块分组。centers: [(tid, vec)]。"""
    groups = {}
    for ring in rs:
        for lon, lat in ring:
            v = vec(lon, lat)
            best, bt = -2.0, None
            for tid, cv in centers:
                d = float(np.dot(v, cv))
                if d > best:
                    best, bt = d, tid
            groups.setdefault(bt, []).append(v)
    return groups


def min_gap(ga, gb):
    """两组单位向量的最小球面距离（km）。用粗网格加速。"""
    if not ga or not gb:
        return None
    A = np.array(ga)
    B = np.array(gb)
    # 分块算，避免 3000×3000 的矩阵
    best = -2.0
    for i in range(0, len(A), 256):
        blk = A[i:i + 256] @ B.T
        m = float(blk.max())
        if m > best:
            best = m
    return math.degrees(math.acos(max(-1.0, min(1.0, best)))) * 111.19


def cen(tid, si):
    bs = [b[1][0] for b in G.BL if b[0] == tid]
    vs = [vec(C.block_lon()[b][si], G.block_lat(tid, b, si))
          for b in bs if C.block_lon()[b][si] is not None]
    if not vs:
        return None
    s = sum(vs)
    m = float(np.linalg.norm(s))
    if m < 1e-9:
        return None
    lo, la = math.degrees(math.atan2(s[1], s[0])), math.degrees(math.asin(s[2] / m))
    return lo, la


def state_at(item, t):
    st = item.get('states')
    if not st:
        return None
    st = sorted(st, key=lambda x: -x[0])
    cur = st[0][1]
    for tt, s in st:
        if t <= tt:
            cur = s
        else:
            break
    return cur


def verdict(km):
    if km >= OPEN_KM:
        return 'open'
    if km <= CLOSED_KM:
        return 'closed'
    return 'filter'


def main():
    lit = json.load(open(LIT, encoding='utf-8'))
    M = json.load(open(MORPH, encoding='utf-8'))
    times = [s.ma for s in G.SLICES]
    LON = C.block_lon()

    recs, fails = [], []
    for si, t in enumerate(times):
        rs = E.rings_at(M, float(t))
        centers = [(tid, vec(LON[b[0]][si], G.block_lat(tid, b[0], si)))
                   for tid, bs in G.BLOCKS.items() for b in bs
                   if LON[b[0]][si] is not None]
        # 同一地体多块时，取该地体所有块里「离另一地体最近」的那块
        grp = assignment(rs, centers, si)
        for it in lit['items']:
            if not it.get('between') or not it.get('states'):
                continue
            a, b = it['between']
            ga = [v for tid, vs in grp.items() if tid == a for v in vs]
            gb = [v for tid, vs in grp.items() if tid == b for v in vs]
            if not ga or not gb:
                continue
            km = min_gap(ga, gb)
            if km is None:
                continue
            exp = state_at(it, t)
            got = verdict(km)
            # 两个量分开记：
            #   km     岸线最近距离 = 通道最窄处（能不能过去）
            #   mid    两侧质心距 = 洋盆宽度（洋有多宽）
            # 混用会得出矛盾结论：大西洋最窄处一直在直布罗陀，质心距才是洋盆
            ca, cb = cen(a, si), cen(b, si)
            mid = None
            if ca and cb:
                mid = round(math.degrees(math.acos(max(-1.0, min(1.0, float(
                    np.dot(vec(*ca), vec(*cb))))))) * 111.19)
            ok = (got == exp) or (exp == 'filter' and got in ('open', 'filter'))
            rec = dict(t=t, exp=exp, got=got, km=round(km), mid=mid, ok=bool(ok))
            rid = it['id']
            row = next((r for r in recs if r['id'] == rid), None)
            if row is None:
                row = {'id': rid, 'zh': it['zh'], 'kind': it['kind'], 'rows': []}
                recs.append(row)
            row['rows'].append(rec)
            if not ok:
                fails.append((rid, it['zh'], t, exp, got, round(km)))

    json.dump({'_doc': '通道体检：两块岸线间最近距离 km，与 lit_ocean_v1 的 states 比对。',
               'open_km': OPEN_KM, 'closed_km': CLOSED_KM,
               'times': times, 'gateways': recs, 'fails': fails},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    tot = sum(len(r['rows']) for r in recs)
    ok = tot - len(fails)
    # **不给通过率。** 岸线最近距离对「岛链、半岛、小岛」极敏感：南极半岛
    # 一个小岛就能把威德尔海的间距从 1 200 km 拉到 3 km。用它判开闭，
    # 数字看着精确，结论是噪声。这里只列两个量供人读，判定标"参考"。
    print('通道 %d 条 · %d 组（参考判定，不作结论）\n' % (len(recs), tot))
    print('%-16s' % '通道' + ''.join('%14d' % t for t in times))
    for r in recs:
        print('%-16s' % r['zh'] + ''.join('%14s' % ('%d/%s' % (x['km'], x['mid'] or 0))
                                          for x in r['rows']))
    print('\n（斜杠左=岸线最近距离，右=质心距；单位 km。）')
    print('%-20s %-5s %-7s %-7s %8s' % ('失败项', 'Ma', '文献', '实测', '间距 km'))
    for f in fails:
        print('%-20s %-5d %-7s %-7s %8d' % (f[1], f[2], f[3], f[4], f[5]))
    print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()
