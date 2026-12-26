# -*- coding: utf-8 -*-
"""把游戏需要的四份数据打包成前端的三个 js 文件。

    docs/play/data/world.js   34 帧 × 区（属性 + 季节 + 邻接 + 继任）
    docs/play/data/tree.js    105 节点 + 体型阶梯 + 支系树
    docs/play/data/events.js  段表 + 事件（含两次实筛）

不内联进 index.html 的唯一原因是改数值时不想重下 2 MB。

用法：
    python tools/build_play.py
"""
import json
import gzip
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'game')
DATA = os.path.join(OUT, 'data')


BINS = [0.0, 0.1, 1.0, 10.0, 100.0, 1000.0, 10000.0, 1e12]


# 排版规范（2026-11-18 定）：中文界面不再用中点「·」做分隔符，统一换成 en space U+2002。
# 前端 CSS/JS 已按这条改过；数据文件（world/tree）在写出时统一替换，避免每次重建又冒出来。
SEP_FIX = {ord('\u00b7'): '\u2002'}


def BIN(i):
    return BINS[i]


def jload(p, js_prefix=None):
    s = open(p, encoding='utf-8').read()
    if js_prefix:
        s = s[s.index(js_prefix) + len(js_prefix):]
    obj, _ = json.JSONDecoder().raw_decode(s.lstrip().lstrip('='))
    return obj


SL_TUNE = {'荒漠': 0.35}   # 覆盖 habitat 公式的 loco 斜率


def _hab_export():
    """把 habitat 的曲线压成前端能直接查的表。

    pg  每种生境 × 觅食层 0–3 的植食兑现率（含归一化与压缩，不含齿列——
        齿列是物种属性，玩家没有类群，按 1.0 算）
    sl  奔跑兑现率对奔跑度的线性斜率：open_gain = 1 + sl × 奔跑度
    can 冠层份额，界面上用来说「这片林子有多高」
    """
    import habitat as HB
    out = {}
    for b in ('热带雨林', '温带森林', '稀树草原', '温带草原', '荒漠'):
        out[b] = {
            'pg': [round(HB.plant_gain(b, k), 3) for k in (0, 1, 2, 3)],
            # v2026.187：荒漠的 loco 斜率单独上调，让满奔跑顶到 1.35 的闸（公式值 0.1925 只能到 1.19）。
            # 必须写在这里——直接改 world.js 会在下次重跑时被冲掉。
            'sl': SL_TUNE[b] if b in SL_TUNE else round(HB.OPEN_SPAN * (HB.OPENNESS.get(b, 0.55) - HB.OPEN_REF), 4),
            'can': round(HB.canopy(b), 3),
        }
    return out


HAB_EXPORT = _hab_export()


def _rng_export():
    """属 → (老, 新) 的 Ma 区间。只导出出现在过群落里的属，省体积。"""
    try:
        import cn_species as CN
    except ImportError:
        return {}
    return {k: [v[0], v[1]] for k, v in getattr(CN, 'RANGE', {}).items()}


RNG_EXPORT = _rng_export()


# ── 灾害类型模板（v2026.110）─────────────────────────────────────
# 每个有效果的 k 有一套**固定**的通道集合。条目只写 v（非零键），fx 由 expand()
# 按模板补 0 展开，所以同一 k 的每条灾害，fx 的键与顺序完全一致。
# 顺序 = 全局通道顺序（veg temp sea dis pop tox ash uv fire wipe）的子序列。
# misc 是唯一不参与模板的类型：它没有效果，按定义不受「有效果的类型」约束。
K_SCHEMA = {
    'impact':   ['veg', 'pop', 'ash', 'uv', 'fire', 'wipe'],
    'volcanic': ['veg', 'temp', 'tox', 'ash'],
    'toxic':    ['veg', 'temp', 'tox', 'uv'],
    'fire':     ['veg', 'ash', 'fire'],
    'anox':     ['veg', 'tox'],
    'cool':     ['veg', 'temp', 'sea', 'ash', 'uv'],
    'warm':     ['veg', 'temp'],
    'sea':      ['sea'],
    'arid':     ['veg', 'ash'],
    'disease':  ['dis'],
    'bio':      ['veg'],
    'misc':     [],
}


def expand(k, v):
    """把 v 按模板展开成 fx。缺的通道补 0；值可以是数字或 (数字, 半衰期秒)。"""
    if k not in K_SCHEMA:
        raise SystemExit('未知灾害类型 k=%r' % k)
    extra = set(v) - set(K_SCHEMA[k])
    if extra:
        raise SystemExit('%s：%s 不在模板 %s 里' % (k, sorted(extra), K_SCHEMA[k]))
    out = []
    for ch in K_SCHEMA[k]:
        if ch not in v:
            out.append([ch, 0])
        elif isinstance(v[ch], tuple):
            out.append([ch, v[ch][0], v[ch][1]])
        else:
            out.append([ch, v[ch]])
    return out


def ev(eid, name, k, sc=None, sev=1, tx='', a=None, b=None,
       phase=None, hardKill=None, host=None, notice=False, **v):
    """一次灾害调用（v2026.110）。

    随机事件传 a/b；剧本事件写进 plan 的 [u, 调用] 里。
    v 的键必须 ⊂ K_SCHEMA[k]，未写的通道由 expand() 补 0。
    impact 的 hardKill 与 disease 的 host 是**类型固有字段**：同一类的每条都带这个键，
    null / {} 表示「不设阈值」「不挑宿主」。
    """
    o = {'id': eid, 'n': name, 'k': k, 'sc': sc or {'all': 1},
         'v': dict(v), 'sev': sev, 'tx': tx, 'fx': expand(k, v)}
    if a is not None:
        o['a'] = a
    if b is not None:
        o['b'] = b
    if phase:
        o['phase'] = phase
    if k == 'impact':
        o['hardKill'] = hardKill
    elif hardKill is not None:
        raise SystemExit('%s：hardKill 只属于 impact 类型' % eid)
    if k == 'disease':
        o['host'] = host if host is not None else {}
    elif host is not None:
        raise SystemExit('%s：host 只属于 disease 类型' % eid)
    if notice:
        o['notice'] = 1
    return o


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(os.path.join(OUT, 'map'), exist_ok=True)

    attrs = json.load(gzip.open(os.path.join(ROOT, 'game', 'map', 'attrs.json.gz'),
                                'rt', encoding='utf-8'))
    guild = jload(os.path.join(ROOT, 'docs', 'guild', 'data.js'), 'window.GUILD=')
    # 走廊用**几何**那份（corridor_geo.json），不用旧的 corridor_v1.json。
    # 旧表在配对前加了一道"同陆块"过滤，而陆块读数来自地体归属——那是板块块体，
    # 不是这一刻连不连：228 Ma 的盘古大陆是一整块，北美与非洲的区在多边形上
    # 距离 0 km（共享顶点），却因为分属两组被判成"要过海"。反过来，
    # 已经裂开、隔着陆表海的两块地只要仍归同一组，旧表照样连通。两头都错。
    geo_path = os.path.join(ROOT, 'data', 'corridor_geo.json')
    old_path = os.path.join(ROOT, 'data', 'corridor_v1.json')
    corridor_raw = json.load(open(geo_path if os.path.exists(geo_path)
                                 else old_path, encoding='utf-8'))
    # 新旧两种格式：{'fp','frames'} 或裸列表
    corridor = (corridor_raw['frames'] if isinstance(corridor_raw, dict)
                else corridor_raw)
    if not os.path.exists(geo_path):
        print('!! 没有 corridor_geo.json，退回旧走廊表（跨陆块会误判）')
    else:
        import sys as _s
        _s.path.insert(0, os.path.join(ROOT, 'tools'))
        import season as _SE
        _rm = json.load(open(os.path.join(ROOT, 'data', 'region_map_v1.json'),
                             encoding='utf-8'))
        _fp = _SE.corr_fp(_rm)
        if isinstance(corridor_raw, dict) and corridor_raw.get('fp') != _fp:
            print('!! corridor_geo.json 与 region_map 不同源（指纹 %s ≠ %s）：'
                  '先跑 tools/build_corridor_geo.py'
                  % (corridor_raw.get('fp'), _fp))
        _miss = []
        for _i, _f in enumerate(_rm['frames']):
            if _i >= len(corridor):
                break
            for _r in _f['regions']:
                if _r['id'] not in corridor[_i]:
                    _miss.append('%dMa/%s' % (_f['ma'], _r['id']))
        if _miss:
            print('!! 走廊表缺区 %d 个：%s' % (len(_miss), _miss[:8]))

    gfr = {int(f['ma']): f for f in guild['frames']}
    slices = attrs['slices']
    assert len(slices) == len(attrs['frames']) == 34

    # 物种的体重与食性：变异压力要按体重比与食性判，不能只看名字
    import sys
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import niche_test as NT
    import guild_traits as GT
    import type_species as TS
    spmeta = {}

    def meta(name):
        if name in spmeta:
            return spmeta[name]
        s = NT.species_from_name(name)
        spmeta[name] = [round(s['m'], 2), s['g']] if s else [0, '?']
        return spmeta[name]

    # 物种中文名全表（拉丁名 → 中文名），来自 guild_traits.py 的权威性状表。
    # 前端 zhOf() 用它把群落里的拉丁学名翻成中文（§3.42 需求4：生物群落全中文）。
    zhmap = {}
    scimap = {}   # 拉丁名 → 显示用学名（模式种双名），见 tools/type_species.py
    eqmap = {}    # 拉丁名 → 五轴数值 [aqua,arbor,burrow,volant,noct]，见 tools/econiche_num.py
    for _f in guild['frames']:
        for _r in _f['regions']:
            for _e in _r.get('sp', []):
                _n = _e[0]
                if _n not in zhmap:
                    _t = GT.lookup(_n)
                    zhmap[_n] = _t[0] if _t and _t[0] else _n
                # 显示用学名：有模式种就写「属名 种加词」，没有就退回属名。
                # 中文名仍是属级译名（中文没有种级通行名），所以只精确学名这一半。
                if _n not in scimap:
                    _la = TS.sci_name(_n)
                    if _la != _n:
                        scimap[_n] = _la
                # 数值版：二元标签已经被数值取代，前端 rivalN / crisisSurvive
                # 要用它做连续插值——「棘龙 0.48 vs 沧龙 0.95」不能再一刀切。
                if _n not in eqmap:
                    _eq = GT.econiche_num(_n) or (GT.econiche_num(_n.split(' ')[0])
                                                  if ' ' in _n else None)
                    if _eq:
                        eqmap[_n] = [round(_eq[k], 3) for k in
                                     ('aqua', 'arbor', 'burrow', 'volant', 'noct')]

    frames = []
    miss = 0
    for fi, (ma, F) in enumerate(zip(slices, attrs['frames'])):
        G = gfr[ma]
        grow = {r['id']: r for r in G['regions']}
        rows = []
        for r in F['regions']:
            rid = r['id']
            g = grow.get(rid)
            if g is None:
                miss += 1
                continue
            bi = sorted(r['biomes'].items(), key=lambda kv: -kv[1])[:3]
            # 邻接表优先用**几何走廊**（corridor_geo.json）——它只问「隔多远」，
            # 不问「归哪个地体」。guild 的 nb 是旧 corridor_v1.json（带 land_of
            # 过滤）的产物：盘古大陆上 R01 与 R12/R08/R04 几何 gap=0，却因分属
            # 不同地体组被切断，玩家看到视觉相接却走不过去（§3.40 问题5）。
            nb = (corridor[fi].get(rid) or g.get('nb') or [])
            rows.append({
                'i': rid,
                'a': round(r['area'], 2),
                'b': g.get('b') or '温带森林',
                'dry': r['dry'],
                'P': r['P'], 'T': round(r['T'], 1), 'ai': round(r['ai'], 3),
                'bi': [[k, round(v, 3)] for k, v in bi],
                'bl': (r['blocks'] or [''])[0],
                'te': (r['terranes'] or [''])[0],
                'si': r['split_into'] or [],
                'isl': 1 if r.get('islet') else 0,
                'sea': g.get('sea', 1.0),
                'fr': g.get('fr', 0.45),
                'nf': g.get('nf', 0),
                'src': g.get('src', 'analog'),
                'nb': [[k, round(v, 1)] for k, v in nb],
                # 竞争者**生物量**总和（kg）。份额必须按它算，不能按个体数：
                # 20 g 的 Juramaia 在一个区有 160 亿只，按个数算会把 20 kg 的
                # 兽脚类挤到 0.04%——那不是竞争，是量纲错了。
                'bm': int(sum(e[1] * (meta(e[0])[0] or 0) for e in g.get('sp', []))),
                # 按体重分桶的个体数（8 桶：<0.1 / 0.1–1 / 1–10 / 10–100 / 100–1k / 1k–10k / >10k kg）
                # 份额只跟**同体型段**的物种比：一头 1 t 的植食者和一只 20 g 的哺乳类
                # 都不是 20 kg 兽脚类的竞争者，把它们算进去只会把份额压成 0.04%。
                'bb': [int(sum(e[1] for e in g.get('sp', [])
                               if BIN(i) <= (meta(e[0])[0] or 0) < BIN(i + 1))) for i in range(7)],
                # 原先这里还写一份「最占位的 4 个」sp，它恒等于 sa 的前 4 个
                # （同一个 -N 排序），前端改成 sa.slice(0,k) 后就不必存了。
                # 群落全表（同名不同条目也算进去）：区卡只放前 4 个是为了不挤，
                # 但"完整生态"要看整份名单——一个区常常只有 3–5 个物种，
                # 砍到 4 个有时把第 5 个（通常是最小的那个）砍掉，
                # 而它恰恰是占着"小型食肉"那一格的那个。
                'sa': [[e[0], int(e[1])] + meta(e[0]) for e in
                       sorted(g.get('sp', []), key=lambda x: -x[1])],
            })
        # 邻接表里有、但本帧区表里没有的 → 从走廊表补（guild 的 nb 已经是走廊给出的）
        frames.append({'ma': ma, 'fi': fi, 'regions': rows})

    world = {
        'v': 1,
        'zh': zhmap,          # 物种中文名全表（拉丁名 → 中文名）
        'sci': scimap,        # 显示用学名（属 → 模式种双名），没有条目就退回属名
        'eq': eqmap,          # 同一批物种的五轴数值（拉丁名 → [aqua,arbor,burrow,volant,noct]）
        # 立地结构（tools/habitat.py）：前端要用它算「玩家的觅食层与奔跑度
        # 在这片植被上兑现几成」。数值不在前端重写，一律从 Python 导出——
        # 两边各写一份曲线，改一处漏一处就是两条不同的生态。
        'hab': HAB_EXPORT,
        # 属级年代区间 {属: [老, 新]}。给图鉴/竞争者列表显示「入场–出场」用。
        # 来源 cn_species.RANGE（精度递减：Ma 起止 > Ma 单端 > 世 > 纪），
        # 与 guild.clade_ok_in_frame 的硬约束是同一份数据——两边共用一个来源，
        # 否则界面上写着「侏罗纪」而模型在三叠纪就把它放进来了。
        'rng': RNG_EXPORT,
        'frames': frames,
    }
    # 全陆地面积（Mkm²）：区面积之和（海洋区不在区表里）
    for f in world['frames']:
        f['land'] = round(sum(r['a'] for r in f['regions']), 1)

    with open(os.path.join(DATA, 'world.js'), 'w', encoding='utf-8') as fh:
        fh.write('window.WORLD=')
        fh.write(json.dumps(world, ensure_ascii=False,
                            separators=(',', ':')).translate(SEP_FIX))
        fh.write(';\n')

    # ── 树 ────────────────────────────────────────────────────────
    nd = json.load(open(os.path.join(ROOT, 'data', 'nodes_v103.json'), encoding='utf-8'))
    tree = {
        'nodes': nd['nodes'],
        'axes': nd['axes'],
    }
    with open(os.path.join(DATA, 'tree.js'), 'w', encoding='utf-8') as fh:
        fh.write('window.TREE=')
        fh.write(json.dumps(tree, ensure_ascii=False,
                            separators=(',', ':')).translate(SEP_FIX))
        fh.write(';\n')

    # ── 事件 ──────────────────────────────────────────────────────
    fe = json.load(open(os.path.join(ROOT, 'data', 'features_v1.json'), encoding='utf-8'))
    events = {
        # 类型模板：每条灾害的可填字段由它决定（v2026.110）
        'schema': K_SCHEMA,
        # 段表：秒数是 v2.124 时间预算的 16 段（228→66 Ma，合计 4227 秒）
        'segs': [
            {'a': 228.0, 'b': 201.4, 'sec': 266, 'name': '晚三叠世盘古大陆'},
            {'a': 201.4, 'b': 200.0, 'sec': 175, 'name': '三叠纪末大灭绝', 'ev': 'ete'},
            {'a': 200.0, 'b': 183.5, 'sec': 127, 'name': '早侏罗世生物复苏'},
            {'a': 183.5, 'b': 182.5, 'sec': 167, 'name': '托阿尔期缺氧', 'ev': 'toae'},
            {'a': 182.5, 'b': 168.0, 'sec': 322, 'name': '早—中侏罗世'},
            {'a': 168.0, 'b': 152.0, 'sec': 571, 'name': '燕辽生物群—莫里森组'},
            {'a': 152.0, 'b': 145.0, 'sec': 389, 'name': '晚侏罗世'},
            {'a': 145.0, 'b': 144.0, 'sec': 125, 'name': '侏罗纪末转变', 'ev': 'jkle'},
            {'a': 144.0, 'b': 132.0, 'sec': 267, 'name': '早白垩世早期'},
            {'a': 132.0, 'b': 125.0, 'sec': 280, 'name': '威尔登群沉积期'},
            {'a': 125.0, 'b': 112.0, 'sec': 217, 'name': '阿普特期盐盆'},
            {'a': 112.0, 'b': 100.0, 'sec': 171, 'name': '阿尔布期被子植物辐射'},
            {'a': 100.0, 'b': 94.5, 'sec': 250, 'name': '森诺曼期温室极盛'},
            {'a': 94.5, 'b': 93.5, 'sec': 167, 'name': '森诺曼—土伦缺氧', 'ev': 'oae2'},
            {'a': 93.5, 'b': 72.0, 'sec': 358, 'name': '晚白垩世'},
            {'a': 72.0, 'b': 66.3, 'sec': 228, 'name': '马斯特里赫特期'},
            {'a': 66.3, 'b': 66.0, 'sec': 250, 'name': 'K–Pg 撞击', 'ev': 'kpg'},
        ],
        # 实筛：m0 是「最脆弱体重档」的死亡率；玩家按体重档打折（见 §8.3）
        # bands 是体型分段 [下界 kg, 死亡倍数]，killOf 按体重从大到小落档（§3.35）
        #
        # ── 危机分层（v2026.106）──────────────────────────────────
        # 危机时段只是**容器**：时间窗 + 基础死亡量 m0 + 体型分档 + 相位。
        # 它自己**不许写 fx**——环境与直接杀伤一律由 plan 里的灾害带来。
        # `hardKill` 从 v2026.108 起也下放到灾害（K–Pg 的 kpg_impact），
        # 危机对象不许再写：绝对阈值是「哪条灾害造成的」，不是「哪个时段的属性」。
        #   plan  [[u, 灾害 id], …]  0–5 条，u 严格递增；`plan: []` 是合法值，
        #         意思是「这场危机没有伴随灾变，死因只有第 0 层的基础死亡率」。
        #   grade 这场危机的分量 = plan 里最高的 sev；plan 为空时 = 1。
        #         由 tools/check_events.py 反算校验，不要手写漂移。
        'kill': [
            {'id': 'ete', 'name': '三叠纪末大灭绝', 't0': 201.4, 't1': 200.0,
             'm0': 0.05, 'region': {'global': True},
             'note': '盘古大陆裂解，导致了中大西洋岩浆省多脉冲式火山活动。火山向大气中排放了巨量二氧化碳和甲烷气体，造成气候变暖、海洋缺氧、海水酸化，并导致大陆风化作用不断增强。',
             'maxM': 1.9,
             'grade': 3,
             # v2026.112 重标定：判死线从「K 的 20%」换成「平衡量的 24%」之后，
             # 原来那套「veg/temp 为主 + m0 0.28」把所有构筑都压到 7~11%（线在 24%），
             # 于是这场必死、游戏不可通。改法不是整体调小，而是**把重量从不可减免的
             # 通道挪到可减免的通道**：veg/temp 是全体一起挨的（身体救不了），
             # ash/uv/tox/fire 才是 resist/fossor/aqua/noct 能折的。现在裸配 ≈0.25、
             # 满防御 ≈0.38，梯度是真的（`_probe_crisis_harm` NOHARM=1 实测）。
             'plan': [
                [0.04, ev('ete_so2', '火山冬天', 'cool',
                          sc={'all': 1}, sev=3,
                          phase='cold',
                          veg=(-0.13, 30), temp=(-3.0, 18), ash=(1.00, 25), uv=(0.62, 45),
                          tx=('火山喷发出的硫化物遮蔽了阳光，让全球降温。'))],
                [0.22, ev('ete_co2', '碳酸盐烘烤', 'warm',
                          sc={'all': 1}, sev=2,
                          phase='warm',
                          veg=(-0.09, 40), temp=(3.5, 75),
                          tx=('温度更高的岩浆加热碳酸盐，释放出CO2，让全球升温。'))],
                [0.46, ev('ete_hg', '汞与酸雨', 'toxic',
                          sc={'all': 1}, sev=3,
                          phase='warm',
                          veg=(-0.10, 45), tox=(0.80, 60), uv=(0.50, 45),
                          tx=('火山汞顺着食物链富集。'))],
                [0.66, ev('ete_fire', '野火季', 'fire',
                          sc={'all': 1}, sev=3,
                          phase='warm',
                          veg=(-0.07, 25), ash=(0.50, 25), fire=(0.60, 20),
                          tx='野火横行，形成了地层中的炭屑与热解多环芳烃。')],
                [0.86, ev('ete_cool', '风化抽碳', 'cool',
                          sc={'all': 1}, sev=2,
                          phase='cold',
                          temp=(-3.0, 40),
                          tx=('硅酸盐风化增强导致全球CO2浓度下降，让气温在几万年内回落。'))],
             ],
             'bands': [[100, 3.25], [25, 2.38], [1, 1.0], [0, 0.5]],
             'mods': {'insul': 0.55, 'coldHi': 1.35, 'coldLo': 0.85, 'warmHi': 1.3, 'warmLo': 0.9}},

            {'id': 'toae', 'name': '托阿尔期缺氧', 't0': 183.5, 't1': 182.5,
             'm0': 0.15, 'region': {'global': True},
             'note': '全球快速增温，导致大气-海洋碳循环剧变。在不到百万年间，全球温度升高4-7℃，海平面上升数十米。',
             'phase0': 'warm',
             'grade': 3,
             'plan': [
                [0.08, ev('vol_karoo', '卡鲁—费拉尔火山', 'volcanic',
                          sc={'bl': ['karoo', 'eant', 'pen', 'trams']}, sev=3,
                          veg=-0.18, temp=6.0, tox=0.45, ash=0.30,
                          tx='火山活动横跨尚未分离的冈瓦纳。')],
                [0.35, ev('anox_toar', '托阿尔期缺氧', 'anox',
                          sc={'all': 1}, sev=2,
                          veg=-0.18, tox=(0.50, 55),
                          tx='一次剧烈的环境扰动事件,伴随着全球碳同位素负偏、快速升温和金属中毒。')],
             ],
             'bands': [[0, 1.0]],
             'mods': {'warmHi': 1.2, 'warmLo': 0.85}},

            {'id': 'jkle', 'name': '侏罗纪末气候转变', 't0': 145.0, 't1': 144.0,
             'm0': 0.25, 'region': {'global': True},
             'note': '全球海平面显著下降，改变了大陆的轮廓和气候模式，进而改变了植被格局。',
             'phase0': 'cold',
             'grade': 2,
             'plan': [
                [0.15, ev('cool_jk', '侏罗纪末变冷', 'cool',
                          sc={'all': 1}, sev=2,
                          temp=-3.0,
                          tx='全球气候慢慢变冷。')],
                [0.55, ev('sea_low', '海退露出陆架', 'sea',
                          sc={'all': 1}, sev=1,
                          sea=-0.1,
                          tx='海水退去，露出了陆架。')],
             ],
             'bands': [[100, 2.0], [25, 1.6], [1, 1.1], [0, 0.7]],
             'mods': {'insul': 0.8, 'coldHi': 1.25, 'coldLo': 0.9}},

            {'id': 'oae2', 'name': '森诺曼—土伦灭绝', 't0': 94.5, 't1': 93.5,
             'm0': 0.3, 'region': {'global': True},
             'note': '全球CO2浓度飙升至白垩纪峰值。极端高温、大面积海洋缺氧、高浓度CO2与营养失衡，导致海洋生物大规模灭绝并引发生态系统重构。',
             'phase0': 'warm',
             'grade': 2,
             'plan': [
                [0.05, ev('vol_carib', '加勒比大火成岩省', 'volcanic',
                          sc={'bl': ['wint_s', 'amaz']}, sev=2,
                          veg=-0.14, temp=5.0,
                          tx='大体积短寿命岩浆流导致海洋缺氧，中美洲升温。')],
                [0.45, ev('anox_oae2', 'OAE2 缺氧事件', 'anox',
                          sc={'all': 1}, sev=2,
                          veg=-0.18, tox=(0.50, 55),
                          tx='全球碳循环被大规模扰动。')],
                [0.80, ev('sea_ceno', '森诺曼最大海侵', 'sea',
                          sc={'all': 1}, sev=2,
                          sea=0.2,
                          tx='白垩纪的海平面达到了最高点，北美内陆海道达到最大宽度。')],
             ],
             'bands': [[100, 2.2], [25, 1.8], [1, 1.2], [0, 0.8]],
             'mods': {'warmHi': 1.25, 'warmLo': 0.85}},

            {'id': 'kpg', 'name': 'K–Pg 撞击', 't0': 66.3, 't1': 66.0,
             'm0': 0.85, 'region': {'global': True},
             'note': '一颗直径约十公里的小行星高速撞击墨西哥湾南岸，瞬间释放出相当于数百亿枚核弹的恐怖能量，彻底改写了生命的演化轨迹。',
             'maxM': 6.0,
             'phase0': 'cold',
             'grade': 3,
             'plan': [
                [0.01, ev('kpg_impact', '撞击点', 'impact',
                          sc={'site': 'R09-d'}, sev=3,
                          phase='cold', hardKill=25,
                          wipe=(1.0, 180),
                          tx=('直径约十公里的陨石撞击浅海，产生的地震、海啸和洪水将周围的动植物撕碎。'))],
                [0.03, ev('kpg_dark', '撞击冬天', 'cool',
                          sc={'all': 1}, sev=3,
                          phase='cold',
                          veg=(-0.38, 45), temp=(-6.0, 45), ash=(1.0, 60), uv=(0.55, 45),
                          tx='撞击与大火产生的灰烬严重遮蔽了阳光，植物因无法进行光合作用而枯萎。')],
                [0.25, ev('kpg_fire', '全球野火', 'fire',
                          sc={'all': 1}, sev=3,
                          phase='warm',
                          veg=(-0.25, 30), ash=(0.60, 35), fire=(0.90, 25),
                          tx='炽热碎屑的降落引发了全球野火。')],
                [0.50, ev('kpg_acid', '酸雨与回温', 'toxic',
                          sc={'all': 1}, sev=3,
                          phase='warm',
                          veg=(-0.16, 40), temp=(3.0, 50), tox=(0.60, 60), uv=(0.35, 45),
                          tx=('硫酸雨和硝酸雨腐蚀了植被。几年之后，CO₂ 又让全球升温。'))],
             ],
             'bands': [[25, 6.5], [1, 1.0], [0, 0.4]],
             'mods': {'coldHi': 1.15, 'coldLo': 0.95, 'diet': {'insect': 0.75, 'omni': 0.9, 'pisc': 0.8}}},
        ],
        'rand': [
            ev('imp_manic', '曼尼古阿甘撞击', 'impact',
               sc={'pick': 1}, sev=3,
               a=216.0, b=214.0,
               veg=-0.18, pop=-0.25, ash=(0.7, 40), uv=0.2, fire=(0.45, 20),
               tx='陨石坑径约 85 km。这次撞击没有伴随大灭绝。'),
            ev('imp_morok', '莫罗克文撞击', 'impact',
               sc={'pick': 1}, sev=3,
               a=147.0, b=145.0,
               veg=-0.15, pop=-0.2, ash=(0.55, 40), uv=0.15, fire=(0.35, 20),
               tx='陨石坑径约 70 km。这次撞击没有伴随大灭绝。'),
            ev('vol_camp', '中大西洋岩浆省', 'volcanic',
               sc={'bl': ['appl', 'guin', 'magh', 'ebur']}, sev=3,
               a=202.0, b=201.2,
               veg=-0.2, temp=(2.0, 30), tox=(0.5, 60), ash=(0.3, 30),
               tx=('泛大陆开始裂开，裂谷附近的玄武岩台地被熔岩与火山灰覆盖。')),
            ev('vol_parana', 'Parana-Etendeka 火山', 'volcanic',
               sc={'bl': ['para', 'amaz', 'congo']}, sev=3,
               a=135.2, b=133.4,
               veg=-0.15, temp=3.2, tox=0.35,
               tx='南大西洋中脊扩张导致了火山喷发。'),
            ev('vol_halip', '高北极大火成岩省', 'volcanic',
               sc={'bl': ['wint_n', 'csib', 'wsib']}, sev=2,
               a=125.0, b=120.0,
               veg=-0.1, temp=2.5, tox=0.3,
               tx='火山活动使高纬局部地区升温。'),
            ev('vol_deccan', '德干暗色岩', 'volcanic',
               sc={'bl': ['dec', 'mada']}, sev=2,
               a=66.6, b=66.3,
               veg=-0.12, temp=3.0, tox=0.3, ash=0.12,
               tx='西高止山脉发生大量的火山爆发。喷发区周边升温，海水酸化。'),
            ev('cool_weiss', 'Weissert 事件', 'cool',
               sc={'all': 1}, sev=2,
               a=134.4, b=132.6,
               temp=-2.6,
               tx='全球变冷，极区出现短期冰盖。'),
            ev('cool_apt', '阿普特冷期', 'cool',
               sc={'all': 1}, sev=1,
               a=118.0, b=114.0,
               temp=-1.4,
               tx='全球变冷。'),
            ev('cool_tur', '土伦中期降温', 'cool',
               sc={'all': 1}, sev=1,
               a=93.2, b=91.4,
               temp=-1.1, sea=-0.04,
               tx='全球变冷，海平面下降 25 m。'),
            ev('cool_maas', '坎潘—马斯特里赫特变冷', 'cool',
               sc={'all': 1}, sev=1,
               a=73.0, b=70.0,
               temp=-2.2, sea=-0.05,
               tx='南极出现短暂冰盖，海平面下降。'),
            ev('sea_early', '早侏罗海侵', 'sea',
               sc={'all': 1}, sev=1,
               a=200.0, b=192.0,
               sea=0.1,
               tx='欧洲的陆地变成了群岛。'),
            ev('sea_kimm', '晚侏罗海侵峰', 'sea',
               sc={'all': 1}, sev=1,
               a=155.0, b=149.0,
               sea=0.08,
               tx='特提斯北边的陆地沉入浅海。'),
            ev('sea_maas', '晚白垩海退', 'sea',
               sc={'all': 1}, sev=1,
               a=71.0, b=68.0,
               sea=-0.06,
               tx='内陆海道向北退去。'),
            ev('anox_oae1a', 'OAE1a 缺氧事件', 'anox',
               sc={'all': 1}, sev=1,
               a=121.0, b=119.4,
               veg=-0.1, tox=(0.25, 55),
               tx='在Selli 层位的大洋缺氧事件。'),
            ev('anox_oae1b', 'Paquier 缺氧事件', 'anox',
               sc={'all': 1}, sev=1,
               a=111.3, b=110.4,
               veg=-0.09, tox=(0.25, 55),
               tx='阿尔布早期的短促缺氧。'),
            ev('arid_kimm', '启莫里干旱带', 'arid',
               sc={'T': [18, 30]}, sev=2,
               a=155.0, b=149.0,
               veg=-0.22, ash=(0.25, 25),
               tx='低纬的干旱让植被退化。'),
            ev('fire_o2', '高氧野火', 'fire',
               sc={'all': 1}, sev=3,
               a=100.0, b=80.0,
               veg=-0.16, ash=(0.25, 25), fire=(0.6, 20),
               tx='大气的高氧浓度让雷击造成的野火频发。'),
            ev('salt_apt', '阿普特盐盆', 'arid',
               sc={'bl': ['congo', 'guin', 'serg', 'amaz']}, sev=3,
               a=122.0, b=113.0,
               veg=-0.3, ash=(0.3, 25),
               tx='干旱使植被量下降。'),
            ev('bio_recover', '早侏罗恢复', 'bio',
               sc={'all': 1}, sev=1,
               a=198.0, b=190.0,
               veg=0.18,
               tx='大灭绝之后，蕨类与苏铁在全球各地复苏。'),
            ev('land_turgai', '图尔盖海峡张开', 'misc',
               sc={'all': 1}, sev=1,
               a=170.0, b=165.0,
               notice=True,
               tx='欧洲与亚洲之间出现浅海通道，隔开了两地的生物。'),
            ev('dis_tick', '蜱与血虫', 'disease',
               sc={'all': 1}, sev=1,
               a=105.0, b=95.0,
               host={},
               dis=0.55,
               tx=('体外寄生虫在带羽的动物间传播。')),
            ev('dis_trich', '口腔滴虫流行', 'disease',
               sc={'all': 1}, sev=1,
               a=68.5, b=67.0,
               host={'diet': ['carn', 'omni', 'insect'], 'mmin': 5},
               dis=0.75,
               tx=('口腔滴虫传播，同类相食者首当其冲，其次是群居动物。')),
            ev('dis_resp', '气囊感染扩散', 'disease',
               sc={'T': [10, 35]}, sev=1,
               a=152.0, b=147.0,
               host={'diet': ['herb'], 'mmin': 500},
               dis=0.45,
               tx=('病原体随空气传播，引发呼吸道感染。')),
            ev('bio_angio', '被子植物扩张', 'misc',
               sc={'all': 1}, sev=1,
               a=130.0, b=110.0,
               notice=True,
               tx='开花植物开始改写植被结构。'),
        ],
    }
    with open(os.path.join(DATA, 'events.js'), 'w', encoding='utf-8') as fh:
        fh.write('window.EVENTS=')
        json.dump(events, fh, ensure_ascii=False, separators=(',', ':'))
        fh.write(';\n')

    # ── 地图分片：game/map/ 已就绪，仅当 docs/map/ 存在时同步 ──────────
    map_src = os.path.join(ROOT, 'docs', 'map')
    if os.path.isdir(map_src) and os.path.abspath(map_src) != os.path.abspath(os.path.join(OUT, 'map')):
        for i in range(34):
            for suf in ('.bin', '.bin.gz'):
                src = os.path.join(map_src, 'f%02d%s' % (i, suf))
                if os.path.exists(src):
                    shutil.copyfile(src, os.path.join(OUT, 'map', 'f%02d%s' % (i, suf)))
        shutil.copyfile(os.path.join(map_src, 'attrs.json.gz'),
                        os.path.join(OUT, 'map', 'attrs.json.gz'))

    for n in ('world', 'tree', 'events'):
        p = os.path.join(DATA, n + '.js')
        print('%-8s %7.1f KB' % (n, os.path.getsize(p) / 1024))
    print('地图分片 34 帧 %.1f MB' % (sum(os.path.getsize(os.path.join(OUT, 'map', f))
                                       for f in os.listdir(os.path.join(OUT, 'map'))) / 1e6))
    print('区记录缺失（guild 没有的区）', miss)
    print('帧区数', [len(f['regions']) for f in frames])


if __name__ == '__main__':
    main()
