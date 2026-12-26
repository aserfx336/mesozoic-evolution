# -*- coding: utf-8 -*-
"""按性价比重标四轴节点的数值（迭代用，一次一轮）。

读 data/_axes_measure.json（tools/_probe_axes.js 产出），对每个「四轴主导」的节点
乘一个阻尼系数，把它推向 TARGET %/EP。跑完要 build_play + build_standalone，再测一轮。

用法：py tools/_retune_axes.py [target]
"""
import io, json, re, sys

W = {'jaw': .12, 'weapon': .06, 'reach': .05, 'forage': .16}
OTHER = {'width': .45, 'loco': .22, 'sense': .16, 'aqua': .30, 'arbor': .28,
         'resist': .16, 'temp': .12, 'glide': .24, 'fossor': .12,
         'showFeather': .22, 'showBone': .22, 'o2': .30, 'metab': .50, 'risk': -.40}
# 每轴的目标不一样：forage 是通用轴（谁都用得上），jaw/weapon/reach 是条件轴——
# 只在「有大猎物 / 有会反抗的猎物 / 有冠层」的区付钱。条件轴的平均 %/EP 天然低一些，
# 但在它的生态位里要给得足，所以目标定得比 forage 低一档。
TARGETS = {'forage': 0.42, 'jaw': 0.32, 'weapon': 0.32, 'reach': 0.36}
TARGET = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
EXP, LO, HI, SHARE_MIN, SUM_CAP = 0.6, 0.65, 1.60, 0.55, 0.85
W_CAP = {'weapon': 0.55}
SKIP = {'伏击猎手','追击猎手','协同围猎'}   # 策略节点：价值取决于打法，不按均值调

ROOT = 'data/'
meas = {r['id']: r for r in json.load(io.open(ROOT + '_axes_measure.json', encoding='utf-8'))}
path = ROOT + 'nodes_v103.json'
d = json.load(io.open(path, encoding='utf-8'))
tok = re.compile(r'([A-Za-z0-9_]+)\s*([+-])\s*([\d.]+)')


def parse(eff):
    return [(m.group(1), m.group(2), float(m.group(3))) for m in tok.finditer(eff or '')]


def scale_eff(eff, k):
    """把四轴的正 token 乘 k。**eff 只是兜底**——effOf 优先读 effByMass/effByNode，
    只改 eff 对那批节点等于没改（v2026.24 踩过一次）。"""
    if not eff:
        return eff
    out = []
    for kk, s, v in parse(eff):
        if kk in W and s == '+':
            out.append('%s%s%.2f' % (kk, s, max(0.01, round(v * k, 2))))
        else:
            out.append('%s%s%.2f' % (kk, s, v))
    return ';'.join(out)


changed, skipped = [], []
for n in d['nodes']:
    m = meas.get(n['id'])
    if not m:
        continue
    if n.get('col') == '文明':        # 文明线的价值在 kMul/阶段，不按四轴标定
        continue
    if n['id'] in SKIP:
        continue
    ts = parse(n.get('eff'))
    ax = [(k, s, v) for k, s, v in ts if k in W]
    if not ax:
        continue
    axisB = sum(v * W[k] * (1 if s == '+' else -1) for k, s, v in ax)
    if axisB <= 0:
        continue                       # 纯负轴＝有意的代价
    # 只数**别的轴带来的正收益**：metab 与 risk 是代价，不算「价值来自别处」，
    # 否则「一个纯颌节点因为代谢贵」会被判成非轴节点，永远调不动。
    otherB = 0.0
    for k, s, v in ts:
        if k in W:
            continue
        x = v * OTHER.get(k, 0) * (1 if s == '+' else -1)
        if x > 0:
            otherB += x
    # 判据：四轴的合计正贡献，至少得是**最大单条别轴正贡献**的 60%。
    # 不用「占比」——一个前肢节点顺手给了 arbor+0.04，占比会被压到 0.3，
    # 但它仍然是前肢节点，该按 reach 标定。
    if axisB < 0.60 * otherB:
        skipped.append((n['id'], '四轴占比 %.0f%%' % (100 * axisB / (otherB + 1e-9)), m['perEP']))
        continue
    dom = max(ax, key=lambda x: x[2] * W[x[0]] if x[1] == '+' else -1)[0]
    tgt = TARGET or TARGETS[dom]
    per = max(m['perEP'], 0.05)
    k = min(HI, max(LO, (tgt / per) ** EXP))
    if abs(k - 1) < 0.04:
        continue
    new = [((kk, s, max(0.01, round(v * k, 2))) if (kk in W and s == '+') else (kk, s, v))
           for kk, s, v in ts]
    for kk in W_CAP:
        cur = sum(v for k2, s2, v in new if k2 == kk and s2 == '+')
        if cur > W_CAP[kk]:
            r2 = W_CAP[kk] / cur
            new = [((k2, s2, max(0.01, round(v * r2, 2))) if (k2 == kk and s2 == '+') else (k2, s2, v))
                   for k2, s2, v in new]
    ssum = sum(v for kk, s, v in new if kk in W and s == '+')
    if ssum > SUM_CAP:
        r = SUM_CAP / ssum
        new = [((kk, s, max(0.01, round(v * r, 2))) if (kk in W and s == '+') else (kk, s, v))
               for kk, s, v in new]
    eff = ';'.join('%s%s%.2f' % (kk, s, v) for kk, s, v in new)
    if eff == n.get('eff'):
        continue
    changed.append((n['id'], n.get('eff'), eff, m['perEP'], k))
    n['eff'] = eff

io.open(path, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print('本轮改动 %d 个（目标 %s）：' % (len(changed), TARGET or TARGETS))
for c in changed:
    print('  %-10s %-38s -> %-38s %5.2f%%/EP  x%.2f' % c)
if skipped:
    print('跳过 %d 个（轴不主导）：' % len(skipped))
    for s in skipped:
        print('  %-10s %s  %5.2f%%/EP' % s)
