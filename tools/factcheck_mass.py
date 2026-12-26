#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""体重档位的事实核查：现在分的这几档，会不会让某些物种跑不通？

四个问题，逐个物种问一遍：

  ① 真值落在轴外吗？（< 10 g 或 > 8,870 kg）
  ② 真值落在**它自己那条梯子**的某一档里吗？
     ——梯子有两条（coel / root），同一个名字在两边的区间不一样：
        `中型化` 在虚骨龙类那条是 122–387 kg，在角鼻龙类那条是 110–671 kg。
        拿错梯子判，会把 550 kg 的角鼻龙误判成「够不到」。
  ③ 真值在**当前买的这一档**的区间里吗？
     ——不在的话，档内微调被夹住，调不到真值；得换一档。
  ④ 真值会撞自己已经买下的特征的体型门吗？
     ——比如一只买到 `飞羽`（上限 50 kg）的鸟，真实体重 60 kg，那它根本不该存在。

用法：
    python tools/factcheck_mass.py          # 自动取最新版本
    python tools/factcheck_mass.py v92      # 指定版本

退出码：有「结构性跑不通」（轴外 / 撞门 / 买不到应属档）时为 1，否则 0。
"""
import json
import math
import os
import re
import sys

D = lambda *p: os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *p)


def latest(prefix):
    fs = [f for f in os.listdir(D('data')) if re.fullmatch(rf'{prefix}_v\d+\.json', f)]
    fs.sort(key=lambda f: int(re.search(r'_v(\d+)\.json', f).group(1)))
    return fs[-1] if fs else None


ver = sys.argv[1] if len(sys.argv) > 1 else None
ndoc = f'nodes_{ver}.json' if ver else latest('nodes')
rdoc = f'theropod_routes_{ver}.json' if ver else latest('theropod_routes')
N = json.load(open(D('data', ndoc), encoding='utf-8'))
R = json.load(open(D('data', rdoc), encoding='utf-8'))['species']
BY = {n['id']: n for n in N['nodes']}
AXD = N['axes']
AX = AXD['axes']
TR = AXD['trim']
FAC = AXD['trimFactor']
FLOOR, CEIL = AXD['floor'], AXD['ceil']


def rung_in(lad, kg):
    for i, e in enumerate(AX[lad]):
        if e['lo'] - 1e-9 <= kg <= e['hi'] + 1e-9:
            return i, e
    return None, None


def own_ladder(owned):
    """在虚骨龙类那条梯子上，还是角鼻龙类那条——引擎用 `小型化 I` 判定。"""
    return 'coel' if '小型化 I' in owned else 'root'


def mass_ok(nid, kg):
    n = BY[nid]
    return ((not n.get('minMass') or kg >= n['minMass'])
            and (not n.get('maxMass') or kg <= n['maxMass']))


def closure(goals):
    seen, st = set(), list(goals)
    while st:
        x = st.pop()
        if x in seen or x not in BY:
            continue
        seen.add(x)
        for p in BY[x]['prev'] + (BY[x].get('prevOne') or []):
            st.append(p)
    return seen


def conflicts(ids):
    return [(x, e) for x in ids for e in (BY[x].get('excl') or []) if e in ids and x < e]


def raw_phi(kg, mt):
    x = math.log(kg / mt)
    if x == 0:
        return 0.0
    return (TR['C'] * abs(x) ** TR['gamma']
            * (math.sqrt(kg * mt) / TR['mRef']) ** TR['beta']
            * (TR['kUp'] if x > 0 else TR['kDown']))


def trim_cost(e, target):
    """从这一档的标称挪到 target 要多少 EP（含逐档封顶）。"""
    v = raw_phi(target, e['kg']) * FAC[e['id'] or '__base__']
    if v > 1e-9:
        return max(TR['minCost'], math.ceil(v))
    return 0


print('=' * 78)
print(f'体重档位事实核查   数据：{ndoc} / {rdoc}')
print(f'轴的端点：{FLOOR * 1000:.0f} g  –  {CEIL:,.0f} kg')
print('=' * 78)

outside, within, offby, blocked = [], [], [], []

for s in R:
    real, mass, owned = s['real'], s['mass'], s['owned']
    lad = own_ladder(owned)

    # ① 轴外
    if real < FLOOR - 1e-9 or real > CEIL + 1e-9:
        outside.append((s['name'], real))
        continue

    # ② 真值在自己那条梯子上有没有档
    ri, tr = rung_in(lad, real)
    ci, cur = rung_in(lad, mass)
    if tr is None or cur is None:
        blocked.append((s['name'], real, lad, '真值不落在本梯子任何一档里'))
        continue

    # ④ 撞门（先查，撞门比「换档」严重）
    bad_gate = [(n, BY[n].get('minMass'), BY[n].get('maxMass'))
                for n in owned if n in BY and not mass_ok(n, real)]

    if ri == ci:
        # ③ 本档内能不能调到真值
        within.append((s['name'], mass, cur['id'], real, trim_cost(cur, real)))
    else:
        # 要换档：那一档买得到吗
        body = set(owned) | closure([tr['id']])
        conf = conflicts(body)
        need = sorted(x for x in (closure([tr['id']]) - set(owned))
                      if 'mass=' not in (BY[x].get('eff') or ''))
        gap = real / cur['hi'] if real > cur['hi'] else cur['lo'] / real
        offby.append({'name': s['name'], 'mass': mass, 'cur': cur['id'],
                      'real': real, 'want': tr['id'], 'gap': gap,
                      'need': need, 'conf': conf, 'gate': bad_gate})

print(f'\n① 真实体重在轴外：{len(outside)}')
for x in outside:
    print('    ', x)

print(f'\n② 真值不落在任何一档：{len([b for b in blocked if "任何一档" in b[3]])}')

print(f'\n③ 真值落在**本档区间内**（档内微调可直达）：{len(within)} / {len(R)}')
if within:
    by = {}
    for w in within:
        by[w[4]] = by.get(w[4], 0) + 1
    print('     微调成本分布（EP → 物种数）：',
          ' · '.join(f'{k}:{v}' for k, v in sorted(by.items())))
    worst = max(within, key=lambda w: w[4])
    print(f'     最贵：{worst[0]} {worst[1]:g} → {worst[3]:g} kg，{worst[4]} EP')

print(f'\n④ 真值落在**别的档**里（档内调不到，须换一档）：{len(offby)}')
if offby:
    print(f"   {'物种':<10}{'现重':>7}{'现档':<10}{'真值':>7}{'应属档':<11}{'超出边界':>9}  需补前置")
    for o in sorted(offby, key=lambda o: -o['gap']):
        tag = '  ✗ ' + str(o['conf'][:2]) if o['conf'] else ''
        print(f"   {o['name']:<10}{o['mass']:>7g}{o['cur']:<10}{o['real']:>7g}"
              f"{o['want']:<11}{o['gap']:>8.2f}×  {o['need'] or '—'}{tag}")

print(f'\n⑤ 真值会撞自己特征的体型门：'
      f'{len([b for b in blocked]) + sum(1 for o in offby if o["gate"])}')
for o in offby:
    if o['gate']:
        print('    ', o['name'], o['real'], o['gate'])

hard = len(outside) + len([b for b in blocked if '任何一档' in b[3]]) \
    + sum(1 for o in offby if o['conf'])
print('\n' + '=' * 78)
print(f'结构性跑不通（轴外 / 无档 / 有冲突买不到）：{hard}')
print(f'能建出来但调不到真值（差一档）：{len(offby)}')
print('=' * 78)
sys.exit(1 if hard else 0)
