# -*- coding: utf-8 -*-
"""把散在各处的独立证据收拢成一张表：data/evidence_v1.json。

来源（全部是项目里已有的，不新增数据）：
  tools/proxies.py       21 条气候敏感沉积记录（岩相）
  data/biotas_v114.csv   20 个生物群（生物古地理）
  data/features_v1.json  8 个受限盆地 + 6 个事件
  data/drift_pairs.json  4 组共轭点 × 11 片（运动学）
  docs/FACTCHECK-v2.110  8 条古纬度锚点 + 2 条订正
  docs/FACTCHECK-v2.111  3 条 δ18O 实测
  docs/FACTCHECK-v2.111  3 条陆表海走廊（按片给宽度）

每条统一成：谁、在哪、什么年代、约束地图的什么、证据等级、出处。
「约束什么」是给地图用的分类，不是地质分类。

用法：python tools/build_evidence.py
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

OUT = os.path.join(ROOT, 'data', 'evidence_v1.json')

# ── 古纬度锚点（FACTCHECK-v2.110 §二、§三）────────────────────────────
ANCHORS = [
    # (id, 名称, 地体, [(ma, lat)], 依据, 级)
    ('anc_wint', '西部内陆（Chinle→Dakota）', 'laur_w',
     [(228, 12), (168, 30)], 'Chinle 12°N（红层+钙质层无煤）、Wingate 20°N、'
     'Morrison 32°N、Dakota 42°N', 'A'),
    ('anc_appl', '阿巴拉契亚—湾岸', 'laur_w',
     [(228, 14), (168, 24)], 'Louann 盐盆 22°N（163–161 Ma）；湾岸 228→168 北移约 10°', 'B'),
    ('anc_euro', '莫斯科—中欧（Wealden）', 'laur_e',
     [(228, 30), (168, 40)], 'Wealden 约 38°N（贝里阿斯—凡兰吟）；Solnhofen 约 30°N', 'B'),
    ('anc_ordo', '鄂尔多斯', 'nchi',
     [(228, 30), (168, 41)], '延安组 37°N（孢粉与角质层：暖湿、有季节性）', 'B'),
    ('anc_karoo', '卡鲁', 'gond_c',
     [(228, -52), (201, -44)], 'Molteno 50–55°S；Clarens 约 44°S', 'A'),
    ('anc_anta_e', '东南极', 'anta', [(228, -70), (168, -71)], 'Fremouw 约 72°S', 'B'),
    ('anc_anta_p', '南极半岛', 'anta', [(228, -62), (168, -63)],
     '半岛森诺曼期林约 65°S；与东南极差 8°，因为半岛是向外的弧', 'B'),
    ('anc_rus', '东欧台地', 'laur_e', [(228, 30), (168, 46)], '俄罗斯台地侏罗纪海侵序列；古地磁弱', 'C'),
]

# 两条订正（v2.110 §三）：原写错了，改过来
FIXES = [
    ('fix_molteno', '南非 Molteno 组', 'gond_c', -38, -52,
     'Anderson et al. 1998 专著；Pan et al. 2017 古昆虫：均用 50–55°S', 'A'),
    ('fix_clarens', '南非 Clarens 组', 'gond_c', -38, -44,
     'PaleoDB 44.1°S；Veevers 2004 约 45°S', 'A'),
]

# ── δ18O 实测（FACTCHECK-v2.111 §三）─────────────────────────────────
ISO = [
    ('iso_chinle', 'Chinle Petrified Forest', 228, 12, -4.4, 0.4, 4,
     '成岩碳酸盐，Blue Mesa 段', 'A', 'NMGS Guidebook 54, Table 1'),
    ('iso_morrison', 'Morrison Brushy Basin', 152, 32, -10.0, 0.65, 30,
     'Cleveland-Lloyd 湖沼碳酸盐', 'B', 'Brundridge et al. 2013, GSA Abst. 45(7)'),
    ('iso_wealden', 'Wealden Wessex 钙质层', 135, 38, -4.0, 0.5, 0,
     '保存良好的微晶', 'A', 'Robinson et al. 2002, JGS 159: 215–224'),
]

# ── 陆表海走廊（FACTCHECK-v2.111 §一）────────────────────────────────
SEAWAY = [
    ('wis', '西部内陆海道', 'laur_w',
     [(228, 0), (168, 380), (152, 0), (135, 0), (120, 250), (100, 750), (85, 800), (66, 450)],
     'Sundance 海 / Mowry / Greenhorn / Niobrara–Pierre / Fox Hills–Lance', 'B',
     '宽度取 800 km 是保守下限（文献 1000–1600）'),
    ('wsib', '西西伯利亚海', 'sibe',
     [(183, 500), (168, 700), (135, 900), (120, 700), (100, 350), (66, 0)],
     'Bazhenov 组黑色页岩为深水相', 'B', '宽度量级，各家 1000–2000 km'),
    ('tss', '撒哈拉海道（跨撒哈拉海侵）', 'gond_c',
     [(100, 200), (94, 400), (90, 200)], '森诺曼–土伦期浅海侵入，规模远小于 WIS', 'C',
     'v2.114 只做了一维影子，未上海图'),
]


def load_proxies():
    import proxies as P
    out = []
    for r in P.RECORDS:
        out.append(dict(
            id='lit_%s_%d' % (P.REC_BLOCK.get(r.name, 'x') if hasattr(P, 'REC_BLOCK') else 'x', r.ma),
            kind='lithofacies', name=r.name, age=[r.ma, r.ma],
            terrane=r.terrane, paleolat=r.lat, inland=r.inland,
            record=r.has, lacks=r.lacks, grade=r.grade, source=r.src,
            constrains=['气候带', '干湿', '岸内/内陆'],
            file='tools/proxies.py'))
    return out


def load_biotas():
    p = os.path.join(ROOT, 'data', 'biotas_v114.csv')
    out = []
    with open(p, encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            out.append(dict(
                id='bio_' + row['key'], kind='biogeo', name=row['name'],
                age=[float(row['hi']), float(row['lo'])],
                place=row['site'], terrane=row['tid'], block=row['bid'],
                paleolat=float(row['palat']), paleolon=float(row['palon']),
                record=[row['facies']], biome=row['biome'], grade=row['grade'],
                judge=row['judge'], source='biotas_v114.csv（原始文献随条目）',
                constrains=['陆块连通', '气候带', '生物群分区'],
                file='data/biotas_v114.csv'))
    return out


def load_features():
    d = json.load(open(os.path.join(ROOT, 'data', 'features_v1.json'), encoding='utf-8'))
    out = []
    for b in d['basins']:
        out.append(dict(
            id='basin_' + b['id'], kind='basin', name=b['name'],
            age=[b.get('t0', 0), b.get('t1', 0)], block=b['block'],
            record=[b['kind']], area_km2=b['area_km2'], grade='A',
            source='features_v1.json（每条的文献见 DESIGN-v2.123）',
            constrains=['岩相', '沉积环境', '气候例外'],
            file='data/features_v1.json'))
    for e in d['events']:
        out.append(dict(
            id='ev_' + e['id'], kind='event', name=e['name'],
            age=[e['t0'], e['t1']], region=e.get('region'), grade='A',
            source='features_v1.json',
            constrains=['时间线', '区域气候'],
            file='data/features_v1.json'))
    return out


def load_drift():
    d = json.load(open(os.path.join(ROOT, 'data', 'drift_pairs.json'), encoding='utf-8'))
    ages = d['ages']
    names = {'catl': '中大西洋（Newark↔Argana）', 'satl': '南大西洋（Sergipe↔Gabon）',
             'indm': '印度↔马达加斯加', 'indt': '印度↔塔里木（块）'}
    out = []
    for k, v in d['pairs'].items():
        if not v:
            continue
        out.append(dict(
            id='drift_' + k, kind='kinematic', name=names.get(k, k),
            age=[ages[0], ages[-1]], series=dict(zip([str(a) for a in ages], v)),
            grade='A', source='GPlates 逐片重建（tools/driftcheck.py）',
            constrains=['相对位置', '海陆打开时间'],
            file='data/drift_pairs.json'))
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    items = []
    for i, (aid, nm, tid, series, src, g) in enumerate(ANCHORS):
        items.append(dict(id=aid, kind='paleolat', name=nm, terrane=tid,
                          series={str(a): b for a, b in series},
                          grade=g, source=src, constrains=['古纬度'],
                          file='docs/FACTCHECK-v2.110-块位置与雨影.md'))
    for fid, nm, tid, old, new, src, g in FIXES:
        items.append(dict(id=fid, kind='paleolat_fix', name=nm, terrane=tid,
                          was=old, now=new, grade=g, source=src,
                          constrains=['古纬度'],
                          file='docs/FACTCHECK-v2.110-块位置与雨影.md'))
    for iid, nm, ma, lat, d18o, sd, n, note, g, src in ISO:
        items.append(dict(id=iid, kind='isotope', name=nm, age=[ma, ma],
                          paleolat=lat, d18o_vpdb=d18o, sd=sd, n=n, note=note,
                          grade=g, source=src, constrains=['气温', '水文'],
                          file='docs/FACTCHECK-v2.111-海道与同位素.md'))
    for sid, nm, tid, series, src, g, note in SEAWAY:
        items.append(dict(id='sea_' + sid, kind='seaway', name=nm, terrane=tid,
                          series={str(a): w for a, w in series}, grade=g,
                          source=src, note=note,
                          constrains=['海陆', '走廊', '岸向'],
                          file='docs/FACTCHECK-v2.111-海道与同位素.md'))
    items += load_proxies() + load_biotas() + load_features() + load_drift()

    cnt = {}
    for it in items:
        cnt[it['kind']] = cnt.get(it['kind'], 0) + 1
    grade = {}
    for it in items:
        g = it.get('grade', '?')
        grade[g] = grade.get(g, 0) + 1

    data = {'_doc': '地图证据库：独立于 GPlates 的地质/古生物约束。'
                    '每条注明它约束地图的什么。由 tools/build_evidence.py 生成。',
            '_version': 1,
            'counts': {'kind': cnt, 'grade': grade, 'total': len(items)},
            'kinds': {
                'paleolat': '古纬度锚点（古地磁/古气候联合）',
                'paleolat_fix': '被订正的古纬度',
                'lithofacies': '气候敏感沉积（岩相）',
                'biogeo': '生物群（生物古地理）',
                'basin': '受限盆地',
                'event': '气候事件',
                'isotope': 'δ¹⁸O 实测',
                'seaway': '陆表海走廊',
                'kinematic': '共轭点距离序列'},
            'items': items}
    json.dump(data, open(OUT, 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print('共 %d 条 → %s（%.0f KB）'
          % (len(items), os.path.basename(OUT),
             os.path.getsize(OUT) / 1024.0))
    for k, v in sorted(cnt.items(), key=lambda x: -x[1]):
        print('  %-14s %3d' % (k, v))
    print('等级：' + '  '.join('%s:%d' % (k, v) for k, v in sorted(grade.items())))


if __name__ == '__main__':
    main()
