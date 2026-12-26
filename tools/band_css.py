# -*- coding: utf-8 -*-
"""把事件标题栏纹路的 path 生成 CSS 内联背景，并可写回 index.html。

用法：
    python tools/band_css.py                    # 打印 CSS 声明
    python tools/band_css.py --apply            # 改写 game/index.html
    python tools/band_css.py --apply --c0 '#a0cbb8' --c3 '#193530'

path 来源：tools/band-editor.html 画完点「复制导出」，粘到 tools/band-path.txt。
文件格式固定两段（# 主干 / # 枝 开头的行之后各一行）：

    # 主干
    M4 34 L12.5 39.5 ...
    # 枝
    M143 27.5 ... M171.5 ...

画布 520x46（= .sheet.ev .evhd 的尺寸），viewBox 原样，preserveAspectRatio=none
铺满标题栏。

**线条为什么用 100% 不透明 + 水平渐变**：半透明描边在两线相交处会叠成更亮的一
点，交点全被「点」出来；改成实色后交点与线身同色，看不见。整体明暗改由一条
从左到右的 linearGradient 负责（左亮右暗，向右淡入底色），所以不再需要
stroke-opacity 这个旋钮。

**为什么用 utf8 百分号编码而不是 base64**：这个 URI 要能被人读、被 diff，
改一次坐标不必先跑一遍 base64。只编码 % < > # "。

2026-11-30：主干在 (215,17) 处原先回折 1px 到 (214,15.5)，2x 下是个小疙瘩，
改成垂直落点 (215,15.5)。
"""
import argparse
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH_FILE = os.path.join(ROOT, 'tools', 'band-path.txt')
INDEX = os.path.join(ROOT, 'game', 'index.html')

# 左亮右暗：四档 stop 贴着头带底色的明暗变化（左 #0b1c1e 起、右 #27524a 收）
C0, C1, C2, C3 = '#86b8a4', '#5b8a78', '#30564a', '#1b3830'

# 纹路的**最小横向宽度**（px）。判据：7 字事件标题盒子右端 ≈145px（22 内边距 + 7×17.6），
# 主干第一个折点在 136/520 处，故 136/520×PAT_W ≥ 145 + 余量 → PAT_W ≥ 596。
# 取 600（= `.sheet.ev` 的 max-width），折点 157px、留 12px。
PAT_W = 600


def load_paths():
    s = io.open(PATH_FILE, encoding='utf-8').read()
    main = br = ''
    mode = None
    for line in s.splitlines():
        t = line.strip()
        if not t or t.startswith('//'):
            continue
        if t.startswith('#'):
            low = t.lower()
            mode = 'main' if ('主干' in t or 'trunk' in low) else (
                'br' if ('枝' in t or 'branch' in low) else None)
            continue
        if mode == 'main' and not main:
            main = t
        elif mode == 'br' and not br:
            br = t
    if not main:
        sys.exit('band-path.txt 里没找到主干 path（需要一行以 # 主干 开头）')
    return main, br


def svg(main, br, cols, w):
    # 这里写裸的 #g，由 uri() 统一把 # 编成 %23；写成 %23 会被二次编码成 %2523
    u = 'url(#g)'
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="520" height="46"'
        ' viewBox="0 0 520 46" preserveAspectRatio="none"><defs>'
        '<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="520" y2="0">'
        '<stop offset="0" stop-color="' + cols[0] + '"/>'
        '<stop offset="0.34" stop-color="' + cols[1] + '"/>'
        '<stop offset="0.7" stop-color="' + cols[2] + '"/>'
        '<stop offset="1" stop-color="' + cols[3] + '"/>'
        '</linearGradient></defs>'
        '<g fill="none" stroke="' + u + '" stroke-width="' + fmt(w) + '"'
        ' stroke-linecap="butt" stroke-linejoin="miter">'
        '<path d="' + main + '"/>'
        + ('<path d="' + br + '"/>' if br else '')
        + '</g></svg>')


def fmt(v):
    return ('%.2f' % v).rstrip('0').rstrip('.')


def uri(inner):
    # 括号也要编码：`url(#g)` 里的 ) 会让 check_inline_assets 误判「引号提前闭合」，
    # 而那条检查是构建的硬门槛。
    out = (inner.replace('%', '%25').replace('<', '%3C').replace('>', '%3E')
              .replace('#', '%23').replace('"', '%22')
              .replace('(', '%28').replace(')', '%29'))
    return 'url("data:image/svg+xml;utf8,' + out + '")'


def css_line(u):
    # **横向不跟着容器压缩**（2026-12-01）：`100% 100%` 会让纹路的 x 单位跟着头带宽度走，
    # 窄屏 348px 时折点只剩 91px，7 字标题（固定 145px）就被斜线穿过。
    # 改成 `max(100%,600px) 100%`：宽屏照旧铺满，窄屏保持 600px 宽、右侧溢出被裁——
    # 折点恒在 136/520×600 = 157px，永远在 7 字标题右侧；左端 x=0 仍贴左边界。
    # 第一行是给不认 max() 的旧内核的兜底（只用第一行时折点 156px，同样够）。
    return ('  background-image:' + u +
            ',linear-gradient(180deg,#0b1c1e 0%,#17362f 33%,#27524a 100%);\n'
            '  background-size:' + str(PAT_W) + 'px 100%,auto;\n'
            '  background-size:max(100%,' + str(PAT_W) + 'px) 100%,auto;\n'
            '  background-position:left top,left top;\n'
            '  background-repeat:no-repeat,no-repeat;\n')


def apply_to_index(u):
    s = io.open(INDEX, encoding='utf-8').read()
    m = re.search(r'(\.sheet\.ev \.evhd\{[^}]*\})', s)
    if not m:
        sys.exit('index.html 里找不到 .sheet.ev .evhd 规则')
    old = m.group(1)
    # 消费 image 之后**所有** background-* 行，否则 repeated --apply 会留下上一条 size
    new, n = re.subn(r'  background-image:.*?;\n(  background-[a-z]+:.*?;\n)*',
                     css_line(u), old, count=1, flags=re.S)
    if n == 0:
        sys.exit('替换没命中，检查 .evhd 规则里 background-image 的写法')
    s = s[:m.start(1)] + new + s[m.end(1):]
    io.open(INDEX, 'w', encoding='utf-8', newline='').write(s)
    print('已写入', os.path.relpath(INDEX, ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true', help='写回 game/index.html')
    ap.add_argument('--c0', default=C0, help='左端色（最亮）')
    ap.add_argument('--c1', default=C1)
    ap.add_argument('--c2', default=C2)
    ap.add_argument('--c3', default=C3, help='右端色（最暗，融底色）')
    ap.add_argument('--w', type=float, default=1.0, help='线宽')
    a = ap.parse_args()
    main_p, br_p = load_paths()
    u = uri(svg(main_p, br_p, [a.c0, a.c1, a.c2, a.c3], a.w))
    if a.apply:
        apply_to_index(u)
    else:
        print(css_line(u))


if __name__ == '__main__':
    main()
