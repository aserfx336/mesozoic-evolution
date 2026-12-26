#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Commons API 的最小封装：磁盘缓存 + 指数退避。

为什么单独写：Wikimedia 对脚本抓取限流很严（429），而探索性检索会反复发同一个请求。
两层防护——① 成功响应落盘，二次调用零网络；② 429 时退避 4/8/16/32/64 秒。
缓存键是参数的 JSON 摘要，所以参数变一个字节就算新请求，不会串味。
"""
import hashlib
import json
import os
import time
import urllib.parse
import urllib.request

API = 'https://commons.wikimedia.org/w/api.php'
UA = {'User-Agent': 'MesozoicSilhouetteResearch/1.0 '
                    '(offline educational project; python-urllib)',
      'Accept': '*/*'}
CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         '.cdp-tmp', 'commons_cache')


def _key(params):
    s = json.dumps(params, sort_keys=True, ensure_ascii=False)
    return hashlib.sha1(s.encode('utf-8')).hexdigest()


def api(params, backoff=(4, 8, 16, 32, 64), use_cache=True):
    p = dict(params)
    p['format'] = 'json'
    os.makedirs(CACHE_DIR, exist_ok=True)
    kp = os.path.join(CACHE_DIR, _key(p) + '.json')
    if use_cache and os.path.exists(kp):
        try:
            return json.load(open(kp, encoding='utf-8'))
        except Exception:
            pass
    last = None
    for delay in (0,) + backoff:
        if delay:
            print('       429/网络错误，等 %ds …' % delay)
            time.sleep(delay)
        try:
            u = API + '?' + urllib.parse.urlencode(p)
            d = json.load(urllib.request.urlopen(
                urllib.request.Request(u, headers=UA), timeout=45))
            json.dump(d, open(kp, 'w', encoding='utf-8'), ensure_ascii=False)
            return d
        except Exception as e:
            last = e
    raise last


def members(cat, types='file'):
    out, cont = [], {}
    while True:
        p = {'action': 'query', 'list': 'categorymembers', 'cmtitle': cat,
             'cmlimit': '500', 'cmtype': types}
        p.update(cont)
        d = api(p)
        out += d.get('query', {}).get('categorymembers', [])
        if 'continue' in d:
            cont = d['continue']
        else:
            return out


def imageinfo(titles, width=1400):
    """返回 {title: {url, mime, w, h, lic, artist, desc, page}}"""
    res = {}
    for i in range(0, len(titles), 20):
        d = api({'action': 'query', 'titles': '|'.join(titles[i:i + 20]),
                 'prop': 'imageinfo',
                 'iiprop': 'url|size|mime|extmetadata',
                 'iiurlwidth': str(width)})
        for _pid, pg in d.get('query', {}).get('pages', {}).items():
            ii = (pg.get('imageinfo') or [{}])[0]
            if not ii:
                continue
            em = ii.get('extmetadata', {}) or {}

            def g(k):
                import re
                return re.sub(r'<[^>]+>', '',
                              (em.get(k, {}) or {}).get('value', '') or '')
            res[pg['title']] = {
                'title': pg['title'], 'mime': ii.get('mime'),
                'w': ii.get('width'), 'h': ii.get('height'),
                'url': ii.get('url'), 'thumb': ii.get('thumburl'),
                'lic': g('LicenseShortName'), 'artist': g('Artist')[:120],
                'desc': g('ImageDescription')[:200],
                'page': 'https://commons.wikimedia.org/wiki/' +
                        urllib.parse.quote(pg['title'].replace(' ', '_')),
            }
        time.sleep(0.8)
    return res


def user_files(user, ns=6):
    """某用户贡献过的文件页标题（去重保序）。allimages?aiuser 对带空格的用户名失效，
    而 usercontribs 稳定。"""
    titles, cont = [], {}
    while True:
        p = {'action': 'query', 'list': 'usercontribs', 'ucuser': user,
             'uclimit': '500', 'ucnamespace': str(ns), 'ucprop': 'title|timestamp'}
        p.update(cont)
        d = api(p)
        for c in d.get('query', {}).get('usercontribs', []):
            if c['title'] not in titles:
                titles.append(c['title'])
        if 'continue' in d:
            cont = d['continue']
        else:
            return titles


def download(url, path, tries=6):
    if os.path.exists(path) and os.path.getsize(path) > 200:
        return os.path.getsize(path)
    for t in range(tries):
        try:
            data = urllib.request.urlopen(
                urllib.request.Request(url, headers=UA), timeout=120).read()
            os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
            open(path, 'wb').write(data)
            time.sleep(1.2)
            return len(data)
        except Exception as e:
            if t == tries - 1:
                raise
            w = 4 * (t + 1)
            print('       下载失败(%s)，等 %ds' % (e, w))
            time.sleep(w)
    return 0
