# -*- coding: utf-8 -*-
"""检查 index.html 里内联的 data URI 资源是否完整。

**为什么需要它**：CSS 里的字符串一旦少了结尾引号，`url("data:...` 会进入「未闭合字符串」
状态，解析器一路吞到下一个 `"` 才收手——后面所有规则整段失效。症状是「游戏不显示 /
某个界面样式全乱」，但**构建不报错、冒烟也不报错**（冒烟测的是 JS，不是 CSS）。

2026-11-18 就这样踩过一次：替换 `#evoBtn` 底图时把 `")` 里的引号一起切掉了，
结果按钮没图、进化界面样式也一起崩。

用法：
    python tools/check_inline_assets.py            # 查 game/index.html
    python tools/check_inline_assets.py some.html  # 查指定文件

退出码 0 = 通过，1 = 有问题。
"""
import base64
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# base64 的魔数：用于确认「解码出来真的是这种图」，而不是把别的文件塞进来
MAGIC = {
    'png': b'\x89PNG\r\n\x1a\n',
    'jpeg': b'\xff\xd8\xff',
    'jpg': b'\xff\xd8\xff',
    'gif': b'GIF8',
    'webp': b'RIFF',
}


def check(path):
    s = io.open(path, encoding='utf-8').read()
    bad = []

    # 1) 有引号的 url( 必须真的是 url("...")：第一个右括号不能出现在第一个引号之前
    for m in re.finditer(r'url\(\s*"', s):
        q = s.find('"', m.end())
        p = s.find(')', m.end())
        if q == -1 or (p != -1 and p < q):
            line = s.count('\n', 0, m.start()) + 1
            bad.append('第 %d 行：url(" 少了结尾引号（右括号跑到引号前面）' % line)

    # 2) 每个 url("data:image/...") 都要能解码、且文件头对得上
    pat = re.compile(r'url\(\s*"(data:image/([A-Za-z]+);base64,([A-Za-z0-9+/=]+))"\s*\)')
    n = 0
    for m in pat.finditer(s):
        n += 1
        mime, payload = m.group(2).lower(), m.group(3)
        line = s.count('\n', 0, m.start()) + 1
        if len(payload) % 4:
            bad.append('第 %d 行：%s base64 长度 %d 不是 4 的倍数'
                       % (line, mime, len(payload)))
            continue
        try:
            raw = base64.b64decode(payload, validate=True)
        except Exception as e:
            bad.append('第 %d 行：%s base64 解码失败（%s）' % (line, mime, e))
            continue
        sig = MAGIC.get(mime)
        if sig and not raw.startswith(sig):
            bad.append('第 %d 行：%s 文件头不对（实际 %r）' % (line, mime, raw[:8]))
            continue
        print('  ok  第 %-5d 行  %-5s %8d 字节' % (line, mime, len(raw)))

    # 3) <style> 块里双引号总数必须是偶数（奇数 = 必有未闭合字符串）
    for m in re.finditer(r'<style[^>]*>(.*?)</style>', s, re.S):
        seg = m.group(1)
        if seg.count('"') % 2:
            line = s.count('\n', 0, m.start(1)) + 1
            bad.append('第 %d 行起的 <style> 块：双引号 %d 个（奇数），必有未闭合字符串'
                       % (line, seg.count('"')))

    print('%s：%d 个内联图，%d 个问题' % (os.path.basename(path), n, len(bad)))
    for b in bad:
        print('  ✗ ' + b)
    return not bad


def main():
    argv = [a for a in sys.argv[1:] if not a.startswith('-')]
    p = argv[0] if argv else os.path.join(ROOT, 'game', 'index.html')
    sys.exit(0 if check(p) else 1)


if __name__ == '__main__':
    main()
