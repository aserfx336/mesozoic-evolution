"""时间预算：把 228–66 Ma 映射到玩家的秒。

这个脚本只做一件事：给出一条 `地质时间 → 游戏秒` 的映射，并算出它
在每个时代的实际停留时长。数据来自 data/features_v1.json 的事件表与
tools/ecosystem.py 的切片，不另外编。

为什么不做均匀速率：均匀速率下 1 Myr 的缺氧事件只有 26 秒（见 BASELINE），
玩家还没看清就过去了；而 27 Myr 的平静期有 700 秒，全是空走。
真实地质时间不均匀，玩家的注意力更不均匀——映射要跟注意力走。

段表的每一行都是「一段能被玩家记住的世界」，不是「一段地质时间」。
最右一列写的是为什么给它这个速率，理由要比数字重要。
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

START, END = 228.0, 66.0            # Ma，游戏范围
TOTAL_MYR = START - END             # 162 Myr

# ── 段表 ──────────────────────────────────────────────────────────────
# (ma_hi, ma_lo, kyr_per_s, 名字, 为什么)
# kyr_per_s 是「1 秒游戏时间 = 多少千年地质时间」。数字越大过得越快。
SEGS = [
    (228.0, 201.4, 100, '晚三叠世盘古大陆', '玩家刚落地要学操作，不能太快；但世界是熟的，也不用慢'),
    (201.4, 200.0, 8, '三叠纪末大灭绝', '第一次被迫改造：单一大陆的动物群崩掉'),
    (200.0, 183.5, 130, '早侏罗世生物复苏', '空窗期，只有拆解与重建，快走'),
    (183.5, 182.5, 6, '托阿尔期缺氧', '海洋酸化，第二次冲击；1 Myr 要给足'),
    (182.5, 168.0, 45, '早—中侏罗世', '过渡'),
    (168.0, 152.0, 28, '燕辽生物群—莫里森组', '生物群最密的一段：道虎沟、燕辽、Morrison'),
    (152.0, 145.0, 18, '晚侏罗世', '索伦霍芬、基默里奇、珀贝克三个盆地都在这 7 Myr'),
    (145.0, 144.0, 8, '侏罗纪末转变', '降温海退的中等冲击，1 Myr 给足'),
    (144.0, 132.0, 45, '早白垩世早期', '过渡'),
    (132.0, 125.0, 25, '威尔登群沉积期', '欧洲群岛与煤，岸向第一次有用'),
    (125.0, 112.0, 60, '阿普特期盐盆', '13 Myr 太长，玩家在里面能做的事有限，只给中速'),
    (112.0, 100.0, 70, '阿尔布期被子植物辐射', '快'),
    (100.0, 94.5, 22, '森诺曼期温室极盛', '被子植物辐射、印度分离'),
    (94.5, 93.5, 6, '森诺曼—土伦缺氧', '第三次冲击'),
    (93.5, 72.0, 60, '晚白垩世', '快走，但海道扩张要看得到'),
    (72.0, 66.3, 25, '马斯特里赫特期', '恐龙最后的日子，慢下来'),
    (66.3, 66.0, 1.2, 'K–Pg 撞击', '终点高潮，300 kyr 给 4 分钟'),
]

# 参考：如果整段用同一个速率
BASELINE = [(3600.0, '60 分钟'), (4200.0, '70 分钟'), (5400.0, '90 分钟')]


def build():
    """返回 [(t_start, t_end, ma_hi, ma_lo, kyr, name, why)]，游戏秒累积。"""
    out = []
    t = 0.0
    for ma_hi, ma_lo, kyr, name, why in SEGS:
        myr = ma_hi - ma_lo
        sec = myr * 1000.0 / kyr
        out.append((t, t + sec, ma_hi, ma_lo, kyr, name, why))
        t += sec
    return out, t


def seg_at(ma, rows=None):
    rows = rows or build()[0]
    for r in rows:
        if r[3] <= ma <= r[2]:
            return r
    return rows[0] if ma > rows[0][2] else rows[-1]


def ma_at(t, rows=None):
    """游戏秒 → 地质时间。分段线性，段内匀速。"""
    rows = rows or build()[0]
    if t <= 0:
        return rows[0][2]
    for t0, t1, ma_hi, ma_lo, _, _, _ in rows:
        if t <= t1:
            f = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
            return ma_hi - f * (ma_hi - ma_lo)
    return rows[-1][3]


def report():
    rows, total = build()
    print('228–66 Ma（%.0f Myr）→ %.0f 秒 = %.1f 分钟'
          % (TOTAL_MYR, total, total / 60.0))
    print('平均 1 秒 = %.1f 千年；速率跨度 %.1f:1（最慢 %.1f → 最快 %d kyr/s）'
          % (TOTAL_MYR * 1000.0 / total,
             max(r[4] for r in rows) / min(r[4] for r in rows),
             min(r[4] for r in rows), max(r[4] for r in rows)))
    print()
    print('%-22s %6s %6s %8s %7s  %s'
          % ('段', 'Myr', 'kyr/s', '秒', '累计', '1 秒 ='))
    print('-' * 92)
    for t0, t1, hi, lo, kyr, name, why in rows:
        print('%-22s %6.1f %6.0f %8.1f %7.1f  %s'
              % ('%g–%g' % (hi, lo), hi - lo, kyr, t1 - t0, t1,
                 '%g 年' % (kyr * 1000)))
    print('-' * 92)
    print('%-22s %6.1f %6s %8.1f' % ('合计', TOTAL_MYR, '', total))

    print()
    print('若整段匀速（用来对比）：')
    for sec, label in BASELINE:
        print('  %-8s → %.1f kyr/s；1 Myr 只占 %.0f 秒；本方案里 1 Myr 事件占 %s 秒'
              % (label, TOTAL_MYR * 1000.0 / sec, sec / TOTAL_MYR,
                 '–'.join('%d' % (1000.0 / r[4]) for r in rows[1:2])))

    print()
    print('切片（11 片）在游戏里的位置：')
    import ecosystem as E
    for s in E.SLICES:
        r = seg_at(s.ma)
        t = r[0] + (r[2] - s.ma) / (r[2] - r[3]) * (r[1] - r[0])
        print('  %3d Ma → %6.1f s（%4.1f 分）  %s'
              % (s.ma, t, t / 60.0, r[5]))

    print()
    print('每个纪的时长（游戏秒 / 分钟）：')
    PERIOD = [(228, 201.4, '三叠纪'), (201.4, 145, '侏罗纪'),
              (145, 66, '白垩纪')]
    for hi, lo, nm in PERIOD:
        a = seg_at(hi)
        b = seg_at(lo)
        ta = a[0] + (a[2] - hi) / (a[2] - a[3]) * (a[1] - a[0])
        tb = b[0] + (b[2] - lo) / (b[2] - b[3]) * (b[1] - b[0])
        print('  %-6s %5.0f Myr（占地质时间 %4.1f%%）→ %5.0f 秒 = %4.1f 分'
              '（占游戏时间 %4.1f%%）'
              % (nm, hi - lo, 100 * (hi - lo) / TOTAL_MYR, tb - ta,
                 (tb - ta) / 60.0, 100 * (tb - ta) / total))
    return rows, total


if __name__ == '__main__':
    report()
