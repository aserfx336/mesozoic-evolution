# -*- coding: utf-8 -*-
"""按「PBDB 地层数」给待核的「疑似未解绑」排序。

为什么：低优先那批 100 条查下来，36 条待判里 32 条的全部记录都在**同一个组**——
单产地属的属级区间必然等于组跨度，改不动也不该改。真正值得核的是**跨多个地层**的属：
它们的真实首末现可能超出所挂单元的跨度。

本工具对每条待核属查一次 PBDB occs，统计：
  - 地层数（distinct formation）
  - 每个地层的条数与年代范围
结果写入 data/unbound_localities.json，**可续跑**（已查过的跳过）。

用法：
    python tools/unbound_bylocality.py            # 查完剩下的（可中断后续跑）
    python tools/unbound_bylocality.py --limit 150 --maxsec 480
    python tools/unbound_bylocality.py --report   # 只打印已查结果，按地层数排序
"""
import io
import json
import os
import sys
import time
import collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pbdb  # noqa: E402

LIST = os.path.join(ROOT, 'data', 'unbound_list.json')
REVIEWED = os.path.join(ROOT, 'data', 'range_reviewed.json')
OUT = os.path.join(ROOT, 'data', 'unbound_localities.json')


def load():
    lst = json.load(io.open(LIST, encoding='utf-8'))
    rev = json.load(io.open(REVIEWED, encoding='utf-8'))
    done = {x['genus'] for x in rev.get('reviewed', [])}
    pend = [x for x in lst if x['genus'] not in done]
    seen = {}
    if os.path.exists(OUT):
        for x in json.load(io.open(OUT, encoding='utf-8')):
            seen[x['genus']] = x
    return pend, seen


def query(g):
    recs = pbdb.occs(page=True, base_name=g, show='ident,strat,time', limit=100)
    fms = collections.defaultdict(lambda: [0, 999.0, 0.0])
    for r in recs:
        f = (r.get('sfm') or r.get('sfs') or r.get('sfp') or '?').strip()
        e, l = r.get('eag'), r.get('lag')
        slot = fms[f]
        slot[0] += 1
        if e is not None:
            slot[1] = min(slot[1], e)
            slot[2] = max(slot[2], l)
    out = []
    for f, (n, e, l) in sorted(fms.items(), key=lambda x: -x[1][0]):
        out.append({'fm': f, 'n': n,
                    'lo': None if e == 999.0 else round(e, 1),
                    'hi': None if e == 999.0 else round(l, 1)})
    return len(recs), out


def main():
    if '--report' in sys.argv:
        rows = json.load(io.open(OUT, encoding='utf-8'))
        rows.sort(key=lambda x: (-x['n_form'], -x['n_rec']))
        print('%-24s %-24s %-11s %3s %-6s %s'
              % ('属', '生物群', '库里区间', '地层', '记录', '地层明细'))
        for x in rows:
            top = '; '.join('%s(%d)' % (f['fm'], f['n']) for f in x['loc'][:3])
            print('%-24s %-24s %-11s %3d %-6d %s'
                  % (x['genus'], x['unit'], x['range'], x['n_form'], x['n_rec'], top))
        c = collections.Counter(x['n_form'] for x in rows)
        print('\n地层数分布:', dict(sorted(c.items())))
        return

    args = sys.argv[1:]
    limit = 10 ** 9
    maxsec = 480
    if '--limit' in args:
        limit = int(args[args.index('--limit') + 1])
    if '--maxsec' in args:
        maxsec = float(args[args.index('--maxsec') + 1])

    pend, seen = load()
    todo = [x for x in pend if x['genus'] not in seen]
    print('待核 %d 条，已查 %d 条，本轮最多 %d 条' % (len(pend), len(seen), min(limit, len(todo))))
    t0 = time.time()
    n = 0
    for x in todo:
        if n >= limit or time.time() - t0 > maxsec:
            break
        g = x['genus']
        try:
            nrec, loc = query(g)
        except Exception as e:
            print('  ! %-22s %s' % (g, e))
            continue
        seen[g] = {'genus': g, 'unit': x['unit'], 'range': x['range'],
                   'width': x['width'], 'n_rec': nrec,
                   'n_form': len(loc), 'loc': loc}
        n += 1
        if n % 25 == 0:
            print('  … %d 条，%.0f 秒' % (n, time.time() - t0))
            json.dump(list(seen.values()), io.open(OUT, 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=0)
    json.dump(list(seen.values()), io.open(OUT, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0)
    print('本轮查 %d 条，累计 %d 条 → %s' % (n, len(seen), OUT))


if __name__ == '__main__':
    main()
