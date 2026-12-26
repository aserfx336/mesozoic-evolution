# -*- coding: utf-8 -*-
"""时间网格：把 11 个「气候锚点」铺到 33 个「5 Myr 关键帧」上。

三类量的分辨率先前不一样
------------------------
  · 岸线、陆表海、块旋转：逐 5 Myr 算的（几何本来就细）
  · 气候输入（Teq/Tpole/季风/海平面/CO₂/年较差）：11 个手定锚点
  · 块纬度/经度、山高、破碎度、走廊宽度：11 片，且**取最近的锚点**

第三条是最贵的一条：193 Ma 用的是 201 Ma 的块纬度（厄布尔差 4.3°），
208 Ma 用 215 Ma 的（阿巴拉契亚差 3.8°）。它不改画法，改的是**气候**——
格坐在哪个纬度上，决定温度、干月数、biome，进而决定它属于哪个区。

现在对齐
--------
  时间轴   = 34 帧（228, 223, …, 68, 66）。33 步 × 5 Myr + 末步 2 Myr。
             末步短不短不是问题：滑块按年代定位，66 就站在 1.2% 的位置上。
  气候     = 11 个锚点上的实测/文献值，帧落在锚点之间就**线性插值**。
             插的是模型的输入，输出仍由同一套式子算。锚点处逐字段复现原值。
  几何     = `world_model.set_phase(i0, i1, t)`：块纬度、走廊宽度、山高、
             破碎度在锚点之间插值；经度走 `geocoord.lon_between`（短弧）。
             不设相位时行为与旧版逐位一致——`timegrid` 的自测会比对 `lat`、
             `area` 这些字段，插值不能改动锚点本身的值。

什么不插
--------
「这块地被陆表海劈成几段」是分类，两片之间没有中间值；更实际的原因：
格的数量与顺序必须与 `E.cells(anchor)` 一致，逐片气候表（mobile 表）只按
锚点存，格号错一位，「这一格多湿」就整体错位，而且错得看不出来。
所以 `ecosystem.cells()` 里 `piece_of` 是在相位清零的状态下算的。

`cells()` 的做法是「把锚点那片临时换成一个插值出来的 Slice、设好相位，
调 E.cells，再都换回去」——不复制那份 200 行的模型，复制一份就意味着
以后改模型要改两处，而两处一定会走散（v2.157 的双份 SLICES 表就是教训）。
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import ecosystem as E            # noqa: E402

# 几何帧：与 data/coast_morph_v2.json 的 times 完全一致。改这里之前先看那张表。
# 34 帧：33 步 × 5 Myr（228 → 68），末步 2 Myr（68 → 66）。
#
# 中间试过删掉 66 凑成严格等差，理由是"轴上最后一步会短一截"。那个理由
# 只在滑块**按序号等距**时成立——序号等距，2 Myr 就会被画成和 5 Myr 一样宽，
# 那才是轴在说谎。现在滑块按**年代**定位（`min=0 max=162`，值 = 228−ma），
# 66 自然站在它该在的位置：轴上最后 1.2% 的位置。等差不再是轴的义务，
# 只是数据的属性。
#
# 66 保留还有实质理由：K–Pg 是这套时间轴唯一一个"世界在这一刻换了"的
# 界线（非鸟恐龙、菊石、翼龙都在这里消失）。把它当刻度线而不是一帧，
# 等于让玩家看不到界线两侧的差别。
FRAMES = [228, 223, 218, 213, 208, 203, 198, 193, 188, 183, 178, 173, 168, 163,
          158, 153, 148, 143, 138, 133, 128, 123, 118, 113, 108, 103, 98, 93,
          88, 83, 78, 73, 68, 66]
NF = len(FRAMES)
ANCH_MA = [s.ma for s in E.SLICES]

_CACHE = {}


def _bracket(ma):
    """ma 落在哪两个锚点之间：返回 (i0, i1, t)，t∈[0,1]。"""
    if ma >= ANCH_MA[0]:
        return 0, 0, 0.0
    if ma <= ANCH_MA[-1]:
        return len(ANCH_MA) - 1, len(ANCH_MA) - 1, 0.0
    for i in range(len(ANCH_MA) - 1):
        a, b = ANCH_MA[i], ANCH_MA[i + 1]
        if b <= ma <= a:
            return i, i + 1, (a - ma) / float(a - b)
    return len(ANCH_MA) - 1, len(ANCH_MA) - 1, 0.0


def anchor_of(fi):
    """这一帧的气候取哪个锚点（最近的）。"""
    return min(range(len(ANCH_MA)), key=lambda i: abs(ANCH_MA[i] - FRAMES[fi]))


def slice_at(ma):
    """按 ma 插值出一个 Slice（只用模型的输入参数）。"""
    i0, i1, t = _bracket(ma)
    a, b = E.SLICES[i0], E.SLICES[i1]
    lerp = lambda x, y: x + (y - x) * t
    name = a.name if t < 1e-9 or i0 == i1 else '%s→%s' % (a.name, b.name)
    note = a.note if t < 1e-9 else ('插值 %.0f%%：%s ｜ %s' % (100 * t, a.note, b.note))
    return E.Slice(ma, name, lerp(a.Teq, b.Teq), lerp(a.Tpole, b.Tpole),
                   lerp(a.mon, b.mon), lerp(a.sl, b.sl), lerp(a.co2, b.co2),
                   lerp(a.seas, b.seas), note)


def phase_of(fi):
    """这一帧处在哪两片之间：(i0, i1, t)。锚点上是 (a, a, 0)。

    这是**几何**的插值位置，与 `slice_at` 的气候插值共用同一对括号——
    两套插值必须同一时间点，否则「气候按 193 Ma 算、块位置按 201 Ma 放」，
    算出来的降水落在一块 193 Ma 时并不存在的位置上。
    """
    return _bracket(FRAMES[int(fi)])


def cells(fi):
    """这一帧的生境格。与 `E.cells(anchor_of(fi))` **同序同数量**。

    同序是硬要求：区表里的 `cells_ix` 就是这套下标，换成另一套顺序，
    「这一格属于哪个区」会全错，而且错得看不出来。
    """
    fi = int(fi)
    if fi in _CACHE:
        return _CACHE[fi]
    anc = anchor_of(fi)
    ma = FRAMES[fi]
    keep = E.SLICES[anc]
    E.SLICES[anc] = slice_at(ma)
    i0, i1, t = phase_of(fi)
    old_ph = E.GEO.set_phase(i0, i1, t)
    try:
        cs = E.cells(anc)
    finally:
        E.SLICES[anc] = keep
        E.GEO.set_phase(None, None, 0.0) if old_ph is None else E.GEO.set_phase(*old_ph)
    for c in cs:
        c['slice'] = fi
        c['ma'] = ma
    _CACHE[fi] = cs
    return cs


def frame_of(ma):
    """时刻 → 帧下标（最近的一帧）。"""
    return min(range(NF), key=lambda i: abs(FRAMES[i] - ma))


def stats():
    out = []
    for fi, ma in enumerate(FRAMES):
        i0, i1, t = _bracket(ma)
        out.append((ma, anchor_of(fi), ANCH_MA[i0], ANCH_MA[i1], round(t, 3)))
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print('%d 帧（%.0f–%.0f Ma）' % (NF, FRAMES[0], FRAMES[-1]))
    print('%4s %6s %6s %6s %6s' % ('Ma', '锚点', '左', '右', 't'))
    for ma, a, i0, i1, t in stats():
        print('%4d %6d %6d %6d %6.3f' % (ma, a, i0, i1, t))
    # 锚点处必须**逐字段相同**（插值权重为 0），否则说明这套机制在改数据
    bad = []
    for ma in ANCH_MA:
        fi = FRAMES.index(ma) if ma in FRAMES else None
        if fi is None:
            continue
        a = cells(fi)
        b = E.cells(E.SI[ma])
        for x, y in zip(a, b):
            for k in ('T', 'P', 'ai', 'biome', 'belt', 'area', 'lat'):
                if x[k] != y[k]:
                    bad.append((ma, k, x[k], y[k]))
                    break
    print('锚点复现：%s' % ('全部一致' if not bad else bad[:5]))
