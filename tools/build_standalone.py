# -*- coding: utf-8 -*-
"""把 game/ 打包成一个可以直接双击打开的单文件 HTML（输出 dist/中生代01.html）。

为什么需要它：游戏的地图分片是 fetch 加载的，file:// 下会被 CORS 拦掉，
非得起个 http 服务。对"我想发给朋友直接玩一下"的场景，单文件版把 34 帧几何、群落、树、承载力表全部内联，双击就开。

正式发布（路线 A：Electron 桌面版 / Capacitor 移动版）直接加载 game/ 与独立资源文件，不依赖单文件内联。
"""
import base64
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAY = os.path.join(ROOT, 'game')
OUT = os.path.join(ROOT, 'dist', '中生代01.html')

# 切片真正会走到的帧（228 → 66，34 帧，一直到大灭绝）
FRAMES = [228, 223, 218, 213, 208, 203, 198, 193, 188, 183, 178, 173, 168,
          163, 158, 153, 148, 143, 138, 133, 128, 123, 118, 113, 108, 103,
          98, 93, 88, 83, 78, 73, 68, 66]


def read(p):
    return open(p, encoding='utf-8').read()


def main():
    html = read(os.path.join(PLAY, 'index.html'))

    # 1) 数据脚本 → 内联
    blob = []
    for name in ('world', 'tree', 'events', 'ptable', 'music', 'maptex', 'news', 'parts'):
        p = os.path.join(PLAY, 'data', name + '.js')
        if not os.path.exists(p):        # music.js 由 tools/pack_music.py 生成，可能还没跑
            assert name == 'music', '缺少 data/%s.js' % name
            print('  跳过 data/music.js（尚未生成，音乐功能会静默禁用）')
            continue
        blob.append(read(p).strip())
    data_js = '\n'.join(blob)

    # 2) 地图分片 → base64（未压缩的 fNN.bin，单帧 ~60 KB）
    mp = {}
    for ma in FRAMES:
        b = open(os.path.join(PLAY, 'map', 'f%02d.bin' % FRAMES.index(ma)), 'rb').read()
        mp['f%02d.bin' % FRAMES.index(ma)] = base64.b64encode(b).decode()
    maps_js = 'window.__MAPS=' + json.dumps(mp, separators=(',', ':')) + ';'

    # 2.5) 事件卡插图 → data URI（单文件里没有相对路径可依赖）
    # 只收 data/img/ 下的 jpg/png，键是**文件名去扩展名**。默认图约 20 KB。
    imgs = {}
    imgdir = os.path.join(PLAY, 'data', 'img')
    if os.path.isdir(imgdir):
        for fn in sorted(os.listdir(imgdir)):
            ext = os.path.splitext(fn)[1].lower()
            if ext not in ('.jpg', '.jpeg', '.png', '.webp'):
                continue
            mime = 'image/png' if ext == '.png' else 'image/webp' if ext == '.webp' else 'image/jpeg'
            b = open(os.path.join(imgdir, fn), 'rb').read()
            imgs[os.path.splitext(fn)[0]] = 'data:%s;base64,%s' % (mime, base64.b64encode(b).decode())
    maps_js += 'window.__IMG=' + json.dumps(imgs, separators=(',', ':')) + ';'
    print('  插图 %d 张（%.0f KB）' % (len(imgs), sum(len(v) for v in imgs.values()) / 1024))

    game = read(os.path.join(PLAY, 'game.js'))
    # 3) asset() 先查内联表
    #
    # 注入点只认**函数头**，不认里面那行 fetch。2026-11-15 的教训：原来按
    # `const r = await fetch(...)` 整行匹配，我给这行加了 `?v=` 之后匹配静默失败，
    # 单文件里就没有 `__B64`，于是回落到 fetch('map/…') —— 打开是白屏
    # （用户说的"启动不了游戏"）。所以改成锚函数头 + 断言。
    anchor = 'async function asset(name) {'
    assert game.count(anchor) == 1, 'asset() 注入点不唯一，单文件会打坏'
    game = game.replace(anchor, (
        "const __B64 = window.__MAPS || {};\n"
        "function b64bytes(s) {\n"
        "  const bin = atob(s), a = new Uint8Array(bin.length);\n"
        "  for (let i = 0; i < bin.length; i++) a[i] = bin.charCodeAt(i);\n"
        "  return a;\n"
        "}\n"
        "async function asset(name) {\n"
        "  if (__B64[name]) return b64bytes(__B64[name]);   // 单文件版：几何在页面里"
    ), 1)
    assert '__B64[name]' in game, '单文件注入失败'

    # 4) 自动内联 <link rel="stylesheet" href="modules/*.css"> 到 <head>
    css_re = re.compile(
        r'<link\s+[^>]*rel=["\']stylesheet["\'][^>]*href=["\'](modules/[^"\']+\.css)["\'][^>]*/?>'
        r'|<link\s+[^>]*href=["\'](modules/[^"\']+\.css)["\'][^>]*rel=["\']stylesheet["\'][^>]*/?>',
        re.I,
    )
    inlined_css = []

    def _inline_css(m):
        rel = m.group(1) or m.group(2)
        p = os.path.join(PLAY, *rel.split('/'))
        assert os.path.exists(p), '缺少样式文件 %s' % rel
        inlined_css.append(rel)
        return '<style>\n' + read(p).strip() + '\n</style>'

    html = css_re.sub(_inline_css, html)
    if inlined_css:
        print('  内联模块样式 %d 个：%s' % (len(inlined_css), '、'.join(inlined_css)))

    # 5) 换掉 data/*.js、core/*.js、data/clades/*.js、modules/*.js 与 game.js
    game_tag = '<script src="game.js"></script>'
    assert html.count(game_tag) == 1, 'game.js 注入点不唯一，单文件会打坏'
    before, after = html.split(game_tag, 1)

    before = re.sub(r'<script src="data/[a-z]+\.js"></script>\s*', '', before)

    mod_re = re.compile(r'<script src="((?:core|modules|data/clades)/[^"]+\.js|data/(?:i18n_data|scenarios_data)\.js)"></script>\s*')
    pre_mods = []
    post_mods = []

    def _collect_pre_mod(m):
        rel = m.group(1)
        p = os.path.join(PLAY, *rel.split('/'))
        assert os.path.exists(p), '缺少模块脚本 %s' % rel
        pre_mods.append((rel, read(p).strip()))
        return ''

    def _inline_post_mod(m):
        rel = m.group(1)
        p = os.path.join(PLAY, *rel.split('/'))
        assert os.path.exists(p), '缺少模块脚本 %s' % rel
        post_mods.append(rel)
        return '<script>\n' + read(p).strip() + '\n</script>\n'

    before = mod_re.sub(_collect_pre_mod, before)
    after = mod_re.sub(_inline_post_mod, after)

    pre_tags = ''.join('<script>\n' + src + '\n</script>\n' for _, src in pre_mods)
    if pre_mods or post_mods:
        names = [rel for rel, _ in pre_mods] + post_mods
        print('  内联模块脚本 %d 个：%s' % (len(names), '、'.join(names)))

    html = (
        before
        + '<script>' + data_js + '</script>\n'
        + '<script>' + maps_js + '</script>\n'
        + pre_tags
        + '\n<script>' + game + '</script>'
        + after
    )

    leftover_scripts = re.findall(r'<script\s+[^>]*src=["\']([^"\']+)["\']', html, re.I)
    assert not leftover_scripts, '单文件仍残留未内联脚本：%s' % leftover_scripts
    leftover_css = re.findall(r'<link\s+[^>]*rel=["\']stylesheet["\'][^>]*href=["\']([^"\']+)["\']', html, re.I)
    assert not leftover_css, '单文件仍残留未内联样式：%s' % leftover_css

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(html)
    print('%s  %.1f MB' % (OUT, os.path.getsize(OUT) / 1e6))


if __name__ == '__main__':
    main()
