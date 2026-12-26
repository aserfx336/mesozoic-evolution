# -*- coding: utf-8 -*-
"""资料库里每一条生物群，落在哪一帧的哪一个区。

为什么要有这一步
────────────────
区表回答「这一帧的陆面怎么切」，资料库回答「哪些生物群在什么年代、什么
地方」。两件事各自都齐了，中间一直缺一张对照表：

  · `check_biota_vs_map.py` 只判「落在陆上还是水里」；
  · `check_habitat.py` 只判「那里的环境对不对」，而且只覆盖**有环境判据**
    的那 77 条（`env_v1.json` 里有降水区间与容许群落的）；
  · 于是当时库里 152 条生物群，剩下一半从来没在图上出现过——产地不在卡片里，
    地图上也找不到它们。

这个脚本把库里**全部**生物群落到区表上（现在是 159 条，其中 7 条由策展表
补引文后并入），产地不再需要"有判据"才能上图。

三条口径
────────
1. **时刻按年代区间摊开。** 一条生物群的 `ma` 是 [a, b]（a 更老）。落在区间
   里的每一帧都记一条：义县组 126–124 只有一帧，莫里森 155–148 有三帧。
   区间比一帧还窄的（131–130），取最近的一帧并标 `exact=False`——不假装
   比 5 Myr 的帧更准。
2. **归属取它投影到的那个像素。** 区表本身就是按像素切的（`frame_regions`
   的 idx/iso），所以"这条化石在哪一格"与"这一格属于哪个区"是同一份几何，
   不需要第二套判断。岛屿上的落点走 `iso`（小岛层也是区的地）。
3. **压在海岸线上（陆架/无格陆地）的，就近归区并记距离。** 1° 网格把海岸线
   抹掉几格，潟湖、三角洲、潮坪产地本来就压在那一档（`check_biota_vs_map`
   里叫 shelf）。半径 2.5°（约 280 km）以内归最近的区。
   **超过 2.5° 不硬塞**——那已经不是分辨率误差，是那句话本身：
   「我的地图在这里没画出陆」。分成两种，各自有名字：

     shelf  落点画在海里，附近没有区（欧洲小陆块、澳洲西缘）
     void   落点确实在陆掩膜上，但 1° 网格上摆不下一格（见区的无格陆地层）

   宁可标成这两种，也不把它塞给 800 km 外的区：那正是"生物瞬间跨海"。

海生（23 条）不进区：区是陆面的划分，海生生物群没有区可归。它们单列在
`frames[].sea`，地图上画在海里，总表里带"海域"标签。

产物：data/biota_regions_v1.json
用法：python tools/place_biotas.py [--quiet]
"""

import json
import math
import os
import sys
from collections import Counter

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import build_regions as BR          # noqa: E402
import mapcoord as MC               # noqa: E402
import regionat as RA               # noqa: E402
import timegrid as TG               # noqa: E402

LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
REG = os.path.join(ROOT, 'data', 'regions_v1.json')
OUT = os.path.join(ROOT, 'data', 'biota_regions_v1.json')

# 就近归区的半径。1° ≈ 111 km，2.5° ≈ 280 km：够盖住 1° 网格在岸线上抹掉的
# 那两三格，又不至于把内陆的产地拉到一个隔海的区去。
R_MAX = 2.5


def ridx_of(fr, regs, info):
    """像素 → 区下标。区下标 = `regs` 的顺序 = 区表 `fr['regions']` 的顺序。

    `idx` 装的是**格**下标，`iso` 装的才是区下标（小岛层）。两者都要用：
    主体走 idx→格→区，岛屿只有 iso。
    """
    idx, iso = info['idx'], info['iso']
    out = np.full(idx.shape, -1, dtype=np.int32)
    m = idx >= 0
    if m.any():
        nix = max([c['_ix'] for r in regs for c in r['cells']] or [0]) + 1
        lut = np.full(nix, -1, dtype=np.int32)
        for ri, r in enumerate(regs):
            for c in r['cells']:
                lut[c['_ix']] = ri
        out[m] = lut[idx[m]]
    isl = (iso >= 0) & (out < 0)
    out[isl] = iso[isl]
    return out


def nearest_region(regs, lon, lat, rad=R_MAX):
    """最近的区（按区内格代表点的球面距离）。超出 rad 返回 (None, None)。"""
    best, bd = None, 1e9
    for ri, r in enumerate(regs):
        for p in r['pts']:
            if p is None:
                continue
            d = RA._gcd(lon, lat, p[0], p[1])
            if d < bd:
                bd, best = d, ri
    return (best, bd) if bd <= rad else (None, None)


def frames_in(ma):
    """年代区间 → [(帧下标, 时刻, 是否精确)]。

    与 `check_biota_vs_map.py` 同一套规则（区间外扩 1 Myr 容差），因为两条
    判据必须说同一件事；区间窄于一帧的取最近帧并标 exact=False。
    """
    a, b = ma
    ts = [(fi, t, True) for fi, t in enumerate(TG.FRAMES) if b - 1 <= t <= a + 1]
    if ts:
        return ts
    mid = 0.5 * (a + b)
    fi = min(range(TG.NF), key=lambda i: abs(TG.FRAMES[i] - mid))
    return [(fi, TG.FRAMES[fi], False)]


def load_items():
    """文献库里全部 159 条 biota——一条都不从旁路补。

    上一版还在这里从 `biotas_v114.csv` 白名单收 7 条库里没有的中国生物群
    （政和、燕辽、热河、关岭、圣玛丽亚、奥特韦、西山窑），因为库里只有它们
    的子门类（如热河鸟类、热河鱼类）。那 7 条后来由
    `tools/add_curated_biotas.py` 补了引文、正式并入库，这里就不该再有第二条
    数据来源：**两条来路会漂**——库改了、CSV 没改，图上显示的是哪一份没人说得清。

    `curated=True` 的 7 条带 p / bm / taxa_zh（策展表算过的降水、植被、类群），
    卡片照原样显示，并用 `cur` 标出来源；它们不是 `env_v1` 里判过的值。
    """
    lit = json.load(open(LIT, encoding='utf-8'))
    items = [dict(id=it['id'], zh=it['zh'], group=it.get('group') or '未分类',
                  hab=it.get('habitat') or 'land', ma=it['ma'],
                  ref=it['ref'], src='lib', cur=bool(it.get('curated')),
                  p=it.get('p'), bm=it.get('bm'), taxa=it.get('taxa_zh'))
             for it in lit['items'] if it['kind'] == 'biota']
    assert len(items) == 163, '库里的 biota 条数变了：%d' % len(items)
    assert sum(1 for x in items if x['cur']) == 7, '策展并入的 7 条没齐'
    return items


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    quiet = '--quiet' in sys.argv
    reg = json.load(open(REG, encoding='utf-8'))
    items = load_items()
    # 帧的时刻必须与区表一致，否则下面的帧下标会整体错位（区表 34 帧）
    assert TG.FRAMES == [f['ma'] for f in reg['frames']], '帧表与区表不一致'

    # ── 逐帧算一次几何（区下标栅格），34 帧约 20 秒 ──
    grid, landm, regs_of, rid_of = {}, {}, {}, {}
    for fi, fr in enumerate(reg['frames']):
        regs, info = BR.frame_regions(fi)
        # `frame_regions` 返回的区没有 id（id 是区表发的），只能靠格集对齐：
        # 两边逐区比 `_cset`，全等才敢用同一个下标（build_regions 返回前排过序，
        # 顺序本来就该一致；不一致说明有东西被改了，宁可崩）。
        for a, b in zip(regs, fr['regions']):
            assert a['_cset'] == {tuple(k) for k in b['keys']}, \
                '%d Ma 区序与区表不一致：%s' % (fr['ma'], b['id'])
        rid_of[fi] = [r['id'] for r in fr['regions']]
        grid[fi] = ridx_of(fr, regs, info)
        landm[fi] = BR.land_mask(fr['ma'])
        regs_of[fi] = regs
        if not quiet:
            print('  %4d Ma  区 %2d  格 %3d  已算' % (fr['ma'], len(regs),
                                                    info['ncells']))

    out_items, frames = [], []
    frames = [dict(ma=fr['ma'], reg={}, sea=[], void=[], shelf=[])
              for fr in reg['frames']]
    how_n = Counter()
    for i, it in enumerate(items):
        lon0, lat0 = it['ref']
        hab = it['hab']          # load_items 已经统一成 'land' / 'marine'
        at = []
        for fi, t, exact in frames_in(it['ma']):
            plon, plat, _pid = MC.to_map(lon0, lat0, float(t))
            if plon is None:
                continue
            plon = ((plon + 180) % 360) - 180
            # 像素 (r, c) 覆盖 lon∈[c−180, c−179]、lat∈[90−r−1, 90−r]
            # （见 make_region_map.rings_of 的四条边），所以要 **floor** 不要 round。
            # 第一版用 round：落在半格以北/以东的产地会取到隔壁那一像素，
            # 边界附近就归错区——20 条落点被判"画在自己区外面"全出自这里。
            row = int(math.floor(90 - plat))
            col = int(math.floor((plon + 180) % 360)) % 360
            if not (0 <= row < 181):
                continue
            F = frames[fi]
            if hab == 'marine':
                # 海生：不进区。位置照记，地图上画在海里。
                F['sea'].append([i, round(plon, 1), round(plat, 1)])
                at.append([t, '海域', 'sea', 0, round(plon, 1), round(plat, 1)])
                how_n['sea'] += 1
                continue
            ri = int(grid[fi][row, col])
            if ri < 0:
                # 落点不在任何区里：可能压在海/无格陆地上。就近归区，记距离。
                ri, d = nearest_region(regs_of[fi], plon, plat)
                if ri is None:
                    # 超过半径就不归区。用"这块地画成什么"给个准确的分类：
                    # 掩膜上是陆 → 无格陆地（void）；是海 → 陆架（shelf）。
                    # 两者都只记位置、不记区，地图上画成空心圈。
                    how = 'void' if landm[fi][row, col] else 'shelf'
                    F[how].append([i, round(plon, 1), round(plat, 1)])
                    at.append([t, '', how, 0, round(plon, 1), round(plat, 1)])
                    how_n[how] += 1
                    continue
                km = int(round(d * 111.19))
                how = 'near'
                how_n['near'] += 1
            else:
                km = 0
                how = 'in'
                how_n['in'] += 1
            rid = rid_of[fi][ri]
            # 落点坐标一起记：地图要按它打点，卡片要按它做自证（点必须在环里）
            F['reg'].setdefault(rid, []).append(
                [i, how, km, round(plon, 1), round(plat, 1)])
            at.append([t, rid, how, km, round(plon, 1), round(plat, 1),
                       0 if exact else 1])
        o = dict(id=it['id'], zh=it['zh'], group=it['group'], hab=hab,
                 ma=it['ma'], at=at, src=it['src'])
        if it['cur']:
            # 策展表自带降水与植被，卡片上照样给一行（不进 benv：benv 是
            # habitat_check 判过的，混进来自相矛盾）。cur=1 让地图能标「策展」。
            o['p'], o['bm'], o['taxa'] = it['p'], it['bm'], it['taxa']
            o['cur'] = 1
        out_items.append(o)

    # at 的末位是 exact 标记（区间窄于一帧时为 0），去掉省字节；
    # 坐标留在第 5、6 位——地图的落点画在那里，卡片不重新算投影。
    for o in out_items:
        o['at'] = [[a[0], a[1], a[2], a[3], a[4], a[5]]
                   + ([1] if len(a) > 6 and a[6] else []) for a in o['at']]

    placed = sum(1 for o in out_items if o['at'])
    noat = [o['zh'] for o in out_items if not o['at']]
    # 陆生但一条区都没归进的（只落在 shelf/void）——不当作错误，但要列出来：
    # 这是「地图在这里没画出陆」的地方，正是玩家会问的那几个点。
    land_bad = [o['zh'] for o in out_items
                if o['hab'] == 'land' and not any(a[1] and a[1] != '海域'
                                                  for a in o['at'])]
    nland = sum(1 for o in out_items if o['hab'] == 'land')
    nsea = len(out_items) - nland
    # 区里出现过几「条」（同一帧同一区只算一次）
    ncell = sum(len(v) for F in frames for v in F['reg'].values())
    kmax = max([a[3] for o in out_items for a in o['at']] or [0])

    ncur = sum(1 for o in out_items if o.get('cur'))
    print('\n生物群 %d 条（其中 %d 条由策展表补引文并入；陆生 %d / 海生 %d）；'
          '落到 %d 条'
          % (len(out_items), ncur, nland, nsea, placed))
    print('  in 命中像素 %d · near 就近归区 %d · sea 海域 %d · '
          'shelf 陆架没归区 %d · void 无格陆地 %d'
          % (how_n['in'], how_n['near'], how_n['sea'], how_n['shelf'],
             how_n['void']))
    print('  区内条目合计 %d（一帧一区一条，同一条跨几帧算几条）；'
          '就近归区最远 %d km' % (ncell, kmax))
    if noat:
        print('  ! 一帧都没落到的：%s' % '、'.join(noat))
    if land_bad:
        print('  · 陆生但没归进任何区（只落在陆架/无格陆地上）：%d 条\n    %s'
              % (len(land_bad), '、'.join(land_bad)))
    assert not noat, '有生物群一帧都没落到：%s' % noat

    # 分布：每条生物群跨几个区（用户要的「同一个生物群可能占几个区」）
    nreg = Counter()
    for o in out_items:
        nreg[len({a[1] for a in o['at'] if a[1] and a[1] != '海域'})] += 1
    print('  一条生物群占的区数：' + '  '.join(
        '%d 区 %d 条' % (k, nreg[k]) for k in sorted(nreg)))

    d = dict(
        _doc='资料库（lit_db_v2.json 里全部 159 条 biota；其中 7 条由策展表补引文并入）'
             '在区表 34 帧上的落点。'
             'at = [时刻, 区号, 归属方式(in 命中像素 / near 就近≤2.5° / sea 海域'
             ' / shelf 陆架 / void 无格陆地), 距最近区 km, 落点经度, 落点纬度,'
             ' (区间窄于一帧时才有 1 —— 取的是最近帧)]。'
             'frames[fi].reg 是「区号 → [[条目, 方式, 距离], …]」，与 region_map'
             ' 的帧序一致。',
        version=reg.get('version'),
        counts=dict(biota=len(out_items), land=nland, marine=nsea,
                    curated=ncur, placed=placed, rows=ncell,
                    **{k: how_n[k] for k in ('in', 'near', 'sea', 'off')}),
        items=out_items, frames=frames)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(d, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False,
              separators=(',', ':'))
    print('→ %s（%.0f KB）' % (OUT, os.path.getsize(OUT) / 1024))


if __name__ == '__main__':
    main()
