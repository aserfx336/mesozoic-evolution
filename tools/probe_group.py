# -*- coding: utf-8 -*-
"""逐维分配 vs 压成标量：优势种、生物量、体型-密度斜率。

用法：
    python tools/probe_group.py             # 5 帧抽样，两套算法对比
    python tools/probe_group.py 168         # 单帧细看
"""
import math
import sys
import time

sys.path.insert(0, 'tools')
import guild as G          # noqa: E402
import intake as IT        # noqa: E402
import habitat as HB       # noqa: E402


def slope(xs, ys):
    n = len(xs)
    if n < 3:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    a = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sum((x - mx) ** 2 for x in xs)
    return a / b if b else 0.0


def run(cases, fn, label):
    xs, ys, bm, big, dom, kept, nreg = [], [], [], [], [], 0, 0
    t0 = time.perf_counter()
    for ma, region, sp, biome, area, ch, sh in cases:
        N, info = fn(sp, ch, area, biome, ma, sh)
        nreg += 1
        alive = [(i, N[i]) for i in range(len(sp)) if N[i] >= G.MVP_ABS]
        kept += len(alive)
        hb = [(i, N[i] * sp[i]['m']) for i, _ in alive if sp[i]['g'] == 'herb']
        tot_b = sum(b for _, b in hb) / area
        bm.append(tot_b)
        if hb and tot_b > 0:
            dom.append(max(b for _, b in hb) / area / tot_b)
        for i, _ in alive:
            if sp[i]['g'] == 'herb' and sp[i]['m'] > 5000:
                big.append(N[i] / area)
            xs.append(math.log10(sp[i]['m']))
            ys.append(math.log10(N[i] / area))
    dt = time.perf_counter() - t0
    bm.sort()
    big.sort()
    dom.sort()
    print('%-14s 生物量 %5.0f  大植食 %.4f  优势度 %.2f  Damuth %+.3f  共存 %4.1f  %5.2f ms/区'
          % (label, bm[len(bm) // 2], big[len(big) // 2] if big else 0,
             dom[len(dom) // 2] if dom else 0, slope(xs, ys), kept / max(nreg, 1),
             1000 * dt / max(nreg, 1)))
    return bm[len(bm) // 2], kept / max(nreg, 1)


def build(frames):
    rm, br, by_id = G.load_all()
    rec = G.record_counts(by_id)
    occ = G.build_occ(rm, br, by_id)
    out = []
    for ma in frames:
        fr = next(f for f in rm['frames'] if abs(f['ma'] - ma) < 0.01)
        fi = rm['frames'].index(fr)
        for region, pool, src, nf, ev in G.assemble_frame(fr, br, by_id, occ, fi):
            sp = G.build_species(pool, ev, rec)
            if len(sp) < 3:
                continue
            biome = G.main_biome(region)
            area = region['area'] * G.AREA_UNIT
            ch = G.channels_of(region) or G.EC.channels(biome)
            sh = HB.flora_mix(region.get('biomes'), ma)
            out.append((ma, region, sp, biome, area, ch, sh))
    return out


def main():
    frames = [228, 198, 168, 123, 66]
    arg = sys.argv[1] if len(sys.argv) > 1 else ''
    if arg:
        frames = [float(x) for x in arg.split(',')]
    cases = build(frames)
    print('样本 %d 区，%d 帧' % (len(cases), len(frames)))
    print()
    run(cases, lambda sp, ch, a, b, ma, sh: IT.solve_full(sp, ch, a, b, ma=ma), '压成标量')
    run(cases, lambda sp, ch, a, b, ma, sh: IT.solve_groups(sp, ch, a, b, ma=ma), '逐维·单生境')
    run(cases, lambda sp, ch, a, b, ma, sh: IT.solve_groups(sp, ch, a, b, ma=ma, shares=sh), '逐维·混合植被')

    # 单物种极限（与 core_capacity 对照）
    print()
    ratios = []
    for ma, region, sp, biome, area, ch, sh in cases[:40]:
        for s in sp:
            if s['g'] != 'herb':
                continue
            K = G.core_capacity(s, biome, area, ch=ch, ma=ma, shares=sh)
            if K <= 1e-9:
                continue
            N, _ = IT.solve_groups([s], ch, area, biome, ma=ma, shares=sh)
            ratios.append(N[0] / K)
            if len(ratios) >= 60:
                break
        if len(ratios) >= 60:
            break
    ratios.sort()
    print('单物种 实际/独占承载力（同口径，含水草）：中位 %.3f  p10 %.3f  p90 %.3f'
          % (ratios[len(ratios) // 2], ratios[len(ratios) // 10],
             ratios[len(ratios) * 9 // 10]))


if __name__ == '__main__':
    main()
