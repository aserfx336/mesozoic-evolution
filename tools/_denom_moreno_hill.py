# -*- coding: utf-8 -*-
"""分母批次②：新建莫雷诺山组 `bt_moreno_hill`（美国新墨西哥 Zuni 盆地，土仑期）。

为什么建这个单元：`data/dino_denominator.json` 的 48 个真候选里，`Nothronychus` 与
`Zuniceratops` 同属一个产出组，而全库该组没有单元——「一簇一单元」的标准情形。

组内 5 属入库、1 属排除（`Melvius` 是弓鳍鱼，淡水鱼不收）。
落点由 `tools/place_biota.py` 按 ref 做古坐标旋转后写入，不手抄邻组坐标。
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
D = os.path.join(ROOT, 'data')

BID = 'bt_moreno_hill'
ZH = '莫雷诺山组（美国新墨西哥，土仑期）'
EN = 'Moreno Hill Formation'
MA = [94, 90]
REF = [-108.6, 34.6]
BLOCKS = ['wint_s']

TAXA = ['Nothronychus', 'Zuniceratops', 'Suskityrannus', 'Jeyawati', 'Edowa']

CONS = ('Zuni 盆地的河泛平原—火山灰泥岩组合：镰刀龙类的懒爪龙、基干角龙类的祖尼角龙、'
        '基干暴龙类的祖尼暴龙、基干鸭嘴龙类的黑亚瓦提龙与贝恩龟类的 Edowa 同层产出。'
        '这是北美西南部土仑期唯一有完整动物群的陆相组，三条恐龙支系在这里都还处在「基干」阶段，'
        '比坎潘期的同类小一个数量级。')
SRC = ('Wolfe & Kirkland 1998（Zuniceratops christopheri）；Kirkland & Wolfe 2001'
       '（Nothronychus mckinleyi）；McDonald, Wolfe & Kirkland 2010（Jeyawati rugoculus）；'
       'Nesbitt et al. 2019（Suskityrannus hazelae）；Adrian et al. 2022（Edowa zuniensis）；'
       'PBDB formation=Moreno Hill 6 属')
NOTE = ('B 级。年代按土仑期 93.9–89.8 取整为 94–90，落在单帧 93 Ma。'
        '**组内唯一的鱼 Melvius 是弓鳍鱼（淡水鱼），按硬规则不收**；'
        'Nothronychus 另产于犹他 Tropic Shale（N. graffami），属级区间取两地产出并集。'
        'Zuni 盆地与犹他 Straight Cliffs 同属 wint_s 块，93 Ma 同落 R09。')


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

    # region_map.biota 与 biota_regions 等长逐位对齐：同步追加同形记录，at 先留空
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
    print('新单元 %s → biota_regions#%d，taxa %d；at 待 place_biota 计算' % (BID, idx, len(TAXA)))
    print('catalog %d / biota_regions %d / region_map.biota %d'
          % (len(cat['items']), len(br['items']), len(rm['biota'])))


if __name__ == '__main__':
    main()
