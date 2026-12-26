# -*- coding: utf-8 -*-
"""大型兽脚类区分度诊断：把 12 个真实属映射到树上的节点闭包，
统计「有多少对属在树上是同一条路」——同路 = 玩家无法把它们区分开。

对照两组：v2.24 现状 vs 加上 P0 候选节点之后。
"""
import json, re, itertools

D = lambda p: 'data/' + p
d = json.load(open(D('nodes_v28.json'), encoding='utf-8'))
nodes = d['nodes']
BY = {n['id']: n for n in nodes}

# ---------- P0 候选：这里只写「目标特征」，不改动数据 ----------
P0 = {
    '致密实心颅': dict(prev=['头骨加固'], excl=['轻化颅骨'], eff='resist+0.10;jaw+0.10'),
    '颊齿列前伸': dict(prev=['颌力强化', '深颌短脸'], excl=['碎骨齿'], eff='width+0.15;jaw-0.05'),
    '狭长颅':     dict(prev=['颌力强化'], excl=['深颌短脸'], eff='width+0.10;jaw+0.05'),
    '巨手镰爪':   dict(prev=['前肢强化'], excl=['前肢退化'], eff='weapon+0.20;reach+0.05'),
    '长骨气腔化': dict(prev=['气囊扩张'], eff='loco+0.05;size-0.05'),
}

# ---------- 12 个大型兽脚类属，各自的「标志性特征集」 ----------
TAXA = {
    '异特龙属':   ['巨型头骨', '头骨加固', '狭长颅', '前肢强化', '前肢延长', '趾行足'],
    '南方巨兽龙属': ['巨型头骨', '头骨加固', '狭长颅', '前肢强化', '前肢延长', '趾行足'],
    '鲨齿龙属':   ['巨型头骨', '头骨加固', '狭长颅', '长吻锥齿', '前肢强化', '趾行足'],
    '玛君龙属':   ['巨型头骨', '头骨加固', '角鼻', '狭长颅', '前肢强化', '趾行足'],
    '牛龙属':     ['巨型头骨', '头骨加固', '角鼻', '颊齿列前伸', '前肢强化', '趾行足'],
    '暴龙属':     ['巨型化', '碎骨齿', '头骨加固', '巨型头骨', '致密实心颅', '趾行足'],
    '达能龙属':   ['巨型化', '碎骨齿', '头骨加固', '巨型头骨', '致密实心颅', '趾行足'],
    '棘龙属':     ['修长巨型化', '长吻锥齿', '半水生', '背脊', '加长颈', '加长尾'],
    '似鸟龙属':   ['无齿喙', '长腿', '二次大型化', '趾行足', '长骨气腔化'],
    '镰刀龙属':   ['巨型前爪', '前肢延长', '无齿喙', '肠腔扩张', '二次巨型化', '尾综骨'],
    '伶盗龙属':   ['前肢强化', '巨手镰爪', '飞羽', '加长尾', '长骨气腔化'],
    '阿尔瓦雷斯龙类': ['前肢退化', '巨型前爪', '食虫专精', '长骨气腔化'],
}


def build(extra=None, relax=True):
    """返回 (BY, closure)；extra 为 {id: {prev,excl,eff}} 注入的新节点。
    relax=True 时同时应用「放宽过严互斥 + 巨型头骨二选一」这组配套改动。"""
    by = {n['id']: dict(n) for n in nodes}
    if relax:
        # 长吻与巨颅/短深颅并不互斥：巨齿龙、鲨齿龙就是「长吻 + 巨颅」
        for a, b in (('长吻锥齿', '巨型头骨'), ('长吻锥齿', '深颌短脸')):
            by[a]['excl'] = [e for e in by[a]['excl'] if e != b]
            by[b]['excl'] = [e for e in by[b]['excl'] if e != a]
        # 巨颅有两种形态：短而深（阿贝力龙科/暴龙系）与长而高（异特龙超科/鲨齿龙科）
        by['巨型头骨']['prev'] = ['大型化']
        by['巨型头骨']['prevOne'] = ['深颌短脸', '狭长颅']
    for k, v in (extra or {}).items():
        by[k] = dict(id=k, col='头部', sub='', tier=9, cost=10, prev=v['prev'],
                     prevOne=None, excl=v.get('excl'), eff=v['eff'], gate=False, alpha=None)

    def cl(g):
        s = set(g); ch = True
        while ch:
            ch = False
            for i in list(s):
                if i not in by:
                    continue
                for p in by[i]['prev']:
                    if p not in s and p in by:
                        s.add(p); ch = True
                al = by[i].get('prevOne') or []
                if al:
                    pk = [a for a in al if a in s]
                    if not pk:
                        ok = [a for a in al
                              if a in by and not any(
                                  a in (by.get(x, {}).get('excl') or [])
                                  or x in (by[a].get('excl') or []) for x in s)]
                        pk = ok[:1] or al[:1]
                    for a in pk:
                        if a not in s:
                            s.add(a); ch = True
        return s
    return by, cl


def conflict(by, ids):
    out = set()
    for x in ids:
        for e in (by.get(x, {}).get('excl') or []):
            if e in ids:
                out.add(tuple(sorted((x, e))))
    return out


def report(title, extra):
    by, cl = build(extra)
    print(f'\n=== {title} ===')
    sets = {}
    for name, goals in TAXA.items():
        ids = {x for x in cl(goals) if x in by}   # 基线时剔除尚不存在的新节点
        bad = conflict(by, ids)
        sets[name] = ids
        flag = ('  ⚠ 互斥冲突 ' + str(sorted(bad))) if bad else ''
        print(f'  {name:<12} {len(ids):>2} 节点{flag}')
    same = []
    diffs = []
    for a, b in itertools.combinations(TAXA, 2):
        ia, ib = sets[a], sets[b]
        sym = ia ^ ib
        if not sym:
            same.append((a, b))
        else:
            diffs.append((len(sym), a, b, sorted(sym)))
    total = len(TAXA) * (len(TAXA) - 1) // 2
    print(f'  属对总数 {total}；完全同路 {len(same)} 对：')
    for a, b in same:
        print(f'     · {a} == {b}')
    weak = [d for d in diffs if d[0] <= 1]
    print(f'  只差 1 个节点的「勉强可区分」对：{len(weak)}')
    for n, a, b, sym in weak:
        print(f'     · {a} ↔ {b}：差 {sym}')
    return sets, same


report('v2.24 现状（77 节点，含放宽互斥的配套改动）', None)
report('加上 P0 候选之后', P0)

# 逐个加，看每个候选各贡献多少
print('\n=== P0 逐个贡献（节点数变化 = 该属可用信息量）===')
base, s0 = report('基准（无新增）', None)
for k in P0:
    s, same = report(f'+ {k}', {k: P0[k]})
    d = sum(len(s[t]) - len(base[t]) for t in TAXA)
    print(f'  → {k}：12 个属的闭包节点数合计 {sum(len(base[t]) for t in TAXA)} → {sum(len(s[t]) for t in TAXA)}（+{d}）')

# 逐属列出 P0 带来的新特征
print('\n=== 各属在 P0 后新增的可用特征 ===')
_, s_p0 = report('P0 全部', P0)
for t in TAXA:
    add = sorted(s_p0[t] - base[t])
    print(f'  {t:<12} +{len(add):<2} {add}')
