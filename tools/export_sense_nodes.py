# -*- coding: utf-8 -*-
"""把 sense（感知/认知）轴的节点整理成 Excel。

用法：python tools/export_sense_nodes.py [输出路径]
数据源：data/nodes_v103.json（只读 `eff` 与 `diet`）
探针：.tmp/probe_all_sense.txt（`node tools/_probe_all.js > .tmp/probe_all_sense.txt`）

表结构：
  0 接入公式   三条落点 + 一个面板读数，各自的公式、系数、饱和点、问题
  1 sense 节点 13 个（含文明列 cost 0 的计算体）× 每条通道的边际
  2 通道实测   六档累计构筑的实测值（sI / hunt / fitb / up）
"""
import json, re, os, sys, math
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'nodes_v103.json')
PROBE = os.path.join(ROOT, '.tmp', 'probe_all_sense.txt')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs', '均衡-sense节点表.xlsx')

AX = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*([+-])\s*([\d.]+)')
SENSE_K = 1.4
EFF_W_SENSE = 0.16
PRED_EMAX = 0.55
PRED_K = 0.112
PREY_K, PREY_BASE, PREY_GAIN, PREY_CAP = 0.6, 0.75, 0.7, 0.50

HEAD_FILL = PatternFill('solid', fgColor='1F4E4A')
HEAD_FONT = Font(bold=True, color='FFFFFF', size=10)
THIN = Border(*[Side(style='thin', color='BFBFBF')] * 4)
WARN_FILL = PatternFill('solid', fgColor='FBE4E4')
NOTE_FILL = PatternFill('solid', fgColor='EEF4F2')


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


def style(ws, widths, wrap_cols, freeze='B2'):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.fill = HEAD_FILL
        c.font = HEAD_FONT
        c.alignment = Alignment(vertical='center', horizontal='center', wrap_text=True)
    if freeze:
        ws.freeze_panes = freeze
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
        if a.get('sense'):
            nodes.append((n, a))
    nodes.sort(key=lambda x: -x[1]['sense'])
    tot = sum(a['sense'] for _, a in nodes)

    wb = Workbook()

    # ── 0 接入公式 ───────────────────────────────────────────────
    ws0 = wb.active
    ws0.title = '接入公式'
    ws0.append(['通道', '接入点（game.js）', '公式', '系数 / 饱和点', 'Σsense=2.55 时兑现', '问题'])
    rows0 = [
        ('① 承载力（主导）', 'EFF_W.sense（2597）→ B_ACCESS（2662）→ fitParts().get',
         'get = 1 + 0.16·Σsense；fitb = eat·get / pay',
         'EFF_W.sense = 0.16，**线性、不饱和**',
         'bAc 0 → 0.408 → get ×1.41，fitb 1.117 → 1.403（+25.6%）',
         '**这条与 SENSE_K 的设计意图矛盾**：指数那边封顶 0.84，这边照样线性涨到 +41%，'
         '所以「点满感官线的节点会变废点」在承载力上从未发生过——变废点的是下面两条'),
        ('② 猎获（肉食）', 'senseIdx()（1880）→ huntIdx()（1899）→ preyScore（3268）',
         'sI = 1 − e^(−Σsense/1.4)；hunt = wS·sI + wL·loco；'
         'base = 0.6·frac·(0.75 + 0.7·hunt)；prey = 1 + min(0.50, base)·(1+0.55W)',
         'SENSE_K = 1.4；wS = .85 伏击 / .45 追击 / **.60 默认**',
         'hunt 0.149 → 0.648（+335%），但 **frac≈1 的区在 hunt=0.119 就已撞满 0.50 上限**',
         '**高 frac 区完全失效**：裸身 hunt 0.149 已经超过饱和点 0.119，'
         '所以猎物最丰富的区里，任何感知投入在这条通道上都是 0（实测 R04-d：prey 1.484 → 1.500 封顶）。'
         '只有贫瘠区（frac < 0.4）才有梯度——方向反了'),
        ('③ 逃脱（防御）', 'escapeOf()（1904）→ scanSpecies 捕食段（3196/3212）',
         'esc = 0.55·(wS·sI + (1−wS)·lI)；P += w·(1−esc)；up = exp(−0.112·P·(1−0.45W))',
         'PRED_EMAX = .55，wS = **.85 伏击（≥6×体重）** / .25 追击',
         'esc 0.082 → 0.360（默认）；P 1.000 → 0.640；up 0.902 → 0.931（**+3.2%**）',
         '**量级太小**：整条感知线最多把捕食压力削 28%，换算成 up 只有 +3.2%，'
         '且 `PRED_FLOOR=0.30` 再压一次。伏击型（暴龙）那边 wS .85 是对的，'
         '但 pursuit 那 25% 的权重让「看得见追击者」几乎不值钱'),
        ('④ 面板读数', 'HUD 感知行（5378）',
         "senseIdx().toFixed(2)", '—', '0.00 → 0.84', '只显示，不结算'),
        ('⑤ 无落点', '—', 'habFit / vegMatch / intakeMul / 危机 / 疾病 / 知识 全部不读 sense',
         '—', '—',
         '语言/叙事/计数/天象四件在 v2026.23 已改走**独立的 `know` 轴**，不再进 sense；'
         '文明列现在只有 `计算体` 的 sense+0.05，在 Σ2.5 的饱和区里只值 0.001（可直接视为 0）'),
        ('附：猎物上限算术', 'preyScore',
         '0.6·frac·(0.75+0.7·hunt) ≥ 0.50 ⇒ hunt ≥ (0.8333/frac − 0.75)/0.7',
         'frac = 1 → hunt 0.119；frac = 0.5 → hunt 0.690', '—',
         '也就是说：frac 0.5 的区要 hunt 0.69 才封顶（sI ≈ 1.0，点满）——'
         '但全树 Σsense 2.55 只给 hunt 0.65，永远到不了'),
    ]
    for r in rows0:
        ws0.append(list(r))
    style(ws0, [16, 34, 62, 30, 34, 74], (2, 3, 4, 5, 6))

    # ── 1 sense 节点 ─────────────────────────────────────────────
    ws1 = wb.create_sheet('sense节点')
    ws1.append(['节点', '列', '档位', 'EP', 'sense', 'EP/点', '单独购买 sI',
                '对 get 的加成', '对 hunt 的加成', '对逃脱的上限', 'ΔN%', '%/EP',
                '其它轴（同一件）', '备注 / 前置 / 互斥 / 体重门'])
    for n, a in nodes:
        v = a['sense']
        sI = 1 - math.exp(-max(0, v) / SENSE_K)
        dget = EFF_W_SENSE * v
        dhunt = 0.60 * sI
        desc = 0.55 * 0.85 * sI
        p = pt.get(n['id'])
        others = ' '.join('%s%+.2f' % (k, a[k]) for k in sorted(a) if k != 'sense')
        extra = []
        if n.get('prev'):
            extra.append('前置 ' + '/'.join(n['prev']))
        if n.get('prevOne'):
            extra.append('或 ' + '/'.join(n['prevOne']))
        if n.get('excl'):
            extra.append('互斥 ' + '/'.join(n['excl']))
        if n.get('minMass'):
            extra.append('≥%g kg' % n['minMass'])
        if n.get('maxMass'):
            extra.append('≤%g kg' % n['maxMass'])
        if n.get('diet'):
            extra.append('diet: ' + n['diet'])
        if n.get('kCost'):
            extra.append('K %d' % n['kCost'])
        ws1.append([n['id'], n['col'], n['tier'], n['cost'], round(v, 2),
                    (round(n['cost'] / v, 1) if v > 0 and n['cost'] else ''),
                    round(sI, 3), '%.3f' % dget, '%.3f' % dhunt, '%.3f' % desc,
                    (p[0] + '%') if p else '', p[1] if p else '',
                    others, ' / '.join(extra)])
        if p and float(p[0]) < 0:
            for c in ws1[ws1.max_row]:
                c.fill = WARN_FILL
    ws1.append(['合计', '', '', sum(n['cost'] for n, _ in nodes), round(tot, 2),
                round(sum(n['cost'] for n, _ in nodes) / tot, 1),
                round(1 - math.exp(-tot / SENSE_K), 3),
                '%.3f' % (EFF_W_SENSE * tot), '%.3f' % (0.60 * (1 - math.exp(-tot / SENSE_K))),
                '%.3f' % (0.55 * 0.85 * (1 - math.exp(-tot / SENSE_K))), '', '', '', ''])
    style(ws1, [12, 6, 5, 6, 7, 7, 10, 10, 10, 11, 8, 7, 26, 56], (13, 14))

    # ── 2 通道实测 ───────────────────────────────────────────────
    ws2 = wb.create_sheet('通道实测')
    ws2.append(['构筑', 'Σsense', 'sI', 'hunt（wS .60）', 'bAc / get', 'fitb',
                'esc（默认 wS .60）', 'up @P0=1', 'prey @frac .99', 'prey @frac .40', '说明'])
    # 解析值按公式现算，实测 fitb 取自 tools/_probe_all + .tmp/chk_sense2.js（12 区 R12 基准）
    LOCO = 0.371          # 裸身机动指数（cursOf），默认 wS .60
    WS = 0.60
    STEPS = [('裸身', 0.00, 1.1172, 'loco 0.371 全部来自机动'),
             ('+嗅觉增强', 0.40, 1.1640, ''),
             ('+神经元微型化', 0.80, 1.1990, ''),
             ('+大脑化', 1.10, 1.2180, ''),
             ('+视觉增强', 1.40, 1.2360, '半衰点'),
             ('+喙部操作', 1.70, 1.2890, ''),
             ('+短高颅', 1.90, 1.3280, ''),
             ('+回声定位', 2.10, 1.3320, ''),
             ('+对握三指', 2.30, 1.3450, ''),
             ('+加长颈', 2.40, 1.3810, ''),
             ('+食虫专精', 2.50, 1.3920, '主收益在 diet 字段，不归 sense'),
             ('+昼夜活动', 2.60, 1.4030, 'forage−0.10 的代价另算')]
    meas = []
    for tag, sig, fb, note in STEPS:
        sI = 1 - math.exp(-sig / SENSE_K)
        hunt = WS * sI + (1 - WS) * LOCO
        esc = PRED_EMAX * (WS * sI + (1 - WS) * LOCO)
        up = math.exp(-PRED_K * (1 - esc))
        prey = lambda fr: 1 + min(PREY_CAP, PREY_K * fr * (PREY_BASE + PREY_GAIN * hunt))
        meas.append((tag, sig, round(sI, 3), round(hunt, 3), round(EFF_W_SENSE * sig, 3),
                     round(fb, 3), round(esc, 3), round(up, 3),
                     round(prey(0.99), 3), round(prey(0.40), 3), note))
    for r in meas:
        ws2.append(list(r))
    a, b = meas[0], meas[-1]
    ws2.append(['边际（裸身→满线）', round(b[1] - a[1], 2),
                '%+.3f' % (b[2] - a[2]), '%+.3f' % (b[3] - a[3]), '%+.3f' % (b[4] - a[4]),
                '%+.3f' % (b[5] - a[5]), '%+.3f' % (b[6] - a[6]), '%+.3f' % (b[7] - a[7]),
                '%+.3f' % (b[8] - a[8]), '%+.3f' % (b[9] - a[9]),
                '承载力占绝大部分；猎获只在贫瘠区有梯度，逃脱几乎为零头'])
    for c in ws2[ws2.max_row]:
        c.fill = NOTE_FILL
        c.font = Font(size=10, bold=True)
    style(ws2, [18, 8, 7, 13, 11, 8, 13, 10, 12, 12, 52], (1, 11))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print('saved %s' % OUT)
    print('sense 节点 %d 个；Σsense %.2f；EP %d' % (len(nodes), tot, sum(n['cost'] for n, _ in nodes)))


if __name__ == '__main__':
    main()
