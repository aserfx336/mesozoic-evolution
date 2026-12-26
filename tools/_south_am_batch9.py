# -*- coding: utf-8 -*-
"""南美第九批（2026-11-14 深夜）：从爱好者维护的「新种清单」站点补。

本轮方法换成跟着 novataxa.blogspot.com（Species New to Science，民间长期维护、
按年/地区/类群打标签的新种索引）与 dinodata.de、everythingdinosaur、sci.news 的
新种报道走，专挑 2024–2026 年南美（及少量非南美）的中生代脊椎动物。

新命名：Joaquinraptor（Nat Commun 2025）、Galgadraco（2025）、Bakiribu（2025）、
Antusuchus（2026）、Epoidesuchus（2024）、Ibirasuchus（2025）、Colhuehuapisuchus、
Dinevenator（2026）、Nyana（2026）。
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
    ('Joaquinraptor', '霍金龙', 1000, 'carn', 0, '兽脚类', 'species',
     '阿根廷丘布特省拉戈科尔韦瓦皮组；大盗龙科，体长约 7 m、逾 1000 kg，正模含大部分颅骨、前后肢、肋骨与椎骨，'
     '是已知最完整的大盗龙类骨架，也是该类群存活到白垩纪末的直接证据；下颌之间嵌有一段鳄类腿骨、'
     '骨面留有齿痕，顶级捕食者地位有实证；死亡时约 19 岁（Ibiricu et al. 2025, Nat Commun）',
     70.0, 66.0, '阿根廷丘布特省拉戈科尔韦瓦皮组（马斯特里赫特）'),
    ('Galgadraco', '加尔加翼龙', 50, 'carn', 0, '翼龙类', 'clade',
     '巴西米纳斯吉拉斯州 Serra da Galga 组；神龙翼龙科，仅一件吻端，是包鲁群首个确认的翼龙，'
     '与罗马尼亚 Albadraco 近缘，系统位置嵌在 Quetzalcoatlida 内部；同层还出过一件可能属于幼体的下颌'
     '（Giaretta et al. 2025）',
     72.0, 66.0, '巴西米纳斯吉拉斯州 Serra da Galga 组（马斯特里赫特）'),
    ('Bakiribu', '巴基里布翼龙', 5, 'pisc', 1, '翼龙类', 'clade',
     '巴西塞阿拉州罗穆阿尔多组；梳颌翼龙科，上下颌各有 440–568 枚密集梳状细齿、齿间隙小于齿径，滤食型；'
     '两具个体的颌骨与四条鱼一起保存在一枚反刍物（regurgitalite）里，很可能被棘龙类吞下后吐出——'
     '这是翼龙被捕食的第一手证据（Pêgas et al. 2025）',
     115.0, 110.0, '巴西塞阿拉州罗穆阿尔多组（阿普特—阿尔布期）'),
    ('Antusuchus', '安图鳄', 300, 'carn', 0, '鳄形类', 'clade',
     '阿根廷内格罗河省坎德勒罗斯组 La Buitrera 产地；佩罗萨鳄科，2026 年命名，与同产地的 Araripesuchus '
     '共存，说明该地点在森诺曼期已有两种以上陆生鳄形类（Novas et al. 2026）',
     99.0, 96.0, '阿根廷内格罗河省坎德勒罗斯组（森诺曼期）'),
    ('Epoidesuchus', '魔咒鳄', 250, 'carn', 0, '鳄形类', 'clade',
     '巴西圣保罗州阿达曼蒂娜组；伊塔苏鳄科，吻部细长呈管状、牙齿稀疏互锁，下颌长 35 cm，'
     '推断为半水生、生态位接近现代鳄类，是包鲁群里少见的「走水路」的诺托鳄类（Ruiz et al. 2024）',
     83.0, 72.0, '巴西圣保罗州阿达曼蒂娜组（坎潘—马斯特里赫特）'),
    ('Ibirasuchus', '伊比拉鳄', 250, 'carn', 0, '鳄形类', 'clade',
     '巴西圣保罗州 São José do Rio Preto 组；伊塔苏鳄科，仅颅顶数块骨，按顶骨占颅长 16% 的比例推算'
     '体长可达 4 m；该组同时存在 Epoidesuchus，两种伊塔苏鳄共存（Iori et al. 2025, JSAMES）',
     86.0, 83.0, '巴西圣保罗州 São José do Rio Preto 组（桑托期）'),
    ('Amabilis', '阿马比利龟', 5, 'omni', 0, '龟类', 'clade',
     '同组；Podocnemididae 侧颈龟，甲壳中等大小，是该组少数正式命名的龟类之一（Hermanson et al. 2020）',
     86.0, 83.0, '同组'),
    ('Colhuehuapisuchus', '科尔韦瓦皮鳄', 200, 'carn', 0, '鳄形类', 'clade',
     '阿根廷丘布特省；佩罗萨鳄科，吻部宽厚，与马达加斯加 Miadanasuchus 近缘，'
     '是南美最晚的宽吻佩罗萨鳄类之一（Novas et al. 2025 引证，属级已成立）',
     72.0, 66.0, '阿根廷丘布特省（马斯特里赫特）'),
    ('Dinevenator', '迪内猎龙', 50, 'carn', 0, '兽脚类', 'clade',
     '美国新墨西哥州柯特兰组 De-na-zin 段；伤齿龙科，仅一件顶骨，二十年里先后被归入 Saurornitholestes、'
     'Xenovenator，2026 年独立成属；顶骨异常粗壮，归入伤齿龙族中一支粗壮型支系（Jasinski & Sullivan 2026）',
     75.0, 73.0, '美国新墨西哥州柯特兰组（坎潘期）'),
    ('Nyana', '尼亚纳龙', 500, 'herb', 0, '蜥脚形类', 'clade',
     '南非下艾略特组；蜥脚形类，2026 年命名，补上了三叠纪末南非蜥脚形类的空缺（2026）',
     221.0, 210.0, '南非下艾略特组（诺利期）'),
]

ATTACH = {
    'bt_lago_colhue': ['Joaquinraptor', 'Colhuehuapisuchus'],
    'bt_brazil_bauru': ['Galgadraco', 'Epoidesuchus', 'Ibirasuchus', 'Amabilis'],
    'bt_santana': ['Bakiribu'],
    'bt_huincul': ['Antusuchus'],
    'bt_kirtland': ['Dinevenator'],
    'bt_upper_elliot': ['Nyana'],
}

ECON = {
    'Galgadraco': {'volant'},
    'Bakiribu': {'volant'},
    'Epoidesuchus': {'aquatic'},
    'Ibirasuchus': {'aquatic'},
    'Amabilis': {'aquatic'},
}


def main():
    src = io.open(GT_PATH, encoding='utf-8').read()
    exist = set(re.findall(r"^    '([^']+)':", src, re.M))
    rows = []
    for name, zh, m, g, b, c, conf, note, lo, hi, _ in NEW:
        assert name not in exist, '已存在 ' + name
        rows.append("    %-22s (%s, %g, '%s', %d, '%s', '%s'),  # %s"
                    % ("'%s':" % name, "'%s'" % zh, m, g, b, c, conf, note))
    block = ("\n    # ── 南美第九批：新种索引站（novataxa 等）2024–2026（2026-11-14）──\n"
             + "\n".join(rows) + "\n")
    marker = "\n}\n\n# ── 科级/类群级节点"
    assert marker in src
    src = src.replace(marker, block + marker, 1)
    eco = "\n".join("    %-18s %s," % ("'%s':" % k, '{' + ', '.join(repr(x) for x in sorted(v)) + '}')
                    for k, v in sorted(ECON.items()))
    anchor = "    'Cronopio':         {'nocturnal'},"
    src = src.replace(anchor, anchor + "\n" + eco, 1)
    io.open(GT_PATH, 'w', encoding='utf-8', newline='\n').write(src)

    rm = io.open(RM_PATH, encoding='utf-8').read()
    have = set(re.findall(r"^    '([^']+)':\s+\(\s*[\d.]+,", rm, re.M))
    rrows = []
    for name, zh, m, g, b, c, conf, note, lo, hi, srcnote in NEW:
        assert name not in have, '年代已存在 ' + name
        rrows.append("    %-22s (%.1f, %.1f),  # %s" % ("'%s':" % name, lo, hi, srcnote))
    i = rm.rstrip().rfind('}')
    rm = rm[:i] + "\n    # ── 南美第九批 ────────────────────────────────────────────\n" + "\n".join(rrows) + "\n" + rm[i:]
    io.open(RM_PATH, 'w', encoding='utf-8', newline='\n').write(rm)
    print('性状 +%d 年代 +%d' % (len(rows), len(rrows)))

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
    print('并入生物群', n)

    # 拉戈科尔韦瓦皮组：正文与 Colhuehuapisuchus 都到马斯特里赫特，补 ma 与 68 Ma 落点
    it = by_id['bt_lago_colhue']
    it['ma'] = [75, 66]
    for bit in br['items']:
        if bit['id'] == 'bt_lago_colhue':
            bit['ma'] = [75, 66]
            if not any(a[0] == 68 for a in bit['at']):
                bit['at'].append([68, 'R60', 'in', 0, -52.8, -47.3])
    f68 = [f for f in regmap['frames'] if f['ma'] == 68][0]
    reg = [r for r in f68['regions'] if r['id'] == 'R60'][0]
    idx = [i for i, b in enumerate(br['items']) if b['id'] == 'bt_lago_colhue'][0]
    if not any(b[0] == idx for b in reg.get('bio', [])):
        reg.setdefault('bio', []).append([idx, 'in', 0, -52.8, -47.3])
    print('bt_lago_colhue 扩到 66 Ma，新增 68 Ma 落点')

    br['counts']['rows'] = sum(len(i.get('at') or []) for i in br['items'])
    json.dump(cat, io.open(cat_path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    json.dump(br, io.open(br_path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
    json.dump(regmap, io.open(rm_path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
    print('ok')


if __name__ == '__main__':
    main()
