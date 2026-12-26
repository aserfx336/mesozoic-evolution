# -*- coding: utf-8 -*-
"""从 handwiki（维基镜像）的 HTML 里抽 taxobox 与体型信息。

为什么要这个：en.wikipedia.org 在本机被墙（curl 000、WebFetch fetch failed），
handwiki.org 是它的镜像且可达。抽取只认三样，都写在页面上：
  · Temporal range（taxobox 首行）
  · 双名 / type species（taxobox 的 Binomial name 块）
  · 体重/体长（正文里 "weigh"、"kg"、"tonnes"、"metres" 的句子）

用法：
    python312 tools/wiki_extract.py data/wiki/Ferrodraco.html
    python312 tools/wiki_extract.py data/wiki/*.html
"""
import io
import os
import re
import sys

TAG = re.compile(r'<[^>]+>')


def text_of(html):
    s = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', html)
    s = TAG.sub(' ', s)
    s = (s.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&#160;', ' ')
          .replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"'))
    return re.sub(r'[ \t\u00a0]+', ' ', s)


def extract(path):
    html = io.open(path, encoding='utf-8', errors='ignore').read()
    txt = text_of(html)
    out = {'file': os.path.basename(path)}

    m = re.search(r'Temporal range:?\s*([^\n]{0,120}?)(?:PreЄ|Scientific classification|$)', txt)
    if not m:
        m = re.search(r'Temporal range:?\s*([^\n]{0,120})', txt)
    out['range'] = m.group(1).strip() if m else ''

    # 双名：taxobox 里 "Binomial name" 后紧跟的斜体名
    m = re.search(r'Binomial name\s*([A-Z][a-z]+ [a-z]+)', txt)
    out['binomial'] = m.group(1) if m else ''
    if not out['binomial']:
        m = re.search(r'Species:\s*†?([A-Z][a-z]+ [a-z]+)', txt)
        out['binomial'] = m.group(1) if m else ''

    # 体重 / 体长
    sent = re.split(r'(?<=[.!?])\s+', txt)
    hits = []
    for s in sent:
        if re.search(r'\b(kg|kilogram|tonne|tons?\b|metres?|meters?|m long)', s) and \
           re.search(r'(weigh|mass|weight|length|long|estimat)', s, re.I):
            s = s.strip()
            if 20 < len(s) < 320:
                hits.append(s)
    out['size'] = ' | '.join(hits[:3])
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    files = sys.argv[1:]
    for f in files:
        if not os.path.exists(f):
            continue
        e = extract(f)
        print('== %s' % e['file'])
        print('   range   : %s' % e['range'][:100])
        print('   binomial: %s' % e['binomial'])
        print('   size    : %s' % e['size'][:400])


if __name__ == '__main__':
    main()
