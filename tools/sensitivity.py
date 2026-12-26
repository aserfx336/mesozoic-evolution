# -*- coding: utf-8 -*-
"""参数敏感性扫描：命中率是靠机制挣来的，还是被拧出来的？

v2.109 把岩石记录对账从 65.0% 抬到 82.5%。一次抬 17.5 个点，最该问的问题
不是「为什么抬」，是「这个分数有多脆」——如果某个参数动 10% 分数就塌，
那 82.5% 只是把一个数字拧到了记录上。

做法：每个旋钮单独扫 −20%…+20%，再看全体同时随机扰动 ±15% 的分布。
一条记录都不改，一个门槛都不动，只动连续参数。

输出的三个数比命中率本身有用：
  min   最坏情况。低于 0.60 就说明这一版站在刀刃上。
  spread 极差。窄 = 机制稳；宽 = 分数是参数的函数。
  top    哪个旋钮最承重。它也是下一步最该去实测的那个量。
"""
import copy
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ecosystem as E
import proxies as P

FRACS = (0.80, 0.90, 1.00, 1.10, 1.20)

_SNAP = None


def _snapshot():
    global _SNAP
    _SNAP = {'CST': dict(E.CST), 'SEA_SRC': dict(E.SEA_SRC),
             'HYDRO': copy.deepcopy(E.HYDRO)}


def _restore():
    E.CST.clear()
    E.CST.update(_SNAP['CST'])
    E.SEA_SRC.clear()
    E.SEA_SRC.update(_SNAP['SEA_SRC'])
    E.HYDRO.clear()
    E.HYDRO.update(copy.deepcopy(_SNAP['HYDRO']))


def _scale_hydro(idx, f, lo=0.0, hi=1.0):
    """乘 HYDRO 的某一个分量：1 = 破碎度，2 = 海岸山脉高度。"""
    for tid in list(E.HYDRO):
        shelf, series = E.HYDRO[tid]
        out = []
        for sea, dis, bar in series:
            if idx == 1:
                dis = min(hi, max(lo, dis * f))
                bar = min(6000.0, max(0.0, bar * f))
            else:
                bar = min(6000.0, max(0.0, bar * f))
            out.append((sea, dis, bar))
        E.HYDRO[tid] = (shelf, out)


KNOBS = [
    ('季风增益 monGain', lambda f: E.CST.update(monGain=_SNAP['CST']['monGain'] * f)),
    ('特提斯水汽源 tethys', lambda f: E.SEA_SRC.update(tethys=_SNAP['SEA_SRC']['tethys'] * f)),
    ('陆表海破碎 epeirK', lambda f: E.CST.update(epeirK=_SNAP['CST']['epeirK'] * f)),
    ('山脉拦截 barrierK', lambda f: E.CST.update(barrierK=_SNAP['CST']['barrierK'] / f)),
    ('温度大陆性 ampK', lambda f: E.CST.update(ampK=_SNAP['CST']['ampK'] * f)),
    ('地体破碎度 dissect', lambda f: _scale_hydro(1, f)),
    ('海岸山脉高度 barrier', lambda f: _scale_hydro(2, f)),
    ('季风带宽度 monBelt', lambda f: E.CST.update(monBelt=_SNAP['CST']['monBelt'] * f)),
    # ── v2.110 新增的四个 ────────────────────────────────────────
    ('雨影恢复尺度 leeRecover', lambda f: E.CST.update(leeRecover=_SNAP['CST']['leeRecover'] * f)),
    ('雨影上限 shadowMax', lambda f: E.CST.update(shadowMax=min(0.95, _SNAP['CST']['shadowMax'] * f))),
    ('冬雨集中度 winterAmp', lambda f: E.CST.update(winterAmp=min(0.85, _SNAP['CST']['winterAmp'] * f))),
    ('季风到达门槛 reachGate', lambda f: E.CST.update(reachGate=_SNAP['CST']['reachGate'] * f)),
    ('内陆度尺度 inlandScale', lambda f: E.CST.update(inlandScale=_SNAP['CST']['inlandScale'] * f)),
]


def recall():
    return P.score(verbose=False)['recall']


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    _snapshot()
    base = recall()
    print('\n' + '═' * 78)
    print('参数敏感性扫描：基准命中率 %.1f%%（一次调用约 0.02 s）' % (100 * base))
    print('%-22s %s' % ('旋钮', ''.join('%8s' % ('%+.0f%%' % (100 * (f - 1)))
                                        for f in FRACS)))
    print('─' * 78)

    rows = []
    for name, setter in KNOBS:
        vals = []
        for f in FRACS:
            setter(f)
            vals.append(recall())
            _restore()
        rows.append((name, vals))
        print('%-22s %s' % (name, ''.join('%7.1f%%' % (100 * v) for v in vals)))

    print('─' * 78)
    print('单旋钮极差（五个档位里的最大减最小，单位：命中率百分点）')
    for name, vals in rows:
        print('  %-22s %.1f → %.1f（极差 %.1f）'
              % (name, 100 * min(vals), 100 * max(vals),
                 100 * (max(vals) - min(vals))))

    # 七个旋钮里六个对命中率毫无影响——这不是好消息，得说清楚：
    # 记录集里没有这几个量的判据，所以对账检验不到它们。它们只能靠
    # 另一半（格局检验、以及物理量级）来约束。
    flat = [n for n, v in rows if max(v) - min(v) < 1e-9]
    print('\n  对命中率完全无影响的旋钮 %d / %d：%s'
          % (len(flat), len(rows), '、'.join(n.split()[0] for n in flat)))
    print('  这只是说**记录集分辨不了它们**，不是说它们不重要——'
          '它们由格局检验和物理量级约束。')

    # 唯一有感应的旋钮：是哪条记录在动
    base_v = {r.name: tuple(sorted(o['verdict'].items()))
              for r, o in [(o['rec'], o) for o in P.score(verbose=False)['rows']]}
    for name, setter in KNOBS:
        for f in (0.80, 1.20):
            setter(f)
            now = {o['rec'].name: tuple(sorted(o['verdict'].items()))
                   for o in P.score(verbose=False)['rows']}
            _restore()
            diff = [k for k in now if now[k] != base_v.get(k)]
            if diff:
                print('  %s ×%.1f 改判：%s' % (name.split()[0], f, '、'.join(diff)))

    # 全体同时抖动：如果 82.5% 是拧出来的，这里会散得很开
    random.seed(109)
    draws = []
    stable = {r.name: 0 for r in P.RECORDS}
    for _ in range(300):
        for name, setter in KNOBS:
            setter(random.uniform(0.85, 1.15))
        res = P.score(verbose=False)
        draws.append(res['recall'])
        for o in res['rows']:
            if tuple(sorted(o['verdict'].items())) == base_v.get(o['rec'].name):
                stable[o['rec'].name] += 1
        _restore()
    draws.sort()
    n = len(draws)
    print('\n' + '═' * 78)
    print('%d 旋钮同时随机 ±15%%，300 次' % len(KNOBS))
    print('  中位 %.1f%%   最差 %.1f%%   最好 %.1f%%'
          % (100 * draws[n // 2], 100 * draws[0], 100 * draws[-1]))
    print('  落在基准 ±7.5 个点内的次数 %d / 300；低于 60%% 的次数 %d / 300'
          % (sum(1 for d in draws if abs(d - base) <= 0.075),
             sum(1 for d in draws if d < 0.60)))
    print('  5%% 分位 %.1f%%   95%% 分位 %.1f%%'
          % (100 * draws[n // 20], 100 * draws[-n // 20]))

    # 逐条稳定性：判定在多少次扰动里没变。100% 的是「稳的命中/失手」，
    # 90–99% 的是「卡在刀刃上」——它们在报告里不能跟 100% 的算一回事。
    knife = sorted(((v, k) for k, v in stable.items() if v < 300), reverse=True)
    print('\n  逐条稳定性（300 次扰动里判定不变的次数）')
    if not knife:
        print('    全部 21 条都 300/300。')
    for v, k in knife:
        print('    %-22s %3d/300  ← 卡在判定线上' % (k[:22], v))
    _restore()


if __name__ == '__main__':
    main()
