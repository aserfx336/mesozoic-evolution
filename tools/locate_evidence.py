"""把现代经纬度按 PALEOMAP 旋转到指定时刻 —— 证据库自己算古坐标用。

为什么不用论文里给的古坐标：那是别人模型的结果。拿 A 模型的古坐标去检验
B 模型的地图，测的是「两个模型差多少」，不是「我们的地图错没错」。所以
证据只记**现代经纬度 + 年代**这两个可独立核实的事实，古坐标一律用同一套
PALEOMAP 旋转自己算。

分配板块 id 的办法：先用海岸线多边形做分区（PlatePartitioner），落在板块
拼合缝里分不到时，退回到「最近的一个海岸线顶点」的 plate id。
"""

import math
import os

import pygplates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# v2.159：底图换 Matthews2016。三个文件一起换——旋转、板块多边形、岸线
# （岸线在这里只用于兜底找最近的顶点，模型要跟着换，否则分区与旋转不同源）。
# 环境变量 PALEO_MODEL=paleomap 可以退回旧的行为做对照。
# 跟 world_model.BASE_MODEL 走：底图用哪套，点就得用哪套。
try:
    import world_model as _W
    MODEL = os.environ.get('PALEO_MODEL') or (
        'matthews2016' if getattr(_W, 'BASE_MODEL', 'paleomap') != 'paleomap'
        else 'paleomap')
except Exception:
    MODEL = os.environ.get('PALEO_MODEL') or 'paleomap'
if MODEL.startswith('matthews'):
    ROT = os.path.join(ROOT, 'data', 'pmm', 'matthews2016', 'Rotations',
                       'Global_EB_250-0Ma_GK07_Matthews_etal.rot')
    STATIC = os.path.join(ROOT, 'data', 'pmm', 'matthews2016', 'StaticPolygons',
                          'PresentDay_StaticPlatePolygons_Matthews.shp')
    COAST = os.path.join(ROOT, 'data', 'pmm', 'Coastlines',
                         'PALEOMAP_coastlines.gpmlz')
else:
    ROT = os.path.join(ROOT, 'data', 'pmm', 'Rotations', 'PALEOMAP_PlateModel.rot')
    COAST = os.path.join(ROOT, 'data', 'pmm', 'Coastlines',
                         'PALEOMAP_coastlines.gpmlz')
    STATIC = os.path.join(ROOT, 'data', 'pmm', 'StaticPolygons',
                          'PALEOMAP_PlatePolygons.gpml')

_cache = {}


def _load():
    if 'rot' in _cache:
        return _cache['rot'], _cache['feats'], _cache['part'], _cache['verts']
    rot = pygplates.RotationModel(ROT)
    feats = list(pygplates.FeatureCollection(COAST))
    try:
        # 分区要用**板块多边形**，不是海岸线。海岸线只画到岸，内陆点分不到，
        # 而且拼合缝处会漏。官方 StaticPolygons 覆盖整块板块，能一次分对。
        stat = pygplates.FeatureCollection(STATIC)
        part = pygplates.PlatePartitioner(stat, rot)
    except Exception:
        part = None
    # 顶点索引：量化到 1° 网格，用于兜底找最近的海岸线顶点
    verts = {}
    for f in feats:
        pid = f.get_reconstruction_plate_id()
        g = f.get_geometry()
        if not hasattr(g, 'to_lat_lon_point_list'):
            continue
        # 注意：get_exterior_ring_points() 返回的是 ring view，没有经纬度接口；
        # 要用 PolygonOnSphere.to_lat_lon_point_list()。
        for p in g.to_lat_lon_point_list():
            lat, lon = p.get_latitude(), p.get_longitude()
            verts.setdefault((int(lat), int(lon)), []).append(pid)
    _cache['rot'], _cache['feats'], _cache['part'], _cache['verts'] = \
        rot, feats, part, verts
    return rot, feats, part, verts


def _nearest_pid(lon, lat, maxdeg=15.0):
    """兜底：找最近海岸线顶点的 plate id。"""
    _, _, _, verts = _load()
    best, bp = 1e9, None
    for (iy, ix), pids in verts.items():
        d = math.hypot((ix - lon) * math.cos(math.radians(lat)), iy - lat)
        if d < best:
            best, bp = d, pids[0]
    return (bp, best) if best <= maxdeg else (None, best)


def plate_id(lon, lat):
    """返回 (plate_id, 来源说明)。"""
    rot, feats, part, _ = _load()
    if part is not None:
        try:
            r = part.partition_point(pygplates.PointOnSphere(lat, lon))
            if r is not None:
                return r.get_feature().get_reconstruction_plate_id(), 'polygon'
        except Exception:
            pass
    pid, d = _nearest_pid(lon, lat)
    if pid is None:
        return None, 'fail(%.1f°)' % d
    return pid, 'nearest(%.1f°)' % d


def paleo(lon, lat, ma):
    """返回 (古经度, 古纬度, plate_id, 来源)。经度归一到 -180..180。"""
    rot, _, _, _ = _load()
    pid, how = plate_id(lon, lat)
    if pid is None:
        return None, None, None, how
    p = pygplates.PointOnSphere(lat, lon)
    r = rot.get_rotation(ma, pid)
    q = r * p
    qlat, qlon = q.to_lat_lon()
    qlon = ((qlon + 180) % 360) - 180
    return qlon, qlat, pid, how


if __name__ == '__main__':
    tests = [
        ('尼日尔 Gadoufaoua', 9.5, 16.8, 112),
        ('埃及 Bahariya', 28.8, 28.4, 98),
        ('印度 Lameta', 80.0, 23.2, 68),
        ('澳洲 Lightning Ridge', 147.8, -29.4, 100),
        ('南极 Seymour', -56.7, -64.3, 68),
        ('西伯利亚 Shestakovo', 88.0, 55.9, 117),
        ('吉尔吉斯 Madygen', 70.2, 40.1, 228),
        ('美国 Kayenta', -111.5, 36.0, 193),
        ('德国 Holzmaden', 9.5, 48.6, 183),
        ('阿根廷 Candeleros', -69.2, -39.4, 98),
    ]
    print('%-22s %6s %6s %6s | %7s %7s %6s  %s' %
          ('地点', '现代经', '现代纬', 'Ma', '古经', '古纬', '板块', '分配方式'))
    for nm, lo, la, ma in tests:
        plo, pla, pid, how = paleo(lo, la, ma)
        print('%-22s %6.1f %6.1f %6d | %7s %7s %6s  %s'
              % (nm, lo, la, ma,
                 '—' if plo is None else '%.1f' % plo,
                 '—' if pla is None else '%.1f' % pla, pid, how))
