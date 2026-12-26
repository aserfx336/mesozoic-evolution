# -*- coding: utf-8 -*-
"""按页面实际用字重建 LXGW WenKai 的子集，并写回 index.html 的内联 base64。

为什么需要它：`game/index.html` 里的文楷是**子集字体**（当时 2157 字形）。
后来新加的文案里有近百个字不在子集里，浏览器回退到系统字体——同一行里其余字是
楷体，那几个字却来自黑体，看起来就是「个别字沉下去、还变粗」。

用法：
    python tools/build_font_subset.py --font .fontwork/wenkai.ttf [--dry-run]

参数 `--font` 是**完整版**文楷（ttf/otf/woff2 都行）。脚本会：
  1. 扫 index.html / game.js / data/*.js 的全部文案字符（剔除 base64）；
  2. 补上 ASCII 可打印字符与常用标点；
  3. pyftsubset 生成 woff2（保留默认 layout features，丢弃 hinting）；
  4. 校验字符覆盖率为 100%，再替换 index.html 里的 base64；
  5. 打印体积变化。

不要拿它去子集 Zalando Sans（那是可变字体，weight 100–900，另有用途）。
"""
import io
import os
import re
import sys
import base64
import subprocess
import tempfile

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

# 界面会用到、但文案统计里不一定出现的基础字符
EXTRA = ''.join(chr(c) for c in range(0x20, 0x7F))
EXTRA += '　—–…“”‘’《》〈〉【】（）·※→←↑↓×÷±≤≥°′″‰§¶'
EXTRA += '①②③④⑤⑥⑦⑧⑨⑩'


def strip_b64(s):
    return re.sub(r'base64,[A-Za-z0-9+/=]{100,}', '', s)


def is_cjk(ch):
    o = ord(ch)
    return 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF


def collect_chars(family='wenkai'):
    """wenkai：页面全部字符（汉字 + 符号 + ASCII）。
    zalando：只收**非汉字**字符，外加全量 ASCII——拉丁字体不该带上汉字，
    也不该因为文案里暂时没出现某个字母，就在以后加英文时回退。"""
    chars = set(EXTRA)
    if family == 'zalando':      # EXTRA 里也有全角空格/中文标点，这些都归文楷
        chars = {c for c in chars if not is_cjk(c) and c != '\u3000'}
    for p in [HTML] + SRC:
        s = strip_b64(io.open(p, encoding='utf-8').read())
        for ch in s:
            if ord(ch) < 0x20 or ord(ch) > 0xFFFF:
                continue
            if family == 'zalando' and (is_cjk(ch) or ch == '\u3000'):
                continue          # 全角空格属中文排版，交给文楷
            chars.add(ch)
    return ''.join(sorted(chars))


def inline_font_bytes(family='LXGW WenKai'):
    s = io.open(HTML, encoding='utf-8').read()
    m = re.search(r"@font-face\{font-family:'%s'.*?base64,([A-Za-z0-9+/=]+)\)"
                  % re.escape(family), s, re.S)
    return base64.b64decode(m.group(1)) if m else b''


def main():
    args = sys.argv[1:]
    dry = '--dry-run' in args
    if '--font' not in args:
        raise SystemExit('用法：python tools/build_font_subset.py --font <完整字体路径> [--family zalando]')
    src = args[args.index('--font') + 1]
    family = 'wenkai'
    if '--family' in args:
        family = args[args.index('--family') + 1]
    fam_name = {'wenkai': 'LXGW WenKai', 'zalando': 'Zalando Sans'}[family]

    chars = collect_chars(family)
    old = inline_font_bytes(fam_name)
    print('[%s] 文案字符 %d 个；现有内联字体 %.0f KB'
          % (fam_name, len(chars), len(old) / 1024))

    fd, txt = tempfile.mkstemp(suffix='.txt')
    with io.open(fd, 'w', encoding='utf-8') as fh:
        fh.write(chars)
    fd2, out = tempfile.mkstemp(suffix='.woff2')
    os.close(fd2)

    cmd = ['pyftsubset', src, '--text-file=' + txt, '--flavor=woff2',
           '--output-file=' + out, '--no-hinting', '--desubroutinize',
           '--name-IDs=*', '--drop-tables+=DSIG']
    print('  ' + ' '.join(cmd[:2]) + ' …')
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        # pyftsubset 可能不在 PATH：退回 python -m fontTools.subset
        r2 = subprocess.run([sys.executable, '-m', 'fontTools.subset'] + cmd[1:],
                            capture_output=True, text=True)
        if r2.returncode != 0:
            raise SystemExit('子集化失败：\n' + (r.stderr or '') + (r2.stderr or ''))
    new = io.open(out, 'rb').read()
    os.unlink(txt)
    os.unlink(out)

    # 校验覆盖
    from fontTools.ttLib import TTFont
    avail = set(TTFont(src).getBestCmap())     # 完整字体到底有什么
    fd3, chk = tempfile.mkstemp(suffix='.woff2')
    os.write(fd3, new)
    os.close(fd3)
    have = set(TTFont(chk).getBestCmap())
    os.unlink(chk)
    # 只强制覆盖「正文会读到的字」：汉字、全角标点、ASCII 可打印字符。
    # 装饰符号（◈ ☄ ✕ ❚ ❮ ❯ 这类）文楷和 Zalando 都没有，本来就由系统符号字体渲染，
    # 硬塞进子集只会让 pyftsubset 白忙——它们不影响排版的一致性。
    def must(ch):
        o = ord(ch)
        if family == 'zalando':
            # Zalando 只管非中文：ASCII 必须全有；其余只查"完整字体本来就提供"的字符
            # （※ ℃ ∪ 这类它压根没有，由文楷渲染；全角标点是中文标点，也归文楷）。
            return 0x20 <= o <= 0x7E or ord(ch) in avail
        return (0x20 <= o <= 0x7E or 0x4E00 <= o <= 0x9FFF or
                0x3400 <= o <= 0x4DBF or 0x3000 <= o <= 0x303F or 0xFF00 <= o <= 0xFF65)
    miss = [c for c in chars if must(c) and ord(c) not in have]
    if miss:
        raise SystemExit('子集仍有 %d 个字符缺失：%s' % (len(miss), ''.join(miss[:40])))
    skip = [c for c in chars if not must(c) and ord(c) not in have]
    if skip:
        print('  提示：%d 个装饰符号不由文楷提供（走系统符号字体）：%s'
              % (len(skip), ''.join(skip)))

    print('新字体 %.0f KB（字形 %d），覆盖 100%%' % (len(new) / 1024, len(have)))
    if dry:
        print('--dry-run：未写回')
        return
    if len(new) >= len(old):
        print('⚠ 新字体没有变小，仍然写回（覆盖比体积重要）')

    b64 = base64.b64encode(new).decode()
    s = io.open(HTML, encoding='utf-8').read()
    pat = re.compile(r"(@font-face\{font-family:'%s'.*?base64,)([A-Za-z0-9+/=]+)(\))"
                     % re.escape(fam_name), re.S)
    if not pat.search(s):
        raise SystemExit('index.html 里找不到 %s 的 base64，未写回' % fam_name)
    s2 = pat.sub(lambda m: m.group(1) + b64 + m.group(3), s, count=1)
    io.open(HTML, 'w', encoding='utf-8', newline='\n').write(s2)
    print('已写回 index.html：index.html %.0f KB → %.0f KB'
          % (len(s) / 1024, len(s2) / 1024))


if __name__ == '__main__':
    main()
