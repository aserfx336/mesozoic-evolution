# -*- coding: utf-8 -*-
"""南美第十批（2026-11-15）：按 SOP 补 5 个单元的清单 + 20 个属。

SOP 第 1–3 步：逐字抄清单 → 差集 → 补缺。本轮新增单元：
bt_la_amarga / bt_allen / bt_anacleto / bt_cerro_barcino / bt_los_alamitos
清单来源：各 Formation 条目动物群表（2026-11 访问），逐字抄，indet. 不抄。
"""
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
D = os.path.join(ROOT, 'data')
SHEETS = os.path.join(D, 'fauna_sheets')
GT_PATH = os.path.join(HERE, 'guild_traits.py')
RM_PATH = os.path.join(HERE, 'range_manual.py')

SHEET_DATA = {
'bt_la_amarga': ("""# unit: bt_la_amarga
# zh: 拉阿马尔加组（阿根廷内乌肯，巴列姆—阿普特早期）
# ma: 130-120
# region: R60
# source: La Amarga Formation 动物群表（us-wikipedia 镜像，2026-11 访问）；Apesteguía 2007, Gondwana Res 12:533
# note: 另有 Stegosauria indet.、Pterosauria indet. 两条未定属记录
---
Amargasaurus
Amargatitanis
Ligabueino
Zapalasaurus
Amargasuchus
Vincelestes
"""),

'bt_allen': ("""# unit: bt_allen
# zh: 艾伦组（阿根廷内格罗河，坎潘中期—马斯特里赫特）
# ma: 73-66
# region: R60
# source: Allen Formation 动物群表（us-wikipedia 镜像，2026-11 访问）；Martinelli & Forasiepi 2004；Garberoglio et al. 2024；Agnolín et al. 2026
# note: 另有多条鱼类、indet. 记录；鱼类按范围排除
---
Bonapartesaurus
Kelumapusaura
Lapampasaurus
Willinakaqe
Aeolosaurus
Bonatitan
Menucocelsior
Panamericansaurus
Pellegrinisaurus
Rocasaurus
Lamarqueavis
Limenavis
Niebla
Quilmesaurus
Alamitophis
Patagoniophis
Paleoteius
Iaremys
Trapalcochelys
Yaminuechelys
~Atlantoceratodus
~Belonostomus
"""),

'bt_anacleto': ("""# unit: bt_anacleto
# zh: 阿纳克莱托组（阿根廷内乌肯，坎潘）
# ma: 83-80
# region: R60
# source: Anacleto Formation 动物群表（us-wikipedia 镜像，2026-11 访问）
# note: 另有 Teratopodus / Aquatilavipes / Ignotornis / Barrosopus 四个遗迹属，非实体化石不入
---
Gasparinisuchus
Gasparinisaura
Antarctosaurus
Barrosasaurus
Chadititan
Laplatasaurus
Narambuenatitan
Neuquensaurus
Pitekunsaurus
Abelisaurus
Aerosteon
Aucasaurus
Dinilysia
Prochelidella
Yaminuechelys
"""),

'bt_cerro_barcino': ("""# unit: bt_cerro_barcino
# zh: 塞罗巴尔西诺组（阿根廷丘布特，阿普特—森诺曼）
# ma: 118-98
# region: R60
# source: Cerro Barcino Formation 动物群表（us-wikipedia 镜像，2026-11 访问）；Leardi & Pol 2009；Rauhut 2004
# note: "Megalosaurus" inexpectatus 为无效组合，不入
---
Kaikaifilusaurus
Chubutemys
Prochelidella
Barcinosuchus
Chubutisaurus
Patagotitan
Genyodectes
Tyrannotitan
"""),

'bt_los_alamitos': ("""# unit: bt_los_alamitos
# zh: 洛斯阿拉米托斯组（阿根廷内格罗河，坎潘晚期—马斯特里赫特）
# ma: 85-66
# region: R60
# source: Los Alamitos Formation 动物群表（us-wikipedia 镜像，2026-11 访问）；Bonaparte 1985/1990/1999；Agnolín et al. 2023
# note: 该组以微脊椎动物著称；未定属记录（cf. Hesperornithes、Theropoda indet.）不入
---
Aeolosaurus
Alamitornis
Huallasaurus
Alamitosphenos
Kawasphenodon
Alamitophis
Patagoniaemys
Alamitherium
Austrotriconodon
Leonardus
Bondesius
Brandonia
Casamiquelia
Ferugliotherium
Gondwanatherium
Groebertherium
Mesungulatum
Paraungulatum
Reigitherium
Rougiertherium
"""),
}

# (属名, 中文名, 体重kg, 食性, 觅食层, 类群, 可靠度, 说明, lo, hi, 年代出处)
NEW = [
    # ── 艾伦组 ────────────────────────────────────────────────
    ('Lamarqueavis', '拉马尔克鸟', 0.3, 'omni', 0, '鸟类', 'clade',
     '阿根廷内格罗河省艾伦组；今颚类，仅一件乌喙骨，形态与 Cimolopteryx 接近，是南美少数最晚白垩世今颚类（Agnolín 2010）',
     73.0, 66.0, '阿根廷内格罗河省艾伦组（坎潘中期—马斯特里赫特）'),
    ('Alamitophis', '阿拉米托蛇', 1, 'carn', 0, '有鳞类', 'clade',
     '洛斯阿拉米托斯组与艾伦组；马达加斯加蛇科，仅知躯干椎体，是南美最晚白垩世蛇类之一（Albino 1986；Martinelli & Forasiepi 2004）',
     85.0, 66.0, '阿根廷内格罗河省洛斯阿拉米托斯组—艾伦组'),
    ('Patagoniophis', '巴塔哥蛇', 1, 'carn', 0, '有鳞类', 'clade',
     '同组；马达加斯加蛇科，仅一件躯干椎体，椎体关节突构造与 Alamitophis 不同（Albino 1986）',
     73.0, 66.0, '阿根廷内格罗河省艾伦组'),
    ('Paleoteius', '古壁蜥', 0.1, 'insect', 0, '有鳞类', 'clade',
     '同组 Arriagada 农场；石龙子型蜥蜴，2026 年据一件保存颅骨与骨架的标本命名，补上冈瓦纳晚白垩世鳞龙类的空白（Agnolín et al. 2026, Sci Rep）',
     73.0, 66.0, '同组'),
    ('Iaremys', '伊亚雷龟', 2, 'omni', 0, '龟类', 'clade',
     '同组；蛇颈龟科，颅骨扁平，2024 年命名，是该科在巴塔哥尼亚最晚白垩世的记录之一（Agnolín et al. 2024, Alcheringa）',
     73.0, 66.0, '同组'),
    ('Trapalcochelys', '特拉帕尔科龟', 20, 'herb', 0, '龟类', 'clade',
     '同组；迈奥拉尼龟型类，甲壳厚、具颈盾，与南方同类组成冈瓦纳特有的龟类支系（Sterli et al. 2013, Ameghiniana）',
     73.0, 66.0, '同组'),
    # ── 拉阿马尔加组 ──────────────────────────────────────────
    ('Amargasuchus', '阿马加鳄', 50, 'carn', 0, '鳄形类', 'clade',
     '阿根廷内乌肯省拉阿马尔加组；楔鳄科（Trematochampsidae），正模与阿马加龙正模同层共生，仅颅骨碎片（Musacchio 1970 层位；Chiappe 1988）',
     130.0, 120.0, '阿根廷内乌肯省拉阿马尔加组（巴列姆—阿普特早期）'),
    # ── 阿纳克莱托组 ──────────────────────────────────────────
    ('Laplatasaurus', '拉普拉塔龙', 15000, 'herb', 1, '蜥脚类', 'clade',
     '阿根廷内乌肯省阿纳克莱托组；泰坦巨龙类，体长约 18 m，正模含尾椎与后肢，是南美最早命名的一批泰坦巨龙类之一（Huene 1929；Gallina & Otero 2015 修订）',
     83.0, 80.0, '阿根廷内乌肯省阿纳克莱托组（坎潘期）'),
    # ── 塞罗巴尔西诺组 ────────────────────────────────────────
    ('Kaikaifilusaurus', '卡伊凯菲蜥', 0.3, 'insect', 0, '喙头类', 'clade',
     '阿根廷丘布特省塞罗巴尔西诺组 La Paloma 段；楔齿蜥类，仅一件带齿颌骨，是南美早白垩世少数喙头类（Apesteguía & Carballido 2014）',
     110.0, 100.0, '阿根廷丘布特省塞罗巴尔西诺组（阿普特—阿尔布期）'),
    ('Barcinosuchus', '巴尔西诺鳄', 200, 'carn', 0, '鳄形类', 'clade',
     '同组 Cerro Castaño 段；佩罗萨鳄科，正模含颅骨、下颌与颅后骨骼，是丘布特群首个鳄形类（Leardi & Pol 2009, Cretaceous Res）',
     118.0, 110.0, '同组'),
    # ── 洛斯阿拉米托斯组 ──────────────────────────────────────
    ('Alamitosphenos', '阿拉米托楔齿蜥', 0.2, 'insect', 0, '喙头类', 'clade',
     '阿根廷内格罗河省洛斯阿拉米托斯组；楔齿蜥科，2023 年据小型颌骨命名，提高了该类群在冈瓦纳的形态多样性（Agnolín et al. 2023, PGA）',
     75.0, 66.0, '阿根廷内格罗河省洛斯阿拉米托斯组'),
    ('Kawasphenodon', '卡瓦楔齿蜥', 0.3, 'insect', 0, '喙头类', 'clade',
     '同组；楔齿蜥科，正模为带齿颌骨，牙齿愈合于颌骨、无替换（Apesteguía 2005, C R Palevol）',
     75.0, 66.0, '同组'),
    ('Alamitherium', '阿拉米兽', 0.05, 'insect', 0, '哺乳形类', 'clade',
     '同组；子午猬类，仅知牙齿，齿冠高、具锐利尖（Bonaparte 1999）',
     75.0, 66.0, '同组'),
    ('Leonardus', '莱昂纳德兽', 0.05, 'insect', 0, '哺乳形类', 'clade',
     '同组；子午猬类，牙齿具明显犬齿状前臼齿（Bonaparte 1990）',
     75.0, 66.0, '同组'),
    ('Bondesius', '邦德兽', 0.05, 'insect', 0, '哺乳形类', 'clade',
     '同组；子午猬类，仅知下臼齿（Bonaparte 1999）',
     75.0, 66.0, '同组'),
    ('Brandonia', '布兰登兽', 0.05, 'insect', 0, '哺乳形类', 'clade',
     '同组；子午猬类，臼齿三角座与跟座比例特殊（Bonaparte 1990）',
     75.0, 66.0, '同组'),
    ('Casamiquelia', '卡萨米克拉兽', 0.05, 'insect', 0, '哺乳形类', 'clade',
     '同组；子午猬类，仅知牙齿（Bonaparte 1990）',
     75.0, 66.0, '同组'),
    ('Groebertherium', '格勒贝尔兽', 0.05, 'insect', 0, '哺乳形类', 'clade',
     '同组；子午猬类，牙齿保存较好，是理解该类群齿列分化的关键材料（Bonaparte 1985）',
     75.0, 66.0, '同组'),
    ('Paraungulatum', '副蹄兽', 0.05, 'herb', 0, '哺乳形类', 'clade',
     '同组；子午猬类中的植食型，臼齿宽大、具研磨面（Bonaparte 1990）',
     75.0, 66.0, '同组'),
    ('Rougiertherium', '鲁吉尔兽', 0.05, 'insect', 0, '哺乳形类', 'clade',
     '同组；子午猬类，仅知牙齿（Bonaparte 1999）',
     75.0, 66.0, '同组'),
]

ATTACH = {
    'bt_allen': ['Lamarqueavis', 'Alamitophis', 'Patagoniophis', 'Paleoteius', 'Iaremys', 'Trapalcochelys'],
    'bt_la_amarga': ['Amargasuchus'],
    'bt_anacleto': ['Laplatasaurus'],
    'bt_cerro_barcino': ['Kaikaifilusaurus', 'Barcinosuchus'],
    'bt_los_alamitos': ['Alamitosphenos', 'Kawasphenodon', 'Alamitherium', 'Leonardus', 'Bondesius',
                        'Brandonia', 'Casamiquelia', 'Groebertherium', 'Paraungulatum', 'Rougiertherium'],
}

ECON = {
    'Iaremys': {'aquatic'}, 'Trapalcochelys': {'aquatic'},
    'Lamarqueavis': {'volant'}, 'Amargasuchus': {'aquatic'},
    'Kaikaifilusaurus': {'burrow'}, 'Alamitosphenos': {'burrow'},
    'Kawasphenodon': {'burrow'},
    'Leonardus': {'burrow', 'nocturnal'}, 'Bondesius': {'burrow', 'nocturnal'},
    'Brandonia': {'burrow', 'nocturnal'}, 'Casamiquelia': {'burrow', 'nocturnal'},
    'Groebertherium': {'burrow', 'nocturnal'}, 'Paraungulatum': {'burrow'},
    'Rougiertherium': {'burrow', 'nocturnal'}, 'Alamitherium': {'burrow', 'nocturnal'},
}


def main():
    for uid, txt in SHEET_DATA.items():
        io.open(os.path.join(SHEETS, uid + '.txt'), 'w', encoding='utf-8', newline='\n').write(txt)
    print('清单写入', len(SHEET_DATA))

    src = io.open(GT_PATH, encoding='utf-8').read()
    exist = set(re.findall(r"^    '([^']+)':", src, re.M))
    rows = []
    for name, zh, m, g, b, c, conf, note, lo, hi, _ in NEW:
        assert name not in exist, '已存在 ' + name
        rows.append("    %-22s (%s, %g, '%s', %d, '%s', '%s'),  # %s"
                    % ("'%s':" % name, "'%s'" % zh, m, g, b, c, conf, note))
    block = ("\n    # ── 南美第十批：拉阿马尔加 / 艾伦 / 阿纳克莱托 / 塞罗巴尔西诺 / 洛斯阿拉米托斯 ──\n"
             + "\n".join(rows) + "\n")
    marker = "\n}\n\n# ── 科级/类群级节点"
    assert marker in src
    src = src.replace(marker, block + marker, 1)
    eco = "\n".join("    %-20s %s," % ("'%s':" % k, '{' + ', '.join(repr(x) for x in sorted(v)) + '}')
                    for k, v in sorted(ECON.items()))
    anchor = "    'Cronopio':         {'nocturnal'},"
    src = src.replace(anchor, anchor + "\n" + eco, 1)
    io.open(GT_PATH, 'w', encoding='utf-8', newline='\n').write(src)

    rm = io.open(RM_PATH, encoding='utf-8').read()
    have = set(re.findall(r"^    '([^']+)':\s+\(\s*[\d.]+,", rm, re.M))
    rrows = []
    for name, zh, m, g, b, c, conf, note, lo, hi, s in NEW:
        assert name not in have, '年代已存在 ' + name
        rrows.append("    %-22s (%.1f, %.1f),  # %s" % ("'%s':" % name, lo, hi, s))
    i = rm.rstrip().rfind('}')
    rm = rm[:i] + "\n    # ── 南美第十批 ────────────────────────────────────────────\n" + "\n".join(rrows) + "\n" + rm[i:]
    io.open(RM_PATH, 'w', encoding='utf-8', newline='\n').write(rm)
    print('性状 +%d 年代 +%d' % (len(rows), len(rrows)))

    cat_path = os.path.join(D, 'biota_catalog.json')
    cat = json.load(io.open(cat_path, encoding='utf-8'))
    by_id = {it['id']: it for it in cat['items']}
    n = 0
    for bid, taxa in ATTACH.items():
        it = by_id[bid]
        for t in taxa:
            if t not in it['taxa']:
                it['taxa'].append(t)
                n += 1
    json.dump(cat, io.open(cat_path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print('并入生物群', n)


if __name__ == '__main__':
    main()
