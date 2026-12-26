#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""分类象征（不可退化）候选评估。

用法：
    python tools/eval_symbols.py [版本号，默认 v95]

评估的不是「哪个节点看起来像分类特征」，而是三条能算的东西：

  ① 支内覆盖 cov  —— 该支末端里有此节点的比例。**必须 100%**。
     不到 100% 就不能进 own：own 是「属于这支 → 必须有它」的必要条件，
     漏一只，那只就再也判不回自己的支系了。

  ② 支外纯度 pur  —— 拥有此节点的末端中属于该支的比例。
     它不是门槛（own 从来不承担「有它 → 属于这支」），但纯度高的
     才能真正用来「认」，纯度低的只是「必须带着的一个条件」。

  ③ 误判风险 mis  —— 模拟把它加进 own，再对 189 条末端重跑归属反推。
     若某个支外末端恰好凑齐了新 own 的全部条件并被判进该支，就是 mis > 0。
     这一条是硬的：> 0 就不能加。

再叠一个它算不出来的维度：**不可逆性 irr**（手标，0–3）：

  3  骨骼融合 / 结构丧失（Dollo 定律的射程：愈合的骨缝不会自己拆开，
     掉光的牙不会自己长回来）
  2  发育门槛（跨过去之后身体蓝图改了，回头要重建整套支撑结构）
  1  形态比例（可逆，只是贵）
  0  体表装饰 / 行为生态（明天的化石里就可能变）

结论分档：
  A  立即可以做（cov=100%、mis=0、irr>=1）
  B  可以做，但要先决定「它算不算分类的一部分」
  C  不建议（cov<100%、mis>0，或 irr=0）
"""
import json
import os
import sys
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
V = (sys.argv[1] if len(sys.argv) > 1 else 'v102')
V = V if V.startswith('v') else 'v' + V

# ── 不可逆性手标表。没列到的节点一律按 0（行为/体表）处理。 ────────────
IRR = {
    # 3 级：骨骼融合 / 结构丧失
    '僵直尾': (3, '尾椎愈合成人字骨链，节与节之间不再有可动关节'),
    '上颌窗': (3, '头骨开窗，骨壁已按孔洞边缘重塑（恐龙头骨的"轻量化"标志之一）'),
    '三指手': (3, '外侧两指退到只剩残迹；趾数减少在羊膜类里是单向的'),
    '趾行足': (3, '跖骨直立、踝关节重构为单轴铰链，骨骼已按此负重'),
    '方颧骨接触': (3, '方骨与颧骨的骨端互锁，接触面消失后不会自己重新长出'),
    '半月腕骨': (3, '腕骨与掌骨合并成半月形滑车，骨块已经并进腕关节'),
    '尾综骨': (3, '尾椎压成一枚骨节，椎体界线消失'),
    '三趾承重': (3, '外侧两趾退到不再触地，趾列缩短是单向的'),
    '致密实心颅': (3, '颅骨气腔被骨小梁填实，腔室结构不可重建'),
    '骨盆气腔': (3, '骨盆内陷成气腔，骨壁已按腔体重塑'),
    '长骨气腔化': (3, '长骨皮质内层被吸收成气腔，皮质厚度已按此分化'),
    '无齿喙': (3, '牙齿整体丢失并覆以角质喙；鸟类的无齿是 Dollo 的经典案例'),
    '前肢退化': (3, '肱骨远端关节面消失、指骨数目减少'),
    '短尾': (3, '尾椎数从 40 节减到 20 节以下，节数不会自己长回去'),
    # 2 级：发育门槛（跨过去之后身体蓝图改了）
    '轻化颅骨': (2, '颅壁变薄、气腔扩张，结构上仍能再加固，但代价是重建整面颅壁'),
    '动力飞行': (2, '胸骨龙骨突、鸟喙骨滑车、羽毛不对称一并定型；失去飞行后结构仍在'),
    '膜翼': (2, '指间膜与加长的前肢骨共同支撑，膜可再退化，但骨骼比例已变'),
    '气囊扩张': (2, '肺与气囊系统侵入骨骼，呼吸通路已按单向气流重建'),
    '第二趾巨镰爪': (2, '第二趾伸肌与屈肌腱沟特化，趾节抬离地面'),
    '大脑化': (2, '脑腔容积扩张、脑膜血管重塑；脑容量的演化棘轮几乎不回头'),
    # 1 级：形态比例
    '短腿': (1, '股骨/胫骨比例；比例本身可逆，但它与短颅、装甲、前肢退化一起构成重装化综合征'),
    '长腿': (1, '胫骨相对股骨延长'),
    '加长小腿': (1, '胫腓骨相对延长'),
    '加长指头': (1, '指节数或单节长度增加'),
    '狭长颅': (1, '颅长宽比'),
    '短高颅': (1, '颅高长比'),
    '小头': (1, '头身比'),
    '巨型头骨': (1, '头身比'),
    '巨型前爪': (1, '爪骨长度与弯曲度'),
    '前肢延长': (1, '肱骨+尺骨相对体长'),
    '前肢强化': (1, '肌痕与骨壁厚度'),
    '颌力强化': (1, '颌骨高度与咬肌附着面'),
    '长吻多齿': (1, '齿数与吻长'),
    '圆锥齿': (1, '齿形与吻长'),
    '深切齿': (1, '齿冠锯齿深度'),
    '碎骨齿': (1, '齿冠横截面与替换率'),
    '细尖弯齿': (1, '齿冠曲率'),
    '锯齿齿': (1, '齿冠锯齿'),
    '泪骨角': (1, '泪骨角突'),
    '眶上脊': (1, '眶上骨脊'),
    '眶上角': (1, '眶上角突'),
    '角鼻': (1, '鼻骨角突'),
    '头骨加固': (1, '颅骨骨壁增厚、骨缝愈合'),
    '深颌短脸': (1, '颌骨高度与颅长比'),
    '视觉增强': (1, '眼眶朝向与巩膜环尺寸'),
    '嗅觉增强': (1, '嗅球腔与鼻道褶皱'),
    '抓握足': (1, '趾节锁死机制依赖屈肌腱沟，形态可逆'),
    # 0 级：体表装饰 / 行为生态
    '头冠': (0, '角质/骨质冠饰'),
    '羽冠': (0, '羽饰'),
    '背脊': (0, '背神经棘延长'),
    '长尾饰羽': (0, '羽饰'),
    '尾羽扇': (0, '羽饰排布'),
    '不对称尾羽': (0, '羽轴弯度'),
    '皮肤色素': (0, '色素细胞'),
    '皮内成骨': (0, '真皮骨板；装甲在多个支系里反复出现与消失'),
    '绒羽': (0, '羽毛；大型兽脚类是否保有仍有争议，且可失去'),
    '飞羽': (0, '飞羽；失去飞行的支系仍保留，但作为「曾跨过门槛」的标记一直沿用'),
    '半翼': (0, '前肢外侧的羽面'),
    '后足翼羽': (0, '后肢羽面'),
    '四足弹射': (0, '起飞方式'),
    '开颌斩击': (0, '取食动作'),
    '食虫专精': (0, '取食对象'),
    '伏击猎手': (0, '捕猎策略'),
    '树栖': (0, '栖息介质'),
}

# 冗余：用户集合与已是他支 own 的节点完全相同（或已被后者当前置），
# 单独设 own 只是把同一件事说两遍。
REDUNDANT = {
    '短尾': '尾综骨的前置，两者用户集合逐只相同——尾综骨不可退时短尾也一起退不掉',
}


def load():
    nodes = json.load(open(os.path.join(DATA, 'nodes_%s.json' % V), encoding='utf-8'))['nodes']
    routes = json.load(open(os.path.join(DATA, 'theropod_routes_%s.json' % V), encoding='utf-8'))
    return {n['id']: n for n in nodes}, routes['species'], routes['cladeTree']


def chain(ct, c):
    out = []
    while c:
        out.append(c)
        c = ct[c].get('parent')
    return out


def main():
    BY, SP, CT = load()
    mem = {c: {s['name'] for s in SP if c in chain(CT, s['clade'])} for c in CT}
    have = collections.defaultdict(set)
    for s in SP:
        for x in set(s['owned']):
            have[x].add(s['name'])
    owns = {x: k for k in CT for x in CT[k]['own']}

    # ── 候选池：所有非体重档、非 own 的节点 ─────────────────────────
    # 体型档的判据是 `massStep`（v2026.55 起 `axis:'mass'` 已从数据里删掉）。
    # 只认 `massStep`，不要回头去读轴名字段——那个字段没有任何运行期消费方。
    cand = []
    for x, hs in have.items():
        n = BY.get(x)
        if n is None or 'massStep' in n or x in owns:
            continue
        best = None
        for c, ms in mem.items():
            if not ms:
                continue
            cov = len(hs & ms) / len(ms)
            if cov >= 0.999:
                pur = len(hs & ms) / len(hs)
                # 同一节点可能在多条支系上都 100%（短尾 在会鸟类、孔子鸟科、反鸟类…
                # 全都满）。取**纯度最高**的那条：它才是这个特征真正的归属，
                # 纯度低的那些只是「子支恰好也全有」。
                if best is None or pur > best[1] or (pur == best[1] and len(ms) > best[2]):
                    best = (c, pur, len(ms), cov)
        if best:
            cand.append((x, best[0], best[1], best[2], n))

    # ── dry-run：模拟加 own，看两个方向会不会出问题 ──────────────────
    # 引擎里有两把不同的尺子，必须分开模拟：
    #   ① satisfies —— 「本支定义集全买到」：给定 clade，它自己与所有祖先的 own
    #      是否都在 owned 里。这是 189 条路线的硬校验，own 加错就整支漏判。
    #   ② best_clade —— 前端显示的分类：取「own 全齐」的最深支系。
    #      own 加错会让支外个体被显示成这支。
    def satisfies(owned, clade, ct):
        for a in chain(ct, clade):
            if not set(ct[a]['own']) <= owned:
                return False
        return True

    def best_clade(owned, ct):
        best = None
        for c in ct:
            if ct[c]['own'] and set(ct[c]['own']) <= owned:
                if best is None or len(chain(ct, c)) > len(chain(ct, best)):
                    best = c
        return best

    def clone():
        return {k: {'parent': v.get('parent'), 'own': list(v['own'])} for k, v in CT.items()}

    base_best = {s['name']: best_clade(set(s['owned']), CT) for s in SP}

    def dry(x, c):
        ct2 = clone()
        ct2[c]['own'].append(x)
        lost = [s['name'] for s in SP
                if s['clade'] == c and not satisfies(set(s['owned']), s['clade'], ct2)]
        mis = []
        for s in SP:
            got = best_clade(set(s['owned']), ct2)
            # 只有「加之前不是 c、加之后变成 c」才算这个 own 造成的误判
            if got == c and base_best[s['name']] != c and c not in chain(CT, s['clade']):
                mis.append(s['name'])
        return mis, lost

    # ── 打印 ────────────────────────────────────────────────────────
    print('=' * 104)
    print('分类象征候选评估（数据 %s）' % V)
    print('=' * 104)
    hdr = '%-11s %-12s %6s %6s %4s %4s  %-6s %s' % (
        '节点', '支系', '支内', '纯度', 'irr', 'mis', '档', '不可逆性依据')
    print(hdr)
    print('-' * 104)

    rows = []
    for x, c, pur, sz, n in cand:
        irr, why = IRR.get(x, (0, ''))
        mis, lost = dry(x, c)
        red = REDUNDANT.get(x)
        # 分档
        if red or mis or lost:
            grade = 'C'
        elif irr >= 2:
            grade = 'A'
        elif irr == 1 and pur >= 0.9:
            grade = 'A'
        elif irr == 1:
            grade = 'B'
        else:
            grade = 'C'
        if red:
            why = red
        rows.append((grade, x, c, sz, pur, irr, len(mis), why, mis, lost))

    for g in ('A', 'B', 'C'):
        for grade, x, c, sz, pur, irr, nm, why, bad, lost in sorted(
                [r for r in rows if r[0] == g], key=lambda r: (-r[5], -r[4], -r[3])):
            print('%-11s %-12s %5.0f%% %5.0f%% %4d %4d  %-6s %s'
                  % (x, '%s(%d)' % (c, sz), 100.0, pur * 100, irr, nm,
                     g, why[:44]))
            if bad:
                print('        ✗ 会误判：%s' % bad[:4])
            if lost:
                print('        ✗ 会漏判自己的成员：%s' % lost[:4])

    # ── 空 own 的支系：为什么填不上 ────────────────────────────────
    print()
    print('=' * 104)
    print('own 为空的支系：它们的共有衍征去哪儿了')
    print('=' * 104)
    empty = [c for c in CT if not CT[c]['own'] and mem[c]]
    for c in sorted(empty, key=lambda x: -len(mem[x])):
        ms = mem[c]
        cnt = collections.Counter()
        for s in SP:
            if s['name'] in ms:
                cnt.update(set(s['owned']))
        full = [x for x, v in cnt.items() if v == len(ms) and x not in owns]
        # 该支 100% 覆盖但已被更上游支系占为 own 的
        eaten = [x for x, v in cnt.items() if v == len(ms) and x in owns]
        print('  %-12s %3d 只  可用的自有特征：%s'
              % (c, len(ms), ('、'.join(full) if full else '无')))
        if eaten:
            print('               全共有但已归上游：%s'
                  % '、'.join('%s(%s)' % (x, owns[x]) for x in eaten[:8]))
    with_own_feat = 0
    for c in empty:
        cnt = collections.Counter()
        for s in SP:
            if s['name'] in mem[c]:
                cnt.update(set(s['owned']))
        if any(v == len(mem[c]) and x not in owns for x, v in cnt.items()):
            with_own_feat += 1
    print()
    print('净结论：%d 个空 own 支系里，只有 %d 个存在「自有且未被上游占用」的全共有特征。'
          % (len(empty), with_own_feat))
    return rows


if __name__ == '__main__':
    main()
