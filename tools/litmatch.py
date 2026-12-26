# -*- coding: utf-8 -*-
"""文献点 → 生境格：**按块匹配**，不按"最近的一格"。

为什么需要这个模块
──────────────────
古经度没有独立观测（v2.138 六模型对照已确认：同一参考系内仍差 10.9°，
因为磁倾角只给纬度、磁偏角只给方位）。所以"把现代坐标转到古地图、
取最近的一格"在**经度方向上是任意的**：

  Morrison 组（108°W / 41°N）转到 152 Ma 落在 63°W，
  最近的一格是科迪勒拉海岸（d0 = 220 km），气候算出来 1082 mm。
  可 Morrison 是西部内陆的前陆盆地，离海 1 000 km。
  v2.149 的六条降水失败里，至少两条是这个错，不是模型错。

做法：文献条目带 `blocks=['wint_s']`，就在这一片里取该块的格；
没有提示时才退回"最近的一格"，并标注 how='nearest'（判读时要打折）。

块可能有 2 格（陆表海把一块切成两片），这时取离 ref 更近的那一格。
"""

import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import mapcoord as MC       # noqa: E402
import world_model as G     # noqa: E402

MOB = os.path.join(ROOT, 'data', 'world_mobile_v1.json')

_CACHE = {}


def tables():
    """读手机包，建 (切片 → 格下标) 与 (格 → 块号) 两个索引。"""
    if _CACHE:
        return _CACHE
    d = json.load(open(MOB, encoding='utf-8'))
    c = d['cols']
    # BI 是 G.BL 的下标；G.BL[i] = (地体名, 块元组)，块号在 [1][0]
    blk = {i: G.BL[i][1][0] for i in range(len(G.BL))}
    by_si = {}
    for i in range(d['n']):
        by_si.setdefault(c['SI'][i], []).append(i)
    _CACHE.update(d=d, c=c, blk=blk, by_si=by_si,
                  slices=d['slices'], n=d['n'])
    return _CACHE


def gcd(lon1, lat1, lon2, lat2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(((lon2 - lon1 + 180) % 360) - 180)
    c = (math.sin(p1) * math.sin(p2)
         + math.cos(p1) * math.cos(p2) * math.cos(dl))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def to_map(lon, lat, ma):
    """现代经纬度 → 我们地图上的经纬度（PALEOMAP → ΔR → 真极移）。"""
    try:
        plon, plat, _pid = MC.to_map(lon, lat, float(ma))
        return plon, plat
    except Exception:
        return None, None


def pick(it, si, maxdeg=8.0, maxdeg_block=18.0):
    """给文献条目与切片下标，返回 (格下标, 角距, 匹配方式, 地块号)。

    how='block'      按 blocks 提示命中（可信）；块本身很大，允许偏 18°
    how='block-far'  命中了块，但那一格离文献点 > 18°——这个块装不下那地方，
                     不当成"模型判错"（Sverdrup 在 76°N，北美块最高只到 51°N）
    how='nearest'    没有块提示，退回最近一格（经度任意，判读要打折）
    how=None         找不到
    """
    T = tables()
    c = T['c']
    pool = T['by_si'].get(si, [])
    if not pool:
        return None, None, None, None
    ma = T['slices'][si]
    plon, plat = to_map(it['ref'][0], it['ref'][1], ma)
    if plon is None:
        return None, None, None, None

    want = set(it.get('blocks') or [])
    if want:
        cand = [i for i in pool if T['blk'].get(c['BI'][i]) in want]
        if cand:
            bi = min(cand, key=lambda i: gcd(plon, plat,
                                             c['LON'][i] / 10.0, c['LAT'][i] / 10.0))
            dd = gcd(plon, plat, c['LON'][bi] / 10.0, c['LAT'][bi] / 10.0)
            # 块提示命中了，但那一格离文献点**很远**（> maxdeg）：说明这个块
            # 装不下文献点描述的那片地方（Sverdrup 盆地在 76°N，我们的北美
            # 块最高只到 51°N；横贯南极跨 16°，一格代表不了）。
            # 这种情况要单独标出来，不能当成"模型判错了"——判的不是同一个点。
            how = 'block' if dd <= maxdeg_block else 'block-far'
            return bi, dd, how, T['blk'].get(c['BI'][bi])
    bi = min(pool, key=lambda i: gcd(plon, plat, c['LON'][i] / 10.0, c['LAT'][i] / 10.0))
    dd = gcd(plon, plat, c['LON'][bi] / 10.0, c['LAT'][bi] / 10.0)
    if dd > maxdeg:
        return None, dd, None, None
    return bi, dd, 'nearest', T['blk'].get(c['BI'][bi])


def slice_for(ma, tol=8.0):
    """最近的切片下标；超出 tol 返回 None（文献落在两片中间时宁可不判）。"""
    T = tables()
    S = T['slices']
    si = min(range(len(S)), key=lambda i: abs(S[i] - ma))
    return si if abs(S[si] - ma) <= tol else None
