"""把时间预算画成两张图：累积曲线 + 速率剖面。

为什么是两张：累积曲线回答「玩家在这一秒处于哪个纪」，速率剖面回答
「这一秒过得快不快」。合成一张会让两个单位打架。
共用横轴（游戏秒），所以能对齐看。
"""

import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import timebudget as T          # noqa: E402

W, H = 1010, 690
L, R = 66, 986
TA, BA = 72, 392                # 累积曲线面板
TB_, BB = 470, 616              # 速率面板
MA_HI, MA_LO = 228.0, 66.0
K_LO, K_HI = 1.0, 200.0

INK = '#2e2a24'
MID = '#8a8172'
FAINT = '#e8e3d8'
RED = '#a8503f'
GREEN = '#2f6b4a'
PALE = '#8fadba'

# 只标三条：标得越多越看不见。其余在图注与段表里。
MARKS = [
    (201.4, '三叠纪末大灭绝', 22, 'middle'),
    (152.0, '索伦霍芬', -13, 'middle'),
    (66.0, 'K–Pg', -14, 'end'),
]

# 速率面板上要写名字的段（按 start 匹配）。只挑 5 个，多了必撞。
SEGLAB = {'228': '潘吉亚', '168': '燕辽—莫里森', '152': '晚侏罗三盆地',
          '125': '阿普特盐期', '72': '马斯特里赫特'}


def main():
    rows, total = T.build()
    avg = T.TOTAL_MYR * 1000.0 / total

    def x(t):
        return L + t / total * (R - L)

    def ya(ma):
        return BA - (ma - MA_LO) / (MA_HI - MA_LO) * (BA - TA)

    def yb(k):
        f = (math.log10(k) - math.log10(K_LO)) / (math.log10(K_HI) - math.log10(K_LO))
        return BB - f * (BB - TB_)

    o = ['<svg viewBox="0 0 %d %d" role="img">' % (W, H),
         '<title>228–66 Ma 到游戏时间的映射</title>',
         '<rect width="%d" height="%d" fill="#faf8f3"/>' % (W, H),
         '<text x="%d" y="30" font-size="15" font-weight="600" fill="%s">'
         '162 Myr → 70.5 分钟：每个时代的游戏时长</text>' % (L, INK),
         '<text x="%d" y="51" font-size="11" fill="%s">'
         '平均 1 秒 = 3.8 万年，但速率跨度 108:1。上图斜率越平、下图线越低 = 玩家停得越久；虚线是匀速参考。'
         '</text>' % (L, MID)]

    # ── 面板 A：累积曲线 ─────────────────────────────────────────
    for ma in range(70, 231, 20):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s"/>'
                 % (L, ya(ma), R, ya(ma), FAINT))
        o.append('<text x="%d" y="%.1f" font-size="10" fill="%s" '
                 'text-anchor="end">%d</text>' % (L - 8, ya(ma) + 3.5, MID, ma))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="%s" '
             'transform="rotate(-90 %d %d)" text-anchor="middle">地质时间 Ma</text>'
             % (L - 38, (TA + BA) / 2, MID, L - 38, (TA + BA) / 2))

    # 匀速参考线（画在曲线下面，免得盖住）
    o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" '
             'stroke-width="1.1" stroke-dasharray="5 4"/>'
             % (x(0), ya(MA_HI), x(total), ya(MA_LO), MID))

    # 曲线：段表 17 个拐点
    pts = []
    for t0, t1, hi, lo, _k, _n, _w in rows:
        if not pts:
            pts.append((x(t0), ya(hi)))
        pts.append((x(t1), ya(lo)))
    o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.2" '
             'stroke-linejoin="round"/>'
             % (' '.join('%.1f,%.1f' % p for p in pts), INK))

    # 快段（≥55 kyr/s）重描成浅蓝，一眼看出「在赶路」
    for r in rows:
        t0, t1, hi, lo, k, _nm, _w = r
        if k >= 55:
            o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" '
                     'stroke="%s" stroke-width="4" stroke-linecap="round"/>'
                     % (x(t0) + 1.5, ya(hi), x(t1) - 1.5, ya(lo), PALE))

    for ma, lab, dy, anc in MARKS:
        r = T.seg_at(ma, rows)
        t = r[0] + (r[2] - ma) / (r[2] - r[3]) * (r[1] - r[0])
        o.append('<circle cx="%.1f" cy="%.1f" r="3.6" fill="%s"/>'
                 % (x(t), ya(ma), RED))
        o.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s" '
                 'text-anchor="%s">%s</text>'
                 % (x(t) + (4 if anc == 'start' else 0), ya(ma) + dy,
                    RED, anc, lab))

    o.append('<text x="%d" y="%d" font-size="10.5" fill="%s">'
             '浅蓝段 = 一次赶过 24–27 Myr；黑色段 = 停下来看的地方。'
             '横轴 0–70 分钟，一节 10 分钟。</text>'
             % (L, BA + 40, MID))

    # ── 面板 B：速率剖面 ─────────────────────────────────────────
    for k in (1, 3, 10, 30, 100):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s"/>'
                 % (L, yb(k), R, yb(k), FAINT))
        o.append('<text x="%d" y="%.1f" font-size="10" fill="%s" '
                 'text-anchor="end">%g</text>' % (L - 8, yb(k) + 3.5, MID, k))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="%s" '
             'transform="rotate(-90 %d %d)" text-anchor="middle">'
             'kyr / 秒（对数）</text>' % (L - 38, (TB_ + BB) / 2, MID,
                                          L - 38, (TB_ + BB) / 2))

    o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" '
             'stroke-dasharray="4 3"/>' % (L, yb(avg), R, yb(avg), GREEN))
    o.append('<text x="%d" y="%.1f" font-size="10" fill="%s" '
             'text-anchor="end">平均 38.3</text>' % (R, yb(avg) - 5, GREEN))

    for r in rows:
        t0, t1, _hi, _lo, k, nm, _w = r
        c = RED if k <= 10 else (INK if k <= 30 else PALE)
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" '
                 'stroke-width="%s"/>'
                 % (x(t0) + 1, yb(k), x(t1) - 1, yb(k), c,
                    3.4 if k <= 10 else 2.4))
        lab = SEGLAB.get('%g' % r[2])
        if lab:
            o.append('<text x="%.1f" y="%.1f" font-size="9" fill="%s" '
                     'text-anchor="middle">%s</text>'
                     % ((x(t0) + x(t1)) / 2, yb(k) + 13, MID, lab))

    # 横轴（分钟）
    for m in range(0, 71, 10):
        t = m * 60.0
        if t > total:
            break
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s"/>'
                 % (x(t), BB, x(t), BB + 5, MID))
        o.append('<text x="%.1f" y="%d" font-size="10" fill="%s" '
                 'text-anchor="middle">%d</text>' % (x(t), BB + 18, MID, m))
    o.append('<text x="%.1f" y="%d" font-size="10.5" fill="%s" '
             'text-anchor="middle">游戏分钟</text>' % ((L + R) / 2, BB + 38, MID))

    o.append('</svg>')
    out = os.path.join(ROOT, 'docs', 'time-budget.html')
    html = ('<!doctype html><meta charset="utf-8">'
            '<title>时间预算 · 228–66 Ma</title>'
            '<style>body{margin:0;background:#f2eee4;padding:14px;'
            'font-family:system-ui,"Segoe UI",sans-serif}'
            '.w{background:#faf8f3;border-radius:12px;padding:6px;'
            'max-width:1080px;margin:0 auto}'
            'svg{width:100%;height:auto;display:block}</style>'
            '<div class="w">' + ''.join(o) + '</div>')
    open(out, 'w', encoding='utf-8').write(html)
    print(out)


if __name__ == '__main__':
    main()
