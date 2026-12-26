# -*- coding: utf-8 -*-
"""陆表海图层的形态学清理：补洞 + 去孤立小块。

两个毛病都是 DEM 分类的副作用，不是坐标错：

1. **陆地内部的「湖」**。PaleoDEM 在中生代南极基本没有冰盖，高程就在
   0 m 上下几十米晃；按 0 m 切出来的陆地里就会撒着一片片「浅海」，
   放大看像大陆内部长了蓝斑。判据很简单：从图幅四边进来的水才连通，
   被陆地围住的水是假的（那是内陆洼地，不是海）。

2. **开阔洋里的孤立小块**。1° 网格里偶尔有一格高程 −180 m 的浅滩，
   画出来就是洋面上一粒蓝方块，看着像 bug。小于 6 格的连通块直接丢掉。

产物：就地改写 data/seaway_v2.json（原件备份为 seaway_v2_raw.json）。

用法：python tools/clean_seaway.py [--dry]
"""

import json
import os
import shutil
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'data', 'seaway_v2.json')
BAK = os.path.join(ROOT, 'data', 'seaway_v2_raw.json')

MIN_BLOB = 6          # 浅海连通块的最小格数


def decode(fr, n):
    buf = bytearray(n)
    p = 0
    for i in range(0, len(fr), 2):
        v, c = fr[i], fr[i + 1]
        buf[p:p + c] = bytes([v]) * c
        p += c
    return buf


def encode(buf):
    out = []
    prev = buf[0]
    cnt = 1
    for v in buf[1:]:
        if v == prev and cnt < 65535:
            cnt += 1
        else:
            out += [prev, cnt]
            prev = v
            cnt = 1
    out += [prev, cnt]
    return out


def fill_holes(buf, W, H, max_cells=50, polar_lat=72.0):
    """从四边泛洪，走不到的深海格 → 陆地（被陆地围住的假海）。

    但不能一律补。1° 网格下，**靠一条很窄的水道连通的海**（93 Ma 的贝努埃
    海槽、中生代的黑海）会被栅格化堵死，看着就是「被陆地围住」——补掉它
    等于把一条有文献记载的海道抹了。

    所以只补两类：
      · 小水洼（≤ max_cells 格）——那是高程噪声，不是海；
      · 极区的水洼——南极没有冰盖，高程在 0 m 上下晃，切出来满是斑点。
        门槛必须放到 **72°**：v2.145 用的是 55°，结果把西西伯利亚海
        （55–70°N，几千格）当成"极区水洼"整个填成陆地了——
        v2.146 的陆表海逐点核对一查就露（鄂毕海 152–100 Ma 全判成陆）。
    """
    seen = bytearray(W * H)
    q = deque()
    for c in range(W):
        for r in (0, H - 1):
            i = r * W + c
            if buf[i] != 2 and not seen[i]:
                seen[i] = 1
                q.append(i)
    for r in range(H):
        for c in (0, W - 1):
            i = r * W + c
            if buf[i] != 2 and not seen[i]:
                seen[i] = 1
                q.append(i)
    while q:
        i = q.popleft()
        r, c = divmod(i, W)
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            rr, cc = r + dr, (c + dc) % W          # 经度环绕
            if 0 <= rr < H:
                j = rr * W + cc
                if buf[j] != 2 and not seen[j]:
                    seen[j] = 1
                    q.append(j)

    filled = 0
    comp_seen = bytearray(W * H)
    for s0 in range(W * H):
        if buf[s0] == 2 or seen[s0] or comp_seen[s0]:
            continue
        comp = [s0]
        comp_seen[s0] = 1
        qq = deque([s0])
        while qq:
            i = qq.popleft()
            r, c = divmod(i, W)
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, (c + dc) % W
                if 0 <= rr < H:
                    j = rr * W + cc
                    if buf[j] != 2 and not seen[j] and not comp_seen[j]:
                        comp_seen[j] = 1
                        comp.append(j)
                        qq.append(j)
        polar = all(abs(90 - i // W) >= polar_lat for i in comp)
        if len(comp) <= max_cells or polar:
            for i in comp:
                buf[i] = 2
            filled += len(comp)
    return filled


def thin(buf, W, H, need=4, rounds=1):
    """去掉 1 格宽的细丝：8 邻域里浅海不足 need 个的浅海格，判为噪声。

    PaleoDEM 在南极内陆有一条 1° 宽、从极点伸到海岸的浅海条带（高程在
    0 m 上下抖），画出来就是一根从圆心射出的蓝线。1° 宽的水道在游戏里
    本来也不能用（那是 100 km 以上，但只有一格宽，玩家看不到边界）。
    """
    killed = 0
    for _ in range(rounds):
        kill = []
        for i in range(W * H):
            if buf[i] != 1:
                continue
            r, c = divmod(i, W)
            n = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    rr = r + dr
                    if 0 <= rr < H:
                        j = rr * W + (c + dc) % W
                        if buf[j] != 0:
                            n += 1
            if n < need:
                kill.append(i)
        for i in kill:
            buf[i] = 0
        killed += len(kill)
    return killed


def drop_blobs(buf, W, H, mincells):
    """去掉小于 mincells 格的浅海连通块。"""
    seen = bytearray(W * H)
    killed = 0
    for s in range(W * H):
        if buf[s] != 1 or seen[s]:
            continue
        comp = [s]
        seen[s] = 1
        q = deque([s])
        while q:
            i = q.popleft()
            r, c = divmod(i, W)
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, (c + dc) % W
                if 0 <= rr < H:
                    j = rr * W + cc
                    if buf[j] == 1 and not seen[j]:
                        seen[j] = 1
                        comp.append(j)
                        q.append(j)
        if len(comp) < mincells:
            for i in comp:
                buf[i] = 0
            killed += len(comp)
    return killed


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    dry = '--dry' in sys.argv
    d = json.load(open(SRC, encoding='utf-8'))
    W, H = d['w'], d['h']
    if not dry and not os.path.exists(BAK):
        shutil.copy2(SRC, BAK)
    tot_h = tot_b = tot_t = 0
    for k in sorted(d['frames'], key=lambda x: -int(x)):
        buf = decode(d['frames'][k], W * H)
        nh = fill_holes(buf, W, H)
        nt = thin(buf, W, H, 5, 1)
        nb = drop_blobs(buf, W, H, MIN_BLOB)
        tot_h += nh
        tot_b += nb
        if not dry:
            d['frames'][k] = encode(buf)
        tot_t += nt
        print('%3s Ma  补洞 %4d 格  去细丝 %3d 格  去小块 %3d 格' % (k, nh, nt, nb))
    if not dry:
        d['_doc'] = (d.get('_doc', '') +
                     ' · v2.145 已做形态学清理（补内陆假海、去孤立小块）')
        json.dump(d, open(SRC, 'w', encoding='utf-8'),
                  ensure_ascii=False, separators=(',', ':'))
        print('\n合计 补洞 %d 格 / 去细丝 %d 格 / 去小块 %d 格 → %s（%.0f KB）'
              % (tot_h, tot_t, tot_b, SRC, os.path.getsize(SRC) / 1024))
    else:
        print('\n合计 补洞 %d 格 / 去细丝 %d 格 / 去小块 %d 格（未写入）'
              % (tot_h, tot_t, tot_b))


if __name__ == '__main__':
    main()
