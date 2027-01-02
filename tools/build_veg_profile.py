# -*- coding: utf-8 -*-
"""烘焙鸟臀目植食细分用的「植被功能群配料表」→ game/data/vegg.js。

每帧 × 每区 一行 17 字节：
  · 前 16 字节：该区主生物群区在 `habitat.group_share(biome, ma)` 的 16 个功能群
    份额，再经 `prod_share()` 换成**年生产份额**，×255 取整（前端解码后归一化）；
  · 第 17 字节：该生物群区的 `TREE_SCALE`（树高缩放，×255）——前端用同一公式
    `k_g = 1 - (1-s) * clamp((hi_g-5)/15, 0, 1)` 还原各类群叶面高度带。

与 `build_player_table_orn.py`/`habitat` 同源：都用 `guild` 导出帧的 `r['b']`
和 `r['ma']`，所以鸟臀目植食增益与承载力基表的口径一致。

用法：python tools/build_veg_profile.py
"""
import base64
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import habitat as HB
import _probe_player as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'game', 'data', 'vegg.js')


def main():
    data = P.load_guild()
    frames = []
    for F in data['frames']:
        ma = F['ma']
        ids, rows = [], []
        for r in F['regions']:
            biome = r.get('b') or '温带森林'
            sh = HB.group_share(biome, ma)
            ps = HB.prod_share(sh)
            raw = bytearray()
            for g in HB.VEG_GROUPS:
                v = int(round(max(0.0, min(1.0, ps.get(g, 0.0))) * 255))
                raw.append(min(255, max(0, v)))
            s = HB.TREE_SCALE.get(HB.BIOME_FLORA.get(biome, '干旱疏林灌丛'), 0.6)
            raw.append(min(255, max(0, int(round(s * 255)))))
            assert len(raw) == 17
            ids.append(r['id'])
            rows.append(base64.b64encode(bytes(raw)).decode('ascii'))
        frames.append({'m': ma, 'ids': ids, 'd': rows})
    obj = {'g': list(HB.VEG_GROUPS), 'f': frames}
    js = 'window.VEG_PACK=' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + ';'
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(js)
    print('frames=%d regions=%d bytes=%d' % (
        len(frames), sum(len(f['ids']) for f in frames), len(js)))


if __name__ == '__main__':
    main()
