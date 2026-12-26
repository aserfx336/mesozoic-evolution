# -*- coding: utf-8 -*-
"""把离线编辑器导出的 map_editor_result.json（含全部时间切片）读回游戏数据。

编辑器（tools/map_editor.html）导出的 result 包含手调后的全部切片：
  slices: [{fi, ma, anchor, land, regions, nb}, ...]
    regions：区的环（度）+ 面积（Mkm²）
    land：海岸线环（度）
    nb：邻接表（区id -> [[邻区id, gap_km], ...]）

读回动作（按 fi 定位每一帧）：
  1. 把 region_map_v1.json 各帧的区环、面积、land 环写回（land 源单位 0.1°，×10 转回）
  2. 把 corridor_geo.json 各帧的邻接表覆盖
  3. 重新 pack_map（生成 fNN.bin + attrs）
  4. 重新 build_play（生成 world.js）

用法：
  python tools/import_map_from_editor.py            # 读 data/map_editor_result.json
  python tools/import_map_from_editor.py --skip-build   # 只写回数据，不重新打包
"""
import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULT = os.path.join(ROOT, 'data', 'map_editor_result.json')
SRC = os.path.join(ROOT, 'data', 'region_map_v1.json')
CORR = os.path.join(ROOT, 'data', 'corridor_geo.json')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--result', default=RESULT)
    ap.add_argument('--skip-build', action='store_true')
    args = ap.parse_args()

    if not os.path.exists(args.result):
        sys.exit('!! 找不到 %s（先在编辑器里「导出全部切片」）' % args.result)

    res = json.load(open(args.result, encoding='utf-8'))
    slices = res.get('slices')
    if not slices:
        sys.exit('!! 结果文件里没有 slices 字段（需要新版编辑器导出的多切片格式）')
    print('读回 %d 个切片' % len(slices))

    D = json.load(open(SRC, encoding='utf-8'))
    frames = D['frames']
    corr = json.load(open(CORR, encoding='utf-8')) if os.path.exists(CORR) else []

    n_region = n_land = n_nb = n_bnd = 0
    boundaries_all = {}
    for s in slices:
        fi = s['fi']
        ma = s['ma']
        if fi >= len(frames):
            print('  ! fi=%d 超出帧数，跳过' % fi)
            continue
        f = frames[fi]
        if abs(f['ma'] - ma) > 0.6:
            print('  ! fi=%d ma 不一致（%.1f vs %.1f），跳过' % (fi, ma, f['ma']))
            continue

        # 区环 + 面积
        by_id = {r['id']: r for r in f['regions']}
        for r in s.get('regions', []):
            t = by_id.get(r['id'])
            if not t:
                print('  ! fi=%d 区 %s 在源数据里不存在，跳过' % (fi, r['id']))
                continue
            t['rings'] = r['rings']
            t['area'] = r['area']
            n_region += 1

        # land 环（度 → 0.1°）
        if 'land' in s:
            new_land = []
            for ring in s['land']:
                nr = []
                for v in ring:
                    vv = round(v * 10.0, 1)
                    nr.append(int(vv) if vv == int(vv) else vv)
                new_land.append(nr)
            f['land'] = new_land
            n_land += 1

        # 区划线（度，独立图层）写回顶层 _boundaries
        if 'boundaries' in s:
            boundaries_all[str(fi)] = s['boundaries']
            n_bnd += 1

        # 邻接表（双向补齐：A→B 也要有 B→A）
        if fi < len(corr):
            nb = s.get('nb', {})
            for rid, pairs in nb.items():
                corr[fi][rid] = [[k, float(v)] for k, v in pairs]
            n_nb += 1

    json.dump(D, open(SRC, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('  ✓ region_map_v1.json：%d 区环 + %d 帧 land 环 + %d 帧区划线写回'
          % (n_region, n_land, n_bnd))
    if boundaries_all:
        # 合并：保留原有未编辑帧的 _boundaries，覆盖被编辑帧的
        if '_boundaries' in D:
            D['_boundaries'].update(boundaries_all)
        else:
            D['_boundaries'] = boundaries_all
        json.dump(D, open(SRC, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(corr, open(CORR, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('  ✓ corridor_geo.json：%d 帧邻接表覆盖' % n_nb)

    if args.skip_build:
        print('已跳过重新打包（--skip-build）')
        return

    for script, name in (('tools/pack_map.py', 'pack_map'), ('tools/build_play.py', 'build_play')):
        p = os.path.join(ROOT, script)
        print('  运行 %s ...' % name)
        r = subprocess.run([sys.executable, p], cwd=ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            print('  ✗ %s 失败：\n%s' % (name, r.stderr[-2000:]))
            sys.exit(1)
        out = r.stdout.strip().splitlines()
        print('    ' + (' | '.join(out[-2:]) if out else 'ok'))

    print('\n完成。%d 个切片已读回游戏数据。重新打包单文件：' % len(slices))
    print('  python tools/build_standalone.py')


if __name__ == '__main__':
    main()
