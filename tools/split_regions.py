# -*- coding: utf-8 -*-
"""把「一片大陆塞成一个区」的区切开：阿巴拉契亚—湾岸 / 西部内陆—科迪勒拉。

为什么做这件事
──────────────
区表的口径是「区 = 地 + 气候」（build_regions 第二节明说：区的身份不是生物群）。
按这条口径，北美 34 帧里有 54 个「区」同时含 appl 与 wint/cord 两种块——
阿巴拉契亚—湾岸与西部内陆**被并成了一个区**。后果不是抽象的：

  · 73 Ma 的 R09 同时挂着柯特兰（新墨西哥）、弗鲁特兰（新墨西哥）、
    开帕罗维茨（犹他）、阿古哈（得州大弯）四条动物群，97 个属；
  · 这几条动物群分属两个隔着一片海道的陆块（阿巴拉契亚 vs 拉腊米迪亚），
    却共用一个物种池、一份能量预算；
  · 池子一大就靠 `OWN_CAP`（目标物种数的 3.2 倍）往下砍，砍的还是
    有化石实证的属。

所以这里按**块**切，不按生物群切：appl 一侧留一个区，cord+wint 一侧留一个区。

为什么不重跑 build_regions
──────────────────────────
`build_regions.frame_regions()` 要 `pygplates` 把现代坐标转古坐标，本机没装；
而且重跑会重编 34 帧的全部区 id，`biota_regions` 的 930 条 `at` 记录、
`region_map` 的区序、前端 `f??.bin` 的索引全要跟着重排。这里改成**后处理**：
只动被切的那几个区，其余区一个字节不动，索引关系自然保持。

切法
────
1. 候选：`blocks` 同时含 `appl` 与 `cord`/`wint_n`/`wint_s` 的区；
2. 两组格的代表点各取均值，作两点的**垂直平分线**，把区主体多边形切成两半；
3. 每一片按「代表点落在中线哪一侧」归组——不能用质心距：R09 是月牙形，
   质心落在弦上，会分错；
4. 面积按球面积算，再按原区总面积等比校正（原始 area 是格面积之和，
   与多边形面积不是同一个量）；
5. 格、小岛单元、生物群落点都按中线符号重新归属；
6. 新区追加到该帧区表的**末尾**——插入中间会让后面所有区的下标平移，
   而 `units[].r` 存的是下标。

气候字段（P/T/ai/dry/biomes/Pq…）两半都继承母区：这条带本来就被判成同一个
气候省（R09 的 belt_purity = 1.0），切的是地，不是气候。

用法：python312 tools/split_regions.py --dry
      python312 tools/split_regions.py --write
（py312 有 shapely；构建链其余的脚本用默认 python）
"""

import argparse
import io
import json
import math
import os

from shapely.geometry import LineString, Polygon
from shapely.ops import split as shsplit
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RV = os.path.join(ROOT, 'data', 'regions_v1.json')
RM = os.path.join(ROOT, 'data', 'region_map_v1.json')
BR = os.path.join(ROOT, 'data', 'biota_regions_v1.json')

WEST = ('cord', 'wint_n', 'wint_s')
EAST = ('appl',)
GROUP_ZH = {'W': '西部内陆—科迪勒拉', 'E': '阿巴拉契亚—湾岸'}


def sphere_area(pts):
    """球面环面积（km²）。pts = [(lon, lat), ...]，度。

    用等积公式 A = R²/2 · Σ (λ₂−λ₁)(sin φ₁+sin φ₂)。按平面度² 算会把高纬
    放大（60° 处 2 倍），切完两半的面积比就错了。
    """
    R = 6371.0
    s = 0.0
    n = len(pts)
    for i in range(n):
        lon0, lat0 = pts[i]
        lon1, lat1 = pts[(i + 1) % n]
        dl = math.radians(lon1 - lon0)
        if dl > math.pi:
            dl -= 2 * math.pi
        elif dl < -math.pi:
            dl += 2 * math.pi
        s += dl * (math.sin(math.radians(lat0)) + math.sin(math.radians(lat1)))
    return abs(s) * R * R / 2.0


def ring_pts(flat):
    return [(flat[i], flat[i + 1]) for i in range(0, len(flat) - 1, 2)]


def flat_ring(pts):
    out = []
    for x, y in pts:
        out.append(round(x, 2))
        out.append(round(y, 2))
    return out


def bisector(a, b, ext=180.0):
    """a、b 两点的垂直平分线（够长，一定横穿多边形）+ 判定用的中点向量。

    `mid` = (mx, my, dx, dy)，`side_of` 用 (p−m)·(b−a) 的符号判在哪一侧，
    与「离谁近」等价，但不会像质心距那样被月牙形骗。
    """
    mx, my = 0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1])
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    px, py = -dy / L, dx / L
    line = LineString([(mx - px * ext, my - py * ext),
                       (mx + px * ext, my + py * ext)])
    return line, (mx, my, dx, dy)


def side_of(pt, mid):
    """< 0 与 a（东侧种子）同侧，> 0 与 b（西侧种子）同侧。"""
    return (pt[0] - mid[0]) * mid[2] + (pt[1] - mid[1]) * mid[3]


def cut_poly(poly, a, b):
    line, mid = bisector(a, b)
    try:
        g = shsplit(poly, line)
    except Exception:
        return None
    sa, sb = [], []
    for p in getattr(g, 'geoms', []):
        if p.geom_type != 'Polygon' or p.area < 1e-7:
            continue
        rp = p.representative_point()
        (sa if side_of((rp.x, rp.y), mid) < 0 else sb).append(p)
    if not sa or not sb:
        return None
    return unary_union(sa), unary_union(sb), mid


def geoms_of(g):
    return list(getattr(g, 'geoms', [g]))


def geom_area_km(g):
    return sum(sphere_area(list(gg.exterior.coords)) for gg in geoms_of(g))


def blocks_of(sel_keys):
    return sorted({k[0] for k in sel_keys})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--min-share', type=float, default=0.04,
                    help='切出的小片至少占母区面积的比例，低于它不切')
    a = ap.parse_args()
    if not (a.dry or a.write):
        a.dry = True

    rv = json.load(io.open(RV, encoding='utf-8'))
    rm = json.load(io.open(RM, encoding='utf-8'))
    br = json.load(io.open(BR, encoding='utf-8'))
    n0 = sum(len(f['regions']) for f in rv['frames'])

    report = []
    nsplit = 0
    for fi in range(len(rv['frames'])):
        frv, frm = rv['frames'][fi], rm['frames'][fi]
        assert frv['ma'] == frm['ma']
        assert [x['id'] for x in frv['regions']] == [x['id'] for x in frm['regions']], \
            '%d Ma 两个文件的区序不一致，先查再切' % frv['ma']
        ma = frv['ma']
        land = sum(r['area'] for r in frv['regions']) or 1.0

        for idx in range(len(frv['regions'])):
            r0, m0 = frv['regions'][idx], frm['regions'][idx]
            bl = set(r0['blocks'])
            if not (bl & set(EAST)) or not (bl & set(WEST)):
                continue
            keys, pts = list(r0['keys']), [list(p) for p in r0['pts']]
            tag = ['E' if k[0] in EAST else 'W' for k in keys]
            if 'E' not in tag or 'W' not in tag:
                continue
            e_pts = [p for t, p in zip(tag, pts) if t == 'E']
            w_pts = [p for t, p in zip(tag, pts) if t == 'W']
            aE = (sum(p[0] for p in e_pts) / len(e_pts),
                  sum(p[1] for p in e_pts) / len(e_pts))
            aW = (sum(p[0] for p in w_pts) / len(w_pts),
                  sum(p[1] for p in w_pts) / len(w_pts))
            if math.hypot(aE[0] - aW[0], aE[1] - aW[1]) < 1.0:
                continue

            poly = Polygon(ring_pts(m0['rings'][0]))
            if not poly.is_valid:
                poly = poly.buffer(0)
                if poly.geom_type != 'Polygon':
                    report.append((ma, r0['id'], 'skip', '主体多边形自交且 buffer 后非单面'))
                    continue
            cut = cut_poly(poly, aE, aW)
            if not cut:
                report.append((ma, r0['id'], 'skip', '中线没能把多边形切成两块'))
                continue
            gE, gW, mid = cut
            aE_km, aW_km = geom_area_km(gE), geom_area_km(gW)
            tot = aE_km + aW_km
            if tot <= 0 or min(aE_km, aW_km) / tot < a.min_share:
                report.append((ma, r0['id'], 'skip',
                               '两片大小失衡 %.2f/%.2f' % (aE_km / tot, aW_km / tot)))
                continue

            # 母区保留格多的一侧（一样多留西侧）
            keep_west = len(w_pts) >= len(e_pts)
            sides = {
                'W': dict(geom=gW, area_km=aW_km, tag_pts=w_pts, centre=aW),
                'E': dict(geom=gE, area_km=aE_km, tag_pts=e_pts, centre=aE),
            }
            keep_t = 'W' if keep_west else 'E'
            new_t = 'E' if keep_west else 'W'

            used = {x['id'] for x in frv['regions']}
            nid = None
            for suf in 'bcdefghijklmnopqrstuvwxyz':
                cand = '%s-%s' % (r0['id'], suf)
                if cand not in used:
                    nid = cand
                    break
            if nid is None:
                report.append((ma, r0['id'], 'skip', '后缀用完了'))
                continue

            def fill(rec, t, rid):
                """把 t 侧的格 / 面积 / 环写进 rec（只写该文件本来就有的字段）。"""
                sd = sides[t]
                sel = [i for i, tt in enumerate(tag) if tt == t]
                if 'keys' in rec:
                    rec['keys'] = [keys[i] for i in sel]
                    rec['pts'] = [pts[i] for i in sel]
                    rec['cells_ix'] = [r0['cells_ix'][i] for i in sel]
                else:                       # region_map：面积是 Mkm²
                    rec['area'] = round(r0['area'] * sd['area_km'] / tot / 1e6, 2)
                if 'keys' in rec:
                    rec['area'] = r0['area'] * sd['area_km'] / tot
                rec['ncells'] = len(sel)
                rec['frac'] = round(r0['frac'] * sd['area_km'] / tot, 5)
                rec['blocks'] = blocks_of(rec['keys'] if 'keys' in rec else
                                          [keys[i] for i in sel])
                if 'blocks_shared' in rec:
                    rec['blocks_shared'] = list(rec['blocks'])
                rec['lon'] = round(sd['centre'][0], 1)
                rec['lat'] = round(sd['centre'][1], 1)
                rec['id'] = rid
                rec['merged_ids'] = []
                rec['from_blocks'] = []
                if 'rings' in rec:
                    rec['rings'] = [flat_ring(list(gg.exterior.coords))
                                    for gg in geoms_of(sd['geom'])]
                return rec

            # ── regions_v1 ───────────────────────────────────────
            krec = fill(dict(r0), keep_t, r0['id'])
            orec = fill(dict(r0), new_t, nid)
            krec['split_into'] = sorted({r0['id'], nid})
            orec['split_into'] = [nid]
            orec['child_of'] = [r0['id']]
            orec['inherit'] = 0
            frv['regions'][idx] = krec
            frv['regions'].append(orec)

            # ── region_map ───────────────────────────────────────
            km = fill(dict(m0), keep_t, r0['id'])
            om = fill(dict(m0), new_t, nid)
            for rec, other in ((km, nid), (om, r0['id'])):
                sib = [[other, 1.0]]
                for s in (m0.get('sibs') or []):
                    if s[0] not in (r0['id'], other) and len(sib) < 6:
                        sib.append(s)
                rec['sibs'] = sib
                rec['bio'] = []
                rec['split_into'] = [nid]
            om['child_of'] = [r0['id']]
            frm['regions'][idx] = km
            frm['regions'].append(om)
            new_i = len(frm['regions']) - 1
            idx_of = {r0['id']: idx, nid: new_i}

            for rec in (m0.get('bio') or []):
                t = 'E' if side_of((rec[3], rec[4]), mid) < 0 else 'W'
                frm['regions'][idx_of[nid if t == new_t else r0['id']]]['bio'].append(rec)

            for u in frm['units']:
                if u['r'] != idx:
                    continue
                t = 'E' if side_of((u['lon'], u['lat']), mid) < 0 else 'W'
                if t == new_t:
                    u['r'] = new_i
            for rid, ii in ((r0['id'], idx), (nid, new_i)):
                us = [u for u in frm['units'] if u['r'] == ii and u['k'] == 'isl']
                frm['regions'][ii]['islet'] = len(us)
                frm['regions'][ii]['islet_px'] = int(sum(u['px'] for u in us))

            # ── 生物群落点（biota_regions 与 region_map 各一份）────────
            moved, pick = [], None
            for it in br['items']:
                for at in (it.get('at') or []):
                    if at[0] != ma or at[1] != r0['id']:
                        continue
                    t = 'E' if side_of((at[4], at[5]), mid) < 0 else 'W'
                    if t == new_t:
                        at[1] = nid
                        moved.append(it['id'])
                        pick = t
            for it in rm.get('biota') or []:
                for at in (it.get('at') or []):
                    if at[0] != ma or at[1] != r0['id']:
                        continue
                    if ('E' if side_of((at[4], at[5]), mid) < 0 else 'W') == new_t:
                        at[1] = nid

            # 标签按新块集重拼（原 label 写的是两边的名字，切完就不对了）
            for rec, t in ((km, keep_t), (om, new_t)):
                rec['label'] = '%s（%s）' % (rec['zone'], GROUP_ZH[t])
            report.append((ma, r0['id'], 'split',
                           '→ %s %s %.1f Mkm² %d 格 | %s %s %.1f Mkm² %d 格 | 搬走 %d 条生物群'
                           % (r0['id'], GROUP_ZH[keep_t], km['area'], len(krec['keys']),
                              nid, GROUP_ZH[new_t], om['area'], len(orec['keys']),
                              len(moved))))
            nsplit += 1

        # 同帧内 blocks_shared 重算：一个块被两个以上区用 → 记共享
        cnt = {}
        for r in frv['regions']:
            for b in r['blocks']:
                cnt[b] = cnt.get(b, 0) + 1
        for r in frv['regions']:
            if 'blocks_shared' in r:
                r['blocks_shared'] = sorted(b for b in r['blocks'] if cnt[b] > 1)
        for r in frm['regions']:
            if 'bshared' in r:
                r['bshared'] = sorted(b for b in r['blocks'] if cnt[b] > 1)
        assert [x['id'] for x in frv['regions']] == [x['id'] for x in frm['regions']], \
            '%d Ma 切完后两个文件区序不一致' % ma

    def rebuild_bmap(frames):
        out = {}
        for f in frames:
            for r in f['regions']:
                for b, s in (r.get('biomes') or {}).items():
                    if s < 0.15:
                        continue
                    out.setdefault(b, {}).setdefault(f['ma'], []).append(
                        (r['id'], round(s, 2)))
        return out

    rv['biome_regions'] = rebuild_bmap(rv['frames'])
    rm['biome_regions'] = rv['biome_regions']

    for row in report:
        print('%4d Ma %-7s %-5s %s' % row)
    n1 = sum(len(f['regions']) for f in rv['frames'])
    print('\n合计切分 %d 处；区数 %d → %d' % (nsplit, n0, n1))

    if not a.write:
        print('（--dry，未写入）')
        return

    for path, obj in ((RV, rv), (RM, rm), (BR, br)):
        json.dump(obj, io.open(path, 'w', encoding='utf-8', newline='\n'),
                  ensure_ascii=False, separators=(',', ':'))
    print('已写入 regions_v1 / region_map_v1 / biota_regions_v1')


if __name__ == '__main__':
    main()
