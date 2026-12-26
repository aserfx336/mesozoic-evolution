"""下载多个板块模型（Rotations + StaticPolygons），用于对比古坐标分歧。

不同论文给的「古坐标」来自不同模型。要回答「统不统一」，就得把同一点放进
几个模型里各转一次，看差多少——这不是能靠读论文解决的问题。
"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://repo.gplates.org/webdav/pmm'
MODELS = ['matthews2016', 'muller2019', 'merdith2021', 'seton2012',
          'scotese_and_wright2018']


def get(url, out):
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        return True
    r = subprocess.run(['curl', '-s', '-m', '300', '-o', out, url],
                       capture_output=True)
    return r.returncode == 0 and os.path.exists(out) and \
        os.path.getsize(out) > 10000


def main():
    for m in MODELS:
        d = os.path.join(ROOT, 'data', 'pmm', m)
        os.makedirs(d, exist_ok=True)
        for name in ('Rotations', 'StaticPolygons'):
            z = os.path.join(d, name + '.zip')
            ok = get('%s/%s/%s.zip' % (BASE, m, name), z)
            print('%-24s %-14s %s' % (m, name, 'OK' if ok else 'FAIL'))
            if ok:
                subprocess.run(['unzip', '-o', '-q', z, '-d', d])
    print('\n目录：')
    for m in MODELS:
        d = os.path.join(ROOT, 'data', 'pmm', m)
        hit = []
        for root, _, files in os.walk(d):
            for f in files:
                if f.endswith(('.rot', '.gpml', '.gpmlz')):
                    hit.append(os.path.relpath(os.path.join(root, f), d))
        print('  %-24s %s' % (m, hit[:4]))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
