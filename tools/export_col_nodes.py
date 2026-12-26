# 把任意一列（躯干 / 四肢 / 生存 / 文明 / 头部）的节点导出成 Excel。
# 用法：python tools/export_col_nodes.py 躯干 [输出路径]
# 列结构与作者手工定的「头部节点表」一致（10 列）：
#   节点 / 定价 EP / 档位 / 开局自带 / 前置（全部）/ 前置（任一）/ 基础数值 / 食性 / 体重范围 / 互斥
import json, re, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'nodes_v103.json')
COL = sys.argv[1] if len(sys.argv) > 1 else '躯干'
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'docs', '均衡-%s节点表.xlsx' % COL)

DIET_AX = ('meat', 'plant', 'fish', 'insect')
DIET_ZH = {'meat': '肉食', 'plant': '植食', 'fish': '鱼食', 'insect': '虫食'}
AX = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*([+-])\s*([\d.]+)')


def eff_text(s):
    """基础数值：逐 token 压紧。**非数值项要原样保留**——`wing=glide` 是翅膀模式开关，
    用 finditer 只收 ax±num 会把它静默丢掉（不对称尾羽/尾羽扇/膜翼都会残）。"""
    out = []
    for tok in (s or '').split(';'):
        t = tok.strip()
        if not t:
            continue
        m = AX.fullmatch(t)
        out.append('%s%s%s' % (m.group(1), m.group(2), m.group(3)) if m else t)
    return ';'.join(out)


def diet_text(s):
    """食性：meat+0.5 -> 肉食 +50%"""
    d = {}
    for m in AX.finditer(s or ''):
        if m.group(1) in DIET_AX:
            d[m.group(1)] = (1 if m.group(2) == '+' else -1) * float(m.group(3))
    # 与游戏卡片同一套写法（百分比、负号用 −）：`植食 +40%`
    return '；'.join('%s %s%d%%' % (DIET_ZH[k], '+' if d[k] > 0 else '−', round(abs(d[k]) * 100))
                     for k in ('meat', 'plant', 'fish', 'insect') if k in d)


def range_text(n):
    mn, mx = n.get('minMass'), n.get('maxMass')
    if mn and mx:
        return '≥%g kg；≤%g kg' % (mn, mx)
    if mn:
        return '≥%g kg' % mn
    if mx:
        return '≤%g kg' % mx
    return ''


HEAD_FILL = PatternFill('solid', fgColor='1F4E4A')
HEAD_FONT = Font(bold=True, color='FFFFFF', size=10)
THIN = Border(*[Side(style='thin', color='BFBFBF')] * 4)


def main():
    d = json.load(open(SRC, encoding='utf-8'))
    gj = open(os.path.join(ROOT, 'game', 'game.js'), encoding='utf-8').read()
    m = re.search(r"SEED_NODES\s*=\s*\[([^\]]*)\]", gj)
    SEED = set(re.findall(r"'([^']+)'", m.group(1))) if m else set()

    ns = [n for n in d['nodes'] if n.get('col') == COL]
    ns.sort(key=lambda n: (n.get('tier') or 0, -float(n.get('cost') or 0), n['id']))

    wb = Workbook()
    ws = wb.active
    ws.title = COL
    ws.append(['节点', '定价 EP', '档位', '开局自带', '前置（全部）', '前置（任一）',
               '基础数值', '食性', '体重范围', '互斥'])
    for n in ns:
        ws.append([
            n['id'], n.get('cost', ''), n.get('tier', ''),
            '是（赠送，不可退化）' if n['id'] in SEED else '',
            '＋'.join(n.get('prev') or []),
            '／'.join(n.get('prevOne') or []),
            eff_text(n.get('eff', '')),
            diet_text(n.get('diet', '')),
            range_text(n),
            '、'.join(n.get('excl') or []),
        ])

    widths = [12, 8, 6, 16, 22, 18, 46, 16, 14, 34]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.fill = HEAD_FILL; c.font = HEAD_FONT
        c.alignment = Alignment(vertical='center', horizontal='center', wrap_text=True)
    ws.freeze_panes = 'B2'
    ws.row_dimensions[1].height = 28
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.border = THIN
            c.font = Font(size=10)
            c.alignment = Alignment(vertical='top', wrap_text=(c.column in (5, 6, 7, 8, 10)))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print('saved %s' % OUT)
    print('%s 节点 %d 个' % (COL, len(ns)))


if __name__ == '__main__':
    main()
