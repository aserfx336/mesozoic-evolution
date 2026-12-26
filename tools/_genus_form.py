# -*- coding: utf-8 -*-
"""给定属名清单，查 PBDB 的产地组（sfm）、段（smb）与年代，用于判断「挂哪个单元」。

用法：python tools/_genus_form.py Genus1 Genus2 ...
     python tools/_gen_form_from_file.py data/xxx.txt
"""
import collections
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pbdb  # noqa: E402


def probe(name):
    recs = pbdb.occs(page=True, base_name=name, show='ident,time,strat,classext')
    rows = []
    for r in recs:
        g = (r.get('tna') or r.get('idn') or '').split(' ')[0]
        if g != name:
            continue
        rows.append((r.get('sfm') or '-', r.get('smb') or '-', r.get('eag'), r.get('lag'),
                     r.get('cc') or '', r.get('cll') or '', r.get('fml') or ''))
    return rows


def main(names):
    for n in names:
        rows = probe(n)
        if not rows:
            print('%-24s —— PBDB 无记录' % n)
            continue
        c = collections.Counter((a, b) for a, b, *_ in rows)
        eag = max(r[2] for r in rows)
        lag = min(r[3] for r in rows)
        fam = next((r[6] for r in rows if r[6]), '-')
        print('%-24s %6g-%-6g n=%-3d %-18s %s'
              % (n, eag, lag, len(rows), fam,
                 '; '.join('%s/%s×%d' % (a, b, k) for (a, b), k in c.most_common(4))))


if __name__ == '__main__':
    main(sys.argv[1:])
