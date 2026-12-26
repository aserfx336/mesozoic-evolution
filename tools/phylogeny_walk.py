# -*- coding: utf-8 -*-
"""
按用户给的中文兽脚类系统发育树，遍历演化节点能否走出现实中存在的组合。

图上的红圈类群：兽脚亚目 → 中棘龙类 / 异特龙超科 / 新猎龙类 / 鲨齿龙类 /
虚骨龙类（暴龙超科）/ 蜥脚形类 / 虚骨龙类（干齿龙形类·基干虚骨龙类）

每个类群给两样东西：
  diag  —— 诊断特征（映射成树上的节点），用来跑闭包、看是否可达/是否互斥冲突
  anat  —— 现实中该类群的关键解剖特征 → 树上有无对应节点（这是遍历的重点）

末尾顺带做 v2.24 → v2.25 的回归（原有 20 条路线不应变化）。
"""
import json, re, itertools

D = lambda p: 'data/' + p
V34 = json.load(open(D('nodes_v34.json'), encoding='utf-8'))
V35 = json.load(open(D('nodes_v35.json'), encoding='utf-8'))
V36 = json.load(open(D('nodes_v36.json'), encoding='utf-8'))
V37 = json.load(open(D('nodes_v37.json'), encoding='utf-8'))
V38 = json.load(open(D('nodes_v38.json'), encoding='utf-8'))
V39 = json.load(open(D('nodes_v39.json'), encoding='utf-8'))
V40 = json.load(open(D('nodes_v40.json'), encoding='utf-8'))
V41 = json.load(open(D('nodes_v41.json'), encoding='utf-8'))
V42 = json.load(open(D('nodes_v42.json'), encoding='utf-8'))
V43 = json.load(open(D('nodes_v43.json'), encoding='utf-8'))
V44 = json.load(open(D('nodes_v44.json'), encoding='utf-8'))
V45 = json.load(open(D('nodes_v45.json'), encoding='utf-8'))
V46 = json.load(open(D('nodes_v46.json'), encoding='utf-8'))
V47 = json.load(open(D('nodes_v47.json'), encoding='utf-8'))
V48 = json.load(open(D('nodes_v48.json'), encoding='utf-8'))
V49 = json.load(open(D('nodes_v49.json'), encoding='utf-8'))
V50 = json.load(open(D('nodes_v50.json'), encoding='utf-8'))
V51 = json.load(open(D('nodes_v51.json'), encoding='utf-8'))
V52 = json.load(open(D('nodes_v52.json'), encoding='utf-8'))
V53 = json.load(open(D('nodes_v53.json'), encoding='utf-8'))
V54 = json.load(open(D('nodes_v54.json'), encoding='utf-8'))
V55 = json.load(open(D('nodes_v55.json'), encoding='utf-8'))
V56 = json.load(open(D('nodes_v56.json'), encoding='utf-8'))
V57 = json.load(open(D('nodes_v57.json'), encoding='utf-8'))
V58 = json.load(open(D('nodes_v58.json'), encoding='utf-8'))
V59 = json.load(open(D('nodes_v59.json'), encoding='utf-8'))
V60 = json.load(open(D('nodes_v60.json'), encoding='utf-8'))
# v2.94：基准从 v2.86 重挂到 v2.93。
# 原因：v2.89 起体重是「轴」——档与档之间不再靠 prev 串成链，v2.93 又把
# `二次大型化` 改名 `半吨化`。于是「同一条目标在 v2.86 与今天各跑一遍」时，
# 闭包集合必然不同（少买了 中型化/壮硕化，或名字对不上），EP 也必然不同。
# 那不是回归，是两套尺子。基准挂在上一版，这一段才回到它该干的事：
# 只抓「本版有没有意外改到节点的定义」。
VP = json.load(open(D('nodes_v102.json'), encoding='utf-8'))   # 回归基线（上一版）
VC = json.load(open(D('nodes_v103.json'), encoding='utf-8'))   # 当前版（v2.103）
nodes = VC['nodes']
BY = {n['id']: n for n in nodes}

# v2.58 起：分支图的「谁在谁的里面」——可达性报告要能区分「同路」与「祖裔」
TR = json.load(open(D('theropod_routes_v103.json'), encoding='utf-8'))
PAR = {k: v['parent'] for k, v in TR['cladeTree'].items()}


def _is_anc(a, b):
    while b:
        b = PAR.get(b)
        if b == a:
            return True
    return False

# ============================================================
# 图上类群 → 树上节点
# ============================================================
TAXA = {
    '坚尾龙类': {
        '属': '异特龙超科 + 虚骨龙类（本图的根）',
        'diag': ['三指手', '僵直尾', '趾行足', '锯齿齿', '上颌窗'],
        'anat': {'尾椎关节突交错锁死（僵直尾）': '僵直尾', '外侧两指退化成三指手': '三指手',
                 '上颌窗（颅骨第二开孔）': '上颌窗', '趾行足': '趾行足',
                 '中足骨并成一根（虚骨龙类）': '三趾承重'},
    },
    '中棘龙类': {
        '属': '永川龙、中华盗龙',
        'diag': ['三指手', '僵直尾', '趾行足', '锯齿齿', '上颌窗', '眶上脊'],
        'anat': {'眶上脊（不是角）': '眶上脊', '高而窄的颅骨': '狭长颅',
                 '深的尾椎与长尾': '加长尾', '短小的前肢': None,
                 '颅骨气腔中等': '轻化颅骨'},
    },
    '异特龙超科': {
        '属': '中棘龙类 + 异特龙类 + 新猎龙类 + 鲨齿龙类（图上的四大支）',
        'diag': ['三指手', '僵直尾', '趾行足', '锯齿齿', '上颌窗'],
        'anat': {'颅骨与髂骨广泛气腔化': '轻化颅骨', '三指长爪': '前肢强化',
                 '眶前孔扩大': '上颌窗', '中大型躯体': '大型化'},
    },
    '异特龙类': {
        '属': '异特龙、食蜥王龙',
        'diag': ['三指手', '僵直尾', '趾行足', '锯齿齿', '上颌窗', '开颌斩击'],
        'anat': {'松弛的下颌关节（张口 90°）': '开颌斩击', '颈部腹屈肌厚': '开颌斩击',
                 '刃状齿': '深切齿', '三指大爪': '前肢强化', '薄壁气腔颅骨': '轻化颅骨'},
    },
    '新猎龙类': {
        '属': '新猎龙、吉兰泰龙、西亚茨龙、南方猎龙、福井盗龙、气腔龙、大盗龙',
        'diag': ['三指手', '僵直尾', '趾行足', '锯齿齿', '上颌窗',
                 '气囊扩张', '长骨气腔化', '骨盆气腔'],
        'anat': {'大幅增强的骨骼气腔化': '长骨气腔化', '髂骨与腹肋气腔（气腔龙）': '骨盆气腔',
                 '长前肢 + 第一指巨爪（大盗龙类）': '长臂巨爪', '侧扁锯齿齿': '深切齿',
                 '颅骨窄长': '狭长颅', '狭长的后肢（南方猎龙）': '长腿'},
    },
    '大盗龙类': {
        '属': '南方猎龙、福井盗龙、气腔龙、大盗龙',
        'diag': ['三指手', '僵直尾', '趾行足', '锯齿齿', '上颌窗',
                 '气囊扩张', '长骨气腔化', '骨盆气腔', '长臂巨爪'],
        'anat': {'第一指巨型镰爪（40 cm）': '长臂巨爪', '桡尺骨加长而粗壮': '长臂巨爪',
                 '纤弱的颌': None, '身体不大（0.2–1 t）': None},
    },
    '鲨齿龙类': {
        '属': '驼背猎龙、始鲨齿龙、高棘龙、假鲨齿龙、鲨齿龙、魁纣龙、马普龙、南方巨兽龙',
        'diag': ['三指手', '僵直尾', '趾行足', '锯齿齿', '上颌窗', '深切齿', '狭长颅'],
        'anat': {'薄刃状细锯齿（鲨齿）': '深切齿', '长而窄的颅骨': '狭长颅',
                 '鼻骨气腔化': '轻化颅骨', '神经棘拉长（高棘龙）': '背脊',
                 '眶上骨瘤（始鲨齿龙）': '眶上脊', '髋前驼峰（驼背猎龙）': '背脊'},
    },
    '暴龙超科': {
        '属': '暴龙、达能龙（图上是这一支的整体）',
        'diag': ['三指手', '僵直尾', '趾行足', '锯齿齿', '上颌窗',
                 '气囊扩张', '绒羽', '小型化 I', '加长小腿', '三趾承重'],
        'anat': {'紧并的跖骨（arctometatarsus）': '三趾承重', '长胫骨': '加长小腿',
                 '香蕉形厚齿（暴龙科）': '碎骨齿', '极短两指前肢（暴龙科）': '前肢退化',
                 '深而宽的颅骨（暴龙科）': '深颌短脸'},
    },
    '手盗龙类': {
        '属': '虚骨龙类的后裔（第三指钩爪那一支）',
        'diag': ['绒羽', '三指手', '加长颈', '尾综骨', '前肢强化'],
        'anat': {'羽毛': '绒羽', '锁骨（肩带愈合）': None, '可动指爪': '前肢强化',
                 '长颈': '加长颈', '尾综骨': '尾综骨'},
    },
    '廓羽盗龙类': {
        '属': '尾羽龙类（廓羽龙）',
        'diag': ['绒羽', '短尾', '尾综骨', '尾羽扇', '头冠', '气囊扩张'],
        'anat': {'扇形尾羽': '尾羽扇', '骨质头冠': '头冠', '中空冠（共鸣）': '气囊扩张',
                 '短尾 + 尾综骨': '尾综骨'},
    },
    '驰龙类': {
        '属': '伶盗龙、迅猛龙等；含单鸟盗龙类、驰龙亚科、伶盗龙亚科',
        'diag': ['绒羽', '不对称尾羽', '第二趾巨镰爪', '前肢退化',
                 '趾行足', '加长尾'],
        'anat': {'后足第二趾巨镰爪': '第二趾巨镰爪', '不对称长带状尾羽': '不对称尾羽',
                 '尾帆（滑翔）': '不对称尾羽', '前肢退化': '前肢退化',
                 '长尾': '加长尾'},
    },
    '小盗龙类': {
        '属': '小盗龙、顾氏小盗龙',
        'diag': ['绒羽', '不对称尾羽', '后足翼羽', '第二趾巨镰爪',
                 '前肢退化', '趾行足', '加长尾'],
        'anat': {'四点式飞行（后足也成翼）': '后足翼羽', '飞羽': '飞羽',
                 '后足第二趾巨镰爪': '第二趾巨镰爪'},
    },
    '伶盗龙亚科': {
        # v2.68：原来这一条按「巨型盗龙」（1.5 t）写，还带着 `飞羽` 与
        # `不对称尾羽`——一吨半的身体挂不上一片能兜风的羽面。伶盗龙亚科的现实
        # 体型是 15–70 kg（伶盗龙 15、恐爪龙 70），羽面在这一档成立。
        '属': '伶盗龙、恐爪龙',
        'diag': ['小型化 I', '趾行足', '第二趾巨镰爪', '前肢延长', '前肢强化',
                 '绒羽', '不对称尾羽', '加长尾'],
        'anat': {'第二趾巨镰爪': '第二趾巨镰爪',
                 '长而强壮的前肢': '前肢延长', '不对称尾羽': '不对称尾羽'},
    },
    '驰龙亚科': {
        '属': '迅猛龙等',
        'diag': ['小型化 II', '绒羽', '不对称尾羽', '第二趾巨镰爪',
                 '前肢退化', '趾行足', '加长尾'],
        'anat': {'小体型': '小型化 II', '飞羽': '飞羽',
                 '后足第二趾巨镰爪': '第二趾巨镰爪'},
    },
    '伤齿龙类': {
        '属': '伤齿龙、驰龙龙（Troodon）',
        'diag': ['轻化颅骨', '视觉增强', '大脑化', '嗅觉增强', '前肢强化', '三指手'],
        'anat': {'细长轻骨的头骨': '轻化颅骨', '大眼眶与双目视觉': '视觉增强',
                 '相对脑容量大': '大脑化', '发达嗅觉': '嗅觉增强',
                 '可动指爪': '前肢强化'},
    },
    '窃蛋龙类': {
        '属': '窃蛋龙、尾羽龙类',
        'diag': ['无齿喙', '头冠', '气囊扩张', '短尾', '尾综骨', '尾羽扇',
                 '孵卵行为', '巢域守卫', '小型化 I'],
        'anat': {'无齿的喙': '无齿喙', '骨质头冠': '头冠', '扇形尾羽': '尾羽扇',
                 '尾综骨': '尾综骨', '孵卵': '孵卵行为'},
    },
    '近鸟龙类': {
        '属': '近鸟龙、窃蛋龙科的一支',
        'diag': ['无齿喙', '头冠', '气囊扩张', '短尾', '尾综骨', '尾羽扇',
                 '孵卵行为', '巢域守卫', '小型化 I', '前肢延长'],
        'anat': {'喙状上颌': '无齿喙', '长前肢（带羽翼）': '前肢延长',
                 '孵卵': '孵卵行为'},
    },
    '单鸟盗龙类': {
        '属': '单鸟盗龙类（蒙古）',
        # v2.76：原来这里同时写着 `狭长颅`（鲨齿龙式的长窄吻 + 切割齿）与
        # `长吻锥齿`（棘龙式的长窄吻 + 锥形齿）——同一张嘴不可能既切又扎，
        # 而且这两个从 v2.76 起是互斥的。一颗 8 kg 的驰龙类不该带任何一排
        # 巨型长吻齿。删掉两条，只留它自己的东西。
        'diag': ['头冠', '加长颈', '前肢强化', '加长尾'],
        'anat': {'颅顶冠': '头冠', '长颈': '加长颈', '长尾': '加长尾'},
    },
    '似鸟龙类': {
        '属': '似鸟龙',
        'diag': ['无齿喙', '长腿', '加长小腿', '加长尾'],
        'anat': {'无齿喙': '无齿喙', '长腿': '长腿', '长尾': '加长尾'},
    },
    '阿尔瓦雷斯龙类': {
        '属': '阿尔瓦雷斯龙',
        'diag': ['前肢退化', '巨型前爪', '食虫专精', '加长小腿', '三指手'],
        'anat': {'手指退化成单爪': '前肢退化', '巨大的单指钩爪': '巨型前爪',
                 '食虫': '食虫专精'},
    },
    '镰刀龙类': {
        '属': '镰刀龙',
        # v2.68：`尾综骨` → 去掉。镰刀龙的尾是短，但短尾不等于鸟的愈合尾骨。
        'diag': ['巨型前爪', '前肢延长', '无齿喙', '肠腔扩张', '半吨化',
                 '大型化', '巨型化', '短尾', '绒羽', '前肢强化'],
        'anat': {'一米长的手指钩爪': '巨型前爪', '长前肢': '前肢延长',
                 '无齿喙': '无齿喙', '长肠': '肠腔扩张'},
    },
    '虚骨龙类': {
        '属': '基干虚骨龙类 + 暴龙超科 + 手盗龙形类（图上的另一半）',
        'diag': ['三指手', '锯齿齿', '气囊扩张', '绒羽', '小型化 I'],
        'anat': {'羽毛': '绒羽', '体型降到几十公斤': '小型化 I', '气囊扩张': '气囊扩张',
                 '尾综骨': '尾综骨', '三指手': '三指手'},
    },
    '手盗龙形类': {
        '属': '似鸟龙类 + 手盗龙类',
        'diag': ['三指手', '锯齿齿', '气囊扩张', '绒羽', '小型化 I', '加长小腿', '前肢延长'],
        'anat': {'长前肢': '前肢延长', '长胫骨': '加长小腿', '无齿喙（似鸟龙）': '无齿喙',
                 '羽毛': '绒羽', '尾综骨（手盗龙类）': '尾综骨'},
    },
}


def cl(goals, by=BY):
    # 旧版本没有的新节点直接跳过——否则跨版本对比会在 A[i] 上炸掉
    s = {g for g in goals if g in by}; ch = True
    while ch:
        ch = False
        for i in list(s):
            if i not in by:
                continue
            for p in by[i]['prev']:
                if p not in s and p in by:
                    s.add(p); ch = True
            alts = by[i].get('prevOne') or []
            if alts:
                pick = [a for a in alts if a in s]
                if not pick:
                    ok = [a for a in alts if a in by and not any(
                        a in (by.get(x, {}).get('excl') or []) or x in (by[a].get('excl') or [])
                        for x in s)]
                    pick = ok[:1] or alts[:1]
                for a in pick:
                    if a not in s:
                        s.add(a); ch = True
    return s


def conflicts(ids, by=BY):
    out = set()
    for x in ids:
        for e in (by.get(x, {}).get('excl') or []):
            if e in ids:
                out.add(tuple(sorted((x, e))))
    return out


def mass_of(ids, by=BY):
    m = 8.0
    for n in by.values():
        if n['id'] in ids and 'mass=' in n['eff']:
            m = float(n['eff'].split('mass=')[1].split(';')[0])
    return m


fmt = lambda k: (f'{k/1000:.1f} t' if k >= 1000 else (f'{k:.0f} kg' if k >= 1 else f'{k*1000:.0f} g'))

# ============================================================
# 1. 可达性
# ============================================================
print('=' * 78)
print('一、可达性：图上类群能否在演化树上走出来')
print('=' * 78)
sets = {}
for name, t in TAXA.items():
    ids = cl(t['diag'])
    sets[name] = ids
    bad = conflicts(ids)
    flag = ('  ⚠ 互斥冲突 ' + str(sorted(bad))) if bad else ''
    print(f'  {name:<10} {t["属"]}')
    print(f'             {len(ids):>2} 节点 / {fmt(mass_of(ids)):>7} / EP {sum(BY[i]["cost"] for i in ids):>3}{flag}')

print()
print('两两对比（对称差 = 0 就是同路，玩家区分不了）：')
for a, b in itertools.combinations(TAXA, 2):
    sym = sets[a] ^ sets[b]
    if _is_anc(a, b) or _is_anc(b, a):
        mark = '  （祖—裔：理应包含，不算同路）'
    elif not sym:
        mark = '  ← 同路（两个支系在树上分不开）'
    else:
        mark = ''
    if len(sym) <= 3:
        print(f'  {a:<10} ↔ {b:<10} 差 {sorted(sym)}{mark}')

# ============================================================
# 2. 特征覆盖
# ============================================================
print()
print('=' * 78)
print('二、特征覆盖：现实中该类群的关键解剖特征，树上有没有位置')
print('=' * 78)
missing = []
for name, t in TAXA.items():
    print(f'\n  【{name}】{t["属"]}')
    for anat, node in t['anat'].items():
        if node:
            ok = '✓' if node in BY else '✕ 该节点不存在'
            print(f'      ✓ {anat:<22} → {node}   {ok}')
        else:
            missing.append((name, anat))
            print(f'      ✕ {anat:<22} → 树上没有对应节点')

print()
print('=' * 78)
print('三、树上表达不了的现实特征（汇总）')
print('=' * 78)
for name, anat in missing:
    print(f'  · {name}：{anat}')

# ============================================================
# 3. 回归：上一版 → 当前版
# ============================================================
print()
print('=' * 78)
print('四、回归 v2.95 → v2.96（基准 21 条路线，同一组目标在前后两版上各跑一遍）')
print('=' * 78)
A = {n['id']: n for n in VP['nodes']}
ROUTES = {
    # v2.58：异特龙的旧路线已废（它现在走 THEROPOD_SPECIES，见第七节）。
    # 暴龙这一行**故意保留旧目标**：同一组目标在 v62 上读出 5 t（巨型化 8000→5000），
    # 这正是本版要看的差异；真实路线（含 超巨型化）在第七节校验。
    '暴龙': ['巨型化', '巨型头骨', '深颌短脸', '碎骨齿', '头骨加固'],
    '棘龙': ['加长颈', '加长尾', '巨型化', '长吻锥齿', '半水生', '背脊'],
    '似鸟龙': ['无齿喙', '长腿', '半吨化'],
    '镰刀龙': ['巨型前爪', '前肢延长', '无齿喙', '半吨化', '肠腔扩张', '大型化', '巨型化', '尾综骨'],
    '单爪龙': ['前肢退化', '巨型前爪', '食虫专精'],
    '鸟': ['动力飞行', '飞羽'], '鸟·全体': ['动力飞行', '飞羽', '孵卵行为', '群居', '树栖'],
    '穴居鸟': ['动力飞行', '飞羽', '掘穴', '洞穴栖息'],
    '擅攀鸟龙': ['加长指头', '树栖', '小型化 II'],
    '奇翼龙': ['膜翼', '树栖', '小型化 III'],
    '奇翼龙·洞穴': ['膜翼', '树栖', '小型化 III', '洞穴栖息'],
    '膜翼鸟·蝙蝠型': ['动力飞行', '膜翼', '小型化 III', '食虫专精', '昼夜活动', '洞穴栖息', '悬垂栖息'],
    '膜翼鸟·蝙蝠全能': ['动力飞行', '膜翼', '小型化 III', '食性拓宽', '昼夜活动', '洞穴栖息',
                        '悬垂栖息', '回声定位', '空中捕食'],
    '翼龙型': ['动力飞行', '膜翼', '四足弹射', '飞行大型化'],
    '翼龙型·拾荒': ['动力飞行', '膜翼', '四足弹射', '飞行大型化', '食性拓宽', '空中捕食'],
    '炫耀型·骨质': ['头冠', '角鼻', '眶上角', '求偶展示', '群居', '小型化 II'],
    '炫耀型·羽饰': ['皮肤色素', '绒羽', '虹彩羽色', '长尾饰羽', '羽冠', '求偶展示', '群居', '小型化 II'],
    '炫耀型·扇形': ['皮肤色素', '绒羽', '短尾', '尾综骨', '尾羽扇', '虹彩羽色', '羽冠',
                    '求偶展示', '群居', '小型化 II'],
    '炫耀型·独居': ['头冠', '角鼻', '眶上角', '求偶展示', '小型化 II'],
    # v2.47 起加入基准：它是唯一被「后足翼羽体重上限」直接影响的路线
    '小盗龙·四点式': ['趾行足', '第二趾巨镰爪', '树栖', '前肢延长', '绒羽', '不对称尾羽',
                  '半翼', '飞羽', '后足翼羽', '加长尾', '长骨气腔化'],
    # v2.57 起加入基准：它是唯一被「膜能折」这次修正直接改到数值的路线
    # （鸭翼式（膜）档的 loco −0.13→−0.12、arbor +0.02→+0.03）
    '膜鸭翼·虚构（短臂膜翼）': ['绒羽', '小型化 II', '加长尾', '三指手', '加长指头',
                          '膜翼', '不对称尾羽', '后足翼羽'],
}


def node_eff(by, n, ids):
    mm = mass_of(ids, by)
    if n.get('effByNode'):
        for r in n['effByNode']:
            if all(x in ids for x in (r.get('need') or [])):
                return r['eff']
        return n['eff']
    if n.get('effByMass'):
        for r in n['effByMass']:
            if mm <= r['max']:
                return r['eff']
    return n['eff']


def _anc(by, a, b):
    """a 是不是 b 的（传递）祖先，`prev` 与 `prevOne` 都走。"""
    seen, stack = set(), [b]
    while stack:
        x = stack.pop()
        if x in seen or x not in by:
            continue
        seen.add(x)
        for p in list(by[x]['prev']) + list(by[x].get('prevOne') or []):
            if p == a:
                return True
            stack.append(p)
    return False


def teeth_ids(by, ids, legacy=False):
    """v2.82 齿列是覆盖维度：一张嘴只有最后一颗牙说了算。

    构建脚本里叫 `_eff_ids`，这里是**第二份实现**——两处必须同时改，
    否则回归会用旧算法去比新数据。（v2.81 就是漏了审查脚本那一处。）

    `legacy=True` 走 v2.81 的加法语义：**基线表必须用基线当年的引擎算**，
    否则「旧表 + 新算法」会凭空多一条差异（暴龙/棘龙就是这么冒出来的），
    那不是版本差异，是拿两套尺子量同一个东西。
    """
    if legacy:
        return list(ids)
    hit = [i for i in ids if i in by and (i == '锯齿齿' or by[i].get('dim') == '齿列')]
    if len(hit) < 2:
        return list(ids)
    keep = [i for i in hit if not any(o != i and _anc(by, i, o) for o in hit)]
    if len(keep) != 1:
        keep = keep[-1:]
    return [i for i in ids if i not in hit or i in keep]


def stat_sum(by, ids, key, legacy=False):
    tot = 0
    for i in teeth_ids(by, ids, legacy):
        for m in re.findall(rf'(?<![A-Za-z]){key}([+-][\d.]+)', node_eff(by, by[i], ids)):
            tot += float(m)
    return round(tot, 2)


# v2.44：`飞羽` 不再自动带 `前肢延长`，长前肢类群要显式买回来（与 build_v48 对齐）
for _r in list(ROUTES):
    if any(_r.startswith(_p) for _p in ('鸟', '长翼鸟', '䴙', '穴居鸟')):
        if '前肢延长' not in ROUTES[_r]:
            ROUTES[_r] = ROUTES[_r] + ['前肢延长']

# v2.46：`膜翼` 不再自带 `前肢延长`，现实膜翼类群要显式买回来（与 build_v50 对齐）
for _r in list(ROUTES):
    if '膜翼' in ROUTES[_r] and not _r.startswith('膜鸭翼'):
        if '前肢延长' not in ROUTES[_r]:
            ROUTES[_r] = ROUTES[_r] + ['前肢延长']

# v2.38：`轻化颅骨` 从硬前置变成选择题，路线要显式买回来（与 build_v42 对齐）
for _r in ('单爪龙', '鸟', '鸟·全体', '穴居鸟', '擅攀鸟龙', '奇翼龙', '奇翼龙·洞穴',
           '膜翼鸟·蝙蝠型', '膜翼鸟·蝙蝠全能', '翼龙型', '翼龙型·拾荒',
           '炫耀型·骨质', '炫耀型·羽饰', '炫耀型·扇形', '炫耀型·独居'):
    if _r in ROUTES and '轻化颅骨' not in ROUTES[_r]:
        ROUTES[_r] = ROUTES[_r] + ['轻化颅骨']

bad = 0
# v2.82 把齿列的 eff 重新定基成「整张嘴」了（有牙的四格自带基础牙那一份）。
# 基线表如果还是**增量式**的，就必须用旧算法（legacy=True）去算；
# 如果基线本身已经定基过，就必须用新算法——否则「锯齿齿 + 已定基的那格」
# 会被重复算一遍，凭空冒出 −0.15 的假差异。**按基线数据自己判断，别写死版本号。**
_BASE_LEGACY = 'weapon' not in (A['碎骨齿'].get('eff') or '')

_chg = []
for nm, goals in ROUTES.items():
    ia, ib = cl(goals, A), cl(goals, BY)
    ea, eb = sum(A[i]['cost'] for i in ia), sum(BY[i]['cost'] for i in ib)
    d = []
    if ia != ib:
        d.append('节点集 ' + str(sorted(ia ^ ib)))
    if ea != eb:
        d.append(f'EP {ea}→{eb}')
    if mass_of(ia, A) != mass_of(ib, BY):
        d.append('体重')
    for k in ('width', 'jaw', 'loco', 'resist', 'temp', 'o2', 'risk', 'forage', 'weapon', 'reach',
              'glide', 'arbor', 'aqua', 'fossor'):
        if stat_sum(A, ia, k, _BASE_LEGACY) != stat_sum(BY, ib, k):
            d.append(f'{k} {stat_sum(A, ia, k, _BASE_LEGACY)}→{stat_sum(BY, ib, k)}')
    if d:
        bad += 1
        _chg.append(nm)
        print(f'  · 变化 {nm}: {" · ".join(d)}')
print('  ' + ('基准路线全部一致' if bad == 0 else f'{bad} 条有变化'))
print(f'  节点数 {len(VP["nodes"])} → {len(VC["nodes"])}，'
      f'总 EP {sum(n["cost"] for n in VP["nodes"])} → {sum(n["cost"] for n in VC["nodes"])}')

# 本版预期的差异，逐条写清原因 —— 没有注记的变化就是回归。
# v2.60 一条都没有：基线已换成 v2.59 的输出。本版改了两处 prevOne
# （`巨型头骨` 的体型入口、`碎骨齿` 的形态入口），但 21 条基准里的暴龙系路线
# 本来就同时带着 `大型化` 与 `巨型头骨`，两条新入口都是「多开一个」而不是「换掉」，
# 所以可达性一点没动——这正是改动应该有的样子：只松开被卡住的那条路，
# 不去动已经走得通的路。
# v2.66 动的是**支系归属与末端清单**，一个节点都没碰——
# 所以手盗龙形类那条链必须逐字节一致。任何一条变了都是误伤。
# v2.76 只动头部文案与两条互斥，外加给 `小头` 补了两处使用者。
# 基准里若出现变化，只可能是 似鸟龙 / 单爪龙 这两条。
# v2.82 齿列变成覆盖维度：喙长出来以后，`锯齿齿` 那一份不再进账。
# 基准 21 条里只有两条带喙（似鸟龙 / 镰刀龙），所以只该这两条变，
# 而且变的必须是 weapon −0.15、jaw −0.10 —— 有牙的四种重新定基后一格不动。
# v2.86 只给 `第二趾巨镰爪` 加了 500 kg 的双向体型上限，外加一处文案。
# 回归段的 21 条基准里没有任何一条带镰刀爪，所以这一版**不该有任何差异**。
# （`恐爪龙·巨体型` 在 FACT 样本里，不在回归基准里；它已经改挂 `半吨化`。）
# v2.96：清空。v2.95 记下的 `单爪龙` 差异（拿掉 `巨型前爪` 的三指手前置）
# 在基线还挂在 v2.93 时才存在；基准换到 v2.95 之后两版都是改后的状态，
# 它就不再是「本版的预期差异」了。留着只会每条都报一次「预期变化没发生」。
EXPECT = {}
_extra = [k for k in _chg if k not in EXPECT]
_missed = [k for k in EXPECT if k not in _chg]
if not EXPECT:
    print('  · 本版无基准差异')
for k, why in EXPECT.items():
    print(f'  · 预期差异 {k}：{why}')
if _extra:
    print(f'  ✗ 计划外变化：{_extra} —— 这些不是本版要动的')
if _missed:
    print(f'  ✗ 预期变化没发生：{_missed} —— 说明改动没生效')

# ============================================================
# 4. v2.35 新增守卫：会飞的物种与尾羽扇的组合
# ============================================================
print()
print('=' * 78)
print('五、v2.36 守卫：尾巴没短不能飞；短尾但无尾综骨可以飞')
print('=' * 78)
GUARD = {
    '长翼鸟（会飞·完全无尾羽）': ['绒羽', '小型化 II', '半翼', '飞羽', '动力飞行',
                            '尾综骨', '短尾'],
    '䴙䴘（会飞·尾只是绒羽簇）': ['绒羽', '小型化 II', '半翼', '飞羽', '动力飞行',
                            '半水生', '短尾'],
    '鸟（会飞 + 完整尾扇）': ['绒羽', '小型化 II', '半翼', '飞羽', '动力飞行',
                        '短尾', '尾综骨', '不对称尾羽', '尾羽扇', '气囊扩张'],
    '巨嵴彩虹龙（不会飞·长尾尾扇）': ['绒羽', '加长尾', '不对称尾羽', '尾羽扇', '树栖'],
    '驰龙（滑翔·长尾尾帆）': ['趾行足', '前肢退化', '绒羽', '不对称尾羽', '加长尾'],
    '始祖鸟（长尾+飞羽·无龙骨突）': ['绒羽', '小型化 II', '前肢延长', '半翼', '飞羽', '加长尾'],
    '政和鸟（15 节短尾·未愈合）': ['绒羽', '小型化 II', '前肢延长', '半翼', '飞羽', '短尾'],
}
_RANK = {'glide': 0, 'flap': 1, 'fly': 2}


def can_buy_fly(ids, by=BY):
    n = by['动力飞行']
    if any(p not in ids for p in n['prev']):
        return False
    if any(e in ids for e in (n.get('excl') or [])):
        return False
    alts = n.get('prevOne') or []
    return any(a in ids for a in alts) if alts else True


def wing_state_of(ids):
    best = 'none'
    for i in ids:
        if i not in BY:
            continue
        m = re.search(r'wing=(\w+)', node_eff(BY, BY[i], ids))
        if m and _RANK.get(m.group(1), -1) > _RANK.get(best, -1):
            best = m.group(1)
    return best


for nm, goals in GUARD.items():
    ids = cl(goals, BY)
    cf = conflicts(ids)
    print(f'  {nm:<24} {len(ids):>2} 节点 / {sum(BY[i]["cost"] for i in ids):>3} EP / '
          f'wing={wing_state_of(ids):<5} 尾羽扇={"有" if "尾羽扇" in ids else "无"} '
          f'不对称尾羽={"有" if "不对称尾羽" in ids else "无"} '
          f'尾短={"有" if "短尾" in ids else "无"} 可飞={"是" if can_buy_fly(ids) else "否"} '
          + ('✓' if not cf else f'✗ {cf}'))

# ============================================================
# 六、事实守卫：体型与场地别搞反（v2.53）
# ============================================================
print()
print('=' * 78)
print('六、事实守卫：体型与场地别搞反')
print('=' * 78)
BC = {n['id']: n for n in VC['nodes']}
FACT = {
    '似鸟龙': ['无齿喙', '长腿', '半吨化'],
    '镰刀龙': ['巨型前爪', '前肢延长', '无齿喙', '半吨化', '肠腔扩张', '大型化', '巨型化', '尾综骨', '轻化颅骨'],
    '奇翼龙': ['膜翼', '树栖', '小型化 III', '前肢延长', '轻化颅骨', '半月腕骨'],
    '小盗龙·四点式': ['趾行足', '第二趾巨镰爪', '树栖', '前肢延长', '绒羽', '不对称尾羽',
                  '半翼', '飞羽', '后足翼羽', '加长尾', '长骨气腔化', '小型化 II'],
    '棘龙': ['加长颈', '加长尾', '巨型化', '长吻锥齿', '半水生', '背脊'],
    '穴居鸟': ['动力飞行', '飞羽', '掘穴', '洞穴栖息', '小型化 II', '前肢延长', '轻化颅骨'],
    # v2.86：镰刀爪有 500 kg 的上限，1.5 t 的样本已经不代表任何合法动物。
    # 改挂 `半吨化`——这是犹他盗龙的量级，也是这条结构的上限。
    '恐爪龙·巨体型': ['半吨化', '趾行足', '第二趾巨镰爪', '前肢延长', '前肢强化', '绒羽',
                  '不对称尾羽', '加长尾'],
    '单爪龙': ['前肢退化', '小型化 II'],
}
_F = {}
for nm, g in FACT.items():
    ids = cl(g, BC)
    _F[nm] = ids
    print('  %-12s loco %+.2f  glide %+.2f  arbor %+.2f  aqua %+.2f  fossor %+.2f   %s'
          % (nm, stat_sum(BC, ids, 'loco'), stat_sum(BC, ids, 'glide'),
             stat_sum(BC, ids, 'arbor'), stat_sum(BC, ids, 'aqua'),
             stat_sum(BC, ids, 'fossor'), mass_of(ids, BC)))
bad_fact = []
if not stat_sum(BC, _F['似鸟龙'], 'loco') > stat_sum(BC, _F['镰刀龙'], 'loco'):
    bad_fact.append('似鸟龙（400 kg 奔跑特化）的地面机动应高于镰刀龙（6 t 慢速巨兽）')
if not stat_sum(BC, _F['奇翼龙'], 'loco') > stat_sum(BC, _F['小盗龙·四点式'], 'loco'):
    bad_fact.append('奇翼龙的腿是自由的，地面机动应高于小盗龙（后者后肢长满飞羽）')
if not stat_sum(BC, _F['奇翼龙'], 'glide') < stat_sum(BC, _F['小盗龙·四点式'], 'glide'):
    bad_fact.append('奇翼龙的膜翼滑翔能力应低于小盗龙的四翼配置')
if abs(stat_sum(BC, _F['奇翼龙'], 'arbor') - stat_sum(BC, _F['小盗龙·四点式'], 'arbor')) > 0.12:
    bad_fact.append('奇翼龙与小盗龙的树栖能力应大致相当')
if not stat_sum(BC, _F['棘龙'], 'aqua') > 0.30:
    bad_fact.append('棘龙的水生能力应显著')
if not stat_sum(BC, _F['穴居鸟'], 'fossor') > 0.30:
    bad_fact.append('穴居鸟的穴居能力应显著')
# v2.54：三条轴的数值必须出自身体部位，所以要经得起「体型 × 场地」的核对
if not stat_sum(BC, _F['小盗龙·四点式'], 'arbor') > stat_sum(BC, _F['恐爪龙·巨体型'], 'arbor') + 0.20:
    bad_fact.append('小盗龙的树栖能力应远高于恐爪龙——1.5 吨的驰龙类上不了树')
if not stat_sum(BC, _F['恐爪龙·巨体型'], 'arbor') < 0.10:
    bad_fact.append('恐爪龙（1.5 t）的树栖能力应低于 0.10——抓握力再强也被体重压过去')
if not stat_sum(BC, _F['单爪龙'], 'arbor') < 0:
    bad_fact.append('单爪龙前肢已退化，树栖能力应为负')
if not stat_sum(BC, _F['棘龙'], 'aqua') > max(stat_sum(BC, _F[k], 'aqua')
                                              for k in _F if k != '棘龙'):
    bad_fact.append('棘龙的水生能力应是全场最高——它是唯一有桨状尾的兽脚类')
if not stat_sum(BC, _F['镰刀龙'], 'fossor') < 0.15:
    bad_fact.append('镰刀龙的掘穴能力不该高——它那对细长巨爪不是铲子')
print()
for x in bad_fact:
    print('  \u2717 ' + x)
print('  事实守卫：' + ('全部通过' if not bad_fact else '%d 条不通过' % len(bad_fact)))


# ============================================================
# 七、v2.58 分支图路线：把写出去的文件重新点一遍（v2.58）
# ============================================================
# 构建脚本已经模拟过一次；这里**只读 data/*.json**，用另一份实现再点一遍。
# 两份实现同构才有意义：如果哪天构建脚本自己算错了，这里会打不出来。
print()
print('=' * 78)
print('七、分支图路线：65 个末端逐个模拟点击（读 data/theropod_routes_v102.json）')
print('=' * 78)
_td = TR
_CL = {c['name']: c for c in _td['clades']}
_bad = []


def _diag(clade):
    out = []
    while clade:
        for x in _CL[clade]['own']:
            if x not in out:
                out.append(x)
        clade = _CL[clade]['parent']
    return out


for sp in _td['species']:
    owned, ep, why, order = set(), 999, None, []
    for i in sp['route']:
        n = BY.get(i)
        if not n:
            why = f'节点不存在：{i}'
            break
        miss = [p for p in n['prev'] if p not in owned]
        alts = n.get('prevOne') or []
        conf = [p for p in (n.get('excl') or []) if p in owned]
        if miss:
            why = f'{i} 缺前置 {miss}'
        elif alts and not any(a in owned for a in alts):
            why = f'{i} 二选一未满足 {alts}'
        elif conf:
            why = f'{i} 与已买的 {conf} 互斥'
        elif ep < n['cost']:
            why = f'{i} EP 不足'
        if why:
            break
        ep -= n['cost']
        owned.add(i)
        order.append(i)
    if why:
        _bad.append(f'{sp["name"]}：{why}')
        print(f'  ✗ {sp["name"]:<7} {why}')
        continue
    if set(owned) != set(sp['route']):
        _bad.append(f'{sp["name"]}：路线里有重复或没点的格')
    m = mass_of(owned, BY)
    if abs(m - sp['mass']) > 1:
        _bad.append(f'{sp["name"]}：体重 {m} 与记录 {sp["mass"]} 不一致')
    if sum(BY[i]['cost'] for i in owned) != sp['cost']:
        _bad.append(f'{sp["name"]}：EP 与记录不一致')
    lack = [x for x in _diag(sp['clade']) if x not in owned]
    if lack:
        _bad.append(f'{sp["name"]}（{sp["clade"]}）缺本支定义特征 {lack}')
    flag = ' ✓' if not lack else ' ✗'
    print(f'  {sp["name"]:<7}{sp["cost"]:>4} EP  {fmt(m):>7} / 实测 {fmt(sp["real"]):>7}'
          f'  {sp["clade"]:<7}{flag}')

print()
print(f'  分支图路线：{len(_td["species"])} 个末端，' +
      ('全部跑通 ✓' if not _bad else f'{len(_bad)} 条不通过'))
for x in _bad:
    print('  ✗ ' + x)
