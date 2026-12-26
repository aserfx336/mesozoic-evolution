# -*- coding: utf-8 -*-
"""拿证据库去卡地图：每条记录要求的地（陆/海），我们画的对不对。

规矩：**先声明再检验**。每条证据带一个 expect 字段（land / sea / coast /
skip），在跑之前就写死；不允许看完结果再改判据。

  · land  → 必须落陆（煤、红层、风成砂、陆生生物群、大陆溢流玄武岩）
  · sea   → 必须落海（海相黑色页岩、礁、白垩、海台、海底撞击坑）
  · coast → 岸线附近，陆海皆可，不计分（三角洲、萨布哈、浅海台地）
  · skip  → 不查（纯纬度锚点）

只查「位置对不对」，不查气候——那是 tools/proxies.py 的事。

用法：
    python tools/check_map_vs_evidence.py            # 用 v2
    python tools/check_map_vs_evidence.py --v1       # 用 v1 对照
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

MORPH = os.path.join(ROOT, 'data', 'coast_morph_v1.json')
EV2 = os.path.join(ROOT, 'data', 'evidence_v2.json')
EV1 = os.path.join(ROOT, 'data', 'evidence_v1.json')

# v1 没有 expect 字段，按类型推：这几类是陆生/陆上沉积
V1_LAND = {'lithofacies', 'biogeo', 'basin', 'event'}
V1_SEA = {'seaway'}
V1_SKIP = {'paleolat', 'paleolat_fix', 'isotope', 'kinematic'}


def rings_at(M, t):
    """该时刻的陆地环（与页面同一套 5 Myr 插值）。"""
    T = M['times']
    if t >= T[0]:
        i0 = i1 = 0
        f = 0.0
    elif t <= T[-1]:
        i0 = i1 = len(T) - 1
        f = 0.0
    else:
        i0 = 0
        while i0 < len(T) - 1 and T[i0 + 1] > t:
            i0 += 1
        i1 = i0 + 1
        f = (T[i0] - t) / (T[i0] - T[i1])
    out = []
    for r in M['rings']:
        a, b = i0 - r['s'], i1 - r['s']
        pa = r['p'][a] if 0 <= a < len(r['p']) else None
        pb = r['p'][b] if 0 <= b < len(r['p']) else None
        q = pa or pb
        if not q:
            continue
        q2 = pb or pa
        out.append([((q[k] + (q2[k] - q[k]) * f) / 10.0,
                     (q[k + 1] + (q2[k + 1] - q[k + 1]) * f) / 10.0)
                    for k in range(0, len(q), 2)])
    for cp in M.get('caps', {}).get(str(T[i0]), []):
        out.append([(cp[k] / 10.0, cp[k + 1] / 10.0)
                    for k in range(0, len(cp), 2)])
    return out


def inside(rs, lon, lat):
    """点是否在陆地环内。

    **必须补上闭合边**：环存的是 n 个顶点、不重复首点。只遍历 n−1 条边会漏掉
    「末点→首点」那一条，射线与它相交时奇偶判反。实测后果：小环（9 点的岛）
    会把从它一直向西到 -180 的整条带都判成陆地，全球陆地占比被算成 50%
    （真实约 27%），大西洋中部、北太平洋都成了「陆」。
    地图渲染用 Path2D.closePath，一直是关的，所以画面对、判据错。
    """
    for r in rs:
        k = False
        n = len(r)
        for i in range(n):
            x1, y1 = r[i]
            x2, y2 = r[(i + 1) % n]
            if ((y1 > lat) != (y2 > lat)) and \
                    (lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1):
                k = not k
        if k:
            return True
    return False


def norm(lon):
    return ((lon + 180) % 360) - 180


def pull(it):
    """把 v1 / v2 两种字段名统一成 (ma, palon, palat, expect)。"""
    ma = it.get('ma')
    if ma is None:
        if it.get('age'):
            ma = sum(it['age']) / 2.0
        elif it.get('series'):
            ma = max(float(k) for k in it['series'])
    lon = it.get('palon', it.get('paleolon'))
    lat = it.get('palat', it.get('paleolat'))
    exp = it.get('expect')
    if exp is None:
        k = it.get('kind')
        exp = 'land' if k in V1_LAND else 'sea' if k in V1_SEA else 'skip'
    return ma, lon, lat, exp


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    use_v1 = '--v1' in sys.argv
    # --map 用「地图坐标」：证据库里存的 palon/palat 只做了 PALEOMAP 旋转，
    # 而岸线还被按板块搬过（ΔR，东亚 19°）又被真极移转过。
    # 拿未搬的点去查搬过的图，东亚的证据必然落空——这不是模型的错。
    use_map = '--map' in sys.argv
    MC = None
    if use_map:
        import mapcoord as _MC
        MC = _MC
    M = json.load(open(MORPH, encoding='utf-8'))
    D = json.load(open(EV1 if use_v1 else EV2, encoding='utf-8'))
    cache = {}
    rows, skip = [], 0
    for it in D['items']:
        ma, lon, lat, exp = pull(it)
        if exp == 'skip' or lon is None or lat is None or ma is None:
            skip += 1
            continue
        k = round(ma, 1)
        if k not in cache:
            cache[k] = rings_at(M, k)
        if use_map:
            it_lon, it_lat = it.get('lon'), it.get('lat')
            if it_lon is not None and it_lat is not None:
                mlon, mlat, _pid = MC.to_map(it_lon, it_lat, ma)
                if mlon is not None:
                    lon, lat = mlon, mlat
        on = inside(cache[k], norm(lon), lat)
        if exp == 'coast':
            verdict = '—'
        else:
            verdict = '✓' if (on == (exp == 'land')) else '✗'
        rows.append(dict(ok=verdict, expect=exp, kind=it.get('kind'),
                         grade=it.get('grade', '?'), name=it['name'],
                         ma=ma, palat=lat, palon=lon,
                         on='陆' if on else '海',
                         want='陆' if exp == 'land' else '海' if exp == 'sea'
                              else '岸'))

    scored = [r for r in rows if r['ok'] != '—']
    good = sum(1 for r in scored if r['ok'] == '✓')
    print('证据库 %s：%d 条，有位置且可判 %d 条，另有 %d 条不计分'
          % ('v1' if use_v1 else 'v2', len(D['items']), len(scored), skip))
    print('落图命中 %d / %d = %.1f%%'
          % (good, len(scored), 100.0 * good / len(scored)))
    print()

    print('%-4s %-11s %-3s %-24s %5s %7s %7s %4s %4s'
          % ('', '类型', '级', '名称', 'Ma', '古纬', '古经', '实', '应'))
    for r in sorted(rows, key=lambda x: (x['ok'] != '✓', x['kind'],
                                         -x['ma'])):
        print('%s %-11s %-3s %-24s %5d %7.1f %7.1f %4s %4s'
              % (r['ok'], r['kind'], r['grade'], r['name'][:24],
                 round(r['ma']), r['palat'], r['palon'], r['on'], r['want']))

    print()
    print('按等级：', end='')
    for g in ('A', 'B', 'C'):
        sub = [r for r in scored if r['grade'] == g]
        if sub:
            print('  %s %d/%d=%.0f%%'
                  % (g, sum(1 for r in sub if r['ok'] == '✓'), len(sub),
                     100.0 * sum(1 for r in sub if r['ok'] == '✓') / len(sub)),
                  end='')
    print()

    # 失败点的时空分布：看是「某个年代整体偏」还是「某块整体偏」
    bad = [r for r in scored if r['ok'] == '✗']
    if bad:
        print('\n失败点分布：')
        bins = {}
        for r in bad:
            b = int(r['ma'] // 30) * 30
            bins.setdefault(b, []).append(r)
        for b in sorted(bins, reverse=True):
            print('  %d–%d Ma：%d 条  %s'
                  % (b + 30, b, len(bins[b]),
                     '、'.join('%s(%s→%s)' % (x['name'][:12], x['want'],
                                             x['on']) for x in bins[b])))


if __name__ == '__main__':
    main()
