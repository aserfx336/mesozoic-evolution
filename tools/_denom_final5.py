# -*- coding: utf-8 -*-
"""分母批次⑩（收尾）：再建 5 个单元。

  bt_moreno        美国加州 Moreno 组（马斯特里赫特 72–66）→ Augustynolophus
  bt_marnes_auzas  法国 Marnes d'Auzas（马斯特里赫特 72–66）→ Canardia
  bt_poudingue     法国诺曼底 Poudingue ferrugineux（阿尔布 110–106）→ Normanniasaurus
  bt_xert          西班牙 Xert 组（阿普特 121–119）→ Tastavinsaurus
  bt_wapiti        加拿大阿尔伯塔 Wapiti 组（坎潘 75–73）→ Boreonykus
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
D = os.path.join(ROOT, 'data')

UNITS = [
    dict(
        bid='bt_moreno', zh='莫雷诺组（美国加州，马斯特里赫特期）', en='Moreno Formation',
        ma=[72, 66], ref=[-120.4, 36.3], blocks=['wint_s'],
        taxa=['Augustynolophus', 'Basilemys'],
        cons=('加州圣华金山谷西缘的海相砂岩：奥氏栉龙的材料是冲进海的尸体，但属种属于'
              '太平洋岸的独立种群，与内陆的埃德蒙顿龙类不同。'),
        src=('Prieto-Márquez et al. 2014（Augustynolophus morrisi，原 "Saurolophus" morrisi）；'
             'PBDB formation=Moreno 13 属'),
        note=('B 级。年代取马斯特里赫特 72–66，落 73/68/66 三帧。'
              '**本组是海相砂岩，13 个属里 11 个是沧龙、蛇颈龙与鲨**，不收；'
              '只收能在陆地生活的 2 个属（与 bt_oxford_clay、bt_blue_lias 同口径）。'),
    ),
    dict(
        bid='bt_marnes_auzas', zh='奥扎斯泥灰岩（法国阿列日，马斯特里赫特期）', en="Marnes d'Auzas",
        ma=[72, 66], ref=[0.9, 43.0], blocks=['cent'],
        taxa=['Canardia', 'Foxemys', 'Iberoccitanemys'],
        cons=('法国西南部的河口—潟湖相泥灰岩：鸭龙是欧洲最晚的赖氏龙亚科之一，'
              '与两种侧颈龟同层，是伊比利亚—法国南部动物省的一部分。'),
        src=('Prieto-Márquez et al. 2013（Canardia garonnensis）；PBDB formation=Marnes d\'Auzas 10 属'),
        note=('B 级。年代取马斯特里赫特 72–66，落 73/68/66 三帧。'
              '同组另有 6 个属是鲨、鳐与硬骨鱼，不收；`Thoracosaurus` 为海生鳄类，亦不收。'),
    ),
    dict(
        bid='bt_poudingue', zh='铁质砾岩（法国诺曼底，阿尔布期）', en='Poudingue ferrugineux',
        ma=[110, 106], ref=[1.1, 49.4], blocks=['cent'],
        taxa=['Normanniasaurus'],
        cons=('诺曼底海岸的铁矿质砾岩：诺曼尼亚龙是法国最古老的泰坦龙形类之一，'
              '仅依脊椎与骨盆建立，但椎体气腔结构足以归入泰坦龙形类。'),
        src=('Le Loeuff, Suteethorn & Buffetaut 2013（Normanniasaurus genceyi）；'
             'PBDB formation=Poudingue ferrugineux'),
        note=('B 级。年代取阿尔布 110–106，落 108 Ma 单帧。PBDB 该组只有 1 个属。'),
    ),
    dict(
        bid='bt_xert', zh='塞尔特组（西班牙特鲁埃尔，阿普特期）', en='Xert Formation',
        ma=[121, 119], ref=[0.1, 40.6], blocks=['iber'],
        taxa=['Tastavinsaurus'],
        cons=('伊比利亚东部的河流相红层：塔斯塔维斯龙是西班牙最完整的早白垩世蜥脚类，'
              '颈椎与前肢形态支持它属于泰坦龙形类的基干位置。'),
        src=('Canudo, Royo-Torres & Cuenca-Bescós 2008（Tastavinsaurus sanzi）；'
             'PBDB formation=Xert'),
        note=('B 级。年代取阿普特 121–119，落 118 Ma 单帧。PBDB 该组只有 1 个属。'),
    ),
    dict(
        bid='bt_wapiti', zh='瓦皮提组（加拿大阿尔伯塔，坎潘期）', en='Wapiti Formation',
        ma=[75, 73], ref=[-118.8, 55.1], blocks=['wint_n'],
        taxa=['Boreonykus', 'Saurornitholestes', 'Richardoestesia', 'Troodon', 'Chirostenotes',
              'Champsosaurus', 'Aspideretoides', 'Axestemys', 'Plesiobaena', 'Cimolodon',
              'Didelphodon', 'Eodelphis', 'Scapherpeton', 'Socognathus'],
        cons=('和平河地区的河泛平原：北方爪龙是当地唯一的驰龙科，动物群整体与同时期的'
              '恐龙公园组相似但更冷、更内陆。'),
        src=('Bell & Currie 2015（Boreonykus certekorum）；PBDB formation=Wapiti 36 属'),
        note=('B 级。年代取坎潘 75–73，落 73 Ma 单帧。'
              '**PBDB 该组混入了上覆古新统的记录**（Trogosus / Hyopsodus / Notharctus 等），'
              '这些属一律不收；另有 5 个足迹属（Saurexallopus / Tetrapodosaurus 等）不收。'
              '`Edmontosaurus` / `Gryposaurus` / `Pachyrhinosaurus` 虽在 PBDB 该组名下，'
              '但属级归属存疑，暂不列入本单元清单。'),
    ),
]


def main():
    cat_p = os.path.join(D, 'biota_catalog.json')
    br_p = os.path.join(D, 'biota_regions_v1.json')
    rm_p = os.path.join(D, 'region_map_v1.json')
    cat = json.load(io.open(cat_p, encoding='utf-8'))
    br = json.load(io.open(br_p, encoding='utf-8'))
    rm = json.load(io.open(rm_p, encoding='utf-8'))
    assert len(br['items']) == len(rm['biota'])
    for u in UNITS:
        BID = u['bid']
        assert BID not in {i['id'] for i in cat['items']}, 'catalog 已有 ' + BID
        assert BID not in {i['id'] for i in br['items']}, 'biota_regions 已有 ' + BID
        assert BID not in {i['id'] for i in rm['biota']}, 'region_map.biota 已有 ' + BID
        cat['items'].append({
            'kind': 'biota', 'id': BID, 'zh': u['zh'], 'en': u['en'],
            'ma': u['ma'], 'grade': 'B', 'ref': u['ref'], 'blocks': u['blocks'],
            'group': '恐龙', 'habitat': 'land', 'taxa': u['taxa'],
            'constrains': u['cons'], 'source': u['src'], 'note': u['note'],
            'between': None, 'states': None, 'width_km': None, 'lonlat': None,
            'palaeolat': None, 'plate_ids': None, 'expect': None, 'T': None, 'P': None,
            'sites': None, 'limit_km': None, 'expect_km': None,
            'detail': [], 'err': None, 'obs': None,
        })
        idx = len(br['items'])
        item = {'id': BID, 'zh': u['zh'], 'group': '恐龙', 'hab': 'land',
                'ma': u['ma'], 'at': [], 'src': 'lib'}
        br['items'].append(dict(item))
        rm['biota'].append(dict(item))
        print('%s → biota_regions#%d，taxa %d' % (BID, idx, len(u['taxa'])))

    br['counts']['biota'] = len(br['items'])
    br['counts']['placed'] = sum(1 for i in br['items'] if i.get('at'))
    br['counts']['rows'] = sum(len(i.get('at') or []) for i in br['items'])
    json.dump(cat, io.open(cat_p, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, indent=1)
    json.dump(br, io.open(br_p, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    json.dump(rm, io.open(rm_p, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('catalog %d / biota_regions %d / region_map.biota %d'
          % (len(cat['items']), len(br['items']), len(rm['biota'])))


if __name__ == '__main__':
    main()
