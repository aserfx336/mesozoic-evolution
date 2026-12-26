# -*- coding: utf-8 -*-
"""按**几何**重建走廊图：只问两块地隔多远，不问它们属于哪个陆块。

为什么要重建
------------
原来的 `data/corridor_v1.json`（season.build_corridor）在配对前加了一道
`land_of(a) != land_of(b) -> 跳过`。`land_of` 读的是地体（terrane），
而地体是**板块块体**，不是**这一刻连不连**：

  · 228 Ma 的盘古大陆是一整块，北美与非洲的区在图上距离 **0 km**（共享顶点），
    但 `劳亚西部·北美` 与 `冈瓦纳中部·非洲` 分属两组，走廊直接判"要过海"。
  · 反过来，两块地已经裂开、中间隔着 2000 km 的陆表海，只要仍归在同一组，
    走廊照样连通。

两头都错，而且错的方向一致：**用一个静态的归属代替一个动态的距离**。
几何本身已经把答案写好了——接壤就是 0 km，隔海就是那个宽度。所以这里
去掉归属判断，只保留距离，上限仍是 GAP_MAX（2000 km，再远谁也走不到）。

产物：data/corridor_geo.json，格式与 corridor_v1.json 相同，逐帧一份。
"""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import season as SE  # noqa: E402

SRC = os.path.join(ROOT, 'data', 'region_map_v1.json')
OUT = os.path.join(ROOT, 'data', 'corridor_geo.json')


def main():
    rmap = json.load(open(SRC, encoding='utf-8'))
    frames = rmap['frames']
    out = []
    t0 = time.time()
    for i, fr in enumerate(frames):
        # 传一个常量 land_of，等于取消归属过滤，其余（质心预筛、多边形距离、
        # GAP_MAX）完全沿用 season 的实现——距离口径必须和旧表一致，
        # 否则改的不只是"谁能过去"，连"多远算远"都一起动了。
        nb = SE.build_corridor(fr, lambda r: 'X')
        out.append(nb)
        links = sum(len(v) for v in nb.values()) // 2
        print('%3d/%d  %s Ma  %2d 区  %3d 条走廊  %5.1f s'
              % (i + 1, len(frames), fr['ma'], len(fr['regions']), links, time.time() - t0))
        sys.stdout.flush()
    # 带几何指纹：这份表和 region_map 必须同源。2026-11-15 发现它停在
    # 11-11 15:25（切区之前），34 帧里每帧都有 1–3 个区不在表里——游戏里
    # 那些区显示「没有可达邻区」。指纹不匹配时 build_play 会告警。
    json.dump(dict(fp=SE.corr_fp(rmap), frames=out),
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False,
              separators=(',', ':'))
    print('写出 %s' % OUT)


if __name__ == '__main__':
    main()
