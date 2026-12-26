# -*- coding: utf-8 -*-
"""生成并内联游戏 App 图标（单张 JPEG，一切以体积最小为准）。

用法：
    python tools/make_app_icon.py                     # 用 game/data/icon-src.jpg 生成图标并写进 index.html
    python tools/make_app_icon.py --size 180 --q 45   # 指定边长与 JPEG 质量
    python tools/make_app_icon.py --src art.png       # 换源图（任意尺寸，自动缩到正方形）

产出：
    game/data/icon-<size>.jpg   <size>×<size> 渐进式 JPEG，4:2:0 色度抽样、optimize、无 EXIF
    game/index.html             <head> 里只留一条 <link rel="icon" type="image/jpeg" sizes="<size>x<size>">
    （同目录下其它尺寸的 icon-*.jpg 会被删掉，只留当前这一张）

为什么只内联一张小 JPEG：
    · 浏览器标签页 / 安卓桌面 / 抓页面图标的打包工具都认 <link rel="icon">；
    · JPEG 无 alpha，这张图是满幅照片，PNG 要 100 KB+，JPEG 180×180 q45 只要 ~6 KB；
    · 180×180 够安卓 xxxhdpi 启动图标（48dp）与 iOS 主屏（180pt）用，再大只是白占体积。
"""
import argparse
import base64
import glob
import io
import os
import re

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAY = os.path.join(ROOT, 'game')
DATA = os.path.join(PLAY, 'data')
SRC_DEFAULT = os.path.join(DATA, 'icon-src.jpg')


def build(src, q, size):
    im = Image.open(src).convert('RGB')
    if im.size != (size, size):
        im = im.resize((size, size), Image.LANCZOS)
    b = io.BytesIO()
    # 4:2:0 色度抽样（subsampling=2）+ 渐进式 + optimize：同样画质下最小的一组开关
    im.save(b, 'JPEG', quality=q, optimize=True, progressive=True, subsampling=2)
    raw = b.getvalue()
    out = os.path.join(DATA, 'icon-%d.jpg' % size)
    with open(out, 'wb') as fh:
        fh.write(raw)
    # 只留当前这一张：其它尺寸的 icon-*.jpg 删掉
    for p in glob.glob(os.path.join(DATA, 'icon-*.jpg')):
        if os.path.basename(p) != 'icon-src.jpg' and p != out:
            os.remove(p)
    return raw


def inject(raw, size):
    b64 = base64.b64encode(raw).decode()
    block = ('<!-- App 图标（v2026.404）：只有一张 %d JPEG，由 tools/make_app_icon.py 生成，换图只重跑它，别手改 base64 -->\n'
             '<link rel="icon" type="image/jpeg" sizes="%dx%d" href="data:image/jpeg;base64,%s">' % (size, size, size, b64))
    p = os.path.join(PLAY, 'index.html')
    s = io.open(p, encoding='utf-8').read()
    pat = re.compile(r'<!-- App 图标.*?-->\n(?:<link rel="(?:icon|apple-touch-icon)"[^>]*>\n?)*', re.S)
    if pat.search(s):
        s = pat.sub(block + '\n', s, count=1)
    else:
        anchor = 'viewport-fit=cover">'
        assert s.count(anchor) == 1
        i = s.index(anchor) + len(anchor)
        s = s[:i] + '\n' + block + s[i:]
    io.open(p, 'w', encoding='utf-8').write(s)
    return len(b64)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=SRC_DEFAULT)
    ap.add_argument('--q', type=int, default=45, help='JPEG 质量（默认 45）')
    ap.add_argument('--size', type=int, default=180)
    a = ap.parse_args()
    raw = build(a.src, a.q, a.size)
    n = inject(raw, a.size)
    print('  icon-%d.jpg  %5.1f KB（q=%d, %dx%d, 渐进式, 4:2:0） → base64 %5.1f KB'
          % (a.size, len(raw) / 1024, a.q, a.size, a.size, n / 1024))
    print('  已写入 game/index.html')


if __name__ == '__main__':
    main()
