# 导出「头部」这一列的全部节点：定价 / 数值 / 前置 + 轴明细。
# 用法：python tools/export_head_nodes.py [输出路径]
# 数据源 data/nodes_v103.json（手维护活数据）。
import json, re, sys, os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'nodes_v103.json')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs', '均衡-头部节点表.xlsx')
COL = '头部'

AX = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)\s*([+-])\s*([\d.]+)$')
# 轴明细的列顺序：攻击 → 防御 → 感知 → 取食 → 运动 → 展示 → 风险 → 生境 → 夜行 → 繁殖 → 温度 → 代谢
ORDER = ['jaw', 'weapon', 'resist', 'sense', 'forage', 'width', 'reach',
         'loco', 'glide', 'o2', 'showBone', 'showFeather', 'risk',
         'aqua', 'arbor', 'fossor', 'noct', 'r', 's', 'tempC', 'tempH', 'metab']


def parse_eff(txt):
    d = {}
    for part in (txt or '').split(';'):
        p = part.strip()
        if not p:
            continue
        m = AX.match(p)
        if m:
            d[m.group(1)] = (1 if m.group(2) == '+' else -1) * float(m.group(3))
        else:
            d[p] = p
    return d


def need_ids(nid, ALL, _memo=None):
    """买到 nid 需要买齐的节点集合（含自身）。prev 是全要；prevOne 选「新增成本最低」的一支。"""
    if _memo is None:
        _memo = {}
    if nid in _memo:
        return _memo[nid]
    n = ALL[nid]
    s = {nid}
    for p in (n.get('prev') or []):
        s |= need_ids(p, ALL, _memo)
    if n.get('prevOne'):
        def extra(p):
            return sum(ALL[x].get('cost', 0) for x in (need_ids(p, ALL, _memo) - s))
        best = min(n['prevOne'], key=extra)
        s |= need_ids(best, ALL, _memo)
    _memo[nid] = s
    return s


def cum_cost(nid, ALL):
    return sum(ALL[x].get('cost', 0) for x in need_ids(nid, ALL))


def plain_eff(txt):
    """把 eff 串排成「轴 值」的空格分隔形式，便于阅读。"""
    d = parse_eff(txt)
    out = []
    for k, v in d.items():
        if isinstance(v, str):
            out.append(v)
        else:
            out.append('%s %s%g' % (k, '+' if v > 0 else '', v))
    return '　'.join(out)


def seg_mass(n):
    rows = []
    for s in (n.get('effByMass') or []):
        mx = s.get('max')
        tag = '≤∞' if (mx or 0) >= 1e8 else ('≤%gkg' % mx)
        rows.append(tag + '：' + plain_eff(s.get('eff', '')))
    return '\n'.join(rows)


def seg_node(n):
    rows = []
    for s in (n.get('effByNode') or []):
        need = s.get('need') or []
        cond = ('＋'.join(need)) if need else '兜底（无条件）'
        rows.append(cond + '：' + plain_eff(s.get('eff', '')))
    return '\n'.join(rows)


HEAD_FILL = PatternFill('solid', fgColor='1F4E4A')
HEAD_FONT = Font(bold=True, color='FFFFFF', size=10)
THIN = Border(*[Side(style='thin', color='BFBFBF')] * 4)


def style(ws, widths, wrap_cols=(), head_h=30):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.fill = HEAD_FILL; c.font = HEAD_FONT
        c.alignment = Alignment(vertical='center', horizontal='center', wrap_text=True)
    ws.freeze_panes = 'B2'
    ws.row_dimensions[1].height = head_h
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.border = THIN
            c.font = Font(size=10)
            c.alignment = Alignment(vertical='top', wrap_text=(c.column in wrap_cols))


def main():
    d = json.load(open(SRC, encoding='utf-8'))
    gj = open(os.path.join(ROOT, 'game', 'game.js'), encoding='utf-8').read()
    m = re.search(r"SEED_NODES\s*=\s*\[([^\]]*)\]", gj)
    SEED = set(re.findall(r"'([^']+)'", m.group(1))) if m else set()
    ALL = {n['id']: n for n in d['nodes']}
    ns = [n for n in d['nodes'] if n.get('col') == COL]
    ns.sort(key=lambda n: (n.get('tier', 0), -float(n.get('cost') or 0), n['id']))

    wb = Workbook()
    ws = wb.active
    ws.title = '头部节点'
    ws.append(['节点', '定价 EP', '累计 EP（含前置）', '档位', '开局自带', '前置（全部）', '前置（任一）',
               '基础数值', '体重档（已停用）', '协同档（已停用）',
               '食性', '体重范围', '互斥', '不可逆', '代价', '增益'])
    for n in ns:
        mn, mx = n.get('minMass'), n.get('maxMass')
        rng = ''
        if mn is not None and mx is not None:
            rng = '≥%g / ≤%g kg' % (mn, mx)
        elif mn is not None:
            rng = '≥%g kg' % mn
        elif mx is not None:
            rng = '≤%g kg' % mx
        irrev = ''
        if n.get('irreversible'):
            irrev = n.get('irrevWhy') or '是'
        ws.append([
            n['id'], n.get('cost', ''), cum_cost(n['id'], ALL), n.get('tier', ''),
            '是（赠送，不可退化）' if n['id'] in SEED else '',
            '＋'.join(n.get('prev') or []),
            '／'.join(n.get('prevOne') or []),
            plain_eff(n.get('eff', '')),
            seg_mass(n), seg_node(n),
            n.get('diet') or '',
            rng,
            '、'.join(n.get('excl') or []),
            irrev,
            n.get('price') or '',
            n.get('gain') or '',
        ])
    style(ws, [12, 8, 13, 6, 16, 22, 18, 46, 40, 44, 16, 14, 34, 26, 20, 40],
          wrap_cols=(5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16))

    # ── 轴明细：一行一节点，一列一轴
    ws2 = wb.create_sheet('轴明细')
    present = set()
    for n in ns:
        present |= set(k for k, v in parse_eff(n.get('eff', '')).items() if not isinstance(v, str))
        for s in (n.get('effByMass') or []):
            present |= set(k for k, v in parse_eff(s.get('eff', '')).items() if not isinstance(v, str))
        for s in (n.get('effByNode') or []):
            present |= set(k for k, v in parse_eff(s.get('eff', '')).items() if not isinstance(v, str))
    cols = [a for a in ORDER if a in present] + sorted(present - set(ORDER))
    ws2.append(['节点', '定价 EP', '档位'] + cols + ['净和(粗算)'])
    for n in ns:
        eff = parse_eff(n.get('eff', ''))
        vals = []
        tot = 0.0
        for a in cols:
            v = eff.get(a, 0)
            if isinstance(v, str):
                vals.append(v); continue
            vals.append(round(v, 4) if abs(v) > 1e-9 else None)
            tot += v
        ws2.append([n['id'], n.get('cost', ''), n.get('tier', '')] + vals + [round(tot, 4)])
    style(ws2, [12, 8, 6] + [9] * len(cols) + [11])

    # ── 说明
    ws3 = wb.create_sheet('说明')
    lines = [
        ['这份表是什么', ''],
        ['', '「头部」这一列的 %d 个节点：定价、前置、基础数值、分档数值、限制与代价。' % len(ns)],
        ['', '按档位（tier）升序，同档按价格降序。'],
        ['', ''],
        ['列怎么读', ''],
        ['', '定价 EP：这一颗自己的价格（= 游戏里 priceOf 在非危机、无文明折扣时的值）。'],
        ['', '累计 EP（含前置）：从零买到它**总共**要花的 EP = 前置链上所有节点的价格之和；'],
        ['', '　prev 全部计入，prevOne 取「新增成本最低」的一支。开局自带的节点其 priceOf 仍计入这条链，'],
        ['', '　因为游戏里它们本来就已经送你了——看累计列时请把上颌窗(8)/锯齿齿(6)当成已付。'],
        ['', '开局自带：`SEED_NODES` 里的四颗（僵直尾/三趾承重/锯齿齿/上颌窗），定价存在但开局赠送、不可退化。'],
        ['', '基础数值：节点自己的 eff 串，`jaw +0.36　weapon +0.13` 这样排开。'],
        ['', '体重档 / 协同档：**引擎已停用**（v2026.117 把分档求值删除了），数值仅作重做平衡时的参考。'],
        ['', '体重范围：节点的 minMass / maxMass 购买限制；空白＝不限。'],
        ['', '代价：节点卡上「代价」那一行（如「转向半径变大」），不是数值。'],
        ['', '增益：节点卡上「得到什么」那一行。'],
        ['', ''],
        ['轴明细', ''],
        ['', '只解析**基础数值**（不含分档），一行一节点、一列一轴，空格子＝该轴为 0。'],
        ['', '「净和(粗算)」把所有轴直接相加——量纲不同（jaw 与 metab 不可比），只用来快速找异常，'],
        ['', '不要拿它当强度排序。'],
        ['', ''],
        ['注意', ''],
        ['', '分档删掉后，游戏里实际生效的只有「基础数值」这一列。'],
        ['', '基础值通常等于原来的兜底档，所以组合加成（如眶上脊＋眶上角）现在不生效。'],
    ]
    for r in lines:
        ws3.append(r)
    ws3.column_dimensions['A'].width = 24
    ws3.column_dimensions['B'].width = 96
    for row in ws3.iter_rows(min_row=1):
        for c in row:
            c.alignment = Alignment(vertical='top', wrap_text=True)
    for i in (1, 5, 12, 17):
        ws3.cell(row=i, column=1).font = Font(bold=True, size=11)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print('saved', OUT)
    print('头部节点 %d 个；轴 %d 个（%s）' % (len(ns), len(cols), ', '.join(cols)))


if __name__ == '__main__':
    main()
