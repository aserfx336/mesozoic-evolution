# -*- coding: utf-8 -*-
"""生成本轮五类群的事实核对表（markdown），逐属列出：中文名/体重/食性/
生态位/挂靠产地的层位与年代/该属实际进场的帧范围。

用途：把「逐个事实核对」这件事落成可复查的文件，而不是只写在对话里。
"""
import os, sys, io, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guild_traits as GT
import importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    'b', os.path.join(ROOT, 'tools', '_species_add_2026b.py'))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

cat = json.load(open(os.path.join(ROOT, 'data', 'biota_catalog.json'), encoding='utf-8'))
bs = [i for i in cat['items'] if i.get('kind') == 'biota']
br = {i['id']: i for i in json.load(
    open(os.path.join(ROOT, 'data', 'biota_regions_v1.json'), encoding='utf-8'))['items']}
g = json.load(open(os.path.join(ROOT, 'data', 'guild_v1.json'), encoding='utf-8'))

seen = collections.defaultdict(set)
for fr in g['frames']:
    for r in fr.get('regions', []):
        for row in (r.get('sp') or []):
            if row:
                seen[row[0]].add(fr['ma'])

GROUP_ZH = {'翼龙类': '翼龙目 Pterosauria', '鳄形类': '鳄形类 Crocodyliformes',
            '龟类': '龟鳖类 Testudinata', '离龙类': '离龙目 Choristodera',
            '哺乳形类': '哺乳形类 Mammaliaformes'}
GUILD_ZH = {'herb': '植食', 'carn': '肉食', 'insect': '食虫',
            'pisc': '鱼食/水生', 'omni': '杂食'}
ECO_ZH = {'volant': '飞行', 'aquatic': '水生', 'burrow': '穴居',
          'arboreal': '树栖', 'nocturnal': '夜行'}

out = ['# 五类群事实核对表（2026-11 第二轮扩充）', '',
       '数据来源：`tools/guild_traits.py` 的 TRAITS/ECONICHE 表 + '
       '`data/biota_catalog.json` 的产地条目。进场帧为该属在 '
       '`guild_v1.json` 里实际出现过的帧（34 帧序列）。', '']

for cl, title in GROUP_ZH.items():
    rows = [r for r in B.NEW_TRAITS if r[5] == cl]
    if not rows:
        continue
    out.append('## %s（新增 %d 属）' % (title, len(rows)))
    out.append('')
    out.append('| 属 | 中文名 | 体重 | 食性 | 生态位 | 产地层位 | 层位年代 | 进场帧 |')
    out.append('|---|---|---|---|---|---|---|---|')
    for name, zh, m, gu, b, c, conf, _g in rows:
        hits = [x for x in bs if name in (x.get('taxa') or [])]
        loc = '；'.join('%s' % (h.get('zh') or h['id']) for h in hits) or '—'
        ma = '；'.join('%s–%s' % (h['ma'][0], h['ma'][1]) for h in hits) or '—'
        eco = '、'.join(ECO_ZH.get(x, x) for x in sorted(GT.econiche(name))) or '—'
        fr_ = sorted(seen.get(name, ()), reverse=True)
        frtxt = ('%d–%d Ma（%d 帧）' % (max(fr_), min(fr_), len(fr_))
                 if fr_ else '**未进场**')
        mw = ('%g kg' % m) if m >= 0.01 else ('%g g' % (m * 1000))
        out.append('| *%s* | %s | %s | %s | %s | %s | %s | %s |'
                   % (name, zh, mw, GUILD_ZH.get(gu, gu), eco, loc, ma, frtxt))
    out.append('')
    miss = [r[0] for r in rows if r[0] not in seen]
    if miss:
        out.append('未进场：%s' % '、'.join(miss))
        out.append('')

path = os.path.join(ROOT, 'docs', '五类群事实核对.md')
io.open(path, 'w', encoding='utf-8').write('\n'.join(out))
print('written', path, len(out), 'lines')
