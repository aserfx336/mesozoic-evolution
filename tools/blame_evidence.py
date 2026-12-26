"""矛盾条目到底该怪谁：地图，还是模型？

`check_map_vs_evidence.py` 判「落陆/落海」是个二值判断，没有容差。但同一个点
在不同板块模型里的古坐标能差好几度——差几度就足以让一个岸边的点从陆变海。
所以「落海」这件事要先问一句：**这个偏差，比模型本身的分歧大吗？**

做法：
  1. 拿每条矛盾证据，用 N 套模型各算一次古坐标；
  2. 算它与「地图所用模型（PALEOMAP）」的距离——这是模型分歧；
  3. 再算它到最近海岸线的距离——这是地图偏差；
  4. 两者比大小。
       · 地图偏差 ≤ 模型分歧  → 判不了，属"模型不确定"
       · 地图偏差 >  2×模型分歧 → 地图确实错了

用法：python tools/blame_evidence.py
"""

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import check_map_vs_evidence as C
import compare_models as M


def nearest_coast(rs, lon, lat):
    best, bp = 1e9, None
    for r in rs:
        for x, y in r:
            d = math.hypot((x - lon) * math.cos(math.radians(lat)), y - lat)
            if d < best:
                best, bp = d, (x, y)
    return best, bp


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    morph = json.load(open(os.path.join(ROOT, 'data', 'coast_morph_v1.json'),
                           encoding='utf-8'))
    D = json.load(open(os.path.join(ROOT, 'data', 'evidence_v2.json'),
                       encoding='utf-8'))

    mods, refs = [], {}
    for nm, d, src, rf in M.MODELS:
        m = M.load(nm, d)
        if m:
            mods.append((nm, m))
            refs[nm] = rf
    # 模型分歧只能拿**同一参考系**比。跨参考系（地幔 vs 古地磁）差的是
    # 真极漂移有没有校正，整体可差 10–20°，那不是「模型算得不一样」，
    # 是「量的定义不一样」。混在一起算，会把每条都判成「判不了」。
    same = [nm for nm in refs if refs[nm] == refs.get('PALEOMAP', 'pmag')]
    mods = [(n, m) for n, m in mods if n in same]
    print('可用模型（仅古地磁参考系）：%s\n' % '、'.join(m[0] for m in mods))

    base = 'PALEOMAP'
    rows = []
    cache = {}
    for it in D['items']:
        ma, lon, lat, exp = C.pull(it)
        if exp in ('skip', 'coast') or lon is None or ma is None:
            continue
        k = round(ma, 1)
        if k not in cache:
            cache[k] = C.rings_at(morph, k)
        rs = cache[k]
        on = C.inside(rs, C.norm(lon), lat)
        if on == (exp == 'land'):
            continue                            # 只处理矛盾条目
        # 模型分歧：同一点在不同模型里的古坐标距离
        vs = [(nm, M.paleo(m, lon, lat, ma)) for nm, m in mods]
        vs = [(nm, v) for nm, v in vs if v]
        if base not in [nm for nm, _ in vs] or len(vs) < 2:
            continue
        p0 = dict(vs)[base]
        spread = max(M.gcd(p0[0], p0[1], v[0], v[1]) * 111.19
                     for _, v in vs)
        dcoast, bp = nearest_coast(rs, C.norm(lon), lat)
        rows.append(dict(name=it['name'], ma=ma, exp=exp,
                         miss=dcoast * 111.19, spread=spread,
                         years=vs, on='海' if not on else '陆'))

    rows.sort(key=lambda r: -(r['miss'] / max(1.0, r['spread'])))
    print('%-24s %5s %6s %8s %8s %7s  %s'
          % ('证据', 'Ma', '应', '地图偏km', '模型差km', '比值', '判定'))
    for r in rows:
        ratio = r['miss'] / max(1.0, r['spread'])
        if ratio <= 1.0:
            verdict = '判不了（模型分歧 ≥ 地图偏差）'
        elif ratio <= 2.0:
            verdict = '存疑'
        else:
            verdict = '**地图错**'
        print('%-24s %5d %6s %8.0f %8.0f %7.1f  %s'
              % (r['name'][:24], r['ma'],
                 '陆' if r['exp'] == 'land' else '海',
                 r['miss'], r['spread'], ratio, verdict))

    hard = [r for r in rows if r['miss'] > 2 * max(1.0, r['spread'])]
    soft = [r for r in rows if r['miss'] <= max(1.0, r['spread'])]
    print('\n合计 %d 条矛盾：%d 条判不了 / 存疑 %d 条 / 地图确实错 %d 条'
          % (len(rows), len(soft), len(rows) - len(hard) - len(soft),
             len(hard)))
    if hard:
        print('地图确实错的：')
        for r in hard:
            print('  %s（%d Ma，偏 %.0f km，模型只差 %.0f km）'
                  % (r['name'], r['ma'], r['miss'], r['spread']))

    json.dump(rows, open(os.path.join(ROOT, 'data', 'blame.json'), 'w',
                         encoding='utf-8'), ensure_ascii=False, indent=1,
              default=str)


if __name__ == '__main__':
    main()
