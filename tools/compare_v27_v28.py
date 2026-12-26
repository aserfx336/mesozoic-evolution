# -*- coding: utf-8 -*-
"""v2.23 → v2.24 回归：背帆 → 背脊（半水生 由前置降为组合档）

两边都用**修正后**的统计函数（effOf 是替换语义，不是节点 eff + 组合档相加），
否则会把 v2.22 遗留的 Python 双算 bug 误读成本次改动引起的变化。
"""
import json, re

D = lambda p: 'data/' + p


def load(p):
    d = json.load(open(D(p), encoding='utf-8'))
    return {n['id']: n for n in d['nodes']}


A = load('nodes_v27.json')
B = load('nodes_v28.json')

RENAMED = {'背帆': '背脊'}          # v2.24 改名
ROUTES = {
    '异特龙': ['巨型头骨', '头骨加固'], '暴龙': ['巨型化', '碎骨齿', '头骨加固'],
    '棘龙': ['修长巨型化', '长吻锥齿', '半水生', '背帆'],
    '似鸟龙': ['无齿喙', '长腿', '二次大型化'],
    '镰刀龙': ['巨型前爪', '前肢延长', '无齿喙', '肠腔扩张', '二次巨型化', '尾综骨'],
    '单爪龙': ['前肢退化', '巨型前爪', '食虫专精'],
    '鸟': ['动力飞行', '飞羽'], '鸟·全体': ['动力飞行', '飞羽', '孵卵行为', '群居', '树栖'],
    '穴居鸟': ['动力飞行', '飞羽', '掘穴', '洞穴栖息'],
    '擅攀鸟龙': ['加长指头', '树栖', '小型化 II'],
    '奇翼龙': ['膜翼', '树栖', '小型化 III'],
    '奇翼龙·洞穴': ['膜翼', '树栖', '小型化 III', '洞穴栖息'],
    '膜翼鸟·蝙蝠型': ['动力飞行', '膜翼', '小型化 III', '食虫专精', '昼夜活动', '洞穴栖息', '悬垂栖息'],
    '膜翼鸟·蝙蝠全能': ['动力飞行', '膜翼', '小型化 III', '食性拓宽', '昼夜活动', '洞穴栖息',
                        '悬垂栖息', '回声定位', '空中捕食'],
    '翼龙型': ['动力飞行', '膜翼', '四足弹射', '飞行大型化'],
    '翼龙型·拾荒': ['动力飞行', '膜翼', '四足弹射', '飞行大型化', '食性拓宽', '空中捕食'],
    '炫耀型·骨质': ['头冠', '角鼻', '眶上角', '求偶展示', '群居', '小型化 II'],
    '炫耀型·羽饰': ['皮肤色素', '绒羽', '虹彩羽色', '长尾饰羽', '羽冠', '求偶展示', '群居', '小型化 II'],
    '炫耀型·扇形': ['皮肤色素', '绒羽', '短尾', '尾综骨', '尾羽扇', '虹彩羽色', '羽冠',
                    '求偶展示', '群居', '小型化 II'],
    '炫耀型·独居': ['头冠', '角鼻', '眶上角', '求偶展示', '小型化 II'],
}
SIZE_EARLY = {'壮硕化', '中型化', '大型化', '巨型化', '修长巨型化', '二次大型化', '二次巨型化',
              '小型化 I', '小型化 II', '小型化 III'}

RANK = {'glide': 0, 'flap': 1, 'fly': 2}


def mk(BY, ren):
    def cl(g):
        s = set(g); ch = True
        while ch:
            ch = False
            for i in list(s):
                for p in BY[i]['prev']:
                    if p not in s:
                        s.add(p); ch = True
                al = BY[i].get('prevOne') or []
                if al:
                    pk = [a for a in al if a in s]
                    if not pk:
                        ok = [a for a in al
                              if not any(a in (BY[x].get('excl') or []) or x in (BY[a].get('excl') or [])
                                         for x in s)]
                        pk = ok[:1] or al[:1]
                    for a in pk:
                        if a not in s:
                            s.add(a); ch = True
        return s

    def mass(ids):
        """必须按**节点列表顺序**遍历（= 页面 NODES 的顺序），不能遍历 set：
        mass= 是多处覆盖写，最后写入的赢。set 迭代顺序不定，会随机取到 小型化 I/II。
        """
        m = 8.0
        for i in BY:
            if i in ids and 'mass=' in BY[i]['eff']:
                m = float(BY[i]['eff'].split('mass=')[1].split(';')[0])
        return m

    def eff(n, ids):
        mm = mass(ids)
        if n.get('effByNode'):
            for r in n['effByNode']:
                if all(x in ids for x in (r.get('need') or [])):
                    return r['eff']
            return n['eff']
        if n.get('effByMass'):
            for r in n['effByMass']:
                if mm <= r['max']:
                    return r['eff']
        return n['eff']

    def ss(ids, k):
        t = 0
        for i in ids:
            for m in re.findall(rf'(?<![A-Za-z]){k}([+-][\d.]+)', eff(BY[i], ids)):
                t += float(m)
        return round(t, 2)

    def wing(ids):
        best, out = -1, 'none'
        for i in ids:
            for m in re.findall(r'wing=(\w+)', eff(BY[i], ids)):
                if RANK[m] > best:
                    best, out = RANK[m], m
        return out

    def showb(ids):
        b = f = 0.0
        for i in ids:
            e = eff(BY[i], ids)
            for m in re.findall(r'showBone([+-][\d.]+)', e):
                b += float(m)
            for m in re.findall(r'showFeather([+-][\d.]+)', e):
                f += float(m)
        return round(b, 2), round(f, 2)

    def kpg(ids):
        mm, w, wg = mass(ids), ss(ids, 'width'), wing(ids)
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
        b, f = showb(ids)
        if '求偶展示' in ids and '群居' in ids:
            if max(b, f) >= 0.50: s += 2
            elif max(b, f) >= 0.35: s += 1
        return s, mm, wg

    return cl, kpg, showb, ss


clA, kpgA, showA, ssA = mk(A, RENAMED)
clB, kpgB, showB, ssB = mk(B, {})

print(f'{"路线":<16}{"v27 EP":>8}{"v28 EP":>8}{"v27 K-Pg":>10}{"v28 K-Pg":>10}  变化')
print('-' * 74)
bad = 0
for nm, goals in ROUTES.items():
    ia, ib = clA(goals), clB([RENAMED.get(g, g) for g in goals])
    ia_r = {RENAMED.get(i, i) for i in ia}
    ea, eb = sum(A[i]['cost'] for i in ia), sum(B[i]['cost'] for i in ib)
    sa, ma, wa = kpgA(ia)
    sb, mb, wb = kpgB(ib)
    d = []
    if ia_r != ib: d.append('节点集不同')
    if ea != eb: d.append(f'EP {ea}→{eb}')
    if sa != sb: d.append(f'K-Pg {sa:+d}→{sb:+d}')
    if abs(ma - mb) > 1e-9: d.append(f'体重 {ma}→{mb}')
    if wa != wb: d.append(f'wing {wa}→{wb}')
    if d:
        bad += 1
    print(f'{nm:<16}{ea:>8}{eb:>8}{sa:>+10d}{sb:>+10d}  {" · ".join(d) if d else "—"}')

print()
print('节点数：%d → %d   总 EP：%d → %d' % (
    len(A), len(B), sum(n['cost'] for n in A.values()), sum(n['cost'] for n in B.values())))
print('改名：', RENAMED, ' 新增：', [i for i in B if i not in A], ' 删除：', [i for i in A if i not in B])
print()
print('背脊：')
for k in ('prev', 'cost', 'tier', 'eff'):
    print(f'  {k:<6} {A["背帆"].get(k)}  →  {B["背脊"].get(k)}')
print('  effByNode（v28）:', [(r['need'], r['eff']) for r in B['背脊']['effByNode']])
print('  variants：', [v['name'] + '/' + v['rep'] for v in B['背脊']['variants']])
print('  showBone/showFeather：', B['背脊']['eff'], '（不含 show）')
print()
print('结果：', '全部一致（只改名，数值未动）' if bad == 0 else f'{bad} 条有变化')
