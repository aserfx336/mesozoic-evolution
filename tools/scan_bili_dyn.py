# -*- coding: utf-8 -*-
"""扫描「木艹每的动态」网页存档，抽取动态正文与拉丁双名。

源目录只读，不修改。输出 data/bili_dyn_2026.json。

用法：python tools/scan_bili_dyn.py [源目录]
"""
import io
import json
import os
import re
import sys
import html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\heche\Desktop\2026符合条件的新物种或有用消息'
OUT = os.path.join(ROOT, 'data', 'bili_dyn_2026.json')

UI = ('消息回复我的', '经验值', '谷歌必应', '购买套餐', '确定 经验值', '回复 @',
      '发布于', '编辑于', '展开', '收起', '查看更多', '翻译', '复制', '举报', '分享',
      '来自', '点击', '登录', '注册', '关注', '粉丝', '动态', '投稿', '专栏', '合集')
TS = re.compile(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$')

# 拉丁双名：属名首字母大写 + 种加词全小写，允许中间有空格
BINOM = re.compile(r'\b([A-Z][a-z]{2,}(?:osaurus|ceratops|raptor|don|therium|suchus|chelys|'
                   r'pteryx|ornis|mimus|titan|dromeus|gnathus|rhynchus|dactylus|cephalus|'
                   r'saurus|podus|lepis|mys|ops|pus|yx|ys|us|um|a|is|e|o))\s+([a-z][a-z-]{3,})\b')
GENUS = re.compile(r'\b([A-Z][a-z]{3,})\b')


def paras(path):
    s = io.open(path, encoding='utf-8', errors='ignore').read()
    s = re.sub(r'<script[\s\S]*?</script>', ' ', s)
    s = re.sub(r'<style[\s\S]*?</style>', ' ', s)
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = re.sub(r'</(p|div|h\d|li|section|article)>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = H.unescape(s)
    out = []
    for x in s.split('\n'):
        x = re.sub(r'\s+', ' ', x).strip()
        if len(x) < 30 or TS.match(x):
            continue
        if any(u in x for u in UI) and len(x) < 120:
            continue
        out.append(x)
    return out


def main():
    files = sorted([f for f in os.listdir(SRC) if f.endswith('.html')],
                   key=lambda f: (len(f), f))
    print('文件 %d 个' % len(files))
    recs = []
    for f in files:
        ps = paras(os.path.join(SRC, f))
        body = [p for p in ps if len(p) > 60]
        # 取最长的一段作为该页的动态正文（B 站长动态会拆多段，取全部长段）
        if not body:
            continue
        recs.append(dict(file=f, paras=ps, long=body))
    print('有正文的页 %d' % len(recs))
    # 汇总长段落
    allp = []
    for r in recs:
        allp.extend(r['long'])
    print('长段落 %d 条' % len(allp))
    for p in allp[:6]:
        print('  ·', p[:120])
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(dict(files=len(files), recs=recs), ensure_ascii=False, indent=1))
    print('→', OUT)


if __name__ == '__main__':
    main()
