# -*- coding: utf-8 -*-
"""把 docs/新闻文案池.xlsx 转成 game/data/news.js。

xlsx 是**唯一权威**：改文案改表，别直接改 news.js。
每次改完表跑：py tools/build_news.py

字段：
  id   编号
  p    时期（三叠纪 / 侏罗纪 / 白垩纪 / 通用）
  a,b  起止 Ma（a > b）
  g    类群
  w    权重（本版统一 0.10）
  t    播报文案
  trig 触发条件（空 = 常驻）
"""
import json
import os
import sys

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(ROOT, 'docs', '新闻文案池.xlsx')
OUT = os.path.join(ROOT, 'game', 'data', 'news.js')

PERIODS = {'三叠纪', '侏罗纪', '白垩纪', '通用'}
TRIGS = {'arid_*', 'salt_apt', 'sea_*', 'anox_*', 'vol_*', 'fire_o2', 'imp_manic'}


def main():
    wb = openpyxl.load_workbook(XLSX)
    ws = wb['新闻文案池']
    head = [c.value for c in ws[1]]
    idx = {k: i for i, k in enumerate(head)}
    need = ['编号', '时期', '起始Ma', '结束Ma', '类群', '播报文案', '触发条件', '权重']
    for k in need:
        assert k in idx, '表头缺列：%s' % k

    rows, errs, warn, seen = [], [], [], set()
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r or not r[idx['编号']]:
            continue
        nid = str(r[idx['编号']]).strip()
        per = str(r[idx['时期']]).strip()
        a = float(r[idx['起始Ma']])
        b = float(r[idx['结束Ma']])
        g = str(r[idx['类群']]).strip()
        t = str(r[idx['播报文案']] or '').strip()
        trig = str(r[idx['触发条件']] or '').strip()
        w = float(r[idx['权重']] or 0.1)

        if nid in seen:
            errs.append('%s 编号重复' % nid)
        seen.add(nid)
        if not t:
            errs.append('%s 文案为空' % nid)
        if a <= b:
            errs.append('%s 起始 %.1f 不大于结束 %.1f' % (nid, a, b))
        if per not in PERIODS:
            errs.append('%s 时期「%s」不认识' % (nid, per))
        if t.count('，') > 3:
            # 只是文风建议，不挡构建——表里已有几条是作者手写的长句
            warn.append('%s 逗号 %d 个' % (nid, t.count('，')))
        if trig:
            for part in trig.split():
                if part not in TRIGS:
                    errs.append('%s 触发条件「%s」没登记' % (nid, part))

        rows.append({'id': nid, 'p': per, 'a': a, 'b': b, 'g': g,
                     'w': w, 't': t, 'trig': trig})

    for w in warn:
        print('  提示：' + w)
    if errs:
        print('校验失败 %d 条：' % len(errs))
        for e in errs[:20]:
            print('  ' + e)
        sys.exit(1)

    rows.sort(key=lambda x: x['id'])
    js = ('// 由 tools/build_news.py 从 docs/新闻文案池.xlsx 生成，**不要手改**\n'
          'window.NEWS=' + json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + ';\n')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(js)

    kind = {}
    for r in rows:
        kind[r['p']] = kind.get(r['p'], 0) + 1
    print('新闻 %d 条 → %s（%.0f KB）' % (len(rows), os.path.relpath(OUT, ROOT),
                                       os.path.getsize(OUT) / 1024))
    print('  时期 ' + '  '.join('%s %d' % (k, v) for k, v in sorted(kind.items())))


if __name__ == '__main__':
    main()
