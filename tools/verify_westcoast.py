# -*- coding: utf-8 -*-
"""逐点核：把现代参考点用 GPlates 直接重建到古坐标，判断该点在本帧是陆还是水。

为什么不自己拟合旋转：`data/paleo_blocks_v113.json` 只存每块 2–3 个采样点的
**中位数**，三点合成一个目标点时 Wahba 无解（Denver 会被旋到 59.5°N，而缓存
里该块 93 Ma 在 51°N）。要「逐点」就必须逐点问模型。

判据分三层（水 = 任一层覆盖）：
  carve  PaleoDEM 浅海 ∩ 岸线陆（`carve_epeiric.py` 的输入）
  sea    帧字段 `f['sea']`（carve 落盘后的结果，含产地保护与磨圆）
  wis    帧字段 `f['wis']`（手画西部内陆海道）

用法：
    python312 tools/verify_westcoast.py 93
    python312 tools/verify_westcoast.py 93 --fresh     # 绕过缓存重抓
"""

import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon, Point                 # noqa: E402

import carve_epeiric as CE                                  # noqa: E402

ROOT = CE.ROOT
CACHE = os.path.join(ROOT, 'data', '_recon_points_cache.json')

# 参考点：(名字, 现代经度, 现代纬度, 期望, 依据)
#   期望：'land' 应为陆 / 'sea' 应为陆表海 / '?' 有争议
# 「依据」必须写清地层或古地理出处，否则「逐点核」就退化成拍脑袋。
SITES = [
    # ── 科迪勒拉腹地与岩浆弧：93 Ma 应为陆（高地/陆相）──
    ('内华达中部 Elko', -115.8, 40.8, 'land', 'Sevier 造山带腹地，白垩纪高地'),
    ('内华达南部 Las Vegas', -115.1, 36.2, 'land', '同上，无白垩纪海相'),
    ('加州北 Sierra', -120.4, 39.3, 'land', '白垩纪岩浆弧，陆'),
    ('加州南 Mojave', -117.0, 35.0, 'land', '弧后，陆相'),
    ('爱达荷 Boise', -116.2, 43.6, 'land', '弧后高地'),
    ('俄勒冈东部', -118.0, 44.0, 'land', '弧后高地'),
    ('华盛顿东部', -118.5, 47.5, '?', '弧后，北部有海侵争议'),
    ('亚利桑那 Flagstaff', -111.6, 35.2, 'land', '科罗拉多高原，白垩纪陆相'),
    ('墨西哥 Sonora', -110.0, 29.5, 'land', '陆相红层'),
    ('墨西哥 Chihuahua', -106.5, 28.5, 'land', '陆相'),
    # ── 前陆盆地：93 Ma 最大海侵应淹 ──
    ('犹他东部 Green River', -109.5, 39.0, 'sea', 'Turonian 最大海侵西岸线以东'),
    ('科罗拉多 Denver', -104.9, 39.7, 'sea', '海道西缘'),
    ('怀俄明 Bighorn', -107.5, 44.5, 'sea', '海道西缘，93 Ma 应淹'),
    ('堪萨斯中部', -98.5, 38.5, 'sea', '海道中轴'),
    ('新墨西哥 San Juan', -108.5, 36.5, 'sea', '海道西南支'),
    ('得州西部', -102.0, 31.5, 'sea', '海道西南端'),
    # ── 东岸 ──
    ('阿巴拉契亚田纳西', -84.0, 35.8, 'land', 'Appalachia 高地，陆相'),
    ('密西西比湾岸', -89.5, 31.0, '?', '白垩纪湾岸海侵区'),
    ('新泽西岸', -74.5, 40.2, 'sea', '白垩纪陆相→陆架过渡'),
]


def recon(pts, ma, fresh=False):
    """批量重建现代点 → 古坐标。带缓存。"""
    key = '%g' % ma
    cache = {}
    if os.path.exists(CACHE) and not fresh:
        cache = json.load(open(CACHE, encoding='utf-8'))
    hit = cache.get(key) or {}
    todo = [(i, p) for i, p in enumerate(pts) if str(i) not in hit]
    if todo:
        out = [None] * len(pts)
        for i, p in todo:
            q = '%.4f,%.4f' % (p[0], p[1])
            url = ('https://gws.gplates.org/reconstruct/reconstruct_points/'
                   '?points=%s&time=%g&model=PALEOMAP' % (q, ma))
            try:
                raw = subprocess.check_output(['curl', '-s', '-m', '40', url],
                                              stderr=subprocess.DEVNULL).decode()
                co = json.loads(raw)['coordinates'][0]
                out[i] = [round(co[0], 4), round(co[1], 4)]
            except Exception as e:
                print('  取 %s 失败：%s' % (q, e))
        for (i, p), v in zip(todo, [out[i] for i, _ in todo]):
            if v:
                hit[str(i)] = v
        cache[key] = hit
        json.dump(cache, open(CACHE, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=0)
    return [hit.get(str(i)) for i in range(len(pts))]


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


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ma = float(sys.argv[1]) if len(sys.argv) > 1 else 93.0
    fresh = '--fresh' in sys.argv
    rm = json.load(open(CE.RM, encoding='utf-8'))
    f = min(rm['frames'], key=lambda x: abs(x['ma'] - ma))
    sw = CE.load_sw()
    k = min(sw, key=lambda x: abs(x - f['ma']))
    W, H, buf = sw[k]
    wat = CE.water_poly(W, H, buf)
    land = CE.land_geom(f['land'])
    raw = land.intersection(wat) if wat is not None and land is not None else None
    gsea = ringpoly(f.get('sea'))
    gwis = ringpoly(f.get('wis'))

    pts = [(s[1], s[2]) for s in SITES]
    paleo = recon(pts, f['ma'], fresh)
    print('帧 %g Ma（DEM %g）| carve %.0f °² | sea %.0f °² | wis %.0f °²'
          % (f['ma'], k, raw.area if raw is not None else 0,
             gsea.area if gsea is not None else 0,
             gwis.area if gwis is not None else 0))
    print()
    print('%-22s %8s %8s  %-5s %-5s %-5s %s'
          % ('点位', '古经', '古纬', 'carve', 'sea', 'wis', '判读'))
    bad, miss = [], []
    for (name, mlo, mla, exp, why), pc in zip(SITES, paleo):
        if not pc:
            print('%-22s   重建失败' % name)
            continue
        pt = Point(pc[0], pc[1])
        t = ('水' if raw is not None and raw.contains(pt) else '陆',
             '水' if gsea is not None and gsea.contains(pt) else '陆',
             '水' if gwis is not None and gwis.contains(pt) else '陆')
        wet = ('水' in t)
        mark = ''
        if exp == 'land' and wet:
            mark = '✗ 应为陆'
            bad.append((name, pc, t, why))
        elif exp == 'sea' and not wet:
            mark = '△ 应为海'
            miss.append((name, pc, t, why))
        elif exp == '?':
            mark = '? 有争议'
        print('%-22s %8.2f %8.2f  %-5s %-5s %-5s %s'
              % (name, pc[0], pc[1], t[0], t[1], t[2], mark))

    print('\n【应为陆却被水覆盖】%d 个' % len(bad))
    for n, pc, t, w in bad:
        print('  %-22s (%.2f, %.2f) carve=%s sea=%s wis=%s  %s'
              % (n, pc[0], pc[1], t[0], t[1], t[2], w))
    print('\n【应为海却是陆】%d 个（若这是「海道没画到」，属另一类问题）' % len(miss))
    for n, pc, t, w in miss:
        print('  %-22s (%.2f, %.2f) carve=%s sea=%s wis=%s  %s'
              % (n, pc[0], pc[1], t[0], t[1], t[2], w))


if __name__ == '__main__':
    main()
