# -*- coding: utf-8 -*-
"""分母批次⑤：新建福尔莫斯特组 `bt_foremost`（加拿大阿尔伯塔，早坎潘）。

一簇三属（Thanatotheristes / Colepiocephale / Xenoceratops），加 21 个已在库的
陆生属（龟、鳄形、有鳞、两栖、哺乳）。此前全库该组无单元；`bt_oldman`（79–77）
虽同区同帧，但属表完全不同，不能互相顶替。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
D = os.path.join(ROOT, 'data')

BID = 'bt_foremost'
ZH = '福尔莫斯特组（加拿大阿尔伯塔，早坎潘）'
EN = 'Foremost Formation'
MA = [80, 77]
REF = [-111.5, 49.5]
BLOCKS = ['wint_n']

TAXA = [
    # 恐龙（3 个新属）
    'Thanatotheristes', 'Colepiocephale', 'Xenoceratops',
    # 恐龙（已在库）
    'Dromaeosaurus', 'Saurornitholestes', 'Richardoestesia', 'Paronychodon',
    # 龟
    'Adocus', 'Basilemys', 'Naomichelys',
    # 离龙 / 有鳞
    'Champsosaurus', 'Colpodontosaurus', 'Leptochamops', 'Odaxosaurus', 'Palaeosaniwa',
    # 两栖
    'Albanerpeton', 'Opisthotriton', 'Scapherpeton',
    # 哺乳形类
    'Cimolestes', 'Cimolodon', 'Cimolomys', 'Eodelphis', 'Meniscoessus', 'Turgidodon',
]

CONS = ('西加拿大盆地下部三角洲—沼泽相：死掠龙是当时北美最南端的暴龙亚科，'
        '异角龙与结头龙代表两种截然不同的植食者（大型尖角龙亚科 / 小型肿头龙类），'
        '驰龙类三属同域共存。微体化石里龟、有鳞类与哺乳形类占多数。')
SRC = ('Voris, Therrien, Zelenitsky & Brown 2020（Thanatotheristes degrootorum）；'
       'Sullivan 2003（Colepiocephale lambei）；Ryan, Evans & Shepherd 2012（Xenoceratops foremostensis）；'
       'Larson & Currie 2013（Foremost 微体脊椎动物群）；PBDB formation=Foremost 43 属')
NOTE = ('B 级。年代取早坎潘 80–77，按 5 Myr 网格落 78 Ma 单帧——**与 `bt_oldman`（79–77）同帧同区**，'
        '两者会被合并到同一区实例里，这是网格精度所限（同盆地相邻组差不到一帧），不是挂错。'
        '注：Foremost 组的 43 属里 19 个是鲨、鳐与硬骨鱼，另有 Hesperornis（海生鸟），按硬规则不收。')


def main():
    cat_p = os.path.join(D, 'biota_catalog.json')
    br_p = os.path.join(D, 'biota_regions_v1.json')
    rm_p = os.path.join(D, 'region_map_v1.json')
    cat = json.load(io.open(cat_p, encoding='utf-8'))
    br = json.load(io.open(br_p, encoding='utf-8'))
    rm = json.load(io.open(rm_p, encoding='utf-8'))

    assert BID not in {i['id'] for i in cat['items']}, 'catalog 已有 ' + BID
    assert BID not in {i['id'] for i in br['items']}, 'biota_regions 已有 ' + BID
    assert BID not in {i['id'] for i in rm['biota']}, 'region_map.biota 已有 ' + BID
    assert len(br['items']) == len(rm['biota']), '两张表长度已不等'

    cat['items'].append({
        'kind': 'biota', 'id': BID, 'zh': ZH, 'en': EN,
        'ma': MA, 'grade': 'B', 'ref': REF, 'blocks': BLOCKS,
        'group': '恐龙', 'habitat': 'land', 'taxa': TAXA,
        'constrains': CONS, 'source': SRC, 'note': NOTE,
        'between': None, 'states': None, 'width_km': None, 'lonlat': None,
        'palaeolat': None, 'plate_ids': None, 'expect': None, 'T': None, 'P': None,
        'sites': None, 'limit_km': None, 'expect_km': None,
        'detail': [], 'err': None, 'obs': None,
    })

    idx = len(br['items'])
    br['items'].append({'id': BID, 'zh': ZH, 'group': '恐龙', 'hab': 'land',
                        'ma': MA, 'at': [], 'src': 'lib'})
    rm['biota'].append({'id': BID, 'zh': ZH, 'group': '恐龙', 'hab': 'land',
                        'ma': MA, 'at': [], 'src': 'lib'})

    br['counts']['biota'] = len(br['items'])
    br['counts']['placed'] = sum(1 for i in br['items'] if i.get('at'))
    br['counts']['rows'] = sum(len(i.get('at') or []) for i in br['items'])

    json.dump(cat, io.open(cat_p, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, indent=1)
    json.dump(br, io.open(br_p, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    json.dump(rm, io.open(rm_p, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('新单元 %s → biota_regions#%d，taxa %d' % (BID, idx, len(TAXA)))
    print('catalog %d / biota_regions %d / region_map.biota %d'
          % (len(cat['items']), len(br['items']), len(rm['biota'])))


if __name__ == '__main__':
    main()
