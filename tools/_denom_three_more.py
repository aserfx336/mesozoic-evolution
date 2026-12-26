# -*- coding: utf-8 -*-
"""分母批次⑨-b：再建三个单元。

  bt_cutzamala        墨西哥格雷罗 Cutzamala（桑托 86–84）→ Huehuecanauhtlus
  bt_fort_crittenden  美国亚利桑那 Fort Crittenden 组（坎潘 76–72）→ Crittendenceratops
  bt_blue_lias        英国莱斯特郡 Blue Lias（赫塘—辛涅缪尔 201–199）→ Sarcosaurus
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
D = os.path.join(ROOT, 'data')

UNITS = [
    dict(
        bid='bt_cutzamala',
        zh='库察马拉组（墨西哥格雷罗，桑托期）',
        en='Cutzamala Formation',
        ma=[86, 84], ref=[-99.5, 18.0], blocks=['wint_s'],
        taxa=['Huehuecanauhtlus'],
        cons=('墨西哥南部格雷罗州的河泛平原红层：古鸭龙是北美南部最早的鸭嘴龙超科之一，'
              '与北方的 Bactrosaurus 类同源，支持桑托期亚洲—北美之间仍有陆桥。'),
        src=('Ramírez-Velasco et al. 2012（Huehuecanauhtlus tiquichensis）；PBDB formation=Cutzamala'),
        note=('B 级。年代取桑托期 86–84，落 83 Ma 单帧。'
              'PBDB 该组只有 1 个属——这是真实情况，不是漏抄。'),
    ),
    dict(
        bid='bt_fort_crittenden',
        zh='克里滕登堡组（美国亚利桑那，坎潘期）',
        en='Fort Crittenden Formation',
        ma=[76, 72], ref=[-110.7, 31.6], blocks=['wint_s'],
        taxa=['Crittendenceratops', 'Adocus', 'Plastomenus'],
        cons=('亚利桑那南部的河湖相红层：克里滕登角龙是尖角龙亚科在北美西南缘的唯一年代明确记录，'
              '与鳄类、龟类同层。这一带在白垩纪晚期属于科迪勒拉前缘的孤立盆地。'),
        src=('Dalman et al. 2018（Crittendenceratops krzyzanowskii）；PBDB formation=Fort Crittenden 8 属'),
        note=('B 级。年代取坎潘 76–72，落 73 Ma 单帧。'
              '**同组另 5 个属是鱼（Lepidotes / Lepisosteus / Melvius / Pachyrhizodus / Palaeolabrus）**，不收。'),
    ),
    dict(
        bid='bt_blue_lias',
        zh='蓝灰岩组恐龙与植龙（英国莱斯特，早侏罗）',
        en='Blue Lias',
        ma=[201, 199], ref=[-1.3, 52.7], blocks=['cent'],
        taxa=['Sarcosaurus', 'Mystriosuchus'],
        cons=('英格兰中部的下里阿斯统灰岩：肉龙是欧洲最早的基干新兽脚类之一，'
              '与迷鳄、鱼龙、蛇颈龙同层。恐龙与植龙的材料都来自河口—浅海相，属陆源冲入。'),
        src=('Andrews 1921（Sarcosaurus woodi）；Ezcurra et al. 2021（Sarcosaurus 的颅后修订）；'
             'PBDB formation=Blue Lias 18 属'),
        note=('B 级。年代取赫塘—辛涅缪尔 201–199，落 198 Ma 单帧。'
              '**本组是海相灰岩，18 个属里绝大多数是鱼龙、蛇颈龙与海鳄**，按硬规则不收；'
              '只收能在陆地/淡水生活的 2 个属（与 bt_oxford_clay、bt_niobrara 同口径）。'),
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
