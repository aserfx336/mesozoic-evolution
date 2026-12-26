# -*- coding: utf-8 -*-
"""把库里的生物群条目整理成一份目录（JSON + Markdown）。

为什么要单独一份目录
────────────────────
文献库是给判据用的扁平表（342 条，11 类混在一起）。要查"晚侏罗的恐龙
生物群有哪些、在哪、谁定的"，翻扁平表很费劲。这份目录按**类群 → 时代**
重排，并保留出处与可核对的坐标，是给人看的入口。

产物：
  data/biota_catalog.json   机读（按 group 分组）
  docs/BIOTA-INDEX.md       人读（表格 + 核对结果）
用法：python tools/make_biota_index.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
OUTJ = os.path.join(ROOT, 'data', 'biota_catalog.json')
OUTM = os.path.join(ROOT, 'docs', 'BIOTA-INDEX.md')

ORDER = ['植物群', '孢粉', '恐龙', '哺乳', '昆虫', '海生无脊椎', '微体']
TITLE = {
    '植物群': '陆生植物群与大植物化石',
    '孢粉': '孢粉与微体植物',
    '恐龙': '恐龙与陆生脊椎动物',
    '哺乳': '哺乳动物与似哺乳类',
    '昆虫': '昆虫与琥珀生物群',
    '海生无脊椎': '海生无脊椎动物',
    '微体': '微体化石（有孔虫、超微、放射虫、轮藻）',
    '（未分类）': '未分类',
}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    lit = json.load(open(LIT, encoding='utf-8'))
    items = [it for it in lit['items'] if it['kind'] in ('biota', 'biogeo')]
    grp = {}
    for it in items:
        g = it.get('group') or ('生物地理' if it['kind'] == 'biogeo' else '（未分类）')
        grp.setdefault(g, []).append(it)
    for g in grp:
        grp[g].sort(key=lambda x: -x['ma'][0])

    check = {}
    bp = os.path.join(ROOT, 'data', 'biogeo_check.json')
    bt = os.path.join(ROOT, 'data', 'biota_check.json')
    if os.path.exists(bp):
        d = json.load(open(bp, encoding='utf-8'))
        check['biogeo'] = dict(n=len(d['rows']), bad=len(d['bad']))
    if os.path.exists(bt):
        d = json.load(open(bt, encoding='utf-8'))
        check['biota'] = dict(n=len(d['rows']), bad=len(d['bad']),
                              land=sum(1 for r in d['rows'] if r['exp'] == 'land'),
                              marine=sum(1 for r in d['rows'] if r['exp'] == 'marine'),
                              bad_rows=d['bad'])

    json.dump({'_doc': '生物群目录：按类群分组，含时代、产地、代表类群、出处。',
               'count': len(items),
               'groups': {g: len(v) for g, v in grp.items()},
               'items': items, 'check': check},
              open(OUTJ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    L = []
    L.append('# 生物群目录（228–66 Ma）\n')
    L.append('从 `data/lit_db_v2.json` 自动生成，共 **%d 条**：'
             '`biota` %d 条（具体化石产地/生物群）+ `biogeo` %d 条（连通性判据）。\n'
             % (len(items),
                sum(1 for x in items if x['kind'] == 'biota'),
                sum(1 for x in items if x['kind'] == 'biogeo')))
    L.append('字段：**级** = 证据可靠性（A 原始研究/一手描述；B 综述或区域地质志；'
             'C 定性推断）。**产地** 是现代经纬度，判图时用 `tools/mapcoord.py` '
             '转到地图坐标。\n')
    # 这里原先写"152 个著名生物群另挂分工种文献表"，把 detail 与分工种表混成
    # 一句话；两者不是一回事（detail 是条目内的分层引文）。并库后条数也变了，
    # 干脆按实际数字说清楚。
    ndetail = sum(len(it['detail']) for it in items if it.get('detail'))
    ndet = sum(1 for it in items if it.get('detail'))
    ncura = sum(1 for it in items if it.get('curated'))
    L.append('每条目给 `source`（总括引文）与 `detail`（分层引文，按「地层与年代／'
             '类群／古环境」分开）：带 `detail` 的 **%d 条**，合计 **%d 条**引文。'
             '另有 %d 条本是策展表条目（政和、燕辽、热河、关岭、圣玛丽亚、奥特韦、'
             '西山窑），补引文后并入文献库，标 `curated`。\n'
             % (ndet, ndetail, ncura))
    L.append('| 类群 | 条数 |\n|---|---|')
    for g in ORDER + ['生物地理', '（未分类）']:
        if g in grp:
            L.append('| %s | %d |' % (g, len(grp[g])))
    L.append('')

    for g in ORDER + ['生物地理', '（未分类）']:
        if g not in grp:
            continue
        L.append('## %s（%d 条）\n' % (TITLE.get(g, g), len(grp[g])))
        if g == '生物地理':
            L.append('| 名称 | Ma | 两点（现代坐标） | 判据 | 级 | 出处 |')
            L.append('|---|---|---|---|---|---|')
            for it in grp[g]:
                st = '；'.join('(%g,%g)' % (p[0], p[1]) for p in (it.get('sites') or []))
                lim = it.get('limit_km')
                crit = ('%s %s km' % (it.get('expect_km'), lim)) if lim else '定性'
                L.append('| %s | %d–%d | %s | %s | %s | %s |'
                         % (it['zh'], it['ma'][0], it['ma'][1], st or '—', crit,
                            it.get('grade', 'B'), it['source'].replace('|', '/')))
        else:
            L.append('| 名称 | Ma | 产地 | 代表类群 | 生境 | 级 | 出处 |')
            L.append('|---|---|---|---|---|---|---|')
            for it in grp[g]:
                rf = it.get('ref')
                ref = ('%g, %g' % (rf[0], rf[1])) if rf else '—'
                taxa = '、'.join((it.get('taxa') or [])[:3]) or '—'
                hab = {'land': '陆', 'marine': '海'}.get(it.get('habitat'), '—')
                L.append('| %s | %d–%d | %s | %s | %s | %s | %s |'
                         % (it['zh'], it['ma'][0], it['ma'][1], ref, taxa, hab,
                            it.get('grade', 'B'), it['source'].replace('|', '/')))
        L.append('')
        # 分工种文献表：只给挂了的那些
        dents = [it for it in grp[g] if it.get('detail')]
        if dents:
            L.append('### 分工种文献\n')
            for it in dents:
                L.append('**%s**（%d–%d Ma）\n' % (it['zh'], it['ma'][0], it['ma'][1]))
                for d in it['detail']:
                    L.append('- %s' % d)
                L.append('')

    L.append('## 核对结果\n')
    if 'biogeo' in check:
        c = check['biogeo']
        L.append('* **距离判据**（`check_biogeo_vs_map.py`）：%d 组，不符 %d 组。'
                 '判的是"两块该不该挨着"，不依赖绝对经度。' % (c['n'], c['bad']))
    if 'biota' in check:
        c = check['biota']
        L.append('* **产地判据**（`check_biota_vs_map.py`）：%d 组（陆生 %d、海生 %d），'
                 '硬不符 %d 组（%.0f%% 通过）。'
                 % (c['n'], c['land'], c['marine'], c['bad'],
                    100.0 * (c['n'] - c['bad']) / max(1, c['n'])))
        if c['bad_rows']:
            L.append('\n不符的几条（都是"当时是海、我们画成陆"）：\n')
            L.append('| 条目 | Ma | 图上位置 | 期望 | 实际 |')
            L.append('|---|---|---|---|---|')
            for r in c['bad_rows']:
                L.append('| %s | %d | (%g, %g) | %s | %s |'
                         % (r['zh'], r['ma'], r['lon'], r['lat'], r['exp'],
                            r['got']))
    L.append('')
    open(OUTM, 'w', encoding='utf-8').write('\n'.join(L))
    print('→ %s（%d 条）' % (OUTM, len(items)))
    print('→ %s' % OUTJ)
    print('  按类群：', {g: len(v) for g, v in grp.items()})


if __name__ == '__main__':
    main()
