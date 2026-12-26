# -*- coding: utf-8 -*-
"""把古气候模式（GCM）格点数据接进世界模型的采样器。

设计前提
────────
v2.105 的世界模型不按经纬网格，按 (地体, 纬带, 切片)。GCM 输出反过来是
规整的经纬网格（HadCM3L：3.75° × 2.5°，96 × 73 = 7008 格）。所以「查表」
不是把 GCM 塞进游戏，而是在构建期把 7008 格**聚合**成 60 格：

    一个生境格的面积 ≈ 2.2 M km²
    一个 HadCM3L 格点 ≈ 417 × 278 km ≈ 0.116 M km²
    → 每个生境格吃约 19 个 GCM 格点

也就是说 GCM 在空间上比本模型细 4 倍，采样是「面积加权平均」而不是插值——
这比双线性插值更适合区域尺度的量，也没有插值误差。

本文件是纯标准库实现：构建链不引入 numpy / netCDF4 依赖。
真实数据从 climatearchive.org 导出 CSV，或在外面 `ncdump` 成 CSV 再进来。

⚠ 当前已知缺口：生境格只有古纬度，没有古经度（见报告 §3）。
   没有经度时只能做纬向平均，那会把季风的经向不对称整个抹平。
   本文件的 `--grid` 路径因此在输出里显式标注「纬向平均」。

用法
────
    python gcm_probe.py                      # 三项自检
    python gcm_probe.py --grid f.csv --ma 100
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# HadCM3L 的标准网格（Valdes et al. 2017, GMD 10:3715）
GLAT = [-90.0 + 2.5 * i for i in range(73)]
GLON = [3.75 * i for i in range(96)]


# ══ 一、网格容器 ══════════════════════════════════════════════════════

class Grid(object):
    """规整经纬网格。v[j][i] = v(lat=lat[j], lon=lon[i])。"""

    def __init__(self, lats, lons, v, name=''):
        self.lat = lats
        self.lon = lons
        self.v = v
        self.name = name

    @property
    def nlat(self):
        return len(self.lat)

    @property
    def nlon(self):
        return len(self.lon)

    def at(self, j, i):
        return self.v[j][i % self.nlon]

    # ── 构造器 ────────────────────────────────────────────────
    @classmethod
    def analytic(cls, fn, lats=None, lons=None, name='analytic'):
        """用解析场填一张网格。自检用，也是构造已知答案的唯一途径。"""
        lats = lats or GLAT
        lons = lons or GLON
        return cls(lats, lons, [[fn(la, lo) for lo in lons] for la in lats], name)

    @classmethod
    def analytic_fine(cls, fn, step=0.25, name='analytic-fine'):
        """0.25° 细网格。用它自检，离散化误差才小到能忽略，
        测的才是采样器本身而不是网格分辨率。"""
        lats = [-90.0 + step * i for i in range(int(180.0 / step) + 1)]
        lons = [step * i for i in range(int(360.0 / step))]
        return cls(lats, lons, [[fn(la, lo) for lo in lons] for la in lats], name)

    @classmethod
    def from_csv(cls, path, skip_header=True):
        """读 lat,lon,value 三列的 CSV。

        climatearchive.org 的单点导出、`ncdump -v tas` 的输出、
        EarthByte 的 PaleoDEM CSV 都是这个形状。
        """
        rows = []
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            for k, line in enumerate(f):
                if k == 0 and skip_header:
                    continue
                p = line.replace(',', ' ').split()
                if len(p) < 3:
                    continue
                try:
                    rows.append((float(p[0]), float(p[1]), float(p[2])))
                except ValueError:
                    continue        # 表头或注释行
        if not rows:
            raise ValueError('CSV 里没读到 (lat, lon, value)：%s' % path)
        lats = sorted(set(round(r[0], 4) for r in rows))
        lons = sorted(set(round(r[1], 4) for r in rows))
        jj = {la: j for j, la in enumerate(lats)}
        ii = {lo: i for i, lo in enumerate(lons)}
        v = [[float('nan')] * len(lons) for _ in lats]
        for la, lo, x in rows:
            v[jj[round(la, 4)]][ii[round(lo, 4)]] = x
        return cls(lats, lons, v, name=os.path.basename(path))


# ══ 二、采样 ══════════════════════════════════════════════════════════

def region_mean(g, lat0, lat1, lon0=None, lon1=None):
    """区域面积加权平均。权重 cos(lat)——球面上高纬格点要打折。

    lon0/lon1 给 None 表示全域经向平均（当前唯一能做的，因为没有古经度）。
    """
    lat0, lat1 = min(lat0, lat1), max(lat0, lat1)
    num = den = 0.0
    for j, la in enumerate(g.lat):
        if not (lat0 <= la <= lat1):
            continue
        w = math.cos(math.radians(la))
        if w <= 0.0:
            continue
        for i, lo in enumerate(g.lon):
            x = g.v[j][i]
            if x != x:                      # NaN
                continue
            if lon0 is not None and not _lon_in(lo, lon0, lon1):
                continue
            num += x * w
            den += w
    if den == 0.0:
        raise ValueError('区域无有效格点：lat %.1f–%.1f' % (lat0, lat1))
    return num / den


def _lon_in(lo, a, b):
    a, b = (a % 360.0), (b % 360.0)
    if a <= b:
        return a <= lo <= b
    return lo >= a or lo <= b            # 跨 0° 经线


# ══ 三、与世界模型对接 ════════════════════════════════════════════════

def si_of(ma):
    import world_model as W
    for i, s in enumerate(W.SLICES):
        if s.ma == ma:
            return i
    raise KeyError('%d Ma 不在 v2.105 的 11 片里' % ma)


def cells_for(si):
    """取某一层的 60 个生境格的 (纬度中心, 纬带宽度, 标注)。"""
    import world_model as W
    s = W.SLICES[si]
    out = []
    for tid, name, area, span, lats in W.TERRANES:
        lat0 = lats[si]
        for band, dlat in (('北', +span / 3.0), ('中', 0.0), ('南', -span / 3.0)):
            lat = max(-88.0, min(88.0, lat0 + dlat))
            out.append({'tid': tid, 'tname': name, 'band': band,
                        'lat': lat, 'half': span / 6.0, 'area': area})
    return out


def compare(g, si, verbose=True):
    """把 GCM 场采样到生境格，与 `temp_at` 逐格比。返回残差统计。"""
    import world_model as W
    s = W.SLICES[si]
    res = []
    for c in cells_for(si):
        gcm = region_mean(g, c['lat'] - c['half'], c['lat'] + c['half'])
        mod = W.temp_at(c['lat'], s)
        res.append((c, gcm, mod, gcm - mod))
    if verbose:
        print('  %-14s %-2s %6s %7s %7s %7s'
              % ('地体', '带', '纬度', 'GCM', '模型', '残差'))
        for c, a, b, d in res:
            print('  %-14s %-2s %6.1f %7.2f %7.2f %+7.2f'
                  % (c['tname'][:12], c['band'], c['lat'], a, b, d))
    d = [x[3] for x in res]
    n = len(d)
    mean = sum(d) / n
    rms = math.sqrt(sum(x * x for x in d) / n)
    # 残差对 |lat| 的斜率（°C/°lat）。这才是能跟文献对的量：
    # 「热带偏冷、极地偏暖」在均值上会互相抵消，在梯度上不会。
    xs = [abs(x[0]['lat']) for x in res]
    mx = sum(xs) / n
    my = mean
    sxx = sum((x - mx) ** 2 for x in xs)
    grad = sum((x - mx) * (y - my) for x, y in zip(xs, d)) / sxx if sxx else 0.0
    bins = []
    for a, b in ((0, 20), (20, 45), (45, 91)):
        sel = [y for x, y in zip(xs, d) if a <= x < b]
        bins.append(sum(sel) / len(sel) if sel else float('nan'))
    return {'n': n, 'mean': mean, 'rms': rms, 'max': max(abs(x) for x in d),
            'grad': grad, 'bins': bins}


# ══ 四、三项自检 ══════════════════════════════════════════════════════

def _true_mean(fn, lat0, lat1, step=0.002):
    """独立的数值真值：极细中点积分，cos 加权。"""
    num = den = 0.0
    n = max(2, int((lat1 - lat0) / step))
    for k in range(n):
        la = lat0 + (k + 0.5) * (lat1 - lat0) / n
        w = math.cos(math.radians(la))
        num += fn(la) * w
        den += w
    return num / den


def selftest_sampler():
    """T1：解析场 → 采样器。误差应只在离散化量级（< 0.05 K）。"""
    fn = lambda la, lo: 30.0 - 40.0 * (abs(la) / 90.0) ** 1.3
    g = Grid.analytic_fine(fn)          # 0.25°，离散化误差 100 倍小于粗网格
    worst = 0.0
    for lat0, lat1 in ((-40, -20), (0, 20), (20, 40), (50, 70), (-70, -50)):
        got = region_mean(g, lat0, lat1)
        exp = _true_mean(lambda la: fn(la, 0.0), lat0, lat1)
        worst = max(worst, abs(got - exp))
    ok = worst < 0.02
    print('%s T1 采样器  : %d×%d 细网格，5 个纬带，最大误差 %.5f K'
          % ('✓' if ok else '✗', g.nlat, g.nlon, worst))
    return ok


def selftest_aggregation():
    """T2：用模型自己的温度场 → 聚合 → 回比。检验聚合本身有没有偏。

    temp_at 只随纬度变，所以纬带内面积平均与带中心值之差就是
    「曲率偏差」——这是把点值换成区域平均值必然发生的事，不是 bug。
    """
    import world_model as W
    si = si_of(100)
    s = W.SLICES[si]
    g = Grid.analytic(lambda la, lo: W.temp_at(la, s), name='model@100Ma')
    r = compare(g, si, verbose=False)
    ok = r['rms'] < 0.6
    print('%s T2 聚合   : 60 格，残差均值 %+.3f / RMS %.3f / 最大 %.3f K'
          % ('✓' if ok else '✗', r['mean'], r['rms'], r['max']))
    print('         （残差非零是纬带曲率：现在取带中心点值，聚合取带内面积平均）')
    return ok


def selftest_bias():
    """T3：注入一个 HadCM3 型偏差，看诊断能不能认出来。

    HadCM3 的已知倾向是「热带偏冷、极地偏暖」——也就是**纬向梯度过平**。
    这个偏差在空间均值上会互相抵消，只有看梯度才看得见。注入
    +8·(|lat|/90)² 与 −2·exp(−(lat/20)²)，理论斜率约 +0.089 °C/°lat。
    """
    import world_model as W
    si = si_of(100)
    s = W.SLICES[si]
    bias = lambda la: 8.0 * (abs(la) / 90.0) ** 2 - 2.0 * math.exp(-(la / 20.0) ** 2)
    g = Grid.analytic(lambda la, lo: W.temp_at(la, s) + bias(la), name='bias')
    r = compare(g, si, verbose=False)
    b = r['bins']
    ok = (0.05 < r['grad'] < 0.13) and b[0] < b[1] < b[2]
    print('%s T3 梯度诊断: 分带 %+.2f / %+.2f / %+.2f K（低/中/高纬）'
          % ('✓' if ok else '✗', b[0], b[1], b[2]))
    print('         斜率 %+.4f °C/°lat（注入值 +0.089）——均值 %+.3f 看不出来，梯度看得出来'
          % (r['grad'], r['mean']))
    return ok


def selftest():
    print('采样器自检（无外部数据；HadCM3L 网格几何 3.75°×2.5°，96×73）')
    print('─' * 66)
    a = selftest_sampler()
    b = selftest_aggregation()
    c = selftest_bias()
    print('─' * 66)
    print('%s 3 项%s' % ('✓' if (a and b and c) else '✗', '全过' if (a and b and c) else '有失败'))
    return 0 if (a and b and c) else 1


# ══ 五、接真数据 ══════════════════════════════════════════════════════

def report(path, ma):
    import world_model as W
    try:
        si = si_of(ma)
    except KeyError as e:
        print(e)
        print('可用：%s' % [s.ma for s in W.SLICES])
        return 2
    g = Grid.from_csv(path)
    print('读入 %s：%d 纬 × %d 经 = %d 格，值域 %.2f – %.2f'
          % (g.name, g.nlat, g.nlon, g.nlat * g.nlon,
             min(min(r) for r in g.v), max(max(r) for r in g.v)))
    print('切片 %d Ma（%s）\n' % (ma, W.SLICES[si].name))
    print('⚠ 生境格还没有古经度，下面全部是纬向平均——季风的经向不对称被抹掉了。')
    print('  补上经度之前，这份残差只能用来粗筛，不能当验收。\n')
    r = compare(g, si, verbose=True)
    print('\n残差：均值 %+.3f / RMS %.3f / 最大 %.3f K（n=%d）'
          % (r['mean'], r['rms'], r['max'], r['n']))
    return 0


def demo(ma=100):
    """端到端演练：造一份**合成**网格 → 写成 CSV → 读回来 → 出残差表。

    合成数据 = 本模型温度场 + 注入的 HadCM3 型偏差。它不是 GCM 输出，
    只用来证明 CSV 读写、纬度配对、分带统计这条路是通的。
    真数据到了，把 --grid 指向真文件即可，其余代码不动。
    """
    import world_model as W
    si = si_of(ma)
    s = W.SLICES[si]
    bias = lambda la: 8.0 * (abs(la) / 90.0) ** 2 - 2.0 * math.exp(-(la / 20.0) ** 2)
    g = Grid.analytic(lambda la, lo: W.temp_at(la, s) + bias(la), name='SYNTHETIC')

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        '..', 'data', '_gcm_demo.csv')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('# SYNTHETIC — 本模型温度场 + 注入偏差，不是 GCM 输出\n')
        f.write('lat,lon,tas\n')
        for j, la in enumerate(g.lat):
            for i, lo in enumerate(g.lon):
                f.write('%.4f,%.4f,%.4f\n' % (la, lo, g.v[j][i]))
    print('已写 %s（%d 行）\n' % (os.path.relpath(path), g.nlat * g.nlon))
    rc = report(path, ma)
    os.remove(path)
    print('\n（演示文件已删除）')
    return rc


def main(argv):
    if '--demo' in argv:
        m = argv[argv.index('--demo') + 1] if len(argv) > argv.index('--demo') + 1 else '100'
        return demo(int(m))
    if '--grid' in argv:
        p = argv[argv.index('--grid') + 1]
        m = argv[argv.index('--ma') + 1] if '--ma' in argv else '100'
        return report(p, int(m))
    return selftest()


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
