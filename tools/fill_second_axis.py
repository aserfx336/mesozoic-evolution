# -*- coding: utf-8 -*-
"""给顶格节点补语义第二轴（v2026.76）。默认出表，--apply 写回。

每个顶格节点已吃满单轴上限，缺的价值由「语义相邻的第二轴」补：
候选按该节点的解剖/行为角色排好，按缺口精确算量（m = ΔV / 单价），不拍数。
"""
import json, re, sys, shutil

P_NODE = 'data/nodes_v103.json'
P = {'forage': .071, 'sense': .070, 'jaw': .054, 'weapon': .027, 'reach': .022,
     'loco': .096, 'resist': .100, 'width': .250, 'temp': .090,
     'aqua': .134, 'arbor': .125, 'glide': .107, 'fossor': .054, 'noct': .050,
     'r': .100, 'know': .050, 'metab': -.537, 'risk': -.294, 'showBone': .19, 'showFeather': .19}
CAP = {'forage': .35, 'jaw': .45, 'weapon': .60, 'reach': .45, 'sense': .50, 'loco': .25,
       'resist': .35, 'width': .30, 'aqua': .40, 'arbor': .40, 'glide': .30, 'fossor': .40,
       'noct': .40, 'r': .12, 'showBone': .12, 'showFeather': .12, 'temp': .22, 'risk': .04, 'metab': .04}
E0 = 0.15

# 每条候选都写清为什么是「这个节点的第二面」
CAND = {
 '三指手':      [('arbor', +1), ('forage', +1)],      # 能抓握＝上得了树
 '三趾承重':     [('metab', -1), ('resist', +1)],      # 承重步态省力
 '颌力强化':     [('weapon', +1), ('resist', +1)],     # 咬合力本身也是武器
 '加长小腿':     [('metab', -1), ('reach', +1)],       # 长小腿＝省力的杠杆
 '第二趾巨镰爪':  [('loco', +1), ('arbor', +1)],        # 镰爪在脚上：蹬地、攀爬，不是前肢够取
 '绒羽':        [('metab', -1), ('resist', +1)],       # 保温＝少烧代谢
 '前肢延长':     [('weapon', +1), ('arbor', +1)],      # 够得远才谈得上抓
 '加长指头':     [('weapon', +1), ('arbor', +1)],
 '散热调节':     [('metab', -1), ('resist', +1)],
 '求偶展示':     [('showFeather', +1), ('risk', -1)],
 '狭长颅':       [('reach', +1), ('jaw', +1)],         # 长吻＝够得远
 '长尾饰羽':     [('glide', +1), ('arbor', +1)],       # 长尾是滑翔面
 '长腿':        [('metab', -1), ('reach', +1)],
 '前肢强化':     [('reach', +1), ('resist', +1)],       # 前肢更强＝抓得更远，不是咬得更狠
 '虹彩羽色':     [('showBone', +1), ('risk', -1)],
 '巨型头骨':     [('weapon', +1), ('resist', +1)],
 '背脊':        [('resist', +1), ('showBone', +1)],
 '食虫专精':     [('sense', +1), ('width', +1)],
 '孵卵行为':     [('forage', +1), ('risk', -1)],
 '掘穴':        [('resist', +1), ('fossor', +1)],
 '尾羽扇':       [('glide', +1), ('arbor', +1)],
 '开颌斩击':     [('resist', +1), ('reach', +1)],       # 它的咬合是「弱颌大张口」，不能再补 jaw
 '昼夜活动':     [('forage', +1), ('risk', -1)],
 '头冠':        [('resist', +1)],                       # 骨质穹顶是护具；不是兵器（它靠的是共鸣）
 '泪骨角':       [('weapon', +1), ('resist', +1)],
 '眶上脊':       [('weapon', +1), ('resist', +1)],
 '眶上角':       [('resist', +1), ('temp', +1)],
 '羽冠':        [('temp', +1), ('risk', -1)],
 '角鼻':        [('weapon', +1), ('resist', +1)],       # 鼻角是兵器，不是咬合力
 '对握三指':     [('arbor', +1), ('sense', +1)],
}


def axes_of(eff):
    o = {}
    for m in re.finditer(r'(?:^|[;\s])([A-Za-z0-9_]+)\s*([+-])\s*([\d.]+)', eff or ''):
        o[m.group(1)] = o.get(m.group(1), 0) + float(m.group(3)) * (1 if m.group(2) == '+' else -1)
    return o


def val(a):
    return sum(x / 0.01 * P.get(k, 0) for k, x in a.items())


def main():
    d = json.load(open(P_NODE, encoding='utf-8'))
    # 目标价 = 基础价 10 + d（d 按下游数），不是「现在这个价」
    import collections
    kids = collections.defaultdict(list)
    for n in d['nodes']:
        for x in (n.get('prev') or []) + (n.get('prevOne') or []): kids[x].append(n['id'])
    rows = []
    for n in d['nodes']:
        if n['id'] not in CAND: continue
        a = axes_of(n['eff'])
        prev = len(n.get('prev') or [])
        nd = len(kids[n['id']])
        dl = 2 if nd >= 3 else (1 if (nd > 0 or prev) else 0)
        want = 10 + dl
        vt = want * E0 * (1.0837 ** prev)
        need = vt - val(a)
        added = []
        if need > 0.01:
            for k, sign in CAND[n['id']]:
                unit = P[k] / 0.01            # 每 1.0 轴值值多少 EP
                room = CAP.get(k, 0.4) - abs(a.get(k, 0))
                if room <= 0.005: continue
                m = min(need / abs(unit), room)
                m = round(m, 2)
                if m < 0.01: continue
                a[k] = a.get(k, 0) + sign * m
                added.append(f'{k}{"+" if sign > 0 else "-"}{m:.2f}')
                need = vt - val(a)
                if need <= 0.01: break
        eff = ';'.join(f'{k}{"+" if v > 0 else "-"}{abs(v):.2f}' for k, v in a.items() if abs(v) >= 0.005)
        v2 = val(a)
        price = max(5, min(want, round(v2 / E0 / (1.0837 ** prev))))
        rows.append((n['id'], n['cost'], price, round(vt, 2), round(v2, 2), ' '.join(added), eff, want))

    for r in rows:
        print(f'{r[0]:10s}{r[1]:3d}→{r[2]:3d}EP (want {r[7]})  目标{r[3]:5.2f}/实际{r[4]:5.2f}  +{r[5]:24s} {r[6]}')
    if '--apply' in sys.argv:
        shutil.copy(P_NODE, 'data/_bak_nodes_before_2nd.json')
        N = {x['id']: x for x in d['nodes']}
        for nid, oc, pc, vt, v2, added, eff, want in rows:
            N[nid]['eff'] = eff
            N[nid]['cost'] = pc
        open(P_NODE, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
        print('\n已写回；备份 data/_bak_nodes_before_2nd.json')


main()
