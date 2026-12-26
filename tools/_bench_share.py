# -*- coding: utf-8 -*-
"""把「一个区的物种平衡数量」拆到函数级：谁被调了多少次、各花多少时间。

目的：回答「为什么不能靠同化率一次算完」。把 _solve_core / lv_allowed /
_gauss / alpha_pair 的调用次数与耗时分别记账，看慢在哪一层。
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild as G, season as SE

STAT = {}


def wrap(name, fn):
    def f(*a, **kw):
        d = STAT.setdefault(name, [0, 0.0])
        t = time.perf_counter()
        r = fn(*a, **kw)
        d[0] += 1
        d[1] += time.perf_counter() - t
        return r
    return f


G._solve_core = wrap('_solve_core', G._solve_core)
G.lv_allowed = wrap('lv_allowed', G.lv_allowed)
G.lv_equilibrium = wrap('lv_equilibrium', G.lv_equilibrium)
G._gauss = wrap('_gauss', G._gauss)
G.alpha_pair = wrap('alpha_pair', G.alpha_pair)
G.predation_pressure = wrap('predation_pressure', G.predation_pressure)
G.core_capacity = wrap('core_capacity', G.core_capacity)
G.solve_region = wrap('solve_region', G.solve_region)


def main():
    t0 = time.perf_counter()
    rm, br, by_id = G.load_all()
    rec = G.record_counts(by_id)
    occ = G.build_occ(rm, br, by_id)
    corr = SE.load_corridor(rm, SE.land_of)
    print('载入 %.2f s' % (time.perf_counter() - t0))

    # 挑一帧中等规模
    fr = next(f for f in rm['frames'] if f['ma'] == 168)
    fi = rm['frames'].index(fr)
    print('帧 %g Ma，%d 个区' % (fr['ma'], len(fr['regions'])))

    t = time.perf_counter()
    pools = list(G.assemble_frame(fr, br, by_id, occ, fi))
    print('装配 %d 区  %.2f s  平均池 %.1f'
          % (len(pools), time.perf_counter() - t,
             sum(len(p[1]) for p in pools) / max(len(pools), 1)))

    for k in STAT:
        STAT[k] = [0, 0.0]
    t = time.perf_counter()
    tot_n = 0
    for region, pool, src, nf, ev in pools:
        sp = G.build_species(pool, ev, rec)
        if not sp:
            continue
        res, diag = G.solve_region(sp, G.main_biome(region),
                                   region['area'] * G.AREA_UNIT,
                                   aridity=region.get('dry', 0) / 12.0)
        tot_n += len(res)
    wall = time.perf_counter() - t
    print('\n群落求解 %d 区  %.2f s  (%.1f ms/区)  存活物种合计 %d'
          % (len(pools), wall, wall / max(len(pools), 1) * 1000, tot_n))
    print('\n%-22s %8s %9s %7s' % ('函数', '调用数', '总耗时 s', '占比'))
    for k, (c, s) in sorted(STAT.items(), key=lambda kv: -kv[1][1]):
        print('%-22s %8d %9.3f %6.1f%%' % (k, c, s, 100 * s / wall))
    print('\n每区平均：_solve_core %.1f 次，_gauss %.1f 次'
          % (STAT['_solve_core'][0] / len(pools), STAT['_gauss'][0] / len(pools)))


if __name__ == '__main__':
    main()
