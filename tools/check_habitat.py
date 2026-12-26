# -*- coding: utf-8 -*-
"""生境判据：这一处产地，地图给的环境对不对。**三级全过才算过。**

三级为什么都要
──────────────
位置对了（是不是陆、是不是同一块陆、落在哪块地），还剩玩家真正在意的一句话：
**那里的环境对不对。** 一个「含煤的植物群」画在年降水 400 mm 的荒漠上，
位置再准也没用。

一级（`cell`）——原来那一级，保留。挑中哪一格就看那一格：
  缺点有两个，都会误判：①一格 1°≈111 km，一个产地代表的是几十到几百公里的
  盆地，落在盆缘还是盆心 P 能差一倍；②格是离散化的产物，一个区 90% 是荒漠、
  边界上一格绿洲，化石正好落在那格就判「对」。

二级（`region`）——**这一轮新增**。判的是「这个区有没有装下文献说的那种环境」：
  区内符合期望的面积份额 ≥ 25%。
  为什么是份额而不是区的平均值：**平均值会冤枉煤矿**。一个区可以 60% 是干旱
  台地、40% 是成煤沼泽，均值偏干，但煤一点没错；反过来，均值对而全区只有
  边界一格对，也是错的。份额正好回答「这个环境在这片地方是不是真实存在且
  不是边缘」。
  为什么是 25%：区的 P25–P75 是它的四分位核心；份额 25% 等价于「要求的降水
  区间与区的四分位核心相交」——即这种环境占了这片地方的实质一块，不是一抹
  边。换算成距离：典型区 8–10 Mkm²，25% 是 2–2.5 Mkm²，约 1 600 km 见方，
  远大于产地定位的不确定度（块的代表点中位 50–520 km）。

三级（`span`）——这个产地的**整个年代区间**。同一套地层跨 3 片（15 Myr），
  不能中途从湿地变荒漠。任何一片不过，这个产地就不过。

判定
────
  ok = cell ∧ region（逐片）；locality ok = 该产地所有片都 ok（span）
  失败按**需要什么修**分三类，不去当借口：
    spot   格错、区对  → 局部：分辨率或岸线/补丁问题，改那一块
    region 格对、区错  → 区域气候：这一片（块×切片）整体偏干/偏湿，动 rain_fix
    regime 两者都错    → 气候型错：同上，但幅度大
  三类**都计入不符**。分类只决定怎么修，不决定算不算。

时间：判据表是 11 个气候锚点（文献里有数的那几年），区表是 34 帧（几何每
5 Myr 一帧）。一条证据的**气候**取它自己的锚点（`E.cells(si)`），区的**范围**
取最近的一帧（`frame_for`）——两者在同一份格上算（见 regionat.compat 的 `cs`）。
把气候也换成帧的插值会造出自相矛盾的行：格这一级过、区这一级不过，就因为
边界那一格的名字隔 2 Myr 翻了个面。

产物：data/habitat_check.json
用法：python tools/check_habitat.py [--group] [--regions]
"""

import json
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import ecosystem as E           # noqa: E402
import litmatch as M            # noqa: E402
import regionat as RA           # noqa: E402
import timegrid as TG           # noqa: E402

ENV = os.path.join(ROOT, 'data', 'env_v1.json')
OUT = os.path.join(ROOT, 'data', 'habitat_check.json')

SHARE_MIN = 0.25      # 区内符合期望的面积份额（见文件头「为什么是 25%」）
# 份额门槛要**与分辨率匹配**：区只有 3 格时，25% 就是 0.75 格——判据根本
# 分辨不出 1/4，一格 33% 过、两格才过的规则在 3 格的区里毫无意义。
# 规则：能被分辨（25% × 格数 ≥ 1）就按 25%；分辨不出就要求**一格**。
# 这是把「离散化假门槛」写明白，不是放宽：5 格的区里 25% 是 1.25 格，
# 仍然要两格；30 格的区仍然是 7.5 格。
DEV_SOFT = 0.15       # 单格降水出界的「边界带宽」（Holdridge 湿度省本身 ±15%）


def frame_for(si, ma):
    """气候锚点 + 年代 → 帧下标。

    v2.174 起区表是 34 帧（5 Myr），判据表仍是 11 个气候锚点。两者的关系是
    **几何取最近锚点、气候已插值**：所以一个锚点 si 对应的是「几何锚点等于
    si、且年代最接近」的那一帧。

    为什么必须挑 `anchor_of(fi) == si` 的帧，而不是全局最近的帧：格的下标
    （`cells_ix`）来自 `E.cells(anchor)`，而 `E.cells` 会按**这一片的几何**
    把块切成几片（陆表海走廊），格的数量与顺序随锚点变。拿 215 Ma 的格号去
    查 213 Ma 的表是对的（锚点同为 215），去查 218 Ma 的表就会整体错位——
    错得看不出来（数量差不多、格号差一位）。
    """
    cand = [fi for fi in range(TG.NF) if TG.anchor_of(fi) == si]
    return min(cand, key=lambda fi: abs(TG.FRAMES[fi] - ma))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(os.path.join(ROOT, 'data', 'lit_db_v2.json'),
                         encoding='utf-8'))
    ev = json.load(open(ENV, encoding='utf-8'))
    items = ev['items']
    cls = ev['classes']
    T = M.tables()
    c = T['c']
    names = T['d']['biomes']
    # 行号 → 该片内的格序号（mobile 表与 E.cells 同序，v2.169 实测验证）
    pos = {si: {row: k for k, row in enumerate(rows)}
           for si, rows in T['by_si'].items()}

    rows, bad = [], []
    for it in lit['items']:
        if it['id'] not in items or it['kind'] != 'biota':
            continue
        spec = items[it['id']]
        band = spec['P']
        allow = set(spec['biomes'])
        a, b = it['ma']
        for ma in T['slices']:
            if not (b - 1 <= ma <= a + 1):
                continue
            si = M.slice_for(ma, tol=1)
            if si is None:
                continue
            bi, dd, how, bid = M.pick(it, si)
            if bi is None:
                continue
            P = c['P'][bi]
            bm = names[c['BM'][bi]]
            ok_b = bm in allow
            ok_p = True if band is None else (band[0] <= P <= band[1])
            if band is None or ok_p:
                dev = 0.0
            elif P < band[0]:
                dev = (band[0] - P) / float(band[0])
            else:
                dev = (P - band[1]) / float(band[1])
            cell_ok = bool(ok_b and ok_p)

            # ── 二级：区 ──
            # 分区来自最近的一帧（几何），气候来自产地自己的锚点（文献值）。
            # 两件事各取各自最近的真值，但在**同一份格**上算——否则边界上
            # 一格的地名会随 2 Myr 翻面，格这一级过、区这一级不过。
            fi = frame_for(si, ma)
            cs = E.cells(si)
            assert len(RA.cells(fi)) == len(cs), '格序错位'
            ix = pos[si].get(bi)
            reg = RA.region_of(fi, ix) if ix is not None else None
            if reg is None:
                share = compat = None
                reg_ok = None
            else:
                # 只统计**同一地体**的格（理由见 regionat.compat 的说明）
                myT = cs[ix]['terrane']
                share, compat = RA.compat(reg, fi, band, allow,
                                          terrane=myT, cs=cs)
                mine = [cs[k]['area'] for k in reg['cells_ix']
                        if cs[k]['terrane'] == myT]
                n = max(1, len(mine))
                reg['_n_t'] = n
                # 面积也要按同一地体算，否则「25%」的分母是整块大陆
                area_t = sum(mine) or reg['area']
                reg['_area_t'] = area_t
                # 门槛：「25% 的面积」——但 25% 要能与格的分辨率相称。
                # 区的格数少时（n<4）25% 不足一格，规则退化为**一格**：
                # 要求至少有一整格符合。第一版写成 `area_t / n`（平均格面积），
                # 那是默认各格一样大；实测 183 Ma 的 pata 两格是 0.99 与 1.59
                # Mkm²，符合的那格正好是小的那个，于是「有一格符合」被判成不过。
                need = (SHARE_MIN * area_t if SHARE_MIN * n >= 1.0
                        else min(mine))
                reg_ok = bool(compat >= need - 1e-6)
                reg['_need'] = need

            rec = dict(id=it['id'], zh=it['zh'], env=spec['env'], ma=ma, si=si,
                       frame=fi, frame_ma=TG.FRAMES[fi],
                       block=bid, deg=round(dd, 1), how=how,
                       P=int(P), biome=bm,
                       T=round(c['T'][bi] / 10.0, 1), dry=int(c['DRY'][bi]),
                       wantP=band, want=spec['biomes'], dev=round(dev, 3),
                       basis=spec.get('basis'),
                       cell_ok=cell_ok, ok_b=bool(ok_b), ok_p=bool(ok_p),
                       reg_id=(reg['id'] if reg else None),
                       reg_zone=(reg['zone'] if reg else None),
                       reg_Pq=(reg['Pq'] if reg else None),
                       reg_compat=(round((compat or 0) / 1e6, 2)),
                       reg_need=(round(reg['_need'] / 1e6, 2) if reg else None),
                       share=(round(share, 3) if share is not None else None),
                       share_region=(round(RA.compat(reg, fi, band, allow,
                                                     cs=cs)[0], 3)
                                     if reg else None),
                       n_t=reg.get('_n_t') if reg else None,
                       reg_ok=reg_ok)
            rec['ok'] = bool(cell_ok and (reg_ok is True))
            rows.append(rec)

    # ── 三级：产地整体 ──
    byid = defaultdict(list)
    for r in rows:
        byid[r['id']].append(r)
    loca = []
    for tid, rs in byid.items():
        nf = sum(1 for r in rs if not r['ok'])
        loca.append(dict(id=tid, zh=rs[0]['zh'], env=rs[0]['env'],
                         ma=[min(r['ma'] for r in rs), max(r['ma'] for r in rs)],
                         n=len(rs), n_fail=nf,
                         ok=bool(nf == 0),
                         regs=sorted({r['reg_id'] for r in rs if r['reg_id']})))
        # 只收**不过的行**。第一版这里 extend(rs) 把同一产地在别的片已经
        # 通过的行也塞进 bad，于是「不符 21 条」里混着 2 条其实全过的
        # （恐龙蛋 85、雪松山 120）——分类看着像地图错，其实是记账错。
        for r in rs:
            if not r['ok']:
                bad.append(r)

    # ── 失败分类 ──
    for r in bad:
        if not r['cell_ok'] and (r['reg_ok'] is not True):
            r['kind'] = 'regime'
        elif not r['cell_ok']:
            r['kind'] = 'spot'
        else:
            r['kind'] = 'region'

    n = len(rows)
    nok = sum(1 for r in rows if r['ok'])
    print('生境判据：%d 条（%d 组产地 × 落在的片）'
          % (n, len(byid)))
    print('  三级全过 %d（%.0f%%）｜不符 %d｜产地级：%d/%d 全过'
          % (nok, 100.0 * nok / max(1, n), len(bad),
             sum(1 for x in loca if x['ok']), len(loca)))
    print('  单级：cell 过 %d｜region 过 %d｜region 缺区 %d'
          % (sum(1 for r in rows if r['cell_ok']),
             sum(1 for r in rows if r['reg_ok'] is True),
             sum(1 for r in rows if r['reg_ok'] is None)))
    print('  失败分类：' + '  '.join('%s %d' % (k, v) for k, v in
                                 Counter(r['kind'] for r in bad).most_common()))
    print('  按期望档：'
          + '  '.join('%s %d/%d' % (k, sum(1 for r in rows if r['env'] == k
                                          and r['ok']),
                                   sum(1 for r in rows if r['env'] == k))
                      for k in cls))

    if bad:
        print('\n不符（按「要修什么」排）：')
        for r in sorted(bad, key=lambda x: (x['kind'], -(x['share'] or 0))):
            print('  %-6s %-20s %3d Ma %-7s 要%-8s 格 P%4d %-6s | 同地体 %-4s '
                  'Pq%s 符合 %.0f%%（全区 %.0f%%）'
                  % (r['kind'], r['zh'][:18], r['ma'], r['block'], r['env'],
                     r['P'], r['biome'][:6], r['reg_id'] or '—',
                     (r['reg_Pq'] or [0])[1:4],
                     100 * (r['share'] or 0), 100 * (r['share_region'] or 0)))

    if '--regions' in sys.argv:
        agg = defaultdict(lambda: [0, 0])
        for r in rows:
            if r['reg_id'] is None:
                continue
            k = (r['ma'], r['reg_id'], r['reg_zone'])
            agg[k][0] += 1
            if not r['ok']:
                agg[k][1] += 1
        print('\n按区（同区多条证据同向才动图）：')
        for (ma, rid, z), (t, f) in sorted(agg.items()):
            if f:
                print('  %3d Ma %-4s %-14s %d 条证据，%d 条不符'
                      % (ma, rid, z, t, f))

    if '--group' in sys.argv:
        g = defaultdict(list)
        for r in bad:
            g[(r['block'], r['ma'])].append(r)
        print('\n按 块 × 切片：')
        for (blk, ma), rs in sorted(g.items(), key=lambda x: -len(x[1]))[:20]:
            print('  %-6s %3d Ma  %d 条  %s  格 P=%s  区 share=%s'
                  % (blk, ma, len(rs), dict(Counter(r['env'] for r in rs)),
                     [r['P'] for r in rs][:4],
                     [r['share'] for r in rs][:4]))

    json.dump({'_doc': '生境判据（v2.174）：三级全过才算过。cell = 这一格；'
                       'region = 这个区里符合期望的面积份额 >= 25%%（格数不足 4 '
                       '时退化为「至少一整格」）；span = 整个年代区间每一片都过。'
                       '气候按产地自己的锚点判（那是文献值），区的范围取最近的一帧'
                       '（那是几何），两者在同一份格上算。失败三类：'
                       'spot（格错区对）/ region（格对区错）/ regime（都错），'
                       '都计入不符。',
               'params': dict(share_min=SHARE_MIN, dev_soft=DEV_SOFT,
                              slices=T['slices'],
                              frames=TG.FRAMES),
               'rows': rows, 'bad': bad, 'loca': loca},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()
