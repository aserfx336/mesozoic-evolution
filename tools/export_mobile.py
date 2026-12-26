# -*- coding: utf-8 -*-
"""把世界模型导出成手机端数据包。

为什么要单独一个导出器，而不是直接用 data/ecosystem_v114.json：
  那个文件 1.66 MB、每格 40 个字段，其中一半是**校验用的中间量**
  （src/shadow/flood/barrier/relief/pet/bioT/S/rain/prov/belt/shore…），
  游戏运行时一个都不需要。它们是给对账和页面用的。

这里只留 12 个：
  片号、地体、块、纬带、纬度、年均温、年降水、AI、旱月数、最冷月、
  生物群编号、面积。

体积：1668 格 × 12 字段 ≈ **208 KB**（JSON，未压缩）。
      一张 1024×1024 的 PNG 是 1–3 MB，所以这一层不是瓶颈。

**这一版不产出地图多边形。** 模型的块只有「纬度 + 一维离岸距离 + 面积」，
没有经度。要画地图必须另取古经纬度——`data/paleo_blocks_v113.json` 里
每块 11 片的 lon/lat 就是干这个的（见 map_points()）。

用法：
  python tools/export_mobile.py            # 写 data/world_mobile_v1.json
  python tools/export_mobile.py --check    # 只报体积与格子数
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import ecosystem as E          # noqa: E402
import geocoord as C           # noqa: E402
import world_model as G        # noqa: E402

OUT = os.path.join(ROOT, 'data', 'world_mobile_v1.json')
PALEO = os.path.join(ROOT, 'data', 'paleo_blocks_v113.json')

# 生物群 → 编号。字符串在 JSON 里占 6–12 字节，编号占 1–2 字节，
# 1668 格摊下来差 10 KB 左右，顺手做了。
# v2.167：**不再自己抄一份**。以前这里手写一遍，与 ecosystem.BIOME_ORDER
# 各存一份——加一个 biome 忘了同步，页面就会把编号错位（地图颜色全错一格，
# 而且不报错）。现在直接引用。
BIOMES = list(E.BIOME_ORDER)
BAND = {'北': 0, '中': 1, '南': 2}


def build():
    """扁平数组而不是对象数组。

    1668 个 {"s":3,"t":"schi",…} 的对象，键名重复 1668 次；
    换成「列式」——每列一个数组——键名只出现 12 次。
    """
    cs = []
    for si in range(len(E.SLICES)):
        cs.extend(E.cells(si))
    terr = {t[0]: i for i, t in enumerate(G.TERRANES)}
    blk = {bb[0]: i for i, (_, bb) in enumerate(G.BL)}
    biome = {b: i for i, b in enumerate(BIOMES)}

    LON = C.block_lon()
    col = {k: [] for k in ('SI', 'TI', 'BI', 'BD', 'LAT', 'LON', 'T', 'P', 'AI',
                           'DRY', 'TCOLD', 'BM', 'AREA')}
    for c in cs:
        col['SI'].append(c['slice'])
        col['TI'].append(terr[c['terrane']])
        col['BI'].append(blk[c['block']])
        col['BD'].append(BAND[c['band']])
        col['LAT'].append(round(c['lat'] * 10))          # 0.1°
        col['LON'].append(round(LON[c['block']][c['slice']] * 10))
        col['T'].append(round(c['T'] * 10))              # 0.1 °C
        col['P'].append(int(round(c['P'])))              # mm
        col['AI'].append(round(c['ai'] * 100))           # 0.01
        col['DRY'].append(int(c['dry']))
        col['TCOLD'].append(round(c['Tcold'] * 10))
        col['BM'].append(biome[c['biome']])
        col['AREA'].append(round(c['area'] / 1e4))       # 0.01 Mkm²
    return {
        '_doc': '手机端世界数据包。列式；定点：LAT/T/TCOLD ×10、AI ×100、'
                'AREA ×10000 km²。LON/LAT 是块中心（LAT 来自 ANCHOR、LON 来自 geocoord），'
                '画图用；气候不吃经纬度。生成器 tools/export_mobile.py',
        '_version': 'v2.115',
        'slices': [s.ma for s in E.SLICES],
        'terranes': [t[1] for t in G.TERRANES],
        'blocks': ['%s.%s' % (t, b[1]) for t, b in G.BL],
        'bands': ['北', '中', '南'],
        'biomes': BIOMES,
        'n': len(col['SI']),
        'cols': col,
    }


def map_points():
    """地图层要的：每块 11 片的古经纬度 + 面积。

    模型本身没有经度（块只有「纬度 + 离岸距离」），所以地图必须另取。
    这里读 GPlates 缓存里已经存好的 lon/lat——那是外部量，不是新算的。
    返回 {block: {'lon': [...], 'lat': [...], 'area': km², 'name': ...}}，
    缺失的块（该模型无覆盖）给 None，调用方要跳过。
    """
    # v2.117：经度走 geocoord.block_lon()（逐块 GPlates + 载体平移 + 端点不平滑），
    # 不再直接读原始缓存——原始缓存里 vero 的 228–183 是 999.99 的残值，
    # 东亚六块也没有块级点。
    L = C.block_lon()
    out = {}
    for tid, b in G.BL:
        bid = b[0]
        out[bid] = {
            'name': b[1], 'terrane': tid, 'area': b[2] * dict(
                (t[0], t[2]) for t in G.TERRANES)[tid],
            'lon': L.get(bid),
            'lat': [round(G.block_lat(tid, bid, si), 2)
                    for si in range(len(G.SLICES))],
        }
    return out


def stat():
    d = build()
    s = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
    kb = len(s.encode('utf-8')) / 1024.0
    print('格数 %d（%d 片 × 平均 %.1f 格）· 字段 %d · %.0f KB'
          % (d['n'], len(d['slices']), d['n'] / len(d['slices']),
             len(d['cols']), kb))
    mp = map_points()
    have = [b for b in mp if mp[b]['lon'] and mp[b]['lon'][0] is not None]
    print('地图层：%d / %d 块有古经纬度（缺的是 GPlates 无覆盖的，如 jp/vero）'
          % (len(have), len(mp)))
    print('地图层的字节量：%d 块 × %d 片 × 2 个 float ≈ %.0f KB（Float32）'
          % (len(have), len(d['slices']), len(have) * len(d['slices']) * 2 * 4 / 1024.0))
    return d


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = stat()
    if '--check' not in sys.argv:
        json.dump(d, open(OUT, 'w', encoding='utf-8'),
                  ensure_ascii=False, separators=(',', ':'))
        print('已写入 %s（%.0f KB）'
              % (OUT, os.path.getsize(OUT) / 1024.0))


if __name__ == '__main__':
    main()
