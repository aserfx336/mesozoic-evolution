# -*- coding: utf-8 -*-
"""同物异名合并：把次异名属并入有效属，删掉重复条目。

用法：
    python tools/_merge_synonyms.py anaschisma
    python tools/_merge_synonyms.py brasilodon
    python tools/_merge_synonyms.py groebertherium

规则（与 docs/物种补全SOP.md 一致）：
- 保留有效名（senior synonym），删除次异名属的 TRAITS / RANGE / ECONICHE 行
- 有效属的年代取各次异名区间的**并集**（older = max，younger = min）
- 性状只在有效属原本不存在时才新建；已存在则保留原条目
- catalog 的 taxa 里把次异名换成有效名并去重
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GT = os.path.join(ROOT, 'tools', 'guild_traits.py')
RM = os.path.join(ROOT, 'tools', 'range_manual.py')
CAT = os.path.join(ROOT, 'data', 'biota_catalog.json')

# senior -> (次异名列表, 若需新建则给出的性状行, 出处)
MERGES = {
    'anaschisma': (
        'Anaschisma',
        ['Koskinonodon', 'Apachesaurus'],
        "    'Anaschisma':              ('', 300, 'pisc', 0, '两栖类', 'species'),  # "
        "北美钦利组/雷东达组，诺利期；Gee et al. 2019 把 Koskinonodon、Buettneria、"
        "Borborophagus 并入本属，Apachesaurus 现作 A. gregorii\n",
        (223.0, 208.0),
        "北美钦利组/石化森林（诺利期）；Koskinonodon 与 Apachesaurus 区间并集",
        {'aquatic'},
    ),
    'brasilodon': (
        'Brasilodon',
        ['Brasilitherium'],
        None,                      # Brasilodon 已在库
        (226.0, 216.0),
        "巴西南里奥格兰德州卡图里塔组（诺利期）；原文即含 Brasilitherium 区间",
        set(),
    ),
    'groebertherium': (
        'Groebertherium',
        ['Alamitherium', 'Brandonia'],
        None,                      # Groebertherium 已在库
        (75.0, 66.0),
        "阿根廷内格罗河省洛斯阿拉米托斯组（坎潘期）；Rougier et al. 2021 把 "
        "Alamitherium、Barberenia、Brandonia 列为次异名",
        {'burrow', 'nocturnal'},
    ),
}


def drop_line(path, name):
    """删掉以 '    'Name':' 开头的整行，返回是否删到。"""
    s = io.open(path, encoding='utf-8').read()
    pat = re.compile(r"^ *'%s':.*\n" % re.escape(name), re.M)
    s2, n = pat.subn('', s)
    if n:
        io.open(path, 'w', encoding='utf-8', newline='\n').write(s2)
    return n


def drop_eco_line(path, name):
    s = io.open(path, encoding='utf-8').read()
    pat = re.compile(r"^ *'%s': *\{[^}]*\},\n" % re.escape(name), re.M)
    s2, n = pat.subn('', s)
    if n:
        io.open(path, 'w', encoding='utf-8', newline='\n').write(s2)
    return n


def ensure_traits_row(row, senior):
    s = io.open(GT, encoding='utf-8').read()
    if re.search(r"^ *'%s':" % re.escape(senior), s, re.M):
        return 'exists'
    marker = "\n}\n\n# ── 科级/类群级节点"
    assert marker in s, '找不到 TRAITS 结尾标记'
    s = s.replace(marker, "\n" + row + marker, 1)
    io.open(GT, 'w', encoding='utf-8', newline='\n').write(s)
    return 'added'


def set_range(senior, rng, note):
    s = io.open(RM, encoding='utf-8').read()
    pat = re.compile(r"^ *'%s': *\([^)]*\),.*$" % re.escape(senior), re.M)
    line = "    '%s':%s(%g, %g),  # %s" % (
        senior, ' ' * max(1, 25 - len(senior)), rng[0], rng[1], note)
    if pat.search(s):
        s2, n = pat.subn(line, s)
        assert n == 1
        io.open(RM, 'w', encoding='utf-8', newline='\n').write(s2)
        return 'updated'
    i = s.rstrip().rfind('}')
    s = s[:i] + line + "\n" + s[i:]
    io.open(RM, 'w', encoding='utf-8', newline='\n').write(s)
    return 'added'


def ensure_eco(senior, tags):
    """ECONICHE 用 setdefault 追加：字典本身由 EN 与 update 拼成，直接插行不稳。"""
    if not tags:
        return 'skip'
    s = io.open(GT, encoding='utf-8').read()
    if re.search(r"^ *'%s': *\{" % re.escape(senior), s, re.M):
        return 'exists'
    line = "ECONICHE.setdefault('%s', {%s})" % (
        senior, ', '.join("'%s'" % t for t in sorted(tags)))
    # 接在最后一个 ECONICHE.setdefault 之后
    idx = s.rfind('ECONICHE.setdefault(')
    if idx > 0:
        end = s.find('\n', idx)
        s = s[:end + 1] + line + '\n' + s[end + 1:]
    else:
        s = s.rstrip('\n') + '\n' + line + '\n'
    io.open(GT, 'w', encoding='utf-8', newline='\n').write(s)
    return 'added'


def merge(key):
    senior, juniors, row, rng, note, tags = MERGES[key]
    print('== 合并 →', senior, '（次异名：%s）' % '、'.join(juniors))

    if row:
        print('  TRAITS:', ensure_traits_row(row, senior))
    for j in juniors:
        n1 = drop_line(GT, j)
        n2 = drop_line(RM, j)
        n3 = drop_eco_line(GT, j)
        print('  %-14s 删 TRAITS %d / RANGE %d / ECO %d' % (j, n1, n2, n3))

    print('  RANGE:', set_range(senior, rng, note))
    print('  ECONICHE:', ensure_eco(senior, tags))

    cat = json.load(io.open(CAT, encoding='utf-8'))
    changed = []
    for it in cat['items']:
        tax = it.get('taxa') or []
        if not any(j in tax for j in juniors):
            continue
        out = []
        for t in tax:
            t2 = senior if t in juniors else t
            if t2 not in out:
                out.append(t2)
            if t != t2:
                changed.append((it['id'], t, t2))
        it['taxa'] = out
    json.dump(cat, io.open(CAT, 'w', encoding='utf-8', newline='\n'),
              ensure_ascii=False, indent=1)
    for c in changed:
        print('  catalog %-20s %s → %s' % c)


if __name__ == '__main__':
    for k in sys.argv[1:]:
        merge(k)
