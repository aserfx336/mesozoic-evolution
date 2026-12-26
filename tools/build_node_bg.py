# -*- coding: utf-8 -*-
"""把「进化节点贴图」里的剪影转成游戏用的节点底图。

素材约定（2026-11-21 起两批都一样）：
  - **360×360** PNG，剪影 + 透明底，没有白色；
  - 文件名就是节点 id（中文），不需要额外映射表。

产物：`game/data/img/n_<节点id>.png`（156×156）

**填图规矩（2026-11-23 定版，改图必须守）**

1. **统一一个缩放系数**：`156 / 360 = 0.433333…`，45 张全部用这同一个数。
   不做「每张各自归一」——每个节点的剪影跟原素材保持**同一个比例关系**，
   大图就是大、小图就是小，互不追赶。
2. **整画布缩放，不裁边**：360² 整张缩到 156²，画布四边**精确**落在内环上
   （正方形 → 正方形，宽高同一个因子，四边同时重合，无变形）。
   画布里的空白**原样保留**——那是素材的一部分，不是要修掉的边距。
   旧版做过 `trim`（裁到剪影包围盒再放大），那会让每张图的长边都变成 156，
   等于**改写了作者画的大小关系**；已废弃。
3. **RGB 一律纯黑 `(0,0,0)`**：只取 alpha 当形状，RGB 全部覆盖成黑。
   渲染其实只看 alpha（`.ic.pic::after` 用 `mask` + `background:var(--nink)`
   上色，文件 RGB 到不了屏幕），但文件本身也必须纯黑。

**尺寸为什么是 156**：节点方块 88px − `.ic` 边框 2×1 − `inset` 2×4 =
**78 CSS px** 可绘制区，DPR2 即 156 设备像素。产物 156² 与内环等大，
`mask: center/contain` 下正方形图铺满正方形区域，四边零间隙。

**「各格剪影大小不同」不是 bug**：源图剪影在 360 画布里的占比本来就不同
（长边 261–360，即 72%–100%）。统一系数缩放后这个差异被**如实保留**：
`散热调节` 缩后长边 113px、`近身压制` 156px。这正是「忠实原素材」的含义。
如果希望它们在画面上看起来一样大，那不是缩放问题，是**素材要在画布里
统一构图**（把每个剪影都画到同一占比）。

用法：
    python312 tools/build_node_bg.py                       # 生存进化（默认目录）
    python312 tools/build_node_bg.py --src <目录>           # 指定素材目录
    python312 tools/build_node_bg.py --src <目录> --skip-existing

加完图记得把节点 id 补进 `game/game.js` 的 `NODE_BG`，再 build_standalone
（后者会 glob 整个 `img/` 内联进 `__IMG`，图本身不需要另外登记）。
"""
import argparse
import glob
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DST = os.path.join(ROOT, 'game', 'data', 'img')
DEFAULT_SRC = r'C:/Users/heche/Desktop/进化节点贴图/生存进化'

INK = (0, 0, 0)          # 规矩 ③：纯黑
SRC_CANVAS = 360         # 素材画布边长（规矩 ① 的分母）
CANVAS = 156             # 78 CSS px 内环 × DPR2
SCALE = CANVAS / SRC_CANVAS   # 0.433333…，**全局唯一**缩放系数

# 源文件名 → 节点 id 的例外映射。默认两者相同（文件名就是节点 id）。
# `三指对握`（素材）↔ `对握三指`（节点，v2026.44 起的 id）：词序相反，只能在这里掰正；
# **不改用户桌面上的源文件名**，也不改节点 id（它被 theropod_routes 大量引用）。
ALIAS = {'三指对握': '对握三指'}


def convert(src, out):
    """整画布按统一系数缩放。返回 (状态, 说明)。"""
    im = Image.open(src).convert('RGBA')
    if im.size != (SRC_CANVAS, SRC_CANVAS):
        return ('size', '%dx%d（要求 %dx%d）' % (im.size + (SRC_CANVAS, SRC_CANVAS)))
    a = im.getchannel('A')
    if a.getbbox() is None:
        return ('empty', '整张透明')

    # RGB 全部换成纯黑，只保留 alpha 当形状
    solid = Image.new('RGBA', im.size, INK + (255,))
    solid.putalpha(a)

    # 规矩 ①②：整张画布按同一系数缩放，不裁边、不居中重排
    n = int(round(SRC_CANVAS * SCALE))
    solid = solid.resize((n, n), Image.LANCZOS)

    cv = Image.new('RGBA', (CANVAS, CANVAS), (0, 0, 0, 0))
    cv.alpha_composite(solid, ((CANVAS - n) // 2, (CANVAS - n) // 2))
    cv.save(out, optimize=True)

    # 剪影在产物里的实际占位，便于核对「统一系数」
    bb = solid.getchannel('A').getbbox()
    return ('ok', '%dx%d 剪影 → %dx%d' % (bb[2] - bb[0], bb[3] - bb[1],
                                          CANVAS, CANVAS))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=DEFAULT_SRC)
    ap.add_argument('--skip-existing', action='store_true')
    a = ap.parse_args()

    if not os.path.isdir(a.src):
        sys.exit('源目录不存在：' + a.src)
    files = sorted(glob.glob(os.path.join(a.src, '*.png')))
    if not files:
        sys.exit('源目录里没有 png：' + a.src)

    print('统一缩放系数 %.6f（%d → %d）' % (SCALE, SRC_CANVAS, CANVAS))
    done = skipped = 0
    total = 0
    for f in files:
        raw = os.path.splitext(os.path.basename(f))[0]
        name = ALIAS.get(raw, raw)
        if name != raw:
            print('  · %s → %s（别名）' % (raw, name))
        out = os.path.join(DST, 'n_%s.png' % name)
        if a.skip_existing and os.path.exists(out):
            skipped += 1
            continue
        st, msg = convert(f, out)
        if st != 'ok':
            print('  ✗ %-10s %s' % (name, msg))
            continue
        sz = os.path.getsize(out)
        total += sz
        done += 1
        print('  %-10s %-22s %5.1f KB' % (name, msg, sz / 1024))

    print('生成 %d 张（跳过 %d），合计 %.1f KB' % (done, skipped, total / 1024))


if __name__ == '__main__':
    main()
