# -*- coding: utf-8 -*-
"""变异：候选池 + 按压力的定向偏置。原型，只验证规则，不接游戏。

三条硬规则
----------
1. **不可退的东西不能变异出来**：irreversible(6) / 支系 own(45) / massStep(13)。
   变异出来的性状必须与买来的同权（可退、可被 effDropBy 削减、占 excl），
   否则随机性会变成永久锁死。
2. **突变是盲的，偏置来自压力**：候选池内按权重抽，权重 = 0.05 + Σ(压力×专属性状权重)。
   中性节点（形态/装饰/武器）固定给 0.30，不随环境变。
3. **允许跳一级前置**（关键创新）：否则「储水组织」永远变不出来——它要
   「皮肤色素」，而后者没人会为它单独花 4 EP。

为什么不用「数值轴 × 压力」映射：试过两版都失败。
  v1 连续加权 `0.5+0.5s`：干旱区/湿润区固定分布 70% vs 71%，差 1 个百分点。
  v2 三档分类：`beneficial` 占 60% 以上——`resist` 被干旱和捕食共用、
  `width` 被资源/竞争/空间共用，于是任何带 width 的节点在哪儿都"有利"。
  **轴是数值，不是功能**，同一根轴在不同压力下含义不同，映射必然糊。
  改成节点 id 精确标注，一次说清一个性状为什么在这里有用。

只取数据里真有的压力。**没有寒冷**：1708 个区 T 最低 12.8°C，中生代是温室气候。
"""
import json, math, random, re, sys, collections
sys.path.insert(0, 'tools')
import guild_traits as GT

HTML = 'prototype-nodes-v2.html'
AXIS_RE = re.compile(r'([A-Za-z_][A-Za-z_0-9]*)([+-])(\d+(?:\.\d+)?)')

def load_nodes():
    s = open(HTML, encoding='utf-8').read()
    i = s.find('const DATA = '); j = s.find('};', i)
    return json.loads(s[i + len('const DATA = '):j + 1])['nodes']

NODES = load_nodes()
BY = {n['id']: n for n in NODES}

# ── 压力 → 专属性状（节点 id 级，一个性状只说一件事）────────────
# 值 = 该压力下这个性状的权重。没列的就是中性（形态、装饰、武器、食性微调）。
ADAPT = {
    'arid': {'储水组织': 2.0, '散热调节': 1.5, '皮肤色素': 1.2, '背脊': 0.8},
    'wet':  {'半水生': 2.0, '加长颈': 1.0},
    'pred': {'洞穴栖息': 2.0, '掘穴': 2.0, '群居': 1.5, '免疫强化': 1.2,
             '巢域守卫': 1.0, '孵卵行为': 1.0, '奔跑足': 1.0, '迁徙': 0.8},
    'comp': {'食性拓宽': 2.0, '食虫专精': 1.2, '昼夜活动': 1.5, '肠腔扩张': 1.0,
             '颌力强化': 0.8, '巨型头骨': 0.8, '协同围猎': 0.8, '近身压制': 0.8,
             '伏击猎手': 0.8, '追击猎手': 0.8, '回声定位': 1.0},
    'tiny': {'同类取食': 2.0, '树栖': 1.5, '悬垂栖息': 1.0, '抓握足': 1.0,
             '掘穴': 0.8},
}
W_BASE = 0.05        # 连"完全不适应"的性状也有极小概率冒出来
W_NEUTRAL = 0.30     # 中性突变（形态/装饰/武器）的固定权重
MIN_W = 0.25         # 压力低于这个强度不参与

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def pressures(reg, greg, pm, pdiet):
    ai = float(reg.get('ai', 1.0)); P = float(reg.get('P', 900))
    dry = float(reg.get('dry', 0)); area = float(reg.get('area', 5))
    p_arid = clamp((ai - 0.75) / 0.85) * 0.7 + clamp(dry / 12.0) * 0.3
    p_scarce = clamp((1150 - P) / 800)
    p_pred = 0.0; p_comp = 0.0
    if greg:
        for e in greg['sp']:
            t = GT.lookup(e[0])
            if not t: continue
            ratio = float(t[1]) / max(pm, 1e-6); dt = t[2]
            if dt == 'carn':
                if 2.0 <= ratio <= 20.0: p_pred = max(p_pred, 1.0)
                elif 0.5 <= ratio < 2.0: p_pred = max(p_pred, 0.5)
            if ((dt == pdiet) or pdiet == 'omni' or dt == 'omni') and 0.4 <= ratio <= 2.5:
                p_comp += 0.28
    p = {'arid': p_arid, 'wet': clamp(1.0 - p_arid * 1.4),
         'scarce': p_scarce, 'pred': clamp(p_pred),
         'comp': clamp(p_comp), 'tiny': clamp((2.5 - area) / 2.3)}
    return {k: (v if v >= MIN_W else 0.0) for k, v in p.items()}

def weight(node, press):
    nid = node['id']
    hit = False; w = W_BASE
    for p, table in ADAPT.items():
        s = press.get(p, 0.0)
        if s <= 0: continue
        if nid in table:
            w += s * table[nid]; hit = True
    return (w if hit else W_NEUTRAL)

def blocked(n, owned, chain):
    if n['id'] in owned: return True
    if n.get('irreversible'): return True
    if set(n.get('own') or []) & chain: return True
    if n.get('massStep'): return True
    if set(n.get('excl') or []) & owned: return True
    return False

def mass_ok(n, mass):
    if n.get('minMass') and mass < n['minMass']: return False
    if n.get('maxMass') and mass > n['maxMass']: return False
    return True

def pool(owned, chain, mass, max_skip=1):
    out = []; owned = set(owned)
    for n in NODES:
        if blocked(n, owned, chain) or not mass_ok(n, mass): continue
        miss = [p for p in (n.get('prev') or []) if p not in owned]
        po = n.get('prevOne')
        if po and not (set(po) & owned): miss.append(po[0])
        if not miss: out.append((n, [])); continue
        if len(miss) != 1 or max_skip < 1: continue
        p = BY.get(miss[0])
        if not p or blocked(p, owned, chain) or not mass_ok(p, mass): continue
        if any(x not in owned for x in (p.get('prev') or [])): continue
        if p.get('prevOne') and not (set(p['prevOne']) & owned): continue
        out.append((n, [miss[0]]))
    return out

def draw(cand, press, rng):
    ws = [weight(n, press) for n, _ in cand]
    return rng.choices(range(len(cand)), weights=ws, k=1)[0]
