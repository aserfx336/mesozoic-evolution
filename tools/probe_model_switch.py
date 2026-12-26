# -*- coding: utf-8 -*-
"""换基准模型之前，先量：Matthews2016 到底比现在这套（PALEOMAP + 一堆补丁）好多少。

为什么要先量
------------
现在的地图不是「PALEOMAP」，是「PALEOMAP + 五层补丁」：

  · `build_eastasia_rigid` + `build_ea_shift`：东亚十四个小板按 ΔR 搬 19°（228 Ma）
  · `build_block_tpw`：全局真极移（Hou 2024 的 147 Ma 往返）
  · `build_block_fix`：伊朗/阿富汗/印度/马达加斯加钉回岸线
  · `ANCHOR` 29 块手调纬度（南极、澳洲整组是手填的）
  · `MANUAL` 里 22 条「不采信模型」的理由

这五层全是为了补 PALEOMAP 的三个毛病：增生地体当欧亚转、南极偏北 30°、
东亚古纬度偏 15°。**换模型的目的就是把这些补丁换成模型自己算的**。
所以换之前必须先答一个问题：M16 在这三件事上真的更好吗？好在多少？

判据用**文献**，不用「像不像原来那张表」——原来那张表本身就是补丁堆出来的。

用法：
    python tools/probe_model_switch.py            # 全部对照
    python tools/probe_model_switch.py --table    # 只出 M16 块表
"""

import json
import math
import os
import sys

import numpy as np
import pygplates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import compare_models as CM          # noqa: E402
import reanchor as R                 # noqa: E402
import world_model as G              # noqa: E402
import rotlib as RL                  # noqa: E402

LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
OUT = os.path.join(ROOT, 'data', 'paleo_blocks_matthews2016.json')

# 文献块 → 我们块表里的地体（与 check_blocks_vs_lit 同一张表）
TERRANE = {
    'blk_northchina': 'nchi', 'blk_southchina': 'schi', 'blk_tarim': 'tarim',
    'blk_india': 'indi', 'blk_india_tethyan': 'indi', 'blk_madagascar': 'indi',
    'blk_australia': 'aus', 'blk_antarctica_east': 'anta',
}


def build_table(model='Matthews16'):
    """逐片重建：每块 2–3 个现代采样点，取中位纬度/经度，极差记 rng。

    与 `reanchor.fetch` 走 GWS 不同，这里直接吃本地 .rot：
    换模型时点表与岸线必须是**同一份旋转文件**，否则又会拼出混血点。
    """
    mod = CM.load(model, 'matthews2016' if model.lower().startswith('m') else '')
    if mod is None:
        raise SystemExit('载入 %s 失败' % model)
    rot, part = mod
    times = [s.ma for s in G.SLICES]
    out = {}
    for bid, pts in R.PTS.items():
        e = {'lon': [], 'lat': [], 'rng': [], 'n': [], 'pid': None}
        for ma in times:
            got, pids = [], []
            for lon, lat in pts:
                try:
                    r = part.partition_point(pygplates.PointOnSphere(lat, lon))
                    if r is None:
                        continue
                    pid = r.get_feature().get_reconstruction_plate_id()
                    q = rot.get_rotation(ma, pid) * pygplates.PointOnSphere(lat, lon)
                    qlat, qlon = q.to_lat_lon()
                    got.append((((qlon + 180) % 360) - 180, qlat))
                    pids.append(pid)
                except Exception:
                    continue
            if not got:
                for k in ('lon', 'lat', 'rng', 'n'):
                    e[k].append(None)
                continue
            la = sorted(v[1] for v in got)
            lo = sorted(v[0] for v in got)
            e['lon'].append(round(lo[len(lo) // 2], 2))
            e['lat'].append(round(la[len(la) // 2], 2))
            e['rng'].append(round(la[-1] - la[0], 1))
            e['n'].append(len(got))
            e['pid'] = e['pid'] or pids[0]
        # 平滑：旋转模型每 10–20 Myr 换一个 stage，点在边界上会跳（reanchor 同款
        # 3 点加权滤波）。**平滑不破坏刚体性**：同一板块的块只差一个常数，
        # 线性滤波严格保留它。
        out[bid] = dict(lon=R.smooth(e['lon']), lat=R.smooth(e['lat']),
                        rng=e['rng'], n=e['n'], pid=e['pid'], pts=pts,
                        raw_lon=e['lon'], raw_lat=e['lat'])
    return out, times


def cur_lat(tid, bid, si):
    """现在这张表的纬度（走 world_model，含所有补丁）。"""
    return G.block_lat(tid, bid, si)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(LIT, encoding='utf-8'))
    byid = {it['id']: it for it in lit['items']}
    tab, times = build_table()
    json.dump({'_doc': 'Matthews2016 的逐块古位置（本地 .rot 重建，'
                       '每块 2–3 个现代采样点取中位）。tools/probe_model_switch.py 生成。',
               '_model': 'Matthews16', 'times': times, 'blocks': tab},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→ %s（%d 块）\n' % (OUT, len(tab)))

    # ── 一、古纬度：文献 vs 两套模型 ──
    print('一、古纬度核对（文献 = lit_db_v2；「现表」含全部补丁；「M16」= 模型原值）')
    print('%-22s %5s %8s %8s %8s %7s %7s' %
          ('条目', 'Ma', '文献', '现表', 'M16', '|现表|', '|M16|'))
    tot = {'cur': [], 'm16': []}
    for it in lit['items']:
        tid = TERRANE.get(it['id'])
        if not tid or not it.get('palaeolat'):
            continue
        curve = sorted(((float(a), float(b)) for a, b in it['palaeolat']),
                       reverse=True)
        ref = it.get('ref')
        for si, t in enumerate(times):
            if min(abs(t - a) for a, _ in curve) > 10:
                continue                       # 只有内插值的时刻不判
            hi, lo = curve[0][0], curve[-1][0]
            if not (lo - 4 <= t <= hi + 4):
                continue
            want = None
            for (a0, v0), (a1, v1) in zip(curve, curve[1:]):
                if a1 <= t <= a0:
                    want = v0 + (v1 - v0) * ((a0 - t) / (a0 - a1))
                    break
            if want is None:
                want = curve[0][1] if t >= hi else curve[-1][1]
            # 取该地体里现代位置离参考点最近的块
            best = None
            for b in G.BLOCKS.get(tid, []):
                pts = R.PTS.get(b[0])
                if not pts or b[0] not in tab:
                    continue
                mlon = sorted(p[0] for p in pts)[len(pts) // 2]
                mlat = sorted(p[1] for p in pts)[len(pts) // 2]
                d = CM.gcd(ref[0], ref[1], mlon, mlat) if ref else 0
                if best is None or d < best[0]:
                    best = (d, b[0])
            if best is None:
                continue
            bid = best[1]
            c = cur_lat(tid, bid, si)
            m = tab[bid]['lat'][si]
            if c is None or m is None:
                continue
            tot['cur'].append(abs(c - want))
            tot['m16'].append(abs(m - want))
            print('%-22s %5d %8.1f %8.1f %8.1f %7.1f %7.1f'
                  % (it['zh'][:20], t, want, c, m, abs(c - want), abs(m - want)))
    if tot['cur']:
        cur, m16 = np.array(tot['cur']), np.array(tot['m16'])
        print('  ── 平均绝对差：现表 %.2f°（最大 %.1f）  M16 %.2f°（最大 %.1f）'
              % (cur.mean(), cur.max(), m16.mean(), m16.max()))
        print('  ── M16 更好的 %d 行，更差的 %d 行'
              % (int((m16 < cur - 0.5).sum()), int((m16 > cur + 0.5).sum())))

    # ── 二、东亚：ΔR 还需要吗 ──
    print('\n二、东亚：M16 的华北/华南 vs 刚体表（若已接近，ΔR 可以退役）')
    print('%-6s' % '' + ''.join('%7d' % t for t in times))
    for tid, bs in (('nchi', ['ordos', 'yanliao', 'jiao']),
                    ('schi', ['sich', 'xia', 'you'])):
        d = []
        for si in range(len(times)):
            rig = [cur_lat(tid, b, si) for b in bs]
            m16 = [tab[b]['lat'][si] for b in bs if b in tab]
            if not rig or not m16:
                d.append(None)
                continue
            d.append(float(np.mean(rig)) - float(np.mean(m16)))
        print('%-6s' % tid + ''.join('%7.1f' % x if x is not None else '      -'
                                     for x in d))

    # ── 三、南极：M16 把它放在哪 ──
    print('\n三、南极/澳洲（文献：南极应盖住南极点；横贯南极 201 Ma 要 4–12 °C ≈ −72° 以南）')
    print('%-6s' % '' + ''.join('%7d' % t for t in times))
    for bid in ('eant', 'trams', 'pen', 'waus', 'eaus', 'tas'):
        if bid not in tab:
            continue
        print('%-6s' % bid + ''.join('%7.1f' % x if x is not None else '      -'
                                     for x in tab[bid]['lat']))

    # ── 四、刚体性：地体内两两角距是否随片漂 ──
    print('\n四、刚体性自检（同一地体内两块，角距极差；>1.5° 说明逐点取中位把刚体拆了）')
    for tid, bs in G.BLOCKS.items():
        bs = [b[0] for b in bs if b[0] in tab]
        if len(bs) < 2:
            continue
        worst = 0.0
        pair = ''
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                ds = []
                for si in range(len(times)):
                    a = (tab[bs[i]]['lon'][si], tab[bs[i]]['lat'][si])
                    b = (tab[bs[j]]['lon'][si], tab[bs[j]]['lat'][si])
                    if None in a or None in b:
                        continue
                    ds.append(CM.gcd(a[0], a[1], b[0], b[1]))
                if len(ds) > 2 and max(ds) - min(ds) > worst:
                    worst = max(ds) - min(ds)
                    pair = bs[i] + '–' + bs[j]
        if worst > 1.5:
            print('  %-6s %-16s 极差 %.1f°' % (tid, pair, worst))


if __name__ == '__main__':
    main()
