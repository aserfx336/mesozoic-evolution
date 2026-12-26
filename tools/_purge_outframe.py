# -*- coding: utf-8 -*-
"""清掉全部「帧外」物种：生存区间整体早于 228 Ma（帧网格起点）的属。

判据：属级区间的最新端 hi 减去半帧容差 2.5 Myr 仍老于 228 Ma
（即 hi - 2.5 > 228）。这些属在 34 帧里永远不可能进场，留在库里只是死重。

删除范围：TRAITS 行、range_manual 行、ECONICHE 行、以及 biota_catalog 的 taxa 引用。
删掉的原文整行写进 docs/帧外物种存档.md，将来时间轴前推可直接复原。
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import guild_traits as GT
import range_manual as RM
import cn_species as CS

DOC = os.path.join(ROOT, 'docs', '帧外物种存档.md')
CAT = os.path.join(ROOT, 'data', 'biota_catalog.json')


def rng_of(n):
    return CS.RANGE.get(n) or RM.RANGE.get(n)


def main():
    out = []
    for n in GT.TRAITS:
        r = rng_of(n)
        if not r:
            continue
        lo, hi = max(r), min(r)
        if hi - 2.5 > 228.0:
            out.append((n, lo, hi))
    out.sort(key=lambda t: -t[1])
    names = [n for n, _, _ in out]
    print('帧外属', len(names), names)

    gt = io.open(os.path.join(HERE, 'guild_traits.py'), encoding='utf-8').read()
    rm = io.open(os.path.join(HERE, 'range_manual.py'), encoding='utf-8').read()

    kept_gt, removed_gt = [], []
    for line in gt.split('\n'):
        m = re.match(r"^    '([^']+)':", line)
        if m and m.group(1) in names:
            removed_gt.append(line)
            continue
        kept_gt.append(line)

    kept_rm, removed_rm = [], []
    for line in rm.split('\n'):
        m = re.match(r"^    '([^']+)':", line)
        if m and m.group(1) in names:
            removed_rm.append(line)
            continue
        kept_rm.append(line)

    io.open(os.path.join(HERE, 'guild_traits.py'), 'w', encoding='utf-8', newline='\n').write('\n'.join(kept_gt))
    io.open(os.path.join(HERE, 'range_manual.py'), 'w', encoding='utf-8', newline='\n').write('\n'.join(kept_rm))
    print('删 TRAITS 行', len(removed_gt), 'ECONICHE 行', len(removed_gt) - len([l for l in removed_gt if l.strip().startswith("'") and '),  #' in l or l.rstrip().endswith("),")]) )

    cat = json.load(io.open(CAT, encoding='utf-8'))
    hit = 0
    for it in cat['items']:
        tx = it.get('taxa') or []
        keep = [t for t in tx if t not in names]
        hit += len(tx) - len(keep)
        it['taxa'] = keep
    json.dump(cat, io.open(CAT, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print('catalog 引用删除', hit)

    L = ['# 帧外物种存档（2026-11-14）', '',
         '时间轴 228–66 Ma，帧网格间隔 5 Myr。下列属的生存区间整体早于 228 Ma，',
         '在 34 帧里永远不可能进场，已从 `guild_traits.py` / `range_manual.py` /',
         '`biota_catalog.json` 中删除，原文整行存档于此。将来若把时间轴前推到 252 Ma，',
         '把这些行贴回原文件即可复原。', '',
         '| 属 | 中文名 | 生存区间 (Ma) |', '|---|---|---|']
    for n, lo, hi in out:
        L.append('| %s | %s | %.1f–%.1f |' % (n, GT.TRAITS[n][0], lo, hi))
    L += ['', '## TRAITS 原文', '', '```python'] + removed_gt + ['```', '',
          '## range_manual 原文', '', '```python'] + removed_rm + ['```', '']
    io.open(DOC, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    print('存档 →', DOC)


if __name__ == '__main__':
    main()
