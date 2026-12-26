# -*- coding: utf-8 -*-
"""分布轴：物种占据的区、陆块，和它的连通结构。

为什么不用 `sibs` 算连通：那是「同生物群区最近 6 个区」的**借用邻接表**，
不是地理邻接。128 Ma 实测 273 条边里 262 条跨陆块；同陆块的两个区里
91% 根本不在 sibs 里。拿它当连通图，量的是生物群区划分，不是动物。

连通按**陆块**判。地图给的 17 个地体里，华北、华南、塔里木、准噶尔、
蒙古–阿穆尔、印支–呵叻、西缅、日本、基梅里是亚洲内部的碎块（都已拼合），
逐块计数会把一只蜥脚类算成占据七八个陆块。所以先归并成 8 个：
北美 / 欧洲 / 亚洲 / 非洲 / 南美 / 南极 / 澳洲 / 印度。

指标（对一个属，取它占据面积最大的那一帧）：
  n_cell      占据几个区
  A_occ       占据总面积（Mkm²）
  n_land      占几个陆块（= 陆块图的连通分量数）
  worst_land  最大陆块的面积占比 → 一次大陆级灾变带走多少
  worst_cell  最大单区的面积占比 → 一次局部灾变带走多少

分辨力提醒：区是大陆级（0.06–15 Mkm²），所以连通分量只有三档可抓——
一个区、一个陆块、全球。同一大陆内部的分布断裂，模型分辨不出来。
"""
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G
import guild_traits as GT
import season as SE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'guild_v1.json')
RMAP = os.path.join(ROOT, 'data', 'region_map_v1.json')

# 地体 → 陆块。定义搬到 season.py（机制 B 的走廊也用它），这里只做别名，
# 免得两份表各自漂移。
LAND_GROUP = SE.LAND_GROUP
land_of = SE.land_of

LABEL_ZH = {
    'noanchor': '无锚点',
    'single': '单点',
    'one': '单陆块',
    'clumped': '多陆块·集中',
    'spread': '多陆块·分散',
}
ORDER = ['noanchor', 'single', 'one', 'clumped', 'spread']


def components(nodes, adj):
    """无向图的连通分量，返回每组节点列表。"""
    nodes = set(nodes)
    seen, out = set(), []
    for s in nodes:
        if s in seen:
            continue
        grp, st = [], [s]
        seen.add(s)
        while st:
            u = st.pop()
            grp.append(u)
            for v in adj.get(u, ()):
                if v in nodes and v not in seen:
                    seen.add(v)
                    st.append(v)
        out.append(grp)
    return out


def _phase(data, rmap):
    """按帧对齐两份数据，逐帧产出 (fi, ma, 面积, 陆块, sibs, 属→区列表)。"""
    for fi, (fg, fm) in enumerate(zip(data['frames'], rmap['frames'])):
        if fg['ma'] != fm['ma']:
            raise ValueError('帧不同步：%s vs %s' % (fg['ma'], fm['ma']))
        area = {r['id']: r.get('area', 0.0) for r in fg['regions']}
        land = {r['id']: land_of(r) for r in fm['regions']}
        sib = {r['id']: [x[0] for x in (r.get('sibs') or [])]
               for r in fm['regions']}
        occ = defaultdict(list)
        for r in fg['regions']:
            for e in r['sp']:
                occ[e[0]].append(r['id'])
        yield fi, fg['ma'], area, land, sib, occ


def analyse(data, rmap, att=None, frames=None):
    """返回 属名 → 分布指标。frames 指定只看哪些帧（用于前端导出提速）。"""
    att = att or G.attested_regions(data['frames'])
    best = {}
    for fi, ma, area, land, sib, occ in _phase(data, rmap):
        if frames is not None and fi not in frames:
            continue
        for nm, cells in occ.items():
            A = sum(area.get(c, 0.0) for c in cells)
            if nm not in best or A > best[nm]['A']:
                best[nm] = {'A': A, 'fi': fi, 'ma': ma, 'cells': cells,
                            'area': area, 'land': land, 'sib': sib}

    out = {}
    for nm, b in best.items():
        cells, area, land = b['cells'], b['area'], b['land']
        A = b['A']
        share = defaultdict(float)
        for c in cells:
            share[land.get(c, '未知')] += area.get(c, 0.0)
        n_land = len(share)
        worst_land = max(share.values()) / A if A > 0 else 0.0
        worst_cell = max(area.get(c, 0.0) for c in cells) / A if A > 0 else 0.0

        # sibs 图上的分量：只为对照，不进判定
        cset = set(cells)
        adj = {c: [x for x in b['sib'].get(c, ()) if x in cset] for c in cells}
        n_blob_sib = len(components(cells, adj))
        n_att = len(att.get(nm, ()))

        if n_att == 0:
            code = 'noanchor'
        elif len(cells) == 1:
            code = 'single'
        elif n_land == 1:
            code = 'one'
        elif worst_land > 0.60:
            code = 'clumped'
        else:
            code = 'spread'

        out[nm] = {
            'n_cell': len(cells), 'A': A, 'n_land': n_land,
            'worst_land': worst_land, 'worst_cell': worst_cell,
            'n_blob_sib': n_blob_sib, 'att': n_att, 'ma': b['ma'],
            'code': code, 'zh': LABEL_ZH[code],
        }
    return out


def load():
    with open(SRC, encoding='utf-8') as f:
        data = json.load(f)
    with open(RMAP, encoding='utf-8') as f:
        rmap = json.load(f)
    return data, rmap


def main(argv):
    data, rmap = load()
    rows = analyse(data, rmap)
    tally = defaultdict(int)
    for r in rows.values():
        tally[r['code']] += 1

    def med(v, k):
        xs = sorted(x[k] for x in v)
        return xs[len(xs) // 2]

    print('=' * 84)
    print('分布轴：%d 个属，各取占据面积最大的那一帧' % len(rows))
    print('=' * 84)
    print('%-14s %6s %8s %8s %10s %10s'
          % ('判定', '属数', '中位区数', '中位陆块', '中位最大陆块', '中位最大单区'))
    for code in ORDER:
        v = [r for r in rows.values() if r['code'] == code]
        if not v:
            continue
        print('%-14s %6d %8d %8d %9.0f%% %9.0f%%'
              % (LABEL_ZH[code], len(v), med(v, 'n_cell'), med(v, 'n_land'),
                 100 * med(v, 'worst_land'), 100 * med(v, 'worst_cell')))

    allv = list(rows.values())
    print('\n全库中位：%d 个区 · %d 个陆块 · 最大陆块占 %.0f%% · 最大单区占 %.0f%%'
          % (med(allv, 'n_cell'), med(allv, 'n_land'),
             100 * med(allv, 'worst_land'), 100 * med(allv, 'worst_cell')))
    print('按 sibs 算连通块：中位 %d 个（对照，不进判定——sibs 是生物群区邻接，'
          '跨陆块的边占 96%%）' % med(allv, 'n_blob_sib'))

    print('\n' + '=' * 84)
    print('最脆的一头：只占 1 个区 —— 一次局部灾变全灭')
    print('=' * 84)
    print('%-20s %8s %5s %6s %8s  %s'
          % ('物种', '体重kg', '确证', '面积', '最大单区', '判定'))
    one = sorted((n for n in rows if rows[n]['code'] == 'single'),
                 key=lambda n: -rows[n]['A'])
    for nm in one[:12]:
        r, t = rows[nm], GT.lookup(nm)
        print('%-20s %8.0f %5d %6.2f %7.0f%%  %s'
              % (t[0] if t else nm, t[1] if t else 0, r['att'], r['A'],
                 100 * r['worst_cell'], r['zh']))
    print('  共 %d 个属只占 1 个区：%s'
          % (len(one), '、'.join((GT.lookup(n)[0] if GT.lookup(n) else n)
                                for n in one)))

    print('\n' + '=' * 84)
    print('最稳的一头：多陆块且最大陆块 <60%')
    print('=' * 84)
    print('%-20s %8s %5s %5s %8s %8s'
          % ('物种', '体重kg', '区数', '陆块', '面积', '最大陆块'))
    spread = sorted((n for n in rows if rows[n]['code'] == 'spread'),
                    key=lambda n: (-rows[n]['n_land'], rows[n]['worst_land']))
    for nm in spread[:12]:
        r, t = rows[nm], GT.lookup(nm)
        print('%-20s %8.0f %5d %5d %8.1f %7.0f%%'
              % (t[0] if t else nm, t[1] if t else 0, r['n_cell'], r['n_land'],
                 r['A'], 100 * r['worst_land']))
    print('  共 %d 个属（%.0f%%）'
          % (len(spread), 100.0 * len(spread) / len(rows)))

    print('\n' + '=' * 84)
    print('按体型分层：分布宽度有多少是规则给的')
    print('=' * 84)
    for lo, hi, lab in ((0, 1, '<1 kg'), (1, 100, '1–100 kg'),
                        (100, 1e9, '≥100 kg')):
        v = [r for n, r in rows.items()
             if GT.lookup(n) and lo <= GT.lookup(n)[1] < hi]
        if not v:
            continue
        print('%-10s n=%3d  中位 %2d 区 / %2d 陆块  最大陆块占 %3.0f%%  上限 %d 陆块'
              % (lab, len(v), med(v, 'n_cell'), med(v, 'n_land'),
                 100 * med(v, 'worst_land'), max(r['n_land'] for r in v)))
    print('  跨洋只放行 <1 kg 的类群（靠漂流/飞行），所以 ≥1 kg 的陆块数上限是'
          '「同一超大陆内可借到的那几个」，不是生物学上限。')

    print('\n' + '=' * 84)
    print('分辨力上限')
    print('=' * 84)
    print('  区是大陆级（0.06–15 Mkm²），连通分量只有三档：'
          '一个区 / 一个陆块 / 全球。')
    print('  同一大陆内部的分布断裂，这个模型分辨不出来，不要假装有。')


if __name__ == '__main__':
    main(sys.argv[1:])
