# -*- coding: utf-8 -*-
"""PBDB（Paleobiology Database）取数工具。

用途：把「补物种」从「抄维基动物群表」升级为「查全球古生物数据库」。
PBDB 的 Data Service 2.2 是公开 REST JSON 接口，无需 key。

关键约束（踩过的坑，别重犯）：
  1. `limit=none` 非法，只能是正整数 / 0 / 'all'。大查询要用 limit + offset 分页，
     否则响应会被网关截断成非法 JSON（US 全白垩一次 1.5 MB 就被砍在半截）。
  2. 脊椎动物过滤用 `base_name=Vertebrata`（含子分类单元），
     `taxon_name=Vertebrata` 只匹配该节点本身，返回 0。
  3. 地层用 `formation=Cloverly`（不带 Fm/Formation 后缀），
     带后缀一律 0 条。
  4. PBDB 的 eag/lag 是**阶（stage）级区间**，来自采集点被归入的年代格。
     它比地层的真实放射年龄宽——克洛弗利组实为 115–104 Ma，PBDB 给 121.4–100.5。
     所以：**清单用它，年代只作上下界校验，不作权威**（SOP §1.5 不变）。

命令行用法：
    python tools/pbdb.py units US Cretaceous        # 枚举地层（按记录数排序）
    python tools/pbdb.py fm Cloverly                # 某地层的脊椎动物属表 + 年代
    python tools/pbdb.py range Majungasaurus        # 属的全球首末现（阶级）
    python tools/pbdb.py check                      # 全库比对：哪些属 PBDB 有、库里没有
"""
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'data', 'pbdb_cache')
BASE = 'https://paleobiodb.org/data1.2/'
UA = 'mesozoic-evolution/1.0 (research; contact via project repo)'
VERT = 'Vertebrata'
_PAGE = 500          # 单页上限，超过就被网关截断


def _url(path, **kw):
    qs = urllib.parse.urlencode(kw, doseq=True, safe=':|,')
    return BASE + path + '?' + qs


def _get(path, **kw):
    """带磁盘缓存的 GET。同一组参数只打一次网。"""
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
            time.sleep(0.4)          # 别把公共接口打疼
            return data
        except Exception as e:
            if attempt == 2:
                raise
            time.sleep(1.5 * (attempt + 1))
    return {}


def occs(page=False, cap=20000, **kw):
    """拉取产出记录。page=True 时自动翻页。

    `cap` 是翻页护栏（默认 2 万条）。**整支系查询会超过它**——Theropoda 连同鸟类
    有 2 万+ 条，撞到 cap 会静默截断，属表偏小而不报错 → 大支系统计必须显式放大。
    """
    kw.setdefault('limit', _PAGE if page else 'all')
    if not page:
        d = _get('occs/list.json', **kw)
        return d.get('records') or []
    out, off = [], 0
    while True:
        d = _get('occs/list.json', offset=off, **kw)
        recs = d.get('records') or []
        out.extend(recs)
        if len(recs) < _PAGE:
            break
        off += _PAGE
        if off > cap:
            break
    return out


def _gen(rec):
    """记录名 → 属名。种级名取空格前一段。"""
    n = rec.get('tna') or rec.get('idn') or ''
    return n.split(' ')[0]


def genera(formation=None, cc=None, interval=None, base=VERT, page=True):
    """返回 {属: {eag, lag, cls, odr, fam, n}}。

    eag/lag 取该属在本查询全部记录里的最大/最小，即「在本单元内的跨度」。

    **只收属级（rnk=5）与种级（rnk=3）记录**：目、科、亚科这些高阶元也带 `tna` 字段，
    混进来会造出「Anura」「Testudines」这种假的「属」。种级记录按空格前一段归到属。
    """
    kw = dict(show='ident,classext,time', base_name=base)
    if formation:
        kw['formation'] = formation
    if cc:
        kw['cc'] = cc
    if interval:
        kw['interval'] = interval
    recs = occs(page=page, **kw)
    out = {}
    for r in recs:
        if r.get('rnk') not in (3, 5):        # 3=种 5=属；其余是目/科等高阶元
            continue
        g = _gen(r)
        if not g or not g[0].isupper():
            continue
        e, l = r.get('eag'), r.get('lag')
        if e is None or l is None:
            continue
        d = out.setdefault(g, {'eag': 0, 'lag': 999, 'cls': '', 'odr': '', 'fam': '', 'n': 0})
        d['eag'] = max(d['eag'], e)
        d['lag'] = min(d['lag'], l)
        d['n'] += 1
        for k, f in (('cls', 'cll'), ('odr', 'odl'), ('fam', 'fml')):
            v = r.get(f)
            if v and not d[k] and v != 'NO_FAMILY_SPECIFIED':
                d[k] = v
    return out


def units(cc=None, interval=None, base=VERT, top=40):
    """枚举含化石的地层，按记录数降序。返回 [(地层, 记录数, 属数)]。"""
    kw = dict(show='strat', base_name=base)
    if cc:
        kw['cc'] = cc
    if interval:
        kw['interval'] = interval
    recs = occs(page=True, **kw)
    agg = {}
    for r in recs:
        f = r.get('sfm')
        if not f:
            continue
        a = agg.setdefault(f, [0, set()])
        a[0] += 1
        a[1].add(_gen(r))
    rows = [(k, v[0], len(v[1])) for k, v in agg.items()]
    rows.sort(key=lambda t: -t[1])
    return rows[:top]


def range_of(name):
    """属（或种）的全球首末现，阶级。返回 (最早, 最晚, 记录数)。"""
    recs = occs(page=True, base_name=name, show='time')
    if not recs:
        recs = occs(page=True, taxon_name=name, show='time')
    if not recs:
        return None
    return (max(r['eag'] for r in recs), min(r['lag'] for r in recs), len(recs))


def _main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    if cmd == 'units':
        cc = sys.argv[2] if len(sys.argv) > 2 else None
        iv = sys.argv[3] if len(sys.argv) > 3 else None
        for f, n, g in units(cc, iv, top=60):
            print('%-38s %5d 条  %3d 属' % (f[:38], n, g))
    elif cmd == 'fm':
        g = genera(formation=sys.argv[2])
        print('%-26s %-8s %s' % ('属', 'PBDB 区间', '纲 / 科'))
        for k in sorted(g):
            v = g[k]
            print('%-26s %6g–%-6g %s / %s' % (k, v['eag'], v['lag'], v['cls'], v['fam']))
        print('共 %d 属' % len(g))
    elif cmd == 'range':
        print(range_of(sys.argv[2]))
    elif cmd == 'check':
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import guild_traits as GT
        miss = []
        for n in sorted(GT.TRAITS):
            r = range_of(n)
            if not r:
                miss.append(n)
        print('PBDB 查不到的库内属 %d 个：' % len(miss))
        print(', '.join(miss))
    else:
        print(__doc__)


if __name__ == '__main__':
    _main()
