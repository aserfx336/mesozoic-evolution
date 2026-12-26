# -*- coding: utf-8 -*-
"""分母批次⑦：一次建两个单元。

  bt_udurchukan  俄罗斯阿穆尔乌杜尔坎组（马斯特里赫特 72–66）→ Kerberosaurus（+ 9 个已在库属）
  bt_el_gallo    墨西哥下加州埃尔加约组（晚坎潘 76–72）→ Magnapaulia（+ 12 个已在库属）
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
D = os.path.join(ROOT, 'data')

UNITS = [
    dict(
        bid='bt_udurchukan',
        zh='乌杜尔坎组（俄罗斯阿穆尔，马斯特里赫特期）',
        en='Udurchukan Formation',
        ma=[72, 66], ref=[127.0, 49.5], blocks=['beic'],
        taxa=['Kerberosaurus', 'Amurosaurus', 'Olorotitan', 'Tarbosaurus', 'Troodon',
              'Dromaeosaurus', 'Saurornitholestes', 'Richardoestesia', 'Lindholmemys',
              'Shamosuchus'],
        cons=('黑龙江（阿穆尔河）北岸的河泛平原：克贝洛斯龙与阿穆尔龙、奥罗特坦龙三种鸭嘴龙同层，'
              '暴龙与伤齿龙是掠食者。与南岸中国的嘉荫组（`bt_jiayin`）隔江相对，'
              '是马斯特里赫特期东北亚最完整的两处陆相动物群。'),
        src=('Bolotsky & Godefroit 2004（Kerberosaurus manakini）；Godefroit, Bolotsky & Alifanov 2003'
             '（Amurosaurus riabinini）；Godefroit, Bolotsky & Bolotsky 2003（Olorotitan arharensis）；'
             'PBDB formation=Udurchukan 10 属'),
        note=('B 级。年代取马斯特里赫特 72–66，落 68 与 66 两帧。'
              '**`Kundurosaurus nagornyi`（同组同层，2012 年命名）暂不收**：PBDB 已并入 Kerberosaurus，'
              '且不在本轮分母内，异名关系待定。'),
    ),
    dict(
        bid='bt_el_gallo',
        zh='埃尔加约组（墨西哥下加利福尼亚，晚坎潘）',
        en='El Gallo Formation',
        ma=[76, 72], ref=[-115.5, 29.5], blocks=['wint_s'],
        taxa=['Magnapaulia', 'Basilemys', 'Brachychampsa', 'Compsemys', 'Dicothodon',
              'Exostinus', 'Gallolestes', 'Leidyosuchus', 'Mesodma', 'Naomichelys',
              'Richardoestesia', 'Scotiophryne', 'Stygimys'],
        cons=('下加州半岛的河泛平原：巨保罗龙是已知最大的赖氏龙亚科之一，与鳄类、龟类、'
              '有鳞类和多瘤齿兽同层。这是北美西岸唯一有完整晚坎潘陆相动物群的半岛。'),
        src=('Prieto-Márquez, Chiappe & Benson 2012（Magnapaulia laticaudus，原 "Lambeosaurus" laticaudus）；'
             'Lucas et al.（El Gallo 组地层）；PBDB formation=El Gallo 21 属'),
        note=('B 级。年代取晚坎潘 76–72，落 73 Ma 单帧。'
              '**6 个蛋属（Continuoolithus / Dispersituberoolithus / Prismatoolithus / Spheroolithus / '
              'Tristraguloolithus / Tubercuoolithus）与鳐类 Ptychotrygon 不收**；'
              '`Palaeosaniwa` 本组仅 cf. 记录，按 SOP 不收。'),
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
