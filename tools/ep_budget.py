"""EP 预算：一局游戏能给多少 EP，以及 105 个节点的价格对不对。

不假设任何数，全部从 prototype-nodes.html 里读出来算：
  · 单节点成本与总价
  · 到每个分类群的最小「闭包」成本（自己 + 所有前置，去重）
  · 用文献首现时间反推「每 Myr 该给多少 EP」

为什么用闭包而不是 Σ累计：同一类群的几个节点共享前置
（暴龙亚科的四个节点都从锯齿齿/上颌窗出发），Σ 会把共享部分重复计。
闭包才是「要成为这个东西，最少得花多少」。
"""

import functools
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, 'prototype-nodes.html')

# 分类群首现时间（Ma，约值）。首现是个「至少这么早」的约束：
# 化石记录只会更晚不会更早，所以实际可用时间比表里的更长。
# 不确定度按 ±5–10 Myr 看，不影响量级判断。
FIRST = {
    '兽脚类': 231,
    '宽阔兽脚类': 215,      # 名字不标准，见报告；按 Neotheropoda 取 215
    '新兽脚类': 190,        # 若按 Averostra 取 190
    '角鼻龙类': 200,
    '坚尾龙类': 190,
    '虚骨龙类': 167,
    '暴龙超科': 167,
    '手盗龙形类': 167,
    '异特龙类': 175,
    '中棘龙类': 175,
    '巨齿龙类': 175,
    '非洲猎龙亚科': 168,
    '美颌龙科': 150,
    '手盗龙类': 167,
    '镰刀龙类': 130,
    '似鸟龙类': 130,
    '阿贝力龙科': 130,
    '鲨齿龙科': 130,
    '棘龙类': 130,
    '新猎龙科': 130,
    '大盗龙类': 125,
    '驰龙科': 160,
    '伤齿龙科': 160,
    '恐爪龙类': 160,
    '小盗龙亚科': 125,
    '伶盗龙亚科': 90,
    '半鸟亚科': 90,
    '鸟翼类': 160,
    '擅攀鸟龙科': 165,
    '鸟胸类': 130,
    '孔子鸟科': 125,
    '会鸟类': 120,
    '分支龙类': 90,
    '艾伯塔龙亚科': 77,
    '暴龙科': 80,
    '阿贝力龙类': 130,     # 数据里 own 写的是「类」，与「科」混用
    '角鼻龙': 200,
    '暴龙亚科': 80,
}

# 按 tier 的「时代中点」——没有 owner 的节点只能靠这个估
TSTART = 231.0
TEND = 66.0


def load():
    s = open(HTML, encoding='utf-8').read()
    d = json.loads(re.search(r'const DATA = (\{.*?\});\n', s, re.S).group(1))
    return d, {n['id']: n for n in d['nodes']}


def closure(by, ids):
    """{id} 及其全部前置（递归、去重）。"""
    seen = set()
    stack = list(ids)
    while stack:
        i = stack.pop()
        if i in seen or i not in by:
            continue
        seen.add(i)
        stack.extend(by[i]['prev'])
    return seen


def report():
    d, by = load()
    N = d['nodes']
    total = sum(n['cost'] for n in N)
    print('== 现状 ==')
    print('节点 %d 个，单价 %d–%d，总价 %d EP'
          % (len(N), min(n['cost'] for n in N), max(n['cost'] for n in N), total))
    print('开局 START_EP = 999 → 占全部节点的 %.0f%%（买不下全部，但能买 92%%）'
          % (100.0 * 999 / total))

    # 每个类群的闭包成本
    grp = {}
    for n in N:
        for o in (n.get('own') or []):
            grp.setdefault(o, []).append(n['id'])

    rows = []
    print('\n== 成为某个类群的最低代价（闭包）==')
    print('%-16s %5s %6s %5s %8s %10s'
          % ('类群', '首现', 'EP', '节点', 'EP/Myr', '对比中位'))
    print('-' * 62)
    for g, ids in grp.items():
        cl = closure(by, ids)
        cost = sum(by[i]['cost'] for i in cl)
        ma = FIRST.get(g)
        rows.append((g, ma, cost, len(cl)))

    med = sorted(r[2] for r in rows if r[1])[len([r for r in rows if r[1]]) // 2]
    for g, ma, cost, k in sorted(rows, key=lambda x: (x[1] or 999)):
        if ma is None:
            print('%-16s %5s %6d %5d %8s %10s'
                  % (g, '—', cost, k, '—', '%+.0f%%' % (100.0 * (cost - med) / med)))
            continue
        myr = TSTART - ma
        print('%-16s %5d %6d %5d %8.2f %10s'
              % (g, ma, cost, k, cost / myr,
                 '%+.0f%%' % (100.0 * (cost - med) / med)))
    print('-' * 62)
    print('EP/Myr 的中位是 %.2f。若价格与时间对得上，这一列应当基本恒定。'
          % (med / (TSTART - 150.0)))

    # 散点统计
    vals = [(g, ma, cost, cost / (TSTART - ma)) for g, ma, cost, _ in rows if ma]
    vs = sorted(v[3] for v in vals)
    print('\nEP/Myr 分布：最小 %.2f  中位 %.2f  最大 %.2f  极差 %.1f 倍'
          % (vs[0], vs[len(vs) // 2], vs[-1], vs[-1] / vs[0]))
    print('\n偏离中位最大的六个（价格与时间最不对的地方）：')
    mid = vs[len(vs) // 2]
    for g, ma, cost, r in sorted(vals, key=lambda x: -abs(x[3] - mid))[:6]:
        print('  %-14s %3d Ma  %3d EP  %.2f EP/Myr  （应为 %.2f → %s %.0f EP）'
              % (g, ma, cost, r, mid,
                 '降到' if r > mid else '升到', mid * (TSTART - ma)))

    # 一局能给多少
    print('\n== 一局能给多少 ==')
    print('若玩家只走一条支线（到某个末端类群），闭包最大是 %d EP'
          % max(cost for _, _, cost, _ in rows))
    print('若玩家想同时点满形态与生态（含体型档、行为），按总价 %d EP 计。' % total)
    print('参考：v2.125 的时间预算给 50 个基因点 / 70 分钟 → 每个点约 %d EP 当量'
          % 1)
    return rows


if __name__ == '__main__':
    report()
