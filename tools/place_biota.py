# -*- coding: utf-8 -*-
"""给**单个**生物群重算落点（`at`）并写回 `biota_regions` / `region_map`。

为什么不能用 `place_biotas.py`：那个脚本内部调 `build_regions.frame_regions()`
重算整帧区序，而 2026-11-15 的区表是**切过区、又平面化重建过**的（`split_regions.py`
+ `align_regions.py`），重算出来的区数跟落盘的 `regions_v1` 对不上（51 vs 52），
一跑就把全部 3700 多条 `at` 打乱。

所以这里是「只动一条」的后处理：给定 biota id，读它 catalog 里的 `ref` 经纬度，
逐帧做古坐标旋转 → 判在哪个区 → 重写这条 biota 的 `at`，并把它的记录从
`region_map` 所有帧的 `bio` 列表里摘掉再按新结果挂回去。

用法：
    python312 tools/place_biota.py bt_chinle            # 预演
    python312 tools/place_biota.py bt_chinle --write    # 写入

要 py312（shapely）。跑完必删 `data/corridor_v1.json`（走廊是几何量）再重建。
"""
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon, Point          # noqa: E402
from shapely.ops import unary_union                  # noqa: E402
import mapcoord as MC                                # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RM = os.path.join(ROOT, 'data', 'region_map_v1.json')
BR = os.path.join(ROOT, 'data', 'biota_regions_v1.json')
CAT = os.path.join(ROOT, 'data', 'biota_catalog.json')

MAX_NEAR = 2.5          # 「落不进去」的容忍距离（度）


def _max_near():
    """命令行 --max-near=X 可临时放宽阈值。

    为什么需要：**海相组的陆生动物是冲积搬运来的**，ref 本身必然落在海里，
    最近陆地动辄 3–5°（牛津黏土组 163 Ma 差 2.81°，最近陆地是欧洲群岛 R57）。
    默认值不动，放宽必须写在命令行上、并在单元 note 里记下真实距离。
    """
    for a in sys.argv[2:]:
        if a.startswith('--max-near='):
            return float(a.split('=', 1)[1])
    return MAX_NEAR


def shoelace(q):
    s = 0.0
    n = len(q) // 2
    for i in range(n):
        j = (i + 1) % n
        s += q[2 * i] * q[2 * j + 1] - q[2 * j] * q[2 * i + 1]
    return 0.5 * s


def build(rec):
    """把一条区的 rings 还原成 shapely 几何（nonzero 语义：与最大环同向=外环）。"""
    rs = [(q, shoelace(q)) for q in rec['rings']]
    if not rs:
        return None
    sgn = 1 if max(rs, key=lambda t: abs(t[1]))[1] > 0 else -1

    def mk(q):
        p = Polygon([(q[i], q[i + 1]) for i in range(0, len(q) - 1, 2)])
        return p if p.is_valid else p.buffer(0)
    outer = [mk(q) for q, s in rs if s * sgn > 0]
    inner = [mk(q) for q, s in rs if s * sgn < 0]
    u = unary_union([p for p in outer if not p.is_empty])
    if inner:
        u = u.difference(unary_union([p for p in inner if not p.is_empty]))
    return u


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    bid = sys.argv[1]
    write = '--write' in sys.argv
    max_near = _max_near()

    cat = json.load(io.open(CAT, encoding='utf-8'))
    item = next((i for i in cat['items'] if i['id'] == bid), None)
    if item is None:
        print('catalog 里没有', bid)
        return
    ref = item.get('ref')
    if not ref or item.get('ma') is None:
        print('这条没有 ref 或 ma，无法定位')
        return
    lo, hi = min(item['ma']), max(item['ma'])

    rm = json.load(io.open(RM, encoding='utf-8'))
    br = json.load(io.open(BR, encoding='utf-8'))
    idx = next((i for i, it in enumerate(br['items']) if it['id'] == bid), None)
    if idx is None:
        print('biota_regions 里没有', bid)
        return

    new_at = []
    for fr in rm['frames']:
        t = fr['ma']
        if not (lo - 1 <= t <= hi + 1):
            continue
        plon, plat, _pid = MC.to_map(ref[0], ref[1], float(t))
        p = Point(plon, plat)
        best = None
        bd = 1e9
        for r in fr['regions']:
            g = build(r)
            if g is None:
                continue
            if g.contains(p):
                best = (r['id'], 'in', 0.0)
                bd = -1
                break
            d = g.distance(p)
            if d < bd:
                bd = d
                best = (r['id'], 'near', round(d, 2))
        if best is None or (bd > max_near):
            print('%3d Ma 落不进去（最近 %s 差 %.2f°）' % (t, best[0] if best else '?', bd))
            continue
        new_at.append([t, best[0], best[1], best[2], round(plon, 1), round(plat, 1)])
        print('%3d Ma → %-8s %-4s 古坐标 %.1f, %.1f' % (t, best[0], best[1], plon, plat))

    if not new_at:
        print('没有任何帧可落，未写入')
        return

    old = [a[:2] for a in (br['items'][idx].get('at') or [])]
    print('\n旧 at %d 条 → 新 at %d 条' % (len(old), len(new_at)))
    for a in old:
        if a not in [b[:2] for b in new_at]:
            print('   -', a)
    for b in new_at:
        if b[:2] not in old:
            print('   +', b[:2])

    if not write:
        print('\n（--dry，未写入）')
        return

    br['items'][idx]['at'] = new_at
    br['items'][idx]['ma'] = item['ma']
    # region_map.biota 与 biota_regions 同步（同 id 同 at）
    for it in rm['biota']:
        if it['id'] == bid:
            it['at'] = new_at
            it['ma'] = item['ma']
            break
    # 先把这条从所有帧的 bio 列表里摘掉，再按新结果挂
    for fr in rm['frames']:
        for r in fr['regions']:
            bio = r.get('bio') or []
            r['bio'] = [b for b in bio if b[0] != idx]
    for rec in new_at:
        fr = next(f for f in rm['frames'] if f['ma'] == rec[0])
        for r in fr['regions']:
            if r['id'] == rec[1]:
                # bio 记录格式：[biota 序号, 'in'|'near', 距离, 古经, 古纬]
                r['bio'].append([idx, rec[2], rec[3], rec[4], rec[5]])
                break
    json.dump(br, io.open(BR, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    json.dump(rm, io.open(RM, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('\n已写入。接着必删 data/corridor_v1.json 再重建。')


if __name__ == '__main__':
    main()
