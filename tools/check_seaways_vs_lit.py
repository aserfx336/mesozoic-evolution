# -*- coding: utf-8 -*-
"""拿「文献说这里当时是海」去卡地图：陆表海与海道逐点核对。

为什么单独一个脚本：`check_map_vs_evidence.py` 卡的是**点状证据**
（一处化石、一处岩相），一共 53 条可判。文献库里还有一批**面状**的
约束——"桑丹斯海从这里灌进来""跨撒哈拉海道在 93 Ma 是通的"——
它们给的是一个**位置 + 时间**，同样可以逐点判。

判据用哪套数据：用 `seaway_v2`（PaleoDEM 的三值栅格）。
不用矢量岸线，因为岸线是"今天的 0 m 线旋转"，本来就不含陆表海；
拿它判"当时这里是海"必然失败（v2.139 已经证明）。

四档结果（ref 是人挑的中心点，差几度不算错）：
  sea      ref 本身是水（DEM 0/1）
  coast    ref 是陆但岸线判海（岸线比 DEM 细，以岸线为准）
  near     ref 周围 5° 内有水 —— **海道在，但比文献窄/偏**，记偏差
  missing  ref 周围 5° 内全是陆 —— 模型里没有这片海

产物：data/seaway_lit_check.json
用法：python tools/check_seaways_vs_lit.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import check_map_vs_evidence as E      # noqa: E402
import mapcoord as MC                  # noqa: E402

LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
MORPH = os.path.join(ROOT, 'data', 'coast_morph_v2.json')
_SW3 = os.path.join(ROOT, 'data', 'seaway_v3.json')
# v3 = v2 叠加浅海补水面（值 3 = 挖开的水）。有 v3 就用 v3。
SW = _SW3 if os.path.exists(_SW3) else os.path.join(ROOT, 'data', 'seaway_v2.json')
OUT = os.path.join(ROOT, 'data', 'seaway_lit_check.json')

# 这些条目的 ref 就是「当时应当是水」的位置
WATER_IDS = [
    'oc_mowry', 'sw_sundance', 'sw_european_chalk', 'sw_trans_sahara',
    'sw_benue', 'sw_siberian_ob', 'sw_khatanga', 'oc_west_siberian',
    'oc_eromanga', 'oc_biscay', 'gw_equat_atlantic', 'gw_viking',
    'gw_turgai', 'gw_wis', 'gw_mozambique', 'gw_tasman',
]
BUF = 1.0          # 采样半径（度）：ref 是人挑的中心点，差 1° 不算错


def load_sw():
    d = json.load(open(SW, encoding='utf-8'))
    W, H = d['w'], d['h']
    frames = {}
    for k, fr in d['frames'].items():
        buf = bytearray(W * H)
        p = 0
        for i in range(0, len(fr), 2):
            buf[p:p + fr[i + 1]] = bytes([fr[i]]) * fr[i + 1]
            p += fr[i + 1]
        frames[k] = buf
    return d, frames


def frame_key(frames, ma):
    """取最近的一帧。

    不能写 `round(ma/5)*5`：栅格是 **5 Myr 网格 + 66**（66、68、73…228），
    100/85/152 这些切片根本不在里面，取整之后 frames 里没有那个键，
    会悄悄回退到 66 Ma——第一版就是这么把鄂毕海与贝努埃判成"全陆"的。
    """
    ks = [int(k) for k in frames]
    return str(min(ks, key=lambda x: abs(x - ma)))


def near_water(frames, ma, lon, lat, rad=5):
    """ref 周围 rad 度内有没有水，以及最近的水在哪个方向、多远。"""
    key = frame_key(frames, ma)
    fr = frames.get(key)
    if fr is None:
        return (None, None, None)
    best = None
    for dlat in range(-rad, rad + 1):
        for dlon in range(-rad, rad + 1):
            la = lat + dlat
            if not (-89 <= la <= 89):
                continue
            lo = ((lon + dlon + 180) % 360) - 180
            v = fr[int(round(90 - la)) * 360 + int(round(lo + 180)) % 360]
            if v == 2:
                continue
            dd = (dlat ** 2 + dlon ** 2) ** 0.5
            if best is None or dd < best[0]:
                best = (dd, lo, la)
    return best if best is not None else (None, None, None)


def dem_at(frames, ma, lon, lat):
    """在 (lon,lat) 周围 BUF 度内取最"水"的那一格：0 深 1 浅 2 陆。"""
    key = frame_key(frames, ma)
    fr = frames.get(key)
    if fr is None:
        return None
    best = 2
    for dlat in range(-1, 2):
        for dlon in range(-1, 2):
            la = lat + dlat * BUF
            lo = ((lon + dlon * BUF + 180) % 360) - 180
            r = int(round(90 - la))
            c = int(round(lo + 180)) % 360
            v = fr[r * 360 + c]
            if v == 3:          # 3 = 挖开的水（岸线盖住深海的那块）
                v = 0
            if v < best:
                best = v
    return best


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(LIT, encoding='utf-8'))
    M = json.load(open(MORPH, encoding='utf-8'))
    d, frames = load_sw()
    times = [s['ma'] if isinstance(s, dict) else s for s in
             json.load(open(os.path.join(ROOT, 'data', 'world_mobile_v1.json'),
                            encoding='utf-8'))['slices']]

    rows, bad = [], []
    for it in lit['items']:
        if it['id'] not in WATER_IDS or not it.get('ref'):
            continue
        lon, lat = it['ref']
        a, b = it['ma']
        for t in times:
            if not (b - 2 <= t <= a + 2):
                continue
            # **必须先转到地图坐标**。DB 里存的是现代经纬度，
            # 而地图上的岸线被 ΔR（东亚）与真极移搬过；直接拿现代坐标采样
            # 查的是另一张图——v2.148 给 check_orogens 修过同一个错，
            # 这个脚本当时漏了（它是 v2.147 写的，比 mapcoord 早）。
            plon, plat, _pid = MC.to_map(lon, lat, float(t))
            if plon is None:
                continue
            v = dem_at(frames, t, plon, plat)
            if v is None:
                continue
            rs = E.rings_at(M, float(t))
            inside = E.inside(rs, plon, plat) if rs else False
            nw = near_water(frames, t, plon, plat)
            if v != 2:
                cls = 'sea'
            elif not inside:
                cls = 'coast'
            elif nw[0] is not None and nw[0] <= 5:
                cls = 'near'
            else:
                cls = 'missing'
            rec = dict(id=it['id'], zh=it['zh'], ma=t,
                       lon=round(plon, 1), lat=round(plat, 1),
                       dem=v, coast_land=bool(inside), cls=cls,
                       water_deg=(round(nw[0], 1) if nw[0] is not None else None),
                       water_at=([nw[1], nw[2]] if nw[0] is not None else None))
            rows.append(rec)
            if cls == 'missing':
                bad.append(rec)

    print('逐点核对「文献说这里是海」：%d 组' % len(rows))
    seen = set()
    for r in rows:
        if r['id'] in seen:
            continue
        seen.add(r['id'])
        rs = [x for x in rows if x['id'] == r['id']]
        nsea = sum(1 for x in rs if x['cls'] in ('sea', 'coast'))
        nnear = sum(1 for x in rs if x['cls'] == 'near')
        nmiss = sum(1 for x in rs if x['cls'] == 'missing')
        print('  %-14s %2d 片：海 %d / 附近有海 %d / 全陆 %d  %s'
              % (r['zh'][:12], len(rs), nsea, nnear, nmiss,
                 '✗' if nmiss else ('~' if nnear else '·')))

    print('\n失败明细（ref 周围 5° 内全是陆）：')
    for r in bad:
        print('  %-14s %3d Ma  (%.1f, %.1f)' % (r['zh'][:12], r['ma'],
                                                r['lon'], r['lat']))
    if not bad:
        print('  （无）')

    json.dump({'_doc': '文献里的陆表海/海道逐点核对：DEM 三值与岸线双判。',
               'ids': WATER_IDS, 'rows': rows, 'bad': bad},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()
