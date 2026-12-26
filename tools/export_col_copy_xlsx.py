# -*- coding: utf-8 -*-
"""把进化节点的文案导成 xlsx，方便逐条改。

用法：
    python tools/export_col_copy_xlsx.py --col 头部
    python tools/export_col_copy_xlsx.py --cols 四肢,生存,文明

产出：
    --col  → docs/<栏>节点文案.xlsx（一栏一个文件）
    --cols → docs/节点文案-<栏1><栏2>….xlsx（一栏一张子表，共用一张「形态变体」）

覆盖节点卡上所有**散文**段落（数值/生态位/前置是算出来的，不在这张表里）：
    得到什么   ← gain
    形态与用法 ← ecoNote
    形态变体   ← variants[]（单独一张子表，一行一个变体）
    代价       ← price
    不可逆     ← irrevWhy
    常见误解   ← myth
    证据       ← rep

改完回填的顺序（别直接改 game/data/tree.js，那是产物）：
    xlsx → data/nodes_v103.json → python tools/build_play.py → python tools/build_standalone.py
"""
import argparse
import json
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'nodes_v103.json')

HEAD_FILL = PatternFill('solid', fgColor='1F3A34')
HEAD_FONT = Font(color='E8FBF3', bold=True, size=10.5)
RO_FILL = PatternFill('solid', fgColor='EFEFEF')
THIN = Side(style='thin', color='C9D8D2')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical='top')
CENTER = Alignment(horizontal='center', vertical='top')

COLS = ['序号', '节点', '层级', '得到什么', '形态与用法', '代价', '不可逆', '常见误解', '证据', '数值（只读，不导入）']
WIDTHS = {'A': 5, 'B': 14, 'C': 6, 'D': 40, 'E': 52, 'F': 30, 'G': 26, 'H': 42, 'I': 30, 'J': 22}


def head_row(ws, cols):
    ws.append(cols)
    for i, _ in enumerate(cols, 1):
        c = ws.cell(row=1, column=i)
        c.fill, c.font, c.border = HEAD_FILL, HEAD_FONT, BORDER
        c.alignment = Alignment(horizontal='center', vertical='center')


def fill_col_sheet(ws, nodes, col):
    ws.title = '%s文案' % col
    head_row(ws, COLS)
    for i, n in enumerate(nodes, 1):
        ws.append([i, n['id'], n.get('tier', ''), n.get('gain', ''), n.get('ecoNote', ''),
                   n.get('price', ''), n.get('irrevWhy', ''), n.get('myth', ''),
                   n.get('rep', ''), n.get('eff', '')])
    for col_letter, w in WIDTHS.items():
        ws.column_dimensions[col_letter].width = w
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(COLS)):
        for cell in row:
            cell.border = BORDER
            cell.alignment = CENTER if cell.column in (1, 3) else WRAP
        for cell in row[-1:]:
            cell.fill = RO_FILL
            cell.font = Font(size=9, color='777777')
    ws.freeze_panes = 'C2'
    ws.auto_filter.ref = 'A1:%s%d' % (get_column_letter(len(COLS)), ws.max_row)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--col', default=None, help='单栏：头部 / 躯干 / 四肢 / 生存 / 文明')
    ap.add_argument('--cols', default=None, help='多栏，逗号分隔：四肢,生存,文明')
    ap.add_argument('--out', default=None, help='输出路径')
    a = ap.parse_args()

    cols = ([c.strip() for c in a.cols.split(',')] if a.cols else [a.col or '头部'])
    multi = len(cols) > 1
    OUT = a.out or os.path.join(
        ROOT, 'docs',
        ('节点文案-%s.xlsx' % ''.join(cols)) if multi else ('%s节点文案.xlsx' % cols[0]))

    data = json.load(open(SRC, encoding='utf-8'))
    by_col = {}
    for c in cols:
        ns = [n for n in data['nodes'] if n.get('col') == c]
        ns.sort(key=lambda n: (n.get('tier', 0), n['id']))
        by_col[c] = ns

    wb = Workbook()
    first = True
    for c in cols:
        ws = wb.active if first else wb.create_sheet()
        first = False
        fill_col_sheet(ws, by_col[c], c)

    # ── 形态变体：单栏沿用旧表头；多栏多一列「栏」，回填时靠「栏 + 节点」定位 ──
    vs = wb.create_sheet('形态变体')
    vcols = (['栏'] if multi else []) + ['节点', '序号', '名称', '代表', '正文']
    head_row(vs, vcols)
    r = 0
    for c in cols:
        for n in by_col[c]:
            for j, v in enumerate(n.get('variants') or [], 1):
                r += 1
                vs.append(([c] if multi else []) + [n['id'], j, v.get('name', ''), v.get('rep', ''), v.get('text', '')])
    if not r:
        vs.append(([''] if multi else []) + ['（这几栏没有节点配了形态变体）'] + [''] * (len(vcols) - 2 - (1 if multi else 0)))
    for col_letter, w in zip('ABCDEF', [8, 14, 5, 18, 24, 70]):
        if col_letter <= get_column_letter(len(vcols)):
            vs.column_dimensions[col_letter].width = w
    for row in vs.iter_rows(min_row=2, max_row=vs.max_row, max_col=len(vcols)):
        for cell in row:
            cell.border = BORDER
            cell.alignment = WRAP
    vs.freeze_panes = 'A2'

    # ── 说明 ──
    note = wb.create_sheet('说明')
    lines = [
        ('这张表是什么', '「%s进化」的节点卡片文案。%s列名就是卡片上的小节名，留空就是卡片上不显示那一段。'
         % (' / '.join(cols), '一栏一张子表；' if multi else '')),
        ('能改什么', '「得到什么」「形态与用法」「代价」「不可逆」「常见误解」「证据」六列，以及「形态变体」子表。'),
        ('不能改什么', '序号、节点、层级是定位键（改了对不上）。最后一列「数值」只读——它决定节点的实际效果，改了不导入。'),
        ('写法', '支持 **粗体**（两个星号夹住）和换行。不要用「今天」「现代」「后来」「被发现」「科学家」这类后世口吻，也尽量别拿现生动物作比。'),
        ('改完怎么办', '保存后发回来，我按「节点」名回填 data/nodes_v103.json，跑 build_play → build_standalone，再核字体与冒烟。'),
        ('空着会怎样', '空 = 那一段整块不显示（卡片六段现在都是「有才显示」），不会留空标题框。'),
    ]
    note.append(['条目', '说明'])
    for c in note[1]:
        c.fill, c.font, c.border = HEAD_FILL, HEAD_FONT, BORDER
    for k, v in lines:
        note.append([k, v])
    note.column_dimensions['A'].width = 16
    note.column_dimensions['B'].width = 100
    for row in note.iter_rows(min_row=2, max_row=note.max_row, max_col=2):
        for cell in row:
            cell.border = BORDER
            cell.alignment = WRAP

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    total = sum(len(v) for v in by_col.values())
    print('写出 %s：%d 个节点（%s），%d 条变体'
          % (OUT, total, '、'.join('%s %d' % (c, len(by_col[c])) for c in cols), r))
    for c in cols:
        for k, lab in (('gain', '得到什么'), ('ecoNote', '形态与用法'), ('price', '代价'),
                       ('irrevWhy', '不可逆'), ('myth', '常见误解'), ('rep', '证据')):
            print('  %s %-10s %d 条' % (c, lab, sum(1 for n in by_col[c] if n.get(k))))


if __name__ == '__main__':
    main()
