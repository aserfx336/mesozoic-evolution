# -*- coding: utf-8 -*-
"""南美第八批（2026-11-14 晚）：按「列表页 + 近两年新命名」补 25 个属。

来源：
- 南美恐龙属级名录（us-wikipedia / wikiwand 镜像，2026 年版）逐条比对，找出库里缺的属
- 各层位维基条目（Chorrillo、Adamantina、Bauru、Itapecuru…）的最新动物群表
- 2024–2026 年新命名：Navaornis（Nature 2024）、Tametara（Nature 2026）、
  Kank（JVP 2026）、Rinconraptor（Palaeontol Electron 2026）、Dasosaurus（JSP 2026）

年代写进 range_manual.py，与生物群 ma 解绑。
"""
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
D = os.path.join(ROOT, 'data')
GT_PATH = os.path.join(HERE, 'guild_traits.py')
RM_PATH = os.path.join(HERE, 'range_manual.py')

# (属名, 中文名, 体重kg, 食性, 觅食层, 类群, 可靠度, 说明, lo, hi, 年代出处)
NEW = [
    # ── 三叠纪 ────────────────────────────────────────────────
    ('Ingentia', '巨体龙', 10000, 'herb', 1, '蜥脚形类', 'clade',
     '阿根廷圣胡安省克夫拉达德尔巴罗组；莱森龙科，体长 7–10 m、约 10 t，是已知最早达到巨型化的蜥脚形类；骨组织呈季节性生长、椎体高度气腔化，说明鸟类式气囊在三叠纪末已出现（Apaldetti et al. 2018, Nat Ecol Evol）',
     227.0, 205.0, '阿根廷圣胡安省克夫拉达德尔巴罗组（诺利晚期—瑞替期）'),
    # ── 侏罗纪 ────────────────────────────────────────────────
    ('Amygdalodon', '杏仁齿龙', 15000, 'herb', 1, '蜥脚类', 'clade',
     '阿根廷丘布特省塞罗卡内雷罗组；真蜥脚类，仅知牙齿、椎体与肋骨，牙齿匙形、边缘具细锯齿（Cabrera 1947）',
     179.0, 175.0, '阿根廷丘布特省塞罗卡内雷罗组（托阿尔期）'),
    # ── 阿根廷早白垩 ──────────────────────────────────────────
    ('Genyodectes', '咬颌龙', 1000, 'carn', 0, '兽脚类', 'clade',
     '阿根廷丘布特省塞罗巴尔西诺组；角鼻龙科，正模为带牙齿的前上颌骨与齿骨，前上颌齿异常细长（Woodward 1901；Rauhut 2004）',
     118.0, 108.0, '阿根廷丘布特省塞罗巴尔西诺组（阿普特—阿尔布期）'),
    ('Emiliasaura', '艾米莉亚龙', 300, 'herb', 1, '鸟脚类', 'clade',
     '阿根廷内乌肯省穆里辛科组；薄板类鸟脚类，2024 年命名，是南美最古老的薄板类之一（Coria et al. 2024）',
     137.0, 134.0, '阿根廷内乌肯省穆里辛科组（凡蓝今期）'),
    ('Cienciargentina', '科学阿根廷龙', 3000, 'herb', 1, '蜥脚类', 'clade',
     '阿根廷内格罗河省乌因库尔组；雷巴齐斯龙科，2024 年命名，椎体气腔化程度高（Lerzo et al. 2024）',
     97.0, 94.0, '阿根廷内格罗河省乌因库尔组'),
    # ── 阿根廷晚白垩 ──────────────────────────────────────────
    ('Inawentu', '伊纳文图龙', 10000, 'herb', 1, '蜥脚类', 'clade',
     '阿根廷内乌肯省巴霍德拉卡尔帕组；泰坦巨龙类，颅骨近乎完整、方骨短粗，2024 年命名（Filippi et al. 2024）',
     88.0, 83.0, '阿根廷内乌肯省巴霍德拉卡尔帕组（桑托期）'),
    ('Bravasaurus', '布拉瓦龙', 7000, 'herb', 1, '蜥脚类', 'clade',
     '阿根廷拉里奥哈省谢纳加德尔里奥瓦科组；泰坦巨龙类，与大量恐龙蛋同层产出（Hechenleitner et al. 2020）',
     75.0, 70.0, '阿根廷拉里奥哈省谢纳加德尔里奥瓦科组（坎潘—马斯特里赫特）'),
    ('Rinconraptor', '林孔盗龙', 1000, 'carn', 0, '兽脚类', 'clade',
     '阿根廷内乌肯省巴霍德拉卡尔帕组 Cerro Overo 产地；大盗龙科，体长约 7 m，2026 年据 10 节尾椎与部分肢骨命名，支持大盗龙类在晚白垩世持续增大（Motta et al. 2026, Palaeontol Electron）',
     86.0, 83.0, '同组（桑托期）'),
    ('Noasaurus', '诺阿龙', 30, 'carn', 0, '兽脚类', 'clade',
     '阿根廷萨尔塔省莱乔组；西北阿根廷龙科，最初被复原为具镰刀状第二趾爪，后来证明那是手爪与脚爪混装（Bonaparte & Powell 1980）',
     70.0, 66.0, '阿根廷萨尔塔省莱乔组（马斯特里赫特）'),
    ('Velocisaurus', '迅足龙', 15, 'carn', 0, '兽脚类', 'clade',
     '阿根廷内乌肯省巴霍德拉卡尔帕组；西北阿根廷龙科，跖骨极度缩短、趾骨比例极端，是已知最善奔跑的角鼻龙类之一（Bonaparte 1991）',
     88.0, 83.0, '同组（桑托期）'),
    # ── 巴西南部与东北部 ─────────────────────────────────────
    ('Amazonsaurus', '亚马逊龙', 10000, 'herb', 1, '蜥脚类', 'clade',
     '巴西马拉尼昂州伊塔佩库鲁组；梁龙超科，体长约 12 m，是巴西少见的早白垩世蜥脚类（Carvalho et al. 2003）',
     120.0, 110.0, '巴西马拉尼昂州伊塔佩库鲁组（阿普特—阿尔布期）'),
    ('Dasosaurus', '达索龙', 15000, 'herb', 1, '蜥脚类', 'clade',
     '巴西托坎廷斯州伊塔佩库鲁组；桑波龙类，体长约 20 m，与西班牙 Garumbatitan 近缘，指示早白垩世南美—欧洲的陆桥联系（Mayer et al. 2026, JSP）',
     121.0, 113.0, '同组（阿普特期）'),
    ('Aratasaurus', '阿拉塔龙', 30, 'carn', 0, '兽脚类', 'clade',
     '巴西塞阿拉州罗穆阿尔多组；虚骨龙类，正模含近乎完整的后肢，是巴西少数保存较好的小型兽脚类（Sayão et al. 2020）',
     115.0, 113.0, '巴西塞阿拉州罗穆阿尔多组'),
    ('Ibirania', '伊比拉尼亚龙', 5000, 'herb', 1, '蜥脚类', 'clade',
     '巴西圣保罗州 São José do Rio Preto 组；泰坦巨龙类，体长约 6 m，骨组织学显示生长缓慢，是已知最小的泰坦巨龙类之一（Navarro et al. 2022）',
     86.0, 83.0, '巴西圣保罗州 São José do Rio Preto 组'),
    ('Caieiria', '卡埃里亚龙', 8000, 'herb', 1, '蜥脚类', 'clade',
     '巴西米纳斯吉拉斯州 Serra da Galga 组；泰坦巨龙类，2022 年据尾椎与部分腰带命名（Silva Junior et al. 2022）',
     72.0, 66.0, '巴西米纳斯吉拉斯州 Serra da Galga 组（马斯特里赫特）'),
    ('Kurupi', '库鲁皮龙', 400, 'carn', 0, '兽脚类', 'clade',
     '巴西圣保罗州马拉利亚组；阿贝力龙科，体长约 5 m，是马拉利亚组首个命名的陆生四足动物，尾椎横突近端具独特的楔形突（Iori et al. 2021）',
     72.0, 66.0, '同组（马斯特里赫特）'),
    ('Ypupiara', '伊普皮亚拉龙', 20, 'pisc', 0, '兽脚类', 'clade',
     '巴西米纳斯吉拉斯州 Serra da Galga 组；半鸟亚科，牙齿细长稀疏、无锯齿，推断为鱼食性；正模在 2018 年国家博物馆大火中焚毁（Brum et al. 2021）',
     72.0, 66.0, '同组（马斯特里赫特）'),
    ('Navaornis', '纳瓦鸟', 0.08, 'insect', 0, '鸟类', 'species',
     '巴西圣保罗州阿达曼蒂纳组；反鸟亚纲，头骨无齿且三维保存，脑腔形态恰介于始祖鸟与现代鸟之间，填补 6000 万年空白（Chiappe et al. 2024, Nature 635: 376）',
     85.0, 75.0, '巴西圣保罗州阿达曼蒂纳组（桑托晚期—坎潘早期）'),
    ('Tametara', '塔梅塔拉蛇', 0.03, 'insect', 0, '有鳞类', 'species',
     '巴西圣保罗州阿达曼蒂纳组 José Martin Suárez 化石点；已知最早的穴居蛇之一，保存 103 节关节相连椎体，颅骨致密重叠、内耳半规管简化、视顶盖不发育，三条独立证据指向掘穴生活（Simões et al. 2026, Nature）',
     85.0, 75.0, '同组同产地'),
    # ── 阿根廷圣克鲁斯：乔里洛组 ─────────────────────────────
    ('Kank', '坎克龙', 20, 'pisc', 0, '兽脚类', 'clade',
     '阿根廷圣克鲁斯省乔里洛组；半鸟科，颈椎高度气腔化、颈部灵活如鹭，牙齿具纵脊，与鱼化石同层，推断为捕鱼型（Motta et al. 2026, JVP）',
     72.0, 68.0, '阿根廷圣克鲁斯省乔里洛组（马斯特里赫特）'),
    ('Kostensuchus', '科斯滕鳄', 200, 'carn', 0, '鳄形类', 'clade',
     '同组；佩罗萨鳄科，吻部宽厚的大型陆生鳄形类，正模含颅骨、下颌与部分颅后骨骼（Fiorelli et al. 2022）',
     72.0, 68.0, '同组'),
    ('Kookne', '库克内鸟', 0.3, 'omni', 0, '鸟类', 'clade',
     '同组；今颚类，仅一件乌喙骨，形态接近雁形类，是南美最南端的中生代今颚类之一（Novas et al. 2019）',
     72.0, 68.0, '同组'),
    ('Notosphenos', '南方楔齿蜥', 0.3, 'insect', 0, '喙头类', 'clade',
     '同组；楔齿蜥科，仅一件带齿骨片，与里奥内格罗蛇同层，是南美最南端的中生代鳞龙类组合（Agnolín et al. 2024）',
     72.0, 68.0, '同组'),
    ('Rionegrophis', '里奥内格罗蛇', 0.5, 'carn', 0, '有鳞类', 'clade',
     '同组；马达加斯加蛇科（Madtsoiidae），仅一件椎体，是南美最南端的中生代蛇类（Agnolín et al. 2024）',
     72.0, 68.0, '同组'),
    ('Patagorhynchus', '巴塔哥鸭嘴兽', 0.5, 'insect', 0, '哺乳形类', 'clade',
     '同组；单孔类鸭嘴兽科，仅一件带臼齿的齿骨，是南美唯一的单孔类，也是冈瓦纳最晚的中生代单孔类（Chimento et al. 2023）',
     72.0, 68.0, '同组'),
]

ATTACH = {
    'bt_huincul': ['Cienciargentina'],
    'bt_bajo_carpa': ['Inawentu', 'Rinconraptor', 'Velocisaurus'],
    'bt_los_llanos': ['Bravasaurus'],
    'bt_chorrillo': ['Kank', 'Kostensuchus', 'Kookne', 'Notosphenos', 'Rionegrophis', 'Patagorhynchus'],
    'bt_brazil_bauru': ['Ibirania', 'Caieiria', 'Kurupi', 'Ypupiara', 'Navaornis', 'Tametara'],
    'bt_santana': ['Aratasaurus'],
    'bt_canadon_asfalto': ['Amygdalodon'],
    'bt_el_brete': ['Noasaurus'],
    'bt_cerro_barcino': ['Genyodectes'],
    'bt_mulichinco': ['Emiliasaura'],
}

NEWBIOTA = [
    ('bt_quebrada_barro', '克夫拉达德尔巴罗组（阿根廷圣胡安，诺利晚期—瑞替期）',
     'Quebrada del Barro Formation', [227, 205], [-68.3, -31.5], ['pata'], '恐龙',
     ['Ingentia', 'Lessemsaurus'],
     '三叠纪末蜥脚形类的巨型化现场：巨体龙体长 7–10 m、约 10 t，与莱森龙同属莱森龙科，'
     '骨组织显示季节性快速生长，说明「巨型化」比过去认为的早 2500 万年',
     'Apaldetti et al. 2018, Nature Ecology & Evolution 2: 1227–1232（Ingentia prima）',
     'B 级。标本为两具部分骨架，属级鉴定可靠；与洛斯彩色组同期但不同盆地（Marayes–El Carrizal）。',
     [(218, 'R21', 'in', 0, -41.1, -36.7), (213, 'R21', 'in', 0, -38.9, -33.3),
      (208, 'R21', 'in', 0, -38.9, -33.3), (203, 'R21', 'in', 0, -38.9, -33.3)]),
    ('bt_itapecuru', '伊塔佩库鲁组（巴西北部，阿普特—阿尔布期）',
     'Itapecuru Formation', [121, 110], [-44.3, -5.5], ['amaz'], '恐龙',
     ['Amazonsaurus', 'Dasosaurus'],
     '南美北部的早白垩世蜥脚类组合：亚马逊龙属梁龙超科，达索龙属桑波龙类且与西班牙 Garumbatitan 近缘，'
     '说明大西洋尚未完全打开时南美北部与欧洲之间仍有陆桥',
     'Carvalho et al. 2003（Amazonsaurus maranhensis）；Mayer et al. 2026, JSP（Dasosaurus tocantinensis）',
     'B 级。化石零散，但椎体与股骨特征足以定属。',
     [(118, 'R12', 'in', 0, -15.6, -24.2)]),
]

ECON = {
    'Navaornis': {'volant', 'arboreal'},
    'Kookne': {'volant', 'aquatic'},
    'Tametara': {'burrow', 'nocturnal'},
}


def main():
    src = io.open(GT_PATH, encoding='utf-8').read()
    exist = set(re.findall(r"^    '([^']+)':", src, re.M))
    rows = []
    for name, zh, m, g, b, c, conf, note, lo, hi, _ in NEW:
        assert name not in exist, '已存在 ' + name
        rows.append("    %-22s (%s, %g, '%s', %d, '%s', '%s'),  # %s"
                    % ("'%s':" % name, "'%s'" % zh, m, g, b, c, conf, note))
    block = ("\n    # ── 南美第八批：名录比对 + 2024–2026 新命名（2026-11-14）──────\n"
             + "\n".join(rows) + "\n")
    marker = "\n}\n\n# ── 科级/类群级节点"
    assert marker in src
    src = src.replace(marker, block + marker, 1)

    eco = "\n".join("    %-18s %s," % ("'%s':" % k, '{' + ', '.join(repr(x) for x in sorted(v)) + '}')
                    for k, v in sorted(ECON.items()))
    anchor = "    'Cronopio':         {'nocturnal'},"
    assert anchor in src
    src = src.replace(anchor, anchor + "\n" + eco, 1)
    io.open(GT_PATH, 'w', encoding='utf-8', newline='\n').write(src)

    rm = io.open(RM_PATH, encoding='utf-8').read()
    have = set(re.findall(r"^    '([^']+)':\s+\(\s*[\d.]+,", rm, re.M))
    rrows = []
    for name, zh, m, g, b, c, conf, note, lo, hi, srcnote in NEW:
        assert name not in have, '年代已存在 ' + name
        rrows.append("    %-22s (%.1f, %.1f),  # %s" % ("'%s':" % name, lo, hi, srcnote))
    idx = rm.rstrip().rfind('}')
    rm = rm[:idx] + "\n    # ── 南美第八批 ────────────────────────────────────────────\n" + "\n".join(rrows) + "\n" + rm[idx:]
    io.open(RM_PATH, 'w', encoding='utf-8', newline='\n').write(rm)
    print('性状 +%d 年代 +%d' % (len(rows), len(rrows)))

    # 生物群
    cat_path = os.path.join(D, 'biota_catalog.json')
    br_path = os.path.join(D, 'biota_regions_v1.json')
    rm_path = os.path.join(D, 'region_map_v1.json')
    cat = json.load(io.open(cat_path, encoding='utf-8'))
    br = json.load(io.open(br_path, encoding='utf-8'))
    regmap = json.load(io.open(rm_path, encoding='utf-8'))
    by_id = {it['id']: it for it in cat['items']}

    n = 0
    for bid, taxa in ATTACH.items():
        it = by_id[bid]
        for t in taxa:
            if t not in it['taxa']:
                it['taxa'].append(t)
                n += 1
    print('并入已有生物群', n)

    frames = {f['ma']: f for f in regmap['frames']}
    for (bid, zh, en, ma, ref, blocks, group, taxa, cons, srcs, note, at) in NEWBIOTA:
        assert bid not in by_id, bid
        cat['items'].append({
            'kind': 'biota', 'id': bid, 'zh': zh, 'en': en, 'ma': ma, 'grade': 'B',
            'ref': ref, 'blocks': blocks, 'group': group, 'habitat': 'land',
            'taxa': taxa, 'constrains': cons, 'source': srcs, 'note': note,
            'between': None, 'states': None, 'width_km': None, 'lonlat': None,
            'palaeolat': None, 'plate_ids': None, 'expect': None, 'T': None, 'P': None,
            'sites': None, 'limit_km': None, 'expect_km': None,
            'detail': None, 'err': None, 'obs': None,
        })
        idx = len(br['items'])
        br['items'].append({'id': bid, 'zh': zh, 'group': group, 'hab': 'land',
                            'ma': ma, 'at': [list(a) for a in at], 'src': 'lib'})
        for (t, rid, how, dist, lon, lat) in at:
            f = frames[t]
            reg = [r for r in f['regions'] if r['id'] == rid][0]
            reg.setdefault('bio', []).append([idx, how, 0, lon, lat])
        print('新生物群', bid, '→ #%d' % idx, [a[0] for a in at])

    br['counts']['biota'] = len(br['items'])
    br['counts']['placed'] = sum(1 for i in br['items'] if i.get('at'))
    br['counts']['rows'] = sum(len(i.get('at') or []) for i in br['items'])

    json.dump(cat, io.open(cat_path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    json.dump(br, io.open(br_path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
    json.dump(regmap, io.open(rm_path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
    print('catalog', len(cat['items']), 'biota_regions', len(br['items']))


if __name__ == '__main__':
    main()
