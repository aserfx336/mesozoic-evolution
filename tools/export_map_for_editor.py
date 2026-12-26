# -*- coding: utf-8 -*-
"""把**全部**时间切片的地图数据导出成离线编辑器能读的 JSON（map_editor_export.json）。

离线地图编辑器（tools/map_editor.html）加载这份 JSON，底部有时间轴，
可在 34 个时间切片（三叠→侏罗→白垩，ma 228→66）之间自由拖动/切换，
每个切片的地图都能独立编辑并保存：
  · 区的边缘线（在海岸线基础上增删顶点、拖动顶点）
  · 划定哪些封闭图形属于哪个区（区环的归属）
  · 区之间的分界线
  · 某时期某区与某区的邻接关系（手动划定）
动海岸线后区面积自动重算；编辑完导出 map_editor_result.json，
再用 import_map_from_editor.py 读回游戏数据。

用法：
  python tools/export_map_for_editor.py            # 导出全部 34 个切片
  python tools/export_map_for_editor.py --list     # 列出所有切片
"""
import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'region_map_v1.json')
OUT = os.path.join(ROOT, 'data', 'map_editor_export.json')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', action='store_true', help='列出所有切片')
    args = ap.parse_args()

    D = json.load(open(SRC, encoding='utf-8'))
    frames = D['frames']

    if args.list:
        for i, f in enumerate(frames):
            print('  fi=%2d  ma=%6.1f  anchor=%2d  区=%d  单元=%d  land环=%d'
                  % (i, f['ma'], f.get('anchor', -1), len(f['regions']),
                     len(f.get('units', [])), len(f.get('land', []))))
        return

    # 邻接表来自 corridor_geo.json（几何走廊，正是游戏实际用的那份）
    corr = []
    geo_path = os.path.join(ROOT, 'data', 'corridor_geo.json')
    if os.path.exists(geo_path):
        corr = json.load(open(geo_path, encoding='utf-8'))

    # 区划线（rebuild_boundaries.py 生成的顶层 _boundaries，键为帧索引字符串）
    boundaries = D.get('_boundaries', {})

    slices = []
    for fi, f in enumerate(frames):
        # land 环源单位是 0.1°，换算成度，编辑器统一用度
        land = [[round(v / 10.0, 2) for v in ring] for ring in f.get('land', [])]
        regions = []
        for r in f['regions']:
            regions.append({
                'id': r['id'],
                'area': r.get('area', 0.0),
                'rings': r.get('rings', []),   # 度，[lon,lat,lon,lat,...]
            })
        # 邻接表（帧 fi）
        nb = {}
        if fi < len(corr):
            nb = {rid: [[k, v] for k, v in corr[fi].get(rid, [])] for rid in corr[fi]}
        slices.append({
            'fi': fi,
            'ma': f['ma'],
            'anchor': f.get('anchor', -1),
            'land': land,        # 海岸线环（度）
            'regions': regions,  # 区（id + 环 + 面积）
            'boundaries': boundaries.get(str(fi), []),  # 区划线（度，独立图层）
            'nb': nb,            # 邻接表 {区id: [[邻区id, gap_km], ...]}
        })

    out = {
        'v': 2,
        'scale': 50.0,       # 打包时的坐标标度（0.02°/格）
        'slices': slices,    # 全部时间切片（按 fi 升序，ma 降序）
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('已导出 %d 个切片（ma %.0f→%.0f）' % (len(slices), slices[0]['ma'], slices[-1]['ma']))
    print('→ %s' % OUT)


if __name__ == '__main__':
    main()
