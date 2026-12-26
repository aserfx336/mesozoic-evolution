# -*- coding: utf-8 -*-
"""审计：带 effByMass / effByNode 的节点，分段里是否漏掉了基础 eff 的轴。

**v2026.117 起这个脚本只作历史审计**：effOf 已经不再读分段（分档求值删除），
分段漏轴不会造成任何实际损失。留着它是因为「分段里写了什么」仍是重做数值时的参考。


`effOf` 优先用分段，所以**基础 eff 里写了、分段里没写的轴 = 静默失效**。
2026-11-23 靠这个查出：20 个分段节点的 `metab` 全部没生效（卡片写着「代谢支出 +3%」，
实际一分没扣），Σmetab 少算 +0.65（是全量 1.11 的六成）。

现在 `effOf` 用 `withBaseMetab()` 自动补齐 `metab`，所以 `metab` 那条已经不会造成
真实损失——但**仍然列出来**，因为它是「写的人以为生效了」的证据；其余轴（risk /
fossor / showBone / glide…）有些是**故意**随变体改的，需要人判断。

用法：py -3.12 tools/check_seg_axes.py
返回码：恒为 0（这是审计报告，不是闸门）——下面 `KNOWN` 里的是已确认刻意的变体差异。
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ax(eff):
    d = {}
    for k, s, v in re.findall(r'([A-Za-z0-9_]+)\s*([+-])\s*([\d.]+)', eff or ''):
        d[k] = d.get(k, 0) + (1 if s == '+' else -1) * float(v)
    return d


# 已确认是「随变体改」而不是漏写的：
#   求偶展示 的飞羽/半翼档把 showBone 换成了 showFeather（展示方式变了）
#   巨型前爪 的组合档是抓/掏形态，不挖土，没有 fossor
#   背脊     的半水生档把 loco 换成了 aqua（帆当推进面用）
#   膜翼     的拍翼/大型膜档改了 risk 的配比
KNOWN = {'求偶展示', '巨型前爪', '背脊', '膜翼'}


def main():
    ns = json.load(io.open(os.path.join(ROOT, 'data', 'nodes_v103.json'), encoding='utf-8'))['nodes']
    hard = []
    soft = []
    for n in ns:
        base = ax(n.get('eff'))
        if not base:
            continue
        segs = [('mass<=%s' % s.get('max'), s.get('eff')) for s in (n.get('effByMass') or [])]
        segs += [('need=%s' % (s.get('need') or []), s.get('eff')) for s in (n.get('effByNode') or [])]
        for tag, e in segs:
            if not e:
                continue
            a = ax(e)
            miss = [k for k in base if k not in a]
            if not miss:
                continue
            row = (n['id'], tag, e, miss)
            if set(miss) <= {'metab'}:
                soft.append(row)
            else:
                hard.append(row)

    print('分段漏 metab（已由 withBaseMetab 自动补齐，不造成实际损失）：%d 处' % len(soft))
    for nid, tag, e, miss in soft:
        print('  %-8s %-22s %s' % (nid, tag, e))

    unknown = [r for r in hard if r[0] not in KNOWN]
    print('\n分段漏**其它轴**：%d 处，其中 %d 处是已知刻意的变体差异（%s）'
          % (len(hard), len(hard) - len(unknown), '/'.join(sorted(KNOWN))))
    for nid, tag, e, miss in hard:
        print('  %-8s %-22s %-46s 缺 %-14s %s'
              % (nid, tag, e, ','.join(miss), '（已知）' if nid in KNOWN else '← 需要确认'))
    if unknown:
        print('\n有 %d 处未确认，逐条判断是「变体差异」还是「漏写」。' % len(unknown))
    return 0


if __name__ == '__main__':
    sys.exit(main())
