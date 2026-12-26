# -*- coding: utf-8 -*-
"""北美 R09 第七批：新建弗鲁特兰组（bt_fruitland），三层同写。

  biota_catalog.json   生物群条目
  biota_regions_v1.json  at = [时刻, 区号, 归属方式, 距离, 经度, 纬度]
  region_map_v1.json    region['bio'] 追加 [biota_regions 序号, "in", 0, lon, lat]

落点说明：弗鲁特兰组在圣胡安盆地，与柯特兰组同一地点、同一古坐标，
故沿用柯特兰组在 73 Ma 的投影点 (-85.3, 47.8)。帧网格 5 Myr 一档
（78 / 73 / 68），组的窗口 76–74 落在两帧之间，按 place_biotas 的
「窄于一帧取最近帧」口径落到 73 Ma。
"""
import io
import json
import os

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')

BID = 'bt_fruitland'
ZH = '弗鲁特兰组（美国新墨西哥，晚坎潘）'
MA = [76, 74]
REF = [-108.2, 36.3]
AT = [(73, 'R09', 'in', 0, -85.3, 47.8)]

TAXA = [
    # 恐龙
    'Parasaurolophus', 'Pentaceratops', 'Kritosaurus', 'Titanoceratops',
    'Bistahieversor', 'Stegoceras', 'Ornithomimus', 'Paronychodon',
    'Richardoestesia',
    # 蛇
    'Coniophis',
    # 龟
    'Adocus', 'Basilemys', 'Compsemys', 'Denazinemys', 'Neurankylus',
    'Aspideretoides', 'Gilmoremys',
    # 鳄
    'Brachychampsa', 'Deinosuchus',
    # 两栖
    'Scotiophryne', 'Opisthotriton',
    # 哺乳类
    'Alphadon', 'Cimexomys', 'Cimolodon', 'Essonodon', 'Gypsonictops',
    'Meniscoessus', 'Mesodma',
    # 蜥蜴
    'Leptochamops', 'Odaxosaurus',
]

CONS = ('圣胡安盆地最下部的一套近岸三角洲—沼泽相组合：副栉龙、五角龙与 6.5 t 的泰坦角龙'
        '构成大型植食者三层，虐龙是唯一的大型掠食者；龟鳖与鳄类占微体化石的一半以上，'
        '另有 0.6 m 的穴居蛇 Coniophis 与七种小兽。上段与下柯特兰组共享 Hunter Wash 地方动物群。')
SRC = ('Longrich 2011（Titanoceratops ouranos）；Joyce, Lyson & Sertich 2018'
       '（Gilmoremys gettyspherensis）；Armstrong-Ziegler 1978（Coniophis cosgriffi）；'
       'Sullivan & Lucas 2003（圣胡安盆地龟鳖与鳄类修订）；PBDB formation=Fruitland 261 条记录')
NOTE = ('A 级。年代据 40Ar/39Ar：组内 23 m 处凝灰岩 76.03±0.41 Ma，上界 Ash 4 为 74.55±0.62 Ma，'
        '取 76–74；主含化石的 Fossil Forest 段约 75.5–75.0 Ma。'
        'Titanoceratops 的正模采坑已失，原描述记「上弗鲁特兰组或下柯特兰组」，本条按原文归此。')


def main():
    cat_p = os.path.join(D, 'biota_catalog.json')
    br_p = os.path.join(D, 'biota_regions_v1.json')
    rm_p = os.path.join(D, 'region_map_v1.json')

    cat = json.load(io.open(cat_p, encoding='utf-8'))
    br = json.load(io.open(br_p, encoding='utf-8'))
    rm = json.load(io.open(rm_p, encoding='utf-8'))
    assert BID not in {i['id'] for i in cat['items']}, '已存在 ' + BID
    assert BID not in {i['id'] for i in br['items']}, '已存在 ' + BID

    cat['items'].append({
        'kind': 'biota', 'id': BID, 'zh': ZH, 'en': 'Fruitland Formation',
        'ma': MA, 'grade': 'A', 'ref': REF, 'blocks': ['wint_s'],
        'group': '恐龙', 'habitat': 'land', 'taxa': TAXA,
        'constrains': CONS, 'source': SRC, 'note': NOTE,
        'between': None, 'states': None, 'width_km': None, 'lonlat': None,
        'palaeolat': None, 'plate_ids': None, 'expect': None, 'T': None, 'P': None,
        'sites': None, 'limit_km': None, 'expect_km': None,
        'detail': [], 'err': None, 'obs': None,
    })

    idx = len(br['items'])
    br['items'].append({'id': BID, 'zh': ZH, 'group': '恐龙', 'hab': 'land',
                        'ma': MA, 'at': [list(a) for a in AT], 'src': 'lib'})

    frames = {f['ma']: f for f in rm['frames']}
    for (t, rid, how, dist, lon, lat) in AT:
        f = frames[t]
        reg = next(r for r in f['regions'] if r['id'] == rid)
        reg.setdefault('bio', []).append([idx, how, dist, lon, lat])

    br['counts']['biota'] = len(br['items'])
    br['counts']['placed'] = sum(1 for i in br['items'] if i.get('at'))
    br['counts']['rows'] = sum(len(i.get('at') or []) for i in br['items'])

    json.dump(cat, io.open(cat_p, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, indent=1)
    json.dump(br, io.open(br_p, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    json.dump(rm, io.open(rm_p, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('新生物群 %s → biota_regions#%d，taxa %d，落点 %s' % (BID, idx, len(TAXA), AT))
    print('catalog %d / biota_regions %d' % (len(cat['items']), len(br['items'])))


if __name__ == '__main__':
    main()
