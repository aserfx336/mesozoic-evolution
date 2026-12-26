# -*- coding: utf-8 -*-
"""检查内联字体有没有覆盖页面文案里的每一个字。

背景（2026-11-19）：`LXGW WenKai` 是**子集字体**（当时 2157 字形 / 1997 汉字），
后来新加的文案里有 91 个字不在里面，浏览器就回退到 `Microsoft YaHei`（黑体）——
同一行里其余字是楷体，那几个字显得「沉下去、还变粗」。肉眼很难定位是哪个字，
所以做成工具：改完文案跑一次，缺字为 0 才算完。

用法：
    python tools/check_font_coverage.py            # 查 index.html 里内联的文楷
    python tools/check_font_coverage.py --font x.woff2
    python tools/check_font_coverage.py --quiet    # 只在有缺字时输出

退出码 1 = 有缺字。加 `--strict-punct` 会把全角标点也算进去（默认已经算）。
"""
import io
import os
import re
import sys
import base64
import tempfile
import collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, 'game', 'index.html')


def collect_sources():
    out = [os.path.join(ROOT, 'game', 'game.js')]
    for rel in (
        os.path.join('game', 'data'),
        os.path.join('game', 'core'),
        os.path.join('game', 'modules'),
        os.path.join('game', 'data', 'clades'),
    ):
        d = os.path.join(ROOT, rel)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if f.endswith('.js'):
                out.append(os.path.join(d, f))
    return out


SRC = collect_sources()


def inline_font_bytes(family='LXGW WenKai'):
    """从 index.html 里抠出 @font-face 的 woff2 字节。"""
    s = io.open(HTML, encoding='utf-8').read()
    m = re.search(r"@font-face\{font-family:'%s'.*?base64,([A-Za-z0-9+/=]+)\)"
                  % re.escape(family), s, re.S)
    if not m:
        raise SystemExit('找不到 %s 的内联字体，检查 index.html 的 @font-face' % family)
    return base64.b64decode(m.group(1))


def cmap_of(path):
    from fontTools.ttLib import TTFont
    f = TTFont(path)
    return set(f.getBestCmap())


def strip_b64(s):
    # 音频/字体/插图都是 base64 内联，不剔掉会把随机字符当成文案
    s = re.sub(r'base64,[A-Za-z0-9+/=]{100,}', '', s)
    # 注释不是文案：CSS 的 /* … */ 和 JS 的行注释都不该逼字体去覆盖。
    # 2026-11-20 踩过：只在 CSS 注释里写了「遮罩」「棋盘」，工具就报缺字，
    # 白白重做一次子集。剔掉注释后，这个检查只为**真的会显示在屏幕上的字**负责。
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(?m)^\s*//.*$', '', s)
    return s


def is_text_char(ch):
    o = ord(ch)
    return (0x3000 <= o <= 0x303F or      # CJK 标点
            0x4E00 <= o <= 0x9FFF or      # 汉字
            0xFF00 <= o <= 0xFF65 or      # 全角符号
            0x3400 <= o <= 0x4DBF)        # 扩展 A


def main():
    args = sys.argv[1:]
    quiet = '--quiet' in args
    font = None
    if '--font' in args:
        font = args[args.index('--font') + 1]
    if font:
        have = cmap_of(font)
    else:
        tmp = tempfile.NamedTemporaryFile(suffix='.woff2', delete=False)
        tmp.write(inline_font_bytes())
        tmp.close()
        try:
            have = cmap_of(tmp.name)
        finally:
            os.unlink(tmp.name)

    want = collections.Counter()
    where = {}
    for p in [HTML] + SRC:
        s = strip_b64(io.open(p, encoding='utf-8').read())
        c = collections.Counter(ch for ch in s if is_text_char(ch))
        want.update(c)
        for ch in c:
            where.setdefault(ch, set()).add(os.path.basename(p))

    missing = {ch: n for ch, n in want.items() if ord(ch) not in have}
    total = sum(missing.values())

    if not quiet or missing:
        print('字体字形 %d，文案用字 %d，缺 %d 种（共出现 %d 次）'
              % (len(have), len(want), len(missing), total))
    if missing:
        top = sorted(missing.items(), key=lambda t: -t[1])
        print('缺字：' + ''.join(ch for ch, _ in top))
        print('频次：' + ' '.join('%s%d' % (ch, n) for ch, n in top[:30]))
        per = collections.Counter()
        for ch in missing:
            for f in where.get(ch, []):
                per[f] += 1
        for f, n in per.most_common():
            print('  %-16s 缺 %d 种' % (f, n))
        print('\n→ 这些字会回退到系统楷体/黑体，和文楷不同形、不同基线。')
        print('  重跑子集：pyftsubset 完整字体 --text-file=chars.txt --flavor=woff2')
        return 1
    if not quiet:
        print('✓ 无缺字')
    return 0


if __name__ == '__main__':
    sys.exit(main())
