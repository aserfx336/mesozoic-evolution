# -*- coding: utf-8 -*-
"""把 ogg 曲目打包成 game/data/music.js（base64 内嵌）。

为什么要内嵌：交付物是**单文件 HTML**，双击就能玩；音乐不能靠旁边放一堆 ogg。
曲目来自 `C:/Users/heche/Documents/Trae-CN/temp_20261023_01/game/audio/`
（同目录的 manifest.json 给出 id / 中文标题 / 时长）。

用法：
    python tools/pack_music.py             # 按 TRACKS 打包
    python tools/pack_music.py 13 05       # 临时指定曲目
    python tools/pack_music.py --list      # 只看清单，不写文件

**只收列进去的曲目**：每首 1–2 MB，base64 后 ×1.33，全收 14 首会让成品涨 20 MB。
要加曲目就改 TRACKS 再跑一次。

产物结构：
    window.MUSIC = [{id, title, dur, mime, b64}, ...]
    b64 是**裸 base64**（不带 data: 前缀），播放端自己拼 Blob —— 见 game.js 的 MusicPlayer。
"""
import base64
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = 'C:/Users/heche/Documents/Trae-CN/temp_20261023_01/game/audio'
OUT = os.path.join(ROOT, 'game', 'data', 'music.js')

# 已收录的曲目（按播放顺序；随机模式会打乱）
# v2026.324：13「通用循环」撤掉，换成作者新写的 14「战争使者」。
# v2026.417：14 换成新版「无尽的尾声」；新增 15「极盛之寂灭」（已做响度匹配，与 14 同为约 -29.4 LUFS）。
TRACKS = ['14', '15']


def load_manifest():
    p = os.path.join(SRC, 'manifest.json')
    if not os.path.exists(p):
        return {}
    return {x['id']: x for x in json.load(io.open(p, encoding='utf-8'))}


def build(ids):
    man = load_manifest()
    out = []
    for i in ids:
        p = os.path.join(SRC, '%s.ogg' % i)
        if not os.path.exists(p):
            print('  跳过 %s：文件不存在' % i)
            continue
        raw = open(p, 'rb').read()
        meta = man.get(i, {})
        out.append({
            'id': i,
            'title': meta.get('title') or ('曲目 ' + i),
            'dur': round(float(meta.get('dur') or 0), 2),
            'mime': 'audio/ogg',
            'b64': base64.b64encode(raw).decode('ascii'),
        })
        print('  %s  %-8s %6.2f s  %5.1f MB → %5.1f MB (b64)'
              % (i, out[-1]['title'], out[-1]['dur'], len(raw) / 1e6, len(out[-1]['b64']) / 1e6))
    return out


def main():
    argv = [a for a in sys.argv[1:] if not a.startswith('-')]
    if '--list' in sys.argv:
        for i, m in sorted(load_manifest().items()):
            print('%s  %-10s %6.1f s' % (i, m['title'], m['dur']))
        return
    ids = argv or TRACKS
    tracks = build(ids)
    if not tracks:
        print('没有可打包的曲目')
        sys.exit(1)
    js = ('// 由 tools/pack_music.py 生成，**不要手改**。\n'
          '// 换曲目：改 TRACKS 再跑一次；播放逻辑在 game.js 的 MusicPlayer。\n'
          'window.MUSIC=' + json.dumps(tracks, ensure_ascii=False, separators=(',', ':')) + ';\n')
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(js)
    print('%s  %.1f MB  %d 首' % (OUT, os.path.getsize(OUT) / 1e6, len(tracks)))


if __name__ == '__main__':
    main()
