# -*- coding: utf-8 -*-
"""把 game/data/events.js 里的灾害文案导成 xlsx，方便逐条改。

用法：
    python tools/export_events_xlsx.py

产出：docs/灾害文案池.xlsx

覆盖三类条目（横幅与危机卡上出现的全部文字）：
  · 随机灾害 EV.rand[i]        → 名称 n / 描述 tx
  · 剧本灾害 EV.kill[j]        → 名称 name / 说明 note（危机卡）
  · 剧本里的每一拍 plan[k][1]  → 名称 n / 描述 tx（横幅上闪的那条）

**只导出文字**：数值（v/fx/plan 时刻/sev/影响范围）不在表里，
要改数值直接改 events.js，别指望这张表能回写。
改完文案把表发回来，用同一套 ID 回填。
"""
import json
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'game', 'data', 'events.js')
OUT = os.path.join(ROOT, 'docs', '灾害文案池.xlsx')

KIND = {
    'impact': '撞击', 'volcanic': '火山', 'toxic': '毒化', 'fire': '野火',
    'anox': '缺氧', 'cool': '变冷', 'warm': '变暖', 'sea': '海侵',
    'arid': '干旱', 'disease': '疫病', 'bio': '生物', 'misc': '其它',
}

HEAD_FILL = PatternFill('solid', fgColor='1F3A34')
HEAD_FONT = Font(color='E8FBF3', bold=True, size=10.5)
SUB_FILL = PatternFill('solid', fgColor='E9F2EE')
THIN = Side(style='thin', color='C9D8D2')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical='top')
CENTER = Alignment(horizontal='center', vertical='top')


def load():
    raw = open(SRC, encoding='utf-8').read()
    return json.loads(raw[raw.index('=') + 1:].strip().rstrip(';'))


def main():
    ev = load()
    wb = Workbook()
    ws = wb.active
    ws.title = '灾害文案'

    cols = ['序号', '来源', '所属危机', '事件ID', '类型', '等级', '名称', '描述', '起始 Ma', '结束 Ma', '触发进度']
    ws.append(cols)
    for i, c in enumerate(cols, 1):
        cell = ws.cell(row=1, column=i)
        cell.fill = HEAD_FILL
        cell.font = HEAD_FONT
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = BORDER

    rows = []
    for e in ev['rand']:
        rows.append([
            '', '随机', '', e['id'], KIND.get(e['k'], e['k']), e.get('sev', ''),
            e.get('n', ''), e.get('tx', ''),
            e.get('a', ''), e.get('b', ''), '',
        ])
    for k in ev['kill']:
        rows.append([
            '', '危机', '', k['id'], '', k.get('grade', ''),
            k.get('name', ''), k.get('note', ''),
            k.get('t0', ''), k.get('t1', ''), '',
        ])
        for frac, sub in k['plan']:
            rows.append([
                '', '剧本', k['name'], sub['id'], KIND.get(sub['k'], sub['k']), sub.get('sev', ''),
                sub.get('n', ''), sub.get('tx', ''),
                '', '', frac,
            ])

    for n, r in enumerate(rows, 1):
        r[0] = n
        ws.append(r)

    width = {'A': 5, 'B': 7, 'C': 16, 'D': 16, 'E': 7, 'F': 6, 'G': 20, 'H': 62, 'I': 9, 'J': 9, 'K': 9}
    for col, w in width.items():
        ws.column_dimensions[col].width = w

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(cols)):
        for cell in row:
            cell.border = BORDER
            if cell.column in (1, 2, 5, 6, 9, 10, 11):
                cell.alignment = CENTER
            elif cell.column == 8:
                cell.alignment = WRAP
            else:
                cell.alignment = Alignment(vertical='top')
        if row[0].row % 2 == 0:
            for cell in row:
                cell.fill = SUB_FILL
        # 危机行（名称/说明）做淡底标记，和「灾害」行区分开
        if row[1].value == '危机':
            for cell in row:
                cell.font = Font(bold=True, size=10.5)

    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = 'A1:%s%d' % (get_column_letter(len(cols)), ws.max_row)

    note = wb.create_sheet('说明')
    lines = [
        ('这张表是什么', '游戏里灾害横幅与危机卡上的**全部文字**，按来源分三类：随机、危机（危机卡的上位文案）、剧本（危机里逐拍落下的具体灾害）。'),
        ('能改什么', '只改「名称」和「描述」两列。其余列是定位用的键，改了就对不上。'),
        ('不能改什么', '数值不在这张表里：影响强度（v / fx）、影响范围（sc / region）、严重等级（sev / grade）、触发时刻（plan 的进度）、起止年代。要动这些请说一声，那部分在 events.js 里手改。'),
        ('改完怎么办', '把表保存后发回来，我按「来源 + 事件ID」回填到 game/data/events.js，然后跑一遍字体子集与打包。'),
        ('字数建议', '描述压在 40 字以内。横幅宽 760px、字号 12px，超过两行就会顶到斜纹翼外面。'),
        ('别用的词', '「今天」「现代」「后来」「被发现」「科学家」——这套文案是当时视角的现场记录，不是后世回顾。'),
    ]
    note.append(['条目', '说明'])
    for c in note[1]:
        c.fill = HEAD_FILL
        c.font = HEAD_FONT
        c.border = BORDER
    for a, b in lines:
        note.append([a, b])
    note.column_dimensions['A'].width = 16
    note.column_dimensions['B'].width = 96
    for row in note.iter_rows(min_row=2, max_row=note.max_row, max_col=2):
        for cell in row:
            cell.border = BORDER
            cell.alignment = WRAP

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print('写出 %s：%d 条文案' % (OUT, len(rows)))
    print('  随机 %d ｜ 危机 %d ｜ 剧本 %d' % (
        len(ev['rand']), len(ev['kill']), sum(len(k['plan']) for k in ev['kill'])))


if __name__ == '__main__':
    main()
