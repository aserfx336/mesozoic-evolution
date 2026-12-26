# 按 docs/均衡-头部节点表.xlsx 更新 data/nodes_v103.json 的头部节点。
# 用法：python tools/apply_head_table.py            # 只看差异（dry-run）
#       python tools/apply_head_table.py --apply    # 写回 JSON + 同步改名 + 重算 tier
# 只在表里出现的节点会被改；表里没有的字段（effByMass/effByNode/gain/note…）保留。
import json, re, os, sys, shutil
from openpyxl import load_workbook

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(ROOT, 'docs', '均衡-头部节点表.xlsx')
NODES = os.path.join(ROOT, 'data', 'nodes_v103.json')
ROUTES = os.path.join(ROOT, 'data', 'theropod_routes_v103.json')
GAME = os.path.join(ROOT, 'game', 'game.js')
APPLY = '--apply' in sys.argv

OLD, NEW = '长吻多齿', '多齿长吻'
DIET_AX = ('meat', 'plant', 'fish', 'insect')
AX = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*([+-])\s*([\d.]+)')


def split_eff(s):
    """把「基础数值」拆成 (eff 串, diet 串)。meat/plant/fish/insect 进 diet。"""
    eff, diet = [], []
    for m in AX.finditer(s or ''):
        ax, sign, val = m.group(1), m.group(2), m.group(3)
        if ax in DIET_AX:
            diet.append('%s%s%s' % (ax, sign, val))
        else:
            eff.append('%s%s%s' % (ax, sign, val))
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
    v = 1 if (a < 0 and b < 0) else 1 + max(a, b)   # 无前置＝T1；T0 只有 T0 集合
    memo[nid] = v
    return v


def main():
    wb = load_workbook(XLSX)
    ws = wb['头部节点']
    rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]

    d = json.load(open(NODES, encoding='utf-8'))
    nodes = d['nodes']
    ND = {n['id']: n for n in nodes}

    # ① 先把旧名换成新名（表里已经是新名）
    def ren(x):
        if isinstance(x, str):
            return x.replace(OLD, NEW)
        if isinstance(x, list):
            return [ren(v) for v in x]
        if isinstance(x, dict):
            return {ren(k): ren(v) for k, v in x.items()}
        return x
    d = ren(d)
    nodes = d['nodes']
    ND = {n['id']: n for n in nodes}

    # ② 解析表
    table = {}
    for r in rows:
        nid = r[0].strip()
        if nid not in ND:
            print('!! 表里的节点不在 JSON：' + nid)
            continue
        eff, diet = split_eff(r[6] or '')
        mn, mx = parse_range(r[8] or '')
        table[nid] = {
            'cost': int(r[1]) if r[1] is not None else None,
            'tier': int(r[2]) if r[2] is not None else None,
            'prev': [x.replace(OLD, NEW) for x in parse_list(r[4] or '', ['＋', '+'])],
            'prevOne': [x.replace(OLD, NEW) for x in parse_list(r[5] or '', ['／', '/'])],
            'eff': eff,
            'diet': diet,
            'minMass': mn,
            'maxMass': mx,
            'excl': [x.replace(OLD, NEW) for x in parse_list(r[9] or '', ['、', ',', '，'])],
        }

    # ③ 差异
    diffs = []
    for nid, t in table.items():
        n = ND[nid]
        cur = {
            'cost': n.get('cost'),
            'tier': n.get('tier'),
            'prev': n.get('prev') or [],
            'prevOne': n.get('prevOne') or [],
            'eff': n.get('eff') or '',
            'diet': n.get('diet') or '',
            'minMass': n.get('minMass'),
            'maxMass': n.get('maxMass'),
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

    print('表内节点 %d 个，字段有变化的 %d 个：' % (len(table), len(diffs)))
    for nid, ch in diffs:
        print('  %-8s %s' % (nid, ' | '.join(ch)))

    # ④ excl 双向（以表为准）
    ids = {n['id'] for n in nodes}
    for nid in table:
        for b in ND[nid].get('excl') or []:
            if b not in ids:
                print('!! 互斥指向不存在的节点：%s → %s' % (nid, b))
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

    # ⑤ 重算 tier（全树）
    T0 = {'上颌窗', '僵直尾', '三趾承重'}
    memo = {}
    tier_ch = []
    for n in nodes:
        want = depth_of(n['id'], ND, memo, T0)
        if n.get('tier') != want:
            tier_ch.append((n['id'], n.get('tier'), want))
            n['tier'] = want
    print('\ntier 因子树变化而重算的 %d 个：' % len(tier_ch))
    for nid, a, b in tier_ch:
        print('  %-8s %s → %s' % (nid, a, b))

    # ⑥ 校验
    bad = []
    for n in nodes:
        for k in ('prev', 'prevOne', 'excl'):
            for x in n.get(k) or []:
                if x not in ids:
                    bad.append('%s.%s → %s（不存在）' % (n['id'], k, x))
        for x in n.get('excl') or []:
            if n['id'] not in (ND[x].get('excl') or []):
                bad.append('互斥不对称：%s ⟂ %s（对方没列）' % (n['id'], x))
    print('\n校验问题 %d 条' % len(bad))
    for b in bad[:20]:
        print('  ' + b)

    if not APPLY:
        print('\n（dry-run，未写文件。加 --apply 落地。）')
        return

    # ⑦ 写回
    bak = NODES.replace('.json', '.bak.xlsx.json')
    if not os.path.exists(bak):
        shutil.copy2(NODES, bak)
        print('备份 → ' + os.path.basename(bak))
    json.dump(d, open(NODES, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for p in (ROUTES, GAME):
        if not os.path.exists(p):
            continue
        s = open(p, encoding='utf-8').read()
        if OLD in s:
            open(p, 'w', encoding='utf-8', newline='').write(s.replace(OLD, NEW))
            print('改名 → ' + os.path.relpath(p, ROOT))
    print('已写回 ' + os.path.relpath(NODES, ROOT))


if __name__ == '__main__':
    main()
