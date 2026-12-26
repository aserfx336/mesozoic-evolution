# -*- coding: utf-8 -*-
"""全树重定价 + 代价轴封顶（v2026.72）。默认出表，--apply 写回。

价值锚（全部由引擎公式推出，见 docs/DESIGN-v2026.69/§13）：
  1 V = 1 EP 的整局期望。
  +1% N            = 0.70 EP（危机占整局 20.2% × 该期本可赚的 EP）
  +1% 疆域         = 11.5 EP（f=0.30 处 dEP/df）
  +1% 迁入成本折扣 = 1.87 EP（12 次扩张 × 187 EP）
轴单价（每 +0.01）：
  承载力轴 = EFF_W × 0.70×100/100 → loco .154 / sense .112 / forage .112 / jaw .084 / weapon .042 / reach .035
  生境轴   = HAB_W × (0.1+0.9cov) → aqua .134 / arbor .125 / glide .107 / fossor .054
  resist .100（疾病式）、width .250（channelFit）、temp .090、noct .050、r .100
  metab −.636（N ∝ 1/pay）、risk −.294（RISK_W .42）
  展示轴：按「已堆展示和 S」取边际 46.8·e^(−S/0.60)/100，**与层级无关**
  wing=glide .3 → 3.21 V、wing=fly .8 → 8.56 V（等价 volant × glide 单价）
  know .050（K 不稀缺：f=0.3 时整局约 1700 K，文明线只要 380，故只按名义价计）

规则 R1（代价上限）：|Σ负项| ≤ 0.35 × Σ正项。
  理由：玩家为 1 V 要付 1/e0 ≈ 3 EP；若代价吃掉收益，这格的净值就撑不起溢价，
  玩家永远不该买。留 65% 净收益，代价仍然可感（N、风险都实打实扣）。
"""
import json, re, math, sys, shutil

P_NODE = 'data/nodes_v103.json'
NODES_PREV = {}
P = {'forage': .112, 'sense': .112, 'jaw': .084, 'weapon': .042, 'reach': .035,
     'loco': .154, 'resist': .100, 'width': .250, 'temp': .090,
     'aqua': .134, 'arbor': .125, 'glide': .107, 'fossor': .054, 'noct': .050,
     'r': .100, 'know': .050, 'metab': -.636, 'risk': -.294}
WING = {'glide': 3.21, 'flap': 5.56, 'fly': 8.56}
NEG = ('metab', 'risk')
CAP_NEG = 0.35
TOTAL_BUDGET = 1203          # 现全树 EP 总价，作为预算约束
E0 = 0.30                    # 占位，主程序二分


def axes_of(eff):
    o = {}
    for m in re.finditer(r'(?:^|[;\s])([A-Za-z0-9_]+)\s*([+-])\s*([\d.]+)', eff or ''):
        o[m.group(1)] = o.get(m.group(1), 0) + float(m.group(3)) * (1 if m.group(2) == '+' else -1)
    w = re.search(r'wing=(\w+)', eff or '')
    if w: o['wing'] = w.group(1)
    return o


def build_show_prices(nodes):
    """按现价从低到高模拟买装饰的顺序，给出每个装饰节点的展示边际价（每 +0.01）"""
    disp = [n for n in nodes if ('showBone' in n['eff'] or 'showFeather' in n['eff'])]
    disp.sort(key=lambda n: (n['cost'], n['id']))
    out, S = {}, 0.0
    for n in disp:
        out[n['id']] = 46.8 * math.exp(-S / 0.60) / 100
        a = axes_of(n['eff'])
        b, f = abs(a.get('showBone', 0)), abs(a.get('showFeather', 0))
        S += max(b, f) + 0.3 * min(b, f)
    return out, S


def value(n, showp):
    a = axes_of(n['eff'])
    v = 0.0
    for k, x in a.items():
        if k == 'wing':
            v += WING.get(x, 0.0)
        elif k in ('showBone', 'showFeather'):
            v += abs(x) / 0.01 * showp.get(n['id'], .10)
        elif k == 'size':
            pass                        # 无消费方的死轴
        else:
            v += x / 0.01 * P.get(k, 0.0)
    return v


def split(n, showp):
    a = axes_of(n['eff'])
    pos = neg = 0.0
    for k, x in a.items():
        if k == 'wing':
            pos += WING.get(x, 0.0); continue
        if k == 'size':
            continue
        u = showp.get(n['id'], .10) if k in ('showBone', 'showFeather') else P.get(k, 0.0)
        val = x / 0.01 * u
        if val > 0: pos += val
        elif val < 0: neg += val
    return pos, neg


def trim_costs(n, showp):
    """R1：代价轴缩到正项的 35% 以内，返回 (新eff, 缩放系数)"""
    pos, neg = split(n, showp)
    if pos <= 0 or neg >= -1e-9: return n['eff'], 1.0
    if -neg <= CAP_NEG * pos: return n['eff'], 1.0
    k = (CAP_NEG * pos) / (-neg)
    a = axes_of(n['eff'])
    out = []
    for key, x in a.items():
        if key in NEG:
            y = round(x * k, 2)
            if abs(y) < 0.005: continue
            out.append(f'{key}{"+" if y > 0 else "-"}{abs(y):.2f}')
        elif key == 'wing':
            out.append(f'wing={x}')
        elif key == 'size':
            continue
        else:
            out.append(f'{key}{"+" if x > 0 else "-"}{abs(x):.2f}')
    return ';'.join(out), k


def classify(n):
    """三类节点：轴值型（可套公式）、结构型（价值在「解锁」不在 eff）、体型阶梯"""
    if n.get('massStep'): return 'ladder'
    if n['col'] == '文明': return 'civ'
    if not (n['eff'] or '').strip(): return 'struct'
    return 'axis'


def main():
    d = json.load(open(P_NODE, encoding='utf-8'))
    nodes = d['nodes']
    cls = {n['id']: classify(n) for n in nodes}
    for n in nodes: NODES_PREV[n['id']] = n.get('prev') or []
    # 展示单价按**当前价**冻结顺序（价格与购买顺序互为因果，迭代不收敛，见文档 §16.4）
    showp, Stot = build_show_prices(nodes)
    SHOW_CAP_V = 4.0        # 单节点展示贡献上限：整条展示轴整局只值 28 EP（§11），
    SHOW_P_CAP = 0.25       # 不能让“第一个买的装饰”独占 18 EP

    V = {}
    for n in nodes:
        eff2, k = trim_costs(n, showp)
        v = 0.0
        a = axes_of(eff2)
        for kk, x in a.items():
            if kk == 'wing': v += WING.get(x, 0.0)
            elif kk == 'size': continue
            elif kk in ('showBone', 'showFeather'):
                v += min(abs(x) / 0.01 * min(showp.get(n['id'], .10), SHOW_P_CAP), SHOW_CAP_V)
            else: v += x / 0.01 * P.get(kk, 0.0)
        V[n['id']] = v
    print(f'展示节点 {len(showp)} 个，堆满 S={Stot:.2f}（单价按现价冻结）')

    axis_ids = [n['id'] for n in nodes if cls[n['id']] == 'axis']
    old_axis_total = sum(n['cost'] for n in nodes if cls[n['id']] == 'axis')
    # e0 二分，使「轴值型」这一类的总价守恒（阶梯/身份/文明列不动，它们不是按轴值卖的）
    lo, hi = 0.02, 5.0
    for _ in range(50):
        mid = (lo + hi) / 2
        tot = sum(max(5, round(V[i] / mid / (1.0837 ** len(NODES_PREV[i])))) for i in axis_ids)
        if tot > old_axis_total: lo = mid
        else: hi = mid
    e0 = (lo + hi) / 2
    print(f'轴值型 {len(axis_ids)} 个　ΣV={sum(max(V[i],0.5) for i in axis_ids):.1f}'
          f'　总价守恒 {old_axis_total} → e0={e0:.3f}（1 V 付 {1/e0:.2f} EP）')

    rows = []
    for n in nodes:
        i = n['id']; c = cls[i]
        price = n['cost'] if c != 'axis' else max(5, round(V[i] / e0 / (1.0837 ** len(NODES_PREV[i]))))
        rows.append((i, n['col'], n['tier'], n['cost'], price, V[i], c))

    tot_old = sum(r[3] for r in rows); tot_new = sum(r[4] for r in rows)
    print(f'全树 {tot_old} → {tot_new}\n')
    import collections
    bycol = collections.defaultdict(lambda: [0, 0, 0])
    for r in rows:
        bycol[r[1]][0] += r[3]; bycol[r[1]][1] += r[4]
        if r[6] == 'axis': bycol[r[1]][2] += 1
    for c, x in bycol.items():
        print(f'  {c:3s} {x[0]:5d} → {x[1]:5d} ({x[2]} 个轴值型)')

    big = sorted([r for r in rows if r[6] == 'axis'], key=lambda r: -abs(r[4] - r[3]))[:16]
    print(f"\n{'id':10s}{'列':4s}{'T':>3}{'旧':>5}{'新':>5}{'V':>7}")
    for r in big:
        print(f'{r[0]:10s}{r[1]:4s}{r[2]:3d}{r[3]:5d}{r[4]:5d}{r[5]:7.2f}')

    if '--apply' in sys.argv:
        shutil.copy(P_NODE, 'data/_bak_nodes_before_reprice_all.json')
        N = {x['id']: x for x in nodes}
        for old, nx, v, k in work:
            N[old['id']]['cost'] = next(r[4] for r in rows if r[0] == old['id'])
            if '--values' in sys.argv and nx['eff'] != old['eff']:
                N[old['id']]['eff'] = nx['eff']
        open(P_NODE, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
        print('\n已写回；备份 data/_bak_nodes_before_reprice_all.json'
              + ('' if '--values' in sys.argv else '（只改价，加 --values 连代价轴一起封顶）'))


main()
