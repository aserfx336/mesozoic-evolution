# -*- coding: utf-8 -*-
"""核对「疑似未解绑」：属级区间是否照抄了生物群的 ma。

审计报告第六节列出 N 条「属区间与该属所挂生物群的 ma 逐位相同」。
本工具对每一条做三件事：

  1. 读该属在 PBDB 的**全球首末现**（eag/lag，全部记录），给上下界作外部证据；
  2. 读该属在 PBDB 的**记录数与地层数**——只有一条记录、一个地层，说明「巧合」是真的；
  3. 分三类：
       一致   —— PBDB 全球区间与库里一致（±2 Myr 内）→ 属确实只产于该组，判真巧合
       更宽   —— PBDB 全球区间明显更宽 → 库里写窄了，要改
       更窄   —— PBDB 全球区间明显更窄 → 库里写宽了（多半照抄了单元跨度），要改
       无记录 —— PBDB 查不到，无法外部核证，只能回原始描述查

用法：
    python tools/check_unbound.py            # 全部高优先（宽窗 > 10 Myr）
    python tools/check_unbound.py 0 50       # 分批：第 0 条起、取 50 条
    python tools/check_unbound.py --all      # 含低优先级
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pbdb  # noqa: E402
import range_manual as RM  # noqa: E402
import cn_species as CS  # noqa: E402

REPORT = os.path.join(ROOT, 'docs', '物种缺口报告.md')
PAD = 2.0


def parse_report():
    # 优先读审计导出的全量 JSON（报告里低优先只印前 60 条，凑不齐批次）
    j = os.path.join(ROOT, 'data', 'unbound_list.json')
    if os.path.exists(j):
        import json as _json
        d = _json.load(io.open(j, encoding='utf-8'))
        hi = [(x['genus'], x['unit'], tuple(x['range']), x['width'])
              for x in d if x['width'] > 10]
        lo = [(x['genus'], x['unit'], tuple(x['range']), x['width'])
              for x in d if x['width'] <= 10]
        hi.sort(key=lambda x: -x[3])
        return hi, lo
    txt = io.open(REPORT, encoding='utf-8').read()
    i = txt.find('## 六、属区间与所挂生物群 ma 完全一致')
    if i < 0:
        raise SystemExit('报告里没有第六节，先跑 species_audit.py')
    j = txt.find('\n## 七、', i)
    sec = txt[i:j] if j > i else txt[i:]
    hi, lo = [], []
    for line in sec.split('\n'):
        if not line.startswith('| ') or '---' in line:
            continue
        parts = [p.strip() for p in line.strip('|').split('|')]
        if parts and parts[0] == '属':
            continue
        # 两张表的列数不同，且第六节后来又加了「核对」列：
        #   高优先 | 属 | 生物群 | 相同区间 | 窗口宽度 | 核对 |
        #   低优先 | 属 | 生物群 | 相同区间 | 核对 |
        # 靠「第 4 列有没有数字」区分，别靠列数。
        if len(parts) >= 3:
            rg = re.findall(r'-?\d+\.?\d*', parts[2])
            if len(rg) != 2:
                continue
            rng = (float(rg[0]), float(rg[1]))
            w = re.findall(r'-?\d+\.?\d*', parts[3]) if len(parts) > 3 else []
            if w:
                hi.append((parts[0], parts[1], rng, float(w[0])))
            else:
                lo.append((parts[0], parts[1], rng, 0.0))
    return hi, lo


def want(name):
    v = RM.RANGE.get(name)
    if v is None:
        v = CS.RANGE.get(name)
    return tuple(v) if v else None


def main():
    args = [a for a in sys.argv[1:]]
    use_all = '--all' in args
    nums = [a for a in args if not a.startswith('--')]
    hi, lo = parse_report()
    rows = hi + lo if use_all else hi
    start = int(nums[0]) if len(nums) > 0 else 0
    n = int(nums[1]) if len(nums) > 1 else len(rows)
    rows = rows[start:start + n]

    print('待核 %d 条（高优先 %d / 低优先 %d），本条带取 %d–%d'
          % (len(hi + lo), len(hi), len(lo), start, start + len(rows) - 1))
    out = []
    for g, unit, rg, width in rows:
        cur = want(g)
        try:
            eag, lag, cnt = pbdb.range_of(g)
        except Exception:
            eag = lag = cnt = None
        if eag is None or not cnt:
            verdict = '无记录'
        else:
            # PBDB 全球区间 vs 库里区间
            d_lo = cur[0] - eag      # 库里上界（较老）比 PBDB 小 = 库里写窄了
            d_hi = lag - cur[1]      # PBDB 下界（较新）比库里大 = 库里写窄了
            wider = (d_lo > PAD) or (d_hi > PAD)
            narrower = (eag - cur[0] > PAD) and (cur[1] - lag > PAD)
            if wider:
                verdict = '更宽'
            elif narrower:
                verdict = '更窄'
            else:
                verdict = '一致'
        out.append((g, unit, cur, width, (eag, lag, cnt), verdict))

    print('\n%-22s %-20s %-14s %8s %-20s %s' %
          ('属', '生物群', '库里区间', '窗宽', 'PBDB 全球(记录)', '判定'))
    stat = {}
    for g, unit, cur, width, pb, verdict in out:
        rgs = '%g–%g' % cur
        pbs = '%g–%g(%d)' % (pb[0], pb[1], pb[2]) if pb[0] is not None else '—'
        if pb[0] is None:
            pbs = '—'
        print('%-22s %-20s %-14s %6g Myr %-20s %s' % (g, unit, rgs, width, pbs, verdict))
        stat[verdict] = stat.get(verdict, 0) + 1
    print('\n汇总:', '  '.join('%s %d' % (k, v) for k, v in sorted(stat.items())))


if __name__ == '__main__':
    main()
