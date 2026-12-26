# -*- coding: utf-8 -*-
"""v1.9：把「其它」列拆成 生理 / 生态位 / 行为 三条子轴。
只改第 4 列及其相关归属，前三列数据保持不变。
"""
import csv, os, re

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(D, 'data', 'theropod_4col.csv')
rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
FIELDS = ['列', '子类', '层', '名称', '成本', '前置', '效果', '得到', '代价', '代表', '主导通道']

# ---------- 1. 修正三处错位 ----------
MOVE = {
    '小型化 I': ('躯干', '', 'size'),   # 体型节点回到体型列
    '叉骨':     ('四肢', '', 'resist'), # 飞行结构准备回到四肢
    '内温':     ('生存', '生理', 'temp'),  # 生理调节回到生存-生理
}
for r in rows:
    if r['名称'] in MOVE:
        col, sub, ch = MOVE[r['名称']]
        r['列'], r['子类'], r['主导通道'] = col, sub, ch

# ---------- 2. 其它列改名生存，并标子类 ----------
SUB = {
    '皮肤色素': ('生态位', 'show'),
    '昼夜活动': ('生态位', 'sense'),
    '绒羽':     ('生理', 'temp'),
    '掘穴':     ('行为', 'risk'),
    '孵卵行为': ('行为', 'r'),
    '群居':     ('行为', 'risk'),
}
for r in rows:
    if r['名称'] in SUB:
        r['列'] = '生存'
        r['子类'], r['主导通道'] = SUB[r['名称']]

# ---------- 3. 新增 7 个节点（生存列补薄） ----------
# (层, 名称, 成本, 前置, 效果, 得到, 代价, 代表, 子类, 主导通道)
NEW = [
    (5, '散热调节', 10, '绒羽', 'temp+2;o2+0.05',
     '气囊加喘气，把绒羽在热带的负担卸掉',
     '持续失水，离不开水源',
     '鸟类（无汗腺，靠气囊散热）', '生理', 'temp'),
    (4, '树栖', 9, '小型化 I', 'sense+0.10;risk-0.10',
     '把生活搬到树上，垂直方向多出一整个生态位',
     '地面取食效率下降',
     '近鸟类祖先', '生态位', 'risk'),
    (5, '食性拓宽', 10, '颌力强化', 'width+0.18;r-0.02',
     '腐肉、骨髓、昆虫都能吃，饿不死',
     '专精效率下降',
     '暴龙类（有骨食痕迹）', '生态位', 'width'),
    (5, '免疫强化', 10, '群居', 'resist+0.12;risk-0.05',
     '群体里的疾病不再是致命项',
     '—',
     '群居恐龙（推断）', '生理', 'resist'),
    (5, '储水组织', 9, '气囊扩张', 'temp+2;risk-0.05',
     '把水存在体内，能离开河岸',
     '体重略增',
     '—', '生理', 'temp'),
    (5, '巢域守卫', 10, '大脑化', 'r+0.05;risk-0.05',
     '守着巢，蛋和幼体少被吃',
     '活动范围被拴住',
     '窃蛋龙、伤齿龙', '行为', 'r'),
    (6, '迁徙', 11, '绒羽', 'risk-0.15;r-0.03',
     '跟着降雨带和温度带走',
     '路上损耗，繁殖次数减少',
     '—', '行为', 'risk'),
]
for tier, name, cost, prev, eff, gain, price, rep, sub, ch in NEW:
    rows.append({'列': '生存', '子类': sub, '层': str(tier), '名称': name,
                 '成本': str(cost), '前置': prev, '效果': eff,
                 '得到': gain, '代价': price, '代表': rep, '主导通道': ch})

for r in rows:
    r.setdefault('子类', '')
    r.setdefault('主导通道', '')

# ---------- 3b. 前置名称规范化：v1.8 里「大型化I」与「大型化 I」混用 ----------
_norm = {re.sub(r'\s+', '', r['名称']): r['名称'] for r in rows}
for r in rows:
    parts = []
    for pv in re.split(r'[;；,，]', r['前置']):
        pv = pv.strip()
        if not pv or pv == '-':
            continue
        key = re.sub(r'\s+', '', pv)
        parts.append(_norm.get(key, pv))
    r['前置'] = ';'.join(parts) if parts else '-'

_bad = [(r['名称'], pv) for r in rows for pv in re.split(r'[;；,，]', r['前置'])
        if pv.strip() and pv.strip() != '-' and pv.strip() not in _norm.values()]
if _bad:
    print('！！前置仍失效：', _bad)
else:
    print('前置引用全部有效')

ORDER = {'头部': 0, '躯干': 1, '四肢': 2, '生存': 3}
SUBORDER = {'': 0, '生理': 1, '生态位': 2, '行为': 3}
rows.sort(key=lambda r: (ORDER[r['列']], SUBORDER[r['子类']], int(r['层']), int(r['成本'])))

out = os.path.join(D, 'data', 'theropod_4col_v2.csv')
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    w.writerows([{k: r.get(k, '') for k in FIELDS} for r in rows])

# ---------- 4. 统计 ----------
print('总节点', len(rows), ' 总 EP', sum(int(r['成本']) for r in rows))
print()
for col in ('头部', '躯干', '四肢'):
    sub = [r for r in rows if r['列'] == col]
    print(f'{col}: {len(sub)} 个 / {sum(int(r["成本"]) for r in sub)} EP')
print()
print('生存列细分：')
for name in ('生理', '生态位', '行为'):
    sub = [r for r in rows if r['列'] == '生存' and r['子类'] == name]
    print(f'  {name}: {len(sub)} 个 / {sum(int(r["成本"]) for r in sub)} EP   '
          f'通道 {sorted(set(r["主导通道"] for r in sub))}')
    for r in sub:
        print(f'     T{r["层"]} {r["名称"]:<8} {r["成本"]:>3}EP  前置={r["前置"]:<10} {r["效果"]}')
print()

# ---------- 5. 关键路线重算 ----------
byid = {r['名称']: r for r in rows}

def expand(names):
    s = set()
    def walk(n):
        if n in s or n not in byid:
            return
        s.add(n)
        for pv in re.split(r'[;；,，]', byid[n]['前置']):
            pv = pv.strip()
            if pv and pv != '-':
                walk(pv)
    for n in names:
        walk(n)
    return s

def mass(names):
    m = 8.0
    for n in expand(names):
        for mm in re.finditer(r'size([+-][\d.]+)', byid[n]['效果']):
            m *= 10 ** float(mm.group(1))
    return m

def fmt(kg):
    if kg >= 1000: return f'{kg/1000:.1f} t'
    if kg >= 1: return f'{kg:.0f} kg'
    return f'{kg*1000:.0f} g'

ROUTES = [
    ('异特龙', ['深颌短脸', '大型化 II', '前肢强化']),
    ('棘龙', ['长吻锥齿', '背帆', '巨型化']),
    ('暴龙', ['深颌短脸', '大型化 III', '巨型头骨', '碎骨齿']),
    ('似鸟龙', ['无齿喙', '长腿', '植食倾向']),
    ('镰刀龙', ['无齿喙', '巨型前爪', '巨体化', '植食倾向']),
    ('鸟', ['飞羽', '动力飞行', '绒羽', '内温']),
]
print('=== 六条路线（生存列细分为三条子轴后的投资）===')
print(f"{'路线':<8}{'EP':>5}   头 躯 肢 | 生理 生态 行为")
for name, tg in ROUTES:
    ids = expand(tg)
    if not ids:
        print(f'{name}: 目标节点缺失')
        continue
    ep = sum(int(byid[i]['成本']) for i in ids)
    cnt = {c: 0 for c in ('头部', '躯干', '四肢')}
    sc = {'生理': 0, '生态位': 0, '行为': 0}
    sep = {'生理': 0, '生态位': 0, '行为': 0}
    for i in ids:
        r = byid[i]
        if r['列'] in cnt: cnt[r['列']] += 1
        elif r['列'] == '生存' and r['子类']:
            sc[r['子类']] += 1
            sep[r['子类']] += int(r['成本'])
    print(f'{name:<8}{ep:>5}   {cnt["头部"]}  {cnt["躯干"]}  {cnt["四肢"]} | '
          f'{sc["生理"]}    {sc["生态位"]}    {sc["行为"]}')

print()
print('=== 生存列三条子轴的通道配额 ===')
for name, chans in [('生理', 'temp / o2 / resist'), ('生态位', 'width / sense / show / risk'),
                    ('行为', 'risk / r')]:
    sub = [r for r in rows if r['列'] == '生存' and r['子类'] == name]
    print(f'  {name}: {chans}  →  实占 {sorted(set(r["主导通道"] for r in sub))}')

# ---------- 6. markdown ----------
md = []
for col in ('头部', '躯干', '四肢'):
    sub = [r for r in rows if r['列'] == col]
    md.append(f'### {col}（{len(sub)} 个 / {sum(int(r["成本"]) for r in sub)} EP）\n')
    md.append('| 名称 | 层 | 成本 | 前置 | 效果 | 得到 | 代价 |')
    md.append('|---|---:|---:|---|---|---|---|')
    for r in sub:
        md.append(f'| **{r["名称"]}** | T{r["层"]} | {r["成本"]} | {r["前置"]} | {r["效果"]} | {r["得到"]} | {r["代价"]} |')
    md.append('')

for name in ('生理', '生态位', '行为'):
    sub = [r for r in rows if r['列'] == '生存' and r['子类'] == name]
    ep = sum(int(r['成本']) for r in sub)
    md.append(f'### 生存 · {name}（{len(sub)} 个 / {ep} EP）\n')
    md.append('| 名称 | 层 | 成本 | 前置 | 效果 | 得到 | 代价 |')
    md.append('|---|---:|---:|---|---|---|---|')
    for r in sub:
        md.append(f'| **{r["名称"]}** | T{r["层"]} | {r["成本"]} | {r["前置"]} | {r["效果"]} | {r["得到"]} | {r["代价"]} |')
    md.append('')

open(os.path.join(D, 'data', 'theropod_4col_v2.md'), 'w', encoding='utf-8').write('\n'.join(md))
print('\nmarkdown 已写入 data/theropod_4col_v2.md')

# ---------- 7. 存活配置：形态终点 + 补足生存节点 ----------
print()
print('=== 存活配置（形态终点 + 生存补足）===')
SURV = {
    '鸟 · 纯形态': ['飞羽', '动力飞行', '绒羽', '内温'],
    '鸟 · 可存活': ['飞羽', '动力飞行', '绒羽', '内温', '食性拓宽', '巢域守卫', '群居'],
    '鸟 · 完整避险': ['飞羽', '动力飞行', '绒羽', '内温', '食性拓宽', '巢域守卫', '群居', '掘穴', '树栖'],
}
for label, tg in SURV.items():
    ids = expand(tg)
    ep = sum(int(byid[i]['成本']) for i in ids)
    sc = {'生理': 0, '生态位': 0, '行为': 0}
    for i in ids:
        r = byid[i]
        if r['列'] == '生存' and r['子类']:
            sc[r['子类']] += 1
    share = ''
    if '鸟' in label:
        share = f'  (占 172 预算 {ep/172*100:.0f}%)'
    print(f'  {label:<14} {len(ids):>2} 节点 / {ep:>3} EP   生存投资 生理{sc["生理"]} 生态{sc["生态位"]} 行为{sc["行为"]}{share}')
