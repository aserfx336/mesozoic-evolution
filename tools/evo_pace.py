"""演化速度 vs 玩家操作速度：危机窗口里到底有多少「余地」。

回答两个问题：
  ① 1–1.4 Myr 的危机窗口，生物学上够演化出什么？
  ② 同一个窗口，玩家能做几次决定？

两个答案差得很远，而游戏必须按小的那个来设计。

数据与文献（都在 docs/EVOPACE-v2.125-演化速度.md 里逐条给出）：
  · Gingerich 1983/1993：形态演化速率与观测时间跨度成 −1 次幂标度
    → 100 年与 10 万年观测到的变化量**期望相同**
  · 化石记录最快 10–37 darwins（1000 年窗口，约 3.7% 形态变化）
  · 大灭绝后生态恢复 5–10 Myr（Chen & Benton 2012, Nature Geoscience）
  · 恐龙性成熟 8–18 年（Erickson 等骨组织学）
"""

import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import timebudget as T          # noqa: E402

# 世代长度（年）。三档覆盖这张表里所有玩家可能扮演的支系。
GEN = [('小型（鼩鼱类、早期哺乳形）', 2.0),
       ('中型（小型恐龙、鳄、大型两栖）', 8.0),
       ('大型（兽脚类、蜥脚类）', 15.0)]

# 一次「有意义的决定」要多久：观察 25 s + 选 25 s + 看结果 30 s
CYCLE = 80.0

# 适应所需的世代数（量级）：种内微调几十代，种级差异几千代
NEED_GEN = [('种内微调（体型、比例）', 100),
            ('生理阈值（耐旱、耐寒）', 1000),
            ('种级差异（食性、繁殖）', 5000)]

TOTAL_POINTS = 50               # 全程基因点总数
CRISES = ['201.4–200', '183.5–182.5', '94.5–93.5', '66.3–66']


def table():
    rows, total = T.build()
    print('危机窗口：生物学时间 vs 玩家操作时间')
    print()
    print('%-16s %6s %6s %8s %8s %8s %7s'
          % ('段', 'Myr', '秒', '小型代数', '中型代数', '大型代数', '决策数'))
    print('-' * 76)
    out = []
    for t0, t1, hi, lo, kyr, name, why in rows:
        if kyr > 30:
            continue                     # 只看慢段：那里才谈得上「危机窗口」
        myr = hi - lo
        g = [myr * 1e6 / y for _, y in GEN]
        n = (t1 - t0) / CYCLE
        out.append((name, myr, t1 - t0, g, n))
        print('%-16s %6.1f %6.0f %8.0f %8.0f %8.0f %7.1f'
              % ('%g–%g' % (hi, lo), myr, t1 - t0, g[0], g[1], g[2], n))
    print('-' * 76)
    print('  一个支系在 1 Myr 里过 6.7 万–50 万代；而任何「适应」只需要几十到几千代。')
    print('  **代数从来不是限制。**限制是可用变异与选择压力的方向。')

    print()
    print('同一窗口的两种说法（富余倍数是最慢支系 / 最贵适应的上界，'
          '不是「能连续做几次」）：')
    for name, myr, sec, g, n in out:
        print('  %-16s 生物学：大型支系 %.0f 万代，富余 %.0f×  '
              '玩家：%.1f 次决定'
              % (name, g[2] / 1e4, g[2] / NEED_GEN[2][1], n))

    print()
    print('大灭绝后的恢复（Chen & Benton 2012）：5–10 Myr。')
    print('  危机窗口最长 1.4 Myr → **窗口里不可能「恢复」，只能「挺过」。**')
    print('  恢复发生在后面的快段：200–183.5 是 16.5 Myr / 127 秒，正好是恢复期。')

    print()
    print('基因点：%d 点 / %.0f 秒，均匀基线每 %.0f 秒 1 点'
          % (TOTAL_POINTS, total, total / TOTAL_POINTS))


def plans():
    """三种发放方案。用户担心的是 C——批量一频繁就变成关卡。"""
    rows, total = T.build()

    A = [], TOTAL_POINTS, 0

    # 按灭绝幅度分，不搞平均：Tr-J 是显生宙五大之一（海洋属级 ~80%），
    # T-OAE 与 OAE2 只有 5–10%，K–Pg 是终点（给最后一笔，但玩家已无处可花）。
    B_bumps = [('201.4–200', 8), ('183.5–182.5', 3),
               ('94.5–93.5', 3), ('66.3–66', 2)]
    C_bumps = [('201.4–200', 3), ('183.5–182.5', 3), ('182.5–168', 2),
               ('168–152', 2), ('152–145', 2), ('145–132', 2),
               ('132–125', 2), ('125–112', 2), ('94.5–93.5', 3),
               ('93.5–72', 2), ('72–66.3', 2), ('66.3–66', 3)]

    print()
    print('三种发放方案（总 %d 点）' % TOTAL_POINTS)
    print('%-28s %8s %8s %8s %10s' % ('方案', '均匀点', '批量点', '批量占比', '最小间隔'))
    print('-' * 66)
    for nm, bumps in (('A 纯均匀', []),
                      ('B 均匀 + 4 次大灭绝', B_bumps),
                      ('C 均匀 + 12 段每段一笔', C_bumps)):
        gn = sum(n for _, n in bumps)
        base = TOTAL_POINTS - gn
        gaps = []
        rows, total = T.build()
        t_of = {}
        for t0, t1, hi, lo, k, _n, _w in rows:
            t_of['%g–%g' % (hi, lo)] = (t0 + t1) / 2
        ts = sorted(t_of[b] for b, _ in bumps)
        gaps = [ts[i + 1] - ts[i] for i in range(len(ts) - 1)]
        print('%-28s %8d %8d %7.0f%% %10s'
              % (nm, base, gn, 100.0 * gn / TOTAL_POINTS,
                 '—' if not gaps else '%.1f 分' % (min(gaps) / 60.0)))
    print('-' * 66)
    print('  间隔只是一半。真正让玩家觉得「又到关卡」的是**可预测性**：')
    print('  固定数额的奖励，哪怕 20 分钟一次，第 3 次也会被看穿。')
    print('  B 的数额按灭绝幅度分（8/3/3/2），不是常数；')
    print('  更狠的一条是把数额挂到「玩家自己的存活率」上——那就猜不到了。')
    print('  A 没有节奏，B 有 4 个高度不同的高点，C 是均质的关卡表。')


def chart(path=None):
    """累积点数曲线：三条线。均匀是斜线，批量是台阶。"""
    rows, total = T.build()
    W, H = 1000, 430
    L, R, Tp, B = 70, 960, 70, 350
    INK, MID, FAINT = '#2e2a24', '#8a8172', '#e8e3d8'
    RED, GREEN, BLUE = '#a8503f', '#2f6b4a', '#5d7f8c'

    def x(t):
        return L + t / total * (R - L)

    def y(v):
        return B - v / TOTAL_POINTS * (B - Tp)

    o = ['<svg viewBox="0 0 %d %d" role="img">' % (W, H),
         '<rect width="%d" height="%d" fill="#faf8f3"/>' % (W, H),
         '<text x="%d" y="34" font-size="15" font-weight="600" fill="%s">'
         '三种基因点发放方案：%d 点 / 70 分钟</text>' % (L, INK, TOTAL_POINTS),
         '<text x="%d" y="54" font-size="11" fill="%s">'
         '斜线 = 按游玩时间均匀；台阶 = 危机批量。台阶越密，越像关卡。</text>'
         % (L, MID)]
    for v in range(0, TOTAL_POINTS + 1, 10):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s"/>'
                 % (L, y(v), R, y(v), FAINT))
        o.append('<text x="%d" y="%.1f" font-size="10" fill="%s" '
                 'text-anchor="end">%d</text>' % (L - 8, y(v) + 3.5, MID, v))
    for m in range(0, 71, 10):
        t = m * 60.0
        if t > total:
            break
        o.append('<text x="%.1f" y="%d" font-size="10" fill="%s" '
                 'text-anchor="middle">%d</text>' % (x(t), B + 18, MID, m))
    o.append('<text x="%.1f" y="%d" font-size="10.5" fill="%s" '
             'text-anchor="middle">游戏分钟</text>' % ((L + R) / 2, B + 40, MID))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="%s" '
             'transform="rotate(-90 %d %d)" text-anchor="middle">累积基因点</text>'
             % (L - 40, (Tp + B) / 2, MID, L - 40, (Tp + B) / 2))

    # 三条曲线
    def emit(bumps, color, width, dash=''):
        base = TOTAL_POINTS - sum(n for _, n in bumps)
        tt = [r for r in rows]
        # 均匀分配：每段按时间比例分 base
        pts = [(0.0, 0.0)]
        acc = 0.0
        for t0, t1, hi, lo, kyr, seg, why in tt:
            key = '%g–%g' % (hi, lo)
            hit = sum(n for b, n in bumps if b == key)
            seg_pts = base * (t1 - t0) / total
            # 段内先线性到 t1，中途插入台阶
            if hit:
                tm = t0 + (t1 - t0) * 0.5
                acc += seg_pts * 0.5
                pts.append((tm, acc))
                acc += hit
                pts.append((tm + 0.5, acc))
                acc += seg_pts * 0.5
            else:
                acc += seg_pts
            pts.append((t1, acc))
        o.append('<polyline points="%s" fill="none" stroke="%s" '
                 'stroke-width="%s" stroke-linejoin="round" %s/>'
                 % (' '.join('%.1f,%.1f' % (x(a), y(b)) for a, b in pts),
                    color, width, dash))

    # 按灭绝幅度分，不搞平均：Tr-J 是显生宙五大之一（海洋属级 ~80%），
    # T-OAE 与 OAE2 只有 5–10%，K–Pg 是终点（给最后一笔，但玩家已无处可花）。
    B_bumps = [('201.4–200', 8), ('183.5–182.5', 3),
               ('94.5–93.5', 3), ('66.3–66', 2)]
    C_bumps = [('201.4–200', 3), ('183.5–182.5', 3), ('182.5–168', 2),
               ('168–152', 2), ('152–145', 2), ('145–132', 2),
               ('132–125', 2), ('125–112', 2), ('94.5–93.5', 3),
               ('93.5–72', 2), ('72–66.3', 2), ('66.3–66', 3)]

    emit([], '#c9c2b4', 1.6, 'stroke-dasharray="5 4"')
    emit(B_bumps, GREEN, 2.2)
    emit(C_bumps, RED, 2.2)

    # 图例
    lx, ly = L + 30, Tp + 18
    for i, (c, t, d) in enumerate((('#c9c2b4', 'A 纯均匀（虚线）', ''),
                                   (GREEN, 'B 均匀 + 4 次大灭绝', ''),
                                   (RED, 'C 均匀 + 12 段各一笔', ''))):
        o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" '
                 'stroke-width="2.4"/>' % (lx, ly + i * 20, lx + 26, ly + i * 20, c))
        o.append('<text x="%d" y="%d" font-size="10.5" fill="%s">%s</text>'
                 % (lx + 34, ly + i * 20 + 4, INK, t))
    o.append('</svg>')

    out = path or os.path.join(ROOT, 'docs', 'point-curve.html')
    open(out, 'w', encoding='utf-8').write(
        '<!doctype html><meta charset="utf-8"><title>基因点发放方案</title>'
        '<style>body{margin:0;background:#f2eee4;padding:14px;'
        'font-family:system-ui,"Segoe UI",sans-serif}'
        '.w{background:#faf8f3;border-radius:12px;padding:6px;'
        'max-width:1060px;margin:0 auto}svg{width:100%;height:auto;display:block}'
        '</style><div class="w">' + ''.join(o) + '</div>')
    print(out)


if __name__ == '__main__':
    table()
    plans()
    if '--chart' in sys.argv:
        chart()
