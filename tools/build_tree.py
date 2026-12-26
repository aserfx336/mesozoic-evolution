# 把 data/nodes.json 注入模板，生成可双击打开的单文件原型
# 用法: python tools/build_tree.py
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tpl = os.path.join(ROOT, 'tools', '_tree_template.html')
data = json.load(open(os.path.join(ROOT, 'data', 'nodes.json'), encoding='utf-8'))
s = open(tpl, encoding='utf-8').read()
assert '__DATA__' in s, '模板里找不到 __DATA__ 占位符'
out = s.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
p = os.path.join(ROOT, 'prototype-tree.html')
open(p, 'w', encoding='utf-8').write(out)
print('written', p, len(out), 'bytes;  nodes =', len(data['nodes']), 'clades =', len(data['clades']))
