# -*- coding: utf-8 -*-
"""南美第十一批（2026-11-15）：补最后一批单元清单 + 5 个属。

本轮同时落地两件事：
1. bt_allen 由 85–68 改为 73–66（已在主流程外单独执行并验证 83/78 帧不空）
2. 拉科洛尼亚组与多罗特亚组清单入库；补 Calvarichelys / Notopolytheles /
   Eomadtsoia / Araripemys / Susisuchus 五个属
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
'bt_lacolonia': ("""# unit: bt_lacolonia
# zh: 拉科洛尼亚组（阿根廷丘布特，马斯特里赫特）
# ma: 73-66
# region: R60
# source: La Colonia Formation 动物群表（us-wikipedia 镜像，2026-11 访问）；Pol et al. 2024（Koleken）；Gelfo et al. 2009
# note: 另有 Enantiornithes / Neornithes / Hadrosauridae / Parankylosauria 等未定属记录；蛇颈龙与肺鱼按范围排除
---
Calvarichelys
Patagoniaemys
Yaminuechelys
Titanomachya
Carnotaurus
Koleken
Alamitophis
Eomadtsoia
Argentodites
Coloniatherium
Ferugliotherium
Reigitherium
Notopolytheles
~Metaceratodus
~Chubutinectes
~Kawanectes
"""),

'bt_dorotea': ("""# unit: bt_dorotea
# zh: 多罗特亚组（智利麦哲伦，坎潘—马斯特里赫特）
# ma: 74-72
# region: R60
# source: Dorotea Formation 动物群表（us-wikipedia 镜像，2026-11 访问）；Soto-Acuña et al. 2021；Goin et al. 2020
# note: 蛇颈龙类（Aristonectes）、鲨鱼与菊石按范围排除；另有 Sauropoda / Theropoda / Ornithurae 未定属记录
---
Gonkoken
Stegouros
Magallanodon
Orretherium
Yeutherium
Yaminuechelys
~Aristonectes
"""),
}

NEW = [
    ('Calvarichelys', '卡尔瓦里龟', 1, 'omni', 0, '龟类', 'clade',
     '阿根廷丘布特省拉科洛尼亚组；蛇颈龟科，正模含颅骨、下颌与颅后骨骼，是南美最晚白垩世少数保存颅骨的龟类（Gelfo et al. 2009 层位；de la Fuente et al. 2015）',
     73.0, 66.0, '阿根廷丘布特省拉科洛尼亚组（马斯特里赫特）'),
    ('Notopolytheles', '南多瘤齿兽', 0.05, 'omni', 0, '哺乳形类', 'clade',
     '同组；多瘤齿兽类，仅知臼齿，是南美极少数确证的多瘤齿兽之一，说明该类群在冈瓦纳持续到白垩纪末（Kielan-Jaworowska et al. 2007 之后的修订）',
     73.0, 66.0, '同组'),
    ('Eomadtsoia', '始马达加斯加蛇', 1, 'carn', 0, '有鳞类', 'clade',
     '同组；马达加斯加蛇科，正模为一段躯干椎体，是该科最早的记录之一（Albino 2000 修订）',
     73.0, 66.0, '同组'),
    ('Araripemys', '阿拉里佩龟', 1, 'omni', 0, '龟类', 'clade',
     '巴西塞阿拉州克拉图组；侧颈龟类，甲壳薄、颈长，是阿拉里佩盆地最常见的龟类，适应静水湖泊（Price 1973）',
     120.0, 112.0, '巴西塞阿拉州克拉图组（阿普特期）'),
    ('Susisuchus', '苏西鳄', 30, 'pisc', 0, '鳄形类', 'clade',
     '同组；新鳄类，吻部细长、牙齿细密，半水生，是克拉图组少数鳄形类（Salisbury et al. 2003）',
     120.0, 112.0, '同组'),
]

ATTACH = {
    'bt_lacolonia': ['Calvarichelys', 'Notopolytheles', 'Eomadtsoia'],
    'bt_crato': ['Araripemys', 'Susisuchus'],
}

ECON = {
    'Calvarichelys': {'aquatic'}, 'Araripemys': {'aquatic'},
    'Susisuchus': {'aquatic'}, 'Notopolytheles': {'burrow', 'nocturnal'},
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
    block = ("\n    # ── 南美第十一批：拉科洛尼亚 / 多罗特亚 / 克拉图 ────────────\n"
             + "\n".join(rows) + "\n")
    marker = "\n}\n\n# ── 科级/类群级节点"
    src = src.replace(marker, block + marker, 1)
    eco = "\n".join("    %-20s %s," % ("'%s':" % k, '{' + ', '.join(repr(x) for x in sorted(v)) + '}')
                    for k, v in sorted(ECON.items()))
    anchor = "    'Cronopio':         {'nocturnal'},"
    src = src.replace(anchor, anchor + "\n" + eco, 1)
    io.open(GT_PATH, 'w', encoding='utf-8', newline='\n').write(src)

    rm = io.open(RM_PATH, encoding='utf-8').read()
    rrows = []
    for name, zh, m, g, b, c, conf, note, lo, hi, s in NEW:
        rrows.append("    %-22s (%.1f, %.1f),  # %s" % ("'%s':" % name, lo, hi, s))
    i = rm.rstrip().rfind('}')
    rm = rm[:i] + "\n    # ── 南美第十一批 ──────────────────────────────────────────\n" + "\n".join(rrows) + "\n" + rm[i:]
    io.open(RM_PATH, 'w', encoding='utf-8', newline='\n').write(rm)
    print('性状/年代 +', len(rows))

    cat_path = os.path.join(D, 'biota_catalog.json')
    cat = json.load(io.open(cat_path, encoding='utf-8'))
    by_id = {it['id']: it for it in cat['items']}
    n = 0
    for bid, taxa in ATTACH.items():
        for t in taxa:
            if t not in by_id[bid]['taxa']:
                by_id[bid]['taxa'].append(t)
                n += 1
    # 清掉克拉图条目里的非属占位符
    by_id['bt_crato']['taxa'] = [t for t in by_id['bt_crato']['taxa']
                                 if t not in ('Crato insects', 'pterosaurs', 'gymnosperms')]
    json.dump(cat, io.open(cat_path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print('并入生物群', n)


if __name__ == '__main__':
    main()
