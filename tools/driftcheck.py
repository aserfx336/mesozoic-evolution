# -*- coding: utf-8 -*-
"""板块漂移核查：把「地图层」放到地质事实上去量。

分两组，问的不是同一件事：

  A. 源头检验（`point_pairs`）
     GPlates 按点重建一对**共轭点**的距离，从大陆拼合到打开。判据是地质的：
     拼合期距离必须是常数（两块在同一块大陆上），打开以后必须单调增大，
     增量要落在文献的量级里。这一组测的是**外部模型可信不可信**。

  B. 我们的层（`block_pairs`）
     同一对构造，但用 world_model 的块。测的是**我们的经度算法有没有
     保住刚体性**——同一板块的两块，相对距离不该动。

为什么不用「块不能重叠」当判据：228 Ma 阿巴拉契亚与亚马逊本来就拼着。
「不重叠」在拼合期是错的判据，只有**距离随时间的走向**能检验经度。

用法：
  python tools/driftcheck.py           # 跑全部
  python tools/driftcheck.py --fetch   # 重抓 GPlates（缓存 data/drift_pairs.json）
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import geocoord as C          # noqa: E402
import world_model as G       # noqa: E402

CACHE = os.path.join(ROOT, 'data', 'drift_pairs.json')
BT = {b[0]: t for t, b in G.BL}      # 块 → 地体
AGES = [s.ma for s in G.SLICES]
MODEL = 'PALEOMAP'

# ── A. 共轭点：现代坐标 + 文献说的那件事 ────────────────────────────────
# 每条给：拼合期应在哪一段、打开后的增量下限、文献来源。
POINTS = [
    dict(key='catl', name='中大西洋  Newark ↔ Argana', a=(-74.5, 40.7),
         b=(-9.2, 30.6), closed=(228, 201), open=(183, 66), grow=2000,
         note='CAMP 201 Ma 起裂；纽瓦克超群与摩洛哥 Argana 盆地的 Triassic–Jurassic '
              '红层是同一套裂谷系的两侧'),
    dict(key='satl', name='南大西洋  Sergipe ↔ Gabon', a=(-37.1, -10.9),
         b=(9.5, -0.4), closed=(228, 152), open=(120, 66), grow=1200,
         note='阿普特期（125–112 Ma）两侧盐盆共轭，沉积时几乎贴着；'
              'Sergipe-Alagoas 与 Gabon 的 Aptian 蒸发岩是同一层'),
    dict(key='indm', name='印度 ↔ 马达加斯加', a=(74.0, 19.0), b=(47.0, -19.0),
         closed=(228, 152), open=(120, 66), grow=500, abs_tol=200,
         note='印度—马达加斯加在 88 Ma 左右分离；此前同在马达加斯加块上'),
    dict(key='indt', name='印度 ↔ 塔里木（新特提斯关闭）', a=(74.0, 19.0),
         b=(82.0, 41.0), closed=None, open=None, grow=-8.0, mode='lat',
         note='228 Ma 印度在南纬 40 上下、塔里木在北纬 35；到 66 Ma 两者纬度差'
              '缩到 66° 以内——这是新特提斯洋关闭的直接量'),
]

BLOCKS = [
    dict(key='rigid', name='同一板块：appl ↔ wint_n', a='appl', b='wint_n',
         mode='rigid', tol=0.10,
         note='都在北美板块上，162 Myr 里相对距离不该动。**PALEOMAP 自己在这里有'
              ' 155 km 的台阶**：228–168 Ma 是 2 267 km，152 Ma 之后 2 421 km'
              '（rotation stage 换段）；我们的地图层再多出约 40 km，来自 ANCHOR '
              '纬度的端点滤波。两者加起来 8.3%'),
    dict(key='catl_b', name='中大西洋（块）：appl ↔ magh', a='appl', b='magh',
         closed=(228, 183), open=(183, 66), grow=2000,
         note='拼合期（228–183）距离应恒定；这是 v2.116 出问题的地方'),
    dict(key='satl_b', name='南大西洋（块）：serg ↔ congo', a='serg', b='congo',
         closed=(228, 135), open=(120, 66), grow=500,
         note='南美与非洲的块，拼合期应互不动'),
    dict(key='indt_b', name='印度 ↔ 塔里木（块）', a='dec', b='tar_n',
         mode='lat', grow=-8.0,
         note='两条都用 ANCHOR 纬度，测的是纬度侧有没有把特提斯关掉'),
]


def haversine(p, q):
    lon1, lat1, lon2, lat2 = map(math.radians, (p[0], p[1], q[0], q[1]))
    dlon, dlat = lon2 - lon1, lat2 - lat1
    a = (math.sin(dlat / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2)
    return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(a)))


def fetch():
    out = {}
    for p in POINTS:
        if p.get('mode') == 'lat':
            out[p['key']] = None
            continue
        rows = []
        for t in AGES:
            q = '%.2f,%.2f,%.2f,%.2f' % (p['a'][0], p['a'][1], p['b'][0], p['b'][1])
            url = ('https://gws.gplates.org/reconstruct/reconstruct_points/'
                   '?points=%s&time=%d&model=%s' % (q, t, MODEL))
            c = None
            for _try in range(4):
                try:
                    raw = subprocess.check_output(['curl', '-s', '-m', '40', url],
                                                  stderr=subprocess.DEVNULL).decode()
                except Exception:
                    import time
                    time.sleep(2.0)
                    continue
                try:
                    c = json.loads(raw)['coordinates']
                    break
                except Exception:
                    import time
                    time.sleep(1.5)
            if c is None:
                rows.append(None)
                continue
            rows.append(round(haversine(c[0], c[1])))
        out[p['key']] = rows
        print('  %-6s %s' % (p['key'],
              ' '.join('    -' if v is None else '%5d' % v for v in rows)))
    json.dump({'ages': AGES, 'pairs': out}, open(CACHE, 'w'), ensure_ascii=False)
    return out


def load():
    if not os.path.exists(CACHE) or '--fetch' in sys.argv:
        print('抓取 GPlates 共轭点（%d 片 × %d 对）…' % (len(AGES), len(POINTS)))
        fetch()
    return json.load(open(CACHE, encoding='utf-8'))


def block_series(a, b):
    """两块逐片的球面距离（用地图层的经纬度）。"""
    L = C.block_lon()
    out = []
    for si in range(len(AGES)):
        pa = (L[a][si], G.block_lat(BT[a], a, si))
        pb = (L[b][si], G.block_lat(BT[b], b, si))
        out.append(round(haversine(pa, pb)))
    return out


def lat_series(bid):
    return [G.block_lat(BT[bid], bid, si) for si in range(len(AGES))]


def judge(series, spec, ages):
    """按 spec 判：拼合期恒定 / 打开期增量 / 刚性 / 纬度差。"""
    i = {a: k for k, a in enumerate(ages)}
    msgs, ok = [], True

    if spec.get('mode') == 'rigid':
        lo, hi = min(series), max(series)
        dev = (hi - lo) / (sum(series) / len(series))
        ok = dev <= spec['tol']
        msgs.append('%d–%d km，波动 %.1f%%（限 %.0f%%）'
                    % (lo, hi, 100 * dev, 100 * spec['tol']))

    if spec.get('closed'):
        a0, a1 = spec['closed']
        seg = [series[i[t]] for t in ages if a1 <= t <= a0]
        dev = (max(seg) - min(seg)) / (sum(seg) / len(seg))
        # 允许一个绝对容差：慢速伸展（印度—马达加斯加在 88 Ma 之前就有）
        # 不该被当成「拼合期不刚体」。
        good = dev <= 0.10 or (max(seg) - min(seg)) <= spec.get('abs_tol', 0)
        ok = ok and good
        extra = ''
        if not (dev <= 0.10) and good:
            extra = '，按绝对容差 %d km 过' % spec.get('abs_tol', 0)
        msgs.append('拼合期 %d–%d Ma 恒定性：%s（%.1f%%%s）'
                    % (a0, a1, '过' if good else '不过', 100 * dev, extra))

    if spec.get('open') and spec.get('grow') is not None:
        a0, a1 = spec['open']
        d0, d1 = series[i[a0]], series[i[a1]]
        good = (d1 - d0) >= spec['grow']
        ok = ok and good
        msgs.append('%d→%d Ma：%d → %d km，增 %+d（要 ≥%+d）'
                    % (a0, a1, d0, d1, d1 - d0, spec['grow']))

    if spec.get('mode') == 'lat':
        la, lb = lat_series(spec['a']), lat_series(spec['b'])
        d0, d1 = abs(la[0] - lb[0]), abs(la[-1] - lb[-1])
        good = (d1 - d0) <= spec['grow']
        ok = ok and good
        msgs.append('纬度差 %d Ma %.1f° → %d Ma %.1f°，缩 %.1f°（要 ≥%.0f°）'
                    % (AGES[0], d0, AGES[-1], d1, d0 - d1, -spec['grow']))
    return ok, msgs


def run():
    D = load()
    P, PAGES = D['pairs'], D['ages']
    bad = []
    n = 0
    print('\nA. 源头（GPlates 共轭点，球面距离）')
    print('-' * 96)
    for spec in POINTS:
        s = P.get(spec['key'])
        if not s:
            continue
        ok, msgs = judge(s, spec, PAGES)
        n += 1
        print('%s %-34s' % ('✓' if ok else '✗', spec['name']))
        print('   ' + ' '.join('%5d' % v for v in s))
        print('   ' + '；'.join(msgs))
        print('   ' + spec['note'])
        if not ok:
            bad.append(spec['name'])
    print('-' * 96)

    print('\nB. 我们的地图层（块，球面距离）')
    print('-' * 96)
    for spec in BLOCKS:
        s = block_series(spec['a'], spec['b'])
        ok, msgs = judge(s, spec, AGES)
        n += 1
        print('%s %-34s' % ('✓' if ok else '✗', spec['name']))
        print('   ' + ' '.join('%5d' % v for v in s))
        print('   ' + '；'.join(msgs))
        print('   ' + spec['note'])
        if not ok:
            bad.append(spec['name'])
    print('-' * 96)
    print('  %d 条全过' % n if not bad
          else '  %d 条不过：%s' % (len(bad), '；'.join(bad)))
    return bad


if __name__ == '__main__':
    run()
