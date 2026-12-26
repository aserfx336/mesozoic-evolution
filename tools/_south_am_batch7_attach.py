# -*- coding: utf-8 -*-
"""南美第七批：把新属挂到生物群，并新建 6 个生物群（三层同写）。

三层数据链（必须三处同写）：
  biota_catalog.json   物种群条目（taxa / ma / ref / 引文）
  biota_regions_v1.json  at = [时刻, 区号, 归属方式, 距离, 经度, 纬度]
  region_map_v1.json    region['bio'] 追加 [biota_regions 序号, "in", 0, lon, lat]
注意：region_map 的索引指向 **biota_regions.items 的序号**，不是 catalog。
"""
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
D = os.path.join(ROOT, 'data')

# 已有生物群：直接并入 taxa（地理锚点沿用原条目）
ATTACH = {
    'bt_santamaria': ['Therioherpeton', 'Aleodon', 'Candelariodon'],
    'bt_loscolorados': ['Powellvenator', 'Coloradisuchus', 'Hemiprotosuchus',
                        'Pseudhesperosuchus', 'Neoaetosauroides', 'Olkasuchus',
                        'Chaliminia', 'Tessellatia', 'Palaeochersis'],
    'bt_ischigualasto': ['Trialestes', 'Aetosauroides', 'Ignotosaurus',
                         'Incertovenator', 'Diegocanis', 'Ecteninion', 'Pseudochampsa'],
    'bt_chananares': ['Luperosuchus', 'Tarjadia'],
    'bt_canadon_asfalto': ['Melkamter', 'Sphenocondor', 'Asfaltomylos'],
    'bt_huincul': ['Chakisaurus', 'Astigmasaura', 'Bustingorrytitan', 'Chucarosaurus',
                   'Overoraptor', 'Tralkasaurus', 'Huinculsaurus', 'Andesaurus',
                   'Nopcsaspondylus', 'Jakapil', 'Campananeyen', 'Avitabatrachus'],
    'bt_allen': ['Niebla'],
    'bt_brazil_bauru': ['Arrudatitan', 'Gasparinisuchus', 'Labidiosuchus',
                        'Peiropemys', 'Pricemys', 'Pristiguana'],
    'bt_santana': ['Araripedactylus', 'Ludodactylus', 'Barbosania'],
    'bt_caiua': ['Gueragama'],
    'bt_cerro_barcino': ['Chubutemys'],
    'bt_dorotea': ['Yeutherium'],
    'bt_el_brete': ['Noterpeton', 'Saltenia', 'Elbretornis'],
    'bt_lacolonia': ['Argentodites'],
    'bt_anacleto': ['Chadititan', 'Pitekunsaurus'],
    'bt_bajo_carpa': ['Llukalkan', 'Diuqin', 'Traukutitan'],
    'bt_portezuelo': ['Pamparaptor', 'Argentinadraco'],
    'bt_chinle': ['Chindesaurus'],
    'bt_kayenta': ['Kayentavenator', 'Segisaurus'],
    'bt_clarens': ['Aardonyx'],
    'bt_upper_elliot': ['Antetonitrus', 'Euskelosaurus', 'Blikanasaurus'],
    'bt_posidonia': ['Emausaurus'],
    'bt_pant_y_ffynnon': ['Camelotia'],
}

# 新建生物群：(id, zh, en, ma, ref, blocks, group, taxa, constrains, source, note, at)
NEWBIOTA = [
    ('bt_bajo_barreal', '巴霍巴雷阿尔组（阿根廷丘布特，森诺曼—土伦）',
     'Bajo Barreal Formation', [96, 91], [-69.6, -45.3], ['pata'], '恐龙',
     ['Epachthosaurus', 'Xenotarsosaurus', 'Aniksosaurus', 'Katepensaurus', 'Campylodoniscus'],
     '圣豪尔赫湾盆地中白垩世陆相组合：沉重龙产出已知最完整的泰坦巨龙类骨架之一，'
     '阿尼科龙与异踝龙代表小型虚骨龙类与中型阿贝力龙科两个掠食层级',
     'Powell 1990（Epachthosaurus sciuttoi）；Martínez & Novas 2006（Aniksosaurus darwini）；'
     'Ibiricu et al. 2013（Katepensaurus goicoecheai）',
     'A 级。原与 Lago Colhué Huapí 组混用，2016 年后后者独立成组，本条目只保留巴霍巴雷阿尔组。',
     [(93, 'R60', 'in', 0, -46.6, -49.7)]),
    ('bt_lago_colhue', '拉戈科尔韦瓦皮组（阿根廷丘布特，坎潘—马斯特里赫特）',
     'Lago Colhué Huapí Formation', [75, 70], [-68.6, -45.5], ['pata'], '恐龙',
     ['Argyrosaurus', 'Elaltitan', 'Secernosaurus'],
     '丘布特省最晚白垩世组合：银龙与埃拉尔泰坦龙代表泰坦巨龙类两支不同的巨型化路线，'
     '与鸭嘴龙类 Secernosaurus 共存',
     'Lydekker 1893（Argyrosaurus superbus）；Mannion & Otero 2012（Elaltitan lilloi）；'
     'Casal et al. 2016（分组修订）',
     'A 级。原先这些属都被记在巴霍巴雷阿尔组，Casal et al. 2016 划出更年轻的 Lago Colhué Huapí 组。',
     [(73, 'R60', 'in', 0, -52.4, -50.6)]),
    ('bt_los_llanos', '洛斯利亚诺斯组（阿根廷拉里奥哈，坎潘）',
     'Los Llanos Formation', [83, 72], [-66.8, -30.0], ['pata'], '恐龙',
     ['Vitosaura'],
     '阿根廷西北部唯一的坎潘期阿贝力龙科记录，与泰坦巨龙类颅后骨骼同层，'
     '指示该科在巴塔哥尼亚之外的分布',
     'Jiménez Velandia et al. 2025, Ameghiniana 62(5)（Vitosaura colozacani）',
     'B 级。标本为部分躯干与腰带，系统位置不稳，但地层与组合可靠。',
     [(83, 'R60', 'in', 0, -49.2, -48.3), (78, 'R60', 'in', 0, -49.2, -48.3),
      (73, 'R60', 'in', 0, -52.4, -50.6)]),
    ('bt_uruguay_guichon', '吉琼组（乌拉圭派桑杜，晚白垩）',
     'Guichón Formation', [90, 72], [-57.5, -31.5], ['para'], '恐龙',
     ['Udelartitan', 'Mesetasaurus'],
     '乌拉圭晚白垩世至少有两个泰坦巨龙类支系（萨尔塔龙超科与风神龙类），'
     '说明当地不是单一孤立的巨型植食者种群',
     'Soto et al. 2024, Cretaceous Research（Udelartitan celeste）；'
     'Soto Núñez et al. 2026, Ameghiniana（Mesetasaurus protector）',
     'B 级。化石为尾椎与蛋壳，属级鉴定可靠、种级对比有限。',
     [(88, 'R60', 'in', 0, -47.9, -48.9), (83, 'R60', 'in', 0, -49.2, -48.3),
      (78, 'R60', 'in', 0, -49.2, -48.3), (73, 'R60', 'in', 0, -52.4, -50.6)]),
    ('bt_portland', '波特兰组（美国康涅狄格，早侏罗）',
     'Portland Formation', [199, 190], [-72.6, 41.6], ['appl'], '恐龙',
     ['Anchisaurus'],
     '纽瓦克超群最上部的陆相组合：安琪龙是北美最早被命名的恐龙之一，'
     '与兽脚类足迹共生，指示早侏罗世劳亚东岸的河泛平原',
     'Marsh 1885（Anchisaurus polyzelus）；Yates 2010（属级修订）',
     'B 级。骨架多已损毁，现仅存颅后残部，但层位与归属稳定。',
     [(198, 'R01', 'in', 0, -44.0, 29.3), (193, 'R01', 'in', 0, -44.6, 31.3)]),
    ('bt_villa_leyva_dino', '莱瓦镇陆相脊椎动物（哥伦比亚，早白垩）',
     'Villa de Leyva land vertebrates', [130, 125], [-73.5, 5.6], ['amaz'], '恐龙',
     ['Padillasaurus'],
     '帕哈组是海相地层，唯一的陆生脊椎动物是腕龙科帕迪亚龙，说明早白垩世南美北部'
     '仍有腕龙科存活，且尸体被冲入浅海埋藏',
     'Carballido et al. 2015, J Vertebr Paleontol（Padillasaurus leivaensis）',
     'B 级。仅一节背椎，但乌喙骨—椎体构造足以归入腕龙科。',
     [(128, 'R12', 'in', 0, -41.7, 1.1)]),
]


def main():
    cat_path = os.path.join(D, 'biota_catalog.json')
    br_path = os.path.join(D, 'biota_regions_v1.json')
    rm_path = os.path.join(D, 'region_map_v1.json')

    cat = json.load(io.open(cat_path, encoding='utf-8'))
    br = json.load(io.open(br_path, encoding='utf-8'))
    rm = json.load(io.open(rm_path, encoding='utf-8'))
    by_id = {it['id']: it for it in cat['items']}

    n = 0
    for bid, taxa in ATTACH.items():
        it = by_id[bid]
        for t in taxa:
            if t not in it['taxa']:
                it['taxa'].append(t)
                n += 1
    print('并入已有生物群', n, '个属')

    frames = {f['ma']: f for f in rm['frames']}
    for (bid, zh, en, ma, ref, blocks, group, taxa, cons, src, note, at) in NEWBIOTA:
        assert bid not in by_id, '已存在 ' + bid
        cat['items'].append({
            'kind': 'biota', 'id': bid, 'zh': zh, 'en': en, 'ma': ma, 'grade': 'B',
            'ref': ref, 'blocks': blocks, 'group': group, 'habitat': 'land',
            'taxa': taxa, 'constrains': cons, 'source': src, 'note': note,
            'between': None, 'states': None, 'width_km': None, 'lonlat': None,
            'palaeolat': None, 'plate_ids': None, 'expect': None, 'T': None, 'P': None,
            'sites': None, 'limit_km': None, 'expect_km': None,
            'detail': None, 'err': None, 'obs': None,
        })
        idx = len(br['items'])
        br['items'].append({'id': bid, 'zh': zh, 'group': group, 'hab': 'land',
                            'ma': ma, 'at': [list(a) for a in at], 'src': 'lib'})
        for (t, rid, how, dist, lon, lat) in at:
            f = frames.get(t)
            assert f, '帧不存在 %d' % t
            reg = [r for r in f['regions'] if r['id'] == rid]
            assert reg, '区不存在 %s@%d' % (rid, t)
            reg = reg[0]
            reg.setdefault('bio', [])
            reg['bio'].append([idx, how, 0, lon, lat])
        print('新生物群', bid, '→ biota_regions#%d' % idx, '帧', [a[0] for a in at])

    br['counts']['biota'] = len(br['items'])
    br['counts']['placed'] = sum(1 for i in br['items'] if i.get('at'))
    br['counts']['rows'] = sum(len(i.get('at') or []) for i in br['items'])

    json.dump(cat, io.open(cat_path, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, indent=1)
    json.dump(br, io.open(br_path, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    json.dump(rm, io.open(rm_path, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, separators=(',', ':'))
    print('catalog', len(cat['items']), 'biota_regions', len(br['items']))


if __name__ == '__main__':
    main()
