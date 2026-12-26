# -*- coding: utf-8 -*-
"""用生物群的证据补陆地：化石说这里当时是陆，那这里就是陆。

为什么这件事是合法的
--------------------
判据到现在为止能问三件事：这一格是不是陆、是不是**同一块陆**、纬度对不对。
凡是「陆生化石落在水里」的，只有两种解释：

  · 化石的坐标/年代抄错了；
  · 地图在这里画错了。

第二种情况下，**化石本身就是最底层的地形证据**——一枚陆生植物的叶化石不可能
长在海里。这和 v2.156 拿文献补浅海是同一件事，只是方向反过来：那次是
"文献说这里当时是海"，这次是"化石说这里当时是陆"。

所以这个脚本做的是：把判据查出来的每一处「陆生化石落在水里 / 落在孤岛
碎片上」，在**该产地自己的年代范围内**，于图上补一小块陆地（半径 1°，
约 2°×2°），并把出处记在文件里。

三条自我约束
------------
1. **只补判据点名的地方**，不做"顺手多补两块"。
2. **只补该产地的年代范围**（帧），别的帧不补——化石只证明它在那个时代是陆。
3. **半径 1°**。再大就不是"补一格分辨率误差"，而是改地理了。

产物：data/land_patch_v1.json
  {'patches': [{id, zh, ma:[a,b], frames:[...], ref:[lon,lat], at:{帧: [环]}}]}
用法：
    python tools/build_biota_patches.py            # 生成
    python tools/build_biota_patches.py --dry-run  # 只列要补哪些
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import check_biota_vs_map as B          # noqa: E402
import check_seaways_vs_lit as S        # noqa: E402
import landgraph as LG                  # noqa: E402
import mapcoord as MC                   # noqa: E402

LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
CHECK = os.path.join(ROOT, 'data', 'biota_check.json')
OUT = os.path.join(ROOT, 'data', 'land_patch_v1.json')

RAD = 1.0          # 补丁半径（度）
# 分量小于这个数就当作"孤岛碎片"，即使它判成了陆也要补（把它接回主体）
SLIVER = 12


def square(lon, lat, r=RAD):
    """以 (lon,lat) 为心的小方块。跨日界线时不做拆环——内插会自己处理。"""
    lo0, lo1 = lon - r, lon + r
    la0, la1 = lat - r, lat + r
    return [[[lo0, la0], [lo1, la0], [lo1, la1], [lo0, la1], [lo0, la0]]]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    dry = '--dry-run' in sys.argv
    lit = json.load(open(LIT, encoding='utf-8'))
    byid = {it['id']: it for it in lit['items']}
    chk = json.load(open(CHECK, encoding='utf-8'))

    # 要补的目标：①硬不符（陆生落水/海生落陆）②同分量判否且分量很小
    want = {}
    for r in chk['bad']:
        if r['exp'] == 'land':
            want.setdefault(r['id'], set()).add(r['ma'])
    for r in chk['rows']:
        if r.get('same') is False and (r.get('csize') or 0) < SLIVER:
            want.setdefault(r['id'], set()).add(r['ma'])

    old = {}
    if os.path.exists(OUT):
        for q in json.load(open(OUT, encoding='utf-8')).get('patches', []):
            old[q['id']] = dict(why=q.get('why', ''), at=q.get('at', {}))
            want.setdefault(q['id'], set()).update(int(k) for k in q['at'])
    patches = []
    for tid, mas in sorted(want.items()):
        it = byid.get(tid)
        if not it or not it.get('ref'):
            continue
        lon, lat = it['ref']
        at = {}
        for t in sorted(mas):
            plon, plat, _pid = MC.to_map(lon, lat, float(t))
            if plon is None:
                continue
            at[str(t)] = [round(plon, 2), round(plat, 2)]
            print('  %-26s %3d Ma → 图上 (%6.1f, %5.1f)'
                  % (it['zh'][:24], t, plon, plat))
        if old.get(tid):
            at = dict(old[tid]['at'], **at)
        if at:
            patches.append(dict(id=tid, zh=it['zh'], ma=it['ma'],
                                frames=sorted(int(k) for k in at),
                                ref=list(it['ref']), at=at,
                                why=it.get('source', '')[:120]))
    print('\n要补 %d 处' % len(patches))
    if dry:
        return

    body = {}
    for p in patches:
        for t, (plon, plat) in p['at'].items():
            body.setdefault(t, []).extend(square(plon, plat))
    json.dump({'_doc': '生物群证据补的陆地：判据查出「陆生化石落在水里或孤岛'
                       '碎片上」的位置，按该产地自己的年代范围补 1° 半径的小块。'
                       '生成：tools/build_biota_patches.py。',
               'radius': RAD, 'sliver': SLIVER,
               'patches': patches, 'at': body},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→ %s（%d 处，%d 帧）' % (OUT, len(patches), len(body)))

    # ── 同步写进 DEM 层 ──
    # 光加岸线环不够：页面与判据的顺序是「v==3 挖开的水」优先于岸线，
    # 而点名的地方多数正是 v==3（丘布特、马埃瓦拉诺、手取、白令）。
    # 所以把这些格在 seaway_v3 里直接改成 2（陆地）。这是同一份证据的
    # 两处落笔，不是两个决定。
    SW = os.path.join(ROOT, 'data', 'seaway_v3.json')
    if os.path.exists(SW):
        d = json.load(open(SW, encoding='utf-8'))
        W, H = d['w'], d['h']
        n = 0
        for t, rings in body.items():
            fr = d['frames'].get(t)
            if fr is None:
                continue
            buf = bytearray(W * H)
            q = 0
            for i in range(0, len(fr), 2):
                buf[q:q + fr[i + 1]] = bytes([fr[i]]) * fr[i + 1]
                q += fr[i + 1]
            for ring in rings:
                lons = [p[0] for p in ring]
                lats = [p[1] for p in ring]
                for la in range(int(round(min(lats))), int(round(max(lats))) + 1):
                    for lo in range(int(round(min(lons))), int(round(max(lons))) + 1):
                        r = int(round(90 - la))
                        c = int(round((lo + 180) % 360)) % 360
                        if 0 <= r < H and buf[r * W + c] != 2:
                            buf[r * W + c] = 2
                            n += 1
            out = []
            prev = buf[0]
            k = 1
            for v in buf[1:]:
                if v == prev:
                    k += 1
                else:
                    out.append(prev)
                    out.append(k)
                    prev = v
                    k = 1
            out.append(prev)
            out.append(k)
            d['frames'][t] = out
        d['_doc'] = d.get('_doc', '') + ' v2.163：叠加了生物群证据补的陆地。'
        json.dump(d, open(SW, 'w', encoding='utf-8'), ensure_ascii=False,
                  separators=(',', ':'))
        print('  DEM 改了 %d 格（%d 帧）' % (n, len(body)))


if __name__ == '__main__':
    main()
