# 把「分档节点」导出成 Excel：effByNode（组合协同）+ effByMass（体重分段）。
# 用法：python tools/export_tier_nodes.py [输出路径]
# 读的是活数据 data/nodes_v103.json（手维护，别重跑 build_v103）。
import json, re, sys, os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'nodes_v103.json')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs', '均衡-分档节点表.xlsx')

AX = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)\s*([+-])\s*([\d.]+)$')


def parse_eff(txt):
    """'loco+0.12;arbor+0.04' -> {'loco':0.12,'arbor':0.04}；非数值项（wing=glide）原样保留。"""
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


def diff_eff(base, seg):
    """该档相对基础 eff 的差量。非数值项只在变化时写「旧→新」。"""
    b, s = parse_eff(base), parse_eff(seg)
    out = []
    for k in sorted(set(b) | set(s)):
        bv, sv = b.get(k, 0), s.get(k, 0)
        if isinstance(bv, str) or isinstance(sv, str):
            if bv != sv:
                out.append('%s:%s→%s' % (k, bv or '—', sv or '—'))
            continue
        dv = sv - bv
        if abs(dv) > 1e-9:
            out.append('%s%s%g' % (k, '+' if dv > 0 else '', round(dv, 4)))
    return ';'.join(out)


def need_text(need):
    if not need:
        return '（兜底 · 无条件）'
    return ' ＋ '.join(need)


def fmt_cost(n):
    return n.get('cost', '')


HEAD_FILL = PatternFill('solid', fgColor='1F4E4A')
HEAD_FONT = Font(bold=True, color='FFFFFF', size=10)
THIN = Border(*[Side(style='thin', color='BFBFBF')] * 4)


def style_sheet(ws, widths, wrap_cols=()):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.fill = HEAD_FILL
        c.font = HEAD_FONT
        c.alignment = Alignment(vertical='center', horizontal='center', wrap_text=True)
    ws.freeze_panes = 'A2'
    ws.row_dimensions[1].height = 28
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.border = THIN
            c.alignment = Alignment(vertical='top', wrap_text=(c.column in wrap_cols))
            c.font = Font(size=10)


def main():
    d = json.load(open(SRC, encoding='utf-8'))
    nodes = d['nodes']
    ebn = [n for n in nodes if n.get('effByNode')]
    ebm = [n for n in nodes if n.get('effByMass')]

    wb = Workbook()

    # ── Sheet 1：组合协同（effByNode）
    ws = wb.active
    ws.title = '协同档 effByNode'
    ws.append(['节点', '列', '价格 EP', '前置', '基础 eff',
               '档序', '条件（need，全部满足）', '该档 eff', '与基础的差量', 'label', 'note'])
    for n in ebn:
        for i, seg in enumerate(n['effByNode']):
            ws.append([
                n['id'], n.get('col', ''), fmt_cost(n),
                '、'.join((n.get('prev') or []) + (n.get('prevOne') or [])),
                n.get('eff', ''),
                i + 1,
                need_text(seg.get('need')),
                seg.get('eff', ''),
                diff_eff(n.get('eff', ''), seg.get('eff', '')),
                seg.get('label', ''),
                seg.get('note', ''),
            ])
    style_sheet(ws, [12, 8, 8, 16, 34, 6, 26, 34, 24, 18, 60], wrap_cols=(5, 8, 9, 10, 11))

    # ── Sheet 2：体重分段（effByMass）
    ws2 = wb.create_sheet('体重档 effByMass')
    ws2.append(['节点', '列', '价格 EP', '前置', '基础 eff',
                '档序', '体重上限 kg', '该档 eff', '与基础的差量', 'note'])
    for n in ebm:
        for i, seg in enumerate(n['effByMass']):
            mx = seg.get('max')
            ws2.append([
                n['id'], n.get('col', ''), fmt_cost(n),
                '、'.join((n.get('prev') or []) + (n.get('prevOne') or [])),
                n.get('eff', ''),
                i + 1,
                ('≤ ' + ('∞' if (mx or 0) >= 1e8 else ('%g' % mx))) if mx is not None else '',
                seg.get('eff', ''),
                diff_eff(n.get('eff', ''), seg.get('eff', '')),
                seg.get('note', ''),
            ])
    style_sheet(ws2, [12, 8, 8, 16, 34, 6, 12, 34, 24, 60], wrap_cols=(5, 8, 9, 10))

    # ── Sheet 3：说明
    ws3 = wb.create_sheet('说明')
    lines = [
        ['这份表是什么', ''],
        ['', '游戏里「同一节点在不同条件下给不同加成」的全部条目。共 %d 个节点带 effByNode（%d 档）、'
             '%d 个带 effByMass（%d 档）。' % (len(ebn), sum(len(n['effByNode']) for n in ebn),
                                               len(ebm), sum(len(n['effByMass']) for n in ebm))],
        ['', ''],
        ['现在的状态（v2026.117）', ''],
        ['', '游戏里的分档求值已删除：effOf 只返回节点自己的 eff，withBaseMetab 一并删掉。'],
        ['', '本表是删除前的数据快照，用作「单独判断」实现时的数值来源；JSON 字段暂时保留。'],
        ['', ''],
        ['原来的选段规则（已停用）', ''],
        ['', '① effByMass 优先：取第一个 m ≤ max 的档（按体重）；'],
        ['', '② 否则 effByNode：取第一个 need 全部已拥有的档；need 为空 = 兜底，必须排最后；'],
        ['', '③ 选中的 eff 会先过 withBaseMetab()（补上 base 里的 metab），再做 effDropBy 删轴。'],
        ['', '两个字段互斥：同一节点只会有其中一个（else if）。'],
        ['', ''],
        ['怎么读差量列', ''],
        ['', '「与基础的差量」= 该档 eff − 节点基础 eff，只列变化的轴。'],
        ['', '正数是该档比基础多给的，负数是少给的。调平衡时看这一列比看两串 eff 快。'],
        ['', '非数值项（如 wing=glide）只在切换时写「旧→新」。'],
        ['', ''],
        ['为什么没有「组合档不带 diet」', ''],
        ['', 'diet 增量走节点的 diet 字段，不进 effByNode；组合档里出现 diet 会被 effOf 忽略。'],
    ]
    for r in lines:
        ws3.append(r)
    ws3.column_dimensions['A'].width = 30
    ws3.column_dimensions['B'].width = 92
    for row in ws3.iter_rows(min_row=1):
        for c in row:
            c.alignment = Alignment(vertical='top', wrap_text=True)
    for i in (1, 4, 10, 15):
        ws3.cell(row=i, column=1).font = Font(bold=True, size=11)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print('saved', OUT)
    print('effByNode %d 节点 / %d 档；effByMass %d 节点 / %d 档' % (
        len(ebn), sum(len(n['effByNode']) for n in ebn),
        len(ebm), sum(len(n['effByMass']) for n in ebm)))


if __name__ == '__main__':
    main()
