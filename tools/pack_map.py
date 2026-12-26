# -*- coding: utf-8 -*-
"""把 region_map_v1.json 拆成「属性 + 按帧的量化几何」。

为什么要拆（量过的数字）：
  region_map_v1.json  24.6 MB，其中 88% 是环坐标的十进制文本
    ├─ 区环 15.9 MB / 单元环 6.6 MB / 陆地环 1.5 MB
    └─ 属性（气候/生物群/标签/面积…）只有 1.9 MB
  坐标是 1/6° 栅格上的点，用 int16（0.02°/格）存，一个点 4 字节。
  34 帧全量 7.5 MB → gzip 3.4 MB → brotli 2.49 MB；单帧 226 KB → gzip 103 KB。

产物（写到 docs/map/）：
  attrs.json / attrs.json.gz     所有帧的**非几何**内容（帧顺序与 region_map_v1 一致）
  f00.bin … f33.bin / *.gz       每帧的环几何（见下面格式）
  index.json                     帧表：ma、文件名、字节数
  report.json                    体积账（给人看的）

二进制格式（小端）：
  'MZM3'           4B   魔数
  u16 nRegions          regions 条数
  u16 nUnits            units 条数
  u16 nLand             land 环数
  u16 scale             坐标标度（50 = 0.02°），**所有坐标已乘过它**
  u32 totalPts          总点数
  --- 变长段（LEB128）---
  nRegions × { varint nRings, nRings × varint nPts }
  nUnits   × { varint nRings, nRings × varint nPts }
  nLand    × { varint nPts }
  --- 坐标（逐环）---
  首点：int16 lon, int16 lat（绝对值）
  其后每点：(zigzag varint dx, zigzag varint dy)

为什么是 delta-varint 而不是 int16 数组（v2.199 实测）：
  int16 数组 7.49 MB → gzip 3.50 MB；delta-varint + 去共线 1.95 MB → gzip 0.69 MB。
  两个原因：
  ① **严格共线的点全删掉**。区环是 1/6° 栅格的直角折线，点距恒为 0.17°，其中
     一半的点精确落在前后两点连线上（叉积为 0）。删掉它们**一个像素都不动**——
     被删的点本来就在折线上，折线本身没变。196 万 → 98 万。
  ② 剩下的点沿栅格走，相邻差值只有 ±8/±9 个单位，ZigZag 之后 1 字节一个，
     而 int16 是每坐标 2 字节。差值序列的重复度很高，gzip 还能再压 2.8 倍。
  顺带解决"两边一致"：删共线点是**几何不变**的操作，共享边界两侧各自删、结果相同；
  若是按容差简化（DP>0），边界两侧会各走各的，缝就出来了。所以这里 tol 恒为 0。

  land 在源 JSON 里是 0.1° 单位（landPath 里 `ring[0]/10`），这里**统一换算成度**，
  运行时要按 `F.landDeg` 分支处理（见 make_region_map.landPath）。

用法：
  python tools/pack_map.py                # 全部帧
  python tools/pack_map.py --gzip         # 同时写 .gz（默认就写）
  python tools/pack_map.py --verify       # 解码回来逐环比对，报告最大误差
"""
import argparse
import gzip
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'region_map_v1.json')
OUT = os.path.join(ROOT, 'docs', 'map')

SCALE = 50.0          # 0.02° / 格。实测坐标极值 ±536°，×50 = ±26800，塞得进 int16。
MAGIC = b'MZM4'


def drop_mask(pts):
    """每个位置**是否可以删**：严格共线（叉积 0）且夹在前后两点之间。

    折返点（a→b→a）不删：叉积也是 0，但点在两端之外，删了会把尖角磨平。
    """
    n = len(pts)
    m = [False] * n
    if n < 3:
        return m
    for i in range(n):
        ax, ay = pts[i - 1]
        bx, by = pts[i]
        cx, cy = pts[(i + 1) % n]
        cr = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        dot = (bx - ax) * (cx - bx) + (by - ay) * (cy - by)
        m[i] = (cr == 0 and dot > 0)
    return m


def sync_drop(rings):
    """对一组环做**同步**去共线：同一坐标的顶点，全组口径一致。

    返回 (新环列表, 删掉的点数)。保证：
      · 被删的点精确落在弦上（几何不变，与单环删点等价）；
      · 一个顶点只要有一环认为它不可删，所有环都保留它 —— 于是共享边界两侧的
        顶点序列完全相同（可能反向），不存在"一侧有点、一侧没有"。
    """
    masks = [drop_mask(r) for r in rings]
    veto = set()
    for r, m in zip(rings, masks):
        for i, ok in enumerate(m):
            if not ok:
                veto.add(r[i])
    # 「至少留三点」的保底必须**参与**否决集，否则同步会破：
    # 2026-11-15 实测 f20 里有个只有 3 点的区环，它自己不敢删（删了退化成两点），
    # 却没把这个决定告给共享那条边的另一个环——对方照删，于是那个顶点
    # 「一侧有、一侧没有」。所以退化环要把整环顶点塞进否决集，并迭代到稳定。
    changed = True
    while changed:
        changed = False
        for r, m in zip(rings, masks):
            keep = [pt for pt, ok in zip(r, m) if not (ok and pt not in veto)]
            if len(keep) < 3:
                for pt in r:
                    if pt not in veto:
                        veto.add(pt)
                        changed = True
    out, dropped = [], 0
    for r, m in zip(rings, masks):
        keep = [pt for pt, ok in zip(r, m) if not (ok and pt not in veto)]
        dropped += len(r) - len(keep)
        out.append(keep)
    return out, dropped


def drop_collinear(pts):
    """单环去共线（给 land 用：陆地环之间不共享边界，不需要同步）。"""
    keep = [pt for pt, ok in zip(pts, drop_mask(pts)) if not ok]
    return keep if len(keep) >= 3 else pts


def put_zig(v, out):
    """ZigZag + LEB128（有符号差值）。"""
    n = (v << 1) if v >= 0 else ((-v) << 1) - 1
    while True:
        if n > 0x7F:
            out.append((n & 0x7F) | 0x80)
            n >>= 7
        else:
            out.append(n)
            return


def uv(n, out):
    """无符号 LEB128。"""
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return


def pack_frame(f):
    """一帧 → (bytes, totalPts, counts, 原始点数)。"""
    def quant(vals, div=1.0):
        """量化到 0.02°。**顺手去掉连续重复点**：shapely 求差/求并之后偶尔
        会留下零长边，同一坐标在一环里出现两次——`sync_drop` 按「坐标 → 环集合」
        比对时会因为这个重复被判成「一侧有一侧没有」。删零长边是几何恒等操作。
        """
        q0 = []
        for i in range(len(vals) // 2):
            q0.append((max(-32767, min(32767, int(round(vals[2 * i] / div * SCALE)))),
                       max(-32767, min(32767, int(round(vals[2 * i + 1] / div * SCALE))))))
        out = []
        last = None
        for i in range(len(vals) // 2):
            x = int(round(vals[2 * i] / div * SCALE))
            y = int(round(vals[2 * i + 1] / div * SCALE))
            pt = (max(-32767, min(32767, x)), max(-32767, min(32767, y)))
            if pt == last:
                continue
            out.append(pt)
            last = pt
        if len(out) > 1 and out[0] == out[-1]:
            out.pop()
        return out if len(out) >= 3 else q0

    reg_shape, unit_shape, land_shape = [], [], []
    reg_rings, unit_rings, land_rings = [], [], []
    patch_rings, patch_shape = [], []
    before = 0
    for r in f['regions']:
        lens = []
        for ring in (r.get('rings') or []):
            before += len(ring) // 2
            pts = quant(ring)
            reg_rings.append(pts)
            lens.append(len(pts))
        reg_shape.append(lens)
        # rings_extra = 「补丁环」（格陵兰等无主陆地并入最近的区）。
        # **单独一层下发**：前端只填色、不描边。以前并进区环一起描边，第 4 个点就被描成一个
        # 方框——整片海岸碎格连起来就是用户说的「马赛克」。也不进 guild 的质心计算。
        plens = []
        for ring in (r.get('rings_extra') or []):
            before += len(ring) // 2
            pts = quant(ring)
            if len(pts) < 3:
                continue
            patch_rings.append(pts)
            plens.append(len(pts))
        patch_shape.append(plens)
    for u in f['units']:
        lens = []
        for ring in (u.get('rings') or []):
            before += len(ring) // 2
            pts = quant(ring)
            unit_rings.append(pts)
            lens.append(len(pts))
        unit_shape.append(lens)
    for ring in f['land']:
        before += len(ring) // 2
        land_rings.append(quant(ring, 10.0))     # 源里是 0.1°

    # 区环与单元环**一起**同步：`k=main` 的单元就是「这个区的全部地」，
    # 它们的环和区环逐点重合，必须同口径删才谈得上一致。
    nreg, nunit = len(reg_rings), len(unit_rings)
    # 补丁环必须**一起**参与同步去共线：它与区环共享顶点，单独处理就会出现
    # 「一侧有、一侧没有」（verify 的 split 检查会报）。
    zoned, _dropped = sync_drop(reg_rings + unit_rings + patch_rings)
    reg_rings = zoned[:nreg]
    unit_rings = zoned[nreg:nreg + nunit]
    patch_rings = zoned[nreg + nunit:]

    # 同步删点后每环的点数会变，重新按区/单元分组记长度
    reg_shape, idx = [], 0
    for r in f['regions']:
        # 这里只数 rings：rings_extra 已单独成层（见上）。数错会让前端按 shape 切分时
        # 把环拼到别的区上（2026-11-18 实测 228 帧 189 个环被判坏）。
        n = len(r.get('rings') or [])
        reg_shape.append([len(reg_rings[idx + i]) for i in range(n)])
        idx += n
    # 补丁环的点数同步后可能变，重记一遍
    patch_shape, idx2 = [], 0
    for r in f['regions']:
        n = len(r.get('rings_extra') or [])
        patch_shape.append([len(patch_rings[idx2 + i]) for i in range(n)])
        idx2 += n
    unit_shape, idx = [], 0        # 拆回两个列表后，unit 的索引从头开始
    for u in f['units']:
        n = len(u.get('rings') or [])
        unit_shape.append([len(unit_rings[idx + i]) for i in range(n)])
        idx += n
    land_rings = [drop_collinear(r) for r in land_rings]
    land_shape = [len(r) for r in land_rings]
    # 补丁环不做去共线：它们多是 1° 方格的直角，去掉任何一点就塌成线段
    rings = reg_rings + unit_rings + land_rings + patch_rings
    total = sum(len(p) for p in rings)
    head = bytearray()
    head += MAGIC
    head += struct.pack('<HHHH', len(f['regions']), len(f['units']), len(f['land']), int(SCALE))
    head += struct.pack('<I', total)
    for lens in reg_shape:
        uv(len(lens), head)
        for n in lens:
            uv(n, head)
    for lens in unit_shape:
        uv(len(lens), head)
        for n in lens:
            uv(n, head)
    for n in land_shape:
        uv(n, head)
    uv(len(patch_shape), head)
    for lens in patch_shape:
        uv(len(lens), head)
        for n in lens:
            uv(n, head)

    body = bytearray()
    for pts in rings:
        x0, y0 = pts[0]
        body += struct.pack('<hh', x0, y0)
        px, py = x0, y0
        for x, y in pts[1:]:
            put_zig(x - px, body)
            put_zig(y - py, body)
            px, py = x, y
    return bytes(head) + bytes(body), total, (len(f['regions']), len(f['units']), len(f['land']), len(patch_shape)), before


def _uv(buf, p):
    n = 0
    sh = 0
    i = p[0]
    while True:
        b = buf[i]
        i += 1
        n |= (b & 0x7F) << sh
        if not (b & 0x80):
            p[0] = i
            return n
        sh += 7


def _zz(buf, p):
    v = _uv(buf, p)
    return (v >> 1) if (v & 1) == 0 else -((v + 1) >> 1)


def decode(buf):
    """解回 [(x, y), ...] 的环列表（只给 --verify 用）。"""
    if buf[:4] != MAGIC:
        raise SystemExit('魔数不对')
    nR, nU, nL, sc = struct.unpack_from('<HHHH', buf, 4)
    total = struct.unpack_from('<I', buf, 12)[0]
    p = [16]

    def shape(cnt):
        out = []
        for _ in range(cnt):
            k = _uv(buf, p)
            out.append([_uv(buf, p) for _ in range(k)])
        return out

    reg_shape = shape(nR)
    unit_shape = shape(nU)
    land_shape = [_uv(buf, p) for _ in range(nL)]
    nP = _uv(buf, p)
    patch_shape = shape(nP)

    rings = []
    for lens in reg_shape + unit_shape:
        for n in lens:
            x0, y0 = struct.unpack_from('<hh', buf, p[0])
            p[0] += 4
            pts = [(x0, y0)]
            px, py = x0, y0
            for _ in range(n - 1):
                px += _zz(buf, p)
                py += _zz(buf, p)
                pts.append((px, py))
            rings.append(pts)
    for n in land_shape:
        x0, y0 = struct.unpack_from('<hh', buf, p[0])
        p[0] += 4
        pts = [(x0, y0)]
        px, py = x0, y0
        for _ in range(n - 1):
            px += _zz(buf, p)
            py += _zz(buf, p)
            pts.append((px, py))
        rings.append(pts)
    for lens in patch_shape:
        for n in lens:
            x0, y0 = struct.unpack_from('<hh', buf, p[0])
            p[0] += 4
            pts = [(x0, y0)]
            px, py = x0, y0
            for _ in range(n - 1):
                px += _zz(buf, p)
                py += _zz(buf, p)
                pts.append((px, py))
            rings.append(pts)
    return dict(nR=nR, nU=nU, nL=nL, nP=nP, scale=sc, total=total,
                patch_shape=patch_shape,
                reg_shape=reg_shape, unit_shape=unit_shape, land_shape=land_shape,
                rings=rings)


def check_ring(orig, new):
    """验证 new 是 orig 的循环子序列，且每个被删点精确落在保留点的连线上。

    返回 (ok, 最大偏差)。偏差用**整数叉积**（离弦距离 × 弦长），必须恒为 0：
    只要有一个点偏离，就说明删错了——共享边界会在那里裂开一道缝。
    """
    n, m = len(orig), len(new)
    if m < 3 or m > n:
        return False, -1
    start = -1
    for i, pt in enumerate(orig):
        if pt == new[0]:
            start = i
            break
    if start < 0:
        return False, -1
    worst = 0
    t = start
    for j in range(m):
        a = new[j]
        if orig[t] != a:
            return False, -1
        bx, by = new[(j + 1) % m]
        dx, dy = bx - a[0], by - a[1]
        t = (t + 1) % n
        guard = 0
        while orig[t] != (bx, by):
            px, py = orig[t]
            cr = abs(dx * (py - a[1]) - dy * (px - a[0]))
            if cr > worst:
                worst = cr
            t = (t + 1) % n
            guard += 1
            if guard > n:
                return False, -1
    return worst == 0, worst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--no-gzip', action='store_true')
    ap.add_argument('--verify', action='store_true')
    args = ap.parse_args()

    D = json.load(open(SRC, encoding='utf-8'))
    frames = D['frames']
    os.makedirs(OUT, exist_ok=True)

    # ── 属性：除 rings 之外的一切 ────────────────────────────────────
    attrs = {k: v for k, v in D.items() if k != 'frames'}
    attrs['frames'] = []
    for f in frames:
        g = {k: v for k, v in f.items() if k not in ('regions', 'units', 'land')}
        g['regions'] = [{k: v for k, v in r.items() if k != 'rings'} for r in f['regions']]
        g['units'] = [{k: v for k, v in u.items() if k != 'rings'} for u in f['units']]
        # land 只留环数（land_edge 用法见 landPath）
        attrs['frames'].append(g)
    attrs['_split'] = dict(v=1, scale=SCALE, landDeg=1,
                           doc='几何在 fNN.bin；本文件不含任何环坐标')

    araw = json.dumps(attrs, ensure_ascii=False, separators=(',', ':')).encode()
    open(os.path.join(OUT, 'attrs.json'), 'wb').write(araw)
    if not args.no_gzip:
        open(os.path.join(OUT, 'attrs.json.gz'), 'wb').write(gzip.compress(araw, 9))

    # ── 逐帧几何 ────────────────────────────────────────────────────
    index = []
    raw_sum = gz_sum = 0
    worst = 0.0
    for i, f in enumerate(frames):
        buf, total, counts, before = pack_frame(f)
        name = 'f%02d.bin' % i
        open(os.path.join(OUT, name), 'wb').write(buf)
        gz = b''
        if not args.no_gzip:
            gz = gzip.compress(buf, 9)
            open(os.path.join(OUT, name + '.gz'), 'wb').write(gz)
        raw_sum += len(buf)
        gz_sum += len(gz or buf)
        index.append(dict(ma=f['ma'], file=name, pts=total,
                          bytes=len(buf), gz=len(gz or buf),
                          regions=counts[0], units=counts[1], land=counts[2]))

        if args.verify:
            dec = decode(buf)
            src_rings = ([r for rr in f['regions'] for r in (rr.get('rings') or [])] +
                         [r for uu in f['units'] for r in (uu.get('rings') or [])] +
                         [r for r in f['land']] +
                         [r for rr in f['regions'] for r in (rr.get('rings_extra') or [])])
            divs = ([1.0] * (len(src_rings) - len(f['land']) - len(
                        [r for rr in f['regions'] for r in (rr.get('rings_extra') or [])])) +
                    [10.0] * len(f['land']) +
                    [1.0] * len([r for rr in f['regions'] for r in (rr.get('rings_extra') or [])]))
            assert len(dec['rings']) == len(src_rings), '环数不符'
            assert dec['total'] == total
            bad = 0
            devi = 0
            for a, b, dv in zip(src_rings, dec['rings'], divs):
                orig = [(int(round(a[2*i] / dv * SCALE)), int(round(a[2*i+1] / dv * SCALE)))
                        for i in range(len(a) // 2)]
                # 与 `quant` 同口径：先去掉连续重复点，再比「只删共线」
                o2 = []
                for pt in orig:
                    if not o2 or o2[-1] != pt:
                        o2.append(pt)
                if len(o2) > 1 and o2[0] == o2[-1]:
                    o2.pop()
                orig = o2 if len(o2) >= 3 else orig
                if len(orig) < 3:
                    continue
                ok, cr = check_ring(orig, b)
                if not ok:
                    bad += 1
                elif cr > 0:
                    devi += 1
            worst = max(worst, devi)
            assert bad == 0, '%s：%d 个环不是「只删点」的' % (name, bad)

            # ── 共享边一致性（v2.201）─────────────────────────────────
            # 同步删点的**定义**是：一个顶点要么在所有引用它的环里都在，要么
            # 都不在。这里直接验它——按顶点收集"哪些环用过它"，逐顶点比对
            # 删点前后的集合。不成立就说明交界处会出现"一侧有点、一侧没有"。
            # 参与同步的是 区+单元+补丁（不含 land）。层的顺序是 reg, unit, land, patch，
            # 所以要把 land 那一段跳过去再比。
            nRU = len([r for rr in f['regions'] for r in (rr.get('rings') or [])]) + \
                  len([r for uu in f['units'] for r in (uu.get('rings') or [])])
            nL, nP = len(f['land']), len([r for rr in f['regions']
                                          for r in (rr.get('rings_extra') or [])])

            def by_vertex(rings):
                m = {}
                for ri, r in enumerate(rings):
                    for pt in r:
                        m.setdefault(pt, set()).add(ri)
                return m
            keep_idx = list(range(nRU)) + list(range(nRU + nL, nRU + nL + nP))
            vb = by_vertex([[(int(round(a[2*i]/dv*SCALE)), int(round(a[2*i+1]/dv*SCALE)))
                              for i in range(len(a)//2)]
                            for k in keep_idx
                            for a, dv in [(src_rings[k], divs[k])]])
            va = by_vertex([dec['rings'][k] for k in keep_idx])
            split = 0
            for pt, before_set in vb.items():
                after = va.get(pt, set())
                if after != before_set and after:
                    split += 1
            if split:
                det = [(pt, sorted(vb[pt]), sorted(va.get(pt, set())))
                       for pt in vb if va.get(pt) and va[pt] != vb[pt]]
                print('  ! %s 不一致：%s' % (name, det[:3]))
            assert split == 0, '%s：%d 个顶点在共享边上"一侧有、一侧没有"' % (name, split)
            print('  %s  %6d 点（原 %6d，%3.0f%%） %5.1f→%5.1f KB  环 %d 只删点、'
                  '共享边顶点 %d 个全部一致'
                  % (name, total, before, 100.0 * total / before,
                     len(buf) / 1024, (len(gz) or len(buf)) / 1024, len(src_rings), len(vb)))

    json.dump(dict(frames=index, scale=SCALE), open(os.path.join(OUT, 'index.json'), 'w'),
              ensure_ascii=False, separators=(',', ':'))

    rep = dict(
        srcMB=os.path.getsize(SRC) / 1048576,
        attrsKB=len(araw) / 1024,
        attrsGzKB=os.path.getsize(os.path.join(OUT, 'attrs.json.gz')) / 1024
                  if not args.no_gzip else None,
        geomRawMB=raw_sum / 1048576,
        geomGzMB=gz_sum / 1048576,
        perFrameKB=gz_sum / len(frames) / 1024,
        frames=len(frames),
        verifyOffChord=(worst if args.verify else None),
    )
    json.dump(rep, open(os.path.join(OUT, 'report.json'), 'w'), ensure_ascii=False, indent=1)
    print('\n属性 %.1f KB（gz %.1f KB）；几何 %d 帧 %.2f MB → gz %.2f MB（单帧 %.0f KB）'
          % (rep['attrsKB'], rep['attrsGzKB'] or 0, len(frames),
             rep['geomRawMB'], rep['geomGzMB'], rep['perFrameKB']))
    if args.verify:
        print('校验：每个环都只是「删掉共线点」，没有任何点偏离弦（%d 处）' % worst)
    print('→ %s' % OUT)


if __name__ == '__main__':
    main()
