# -*- coding: utf-8 -*-
"""无主地归属校验：只读 `region_map_v1.json`，不信 `make_region_map` 的断言。

查三件事，任一条不过就 FAIL：

  ① **没有漏的**：每一帧、每一个画出来的无主地单元（`k = void|coast`）都有
     `terr`，且这个 id 在 17 个地体里。图上"还有一块没颜色"就是这一条没过。
  ② **一条轨道一个地体**：同一个 `tk`（轨道号）在 34 帧里出现过的每一块，
     地体必须完全一致——这是"早期判一次、整段沿用"的字面意思。
  ③ **判的帧不晚于它出现的帧**：`own_ma >= 本帧 ma`（时间是倒着走的：ma 大
     是早）。判在未来的位置，说明轨道接错了。

剩下一项只报不断（`own_share`）：赢家是按**贴着它的面积比例**选的，不是按
"谁最近"——所以"次近的比赢家还近"是正常的（一块地大半贴着欧洲、最近的一角
挨着非洲），拿它当错会误报。真正该看的是赢家占了多少；低于 60% 的逐条列出来
给人自己看，不代替人判断。
"""
import json
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.path.join(ROOT, 'data', 'region_map_v1.json')
REG = os.path.join(ROOT, 'data', 'regions_v1.json')


def main(argv):
    verbose = '-v' in argv
    sys.stdout.reconfigure(encoding='utf-8')
    d = json.load(open(MAP, encoding='utf-8'))
    terr_ids = set(d['terr'].keys())
    frames = d['frames']
    print('帧 %d（%d–%d Ma）｜地体 %d 个｜归属轨道 %d 条'
          % (len(frames), frames[0]['ma'], frames[-1]['ma'],
             len(terr_ids), len(d.get('own') or [])))

    bad = []
    n_unit = 0
    per_t = Counter()
    by_tk = defaultdict(set)
    weak = []
    kms = []
    for fr in frames:
        ma = fr['ma']
        for U in fr['units']:
            if U['k'] not in ('void', 'coast'):
                continue
            n_unit += 1
            t = U.get('terr')
            if not t:
                bad.append('%d Ma %s 没有地体' % (ma, U['id']))
                continue
            if t not in terr_ids:
                bad.append('%d Ma %s 的地体 %s 不在表里' % (ma, U['id'], t))
                continue
            per_t[t] += 1
            if U.get('tk'):
                by_tk[U['tk']].add(t)
            if U.get('own_ma') is not None and U['own_ma'] < ma:
                bad.append('%d Ma %s 判在 %d Ma（比它出现的还晚）'
                           % (ma, U['id'], U['own_ma']))
            if (U.get('own_share') or 0) < 0.6:
                weak.append(U)
            if U.get('own_km') is not None:
                kms.append(U['own_km'])

    print('单元：%d 个（void + coast）｜判过的 %d 个'
          % (n_unit, n_unit - len([x for x in bad if '没有地体' in x])))
    for t, n in per_t.most_common():
        print('   %-8s %s  %d' % (t, d['terr'].get(t, ''), n))

    flip = {k: v for k, v in by_tk.items() if len(v) > 1}
    print('\n① 都有地体：%s' % ('✓' if not bad else '✗ %d 条' % len(bad)))
    for x in bad[:10]:
        print('   ✗', x)
    print('② 一条轨道一个地体：%s（%d 条轨道）'
          % ('✓' if not flip else '✗ %d 条来回跳' % len(flip), len(by_tk)))
    for k, v in list(flip.items())[:5]:
        print('   ✗', k, sorted(v))
    kms.sort()
    n = len(kms) or 1
    print('   到赢家陆地的距离：中位 %d km，90 分位 %d km，最远 %d km'
          % (kms[n // 2], kms[int(n * 0.9)], kms[-1]))
    print('④ 多数票 <60%% 的（跨地体的缝，共 %d 个单元）' % len(weak))
    if verbose:
        for U in weak[:20]:
            print('   · %s %-6s %d%% 次近 %s %d%%'
                  % (U['id'], U['terr'], round((U.get('own_share') or 0) * 100),
                     U.get('own_alt'), round((U.get('own_alt_share') or 0) * 100)))

    ok = not bad and not flip
    print('\n%s' % ('通过：图上没有一块地是"无主"的' if ok
                    else '有不过的项，见上'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
