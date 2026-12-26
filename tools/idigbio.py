# -*- coding: utf-8 -*-
"""iDigBio 取数工具（美国为主的馆藏聚合器，用来做「单元 × 属」核验）。

为什么接这个：iDigBio 把美国各自然史博物馆的标本记录聚在一起（KU、FLMNH、AMNH、
MCZ、YPM、DMNS…），其中大量白垩纪的微体脊椎动物（哺乳类、蜥蜴、龟）**只在馆藏目录里，
从来没写进 PBDB**。它的强项正是我们最弱的一块：北美的「小型属」。

接口（v2，公开 REST，无需 key）：
    https://search.idigbio.org/v2/search/records/?rq={...}&limit=0    计数
    https://search.idigbio.org/v2/search/records/?rq={...}&limit=100  取记录

四条实测边界（2026-11-15 接入时踩过）：
  1. **主机名变了**：`api.idigbio.org` 与 `portal.idigbio.org` 都是 404，
     现役的是 **`search.idigbio.org`**。
  2. **检索字段是小写索引名**（`formation`、`country`、`stateprovince`、
     `recordset`、`basisofrecord`），但**记录里的字段名是原始大小写**：
     学名是 `dwc:scientificName`（大写 N），写成 `dwc:scientificname` 一律取不到。
     化石过滤值是 `"fossilspecimen"`（**没有空格**）——写成 `"fossil specimen"`
     恒为 0，而 iDigBio 全库化石其实是 **762.8 万条**，就是这个写法。
  3. **没有属级聚合接口**：`topfields` 被忽略、`/v2/top/records` 返回空壳。
     所以它做不了「列出某地层的全部属」，只能做**定向核验**：
     「属 X 是否出现在地层 Y」。发现新属要靠 GBIF 或 PBDB。
     另：每条记录的 `indexTerms` 里有 `member`（段）与 `continent`，
     做「同一组内分成员」的核对很有用（例：Maevarano 的 485 条里 member="lac kinkony"）。
  4. **大分页很慢**：`limit=1000` 会超时（90 s 未返回），`limit=100` 约 2 s。
     批量拉记录不现实，本项目只把它当核验工具。

用法：
    python tools/idigbio.py taxon Majungasaurus
    python tools/idigbio.py fm "Hell Creek" Triceratops     # 单元 × 属
    python tools/idigbio.py scan "Maevarano"               # 抽样 100 条看属分布（说明用）
"""
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'data', 'idigbio_cache')
BASE = 'https://search.idigbio.org/v2/search/records/'
UA = 'mesozoic-evolution/1.0 (research; contact via project repo)'


def _get(rq, **kw):
    """rq 是 dict（检索式），kw 里放 limit/offset。"""
    os.makedirs(CACHE, exist_ok=True)
    sig = json.dumps(rq, sort_keys=True, ensure_ascii=False) + '|' + json.dumps(kw, sort_keys=True)
    key = ''.join(c if c.isalnum() or c in '-_.' else '_' for c in sig)[:200]
    fp = os.path.join(CACHE, key + '.json')
    if os.path.exists(fp):
        with io.open(fp, encoding='utf-8') as f:
            return json.load(f)
    qs = urllib.parse.urlencode(dict(rq=json.dumps(rq, ensure_ascii=False), **kw))
    req = urllib.request.Request(BASE + '?' + qs, headers={'User-Agent': UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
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


def cnt(**rq):
    rq.setdefault('basisofrecord', 'fossilspecimen')
    return _get(rq, limit=0).get('itemCount')


def records(**rq):
    rq.setdefault('basisofrecord', 'fossilspecimen')
    return _get(rq, limit=100).get('items') or []


def _main():
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    if cmd == 'taxon':
        n = sys.argv[2]
        print('%-24s %6d 条（化石）' % (n, cnt(scientificname=n)))
    elif cmd == 'fm':
        fm, g = sys.argv[2], sys.argv[3]
        print('%-22s × %-20s %5d 条' % (fm, g, cnt(formation=fm, scientificname=g)))
    elif cmd == 'scan':
        fm = sys.argv[2]
        rows = records(formation=fm)
        agg = {}
        for it in rows:
            n = (it.get('data') or {}).get('dwc:scientificName') or ''
            if n:
                agg[n.split(' ')[0]] = agg.get(n.split(' ')[0], 0) + 1
        top = sorted(agg.items(), key=lambda t: -t[1])
        print('"%s" 前 %d 条化石记录里的属：' % (fm, len(rows)))
        for k, v in top[:30]:
            print('  %-28s %d' % (k[:28], v))
    else:
        print(__doc__)


if __name__ == '__main__':
    _main()
