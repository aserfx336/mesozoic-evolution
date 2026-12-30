# -*- coding: utf-8 -*-
"""把 docs/tables/新闻文案池.xlsx 与 docs/tables/文明奇葩新闻表.xlsx 合并转成 game/data/news.js。

xlsx 是**唯一权威**：改文案改表，别直接改 news.js。
每次改完表跑：python3 tools/build_news.py

使用 Python 标准库 zipfile + xml.etree.ElementTree 解析 xlsx（无 openpyxl 依赖），
同时支持 sharedStrings.xml 与 inlineStr。

字段：
  id       编号（N001–N127 在前、CN01–CN45 追加在后，保证老存档 SAVE_NEWS 位图索引不偏移）
  p        时期（三叠纪 / 侏罗纪 / 白垩纪 / 通用）
  a,b      起止 Ma（a > b）
  g        类群（文明新闻统一为「文明」）
  w        权重（本版统一 0.10）
  t        播报文案
  trig     事件触发条件（空 = 常驻）
  civ      文明新闻标记（仅文明新闻为 1）
  req      必须同时拥有的进化节点 ID 列表（仅文明新闻）
  ev       必须已触发的文明事件 ID 列表（仅存在前置事件时输出）
  prioTrig 优先插播触发条件（仅 CN09 为 'dis_*'）
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ECO_XLSX = os.path.join(ROOT, 'docs', 'tables', '新闻文案池.xlsx')
CIV_XLSX = os.path.join(ROOT, 'docs', 'tables', '文明奇葩新闻表.xlsx')
TREE_JS = os.path.join(ROOT, 'game', 'data', 'tree.js')
OUT = os.path.join(ROOT, 'game', 'data', 'news.js')

PERIODS = {'三叠纪', '侏罗纪', '白垩纪', '通用'}
TRIGS = {'arid_*', 'salt_apt', 'sea_*', 'anox_*', 'vol_*', 'fire_o2', 'imp_manic'}
KNOWN_CIV_EV = {
    '活体记谱', '不安的预示', '观测天象', '计算体',
    '积累知识', '定居', '文明的诞生', '界限之外',
    '飞向蓝天', '推演的尽头', '完美之争', '火塘夜唱',
}
PRIO_TRIG_MAP = {
    'CN09': 'dis_*',
}

NS_MAIN = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
NS_REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def _col_to_idx(col):
    n = 0
    for ch in col:
        n = n * 26 + (ord(ch) - ord('A') + 1)
    return n - 1


def read_xlsx_sheet(path, sheet_name):
    """用标准库读取指定工作表，返回按行排列的字典列表（首行为表头）。"""
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        sst = []
        if 'xl/sharedStrings.xml' in names:
            sroot = ET.fromstring(z.read('xl/sharedStrings.xml'))
            for si in sroot.findall(NS_MAIN + 'si'):
                sst.append(''.join(t.text or '' for t in si.iter(NS_MAIN + 't')))

        wb = ET.fromstring(z.read('xl/workbook.xml'))
        rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        rmap = {r.attrib['Id']: r.attrib['Target'] for r in rels}

        target = None
        for sh in wb.findall('.//' + NS_MAIN + 'sheet'):
            if sh.attrib.get('name') == sheet_name:
                rid = sh.attrib[NS_REL + 'id']
                raw_tgt = rmap[rid].lstrip('/')
                target = raw_tgt if raw_tgt.startswith('xl/') else 'xl/' + raw_tgt
                break
        if not target:
            raise ValueError('%s 找不到工作表：%s' % (os.path.basename(path), sheet_name))

        ws = ET.fromstring(z.read(target))
        rows = []
        for row in ws.findall('.//' + NS_MAIN + 'sheetData/' + NS_MAIN + 'row'):
            vals = {}
            max_idx = -1
            for c in row.findall(NS_MAIN + 'c'):
                m = re.match(r'[A-Z]+', c.attrib.get('r', ''))
                if not m:
                    continue
                ci = _col_to_idx(m.group(0))
                max_idx = max(max_idx, ci)
                t = c.attrib.get('t')
                v = c.find(NS_MAIN + 'v')
                if t == 's' and v is not None and v.text is not None:
                    val = sst[int(v.text)]
                elif t == 'inlineStr':
                    val = ''.join(x.text or '' for x in c.iter(NS_MAIN + 't'))
                elif v is not None and v.text is not None:
                    val = v.text
                else:
                    val = ''
                vals[ci] = val
            if max_idx >= 0:
                arr = [vals.get(i, '') for i in range(max_idx + 1)]
                rows.append(arr)

    if not rows:
        return [], []
    head = [str(x).strip() if x is not None else '' for x in rows[0]]
    out = []
    for arr in rows[1:]:
        row_d = {}
        for i, h in enumerate(head):
            if h:
                row_d[h] = arr[i] if i < len(arr) else ''
        out.append(row_d)
    return head, out


def load_tree_node_ids():
    s = open(TREE_JS, encoding='utf-8').read()
    tree = json.loads(s[s.index('{'):s.rindex('}') + 1])
    return {n['id'] for n in tree.get('nodes', []) if isinstance(n, dict) and n.get('id')}


def parse_eco_news():
    head, data = read_xlsx_sheet(ECO_XLSX, '新闻文案池')
    need = ['编号', '时期', '起始Ma', '结束Ma', '类群', '播报文案', '触发条件', '权重']
    for k in need:
        assert k in head, '生态新闻表头缺列：%s' % k

    rows, errs, warn, seen = [], [], [], set()
    for r in data:
        nid = str(r.get('编号') or '').strip()
        if not nid:
            continue
        per = str(r.get('时期') or '').strip()
        a = float(r.get('起始Ma'))
        b = float(r.get('结束Ma'))
        g = str(r.get('类群') or '').strip()
        t = str(r.get('播报文案') or '').strip()
        trig = str(r.get('触发条件') or '').strip()
        w = float(r.get('权重') or 0.1)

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
            warn.append('%s 逗号 %d 个' % (nid, t.count('，')))
        if trig:
            for part in trig.split():
                if part not in TRIGS:
                    errs.append('%s 触发条件「%s」没登记' % (nid, part))

        rows.append({'id': nid, 'p': per, 'a': a, 'b': b, 'g': g,
                     'w': w, 't': t, 'trig': trig})

    rows.sort(key=lambda x: x['id'])
    return rows, errs, warn, seen


def parse_civ_news(seen_ids, node_ids):
    head, data = read_xlsx_sheet(CIV_XLSX, '按触发条件整理')
    req_col = '前置进化节点（总前提：文化累积）'
    need = ['新闻编号', req_col, '前置文明事件', '播报文案']
    for k in need:
        assert k in head, '文明新闻表头缺列：%s' % k

    rows, errs = [], []
    for r in data:
        nid = str(r.get('新闻编号') or '').strip()
        if not nid:
            continue
        if nid in seen_ids:
            errs.append('%s 编号重复' % nid)
        seen_ids.add(nid)

        t = str(r.get('播报文案') or '').strip()
        if not t:
            errs.append('%s 文案为空' % nid)

        req_raw = str(r.get(req_col) or '').strip()
        req = [x.strip() for x in req_raw.split('+') if x.strip()]
        if '文化累积' not in req:
            req.insert(0, '文化累积')
        for node_id in req:
            if node_id not in node_ids:
                errs.append('%s 前置节点「%s」不在 tree.js 中' % (nid, node_id))

        ev_raw = str(r.get('前置文明事件') or '').strip()
        ev = []
        if ev_raw and ev_raw != '无':
            ev = [x.strip() for x in re.split(r'[+、,，]+', ev_raw) if x.strip()]
            for ev_id in ev:
                if ev_id not in KNOWN_CIV_EV:
                    errs.append('%s 前置文明事件「%s」未登记' % (nid, ev_id))

        item = {
            'id': nid,
            'p': '通用',
            'a': 228.0,
            'b': 66.0,
            'g': '文明',
            'w': 0.1,
            't': t,
            'trig': '',
            'civ': 1,
            'req': req,
        }
        if ev:
            item['ev'] = ev
        if nid in PRIO_TRIG_MAP:
            item['prioTrig'] = PRIO_TRIG_MAP[nid]
        rows.append(item)

    rows.sort(key=lambda x: x['id'])
    return rows, errs


def main():
    node_ids = load_tree_node_ids()
    eco_rows, eco_errs, warn, seen_ids = parse_eco_news()
    civ_rows, civ_errs = parse_civ_news(seen_ids, node_ids)
    errs = eco_errs + civ_errs

    for w in warn:
        print('  提示：' + w)
    if errs:
        print('校验失败 %d 条：' % len(errs))
        for e in errs[:20]:
            print('  ' + e)
        sys.exit(1)

    # 生态新闻 N001–N127 必须保持在数组头部索引 0..126，文明新闻追加在后，兼容老存档 SAVE_NEWS 位图
    rows = eco_rows + civ_rows
    js = ('// 由 tools/build_news.py 从 docs/tables/新闻文案池.xlsx 与 文明奇葩新闻表.xlsx 生成，**不要手改**\n'
          'window.NEWS=' + json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + ';\n')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(js)

    kind = {}
    for r in eco_rows:
        kind[r['p']] = kind.get(r['p'], 0) + 1
    print('新闻 %d 条（生态 %d + 文明 %d）→ %s（%.1f KB）' % (
        len(rows), len(eco_rows), len(civ_rows), os.path.relpath(OUT, ROOT),
        os.path.getsize(OUT) / 1024.0))
    print('  生态时期 ' + '  '.join('%s %d' % (k, v) for k, v in sorted(kind.items())))


if __name__ == '__main__':
    main()
