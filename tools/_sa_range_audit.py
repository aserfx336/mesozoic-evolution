# -*- coding: utf-8 -*-
"""南美属的 RANGE 与 PBDB 产出记录逐属比对。

判据（只看「库里的区间是否被 PBDB 的产出包住」）：
  OUT    库里区间与 PBDB 产出完全没有重叠  → 真错误，优先修
  NARROW 库里的区间只盖住 PBDB 信封的一小段（<55%）
  WIDE   库里的区间比 PBDB 信封宽 >15 Myr  → 可能是把两个层位并了，也可能库里有 PBDB 没收的记录
  NODATA PBDB 无记录（多为近年新属，按文献写，正常）

输出 data/_sa_range_audit.json，供下一轮逐个核。
"""
import io
import json
import os
import sys

sys.path.insert(0, 'tools')
import pbdb
from guild_traits import TRAITS
from range_manual import RANGE as RR
from cn_species import RANGE as CR

OUT = 'data/_sa_range_audit.json'
if os.path.exists(OUT):
    audit = json.load(io.open(OUT, encoding='utf-8'))
else:
    audit = {}

gen = json.load(io.open('data/_sa_genera.json', encoding='utf-8'))
print('待查 %d 属' % len(gen))

for i, g in enumerate(gen, 1):
    if g in audit:
        continue
    recs = pbdb.occs(page=True, base_name=g, show='time')
    ages = [(r.get('eag'), r.get('lag')) for r in recs
            if r.get('eag') is not None and r.get('lag') is not None
            and r.get('rnk') in (3, 5)]
    audit[g] = {'n': len(ages),
                'eag': max((a for a, _ in ages), default=None),
                'lag': min((b for _, b in ages), default=None)}
    if i % 25 == 0 or i == len(gen):
        io.open(OUT, 'w', encoding='utf-8', newline='\n').write(
            json.dumps(audit, ensure_ascii=False, indent=0))
        print('  %d/%d' % (i, len(gen)), flush=True)

rows = []
for g in gen:
    a = audit.get(g) or {}
    r = RR.get(g) or CR.get(g)
    entry = {'genus': g, 'stored': list(r) if r else None,
             'pbdb': [a.get('eag'), a.get('lag')], 'n': a.get('n', 0)}
    if not r:
        entry['flag'] = 'NORANGE'
    elif not a.get('n'):
        entry['flag'] = 'NODATA'
    else:
        old, new = max(r), min(r)          # RANGE 是 (较老, 较新)
        pe, pl = a['eag'], a['lag']
        ov = min(old, pe) - max(new, pl)   # >0 有重叠
        if ov <= 0:
            entry['flag'] = 'OUT'
            entry['gap'] = round(-ov, 1)
        else:
            wide = (old - new) - (pe - pl)
            cover = (old - new) / max(pe - pl, 1e-9)
            if cover < 0.55:
                entry['flag'] = 'NARROW'
            elif wide > 15:
                entry['flag'] = 'WIDE'
            else:
                entry['flag'] = 'ok'
    rows.append(entry)

io.open('data/_sa_range_audit.json', 'w', encoding='utf-8', newline='\n').write(
    json.dumps(audit, ensure_ascii=False, indent=0))

order = {'OUT': 0, 'NORANGE': 1, 'NARROW': 2, 'WIDE': 3, 'NODATA': 4, 'ok': 5}
rows.sort(key=lambda e: (order[e['flag']], -abs(e.get('gap') or 0)))
for e in rows:
    if e['flag'] == 'ok':
        continue
    print('%-9s %-24s 库 %-16s PBDB %-16s n=%d %s' % (
        e['flag'], e['genus'], e['stored'], e['pbdb'], e['n'],
        ('差 %.1f Myr' % e['gap']) if e.get('gap') else ''))
cnt = {}
for e in rows:
    cnt[e['flag']] = cnt.get(e['flag'], 0) + 1
print()
print('汇总', cnt)
