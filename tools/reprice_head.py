# -*- coding: utf-8 -*-
"""头部列重定价 + 重定数值（v2026.69）。默认只出表，--apply 才写回。

模型（全部由引擎公式推出，见 docs/DESIGN-v2026.69）：
  1 V = 1 EP 的整局期望价值，两条通道：
    面积  dEP/df = 4330×0.027×12×1.5×√f；f=0.30 时 +1% 疆域 = 11.5 EP
    存活  危机占整局 20.2%；f=0.30 时危机期本可赚 70 EP → +1% N = 0.70 EP
  轴单价（每 +0.01，EP）由 EFF_W、RISK_W、疾病式、扩张折扣式推出。
  价格 = V / e(T, n)；e 每层 +4%、每前置 +8.37%；基础 e0 = 0.18。

「成本轴」= metab / risk（单位价值为负，不论写在加号还是减号）：只封顶、不参与缩放。
「收益轴」= 其余有正单价的轴：按同一比例缩放到层级预算 V(T)。
"""
import json, re, math, sys, shutil

P_NODE = 'data/nodes_v103.json'
SERIES = {'叶状齿', '深切齿', '碎骨齿', '细尖弯齿', '长吻多齿', '圆锥齿', '无齿喙'}
ORDER = ['锯齿齿', '上颌窗', '方颧骨接触', '颌力强化', '深颌短脸', '短高颅', '狭长颅',
         '头骨加固', '轻化颅骨', '致密实心颅', '小头', '巨型头骨', '大脑化', '视觉增强',
         '嗅觉增强', '喙部操作', '开颌斩击', '神经元微型化', '眶上脊', '角鼻', '泪骨角',
         '头冠', '羽冠', '眶上角']

# v2026.86：温度轴拆成 tempC/tempH，单位是 ℃。老单价 .090 是「每 0.01 tol」，
# 而 1.0 tol 原等于 26 ℃/侧 ⇒ 每 ℃ 一侧 = .090/0.26 ≈ .346；CAP 同理（.10 tol ≈ 2.6 ℃）。
P = {'forage': .112, 'jaw': .084, 'weapon': .042, 'reach': .035, 'sense': .112, 'loco': .154,
     'metab': -.636, 'risk': -.294, 'resist': .100, 'tempC': .346, 'tempH': .346, 'width': .250,
     'aqua': .134, 'arbor': .125, 'glide': .107, 'fossor': .054, 'noct': .050,
     'r': .100, 'know': .000, 'size': .000}
# ⚠ v2026.70 起 tier = 前置链深度，这张按「旧层级」写的展示单价表已经失效：
# 展示的边际价是**已堆展示和 S 的函数**（46.8·e^(−S/0.60)/100），与层级无关。
# 在把 SHOW_P 改成「按节点在堆叠顺序里的位置」之前，**不要跑 --values**，否则算出来的
# 展示节点 V 会按 T1/T2 取到 0.40/0.10，价格会飘出十倍。
SHOW_P = {1: .40, 3: .30, 4: .25, 5: .20, 6: .18, 7: .15, 8: .10}
CAP = {'forage': .25, 'jaw': .40, 'weapon': .60, 'reach': .25, 'sense': .50, 'loco': .18,
       'resist': .30, 'width': .20, 'aqua': .20, 'arbor': .20, 'glide': .20, 'fossor': .30,
       'noct': .35, 'r': .08, 'showBone': .60, 'showFeather': .60, 'tempC': 2.6, 'tempH': 2.6}
NEG_CAP = {'metab': .04, 'risk': .03}
# 层级不再额外给效率：实测 V 无法随层级高速增长（第十二节），
# 「更划算」只由前置提供——这是唯一在数据上成立的形式。
E0, RHO = 0.30, 1.0837


def axes_of(eff):
    o = {}
    for m in re.finditer(r'(?:^|[;\s])([A-Za-z0-9_]+)\s*([+-])\s*([\d.]+)', eff or ''):
        o[m.group(1)] = o.get(m.group(1), 0) + float(m.group(3)) * (1 if m.group(2) == '+' else -1)
    return o


def unit(k, tier):
    """每 +0.01 该轴的 EP 价值（可负）"""
    if k in ('showBone', 'showFeather'):
        return SHOW_P.get(tier, .10)
    return P.get(k, 0.0)


def v_of(a, tier):
    return sum(x / 0.01 * unit(k, tier) for k, x in a.items())


def target_v(tier):
    """层级预算：v2026.70 起 tier = 前置链深度（T0 种子、T1 无前置…），
    全局最深 T11，所以节奏按 1.11/层、起点 1.60 —— 不再是旧的 1.165/层。
    注意：头部列现已被实装的值来自旧 tier 曲线，本脚本重跑会得到更小的值。"""
    return 1.60 * (1.11 ** max(0, tier - 1))


def e_of(tier, nprev):
    return E0 * (RHO ** nprev)


def build(n):
    tier = n['tier']
    # 只改价时（没有 --values），按**当前 eff** 算 V，否则算出来的价对应的是另一个人设
    a = axes_of(n['eff'])
    if '--values' not in sys.argv:
        v = v_of(a, tier)
        return n['eff'], v, max(5, round(v / e_of(tier, len(n.get('prev') or [])))), 1.0, []
    # 按「价值符号」分类：metab+ 是成本、metab− 是收益（负单价 × 负值 = 正价值）
    cost_ax, fixed_ben, ben_ax, dropped = {}, {}, {}, []
    for k, x in a.items():
        u = unit(k, tier)
        if u == 0:
            dropped.append(k)                   # size / know：无单价、无消费方
            continue
        if k in NEG_CAP:                        # 只封顶，不参与缩放
            lim = NEG_CAP[k]; x = max(-lim, min(lim, x))
        if x / 0.01 * u < 0:                    # 按**价值符号**分类：jaw−0.18 也是成本
            cost_ax[k] = x
        elif x / 0.01 * u > 0:
            (fixed_ben if k in NEG_CAP else ben_ax)[k] = x
    v_cost = sum(x / 0.01 * unit(k, tier) for k, x in cost_ax.items())
    v_fix = sum(x / 0.01 * unit(k, tier) for k, x in fixed_ben.items())
    v_ben = sum(x / 0.01 * unit(k, tier) for k, x in ben_ax.items())
    vt = target_v(tier)
    # 只放不缩：宁可贵一点，也不把现有内容砍掉
    s = 1.0 if v_ben <= 0 else max(1.0, (vt - v_cost - v_fix) / v_ben)
    out = {}
    for k, x in ben_ax.items():
        y = round(x * s, 2)
        y = min(y, CAP.get(k, y))
        y = max(0.01, y)
        out[k] = y
    # 成本轴原样保留（叙事不能丢：大头骨就该付代谢）
    for k, x in list(cost_ax.items()) + list(fixed_ben.items()):
        if abs(x) >= 0.005:
            out[k] = round(x, 2)
    eff = ';'.join(f'{k}{"+" if v > 0 else "-"}{abs(v):.2f}' for k, v in out.items())
    v = v_of(out, tier)
    cost = max(5, round(v / e_of(tier, len(n.get('prev') or []))))
    return eff, v, cost, s, dropped


def main():
    d = json.load(open(P_NODE, encoding='utf-8'))
    N = {x['id']: x for x in d['nodes']}
    # 二分 e0，使头部列总价 = TARGET_TOTAL（基础性价比由预算决定，不是拍的）
    TARGET_TOTAL = 241
    global E0
    lo, hi = 0.02, 2.0
    for _ in range(60):
        mid = (lo + hi) / 2; E0 = mid
        tot = sum(build(N[nid])[2] for nid in ORDER)
        if tot > TARGET_TOTAL: lo = mid
        else: hi = mid
    E0 = (lo + hi) / 2
    vsum = sum(build(N[nid])[1] for nid in ORDER)
    print(f'ΣV={vsum:.1f}　目标总价 {TARGET_TOTAL} → e0={E0:.3f}')
    rows, tot_old, tot_new = [], 0, 0
    print(f"{'id':10s}{'T':>3}{'pre':>4}{'现价':>5}{'新价':>5}{'V':>6}{'缩放':>6}   新 eff")
    for nid in ORDER:
        n = N[nid]
        eff, v, cost, s, dr = build(n)
        rows.append((nid, n['cost'], cost, v, eff))
        tot_old += n['cost']; tot_new += cost
        print(f"{nid:10s}{n['tier']:3d}{len(n.get('prev') or []):4d}{n['cost']:5d}{cost:5d}{v:6.2f}{s:6.2f}   {eff}"
              + (f'   [drop:{",".join(dr)}]' if dr else ''))
    print(f"\n总价 {tot_old} → {tot_new}")
    if '--values' in sys.argv and '--force' not in sys.argv:
        print('✗ --values 会按失效的 SHOW_P 重算展示轴，先修 SHOW_P 或加 --force')
        return
    if '--apply' in sys.argv:
        shutil.copy(P_NODE, 'data/_bak_nodes_before_reprice.json')
        for nid, oc, nc, v, eff in rows:
            N[nid]['cost'] = nc
            if '--values' in sys.argv:
                N[nid]['eff'] = eff
        open(P_NODE, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
        print('已写回；备份 data/_bak_nodes_before_reprice.json'
              + ('' if '--values' in sys.argv else '（只改价；要连数值一起改加 --values）'))


main()
