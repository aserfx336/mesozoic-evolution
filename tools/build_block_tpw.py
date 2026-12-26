# -*- coding: utf-8 -*-
"""把真极移叠到块表上，生成 data/block_tpw_v1.json。

为什么单独一张表：真极移是**全局**的，块和岸线必须一起转。岸线/ DEM 在
`build_ea_shift.py` 与 `pack_seaway.py` 里已经转了；块表在 geocoord 与
world_model 里是两套函数各算一半（经度、纬度），互相不知道对方的另一半，
没法就地做旋转。所以先算成一张表，两边都优先读它。

角度不是从论文直接抄的（论文的 12° 是华北的**古纬度变化量**，不是球面转角），
而是解一个 θ：绕 (±) 轴转多少度，能让华北落到日程上的纬度。

用法：
    python tools/build_block_tpw.py
"""

import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import rotlib as RL                 # noqa: E402
import world_model as G             # noqa: E402
import geocoord as C                # noqa: E402
from build_ea_shift import TPW_AXIS, tpw_lat, theta_at, vert_angle  # noqa: E402

OUT = os.path.join(ROOT, 'data', 'block_tpw_v1.json')
NORTH = ['ordos', 'yanliao', 'jiao']
SOUTH = ['sich', 'xia', 'you']


def main():
    # 必须先摘掉上一次的真极移表：本函数读的是 block_lon/block_lat，
    # 它们会优先返回 TPWTAB。不摘就等于把真极移叠了第二遍
    #（实测 85 Ma 的华北从 45.1° 掉到 32.3°）。
    G.TPWTAB = {}
    LON = C.block_lon()
    times = [s.ma for s in G.SLICES]
    out = {}
    print('%-6s %8s %8s %8s %8s' % ('Ma', 'θ°', 'Δlat 日程', '华北 前', '华北 后'))
    thetas = {}
    if not G.RIGID:
        # v2.159：没有刚体表（纯模型模式）时，真极移日程失去锚点
        # （θ 本来是按华北的纬度变化解的），整张表直接取模型原值。
        for si, ma in enumerate(times):
            for tid, blocks in G.BLOCKS.items():
                for b in blocks:
                    bid = b[0]
                    lo = LON[bid][si]
                    if lo is None:
                        continue
                    e = out.setdefault(bid, {'lon': [None] * len(times),
                                             'lat': [None] * len(times)})
                    e['lon'][si] = round(lo, 3)
                    e['lat'][si] = round(G.block_lat(tid, bid, si), 3)
        json.dump({'_doc': '块表（纯 M16，无补丁）。', 'blocks': out},
                  open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
        print('纯模型模式：%d 块（无真极移、无方位角）' % len(out))
        return
    for si, ma in enumerate(times):
        bs = [b[1][0] for b in G.BL if b[0] == 'nchi']
        c = sum(RL.vec(LON[b][si], G.block_lat('nchi', b, si))
                for b in bs if LON[b][si] is not None)
        c /= np.linalg.norm(c)
        base = RL.lonlat(c)[1]
        # 与岸线用同一个 θ：都由 build_ea_shift.theta_at 给，
        # 否则岸线转一档、块转另一档，又成错位。
        theta = theta_at(ma)
        M = RL.axis_angle(TPW_AXIS, theta)

        # 方位角：华北三块绕自身质心逆时针转，华南三块顺时针。轴过质心，
        # 所以两块的相对距离不变（v2.141 量的「195 后 0 位移」仍然成立），
        # 变的只是朝向——Uno et al. 2003 的那 12°–32°，取中值 22° 分给两块。
        Mv = {}
        for tag, ids in (('north', NORTH), ('schi', SOUTH)):
            cc = sum(RL.vec(LON[b][si], G.block_lat('nchi' if tag == 'north' else 'schi', b, si))
                     for b in ids if LON[b][si] is not None)
            cc = cc / np.linalg.norm(cc)
            Mv[tag] = RL.axis_angle(cc, vert_angle(ma, 'north' if tag == 'north' else 'south'))
        thetas[str(ma)] = round(theta, 4)
        after = RL.lonlat(M @ c)[1]
        print('%-6d %8.3f %8.2f %8.2f %8.2f'
              % (ma, theta, tpw_lat(ma), base, after))

        for tid, blocks in G.BLOCKS.items():
            for b in blocks:
                bid = b[0]
                lo = LON[bid][si]
                if lo is None:
                    continue
                p = M @ RL.vec(lo, G.block_lat(tid, bid, si))
                if tid in ('nchi', 'schi'):
                    p = Mv['north' if tid == 'nchi' else 'schi'] @ p
                lo2, la2 = RL.lonlat(p)
                e = out.setdefault(bid, {'lon': [None] * len(times),
                                         'lat': [None] * len(times)})
                e['lon'][si] = round(lo2, 3)
                e['lat'][si] = round(la2, 3)

    json.dump({'_doc': '块表 + 真极移（R_tpw 由 build_ea_shift 的日程与轴解出）。'
                       'geocoord.block_lon 与 world_model.block_lat 优先读它。',
               'axis_lonlat': [11.0, 0.0], 'theta': thetas,
               'blocks': out},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    print('\n→ %s（%.0f KB，%d 块）'
          % (OUT, os.path.getsize(OUT) / 1024.0, len(out)))


if __name__ == '__main__':
    main()
