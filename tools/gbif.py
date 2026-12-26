# -*- coding: utf-8 -*-
"""GBIF 取数工具（化石记录 + 属级清单）。

为什么接这个：PBDB 只有**已录入的文献产出点**，博物馆馆藏目录里的大量标本
（尤其北美、欧洲的老馆藏）从来没进 PBDB。GBIF 是全球馆藏聚合器，2023 年有研究
指出它的化石产出记录数与独立地点数都超过 PBDB。它的价值不在年代（GBIF 的年代
字段很粗），而在**「这个地层里到底有哪些属」**——正好补 PBDB 清单的漏。

接口（Data Service v1，公开 REST，无需 key）：
    https://api.gbif.org/v1/species/match?name=Genus        属名 → usageKey
    https://api.gbif.org/v1/occurrence/search?...           产出记录检索
    https://api.gbif.org/v1/species/{key}                   按 key 取分类

四条实测边界（2026-11-15 接入时踩过）：
  1. **化石记录必须显式过滤** `basisOfRecord=FOSSIL_SPECIMEN`，否则混进现生标本。
     GBIF 全库化石记录约 1026 万条，其中大半是微体古生物与无脊椎动物。
  2. **属级聚合只能用 `facet=genusKey`**，`facet=genus` 返回空。拿到的是数字 key，
     要再逐条 `/species/{key}` 换成名字（有缓存，不心疼）。
  3. **地层字段是 `formation`**，取值是自由文本，匹配靠字符串相等：
     `formation=Kem Kem` 有 127 条，`formation=Ifezouane` 只有 1 条。
     同一个单元在不同馆藏里可能写成 "Maevarano" / "Maevarano Fm"，
     所以查不到时要换写法重试，别直接判「没有」。
  4. **GBIF 不提供阶级年代**（`earlyInterval` 常常空），年代一律回 `range_manual.py`。
     这里的产出记录只用来回答「有哪些属」，不用来定年代。

用法：
    python tools/gbif.py match Spinosaurus
    python tools/gbif.py taxon Spinosaurus        # 记录数 + 大洲/国家/数据集分布
    python tools/gbif.py fm "Kem Kem"             # 该地层的属表（按记录数排序）
    python tools/gbif.py diff "Kem Kem"           # 与库内 TRAITS 比，列出库里没有的属
    python tools/gbif.py continent AFRICA         # 某大洲的化石属排行（属名已解析前 N 个）
"""
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'data', 'gbif_cache')
BASE = 'https://api.gbif.org/v1/'
UA = 'mesozoic-evolution/1.0 (research; contact via project repo)'
FOSSIL = 'FOSSIL_SPECIMEN'


def _url(path, **kw):
    return BASE + path + '?' + urllib.parse.urlencode(kw, doseq=True, safe=':|,')


def _get(path, **kw):
    """带磁盘缓存的 GET。"""
    os.makedirs(CACHE, exist_ok=True)
    key = path.replace('/', '_') + '__' + urllib.parse.urlencode(sorted(kw.items()))[:180]
    key = ''.join(c if c.isalnum() or c in '-_.' else '_' for c in key)[:200]
    fp = os.path.join(CACHE, key + '.json')
    if os.path.exists(fp):
        with io.open(fp, encoding='utf-8') as f:
            return json.load(f)
    req = urllib.request.Request(_url(path, **kw), headers={'User-Agent': UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read().decode('utf-8'))
            with io.open(fp, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(data, f, ensure_ascii=False)
            time.sleep(0.3)
            return data
        except Exception:
            if attempt == 2:
                raise
            time.sleep(1.5 * (attempt + 1))
    return {}


def match(name):
    """属名 → usageKey（不保证是属，调用方自己看 rank）。"""
    d = _get('species/match', name=name)
    return d.get('usageKey'), d.get('rank'), d.get('confidence')


def name_of(key):
    """usageKey → (canonicalName, phylum, class, order, family)。"""
    d = _get('species/%s' % key)
    return (d.get('canonicalName') or d.get('scientificName') or '?',
            d.get('phylum') or '', d.get('class') or '',
            d.get('order') or '', d.get('family') or '')


def count(**kw):
    kw.setdefault('basisOfRecord', FOSSIL)
    kw['limit'] = 0
    return _get('occurrence/search', **kw).get('count')


def facet_genera(limit=400, **kw):
    """按 genusKey 聚合，返回 [(canonicalName, count, phylum, class)]，按记录数降序。"""
    kw.setdefault('basisOfRecord', FOSSIL)
    kw.update(limit=0, facet='genusKey', facetLimit=limit)
    d = _get('occurrence/search', **kw)
    out = []
    for f in d.get('facets') or []:
        if f.get('field') != 'GENUS_KEY':
            continue
        for c in f['counts']:
            n, ph, cl, _o, _fa = name_of(c['name'])
            out.append((n, c['count'], ph, cl))
    out.sort(key=lambda t: -t[1])
    return out


def _library():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import guild_traits as GT
    return set(GT.TRAITS)


def _main():
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    arg = sys.argv[2] if len(sys.argv) > 2 else None

    if cmd == 'match':
        print(match(arg))
    elif cmd == 'taxon':
        k, rk, cf = match(arg)
        print('%s → key %s（rank %s，置信度 %s）' % (arg, k, rk, cf))
        if not k:
            return
        n = count(taxonKey=k)
        print('化石记录 %d 条' % n)
        d = _get('occurrence/search', basisOfRecord=FOSSIL, taxonKey=k, limit=0,
                 facet='continent', facetLimit=10)
        for f in d.get('facets') or []:
            print('  大洲', [(c['name'], c['count']) for c in f['counts']])
        d = _get('occurrence/search', basisOfRecord=FOSSIL, taxonKey=k, limit=0,
                 facet='country', facetLimit=10)
        for f in d.get('facets') or []:
            print('  国家', [(c['name'], c['count']) for c in f['counts']])
        d = _get('occurrence/search', basisOfRecord=FOSSIL, taxonKey=k, limit=0,
                 facet='datasetKey', facetLimit=5)
        for f in d.get('facets') or []:
            print('  数据集', [(c['name'][:8], c['count']) for c in f['counts']])
    elif cmd == 'fm':
        rows = facet_genera(formation=arg)
        print('%-24s %5s  %s' % ('属', '记录', '门 / 纲'))
        for n, c, ph, cl in rows:
            print('%-24s %5d  %s / %s' % (n[:24], c, ph, cl))
        print('共 %d 属 / 总记录 %d' % (len(rows), count(formation=arg)))
    elif cmd == 'diff':
        have = _library()
        rows = facet_genera(formation=arg)
        miss = [(n, c, ph, cl) for n, c, ph, cl in rows
                if n not in have and ph == 'Chordata']
        print('GBIF "%s"：%d 属，其中库里没有的 %d 个' % (arg, len(rows), len(miss)))
        for n, c, ph, cl in miss:
            print('  %-26s %4d 条  %s' % (n[:26], c, cl))
    elif cmd == 'continent':
        rows = facet_genera(continent=arg, limit=60)
        print('%-26s %6s  %s' % ('属', '记录', '门 / 纲'))
        for n, c, ph, cl in rows:
            print('%-26s %6d  %s / %s' % (n[:26], c, ph, cl))
    else:
        print(__doc__)


if __name__ == '__main__':
    _main()
