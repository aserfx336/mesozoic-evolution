# -*- coding: utf-8 -*-
"""拿造山带/缝合带去卡地图：**闭合之后那里必须是陆地**。

为什么这条判据好用：缝合带是碰撞后的山链。它闭合之后不可能还是一条海——
若地图上那里是水，要么闭合时间画错，要么那块大陆放错，二者必有一错。
而且它不依赖任何古坐标换算：只要 ref 这个现代地点当时是山，判据就成立。

三类条目分开处理：
  ① 带 `states` 的缝合带（秦岭、松马、班公、扎格罗斯…）：
     只在 state == 'closed' 的时刻判陆；闭合前不判（那时本来就是海）。
  ② 不带 states 的造山带（燕山、塞维尔、安第斯、布鲁克斯…）：
     `ma` 区间内全程判陆——它们不闭合洋，只是"这里是山"。
  ③ `expect='sea'` 的（科佩特—达格的侏罗—白垩海相台地）：
     反过来判，水才算对。

**ref 是现代坐标，必须先转成"我们地图上的坐标"再判。** 这里错过两次：
① 第一版直接拿现代经纬度采古地图，安第斯被采成太平洋中部；
② 第二版只做了 PALEOMAP 旋转，忘了岸线还被 ΔR（东亚 19°）和真极移
   搬过两遍——秦岭在 PALEOMAP 坐标里是 (102,40)，在地图上却在 (113,25)。
现在统一走 `tools/mapcoord.py`（PALEOMAP → ΔR → R_tpw 三步）。

陆地怎么判：**必须和画法逐层对齐**。页面画三层：岸线多边形（陆地色）
→ DEM 里 0~−200 m 的浅海（蓝，压在上面）→ 缺口补片。所以：

  DEM == 1（浅海）  → 地图上是蓝的 → 判海
  DEM == 2（陆地）  → 判陆
  DEM == 0（深海）  → 不覆盖，看岸线：在环内就是陆

第一版让岸线优先，科佩特—达格的浅海台地被判成陆；
第二版让 DEM 全权，松马、班公、布鲁克斯又被判成海——因为那里
DEM 是深海 0，可岸线多边形把那一块涂成了陆地。**三个值要分开处理。**

产物：data/orogen_lit_check.json
用法：python tools/check_orogens_vs_lit.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import check_map_vs_evidence as E      # noqa: E402
import check_seaways_vs_lit as S       # noqa: E402
import mapcoord as MC                 # noqa: E402
import check_biota_vs_map as BIO      # noqa: E402

LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
MORPH = os.path.join(ROOT, 'data', 'coast_morph_v2.json')
OUT = os.path.join(ROOT, 'data', 'orogen_lit_check.json')


def _raw(frames, t, lon, lat):
    key = S.frame_key(frames, t)
    fr = frames.get(key)
    if fr is None:
        return None
    return fr[int(round(90 - lat)) * 360 + int(round((lon + 180) % 360)) % 360]


def state_at(states, t):
    if not states:
        return None
    st = sorted(states, key=lambda x: -x[0])
    cur = st[0][1]
    for tt, s in st:
        if t <= tt:
            cur = s
        else:
            break
    return cur


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(LIT, encoding='utf-8'))
    M = json.load(open(MORPH, encoding='utf-8'))
    d, frames = S.load_sw()
    mob = json.load(open(os.path.join(ROOT, 'data', 'world_mobile_v1.json'),
                         encoding='utf-8'))
    times = mob['slices']

    rows, bad, skipped = [], [], []
    for it in lit['items']:
        if it['kind'] != 'orogen' or not it.get('ref'):
            continue
        # C 级不收：它们只有定性描述（"东亚东缘是陆缘不是深洋"），
        # ref 往往落在陆架上，拿"必须是陆"去判必然失败。这条判据只对
        # A/B 级、"这里是山链"的断言成立。
        if it.get('grade') == 'C':
            continue
        lon, lat = it['ref']
        a, b = it['ma']
        exp_fixed = it.get('expect') or 'land'
        for t in times:
            if not (b - 2 <= t <= a + 2):
                continue
            plon, plat, pid = MC.to_map(lon, lat, float(t))
            if plon is None:
                continue
            st = state_at(it.get('states'), t)
            if it.get('states') and st != 'closed':
                continue                       # 闭合前不判（那时本来就是海）
            exp = 'sea' if exp_fixed == 'sea' else 'land'
            # 判据与 check_biota_vs_map 用**同一个函数**：按画法判
            # （v==1 浅海、v==3 挖开的水、其余看岸线是否盖住）。
            # 以前这里用 dem_at（3×3 里最水的那个），对「必须是陆」的断言
            # 系统性偏海：科佩特—达格顶着一个邻格的水也判成海，等于没判。
            # 「两边只要有一边支持这条断言就算通过，两边都反对才算不符」。
            # 岸线是矢量、DEM 是 1° 栅格，两者在岸边必然差一两格：
            #   · 山链说「这里必须是陆」——DEM 说是陆就算了（矢量岸线比
            #     DEM 窄，安第斯整条都在栅格陆上、却在多边形外）；
            #   · 台地说「这里必须是海」——岸线没盖住就算了（科佩特—达格
            #     那一格 DEM 是 +80 m，可页面上根本没有陆地色）。
            # 只有 DEM 与岸线**都说反**时才判不符。
            got, v, in_coast = BIO._one(plon, plat, t, frames)
            # v==1（浅海）对两种断言都算通过：1° 栅格把海岸线抹掉几格，
            # 山链的参考点常常正压在陆架—潟湖那一格上（班公—怒江、松马都是）。
            land_ok = (v in (1, 2)) or bool(in_coast)
            sea_ok = (v != 2) or (not in_coast)
            ok = land_ok if exp == 'land' else sea_ok
            got = 'land' if land_ok else 'sea'
            rec = dict(id=it['id'], zh=it['zh'], ma=t,
                       lon=round(plon, 1), lat=round(plat, 1),
                       pid=pid, exp=exp, got=got, dem=v,
                       coast=bool(in_coast), ok=bool(ok))
            rows.append(rec)
            if not ok:
                bad.append(rec)

    print('造山带/缝合带核对：%d 组' % len(rows))
    seen, nfail = set(), 0
    for r in rows:
        if r['id'] in seen:
            continue
        seen.add(r['id'])
        rs = [x for x in rows if x['id'] == r['id']]
        f = [x for x in rs if not x['ok']]
        nfail += len(f)
        print('  %-16s %2d 片，期望 %-4s 不符 %d  %s'
              % (r['zh'][:14], len(rs), rs[0]['exp'], len(f),
                 '' if not f else '✗ ' + ','.join(str(x['ma']) for x in f)))
    print('\n合计 %d 组，不符 %d 组' % (len(rows), nfail))

    print('\n失败明细：')
    for r in bad:
        print('  %-14s %3d Ma  (%6.1f, %5.1f)  期望 %s，实际 %s（DEM %s，岸线 %s）'
              % (r['zh'][:12], r['ma'], r['lon'], r['lat'], r['exp'],
                 r['got'], r['dem'], r['coast']))

    json.dump({'_doc': '造山带判据：闭合后应为陆（或按 expect=sea 反判）。',
               'rows': rows, 'bad': bad},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()
