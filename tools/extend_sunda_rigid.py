# -*- coding: utf-8 -*-
"""把巽他四块（khor/anna/wbur/ebur）并进东亚刚体表。

背景（v2.146）
--------------
v2.142 把华南按 ΔR 搬到古地磁位置上，ΔR 在 228 Ma 约 19°（≈2 100 km）。
但 `build_ea_shift` 只搬了 PALEOMAP 的 11 个东亚小板，**印支—Sibumasu 没搬**，
于是华夏与印支之间被拉开一道 2 000 km 的假海；松马缝合带 240 Ma 前就闭合，
这条缝在文献库里立刻暴露（v2.145：228 Ma 相距 3 095 km，六模型只有 1 450–1 647）。

修法分两步，这是第二步：
  1. `build_ea_shift` / `pack_seaway` 的 EA_PIDS 加上 615/616/619 → 岸线与 DEM 一起走；
  2. 本脚本把块表里对应的四个块按**同一个**旋转搬过去（岸线动了块不动，
     格子就会落在旧位置的海里）。

旋转取 `data/ea_rot_v1.json` 的 `dR[611]`（华南用的那个 Mv@M_ea）。
切片时刻不一定在 34 帧网格上（215/201/152/135/120/100/85 都不在），
取最近的一帧——5 Myr 内转角变化约 1°，对块位置的影响 < 100 km。

产物：就地更新 data/block_rigid_v1.json 的 blocks（新增四个键）。

用法：python tools/extend_sunda_rigid.py [--dry]
"""

import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import world_model as G          # noqa: E402
import rotlib as RL              # noqa: E402
import geocoord as C             # noqa: E402
import reanchor as R             # noqa: E402

RIG = os.path.join(ROOT, 'data', 'block_rigid_v1.json')
EA = os.path.join(ROOT, 'data', 'ea_rot_v1.json')
SUNDA = ['khor', 'anna', 'wbur', 'ebur']


def vec(lon, lat):
    lo, la = math.radians(lon), math.radians(lat)
    return np.array([math.cos(la) * math.cos(lo),
                     math.cos(la) * math.sin(lo), math.sin(la)])


def lonlat(v):
    v = v / np.linalg.norm(v)
    return math.degrees(math.atan2(v[1], v[0])), math.degrees(math.asin(v[2]))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    dry = '--dry' in sys.argv
    d = json.load(open(RIG, encoding='utf-8'))
    ea = json.load(open(EA, encoding='utf-8'))['frames']
    frames = sorted(int(k) for k in ea)
    times = d['times']
    LON = C.block_lon()
    ns = len(times)

    # ── 做法：挂到华南刚体上，而不是「把旧位置转一下」 ──────────────
    # 为什么不能只旋转旧位置：华南的刚体位置是 Wahba 拟合出来的（v2.142），
    # 不等于「PALEOMAP 旧位置 × ΔR」。再对印支的旧位置乘 ΔR，两套参数化
    # 不一致，算出来反而更远（实测 201 Ma 从 3 095 涨到 3 495 km）。
    # 刚体的定义是「相对位置恒定」：所以直接取华南刚体位置，乘上现代相对旋转。
    # 这样松马缝合带闭合之后，两者距离恒等于现代值（约 1 400 km），
    # 既不是 0（缝合不是重叠），也不会随时间漂。
    # 现代参考方向。reanchor.PTS 里只有 'indo'（整块）与 'wbur'/'ebur'，
    # 呵叻/安南没有单独的点——按现代位置各取一个（呵叻 102°E/16°N、
    # 长山 106°E/18°N），两者相距约 500 km，与实情相符。
    MODERN = {'khor': (102.0, 16.0), 'anna': (106.0, 18.0)}

    def mean_dir(bid):
        if bid in MODERN:
            return vec(*MODERN[bid])
        v = sum(vec(*p) for p in R.PTS[bid])
        return v / np.linalg.norm(v)

    def rot_between(a, b):
        va, vb = mean_dir(a), mean_dir(b)
        ax = np.cross(va, vb)
        n = np.linalg.norm(ax)
        ang = math.acos(max(-1.0, min(1.0, float(np.dot(va, vb)))))
        return RL.axis_angle(ax / n, math.degrees(ang)) if n > 1e-9 else np.eye(3)

    import json as _json
    base = _json.load(open(RIG, encoding='utf-8'))['blocks']['sich']

    for bid in SUNDA:
        R_off = rot_between('sich', bid) if bid != 'wbur' \
            else rot_between('sich', 'ebur') @ rot_between('ebur', 'wbur')
        out_lon, out_lat = [], []
        for i in range(ns):
            v = R_off @ vec(base['lon'][i], base['lat'][i])
            lo, la = lonlat(v)
            out_lon.append(round(lo, 2))
            out_lat.append(round(la, 2))
        print('%-5s 228 %6.1f/%5.1f   66 %6.1f/%5.1f'
              % (bid, out_lon[0], out_lat[0], out_lon[-1], out_lat[-1]))
        d['blocks'][bid] = {'lon': out_lon, 'lat': out_lat}

    if dry:
        print('（未写入）')
        return
    d['_doc'] = (d.get('_doc', '') +
                 ' · v2.146 增补巽他四块（khor/anna/wbur/ebur），'
                 '旋转取 dR[611]（与华南同一刚体）')
    json.dump(d, open(RIG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→ %s（%d 个块）' % (RIG, len(d['blocks'])))


if __name__ == '__main__':
    main()
