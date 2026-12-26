# -*- coding: utf-8 -*-
"""检查 `biota_catalog` 里 `ref` 的经纬度顺序。

约定是 **`ref = [lon, lat]`**（`place_biotas.py` 里 `lon0, lat0 = it['ref']`、
`place_biota.py` 里 `MC.to_map(ref[0], ref[1], t)` 都是这个顺序）。

判据三级：

1. **硬判据**：纬度绝对值不可能超过 90。
   - `|ref[1]| > 90` → `ref[1]` 是经度 → **顺序反了**；
   - `|ref[0]| > 90` → `ref[0]` 是经度 → 顺序正确。
2. **块匹配**：把两种顺序都做古坐标旋转，落到哪一帧的哪个区，
   看该区的 `blocks` 与该单元自己的 `blocks` 是否有交集。
   原序不匹配而换序匹配 → 判定写反。
3. **地理常识**：打印"两种顺序都不匹配"的条目供人工过目
   （多数是块的分类学口径差异，不是顺序问题）。

用法：
    python312 tools/check_ref_order.py            # 只报告
    python312 tools/check_ref_order.py --fix      # 把硬判据与块判据命中的写回 catalog

要 py312 + shapely（与 place_biota 一致）。`--fix` 只改 `ref`，
**不动 `at`**：`at` 是当时用块提示匹配出来的落点，多数是对的，
换 ref 之后要重算落点必须单独跑 `place_biota`。
"""
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Point          # noqa: E402
import mapcoord as MC                       # noqa: E402
import place_biota as P                     # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(ROOT, 'data', 'biota_catalog.json')
RM = os.path.join(ROOT, 'data', 'region_map_v1.json')


def region_at(frames, t, plon, plat):
    fr = next(f for f in frames if f['ma'] == t)
    p = Point(plon, plat)
    best, bd = None, 1e9
    for r in fr['regions']:
        g = P.build(r)
        if g is None:
            continue
        if g.contains(p):
            return r, 0.0
        d = g.distance(p)
        if d < bd:
            bd, best = d, r
    return best, bd


def main():
    fix = '--fix' in sys.argv
    cat = json.load(io.open(CAT, encoding='utf-8'))
    rm = json.load(io.open(RM, encoding='utf-8'))
    frames = sorted(rm['frames'], key=lambda f: -f['ma'])

    hard, blockwise, ambiguous = [], [], []
    for it in cat['items']:
        ref = it.get('ref')
        if not ref or len(ref) != 2:
            continue
        a, b = float(ref[0]), float(ref[1])
        if abs(b) > 90:
            hard.append((it['id'], ref, it.get('zh', '')[:24]))
            continue
        if abs(a) > 90:
            continue
        lo, hi = min(it['ma']), max(it['ma'])
        ts = [f['ma'] for f in frames if lo - 1 <= f['ma'] <= hi + 1]
        if not ts:
            continue
        t = min(ts, key=lambda x: abs(x - (lo + hi) / 2))
        blk = set(it.get('blocks') or [])

        def chk(lon, lat):
            plon, plat, _pid = MC.to_map(lon, lat, float(t))
            if plon is None:
                return None, None, False
            reg, d = region_at(frames, t, plon, plat)
            if reg is None:
                return None, None, False
            return reg['id'], round(d, 2), bool(blk & set(reg.get('blocks') or []))

        r1, r2 = chk(a, b), chk(b, a)
        if (not r1[2]) and r2[2]:
            blockwise.append((it['id'], ref, sorted(blk), r1[0], r2[0], it.get('zh', '')[:24]))
        elif not r1[2] and not r2[2]:
            ambiguous.append((it['id'], ref, sorted(blk), r1, r2, it.get('zh', '')[:24]))

    print('硬判据（|ref[1]|>90）写反：%d' % len(hard))
    for x in hard:
        print('   %-26s ref=%s  %s' % x)
    print('块判据写反：%d' % len(blockwise))
    for x in blockwise:
        print('   %-26s ref=%s blk=%s 原序→%-8s 换序→%-8s %s' % x)
    print('两种都不匹配（人工看，多为块的分类口径差异）：%d' % len(ambiguous))
    for x in ambiguous:
        print('   %-26s ref=%s blk=%s 原序→%s 换序→%s %s'
              % (x[0], x[1], x[2], x[3][:2], x[4][:2], x[5]))

    if not fix:
        print('\n（--dry，未写入）')
        return

    ids = {x[0] for x in hard} | {x[0] for x in blockwise}
    if not ids:
        print('\n无需修改。')
        return
    n = 0
    for it in cat['items']:
        if it['id'] in ids and it.get('ref'):
            it['ref'] = [it['ref'][1], it['ref'][0]]
            n += 1
    json.dump(cat, io.open(CAT, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, indent=1)
    print('\n已交换 %d 条的 ref（只改 ref，at 未动）。' % n)


if __name__ == '__main__':
    main()
