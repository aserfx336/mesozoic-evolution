# -*- coding: utf-8 -*-
"""把 `tools/cn_species.py` 的 27 条中国生物群写进三层数据链（幂等）。

链条：
    biota_catalog.json    加条目（kind=biota，taxa=属名表）
    lit_db_v2.json        同步同一条目（导出用）
    biota_regions_v1.json 加条目并**直接写 at**（落点）

落点不靠 `_rebuild_biota_chain` 的「同 block 同帧惯例」猜，而是从既有条目里
读该 block 在每一帧占的区号与古经纬度，照抄。原因：那套惯例是为「新属挂到
已存在的生物群」设计的，而这里整条生物群都是新的，没有同 block 的参照物
可循——必须自己给出 at。

用法：python tools/_apply_cn_biota.py
"""
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cn_species as CN

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(ROOT, 'data', 'biota_catalog.json')
LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
BR = os.path.join(ROOT, 'data', 'biota_regions_v1.json')


def block_frames():
    """block -> {ma: (区号, plon, plat)}，从既有条目里现读。"""
    cat = json.load(io.open(CAT, encoding='utf-8'))
    br = json.load(io.open(BR, encoding='utf-8'))
    catb = {it['id']: it for it in cat['items'] if it.get('kind') == 'biota'}
    out = {}
    for it in br['items']:
        c = catb.get(it['id'])
        if not c or it.get('gen'):
            continue
        for b in (c.get('blocks') or []):
            for at in (it.get('at') or []):
                if not isinstance(at[0], int):
                    continue
                ma, reg = at[0], at[1]
                if not reg or reg == '海域':
                    continue
                out.setdefault(b, {}).setdefault(ma, (reg, at[4], at[5]))
    return out


def frames_of(ma_list):
    """全局帧的年代（降序）。"""
    return sorted(set(ma_list), reverse=True)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    cat = json.load(io.open(CAT, encoding='utf-8'))
    lit = json.load(io.open(LIT, encoding='utf-8'))
    br = json.load(io.open(BR, encoding='utf-8'))
    bfs = block_frames()
    # 全局帧表：所有区实例里出现过的年代
    allma = sorted({r['ma'] for r in json.load(io.open(
        os.path.join(ROOT, 'data', 'guild_v1.json'), encoding='utf-8'))['frames']},
        reverse=True)

    cat_by = {it['id']: it for it in cat['items']}
    br_by = {it['id']: it for it in br['items']}
    lit_by = {it['id']: it for it in lit['items']}

    placed = 0
    for (bid, zh, en, ma, blk, ref, grp, taxa, src, note) in CN.BIOTA:
        hi, lo = max(ma), min(ma)
        item = {
            'kind': 'biota', 'id': bid, 'zh': zh, 'en': en, 'ma': [hi, lo],
            'grade': 'B', 'ref': ref, 'blocks': [blk], 'group': grp,
            'habitat': 'land', 'taxa': sorted(set(taxa)),
            'constrains': note, 'source': src, 'note': note,
            'detail': [], 'err': None, 'obs': None,
        }
        if bid in cat_by:
            cat_by[bid].update(item)
        else:
            cat['items'].append(item)

        # 落点：照抄该 block 在每一帧的区号与古经纬度
        bf = bfs.get(blk) or {}
        at = []
        for m in allma:
            if m > hi + 0.1 or m < lo - 0.1:
                continue
            if m in bf:
                reg, plon, plat = bf[m]
            elif bf:
                near = min(bf, key=lambda x: abs(x - m))
                reg, plon, plat = bf[near]
            else:
                continue
            at.append([m, reg, 'in', 0, plon, plat])
        # gen=True：交给 `_rebuild_biota_chain` 按 block 惯例落点。
        # 自己写 at 是行不通的——那一层只决定「哪条群在哪个区」，
        # 而物种池实际读的是 region_map 的 bio 数组，那张表由重建脚本
        # 按 gen 条目生成。标了 gen，脚本才会把这条群写进 region_map。
        it = {'id': bid, 'zh': zh, 'group': grp, 'hab': 'land',
              'ma': [hi, lo], 'at': at, 'src': 'lib', 'gen': True}
        if bid in br_by:
            br_by[bid].update(it)
        else:
            br['items'].append(it)
        placed += bool(at)

        li = {'kind': 'biota', 'id': bid, 'zh': zh, 'en': en, 'ma': [hi, lo],
              'blocks': [blk], 'ref': ref, 'habitat': 'land', 'group': grp,
              'taxa': sorted(set(taxa))}
        if bid in lit_by:
            lit_by[bid].update(li)
        else:
            lit['items'].append(li)

    # lit 的 biota 顺序必须与 br 的 items 顺序一致（导出按下标对应）
    order = [it['id'] for it in br['items']]
    lit_b = [it for it in lit['items'] if it.get('kind') == 'biota']
    lb = {it['id']: it for it in lit_b}
    others = [it for it in lit['items'] if it.get('kind') != 'biota']
    lit['items'] = [lb[i] for i in order if i in lb] + others

    cat['count'] = len(cat['items'])
    lit['count'] = len(lit['items'])
    br['counts']['biota'] = len(br['items'])
    br['counts']['placed'] = sum(1 for it in br['items'] if it.get('at'))
    json.dump(cat, io.open(CAT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(lit, io.open(LIT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(br, io.open(BR, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('生物群 %d 条已写入；有落点 %d 条；物种 %d 个'
          % (len(CN.BIOTA), placed, len(CN.TRAITS)))
    br_by = {it['id']: it for it in br['items']}
    for (bid, zh, en, ma, blk, ref, grp, taxa, src, note) in CN.BIOTA:
        it = br_by[bid]
        print('   %-16s at %2d 帧  首 %s' % (bid, len(it['at']),
              it['at'][0] if it['at'] else '—'))


if __name__ == '__main__':
    main()
