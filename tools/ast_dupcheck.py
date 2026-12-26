# -*- coding: utf-8 -*-
"""AST 重复键扫描：查 TRAITS / RANGE / TYPE_SPECIES 等字典里同一个键定义两次。

为什么必要：dict 字面量重复键是**合法 Python**，后者静默覆盖前者——
`len()` 不变、审计九项也查不出来（值还常常相同）。历史上 8 个属在三张表
各定义两次（v199 插入脚本先插入后断言、失败重跑造成），只能靠这个扫。

用法：python tools/ast_dupcheck.py
"""
import ast
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = ['tools/guild_traits.py', 'tools/range_manual.py', 'tools/type_species.py',
           'tools/cn_species.py']
WANT = {'TRAITS', 'RANGE', 'TYPE_SPECIES', 'RANGE_OVERRIDE', 'NAME_FIX', 'SYN'}


def scan(path):
    src = io.open(path, encoding='utf-8').read()
    tree = ast.parse(src)
    bad = 0
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        for t in node.targets:
            if not isinstance(t, ast.Name) or t.id not in WANT:
                continue
            if not isinstance(node.value, ast.Dict):
                continue
            seen = {}
            for k in node.value.keys:
                if not isinstance(k, ast.Constant):
                    continue
                seen[k.value] = seen.get(k.value, 0) + 1
            dup = {k: v for k, v in seen.items() if v > 1}
            if dup:
                bad += len(dup)
                print('!! %s  %s 重复键 %d：%s' % (path, t.id, len(dup),
                                                ', '.join(sorted(dup)[:12])))
    return bad


if __name__ == '__main__':
    total = 0
    for p in TARGETS:
        fp = os.path.join(ROOT, p)
        if os.path.exists(fp):
            total += scan(fp)
    print('AST 重复键合计：%d' % total)
    sys.exit(1 if total else 0)
