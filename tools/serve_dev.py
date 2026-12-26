# -*- coding: utf-8 -*-
"""本地 Web 开发服务器：直接运行 game/ 目录（无需每次打包 13 MB 单文件 HTML）。

用法：
    python tools/serve_dev.py
    python tools/serve_dev.py --port 8765 --open
"""
import argparse
import functools
import http.server
import mimetypes
import os
import posixpath
import socketserver
import sys
import urllib.parse
import webbrowser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME_DIR = os.path.join(ROOT, 'game')
AUDIO_DIR = os.path.join(ROOT, 'assets', 'audio')

mimetypes.add_type('application/javascript', '.js')
mimetypes.add_type('application/octet-stream', '.bin')
mimetypes.add_type('audio/ogg', '.ogg')
mimetypes.add_type('audio/mp4', '.m4a')
mimetypes.add_type('image/webp', '.webp')
mimetypes.add_type('font/woff2', '.woff2')


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        raw = urllib.parse.urlsplit(path).path
        norm = posixpath.normpath(urllib.parse.unquote(raw))
        if norm == '/audio' or norm.startswith('/audio/'):
            rel = norm[len('/audio'):].lstrip('/')
            base = os.path.abspath(AUDIO_DIR)
            cand = os.path.abspath(os.path.join(base, *rel.split('/'))) if rel else base
            if cand == base or cand.startswith(base + os.sep):
                return cand
            return os.path.join(base, '__forbidden__')
        return super().translate_path(path)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        super().end_headers()

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            self.close_connection = True


class ReusableTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 64

    def handle_error(self, request, client_address):
        exc = sys.exc_info()[1]
        if isinstance(exc, (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)):
            return
        super().handle_error(request, client_address)


def main():
    ap = argparse.ArgumentParser(description='Serve game/ locally for development')
    ap.add_argument('--host', default='127.0.0.1')
    ap.add_argument('--port', type=int, default=8765)
    ap.add_argument('--open', action='store_true', help='Open default browser automatically')
    args = ap.parse_args()

    handler = functools.partial(NoCacheHandler, directory=GAME_DIR)
    url = f'http://{args.host}:{args.port}/'
    with ReusableTCPServer((args.host, args.port), handler) as httpd:
        print(f'[dev] Serving {GAME_DIR}')
        print(f'[dev] Open: {url}  (Ctrl+C to stop)')
        if args.open:
            webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print('\n[dev] Stopped.')


if __name__ == '__main__':
    main()
