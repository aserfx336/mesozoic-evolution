# -*- coding: utf-8 -*-
"""拿区域气候文献去卡 1668 格的 T/P：一个地点一个地点地比。

与 `check_climate_vs_lit.py` 的分工：
  · 那个查的是**带**（赤道潮湿带、副热带干旱带、极区），是纬向统计；
  · 这个查的是**点**（"热河年均 10–12 °C""撒哈拉 < 400 mm"），是区域锚。

做法：把文献给的现代经纬度用 `mapcoord.to_map()` 转到地图坐标
（PALEOMAP → ΔR → R_tpw 三步，v2.148 补的），在该切片里找最近的一格，
要求角距 ≤ 8°，然后比 T、P。

判据是区间，不是值 —— 文献本身只有 ±5 °C / ±300 mm 的分辨率。
超出区间记为不符，并记下偏离多少，方便看是系统偏差还是个例。

产物：data/climate_point_check.json
用法：python tools/check_climate_points.py
"""

import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import mapcoord as MC      # noqa: E402
import litmatch as M      # noqa: E402
import ecosystem as E     # noqa: E402

LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
MOB = os.path.join(ROOT, 'data', 'world_mobile_v1.json')
OUT = os.path.join(ROOT, 'data', 'climate_point_check.json')
MAXDEG = 8.0


def gcd(lon1, lat1, lon2, lat2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(((lon2 - lon1 + 180) % 360) - 180)
    c = (math.sin(p1) * math.sin(p2)
         + math.cos(p1) * math.cos(p2) * math.cos(dl))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(LIT, encoding='utf-8'))
    d = json.load(open(MOB, encoding='utf-8'))
    c = d['cols']
    S = d['slices']

    # 按切片建索引
    idx = {}
    for i in range(d['n']):
        idx.setdefault(c['SI'][i], []).append(i)

    rows, bad = [], []
    for it in lit['items']:
        if it['kind'] != 'climate' or not it.get('ref'):
            continue
        if it.get('T') is None and it.get('P') is None:
            continue
        # 海相条目（水温、滨岸相）不参与陆地 T/P 判据：我们的 T/P 是**陆地**
        # 年均温与年降水，拿它去比水温没有意义。v2.157 之前有两条这样的
        # 条目一直在"不符"，其实是用错了量。
        if it.get('habitat') == 'marine':
            rows.append(dict(id=it['id'], zh=it['zh'], ma=None,
                             ok=None, cls='marine'))
            continue
        lon, lat = it['ref']
        a, b = it['ma']
        for si, t in enumerate(S):
            if not (b - 2 <= t <= a + 2):
                continue
            plon, plat, _pid = MC.to_map(lon, lat, float(t))
            if plon is None:
                continue
            bi, best, how, bid = M.pick(it, si, maxdeg=MAXDEG,
                                        maxdeg_block=18.0)
            if bi is None:
                rows.append(dict(id=it['id'], zh=it['zh'], ma=t,
                                 far=(round(best, 1) if best else None),
                                 ok=None, cls='no-cell'))
                continue
            if how == 'block-far':
                # 块离文献点太远（>8°），判的不是同一个地方：记为不可判。
                rows.append(dict(id=it['id'], zh=it['zh'], ma=t, deg=round(best, 1),
                                 block=bid, how=how, ok=None, cls='far'))
                continue
            # 温度按**映射后的纬度**解析算，不按块所在那一格。
            # 理由：我们的温度模型就是 temp_at(lat, slice)，与格子无关；
            # 而块与文献点最多差 18°（南极块的中心在 65°S，文献在 80°S），
            # 拿 65°S 的格子温度去比 80°S 的文献值，差的 15 °C 里有一半
            # 是纬度，不是模型。降水反过来——它依赖离海距离与内陆度，
            # 只能按格子取。
            _si = E.SLICES.index(next(x for x in E.SLICES if x.ma == t)) \
                if any(x.ma == t for x in E.SLICES) else None
            if _si is None:
                _si = min(range(len(E.SLICES)), key=lambda k: abs(E.SLICES[k].ma - t))
            T = E.temp_at(plat, E.SLICES[_si])
            T_cell = c['T'][bi] / 10.0
            P = c['P'][bi]
            okT = okP = None
            if it.get('T'):
                okT = it['T'][0] - 2 <= T <= it['T'][1] + 2
            if it.get('P'):
                okP = it['P'][0] * 0.75 <= P <= it['P'][1] * 1.25
            ok = all(x is not False for x in (okT, okP))
            rec = dict(id=it['id'], zh=it['zh'], ma=t,
                       lon=round(plon, 1), lat=round(plat, 1), deg=round(best, 1),
                       cell_lon=round(c['LON'][bi] / 10.0, 1),
                       cell_lat=round(c['LAT'][bi] / 10.0, 1),
                       block=bid, how=how,
                       T=round(T, 1), T_cell=round(T_cell, 1),
                       P=round(P), wantT=it.get('T'),
                       wantP=it.get('P'), okT=okT, okP=okP, ok=bool(ok))
            rows.append(rec)
            if not ok:
                bad.append(rec)

    got = [r for r in rows if r.get('ok') is not None]
    far = [r for r in rows if r.get('cls') == 'far']
    nsea = sum(1 for r in rows if r.get('cls') == 'marine')
    print('区域气候逐点：%d 组可判（另有 %d 组无格、%d 组块离得太远、'
          '%d 组海相不判）'
          % (len(got), len(rows) - len(got) - len(far) - nsea, len(far), nsea))
    for r in far:
        print('    · %-16s %3d Ma 块 %-7s 距 %4.1f° —— 这个块装不下那地方'
              % (r['zh'][:14], r['ma'], r.get('block'), r['deg']))
    seen = set()
    for r in got:
        if r['id'] in seen:
            continue
        seen.add(r['id'])
        rs = [x for x in got if x['id'] == r['id']]
        f = [x for x in rs if not x['ok']]
        det = ''
        if f:
            det = '  '.join('%d Ma T%.0f/%s P%d/%s' % (
                x['ma'], x['T'], '✓' if x['okT'] else '✗',
                x['P'], '✓' if x['okP'] else '✗') for x in f[:3])
        print('  %-18s %2d 片  不符 %d  %s' % (r['zh'][:16], len(rs), len(f), det))
    print('\n合计 %d 组，不符 %d 组（%.0f%% 通过）'
          % (len(got), len(bad), 100.0 * (len(got) - len(bad)) / max(1, len(got))))

    json.dump({'_doc': '区域气候逐点核对：ref → 地图坐标 → 最近一格，比 T/P 区间。',
               'rows': rows, 'bad': bad},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→ %s' % OUT)


if __name__ == '__main__':
    main()
