# -*- coding: utf-8 -*-
"""一键启动离线地图编辑器的本地 HTTP 服务。

打开浏览器访问编辑器，编辑器会自动读取 data/map_editor_export.json
（全部 34 个时间切片），默认在「当前地图」上编辑。

用法：
  python tools/serve_editor.py            # 默认端口 8770
  python tools/serve_editor.py --port 9000
  python tools/serve_editor.py --no-open  # 只起服务，不自动开浏览器

服务根目录 = 项目根，因此：
  /tools/map_editor.html       → 编辑器
  /data/map_editor_export.json → 编辑器自动读取的地图数据
"""
import argparse
import http.server
import os
import socketserver
import threading
import webbrowser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=8770)
    ap.add_argument('--no-open', action='store_true')
    args = ap.parse_args()

    os.chdir(ROOT)
    handler = http.server.SimpleHTTPRequestHandler
    handler.extensions_map.update({'.json': 'application/json', '.html': 'text/html'})

    with socketserver.TCPServer(('127.0.0.1', args.port), handler) as httpd:
        url = 'http://127.0.0.1:%d/tools/map_editor.html' % args.port
        print('编辑器已启动：')
        print('  ' + url)
        print('  地图数据：http://127.0.0.1:%d/data/map_editor_export.json' % args.port)
        print('  （Ctrl+C 停止）')
        if not args.no_open:
            threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print('\n已停止。')


if __name__ == '__main__':
    main()
