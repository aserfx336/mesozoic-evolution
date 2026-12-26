# -*- coding: utf-8 -*-
"""分母批次⑥：一次建两个单元。

  bt_javkhlant     蒙古东戈壁 Javkhlant 组（桑托期 86–84）→ Yamaceratops / Albinykus（+ 已在库的 Haya）
  bt_ukureyskaya   俄罗斯外贝加尔 Ukureyskaya 组（巴通期 168–165）→ Kulindadromeus

两个都是「一簇≥1 属、全库无单元」。Javkhlant 的 Tamirkhan 因五字段不足不收（见 note）。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
D = os.path.join(ROOT, 'data')

UNITS = [
    dict(
        bid='bt_javkhlant',
        zh='贾夫赫兰特组（蒙古东戈壁，桑托期）',
        en='Javkhlant Formation',
        ma=[86, 84], ref=[109.2, 43.5], blocks=['mong'],
        taxa=['Haya', 'Yamaceratops', 'Albinykus'],
        cons=('东戈壁的河泛平原红层：阎王角龙是最小的新角龙类之一，游光爪龙是阿瓦拉慈龙类的'
              '小型成员，何耶龙是已知最完整的基干鸟脚类之一。三者同层，构成桑托期蒙古的'
              '「小型植食—食虫」组合，与同时期的坎潘期大型动物群明显不同。'),
        src=('Makovicky & Norell 2006（Yamaceratops dorngobiensis）；Nesbitt et al. 2011（Albinykus baatar）；'
             'Makovicky et al. 2011（Haya griva）；PBDB formation=Javkhlant 4 属'),
        note=('B 级。年代取桑托期 86–84，落 83 Ma 单帧。'
              '**`Tamirkhan balcarceli` 不收**：PBDB 仅 1 条记录、科级未定，食性与体重都没有可靠依据，'
              '按 SOP「五字段缺一不入库」处理。`Albinykus` 的食性按阿瓦拉慈龙类的颌骨与牙齿形态记 insect。'),
    ),
    dict(
        bid='bt_ukureyskaya',
        zh='乌库列伊组（俄罗斯外贝加尔，中侏罗）',
        en='Ukureyskaya Formation',
        ma=[168, 165], ref=[108.8, 51.3], blocks=['mong'],
        taxa=['Kulindadromeus'],
        cons=('外贝加尔的湖相凝灰质泥岩：库琳达奔龙是**第一种确认带羽毛的鸟臀类**，'
              '体表同时保存丝状羽毛与鳞片，把羽毛的起源从兽脚类推到鸟臀类的共同祖先。'),
        src=('Godefroit et al. 2014, Science（Kulindadromeus zabaikalicus）；'
             'PBDB formation=Ukureyskaya 4 属'),
        note=('B 级。年代取巴通期 168–165，落 168 与 163 两帧。'
              '**同组另三个「属」判为异名或不收**：`Kulindapteryx`（Alifanov & Saveliev 2014）与'
              '`Daurosaurus`（同文）是同一层、同一材料的另立名，现普遍视为 *Kulindadromeus* 的次异名，'
              '按「存疑异名只收命名最早者」记 `~`；`Lepidocheirosaurus` 归属存疑，暂不收。'),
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
