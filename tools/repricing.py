"""重定价：把 105 个节点的 EP 重写一遍。

约束来自你的两条决定：
  · 不加时间闸（虚构世界，不认化石首现）
  · 但要用**价格**去近似时间——晚出现的类群贵，玩家得攒到那个时代

所以定价的自变量是「推定首现」`first`，不是 tier。tier 与时间无关
（T1 跨 101 Myr），拿它定价等于没定价。

三个可调参数：
  K       斜率：每早 1 Myr 便宜多少 EP
  T_TOTAL 一局产出多少 EP（决定玩家能买多少个节点）
  START   开局 EP（= 基干兽脚类三件套）

体型档（壮硕化、小型化 I–V、巨型化……）**不动**——那套已经有物理定价
（massStep 按 |Δln M| 算），和特征不是同一个系统。
"""

import functools
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import timebudget as TB          # noqa: E402
from ep_budget import load, FIRST, closure   # noqa: E402

# 体型档：这些的 cost 不动
MASS = {'壮硕化', '中型化', '大型化', '巨型化', '超巨型化', '半吨化',
        '巨型头骨', '小头', '轻度小型化',
        '小型化 I', '小型化 II', '小型化 III', '小型化 IV', '小型化 V'}

# 生态/行为/形态开关（无 own）。它们没有首现时间，按 tier 定价。
ECO_BY_TIER = {1: 7, 2: 8, 3: 9, 4: 11, 5: 12, 6: 13, 7: 16, 8: 17, 9: 19, 10: 20}

START = 30.0
T_TOTAL = 500.0
TARGET_LAG = 30.0        # 目标：买得起的时间比真实首现晚 30 Myr（≈4 分钟）


def first_of(by, memo=None):
    memo = {} if memo is None else memo

    def f(i):
        if i in memo:
            return memo[i]
        n = by[i]
        cand = [FIRST[o] for o in (n.get('own') or []) if o in FIRST]
        if cand:
            v = max(cand)          # 数值大 = 更早；多个 own 取最早出现的类群
        else:
            pv = [f(p) for p in n['prev'] if p in by]
            v = max(pv) if pv else 231 - (n['tier'] - 1) * (231 - 80) / 9.0
        memo[i] = v
        return v
    return {i: f(i) for i in by}


def main():
    d, by = load()
    F = first_of(by)
    TOT = TB.build()[1]
    R = (T_TOTAL - START) / TOT

    def t_of(ma):
        r = TB.seg_at(ma)
        return max(0.0, r[0] + (r[2] - ma) / (r[2] - r[3]) * (r[1] - r[0]))

    grp = {}
    for n in d['nodes']:
        for o in (n.get('own') or []):
            grp.setdefault(o, []).append(n['id'])
    have = {g: ma for g, ma in FIRST.items() if g in grp}

    def price(k):
        out = {}
        for n in d['nodes']:
            i = n['id']
            if i in MASS:
                out[i] = n['cost']
            elif n.get('own'):
                out[i] = max(2, int(round(5 + k * (231 - F[i]))))
            else:
                # 无 own 的节点，first 是从前置或 tier 推的，不可靠 → 夹到 5–18
                out[i] = max(5, min(18, int(round(5 + k * (231 - F[i])))))
        return out

    def stats(P):
        lag, rows = [], []
        for g, ma in have.items():
            c = sum(P[i] for i in closure(by, grp[g]))
            need = START + R * t_of(ma)
            tbuy = (c - START) / R if c > START else 0.0
            # 反解：t 使 EP(t)=c → 换成 Ma
            ma_buy = 231.0
            for s in TB.build()[0]:
                t0, t1, hi, lo = s[0], s[1], s[2], s[3]
                if tbuy <= t1:
                    ma_buy = hi - (tbuy - t0) / (t1 - t0) * (hi - lo)
                    break
                ma_buy = lo
            lag.append((ma - ma_buy, g, ma, c, ma_buy))
            rows.append((g, ma, c, ma_buy))
        med = sorted(x[0] for x in lag)[len(lag) // 2]
        return med, lag

    # 扫 K：斜率和「能否还原时间」是一回事，和「能买几个节点」是另一回事。
    # 扫出来给一张表，选平衡点，不硬求某个滞后。
    print('K 扫描（T=%g，开局 %g）：' % (T_TOTAL, START))
    print('%6s %8s %7s %8s' % ('K', '总价', '可买数', '滞后中位'))
    for k in (0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.60):
        Pk = price(k)
        m, _ = stats(Pk)
        tk = sum(Pk.values())
        print('%6.2f %8d %7.0f %8.0f' % (k, tk, T_TOTAL / (tk / len(Pk)), m))
    print()
    K = 0.30
    P = price(K)
    med, lag = stats(P)
    tot = sum(P.values())

    print('斜率 K = %.4f（cost = 5 + K×(231−首现)）' % K)
    print('总价 %d EP（原 1089）；开局 %g，全程产出 %g' % (tot, START, T_TOTAL))
    print('玩家能买 %.0f%% 的树 ≈ %d 个节点（按均价 %.1f）'
          % (100 * T_TOTAL / tot, T_TOTAL / (tot / len(P)), tot / len(P)))
    print('滞后中位 %.0f Myr（目标 %.0f）\n' % (med, TARGET_LAG))

    print('%-14s %5s %6s %8s %8s %6s'
          % ('类群', '首现', '闭包', '买得起', '滞后Myr', '占时可'))
    print('-' * 54)
    for _l, g, ma, c, mb in sorted(lag, key=lambda x: -x[3]):
        print('%-14s %5d %6d %8.0f %8.0f %6.0f%%'
              % (g, ma, c, mb, ma - mb, 100 * c / (START + R * t_of(ma))))
    print('-' * 54)

    print('\n按 tier 的新价区间：')
    for t in range(1, 11):
        sub = [P[n['id']] for n in d['nodes'] if n['tier'] == t]
        print('  T%-2d  %d–%d  （均 %.1f，原均 %.1f）'
              % (t, min(sub), max(sub), sum(sub) / len(sub),
                 sum(n['cost'] for n in d['nodes'] if n['tier'] == t) / len(sub)))

    out = os.path.join(ROOT, 'data', 'ep_price_v1.json')
    json.dump({'k': K, 'start': START, 'total': T_TOTAL,
               'price': P, 'first': {i: round(v, 1) for i, v in F.items()}},
              open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n写入 %s' % out)

    print('\n全表（按首现从老到新）：')
    print('%-14s %3s %5s %5s %5s  %s' % ('节点', 'T', '首现', '原价', '新价', '类群'))
    for n in sorted(d['nodes'], key=lambda x: -F[x['id']]):
        i = n['id']
        print('%-14s %3d %5.0f %5d %5d%s  %s'
              % (i[:14], n['tier'], F[i], n['cost'], P[i],
                 '  ' if P[i] == n['cost'] else ('↑' if P[i] > n['cost'] else '↓'),
                 ','.join(n.get('own') or []) or '—'))
    return P


if __name__ == '__main__':
    main()
