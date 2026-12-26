# -*- coding: utf-8 -*-
"""灭绝风险扫描：区级数量 + 全局分布。

回答三个问题：
  1. 每个区里，有多少物种跌破濒危阈值？
  2. 哪些属只在有确证（本区化石）的地方被判为「分布宽度不可知」？
  3. 玩家的数量状态怎么随体重变？

判据分**两条正交轴**，缺一不可：
  · 数量轴（mvp_short / mvp_long）：还剩多少只。只依赖体重。
  · 证据轴（own / bor / fill）：凭什么说它在这个区。

一个属能留下化石，说明当年的种群规模够大、持续时间够长——「有化石」
本身就是「有可存活种群」的正面证据。所以本扫描不再拿库内记录条数去判
「数据缺乏」：记录数衡量的是采样强度，用它判稀有会把 3.5e7 只的福建猎龙
判成 DD。分布宽度只用 own（确证点）算；1 个确证点意味着范围不可知，
**不等于窄域，也不判脆弱**。
"""
import json
import os
import statistics
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G
import guild_traits as GT
import dist_axis as DA

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'guild_v1.json')


def load(path=SRC):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def scan(data):
    """返回 (每个物种的分布记录, 每帧的区级状态汇总, 每帧证据构成)。"""
    # 物种 → 帧 → {区id: N}
    dist = defaultdict(lambda: defaultdict(dict))
    frame_stat = []
    for fr in data['frames']:
        ma = fr['ma']
        tally = defaultdict(int)
        evc = defaultdict(int)
        for r in fr['regions']:
            for nm, N, dens, *rest in r['sp']:
                t = GT.lookup(nm)
                if not t:
                    continue
                dist[nm][ma][r['id']] = N
                tally[G.status_of(N, t[1])] += 1
                evc[rest[0] if rest else G.EV_FILL] += 1
        frame_stat.append({'ma': ma, 'n_regions': len(fr['regions']),
                           'n_nodes': sum(len(r['sp']) for r in fr['regions']),
                           'own': evc[G.EV_OWN], 'bor': evc[G.EV_BOR],
                           'fill': evc[G.EV_FILL],
                           **{k: tally.get(k, 0) for k in
                              ('extinct', 'extirpated', 'endangered',
                               'vulnerable', 'stable')}})
    return dist, frame_stat


def season_stat(data):
    """季节性：留居/迁徙怎么分，θ 落在什么区间，迁徙者的路费多大。

    这几项是机制 B 的验收：迁徙者应当集中在稀树草原与荒漠（有瓶颈、也有
    可去的湿润邻区），温带森林几乎没有——那里没有旱季，不值得走。
    """
    by = defaultdict(lambda: {'res': 0, 'mig': 0, 'th': [], 'nmig_mass': 0.0,
                              'tot_mass': 0.0})
    for fr in data['frames']:
        for r in fr['regions']:
            b = r.get('biome') or '?'
            by[b]['th'].append(r.get('sea', 1.0))
            for e in r['sp']:
                t = GT.lookup(e[0])
                m = t[1] if t else 1.0
                by[b]['tot_mass'] += e[1] * m
                if len(e) > 4 and e[4] != 'r':
                    by[b]['mig'] += 1
                    by[b]['nmig_mass'] += e[1] * m
                else:
                    by[b]['res'] += 1
    return by


def evidence_stat(data):
    """全库证据构成：三档各多少个「区 × 物种」实例。"""
    ev = defaultdict(int)
    for fr in data['frames']:
        for r in fr['regions']:
            for e in r['sp']:
                ev[e[3] if len(e) > 3 else G.EV_FILL] += 1
    return ev


def region_stat(data):
    """有本区化石的区有多少个、完全没有记录锚点的区有多少个。"""
    n_all = n_anchor = n_blind = 0
    for fr in data['frames']:
        for r in fr['regions']:
            n_all += 1
            if r.get('nf', 0) > 0:
                n_anchor += 1
            else:
                n_blind += 1
    return n_all, n_anchor, n_blind


def species_rows(dist, att=None):
    """每个物种取它分布最广的那一帧，作为它的「最好状况」。

    att = 属名 → 确证点数（有多少个区有本区化石）。这是唯一可用的
    分布宽度度量，因为只有 own 是「动物真被挖出来过」。
    """
    rows = []
    att = att or {}
    for nm, byframe in dist.items():
        t = GT.lookup(nm)
        if not t:
            continue
        best_ma, best_n = None, -1
        for ma, regs in byframe.items():
            if len(regs) > best_n:
                best_ma, best_n = ma, len(regs)
        tot = sum(byframe[best_ma].values())
        n_own = len(att.get(nm, ()))
        # 它在库里出现过的最强证据：own > bor > fill
        best_ev = (G.EV_OWN if n_own > 0 else G.EV_BOR)
        code, label = G.judgement(tot / max(best_n, 1), t[1], best_ev)
        rows.append({
            'name': nm, 'zh': t[0], 'm': t[1], 'g': t[2], 'clade': t[4],
            'ma': best_ma, 'n_regions': best_n, 'total': tot,
            'n_frames': len(byframe), 'att': n_own,
            'status': G.status_of(tot / max(best_n, 1), t[1]),
            'code': code, 'label': label,
        })
    rows.sort(key=lambda r: (r['att'], -r['n_regions'], r['m']))
    return rows


def main(argv):
    data = load()
    dist, frame_stat = scan(data)
    rows = species_rows(dist, G.attested_regions(data['frames']))
    ev = evidence_stat(data)
    n_all, n_anchor, n_blind = region_stat(data)

    tot_ev = sum(ev.values())
    print('=' * 78)
    print('证据构成（每个「区 × 物种」实例的来源）')
    print('=' * 78)
    for k, zh in ((G.EV_OWN, '本区化石'), (G.EV_BOR, '邻区借调'),
                  (G.EV_FILL, '气候类比')):
        print('  %-10s %-6s %6d（%5.1f%%）'
              % (k, zh, ev[k], 100.0 * ev[k] / tot_ev))
    print('  有本区化石的区 %d / %d（%.1f%%）；其余 %d 个区一条记录锚点都没有'
          % (n_anchor, n_all, 100.0 * n_anchor / n_all, n_blind))
    n_own_species = sum(1 for r in rows if r['att'] > 0)
    print('  有确认点的属 %d / %d' % (n_own_species, len(rows)))
    print('  ※ 记录条数衡量采样强度，不衡量种群大小；本扫描不再按记录数判 DD。')

    sea = season_stat(data)
    print()
    print('=' * 78)
    print('季节：谁留下过旱季，谁走出去（机制 B）')
    print('=' * 78)
    print('%-8s %6s %6s %7s %8s  %s'
          % ('生物群区', '留居', '迁徙', '迁徙占比', '迁徙生物量', 'θ_res 中位'))
    for b in sorted(sea):
        s = sea[b]
        n = s['res'] + s['mig']
        if not n:
            continue
        bs = s['nmig_mass'] / s['tot_mass'] if s['tot_mass'] > 0 else 0.0
        print('%-8s %6d %6d %6.1f%% %7.1f%%  %.2f'
              % (b, s['res'], s['mig'], 100.0 * s['mig'] / n, 100 * bs,
                 statistics.median(s['th'])))
    tot_r = sum(s['res'] for s in sea.values())
    tot_m = sum(s['mig'] for s in sea.values())
    print('  全库 %d 个节点：留居 %d（%.1f%%）· 迁徙 %d（%.1f%%）'
          % (tot_r + tot_m, tot_r, 100.0 * tot_r / (tot_r + tot_m),
             tot_m, 100.0 * tot_m / (tot_r + tot_m)))

    print()
    print('=' * 78)
    print('区级数量状态（每帧汇总，单位：物种节点数）')
    print('=' * 78)
    print('%-8s %5s %7s %6s %6s %6s %6s %6s'
          % ('年代', '区数', '节点', '绝迹', '功能性', '濒危', '易危', '稳定'))
    for s in frame_stat[::4]:
        print('%-8s %5d %7d %6d %6d %6d %6d %6d'
              % ('%d Ma' % s['ma'], s['n_regions'], s['n_nodes'],
                 s['extinct'], s['extirpated'], s['endangered'],
                 s['vulnerable'], s['stable']))

    tot_end = sum(s['endangered'] for s in frame_stat)
    tot_vul = sum(s['vulnerable'] for s in frame_stat)
    tot_node = sum(s['n_nodes'] for s in frame_stat)
    print('\n全库 %d 个物种节点：濒危 %d（%.1f%%）· 易危 %d（%.1f%%）'
          % (tot_node, tot_end, 100 * tot_end / tot_node,
             tot_vul, 100 * tot_vul / tot_node))

    print('\n' + '=' * 78)
    print('判定分布（数量轴 × 证据轴）')
    print('=' * 78)
    tally = defaultdict(int)
    for r in rows:
        tally[r['code']] += 1
    for code, zh in (('attested', '确证存活'), ('inferred', '推定存活'),
                     ('conflict', '与化石矛盾')):
        print('  %-6s %-6s %4d 个属' % (code, zh, tally.get(code, 0)))

    print('\n' + '=' * 78)
    print('分布宽度：只有确证点算得出来')
    print('=' * 78)
    dist_h = defaultdict(int)
    for r in rows:
        dist_h[r['att']] += 1
    for k in sorted(dist_h):
        note = ''
        if k == 0:
            note = '  ← 全靠外推，分布完全不可知'
        elif k == 1:
            note = '  ← 1 个确证点：范围不可知 ≠ 窄域，不判脆弱'
        print('  %2d 个确证点：%3d 个属%s' % (k, dist_h[k], note))

    print('\n' + '-' * 78)
    print('确证点最少的属（这说明挖得少，不是说明它稀有）')
    print('-' * 78)
    print('%-22s %8s %5s %6s %10s  %s'
          % ('物种', '体重kg', '确证', '推定区', '总数量', '判定'))
    for r in rows[:16]:
        print('%-22s %8.0f %5d %6d %10s  %s'
              % (r['zh'], r['m'], r['att'], r['n_regions'],
                 '%.3g' % r['total'], r['label']))

    print('\n' + '=' * 78)
    print('确证点最多的属（真·分布宽：在多个区被独立挖到）')
    print('=' * 78)
    wide = [r for r in rows if r['att'] >= 2]
    for r in sorted(wide, key=lambda x: -x['att'])[:10]:
        print('%-22s %8.0f %5d 个确证点  %5d 帧  总 %s'
              % (r['zh'], r['m'], r['att'], r['n_frames'],
                 '%.3g' % r['total']))
    print('\n有 ≥2 个确证点的属共 %d 个（占 %d 个属的 %.0f%%）'
          % (len(wide), len(rows), 100.0 * len(wide) / len(rows)))

    print('\n' + '=' * 78)
    print('分布轴：占几个区、几个陆块（取各自占据面积最大的那一帧）')
    print('=' * 78)
    rmap = json.load(open(os.path.join(ROOT, 'data', 'region_map_v1.json'),
                          encoding='utf-8'))
    dst = DA.analyse(data, rmap, G.attested_regions(data['frames']))
    dt = defaultdict(int)
    for r in dst.values():
        dt[r['code']] += 1
    for code in DA.ORDER:
        if not dt[code]:
            continue
        v = [r for r in dst.values() if r['code'] == code]
        mid = lambda k: sorted(x[k] for x in v)[len(v) // 2]
        print('  %-14s %3d 个属   中位 %2d 区 / %2d 陆块   最大陆块占 %3.0f%%'
              % (DA.LABEL_ZH[code], dt[code], mid('n_cell'), mid('n_land'),
                 100 * mid('worst_land')))
    print('  全库中位：最大单区占 %3.0f%%（一次局部灾变能带走的比例）'
          % (100 * sorted(x['worst_cell'] for x in dst.values())
             [len(dst) // 2]))
    print('  ※ 连通按陆块判。sibs 是生物群区邻接表（跨陆块边占 96%），不能当连通图。')

    # 阈值表
    print('\n' + '=' * 78)
    print('阈值随体重怎么变（MVP_ABS=20 恒定，另两档按 M^-0.431 下降）')
    print('=' * 78)
    print('%-10s %10s %10s %10s' % ('体重', '功能性', '濒危', '易危'))
    for m, lab in [(0.01, '10 g'), (0.1, '100 g'), (1, '1 kg'), (10, '10 kg'),
                   (100, '100 kg'), (1000, '1 t'), (8000, '8 t'), (30000, '30 t')]:
        print('%-10s %10d %10s %10s'
              % (lab, G.MVP_ABS, '%.0f' % G.mvp_short(m), '%.0f' % G.mvp_long(m)))


if __name__ == '__main__':
    main(sys.argv[1:])
