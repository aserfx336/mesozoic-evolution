# -*- coding: utf-8 -*-
"""
路线统计：读某个版本的节点数据，套用构建脚本里的路线表与补偿循环，算出每条路线的属性。

为什么要有这个工具：
  构建脚本里 ROUTES 之后还有三段「补偿循环」（膜翼/飞羽不再自带前肢延长、
  轻化颅骨改成选择题之后要显式买回来）。手抄路线表而不跑补偿，
  会得到和构建输出不一致的数——之前已经踩过一次。

用法：
  python tools/route_stats.py v56              # 全部路线
  python tools/route_stats.py v56 鸟 奇翼龙     # 只看几条
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def D(*p):
    return os.path.join(ROOT, *p)


def load_routes(build_file):
    """从构建脚本里取出 ROUTES 与它后面的补偿循环，原样执行一遍。

    v2.58 之后，`ROUTES` 到 `bad_route` 之间混进了几段**在模块层就会执行**的守卫
    （它们要调 `closure()`，而那个函数在更前面）。exec 会因此抛 NameError，
    但那时 `ROUTES` 已经建好、三次补偿（前肢延长 / 膜翼前肢延长 / 轻化颅骨）
    也都跑完了——所以吞掉 NameError，取走 ROUTES 即可，判据不受影响。
    """
    src = open(build_file, encoding='utf-8').read()
    i = src.index('ROUTES = {')
    j = src.index('bad_route = []')
    ns = {}
    try:
        exec(src[i:j], ns)
    except NameError as e:
        if 'ROUTES' not in ns:
            raise
        print(f'  （执行到中间守卫时缺 {e.name}，ROUTES 已建好，就此收尾）')
    return ns['ROUTES']


def load_nodes(ver):
    d = json.load(open(D('data', 'nodes_%s.json' % ver), encoding='utf-8'))
    return {n['id']: n for n in d['nodes']}


def closure(goals, BY):
    s, ch = set(goals), True
    while ch:
        ch = False
        for i in list(s):
            if i not in BY:
                continue
            for p in BY[i]['prev']:
                if p not in s:
                    s.add(p)
                    ch = True
            alts = BY[i].get('prevOne') or []
            if alts:
                pick = [a for a in alts if a in s] or alts[:1]
                for a in pick:
                    if a not in s:
                        s.add(a)
                        ch = True
    return s


def node_eff(n, ids):
    """与构建脚本同构：effByNode → effByMass → eff（三套条件互斥）。
    早先只实现了 effByNode，导致长腿/趾行足这类按体重分档的节点被当成固定值，
    把镰刀龙算成 0.87（应为 0.35）。"""
    if n.get('effByNode'):
        for r in n['effByNode']:
            if all(x in ids for x in (r.get('need') or [])):
                return r['eff']
        return n['eff']
    if n.get('effByMass'):
        mm = mass_of(ids, {i: BYG[i] for i in ids if i in BYG})
        for r in n['effByMass']:
            if mm <= r['max']:
                return r['eff']
    return n.get('eff', '')


def stat(ids, BY, key):
    tot = 0.0
    for i in ids:
        for m in re.findall(r'(?<![A-Za-z])%s([+-][0-9.]+)' % key, node_eff(BY[i], ids) or ''):
            tot += float(m)
    return round(tot, 2)


SIZE_EARLY = {'壮硕化', '中型化', '大型化', '巨型化', '超巨型化', '二次大型化',
              '小型化 I', '小型化 II', '小型化 III', '飞行大型化', '轻度小型化'}


def mass_of(ids, BY):
    """必须按构建脚本的排序取「最后命中」的那个体重节点。
    构建里 nodes 先按 (tier, 体型节点优先, id) 排过序，所以 tier 更高的体型覆盖更低的。
    早先用 set 遍历取最后一个是错的：奇翼龙会被算成 3 kg（应为 840 g）。"""
    m = 8.0
    for n in sorted(BY.values(), key=lambda x: (x['tier'], 0 if x['id'] in SIZE_EARLY else 1, x['id'])):
        if n['id'] in ids and 'mass=' in (n.get('eff') or ''):
            m = float(n['eff'].split('mass=')[1].split(';')[0])
    return m


def wing_of(ids, BY):
    rank = {'glide': 0, 'flap': 1, 'fly': 2}
    best, out = -1, 'none'
    for i in ids:
        for w in re.findall(r'wing=(\w+)', node_eff(BY[i], ids) or ''):
            if rank.get(w, -1) > best:
                best, out = rank[w], w
    return out


def conflicts(ids, BY):
    out = set()
    for i in ids:
        for e in (BY[i].get('excl') or []):
            if e in ids:
                out.add(tuple(sorted((i, e))))
    return sorted(out)


BYG = {}

KEYS = ('loco', 'glide', 'risk', 'arbor', 'aqua', 'fossor', 'resist', 'weapon', 'showFeather')


def main():
    ver = sys.argv[1] if len(sys.argv) > 1 else 'v73'
    want = sys.argv[2:]
    global BYG
    BY = load_nodes(ver)
    BYG = BY
    build = D('tools', 'build_%s.py' % ver)
    if not os.path.exists(build):
        build = D('tools', 'build_v56.py')
    ROUTES = load_routes(build)
    head = '%-22s %3s %4s %7s  %-6s ' % ('路线', '节点', 'EP', 'kg', '翼态')
    head += ' '.join('%7s' % k for k in KEYS)
    print(head)
    print('-' * len(head))
    for nm, goals in ROUTES.items():
        if want and nm not in want:
            continue
        ids = closure(goals, BY)
        ep = sum(BY[i]['cost'] for i in ids if i in BY)
        row = '%-22s %3d %4d %7s  %-6s ' % (nm, len(ids), ep, fmt_mass(mass_of(ids, BY)), wing_of(ids, BY))
        row += ' '.join('%7.2f' % stat(ids, BY, k) for k in KEYS)
        cf = conflicts(ids, BY)
        print(row + ('  ⚠ %s' % cf if cf else ''))


def fmt_mass(m):
    return ('%.0fg' % (m * 1000)) if m < 1 else ('%.0f kg' % m if m < 1000 else '%.1f t' % (m / 1000))


if __name__ == '__main__':
    main()
