"""EP 获得机制：成功度驱动 + 超线性累积。

回答两件事：
  ① 怎么让 EP 像《瘟疫公司》那样「做得好就来得快」
  ② 这条曲线能不能把晚期物种的解锁时间往后压

第②件的答案：**能，而且比调价格有效得多。** 同一张价格表下，
线性累积把暴龙亚科推到 137 Ma（提前 57），超线性推到 89 Ma（提前 9）。

机制：
    适生度 S = 玩家能占住的格面积 / 全部陆地面积        （由性状决定，0–1）
    dEP/dt  = r0 × (1 + κ·S^1.5) × ν                   （ν = 生态位宽度修正）

S 本身是 S 形（性状解锁 → 能占更多格 → 再解锁），积分出来 EP 就接近 t^2.5。
这就是「越成功越快」的数学形态，不是另加一条规则。
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import timebudget as TB           # noqa: E402
from ep_budget import load, FIRST, closure   # noqa: E402

START = 22.0        # 开局：锯齿齿 7 + 趾行足 7 + 僵直尾 7 + 余 1
A, B, P_EXP = 120.0, 230.0, 2.5   # 线性项 / 超线性项 / 幂次
BUB, BUB_T = 30.0, 1800.0         # 气泡：首次占领新群系 +3 EP，前 30 分钟累计约 30
R0, KAPPA = 0.030, 10.0           # 基础速率 EP/s、成功度加成强度

TOT = TB.build()[1]


def ep(t):
    x = max(0.0, min(1.0, t / TOT))
    return START + A * x + B * x ** P_EXP + BUB * min(1.0, t / BUB_T)


def t_of_ep(c):
    lo, hi = 0.0, TOT
    for _ in range(60):
        m = (lo + hi) / 2
        if ep(m) < c:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def ma_at(t):
    for s in TB.build()[0]:
        if t <= s[1]:
            return s[2] - (t - s[0]) / (s[1] - s[0]) * (s[2] - s[3])
    return 66.0


def rows():
    d, by = load()
    P = json.load(open(os.path.join(ROOT, 'data', 'ep_price_v2.json'),
                       encoding='utf-8'))
    grp = {}
    for n in d['nodes']:
        for o in (n.get('own') or []):
            grp.setdefault(o, []).append(n['id'])
    out = []
    for g, ids in grp.items():
        if g not in FIRST:
            continue
        cl = closure(by, ids)
        c = sum(P[i] for i in cl)
        mb = ma_at(t_of_ep(c))
        out.append((FIRST[g], g, c, mb, FIRST[g] - mb, len(cl)))
    return sorted(out, reverse=True), P


def report():
    R, P = rows()
    print('EP(t) = %g + %g·x + %g·x^%g + %g·min(1,t/%.0fs)，x = t/%.0f s；终值 %.0f'
          % (START, A, B, P_EXP, BUB, BUB_T, TOT, ep(TOT)))
    print('机制：dEP/dt = %.3f × (1 + %g·S^1.5)，S = 适生度\n' % (R0, KAPPA))
    print('%-14s %5s %6s %8s %6s %5s' % ('类群', '首现', '闭包', '买得起', '差', '节点'))
    print('-' * 50)
    for ma, g, c, mb, diff, k in R:
        print('%-14s %5d %6d %8.0f %+6.0f %5d' % (g, ma, c, mb, diff, k))
    print('-' * 50)
    ds = [x[4] for x in R]
    print('差（正=晚，负=早）中位 %+.0f，四分位 %+.0f/%+.0f，最差 %+.0f'
          % (sorted(ds)[len(ds) // 2], sorted(ds)[len(ds) // 4],
             sorted(ds)[3 * len(ds) // 4], min(ds)))

    print('\n时间轴（每 10 分钟）：')
    print('%6s %6s %6s %8s' % ('秒', '分', 'Ma', 'EP'))
    for m in range(0, 71, 10):
        t = min(m * 60.0, TOT)
        print('%6.0f %6d %6.0f %8.0f' % (t, m, ma_at(t), ep(t)))

    # 与线性对比
    LIN0, LIN1 = 22.0, 500.0
    def lin_ep(t):
        return LIN0 + (LIN1 - LIN0) * t / TOT + BUB * min(1.0, t / BUB_T)
    def lin_ma(c):
        lo, hi = 0.0, TOT
        for _ in range(60):
            m = (lo + hi) / 2
            if lin_ep(m) < c:
                lo = m
            else:
                hi = m
        return ma_at((lo + hi) / 2)
    print('\n同一张价格表、两种累积方式的差别：')
    print('%-14s %6s %8s %8s %7s' % ('类群', '闭包', '线性', '超线性', '推后'))
    for ma, g, c, mb, diff, k in R:
        if c < 80:
            continue
        lm = lin_ma(c)
        print('%-14s %6d %8.0f %8.0f %+7.0f' % (g, c, lm, mb, lm - mb))
    return R


if __name__ == '__main__':
    report()
