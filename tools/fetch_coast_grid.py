# -*- coding: utf-8 -*-
"""按 5 Myr 网格抓海岸线，给连续漂移用。

为什么不是 11 片：插值要在相邻两帧之间做，帧距 16–35 Myr 时，
两块地会像橡皮膜一样被拉过去——形状变了，不只是移动。
5 Myr 的帧距下，单帧位移 250 km，插值弦高误差 1.2 km，肉眼看不出。

网格：228, 223, …, 68, 66（34 个时刻）。最后补 66 是因为
66 不落在 5 的倍数上，而它是终局，必须在。

用法：
  python tools/fetch_coast_grid.py            # 抓全网格（5 路并发）
  python tools/fetch_coast_grid.py --list     # 只打印要抓哪些
"""
import concurrent.futures as cf
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COAST = os.path.join(ROOT, 'data', 'coast')
BASE = 'https://gws.gplates.org/reconstruct/coastlines/'
MODEL = 'paleomap'
WORKERS = 5


def grid():
    return list(range(228, 67, -5)) + [66]


def path_for(ma):
    return os.path.join(COAST, '%d-%s.json' % (ma, MODEL))


def ok(p):
    return os.path.exists(p) and os.path.getsize(p) > 50000


def fetch(ma):
    p = path_for(ma)
    if ok(p):
        return ma, 'skip', os.path.getsize(p) / 1024.0
    url = '%s?time=%d&model=%s' % (BASE, ma, MODEL)
    for k in range(3):
        t0 = time.time()
        try:
            subprocess.check_call(['curl', '-s', '-m', '150', url, '-o', p])
            if ok(p):
                return ma, 'ok', os.path.getsize(p) / 1024.0
        except Exception:
            pass
        time.sleep(2 + 3 * k)
    return ma, 'FAIL', 0.0


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ms = grid()
    if '--list' in sys.argv:
        print(' '.join(str(m) for m in ms), '共', len(ms))
        return
    os.makedirs(COAST, exist_ok=True)
    todo = [m for m in ms if not ok(path_for(m))]
    print('网格 %d 个时刻，已有 %d，要抓 %d' % (len(ms), len(ms) - len(todo), len(todo)))
    sys.stdout.flush()
    t0 = time.time()
    done = 0
    with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(fetch, m): m for m in todo}
        for f in cf.as_completed(futs):
            ma, st, kb = f.result()
            done += 1
            print('[%2d/%2d] %3d Ma  %-5s %6.0f KB   %5.1f s'
                  % (done, len(todo), ma, st, kb, time.time() - t0))
            sys.stdout.flush()
    bad = [m for m in ms if not ok(path_for(m))]
    print('完成，用时 %.1f 分钟；缺 %d 个：%s'
          % ((time.time() - t0) / 60, len(bad), bad if bad else '无'))


if __name__ == '__main__':
    main()
