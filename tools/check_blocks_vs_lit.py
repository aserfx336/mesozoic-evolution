# -*- coding: utf-8 -*-
"""拿 v2 文献库去卡**块位置**，而不是岸线。

v2.139 起我们一直在卡岸线（证据落图、通道开闭），但岸线是"画法"，
块位置是"画在哪"。这两件事的错法完全不同：
  · 块放错 → 整块大陆平移，岸线怎么画都对不上文献里的化石点；
  · 岸线画错 → 块是对的，只是那圈线偏了几度。

这个脚本做两件事：

1. **古纬度核对**。文献库里每条 `block` 带 `palaeolat` 的，取出
   [[ma, lat], ...]，与 `world_model.block_lat` 比。容差：A 级 5°、
   B 级 8°、C 级不判（没有数）。地图只接受"纬度"这条约束——
   古经度没有独立观测（v2.138），拿它判等于拿模型判模型。

2. **缝合带之后不该动**。文献库里每条 `orogen` 给了闭合时刻的，
   取该时刻之后两块的质心距；同一模型内刚性锁死后这个数应当是 0，
   实测 > 250 km 就是块表在自己打架。

v2.158 补的两件事，都是「尺子」：

  · **没有锚点的时刻不判（`interp`）**。库里有条曲线只写了 4 个数
    （印度 228 / 120 / 88 / 66），判据却在 215–135 之间按直线内插去比，
    比出 13° 的差——那不是地图偏了 13°，是拿直尺量一条弯的路。
    现在凡离最近锚点 > `NEAR`（10 Myr）的行标 `interp`，列出来但不计入
    不符。**这是把「没有观测」和「有观测但对不上」分开，不是把账抹掉。**
  · **出处自己标了 2σ 就用它的**。GRL 2025 给印度侏罗纪 ±3.4 / ±4.6，
    比 A 级的绝对 5° 宽；容差取 `max(grade 容差, 2σ)`。

产物：data/block_lit_check.json
用法：python tools/check_blocks_vs_lit.py
"""

import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import world_model as G          # noqa: E402
import geocoord as C             # noqa: E402

LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
OUT = os.path.join(ROOT, 'data', 'block_lit_check.json')

# 文献块 → 我们块表里的地体。没有对应地体的（拉萨、羌塘、欧洲小陆）
# 不硬凑：凑出来的结论是假的。
TERRANE = {
    'blk_northchina': 'nchi', 'blk_southchina': 'schi', 'blk_tarim': 'tarim',
    'blk_siberia': 'sibe', 'blk_amuria': 'amur', 'blk_indochina': 'indo',
    'blk_sibumasu': 'sibu', 'blk_wburma': 'sibu', 'blk_india': 'indi',
    'blk_madagascar': 'indi', 'blk_australia': 'aus',
    # v2.158：印度在特提斯喜马拉雅的参考点（另一条曲线，同一块地）
    'blk_india_tethyan': 'indi',
    'blk_antarctica_east': 'anta', 'blk_antarctica_west': 'anta',
    'blk_southamerica': 'gond_w', 'blk_africa': 'gond_c',
    'blk_kalahari': 'gond_c', 'blk_iran': 'cimm', 'blk_afghan': 'cimm',
    'blk_lhasa': None, 'blk_qiangtang': None, 'blk_songpan': None,
    'blk_qaidam': None, 'blk_junggar': 'jung', 'blk_amur': 'amur',
    'blk_kazakh': None, 'blk_kolyma': 'sibe', 'blk_sikhote': 'jp',
}

TOL = {'A': 5.0, 'B': 8.0}
NEAR = 10.0         # 离最近锚点超过这么多 Myr，就只算内插，不判（v2.158）
CLOSED_KM = 420.0   # 闭合后与现代质心距的允许偏差（km）


def terr_lat(tid, si):
    """地体的代表纬度：取该地体所有块的面积加权平均？——不，取中位数。

    面积加权会让大陆块（撒哈拉东）压掉小陆（阿特拉斯），
    而文献里的采样点往往在小陆上。中位数更稳。
    """
    vals = [G.block_lat(tid, b[0], si) for b in G.BLOCKS.get(tid, [])]
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    vals.sort()
    return vals[len(vals) // 2]


def terr_cen(tid, si):
    """地体质心（单位向量平均后取经纬度）。

    之前这里用的是「第一块的经度 + 中位纬度」，两块混着算，距离能虚高
    1 000 km（印支就是）。质心必须是同一个点算出来的。
    """
    vs = []
    for b in G.BLOCKS.get(tid, []):
        lon = C.block_lon()[b[0]][si]
        lat = G.block_lat(tid, b[0], si)
        if lon is None or lat is None:
            continue
        lo, la = math.radians(lon), math.radians(lat)
        vs.append((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo),
                   math.sin(la)))
    if not vs:
        return None
    s = [sum(v[i] for v in vs) for i in range(3)]
    n = math.sqrt(sum(x * x for x in s))
    return (math.degrees(math.atan2(s[1], s[0])),
            math.degrees(math.asin(s[2] / n)))


def site_lat(tid, si, rlon, rlat):
    """**在这个采样点上**的模拟古纬度（不是整个地体的中位数）。

    以前这里是 `terr_lat(tid, si)`——地体所有块纬度的中位数，然后直接
    减文献给的单点值。两个数量的不是同一个地方：印度块（德干）覆盖
    70–80°E、15–25°N，块内纬度梯度本来就有几度；拿中位数减点值，
    4–5° 的差可能全是梯度。v2.146 已经记过这条，一直没改。

    现在的做法：找该地体里**现代位置离采样点最近的那个块**，直接用它
    的图上纬度。

    为什么不是「把位移加到采样点上」：位移是纬度差，可真实运动是绕极
    旋转，同一个旋转在不同经度上给的纬移并不相同；把 Δlat 平移到采样点
    等于假设旋转是「纯纬向平移」，印度这种跨 20° 经度的块会带进 3–5°
    的系统偏差（试过：印度整条曲线被抬北 3.7°）。
    比较的双方都取「块的代表纬度」才同量纲。
    """
    import reanchor as R
    cands = []
    for b in G.BLOCKS.get(tid, []):
        pts = R.PTS.get(b[0])
        if not pts:
            continue
        v = [sum(math.cos(math.radians(q[1])) * math.cos(math.radians(q[0]))
                 for q in pts),
             sum(math.cos(math.radians(q[1])) * math.sin(math.radians(q[0]))
                 for q in pts),
             sum(math.sin(math.radians(q[1])) for q in pts)]
        n = math.sqrt(sum(x * x for x in v))
        mlon = math.degrees(math.atan2(v[1], v[0]))
        mlat = math.degrees(math.asin(v[2] / n))
        cands.append((great_km(rlon, rlat, mlon, mlat), b[0], mlat))
    if not cands:
        return None, None, None
    d, bid, mlat = min(cands)
    pl = G.block_lat(tid, bid, si)
    if pl is None:
        return None, None, None
    return pl, bid, d


def great_km(lon1, lat1, lon2, lat2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    return 6371.0 * math.acos(max(-1.0, min(1.0,
        math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(dl))))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(LIT, encoding='utf-8'))
    times = [s.ma for s in G.SLICES]
    rows, bad = [], []

    for it in lit['items']:
        tid = TERRANE.get(it['id'], 'x')
        if tid is None:
            continue
        pl = it.get('palaeolat')
        if pl and tid in G.BLOCKS:
            tol = TOL.get(it['grade'], 99)
            # 文献值先**按时间线性内插**到切片时刻，再比。
            # 直接取"最近的一条文献点"，会把 147 Ma 的 25.5° 安到 152 Ma 头上，
            # 判出 12° 的假差距——实际 152 Ma 应在 33° 左右，差 4.5°。
            curve = sorted(((float(a), float(b)) for a, b in pl), reverse=True)
            for si, t in enumerate(times):
                hi_t, lo_t = curve[0][0], curve[-1][0]
                if not (lo_t - 4 <= t <= hi_t + 4):
                    continue
                if t >= hi_t:
                    want = curve[0][1]
                elif t <= lo_t:
                    want = curve[-1][1]
                else:
                    want = None
                    for (a0, v0), (a1, v1) in zip(curve, curve[1:]):
                        if a1 <= t <= a0:
                            f = (a0 - t) / (a0 - a1) if a0 != a1 else 0.0
                            want = v0 + (v1 - v0) * f
                            break
                if want is None:
                    continue
                ref = it.get('ref')
                if ref:
                    got, bid, dkm = site_lat(tid, si, ref[0], ref[1])
                else:
                    got, bid, dkm = terr_lat(tid, si), None, None
                if got is None:
                    continue
                d = got - want
                # 有锚点支撑才判：离最近锚点 <= NEAR
                dmin = min(abs(t - a) for a, _ in curve)
                support = 'obs' if dmin <= NEAR else 'interp'
                # 出处自带 2σ 时取它（比 grade 的绝对容差更讲理）
                e = it.get('err')
                t_tol = tol
                if e:
                    t_tol = max(tol, 2.0 * float(e))
                rec = dict(id=it['id'], zh=it['zh'], ma=times[si],
                           want=round(want, 1),
                           got=round(got, 1), d=round(d, 1), tol=t_tol,
                           support=support, near=round(dmin, 1),
                           blk=bid, dkm=(round(dkm) if dkm else None),
                           ok=(abs(d) <= t_tol) if support == 'obs' else None)
                rows.append(rec)
                if support == 'obs' and not rec['ok']:
                    bad.append(rec)
        # 缝合带：闭合之后两块不该再动
        st = it.get('states')
        if it['kind'] != 'orogen' or not st:
            continue
        a, b = (it.get('between') or [None, None])[:2]
        # 缝合带的 between 写的是地体号（nchi/schi），陆块条目的 id 是
        # blk_*，两种都可能出现，先按地体号试，再查映射表。
        ta = a if a in G.BLOCKS else TERRANE.get(a)
        tb = b if b in G.BLOCKS else TERRANE.get(b)
        if not ta or not tb or ta == tb:
            continue
        close = None
        for t, s in sorted(st, key=lambda x: -x[0]):
            if s == 'closed':
                close = t
        if close is None:
            continue
        # 判据不能用「相距 0」。缝合不是重叠：两块拼在一起之后，
        # 质心距应恒等于**现代值**（刚体），不是零。以前拿 250 km 当门槛，
        # 等于要求两块重合，任何一对都会判失败——这条错判了 v2.145。
        try:
            import reanchor as _R
            # 有的地体在 reanchor.PTS 里没有逐块的现代点（印支的
            # 呵叻/安南就没有），得给一组现代参考点，否则算出 d0=0，
            # 判据变成「必须重叠」。
            FALLBACK = {'indo': [(102.0, 16.0), (106.0, 18.0)],
                        'sibu': [(97.0, 21.0), (95.0, 22.0)],
                        'cimm': [(54.0, 32.0), (65.0, 34.0)]}

            def _md(tid):
                ps = [p for b in G.BLOCKS.get(tid, []) if b[0] in _R.PTS
                      for p in _R.PTS[b[0]]]
                if not ps:
                    ps = FALLBACK.get(tid, [])
                v = [sum(math.cos(math.radians(q[1])) * math.cos(math.radians(q[0]))
                         for q in ps),
                     sum(math.cos(math.radians(q[1])) * math.sin(math.radians(q[0]))
                         for q in ps),
                     sum(math.sin(math.radians(q[1])) for q in ps)]
                n = math.sqrt(sum(x * x for x in v))
                return (math.degrees(math.atan2(v[1], v[0])),
                        math.degrees(math.asin(v[2] / n)))
            ca0, cb0 = _md(ta), _md(tb)
            d0 = great_km(ca0[0], ca0[1], cb0[0], cb0[1])
        except Exception:
            d0 = 0.0
        worst = None
        for si, t in enumerate(times):
            if t > close + 2:
                continue
            ca, cb = terr_cen(ta, si), terr_cen(tb, si)
            if ca is None or cb is None:
                continue
            km = great_km(ca[0], ca[1], cb[0], cb[1])
            dev = abs(km - d0)
            if worst is None or dev > worst[1]:
                worst = (t, km, dev)
        if worst:
            rec = dict(id=it['id'], zh=it['zh'], close=close,
                       t=worst[0], km=round(worst[1]), modern=round(d0),
                       dev=round(worst[2]),
                       ok=worst[2] <= CLOSED_KM)
            rows.append(rec)
            if not rec['ok']:
                bad.append(rec)

    lat_rows = [r for r in rows if 'want' in r]
    org_rows = [r for r in rows if 'km' in r]
    obs_rows = [r for r in lat_rows if r.get('support') == 'obs']
    itp_rows = [r for r in lat_rows if r.get('support') == 'interp']
    nok = sum(1 for r in obs_rows if r['ok'])
    print('古纬度核对：可判 %d 行（离锚点 <= %d Myr），通过 %d（%.0f%%）；'
          '另有 %d 行只有内插值，不判'
          % (len(obs_rows), NEAR, nok, 100.0 * nok / max(1, len(obs_rows)),
             len(itp_rows)))
    for r in sorted(lat_rows, key=lambda x: (x.get('support') != 'obs', -abs(x['d']))):
        flag = '·' if r['ok'] else ('✗' if r.get('support') == 'obs' else '~')
        print('  %s %-14s %3d Ma  文献 %6.1f  模型 %6.1f  差 %+5.1f（容差 %.1f）%s'
              % (flag, r['zh'][:12], r['ma'], r['want'], r['got'], r['d'],
                 r['tol'], '' if r.get('support') == 'obs'
                 else '  ← 内插，最近锚点 %.0f Myr' % r['near']))
    print('\n缝合带刚性：%d 条，通过 %d'
          % (len(org_rows), sum(1 for r in org_rows if r['ok'])))
    for r in org_rows:
        flag = '·' if r['ok'] else '✗'
        print('  %s %-16s 闭合 %3d  最差 %3d Ma 相距 %5d km'
              '（现代 %5d，偏 %4d）'
              % (flag, r['zh'][:14], r['close'], r['t'], r['km'],
                 r['modern'], r['dev']))

    # ── 失败项逐条对六套模型：判"是我们画错"还是"模型分歧" ──
    if bad:
        try:
            import compare_models as CM
            byid = {it['id']: it for it in lit['items']}
            print('\n失败项逐条比六套模型（同一现代参考点、同一时刻的古纬度）：')
            for r in bad:
                if 'want' not in r or r.get('support') != 'obs':
                    continue
                it = byid[r['id']]
                ref = it.get('ref')
                if not ref:
                    print('  %-12s %3d Ma  无参考点，跳过' % (r['zh'][:10], r['ma']))
                    continue
                vals = []
                for name, d, src, rf in CM.MODELS:
                    try:
                        p = CM.paleo(CM.load(name, d), ref[0], ref[1], r['ma'])
                        vals.append((name, p[1]))
                    except Exception:
                        pass
                if not vals:
                    continue
                ls = sorted(v for _, v in vals)
                med = ls[len(ls) // 2]
                r['models'] = {n: round(v, 1) for n, v in vals}
                r['model_median'] = round(med, 1)
                r['model_span'] = round(ls[-1] - ls[0], 1)
                inside = min(ls) - 1 <= r['got'] <= max(ls) + 1
                r['in_model_range'] = bool(inside)
                # 「超出模型」不等于「更糟」：塔里木/华南这两条我们比所有模型
                # 都更靠近文献，说明模型一致地把它们放偏了。要把方向说出来。
                if inside:
                    rel = '  在模型区间内'
                elif r['got'] < ls[0]:
                    rel = '  比所有模型都南（更靠近文献 %.1f）' % r['want']
                else:
                    rel = '  比所有模型都北（离文献 %.1f 更远）' % r['want']
                print('  %-12s %3d Ma  文献 %5.1f | 我们 %5.1f | 六模型 %5.1f–%5.1f'
                      '（中位 %5.1f）%s'
                      % (r['zh'][:10], r['ma'], r['want'], r['got'],
                         ls[0], ls[-1], med, rel))
        except Exception as e:
            print('  （多模型对照跳过：%s）' % e)

    json.dump({'_doc': '块位置与 v2 文献库核对：古纬度差 + 缝合带闭合后的相对位移。',
               'times': times, 'lat': lat_rows, 'orogen': org_rows},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()
