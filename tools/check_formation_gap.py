# -*- coding: utf-8 -*-
"""组表差集：对每个生物群单元，用它的组名去 PBDB 拉整组属表，与库里 taxa 求差。

**为什么需要它**：单元挂了几年只有十来个属，但组的属表可能有二十个——
`bt_xinminbao` 就是这么发现 8 种鸟与龟一直缺席的。逐属查永远发现不了「整组没入库」。

用法：
    python tools/check_formation_gap.py                 # 全部单元
    python tools/check_formation_gap.py --sa            # 只扫南美（ref 落在 -92..-30 / -60..15）
    python tools/check_formation_gap.py --unit bt_allen

输出按「库外属数」降序，每行给出 PBDB 属数 / 库外数 / 现有数；末尾逐单元列出库外属名。

**注意**：库外属里通常一半是鱼、海生爬行类、蛋化石、足迹或现生属，需要人工过一遍约束。
"""
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pbdb
from guild_traits import TRAITS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(ROOT, 'data', 'biota_catalog.json')

# 不该算作缺口的：汇总/背景单元
SKIP_PREFIX = ('bg_realm_',)
SKIP_IDS = {'bt_santana', 'bt_santana_pterosaur', 'bt_santana_fish', 'bt_chubut',
            'bt_sauropod_gondwana', 'bt_coprolite', 'bt_ostracod', 'bt_radiolarian',
            'bt_classopollis', 'bt_rudist', 'bt_eggs_china', 'bt_tracks_gobi',
            'bt_dinosaur_global', 'bt_ceratopsian_asia'}


def fm_name(en):
    """从 en 字段取组名：去掉逗号后的地名与 Formation/Biota 之类后缀。"""
    s = (en or '').split(',')[0].strip()
    s = re.sub(r'\s+(Formations?|Fm|Biota|Fauna|Vertebrates|Flora|Pterosaurs|Fishes)$', '', s, flags=re.I)
    return s.split('&')[0].strip()


def main():
    cat = [x for x in json.load(io.open(CAT, encoding='utf-8'))['items']
           if x.get('kind') == 'biota' and (x.get('taxa') or [])]
    only_sa = '--sa' in sys.argv
    only_unit = None
    if '--unit' in sys.argv:
        only_unit = sys.argv[sys.argv.index('--unit') + 1]

    rows = []
    for x in cat:
        uid = x['id']
        if uid.startswith(SKIP_PREFIX) or uid in SKIP_IDS:
            continue
        if only_unit and uid != only_unit:
            continue
        if only_sa:
            r = x.get('ref') or [0, 0]
            if not (-92 <= r[0] <= -30 and -60 <= r[1] <= 15):
                continue
        nm = fm_name(x.get('en'))
        if not nm:
            continue
        try:
            d = pbdb.genera(formation=nm)
        except Exception as e:
            print('× %-24s %s' % (uid, e))
            continue
        if not d:
            rows.append((uid, nm, 0, [], len(x['taxa'])))
            continue
        miss = sorted(g for g, v in d.items()
                      if g not in TRAITS and v['n'] >= 1 and v['eag'] <= 228 and v['lag'] >= 66)
        rows.append((uid, nm, len(d), miss, len(x['taxa'])))

    rows.sort(key=lambda t: (-len(t[3]), t[0]))
    print('%-24s %-28s %4s %4s %4s' % ('单元', '查询组名', 'PBDB', '库外', '现有'))
    for uid, nm, n, miss, have in rows:
        flag = '  ←' if len(miss) >= 3 else ''
        print('%-24s %-28s %4d %4d %4d%s' % (uid, nm[:28], n, len(miss), have, flag))
    print()
    for uid, nm, n, miss, have in rows:
        if miss:
            print('%s（%s）：%s' % (uid, nm, ', '.join(miss)))
    tot = sum(len(t[3]) for t in rows)
    print('\n合计库外 %d 属（未过滤鱼/海生/蛋/足迹/现生）' % tot)


if __name__ == '__main__':
    main()
