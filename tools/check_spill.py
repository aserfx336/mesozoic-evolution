# -*- coding: utf-8 -*-
"""量「中国来源物种出现在北美区」的实例数，以及规模/空区。

用法：python312 tools/check_spill.py [guild_json]

判据：属的**来源产地**（`biota_catalog` 的 `ref` 经纬度）全部落在中国窗口，
而它出现在北美标签的区里。窗口用矩形粗判就够——要抓的是「隔着太平洋的
地方特有属」，不是边界上一个县。
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NA_LABEL = re.compile('北美|西部内陆|科迪勒拉|阿巴拉契亚|湾岸|大平原')
NA_IDS = {'R01', 'R01-b', 'R09', 'R09-b', 'R09-c', 'R09-c-b', 'R09-d', 'R09-e',
          'R09-b-b', 'R09-c-b-b'}


def region_of(c):
    lo, la = (c.get('ref') or [None, None])[:2]
    if lo is None:
        return '?'
    if 73 <= lo <= 135 and 18 <= la <= 54:
        return 'CN'
    if -170 <= lo <= -50 and 10 <= la <= 80:
        return 'NA'
    return 'other'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'data', 'guild_v1.json')
    cat = {c['id']: c for c in json.load(
        io.open(os.path.join(ROOT, 'data', 'biota_catalog.json'), encoding='utf-8'))['items']}
    g = json.load(io.open(p, encoding='utf-8'))

    src = {}
    for c in cat.values():
        for t in (c.get('taxa') or []):
            src.setdefault(t, set()).add(region_of(c))

    tot = 0
    names = set()
    emp = 0
    emp_ma = []
    by_ev = {}
    rows = []
    for f in g['frames']:
        for r in f['regions']:
            if not r['sp']:
                emp += 1
                emp_ma.append(f['ma'])
            is_na = (r['id'] in NA_IDS or
                     bool(NA_LABEL.search(r.get('label') or '')))
            for s in r['sp']:
                tot += 1
                if is_na and src.get(s[0]) == {'CN'}:
                    names.add(s[0])
                    by_ev[s[3]] = by_ev.get(s[3], 0) + 1
                    rows.append((f['ma'], r['id'], s[0], s[3]))
    sp = {s[0] for f in g['frames'] for r in f['regions'] for s in r['sp']}
    na = sum(len(r['sp']) for f in g['frames'] for r in f['regions']
             if r['id'] in NA_IDS)
    print('总节点 %d | 物种 %d | 空区 %d / %d | 北美节点 %d'
          % (tot, len(sp), emp, sum(len(f['regions']) for f in g['frames']), na))
    print('外溢实例 %d（涉及 %d 个属）%s'
          % (len(rows), len(names), by_ev))
    for x in sorted(rows)[:20]:
        print('   %d Ma %-6s %-24s %s' % x)
    return len(rows)


if __name__ == '__main__':
    main()
