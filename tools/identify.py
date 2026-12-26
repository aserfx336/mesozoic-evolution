#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""演化树判定：玩家点了哪些节点 → 属于哪一类 + 最接近哪个现实物种。

用法：
    python tools/identify.py            # 自检：189 个物种互相匹配
    python tools/identify.py 名字       # 查一个物种的判定结果

算法两部分，分开说：

一、**分类**用「祖先链投票」，不用 `bestClade` 的 own 判据。

   own 只有 53 条记录，覆盖 34 条支系，还有 17 条支系是空的——
   副鸟类、彭纳盗龙类、鸟兽脚类这些大支系一个 own 都没有（v2.96 的评估查过：
   它们的共有衍征早被祖先支系占掉了）。拿 own 判，这 17 支永远判不出来。

   所以改成：让最像的物种替玩家投票。每个物种把自己的整条祖先链投一遍，
   票重 = 它与玩家的相似度。然后取「得票过半且最深」的那一支。

   玩家的特征像鸟翼类时，相似度会集中散在鸟翼类、驰龙科、擅攀鸟龙科三支上：
   副鸟类（三者的公共祖先）拿到 100% 的票，鸟翼类只有三成——判出副鸟类。
   这正是 own 判据给不出的答案。

二、**物种**用「IDF 加权 Dice」，不用朴素 Jaccard。

   189 个物种里有 4 个节点是所有兽脚类共有的（僵直尾/趾行足/锯齿齿/上颌窗），
   它们对区分度贡献为零；而 `长吻锥齿` 只有 4 只、`后足翼羽` 只有 8 只，
   一个就顶十个共有特征。所以按 `w = ln((N+1)/(df+1)) + 1` 加权：
   df=189 → 1.0，df=4 → 4.6，df=1 → 5.6。

   度量用 Dice 而不是 Jaccard：玩家常常多买几个节点（加个皮肤色素、
   换个体重档），Jaccard 对「并集变大」惩罚过重，Dice 温和得多。

   体重**不进主分**，只做并列时的排序——因为 189 只里有 28 组节点集完全相同
   （阿贝力龙科 6 只的节点集一模一样），这时体重是唯一能分开它们的量，
   但它不该影响「是不是这个物种」的判断。
"""
import json
import math
import os
import sys
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
V = (sys.argv[2] if len(sys.argv) > 2 else 'v103')
V = V if V.startswith('v') else 'v' + V


def load():
    routes = json.load(open(os.path.join(DATA, 'theropod_routes_%s.json' % V), encoding='utf-8'))
    nodes = json.load(open(os.path.join(DATA, 'nodes_%s.json' % V), encoding='utf-8'))['nodes']
    return {n['id']: n for n in nodes}, routes['species'], routes['cladeTree']


class Model:
    def __init__(self, BY, SP, CT):
        self.BY, self.SP, self.CT = BY, SP, CT
        self.S = {s['name']: set(s['owned']) for s in SP}
        self.n = len(SP)
        # 文档频率 → IDF 权重
        df = collections.Counter()
        for v in self.S.values():
            df.update(v)
        self.df = df
        # 不加 +1 那个平滑项：加了之后每个节点至少算 1 分，于是「只点了
        # 4 个共有节点」也能凑出分数，再把节点集最小的物种推成第一名。
        self.w = {x: math.log((self.n + 1) / (c + 1)) for x, c in df.items()}
        self.wsum = {k: sum(self.w.get(x, 1.0) for x in v) for k, v in self.S.items()}

    def chain(self, c):
        out = []
        while c:
            out.append(c)
            c = self.CT[c].get('parent')
        return out

    def dice(self, owned):
        """与每个物种的 IDF 加权 Dice。分母只算一次，189 次内积。"""
        ws = sum(self.w.get(x, 1.0) for x in owned)
        out = {}
        for s in self.SP:
            inter = sum(self.w.get(x, 1.0) for x in (owned & self.S[s['name']]))
            den = ws + self.wsum[s['name']]
            out[s['name']] = (2.0 * inter / den) if den else 0.0
        return out

    def species(self, owned, mass=None, top=5):
        d = self.dice(owned)
        # 先按形态分排序；并列时（同分到 1e-9）按体重差排
        def key(nm):
            sp = next(s for s in self.SP if s['name'] == nm)
            gap = abs(math.log(mass / sp['real'])) if (mass and sp['real']) else 0.0
            return (-round(d[nm], 9), gap)
        order = sorted(d, key=key)
        return [(nm, d[nm]) for nm in order[:top]], d

    def classify(self, owned, mass=None):
        """完整判定：分类 + 并列候选 + 最接近的现实物种。

        返回的 `alt` 是「分数咬得很紧的另一个子支」。它存在的时候要显示出来——
        蜥状龙（原角鼻龙类）和左龙（基干虚骨龙类）的节点集**逐字节相同**，
        两条路线的 owned 集合一模一样，再好的算法也分不开。
        与其硬猜一个，不如说「原角鼻龙类 / 基干虚骨龙类 无法区分」。
        """
        d = self.dice(owned)
        by = {s['name']: s for s in self.SP}
        fam = collections.defaultdict(list)
        for c in self.CT:
            p = self.CT[c].get('parent')
            if p:
                fam[p].append(c)
        mem = {c: [s['name'] for s in self.SP if c in self.chain(s['clade'])] for c in self.CT}

        cur, alt = '宽阔兽脚类', None
        while True:
            kids = [k for k in fam.get(cur, []) if mem[k]]
            if not kids:
                break
            sc = {}
            for k in kids:
                v = sorted((d[n] for n in mem[k]), reverse=True)
                sc[k] = v[0] * 0.7 + (v[1] if len(v) > 1 else v[0]) * 0.3
            direct = set(mem[cur]) - {n for k in kids for n in mem[k]}
            dsc = max((d[n] for n in direct), default=0.0)
            order = sorted(sc, key=sc.get, reverse=True)
            best = order[0]
            runner = sc[order[1]] if len(order) > 1 else 0.0
            if sc[best] < 0.25 or sc[best] <= dsc + 0.02:
                break
            if sc[best] - runner < 0.02:
                alt = order[1]          # 两支分不出：记下来，别硬猜
                break
            if sc[best] - runner < 0.06:
                alt = order[1]          # 赢是赢了，但赢得不干净，也报出来
            else:
                alt = None
            cur = best

        # 物种：同分歧的算一组，组内按体重差排
        rank = sorted(d, key=lambda n: (-round(d[n], 9), self._gap(n, mass)))
        top = rank[0]
        score = round(d[top], 9)
        tied = [n for n in rank if round(d[n], 9) == score]
        second = [(n, d[n]) for n in rank if n not in tied][:3]

        return {
            'clade': cur,
            'path': self.path(cur),
            'alt': alt,
            'altPath': self.path(alt) if alt else None,
            'top': top,
            'tied': tied,
            'second': second,
            'conf': round(score, 3),
        }

    def _gap(self, name, mass):
        sp = next(s for s in self.SP if s['name'] == name)
        if not mass or not sp['real']:
            return 0.0
        return abs(math.log(mass / sp['real']))

    def own_clade(self, owned):
        """满足「定义特征全齐」的最深支系。没有就返回 None。

        这是**确定**的一侧：own 是必要条件，买了就成立、没买就落空，
        不依赖任何相似度。缺点是覆盖不全——17 条支系的 own 是空的
        （副鸟类、彭纳盗龙类、鸟兽脚类…），这些永远判不出来。
        """
        best, bd = None, -1
        for c, v in self.CT.items():
            own = v.get('own') or []
            if not own or not set(own) <= owned:
                continue
            if len(self.chain(c)) > bd:
                best, bd = c, len(self.chain(c))
        return best

    def clade(self, owned, d=None):
        """层级式判定：从根往下走，每一层只问「这几个子支里谁最像」。

        **为什么不能用 own**（这一条试过，错得最厉害）：
        own 是「共有」不是「独有」。`前肢退化` 同时是阿贝力龙科和暴龙科的 own，
        `长腿` 同时是似鸟龙类和伶盗龙亚科的 own。只要取「满足的最深支系」，
        霸王龙（有长腿）就会判成伶盗龙亚科，镰刀龙（有无齿喙）判成孔子鸟科——
        我跑了一遍，78 只跑到完全不相干的支系去了。own 只能用来做「身份/退化」，
        不能用来做分类。

        **为什么不能用全局打分**（也试过）：
        让每个支系跟「支外最高」比，小盗龙亚科就吃亏——它 7 只的节点集互相差得远
        （后足翼羽之外各不相同），支内平均压不过支外某个碰巧更像的窃蛋龙类。
        结果是 28 只浅判。

        **层级式为什么对**：分类本来就是层级的。小盗龙亚科不需要赢过窃蛋龙类，
        它只需要在「驰龙科的孩子」里排第一。跨支系比较是不该发生的。

        每一层用 `top1 × 0.7 + top2 × 0.3`：top1 决定方向，top2 防止
        某只孤例（一个只有 1 只的支系）靠偶然的高分把整条路带偏。
        """
        if d is None:
            d = self.dice(owned)
        by = {s['name']: s for s in self.SP}
        fam = collections.defaultdict(list)
        for c in self.CT:
            p = self.CT[c].get('parent')
            if p:
                fam[p].append(c)
        mem = {c: [s['name'] for s in self.SP if c in self.chain(s['clade'])] for c in self.CT}

        cur = '宽阔兽脚类'
        while True:
            kids = [k for k in fam.get(cur, []) if mem[k]]
            if not kids:
                return cur
            sc = {}
            for k in kids:
                v = sorted((d[n] for n in mem[k]), reverse=True)
                sc[k] = v[0] * 0.7 + (v[1] if len(v) > 1 else v[0]) * 0.3
            # 停在本层的条件：
            #   ① cur 自己的直系成员比所有子支都像 → 它是本层的「直属」
            #   ② 子支之间分不出高下（差 < 0.02）→ 退一层，别硬猜
            #   ③ 谁都不像（< 0.25）→ 停
            direct = set(mem[cur]) - {n for k in kids for n in mem[k]}
            dsc = max((d[n] for n in direct), default=0.0)
            order = sorted(sc, key=sc.get, reverse=True)
            best = order[0]
            runner = sc[order[1]] if len(order) > 1 else 0.0
            if sc[best] < 0.25 or sc[best] <= dsc + 0.02:
                return cur
            if sc[best] - runner < 0.02:
                # 两个子支一样像——比如 蜥状龙（原角鼻龙类）与 基干虚骨龙类
                # 的节点集几乎重合，硬判会把它判到隔壁去。退回上一层更诚实。
                return cur
            cur = best

    def sim_clade(self, owned, d=None):
        """从最深往下试，第一个「支内明显强于支外」的支系就是答案。

        三个失败的方案，记在这里免得以后重走：

        ① **祖先链投票**（每个物种把整条链投一遍，票重 = 相似度）。
           票是绝对量，大支系天然赢：角鼻龙类 20 只即使每只 0.9，
           也压不过虚骨龙类 130 只各 0.2。柏柏尔龙被判成鸟兽脚类。

        ② **加权 LCA**（从最近邻开始逐个收，取公共祖先）。
           LCA 只能变浅不能变深——top-5 里混进一只远亲，公共祖先立刻退到
           虚骨龙类，后面再来的近亲也救不回来。第一版 125 只判得过浅。

        ③ **支内平均相似度**。1 只匹配 0.9、19 只匹配 0.1 的支系平均 0.14，
           会输给一个平庸但均匀的大支系——等于惩罚稀有。

        现在这条：对每个支系算「支内最高的 3 只的平均」对「支外最高的 1 只」。
        支内取平均是为了抗单点噪声，取 3 只封顶是为了不让大支系用数量取胜；
        支外取最高是因为只要有一只外人在外面比里面还像，这个支系就不是答案。
        再要求显著领先（0.04）与绝对下限（0.30），免得靠 1 只孤例过拟合。
        """
        if d is None:
            d = self.dice(owned)
        by = {s['name']: s for s in self.SP}
        for c in sorted(self.CT, key=lambda x: -len(self.chain(x))):
            mem = [s['name'] for s in self.SP if c in self.chain(s['clade'])]
            if not mem:
                continue
            ins = sorted((d[n] for n in mem), reverse=True)[:3]
            inside = sum(ins) / len(ins)
            outside = max((d[n] for n in by if c not in self.chain(by[n]['clade'])), default=0.0)
            if inside >= 0.30 and inside - outside >= 0.04:
                return c
        return '宽阔兽脚类'

    def _lca(self, a, b):
        ca, cb = self.chain(a), self.chain(b)
        sb = set(cb)
        for x in ca:            # ca 由深到浅，第一个出现在 b 链上的就是公共祖先
            if x in sb:
                return x
        return ca[-1]

    def path(self, c):
        return list(reversed(self.chain(c)))


def main():
    BY, SP, CT = load()
    M = Model(BY, SP, CT)

    if len(sys.argv) > 1 and sys.argv[1] != 'self':
        nm = sys.argv[1]
        sp = next((s for s in SP if s['name'] == nm), None)
        if not sp:
            print('没有这个物种：', nm)
            return
        rank, d = M.species(set(sp['owned']), sp['real'])
        cl = M.clade(set(sp['owned']), d)
        print('%s（%s，%g kg）' % (sp['name'], sp['clade'], sp['real']))
        print('  分类 →', ' → '.join(M.path(cl)))
        print('  最像 →', ' · '.join('%s %.3f' % (n, v) for n, v in rank))
        return

    # ── 自检：每个物种用自己刚才那套节点去匹配，能不能认回自己 ──────
    print('=' * 88)
    print('自检：189 个物种用各自的节点集互查（数据 %s）' % V)
    print('=' * 88)

    hit1 = hit3 = tie_hit = 0
    bad = []
    clade_ok = 0
    clade_bad = []
    for sp in SP:
        owned = set(sp['owned'])
        rank, d = M.species(owned, sp['real'], top=8)
        top_score = round(rank[0][1], 9)
        # 同分歧：所有与第一名同分（节点集相同）的物种
        tied = [n for n, v in rank if round(v, 9) == top_score]
        names = [n for n, _ in rank]
        if sp['name'] == names[0]:
            hit1 += 1
        if sp['name'] in names[:3]:
            hit3 += 1
        if sp['name'] in tied:
            tie_hit += 1
        else:
            bad.append((sp['name'], names[:3], round(rank[0][1], 3)))

        cl = M.clade(owned, d)
        # 判定结果应当落在该物种的真实支系的祖先链上
        if cl in M.chain(sp['clade']):
            clade_ok += 1
        else:
            clade_bad.append((sp['name'], sp['clade'], cl, ' → '.join(M.path(cl))))

    n = len(SP)
    print('第一名命中    %3d / %d  (%.1f%%)' % (hit1, n, 100 * hit1 / n))
    print('前三名命中    %3d / %d  (%.1f%%)' % (hit3, n, 100 * hit3 / n))
    print('落在同分歧里  %3d / %d  (%.1f%%)  ← 节点集相同的物种本就不可能再区分' % (tie_hit, n, 100 * tie_hit / n))
    print('分类落在自己的祖先链上  %3d / %d  (%.1f%%)' % (clade_ok, n, 100 * clade_ok / n))
    if bad:
        print('\n✗ 连同分歧都没进（算法问题）：')
        for x in bad[:10]:
            print('   ', x)
    if clade_bad:
        print('\n✗ 分类判到了别的支系：')
        for x in clade_bad[:10]:
            print('   ', x)
    if not bad and not clade_bad:
        print('\n全部通过。')

    # 分类的粒度：判出来的分布
    dist = collections.Counter()
    for sp in SP:
        cl = M.clade(set(sp['owned']))
        dist[cl] += 1
    print('\n判出的支系分布（%d 个不同答案）：' % len(dist))
    for c, v in dist.most_common():
        print('  %-14s %3d 只' % (c, v))


if __name__ == '__main__':
    main()
