#!/usr/bin/env python
"""把事件文案表回填到 `tools/build_play.py`。

用法（**必须显式 3.12**，`py` 默认会落到没装 openpyxl 的 3.13/3.15）：
    py -3.12 tools/apply_event_text.py                        # 默认读 docs/事件文案表.xlsx
    py -3.12 tools/apply_event_text.py docs/重大危机描述.xlsx   # 或指定任意一份表
    py tools/build_play.py && py tools/build_standalone.py    # 然后重新生成、打包

支持的 sheet 结构（自动识别，全部 sheet 都会遍历）：
  · 有「备注」列   → 改大灭绝元信息 dict 的 `name` / `note`
  · 有「阶段ID」列 → 改对应 `ev(...)` 的名称 / 正文 / 环境偏移里的数值
  · 只有「事件ID」 → 按 id 改 `ev(...)`
列名对不上就跳过，多一列不会报错。

为什么要 AST 而不是正则（两个坑都踩过）：
  ① `tx=` 有**单行**和**多行字符串拼接**两种写法——
     `tx='短句'` / `tx=('第一段，' '第二段' '第三段')`。
     正则 `tx='[^']*'` 只会换掉第一段，剩下的旧段落照样拼上去，
     于是新文案后面挂着旧尾巴，语法还是合法的，很难发现。
  ② `col_offset` 和 `end_col_offset` 是 **UTF-8 字节偏移**，不是字符。
     按字符切会让每一条中文长文本错位，切出半个汉字。
"""
import ast
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TARGET = os.path.join(HERE, 'build_play.py')

try:
    from openpyxl import load_workbook
except ImportError:
    # `py` 默认可能落到没有 openpyxl 的解释器（本机是 3.15 alpha），要显式指定 3.12
    sys.exit('缺 openpyxl（当前 %s）。用：py -3.12 tools/apply_event_text.py'
             % sys.version.split()[0])


def cell(row, ix, key):
    if key not in ix:
        return ''
    v = row[ix[key]]
    return str(v).strip() if v is not None else ''


def parse_eff(txt):
    """`veg -0.18 / 30s；temp +3.50` -> {'veg': -0.18, 'temp': 3.5}"""
    out = {}
    for part in re.split(r'[；;]', txt or ''):
        m = re.match(r'^(\w+)\s+([+-]?\d+(?:\.\d+)?)(?:\s*/\s*\d+s)?$', part.strip())
        if m:
            out[m.group(1)] = float(m.group(2))
    return out


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs', '事件文案表.xlsx')
    if not os.path.isabs(path):
        path = os.path.join(ROOT, path)
    if not os.path.exists(path):
        sys.exit('找不到 ' + path)

    # 原 v：用来判断哪些数值真的变了（不变的就不碰源码，避免无谓 diff）
    basev = {}
    ev_js = os.path.join(ROOT, 'game', 'data', 'events.js')
    if os.path.exists(ev_js):
        import json
        s = open(ev_js, encoding='utf-8').read()
        J = json.loads(s[s.index('{'):s.rindex('}') + 1])
        for k in J.get('kill', []):
            for _, p in k.get('plan', []):
                basev[p['id']] = p.get('v') or {}
        for r in J.get('rand', []):
            basev[r['id']] = r.get('v') or {}

    wb = load_workbook(path)
    ev_jobs, kill_jobs = {}, {}
    for ws in wb.worksheets:
        head = [c.value for c in ws[1]]
        ix = {h: i for i, h in enumerate(head) if h}
        has_note = any(str(h).startswith('备注') for h in ix)
        for row in ws.iter_rows(min_row=2, values_only=True):
            if not any(v is not None for v in row):
                continue
            name = cell(row, ix, '名称')
            tx = cell(row, ix, '正文')
            if has_note:
                kid = cell(row, ix, '事件ID')
                note = (cell(row, ix, '备注（提示条那行）') or cell(row, ix, '备注'))
                if kid:
                    kill_jobs[kid] = (name or None, note or None)
                continue
            pid = cell(row, ix, '阶段ID') or cell(row, ix, '事件ID')
            if not pid:
                continue
            got = parse_eff(cell(row, ix, '环境偏移'))
            nums = {}
            for k, val in basev.get(pid, {}).items():
                if k not in got:
                    continue
                a = val[0] if isinstance(val, list) else val
                if abs(got[k] - a) > 1e-9:
                    nums[k] = got[k]
            ev_jobs[pid] = (name or None, tx or None, nums)

    src = open(TARGET, encoding='utf-8').read()
    raw = src.encode('utf-8')
    boffs = [0]
    for line in raw.splitlines(keepends=True):
        boffs.append(boffs[-1] + len(line))

    def bpos(lineno, col):          # col 已经是字节偏移
        return boffs[lineno - 1] + col

    tree = ast.parse(src)
    edits, hit = [], set()

    # ── ev(...)：名称 / 正文 / 数值 ──
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and getattr(node.func, 'id', None) == 'ev'):
            continue
        if not node.args or not isinstance(node.args[0], ast.Constant):
            continue
        pid = node.args[0].value
        if pid not in ev_jobs:
            continue
        hit.add(pid)
        name, tx, nums = ev_jobs[pid]
        if name and len(node.args) > 1:
            a = node.args[1]
            if isinstance(a, ast.Constant) and a.value != name:
                edits.append((bpos(a.lineno, a.col_offset),
                              bpos(a.end_lineno, a.end_col_offset), repr(name)))
        for kw in node.keywords:
            if kw.arg == 'tx' and tx:
                v = kw.value
                if isinstance(v, ast.Constant) and v.value != tx:
                    edits.append((bpos(v.lineno, v.col_offset),
                                  bpos(v.end_lineno, v.end_col_offset), repr(tx)))
            elif kw.arg in nums:
                v = kw.value
                val = nums[kw.arg]
                if isinstance(v, ast.Tuple) and len(v.elts) == 2:
                    newlit = '(%r, %d)' % (val, v.elts[1].value)
                else:
                    newlit = repr(val)
                edits.append((bpos(v.lineno, v.col_offset),
                              bpos(v.end_lineno, v.end_col_offset), newlit))

    # ── 大灭绝的 dict：name / note ──
    for node in ast.walk(tree):
        if not isinstance(node, ast.Dict):
            continue
        kmap = {}
        for k, v in zip(node.keys, node.values):
            if isinstance(k, ast.Constant) and isinstance(k.value, str):
                kmap[k.value] = v
        idv = kmap.get('id')
        if not (isinstance(idv, ast.Constant) and idv.value in kill_jobs):
            continue
        hit.add(idv.value)
        newname, newnote = kill_jobs[idv.value]
        for key, newval in (('name', newname), ('note', newnote)):
            if not newval:
                continue
            v = kmap.get(key)
            if v is None or not isinstance(v, ast.Constant):
                continue
            if v.value == newval:
                continue
            edits.append((bpos(v.lineno, v.col_offset),
                          bpos(v.end_lineno, v.end_col_offset), repr(newval)))

    if not edits:
        print('没有改动（表格与源码一致）')
    else:
        edits.sort(key=lambda x: -x[0])
        for a, b, t in edits:
            raw = raw[:a] + t.encode('utf-8') + raw[b:]
        open(TARGET, 'wb').write(raw)
        print('写回 %d 处，涉及 %d 条' % (len(edits), len(hit)))

    miss = sorted((set(ev_jobs) | set(kill_jobs)) - hit)
    if miss:
        print('!! 这些 id 在 build_play.py 里找不到：', ', '.join(miss[:8]))
    print('下一步：py tools/build_play.py && py tools/build_standalone.py')


if __name__ == '__main__':
    main()
