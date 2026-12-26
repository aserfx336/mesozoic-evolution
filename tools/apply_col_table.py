# 按任意一列的 Excel（10 列结构，与头部/躯干表一致）更新 data/nodes_v103.json。
# 用法：python tools/apply_col_table.py 躯干            # dry-run
#       python tools/apply_col_table.py 躯干 --apply    # 落盘
# 与 apply_head_table.py 的区别：解析器支持三种 token ——
#   ① `jaw+0.3`（普通轴）        ② `肉食 +40%` / `植食 +40%`（中文食性，写进 diet）
#   ③ `mass=300` / `wing=glide`（非数值项，原样保留在 eff 里，不能丢）
import json, re, os, sys, shutil
from openpyxl import load_workbook

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODES = os.path.join(ROOT, 'data', 'nodes_v103.json')
APPLY = '--apply' in sys.argv
COL = next((a for a in sys.argv[1:] if not a.startswith('--')), '躯干')
XLSX = os.path.join(ROOT, 'docs', '均衡-%s节点表.xlsx' % COL)

CN_DIET = {'肉食': 'meat', '植食': 'plant', '鱼食': 'fish', '虫食': 'insect'}
DIET_AX = ('meat', 'plant', 'fish', 'insect')
# 一次扫描：中文食性 / 英文轴+数 / `xxx=yyy` 非数值项
TOK = re.compile(
    r'(肉食|植食|鱼食|虫食|[A-Za-z_][A-Za-z0-9_]*)\s*([+-])\s*([\d.]+)\s*(%?)'
    r'|([A-Za-z_][A-Za-z0-9_]*=[A-Za-z0-9_.]+)'
)


def parse_num(s):
    """「基础数值」+「食性」两列 -> (eff 串, diet 串)。
    中文食性（`植食 +40%`）按百分比折成 0.4；英文食性（`fish+0.3`）直接取值。"""
    eff, diet = [], []
    for m in TOK.finditer(s or ''):
        if m.group(5):
            eff.append(m.group(5))
            continue
        name, sign, val, pct = m.group(1), m.group(2), m.group(3), m.group(4)
        v = (1 if sign == '+' else -1) * float(val)
        if name in CN_DIET:
            if pct:
                v = v / 100.0
            diet.append('%s%s%g' % (CN_DIET[name], '+' if v > 0 else '-', abs(v)))
        elif name in DIET_AX:
            diet.append('%s%s%g' % (name, '+' if v > 0 else '-', abs(v)))
        else:
            eff.append('%s%s%s' % (name, sign, val))
    return ';'.join(eff), ';'.join(diet)


def parse_range(s):
    mn = mx = None
    for m in re.finditer(r'([≥≤])\s*([\d.]+)\s*kg', s or ''):
        if m.group(1) == '≥':
            mn = float(m.group(2))
        else:
            mx = float(m.group(2))
    return mn, mx


def parse_list(s, seps):
    if not s:
        return []
    for sep in seps:
        s = s.replace(sep, '|')
    return [x.strip() for x in s.split('|') if x.strip()]


def depth_of(nid, ND, memo, T0):
    if nid in memo:
        return memo[nid]
    if nid in T0:
        memo[nid] = 0
        return 0
    n = ND[nid]
    ds = [depth_of(p, ND, memo, T0) for p in (n.get('prev') or [])]
    dos = [depth_of(p, ND, memo, T0) for p in (n.get('prevOne') or [])]
    a = max(ds) if ds else -1
    b = min(dos) if dos else -1
    v = 1 if (a < 0 and b < 0) else 1 + max(a, b)
    memo[nid] = v
    return v


def main():
    if not os.path.exists(XLSX):
        print('找不到 ' + XLSX)
        return
    wb = load_workbook(XLSX)
    ws = wb[COL] if COL in wb.sheetnames else wb.active
    rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]

    d = json.load(open(NODES, encoding='utf-8'))
    nodes = d['nodes']
    ND = {n['id']: n for n in nodes}

    table = {}
    for r in rows:
        nid = str(r[0]).strip()
        if nid not in ND:
            print('!! 表里的节点不在 JSON：' + nid)
            continue
        eff, diet = parse_num((r[6] or '') + '；' + (r[7] or ''))
        mn, mx = parse_range(r[8] or '')
        table[nid] = {
            'cost': int(r[1]) if r[1] is not None else None,
            'tier': int(r[2]) if r[2] is not None else None,
            'prev': parse_list(r[4] or '', ['＋', '+']),
            'prevOne': parse_list(r[5] or '', ['／', '/']),
            'eff': eff,
            'diet': diet,
            'minMass': mn,
            'maxMass': mx,
            'excl': parse_list(r[9] or '', ['、', ',', '，', ';', '；']),
        }

    diffs = []
    for nid, t in table.items():
        n = ND[nid]
        cur = {
            'cost': n.get('cost'), 'tier': n.get('tier'),
            'prev': n.get('prev') or [], 'prevOne': n.get('prevOne') or [],
            'eff': n.get('eff') or '', 'diet': n.get('diet') or '',
            'minMass': n.get('minMass'), 'maxMass': n.get('maxMass'),
            'excl': n.get('excl') or [],
        }
        ch = []
        for k in ('cost', 'tier', 'eff', 'diet', 'minMass', 'maxMass'):
            if cur[k] != t[k]:
                ch.append('%s: %r → %r' % (k, cur[k], t[k]))
        for k in ('prev', 'prevOne', 'excl'):
            if list(cur[k]) != list(t[k]):
                ch.append('%s: %s → %s' % (k, '、'.join(cur[k]) or '—', '、'.join(t[k]) or '—'))
        if ch:
            diffs.append((nid, ch))
        for k in ('cost', 'tier', 'prev', 'prevOne', 'eff', 'excl'):
            n[k] = t[k]
        if t['diet']:
            n['diet'] = t['diet']
        else:
            n.pop('diet', None)
        for k in ('minMass', 'maxMass'):
            if t[k] is None:
                n.pop(k, None)
            else:
                n[k] = t[k]

    print('表内节点 %d，字段有变化 %d：' % (len(table), len(diffs)))
    for nid, ch in diffs:
        print('  %-9s %s' % (nid, ' | '.join(ch)))

    ids = {n['id'] for n in nodes}
    for nid in table:
        for b in ND[nid].get('excl') or []:
            if b not in ids:
                print('!! 互斥指向不存在：%s → %s' % (nid, b))
                continue
            be = ND[b].setdefault('excl', [])
            if nid not in be:
                be.append(nid)
    for n in nodes:
        if n['id'] in table:
            continue
        ex = n.get('excl') or []
        n['excl'] = [b for b in ex if not (b in table and n['id'] not in (ND[b].get('excl') or []))]
        if not n['excl']:
            n.pop('excl', None)

    T0 = {'上颌窗', '僵直尾', '三趾承重'}
    memo, tier_ch = {}, []
    # 只对**表里出现过的节点**重算 tier：表外节点（文明链等）的 tier 是历史值，
    # 顺手改一遍会把它们的定价和排序一起动掉，那不是本次改动想要的。
    for n in nodes:
        if n['id'] not in table:
            continue
        want = depth_of(n['id'], ND, memo, T0)
        if n.get('tier') != want:
            tier_ch.append((n['id'], n.get('tier'), want))
            n['tier'] = want
    print('\ntier 重算 %d 个：' % len(tier_ch))
    for nid, a, b in tier_ch:
        print('  %-9s %s → %s' % (nid, a, b))

    bad = []
    for n in nodes:
        for k in ('prev', 'prevOne', 'excl'):
            for x in n.get(k) or []:
                if x not in ids:
                    bad.append('%s.%s → %s（不存在）' % (n['id'], k, x))
        for x in n.get('excl') or []:
            if n['id'] not in (ND[x].get('excl') or []):
                bad.append('互斥不对称：%s ⟂ %s' % (n['id'], x))
    print('\n校验问题 %d 条' % len(bad))
    for b in bad[:20]:
        print('  ' + b)

    if not APPLY:
        print('\n（dry-run，加 --apply 落地）')
        return

    bak = NODES.replace('.json', '.bak.%s.json' % COL)
    if not os.path.exists(bak):
        shutil.copy2(NODES, bak)
        print('备份 → ' + os.path.basename(bak))
    json.dump(d, open(NODES, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('已写回 data/nodes_v103.json')


if __name__ == '__main__':
    main()
