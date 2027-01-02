# -*- coding: utf-8 -*-
"""把两张原始玩家承载力表合并压缩成一张运行时表包。

输入（构建中间产物，不随成品加载）：
    data/pt_raw/ptable.js   兽脚类 11 档（build_player_table_mp.py）
    data/pt_raw/ptorn.js    鸟臀目 11 档（build_player_table_orn.py）
    data/pt_raw/ptsau.js    蜥脚类 11 档（build_player_table_sau.py）
输出：
    game/data/ptdata.js  window.PT_PACK = {meta:{...}, bin:"<base64>"}

两表同为 34 帧 × 区域 × [11 档体重 × 6 食性] 的 [N, K]。合并成 23 档并集
（共同体重只存一份，共用体重列以先出现的表为准），
再按「帧 → 区域 → 体重档 → 食性」行优先顺序把 N、K 逐个数编码：

    v < 1000   → 原值：          code = v            ，exp = 0
    v ≥ 1000   → 3 位有效数字：  v ≈ m × 10^exp（m∈100..999），code = 1000 + m

二进制 = [uint16 LE code × 2×单元格][uint8 exp × 2×单元格]，整体 base64 塞进 bin；
外层 build_standalone 再对整份数据做 raw-deflate。3 位有效数字对 N/K 的相对误差
≤ 0.1%，局内读数（万/百万只、密度、占比）不受影响，体积约降 6 成。

用法：python tools/pack_ptdata.py [--sig 3]
"""
import argparse
import base64
import json
import math
import re
import struct
import sys
import os
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'data', 'pt_raw')
OUT = os.path.join(ROOT, 'game', 'data', 'ptdata.js')


def load_js(path):
    s = open(path, encoding='utf-8').read()
    masses = json.loads(re.search(r'mass:(\[[^\]]*\])', s).group(1))
    diets = json.loads(re.search(r'diet:(\[[^\]]*\])', s).group(1))
    frames = json.loads(s[s.index('frames:') + 7:s.rindex('};')])
    return masses, diets, frames


def encode_val(v, sig):
    """v≥0 整数 → (code, exp)。code<1000 为精确值；≥1000 时 v≈(code-1000)*10^exp。"""
    if v < 1000:
        return v, 0
    d = len(str(v))
    e = d - sig
    if e < 0:
        e = 0
    m = int(round(v / (10 ** e)))
    if m >= 10 ** sig:
        m //= 10
        e += 1
    assert 10 ** (sig - 1) <= m < 10 ** sig, (v, m, e)
    assert e < 10, (v, e)
    return 1000 + m, e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sig', type=int, default=3, help='有效数字位数（默认 3）')
    a = ap.parse_args()
    sig = a.sig
    # 三张表：兽脚类 / 鸟臀目 / 蜥脚类；共同体重列以先出现者为准（同体重在玩家模型里是同一行）
    specs = [('th', 'ptable.js'), ('or', 'ptorn.js'), ('sa', 'ptsau.js')]
    tabs = {}
    for key, fn in specs:
        p = os.path.join(RAW, fn)
        assert os.path.exists(p), '缺少 %s' % p
        tabs[key] = load_js(p)
    base_m, base_d, base_f = tabs['th']
    nd = len(base_d)
    for key, (ms, ds, fs) in tabs.items():
        assert ds == base_d, '%s 表食性列不一致' % key
        assert [f['ma'] for f in fs] == [f['ma'] for f in base_f], '%s 表帧不对齐' % key
        assert len(ms) == 11

    um = sorted(set().union(*[set(t[0]) for t in tabs.values()]))
    owner = {}           # 并集体重档 → (表 key, 该表内行号)；先出现的表占位
    maps = {k: [None] * 11 for k in tabs}
    for k, (ms, ds, fs) in tabs.items():
        for j, m in enumerate(ms):
            u = um.index(m)
            maps[k][j] = u
            if u not in owner:
                owner[u] = (k, j)
    shared = []
    for u in range(len(um)):
        ks = [k for k in tabs if u in maps[k]]
        if len(ks) > 1:
            shared.append(um[u])

    codes = bytearray()
    exps = bytearray()
    ncell = 0
    worst = 0.0
    drift_shared = 0

    def put(v):
        nonlocal worst
        c, e = encode_val(int(v), sig)
        codes.extend(struct.pack('<H', c))
        exps.append(e)
        back = c if c < 1000 else (c - 1000) * (10 ** e)
        if v > 0:
            worst = max(worst, abs(back - v) / v)

    meta_fr = []
    for fi, A in enumerate(base_f):
        ids = list(A['R'].keys())
        for key, (ms, ds, fs) in tabs.items():
            assert set(ids) == set(fs[fi]['R'].keys()), '%s 表区域不一致 %s' % (key, A['ma'])
        meta_fr.append({'ma': A['ma'], 'ids': ids})
        for rid in ids:
            for u, m in enumerate(um):
                ok, oj = owner[u]
                col = tabs[ok][2][fi]['R'][rid][oj * nd:(oj + 1) * nd]
                assert len(col) == nd
                # 共同档在同一体重的其他表里应当一致（差 >1 计数，不参与取值）
                for key, (ms, ds, fs) in tabs.items():
                    if key == ok or m not in ms:
                        continue
                    j2 = ms.index(m)
                    alt = fs[fi]['R'][rid][j2 * nd:(j2 + 1) * nd]
                    for x, y in zip(col, alt):
                        if abs(x[0] - y[0]) > 1 or abs(x[1] - y[1]) > 1:
                            drift_shared += 1
                for cell in col:
                    put(cell[0])
                    put(cell[1])
                    ncell += 1

    nv = ncell * 2
    assert len(codes) == nv * 2 and len(exps) == nv, (len(codes), len(exps), nv)
    payload = bytes(codes) + bytes(exps)
    b64 = base64.b64encode(payload).decode('ascii')
    meta = {'v': 2, 'sig': sig, 'diet': base_d, 'mass': um,
            'th': maps['th'], 'or': maps['or'], 'sa': maps['sa'], 'fr': meta_fr}
    js = 'window.PT_PACK=' + json.dumps({'meta': meta, 'bin': b64}, ensure_ascii=False,
                                        separators=(',', ':')) + ';\n'
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(js)

    d = zlib.compressobj(9, zlib.DEFLATED, -15)
    dec = d.compress(js.encode('utf-8')) + d.flush()
    print('并集体重档 %d：%s' % (len(um), um))
    print('共同档 %s（共用列以先出现的表为准；多表逐格偏差>1 的格数 %d）' % (shared, drift_shared))
    print('单元格 %d，数值 %d；编码最大相对误差 %.4f%%' % (ncell, nv, worst * 100))
    print('payload %.0f KB → base64 %.0f KB；%s %.1f KB；外层 deflate 后约 %.0f KB' % (
        len(payload) / 1024, len(b64) / 1024, os.path.basename(OUT),
        os.path.getsize(OUT) / 1024, len(dec) / 1024))


if __name__ == '__main__':
    main()
