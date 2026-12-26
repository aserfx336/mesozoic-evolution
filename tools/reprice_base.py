# -*- coding: utf-8 -*-
"""先定价、再反推数值（v2026.73）。默认只出表，--apply 写回。

定价（人工决策，两档就够）：
  体型阶梯 = 5 EP（全部 12 档）
  纯 K 节点 = 0 EP（本来就只用知识买）
  其余      = 10 + d，d ∈ {0,1,2}，按「解锁了多少下游」定：
              d=2 下游 ≥3 个（枢纽）；d=1 下游 1–2 个或有前置；d=0 叶子

数值（由价格反推）：
  V_target = price × e0 × 1.0837^前置数      （前置越多，同样的钱买到更多价值）
  1 V = 1 EP 整局期望。e0 = 0.25 是「1 EP 该买到多少价值」的稀缺溢价：
  玩家花 4 EP 买 1 EP 的期望值，这是全树统一的汇率。
  再把各节点的收益轴按比例缩放到 V_target（成本轴 metab/risk 只封顶不缩放）。
"""
import json, re, math, sys, shutil, collections

P_NODE = 'data/nodes_v103.json'
# 单价实测校正（v2026.74，tools/_probe_units.js）：
# 旧值是在「eat=get=pay=1、无软拐点」的线性点上算的，只对空手成立。
# 真实 mid-game（16 格，eat 1.19 / get 1.22 / pay 0.99 / raw 1.46 / fitb 1.39，拐点斜率 0.72）
# 实测每 +0.01 的 EP 值普遍只有旧表的六成；后期（24 格）只剩一半。
# 下面取「中期」这一档作为全树统一口径——因为节点主要是在中期买的。
# v2026.86：温度轴拆成 tempC/tempH，单位是 ℃。老单价 .090 是「每 0.01 tol」，
# 而 1.0 tol 原等于 26 ℃/侧 ⇒ 每 ℃ 一侧 = .090/0.26 ≈ .346；CAP 同理（.22 tol ≈ 5.7 ℃）。
P = {'forage': .071, 'sense': .070, 'jaw': .054, 'weapon': .027, 'reach': .022,
     'loco': .096, 'resist': .100, 'width': .250, 'tempC': .346, 'tempH': .346,
     'aqua': .134, 'arbor': .125, 'glide': .107, 'fossor': .054, 'noct': .050,
     'r': .100, 'know': .050, 'metab': -.537, 'risk': -.294}
# wing= 是**二元能力**，它的真实收益在竞争（rivalN 的 volant 轴），不在 fitb，也无法用轴单价表达。
# 旧值 3.21/5.56/8.56 是「volant × glide 单价」硬折出来的，结果让 `动力飞行` 用 12 EP
# 卖出 10.6 V（按模型该 60 EP）——全树最大的一处定价漏洞。这里压到与扁平价格相容的量级，
# 并在文档里标为「未测」。要精确，得单独量 volant 对份额的影响。
WING = {'glide': 1.0, 'flap': 1.4, 'fly': 1.8}
CAP = {'forage': .35, 'jaw': .45, 'weapon': .60, 'reach': .45, 'sense': .50, 'loco': .25,
       'resist': .35, 'width': .30, 'aqua': .40, 'arbor': .40, 'glide': .30, 'fossor': .40,
       'noct': .40, 'r': .12, 'showBone': .12, 'showFeather': .12, 'tempC': 6, 'tempH': 6}
NEG_CAP = {'metab': .02, 'risk': .02}
# 基础价按层级：T0/T1 = 6，往上每层 +2（T2 8、T3 10 … T11 26）。
# 「越往后越贵」不再靠 V 增长硬撑，而是写在价目表上；数值由价格反解。
LADDER_PRICE, E0 = 5, 0.15


def base_of(tier):
    return 6 if tier <= 1 else 6 + 2 * (tier - 1)
RHO = 1.0837


def axes_of(eff):
    o = {}
    for m in re.finditer(r'(?:^|[;\s])([A-Za-z0-9_]+)\s*([+-])\s*([\d.]+)', eff or ''):
        o[m.group(1)] = o.get(m.group(1), 0) + float(m.group(3)) * (1 if m.group(2) == '+' else -1)
    w = re.search(r'wing=(\w+)', eff or '')
    if w: o['wing'] = w.group(1)
    return o


def show_prices(nodes):
    disp = [n for n in nodes if ('showBone' in n['eff'] or 'showFeather' in n['eff'])]
    disp.sort(key=lambda n: (n['cost'], n['id']))
    out, S = {}, 0.0
    for n in disp:
        out[n['id']] = min(0.25, 46.8 * math.exp(-S / 0.60) / 100)
        a = axes_of(n['eff']); b, f = abs(a.get('showBone', 0)), abs(a.get('showFeather', 0))
        S += max(b, f) + 0.3 * min(b, f)
    return out


SHOW_UNIT = 0.19    # 展示轴固定单价：46.8·e^(−S/.6) 在 S∈[0,1.3] 上的均值。
                     # 价格先定的前提下不能用边际价——否则同一种装饰会因购买顺序差价 16 倍。


def unit(k, nid, showp):
    if k in ('showBone', 'showFeather'): return SHOW_UNIT
    return P.get(k, 0.0)


def main():
    d = json.load(open(P_NODE, encoding='utf-8'))
    nodes = d['nodes']
    N = {n['id']: n for n in nodes}
    kids = collections.defaultdict(list)
    for n in nodes:
        for p in (n.get('prev') or []) + (n.get('prevOne') or []):
            kids[p].append(n['id'])
    showp = show_prices(nodes)

    # ── 1. 定价 ──────────────────────────────────────────────
    price, delta = {}, {}
    for n in nodes:
        if n.get('massStep'): price[n['id']] = LADDER_PRICE
        elif n['cost'] == 0:  price[n['id']] = 0
        else:
            nd = len(kids[n['id']])
            dl = 2 if nd >= 3 else (1 if (nd > 0 or (n.get('prev') or n.get('prevOne'))) else 0)
            delta[n['id']] = dl
            price[n['id']] = base_of(n['tier']) + dl
    tot = sum(price.values())
    print(f'定价：基础价按层（T0/T1=6，每层+2），+0/+1/+2 分布 '
          f'{dict(sorted(collections.Counter(delta.values()).items()))}；体型阶梯 {LADDER_PRICE}；'
          f'纯K 0')
    print(f'总价 {sum(n["cost"] for n in nodes)} → {tot}\n')

    # ── 2. 由价格反推数值 ────────────────────────────────────
    rows = []
    for n in nodes:
        i = n['id']
        if n.get('massStep') or price[i] == 0:
            rows.append((i, n['col'], n['tier'], n['cost'], price[i], n['eff'], n['eff'], 0.0,
                         n.get('effByNode') or []))
            continue
        npv = len(n.get('prev') or [])
        vt = price[i] * E0 * (RHO ** npv)
        a = axes_of(n['eff'])
        cost_ax, ben, out = {}, {}, {}
        for k, x in a.items():
            if k == 'wing':                          # 翼面是一个整档，不是轴值
                out[k] = x; continue
            u = unit(k, i, showp)
            if u == 0: continue                      # size / know 无价，丢弃
            if k in NEG_CAP: x = max(-NEG_CAP[k], min(NEG_CAP[k], x))
            val = (WING.get(x, 0) if k == 'wing' else x / 0.01 * u)
            if val < 0: cost_ax[k] = x
            elif val > 0: ben[k] = x
        v_cost = sum(x / 0.01 * unit(k, i, showp) for k, x in cost_ax.items())
        v_ben = sum(x / 0.01 * unit(k, i, showp) for k, x in ben.items())
        s = 1.0 if v_ben <= 0 else max(0.25, min(5.0, (vt - v_cost) / v_ben))
        for k, x in ben.items():
            y = round(x * s, 2)
            cap = CAP.get(k)
            if cap is not None: y = (1 if y > 0 else -1) * min(abs(y), cap)
            out[k] = y if abs(y) >= 0.005 else (0.01 if y >= 0 else -0.01)
        for k, x in cost_ax.items():
            if abs(x) >= 0.005: out[k] = round(x, 2)
        parts = []
        for k, v in out.items():
            if k == 'wing': parts.append(f'wing={v}')
            else: parts.append(f'{k}{"+" if v > 0 else "-"}{abs(v):.2f}')
        eff = ';'.join(parts)
        # 组合档必须跟着基础值一起改（差量保留：variant = 旧variant − 旧base，再加到新base上）
        new_variants = []
        old_a = axes_of(n['eff'])
        for v in (n.get('effByNode') or []):
            va = axes_of(v['eff'])
            delta = {}
            for k in set(va) | set(old_a):
                if k == 'wing': continue
                delta[k] = va.get(k, 0) - old_a.get(k, 0)
            merged = dict(out)
            for k, dv in delta.items():
                if abs(dv) < 1e-9 or k in ('wing',): continue
                merged[k] = round(merged.get(k, 0) + dv, 2)
            mparts = []
            for k, val in merged.items():
                if k == 'wing': mparts.append(f'wing={val}')
                elif abs(val) >= 0.005: mparts.append(f'{k}{"+" if val > 0 else "-"}{abs(val):.2f}')
            nv = dict(v); nv['eff'] = ';'.join(mparts); new_variants.append(nv)
        # 封顶 / 单轴撑不住时，价格回落到「数值实际值多少」——不能出现买不到预期价值的陷阱
        v_act = 0.0
        for k, x in out.items():
            if k == 'wing': v_act += WING.get(x, 0)
            else: v_act += x / 0.01 * unit(k, i, showp)
        pr = max(5, min(price[i], round(v_act / E0 / (RHO ** npv)))) if price[i] else 0
        rows.append((i, n['col'], n['tier'], n['cost'], pr, n['eff'], eff, vt, new_variants))

    big = sorted([r for r in rows if r[6] != r[5]], key=lambda r: -abs(len(r[6]) - len(r[5])))[:10]
    print(f"{'id':10s}{'列':4s}{'价':>4}{'目标V':>7}  新数值")
    for r in big:
        print(f'{r[0]:10s}{r[1]:4s}{r[4]:4d}{r[7]:7.2f}  {r[6]}')

    if '--apply' in sys.argv:
        shutil.copy(P_NODE, 'data/_bak_nodes_before_baseprice.json')
        for i, col, t, oldc, pr, oldeff, neweff, vt, nv in rows:
            N[i]['cost'] = pr
            if '--values' in sys.argv:
                N[i]['eff'] = neweff
                if nv: N[i]['effByNode'] = nv
        open(P_NODE, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
        print('\n已写回；备份 data/_bak_nodes_before_baseprice.json'
              + ('' if '--values' in sys.argv else '（只改价）'))


main()
