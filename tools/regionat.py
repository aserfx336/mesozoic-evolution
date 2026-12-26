# -*- coding: utf-8 -*-
"""格 → 区：把「这一格」升级到「这一区」，并给出区的环境分布。

为什么需要这一层
────────────────
生境判据原来只问一格：`litmatch.pick` 挑中哪一格，就看那一格的 P 与 biome。
这有三个问题，而且都是真的会误判的：

1. **一格是 1°(~111 km)，一个产地代表的是一片**（多数组是几十到几百公里的
   盆地/盆地群）。落在盆缘那一格还是盆心那一格，P 能差一倍（`src` 沿海水汽
   是按离海距离给的）。
2. **格是离散化的产物，不是地理单元。** 一个区 90% 是荒漠、边界上有一格绿洲，
   化石正好落在那一格 → 单格判据判「对」，可地图把那片地方画错了。
3. **格没有名字**，游戏里玩家看到的是「区」。判据与产品判的应该是同一个东西。

所以判据改成三级，**逐级收紧，全部要过**（见 check_habitat.py）：

    cell    这一格：P 与 biome（原来那一级，保留）
    region  这个区：要有一块**足够大**的、符合期望的环境（share ≥ 25%）
    span    这个产地的**整个年代区间**：不能中途从湿地变成荒漠

`region` 这一级是新增的，也是这一轮的目的。它判的是「图上的这个区，有没有
装下文献说的那种环境」，不是「区的平均值对不对」——后者会冤枉煤矿：一个区
可以 60% 是干旱台地、40% 是成煤沼泽，平均值偏干，但煤一点没错。

产物：无（纯查询模块）。数据：data/regions_v1.json（由 build_regions.py 生成）。
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import ecosystem as E            # noqa: E402
import geocoord as C             # noqa: E402
import timegrid as TG            # noqa: E402

REG = os.path.join(ROOT, 'data', 'regions_v1.json')

_D = None
_IDX = {}          # si -> {cell_ix: region}
_CELLS = {}        # si -> E.cells(si) + lon


def data():
    global _D
    if _D is None:
        _D = json.load(open(REG, encoding='utf-8'))
        for si, f in enumerate(_D['frames']):
            m = {}
            for r in f['regions']:
                for ix in r['cells_ix']:
                    m[ix] = r
            _IDX[si] = m
    return _D


def cells(fi):
    """气候格 + 经度（模型里经度是块的属性）。下标与 `timegrid.cells(fi)` 一致。

    v2.174 起区表是 34 帧（5 Myr），`fi` 是**帧下标**不是气候锚点下标。
    `timegrid.cells` 负责把气候参数插值到这一帧，格的数量与顺序与锚点一致，
    所以区表里的 `cells_ix` 仍然对得上。
    """
    if fi not in _CELLS:
        LON = C.block_lon()
        anc = TG.anchor_of(fi)
        out = []
        for c in TG.cells(fi):
            c = dict(c)
            c['lon'] = LON.get(c['block'], [None] * len(E.SLICES))[anc]
            out.append(c)
        _CELLS[fi] = out
    return _CELLS[fi]


def slice_of(ma):
    """时刻 → 帧下标。区表是 34 帧（5 Myr），取最近的一帧。"""
    d = data()
    S = d['slices']
    return min(range(len(S)), key=lambda i: abs(S[i] - ma))


def region_of(si, ix):
    """这一格属于哪个区。区表覆盖了当片全部格（build_regions 有断言）。"""
    data()
    return _IDX.get(si, {}).get(ix)


def stats(reg, si):
    """区的环境分布（按面积加权）。

    返回 dict：
      area     区面积（km²）
      P　      面积加权均值（与区表里的 P 一致）
      Pq       [P10, P25, P50, P75, P90]
      biomes   面积占比
      ncells   格数
    """
    cs = cells(si)
    ps, ar, bm = [], [], {}
    for ix in reg['cells_ix']:
        c = cs[ix]
        ps.append((c['P'], c['area']))
        ar.append(c['area'])
        bm[c['biome']] = bm.get(c['biome'], 0.0) + c['area']
    tot = sum(ar) or 1.0
    return dict(area=tot,
                P=int(sum(p * a for p, a in ps) / tot),
                Pq=reg.get('Pq'),
                biomes={k: round(v / tot, 3) for k, v in
                        sorted(bm.items(), key=lambda x: -x[1])},
                ncells=len(ar))


def compat(reg, si, band, allow, terrane=None, cs=None):
    """区内**符合期望**的面积份额，以及那片面积有多大。

    `band` 是降水区间（None 表示不看 P），`allow` 是允许的 biome 集合。
    同时给出 compat_km2——判据用它，因为「份额」在小区域里会骗人：
    一个 1 Mkm² 的区 30% 只有 0.3 Mkm²，装不下一个盆地群。

    `cs` 可以显式给一份格（默认用 `cells(si)`）。为什么需要：区的**范围**来自
    最近的一帧（几何），可判据要问的是「这个产地那个年代的环境对不对」——
    那是气候锚点上的事。两者差 2 Myr 时，边界上的格可能正好从「暖温带混交林」
    翻成「地中海灌丛」，于是格这一级过、区这一级不过，同一条证据自相矛盾。
    显式传锚点的格，两级判据就落在同一份气候上。

    `terrane` 给了就只统计**同一地体**的格。为什么必须能过滤：实测 6 条
    「区这一级不过」的样本，**每一个区都跨了地体**——印度和冈瓦纳核、
    澳洲和南极、欧洲和非洲、亚洲 9 个地体。拿一个横跨两块大陆的桶去问
    「这里四分之一是不是半干旱」，问的不是化石所处的环境。地体是同一块
    陆壳、共用一条 HYDRO 气候序列，所以「同一个地体」才是这台判据该看的
    面积单位。游戏里的区仍是 15–25 个（那个粒度是对的，玩家要的是大陆级
    的分区），两者不是同一个对象。
    """
    cs = cells(si) if cs is None else cs
    tot = hit = 0.0
    for ix in reg['cells_ix']:
        c = cs[ix]
        if terrane is not None and c['terrane'] != terrane:
            continue
        tot += c['area']
        if c['biome'] not in allow:
            continue
        if band is not None and not (band[0] <= c['P'] <= band[1]):
            continue
        hit += c['area']
    return (hit / tot if tot else 0.0), hit


def near(si, lon, lat, block=None, maxdeg=20.0):
    """离 (lon,lat) 最近的区（可限定块）。没有格提示时用它兜底。"""
    cs = cells(si)
    best = None
    for ix, c in enumerate(cs):
        if block is not None and c['block'] != block:
            continue
        lo = c.get('lon')
        if lo is None:
            continue
        d = _gcd(lon, lat, lo, c['lat'])
        if best is None or d < best[0]:
            best = (d, ix)
    if best is None or best[0] > maxdeg:
        return None, (best[0] if best else None), None
    return region_of(si, best[1]), best[0], best[1]


def hood(reg, si, lon, lat, band, allow, rkm=800.0):
    """**产地周边**符合期望的面积份额：区内、且离产地 rkm 以内的格。

    为什么要这一级（而不是只用整个区）：区是游戏单位，15–25 个/帧，典型
    7–9 Mkm²（澳洲那么大）。这么大的区里「有 25% 是半干旱」几乎总能满足，
    它回答的是「这种环境在这片大陆上存在吗」，不是「这个化石脚下是什么」。
    周边 800 km 才对应「这套地层沉积时它能感受到的环境」——盆地的尺度。

    半径 800 km 不是拍的：块的代表点与真实位置的偏差实测中位 50–520 km、
    最大 1 500 km，而单个组的展布多在 100–500 km。取 800 km 覆盖前者
    的主体、又不至于横跨两个气候带。
    """
    cs = cells(si)
    tot = hit = 0.0
    for ix in reg['cells_ix']:
        c = cs[ix]
        if c.get('lon') is None:
            continue
        # _gcd 返回**度**，不是公里。第一版把它当公里用，800 km 变成 800°
        # （整个地球），于是「周边」退化成「整个区」——半径换了五个值，
        # 结果一模一样，那个「一样」就是 bug 自己签名。
        if _gcd(lon, lat, c['lon'], c['lat']) * 111.19 > rkm:
            continue
        tot += c['area']
        if c['biome'] in allow and (band is None or band[0] <= c['P'] <= band[1]):
            hit += c['area']
    return (hit / tot if tot else None), tot


def _gcd(lon1, lat1, lon2, lat2):
    import math
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(((lon2 - lon1 + 180) % 360) - 180)
    c = (math.sin(p1) * math.sin(p2)
         + math.cos(p1) * math.cos(p2) * math.cos(dl))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    d = data()
    print('片 %d，每片区数 %s' % (len(d['frames']),
                                [len(f['regions']) for f in d['frames']]))
    r = d['frames'][5]['regions'][0]
    print('示例区 %s %s：Pq %s 面积 %.2f Mkm²'
          % (r['id'], r['zone'], r['Pq'], sum(
              cells(5)[ix]['area'] for ix in r['cells_ix']) / 1e6))
    n = sum(len(v) for v in _IDX.values())
    print('索引：%d 个 格→区 条目（应等于 %d 帧格数之和）'
          % (n, len(d['frames'])))
