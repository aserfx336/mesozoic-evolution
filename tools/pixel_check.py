# -*- coding: utf-8 -*-
"""像素核验：把「格子上是什么」和「屏幕上画的是什么」对齐。

判据（`check_*_vs_*.py`）用的是栅格与矢量的**数据**，玩家看的是**像素**。
两者必须一致，否则判据查的是另一张图——v2.156 就出过这种分叉：
掩膜说华南是海、页面上却明明画着陆地。

做法：用 puppeteer 打开页面，在页内调 `proj/SX/SY` 拿到某经纬度的屏幕坐标，
把它写回页面，再截图；然后读那张 PNG 的像素，按颜色分类：

  陆地色 (#42503f 附近) / 浅海蓝 (rgba 46,124,158 叠在背景上) / 背景深海 (#0d1a26)

用法：
    python tools/pixel_check.py 98 108.7 37.9 105 30 20 33
        → 每个三元组是 ma lon lat
"""

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE = 'file:///' + os.path.join(ROOT, 'docs', 'game-map-continuous.html').replace('\\', '/')
SHOT = os.path.join(HERE, 'shot.js')

# 与页面一致的三色
LAND = (66, 80, 63)          # #42503f
SEA_BG = (13, 26, 38)        # #0d1a26
SHELF = (30, 74, 96)         # 46,124,158 @0.8 叠在背景上 ≈ (38,104,134)*0.8+…


def cls(px):
    r, g, b = px
    if abs(r - LAND[0]) < 26 and abs(g - LAND[1]) < 26 and abs(b - LAND[2]) < 26:
        return 'land'
    if b > r + 20 and b > 60:
        return 'shelf' if (b > 90 and g > 55) else 'sea'
    if b > r and b > 30:
        return 'sea'
    return 'other(%d,%d,%d)' % (r, g, b)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    q = sys.argv[1:]
    tri = [(float(q[i]), float(q[i + 1]), float(q[i + 2]))
           for i in range(0, len(q), 3)]
    from PIL import Image
    png = os.path.join(tempfile.gettempdir(), '_px.png')
    for ma, lon, lat in tri:
        js = ("(function(){ma=%g; sync(); draw();"
              "var p=proj(%g,%g); var b=seawayBuf(ma);"
              "var key=(typeof frameKey==='function')?null:null;"
              "var r=Math.round(90-%g), c=Math.round((%g+180))%%360;"
              "var v=b?b[r*360+c]:null;"
              "return JSON.stringify({x:SX(p[0]),y:SY(p[1]),"
              "dpr:dpr,cw:cv.width,ch:cv.height,v:v});})()"
              % (ma, lon, lat, lat, lon))
        out = subprocess.run(['node', SHOT, PAGE, png, js, '900'],
                             capture_output=True, text=True)
        txt = [ln[6:] for ln in out.stdout.splitlines() if ln.startswith('EVAL: ')]
        if not txt:
            print('%s 截图失败：%s' % (ma, out.stdout[-300:] + out.stderr[-300:]))
            continue
        info = json.loads(json.loads(txt[-1]))
        im = Image.open(png).convert('RGB')
        x = int(info['x'] * info['dpr'])
        y = int(info['y'] * info['dpr'])
        px = im.getpixel((x, y)) if (0 <= x < im.width and 0 <= y < im.height) else None
        want = {0: 'sea', 1: 'shelf', 2: 'land', 3: 'sea'}.get(info.get('v'), '?')
        got = cls(px) if px else '出界'
        flag = '' if (got == want or (want == 'land' and got == 'land')
                      or (want == 'sea' and got == 'sea')
                      or (want == 'shelf' and got == 'shelf')) else '  ← 与数据不符'
        print('%5.0f Ma (%7.1f,%6.1f) 屏幕(%4d,%4d) 数据 %s 像素%s %s%s'
              % (ma, lon, lat, x, y, want, px, got, flag))


if __name__ == '__main__':
    main()
