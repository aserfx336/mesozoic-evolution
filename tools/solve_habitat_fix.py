# -*- coding: utf-8 -*-
"""按生境判据反解区域降水乘子：**让判据本身当目标**，不是让降水区间当目标。

为什么需要这个工具
──────────────────
台账（moist_ledger）反解乘子时用的是「目标 P 落进降水区间」。可判据真正
卡人的那一关常常不是 P，而是 **biome**：一个格 P=830（在 semiarid 的
[200,900] 里）却因为 AI=0.64 被画成「热带季雨林」，仍然不过。按区间反解
就会得出「乘子 = 1.0，不用改」——然后判据继续不过。实测：20 条不符里只有
1 条的 P 真的出界，其余 19 条都是「P 在区间内、biome 不对」。

这个工具换一个目标：**直接问「乘子取多少，这一格才判过」**。做法是在
`E._RAIN_FIX` 上放一个候选值、重算那一片、读回那一格的 P 与 biome，网格
搜索离 1 最近的可行值（再按方向留 5% 余量，避免贴在阈值上）。

输出的是**提案**，不是决定：每一条都带 (块, 片, 现有乘子, 提案乘子, 依据)。
要不要落笔由 build_rain_fix.py 的规矩管（单源只允许硬阈值岩性或 ±15% 的
微调，见那里的注释）。

用法：python tools/solve_habitat_fix.py [--json]
"""

import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import ecosystem as E            # noqa: E402
import litmatch as M             # noqa: E402

HC = os.path.join(ROOT, 'data', 'habitat_check.json')
OUT = os.path.join(ROOT, 'data', 'habitat_fix_proposal.json')

MARGIN = 1.05          # 找到的最小可行乘子，再按方向多给 5%
LO, HI = 0.30, 3.00    # 搜索范围（超出这个范围就不该动气候了，该动几何）
SHARE_MIN = 0.25       # 区级门槛，与 check_habitat.SHARE_MIN 同一个数


def _pick_cell(si, bid, lat):
    """这一块在这一片上最接近 lat 的格。"""
    best = None
    for c in E.cells(si):
        if c['block'] != bid:
            continue
        d = abs(c['lat'] - lat)
        if best is None or d < best[0]:
            best = (d, c)
    return best[1] if best else None


def _verdict(c, band, allow):
    ok_p = band is None or (band[0] <= c['P'] <= band[1])
    ok_b = c['biome'] in allow
    return bool(ok_p and ok_b), ok_p, ok_b


def _share(si, cells_ix, band, allow, terrane):
    """区这一级「符合期望的面积份额」，口径与 regionat.compat 逐字一致。

    为什么反解要连区级一起看：**格过 ≠ 区过**。2026-10 的实测里，禄丰组
    那一格的 P=899、biome 半干旱疏林，单格判据明明是过的，可它所在的区
    R13 只有 22% 面积落在半干旱（门槛 25%）——差别来自**同地体的另外 8 格**
    （四川、下扬子）。只看格就会得出「乘子 1.0，不用改」，判据继续不过。

    分母只算同一地体：区可以横跨两块大陆（R13 就同时有 schi / nchi / jp），
    拿一个跨陆的桶去问「四分之一是不是半干旱」，问的不是化石所在地。
    """
    if not cells_ix:
        return None
    cs = E.cells(si)              # 每次重算，才反映候选乘子
    tot = hit = 0.0
    for ix in cells_ix:
        c = cs[ix]
        if terrane is not None and c['terrane'] != terrane:
            continue
        tot += c['area']
        if _verdict(c, band, allow)[0]:
            hit += c['area']
    return (hit / tot if tot else 0.0)


def solve(bid, si, lat, band, allow, cells_ix=None, terrane=None):
    """返回 (最佳绝对乘子, 该乘子下的格, 现有乘子, 该乘子下的区份额)。

    给了 `cells_ix` 就**连区级一起反解**：候选乘子必须让这一格判过，且让
    那个区里同地体的符合份额 ≥ SHARE_MIN。只满足格、不满足区的不算解。
    """
    old = E._RAIN_FIX.get(bid, {}).get(str(si), 1.0)
    prev = dict(E._RAIN_FIX.get(bid) or {})
    ent = dict(prev)
    best = None
    for k in range(-30, 31):
        m = round(math.exp(math.log(HI) * k / 30.0), 3) if k >= 0 else \
            round(math.exp(math.log(LO) * (-k) / 30.0), 3)
        if m < LO - 1e-9 or m > HI + 1e-9:
            continue
        ent[str(si)] = m
        E._RAIN_FIX[bid] = ent
        c = _pick_cell(si, bid, lat)
        if c is None:
            continue
        ok, _op, _ob = _verdict(c, band, allow)
        sh = _share(si, cells_ix, band, allow, terrane)
        if ok and (sh is None or sh >= SHARE_MIN):
            # 取离 1 最近的可行值
            if best is None or abs(math.log(m)) < abs(math.log(best[0])):
                best = (m, dict(c), sh)
    # 收尾：恢复
    if prev:
        E._RAIN_FIX[bid] = prev
    else:
        E._RAIN_FIX.pop(bid, None)
    if best is None:
        return None, None, old, None
    m, sh = best[0], best[2]
    # 留余量：往「改得更多」的方向 5%，但不越过搜索边界
    m2 = m * MARGIN if m > 1.0 else m / MARGIN
    m2 = max(LO, min(HI, round(m2, 3)))
    ent[str(si)] = m2
    E._RAIN_FIX[bid] = ent
    c2 = _pick_cell(si, bid, lat)
    sh2 = _share(si, cells_ix, band, allow, terrane)
    if prev:
        E._RAIN_FIX[bid] = prev
    else:
        E._RAIN_FIX.pop(bid, None)
    if (c2 is not None and _verdict(c2, band, allow)[0]
            and (sh2 is None or sh2 >= SHARE_MIN)):
        return m2, dict(c2), old, sh2
    return m, best[1], old, sh


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    hc = json.load(open(HC, encoding='utf-8'))
    bad = hc['bad']
    lit = {x['id']: x for x in json.load(open(
        os.path.join(ROOT, 'data', 'lit_db_v2.json'), encoding='utf-8'))['items']}
    # 区表：区级不过的行要拿到「那个区里有哪些格」，否则反解只看一格。
    regs = json.load(open(os.path.join(ROOT, 'data', 'regions_v1.json'),
                          encoding='utf-8'))
    print('待反解：%d 条不符' % len(bad))
    props = []
    for r in bad:
        band = r['wantP']
        allow = set(r['want'])
        # 目标纬度：行里没有，按「同块同 P」找回那一格
        lat = None
        for cc in E.cells(r['si']):
            if cc['block'] == r['block'] and cc['P'] == r['P']:
                lat = cc['lat']
                break
        if lat is None:
            continue
        cells_ix = terrane = None
        if r.get('reg_ok') is False and r.get('reg_id'):
            fr = regs['frames'][r['si']]
            reg = next((x for x in fr['regions'] if x['id'] == r['reg_id']), None)
            if reg is not None:
                cells_ix = reg['cells_ix']
                terrane = next((cc['terrane'] for cc in E.cells(r['si'])
                                if cc['block'] == r['block']), None)
        m, c, old, sh = solve(r['block'], r['si'], lat, band, allow,
                              cells_ix=cells_ix, terrane=terrane)
        rec = dict(id=r['id'], zh=r['zh'], ma=r['ma'], block=r['block'],
                   si=r['si'], env=r['env'], P0=r['P'], biome0=r['biome'],
                   old=round(old, 3),
                   m=(round(m, 3) if m else None),
                   extra=(round(m / old, 3) if m and old else None),
                   P1=(c['P'] if c else None),
                   biome1=(c['biome'] if c else None),
                   lat=lat, kind=r['kind'],
                   share0=r.get('share'), share1=(round(sh, 3) if sh is not None
                                                 else None))
        props.append(rec)
        print('  %-22s %3d Ma %-7s 现×%.2f → ×%-5s (再×%-5s)  P%4d→%-4s  %s→%s  区份额 %s→%s'
              % (r['zh'][:20], r['ma'], r['block'], old,
                 rec['m'], rec['extra'], r['P'], rec['P1'],
                 r['biome'][:6], (rec['biome1'] or '—')[:6],
                 rec['share0'], rec['share1']))

    # ── 按 块×片 合并 ──
    g = {}
    for p in props:
        if p['m'] is None:
            continue
        g.setdefault((p['block'], p['si']), []).append(p)
    print('\n按 块×片（同向取几何中位；不同向 = conflict，不动）')
    out = []
    for (blk, si), rs in sorted(g.items()):
        ms = [r['m'] for r in rs]
        same = all((m > 1) == (ms[0] > 1) for m in ms)
        lm = sum(math.log(m) for m in ms) / len(ms)
        m = round(math.exp(lm), 3)
        tag = '同向' if same else '**方向冲突**'
        print('  %-7s si%-2d ×%.2f  %s  %s'
              % (blk, si, m, tag, ', '.join(r['id'] for r in rs)))
        out.append(dict(block=blk, si=si, ma=rs[0]['ma'], mult=m,
                        same=bool(same), n=len(rs),
                        support=[r['id'] for r in rs],
                        rows=[dict(id=r['id'], P0=r['P0'], biome0=r['biome0'],
                                   P1=r['P1'], biome1=r['biome1'],
                                   share0=r['share0'], share1=r['share1'],
                                   old=r['old']) for r in rs]))
    # ── 与已有提案合并 ──
    # 这个工具只处理**当前还不符**的行。直接覆盖会把已经修好那几片的历史提案
    # 删掉，而 build_rain_fix 的 crit 条目要按 (块,片) 回查提案——一删就报
    # 「提案里没有这一片」，整条管线卡死。所以按 (块,片) 合并：本次算出来的
    # 覆盖旧的，没算到的原样留着。
    old_props = []
    if os.path.exists(OUT):
        try:
            old_props = json.load(open(OUT, encoding='utf-8')).get('proposals', [])
        except Exception:
            old_props = []
    now = {(o['block'], o['si']): o for o in out}
    keep = [o for o in old_props if (o['block'], o['si']) not in now]
    merged = sorted(list(now.values()) + keep,
                    key=lambda o: (o['block'], o['si']))
    if keep:
        print('  保留历史提案 %d 条：%s'
              % (len(keep), ', '.join('%s@%d' % (o['block'], o['ma'])
                                      for o in keep)))
    json.dump({'_doc': '按生境判据反解的降水乘子提案（不是决定）。'
                       'mult 是**绝对**乘子（含已有修正），'
                       '要新增的倍数 = mult / rows[].old。'
                       'share0/share1 是区级符合份额（同一地体、按面积），'
                       'null 表示那一条只卡格级。',
               'margin': MARGIN, 'range': [LO, HI], 'share_min': SHARE_MIN,
               'proposals': merged},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n→ %s（%d 条）' % (OUT, len(merged)))


if __name__ == '__main__':
    main()
