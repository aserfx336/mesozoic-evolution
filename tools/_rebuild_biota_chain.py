# -*- coding: utf-8 -*-
"""重建 biota 数据链：biota_catalog / lit_db_v2 → biota_regions_v1 → region_map_v1。

背景：place_biotas.py 依赖 pygplates（GPlates 的 Python 绑定）做古地理投影，
本机没有装，跑不通。这里用**板块代码 → 区**的反查替代投影：
对每个新条目的每一帧，在 region_map 里找 blocks 含该板块代码的区，取面积最大
的那个落点。坐标只影响地图打点（guild.py 只用 bio 的 idx 和区号），所以用该区
已有打点的均值兜底。

幂等：每次运行先清掉 idx >= 既有条目数的落点再重算。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import timegrid as TG  # noqa: E402

BRP = os.path.join(ROOT, 'data', 'biota_regions_v1.json')
RMP = os.path.join(ROOT, 'data', 'region_map_v1.json')
LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
CAT = os.path.join(ROOT, 'data', 'biota_catalog.json')


def frames_in(ma):
    a, b = ma
    ts = [t for t in TG.FRAMES if b - 1 <= t <= a + 1]
    if ts:
        return ts
    mid = 0.5 * (a + b)
    return [min(TG.FRAMES, key=lambda t: abs(t - mid))]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    cat = json.load(open(CAT, encoding='utf-8'))
    by_id = {it['id']: it for it in cat['items']}
    lit = json.load(open(LIT, encoding='utf-8'))
    lit_biota = [it['id'] for it in lit['items'] if it.get('kind') == 'biota']

    br = json.load(open(BRP, encoding='utf-8'))
    rm = json.load(open(RMP, encoding='utf-8'))

    # ── 0. 本工具生成的条目（'gen'）可重算；place_biotas 时代的条目保持原样 ──
    import importlib.util
    gen_ids = {it['id'] for it in br['items'] if it.get('gen')}
    for mod in ('_species_add_2026.py', '_species_add_2026b.py'):
        _spec = importlib.util.spec_from_file_location(
            '_sp', os.path.join(ROOT, 'tools', mod))
        _sp = importlib.util.module_from_spec(_spec)
        _spec.loader.exec_module(_sp)
        gen_ids |= {b[0] for b in _sp.NEW_BIOTA}
    # bt_lourinha 原落点被判 shelf（伊比利亚晚侏罗海岸线像素），导致整条动物群
    # 从未进过陆地群落——重算到陆区 R15-c
    # bt_lourinha_turtle 更糟：区号是空字符串 ''、how='shelf'，Goniopholis /
    # Atoposaurus / Plesiochelys 三个属因此一个区都没进过，在册却从未上场。
    gen_ids.add('bt_lourinha')
    gen_ids.add('bt_lourinha_turtle')
    for it in br['items']:
        if it['id'] in gen_ids:
            it['gen'] = True

    # ── 1. items 对齐到 lit 顺序（新条目追加）──
    have = {it['id']: it for it in br['items']}
    for bid in lit_biota:
        if bid in have:
            continue
        c = by_id[bid]
        have[bid] = {'id': bid, 'zh': c.get('zh'), 'group': c.get('group') or '恐龙',
                     'hab': 'land', 'ma': c.get('ma'), 'at': [], 'src': 'lib', 'gen': True}
    # catalog 新加、但之前不在 br 的，也交给本工具
    for bid in lit_biota:
        if bid not in have:
            continue
        if not have[bid].get('at') and bid not in gen_ids:
            have[bid]['gen'] = True
    br['items'] = [have[b] for b in lit_biota]
    idx_of = {it['id']: i for i, it in enumerate(br['items'])}
    todo = [b for b in lit_biota if have[b].get('gen')]
    old_idx = {idx_of[b] for b in todo}
    print('items:', len(br['items']), ' 待落点:', len(todo))

    # ── 2. 清掉这些条目的旧落点 ──
    for f in br['frames']:
        for rid in list(f['reg']):
            f['reg'][rid] = [x for x in f['reg'][rid] if x[0] not in old_idx]
    for fr in rm['frames']:
        for r in fr['regions']:
            if 'bio' in r:
                r['bio'] = [b for b in r['bio'] if b[0] not in old_idx]

    # ── 2b. 既有落点的板块惯例：同 block 同帧，别人落在哪个区 ──
    from collections import Counter, defaultdict
    habit = defaultdict(Counter)
    for it in br['items']:
        if it.get('gen'):
            continue
        c = by_id.get(it['id']) or {}
        blk = (c.get('blocks') or [None])[0]
        for a in it['at']:
            if a[1] and a[1] not in ('海域',):
                habit[(blk, a[0])][a[1]] += 1

    # 手工校正：板块落点在全项目里是人工校对过的，这里显式写死到正确区
    OVERRIDE = {
        ('para', 223): 'R21', ('para', 218): 'R21',   # 巴拉那盆地（南巴西），不是亚马逊
        ('cent', 198): 'R10', ('cent', 193): 'R10',   # 中欧陆区；既有同名记录多落在海域像素
        ('wint_n', 93): 'R09',                        # 森诺曼期西部内陆北（无 R09-b 分裂）
        ('wint_n', 78): 'R09-b', ('wint_n', 73): 'R09-b',
        ('wint_n', 68): 'R09-b', ('wint_n', 66): 'R09-b',
        ('wint_s', 75): 'R09', ('wint_s', 73): 'R09',
        ('wint_s', 70): 'R09', ('wint_s', 68): 'R09', ('wint_s', 66): 'R09',
        ('iber', 153): 'R15-c', ('iber', 148): 'R15-c',   # 伊比利亚-南欧陆区
    }

    def region_for(fr, block, t):
        if (block, t) in OVERRIDE:
            rid = OVERRIDE[(block, t)]
            r = next((x for x in fr['regions'] if x['id'] == rid), None)
            if r:
                return r
        cnt = habit.get((block, t))
        if cnt:
            rid = cnt.most_common(1)[0][0]
            r = next((x for x in fr['regions'] if x['id'] == rid), None)
            if r and block in (r.get('blocks') or []):
                return r
        cand = [r for r in fr['regions'] if block in (r.get('blocks') or [])]
        if not cand:
            return None
        return max(cand, key=lambda r: r.get('area') or 0)

    def coords_of(fr, rid):
        r = next((x for x in fr['regions'] if x['id'] == rid), None)
        bs = (r or {}).get('bio') or []
        if bs:
            return (round(sum(b[3] for b in bs) / len(bs), 1),
                    round(sum(b[4] for b in bs) / len(bs), 1))
        return (0.0, 0.0)

    rm_fr = {f['ma']: f for f in rm['frames']}
    br_fr = {f['ma']: f for f in br['frames']}
    missing = []
    report = []
    for bid in todo:
        c = by_id[bid]
        ma = c.get('ma')
        blocks = c.get('blocks') or []
        block = blocks[0] if blocks else None
        at = []
        for t in frames_in(ma):
            fr = rm_fr.get(t)
            if fr is None or block is None:
                continue
            reg = region_for(fr, block, t)
            if reg is None:
                continue
            lon, lat = coords_of(fr, reg['id'])
            at.append([t, reg['id'], 'in', 0, lon, lat])
        if not at:
            missing.append((bid, ma, block))
        have[bid]['at'] = at
        if at:
            report.append((bid, ma, block, [(a[0], a[1]) for a in at]))

    # ── 4. 写回 frames[].reg 与 region_map 的 bio ──
    for bid in todo:
        it = have[bid]
        for (t, rid, how, km, lon, lat) in it['at']:
            br_fr[t]['reg'].setdefault(rid, []).append([idx_of[bid], how, km, lon, lat])
            for r in rm_fr[t]['regions']:
                if r['id'] == rid:
                    r.setdefault('bio', []).append([idx_of[bid], how, km, lon, lat])
                    break

    br['counts']['biota'] = len(br['items'])
    br['counts']['placed'] = sum(1 for it in br['items'] if it['at'])
    br['counts']['rows'] = sum(len(v) for f in br['frames'] for v in f['reg'].values())
    br['counts']['in'] = sum(1 for f in br['frames'] for v in f['reg'].values()
                             for x in v if x[1] == 'in')
    json.dump(br, open(BRP, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(rm, open(RMP, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

    print('\n落点清单：')
    for bid, ma, block, ats in report:
        print('  %-22s %-11s %-8s %s' % (bid, str(ma), block, ats))
    if missing:
        print('\n!! 无法落点（板块在该帧没有区）：')
        for m in missing:
            print('  ', m)
    print('\ncounts:', br['counts'])


if __name__ == '__main__':
    main()
