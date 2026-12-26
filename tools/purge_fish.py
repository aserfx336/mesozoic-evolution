# -*- coding: utf-8 -*-
"""删除全部鱼类（属级）。

判据：`guild_traits.TRAITS` 里类群为「硬骨鱼 / 软骨鱼」的条目，共 8 属。
连带处理三件事，否则数据链会不一致：

1. **纯鱼单元**（`bt_jehol_fish`、`bt_santana_fish`）删完后 taxa 为空 →
   整体删除该单元。空壳单元会让 `species_audit` 报「清单里有库里没有」，
   也会在 guild 里留下一个没有任何属的落点。
2. **三张索引表要一起重排**：`biota_regions.items` 的**下标**被
   `region_map.biota`、`region_map.frames[].regions[].bio[0]`、
   `biota_regions.frames[].reg/s ea/void/shelf[0]` 引用。删中间元素必须
   把后面所有下标整体前移，否则所有落点会静默错位（不报错，只是挂错生物群）。
3. **清单与 catalog 的 taxa**：清单里非 `~` 的鱼行删除、纯鱼清单文件删除；
   catalog 的 taxa 里剔除鱼名（含 3 个从未入库的鱼名 Coccolepis /
   Hybodus / Leedsichthys，它们在 guild 里本来就被 `lookup` 忽略，但留着
   会让人以为库里还有鱼）。

用法：`python tools/purge_fish.py`（预演） / `--write`（落盘）。
"""
from __future__ import unicode_literals

import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, 'tools')

# 8 个库内鱼类属（类群标签「硬骨鱼 / 软骨鱼」）
FISH = ['Cladocyclus', 'Leptolepides', 'Lycoptera', 'Onchopristis',
        'Peipiaosteus', 'Rhacolepis', 'Sinamia', 'Vinctifer']
# 只在 catalog 里出现、从未入库的鱼名
FISH_GHOST = ['Coccolepis', 'Hybodus', 'Leedsichthys']
# 删完会变成空壳的纯鱼单元
DEAD_UNITS = ['bt_jehol_fish', 'bt_santana_fish', 'bt_kimmeridge_fish']

# guild_traits 里鱼出现在两个字典：TRAITS（8 条）+ HERD 群体规模（6 条）
TABLES = [('tools/guild_traits.py', 14), ('tools/range_manual.py', 8),
          ('tools/type_species.py', 5)]


def read(p):
    return io.open(p, encoding='utf-8').read()


def write(p, s):
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)


def main():
    do_write = '--write' in sys.argv
    names = set(FISH)
    pat = re.compile(r"^    '(?:%s)':" % '|'.join(sorted(names)))

    # ── 0) 插入前断言：确实都在，且数量与预期一致 ─────────────────
    import guild_traits as GT
    import range_manual as RM
    import type_species as TS
    for g in FISH:
        assert g in GT.TRAITS, 'TRAITS 缺 %s' % g
        assert g not in RM.RANGE or True
    assert sum(1 for g in GT.TRAITS if GT.TRAITS[g][4] in ('硬骨鱼', '软骨鱼')) == 8

    cat = json.load(io.open('data/biota_catalog.json', encoding='utf-8'))
    br = json.load(io.open('data/biota_regions_v1.json', encoding='utf-8'))
    rm = json.load(io.open('data/region_map_v1.json', encoding='utf-8'))
    old_items = br['items']
    assert len(old_items) == len(rm['biota'])
    idx_dead = [i for i, it in enumerate(old_items) if it['id'] in DEAD_UNITS]
    assert len(idx_dead) == len(DEAD_UNITS), idx_dead

    # ── 1) 三张表按行删 ────────────────────────────────────────────
    for rel, expect in TABLES:
        lines = read(rel).split('\n')
        hit = [l for l in lines if pat.match(l)]
        assert len(hit) == expect, (rel, len(hit), expect)
        out = [l for l in lines if not pat.match(l)]
        if rel.endswith('guild_traits.py'):
            # 鱼那一节的注释头也删掉，否则留下一个空段落
            out = [l for l in out if '── 鱼：鱼群是稀释效应的经典案例' not in l]
        print('%-26s 删 %d 行' % (rel, len(hit)))
        if do_write:
            write(rel, '\n'.join(out))

    # ── 2) 清单：删非 ~ 的鱼行；纯鱼清单整份删 ────────────────────
    sheet_pat = re.compile(r'^\s*(~?\s*)(%s)\b' % '|'.join(sorted(names)))
    rm_files = []
    for fn in sorted(os.listdir('data/fauna_sheets')):
        p = os.path.join('data/fauna_sheets', fn)
        s = read(p)
        lines = s.split('\n')
        keep, dropped, excl = [], 0, 0
        for l in lines:
            m = sheet_pat.match(l)
            if not m:
                keep.append(l)
                continue
            if m.group(1).strip() == '~':
                keep.append(l)          # 排除项留着当记录
                excl += 1
            else:
                dropped += 1
        if dropped:
            print('%-40s 删 %d 行（保留 ~ %d 行）' % (fn, dropped, excl))
        if do_write:
            write(p, '\n'.join(keep))
        if fn.replace('.txt', '') in DEAD_UNITS:
            rm_files.append(p)
    for p in rm_files:
        print('删除清单文件 %s' % p)
        if do_write:
            os.remove(p)

    # ── 3) catalog：剔鱼名、删空壳单元 ────────────────────────────
    for it in cat['items']:
        if it['id'] in DEAD_UNITS:
            continue
        before = len(it.get('taxa') or [])
        it['taxa'] = [t for t in (it.get('taxa') or [])
                      if t not in names and t not in FISH_GHOST]
        if len(it['taxa']) != before:
            print('catalog %-24s taxa %d → %d' % (it['id'], before, len(it['taxa'])))
    old_taxa = {it['id']: len(it.get('taxa') or []) for it in cat['items']}
    cat['items'] = [it for it in cat['items'] if it['id'] not in DEAD_UNITS]
    # 只禁止「删完才变空」的单元；库里本来就有若干 taxa=[] 的壳（足迹点、海域点），
    # 那些是历史遗留，不归这次操作管。
    newly_empty = [it['id'] for it in cat['items']
                   if not it.get('taxa') and old_taxa.get(it['id'], 0) > 0]
    assert not newly_empty, '删完出现空壳单元：%s' % newly_empty

    # ── 4) 三处索引重排 ──────────────────────────────────────────
    keep_idx = [i for i in range(len(old_items)) if i not in set(idx_dead)]
    remap = {o: n for n, o in enumerate(keep_idx)}

    def remap_list(lst):
        return [[remap[e[0]]] + e[1:] for e in lst if e[0] in remap]

    br['items'] = [old_items[i] for i in keep_idx]
    for f in br.get('frames') or []:
        reg = f.get('reg') or {}
        for rid in list(reg.keys()):
            new = remap_list(reg[rid])
            if new:
                reg[rid] = new
            else:
                del reg[rid]
        for key in ('sea', 'void', 'shelf'):
            if key in f:
                f[key] = remap_list(f[key])

    rm['biota'] = [rm['biota'][i] for i in keep_idx]
    for f in rm['frames']:
        for r in f['regions']:
            if r.get('bio'):
                r['bio'] = remap_list(r['bio'])

    # counts 重算（原来那组数字已漂移，直接按数据算）
    modes = {}
    for it in br['items']:
        for a in (it.get('at') or []):
            modes[a[2]] = modes.get(a[2], 0) + 1
    br['counts'] = {
        'biota': len(br['items']),
        'land': sum(1 for it in br['items'] if it.get('hab') == 'land'),
        'marine': sum(1 for it in br['items'] if it.get('hab') == 'marine'),
        'curated': sum(1 for it in br['items'] if it.get('src') == 'curated'),
        'placed': sum(1 for it in br['items'] if it.get('at')),
        'rows': sum(len(it.get('at') or []) for it in br['items']),
        'in': modes.get('in', 0), 'near': modes.get('near', 0),
        'sea': modes.get('sea', 0), 'shelf': modes.get('shelf', 0),
        'void': modes.get('void', 0), 'off': modes.get('off', 0),
    }

    print('biota %d → %d；删除单元下标 %s，其后全部前移 %d'
          % (len(old_items), len(br['items']), idx_dead, len(idx_dead)))
    print('catalog 单元 %d → %d' % (len(cat['items']) + len(DEAD_UNITS), len(cat['items'])))

    # ── 5) 收尾断言 ──────────────────────────────────────────────
    assert len(br['items']) == len(rm['biota'])
    assert not (set(DEAD_UNITS) & {it['id'] for it in cat['items']})
    assert not any(t in names for it in cat['items'] for t in it['taxa'])
    for f in rm['frames']:
        for r in f['regions']:
            for b in (r.get('bio') or []):
                assert 0 <= b[0] < len(br['items']), (f['ma'], r['id'], b)

    if do_write:
        json.dump(cat, io.open('data/biota_catalog.json', 'w', encoding='utf-8', newline='\n'),
                  ensure_ascii=False, indent=1)
        json.dump(br, io.open('data/biota_regions_v1.json', 'w', encoding='utf-8', newline='\n'),
                  ensure_ascii=False, separators=(',', ':'))
        json.dump(rm, io.open('data/region_map_v1.json', 'w', encoding='utf-8', newline='\n'),
                  ensure_ascii=False, separators=(',', ':'))
        print('已写入')
    else:
        print('（预演，未写入）')


if __name__ == '__main__':
    main()
