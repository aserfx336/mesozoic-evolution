# 把 weapon 轴的全部节点导成 Excel（口径同「均衡-reach-jaw节点表」）。
# 用法：python tools/export_weapon_nodes.py [输出路径]
# 表 1 weapon 节点：逐节点看现状落点（取食线性项 / 猎物倍率 / 防御 = 0）
# 表 2 现状接入点：weapon 现在到底接到了哪几行代码
# 表 3 新公式与要删的代码：按作者意图（肉食+鱼食捕猎、降低被捕食压力）重写的清单
import json, re, os, sys, math
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'nodes_v103.json')
PROBE = os.path.join(ROOT, '.tmp', 'probe_all_now.txt')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs', '均衡-weapon节点表.xlsx')

AX = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*([+-])\s*([\d.]+)')
WEAPON_K = 1.2          # game.js: WEAPON_K
EFF_W_W = 0.06          # game.js: EFF_W.weapon
PREY_W_K = 0.55         # game.js: preyScore 的 (1 + 0.55·wEff)
MASS_REF = 50           # 表里的 wEff 按 50 kg 算（档 5）

HEAD_FILL = PatternFill('solid', fgColor='1F4E4A')
HEAD_FONT = Font(bold=True, color='FFFFFF', size=10)
THIN = Border(*[Side(style='thin', color='BFBFBF')] * 4)


def axes(eff):
    out = {}
    for tok in (eff or '').split(';'):
        t = tok.strip()
        m = AX.fullmatch(t)
        if m:
            out[m.group(1)] = out.get(m.group(1), 0) + (1 if m.group(2) == '+' else -1) * float(m.group(3))
    return out


def eff_rest(eff):
    """eff 其余：去掉 weapon 之后剩下的部分（原样保留非数值 token）"""
    keep = []
    for tok in (eff or '').split(';'):
        t = tok.strip()
        if not t:
            continue
        m = AX.fullmatch(t)
        if m and m.group(1) == 'weapon':
            continue
        keep.append(t)
    return ';'.join(keep) or '—'


def probe_table():
    """从 _probe_all 的文本输出里取 ΔN% 与 %/EP"""
    tab = {}
    if not os.path.exists(PROBE):
        return tab
    for line in open(PROBE, encoding='utf-8'):
        m = re.match(r'^(\S+)\s+(\d+)\s+([+-][\d.]+)\s+([+-]?[\d.]+)', line.replace('\u2002', ' '))
        if m:
            tab[m.group(1)] = (m.group(2), m.group(3), m.group(4))
    return tab


def style(ws, widths, wrap_cols):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.fill = HEAD_FILL
        c.font = HEAD_FONT
        c.alignment = Alignment(vertical='center', horizontal='center', wrap_text=True)
    ws.freeze_panes = 'B2'
    ws.row_dimensions[1].height = 30
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.border = THIN
            c.font = Font(size=10)
            c.alignment = Alignment(vertical='top', wrap_text=(c.column in wrap_cols))


def main():
    d = json.load(open(SRC, encoding='utf-8'))
    pt = probe_table()
    ns = [n for n in d['nodes'] if axes(n.get('eff', '')).get('weapon')]
    ns.sort(key=lambda n: (-axes(n['eff'])['weapon'], n.get('col') or '', n['id']))

    wb = Workbook()
    ws = wb.active
    ws.title = 'weapon 节点'
    ws.append(['节点', '列', '档位', '定价EP', 'weapon', '单独 W', 'wEff@50kg',
               '取食增量', '猎物倍率', '现状 ΔN%', '%/EP', '现状落点', '说明',
               'eff 其余', '前置（全部）', '前置（任一）', '互斥'])

    NOTE = {
        '伏击猎手': '起手件：forage 是主体，weapon 只是搭头（+0.10）',
        '近身压制': 'forage+0.2 仍是大头；risk−0.02 是它自己的「避险」，与 weapon 无关',
        '密列齿': '牙列密集＝切割面；weapon 小额，主收益在 forage 与 diet',
        '前肢强化': '四肢线唯一的纯武器件（+0.30），带 resist+0.03',
        '冶炼': '文明线，+0.53 是全树最大单点；EP 15，只在中后期出现',
        '开颌斩击': '颈部驱动的劈砍，weapon+0.3；同时给 jaw+0.1/reach+0.1',
        '狭长颅': '长吻＝武器与够取同源（+0.2/+0.2），与深颌短脸互斥',
        '第二趾巨镰爪': '镰爪＝纯 weapon+0.2，附带 loco+0.2（跳跃踢击）',
        '颌力强化': '咀嚼肌：jaw 主体，weapon 顺带',
        '前肢延长': '加长前肢＝够取主体，weapon 顺带 +0.1',
        '碎骨齿': '咬碎骨头：weapon+0.3 是主体，jaw+0.1 顺带',
        '协同围猎': '+0.54 全靠 weapon，另带 risk−0.03（**防御被卖两次**的源头）',
        '深切齿': '锯齿切刀：weapon+0.2 / jaw+0.1',
        '方颧骨接触': '张口幅度的结构前提，weapon+0.3；与开颌斩击互斥',
        '巨型头骨': '头骨体量换咬合，weapon 只是 +0.14',
        '角鼻': '角＝展示+武器（showBone+0.1），+0.2',
        '眶上角': '纯展示件（showBone+0.2），weapon+0.1 是搭头',
    }

    for n in ns:
        a = axes(n['eff'])
        w = a['weapon']
        W = 1 - math.exp(-w / WEAPON_K)
        weff = W / (1 + MASS_REF / 1500)
        p = pt.get(n['id'])
        ws.append([
            n['id'], n.get('col', ''), n.get('tier', ''), n.get('cost', ''),
            round(w, 2), round(W, 3), round(weff, 3),
            round(EFF_W_W * w, 3), round(1 + PREY_W_K * weff, 3),
            (p[1] + '%') if p else '', p[2] if p else '',
            '取食线性 +%.3f；肉食猎物 ×%.2f；鱼食 ×1.000；防御 ×1.000' % (EFF_W_W * w, 1 + PREY_W_K * weff),
            NOTE.get(n['id'], ''),
            eff_rest(n['eff']),
            '＋'.join(n.get('prev') or []) or '—',
            '／'.join(n.get('prevOne') or []) or '—',
            '、'.join(n.get('excl') or []) or '—',
        ])

    tw = sum(axes(n['eff'])['weapon'] for n in ns)
    ep = sum(n.get('cost') or 0 for n in ns)
    ws.append(['合计（%d 件，忽略互斥）' % len(ns), '', '', ep, round(tw, 2),
               round(1 - math.exp(-tw / WEAPON_K), 3),
               round((1 - math.exp(-tw / WEAPON_K)) / (1 + MASS_REF / 1500), 3),
               round(EFF_W_W * tw, 3), '—', '', '',
               'Σweapon %.2f：全树最大的一条轴（jaw 1.40 / reach 1.00），但只有 17 件' % tw,
               '', '', '', ''])
    style(ws, [12, 6, 5, 7, 8, 7, 9, 9, 9, 9, 7, 46, 40, 42, 18, 16, 30],
          (12, 13, 14, 15, 16, 17))

    # ── 表 2：现状接入点 ────────────────────────────────────────────
    ws2 = wb.create_sheet('现状接入点')
    ws2.append(['#', '位置（game.js）', '现在的内容', '作用', '问题'])
    rows2 = [
        (1, 'EFF_W（2571）', 'weapon: 0.06', '进 `bIn` → `fitParts` 的取食因子',
         '与 jaw/reach 同一个毛病：一条有专属落点的轴，又在通用取食里领一份。v2026.156 已经把 jaw/reach 移出，weapon 是最后一个'),
        (2, 'B_INTAKE（2649）', "['weapon']", '把 weapon 归到「取食」那组', '移出 EFF_W 后这里就空了；三路归组本身要保留'),
        (3, 'scanSpecies（3131）', 'wEff = weaponIdx() / (1 + m/1500)', '给猎物端用的武器强度',
         '**又一次按体重半衰**。reach/jaw 的 M(m) 已被否，这里还留着：8 t 的霸王龙武器只剩 16%'),
        (4, 'preyScore（3279）', 'base × (1 + 0.55·wEff)', '肉食猎物通道的整体成功率',
         '乘在 `base` 上、再被 `PREY_CAP=0.5` 截。frac 高的区（雨林/大猎物区）武器直接归零'),
        (5, 'preyScore（3282）', 'add = min(0.18, 0.30·fight·(0.10+0.90·wEff))', '「会反抗的猎物」那一档的额外份额',
         '与上一条**重复计费**：同一份武器先在 base 上乘一次，又在 fight 上乘一次'),
        (6, 'preyParts（3317-3318）', 'wepMul / add', '诊断（`__four().parts`）', '落地时要跟着改字段名，否则面板读空'),
        (7, 'cellOf 的 fish 列（2292）', "`if (key === 'fish') nCol = min(nCol, FISH_N_CAP·carn)`", '鱼食通道只有封顶，没有任何效率项',
         '**武器对鱼食完全无效**：`preyScore` 对 pisc 直接 return 1.0，鱼那边只有 ptable 的产量列'),
        (8, 'predationOf 的 up（3249）', 'up = max(0.30, exp(−0.112·P))', '捕食压力压容量', '**武器不在里面**。「减轻被捕食压力」这条现在是 `risk` 轴单独承担（24 个节点）'),
    ]
    for r in rows2:
        ws2.append(list(r))
    style(ws2, [4, 26, 46, 34, 62], (3, 4, 5))

    # ── 表 3：新公式与要删的代码 ────────────────────────────────────
    ws3 = wb.create_sheet('新公式与删除清单')
    ws3.append(['#', '类型', '位置（game.js）', '现在', '改成 / 处理'])
    rows3 = [
        ('', '公式', '', 'W = weaponIdx()/(1+m/1500)', 'W = 1 − e^(−Σweapon/1.2)，**去掉体重半衰**（与 jaw/reach 一致）'),
        ('', '公式', 'preyScore 3279', 'base × (1+0.55·wEff)', '肉食：`1 + min(0.50, base)·(1 + 0.55·W)`——同一个 0.55，只把乘的位置从 `min()` 里挪到外面；高 frac 区不再被 PREY_CAP 截掉'),
        ('', '公式', 'preyScore 3282', 'add 里再乘一次 wEff', '**整项删掉**（与新 ① 重复计费）：连带清 `PREY_FIGHT_CAP/K`、`G0/G1`、`doFight`、`preyCached` 的 `pc[4]`'),
        ('', '公式', 'cellOf 2292（fish 列）', '只有 FISH_N_CAP', '`parts.fish *= 1 + 0.35·W`（只乘 N，不乘 K——武器提高的是**捕到**的鱼，不是水里的鱼）'),
        ('', '公式', 'predationOf 3249', 'up = exp(−0.112·P)', '`up = max(0.30, exp(−0.112·P·(1 − 0.45·W)))`：武器把捕食压力按比例削掉，最多 45%'),
        (1, '删', 'EFF_W（2571）', 'weapon: 0.06', '删掉；B_INTAKE 随之清空（三路归组保留，bIn 恒 0）'),
        (2, '删', 'scanSpecies（3131）', 'wEff = weaponIdx()/(1+m/1500)', "改成 `const W = wantPy ? weaponIdx() : 0`；`doFight` 的阈值改判 W"),
        (3, '改', 'scanSpecies.sum', 'sum = { …, wEff, jaw }', '返回 `w: W`；`preyScore`/`preyParts`/`__hunt` 的入参全跟着换'),
        (4, '改', 'preyParts（3317）', 'wepMul: 1+0.55·wEff', '拆成 `huntMul: 1+0.55·W`、`w: W`，删 `add`/`fight`，补 `def: 1−0.45W`、`fish: 1+0.35W`'),
        (5, '改', '__four / __hunt', 'weapon: weaponIdx()', '保留 weapon（=W），另加 `def: (1−0.45W)`、`fish: (1+0.35W)`'),
        (6, '改', 'tools/_probe_equiv.js:69', "pick(… 'wepMul', 'wEff')", '改成新字段名，否则探针静默读 undefined 而不报错'),
        (7, '删', '注释「jaw→窗口、reach→冠层」段（2555-2570）', '武器的临时落位说明', '改写成三条落点（肉食/鱼食/防御）'),
        (8, '数据', '协同围猎 risk−0.03 / 近身压制 risk−0.02', '两件同时在卖「少被杀」', '武器接防御后这两条**重复**：建议只留一件带 risk，或把 risk 改成群体警戒（保留）'),
        (9, '文档', 'docs/数值口径速查.md 四轴落点', 'weapon→preyBonus ×(1+0.35·wEff)', '改写成三条落点 + W 的定义'),
    ]
    for r in rows3:
        ws3.append(list(r))
    style(ws3, [4, 6, 30, 32, 78], (3, 4, 5))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print('saved %s' % OUT)
    print('weapon 节点 %d 个，Σweapon %.2f，EP %d' % (len(ns), tw, ep))


if __name__ == '__main__':
    main()
