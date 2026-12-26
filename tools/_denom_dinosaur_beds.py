# -*- coding: utf-8 -*-
"""分母批次④：新建马拉维恐龙层 `bt_dinosaur_beds`（马拉维姆瓦卡松古提，早白垩）。

一簇三属（Malawisaurus / Karongasaurus / Malawisuchus），非洲大裂谷西支最早的白垩纪
陆相脊椎动物群；此前全库该组没有单元，`bt_galula`（坦桑尼亚 100–95）太年轻接不住。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
D = os.path.join(ROOT, 'data')

BID = 'bt_dinosaur_beds'
ZH = '恐龙层（马拉维姆瓦卡松古提，早白垩）'
EN = 'Dinosaur Beds'
MA = [122, 113]
REF = [34.0, -13.0]
BLOCKS = ['tanz']

TAXA = ['Malawisaurus', 'Karongasaurus', 'Malawisuchus']

CONS = ('马拉维裂谷西支的河泛平原红层：马拉维龙是非洲最早命名的泰坦龙类之一，'
        '卡龙加龙仅依一件齿骨与牙齿建立，马拉维鳄是小型陆生鳄形类。'
        '这是撒哈拉以南非洲在白垩纪最早的陆相脊椎动物群，比坦桑尼亚的加卢拉组早约 2000 万年。')
SRC = ('Haughton 1925（"Gigantosaurus" dixeyi 原始材料）；Jacobs et al. 1993（Dinosaur Beds 地层与年代）；'
       'Gomani 1997（Malawisuchus mwakasyungutiensis）；Gomani 2005（Malawisaurus dixeyi 修订、'
       'Karongasaurus gittelmani）；PBDB formation=Dinosaur Beds 4 属')
NOTE = ('B 级。年代取巴列姆—阿普特期 121.4–113.2，四舍五入为 122–113，落 118 与 113 两帧。'
        '组内另有龟类（Platycheloides）与鱼类（Mawsonia 等）未在 PBDB 该组名下单独列出，故不入清单。'
        'Karongasaurus 材料仅一件齿骨与数枚牙齿，属级有效但鉴别特征有限，体重按泰坦龙类幼体尺度外推。')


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
