# -*- coding: utf-8 -*-
"""重锚：用 GPlates 逐片重建校准每块地的古纬度，并判定「哪些块不能这么校」。

为什么非做不可（v2.112 的账）：
  biotas.py 把 20 个生物群钉上坐标以后，按地体比「GPlates 纬度 − 模型块纬度」，
  非洲中位差 **+27.5°**、华南 +14.8、华北 +10.9。追下去发现错在**锚点**，
  不在插值：`congo` 表里写 −24/−16，GPlates 拿同一参考点给 −35.7/−24.0；
  `wafr` 写 −18/−13，GPlates 给 −6.2/+5.4——两块在表里只差 6°，实际应差 29°。
  21 条岩性记录没抓到它：`gond_c` 上唯一的记录是安哥拉 Loeme 盐（−12°），
  而盐在 10–30° 都能成。

但这个模型不能无脑全吃。跑完 37 个块以后，它有两类失效，分开处理：

  失效一 · **增生地体**。GPlates 的板块划分是**现代**的。华北、华南、基梅里、
  塔里木、西缅、印支、阿穆尔今天都是欧亚板块的一部分，模型于是把它们
  当欧亚来转——228 Ma 给鄂尔多斯 +48.5°、给华南 +42.8°、给伊朗 +16.1°、
  给西缅 −0.5°。而古地磁与生物群都说华北在 25–30°、伊朗在南纬 20–30°、
  西缅在冈瓦纳北缘（南纬 30°）。**这不是模型算错，是问错了对象**：
  它回答的是「欧亚板块在那个位置是多少度」，不是「这块地是多少度」。
  这一类保留手工轨迹，表里的 `src` 记作 `'manual'`。

  失效二 · **代表点敏感**。旋转让同一块地的不同部分落在不同纬度：
  撒哈拉 (3E,28N) 在 228 Ma 是 +1.6°，(5E,20N) 是 −6.2°，同一年差 8°。
  所以一块地不只取一个点，取 2–3 个点求中位数，**极差记作 Δrep**——
  这个数就是「这块地的纬度到底有多不定」，不是可以省掉的装饰。

用法：
  python tools/reanchor.py --fetch     # 联网抓，写 data/paleo_blocks_v113.json
  python tools/reanchor.py             # 打印对照表（离线可跑，读缓存）
  python tools/reanchor.py --check     # 校验 world_model 里的 ANCHOR 与缓存一致
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import world_model as G          # noqa: E402

MODEL = 'PALEOMAP'          # v2.119 起默认；底图也用这一套，两边才一致


def cache_path(model=None):
    return os.path.join(ROOT, 'data', 'paleo_blocks_%s.json'
                        % (model or MODEL).lower())

# 每块 2–3 个现代采样点，求中位数。多点不是为了好看：见模块头的「失效二」。
# 选点规矩：必须落在该块今天所在的那个板块上，且覆盖块的南北跨度。
PTS = {
    # 北美（北美板块）
    'cord': [(-118, 40), (-115, 45), (-120, 35)],
    'wint_n': [(-110, 47), (-108, 50), (-112, 44)],
    'wint_s': [(-108, 37), (-112, 34), (-105, 40)],
    'appl': [(-88, 33), (-85, 38), (-92, 30)],
    # 欧洲
    'iber': [(-4, 40), (-2, 37), (-8, 42)],
    'cent': [(10, 48), (5, 45), (15, 50)],
    'eeur': [(40, 53), (35, 50), (45, 56)],
    # 西伯利亚（西伯利亚克拉通 = 欧亚核心，模型可信）
    'wsib': [(75, 60), (70, 56), (80, 64)],
    'csib': [(100, 64), (95, 60), (105, 68)],
    'vero': [(135, 68), (130, 65), (140, 71)],
    # 华北 / 华南 / 基梅里（增生地体，只留作对照，不采用）
    'ordos': [(108, 37), (106, 40), (110, 34)],
    'yanliao': [(119, 42), (117, 45), (121, 39)],
    'jiao': [(122, 37), (120, 40), (124, 34)],
    'sich': [(105, 30), (103, 33), (107, 27)],
    'xia': [(119, 27), (117, 30), (121, 24)],
    'you': [(105, 24), (103, 26), (107, 22)],
    'iran': [(54, 32), (52, 36), (57, 29)],
    'afgh': [(65, 34), (62, 37), (68, 31)],
    # 冈瓦纳西部（南美板块）
    'amaz': [(-60, -5), (-65, -3), (-55, -8)],
    'serg': [(-37, -10), (-38, -8), (-36, -12)],
    'para': [(-65, -28), (-60, -24), (-63, -33)],
    'pata': [(-68, -45), (-65, -50), (-70, -42)],
    # 冈瓦纳中部（非洲板块）
    'congo': [(22, -5), (25, 0), (18, -8)],
    'karoo': [(25, -31), (28, -28), (22, -33)],
    # v2.113：非洲从 3 块切到 7 块，每块一个代表区
    'magh': [(-4, 32), (-2, 35), (-6, 30)],
    'sahw': [(5, 18), (2, 22), (8, 15)],
    'sahe': [(18, 20), (22, 24), (14, 17)],
    'guin': [(5, 8), (8, 5), (2, 10)],
    'tanz': [(35, -9), (37, -6), (33, -11)],
    # 印度 + 马达加斯加
    'dec': [(77, 18), (75, 22), (80, 15)],
    'mada': [(47, -19), (46, -22), (49, -16)],
    # 澳洲
    'waus': [(120, -25), (125, -28), (115, -22)],
    'eaus': [(145, -25), (140, -22), (148, -28)],
    'tas': [(146, -33), (151, -30), (143, -36)],
    # 南极（避开极点 10° 以内）
    'eant': [(90, -75), (80, -72), (100, -78)],
    'trams': [(0, -78), (20, -76), (150, -78)],
    'pen': [(-60, -65), (-65, -68), (-55, -63)],
    # ── v2.113 新增的六块地（全是增生地体，只取来存证，不采用） ──────────
    # v2.115：补到块级。v2.113 只给了地体级一个点，于是这六块地的 12 个块
    # 在 map 上没有经度——地图画不出来。地体级的点只用来定「这块地在哪」，
    # 块级的点用来定「这块地的这一片在哪」。
    'tar_n': [(82, 41), (85, 39), (79, 42)],
    'tar_s': [(80, 37), (83, 39), (77, 36)],
    'tuh': [(89, 43), (92, 44), (87, 42)],
    'wbur': [(95, 22), (96, 25), (94, 20)],
    'ebur': [(97, 21), (98, 24), (96, 19)],
    'mong': [(105, 45), (110, 44), (100, 46)],
    'beic': [(115, 50), (120, 52), (112, 48)],
    'gobi': [(95, 47), (98, 49), (92, 45)],
    # v2.163：**准噶尔**原来整条没有采样点。它是 50 块里唯一一块 PTS 为空的，
    # 于是经纬都走兜底：经度用「西伯利亚载体 + 现代偏移」，纬度用轨迹外推。
    # 实测 228 Ma 把它放到 19.3°E/45°N（欧洲），168/152 Ma 到 72–74°E，
    # 而石树沟自己的点落在 96–107°E —— 差 1 700–1 800 km。
    # 三块的石树沟/卡拉套判据全被这一条带偏。采样点取准噶尔盆地内部，
    # 现代板块分区里是 450 号板（与石树沟的参考点同板）。
    'jung': [(87.0, 45.0), (85.0, 44.5), (88.5, 44.0)],
    # v2.163：哈萨克—天山（见 world_model.BLOCKS['sibe'] 的说明）
    # 第三点取天山（72.5,40.8）而不是北哈萨克（68,45）：费尔干纳在 467 号板，
    # 与哈萨克（466）在模型里是两块地，只用 466 的点采样会让它被 800 km 外的
    # 位置代表。哈萨克—天山本来就是一整块拼贴体，两点各取一个。
    'kaz': [(70.0, 44.0), (72.0, 42.0), (72.5, 40.8)],
    # v2.159：印支东缘/安南山脉/飞驒/铁父——原来没有采样点，只能拿常数经度，
    # 换模型后 41 个格子落海。补 2 点，让它们跟模型走。
    'khor': [(102.5, 16.0), (101.0, 14.0)],
    'anna': [(105.5, 18.5), (107.0, 15.0)],
    'hida': [(137.2, 36.2), (136.0, 34.5)],
    'tet': [(137.0, 35.5), (136.5, 36.5)],
    'jp': [(138, 36), (141, 39), (135, 33)],
    'indo': [(102, 16), (105, 19), (99, 13)],
}

# 用不用 GPlates 的锚点。'gp' = 采信（该块所属板块在中生代是独立刚体）；
# 'manual' = 不采信（增生地体：模型答的是欧亚，不是它自己）。
SRC = {}
for _t, _bs in G.BLOCKS.items():
    for _b in _bs:
        SRC[_b[0]] = 'gp'
for _b in ('ordos', 'yanliao', 'jiao', 'sich', 'xia', 'you',
           'iran', 'afgh', 'tarim', 'jung', 'sibu', 'wbur', 'amur',
           'jp', 'hida', 'tet', 'indo', 'khor', 'anna'):
    SRC[_b] = 'manual'
SRC['vero'] = 'manual'     # 228–152 Ma 全无覆盖（模型没这段的旋转）

# 极区与高纬：MATTHEWS2016 在南纬 70 以南没有洋底磁条带做约束，旋转是外推的。
for _b in ('waus', 'eaus', 'tas', 'eant', 'trams', 'pen'):
    SRC[_b] = 'manual'

WHY = {
    'ordos': '华北克拉通中生代独立，晚三叠才经秦岭缝合贴上；模型当欧亚转',
    'yanliao': '同上',
    'jiao': '同上',
    'sich': '扬子/华南印支期才与华北碰撞；模型当欧亚转',
    'xia': '同上',
    'you': '同上',
    'iran': '基梅里增生地体，二叠纪才从冈瓦纳北缘裂开；模型当欧亚转',
    'afgh': '同上',
    'tarim': '中生代长期独立，模型当欧亚转',
    'jung': '同上',
    'sibu': '西缅地块二叠纪在南纬 30°；模型当欧亚转，给 −0.5°',
    'amur': '蒙古–阿穆尔块晚侏罗才贴西伯利亚；模型当欧亚转',
    'jp': '日本列岛当时是欧亚东缘增生楔，模型无覆盖（999.99）',
    'indo': '印支块晚三叠才贴华南；模型当欧亚转',
    'vero': '228–152 Ma 无覆盖',
    'waus': '极区：南纬 70 以南无磁条带约束，旋转是外推',
    'eaus': '同上（模型把它放在南纬 50 上下，澳洲实际更靠南）',
    'tas': '同上（模型给 168 Ma −78°，而 Ipswich 煤系在 −62°）',
    'eant': '同上（模型给 228 Ma −52°，南极应在 −70 附近）',
    'trams': '同上（模型给 183 Ma −45°，横贯南极山脉不可能到中纬）',
    'pen': '同上',
    'hida': '日本列岛当时是欧亚东缘的增生楔，模型无块级覆盖',
    'tet': '同上',
    'wbur': '西缅地块二叠纪在南纬 30°，晚三叠才贴印支；模型当欧亚转',
    'khor': '印支块东缘（呵叻），晚三叠才贴华南；模型当欧亚转',
    'anna': '印支块内部（安南山脉），同上',
    'jung': '准噶尔块，中生代独立；模型当欧亚转',
}


def fetch(model=MODEL, use_cache=True):
    """逐片批量重建。返回 {bid: {'lat': [...], 'lon': [...], 'rng': [...], 'n': [...]}}。"""
    CACHE = cache_path(model)
    if use_cache and os.path.exists(CACHE):
        raw = json.load(open(CACHE, encoding='utf-8'))
        if raw.get('_model') == model and set(raw.get('blocks', {})) >= set(PTS):
            return raw['blocks']
    out = {b: {'lon': [], 'lat': [], 'rng': [], 'n': []} for b in PTS}
    for s in G.SLICES:
        vals = {b: {} for b in PTS}
        for k in range(3):
            ids = [b for b in PTS if len(PTS[b]) > k]
            q = ','.join('%.2f,%.2f' % (PTS[b][k][0], PTS[b][k][1]) for b in ids)
            url = ('https://gws.gplates.org/reconstruct/reconstruct_points/'
                   '?points=%s&time=%d&model=%s' % (q, s.ma, model))
            try:
                raw = subprocess.check_output(['curl', '-s', '-m', '40', url],
                                              stderr=subprocess.DEVNULL).decode('utf-8')
                co = json.loads(raw)['coordinates']
            except Exception as e:
                print('  取 %d Ma 第 %d 组失败：%s' % (s.ma, k, e))
                co = [[None, None]] * len(ids)
            for b, c in zip(ids, co):
                ok = bool(c) and c[0] is not None and c[1] is not None \
                    and abs(c[0]) <= 360 and abs(c[1]) <= 90
                vals[b][k] = (c[0], c[1]) if ok else None
        for b in PTS:
            got = [v for v in vals[b].values() if v]
            if not got:
                out[b]['lon'].append(None)
                out[b]['lat'].append(None)
                out[b]['rng'].append(None)
                out[b]['n'].append(0)
                continue
            la = sorted(v[1] for v in got)
            lo = sorted(v[0] for v in got)
            out[b]['lon'].append(round(lo[len(lo) // 2], 2))
            out[b]['lat'].append(round(la[len(la) // 2], 2))
            out[b]['rng'].append(round(la[-1] - la[0], 1))
            out[b]['n'].append(len(got))
        print('  %5d Ma  %3d 块 × 最多 3 点' % (s.ma, len(PTS)))
    data = {'_model': model,
            '_note': 'GPlates Web Service 逐片重建，每块 2–3 个现代采样点取中位；'
                     '点表见 tools/reanchor.py 的 PTS',
            '_fetched': '2026-10-24',
            'blocks': out}
    json.dump(data, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out


def load(model=None):
    p = cache_path(model)
    if os.path.exists(p):
        return json.load(open(p, encoding='utf-8'))['blocks']
    return fetch(model or MODEL)


def med(seq):
    s = [x for x in seq if x is not None]
    s.sort()
    return s[len(s) // 2] if s else None


def smooth(v, w=(1.0, 2.0, 1.0)):
    """3 点加权滑动平均，端点用 2 点。

    为什么要平滑：旋转模型每 10–20 Myr 换一个 rotation stage，点在
    stage 边界上会跳。amaz 的 228→183 是 −17.5 → −10.4 → −1.5 → +1.1，
    到 168 又弹回 −4.4——这块地不可能在侏罗纪往南瞬移 5°。那是模型的台阶，
    不是地质。平滑只压台阶，不动趋势（全程极差仍是 20–30°）。
    """
    n = len(v)
    out = []
    for i in range(n):
        acc = wt = 0.0
        for k, wk in ((-1, w[0]), (0, w[1]), (1, w[2])):
            j = i + k
            if 0 <= j < n and v[j] is not None:
                acc += wk * v[j]
                wt += wk
        out.append(round(acc / wt, 1) if wt else None)
    return out


def anchors():
    """从缓存算出「若采信 GPlates，各块的两个锚点该取多少」。"""
    B = load()
    out = {}
    for tid, bs in G.BLOCKS.items():
        for b in bs:
            bid = b[0]
            if bid not in B:
                # 没有采样点的块（块级缺覆盖）：只能手工，但要在表里留痕
                out[bid] = {'l0': None, 'l1': None, 'lat': [None] * len(G.SLICES),
                            'raw': [None] * len(G.SLICES), 'rng': 0.0,
                            'src': 'manual', 'why': WHY.get(bid, '块级无覆盖')}
                continue
            sm = smooth(B[bid]['lat'])
            out[bid] = {'l0': sm[0], 'l1': sm[G.SI168], 'lat': sm,
                        'raw': B[bid]['lat'],
                        'rng': max([x for x in B[bid]['rng'] if x is not None] or [0]),
                        'src': SRC.get(bid, 'gp'), 'why': WHY.get(bid, '')}
    return out


def table():
    """GPlates 逐片 vs 现在的 block_lat。差得大且方向一致的地方，就是锚点写错的。"""
    B = load()
    ages = [s.ma for s in G.SLICES]
    print('%-8s %-8s %-6s %s' % ('地体', '块', '来源', ' '.join('%6d' % a for a in ages)))
    print('-' * 104)
    worst = []
    for tid, bs in G.BLOCKS.items():
        for b in bs:
            bid = b[0]
            if bid not in B or B[bid]['lat'][0] is None:
                continue
            gp = B[bid]['lat']
            md = [G.block_lat(tid, bid, si) for si in range(len(ages))]
            dd = [g - m for g, m in zip(gp, md) if g is not None]
            print('%-8s %-8s %-6s %s' % (tid, bid, SRC.get(bid, 'gp'),
                                         ' '.join('%6.1f' % m for m in md)))
            print('%-8s %-8s %-6s %s' % ('', 'GP', '', ' '.join(
                '%6s' % ('--' if g is None else '%.1f' % g) for g in gp)))
            print('%-8s %-8s %-6s %s' % ('', 'Δ', '', ' '.join(
                '%6s' % ('--' if g is None else '%+.1f' % g)
                for g in (None if gp[i] is None else gp[i] - md[i]
                          for i in range(len(ages))))))
            if SRC.get(bid, 'gp') == 'gp' and dd:
                worst.append((med(dd), bid, max(dd) - min(dd), B[bid]['rng']))
    print('-' * 104)
    print('采信 GPlates 的块，按中位差排序（|中位差| 大 = 锚点错得多）：')
    for m, bid, spread, rng in sorted(worst, key=lambda x: -abs(x[0])):
        print('  %-8s 中位差 %+6.1f°   全程极差 %5.1f°   代表点极差 %s'
              % (bid, m, spread, rng))
    return worst


def emit(model=None):
    """把 ANCHOR / MANUAL 打成可以直接粘进 world_model 的代码。"""
    A = anchors()
    print('# ── 由 tools/reanchor.py --emit 生成，模型 %s，勿手改 ────────'
          % (model or MODEL))
    print('ANCHOR = {')
    for bid, a in A.items():
        if a['src'] != 'gp' or a['lat'][0] is None:
            continue
        print("    '%s': %s," % (bid, a['lat']))
    print('}')
    print()
    print('MANUAL = {')
    for bid, a in A.items():
        if a['src'] == 'gp':
            continue
        print("    '%s': (%r),  # 代表点极差 %.1f°"
              % (bid, a['why'], a['rng']))
    print('}')


def check(verbose=True):
    """校验 world_model 的 ANCHOR / MANUAL 与缓存一致，并且覆盖每一块。"""
    B = load()
    A = anchors()
    err = []
    n_gp = len(G.ANCHOR)
    n_man = len(G.MANUAL)
    allb = set(b[0] for _, b in G.BL)
    if set(G.ANCHOR) & set(G.MANUAL):
        err.append('两个表都有的块：%s' % sorted(set(G.ANCHOR) & set(G.MANUAL)))
    missing = allb - set(G.ANCHOR) - set(G.MANUAL)
    if missing:
        err.append('既不在 ANCHOR 也不在 MANUAL：%s' % sorted(missing))
    for bid, lat in G.ANCHOR.items():
        if bid not in B:
            err.append('%s 在表里但缓存里没有' % bid)
            continue
        ref = A.get(bid, {}).get('lat')
        if ref is None:
            continue
        for si in range(len(G.SLICES)):
            if lat[si] is None or ref[si] is None:
                continue
            if abs(lat[si] - ref[si]) > 0.15:
                err.append('%s 第 %d 片：表里 %.1f，缓存平滑后 %.1f'
                           % (bid, si, lat[si], ref[si]))
                break
        if len(lat) != len(G.SLICES):
            err.append('%s 长度 %d ≠ %d' % (bid, len(lat), len(G.SLICES)))
    for bid in G.MANUAL:
        if not G.MANUAL[bid]:
            err.append('%s 标了 manual 但没写理由' % bid)
    if verbose:
        print('锚点自检：采信 GPlates %d 块、手工 %d 块（共 %d 块），%s'
              % (n_gp, n_man, len(allb), '全过' if not err else '%d 处不符' % len(err)))
        for e in err[:12]:
            print('  ✗ ' + e)
    return err


if __name__ == '__main__':
    if '--model' in sys.argv:
        MODEL = sys.argv[sys.argv.index('--model') + 1]
    if '--emit' in sys.argv:
        emit()
    elif '--fetch' in sys.argv:
        fetch()
    elif '--check' in sys.argv:
        sys.exit(1 if check() else 0)
    else:
        table()
