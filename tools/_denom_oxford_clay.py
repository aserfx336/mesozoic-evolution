# -*- coding: utf-8 -*-
"""分母批次③：新建牛津黏土组 `bt_oxford_clay`（英国牛津郡，卡洛夫—牛津期）。

牛津黏土组本身是**陆表海泥**（海生爬行类、鱼、菊石为主），恐龙是冲积搬运进来的
零星尸体。本单元只收**陆生属**——与 `bt_niobrara`（尼奥布拉拉白垩）同一处理口径：
组名是海相，但只挂落在陆地上生活的类群，海生爬行类与鱼类按硬规则一律不收。

5 属入库：Eustreptospondylus / Metriacanthosaurus / Loricatosaurus / Sarcolestes /
Cetiosauriscus。`Lexovisaurus`、`Marmarospondylus`、`Cetiosaurus` 不收（见 note）。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
D = os.path.join(ROOT, 'data')

BID = 'bt_oxford_clay'
ZH = '牛津黏土组恐龙动物群（英国牛津郡，中侏罗）'
EN = 'Oxford Clay Formation'
MA = [165, 160]
REF = [-1.0, 52.0]
BLOCKS = ['cent']

TAXA = ['Eustreptospondylus', 'Metriacanthosaurus', 'Loricatosaurus',
        'Sarcolestes', 'Cetiosauriscus']

CONS = ('英国中侏罗陆表海泥中的恐龙组合：美扭椎龙与中棘龙是两个体量级的掠食者，'
        '铠甲龙与窃肉龙代表剑龙与甲龙两支，似鲸龙是唯一的大型植食者。'
        '恐龙材料全部来自 Peterborough、Weymouth 与 Summertown 三处采坑，个体多不完整。')
SRC = ('von Huene 1926 / Walker 1964（Eustreptospondylus oxoniensis，1964 年重新清修后确立）；'
       'von Huene 1923（Metriacanthosaurus parkeri，原归 "Megalosaurus"）；'
       'Maidment, Norman, Barrett & Upchurch 2008（Loricatosaurus priscus，并指出 Lexovisaurus 为疑名）；'
       'Lydekker 1893（Sarcolestes leedsi）；Woodward 1905 / Charig 1980（Cetiosauriscus stewarti）；'
       'PBDB formation=Oxford Clay 49 属')
NOTE = ('B 级。年代取卡洛夫—牛津期 165–160，落单帧 163 Ma。'
        '**本组是陆表海泥，不是陆相沉积**——海生爬行类（蛇颈龙、鱼龙、地龙、海鳄）与鱼类'
        '按硬规则一律不收，只收能在陆地上生存的 5 个属，故 habitat 记 land（与 bt_niobrara 同口径）。'
        '`Lexovisaurus durobrivensis` 按 Maidment et al. 2008 判为疑名，其材料已部分转入 Loricatosaurus，不收；'
        '`Marmarospondylus` 仅一段背椎、长期视为疑名，不收；`Cetiosaurus` 的牛津黏土记录多系'
        '牛津期标本误归（模式种 C. oxoniensis 出自巴通期 Stonesfield），且该属已在库，不收。')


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
    assert len(br['items']) == len(rm['biota']), '两张表长度已不等，先查再动'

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
    print('新单元 %s → biota_regions#%d，taxa %d；at 待 place_biota 计算' % (BID, idx, len(TAXA)))
    print('catalog %d / biota_regions %d / region_map.biota %d'
          % (len(cat['items']), len(br['items']), len(rm['biota'])))


if __name__ == '__main__':
    main()
