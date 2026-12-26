# -*- coding: utf-8 -*-
"""把「生态轴」（aqua / arbor / fossor / glide / noct）的节点按轴整理成 Excel。

用法：python tools/export_eco_nodes.py [输出路径]
数据源：data/nodes_v103.json（只读 `eff`，v2026.117 起 effByMass 不参与求值）
探针：.tmp/probe_all_eco.txt（`node tools/_probe_all.js > .tmp/probe_all_eco.txt`）

表结构：
  0 接入公式   每条轴现在接到哪些公式、系数多少、在哪一行
  1 五轴总表   27 个节点 × 五轴 + 各自 ΔN%
  2..6 每轴一张：aqua / arbor / fossor / glide / noct
"""
import json, re, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'nodes_v103.json')
PROBE = os.path.join(ROOT, '.tmp', 'probe_all_eco.txt')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs', '均衡-生态轴节点表.xlsx')

AX = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*([+-])\s*([\d.]+)')
KEYS = ['aqua', 'arbor', 'fossor', 'glide', 'noct']
ZH = {'aqua': '水生 aqua', 'arbor': '树栖 arbor', 'fossor': '掘穴 fossor',
      'glide': '滑翔 glide', 'noct': '夜行 noct'}

HEAD_FILL = PatternFill('solid', fgColor='1F4E4A')
HEAD_FONT = Font(bold=True, color='FFFFFF', size=10)
THIN = Border(*[Side(style='thin', color='BFBFBF')] * 4)
WARN_FILL = PatternFill('solid', fgColor='FBE4E4')


def axes(eff):
    out = {}
    for m in AX.finditer(eff or ''):
        k, s, v = m.group(1), m.group(2), float(m.group(3))
        out[k] = out.get(k, 0) + (1 if s == '+' else -1) * v
    return out


def probe_table():
    tab = {}
    if not os.path.exists(PROBE):
        return tab
    for line in open(PROBE, encoding='utf-8'):
        line = line.replace('\u2002', ' ')
        m = re.match(r'^(\S+)\s+(\d+)\s+([+-][\d.]+)\s+([+-]?[\d.]+)', line)
        if m:
            tab[m.group(1)] = (m.group(3), m.group(4))
    return tab


def style(ws, widths, wrap_cols):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.fill = HEAD_FILL
        c.font = HEAD_FONT
        c.alignment = Alignment(vertical='center', horizontal='center', wrap_text=True)
    ws.freeze_panes = 'B2'
    ws.row_dimensions[1].height = 28
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.border = THIN
            c.font = Font(size=10)
            c.alignment = Alignment(vertical='top', wrap_text=(c.column in wrap_cols))


def main():
    d = json.load(open(SRC, encoding='utf-8'))
    pt = probe_table()
    nodes = []
    for n in d['nodes']:
        a = axes(n.get('eff', ''))
        if any(a.get(k) for k in KEYS):
            nodes.append((n, a))

    wb = Workbook()

    # ── 0 接入公式 ───────────────────────────────────────────────
    ws0 = wb.active
    ws0.title = '接入公式'
    ws0.append(['轴', '接入点（game.js）', '公式', '当前系数', '满轴兑现', '问题'])
    rows0 = [
        ('arbor', 'habFit（2103）', 'f = 1 + Σ v·HAB_W[k]·(0.10 + 0.90·cov[k])', 'HAB_W .28',
         'cov=1 时每点 +28% K', 'Σarbor 1.67，远超 1.0 的封顶；且 habFit 只按本区覆盖度兑现'),
        ('arbor', 'arborEff（2765）', 'arbor + 0.50·min(1, Σglide·配平) + 0.08·翼面档位', 'ARBOR_GLIDE .50 / ARBOR_WING .08',
         '滑翔 1.0 → 再 +0.5 树栖', '滑翔折进树栖 → habFit 再算一遍；glide 1.21 也让 arbor 一路顶到 c01=1.0'),
        ('arbor', 'myEco（7806）', '竞争阻尼：w *= 1 − (1−ECO_W[k])·|me−eq|', 'ECO_W[1] .60',
         '完全错开 → 竞争者剩 40%', '五轴里残差最小（最狠），树栖点满就把竞争者砍到 40–60%'),
        ('arbor', 'vegMatch（766）', "节点名硬判：has('树栖') → clamp(cover/0.5, .2, 1.0)", '—',
         '森林 1.0 / 草原 0.2', '**唯一一条读节点名而不是读轴的落点**，草原上直接 −80%'),
        ('aqua', 'habFit（2103）', '同上', 'HAB_W .30', 'cov=1 时每点 +30% K', '五轴里单点最高，但 Σaqua 只有 0.35'),
        ('aqua', 'myEco（7806）', '竞争阻尼', 'ECO_W[0] .45', '完全错开 → 剩 55%', ''),
        ('aqua', 'scanSpecies（3205）', 'inWater = min(1, Σaqua / 0.35)；鱼食者的接触概率 ×(0.25 + 0.75·inWater)',
         'AQUA_FULL .35 / AQUA_EDGE .25', '半水生 0.20 → 0.71', '只影响「鱼吃你」的概率，不影响你吃鱼'),
        ('aqua', 'canFilter（2140）', '无齿喙 + 半水生 + 中小型 → 走 piscf 滤食列', '门槛 FILTER_SKILL_MIN .35',
         '换一列 ptable', '**二进制闸**，读节点名；aqua 数值再高也不解锁'),
        ('fossor', 'habFit（2103）', '同上', 'HAB_W .12', 'cov=1 时每点 +12% K', '五轴里单点最低（不到 aqua 的一半）'),
        ('fossor', 'myEco（7806）', '竞争阻尼', 'ECO_W[2] .55', '完全错开 → 剩 45%', ''),
        ('fossor', 'openCrisis（4893）', "canRefuge = has('洞穴栖息')|has('半水生')|has('掘穴')", '损失 ×0.55',
         '危机里少掉 45%', '**二进制闸**，读节点名；fossor 数值本身不参与'),
        ('glide', 'glideEffOf（2748）', 'Σglide × pitchOf().mul（配平：扇 .80/配重 .35/需求 .75/地板 .70）',
         'ARBOR_GLIDE .50', '折成树栖', '只罚不奖；不配平最多打七折'),
        ('glide', 'myEco[3] volant（7795）', 'ECO_VOL[翼面档位] + 0.25·glideEff', 'glide .30 / flap .52 / fly .80',
         'volant 最高 1.05', 'ECO_W[3] 只有 .15 —— 飞行几乎不减少竞争'),
        ('noct', 'myEco[4]（7806）', '竞争阻尼', 'ECO_W[4] .30', '完全错开 → 剩 70%', '**唯一落点**：不进 habFit、不进捕食、不进危机'),
        ('noct', 'intakeMul（1930）', '昼夜活动自身带 forage−0.20 → 总份额 ×0.80', '—', '−20% 取食',
         '节点自带的代价，与 noct 轴无关，但摊在同一件上'),
    ]
    for r in rows0:
        ws0.append(list(r))
    style(ws0, [9, 30, 68, 22, 26, 60], (2, 3, 4, 5, 6))

    # ── 1 五轴总表 ───────────────────────────────────────────────
    ws1 = wb.create_sheet('五轴总表')
    ws1.append(['节点', '列', '档位', 'EP'] + [ZH[k] for k in KEYS] + ['ΔN%', '%/EP', 'eff（全文）'])
    for n, a in sorted(nodes, key=lambda x: -sum(abs(x[1].get(k, 0)) for k in KEYS)):
        p = pt.get(n['id'])
        ws1.append([n['id'], n['col'], n['tier'], n['cost']] +
                   [round(a.get(k, 0), 2) or '' for k in KEYS] +
                   [(p[0] + '%') if p else '', p[1] if p else '', n['eff']])
    tot = {k: sum(a.get(k, 0) for _, a in nodes) for k in KEYS}
    ws1.append(['合计', '', '', sum(n['cost'] for n, _ in nodes)] +
               [round(tot[k], 2) for k in KEYS] + ['', '', ''])
    style(ws1, [12, 6, 5, 6, 11, 11, 11, 11, 11, 9, 7, 46], (12,))

    # ── 2..6 每轴一张 ────────────────────────────────────────────
    for k in KEYS:
        ws = wb.create_sheet(k)
        ws.append(['节点', '列', '档位', 'EP', ZH[k], '累计', '其它轴', 'ΔN%', '%/EP', '这条轴上它兑现什么'])
        acc = 0
        for n, a in sorted([x for x in nodes if x[1].get(k)], key=lambda x: -x[1][k]):
            v = a[k]
            acc += v
            others = ' '.join('%s%+.2f' % (kk, a[kk]) for kk in KEYS if kk != k and a.get(kk))
            p = pt.get(n['id'])
            rest = ';'.join(t for t in (n['eff'] or '').split(';')
                            if t.strip() and not AX.fullmatch(t.strip()) or
                            (AX.fullmatch(t.strip()) and AX.fullmatch(t.strip()).group(1) != k))
            ws.append([n['id'], n['col'], n['tier'], n['cost'], round(v, 2), round(acc, 2),
                       others, (p[0] + '%') if p else '', p[1] if p else '', rest])
            if p and float(p[0]) < 0:
                for c in ws[ws.max_row]:
                    c.fill = WARN_FILL
        ws.append(['合计', '', '', '', round(tot[k], 2), '', '', '', '', ''])
        style(ws, [12, 6, 5, 6, 11, 9, 22, 9, 7, 44], (7, 10))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print('saved %s' % OUT)
    print('节点 %d 个；Σ ' % len(nodes) + ' / '.join('%s %.2f' % (k, tot[k]) for k in KEYS))


if __name__ == '__main__':
    main()
