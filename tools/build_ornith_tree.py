# -*- coding: utf-8 -*-
"""把 data/ornith_tree.json（从鸟臀目进化树_副本.html 抠出的 __ORNITH_DATA__）
规范成游戏运行时的 TREE 结构，写出 game/data/treeorn.js（window.TREE_ORNITH）。

做四件事：
  1. 食性串 `insec` → `insect`（游戏 dietDelta 只认 insect；源数据两处拼写如此）；
  2. 给每个节点补 `tier`（图深度：根 0，子 = 1 + max(prev)，prevOne 取 min），供排版与卡片标签；
  3. 为 11 个体型档生成 `massStep{from,to,folds}`（从相邻档到本档，卡片「体重 X → Y」用）；
  4. 体型梯子 → 游戏 axes.coel 结构（kg 取 sizeMassTable，lo/hi 取相邻档几何中点，首尾各外推半档），
     并带上 series 定义、科/亚种规则（原样）、gridLayout、meta。

不重跑不丢东西：源 json 在 data/ornith_tree.json，改源后再跑本脚本即可。
"""
import json
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'ornith_tree.json')
OUT = os.path.join(ROOT, 'game', 'data', 'treeorn.js')


def build():
    d = json.load(open(SRC, encoding='utf-8'))
    nodes = d['nodes']
    ids = [n['id'] for n in nodes]
    idset = set(ids)
    assert len(ids) == len(idset), '节点 id 重复'

    # 引用完整性
    for n in nodes:
        for f in ('prev', 'prevOne', 'excl'):
            for r in (n.get(f) or []):
                assert r in idset, '%s.%s 引用了不存在的节点 %s' % (n['id'], f, r)

    # 图深度
    depth = {}
    by = {n['id']: n for n in nodes}

    def dep(i, stack=()):
        if i in depth:
            return depth[i]
        assert i not in stack, '前置存在环：' + '→'.join(stack + (i,))
        n = by[i]
        p = [x for x in (n.get('prev') or []) if x in idset]
        po = [x for x in (n.get('prevOne') or []) if x in idset]
        vals = [dep(x, stack + (i,)) + 1 for x in p + po]
        depth[i] = max(vals) if vals else 0
        return depth[i]

    for i in ids:
        dep(i)

    # 体型梯子
    ladder = list(d['series']['size'])
    kg = {x['id']: float(x['kg']) for x in d['sizeMassTable']}
    seed = d['meta']['seedSizeNode']
    seed_i = ladder.index(seed)
    axes = []
    N = len(ladder)
    for k, sid in enumerate(ladder):
        lo_kg = kg[ladder[k - 1]] if k > 0 else kg[sid] * 0.5
        hi_kg = kg[ladder[k + 1]] if k + 1 < N else kg[sid] * 1.5
        lo = 0.01 if k == 0 else (lo_kg * kg[sid]) ** 0.5
        hi = (kg[sid] * hi_kg) ** 0.5
        axes.append({'id': sid, 'kg': kg[sid], 'lo': round(lo, 3), 'hi': round(hi, 3)})
    axes[-1]['hi'] = round(max(kg[ladder[-1]] * 1.11, axes[-1]['hi']), 1)

    out_nodes = []
    for n in nodes:
        sid = n['id']
        eff = (n.get('eff') or '').strip()
        diet = (n.get('diet') or '').strip()
        diet = re.sub(r'(?<![A-Za-z])insec(?=\s*[+-])', 'insect', diet)
        o = {
            # 生存列的 22 个节点源数据自带 tier（1..3，与 sub 生态位/行为/生理对应），沿用；
            # 其余节点源数据没有 tier，按图深度（根 0）补。两者都只用于排序与卡片标签。
            'id': sid, 'col': n['col'], 'tier': (n['tier'] if n.get('tier') is not None else depth[sid]),
            'cost': n['cost'], 'prev': list(n.get('prev') or []), 'prevOne': list(n.get('prevOne') or []),
            'excl': list(n.get('excl') or []),
            'eff': eff, 'diet': diet,
            'gain': n.get('gain') or '', 'ecoNote': n.get('ecoNote') or '',
            'price': n.get('price') or '', 'myth': n.get('myth') or '', 'rep': n.get('rep') or '',
        }
        if n.get('sub'):
            o['sub'] = n['sub']
        if n.get('minMass') is not None:
            o['minMass'] = n['minMass']
        if n.get('maxMass') is not None:
            o['maxMass'] = n['maxMass']
        if n.get('series') and n['series'] != 'size':
            o['seriesName'] = n['series']
        # 体型档 massStep：相邻档（朝种子方向的那一档）→ 本档
        if sid in kg and n.get('series') == 'size':
            k = ladder.index(sid)
            src_i = k + 1 if k < seed_i else (k - 1 if k > seed_i else k + 1)
            if src_i < 0 or src_i >= N:
                src_i = k - 1
            frm, to = kg[ladder[src_i]], kg[sid]
            o['massStep'] = {'from': frm, 'to': to, 'folds': round(to / frm, 4)}
        out_nodes.append(o)

    # 体型档节点必须齐
    for sid in ladder:
        assert sid in idset, '缺少体型档节点 ' + sid

    tree = {
        'nodes': out_nodes,
        'axes': {'ladders': {'coel': ladder}, 'axes': {'coel': axes}},
        'series': {k: list(v) for k, v in d['series'].items() if k != 'size'},
        'familyRules': d['familyRules'],
        'familyFallback': d['familyFallback'],
        'gridLayout': d['gridLayout'],
        'meta': d['meta'],
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    js = 'window.TREE_ORNITH=' + json.dumps(tree, ensure_ascii=False, separators=(',', ':')) + ';\n'
    with open(OUT, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(js)
    print('写出 %s  %.1f KB  %d 节点' % (OUT, len(js.encode('utf-8')) / 1024, len(out_nodes)))
    print('体型梯子:', ' | '.join('%s %gkg [%s~%s]' % (a['id'], a['kg'], a['lo'], a['hi']) for a in axes))
    print('种子:', d['meta']['seedNodes'], d['meta']['seedSizeNode'], d['meta']['seedDiet'])
    return tree


if __name__ == '__main__':
    build()
