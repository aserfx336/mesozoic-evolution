# -*- coding: utf-8 -*-
"""区表独立校验：只读 JSON，换一套口径重算，不信 build_regions 的任何结论。

为什么要单独一支
────────────────
`build_regions.py` 里已经有一串断言（覆盖、连通、面积守恒、像素无飞地）。
但那些断言用的是**它自己算出来的那张像素邻接图**：图算错了，断言照样全过——
自证不能自己给自己发证人。这个脚本换到最不容易"跟着一起错"的那一层：

    连片  →  不看格、不看邻接图、不看 `cells` 的邻接，把每格的**落陆锚点**
             打到 1° 陆掩膜的像素连通分量上（`landgraph.comp_near`，4 邻域
             flood fill）。一格里所有锚点必须落在同一个分量里，且不能是水。
             这就是"没有飞地"的字面意思：能在图上从一块走到另一块。

    覆盖  →  不看 `frames[].regions` 求和，从 `timegrid.cells(fi)` 反推：
             格键集合是否恰好被划分（不重不漏），`keys` 与 `cells_ix` 是否
             逐位对齐，`ncells`/`area`/`frac` 是否自洽，`blocks_shared` 是否
             真是"被别的区也占了"。

    分裂/合 →  不看 `events`，用**事件身份**（块 · 纬带）重连二分图，重新判
             1↔1 / 1→m / n→1 / n→m，再和 `events` 逐条对；顺带查 0→1 / 1→0
             有没有偷偷出现。

v2.174 换掉的三处口径（都是这一版的新事实，旧口径会把对的说成错的）
────────────────────────────────────────────────────────────────
① **块不再是划分单位。** 区按像素邻接划分，一个块可以北边属热带、南边属
   暖温带，被两个区共用。旧的"块不得重复归属"在这一版是**错误断言**：
   实测 228 Ma 就有 6 个区带共用块。
② **连片以"格"为单位，不以"块"为单位。** 一个区可以横跨几个块（刚果+德干+
   撒哈拉西），只要它们在地图上连着。
③ **搭车的格（riders）不算飞地。** 有面积、本帧没有地的格（这块地这一帧
   在图上不存在，或被邻居抢了锚点）会被挂到最近的有地格上，面积跟过去、
   地不跟。它们的锚点落在别的陆块上是正常的，JSON 里 `riders` 逐格列出。

三项对应三条硬要求：连续、全覆盖、分裂合有严密逻辑。任何一项不过，这里 FAIL。

用法：python tools/verify_regions.py [-v]
产物：data/regions_verify.json
"""

import json
import math
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import geocoord as C             # noqa: E402
import landgraph as LG           # noqa: E402
import timegrid as TG            # noqa: E402

SRC = os.path.join(ROOT, 'data', 'regions_v1.json')
OUT = os.path.join(ROOT, 'data', 'regions_verify.json')

R_EARTH = 6371.0
_LON = None


def gc_km(a, b):
    la1, lo1 = math.radians(a[1]), math.radians(a[0])
    la2, lo2 = math.radians(b[1]), math.radians(b[0])
    d = (math.sin(la1) * math.sin(la2)
         + math.cos(la1) * math.cos(la2) * math.cos(lo1 - lo2))
    return R_EARTH * math.acos(max(-1.0, min(1.0, d)))


def cells_at(fi):
    """这一帧的格（气候已插值）+ 经度。**独立于区表**，直接问模型。"""
    global _LON
    if _LON is None:
        _LON = C.block_lon()
    anc = TG.anchor_of(fi)
    out = []
    for c in TG.cells(fi):
        d = dict(c)
        d['lon'] = _LON.get(c['block'], [None] * len(TG.ANCH_MA))[anc]
        d['key'] = (c['block'], c.get('piece', '') or '', c['band'])
        out.append(d)
    return out


# ══ 一、覆盖：格键的划分 ═══════════════════════════════════════════════
def check_partition(fr, cs):
    """`keys` 必须是当帧全部格键的一个**划分**，且与 `cells_ix` 逐位对齐。

    为什么以格键为单位：v2.174 的分区就做在像素邻接图上，格是它的顶点。
    块只是格的容器，可以共用（一个块北热带南暖温带），拿块当单位会漏掉
    「同一块地被切成两半」这一整类真实情况。
    """
    key_of_ix = {i: c['key'] for i, c in enumerate(cs)}
    all_keys = set(key_of_ix.values())
    seen, bad = [], []
    bowner = defaultdict(set)
    for ri, r in enumerate(fr['regions']):
        ks = [tuple(k) for k in r['keys']]
        if len(ks) != len(r['cells_ix']):
            bad.append(('keys 与 cells_ix 长度不符', r['id'],
                        (len(ks), len(r['cells_ix']))))
            continue
        # ① 不重不漏
        dup = set(seen) & set(ks)
        if dup:
            bad.append(('格重复归属', r['id'], sorted(dup)[:6]))
        seen.extend(ks)
        # ② keys 与 cells_ix 逐位指向同一格
        mis = [i for i, (k, ix) in enumerate(zip(ks, r['cells_ix']))
               if key_of_ix.get(ix) != k]
        if mis:
            bad.append(('keys 与 cells_ix 错位', r['id'],
                        [r['cells_ix'][i] for i in mis[:6]]))
        # ③ 块集必须由「有陆的格」推得（v2.181 起 blocks/terranes 只算有陆的
        #    格；搭车的格记在 `riders`，仍算进 keys 的覆盖，但不进 blocks）。
        riders = {tuple(k) for k in (r.get('riders') or [])}
        rb = sorted({k[0] for k in ks if k not in riders})
        if rb != sorted(r['blocks']):
            bad.append(('blocks 与格键不符', r['id'],
                        dict(多=sorted(set(r['blocks']) - set(rb))[:6],
                             少=sorted(set(rb) - set(r['blocks']))[:6])))
        for b in rb:
            bowner[b].add(ri)
        # ④ 计数与面积自洽
        if r['ncells'] != len(ks):
            bad.append(('ncells 与 keys 不符', r['id'], (r['ncells'], len(ks))))
        ar = sum(cs[ix]['area'] for ix in r['cells_ix'])
        if abs(ar - r['area']) > 1e-6 * max(1.0, ar):
            bad.append(('面积与格不符', r['id'], (round(ar, 1), round(r['area'], 1))))
        tot = sum(c['area'] for c in cs)
        if abs(r['frac'] - r['area'] / tot) > 1e-9:
            bad.append(('frac 与 area 不符', r['id'], None))
        # ⑤ 只画得出来的格才该有 pts 之外的麻烦：至少有一格有地
        if r['ncells'] - len(r.get('riders') or []) < 1:
            bad.append(('区没有一格有地（画不出来）', r['id'], r['ncells']))
    if set(seen) != all_keys:
        bad.append(('格没覆盖全', '',
                    sorted(all_keys - set(seen))[:8]
                    or sorted(set(seen) - all_keys)[:8]))
    if len(seen) != len(set(seen)):
        bad.append(('格有重复', '', len(seen) - len(set(seen))))
    # ⑥ blocks_shared 必须真的是「别的区也占了这块」
    for ri, r in enumerate(fr['regions']):
        want = sorted(b for b in r['blocks'] if len(bowner[b]) > 1)
        if want != sorted(r.get('blocks_shared') or []):
            bad.append(('blocks_shared 不符', r['id'],
                        dict(记=sorted(r.get('blocks_shared') or []), 应=want)))
    return bad, dict(ncells=len(cs), nblocks=len({k[0] for k in all_keys}),
                     nshared=sum(1 for b in bowner if len(bowner[b]) > 1))


# ══ 二、连片：格锚点 → 像素级陆连通分量 ════════════════════════════════
def comp_of(ma, lon, lat):
    """落在哪个像素连通分量。格锚点在岸线上，先就近吸附 4°。"""
    k, s, _d = LG.comp_near(ma, lon, lat, rad=4.0)
    return k, s


def check_contig(fr, cs):
    """一个区的所有**有地**的格，必须落在同一个陆分量里。

    这一步是整份校验里最硬的一条：像素 flood fill 不知道"块"是什么，也不知道
    邻接图怎么算的，它只认图上连不连。飞地（一块地在另一块大陆上突然冒出来）
    在这里必然现形。

    用区表自己带的 `pts`（每格的落陆锚点），跳过 `riders`——那些格这一帧在
    图上没有地，锚点只是"离它最近的有地格"，落在哪块陆上都不构成飞地。
    """
    ma = fr['ma']
    bad, nskip = [], 0
    for r in fr['regions']:
        riders = {tuple(k) for k in (r.get('riders') or [])}
        pts = r.get('pts') or []
        if len(pts) != len(r['cells_ix']):
            bad.append(dict(id=r['id'], why='pts 与 cells_ix 长度不符',
                            n=(len(pts), len(r['cells_ix']))))
            continue
        keep = [(r['keys'][i], pts[i]) for i in range(len(pts))
                if tuple(r['keys'][i]) not in riders]
        nskip += len(pts) - len(keep)
        ks = [comp_of(ma, lo, la)[0] for _k, (lo, la) in keep]
        u = sorted(set(ks))
        if len(u) > 1 or (u and u[0] == 0):
            cnt = defaultdict(int)
            for k in ks:
                cnt[k] += 1
            main = max(cnt, key=lambda x: (cnt[x], -x)) if cnt else 0
            out = [dict(key=list(keep[i][0]), comp=k, pt=keep[i][1])
                   for i, k in enumerate(ks) if k != main]
            bad.append(dict(id=r['id'], zone=r['zone'], comps=u, main=main,
                            outliers=out[:8]))
    return bad, dict(skip=nskip)


def check_anchor_shift(fr, cs):
    """锚点挪了多远：`pts` 与格心（块代表经度 × 格纬）的大圆距离。

    这条要有，是因为「锚点已经吸附到陆上」之后，`pts` 和格心可能差出去
    上千公里（跨分量吸附）。差太远的格不该悄悄留着——它是"这块地在这个模型
    里根本不在那儿"的证据。超过 25° 记失败。
    """
    ma = fr['ma']
    bad, mx, off = [], 0.0, 0
    for r in fr['regions']:
        riders = {tuple(k) for k in (r.get('riders') or [])}
        for i, ix in enumerate(r['cells_ix']):
            if tuple(r['keys'][i]) in riders:
                continue
            c = cs[ix]
            lo, la = r['pts'][i]
            d = gc_km((c['lon'], c['lat']), (lo, la))
            mx = max(mx, d)
            if d > 25.0 * 111.2:
                bad.append(('锚点离格心过远', r['id'], c['key'][:2], round(d)))
            if d > 12.0:      # 12 km 以上才算真挪过（pts 存到 0.1°，约 11 km 量化）
                off += 1
    return bad, dict(off=off, max_km=round(mx))


# ══ 三、分裂/合：从事件身份重新连二分图，不看 events ═══════════════════
def iset_of(r):
    """事件身份：**(块, 纬带)**，不含走廊段（piece）。

    不含 piece 的理由：陆表海的走廊这一帧切、下一帧不切，piece 会在
    ''/'迎'/'背' 之间跳。拿它当身份，同一块地的同一条纬带会在两帧之间
    「消失又出现」，重算里就冒出 0→1——那是身份的错，不是覆盖的错。
    """
    return {(k[0], k[2]) for k in map(tuple, r['keys'])}


def rebuild_events(prev, cur):
    """前帧区与后帧区按「事件身份有交」连边，取连通块 → 变化单元。

    节点必须是 **(帧, 下标)**，不能是 ID 字符串：ID 会继承，同一个号在两帧里
    可能指向格集完全不相交的两个区（块易主），拿 ID 当节点会把它们当成同一个
    点，凭空把几个变化单元粘成一个。
    """
    pa, pb = prev['regions'], cur['regions']
    ia = {r['id']: i for i, r in enumerate(pa)}
    ib = {r['id']: j for j, r in enumerate(pb)}
    sa = [iset_of(r) for r in pa]
    sb = [iset_of(r) for r in pb]
    par = {}

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for i in range(len(pa)):
        par[('a', i)] = ('a', i)
    for j in range(len(pb)):
        par[('b', j)] = ('b', j)
    # 身份 → 前后两帧各有哪些区（O(n) 建桶，再两两连；不要再写双重循环）
    bucket = defaultdict(lambda: ([], []))
    for i, s in enumerate(sa):
        for k in s:
            bucket[k][0].append(i)
    for j, s in enumerate(sb):
        for k in s:
            bucket[k][1].append(j)
    for k in sorted(bucket):
        A, B = bucket[k]
        for i in A:
            for j in B:
                u, v = f(('a', i)), f(('b', j))
                if u != v:
                    par[u] = v
    g = defaultdict(lambda: ([], []))
    for i, r in enumerate(pa):
        g[f(('a', i))][0].append(r['id'])
    for j, r in enumerate(pb):
        g[f(('b', j))][1].append(r['id'])
    return [(sorted(a), sorted(b)) for a, b in g.values()]


def check_events(d):
    bad, stat = [], defaultdict(int)
    frames = d['frames']
    rebuilt = {}
    for i in range(1, len(frames)):
        a, b = frames[i - 1], frames[i]
        for f, t in rebuild_events(a, b):
            nf, nt = len(f), len(t)
            stat['%d>%d' % (nf, nt)] += 1
            if nf == 0 or nt == 0:
                bad.append(('0→1 或 1→0 出现（覆盖不是划分）',
                            (a['ma'], b['ma']), (f, t)))
            if nf == 1 and nt == 1:
                kind = 'same'
            elif nf == 1:
                kind = 'split'
            elif nt == 1:
                kind = 'merge'
            else:
                kind = 'rewire'
            rebuilt[(a['ma'], b['ma'], tuple(f), tuple(t))] = kind
    # 与 events 对：每条事件都必须在重算里找到对应的变化单元
    miss = 0
    idx = defaultdict(list)
    for k, v in rebuilt.items():
        idx[(k[0], k[1])].append((k, v))
    for e in d['events']:
        bucket = idx.get((e['t0'], e['t1']), [])
        hit = None
        for k, v in bucket:
            if set(k[2]) & set(e['ids_from']) and set(k[3]) & set(e['ids_to']):
                hit = (k, v)
                break
        if hit is None:
            miss += 1
            bad.append(('事件在重算里找不到', (e['t0'], e['t1']), e['ids_from']))
            continue
        if hit[1] != e['type'] and not (hit[1] == 'same' and e['type'] == 'reclass'):
            bad.append(('事件类型与重算不符', (e['t0'], e['t1'], e['type']), hit[1]))
    return bad, dict(units=dict(stat), n_event=len(d['events']),
                     n_miss=miss, n_rebuilt=len(rebuilt))


# ══ 四、ID 血统：child_of / merged_ids 必须与事件身份重叠一致 ══════════
def check_ids(d):
    bad = []
    frames = d['frames']
    for i in range(1, len(frames)):
        a, b = frames[i - 1], frames[i]
        byid = {r['id']: r for r in a['regions']}
        for r in b['regions']:
            for p in (r.get('child_of') or []):
                if p not in byid:
                    bad.append(('child_of 指向不存在的区', (a['ma'], r['id']), p))
                    continue
                if not (iset_of(r) & iset_of(byid[p])):
                    bad.append(('child_of 无身份重叠', (a['ma'], r['id']), p))
            for p in (r.get('merged_ids') or []):
                if p not in byid:
                    bad.append(('merged_ids 指向不存在的区', (a['ma'], r['id']), p))
    for fr in frames:
        ids = [r['id'] for r in fr['regions']]
        if len(ids) != len(set(ids)):
            bad.append(('同帧 ID 重号', fr['ma'], len(ids) - len(set(ids))))
    # v2.182：**一个区 id 在其一生里只属于一个地体**。跨帧继承若跳地体，
    # 说明身份里混进了搭车格（见 build_regions.make_region 里 _gset 的注释）。
    rid2terr = defaultdict(set)
    for fr in frames:
        for r in fr['regions']:
            rid2terr[r['id']].update(r.get('terranes') or [])
    for rid in sorted(rid2terr):
        ts = rid2terr[rid]
        if len(ts) != 1:
            bad.append(('区 id 一生跨地体', rid, sorted(ts)))
    return bad


# ══ main ══════════════════════════════════════════════════════════════
def main():
    verbose = '-v' in sys.argv
    d = json.load(open(SRC, encoding='utf-8'))
    frames = d['frames']

    print('校验 %s（%s，%d 帧，%d 区）'
          % (os.path.basename(SRC), d.get('version'), len(frames),
             sum(len(f['regions']) for f in frames)))
    print('口径：连片用 1° 陆掩膜像素 flood fill（4 邻域），格为单位、不看块；\n'
          '      覆盖从 timegrid.cells(fi) 反推格键划分；分裂/合按（块·纬带）重连。\n')

    out = dict(version=d.get('version'), src=os.path.basename(SRC),
               frames=[], fails=[], ok=True)

    for fi, fr in enumerate(frames):
        cs = cells_at(fi)
        bad_p, info = check_partition(fr, cs)
        bad_c, cinfo = check_contig(fr, cs)
        bad_a, ainfo = check_anchor_shift(fr, cs)
        thinnest = min((r['frac'] for r in fr['regions']), default=0)
        biggest = max((r['frac'] for r in fr['regions']), default=0)
        nrid = sum(len(r.get('riders') or []) for r in fr['regions'])
        rec = dict(ma=fr['ma'], anchor=fr.get('anchor'), nreg=len(fr['regions']),
                   ncells=info['ncells'], nblocks=info['nblocks'],
                   nshared=info['nshared'], nriders=nrid,
                   partition_ok=not bad_p, contig_ok=not (bad_c or bad_a),
                   fail_partition=bad_p, fail_contig=bad_c, fail_anchor=bad_a,
                   anchor_off=ainfo['off'], anchor_max_km=ainfo['max_km'],
                   min_frac=round(100 * thinnest, 2),
                   max_frac=round(100 * biggest, 2))
        out['frames'].append(rec)
        if bad_p or bad_c or bad_a:
            out['ok'] = False
            out['fails'].append(rec)
        print('%4d Ma（锚 %3s）%2d 区  %3d 格  %2d 块（共用 %2d）  覆盖 %s  '
              '连片 %s  锚点 %s  最大 %4.1f%%'
              % (fr['ma'], fr.get('anchor'), len(fr['regions']), info['ncells'],
                 info['nblocks'], info['nshared'],
                 '✓' if not bad_p else '✗ %d' % len(bad_p),
                 '✓' if not bad_c else '✗ %d' % len(bad_c),
                 '✓' if not bad_a else '✗ %d' % len(bad_a),
                 rec['max_frac']))
        if verbose:
            for x in bad_p + bad_c + bad_a:
                print('        ', x)

    bad_e, stat_e = check_events(d)
    bad_i = check_ids(d)
    print('\n事件：重算 %d 个变化单元（%s），区表记 %d 条，对不上的 %d 条'
          % (stat_e['n_rebuilt'],
             ' '.join('%s×%d' % (k, v) for k, v in sorted(stat_e['units'].items())),
             stat_e['n_event'], stat_e['n_miss']))
    if bad_e:
        out['ok'] = False
        for x in bad_e[:10]:
            print('   ✗', x)
    print('血统：child_of / merged_ids 自查 %s'
          % ('✓' if not bad_i else '✗ %d' % len(bad_i)))
    for x in bad_i[:10]:
        print('   ✗', x)
    if bad_i:
        out['ok'] = False

    out['events'] = stat_e
    out['fail_events'] = bad_e
    out['fail_ids'] = bad_i
    print('\n%s' % ('全部通过：连续 ✓　全覆盖 ✓　分裂合可复现 ✓'
                    if out['ok'] else '有不过的项，见上'))
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→ %s' % OUT)
    return 0 if out['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
