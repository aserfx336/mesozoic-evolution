# -*- coding: utf-8 -*-
"""把 art/dino_parts.json（编辑器导出的部件 JSON）转成 docs/play/data/parts.js。

用法：python tools/build_parts.py
数据源：art/dino_parts.json（由 art/dino_parts_editor.html 导出后覆盖保存）
产物：  docs/play/data/parts.js  window.DINO_PARTS = { version, frame, parts }
        （去掉编辑器视图状态 ui；其它字段原样保留）
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'art', 'dino_parts.json')
OUT = os.path.join(ROOT, 'game', 'data', 'parts.js')


def main():
    d = json.load(io.open(SRC, encoding='utf-8'))
    out = {'version': d.get('version', 1), 'frame': d.get('frame'), 'parts': d.get('parts', [])}
    js = 'window.DINO_PARTS=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n'
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(js)
    ncls = sum(len(p.get('classes', [])) for p in out['parts'])
    print('parts.js：%d 个部位 / %d 个类 / %.0f KB' % (len(out['parts']), ncls, os.path.getsize(OUT) / 1024))
    for p in out['parts']:
        print('  %-8s %-6s %2d 类' % (p['id'], p.get('name', ''), len(p.get('classes', []))))


if __name__ == '__main__':
    main()
