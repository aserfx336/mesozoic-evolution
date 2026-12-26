# -*- coding: utf-8 -*-
"""节点底图自检：守「填图规矩」，任何一条破就让提交前红。

规矩来源：tools/build_node_bg.py 头部 + docs/前端规范.md 九点八。

  ① 尺寸 = 156×156（78 CSS px 内环 × DPR2）
  ② RGB 纯黑 (0,0,0)——渲染只读 alpha，但文件本身也必须是黑
  ③ **统一系数、忠实原画布**：产物留白 == 源图留白 × (156/360)，容差 1px。
     这条同时保证「没有 trim、没有被居中重排、没有各自归一」——
     旧版 `trim` 的做法会让留白对不上（长边被强行拉成 156），在这里会红。

源图目录不可访问时跳过 ③（只查 ①②），并打一行提示——换机器时不至于全红。

用法：
    py -3.12 tools/check_node_bg.py
返回码：0 = 全通过；1 = 有问题（逐条打印）
"""
import glob
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_node_bg import ALIAS      # 源文件名 → 节点 id 的例外映射，与生成端共用一份

CANVAS = 156
SRC_CANVAS = 360
SCALE = CANVAS / SRC_CANVAS
IMG_DIR = os.path.join('game', 'data', 'img')
SRC_DIRS = [r'C:/Users/heche/Desktop/进化节点贴图/生存进化',
            r'C:/Users/heche/Desktop/进化节点贴图/四肢进化']
ALPHA_MIN = 8          # 两端用同一个阈值读 bbox，否则淡晕会让口径差 3px


def box(im):
    a = im.getchannel('A')
    return a.point(lambda v: 255 if v >= ALPHA_MIN else 0).getbbox()


def main():
    files = sorted(glob.glob(os.path.join(IMG_DIR, 'n_*.png')))
    if not files:
        print('没找到节点底图：%s' % IMG_DIR)
        return 1

    srcmap = {}
    for d in SRC_DIRS:
        if os.path.isdir(d):
            for f in glob.glob(os.path.join(d, '*.png')):
                raw = os.path.basename(f)[:-4]
                srcmap[ALIAS.get(raw, raw)] = f      # 别名对到节点 id

    bad = []
    rows = []
    for f in files:
        name = os.path.basename(f)[2:-4]
        im = Image.open(f).convert('RGBA')
        if im.size != (CANVAS, CANVAS):
            bad.append('%-12s 尺寸 %s ≠ %d' % (name, im.size, CANVAS))
            continue
        bb = box(im)
        if not bb:
            bad.append('%-12s 整张透明' % name)
            continue
        got = (bb[0], bb[1], CANVAS - bb[2], CANVAS - bb[3])

        # ② 纯黑：降采样后抽查不透明像素
        tiny = im.resize((39, 39), Image.NEAREST)
        ta = tiny.getchannel('A')
        nonblack = sum(1 for y in range(39) for x in range(39)
                       if ta.getpixel((x, y)) >= 128
                       and tiny.getpixel((x, y))[:3] != (0, 0, 0))
        if nonblack:
            bad.append('%-12s 有 %d 个非纯黑像素（1/16 采样）' % (name, nonblack))

        # ③ 统一系数 + 忠实画布
        sf = srcmap.get(name)
        if sf:
            sbb = box(Image.open(sf).convert('RGBA'))
            if sbb:
                src = (sbb[0], sbb[1], SRC_CANVAS - sbb[2], SRC_CANVAS - sbb[3])
                exp = tuple(round(v * SCALE) for v in src)
                d = max(abs(got[i] - exp[i]) for i in range(4))
                if d > 1:
                    bad.append('%-12s 留白 %s ≠ 源×%.3f = %s（差 %d）'
                               % (name, got, SCALE, exp, d))
        rows.append((name, got, (bb[2] - bb[0], bb[3] - bb[1])))

    print('%-12s %-22s %s' % ('节点', '留白 左/上/右/下', '剪影'))
    for n, g, s in sorted(rows, key=lambda x: -(x[1][0] + x[1][2])):
        print('%-12s %-22s %dx%d' % (n, '%d/%d/%d/%d' % g, s[0], s[1]))

    print('\n共 %d 张' % len(files))
    if not srcmap:
        print('（源图目录不可访问，已跳过「统一系数」校验）')
    if bad:
        print('\n✗ %d 处不符：' % len(bad))
        for x in bad:
            print('  ' + x)
        return 1
    print('✓ 尺寸 / 纯黑 / 统一系数忠实画布 全部通过')
    return 0


if __name__ == '__main__':
    sys.exit(main())
