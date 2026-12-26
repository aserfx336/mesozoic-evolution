# -*- coding: utf-8 -*-
"""新闻文案池结构自检。

改完 `docs/新闻文案池.xlsx` 跑一下：py -3 tools/check_news_dups.py

硬校验（任何一条不过就返回非零）：
  1. 编号      —— 必填、不重复。
  2. 文案      —— 非空、首尾无空白、全文不重复。
  3. 时期/年代 —— 时期属于 三叠纪/侏罗纪/白垩纪/通用；起始 Ma 必须大于结束 Ma。
  4. 触发条件  —— 只能留空或用本文件登记过的写法，多个用空格分隔。
  5. 权重      —— 本版全部为 0.10。

重复短语（同一段 N 字出现在不同编号里）只打印提示，不挡构建；作者会刻意复用
同一物种或固定说法。
"""
import argparse
import os
import sys
from collections import defaultdict

try:
    import openpyxl
except ImportError:
    sys.exit('缺少 openpyxl。装一下：py -3 -m pip install openpyxl')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, 'docs', '新闻文案池.xlsx')
PERIODS = {'三叠纪', '侏罗纪', '白垩纪', '通用'}
TRIGS = {'arid_*', 'salt_apt', 'sea_*', 'anox_*', 'vol_*', 'fire_o2', 'imp_manic'}
WEIGHT = 0.10
NEED = ['编号', '时期', '起始Ma', '结束Ma', '类群', '播报文案', '触发条件', '权重']


def load():
    if not os.path.exists(BOOK):
        sys.exit('找不到 %s' % BOOK)
    wb = openpyxl.load_workbook(BOOK, data_only=True)
    if '新闻文案池' not in wb.sheetnames:
        sys.exit('工作簿里没有「新闻文案池」这张表')
    ws = wb['新闻文案池']
    head = [c.value for c in ws[1]]
    idx = {h: i for i, h in enumerate(head) if h is not None}
    missing = [h for h in NEED if h not in idx]
    if missing:
        sys.exit('表头缺列：' + '、'.join(missing))

    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r or not r[idx['编号']]:
            continue
        rows.append({h: r[idx[h]] if idx[h] < len(r) else None for h in NEED})
    return rows


def check(rows, window):
    errs, warns = [], []
    ids = [str(r['编号']).strip() for r in rows]
    if len(ids) != len(set(ids)):
        errs.append(('编号', '编号重复', ''))

    texts = defaultdict(list)
    for r in rows:
        k = str(r['编号']).strip()
        text = str(r['播报文案'] or '')
        if not text.strip():
            errs.append((k, '文案为空', ''))
        if text != text.strip():
            errs.append((k, '首尾有空白', repr(text[:20])))
        texts[text].append(k)

        per = str(r['时期'] or '').strip()
        if per not in PERIODS:
            errs.append((k, '时期「%s」不认识' % per, ''))
        try:
            ma0, ma1 = float(r['起始Ma']), float(r['结束Ma'])
            if ma0 <= ma1:
                errs.append((k, '时间跨度反了 %.1f–%.1f' % (ma0, ma1), ''))
        except (TypeError, ValueError):
            errs.append((k, '时间不是数字', ''))

        trig = str(r['触发条件'] or '').strip()
        if trig:
            for part in trig.split():
                if part not in TRIGS:
                    errs.append((k, '触发条件「%s」没登记' % part, ''))
        try:
            got = float(r['权重'])
            if abs(got - WEIGHT) > 1e-6:
                errs.append((k, '权重 %s，应为 %.2f' % (r['权重'], WEIGHT), ''))
        except (TypeError, ValueError):
            errs.append((k, '权重不是数字', ''))

    for text, who in texts.items():
        if text.strip() and len(who) > 1:
            errs.append(('、'.join(who), '全文重复', text[:40]))

    seen = defaultdict(set)
    for r in rows:
        text = str(r['播报文案'] or '')
        for i in range(len(text) - window + 1):
            seen[text[i:i + window]].add(str(r['编号']).strip())
    for frag, who in seen.items():
        if len(who) > 1:
            warns.append('重复短语「%s」：%s' % (frag, '、'.join(sorted(who))))
    return errs, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--window', type=int, default=10)
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args()

    rows = load()
    errs, warns = check(rows, a.window)

    print('条数 %d' % len(rows))
    from collections import Counter
    print('时期 ' + '  '.join('%s %d' % (k, v)
          for k, v in Counter(str(r['时期']).strip() for r in rows).most_common()))
    print('类群 %d 种' % len(set(str(r['类群']).strip() for r in rows)))
    if warns and not a.quiet:
        print('提示 %d 条（不挡构建）' % len(warns))
        for w in warns[:20]:
            print('  ' + w)

    if not errs:
        print('全部通过')
        return 0

    print('问题 %d 条' % len(errs))
    if not a.quiet:
        for k, why, sample in errs:
            print('  %-10s %-24s %s' % (k, why, sample))
    return 1


if __name__ == '__main__':
    sys.exit(main())
