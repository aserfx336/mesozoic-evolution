# -*- coding: utf-8 -*-
"""把清单里已判「不收」的属（行首 ~）抽成集合，用于解释分母差集。

清单格式见 docs/物种补全SOP.md：行首 `~` 表示排除，正文允许全角逗号分句。
"""
import io
import json
import os
import re
import glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def excluded():
    out = {}
    for fp in sorted(glob.glob(os.path.join(ROOT, 'data', 'fauna_sheets', '*.txt'))):
        name = os.path.basename(fp)[:-4]
        with io.open(fp, encoding='utf-8') as f:
            for ln in f:
                ln = ln.strip()
                m = re.match(r'^[~～]\s*([A-Z][A-Za-z\-]+)', ln)
                if m:
                    out.setdefault(m.group(1), []).append(name)
    return out


if __name__ == '__main__':
    e = excluded()
    print('清单排除属 %d 个' % len(e))
    io.open(os.path.join(ROOT, 'data', 'sheet_excluded.json'), 'w', encoding='utf-8').write(
        json.dumps(e, ensure_ascii=False, indent=0, sort_keys=True))
