# -*- coding: utf-8 -*-
"""非鸟恐龙属级分母：复现 Hotham 2026（Life on the Moving Map）的 1588 属口径。

  Theropoda not Aves 693 / Sauropodomorpha 380 / Ornithischia 471 / Dinosauria 其余 44
  → 合计 1588（20,231 条产出记录）

用途：把「还差多少属」从一个模糊感觉变成可核对的差集。
输出：data/dino_denominator.json（四组属名 + 逐属 eag/lag/cls/odr/fam/n）+ 终端差集摘要。

⚠ 这是**分母**，不是「该收的清单」：PBDB 的属里含足迹属、海生属、现生属、异名、
  以及只有阶粗格年代的记录。能不能入库仍走 docs/物种补全SOP.md。
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pbdb  # noqa: E402


def fetch(base, drop_aves=True):
    recs = pbdb.occs(page=True, base_name=base, show='ident,classext,time')
    return recs, drop_aves


def build(base):
    """返回 {属: {...}}，Aves 记录剔除（论文把 1138 条鸟记录移出兽脚类）。"""
    recs = pbdb.occs(page=True, base_name=base, show='ident,classext,time')
    out, n_aves, n_all = {}, 0, len(recs)
    for r in recs:
        if r.get('rnk') not in (3, 5):
            continue
        if (r.get('cll') or '') == 'Aves':
            n_aves += 1
            continue
        g = (r.get('tna') or r.get('idn') or '').split(' ')[0]
        if not g or not g[0].isupper():
            continue
        e, l = r.get('eag'), r.get('lag')
        if e is None or l is None:
            continue
        d = out.setdefault(g, {'eag': 0, 'lag': 999, 'cls': '', 'odr': '', 'fam': '', 'n': 0})
        d['eag'] = max(d['eag'], e)
        d['lag'] = min(d['lag'], l)
        d['n'] += 1
        for k, f in (('cls', 'cll'), ('odr', 'odl'), ('fam', 'fml')):
            v = r.get(f)
            if v and not d[k] and v != 'NO_FAMILY_SPECIFIED':
                d[k] = v
    return out, n_all, n_aves


def main():
    GROUPS = ['Theropoda', 'Sauropodomorpha', 'Ornithischia', 'Dinosauria']
    data, stats = {}, {}
    for b in GROUPS:
        g, n_all, n_aves = build(b)
        data[b] = g
        stats[b] = dict(occs=n_all, genera=len(g), aves_records=n_aves)
        print('%-18s 记录 %6d 属 %4d（剔 Aves 记录 %d）' % (b, n_all, len(g), n_aves))

    three = set(data['Theropoda']) | set(data['Sauropodomorpha']) | set(data['Ornithischia'])
    other = set(data['Dinosauria']) - three
    print('三支并集 %d，Dinosauria 其余 %d，合计 %d（论文 693+380+471+44=1588）'
          % (len(three), len(other), len(three) + len(other)))

    import guild_traits as GT
    lib = set(GT.TRAITS)
    rows = []
    for b in GROUPS:
        for g, v in data[b].items():
            if b == 'Dinosauria' and g in three:
                continue
            rows.append(dict(g=g, grp=b, **v))
    names = {r['g'] for r in rows}
    miss = sorted(names - lib)
    print('\n分母 %d 属，库内已有 %d，库外 %d（库内另有 %d 个属不在该分母里：非恐龙/已并名/论文口径外）'
          % (len(names), len(names & lib), len(miss), len(lib - names)))
    io.open(os.path.join(ROOT, 'data', 'dino_denominator.json'), 'w', encoding='utf-8').write(
        json.dumps(dict(stats=stats, rows=sorted(rows, key=lambda r: r['g'])), ensure_ascii=False, indent=1))
    with io.open(os.path.join(ROOT, 'data', 'dino_missing.txt'), 'w', encoding='utf-8', newline='\n') as f:
        for r in sorted(rows, key=lambda r: (r['grp'], r['g'])):
            if r['g'] in miss:
                f.write('%-24s %-16s %6g-%-6g n=%-4d %s\n'
                        % (r['g'], r['grp'], r['eag'], r['lag'], r['n'], r['fam']))
    print('→ data/dino_denominator.json / data/dino_missing.txt')


if __name__ == '__main__':
    main()
