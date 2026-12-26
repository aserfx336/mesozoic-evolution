# -*- coding: utf-8 -*-
"""机制 B：季节性瓶颈与迁徙。

两件事，分开看：

  · **季节容量 θ**——一个区一年里最差那一段定死能养多少。留居者只能吃旱季那一份，
    迁徙者只在湿季用这块地，两者都折算成年均数量。这是 Illius & O'Connor 2000
    的 source–sink 论断，也是 Serengeti 上百万角马存在的理由。
  · **走廊与迁徙资格**——能不能走过去。用地图的经纬度算区间距离，不是 `sibs`。

── 为什么不用 sibs 当走廊 ──────────────────────────────────
`sibs` 是「同帧、同生物群区、最像的 6 个区」，是**借物种**用的邻接表。
v2.132 实测：128 Ma 的 273 条 sibs 边里 262 条跨陆块，同陆块的区对 91% 不在里面。
拿它当迁徙走廊，等于让动物隔着大西洋走亲戚。这里改用 `rings` 多边形的最小边界距离。

── θ 的推导（不是拍出来的）───────────────────────────────
区一年供给：湿季 S·p_wet，旱季 S·κ·p_dry。K0 是按**年总量**标定的承载力。
留居者受旱季限制：

    N·d·p_dry ≤ S·κ·p_dry·...  ⇒  K_res = S_dry/(d·p_dry)

    θ = K_res/K0 = (S_dry/S)/p_dry = κ / (p_wet + κ·p_dry)

κ 是「旱季单位时间生产力 / 湿季单位时间生产力」。干旱越强，p_dry 越大，
κ_eff 越小——两者同时动，θ 在 p_dry ≈ 0.5 附近最深（savanna 约 0.33），
两端都回到 1。两端回 1 不是 bug：

  · p_dry→0 没有旱季，谈不上瓶颈；
  · p_dry→1 没有湿季，年总量本身就等于旱季那点产量，`ch(biome)` 已经罚过一次，
    这里再罚就是双计。

**所以「干旱年」这个词要小心**：调 dry 从 7 到 9，θ 反而升（0.375→0.50）。要模拟
干旱年，调的是 κ（降水掉四成 → κ 0.20→0.12 → θ 0.375→0.246，K −34%），
正好落在 Mduma et al. 1999 的 −36% 上。这条写进 CLI 的 `--kappa` 选项。

── 迁徙距离的定标改了 ────────────────────────────────────
v2.126 设计稿用 Hein et al. 2012 的「体长数守恒」定 D_max = 11.1·m^(1/3)，
20 t 蜥脚类 → 300 km。问题是这个式子给 200 kg 的角马只有 65 km，而 Serengeti
的角马一年走 800 km。Hein 讲的是**家域**随体重缩放，不是迁徙距离；迁徙距离由
资源梯度的空间尺度决定，跟体重无关。

体重决定的是**成本**，不是距离。改用 dispersal 关系 D_cap = C_DISP·m^(1/3)，
用角马定标（200 kg → 单程 400 km）：C_DISP = 400/200^(1/3) = 68。
蜥脚类 20 t 由此得到 1840 km——比 Fricke 的 300 km 大，但 Fricke 那条是
「低地—高地」的最低估计，不是上限，不冲突。

── 迁徙成本 ──────────────────────────────────────────────
年能量预算里花在路上的比例，可以推、不用猜：

    每公里每公斤耗能 ∝ m^(−0.32)（Taylor et al. 1980 的步行者标度）
    每公斤年预算   ∝ m^(−0.25)（Kleiber）
    ⇒ 比例 = 1e-4 · D · m^(−0.07)

20 t 走 600 km 往返 → 3.0%（设计稿估 6%，同量级）。200 kg 角马走 800 km → 5.5%，
和野外实测的「几个百分点」对得上。
"""
import hashlib
import json
import math
import os

# ── 参数 ──────────────────────────────────────────────────────────
# 旱季生产力 / 湿季生产力。常绿林旱季仍有产量，稀树草原旱季只剩河岸绿。
KAPPA = {
    '热带雨林': 0.55,
    '温带森林': 0.30,
    '稀树草原': 0.20,
    '温带草原': 0.18,
    '荒漠': 0.08,
}
KAPPA_DEFAULT = 0.25
KAPPA_DRY_YEAR = 0.60      # 干旱年：κ 乘这个（降水掉四成 → 0.6×0.20=0.12）

DELTA_DRY = 3              # 邻区至少少 3 个旱月，才算「有地方可去」
C_DISP = 68.0              # km·kg^(-1/3)，Connochaetes 200 kg → 400 km 单程
FLY_MUL = 3.0              # 飞行者：Hein 2012 的体长数远高于步行者
FLY_CLADES = ('鸟类', '翼龙类')
# 季节性位移的**下限**。为什么需要这一条：区是相邻的，边界距常常是 0 km，
# 于是 D_cap 再小也算「走得过去」——20 kg 的小型鸟脚类会和 30 t 的蜥脚类
# 一起被判成迁徙。可「跨过边界」不是「季节性迁徙」：真实迁徙是换个取食地，
# 单程就有几百公里（Fricke 2011 的 Camarasaurus 300 km；Serengeti 角马 ~400 km）。
# 取 300 km，于是能迁徙的门槛落在 ~86 kg。
D_MIN = 300.0
ETA_K = 1e-4               # 每 km 迁徙成本 / 年能量预算（推导见模块头）
ETA_MAX = 0.12             # 上限：超过这个数就不是迁徙，是送死
GAP_MAX = 2000.0           # 走廊只记 2000 km 内的邻区，再远谁也走不到

# 旱季可用面积（诊断量，不进 K）。水/绿只剩这一片，捕食集中在这里。
REFUGE_A = 0.60
REFUGE_B = 0.05
REFUGE_MIN = 0.12

# ── 地体 → 陆块 ──────────────────────────────────────────────────
# 17 个地体里 9 个是已拼合的亚洲碎块（华北、华南、塔里木、准噶尔、
# 蒙古–阿穆尔、印支–呵叻、西缅、日本、基梅里）。逐块计数会把一只蜥脚类
# 算成占七八个陆块。归并成 8 个：北美 / 欧洲 / 亚洲 / 非洲 / 南美 / 南极 /
# 澳洲 / 印度。跨陆块要过海，迁徙不给这个口子。
LAND_GROUP = {
    '劳亚西部·北美': '北美',
    '劳亚东部·欧洲': '欧洲',
    '西伯利亚·中亚': '亚洲', '蒙古–阿穆尔': '亚洲', '华北': '亚洲', '华南': '亚洲',
    '塔里木': '亚洲', '准噶尔': '亚洲', '印支–呵叻': '亚洲', '西缅·Sibumasu': '亚洲',
    '日本': '亚洲', '基梅里·伊朗—阿富汗': '亚洲',
    '冈瓦纳中部·非洲': '非洲',
    '冈瓦纳西部·南美': '南美',
    '南极': '南极',
    '澳大利亚': '澳洲',
    '印度·马达加斯加': '印度',
}


def land_of(region):
    """区属于哪个陆块（归并后）。一个区只挂一个地体，所以是单值。"""
    t = region.get('terranes') or []
    if not t:
        return '未知'
    return LAND_GROUP.get(t[0], t[0])


# ── 季节容量 ──────────────────────────────────────────────────────
def kappa_eff(biome, dry, scarcity=1.0):
    """旱季有效生产力比。`scarcity` < 1 表示干旱年（降水下降）。

    κ_eff 在 p_dry ≥ 0.5 之后不再下降——因为 `min(1, p/0.5)` 卡住了。
    这一条不是省事：旱季一旦超过半年，"旱季"这个概念就退化成"常态"，
    该由 ch(biome) 承担，不该在季节项里重复罚。
    """
    p = max(0.0, min(1.0, float(dry) / 12.0))
    kb = KAPPA.get(biome, KAPPA_DEFAULT) * scarcity
    return 1.0 - (1.0 - kb) * min(1.0, p / 0.5)


def theta(biome, dry, scarcity=1.0):
    """留居者能拿到年承载力的几分之几。1.0 = 没有季节瓶颈。

    = S_dry/S / p_dry = κ / (p_wet + κ·p_dry)
    """
    p = max(0.0, min(1.0, float(dry) / 12.0))
    ke = kappa_eff(biome, dry, scarcity)
    den = (1.0 - p) + ke * p
    if den <= 0:
        return 1.0
    return max(0.0, min(1.0, ke / den))


def theta_mig(biome, dry, scarcity=1.0):
    """迁徙者的**年均**承载力份额 = p_wet / (p_wet + κ·p_dry)。

    必须用年均，不能用「在场时的密度」。迁徙者只在湿季用这块地，在场时密度可以
    是 K0 的 1.9 倍（Serengeti 旱季航测那种密度），但它只在场半年，年均下来
    就是这一份。两个口径差一倍，混用会算出「迁徙者数量凭空翻倍」——
    那等于让同一块地既供湿季又白给旱季。

    注意 θ_res + θ_mig ≠ 1（0.375 + 0.782 = 1.16）。差的这一截不是错：
    留居者的平衡数被旱季定死，它的年取食量只等于 S_dry，湿季那阵「长膘」的
    部分被这个两季聚合模型丢掉了。要补回来得按月步进，那是另一件事。
    """
    p = max(0.0, min(1.0, float(dry) / 12.0))
    ke = kappa_eff(biome, dry, scarcity)
    den = (1.0 - p) + ke * p
    if den <= 0:
        return 1.0
    return max(0.0, min(1.0, (1.0 - p) / den))


def f_refuge(dry):
    """旱季还能用的面积占比。只作诊断与页面显示，不乘进 K。"""
    return max(REFUGE_MIN, REFUGE_A - REFUGE_B * float(dry))


# ── 迁徙资格 ──────────────────────────────────────────────────────
def d_cap(mass, clade=None):
    """一次季节性迁徙能覆盖的单程距离，km。"""
    mul = FLY_MUL if clade in FLY_CLADES else 1.0
    return C_DISP * max(float(mass), 1e-6) ** (1.0 / 3.0) * mul


def eta_cost(mass, dist_km):
    """把往返 `dist_km` 花掉的年能量预算份额。"""
    if dist_km <= 0:
        return 0.0
    return min(ETA_MAX, ETA_K * 2.0 * float(dist_km) * max(float(mass), 1e-6) ** -0.07)


def d_min(clade):
    """季节性位移的下限。飞行者不适用——飞行把 300 km 变成几小时的事，
    这条下限编的是「地面动物换不了取食地」，对鸟和翼龙没有意义。"""
    return 0.0 if clade in FLY_CLADES else D_MIN


def pick_target(mass, clade, biome, dry_here, neighbours, dry_of):
    """选最近的、旱月少 ≥3 个月、走得过去、而且**走了确实更划算**的邻区。

    `neighbours` = [(nid, gap_km), ...]；`dry_of` = {nid: dry}。
    只做一跳、只挑最近的一个——多跳会把迁徙变成旅行商问题，第一版不碰。

    最后那条「更划算」不能省。没有湿季的区（dry=12）θ_mig = 0：在那里「只吃
    湿季那一份」等于什么都不吃，走就是送死。只判「能不能走到」的话，这类区
    的物种会被判成全部迁徙，然后 K 归零、整区清空。动物不会这么干。

    也不能只判「跨得过边界」：区是相邻的，边界距常常是 0 km，于是 20 kg 的
    小型鸟脚类会和 30 t 的蜥脚类一起被判成迁徙。所以地面动物要走满 D_MIN。
    """
    gain_stay = theta(biome, dry_here)
    gain_go = theta_mig(biome, dry_here)
    if gain_go <= gain_stay:
        return None
    dm = d_min(clade)
    cap = d_cap(mass, clade)
    if cap < dm:                 # 走不了那么远，就别假装能走
        return None
    best = None
    for nid, gap in neighbours:
        dist = max(gap, dm)
        if dist > cap or gap > GAP_MAX:
            continue
        if dry_of.get(nid, 0) > dry_here - DELTA_DRY:
            continue
        if gain_go * (1.0 - eta_cost(mass, dist)) <= gain_stay:
            continue
        if best is None or gap < best[1]:
            best = (nid, gap)
    if best is None:
        return None
    return {'to': best[0], 'gap': best[1], 'dist': max(best[1], dm),
            'eta': eta_cost(mass, max(best[1], dm))}


def factor(mass, clade, biome, dry_here, neighbours, dry_of, scarcity=1.0):
    """一步到位给 (K 乘子, 说明)。调用方一般用 pick_target + 身份反推，
    但原型和外部脚本直接用这个更省事。"""
    t = pick_target(mass, clade, biome, dry_here, neighbours, dry_of)
    if t is None:
        return theta(biome, dry_here, scarcity), None
    return theta_mig(biome, dry_here, scarcity) * (1.0 - t['eta']), t


# ── 走廊：区间最小边界距离 ────────────────────────────────────────
CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     'data', 'corridor_v1.json')


def _vertices(region, target=60):
    """多边形顶点采样，转成 3D 单位向量（跨 180° 经线也不出错）。"""
    out = []
    for ring in region.get('rings') or []:
        n = len(ring) // 2
        if n < 3:
            continue
        step = max(1, n // target)
        for i in range(0, n, step):
            lo = math.radians(ring[2 * i])
            la = math.radians(ring[2 * i + 1])
            out.append((math.cos(la) * math.cos(lo),
                        math.cos(la) * math.sin(lo),
                        math.sin(la)))
    return out


def _gap_km(a, b):
    """两组单位向量之间的最小大圆距离（km）。"""
    best = 4.0
    for ax, ay, az in a:
        for bx, by, bz in b:
            d = (ax - bx) ** 2 + (ay - by) ** 2 + (az - bz) ** 2
            if d < best:
                best = d
    return 2.0 * 6371.0 * math.asin(min(1.0, math.sqrt(best) / 2.0))


def _centroid(vs):
    n = len(vs) or 1
    return (sum(v[0] for v in vs) / n, sum(v[1] for v in vs) / n, sum(v[2] for v in vs) / n)


def _radius(vs):
    """质心到最远顶点的**弧长**（km）。

    注意别拿弦长当公里：单位向量之间的欧氏距离最大只有 2，直接当半径去减
    质心距，等于把六千公里的半径算成一公里——预筛会把真正相邻的区对整批丢掉。
    """
    cx, cy, cz = _centroid(vs)
    best = max((math.sqrt((v[0] - cx) ** 2 + (v[1] - cy) ** 2 + (v[2] - cz) ** 2)
                for v in vs), default=0.0)
    return 2.0 * 6371.0 * math.asin(min(1.0, best / 2.0))


def build_corridor(frame, land_of, gap_max=GAP_MAX):
    """一个帧的走廊图：{区id: [[邻区id, 边界距离 km], ...]}。

    只连同陆块的区。跨陆块要过海——`map` 的填充规则已经按陆块处理过，
    这里不再重复判断，也不给「游过去」留口子。
    """
    regs = frame['regions']
    V = {r['id']: _vertices(r) for r in regs}
    R = {k: _radius(v) for k, v in V.items()}
    C = {k: _centroid(v) for k, v in V.items()}
    land = {r['id']: land_of(r) for r in regs}
    out = {r['id']: [] for r in regs}
    ids = [r['id'] for r in regs]
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = ids[i], ids[j]
            if land[a] != land[b]:
                continue
            # 质心距减两个半径是 gap 的下界；超过 gap_max 就不必算多边形距离
            dx = C[a][0] - C[b][0]
            dy = C[a][1] - C[b][1]
            dz = C[a][2] - C[b][2]
            chord = math.sqrt(dx * dx + dy * dy + dz * dz)
            cent = 2.0 * 6371.0 * math.asin(min(1.0, chord / 2.0))
            if cent - R[a] - R[b] > gap_max:
                continue
            g = _gap_km(V[a], V[b])
            if g > gap_max:
                continue
            out[a].append([b, round(g, 1)])
            out[b].append([a, round(g, 1)])
    for k in out:
        out[k].sort(key=lambda x: x[1])
    return out


def corr_fp(rmap):
    """region_map 的几何指纹：帧号 + 区 id + 每环点数 + 首点。

    只取这几样就够——改 rings（哪怕只磨一个角）会改点数或首点，切区/并区
    会改 id 集合。比全量哈希便宜两个数量级，也不用把 10 MB 的环读两遍。
    """
    h = hashlib.md5()
    for fr in rmap['frames']:
        h.update(b'%d|' % fr['ma'])
        for r in fr['regions']:
            h.update(r['id'].encode())
            for ring in r.get('rings') or []:
                h.update(b'%d:' % (len(ring) // 2))
                if len(ring) >= 2:
                    h.update(b'%d,%d;' % (ring[0], ring[1]))
    return h.hexdigest()[:16]


def corr_frames(obj):
    """走廊缓存既可能是旧版的裸列表，也可能是 {'fp','frames'}。"""
    return obj['frames'] if isinstance(obj, dict) else obj


def load_corridor(rmap, land_of, rebuild=False):
    """走廊按帧缓存到磁盘——多边形距离是纯几何量，跟生态参数无关。

    **缓存必须按几何指纹校验，不能只数帧数**。2026-11-15 的教训：切区
    （`split_regions` 把 1 708 个区切成 1 760）和 `tidy_land`/`tidy_regions`
    都只改 `region_map`，帧数一直是 34——旧逻辑看到「34 == 34」就直接用
    缓存，于是新切出来的 R09-c、R01-b 在走廊表里根本不存在，游戏里
    那些区显示「没有可达邻区」。指纹一变就重建。
    """
    fp = corr_fp(rmap)
    if not rebuild and os.path.exists(CACHE):
        try:
            with open(CACHE, encoding='utf-8') as f:
                raw = json.load(f)
            if isinstance(raw, dict) and raw.get('fp') == fp \
                    and len(raw.get('frames') or []) == len(rmap['frames']):
                return raw['frames']
        except (ValueError, OSError):
            pass
    out = []
    for fr in rmap['frames']:
        out.append(build_corridor(fr, land_of))
    with open(CACHE, 'w', encoding='utf-8') as f:
        json.dump(dict(fp=fp, frames=out), f, ensure_ascii=False,
                  separators=(',', ':'))
    return out


# ── 诊断 ──────────────────────────────────────────────────────────
THETA_TABLE = [(0, '无旱季'), (2, '弱'), (4, '中'), (6, '强'), (8, '很强'), (11, '极端')]


def report():
    """打印 θ 随干旱月数与生物群区怎么变。"""
    for lab, fn in (('留居 θ_res', theta), ('迁徙 θ_mig', theta_mig)):
        print('\n%s' % lab)
        print('%-8s' % '旱月', ''.join('%9s' % b for b in KAPPA))
        for dry in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12):
            row = ''.join('%9.3f' % fn(b, dry) for b in KAPPA)
            print('%-8d%s' % (dry, row))
    print('\nκ 降四成（干旱年）后：')
    for b in KAPPA:
        print('  %-8s dry=7  留居 %.3f → %.3f  (K ×%.2f)'
              % (b, theta(b, 7), theta(b, 7, KAPPA_DRY_YEAR),
                 theta(b, 7, KAPPA_DRY_YEAR) / theta(b, 7)))
    print('\nD_cap 与迁徙成本：')
    for m in (0.01, 0.1, 1, 10, 100, 1000, 8000, 20000, 50000):
        print('  %-10s %6.0f km   往返 600 km 成本 %.1f%%'
              % ('%g kg' % m, d_cap(m), 100 * eta_cost(m, 300)))


if __name__ == '__main__':
    report()
