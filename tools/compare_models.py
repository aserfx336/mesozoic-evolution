"""同一个点、同一个年代，放进不同的板块模型，看古坐标差多少。

为什么要做这件事：论文里给的「古坐标」不是观测量，是**模型输出**。不同作者
用不同模型，所以同一条化石在 A 文里 -30°S、在 B 文里 -20°S 是常事。要判断
「证据能不能拿来卡我们的地图」，得先知道这个分歧有多大。

分纬度、经度两个方向看，因为它们的可观测性完全不同：
  · 古纬度 —— 有独立观测量（古地磁倾角 → tan I = 2 tan φ）。模型之间应该接近。
  · 古经度 —— **没有**任何独立观测量。只能靠板块拼合与运动链假设推。分歧可以很大。

用法：
    python tools/compare_models.py            # 默认 10 个点
    python tools/compare_models.py --all      # 证据库里所有可判点
"""

import json
import math
import os
import sys

import pygplates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

# 模型 → 目录名 + 论文出处
# (显示名, 目录, 出处, 参考系)
# 参考系是分歧的第一来源，必须单列：
#   pmag   = 古地磁参考系（用 APWP 定绝对位置，能约束古纬度）
#   mantle = 地幔参考系（热点轨迹；不能约束真极漂移 TPW，整体可漂 10–20°）
MODELS = [
    ('PALEOMAP', '', 'Scotese 2021', 'pmag'),
    ('Matthews16', 'matthews2016', 'Matthews et al. 2016', 'mantle'),
    ('Matth16-pmag', 'matthews2016_pmag_ref',
     'Matthews et al. 2016 (pmag 版)', 'pmag'),
    ('Muller19', 'muller2019', 'Müller et al. 2019', 'mantle'),
    ('Seton12', 'seton2012', 'Seton et al. 2012', 'mantle'),
    ('Merdith21', 'merdith2021', 'Merdith et al. 2021', 'pmag'),
]

_cache = {}


def load(name, d):
    key = name
    if key in _cache:
        return _cache[key]
    root0 = os.path.join(ROOT, 'data', 'pmm')
    # PALEOMAP 直接放在 pmm/ 下（Rotations/ 与 StaticPolygons/），其它模型各有子目录。
    # 两种布局要区别对待，否则 d='' 会把所有子目录都扫进来。
    dirs = [os.path.join(root0, 'Rotations'),
            os.path.join(root0, 'StaticPolygons')] if d == '' else \
        [os.path.join(root0, d)]
    rots, stats = [], []
    for base in dirs:
        for root, _, files in os.walk(base):
            for f in files:
                low = f.lower()
                full = os.path.join(root, f)
                if low.endswith('.rot'):
                    rots.append(full)
                # 静态多边形两种发布形式：GPML，或 shapefile。
                # shapefile 直接读 .shp（pyGPlates 认得），不要读 .shp.gplates.xml。
                # 文件名有三套写法：StaticPlatePolygons / shapes_static_polygons /
                # PlatePolygons。用「static + polygon」两个词同时出现来匹配，
                # 不要连写成一个词——Merdith 那套是 static_polygons，中间有下划线。
                elif (('static' in low and 'polygon' in low) or
                      'platepolygon' in low) and \
                        low.endswith(('.gpml', '.gpmlz', '.shp')):
                    stats.append(full)
    if not rots or not stats:
        return None
    try:
        # RotationModel 吃文件列表；FeatureCollection 不吃列表，要逐个摊开
        rot = pygplates.RotationModel(sorted(rots))
        feats = []
        for f in sorted(stats):
            feats.extend(pygplates.FeatureCollection(f))
        part = pygplates.PlatePartitioner(feats, rot)
        _cache[key] = (rot, part)
        return _cache[key]
    except Exception as e:
        print('  ! %s 载入失败：%s' % (name, e))
        return None


def paleo(mod, lon, lat, ma):
    if mod is None:
        return None
    rot, part = mod
    try:
        r = part.partition_point(pygplates.PointOnSphere(lat, lon))
        if r is None:
            return None
        pid = r.get_feature().get_reconstruction_plate_id()
        q = rot.get_rotation(ma, pid) * pygplates.PointOnSphere(lat, lon)
        qlat, qlon = q.to_lat_lon()
        return (((qlon + 180) % 360) - 180, qlat)
    except Exception:
        return None


def gcd(lon1, lat1, lon2, lat2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    c = math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(dl)
    return math.degrees(math.acos(max(-1, min(1, c))))


def sample_points(all_pts=False):
    """默认 10 个点：覆盖六大块 + 高纬 + 低纬 + 早中晚三个时段。"""
    if all_pts:
        import check_map_vs_evidence as C
        D = json.load(open(os.path.join(ROOT, 'data', 'evidence_v2.json'),
                           encoding='utf-8'))
        out = []
        for it in D['items']:
            ma, lon, lat, exp = C.pull(it)
            if exp in ('skip',) or lon is None or ma is None:
                continue
            out.append((it['name'], lon, lat, ma))
        return out
    return [
        ('尼日尔 Gadoufaoua', 9.5, 16.8, 112),
        ('印度 Lameta', 80.0, 23.2, 68),
        ('澳洲闪电岭', 147.8, -29.4, 100),
        ('南极 Seymour', -56.7, -64.3, 68),
        ('西伯利亚 Shestakovo', 88.0, 55.9, 117),
        ('阿根廷 Candeleros', -69.2, -39.4, 98),
        ('美国 Kayenta', -110.6, 36.7, 193),
        ('德国 Holzmaden', 9.5, 48.6, 183),
        ('摩洛哥 Bahariya', 28.8, 28.4, 98),
        ('吉尔吉斯 Madygen', 70.2, 40.1, 228),
    ]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    mods, refs = [], {}
    for nm, d, src, rf in MODELS:
        m = load(nm, d)
        if m:
            mods.append((nm, m))
            refs[nm] = rf
        print('%-14s %-6s %s' % (nm, rf, 'OK' if m else '缺失（未下载）'))
    if len(mods) < 2:
        print('\n模型不足两套，先跑 tools/fetch_models.py')
        return

    pts = sample_points('--all' in sys.argv)
    print('\n%d 个点 × %d 套模型\n' % (len(pts), len(mods)))

    # 表头
    print('%-20s %5s | %s | %7s %7s'
          % ('地点', 'Ma', ' '.join('%-16s' % m[0] for m in mods),
             '纬差°', '距离 km'))
    lats = {m[0]: [] for m in mods}
    recs = []
    for nm, lon, lat, ma in pts:
        vals = []
        for mn, m in mods:
            v = paleo(m, lon, lat, ma)
            vals.append(v)
        ok = [(mods[i][0], v) for i, v in enumerate(vals) if v]
        if len(ok) < 2:
            continue
        ls = [v[1] for _, v in ok]
        # gcd 返回的是度；乘 111.19 换成球面 km
        ds = [gcd(ok[0][1][0], ok[0][1][1], v[0], v[1]) * 111.19
              for _, v in ok]
        cells = []
        for mn, m in mods:
            v = vals[[x[0] for x in mods].index(mn)]
            cells.append('—' if not v else '%6.1f,%6.1f' % (v[1], v[0]))
        print('%-20s %5d | %s | %6.1f %7.0f'
              % (nm[:20], ma, ' '.join('%-16s' % c for c in cells),
                 max(ls) - min(ls), max(ds)))
        for mn, v in ok:
            lats[mn].append(v[1])
        recs.append(dict(name=nm, ma=ma, lon=lon, lat=lat,
                         vals={mn: v for mn, v in ok},
                         lat_range=max(ls) - min(ls),
                         dist=max(ds)))

    # ── 汇总：先把参考系拆开，再谈差多少 ──────────────────────────
    def subset(names):
        """给定模型子集，返回 (每点的纬度极差, 每点的最大距离) 列表。"""
        lr, dd = [], []
        for r in recs:
            vs = [r['vals'][n] for n in names if n in r['vals']]
            if len(vs) < 2:
                continue
            ls = [v[1] for v in vs]
            ds = [gcd(vs[0][0], vs[0][1], v[0], v[1]) * 111.19 for v in vs]
            lr.append(max(ls) - min(ls))
            dd.append(max(ds))
        return lr, dd

    def stat(v):
        if not v:
            return (0, 0, 0)
        v = sorted(v)
        n = len(v)
        return (v[n // 2], v[int(0.9 * (n - 1))], v[-1])

    # 经度单独看：古地磁只给纬度和方位，给不了经度，所以经度分歧应该更大
    def lon_spread(names):
        out = []
        for r in recs:
            vs = [r['vals'][n] for n in names if n in r['vals']]
            if len(vs) < 2:
                continue
            ls = [v[0] for v in vs]
            ds = [abs(((ls[i] - ls[0] + 180) % 360) - 180)
                  for i in range(len(ls))]
            out.append(max(ds))
        return out

    groups = [
        ('全部模型', [m[0] for m in mods]),
        ('仅古地磁参考系', [n for n in refs if refs[n] == 'pmag']),
        ('仅地幔参考系', [n for n in refs if refs[n] == 'mantle']),
    ]
    print('\n%-16s %6s | %8s %8s %8s | %8s %8s %8s | %8s'
          % ('分组', '模型数', '纬差中位', 'P90', '最大',
             '经差中位', 'P90', '最大', '差距中位'))
    for label, names in groups:
        if len(names) < 2:
            continue
        lr, dd = subset(names)
        a, b = stat(lr), stat(dd)
        g = stat(lon_spread(names))
        print('%-16s %6d | %8.1f %8.1f %8.1f | %8.1f %8.1f %8.1f | %8.0f'
              % (label, len(names), a[0], a[1], a[2],
                 g[0], g[1], g[2], b[0]))

    # 同一个模型换参考系，差多少
    if 'Matthews16' in refs and 'Matth16-pmag' in refs:
        lr, dd = subset(['Matthews16', 'Matth16-pmag'])
        a, b = stat(lr), stat(dd)
        print('\n同一模型换参考系（Matthews16 mantle ↔ pmag）：'
              '纬度中位 %.1f°、最大 %.1f°；距离中位 %.0f km、最大 %.0f km'
              % (a[0], a[2], b[0], b[2]))

    # 整体偏移 vs 局部差异
    print('\n整体 vs 局部（以 PALEOMAP 为基准）：')
    print('%-14s %10s %10s %10s' % ('模型', '距离中位', '换算整体偏移', '局部残差P90'))
    base_v = {r['name']: r['vals'].get('PALEOMAP') for r in recs}
    for mn, _ in mods:
        if mn == 'PALEOMAP':
            continue
        dif = []
        for r in recs:
            a0, b0 = base_v.get(r['name']), r['vals'].get(mn)
            if a0 and b0:
                dif.append(gcd(a0[0], a0[1], b0[0], b0[1]) * 111.19)
        if not dif:
            continue
        dif_s = sorted(dif)
        n = len(dif_s)
        med = dif_s[n // 2]
        # 中位数近似「整体偏移」，减去它的分位即局部差异
        res = sorted(abs(x - med) for x in dif_s)
        print('%-14s %10.0f %10.0f %10.0f'
              % (mn, med, med, res[int(0.9 * (n - 1))]))

    out = os.path.join(ROOT, 'data', 'model_compare.json')
    json.dump(dict(models=[m[0] for m in mods],
                   sources={nm: src for nm, _, src, _ in MODELS},
                   frames={nm: rf for nm, _, _, rf in MODELS},
                   points=recs), open(out, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1, default=str)
    print('\n→ %s' % out)


if __name__ == '__main__':
    main()
