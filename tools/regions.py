# -*- coding: utf-8 -*-
"""生态区试验：把 1701 个气候格聚成「区」，并量合并/分裂的频率。

为什么要先试
────────────
游戏要的不是 51 个地质块，是十几个**生态区**：各带一套气候与生物，随时间
变化，会合并也会分裂。可「区」怎么切、切完稳不稳，不能拍脑袋——先把
现有的格按规则聚一次，看：

  · 每片能聚出几个区，
  · 相邻两片之间有多少次合并、分裂，
  · 用「块集合重叠率」匹配的话，ID 能稳住几成。

规则（可调，写成参数）
──────────────────────
两个格连成同一个区，要同时满足：
  1. 距离 < `MAXKM`（区是连片的，不是飞地）
  2. 同一个 biome
  3. 降水差 < `MAXDP`、年均温差 < `MAXDT`（同一区里气候要说得过去）

然后取连通分量。**不用经纬网格而用格心距离**：格本来就是「块 × 亚区」，
不是规则网格，硬套网格会把同一块地切碎。

用法：python tools/regions.py [--maxkm 1600] [--maxdp 400]
"""

import json
import math
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import ecosystem as E            # noqa: E402
import geocoord as C             # noqa: E402

OUT = os.path.join(ROOT, 'data', 'regions_trial.json')


def km(a, b):
    lo1, la1 = math.radians(a[0]), math.radians(a[1])
    lo2, la2 = math.radians(b[0]), math.radians(b[1])
    h = (math.sin((la2 - la1) / 2) ** 2
         + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)
    return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(h)))


# 12 个 biome 精确相等太碎（实测中位 2 格/区、45–53 个区）。区的身份应该
# 是「这片大陆的哪一块林子/荒原」，允许区内含两个相邻 biome。
FAMILY = {
    '热带雨林': '林', '热带季雨林': '林', '热带旱季林': '旱季林',
    '常绿阔叶林': '林', '暖温带混交林': '林', '凉温带针叶林': '针叶林',
    '冷温带湿润林': '林', '极地针叶林': '针叶林',
    '地中海灌丛': '灌丛', '半干旱疏林': '灌丛',
    '干旱荒漠': '荒漠', '寒荒漠': '荒漠',
}


def partition(si, maxkm, maxdp, maxdt, family=True):
    """一张切片上的区：返回 [(cells, 中心, biome, P, T)]。"""
    cs = E.cells(si)
    # 格只有纬度没有经度（模型里经度是「块」的属性，同块的几条纬带共用）。
    # 补上：区要算距离，必须有经度。
    LON = C.block_lon()
    for c in cs:
        lo = LON.get(c['block'], [None] * len(E.SLICES))[si]
        c['lon'] = lo if lo is not None else 0.0
    cs = [c for c in cs if c['lon'] is not None]
    n = len(cs)
    par = list(range(n))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    def union(i, j):
        a, b = find(i), find(j)
        if a != b:
            par[a] = b

    for i in range(n):
        for j in range(i + 1, n):
            a, b = cs[i], cs[j]
            if family:
                if FAMILY.get(a['biome']) != FAMILY.get(b['biome']):
                    continue
            elif a['biome'] != b['biome']:
                continue
            if abs(a['P'] - b['P']) > maxdp or abs(a['T'] - b['T']) > maxdt:
                continue
            if km((a['lon'], a['lat']), (b['lon'], b['lat'])) > maxkm:
                continue
            union(i, j)

    g = defaultdict(list)
    for i in range(n):
        g[find(i)].append(cs[i])
    regs = []
    for k, v in g.items():
        lat = sum(x['lat'] for x in v) / len(v)
        lon = sum(math.cos(math.radians(x['lon'])) for x in v)
        lon2 = sum(math.sin(math.radians(x['lon'])) for x in v)
        regs.append(dict(
            cells=len(v), lat=round(lat, 1),
            lon=round(math.degrees(math.atan2(lon2, lon)), 1),
            biome=v[0]['biome'],
            P=int(sum(x['P'] for x in v) / len(v)),
            T=round(sum(x['T'] for x in v) / len(v), 1),
            blocks=sorted({x['block'] for x in v}),
            terranes=sorted({x['terrane'] for x in v})))
    regs.sort(key=lambda r: -r['cells'])
    return regs


def jacc(a, b):
    A, B = set(a), set(b)
    return len(A & B) / max(1, len(A | B))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    arg = dict(zip(sys.argv[1::2], sys.argv[2::2]))
    maxkm = float(arg.get('--maxkm', 1600))
    maxdp = float(arg.get('--maxdp', 400))
    maxdt = float(arg.get('--maxdt', 6.0))
    family = '--exact' not in sys.argv
    slices = [s.ma for s in E.SLICES]
    print('规则：距离<%d km、%s、ΔP<%d、ΔT<%.0f°C'
          % (maxkm, '同 biome 族' if family else '同 biome', maxdp, maxdt))

    allr, out = [], []
    for si, ma in enumerate(slices):
        regs = partition(si, maxkm, maxdp, maxdt, family)
        allr.append(regs)
        sizes = [r['cells'] for r in regs]
        print('%3d Ma：%2d 个区（最大 %d 格、中位 %d）；多云：%s'
              % (ma, len(regs), max(sizes), sorted(sizes)[len(sizes) // 2],
                 ', '.join('%s×%d' % (b, sum(1 for r in regs if r['biome'] == b))
                           for b in sorted({r['biome'] for r in regs}))))
        out.append(dict(ma=ma, regions=regs))

    print('\n相邻两片之间的变化（按块集合重叠率匹配，阈值 0.6）：')
    for i in range(len(allr) - 1):
        A, B = allr[i], allr[i + 1]
        match = {}
        for ia, a in enumerate(A):
            best, bj = 0.0, None
            for ib, b in enumerate(B):
                s = jacc(a['blocks'], b['blocks'])
                if s > best:
                    best, bj = s, ib
            match[ia] = (bj, best)
        paired_b = {v[0] for v in match.values() if v[1] >= 0.6}
        keep = sum(1 for v in match.values() if v[1] >= 0.6)
        born = len(B) - len(paired_b)
        died = len(A) - keep
        # 一对多的 = 分裂；多对一的 = 合并
        cnt = defaultdict(int)
        for ia, (ib, s) in match.items():
            if s >= 0.6:
                cnt[ib] += 1
        splits = sum(1 for v in cnt.values() if v > 1)
        cntA = defaultdict(int)
        for ia, (ib, s) in match.items():
            if s >= 0.6:
                cntA[ia] += 1
        print('  %3d→%3d Ma：区 %d→%d │ 续存 %d（%.0f%%）│ 新生成 %d │ 消失 %d'
              ' │ 分裂 %d │ 合并 %d'
              % (slices[i], slices[i + 1], len(A), len(B),
                 keep, 100.0 * keep / max(1, len(A)), born, died,
                 splits, len(B) - len(paired_b)))

    json.dump({'_doc': '生态区试验：按 距离+biome+气候相近 聚连通分量，'
                       '并按块集合重叠率匹配相邻片。',
               'params': dict(maxkm=maxkm, maxdp=maxdp, maxdt=maxdt),
               'frames': out},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()
