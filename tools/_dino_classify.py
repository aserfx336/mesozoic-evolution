# -*- coding: utf-8 -*-
"""分母差集分类：1588 属里「库外」的那些，到底是缺口还是约束。

分五类（按可收回性从高到低）：
  SHEET_EXCL  清单里已显式判「不收」（行首 ~），理由见对应单元清单
  ICHNO       足迹属（-ipus/-ichnus/-ichnites/-opus/-podus/-pous/-ichnium）
  LOW_N       单条记录（n<=1）：多半是疑名或一次性报道
  COARSE      首末现跨度 >15 Myr：只有阶粗格，落不了 5 Myr 帧
  CAND        剩下——这才需要逐个查文献与产地
"""
import io
import json
import os
import re
import sys
import collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import guild_traits as GT  # noqa: E402

ICHNO_RE = re.compile(r'(ipus|ichnus|ischnium|ichnites|ichnium|ichnos|opus|podus|pous|opos)$', re.I)
EGG_RE = re.compile(r'(oolithus|oolithes|oolithidae)$', re.I)
# PBDB 里鸟的 cll 是 Reptilia（不是 Aves），cll 过滤无效 → 用目/科兜
BIRD_ODR = {'Galliformes', 'Anseriformes', 'Passeriformes', 'Charadriiformes', 'Gruiformes',
            'Columbiformes', 'Pelecaniformes', 'Ciconiiformes', 'Accipitriformes', 'Strigiformes',
            'Coraciiformes', 'Piciformes', 'Psittaciformes', 'Falconiformes', 'Procellariiformes',
            'Sphenisciformes', 'Podicipediformes', 'Gaviiformes', 'Suliformes', 'Apodiformes',
            'Caprimulgiformes', 'Cuculiformes', 'Otidiformes', 'Pterocliformes', 'Struthioniformes',
            'Rheiformes', 'Casuariiformes', 'Apterygiformes', 'Tinamiformes', 'Phoenicopteriformes',
            'Bucerotiformes', 'Trogoniformes', 'Coliiformes', 'Leptosomiformes', 'Eurypygiformes',
            'Phaethontiformes', 'Opisthocomiformes', 'Musophagiformes', 'Mesitornithiformes',
            'Hesperornithiformes', 'Ichthyornithiformes', 'Gastornithiformes', 'Lithornithiformes',
            'Confuciusornithiformes', 'Omnivoropterygiformes', 'Hongshanornithiformes',
            'Gansuiformes', 'Yanornithiformes', 'Songlingornithiformes', 'Ambiortiformes',
            'Patagopterygiformes', 'Avisauriformes', 'Eurolimnornithiformes', 'Chaoyangornithiformes',
            'Jeholornithiformes', 'Sapeornithiformes', 'Zhongornithiformes', 'Alexornithiformes'}
BIRD_FAM = {'Phasianidae', 'Megapodiidae', 'Odontophoridae', 'Tetraonidae', 'Numididae',
            'Cracidae', 'Meleagrididae', 'Gallinuloididae', 'Avisauridae', 'Alexornithidae',
            'Hesperornithidae', 'Ichthyornithidae', 'Gastornithidae', 'Dromornithidae',
            'Presbyornithidae', 'Anhimidae', 'Anatidae', 'Songlingornithidae', 'Hongshanornithidae',
            'Confuciusornithidae', 'Gobipterygidae', 'Enantiornithidae', 'Apsaravidae',
            'Pengornithidae', 'Bohairornithidae', 'Longipterygidae', 'Cathayornithidae'}
# 已确认为足迹/蛋，但名字不合上面正则的老名字（PBDB 一类）
ICHNO_NAMES = {'Dinosauropodes', 'Harpedactylus', 'Plectropterna', 'Trihamus', 'Xiphopeza',
               'Stenonyx', 'Komlosaurus', 'Anchisauripus', 'Grallator', 'Eubrontes', 'Otozoum',
               'Batrachopus', 'Chirotherium', 'Rotodactylus', 'Kayentapus', 'Trisauropodiscus',
               'Sauropus', 'Brontopodus', 'Parabrontopodus', 'Tetrasauropus', 'Apatopus'}
DINO_LABELS = {'兽脚类', '蜥脚类', '蜥脚形类', '蜥臀类', '鸟脚类', '角龙类', '甲龙类',
               '鸟臀类', '剑龙类', '肿头龙类'}


def main():
    dd = json.load(io.open(os.path.join(ROOT, 'data', 'dino_denominator.json'), encoding='utf-8'))
    rows = dd['rows']
    ex = json.load(io.open(os.path.join(ROOT, 'data', 'sheet_excluded.json'), encoding='utf-8'))
    aves = set(json.load(io.open(os.path.join(ROOT, 'data', 'aves_occ_genera.json'), encoding='utf-8')))
    lib = set(GT.TRAITS)
    lib_dino = {g for g, v in GT.TRAITS.items() if isinstance(v, tuple) and v[4] in DINO_LABELS}

    # cll 过滤漏掉的鸟（PBDB 里不少鸟的 cll 不是 Aves）——用 Aves 属表再剔一次
    n_bird = sum(1 for r in rows if r['g'] in aves)
    rows = [r for r in rows if r['g'] not in aves]
    names = {r['g'] for r in rows}
    miss = [r for r in rows if r['g'] not in lib]
    print('分母剔掉 %d 个漏网鸟属；剩 %d 属（论文 1588）' % (n_bird, len(names)))
    print('库内覆盖 %d，库外 %d' % (len(names & lib), len(miss)))
    print('库内非鸟恐龙标签属 %d，其中不在分母里的 %d 个：'
          % (len(lib_dino - aves), len(lib_dino - names)))
    print('  ' + ', '.join(sorted(lib_dino - names)[:40]))

    cls = collections.Counter()
    buckets = collections.defaultdict(list)
    for r in miss:
        g = r['g']
        if g in ex:
            k = 'SHEET_EXCL'
        elif g in aves or r['odr'] in BIRD_ODR or r['fam'] in BIRD_FAM:
            k = 'BIRD'
        elif ICHNO_RE.search(g) or g in ICHNO_NAMES:
            k = 'ICHNO'
        elif EGG_RE.search(g):
            k = 'EGG'
        elif r['n'] <= 1:
            k = 'LOW_N'
        elif (r['eag'] - r['lag']) > 15:
            k = 'COARSE'
        else:
            k = 'CAND'
        cls[k] += 1
        buckets[k].append(r)

    print('\n库外 %d 属分类：' % len(miss))
    for k in ('SHEET_EXCL', 'BIRD', 'ICHNO', 'EGG', 'LOW_N', 'COARSE', 'CAND'):
        print('  %-11s %4d' % (k, cls[k]))

    print('\n── CAND 里按科聚合（>=3 属）──')
    fam = collections.Counter(r['fam'] or '(未知)' for r in buckets['CAND'])
    for f, n in fam.most_common(40):
        if n >= 3:
            gs = sorted(r['g'] for r in buckets['CAND'] if (r['fam'] or '(未知)') == f)
            print('%-26s %2d  %s' % (f, n, ', '.join(gs)))

    with io.open(os.path.join(ROOT, 'data', 'dino_missing_class.txt'), 'w',
                 encoding='utf-8', newline='\n') as f:
        for k in ('CAND', 'COARSE', 'LOW_N', 'ICHNO', 'SHEET_EXCL'):
            f.write('### %s (%d)\n' % (k, len(buckets[k])))
            for r in sorted(buckets[k], key=lambda r: r['g']):
                f.write('%-26s %-16s %6g-%-6g n=%-4d %-24s %s\n'
                        % (r['g'], r['grp'], r['eag'], r['lag'], r['n'],
                           r['fam'] or '-', (ex.get(r['g']) or [''])[0]))
            f.write('\n')
    print('\n→ data/dino_missing_class.txt')


if __name__ == '__main__':
    main()
