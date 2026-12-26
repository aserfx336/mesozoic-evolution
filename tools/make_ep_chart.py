"""把 EP 曲线与「买得起 vs 真实首现」画在一张图上。"""

import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import timebudget as TB      # noqa: E402
import ep_curve as EC        # noqa: E402

W, H = 1020, 560
INK, MID, FAINT = '#2e2a24', '#8a8172', '#e8e3d8'
GREEN, ORANGE, RED, BLUE = '#2f6b4a', '#b8862f', '#a8503f', '#5d7f8c'
PALE = '#8fadba'

TOT = TB.build()[1]


def main():
    R, _ = EC.rows()
    LINMAX = 470.0

    # 左面板
    LX0, LX1, LY0, LY1 = 62, 470, 96, 400
    # 右面板
    RX0, RX1, RY0, RY1 = 566, 966, 96, 400

    def lx(t):
        return LX0 + t / TOT * (LX1 - LX0)

    def ly(v):
        return LY1 - v / 400.0 * (LY1 - LY0)

    def rx(ma):
        return RX0 + (228 - ma) / 162.0 * (RX1 - RX0)

    def ry(ma):
        return RY1 - (228 - ma) / 162.0 * (RY1 - RY0)

    o = ['<svg viewBox="0 0 %d %d" role="img">' % (W, H),
         '<rect width="%d" height="%d" fill="#faf8f3"/>' % (W, H),
         '<text x="%d" y="30" font-size="15" font-weight="600" fill="%s">'
         '成功度驱动的 EP：越成功来得越快，晚期物种也跟着往后压</text>' % (LX0, INK),
         '<text x="%d" y="50" font-size="11" fill="%s">'
         '左：两种累积曲线。右：各类群「买得起的时间」对不对得上真实首现。'
         '</text>' % (LX0, MID)]

    # ── 左：EP 曲线 ──────────────────────────────────────────────
    for v in range(0, 401, 100):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s"/>'
                 % (LX0, ly(v), LX1, ly(v), FAINT))
        o.append('<text x="%d" y="%.1f" font-size="10" fill="%s" '
                 'text-anchor="end">%d</text>' % (LX0 - 8, ly(v) + 3.5, MID, v))
    for m in range(0, 71, 10):
        t = m * 60.0
        if t > TOT:
            break
        o.append('<text x="%.1f" y="%d" font-size="10" fill="%s" '
                 'text-anchor="middle">%d</text>' % (lx(t), LY1 + 18, MID, m))
    o.append('<text x="%.1f" y="%d" font-size="10.5" fill="%s" '
             'text-anchor="middle">游戏分钟</text>'
             % ((LX0 + LX1) / 2, LY1 + 38, MID))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="%s" '
             'transform="rotate(-90 %d %d)" text-anchor="middle">累积 EP</text>'
             % (LX0 - 40, (LY0 + LY1) / 2, MID, LX0 - 40, (LY0 + LY1) / 2))

    # 线性（v2.127）
    pts = [(lx(t), ly(30 + LINMAX * t / TOT)) for t in range(0, int(TOT) + 1, 40)]
    o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="1.6" '
             'stroke-dasharray="6 4"/>'
             % (' '.join('%.1f,%.1f' % p for p in pts), MID))
    # 超线性
    pts = [(lx(t), ly(EC.ep(t))) for t in range(0, int(TOT) + 1, 40)]
    o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.4" '
             'stroke-linejoin="round"/>'
             % (' '.join('%.1f,%.1f' % p for p in pts), INK))

    # 关键时刻标点
    for ma, lab, dy in ((215, '215', -12), (160, '160', 16), (130, '130', 16),
                        (100, '100', 16), (80, '80', 16)):
        t = EC.t_of_ep(0)
        # 反查：真实首现对应的秒
        for s in TB.build()[0]:
            if s[3] <= ma <= s[2]:
                t = s[0] + (s[2] - ma) / (s[2] - s[3]) * (s[1] - s[0])
                break
        o.append('<circle cx="%.1f" cy="%.1f" r="3" fill="%s"/>'
                 % (lx(t), ly(EC.ep(t)), BLUE))
        o.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="%s" '
                 'text-anchor="middle">%s Ma</text>'
                 % (lx(t), ly(EC.ep(t)) + dy, BLUE, lab))

    o.append('<text x="%d" y="%d" font-size="10.5" fill="%s">'
         '实线：成功度驱动（终值 %.0f）</text>' % (LX0 + 8, LY0 + 4, INK, EC.ep(TOT)))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="%s">'
             '虚线：按时间均匀（终值 500）</text>' % (LX0 + 8, LY0 + 22, MID))
    o.append('<text x="%d" y="%d" font-size="10" fill="%s">'
             '前 30 分钟只拿到 22%%，后 40 分钟 78%%</text>'
             % (LX0 + 120, LY1 + 56, MID))

    # ── 右：买得起 vs 首现 ──────────────────────────────────────
    for v in range(80, 221, 40):
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s"/>'
                 % (rx(v), RY0, rx(v), RY1, FAINT))
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s"/>'
                 % (RX0, ry(v), RX1, ry(v), FAINT))
        o.append('<text x="%.1f" y="%d" font-size="10" fill="%s" '
                 'text-anchor="middle">%d</text>' % (rx(v), RY1 + 18, MID, v))
        o.append('<text x="%d" y="%.1f" font-size="10" fill="%s" '
                 'text-anchor="end">%d</text>' % (RX0 - 8, ry(v) + 3.5, MID, v))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" '
             'stroke-width="1.2" stroke-dasharray="5 4"/>'
             % (rx(228), ry(228), rx(66), ry(66), MID))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="%s" '
             'text-anchor="middle">真实首现 Ma</text>'
             % ((RX0 + RX1) / 2, RY1 + 38, MID))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="%s" '
             'transform="rotate(-90 %d %d)" text-anchor="middle">买得起 Ma</text>'
             % (RX0 - 40, (RY0 + RY1) / 2, MID, RX0 - 40, (RY0 + RY1) / 2))

    for ma, g, c, mb, diff, k in R:
        if abs(diff) <= 15:
            col = GREEN
        elif abs(diff) <= 50:
            col = ORANGE
        else:
            col = RED
        r = 2.0 + min(3.4, c / 90.0)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" '
                 'fill-opacity=".62"/>' % (rx(ma), ry(mb), r, col))

    for g, dx, dy, anc in (('暴龙亚科', -9, 12, 'end'), ('鸟翼类', -9, -8, 'end'),
                           ('阿贝力龙科', 9, 8, 'start')):
        for ma, gg, c, mb, diff, k in R:
            if gg != g:
                continue
            o.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="%s" '
                     'text-anchor="%s">%s</text>'
                     % (rx(ma) + dx, ry(mb) + dy, col_of(diff), anc, g))

    lx2, ly2 = RX0 + 16, RY1 - 50
    for i, (col, t) in enumerate(((GREEN, '差 ≤15 Myr（对上了）'),
                                  (ORANGE, '差 15–50（偏早）'),
                                  (RED, '差 >50（孤立节点）'))):
        o.append('<circle cx="%d" cy="%d" r="4" fill="%s" fill-opacity=".7"/>'
                 % (lx2 + 4, ly2 + i * 18, col))
        o.append('<text x="%d" y="%d" font-size="10" fill="%s">%s</text>'
                 % (lx2 + 14, ly2 + i * 18 + 3.5, MID, t))

    o.append('<text x="%d" y="%d" font-size="10" fill="%s" '
             'text-anchor="middle">点在虚线右侧 = 比真实时间更早买到</text>'
             % ((RX0 + RX1) / 2, RY1 + 56, MID))
    o.append('</svg>')
    out = os.path.join(ROOT, 'docs', 'ep-curve.html')
    open(out, 'w', encoding='utf-8').write(
        '<!doctype html><meta charset="utf-8"><title>EP 获得曲线</title>'
        '<style>body{margin:0;background:#f2eee4;padding:14px;'
        'font-family:system-ui,"Segoe UI",sans-serif}'
        '.w{background:#faf8f3;border-radius:12px;padding:6px;'
        'max-width:1080px;margin:0 auto}svg{width:100%;height:auto;display:block}'
        '</style><div class="w">' + ''.join(o) + '</div>')
    print(out)


def col_of(diff):
    if abs(diff) <= 15:
        return GREEN
    if abs(diff) <= 50:
        return ORANGE
    return RED


if __name__ == '__main__':
    main()
