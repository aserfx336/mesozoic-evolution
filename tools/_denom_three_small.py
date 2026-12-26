# -*- coding: utf-8 -*-
"""分母批次⑧：一次建三个单元（4 个新属）。

  bt_mooreville   美国阿拉巴马 Mooreville Chalk（桑托—早坎潘 86–80）→ Lophorhothon / Eotrachodon
  bt_pawpaw       美国德州 Pawpaw 组（阿尔布 106–100）→ Texasetes
  bt_seonso       韩国宝城 Seonso 砾岩（坎潘 84–80）→ Koreanosaurus

三处原先都只有借调、没有 own 源；Mooreville 是阿巴拉契亚陆块唯一的本土恐龙组合。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
D = os.path.join(ROOT, 'data')

UNITS = [
    dict(
        bid='bt_mooreville',
        zh='摩尔维尔白垩（美国阿拉巴马，桑托—早坎潘）',
        en='Mooreville Chalk',
        ma=[86, 80], ref=[-87.5, 33.0], blocks=['appl'],
        taxa=['Lophorhothon', 'Eotrachodon', 'Saurornitholestes', 'Naomichelys'],
        cons=('墨西哥湾东岸的白垩质陆表海沉积。恐龙材料是被冲进海的尸体，但属种是**阿巴拉契亚陆块'
              '本土的**：冠长鼻龙与始糙齿龙都不见于西部内陆，支持白垩纪晚期北美被西部内陆海道'
              '分成两个互不往来的动物区。'),
        src=('Langston 1960（Lophorhothon atopus）；Prieto-Márquez, Erickson & Ebersole 2016'
             '（Eotrachodon orientalis）；PBDB formation=Mooreville Chalk 48 属'),
        note=('B 级。年代取桑托—早坎潘 86–80，落 83 Ma 单帧。'
              '**本组是海相白垩，48 个属里绝大多数是鱼、鲨、沧龙与海龟**，按硬规则一律不收；'
              '只收能在陆地生活的 4 个属（与 bt_niobrara、bt_oxford_clay 同口径）。'
              '`Naomichelys` 是陆生龟，随尸体冲入。'),
    ),
    dict(
        bid='bt_pawpaw',
        zh='波波组（美国德州，阿尔布期）',
        en='Pawpaw Formation',
        ma=[106, 100], ref=[-97.4, 30.6], blocks=['appl'],
        taxa=['Texasetes'],
        cons=('沃希托—墨西哥湾沿岸的浅海砂泥岩：德克萨斯龙是北美南部少数阿尔布期甲龙类之一，'
              '材料为零散甲片与颅后骨骼，但甲片形态足以建属。'),
        src=('Coombs 1995（Texasetes pleurohalio）；PBDB formation=Pawpaw 6 属'),
        note=('B 级。年代取阿尔布 106–100，落 103 Ma 单帧。'
              '**同组另 5 个属全是鲨与鳐**，按硬规则不收，故本单元只有 1 个属——'
              '这是筛选结果，不是漏抄。'),
    ),
    dict(
        bid='bt_seonso',
        zh='仙所砾岩（韩国宝城，坎潘期）',
        en='Seonso Conglomerate',
        ma=[84, 80], ref=[127.0, 34.7], blocks=['jiao'],
        taxa=['Koreanosaurus'],
        cons=('庆尚盆地西南缘的砾岩—砂岩：韩国龙是朝鲜半岛第一个由躯干骨骼（而非牙齿或足迹）'
              '建立的恐龙属，坐骨与股骨的形态把它放在棱齿龙类一支。'),
        src=('Huh et al. 2011（Koreanosaurus boseongensis）；PBDB formation=Seonso Conglomerate'),
        note=('B 级。年代取坎潘 84–80，落 83 Ma 单帧。'
              '庆尚盆地此前只有 `bt_ilseongsan`（113–94）与足迹点，坎潘期这一段是全空的，本单元补上。'),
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
