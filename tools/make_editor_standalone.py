# -*- coding: utf-8 -*-
"""把离线地图编辑器 + 全部时间切片打包成**自包含单文件** HTML。

双击打开即可编辑当前地图的完整 34 个时间切片，不需要起 HTTP 服务、
不需要手动选 JSON 文件（数据内嵌在 HTML 里）。

生成产物（放在项目根目录，方便找到）：
  地图编辑器.html

用法：
  python tools/make_editor_standalone.py

说明：
  - 内嵌数据来自 data/map_editor_export.json（export_map_for_editor.py 生成）。
  - 编辑器本体是 tools/map_editor.html，脚本把 <script> 里的一处
    占位替换成内嵌数据，并关掉「自动 fetch」逻辑，改为直接用内嵌数据。
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDITOR = os.path.join(ROOT, 'tools', 'map_editor.html')
EXPORT = os.path.join(ROOT, 'data', 'map_editor_export.json')
OUT = os.path.join(ROOT, '地图编辑器.html')


def main():
    html = open(EDITOR, encoding='utf-8').read()
    data = open(EXPORT, encoding='utf-8').read()

    # 1) 重新生成导出数据（确保内嵌的是最新的）
    import subprocess
    import sys
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'export_map_for_editor.py')],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print('重新导出失败：\n' + r.stderr[-2000:])
    data = open(EXPORT, encoding='utf-8').read()

    # 2) 在编辑器脚本里注入内嵌数据变量，并让 auto 加载直接用内嵌数据
    #    注入点：紧跟 <script> 之后，定义 __EMBED__ 数据；同时改写 loadData 触发。
    inject = (
        '\n/* == 内嵌地图数据（由 make_editor_standalone.py 注入，双击即用）== */\n'
        'window.__EMBED__ = ' + data + ';\n'
    )
    # 在第一个 <script> 标签后插入
    html = html.replace('<script>\n', '<script>\n' + inject, 1)

    # 3) 改写默认自动加载：优先用内嵌数据，其次再走 fetch
    old_auto = """document.getElementById('btnAuto').onclick = async ()=>{"""
    new_auto = """document.getElementById('btnAuto').onclick = async ()=>{
  if(window.__EMBED__){ loadData(window.__EMBED__); toast('已加载内嵌数据 · ' + window.__EMBED__.slices.length + ' 个切片'); return; }"""
    html = html.replace(old_auto, new_auto, 1)

    # 4) 打开即加载内嵌数据
    old_rf = """requestAnimationFrame(()=>{
  if(!DATA) document.getElementById('btnAuto').click();
});"""
    new_rf = """requestAnimationFrame(()=>{
  if(!DATA){
    if(window.__EMBED__){ loadData(window.__EMBED__); }
    else document.getElementById('btnAuto').click();
  }
});"""
    html = html.replace(old_rf, new_rf, 1)

    open(OUT, 'w', encoding='utf-8').write(html)
    mb = os.path.getsize(OUT) / 1024 / 1024
    print('已生成自包含编辑器：%s（%.1f MB）' % (OUT, mb))
    print('双击打开即可编辑全部 34 个时间切片（ma 228→66）。')


if __name__ == '__main__':
    main()
