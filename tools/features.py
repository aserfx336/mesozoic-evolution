# -*- coding: utf-8 -*-
"""受限盆地与事件的运行时原型：数据校验 + 叠加规则 + 代价测量。

不碰气候模型。只做三件事：
  1. 校验 data/features_v1.json（块存在、切片数对、年龄在范围内、状态自洽）
  2. 按「海平面 + 门槛宽度」推盆地的状态，并把该状态套到那一格上
  3. 把事件按时间窗与区域叠到格子上，测一次全世界的开销

设计约束（写在 DESIGN-v2.123 里，这里用代码把它钉住）：
  · 盆地只是**一格上的一个状态**，不是新物理
  · 事件只改 P / T / 旱月 / 岩性权重，不改全局参数
  · 两者都不能新增切片

用法：
  python tools/features.py --check
  python tools/features.py --demo 152 39.1
  python tools/features.py --cost
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import ecosystem as E          # noqa: E402
import world_model as G        # noqa: E402

FEAT = os.path.join(ROOT, 'data', 'features_v1.json')


_DATA = None


def load():
    """读一次就缓存。每格都读一遍 JSON 会让「套事件」变成 0.3 ms/格——
    这不是算法的代价，是 I/O 的代价。缓存以后是微秒级。"""
    global _DATA
    if _DATA is None:
        _DATA = json.load(open(FEAT, encoding='utf-8'))
    return _DATA


# ── 一、盆地 ───────────────────────────────────────────────────────────
def basin_state(b, si, sl_m=0.0):
    """门槛宽度 + 海平面 → 'open' / 'restricted' / 'closed'。

    门槛宽度是逐片的（11 个数），因为它由构造（盆地下沉、隆起）决定；
    海平面只做一阶修正：水浅时同一个门槛的连通更差。这一条与走廊那套
    「宽度不乘海平面」的纪律一致——海平面调的是水位，不是地理。
    """
    gate = b['gate'][si]
    if sl_m <= -50:
        gate *= 0.5
    if gate >= 30:
        return 'open'
    if gate >= 5:
        return 'restricted'
    return 'closed'


def apply_basin(cell, b, si):
    """把盆地状态叠到一格上。返回改过的副本，不改原格。

    只动三样：岩性、生物群名、盐度/氧。**不动 P / T**——盆地改的是
    「这一格是什么沉积」，不是「这一带下多少雨」。
    """
    st = basin_state(b, si)
    s = b['states'][st]
    c = dict(cell)
    c['lith'] = s['lith']
    if s['biome']:
        c['biome'] = s['biome']
    c['sal'] = s['sal']
    c['o2'] = s['o2']
    c['basin'] = b['id']
    c['basin_state'] = st
    return c


def basins_of(block, si):
    out = []
    for b in load()['basins']:
        if b['block'] == block and b['gate'][si] > 0:
            out.append((b, basin_state(b, si)))
    return out


# ── 二、事件 ───────────────────────────────────────────────────────────
_ACT = {}


def active(ma, include_candidates=False):
    """当前活跃的事件。按 ma 缓存——每格都重建一次列表是纯开销。"""
    k = (round(ma, 2), include_candidates)
    if k not in _ACT:
        _ACT[k] = [e for e in load()['events']
                   if e['t0'] >= ma >= e['t1']
                   and (include_candidates
                        or e.get('status', 'adopted') == 'adopted')]
    return _ACT[k]


def in_region(e, cell):
    r = e['region']
    if r.get('global'):
        return True
    if 'blocks' in r and cell['block'] in r['blocks']:
        return True
    if 'terranes' in r and cell['terrane'] in r['terranes']:
        lo, hi = r.get('lat', [-90, 90])
        return lo <= cell['lat'] <= hi
    return False


def apply_events(cell, ma):
    """按时间窗把事件叠上去。返回 (新格, 命中的事件 id 列表)。"""
    hits = []
    c = dict(cell)
    for e in active(ma):
        if not in_region(e, cell):
            continue
        d = e['delta']
        c['P'] = round(c['P'] * d.get('P_mul', 1.0))
        c['T'] = round(c['T'] + d.get('T', 0.0), 1)
        c['dry'] = max(0, min(12, c['dry'] + d.get('dry', 0)))
        # 事件改的是年量与旱月，AI 跟着重算——不能只改 P 不改 AI，
        # 否则「旱月 5 个但 AI 1.2」这种自相矛盾的格子会进到渲染里。
        c['ai'] = round(c['P'] / max(1.0, c['pet']), 2)
        wb = dict(c)          # cell 本身就是 wb 的字段超集，直接拿来用
        wb.update({'P': c['P'], 'T': c['T'], 'ai': c['ai'], 'dry': c['dry']})
        c['biome'] = E.biome_of(wb, c['lat'])
        hits.append(e['id'])
    c['events'] = hits
    return c, hits


# ── 三、校验与实测 ─────────────────────────────────────────────────────
def check(verbose=True):
    d = load()
    err = []
    bs = {b[0] for t, b in G.BL}
    ns = len(G.SLICES)
    for b in d['basins']:
        if b['block'] not in bs:
            err.append('盆地 %s 挂在不存在的块 %s' % (b['id'], b['block']))
        if len(b['gate']) != ns:
            err.append('盆地 %s 的门槛宽度有 %d 个数，应为 %d'
                       % (b['id'], len(b['gate']), ns))
        if set(b['states']) != {'open', 'restricted', 'closed'}:
            err.append('盆地 %s 的状态不齐' % b['id'])
        for k, s in b['states'].items():
            if not (0 <= s['sal'] <= 400):
                err.append('盆地 %s/%s 盐度 %.0f 越界' % (b['id'], k, s['sal']))
    for e in d['events']:
        if not (0 <= e['t1'] <= e['t0'] <= 250):
            err.append('事件 %s 的时间窗不合法 %s–%s' % (e['id'], e['t1'], e['t0']))
        if e['t0'] - e['t1'] > 20:
            err.append('事件 %s 跨度 %.1f Myr，超过 20 Myr 就不该叫事件了'
                       % (e['id'], e['t0'] - e['t1']))
        for k in e['delta']:
            if k not in ('P_mul', 'T', 'dry', 'o2'):
                err.append('事件 %s 用了未知的 delta 字段 %s' % (e['id'], k))
    if verbose:
        print('盆地 %d 个、事件 %d 个；%s'
              % (len(d['basins']), len(d['events']),
                 '校验全过' if not err else '%d 处不符' % len(err)))
        for x in err:
            print('  ✗ ' + x)
    return err


def demo(ma, lat):
    si = min(range(len(G.SLICES)), key=lambda i: abs(G.SLICES[i].ma - ma))
    cs = E.cells(si)
    c = min(cs, key=lambda x: abs(x['lat'] - lat))
    print('\n格子：%s %s %s  %.1f°N  P %d  T %.1f  AI %.2f  旱 %d  %s'
          % (c['terrane'], c['block'], c['band'], c['lat'], c['P'], c['T'],
             c['ai'], c['dry'], c['biome']))
    for b, st in basins_of(c['block'], si):
        cc = apply_basin(c, b, si)
        print('  盆地 %-12s 门槛 %3d km → %-10s 岩性 %-8s 盐度 %3d 氧 %.2f  %s'
              % (b['id'], b['gate'][si], st, cc['lith'], cc['sal'], cc['o2'],
                 cc.get('biome') or c['biome']))
    cc, hits = apply_events(c, G.SLICES[si].ma)
    if hits:
        print('  事件 %s → P %d  T %.1f  旱 %d  AI %.2f  %s'
              % ('+'.join(hits), cc['P'], cc['T'], cc['dry'], cc['ai'], cc['biome']))
    else:
        print('  事件：无（%.1f Ma 不在任何事件窗口内）' % G.SLICES[si].ma)


def cost():
    """测开销。注意：E.cells(si) 本身要 5 ms，不能把它算进事件叠加的账里。"""
    cs = []
    for si, s in enumerate(G.SLICES):
        cs += [(c, s.ma) for c in E.cells(si)]

    t = time.time()
    for c, ma in cs:
        d = dict(c)
        d['P'] = c['P'] * 1.6
        d['dry'] = max(0, c['dry'] - 2)
    base = (time.time() - t) * 1000

    t = time.time()
    for c, ma in cs:
        apply_events(c, ma)
    ev = (time.time() - t) * 1000

    t = time.time()
    for si, s in enumerate(G.SLICES):
        for c in E.cells(si):
            for b in load()['basins']:
                if b['block'] == c['block']:
                    apply_basin(c, b, si)
    bs = (time.time() - t) * 1000

    d = load()
    size = len(json.dumps(d, ensure_ascii=False).encode('utf-8'))
    print('\n%d 格（11 片）：' % len(cs))
    print('  纯拷贝+算术      %6.1f ms  （%.2f µs/格）' % (base, base / len(cs) * 1000))
    print('  叠事件           %6.1f ms  （%.2f µs/格，含 biome_of）'
          % (ev, ev / len(cs) * 1000))
    print('  套盆地状态       %6.1f ms  （含 E.cells 重建，不是纯叠加）' % bs)
    print('  数据包           %6.1f KB' % (size / 1024))
    print('一屏 150 格、2 个事件同时活跃：约 %.2f ms（60 fps 预算 16.7 ms）'
          % (ev / len(cs) * 150))
    print('全世界 1668 格重算一次：%.0f ms——只在时钟跨过事件边界时做' % ev)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if '--check' in sys.argv:
        sys.exit(1 if check() else 0)
    elif '--cost' in sys.argv:
        check(False)
        cost()
    elif '--demo' in sys.argv:
        i = sys.argv.index('--demo')
        demo(float(sys.argv[i + 1]), float(sys.argv[i + 2]))
    else:
        check()
        demo(152, 39.1)
