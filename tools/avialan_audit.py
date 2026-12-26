# -*- coding: utf-8 -*-
"""
鸟翼类（Avialae）这条线的现实逻辑审查

把"羽毛 → 翼面 → 动力飞行"这段现实演化序列写成可执行的断言，
逐条对着树检查。跑法：

    python tools/avialan_audit.py            # 审当前版本
    python tools/avialan_audit.py v40        # 审某个历史版本

检查分五类：
  [序] 顺序 —— 甲必须先于乙出现
  [必] 必备 —— 没有甲就不可能买乙
  [禁] 不该有 —— 甲不该是乙的前置 / 不该与乙互斥
  [解] 解耦 —— 坚尾龙类：体型链与取食链各走各的（v2.58 起）；
              巨齿龙超科 / 暴龙超科的支系边界（v2.60 起）
  [缺] 缺失 —— 现实里有的结构，树上没有对应节点
"""
import json
import os
import re
import sys

D = lambda p: os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', p)

VER = sys.argv[1] if len(sys.argv) > 1 else 'v59'
data = json.load(open(D(f'nodes_{VER}.json'), encoding='utf-8'))
nodes = data['nodes']
BY = {n['id']: n for n in nodes}
RANK = {'glide': 0, 'flap': 1, 'fly': 2}

# —— v2.89 起，体重否决不再写在 excl 里，而是 minMass / maxMass ——
# 于是「甲和乙能不能同时成立」分两种问法：
#   · 两方都是形态/生态节点 → 仍查 excl（excl_pair）
#   · 其中一方是体重档 → 查另一方的体重门在这一档的标称上成立不成立
_AXD = data.get('axes') or {}
_AXES = _AXD.get('axes') or {}
TIER_KG = {n['id']: float(re.search(r'mass=([\d.]+)', n['eff']).group(1))
           for n in nodes if 'mass=' in (n.get('eff') or '')}


def mass_ok(nid, kg):
    """这一格在 kg 上成立吗——与引擎、与 build_v90 的守卫同一条判据。"""
    n = BY.get(nid) or {}
    return ((not n.get('minMass') or kg >= n['minMass'])
            and (not n.get('maxMass') or kg <= n['maxMass']))


def tier_blocked(nid, tier):
    """`tier` 这一档的标称体重下，`nid` 还成立吗。"""
    kg = TIER_KG.get(tier)
    return kg is not None and not mass_ok(nid, kg)


def ladder_pos(x, lad='coel'):
    for i, e in enumerate(_AXES.get(lad) or []):
        if e['id'] == x:
            return i
    return None


def on_ladders(x):
    return [k for k in ('coel', 'root') if ladder_pos(x, k) is not None]


def closure(goals):
    s, ch = set(goals), True
    while ch:
        ch = False
        for i in list(s):
            if i not in BY:
                continue
            for p in BY[i]['prev']:
                if p not in s:
                    s.add(p)
                    ch = True
            alts = BY[i].get('prevOne') or []
            if alts:
                pick = [a for a in alts if a in s] or alts[:1]
                for a in pick:
                    if a not in s:
                        s.add(a)
                        ch = True
    return s


def conflicts(ids):
    return sorted({tuple(sorted((x, y))) for x in ids
                   for y in (BY.get(x, {}).get('excl') or []) if y in ids})


def node_eff(n, ids):
    if n.get('effByNode'):
        for r in n['effByNode']:
            if all(x in ids for x in (r.get('need') or [])):
                return r['eff']
        return n['eff']
    return n['eff']


def wing_state(ids):
    best, out = -1, 'none'
    for i in ids:
        for m in re.findall(r'wing=(\w+)', node_eff(BY[i], ids)):
            if RANK[m] > best:
                best, out = RANK[m], m
    return out


def can_buy_fly(ids):
    n = BY['动力飞行']
    if any(p not in ids for p in n['prev']):
        return False
    if any(e in ids for e in (n.get('excl') or [])):
        return False
    alts = n.get('prevOne') or []
    return any(a in ids for a in alts) if alts else True


def loco_of(nid, ctx):
    e = node_eff(BY[nid], ctx)
    m = re.search(r'loco([+-][\d.]+)', e)
    return float(m.group(1)) if m else 0.0


err, warn, ok = [], [], []


def chk(tag, cond, msg):
    (ok if cond else err).append(f'[{tag}] {msg}')


# ============================================================
# 一、把鸟线按层序打印出来
# ============================================================
BIRD = ['动力飞行', '飞羽']
ids = closure(BIRD)
print('=' * 74)
print(f'鸟翼类闭包（以 {VER} 为准）：{len(ids)} 节点 / '
      f'{sum(BY[i]["cost"] for i in ids)} EP')
print('=' * 74)
for n in sorted(nodes, key=lambda x: (x['col'], x['tier'])):
    if n['id'] in ids:
        print(f"  {n['col']} T{n['tier']}  {n['id']:<8} {n['cost']:>2}EP  "
              f"prev={n.get('prev')}  eff={n.get('eff')}")
print()

# ============================================================
# 二、顺序 [序]
# ============================================================
print('=' * 74)
print('二、顺序：现实里谁先谁后')
print('=' * 74)
SEQ = [
    ('气囊扩张', '绒羽', '气囊（主龙类祖先特征）先于羽毛'),
    ('绒羽', '半翼', '羽毛先于羽面'),
    ('半翼', '飞羽', '短羽面先于成熟飞羽'),
    ('飞羽', '动力飞行', '飞羽先于动力飞行'),
    ('三指手', '前肢延长', '三指手先于前肢延长'),
    ('前肢延长', '动力飞行', '前肢延长先于动力飞行（翼面要跨度）'),
    ('僵直尾', '短尾', '尾部僵直先于尾部缩短'),
    ('短尾', '动力飞行', '短尾先于动力飞行'),
]
for a, b, why in SEQ:
    ca = a in closure([b])
    chk('序', ca, f'{a} 必须先于 {b} —— {why}')

# v2.89：档之间的先后不再写在 prev 链里（那会让「退中间档」把后一档一起带走），
# 而是写在轴与体重门上。这两条是那两行 SEQ 的新写法。
chk('序', '小型化 II' not in [e['id'] for e in (_AXES.get('root') or [])],
    '小型化分两级 —— 小型化 II 只属于虚骨龙类那条梯子，从根（8 kg）出发必须先进 `小型化 I`')
chk('序', mass_ok('动力飞行', TIER_KG['小型化 II']) and not mass_ok('动力飞行', 300.0),
    '体型降下来才谈得上飞 —— 动力飞行的 maxMass 把 300 kg 及以上挡在外面')

# ============================================================
# 三、必备 [必]
# ============================================================
print()
print('=' * 74)
print('三、必备：没有它就不该能买')
print('=' * 74)
chk('必', '绒羽' in closure(['半翼']), '半翼 的闭包必须含 绒羽（羽片不能先于羽毛）')
chk('必', not can_buy_fly(closure(['半翼', '飞羽', '前肢延长', '小型化 II'])),
    '尾巴没短就不该能买 动力飞行（长尾 + 龙骨突现实中不存在）')
chk('必', can_buy_fly(closure(['半翼', '飞羽', '前肢延长', '小型化 II', '短尾'])),
    '短臂 + 飞羽 + 短尾 + 小型化 II 必须能买 动力飞行（否则鸟线断了）')
_LOCO_OK = _GLIDE_OK = True
for _r in BY['后足翼羽']['effByNode']:
    _lm = re.search(r'loco([+-][\d.]+)', _r['eff'])
    _gm = re.search(r'(?<![A-Za-z])glide([+-][\d.]+)', _r['eff'])
    if not _lm or float(_lm.group(1)) >= 0:
        _LOCO_OK = False
    if not _gm or float(_gm.group(1)) <= 0:
        _GLIDE_OK = False
chk('必', _LOCO_OK,
    '后足翼羽 每一档都必须扣 loco —— 腿上有翼面，地面一定变差'
    '（Xu & Zhou 2003：后肢羽翼会 tripped up a cursorial dinosaur）')
chk('必', _GLIDE_OK,
    '后足翼羽 每一档都必须给 glide —— 点出它就是为了滑翔')
def _tier53(nid, need):
    for _r in (BY[nid].get('effByNode') or []):
        if (tuple(_r.get('need') or [])) == tuple(need):
            return _r['eff']
    return None


def _n53(eff, k):
    _m = re.search(rf'(?<![A-Za-z]){k}([+-][0-9.]+)', eff or '')
    return float(_m.group(1)) if _m else 0.0


chk('必', _tier53('加长尾', ['后足翼羽']) and _tier53('短尾', ['后足翼羽']),
    '尾长必须影响后肢翼滑翔者 —— 后翼在重心之后，低头力矩靠尾巴那根杠杆')
chk('必', _n53(_tier53('加长尾', ['后足翼羽']), 'risk') < _n53(_tier53('短尾', ['后足翼羽']), 'risk'),
    '长尾的配平必须优于短尾 —— 长羽盗龙 30cm 尾羽就是为更重更快的滑翔者准备的')
chk('必', _n53(_tier53('短尾', ['后足翼羽', '尾羽扇']), 'risk')
        < _n53(_tier53('短尾', ['后足翼羽']), 'risk'),
    '短尾 + 尾扇 的配平必须优于光短尾 —— 扇面能补回一部分俯仰')
_cw = _tier53('长尾饰羽', ['后足翼羽'])
chk('必', _cw is not None,
    '长尾饰羽 必须有「后足翼羽」档 —— 尾端的质量可以当配重')
chk('必', _cw and _n53(_cw, 'risk') < 0 and _n53(_cw, 'glide') <= 0 and _n53(_cw, 'loco') < 0,
    '长尾饰羽 当配重时：risk 要降、glide 不能涨（不产生升力）、loco 仍为负（累赘信号必须昂贵）')
chk('必', _cw and _n53(_cw, 'risk') > _n53(_tier53('加长尾', ['后足翼羽']), 'risk'),
    '静态配重不该强于长尾杠杆 —— 配重只减小要配平的量，不能主动修正')
def _loco_max(nid):
    vals = [_n53(BY[nid].get('eff'), 'loco')]
    vals += [_n53(_r['eff'], 'loco') for _r in (BY[nid].get('effByNode') or [])]
    return max(vals)


chk('必', _loco_max('飞羽') <= 0 and _loco_max('膜翼') <= 0,
    '飞羽/膜翼 不该给正的 loco —— loco 只讲地面，前肢的翼不会让你跑得更快')
chk('必', _loco_max('后足翼羽') <= -0.05,
    '后足翼羽 的地面代价必须明显 —— 后肢的翼才真正欠地面账')
chk('必', _loco_max('动力飞行') <= 0,
    '动力飞行 不该给正的 loco —— 能飞不等于能跑')
chk('必', _loco_max('不对称尾羽') == 0,
    '不对称尾羽 是纯尾帆，地面零贡献')
def _axis_max(nid, k):
    vals = [_n53(BY[nid].get('eff'), k)]
    vals += [_n53(_r['eff'], k) for _r in (BY[nid].get('effByNode') or [])]
    vals += [_n53(_r['eff'], k) for _r in (BY[nid].get('effByMass') or [])]
    return max(vals)


chk('必', _axis_max('树栖', 'arbor') > 0, '树栖 节点必须给 arbor —— 这条轴就是为它开的')
# v2.54：三条轴的能力必须出自身体部位，而不是只由三个生态节点供能
_tiers_hand = BY['三指手'].get('effByMass') or []
chk('必', len(_tiers_hand) >= 2 and all(
        _n53(_a['eff'], 'arbor') > _n53(_b['eff'], 'arbor')
        for _a, _b in zip(_tiers_hand, _tiers_hand[1:])),
    '三指手 的树栖收益必须按体重递减 —— 抓握力会被体重压过去')
chk('必', _axis_max('前肢退化', 'arbor') < 0 and _axis_max('前肢退化', 'fossor') < 0,
    '前肢退化 必须同时扣树栖与穴居 —— 没有手，既爬不了树也挖不了洞')
chk('必', _axis_max('第二趾巨镰爪', 'arbor') <= 0.03,
    '第二趾巨镰爪 的树栖收益不该高 —— 它是按住猎物的，行走时抬起不着地')
chk('必', _axis_max('加长指头', 'fossor') <= 0,
    '加长指头 不该给穴居 —— 细长的指是钩子，真正的掘穴爪是短而宽的（鼹鼠）')
chk('必', _axis_max('长骨气腔化', 'aqua') < 0,
    '长骨气腔化 必须扣水生 —— 潜水要压舱，棘龙是骨硬化，与轻骨方向相反')
chk('必', all(_axis_max(k, 'arbor') > 0 for k in ('半翼', '飞羽', '膜翼', '后足翼羽')),
    '四种翼面（半翼/飞羽/膜翼/后足翼羽）都必须给树栖 —— '
    '所有滑翔脊椎动物都是树栖的，翼能跨枝隙、能控制下落')
chk('必', _axis_max('后足翼羽', 'loco') < 0 < _axis_max('后足翼羽', 'arbor'),
    '后足翼羽 必须「地面扣、树栖加」—— 两笔账分记在两个栏里')
chk('必', any((r.get('need') or []) == ['半水生'] for r in (BY['加长尾'].get('effByNode') or [])),
    '加长尾 的水生收益必须按 半水生 分档 —— 普通长尾只是能划两下，不是桨')
chk('必', _axis_max('半水生', 'aqua') > 0, '半水生 节点必须给 aqua')
chk('必', _axis_max('掘穴', 'fossor') > 0, '掘穴 节点必须给 fossor')
chk('必', _axis_max('长腿', 'loco') > 0 and _axis_max('三趾承重', 'loco') > 0,
    '地面节点必须仍然给正 loco —— 这条轴不能被改空')
chk('必', BY['后足翼羽'].get('maxMass') == 50,
    f'后足翼羽 必须有体重上限（maxMass 50，现 {BY["后足翼羽"].get("maxMass")}）——'
    f'后翼分担的升力按面积长，越大越亏')
chk('必', '大型化' not in closure(['后足翼羽']),
    '大型化 不该出现在 后足翼羽 的闭包里 —— 羽王龙 1.4 吨没有后肢飞羽')
chk('必', '前肢延长' not in (BY['膜翼'].get('prev') or []),
    '膜翼 不该要求 前肢延长 —— 长度是档位不是前置（奇翼龙/浑元龙前肢都是股骨 4.65 倍）')
chk('必', any((r.get('need') or []) == ['前肢延长'] for r in BY['膜翼']['effByNode']),
    '膜翼 必须有「前肢延长」档 —— 长度决定膜的面积')
# v2026.49：四足弹射 已删，「怎么离地」并进 膜翼；短臂膜翼照样不许买 动力飞行
chk('必', not can_buy_fly(closure(['加长指头', '膜翼', '小型化 II', '短尾'])),
    '短臂膜翼不能买 动力飞行 —— 腕前一小片膜拍不动')
chk('必', '前肢延长' not in closure(['半翼']),
    '半翼 不该要求 前肢延长 —— 羽毛先于长手臂（中华龙鸟/帝龙/尾羽龙前肢都短）')
chk('必', '前肢延长' in (BY['动力飞行'].get('prev') or []),
    '动力飞行 必须要求 前肢延长 —— 短臂撑不出展弦比，扑翼功率付不起')
chk('必', not can_buy_fly(closure(['半翼', '飞羽', '小型化 II', '短尾'])),
    '短臂飞羽不能买 动力飞行 —— 翅膀只有一小片就在扑翼')
chk('必', '短尾' in closure(['动力飞行']), '动力飞行 的闭包必须含 短尾')
chk('必', '飞羽' in closure(['动力飞行']), '动力飞行 的闭包必须含 飞羽（鸟翼支）')
chk('必', mass_ok('动力飞行', TIER_KG['小型化 II']) and not mass_ok('动力飞行', TIER_KG['中型化']),
    '动力飞行 必须在 3 kg 上成立、在 300 kg 上不成立 —— 体型降下来才谈得上飞')
chk('必', '轻化颅骨' not in closure(['小型化 I']),
    '小型化 I 不该要求 轻化颅骨 —— 体型缩小与颅骨气腔化是两条独立的线')
chk('必', '锯齿齿' not in closure(['小型化 II']),
    '小型化 II 不该顺带背上锯齿齿 —— 缩小的动物不一定有牙')

# 不该是前置的
for x, why in (
        ('尾综骨', '政和鸟/长翼鸟没有愈合的尾综骨照样能飞'),
        ('尾羽扇', '长翼鸟、䴙䴘、石鸵鸟类都会飞但没有尾扇'),
        ('不对称尾羽', '现生鸟类外侧尾羽高度不对称，与动力飞行共存'),
        ('长尾饰羽', '装饰羽与飞行无关'),
):
    chk('必', x not in (BY['动力飞行'].get('prev') or []),
        f'{x} 不该是动力飞行的前置 —— {why}')

# ============================================================
# 四、不该有的禁止 [禁]
# ============================================================
print()
print('=' * 74)
print('四、不该有的禁止：能共存的被写成了互斥')
print('=' * 74)
for a, b, why in (
        ('动力飞行', '尾羽扇', '现生鸟类既会飞又有尾扇'),
        ('动力飞行', '尾综骨', '反鸟类、今鸟型类都有尾综骨'),
        ('动力飞行', '不对称尾羽', '燕子外侧尾羽高度不对称'),
        ('动力飞行', '长尾饰羽', '雉鸡长尾羽纯装饰，照飞不误'),
):
    free = not conflicts(closure([a, b]))
    chk('禁', free, f'{a} 与 {b} 不该互斥 —— {why}')
    if not free:
        print(f'      ✗ {a} ⟂ {b}：{conflicts(closure([a, b]))}')

# ============================================================
# 五、翼状态 [翼]
# ============================================================
print()
print('=' * 74)
print('五、翼状态：谁能滑、谁能飞')
print('=' * 74)
CASES = [
    ('半翼（短羽面）', ['半翼'], 'none', '兜风的布不产生滑翔'),
    ('飞羽（羽片成熟）', ['半翼', '飞羽'], 'glide', '羽片成熟就该能滑翔'),
    ('短尾 + 飞羽', ['半翼', '飞羽', '小型化 II', '短尾'], 'glide', '还不够动力飞行'),
    ('短尾 + 飞羽 + 动力飞行', ['半翼', '飞羽', '小型化 II', '短尾', '动力飞行'], 'fly', '会飞'),
    ('长尾 + 飞羽（始祖鸟）', ['半翼', '飞羽', '加长尾'], 'glide', '长尾只能滑翔'),
]
for name, goals, want, why in CASES:
    got = wing_state(closure(goals))
    chk('翼', got == want, f'{name}：期望 {want}，实际 {got} —— {why}')

# ============================================================
# 六、僵直尾的功能必须随尾巴缩短而失效
# ============================================================
print()
print('=' * 74)
print('六、功能失效：尾巴缩短后，尾股肌不再是第二台发动机')
print('=' * 74)
l_long = loco_of('僵直尾', closure(['僵直尾']))
l_short = loco_of('僵直尾', closure(['僵直尾', '短尾']))
chk('功', l_long > l_short,
    f'僵直尾 在短尾上的推进力应低于长尾上（长尾 {l_long:+} vs 短尾 {l_short:+}）')

# ============================================================
# 七、坚尾龙类：体型与取食必须解耦
# ============================================================
print()
print('=' * 74)
print('七、坚尾龙类：体型链与取食链必须各走各的')
print('=' * 74)


def anc(nid, seen=None):
    """祖先闭包：prev 与 prevOne 的**全部**可能路径都算进去。

    检查「不含 X」时用全路径最严格 —— 只要有一条路绕不开 X，就算耦合。
    """
    if seen is None:
        seen = set()
    n = BY.get(nid)
    if n is None:
        return seen
    for p in list(n.get('prev') or []) + list(n.get('prevOne') or []):
        if p not in seen:
            seen.add(p)
            anc(p, seen)
    return seen


def excl_pair(a, b):
    """互斥必须双向 —— 单向的互斥在引擎里等于没有。"""
    return b in (BY[a].get('excl') or []) and a in (BY[b].get('excl') or [])


def eff_num(nid, key, need=None):
    """按档取一个通道的数值。need 给出时取 effByNode 里匹配的那一档。"""
    n = BY[nid]
    e = n['eff']
    if need is not None:
        r = next((x for x in (n.get('effByNode') or [])
                  if (x.get('need') or []) == list(need)), None)
        if r is None:
            return None
        e = r['eff']
    m = re.search(rf'(?<![A-Za-z]){re.escape(key)}([+-][\d.]+)', e)
    return float(m.group(1)) if m else 0.0


def chk7(cond, msg):
    """就地回显：这一节的断言要能当场读到，不能只压在结论里。"""
    chk('解', cond, msg)
    print(('  ✓ ' if cond else '  ✗ ') + msg)


# —— 体型链：进得去，且不与咬合互锁 ——
chk7( not BY['壮硕化']['prev'],
    '壮硕化 必须是体型链的独立起点：变粗壮不该先买任何咬合节点')
chk7( '巨型头骨' not in anc('巨型化'),
    '巨型化 不该由「巨型头骨」发通行证：骨架能撑多大，与头骨咬不咬得动是两件事')
chk7( '巨型头骨' not in anc('超巨型化'),
    '超巨型化 同样不该绕经「巨型头骨」')
# v2.89：档不再是「前置链」，而是同一条轴上的刻度——顺序由梯子位置表达。
chk7( (ladder_pos('巨型化') or -1) < (ladder_pos('超巨型化') or -1),
    '八吨是五吨之后的一格，不是并列的另一种变大')
chk7( not ({'巨型化', '超巨型化'} & anc('巨型头骨')),
    '巨型头骨 不该要求买到五吨/八吨：鲨齿龙类的头颅很大，但只有一部分支系过五吨')
chk7( TIER_KG['超巨型化'] / TIER_KG['小型化 III'] > 900,
    '超巨型化 ⟂ 小型化 III：八吨与 840 克差三个数量级，同一条轴上不可能是同一档')

# —— 取食链：颅骨与齿形不该挂在颌力强化下面 ——
chk7( '颌力强化' not in anc('深切齿'),
    '深切齿 不该要求「颌力强化」：刀片齿换的是切割长度，不是咬合力')
chk7( '颌力强化' not in anc('狭长颅'),
    '狭长颅 不该要求「颌力强化」：吻部拉长是形状，不是力量')
chk7( '颌力强化' in anc('深颌短脸'),
    '深颌短脸 才是咬合路线的产物（脸短而高，把力集中），这一条要反过来成立')
chk7( not ({'中型化', '大型化', '巨型化'} & anc('头骨加固')),
    '头骨加固 不该挑体型：加固是骨缝愈合，与体重无关')
chk7( excl_pair('深切齿', '碎骨齿'),
    '深切齿 ⟂ 碎骨齿：刃状齿切，香蕉形厚齿压，同一副颌不能兼得')
chk7( excl_pair('开颌斩击', '碎骨齿'),
    '开颌斩击 ⟂ 碎骨齿：斩击靠脖子下压、齿列当凿子，不需要压碎力')
chk7( '巨型头骨' not in anc('开颌斩击'),
    '开颌斩击 不该要求「巨型头骨」：它的功率来自颈部，不来自颅骨尺寸')

# —— 颅顶装饰：脊不是角，别混成一格 ——
chk7( excl_pair('眶上脊', '眶上角'),
    '眶上脊 ⟂ 眶上角：一道横向骨脊护眼，一对角质角顶撞，两种结构不该并存')
chk7( '角鼻' not in anc('眶上脊'),
    '眶上脊 不该要求「角鼻」：脊在眼眶上缘，角在鼻端，位置与功能都不同')

# —— 前肢：大盗龙类的长臂不是虚骨龙类的细长臂 ——
chk7( '长臂巨爪' not in BY,
    '「长臂巨爪」不该再单独成格：形态是 前肢强化 + 巨型前爪，用法是 近身压制')
chk7( '前肢强化' not in anc('巨型前爪'),
    '巨型前爪 不该要求「前肢强化」：镰刀龙与单爪龙只有细臂，照样是巨爪')
chk7( '前肢延长' not in anc('巨型前爪'),
    '巨型前爪 不该绕经「前肢延长」：那一格是虚骨龙类为拍打做的细长化')
_w_arm = eff_num('巨型前爪', 'weapon', need=['前肢强化'])
_w_def = eff_num('巨型前爪', 'weapon')
_f_arm = eff_num('巨型前爪', 'forage', need=['前肢强化'])
_f_def = eff_num('巨型前爪', 'forage')
chk7( _w_arm is not None and _w_arm > _w_def and _f_arm < _f_def,
    f'巨型前爪 的兵器档必须真的更「兵器」：'
    f'weapon {_w_arm:+} vs {_w_def:+}、forage {_f_arm:+} vs {_f_def:+}')
chk7( set(BY['近身压制']['prev']) == {'前肢强化', '巨型前爪'},
    '近身压制 必须同时前置 前肢强化 与 巨型前爪 —— 细臂巨爪不算压制')
chk7( BY['近身压制']['col'] == '生存',
    '近身压制 属于生态列：它讲的是取食方式，不是骨头形状')
chk7( '巨型头骨' not in anc('近身压制') and '碎骨齿' not in anc('近身压制'),
    '近身压制 不该绕经任何咬合节点：它本来就是「不靠咬」的那条路')

# —— 气腔：从四肢骨接到骨盆，是同一个连续过程 ——
chk7( '长骨气腔化' in anc('骨盆气腔'),
    '骨盆气腔 必须接在「长骨气腔化」之后：气囊是一条路走过去的，不是两处独立开孔')
chk7( eff_num('骨盆气腔', 'size') < 0,
    '骨盆气腔 应当减重：把一个实心骨盆掏空，体重只能往下走')

# —— 大盗龙类这一支，节点组合必须真的能共存 ——
MEGA = ['前肢强化', '巨型前爪', '近身压制', '巨型化', '深切齿', '开颌斩击', '眶上脊', '骨盆气腔']
_mega = closure(MEGA)
chk7( not conflicts(_mega),
    f'大盗龙路线（{" · ".join(MEGA)}）内部不能有互斥冲突')

# —— 层级容量 ——
# v2.81：头部改成一个维度一行（齿列 6 格、装饰 7 格各占一行），
# 所以「每层 ≤3」这条只对躯干 / 四肢 / 生存 三列成立；
# 头部改用「每层 = 该维度组的全部成员」来验，由构建脚本的 _g79 ④ 负责，
# 这里只查它不超过整列的并排上限。
PERCOL = {'头部': 7}
CAP = {}
for n in nodes:
    CAP.setdefault((n['col'], n['tier']), []).append(n['id'])
_over = [(k, v) for k, v in CAP.items() if len(v) > PERCOL.get(k[0], 3)]
chk7( not _over,
    '每列每层不超过该列上限（躯干/四肢/生存 3，头部按维度一行最多 7）'
    + (f'（超了：{_over}）' if _over else ''))

# ============================================================
# 八、两张分支图：支系边界（v2.60）
# ============================================================
print()
print('=' * 74)
print('八、巨齿龙超科 / 暴龙超科：支系与支系之间不能串')
print('=' * 74)

# —— ⑧ v2.65：一条体型链，多个入口 ——
# v2.60 曾把「先变小、再重新长」做成四个独立节点，与链 A 全程互斥。逻辑跑得通，
# 但同一根体型轴上写着两套名字（1.5 t / 5 t / 8 t 各有两个格），
# 玩家看到的是重复。v2.65 把「来路」还给入口：一条链，每个中段节点两个入口。
_DEADSIZE = {'修长巨型化', '二次中型化', '二次增重',
             '二次巨兽化', '二次超巨化', '二次巨型化'}
chk7( not (_DEADSIZE & set(BY)),
    f'已合并的体重节点必须真的不在树里：{[x for x in _DEADSIZE if x in BY]}')
# v2.89：两条梯子（coel 虚骨龙类底 50 / root 根 8）代替了 prevOne 的两个入口。
# 「两个入口」= 这一档同时出现在两条梯子上。
chk7( not (set(on_ladders('小型化 I')) & set(on_ladders('壮硕化'))),
    '小型化 I ⟂ 壮硕化 —— 体型轴的第一个分叉：两条梯子各走各的')
for _x in ('中型化', '大型化'):
    chk7( set(on_ladders(_x)) == {'coel', 'root'},
        f'{_x} 必须同时出现在两条梯子上（现 {on_ladders(_x)}）——「两条历史都通」在轴上的写法')
chk7( on_ladders('半吨化') == ['coel'],
    '半吨化 只属于虚骨龙类那条梯子 —— 根梯子那一带没有 500 kg 这一格，'
    '它的中型化自己一路管到 671 kg')
chk7( ladder_pos('半吨化') == ladder_pos('中型化') + 1,
    '中型化 与 半吨化 是相邻两档（300 / 500 kg）——同一条轴上的邻居')
chk7( (ladder_pos('大型化') or 0) < (ladder_pos('巨型化') or 0) < (ladder_pos('超巨型化') or 0),
    '巨型化 → 超巨型化 在梯子上必须依次排开 —— 八吨是五吨之后的一格')
# 同一根链上不许再出现「同重量、两个名字」
_MS = sorted({float(re.search(r'mass=([\d.]+)', n['eff']).group(1))
              for n in nodes if 'mass=' in n['eff']})
chk7( len(_MS) == len(set(_MS)),
    f'体重档不许重复：{_MS}')
chk7( not [(a, b) for a, b in zip(_MS, _MS[1:]) if b / a > 12],
    f'体重档之间不能有 12 倍以上的断层'
    f'（实际最大 {max(b / a for a, b in zip(_MS, _MS[1:])):.1f}×）')
# v2.67：`轻度小型化`(20 kg) 补进 3→40 那段空档 → 11 格。
# v2.91：下限钉到 10 g，低端补 `小型化 IV/V` → 13 格。
chk7( len({n['id'] for n in nodes if 'mass=' in n['eff']}) == 13,
    f'体重节点应当是 13 格（现有 {len({n["id"] for n in nodes if "mass=" in n["eff"]})}）')
# 飞行支线与任何「变大」不共戴天：三只小体型 ⟂ 六只大体型，逐对查
_FLY = ['小型化 II', '小型化 III', '飞行大型化']
_BIG = ['壮硕化', '中型化', '半吨化', '大型化', '巨型化', '超巨型化']
# v2.89：不再靠 excl 挡大体型，而是每个飞行节点自带 maxMass。
# 要守的变成「飞行支线在中型化那一档上不成立」——逐个称重。
_FLYNODES = ['飞羽', '不对称尾羽', '膜翼', '后足翼羽', '动力飞行', '尾羽扇']
_bad_fly = [f for f in _FLYNODES if mass_ok(f, TIER_KG['中型化'])]
chk7( not _bad_fly, f'飞行支线必须在体型大时失效（maxMass）：漏了 {_bad_fly}')

# —— ⑧ 的下游：巨型头骨只剩一个体型入口 ——
chk7( BY['巨型头骨'].get('minMass') == 1000,
    f'巨型头骨 的体型入口现在是 minMass 1000（现 {BY["巨型头骨"].get("minMass")}）——'
    f'「两条历史」不再写进 prev，而是一条体重下限')
chk7( '深颌短脸' not in (BY['巨型头骨'].get('prevOne') or []),
    '巨型头骨 的 prevOne 不该放形态（深颌短脸/狭长颅）——那是语义约束，'
    '塞进 prevOne 会把体型那条线挤掉')

# —— ⑪ 碎骨齿不能卡在巨颅下面 ——
chk7( '巨型头骨' not in BY['碎骨齿']['prev'],
    '碎骨齿 不该要求 巨型头骨：700 kg 的白熊龙照样是暴龙亚科')
chk7( set(BY['碎骨齿'].get('prevOne') or []) == {'深颌短脸', '巨型头骨'},
    '碎骨齿 的入口是「颌部加固」或「身体够大」，不是只能后者')

# —— ⑨ 巨齿龙类的招牌：泪骨角 ——
chk7( BY['泪骨角']['prev'] == ['上颌窗'],
    '泪骨角 只挂在 上颌窗 下：它是颅骨侧面的结构，与体型、咬合都无关')
chk7( '颌力强化' not in anc('泪骨角') and '角鼻' not in anc('泪骨角'),
    '泪骨角 不该绕经 颌力强化 或 角鼻：巨齿龙类靠前肢与颌的尺寸，'
    '而且泪骨角长在眼眶前缘，不是鼻端的角')
chk7( eff_num('泪骨角', 'showBone') > 0,
    '泪骨角 必须给展示收益 —— 它的尺寸性二型明显，是同类识别的信号')

# —— ⑫ 第三种长吻 ——
# v2026.58：`颊齿列前伸` 早已不在节点表里，只剩两只艾伯塔龙亚科的 route 挂着死 id（已清）。
# 断言里一并去掉，否则 `excl_pair` 拿一个不存在的节点去比永远为假。
for _x in ('碎骨齿', '深颌短脸', '巨型头骨', '圆锥齿'):
    chk7( excl_pair('长吻多齿', _x),
        f'长吻多齿 ⟂ {_x}：长而低的吻配细密齿，与咬穿型齿列、与锥形齿都不兼容')
# v2.82 起齿列是覆盖维度，eff 写的是「整张嘴」而不是相对基础牙的增量，
# 所以判据改成「比基础牙低」，不再是「负数」。
chk7( eff_num('长吻多齿', 'jaw') < eff_num('锯齿齿', 'jaw'),
    '长吻多齿 必须比基础牙压低 jaw —— 长吻的杠杆更差，咬合力只会降')
chk7( BY['长吻多齿']['col'] == '头部',
    '长吻多齿 是颅骨形态，该在头部列')

# —— ⑩ 暴龙科与暴龙亚科各自的账 ——
# v2.70：`荐椎融合` 已删。它不是暴龙科的自有创新——五节以上荐椎愈合在
# 异特龙科、鲨齿龙科、窃蛋龙、鸟类里各自独立出现过，是**巨体化的通用后果**。
# 而且它只挂在「先小后大」那条路上（prev = 半吨化），鲨齿龙科与棘龙科
# 走 壮硕化 → 中型化 → 大型化，永远买不到它：一件所有巨体者都该有的结构，
# 被写成了一条路线的专属账。所以这一格不是「该挪」，是「该删」。
chk7('荐椎融合' not in BY, '`荐椎融合` 已删——巨体化的通用后果不该单独收费')
# v2026.56：`鼻骨隆起` 已删。理由有三条：
#   ① 它不是「结构」而是暴龙亚科的亚科级雕饰，却挂在 `碎骨齿` 后面——碎骨齿是齿型系列
#      的一档，换一种牙就把它级联退掉，一件头骨雕饰的存亡由牙决定，说不通；
#   ② 与 `角鼻`（鼻骨角突）在同一个骨头上，两格讲同一件事的两种程度；
#   ③ 它的实际功能（同类对撞/识别）已经由 `头冠`/`眶上角` 那条展示-顶撞线覆盖。
chk7('鼻骨隆起' not in BY, '`鼻骨隆起` 已删——鼻背雕饰不该挂在一个齿型节点后面')

# —— 生态：伏击 ——
chk7( BY['伏击猎手']['col'] == '生存',
    '伏击猎手 属于生态列：它讲的是怎么遇到猎物，不是骨头形状')
chk7( '前肢强化' not in anc('伏击猎手') and '巨型前爪' not in anc('伏击猎手'),
    '伏击猎手 不能要求任何前肢兵器 —— 暴龙科的前肢退化了，照样伏击')
chk7( BY['伏击猎手'].get('minMass') == 500
      and mass_ok('伏击猎手', 500) and not mass_ok('伏击猎手', 300),
    '伏击猎手 的门槛是「大到追不动」：500 kg 起，300 kg 不够——'
    '两条增重路线（大型化 1500 / 半吨化 500）都过得了这道门')

# —— 巨齿龙超科与异特龙超科不能互串 ——
chk7( '开颌斩击' not in anc('泪骨角') and '眶上脊' not in anc('泪骨角'),
    '巨齿龙类不该长异特龙超科的装饰：斩击与眶上脊都是另一支的事')
chk7( '泪骨角' not in anc('开颌斩击'),
    '异特龙类不该长巨齿龙类的泪骨角')
chk7( '泪骨角' not in anc('圆锥齿'),
    '棘龙类不该有泪骨角 —— 图 2 里它在巨齿龙类之外')
chk7( '颌力强化' not in anc('圆锥齿'),
    '棘龙类不该绕经颌力强化：它的颌是夹的，不是咬的')

# —— v2.66：图 3（VP V 32005）的骨架 ——
# 上面那些查的是「节点之间能不能走通」，下面这些查的是「支系挂在哪」。
# 后者不会让路线报错——挂错父支，引擎照样跑，只是每只身上多带或少带几格。
_RP = D(f'theropod_routes_{VER}.json')
if os.path.exists(_RP):
    _TD = json.load(open(_RP, encoding='utf-8'))
    _CT = {k: (v['parent'], v['own']) for k, v in _TD['cladeTree'].items()}
    _SP = {s['name']: s for s in _TD['species']}

    # v2.67：这一组是**用户纠正过的**。v2.66 曾把 Neovenatoridae 判成不存在、
    # 把 Megaraptora 提到与它并列；用户指出大盗龙类就是属于新猎龙科的。
    chk7(_CT.get('新猎龙科', (None,))[0] == '鲨齿龙类',
        '新猎龙科 是 Carcharodontosauria 的一个科（Benson 等 2010）')
    chk7(_CT.get('大盗龙类', (None,))[0] == '新猎龙科',
        '大盗龙类 就长在新猎龙科里面——不是与它并列的一支')
    chk7(not ({'气囊扩张', '长骨气腔化', '骨盆气腔'} - set(_CT['新猎龙科'][1])),
        '三个气腔格是新猎龙科的共衍征，必须写在科的 own 里')
    chk7(not ({'气囊扩张', '长骨气腔化', '骨盆气腔'} & set(_CT['大盗龙类'][1])),
        '大盗龙类 不该自己再列一遍气腔——那是从科继承的')
    chk7(_SP['新猎龙']['clade'] == '新猎龙科'
         and '深切齿' not in _SP['新猎龙']['owned'],
        '新猎龙 在新猎龙科，不该有鲨齿龙科的刀片齿')
    chk7(_SP['西亚茨龙']['clade'] == '新猎龙科',
        '西亚茨龙 是新猎龙科成员（Zanno & Makovicky 2013），不是鲨齿龙科')
    # 角鼻龙类：Averostra 的另一半，v2.67 才补进树里
    chk7(_CT.get('角鼻龙类', (None,))[0] == '宽阔兽脚类',
        '角鼻龙类 与 坚尾龙类 并列，都挂在 Averostra 下')
    chk7(_CT.get('坚尾龙类', (None,))[0] == '宽阔兽脚类',
        '坚尾龙类 的 parent 必须是 宽阔兽脚类——根已经不是它了')
    chk7('三指手' not in set(_CT['宽阔兽脚类'][1]),
        '三指手 是坚尾龙类的自有创新，不是 Averostra 的共衍征')
    chk7('三指手' not in _SP.get('角鼻龙', {}).get('owned', []),
        '角鼻龙类保留四指——三指手一格都不该出现在这一支上')
    chk7(_CT.get('西北阿根廷龙科', (None,))[0] == '角鼻龙类'
         and _CT.get('阿贝力龙科', (None,))[0] == '角鼻龙类',
        '西北阿根廷龙科 与 阿贝力龙科 都是角鼻龙类的子支')
    chk7('背脊' not in _CT['棘龙类'][1],
        '棘龙科的帆不是全科共衍征：棘龙是高帆、似鳄龙是低脊、'
        '重爪龙与激龙只有神经棘略微增高——写进 own 等于逼全科长帆')
    chk7(_CT.get('美颌龙科', (None,))[0] == '虚骨龙类'
         and _CT.get('手盗龙形类', (None,))[0] == '虚骨龙类',
        '美颌龙科 与 手盗龙形类 是姐妹，都直挂 虚骨龙类（图 3 上两个并列的框）')
    chk7(_CT.get('似鸟龙类', (None,))[0] == '手盗龙形类',
        '似鸟龙类 在 手盗龙形类 之内——不是与它并列')
    _ph = [s['name'] for s in _TD['species']
           if s['latin'].startswith(('basal', 'Spinosauria', 'Maniraptori'))]
    chk7(not _ph,
        f'支系名不能当物种：{_ph}' if _ph else '支系名不能当物种——已无占位')
else:
    print(f'  · 跳过图 3 骨架检查（没有 {os.path.basename(_RP)}）')


# ============================================================
# 九、缺失 [缺]
# ============================================================
print()
print('=' * 74)
print('九、缺失：现实里有、树上没有节点的结构')
print('=' * 74)
# 不是缺口：这些已打包在别的节点里，单开会变成纯税
PACKED = [
    ('锁骨 / 叉骨（furcula）',
     '不是鸟翼类独有：腔骨龙类、异特龙、暴龙、驰龙、窃蛋龙、镰刀龙都有叉骨，'
     '部分角鼻龙类与阿贝力龙类反而丢失 —— 有无高度同塑，区分不了任何类群。'
     '叉骨真正在飞行里干的活（弹性储能 + 与喙骨肩胛围出三骨孔当滑轮）'
     '已经打包在 `动力飞行` 里，单开一格只能是纯税'),
    ('羽轴强度', 'v2.29 已并入 `动力飞行`，同一个判断'),
]

MISSING = [
    ('腕掌骨愈合（carpometacarpus）',
     '飞羽要绷成一片，得靠掌骨愈合成一根硬梁；始祖鸟的三块掌骨还是分开的'),
    ('小翼羽（alula）',
     '第一指上的几根小羽，负责在大迎角时防止翼尖失速；反鸟类已经有'),
    ('耻骨后转（opisthopubic pelvis）',
     '骨盆转向后方，给内脏和产卵让位，是鸟翼类的标配，也与两足平衡有关'),
    ('尾股肌退化（caudofemoralis 缩小）',
     '现在只用「僵直尾在短尾上打折」间接表达，没有独立节点'),
]
for name, why in MISSING:
    warn.append(f'[缺] {name}：{why}')
    print(f'  · {name}')
print()
print('  以下不是缺口（已打包在别的节点里，单开会变成纯税）：')
for name, why in PACKED:
    print(f'  · {name}')
    print(f'      {why}')

# ============================================================
# 十、越界 [禁]：判定读的是数值
# ============================================================
print()
print('=' * 74)
print('十、越界：每一格「不可能」都得写成互斥，而不是写进说明')
print('=' * 74)

# 用户报的两件事，各自拆成可以逐条跑的断言：
#   ① 鸟身上长着角鼻龙类的特征——支系关系只写在报告里，引擎里没有「支系」
#   ② 八吨的身体能树栖、能滑翔——`树栖` 的文案写着「上去就是摔死」，
#      数值却照给 +0.30；`不对称尾羽` 只要求 `绒羽`

# —— 体重否决：体型一大，这些结构就不该存在 ——
_CAPPED = ['树栖', '掘穴', '食虫专精', '悬垂栖息', '空中捕食', '不对称尾羽',
           '飞羽', '膜翼', '动力飞行', '后足翼羽', '尾羽扇', '尾综骨']
for _n in _CAPPED:
    chk7(tier_blocked(_n, '中型化'),
         f'`{_n}` 必须在 `中型化`(300 kg) 上不成立（maxMass）——三百公斤以上没有这种东西')
chk7(tier_blocked('洞穴栖息', '半吨化'),
     '`洞穴栖息` 必须在 `半吨化`(500 kg) 上不成立——半吨钻不进天然洞穴')
# 树栖 的 >200 kg 档：文案说「上去就是摔死」，那一档却照给 +0.30
chk7(not BY['树栖'].get('effByMass'),
     '`树栖` 不许再留 effByMass 分档——>200 kg 那一档等于给「摔死」加分')
chk7(eff_num('树栖', 'arbor') > 0,
     '`树栖` 本身仍然要给 arbor —— 否决的是体重，不是这一格')
# 树栖收益按体重递减：三指手 / 前肢延长 / 加长指头
for _h in ('三指手', '前肢延长', '加长指头'):
    _tb = BY[_h].get('effByMass') or []
    chk7(len(_tb) >= 2 and all(
        _n53(_a['eff'], 'arbor') > _n53(_b['eff'], 'arbor')
        for _a, _b in zip(_tb, _tb[1:])),
        f'`{_h}` 的树栖收益必须按体重递减——抓握力与臂长都被体重压过去')

# —— 支系闸门：角鼻龙类的自有创新，不能出现在坚尾龙类/鸟翼类身上 ——
# v2.70：闸门从 5 格缩到 3 格。`皮内成骨` 与 `同类取食` 移出——
# 前者是会趋同的皮肤结构（甲龙、剑龙、泰坦龙、鳄鱼都有），
# 后者根本是行为。这道闸的理由是「同源 vs 同形」，只对解剖结构成立。
_CARN = ['方颧骨接触', '角鼻', '眶上角']
for _n in _CARN:
    chk7(excl_pair(_n, '三指手'),
         f'`{_n}` 必须与 `三指手` 互斥——那是角鼻龙类的自有创新，坚尾龙类买不到')
for _n in ('角鼻', '方颧骨接触'):
    chk7(excl_pair(_n, '飞羽'),
         f'`{_n}` 必须与 `飞羽` 互斥——有飞行羽面的动物不是角鼻龙类')
# 只有绒羽 + 不对称尾羽的滑翔者（不必买三指手）也得被拦住
chk7(excl_pair('角鼻', '不对称尾羽'),
     '`角鼻` 必须与 `不对称尾羽` 互斥——滑翔的鸟不买三指手，闸门得另有出口')

# —— 会聚不是同源：这三格不许闸 ——
for _n in ('深颌短脸', '前肢退化', '头骨加固'):
    chk7(not excl_pair(_n, '三指手'),
         f'`{_n}` 不许闸在 `三指手` 外面——它在暴龙科里是同形，不是角鼻龙类独有')

# —— 拼一遍那副身体：八吨 + 树栖/滑翔，必须直接冲突 ——
_rex = closure(['超巨型化', '巨型头骨', '深颌短脸', '碎骨齿', '头骨加固'])
for _n in ('树栖', '不对称尾羽', '飞羽', '膜翼', '动力飞行', '掘穴',
           '洞穴栖息', '食虫专精', '悬垂栖息'):
    chk7(not mass_ok(_n, 8000.0) or bool(conflicts(closure(_rex | {_n}))),
         f'八吨的暴龙配上 `{_n}` 必须立刻冲突——判定不该把它读成树栖/滑翔')

# —— 鸟那边：鸟翼支买不动那三格 ——
_bird = closure(['三指手', '绒羽', '半翼', '飞羽', '小型化 II', '短尾', '动力飞行'])
for _n in _CARN:
    chk7(bool(conflicts(closure(_bird | {_n}))),
         f'鸟翼支买 `{_n}` 必须立刻冲突——鸟没有方颧骨接触，也没有鼻角')

# ——— v2.69：形态互斥与体重区间闸 ———
# 用户原话：「深颌短脸和圆锥齿应该互斥。回声定位应该限制在小型化 II，
# 小型化 III，飞行大型化里面。」
print()
print('  v2.69：形态互斥与体重区间闸')
# ① 同一根吻部轴的两端。注意这不是 v2.25 裁过的那一对——
#    v2.25 裁的是「长吻（形态）vs 巨型头骨（尺寸）」，鲨齿龙科正是长吻 + 巨颅。
chk7(excl_pair('圆锥齿', '深颌短脸'),
     '`圆锥齿` 与 `深颌短脸` 必须互斥——一条把吻拉长、一条把脸压短压高')
chk7(not excl_pair('圆锥齿', '巨型头骨'),
     '`圆锥齿` 不许与 `巨型头骨` 互斥——v2.25 裁定过：吻部形态 vs 颅骨尺寸，'
     '鲨齿龙科就是长吻 + 巨颅')
_spin = [s['name'] for s in _TD['species'] if '圆锥齿' in s['owned']]
chk7(len(_spin) >= 3,
     f'棘龙类 {len(_spin)} 个末端仍靠 `圆锥齿` 支撑——这条闸不许把棘龙科带走')
chk7(not [s['name'] for s in _TD['species']
          if '圆锥齿' in s['owned'] and '深颌短脸' in s['owned']],
     '没有末端同时挂着长吻与深颌')
_deep = [s['name'] for s in _TD['species'] if '深颌短脸' in s['owned']]
chk7(len(_deep) >= 15,
     f'`深颌短脸` 仍有 {len(_deep)} 个末端（暴龙科 + 阿贝力龙科）——闸只该拦长吻')
# ② 回声定位：只有那三格
chk7(BY['回声定位'].get('maxMass') == 15,
     f'`回声定位` 的 maxMass 必须是 15（现 {BY["回声定位"].get("maxMass")}）——'
     f'它是体重门，不是「点过哪些档」')
_ECHO_KG = {'小型化 II': '3 kg', '小型化 III': '0.84 kg', '飞行大型化': '15 kg'}
for _ok, _kg in _ECHO_KG.items():
    chk7(not conflicts(closure([_ok, '回声定位'])),
         f'`{_ok}`（{_kg}）必须买得到 `回声定位`')
for _w in ('壮硕化', '中型化', '半吨化', '大型化', '巨型化', '超巨型化', '轻度小型化'):
    # v2.89：不再靠 excl，靠 maxMass 15——直接在那个档的标称上称一次
    chk7(not mass_ok('回声定位', TIER_KG[_w]),
         f'`{_w}`({TIER_KG[_w]:g} kg) 不许配上 `回声定位`——它只在三格小体型上成立')
chk7(not excl_pair('回声定位', '小型化 I'),
     '`回声定位` 不许与 `小型化 I` 互斥——那是通往 3 kg 的必经格，'
     '闸住它整条飞行线都走不到（v2.68 在翼面 15 kg 上踩过同一个坑）')

# ——— v2.70：删一格、放开两格 ———
# 用户三问：「荐椎融合值得单独做成节点吗，可不可以删掉？」
#          「同类取食这个生存策略不应该跟任何东西互斥」
#          「皮内成骨为什么和三指手互斥，限制应该是体型吧」
print()
print('  v2.70：结构按同源，行为按它自己，会趋同的按体型')
# ① 荐椎融合：节点表、支系树、末端路线三处都不能留
_own_all = set()
for _cv in _TD['cladeTree'].values():
    _own_all |= set(_cv['own'])
chk7('荐椎融合' not in _own_all,
     '`荐椎融合` 还挂在某个支系的 own 里——删节点没删干净')
chk7(_TD['cladeTree']['暴龙科']['own'] == ['前肢退化'],
     '暴龙科 的 own 只剩 `前肢退化`——own 里只放这一支自己发明的')
chk7(not [s['name'] for s in _TD['species'] if '荐椎融合' in s['owned']],
     '没有末端还挂着 `荐椎融合`')
# ② 同类取食：行为策略，零互斥、零前置
chk7(not (BY['同类取食'].get('excl') or []),
     '`同类取食` 不许有任何互斥——吃同类尸体跟手指几根、有没有翼面无关')
chk7(not (BY['同类取食'].get('prev') or []),
     '`同类取食` 不许有前置——它是行为，不是解剖结构的后果')
for _base, _who in ((['三指手', '绒羽', '飞羽'], '鸟翼支'),
                    (['超巨型化', '巨型头骨'], '八吨的暴龙'),
                    (['角鼻', '方颧骨接触'], '角鼻龙类')):
    chk7(not conflicts(closure(_base + ['同类取食'])),
         f'{_who} 必须买得到 `同类取食`——同级掠食者相食是普遍现象')
# ③ 皮内成骨：会趋同的皮肤结构，改按体重（300 kg 下限）
chk7(not excl_pair('皮内成骨', '三指手'),
     '`皮内成骨` 不许与 `三指手` 互斥——骨板跟手指数目毫无关系')
chk7(not excl_pair('皮内成骨', '飞羽'),
     '`皮内成骨` 不许与 `飞羽` 互斥——甲龙与鸟各有各的骨板/羽毛')
chk7(BY['皮内成骨'].get('minMass') == 300,
     f'`皮内成骨` 的 minMass 必须是 300（现 {BY["皮内成骨"].get("minMass")}）——'
     f'300 kg 以下撑不起一层有意义的装甲')
_skin = [s['name'] for s in _TD['species'] if '皮内成骨' in s['owned']]
chk7(len(_skin) >= 11,
     f'`皮内成骨` 仍有 {len(_skin)} 个末端（阿贝力龙科全科）——改按体型不该把它们带走')
chk7(not mass_ok('皮内成骨', 40.0),
     '停在 40 kg（只买了 `壮硕化`）的动物不许买 `皮内成骨`——体重下限没锁住')
# ④ 闸门：只剩 3 格 / 9 对
chk7(len(_CARN) == 3,
     f'支系闸门只剩 3 格（现 {len(_CARN)}）——多一格都要重新论证「它真是这一支独有的」')

# ============================================================
# 十一、尾综骨的上限是葬火龙（v2.71）
# ============================================================
print()
print('十一、尾综骨：上限由「长着它的最大个体」定，不是由翼面定')
print('-' * 74)

# —— 这个数字的来源 ——
chk7(BY['尾综骨'].get('maxMass') == 110,
     f'`尾综骨` 的 maxMass 必须是 110（现 {BY["尾综骨"].get("maxMass")}）——'
     f'上限由葬火龙（约 80 kg）定')
chk7(not mass_ok('尾综骨', TIER_KG['中型化']),
     '`尾综骨` 在 `中型化`(300 kg) 上必须不成立——300 档最轻也到 135 kg，比葬火龙重 25 kg')
chk7(not mass_ok('尾综骨', TIER_KG['超巨型化']),
     '`尾综骨` 在 `超巨型化` 上必须不成立——八吨的身体挂着一根愈合尾骨，那根骨头要托什么？')
chk7(mass_ok('尾综骨', TIER_KG['小型化 I']),
     '`尾综骨` 在 `小型化 I`(50 kg) 上必须成立——葬火龙 80 kg 就落在这一档的容差里')
chk7(mass_ok('尾综骨', TIER_KG['壮硕化']),
     '`尾综骨` 在 `壮硕化`(40 kg) 上必须成立——40 kg 的窃蛋龙类照样有尾综骨')
chk7(mass_ok('尾综骨', TIER_KG['轻度小型化']),
     '`尾综骨` 在 `轻度小型化`(20 kg) 上必须成立——那一档比葬火龙轻')

# —— 上限与翼面脱钩：尾综骨的 excl 里只该有体型 + 支系闸门 ——
# v2.71 写的是「只该有体型」。v2.83 补齐支系闸门后，`尾综骨` 作为会鸟类的
# 自有特征也必须挡住角鼻龙类那三格——**但仍不许混进形态/翼面**：
# 葬火龙有尾综骨却不飞，说明它和翼面无关，那一类不该挂在这里。
_GATE3 = {'方颧骨接触', '角鼻', '眶上角'}
_tz_ex = set(BY['尾综骨'].get('excl') or [])
_SIZES = {n['id'] for n in BY.values() if 'mass=' in (n.get('eff') or '')}
_stray = sorted(_tz_ex - _SIZES - _GATE3)
chk7(not _stray,
     f'`尾综骨` 的互斥里混进了体型与支系闸门以外的节点 {_stray}——'
     f'它对形态的唯一约束是体重；翼面那一类不该挂在这里')
chk7({w for w in _SIZES
       if not mass_ok('尾综骨', float(BY[w]['eff'].split('mass=')[1].split(';')[0]))}
     == {w for w in _SIZES if float(BY[w]['eff'].split('mass=')[1].split(';')[0]) > 110},
     '`尾综骨` 拦下的体型必须正好是「体重大于 110 kg」那几格，一格不多一格不少')

# —— 葬火龙必须真跑得通，且不飞 ——
def _mass_of(ids):
    """按序最后一个带 mass= 的节点——与引擎同一条规则。"""
    m = 8.0
    for n in BY.values():
        if n['id'] in ids and 'mass=' in (n.get('eff') or ''):
            m = float(n['eff'].split('mass=')[1].split(';')[0])
    return m


_zh = closure(['加长颈', '短尾', '绒羽', '气囊扩张', '尾综骨', '轻化颅骨', '无齿喙',
               '头冠', '小型化 I', '巢域守卫', '孵卵行为', '群居'])
chk7('尾综骨' in _zh, '葬火龙 必须买得到 `尾综骨`——否则这一格的上限没有锚点')
chk7(not conflicts(_zh),
     f'葬火龙 的整条闭包不许有互斥：{conflicts(_zh)}')
_zm = _mass_of(_zh)
chk7(0.45 <= _zm / 80 <= 2.2,
     f'葬火龙 算出 {_zm:g} kg，实测主流估计 80 kg，比值 {_zm / 80:.2f} 在容差内')
chk7(_zm <= 110, f'葬火龙 算出 {_zm:g} kg，不许超过它自己定的 110 kg 上限')
for _w in ('飞羽', '膜翼', '半翼', '动力飞行', '尾羽扇', '不对称尾羽'):
    chk7(_w not in _zh,
         f'葬火龙 不带 `{_w}`——它不飞，尾综骨不是飞行零件')
chk7('孵卵行为' in _zh,
     '葬火龙 必须买得到 `孵卵行为`——「大妈妈」标本就趴在蛋窝上，'
     '这是这一格最硬的行为证据')
chk7('无齿喙' in _zh, '葬火龙 必须买得到 `无齿喙`——窃蛋龙科的喙连一颗牙都没有')

# —— 上限这一格不许再挂已买不到它的动物 ——
chk7('镰刀龙' not in (BY['尾综骨'].get('rep') or ''),
     '`尾综骨` 的 rep 不许再写镰刀龙——v2.68 已把它改成 `短尾`，它买不到这一格')
chk7('葬火龙' in (BY['尾综骨'].get('rep') or ''),
     '`尾综骨` 的 rep 必须写出葬火龙——它是这一格的上限来源，'
     '不写出来下次就没人知道 110 是怎么来的')

# ============================================================
# 十三、手盗龙类：这一侧原来整片是空的（v2.72）
# ============================================================
print()
print('十三、手盗龙类：三张图上点了名的种，一个都不能少，而且都得点得动')
print('-' * 74)

_CT = _TD['cladeTree']


def _under(clade, root):
    c = clade
    while c:
        if c == root:
            return True
        c = _CT[c]['parent']
    return False


_sp = {s['name']: s for s in _TD['species']}
_man = [s for s in _sp.values() if _under(s['clade'], '手盗龙类')]

# —— ① 手盗龙形类的 own 里不许再有 `前肢延长` ——
chk7('前肢延长' not in _CT['手盗龙形类']['own'],
     '`前肢延长` 不许写进 手盗龙形类 的 own——阿尔瓦雷兹龙类正是把前肢退化了的那一支'
     '（`前肢退化 ⟂ 前肢延长`），写进去等于让 18 个末端一格都点不动')
_alv = [s for s in _sp.values() if s['clade'] == '阿尔瓦雷兹龙类']
chk7(len(_alv) == 18,
     f'阿尔瓦雷兹龙类 应有 18 个末端（现 {len(_alv)}）——图 2 左列就是这一整列')
chk7([s['name'] for s in _alv if '前肢退化' not in s['owned']] == ['简手龙'],
     '这一支里只有简手龙不该买 `前肢退化`——它的手还长、还能抓')
chk7(all('食虫专精' in s['owned'] for s in _alv),
     '阿尔瓦雷兹龙类 每一只都得买 `食虫专精`——图 2 把这一支钉在 scratch-digging 那一列')

# —— ② 半月腕骨：手盗龙类唯一能落地的 own ——
chk7('半月腕骨' in BY,
     '`半月腕骨` 必须在树里——手盗龙类的半圆形腕骨是这一支最早出现的共衍征')
chk7(_CT['手盗龙类']['own'] == ['半月腕骨'],
     f'手盗龙类 的 own 应当只有 `半月腕骨`（现 {_CT["手盗龙类"]["own"]}）——'
     f'`半翼` 不行（⟂ 膜翼，奇翼龙在支内），`加长指头` 不行（⟂ 前肢退化）')
chk7(not [s['name'] for s in _man if '半月腕骨' not in s['owned']],
     '手盗龙类 的每一只都买了 `半月腕骨`')
chk7(len(_man) == 94,
     f'手盗龙类 这一侧应有 94 个末端（现 {len(_man)}）')

# —— ③ 三种手爪功能：钩取不是掘土 ——
_gh = [x for x in BY['巨型前爪']['effByNode'] if x.get('need') == ['无齿喙']]
chk7(len(_gh) == 1 and _gh[0]['label'] == '镰刀龙式钩爪',
     '`巨型前爪` 的无齿喙档必须叫「镰刀龙式钩爪」——图 2 里镰刀龙类在 '
     'hook-and-pull 那一列，不是 scratch-digging 那一列')
chk7(len(_gh) == 1 and 'fossor' not in _gh[0]['eff'],
     '`巨型前爪` 的无齿喙档不许给 fossor——拉枝取食记在食谱宽度上，不记在掘土上')
_ther = [s for s in _sp.values() if s['clade'] == '镰刀龙类']
chk7(len(_ther) == 13, f'镰刀龙类 应有 13 个末端（现 {len(_ther)}）')
chk7(all('巨型前爪' in s['owned'] for s in _ther),
     '镰刀龙类 每一只都得买 `巨型前爪`——三根一米长的钩是全支共有的一格')
chk7([s['name'] for s in _ther if '无齿喙' not in s['owned']] == ['犹他镰刀龙', '建昌龙', '北票龙'],
     '镰刀龙类 里只有最基干的三个还留着牙——`无齿喙` 不该写进这一支的 own')

# —— ④ 恐爪龙类：镰状爪是同形，两科各买一次 ——
chk7(_CT['恐爪龙类']['own'] == ['第二趾巨镰爪'],
     '恐爪龙类 的 own 只能放 `第二趾巨镰爪`——伤齿龙科也有，那是同形不是同源')
for _c in ('驰龙科', '伤齿龙科'):
    chk7(not [s['name'] for s in _sp.values()
              if s['clade'] == _c and '第二趾巨镰爪' not in s['owned']],
         f'{_c} 每一只都得买 `第二趾巨镰爪`')

# —— ⑤ 后肢翼有体重上限：振元龙进不来，始中国羽龙不长 ——
_mic = [s for s in _sp.values() if s['clade'] == '小盗龙亚科']
chk7(all(s['mass'] <= 6.6 for s in _mic),
     '小盗龙亚科 的每一只都必须装得进 3 kg 档（容差上界 6.6 kg）——后翼面积按 2/3 次方涨，'
     '体重是线性的')
chk7(all('后足翼羽' in s['owned'] for s in _mic),
     '小盗龙亚科 每一只都得买 `后足翼羽`')
chk7(_sp['振元龙']['clade'] == '驰龙科' and '后足翼羽' not in _sp['振元龙']['owned'],
     '振元龙 12 kg，挂不上那排后翼——它该留在 驰龙科 基干')
chk7('后足翼羽' not in _sp['始中国羽龙']['owned'],
     '始中国羽龙 腿上没有长羽——同体型同层位，它就是不长的那个反例')

# —— ⑥ 鸟胸类：会飞，但牙还在不在要分开 ——
for _c in ('反鸟类', '今鸟型类'):
    chk7(all('动力飞行' in s['owned'] for s in _sp.values() if s['clade'] == _c),
         f'{_c} 每一只都得买 `动力飞行`——鸟胸类的胸骨龙骨突就是为它长的')
chk7('无齿喙' not in _sp['反鸟亚纲']['owned'],
     '反鸟亚纲 有牙——不许买 `无齿喙`')
chk7('无齿喙' in _sp['今鸟亚纲']['owned'],
     '今鸟亚纲 无齿——必须买到 `无齿喙`')
chk7(all('无齿喙' in s['owned'] for s in _sp.values() if s['clade'] == '孔子鸟科'),
     '孔子鸟科 每一只都得买 `无齿喙`——这一科的喙连一颗牙都没有')
chk7('无齿喙' not in _sp['切齿龙']['owned'],
     '切齿龙 的牙还在（两枚门齿像钉子）——它是窃蛋龙类的基干，'
     '用来证明「这一支全体无齿」是错的')

# —— ⑦ 一格体重只能有一个答案 ——
chk7(ladder_pos('小型化 II') != ladder_pos('轻度小型化')
      and TIER_KG['小型化 II'] != TIER_KG['轻度小型化'],
     '`小型化 II`(3 kg) 与 `轻度小型化`(20 kg) 是轴上的相邻两档，不再互斥（v2.89）——'
     '当前体重由最后一个 mass= 决定，同买也不会含糊')

# ============================================================
# 十二、结论
# ============================================================
print()
print('=' * 74)
print('十、结论')
print('=' * 74)
for m in ok:
    print('  ✓', m)
for m in err:
    print('  ✗', m)
print(f'\n  通过 {len(ok)} 条，未通过 {len(err)} 条，已知缺失 {len(warn)} 项')
if err:
    sys.exit(1)
