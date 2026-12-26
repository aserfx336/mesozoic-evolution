# -*- coding: utf-8 -*-
"""把 34 个时刻的海岸线拼成一条可插值的动画序列。

难点不是插值，是**配对**：两份海岸线的环数、顶点数、起点、顺序都不同，
直接按下标插会看到大陆像橡皮膜一样抽动。步骤：

  1. 每片按同一套参数取环（简化 0.5°、丢弃 < 0.5 平方度）
  2. 每个环按弧长重采样到 N 点，起点定在「经度最小」的那个点（帧间稳定）
  3. 相邻两帧的环按质心最近配对（经度差取 ±180 环绕），配不上的开新链
  4. 同一条链上，后一帧的起点旋转到与前一帧最贴合的角度（最小平方距离）
  5. 输出「链 × 帧」的扁平数组，坐标量化到 0.1°

运行期只做线性插值：x = x0 + (x1-x0)·f。

用法：python tools/build_morph.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import paleocoast as PC          # noqa: E402

OUT = os.environ.get('MORPH_OUT') or os.path.join(ROOT, 'data', 'coast_morph_v1.json')
TOL = 0.5
MINAREA = 0.5
MAXN = 64
MATCH_DEG = 14.0
# v2.159：底图换模型，文件名后缀跟着换（coast_ea 里现在放 M16 的帧）
MODEL = os.environ.get('PALEO_MODEL') or 'paleomap'


def grid():
    return list(range(228, 67, -5)) + [66]


def resample(ring, n):
    """按弧长把环重采样成 n 个点（首点固定，末点回到首点前）。"""
    pts = ring[:-1] if (len(ring) > 2 and ring[0] == ring[-1]) else ring[:]
    m = len(pts)
    if m < 3:
        return None
    seg = []
    total = 0.0
    for i in range(m):
        a, b = pts[i], pts[(i + 1) % m]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        seg.append((total, d, a, b))
        total += d
    if total <= 0:
        return None
    out = []
    for k in range(n):
        s = total * k / n
        lo, hi = 0, len(seg) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if seg[mid][0] <= s:
                lo = mid
            else:
                hi = mid - 1
        t0, d, a, b = seg[lo]
        f = (s - t0) / d if d > 1e-12 else 0.0
        out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    return out


def rotate_to(prev, cur, win=0.125):
    """把 cur 循环移位，使其与 prev 逐点贴合的平方和最小。

    只在 ±win·n 的窗口里找。理由：GPlates 每个时刻返回的多边形顶点顺序
    是同一套，重采样后起点本来就对应同一个物理位置，正确的移位接近 0。
    全域搜索会让**环住极点的环**滑到几百度的错误角度上——形状没变，
    但插值时顶点要横穿整幅图，中间帧会被拉成一条带。
    """
    n = len(cur)
    m = max(1, int(n * win))
    best, bk = None, 0
    for k in list(range(0, m + 1)) + list(range(n - m, n)):
        s = 0.0
        for i in range(0, n, max(1, n // 24)):     # 抽样算，够用
            a, b = prev[i], cur[(i + k) % n]
            s += (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
        if best is None or s < best:
            best, bk = s, k
    return cur[bk:] + cur[:bk]


def centroid(ring):
    n = len(ring) - (1 if ring[0] == ring[-1] else 0)
    return (sum(p[0] for p in ring[:n]) / n, sum(p[1] for p in ring[:n]) / n)


def dlon(a, b):
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


def rings_at(ma):
    rs = PC.rings(ma, MODEL, tol=TOL, min_area=MINAREA)
    out = []
    for r in rs:
        c = centroid(r)
        # 含极点顶点的环（极冠）单独处理：它绕极点一圈、还带极点点，
        # 按弧长重采样会把它压成「去一趟再回来」的退化形状，
        # 填出来是个甜甜圈。这类环不插值，整帧照搬。
        cap = any(abs(p[1]) > 87.0 for p in r)
        out.append({'c': c, 'r': r, 'n': len(r), 'cap': cap})
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    times = [m for m in grid() if os.path.exists(os.path.join(
        PC.COAST, '%d-%s.json' % (m, MODEL)))]
    print('可用时刻 %d 个：%s' % (len(times), times[:4] + ['…'] + times[-2:]))

    chains = []            # [{frames: {ti: pts}}]
    caps = {i: [] for i in range(len(times))}
    prev = None
    for ti, ma in enumerate(times):
        cur = rings_at(ma)
        used = set()
        if prev is not None:
            for ch in chains:
                if (ti - 1) not in ch['f']:
                    continue
                pc = ch['c_last']
                best, bj = None, -1
                for j, r in enumerate(cur):
                    if j in used or r['cap']:
                        continue
                    dd = math.hypot(dlon(pc[0], r['c'][0]),
                                    pc[1] - r['c'][1])
                    if dd < MATCH_DEG and (best is None or dd < best):
                        best, bj = dd, j
                if bj >= 0:
                    used.add(bj)
                    ch['f'][ti] = {'r': cur[bj]['r'], 'n': cur[bj]['n']}
                    ch['c_last'] = cur[bj]['c']
        for j, r in enumerate(cur):
            if j in used:
                continue
            if r['cap']:
                caps[ti].append(r['r'])
                continue
            chains.append({'f': {ti: {'r': r['r'], 'n': r['n']}},
                           'c_last': r['c'], 'c0': r['c']})
        prev = cur
        print('  %3d Ma  环 %3d  链 %3d' % (ma, len(cur), len(chains)))

    # ── 切段、重采样、对齐、量化 ──────────────────────────────
    def lon_span(ring):
        xs = [p[0] for p in ring]
        return max(xs) - min(xs)

    def brk(a, b):
        """这两帧之间能不能插值。

        不能的只有一类：环的形态变了。南极/北极的环会在某个时刻从
        「一小圈」变成「绕极一圈」（经度铺满 360°）。这种环在等距圆柱里
        无法连续表示——插值出来是一条横贯全图的带子。遇到就断开，
        前一帧结束、后一帧重新开始。
        """
        sa, sb = lon_span(a), lon_span(b)
        if (sa > 300) != (sb > 300):
            return True
        return abs(sa - sb) > 120

    out, tot = [], 0
    for ch in chains:
        ts = sorted(ch['f'])
        n = min(MAXN, max(8, max(ch['f'][t]['n'] for t in ts)))
        seg = []                     # [(t, points)]

        def flush(seg=seg, ch=ch, n=n):
            if not seg:
                return
            t0, t1 = seg[0][0], seg[-1][0]
            flat = []
            cur = t0
            for t, q in seg:
                while cur < t:
                    flat.append(None)
                    cur += 1
                flat.append([int(round(v * 10)) for a in q for v in a])
                cur += 1
            out.append({'a': [round(ch['c0'][0], 1), round(ch['c0'][1], 1)],
                        's': t0, 'e': t1, 'n': n, 'p': flat})
            seg.clear()

        for t in ts:
            q = resample(ch['f'][t]['r'], n)
            if q is None:
                continue
            if seg:
                prev_t, prev_q = seg[-1]
                if brk(ch['f'][prev_t]['r'], ch['f'][t]['r']):
                    flush()
                else:
                    q2 = rotate_to(prev_q, q)
                    d = sorted(a[0] - b[0] for a, b in zip(q2, prev_q))[n // 2]
                    k = round(d / 360.0)
                    if k:
                        q2 = [(a - 360 * k, b) for a, b in q2]
                    mx = max(math.hypot(a[0] - b[0], a[1] - b[1])
                             for a, b in zip(q2, prev_q))
                    # 一帧跨 25° 以上就别硬插：那是配对错了或绕过极点，
                    # 插值出来会把整块地拉成一条带子。断开，让它跳一下。
                    if mx > 25.0:
                        flush()
                    else:
                        q = q2
            seg.append((t, q))
            tot += n
        flush()

    capflat = {}
    for i, rs in caps.items():
        if rs:
            capflat[str(times[i])] = [
                [int(round(v * 10)) for q in r for v in q] for r in rs]
    data = {'_doc': '连续海岸线：链×帧，坐标×10 的整数。缺帧为 null。'
                    'caps 是极冠环，逐帧照搬不插值。'
                    '由 tools/build_morph.py 生成。',
            'times': times, 'rings': out, 'caps': capflat}
    js = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    json.dump(data, open(OUT, 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print('\n链 %d 段 · 顶点 %d 个 · 极冠 %d 帧 · %.0f KB → %s'
          % (len(out), tot, len(capflat), len(js.encode()) / 1024.0,
             os.path.basename(OUT)))



if __name__ == '__main__':
    main()
