# -*- coding: utf-8 -*-
"""把四个块的坐标钉回 PALEOMAP 自己的海岸线（v2.144）。

起因：`tools/check_blocks_vs_models.py` 第一次把整张块表和六套官方模型对了一遍，
发现两处大得不像话的偏差：

  · **伊朗 / 阿富汗**：旧手调轨迹从 −28° 一路漂到 +38.5° / +42.5°（跨度 67°），
    而 PALEOMAP 自己的两块是 −18.8→+0.5 与 +18.5→+23.9（跨度 19° / 5°）。
    六套模型里五套把伊朗放在 25–31°N（66 Ma），PALEOMAP 的 0.5°N 是离群值，
    但我们的 38.5°N 比两边都离谱——那是把二叠—三叠纪的古特提斯闭合
    在侏罗—白垩纪重演了一遍（古特提斯晚三叠世就闭合了，见 Zagros 综述 2023）。

  · **印度**：旧表 66 Ma 在 −29.6°，PALEOMAP 的印度海岸线在 −25.5°，
    五套模型给 −18.8…−24.7°。偏南 5–10°，而且离它自己的海岸线 8°——
    格子会被吸附到岸上，位置却和气候纬度对不上。

为什么钉回 PALEOMAP 而不是钉到模型共识：地图上画出来的陆地是 PALEOMAP 的
海岸线。块离开海岸线 8° 以上，格子就得靠吸附，气候与落点开始打架
（v2.142 的东亚六块已经踩过一次）。所以**几何跟海岸线走**，把"模型之间
差多少"记在文档里，而不是让块自己跑到另一边。

伊朗与阿富汗在两套数据里正好是"基梅里拼贴体"的南北两半：
PALEOMAP 的 505 板停在 0°N（南侧，靠近阿拉伯），506/507 板在 24°N（北侧，
已贴欧亚）。分成两块各自跟随，比合成一条轨迹更接近地质事实。

输出：`data/block_fix_v1.json`
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import world_model as G          # noqa: E402
import geocoord as C             # noqa: E402

SRC = os.path.join(ROOT, 'data', 'paleo_blocks_paleomap.json')
OUT = os.path.join(ROOT, 'data', 'block_fix_v1.json')

# 块 → 为什么钉回
WHY = {
    'iran': '基梅里南支（PALEOMAP 505）。旧表 66 Ma 在 38.5°N，'
            '比 PALEOMAP 的 0.5°N 与五模型中位 30°N 都离谱；'
            '古特提斯晚三叠世已闭合，不该在侏罗纪重演 67° 的北漂',
    'afgh': '基梅里北支（PALEOMAP 506/507）。旧表 42.5°N，'
            'PALEOMAP 23.9°N、五模型 21–34°N；且旧表在 228 Ma 放在 −24°N，'
            '等于把已贴欧亚的块又放回冈瓦纳',
    'dec': '印度克拉通。旧表 66 Ma −29.6°，离自己的海岸线 8°、'
           '比五模型中位 −20.5° 偏南 9°；钉回后印度—拉萨距离可在 50 Ma 闭合',
    'mada': '马达加斯加。与印度同一套运动，旧表 66 Ma −33.9°，'
            'PALEOMAP −32.0°，差得不多但一起钉回保持两块贴合',
}


def main():
    P = json.load(open(SRC, encoding='utf-8'))['blocks']
    times = [s.ma for s in G.SLICES]
    out = {}
    print('%-6s %8s %8s %8s %8s' % ('块', '旧 228', '新 228', '旧 66', '新 66'))
    for bid, why in WHY.items():
        if bid not in P:
            print('  ! %s 不在 PALEOMAP 表里' % bid)
            continue
        lat = P[bid]['lat']
        lon = P[bid]['lon']
        tid = 'cimm' if bid in ('iran', 'afgh') else 'indi'
        old0 = G.block_lat(tid, bid, 0)
        old1 = G.block_lat(tid, bid, len(times) - 1)
        out[bid] = {'lon': [None if x is None else round(x, 2) for x in lon],
                    'lat': [None if x is None else round(x, 2) for x in lat],
                    'why': why}
        print('%-6s %8.1f %8.1f %8.1f %8.1f'
              % (bid, old0, lat[0], old1, lat[-1]))

    json.dump({'_doc': '把块坐标钉回 PALEOMAP 自己的海岸线。优先级低于真极移表、'
                       '高于 ANCHOR 与手调外推。生成：tools/build_block_fix.py。',
               'times': times, 'blocks': out},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n→ %s（%d 块）' % (OUT, len(out)))


if __name__ == '__main__':
    main()
