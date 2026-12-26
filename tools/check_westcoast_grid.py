# -*- coding: utf-8 -*-
"""按现代地理网格核算「哪些现代地区被画成了水」。

思路：把**现代** 1° 网格逐点用 GPlates 重建到古坐标，再判断该古点是否落在
本帧的水域里。这样得到的结论是「现代某地 → 被画成海」，正是「逐点核」需要的方向；
反过来（古点 → 现代何地）没有可靠的逆变换。

用法：
    python312 tools/check_westcoast_grid.py 93
    python312 tools/check_westcoast_grid.py 93 --bbox -130 -60 20 60 --step 1
"""

import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon, Point, box                 # noqa: E402
from shapely.prepared import prep                                # noqa: E402

import carve_epeiric as CE                                       # noqa: E402

ROOT = CE.ROOT
CACHE = os.path.join(ROOT, 'data', '_recon_grid_cache.json')


def ringpoly(rings):
    g = None
    for ring in rings or []:
        pts = [(ring[i], ring[i + 1]) for i in range(0, len(ring) - 1, 2)]
        if len(pts) < 3:
            continue
        p = Polygon(pts)
        if not p.is_valid:
            p = p.buffer(0)
        g = p if g is None else g.union(p)
    return g


def grid(bbox, step):
    lon0, lon1, lat0, lat1 = bbox
    out = []
    la = lat0 + step / 2
    while la < lat1:
        lo = lon0 + step / 2
        while lo < lon1:
            out.append((round(lo, 3), round(la, 3)))
            lo += step
        la += step
    return out


def recon(ma, pts, chunk=180):
    key = '%g' % ma
    cache = {}
    if os.path.exists(CACHE):
        cache = json.load(open(CACHE, encoding='utf-8'))
    hit = cache.get(key) or {}
    res = [hit.get('%g,%g' % p) for p in pts]
    todo = [p for p, r in zip(pts, res) if r is None]
    if todo:
        print('  需重建 %d 点（%d 批）' % (len(todo), (len(todo) + chunk - 1) // chunk))
        for i in range(0, len(todo), chunk):
            part = todo[i:i + chunk]
            q = ','.join('%g,%g' % p for p in part)
            url = ('https://gws.gplates.org/reconstruct/reconstruct_points/'
                   '?points=%s&time=%g&model=PALEOMAP' % (q, ma))
            raw = subprocess.check_output(['curl', '-s', '-m', '120', url],
                                          stderr=subprocess.DEVNULL).decode()
            co = json.loads(raw)['coordinates']
            for p, c in zip(part, co):
                if c and c[0] is not None:
                    hit['%g,%g' % p] = [round(c[0], 3), round(c[1], 3)]
            print('    批 %d/%d' % (i // chunk + 1, (len(todo) + chunk - 1) // chunk))
        cache[key] = hit
        json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False)
    return [hit.get('%g,%g' % p) for p in pts]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ma = float(sys.argv[1]) if len(sys.argv) > 1 else 93.0
    bbox = (-130.0, -60.0, 20.0, 62.0)
    step = 1.0
    if '--bbox' in sys.argv:
        i = sys.argv.index('--bbox')
        bbox = tuple(float(x) for x in sys.argv[i + 1:i + 5])
    if '--step' in sys.argv:
        step = float(sys.argv[sys.argv.index('--step') + 1])

    rm = json.load(open(CE.RM, encoding='utf-8'))
    f = min(rm['frames'], key=lambda x: abs(x['ma'] - ma))
    sw = CE.load_sw()
    k = min(sw, key=lambda x: abs(x - f['ma']))
    W, H, buf = sw[k]
    wat = CE.water_poly(W, H, buf)
    land = CE.land_geom(f['land'])
    raw = land.intersection(wat)
    gsea = ringpoly(f.get('sea'))
    gwis = ringpoly(f.get('wis'))
    wet_all = (gsea.union(gwis) if gsea is not None and gwis is not None else
               (gsea or gwis))

    pts = grid(bbox, step)
    print('%g Ma：现代网格 %d 点（%g°）' % (f['ma'], len(pts), step))
    paleo = recon(f['ma'], pts)

    lon0, lon1, lat0, lat1 = bbox
    nl = int(round((lon1 - lon0) / step))
    na = int(round((lat1 - lat0) / step))
    # 每格统计：最终水域 / 仅 carve / 仅 wis
    stat = [[[0, 0, 0, 0] for _ in range(nl)] for _ in range(na)]
    #                 total, wet_final, wet_raw, wet_wis
    for p, pc in zip(pts, paleo):
        ix = int((p[0] - lon0) / step)
        iy = int((p[1] - lat0) / step)
        if not (0 <= ix < nl and 0 <= iy < na):
            continue
        s = stat[iy][ix]
        s[0] += 1
        if not pc:
            continue
        q = Point(pc[0], pc[1])
        if wet_all is not None and wet_all.contains(q):
            s[1] += 1
        if raw is not None and raw.contains(q):
            s[2] += 1
        if gwis is not None and gwis.contains(q):
            s[3] += 1

    print('\n现代网格的水域覆盖率（单位格 %g°×%g°）' % (step, step))
    hdr = '       '
    for ix in range(nl):
        if ix % 5 == 0:
            hdr += '%-4d' % int(lon0 + ix * step)
    print(hdr)
    for iy in range(na - 1, -1, -1):
        line = '%5.0f  ' % (lat0 + iy * step)
        for ix in range(nl):
            s = stat[iy][ix]
            if not s[0]:
                line += '   .'
                continue
            pct = 100.0 * s[1] / s[0]
            ch = '.' if pct < 5 else ('1' if pct < 25 else
                                      ('2' if pct < 50 else ('3' if pct < 75 else '#')))
            line += '   ' + ch
        print(line)
    print('       ' + '    ' * 0)
    print('图例：. <5%  1 5-25%  2 25-50%  3 50-75%  # >75%')

    # 分区汇总：按现代区域名给数
    ZONES = [
        ('科迪勒拉腹地（内华达/爱达荷/加州东）', -120, -114, 33, 49),
        ('科罗拉多高原（犹他/亚利桑那）', -114, -109, 31, 42),
        ('落基山前陆（怀俄明/科罗拉多）', -109, -102, 35, 49),
        ('大平原北（蒙大拿/北达科他）', -109, -96, 45, 52),
        ('大平原南（堪萨斯/内布拉斯加）', -102, -96, 35, 45),
        ('得州—墨西哥湾岸', -102, -90, 25, 35),
        ('密西西比河流域', -96, -88, 32, 45),
        ('阿巴拉契亚', -88, -78, 30, 42),
        ('大西洋岸', -78, -68, 32, 45),
        ('墨西哥中北部', -112, -100, 22, 32),
        ('加拿大西部（阿尔伯塔）', -120, -110, 49, 58),
        # ── 世界其它陆块（同一把尺子量一遍，免得只盯北美）──
        ('西欧（法德）', -2, 15, 44, 54),
        ('伊比利亚', -9, 3, 37, 44),
        ('东欧台地', 25, 45, 48, 58),
        ('西西伯利亚', 60, 85, 55, 68),
        ('中西伯利亚', 90, 115, 58, 70),
        ('华北', 110, 122, 34, 42),
        ('华南', 105, 120, 22, 32),
        ('印度中', 74, 82, 16, 26),
        ('澳洲中', 130, 145, -28, -20),
        ('南非', 20, 30, -32, -25),
        ('刚果盆地', 15, 28, -6, 5),
        ('亚马逊', -65, -50, -8, 2),
    ]
    print('\n分区汇总（该区现代格点中被画成水的比例）：')
    print('%-34s %6s %8s %8s %8s' % ('现代区域', '格点', '最终水', 'carve', 'wis'))
    for nm, x0, x1, y0, y1 in ZONES:
        t = wf = wr = ww = 0
        for p, pc in zip(pts, paleo):
            if not (x0 <= p[0] < x1 and y0 <= p[1] < y1):
                continue
            t += 1
            if not pc:
                continue
            q = Point(pc[0], pc[1])
            if wet_all is not None and wet_all.contains(q):
                wf += 1
            if raw is not None and raw.contains(q):
                wr += 1
            if gwis is not None and gwis.contains(q):
                ww += 1
        if not t:
            continue
        print('%-34s %6d %7.0f%% %7.0f%% %7.0f%%'
              % (nm, t, 100.0 * wf / t, 100.0 * wr / t, 100.0 * ww / t))


if __name__ == '__main__':
    main()
