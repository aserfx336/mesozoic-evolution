# -*- coding: utf-8 -*-
"""v2.17 → v2.18 回归：只该有 EP 变，不该有 K-Pg / 体重 / wing 变。"""
import json, os, re

D = lambda *p: os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *p)
RANK = {'glide': 0, 'flap': 1, 'fly': 2}

ROUTES = {
    '异特龙': ['巨型头骨', '头骨加固'],
    '暴龙': ['巨型化', '碎骨齿', '头骨加固'],
    '棘龙': ['修长巨型化', '长吻锥齿', '半水生', '背帆'],
    '似鸟龙': ['无齿喙', '长腿', '二次大型化'],
    '镰刀龙': ['巨型前爪', '前肢延长', '无齿喙', '肠腔扩张', '二次巨型化', '尾综骨'],
    '单爪龙': ['前肢退化', '巨型前爪', '食虫专精'],
    '鸟': ['动力飞行', '飞羽'],
    '鸟·全体': ['动力飞行', '飞羽', '孵卵行为', '群居', '树栖'],
    '穴居鸟': ['动力飞行', '飞羽', '掘穴', '洞穴栖息'],
    '擅攀鸟龙': ['加长指头', '树栖', '小型化 II'],
    '奇翼龙': ['膜翼', '树栖', '小型化 III'],
    '奇翼龙·洞穴': ['膜翼', '树栖', '小型化 III', '洞穴栖息'],
    '膜翼鸟·蝙蝠型': ['动力飞行', '膜翼', '小型化 III', '食虫专精', '昼夜活动',
                      '洞穴栖息', '悬垂栖息'],
    '膜翼鸟·蝙蝠全能': ['动力飞行', '膜翼', '小型化 III', '食性拓宽', '昼夜活动', '洞穴栖息',
                        '悬垂栖息', '回声定位', '空中捕食'],
    '翼龙型': ['动力飞行', '膜翼', '四足弹射', '飞行大型化'],
    '翼龙型·拾荒': ['动力飞行', '膜翼', '四足弹射', '飞行大型化', '食性拓宽', '空中捕食'],
}


def load(path):
    nodes = json.load(open(path, encoding='utf-8'))['nodes']
    return nodes, {n['id']: n for n in nodes}


def closure(BY, goals):
    s = set(goals)
    ch = True
    while ch:
        ch = False
        for i in list(s):
            for p in BY[i]['prev']:
                if p not in s:
                    s.add(p); ch = True
            alts = BY[i].get('prevOne') or []
            if alts:
                pick = [a for a in alts if a in s]
                if not pick:
                    ok = [a for a in alts
                          if not any(a in BY[x].get('excl', []) or x in BY[a].get('excl', [])
                                     for x in s)]
                    pick = ok[:1] or alts[:1]
                for p in pick:
                    if p not in s:
                        s.add(p); ch = True
    return s


def stat_sum(BY, ids, key):
    tot = 0
    for i in ids:
        for c in [BY[i]['eff']] + [r['eff'] for r in (BY[i].get('effByNode') or [])
                                   if all(x in ids for x in r.get('need') or [])][:1]:
            for m in re.findall(rf'{key}([+-][\d.]+)', c):
                tot += float(m)
    return tot


def mass_of(BY, ids):
    m = 1000.0
    for n in BY.values():
        if n['id'] in ids and 'mass=' in n['eff']:
            m = float(n['eff'].split('mass=')[1].split(';')[0])
    return m


def wing_state(BY, ids):
    best, out = -1, 'none'
    for i in ids:
        for c in [BY[i]['eff']] + [r['eff'] for r in (BY[i].get('effByNode') or [])
                                   if all(x in ids for x in r.get('need') or [])][:1]:
            for m in re.findall(r'wing=(\w+)', c):
                if RANK[m] > best:
                    best, out = RANK[m], m
    return out


def kpg(BY, ids):
    mm, w, wg = mass_of(BY, ids), stat_sum(BY, ids, 'width'), wing_state(BY, ids)
    s = 0
    if wg == 'fly': s += 3
    elif wg == 'flap': s += 1
    if '掘穴' in ids: s += 1
    if '半水生' in ids: s += 1
    if '洞穴栖息' in ids and mm <= 5 and '掘穴' not in ids: s += 1
    if mm <= 5: s += 2
    elif mm <= 25: s += 1
    elif mm <= 250: pass
    else: s -= 2
    if mm > 1000: s -= 1
    if w >= 0.3: s += 2
    elif w >= 0.15: s += 1
    if '食虫专精' in ids: s += 1
    if '食性拓宽' in ids: s += 1
    k = '繁荣' if s >= 5 else '幸存' if s >= 3 else '边缘' if s >= 1 else '灭绝'
    return k, s


old_nodes, OLD = load(D('data', 'nodes_v21.json'))
new_nodes, NEW = load(D('data', 'nodes_v22.json'))
fmt = lambda k: (f'{k/1000:.1f} t' if k >= 1000 else (f'{k:.0f} kg' if k >= 1 else f'{k*1000:.0f} g'))

print(f'{"路线":<16}{"v2.17":>18}{"v2.18":>18}   一致?')
bad = 0
for name, goals in ROUTES.items():
    o, n = closure(OLD, goals), closure(NEW, goals)
    oe, ne = sum(OLD[i]['cost'] for i in o), sum(NEW[i]['cost'] for i in n)
    ok_, ns_ = kpg(OLD, o), kpg(NEW, n)
    same = (ok_ == ns_ and mass_of(OLD, o) == mass_of(NEW, n)
            and wing_state(OLD, o) == wing_state(NEW, n))
    if not same:
        bad += 1
    print(f'{name:<16}{f"{len(o)}n/{oe}EP {ok_[0]}{ok_[1]:+d}":>18}'
          f'{f"{len(n)}n/{ne}EP {ns_[0]}{ns_[1]:+d}":>18}   {"OK" if same else "⚠ 变了"}')

print(f'\n{"一致" if bad == 0 else f"{bad} 条路线有非成本变化"}')
print(f'节点 {len(old_nodes)} → {len(new_nodes)}，EP {sum(x["cost"] for x in old_nodes)} → {sum(x["cost"] for x in new_nodes)}')
