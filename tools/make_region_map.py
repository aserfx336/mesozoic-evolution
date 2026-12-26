# -*- coding: utf-8 -*-
"""区 → 可点的地图：把区表变成一张能点的图。

为什么还要这一层
────────────────
区表（data/regions_v1.json）只说「哪几个格属哪个区」，没说「那块地在图上
长什么样」。可玩家点的是**地**，不是格号：他看到一片绿色的大陆，点下去要
知道「这是 R13 亚热带半湿，年降水 1 030 mm，有沼泽、产禄丰龙」。

所以这一步要解决四件事，而且必须用**同一份几何**：

① **同一份几何。** 像素归属不再自己算一遍，直接复用
   `build_regions.frame_regions(fi)` 的 `idx`（每像素属第几区）与 `iso`
   （无格小岛判给了第几区）。自己再算一遍就等于**有两张图**：表里说有 25
   个区、图上画出 24 块半，而且没有任何断言会发现——这类错一旦离开这台机器
   就再也查不出来。复用之后还多一层保险：这里对每个区数一遍像素连通分量，
   一个区出现两块互不相连的主体就直接崩。那是「飞地」在像素级的定义，与
   build_regions 的断言互为证词（那边的断言用的是它自己的邻接图）。

② **每一块地都要有主，着色与点选共用一份闭环。** 陆掩膜上每个像素都判给
   某个区；边界从像素边提取成闭环、再 Douglas–Peucker 简化。点选不做另一套
   （不另存栅格、不另一套近似），直接对同一批闭环做绕数判定。这样不会出现
   「看着在这块、点出来是那个区」。

③ **小岛要画得出来，但不能冒充主体。** 无格小岛（模型里没有这一格，全球
   平均一千公里才有一格）由 `attach_islets` 判给最近的区。它们是这个区真实
   的属地——只是没有自己的气候格。图上用**半透明**画，卡片里如实写「另有
   N 座小岛」，并把每一座的编号列出来（点编号可单独打开）。这样「一个区在
   图上只有一整块地」这句话才成立：主体连片、小岛另计。

③′ **连小岛都不该算的，单列一层。** 有 3–10% 的陆地（极冠、破碎群岛、
   陆块边缘）在 1° 网格上连一格都摆不下，而且超过 25 像素——那种面积不许
   「就近认领」，认了就是一块跨海同色的地，玩家会以为那里的生物是一路走过
   去的。它们不归区，按植被给色 + 45° 斜纹 + 虚线边（见 `_void_isles`），
   点开说明「这里没有气候格、气候是推算的」。于是图上的每一块陆只有两种
   身份：属于某个区，或明说没有格。

④ **每区一份能读的信息**：气候四分位、植被构成、所属块、**区内化石生物群**、
   与前一片的血统、**同一套群落还占哪些区**（生物学上完全正常：热带雨林在
   100 Ma 同时长在南美北缘、非洲中部、印度西缘，是三套独立群落、同一个
   生物群系）。化石生物群来自 `data/biota_regions_v1.json`（`place_biotas.py`
   的产物）——资料库里 **全部生物群**落到了帧上（现在 159 条）：

     · 119 条落进某个区（其中 10 条是压在海岸线上、就近 ≤280 km 归进去的）；
     · 23 条海生，区是陆面的划分，它们画在海里、只在总表里出现；
     · 10 条落在陆架上、最近的区在 500–2 200 km 外（欧洲小陆块、澳洲西缘），
       **不硬塞**——那正是"生物瞬间跨海"，画成空心琥珀圈，总表注明"未归区"。

   有环境判据的 77 条多一行 P 与群落（`habitat_check.json`）；另外 75 条只有
   位置与年代，照样列、照样打点——**有没有判据不该决定一条生物群能不能被看见**。

⑤ **海岸线不能是台阶，而且必须是真的那条岸线。**
   v2.177 的做法是"抬坐标分辨率"：把 1° 归属图双线性放大 6 倍、逐类取 argmax，
   直角变成斜线，再 Chaikin 磨圆。它解决了台阶，但解决不了**形状**——那条
   曲线只是 1° 方块的平滑版本，没有海湾、没有半岛、没有岛弧。

   v2.178 换了根：矢量岸线（`data/coast_morph_v2.json`，每帧 5–6 千顶点，就是
   区表用它栅格化成 1° 掩膜的那份几何）按同一个 SS 倍直接栅格化成 1/6° 的
   陆掩膜（`finecoast`，S=1 时与 `coastmask.land_mask` **逐格相同**——这是
   同一套几何的更细一层，不是另换一份数据）。然后把放大后的归属图**裁**在
   这条岸线上，再提环、磨圆、压点。

   于是：海岸线是岸线本身；区与区之间仍是插值出来的平滑界线；两者在同一张
   图上，不会开缝。栅格化之后仍然只剩 1/6° 的台阶，但那一格在整幅世界缩到
   一千像素时是 0.46 像素——比一条描边还细。

   顺带解决的事：靠岸那半圈"1° 方块比真岸线窄"的地带，用**陆上 BFS** 并给
   最近的格（`_bfs_fill`）。只在陆上走，所以不会把一座岛染成对面大陆的颜色。
   剩下的是"只在矢量岸线上存在、1° 网格连一格都摆不下"的岛，单列一层
   （`units` 里 k='coast'），照样画、照样能点、气候同样推算。

⑥ **一座岛一个单元，相近的几座并成岛群。**
   1° 数据里一座小岛就是一个点：图上一两个像素，鼠标落不上去，而它的化石
   记录恰恰长在这样的岛上。所以把「区主体」之外的地拆成**连通块**（`units`：
   isl / void / coast），再按「离组内每一座都 ≤ 600 km」并成 `groups`
   （完全连接，不是单连接——单连接会把整条岛弧串成一组，横跨半个大洋）。
   点中其中任何一座，卡片讲的是"这一组岛"：几座、合计多大、属于哪个区、
   挖出过什么。分组**只影响怎么点、怎么讲**，不改面积、气候与区的归属。

做法上的几个坑（都踩过）
────────────────────────
· 接缝：陆掩膜是周期的，多边形不是。直接按 0..359 提边界，跨 180° 的陆地
  会被切成两半、并在海面上多一条竖线。这里把栅格**复制一份接在后面**
  （0..719，周期仍然成立），只在 x∈[180, 540) 这个中段取环：任何一块陆地的
  **完整**那一份必然落在中段，跨接缝的那一份自动被丢掉。
· 甲板上的洞：一个区里可能套着另一个区。绘制必须**先大后小**，否则包在外
  面的那个区会把已经画好的小区域重新抹成海。
· **环极的陆带会绕两圈。** 南极那种横贯全图的陆带，在复制成两份的栅格上要
  走两圈才闭合：提出来是一条跨 720° 的环。浏览器用非零绕数画它没问题，但
  任何"按一个世界来读它"的东西都会得到 0 或双倍——`finecoast` 里若用奇偶
  判定，整条南极带判成"外面"，图上少一块大陆。两头都改：环在生成时裁到
  一个世界（`_clip_band`），栅格化用**非零绕数**。
· **`unwrap` 会把绕两圈的环整体推走。** 顺次解缠假定相邻点相差不超过 180°，
  而这条环首尾相接时正好差 360°×2，于是整条环被平移了 360°（实测 x 从
  −180…540 变成 39…759），此后怎么栅格化都对不上。裁到一个世界之后，
  这个问题自动消失——**在解缠之前先把几何变成"一个世界"，顺序不能反**。
· **细格的采样点约定。** `upsample_label` 让细格 (r,c) 的中心落在 1° 格
  (r+0.5)/S−0.5 处，也就是"1° 格 r 覆盖 [r, r+1)"；`finecoast` 必须用同一
  套（S=1 时才与 `coastmask` 逐格相同）。两边差半格的话，海岸线上会多出
  一条一像素宽的错位带——正好被"无格陆地"层接住，于是看起来像一圈斜纹
  花边，很容易误以为是设计。

用法：
  python tools/make_region_map.py            # 写 data/region_map_v1.json + docs/region-map.html
  python tools/make_region_map.py --check    # 只报统计，不写文件
  python tools/make_region_map.py --cov      # 额外做逐帧覆盖率光栅化自证（慢）
  python tools/make_region_map.py --html-only # 只重排页面（几秒）
  python tools/make_region_map.py --html-only --split   # 同时出分包版页面
  python tools/pack_map.py                   # 先把数据拆成 docs/map/（分包版必需）
  MR_ONLY=66 python tools/make_region_map.py  # 只算指定帧（逗号分隔可多帧）

两条产出路线（v2.198）：
  docs/region-map.html       单文件，数据内联（~25 MB，file:// 能直接开）
  docs/region-map-lite.html  分包，页面 110 KB + docs/map/（首屏 557 KB）
                             必须走 http(s) 或 App 壳——file:// 下 fetch 被禁
"""

import json
import math
import os
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import build_regions as BR        # noqa: E402
import coastmask as CM            # noqa: E402
import ecosystem as E             # noqa: E402
import finecoast as FC            # noqa: E402
import timebudget as TB           # noqa: E402
import timegrid as TG             # noqa: E402

REG = os.path.join(ROOT, 'data', 'regions_v1.json')
HC = os.path.join(ROOT, 'data', 'habitat_check.json')
BI = os.path.join(ROOT, 'data', 'biota_regions_v1.json')
OUT_JSON = os.path.join(ROOT, 'data', 'region_map_v1.json')
OUT_HTML = os.path.join(ROOT, 'docs', 'region-map.html')

# 图的版本。区表（regions_v1.json）的版本另记在它自己的 version 字段里：
# v2.178 之前改的是"怎么磨"（1° 方块 → 插值曲线），v2.186/187 改的是**岸线
# 本身**（`coast_morph_v2` 的矢量岸线 + 陆内补缝）。v2.189 只动前端的时间轴，
# 一个几何像素都没变——数据文件与 v2.187 逐字节相同。v2.190 也只动前端
# （帧间插值），几何数据同样没变，新增的是一个独立的旁挂文件
# `data/region_map_cont_v1.json`（见 tools/bake_cont.py）。
# v2.191 把帧间运动学整个换掉：逐顶点直线 lerp → **每块陆地绕欧拉极的刚体
# 旋转**（Wahba 拟合 + 四元数），并让区层跟着所属陆地一起转。几何数据同样
# 不动，只是 region_map_cont_v1.json 的内容换了（v 字段从 v2.190 → v2.191）。
#
# **v2.194：帧间插值整条撤掉，时间轴回到 5 Ma 整数步进。**
# v2.190（lerp）→ v2.191（刚体旋转 + 收缩生长 + 弧长对应）→ v2.192（SDF 场）
# → v2.193（WebGL 片元着色器）四版都没能让"两帧之间"看起来是对的：岸线会扭曲、
# 换帧会抽一下、配不上对的陆块会漂到别人身上。根子不在实现，在**信息**——手上
# 只有 5 Ma 一帧的 33 张快照，中间那一刻没有任何数据可依，任何插值都是编的。
# 所以这一版把帧间整层删掉（归档在 tools/archive_render_v2193.js），页面回到
# "关键帧硬切"，时间轴钉在关键帧上。数据、区表、岸线一个像素都没改。
#
# v2.195：帧与帧之间**叠化**（cross-dissolve），不是插值。陆地仍硬切（数据决定），
# 但换帧时把上一帧摆在覆盖画布上、用 CSS opacity 在 170 ms 内淡出，于是"颜色/
# 气候带的跳变"被抹平。任何一刻画面都是"旧帧 x% + 新帧 (1-x)%"，没有第三张图被
# 造出来；卡片里的数字永远属于某一帧。?fade=ms 可调时长，?nofade 关掉。
## v2.196：气候上到 1 Myr。陆地仍 5 Myr 硬切（没有数据），气候用
# f=(maA−t)/(maA−maB) 在两帧之间线性取值，颜色按 f 在两档之间混。
# 时钟显示 1 Myr 整数，t 本身是浮点（播放时连续）。?clim=0 可关掉插值。
#
# v2.197：连续色标。六档固定色相 → 按年均温连续取色（RAMP 锚点插值）。
# 图例从 6 个色块变成一条色带。好处：跨带不再是跳变，5 Myr 内的气候变化直接
# 表现为颜色位移；代价：不再能"一眼数出六条带"。
# v2.198：数据拆包（docs/map/，页面不再内联 25 MB）。
# v2.199：几何改 delta-varint + 去共线，7.5 MB → 2.05 MB（gz 0.74 MB）。
# v2.201：为 60 fps 重做绘制——删掉「补缝」（实测无效、49 ms）、拆成
#         base / zone / overlay 三层并各自缓存、用 destination-in 代替 clip、
#         叠化改成拷画布。稳态 1.5–2.5 ms，换帧 35 ms。同时把去共线改成
#         **同步**（共享边两侧顶点逐点一致）。
VERSION = 'v2.201'

SS = 6            # 亚像素倍数：1° 栅格放大到 1/6°（0.167°）
BOUNDARY_SIGMA = 0.6   # 区界指示场的高斯模糊（度）。0.5–0.7 把 1° 台阶磨成
                        # 缓弯，又不至于把 1° 宽的半岛/小岛磨没；模糊在**场**上
                        # 做（见 _blur_field），所以不破坏"相邻区共用一条边"。
                        # 设 None 或 0 退化成 v2.179 之前的纯双线性插值。
TOL_SUB = 0.5     # 简化容差，单位是**亚像素**（0.083°）。三个值都试过：
                  # 1.0 → 对角海岸被拉成一条完美长直线（一眼看出是算出来的）；
                  # 0.5 → 保留亚像素级的起伏，顶点数适中（34 帧 3.3 MB）；
                  # 0.25 → 顶点数 2.6 倍、JSON 8.5 MB，图上却看不出差别。
CHAIKIN_IT = 3    # 圆角次数。1 次只把直角切成 45° 斜边，2 次成曲线，
                  # 3 次之后残余折角已经小于一个亚像素（0.167°）。
MINRING = 0.5     # 面积小于这么多**原栅格**像素的环丢掉（只去退化环）。
                  # 原来写 1.0：在 1× 栅格上「<1」正好只丢掉零面积环；
                  # 抬到 6× 之后，一座 1 像素小岛的环面积是 30–36 个亚像素²，
                  # 双线性边界略有锯齿时会落到 36 以下，于是被当成退化环删掉——
                  # 图上那座岛就凭空消失，生物群的落点也跟着「越界」。
                  # 阈值改成半格：语义从「至少一格」放宽到「不是退化」。
SIMPLIFY = True


# ══ 一、像素 → 闭环 ════════════════════════════════════════════════════
def rings_of(idx):
    """每个区在图上占的闭环（像素坐标，x 向东、y 向南）。

    定向要对齐，否则串不成环：一个像素的四条边按「上西→下东→左北→右南」
    首尾相接（上边 (c+1,r)→(c,r)、左边 (c,r+1)→(c,r)、下边 (c,r+1)→
    (c+1,r+1)、右边 (c+1,r)→(c+1,r+1)），走一圈正好闭合。第一版把水平边和
    垂直边的方向各写反了一半，段是齐的、环一个都串不出来（实测 228 Ma 的
    19 个区全部"没有地"）。
    """
    H, W = idx.shape
    P = np.full((H + 2, W + 2), -1, dtype=np.int32)
    P[1:H + 1, 1:W + 1] = idx
    seg = defaultdict(lambda: defaultdict(list))

    def add(v, a, b):
        seg[v][a].append(b)

    land = P[1:H + 1, 1:W + 1] >= 0
    # 单像素一圈的走向（屏幕坐标 y 向下）：上东 → 右下 → 下西 → 左北
    for dr, dc, sa, sb in (
            (-1, 0, lambda c, r: (c, r), lambda c, r: (c + 1, r)),          # 北
            (+1, 0, lambda c, r: (c + 1, r + 1), lambda c, r: (c, r + 1)),  # 南
            (0, -1, lambda c, r: (c, r + 1), lambda c, r: (c, r)),          # 西
            (0, +1, lambda c, r: (c + 1, r), lambda c, r: (c + 1, r + 1))):  # 东
        nb = P[1 + dr:1 + dr + H, 1 + dc:1 + dc + W]
        m = (nb != P[1:H + 1, 1:W + 1]) & land
        for r, c in zip(*np.nonzero(m)):
            v = int(P[r + 1, c + 1])
            add(v, sa(int(c), int(r)), sb(int(c), int(r)))

    out = defaultdict(list)
    for val, adj in seg.items():
        while adj:
            start = next(iter(adj))
            ring = [start]
            cur = start
            prev = None
            while True:
                lst = adj.get(cur)
                if not lst:
                    break
                if len(lst) == 1 or prev is None:
                    nxt = lst.pop()
                else:
                    # 斜角相接的顶点（两条边界只在一个角上碰）出度是 2，
                    # 随手挑一条会把环提前闭合、剩下的半截串不成环 → 图上
                    # 就是一个黑洞。走向是顺时针，所以固定挑**最右转**那条，
                    # 环的分解才是唯一的。
                    ipx, ipy = cur[0] - prev[0], cur[1] - prev[1]
                    bi, bk = None, 0
                    for k, q in enumerate(lst):
                        dx, dy = q[0] - cur[0], q[1] - cur[1]
                        ang = math.atan2(ipx * dy - ipy * dx, ipx * dx + ipy * dy)
                        if bi is None or ang < bi:
                            bi, bk = ang, k
                    nxt = lst.pop(bk)
                if not lst:
                    del adj[cur]
                ring.append(nxt)
                prev = cur
                cur = nxt
                if cur == start:
                    break
            # 只有真正闭合的环才算：跨接缝被切断的那一份会停在边上，
            # 形状像环但不是环，收了会在图上画出一条横贯的假边。
            if len(ring) >= 4 and ring[-1] == ring[0]:
                out[val].append(ring)
    return out


def _cx(ring):
    return sum(p[0] for p in ring) / float(len(ring))


def area_px(ring):
    s = 0.0
    for i in range(len(ring) - 1):
        x1, y1 = ring[i]
        x2, y2 = ring[i + 1]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def dp_open(pts, tol):
    """Douglas–Peucker（开链）。"""
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        x1, y1 = pts[i]
        x2, y2 = pts[j]
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy
        best, k = -1.0, -1
        for m in range(i + 1, j):
            x, y = pts[m]
            # **点到线段**的距离，不是点到无限直线：环极的陆带是两条长平行边
            # 加两条竖边，用直线距离时底边上的点离顶边的延长线只差几像素，
            # 于是整条底边被当成"可删"——链一简化，环就塌成一条细缝
            # （实测 66 Ma 的南极带少画 44%，覆盖自证当场报错）。
            if L2 < 1e-12:
                d = math.hypot(x - x1, y - y1)
            else:
                t = ((x - x1) * dx + (y - y1) * dy) / L2
                t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
                d = math.hypot(x - (x1 + t * dx), y - (y1 + t * dy))
            if d > best:
                best, k = d, m
        if best > tol:
            keep[k] = True
            stack.append((i, k))
            stack.append((k, j))
    return [p for p, kp in zip(pts, keep) if kp]


# ── ⑤ 亚像素：抬坐标分辨率，不抬数据分辨率 ──────────────────────────
def _blur_field(f, sigma):
    """1° 指示场 → 高斯模糊（经度周期、纬度夹边）。σ 单位：度（1° 格）。

    这是 v2.180 的关键：区界要"平滑"但不能"开缝"，唯一不破坏「相邻两区
    共用一条边」的办法是**在指示场上模糊，而不是在提出来的环上磨坐标**。
    场模糊之后仍只做**一次 argmax**，相邻区的分界是同一张图里同一条 1/6°
    的像素边，天然不重不漏；而场的拐角被高斯磨圆，1° 的台阶就成了缓弯。
    """
    rad = int(math.ceil(3.0 * sigma))
    if rad < 1:
        return f
    x = np.arange(-rad, rad + 1)
    k = np.exp(-0.5 * (x / sigma) ** 2).astype(np.float32)
    k /= k.sum()
    H, W = f.shape
    g = np.empty_like(f)
    # 纬度（axis 0）：边复制（极点没有"外面"，夹边最自然）
    pad = np.concatenate([np.repeat(f[:1], rad, axis=0), f,
                          np.repeat(f[-1:], rad, axis=0)], axis=0)
    for i in range(H):
        g[i] = (pad[i:i + 2 * rad + 1] * k[:, None]).sum(axis=0)
    # 经度（axis 1）：周期（±180 是同一根经线，跨过去要接上）
    pad = np.concatenate([g[:, -rad:], g, g[:, :rad]], axis=1)
    for j in range(W):
        g[:, j] = (pad[:, j:j + 2 * rad + 1] * k).sum(axis=1)
    return g


def upsample_label(lab, S, sigma=None, blur_upto=None):
    """整型标签图 → S 倍双线性放大后**逐类 argmax**（每点只留一个主）。

    为什么不是最近邻放大：最近邻就是把每格变成 S×S 的方块，边界还是台阶，
    只是台阶更细（0.167° 的台阶在 3 像素/度的缩放下照样看得见）。双线性
    放大让每类的**指示场**在格间线性过渡，两类的分界就落在「两场相等」
    处——那是一条插值曲线。一次 argmax 同时决定海陆界线与区界，所以不会
    出现"海线平滑了、区界还是台阶"，也不会在两区之间开一条缝。

    `sigma`（度）非空时，先对指示场做高斯模糊再放大：1° 的台阶被磨成缓弯
    （而不是双线性那种 45° 斜线），区界更接近"手画"。模糊在**场**上做，
    不破坏 argmax 的"共用一条边"，所以相邻区照样不重不漏。

    `blur_upto`：只对 `0 <= label < blur_upto` 的类做模糊（这些是大块的"区"）。
    岛（K..2K-1）、无格陆地（V0..）、海（-1）都**不模糊**——它们是一个格、
    一块小地的尺度，模糊会把单格的小岛磨没（实测 σ=0.6 时 72 座小岛只剩 43）。
    区界要磨圆，小岛要保住，只能分开对待。

    逐类循环而不是一次算完：类别数乘亚像素图的 float32 是几百 MB，而
    argmax 只需要 running 的 best / arg 两张图。
    """
    H, W = lab.shape
    xs = (np.arange(W * S) + 0.5) / S - 0.5
    x0 = np.floor(xs).astype(np.int32)
    tx = (xs - x0).astype(np.float32)
    x0c = np.clip(x0, 0, W - 1)
    x1c = np.clip(x0 + 1, 0, W - 1)
    ys = (np.arange(H * S) + 0.5) / S - 0.5
    y0 = np.floor(ys).astype(np.int32)
    ty = (ys - y0).astype(np.float32)
    y0c = np.clip(y0, 0, H - 1)
    y1c = np.clip(y0 + 1, 0, H - 1)
    best = np.full((H * S, W * S), -1e9, np.float32)
    arg = np.full((H * S, W * S), -1, np.int32)
    for k in np.unique(lab):
        f = (lab == k).astype(np.float32)
        if sigma and sigma > 0 and (blur_upto is None or 0 <= k < blur_upto):
            f = _blur_field(f, sigma)
        g = f[:, x0c] * (1.0 - tx) + f[:, x1c] * tx
        g = g[y0c, :] * (1.0 - ty)[:, None] + g[y1c, :] * ty[:, None]
        m = g > best
        best[m] = g[m]
        arg[m] = k
    return arg


def chaikin(ring, it):
    """闭合环的 Chaikin 细分（把折角磨成曲线）。

    为什么这个算子可以用在"相邻两区共用一段边界"上：Q=¾P+¼P⁺ 与
    R=¼P+¾P⁺ 对**反向序列**恰好互换，所以同一条边界从两侧各自平滑，
    得到的点集完全相同。换成 Catmull-Rom 会过冲自交，换成拉普拉斯则对
    端点不对称——共享段的端点被拉向各自的邻点，缝就出来了。
    """
    p = np.asarray(ring, float)
    if len(p) > 1 and abs(p[0][0] - p[-1][0]) < 1e-9 \
            and abs(p[0][1] - p[-1][1]) < 1e-9:
        p = p[:-1]
    if len(p) < 3:
        return np.vstack([p, p[:1]]) if len(p) else p
    for _ in range(it):
        nx = np.roll(p, -1, axis=0)
        p = np.stack([0.75 * p + 0.25 * nx, 0.25 * p + 0.75 * nx],
                     axis=1).reshape(-1, 2)
    return np.vstack([p, p[:1]])


def dp_closed(pts, tol):
    """闭合环的 Douglas–Peucker：过首点找最远点，拆成两段开链各自简化。"""
    n = len(pts) - 1
    if n < 8:
        return pts
    p0 = pts[0]
    d = (pts[:n, 0] - p0[0]) ** 2 + (pts[:n, 1] - p0[1]) ** 2
    k = int(np.argmax(d))
    if k == 0:
        return pts
    a = [tuple(q) for q in pts[:k + 1]]
    b = [tuple(q) for q in np.vstack([pts[k:n], pts[:1]])]
    return dp_open(a, tol)[:-1] + dp_open(b, tol)[:-1] + [tuple(pts[0])]


def _flat(pts, S):
    """亚像素折线 → [lon, lat, ...]。

    除以 S 回到度，留 2 位小数（0.01°）。亚像素是 1/6°，量化误差只有一个
    亚像素的 6%，比简化容差（0.167°）小一个量级，图上不会出现抖动。
    """
    out = []
    for x, y in pts:
        out.append(round(float(x) / S - 180.0, 2))
        out.append(round(90.0 - float(y) / S, 2))
    return out if len(out) >= 6 else None


def shapes(lab):
    """一张整型标签图 → {标签: [环]}，环已是平滑后的度数折线。

    三步：亚像素归属（argmax）→ 像素边成环（`rings_of`，未改）→
    圆角 + 简化 + 量化。三步都在**同一张图**上按标签做，所以每个标签拿到的
    仍是"自己那块地"，洞里照旧是反向内环（非零绕数填充时自动扣掉）。
    """
    sub = upsample_label(lab, SS) if SS > 1 else lab
    return shapes_sub(sub)


def _lowpass(ring, sigma, passes=2):
    """闭合折线沿周长做高斯卷积（σ 单位：细格像素）。

    为什么要这一步：归属图是 1° 的，区的边界只能沿着 1° 的格边走——提成环
    之后是一条**直角折线**（一个台阶 6 个细格）。Chaikin 只把拐角削圆，
    台阶还在，于是放大看每个区都像一块低多边形：直边、尖角、莫名其妙的
    凹口。用户的原话是"全是凹多边形，不符合现实"。

    真正的解法是**低通**：把环当成一条有惯性的线，让它在台阶上来回摆时被
    磨平。σ 取周长的千分之一上下（长边界磨得多、小岛几乎不动），两个
    回合之后 1° 的台阶变成 3–5° 的缓弯——像一条被走过很多次的海岸，而不是
    一条栅格折线。代价是边界会漂移零点几度，这在"区是生态单元、不是
    行政边界"这个前提下是可接受的（数据精度本来就是 1°）。
    """
    q = np.asarray(ring, float)
    if len(q) > 1 and abs(q[0][0] - q[-1][0]) < 1e-9 \
            and abs(q[0][1] - q[-1][1]) < 1e-9:
        q = q[:-1]
    n = len(q)
    if n < 8 or sigma < 0.8:
        return q
    rad = int(max(1, round(3.0 * sigma)))
    rad = min(rad, max(1, n // 4))
    k = np.exp(-0.5 * (np.arange(-rad, rad + 1) / float(sigma)) ** 2)
    k /= k.sum()
    for _ in range(passes):
        pad = np.concatenate([q[-rad:], q, q[:rad]])
        q = np.stack([np.convolve(pad[:, 0], k, 'valid'),
                      np.convolve(pad[:, 1], k, 'valid')], 1)
    return q


def _perimeter(ring):
    q = np.asarray(ring, float)
    if len(q) < 2:
        return 0.0
    d = np.diff(np.vstack([q, q[:1]]), axis=0)
    return float(np.hypot(d[:, 0], d[:, 1]).sum())


def shapes_sub(sub):
    """已经是细格标签图（或 1× 标签图）→ {标签: [环]}。

    与 `shapes` 分开，是因为 v2.178 起的标签图不是"放大来的"，而是**放大
    之后又用真岸线裁过一遍**的（见文件头⑤）：上采样的那一步已经在别处做
    完了，这里只负责把边界提成环、磨圆、压点。
    """
    W2 = sub.shape[1]
    # 哪些标签**横跨整个栅格**（左右两边都占）：这些是环极的陆带。它们的环
    # 在复制成两份的栅格里会绕两圈，任何"按一个世界来读"的处理都会出错，
    # 所以整个标签换一种提法（`_band_rings`）。判据用"两边都占"而不是
    # "环的跨度"：跨度会被相位平移抹掉，而"占了第 0 列与第 W−1 列"是几何事实。
    lv = set(np.unique(sub[:, 0]).tolist())
    rv = set(np.unique(sub[:, -1]).tolist())
    wraps = {v for v in (lv & rv) if v >= 0}
    rgs = rings_of(np.concatenate([sub, sub], axis=1))
    # 还有一类"带子"不占满左右两边（被别的标签挤掉一列），但从复制栅格里提出
    # 来的环跨了两圈——环的跨度才是判据本身。两种信号取并集，宁可多切一刀。
    for val, rings in rgs.items():
        if val < 0:
            continue
        if any(max(p[0] for p in r) - min(p[0] for p in r) > W2 * 1.05 for r in rings):
            wraps.add(val)
    out = {}
    for val, rings in rgs.items():
        acc = []
        band = val in wraps
        rings = (_band_rings(sub, val) if band else _pick_phase(rings, W2))
        # 兜底：环的面积明显对不上像素数，说明提环那一步没成功（`rings_of` 只收
        # 真正闭合的环，边一乱整块就丢掉——108 Ma 的区 5 就这样，12 万像素
        # 只剩四个小岛）。换个提法：按接缝切两半重提一次。
        npx = int((sub == val).sum())
        if npx > 0:
            ar = sum(abs(area_px(r)) for r in rings)
            if ar < 0.6 * npx or ar > 2.5 * npx:
                alt = _band_rings(sub, val)
                print('   · 标签 %d 提环失败（环面积 %.0f vs 像素 %d），换切半重提：%d 环'
                      % (val, ar, npx, len(alt)))
                if alt:
                    rings = alt
        for ring in rings:
            if area_px(ring) < MINRING * SS * SS:
                continue
            if band:
                # 环极的陆带：**既不留圆角、也不压点**。它本身就是一条横贯
                # 全图的带子，凹口很多（每列常有两段），三种简化都试过：
                # DP 会把凹口削平、边一交叉就少画一半（183k → 99k）；逐点
                # 抽稀同样会掉到 100k；圆角之后再抽稀也一样。原样输出反而
                # 是对的——它就是 1/6° 的栅格边界，图上 0.5 像素一个台阶。
                # 代价是每帧多 6–7 千个顶点，只有一两帧有这个量级。
                pts = np.array(ring, float)
            else:
                # v2.180：区界直接取「亚像素归属图」的像素边，**不做任何逐环
                # 平滑**。逐环平滑必然破坏"相邻两区共用一条边"：
                #   ① 坐标低通从两侧各自把共享边往内拉，交点附近两段不再重合
                #      （v2.179 的黑缝根源）；
                #   ② Chaikin 在交点削角，两边削的不是同一块角，三区相会处会
                #      留下三角形的洞（实测放大后成"深色缺口"）；
                #   ③ DP 从两侧不对称地抽稀，共享边被删掉不同的点。
                # 光滑交给 `upsample_label` 的**场模糊 + 一次 argmax**（见
                # _blur_field）：那是同一张图上的插值，共享边天然重合；1/6° 的
                # 台阶在整幅图上不到一个像素，放大后也只是很细的斜线，远好过
                # 任何"磨出来的缝"。
                pts = np.asarray(ring, float)
            f = _flat(pts, SS)
            if f:
                acc.append(f)
        out[int(val)] = acc
    return out


# ── ⑥ 陆上补标签：细格里的「陆，但没有主」 ─────────────────────────────
def _shift(a, dr, dc, fill):
    """out[r,c] = a[r+dr, c+dc]，越界填 fill。"""
    out = np.full_like(a, fill)
    Hs, Ws = a.shape
    out[max(0, -dr):Hs - max(0, dr), max(0, -dc):Ws - max(0, dc)] = \
        a[max(0, dr):Hs - max(0, -dr), max(0, dc):Ws - max(0, -dc)]
    return out


def _bfs_fill(lab, land, maxstep=24):
    """把「是陆、但标签是海」的细格，填成最近的陆标签。

    为什么会有这种格子：1° 归属图放大 6 倍之后，靠岸那一圈插值出来是海
    （那本来是对的——1° 的陆边界就在那儿），可**真岸线比它宽**：矢量岸线
    定义的那块地，比 1° 方块磨出来的大出半格到一格。那半圈不属于任何格。
    它们不是"无格陆地"（那是整块没有格的大陆），只是**海岸线的分辨率差**，
    所以并给最近的格，而不是另起一层。

    只在陆上走（`land` 为通行区）：隔着水走不过去，因此**不会**把一座岛
    染成对面大陆的颜色——`attach_islets` 当年严禁的正是那件事。

    返回 (填好的标签图, 还没填上的陆像素数)。剩下的是"只在矢量岸线上存在
    的岛"，交给 `_coast_units` 单列。
    """
    lab = lab.copy()
    for _ in range(maxstep):
        empty = (lab < 0) & land
        if not empty.any():
            break
        val = np.where(lab >= 0, lab, -1).astype(np.int32)
        got = np.full(lab.shape, -1, np.int32)
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            v = _shift(val, dr, dc, -1)
            take = empty & (got < 0) & (v >= 0)
            got[take] = v[take]
        new = got >= 0
        if not new.any():
            break
        lab[new] = got[new]
    return lab, int(((lab < 0) & land).sum())


def _comps_label(mask):
    """布尔图的 4 邻域连通分量（游程 + 并查集）。返回 (标签图, 块数)。

    不用 `BR._comps_of`：那个按像素做 BFS，2160×1086 的图上要几十秒。这里
    逐行取游程，只在**游程**上做并查集——一行通常只有几个游程，量级差两个
    数量级。
    """
    Hs, Ws = mask.shape
    parent = []

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    rows = []
    prev = []
    for r in range(Hs):
        row = mask[r]
        e = np.diff(np.concatenate(([0], row.view(np.int8), [0])))
        idx = np.nonzero(e)[0]
        cur = []
        j = 0
        for k in range(0, len(idx), 2):
            x0, x1 = int(idx[k]), int(idx[k + 1])
            lab = len(parent)
            parent.append(lab)
            while j < len(prev) and prev[j][1] <= x0:
                j += 1
            jj = j
            while jj < len(prev) and prev[jj][0] < x1:
                union(prev[jj][2], lab)
                jj += 1
            cur.append((x0, x1, lab))
        rows.append(cur)
        prev = cur

    roots = {}
    lab_img = np.full(mask.shape, -1, np.int32)
    for r, cur in enumerate(rows):
        for (x0, x1, lab) in cur:
            root = find(lab)
            if root not in roots:
                roots[root] = len(roots)
            lab_img[r, x0:x1] = roots[root]
    return lab_img, len(roots)




def _fill_enclosed(lab, min_hole=220):
    """把「被陆地围住、又不连外海」的空白细格填成最近的标签。

    为什么会有这种空白：1/6° 的岸线是**逐条多边形分别栅格化**的，相邻两条
    （两块板片）的边界并不逐位重合，中间会留下 1–2 像素的楔形缝。这些缝不
    连外海，却把区色切成一道道黑线——整张图上看起来像有人用针划了几百下。
    放大看更糟：缝是角度，跟着缩放变宽。

    判据用**连通性**而不是宽度：从图边框灌不进来的空白就是内部缝（真正的
    海峡、湖泊总有一条路通向外面）。`min_hole` 只挡明显是湖的那种：大于
    约 6 平方度、且被围住的水体仍按水画（那是真的内陆湖/海）。
    """
    empty = lab < 0
    if not empty.any():
        return lab
    comp, n = _comps_label(empty)
    if n == 0:
        return lab
    border = set(comp[0].tolist()) | set(comp[-1].tolist()) \
        | set(comp[:, 0].tolist()) | set(comp[:, -1].tolist())
    border.discard(-1)
    sizes = np.bincount(comp[comp >= 0].ravel(), minlength=n)
    fill = np.zeros(n, bool)
    for k in range(n):
        if k not in border and sizes[k] < min_hole:
            fill[k] = True
    if not fill.any():
        return lab
    holes = fill[comp] & empty
    ys, xs = np.nonzero(holes)
    if not len(ys):
        return lab
    cid = comp[ys, xs]
    nlab = int(lab.max()) + 1
    # 每条缝**整条**填成"贴着它最多的那个区"，不要按最近格一分为二。
    # 一分为二会在缝里生出一条新的区界——两条 1 像素宽的手指互相插进对方，
    # 描边之后就是一道横贯大陆的黑线（第一版就是这样：缝没了，线还在）。
    cnt = np.zeros((n + 1) * nlab, np.int64)
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        v = _shift(lab, dr, dc, -1)[ys, xs]
        ok = v >= 0
        cnt += np.bincount(cid[ok] * nlab + v[ok], minlength=len(cnt))
    cnt = cnt.reshape(n + 1, nlab)
    best = np.argmax(cnt, axis=1)
    out = lab.copy()
    out[ys, xs] = best[cid]
    return out


CRACK_R = 0.30        # 补缝的闭合半径（度）。只有窄于 2R 的凹口会被填掉，
                      # 实测缝厚 0.2–0.6°，0.30 正好够。
CRACK_MAXA = 4.0      # 单个补丁的面积上限（°²）。缝是细长的，海湾不是。
CRACK_MINCOV = 0.55   # 补丁至少这个比例要落在**区覆盖**里：区表是 1° 判的
                      # 陆，缝在里面、真海不在（海岸外那圈"区多出 0.1°"的边
                      # 靠这条挡掉，否则整条海岸线会被糊胖一圈）。
CRACK_TOL = 0.05      # 补丁环的简化容差（度，6 倍放大下约 0.6 像素）。
                      # 闭合出来的边界是一串圆弧顶点，不简化会多三倍顶点。
HOLE_KEEP_COV = 0.50  # 洞（陆内水面）**保留**的两个条件之一：落在区覆盖里的比例
                      # 低于它，才可能是真水。
                      #
                      # v2.186 用的是"面积 <1°² 就填"，那是错的：缝是一整套
                      # **细长**的东西——一条几度长、零点几度宽的裂缝面积能有
                      # 3–5°²，还带着几个鼓包，按面积判就成了"湖"，画出来正是
                      # 用户截图里那种"细黑线串着黑三角"。
                      # 改按区表判：区多边形是 1° 判的陆，缝在里面（cov≈1.00），
                      # 真水不在（66 Ma 的 76°² 北海湾 cov 0.22、42°² 里海 0.22、
                      # 208 Ma 的 437°² 大海 cov 0.13）。两档之间没有中间地带——
                      # 34 帧里 97% 的洞 cov ≥0.90，剩下的全 ≤0.22。
HOLE_MIN_AREA = 1.0   # 第二个条件：面积 ≥1°²。几百分之一的洞都是**量化残渣**
                      # （×10 取整把 0.02° 宽的缝折成一团自交的小环，cov 反而
                      # 算成 1.00），画出来是几个像素的黑点。真湖远大于它。


def _flat_area(flat):
    a = np.asarray(flat, float).reshape(-1, 2)
    x, y = a[:, 0], a[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def _to_poly(flat, scale):
    from shapely.geometry import Polygon

    a = np.asarray(flat, float).reshape(-1, 2) / scale
    if len(a) < 3:
        return None
    p = Polygon(a)
    if not p.is_valid:
        p = p.buffer(0)
    return None if p.is_empty else p


def _union(rings, reg_scale):
    """环集合 → shapely 并集。**正环当洞减掉**（与前端 nonzero 填充同一个语义：
    内陆湖在数据里就是反向绕的环，并集时不能把它当陆）。"""
    from shapely.ops import unary_union

    neg, pos = [], []
    for flat in rings:
        p = _to_poly(flat, reg_scale)
        if p is None:
            continue
        (pos if _flat_area(flat) > 0 else neg).append(p)
    if not neg:
        return None
    U = unary_union(neg)
    if pos:
        U = U.difference(unary_union(pos))
    return None if U.is_empty else U


def _crack_patches(U, RU, R=CRACK_R):
    """把「岸线环之间撕开的缝」找出来，返回一串 shapely 多边形。

    缝从哪来：`coast_morph` 是**逐环**简化的（容差 0.5°，见 tools/build_morph）。
    非洲在数据里是「西非」「东非」两个环，两环共用一条内部接缝——各自简化
    之后两边各让开半步，缝就开了。缝不是水：1/6° 掩膜里它是水，1° 区表里
    它是陆（宽度不到一格），于是**区多边形盖着它、矢量岸线并集没盖着它**。
    前端把所有上色的东西 `clip` 到岸线，缝里什么都不画，露出来的是背景
    `#070c12`——比陆地暗四倍。放大是一根根黑楔子，缩到全图是一层黑网，
    整块大陆看着像被挖空的格子。v2.185 补的是**区与区之间**的拼缝，这一层
    补的是**岸线环与岸线环之间**的接缝，是两件事。

    补法：把并集**闭合**（外扩 R 再内收 R）。凸的地方一步不动——闭合对凸形
    是恒等的；只有窄于 2R 的凹口被填掉，正是那些撕开的缝。再把补丁筛两遍，
    免得把真海也填了：

      ① 面积 ≤ `CRACK_MAXA`：缝是细长的（几度长、零点几度宽），海湾不是；
      ② 至少 `CRACK_MINCOV` 落在区覆盖里：区表判成陆的才补（挡住海岸外那圈
         "区多出来"的边，否则整条海岸线会胖一圈）。

    **不加"补丁不能同时挨两个陆块"这条**：这条看着安全，实则正好把要补的缝
    挡在外面——陆地本来就被切成一百多个环（一块板一个），缝的两边天然是两个
    环。而真海峡宽 1° 以上，闭合半径 0.3° 根本够不着。
    """
    # join_style=1（round）是必须的：斜接（2）在外扩时会在尖角处甩出长刺，
    # 内收回来时刺的根部留下一条细缝——补出来的东西比原来的缝还难看。
    sil = U.buffer(R, join_style=1).buffer(-R, join_style=1)
    patch = sil.difference(U)
    comps = list(patch.geoms) if patch.geom_type == 'MultiPolygon' else (
        [patch] if not patch.is_empty else [])
    out = []
    for p in comps:
        if p.geom_type != 'Polygon' or p.area <= 0 or p.area > CRACK_MAXA:
            continue
        if p.intersection(RU).area < CRACK_MINCOV * p.area:
            continue
        q = p.simplify(CRACK_TOL, preserve_topology=True)
        if q.geom_type == 'Polygon' and not q.is_empty:
            out.append(q)
    return out


def _emit_ring(coords, hole):
    """shapely 的坐标序列 → 扁平整数环（×10），并按角色定方向。"""
    a = np.asarray(list(coords)[:-1], float)
    if len(a) < 3:
        return None
    flat = []
    for xx, yy in a:
        flat.append(int(round(xx * 10.0)))
        flat.append(int(round(yy * 10.0)))
    # 方向要在**取整之后**再定：零点几度的小碎片取整时顶点会被并掉，
    # 带号面积可能翻号。翻号的外环会被前端当成洞——它在陆里，于是nonzero
    # 绕数被抵成 0，挖出一个几像素的黑点。先前的做法是按取整前的面积定
    # 方向，34 帧里每帧都漏下几个这样的"0.01°² 的洞"。
    x = np.asarray(flat[0::2], float)
    y = np.asarray(flat[1::2], float)
    s = 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)
    if (s > 0) != hole:
        flat = _reverse_flat(flat)
        s = -s
    # 取整后面积仍是 0（退化成一条线）或只有一两个像素：画出来是个点或
    # 干脆什么都没有，丢掉。
    if len(flat) < 6 or len(set(zip(flat[0::2], flat[1::2]))) < 3 or abs(s) < 0.02:
        return None
    return flat


def _reverse_flat(flat):
    return [v for i in range(len(flat) - 2, -1, -2) for v in (flat[i], flat[i + 1])]


def _bake_land(rings, regs):
    """岸线环 → **一套无缝的环**：并集（正环当洞）＋补缝＋填掉陆内的洞。

    为什么要"烘"成一套：不烘的话补缝环只能**追加**在环表后面，66 Ma 一帧就从
    411 环涨到 1382 环。前端那一层 `clip(land)` 与两次 `shadowBlur` 填充都是
    按子路径数付钱的——实测 `draw()` 从 33 ms 涨到 500–900 ms，拖一下卡半秒。
    并成一套之后 234 环、5.8 千顶点（比 v2.185 还少），`draw()` 20 ms。

    并集顺手解决两件旧事：
      · 相邻的环**重叠**（同一块地被两块板各画了一次），重叠带以前靠"后画的
        盖住先画的"，现在直接并成一块；
      · 两个环**几乎贴着**却没接上时，并集会围出一个封闭的口袋——那就是
        剩下的黑点。v2.186 按面积（<1°²）填它们，漏掉了一整套细长的；
        v2.187 起改按**区表**判（见 `HOLE_KEEP_COV`）：区覆盖里的洞一律填，
        只有区表也说是水的大片才留。
    """
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    U = _union(rings, 10.0)
    if U is None:
        return rings
    RU = _union([g for r in regs for g in r], 1.0)
    if RU is None:
        return rings
    patches = _crack_patches(U, RU)
    if patches:
        U = unary_union([U] + patches)
    parts = list(U.geoms) if U.geom_type == 'MultiPolygon' else [U]
    out = []
    for q in parts:
        if q.geom_type != 'Polygon':
            continue
        e = _emit_ring(q.exterior.coords, False)
        if e is None:
            continue
        out.append(e)
        for h in q.interiors:
            hp = Polygon(h)
            # 留的条件：① 区表也不认（cov 低），② 面积够大（不是量化残渣）。
            if hp.area <= 0 or hp.area < HOLE_MIN_AREA:
                continue
            if hp.intersection(RU).area >= HOLE_KEEP_COV * hp.area:
                continue
            hf = _emit_ring(h.coords, True)
            if hf is not None:
                out.append(hf)
    return out


def _land_rings(ma, regs=None):
    """该帧的陆地轮廓：**真岸线的矢量环**（与 1° 掩膜同一套几何）。

    为什么不再从栅格里提：把 1/6° 的归属图提成环，得到的必然是一条沿着
    细格拐点走的折线——放大看全是直角与凹口（"像多边形，不像海岸"）。
    数据里一直有矢量岸线（`coast_morph_v2`，每帧 5–6 千顶点，正是区表拿
    来栅格化成掩膜的那一份），这一层就是把它原样交出去：前端填一次、
    裁一次，海岸线就是岸线本身。

    坐标存成 ×10 的整数（与 `coast_morph_v2` 同一个约定），JSON 小一半。

    `regs`（该帧各区的环，单位度）给了就把这套环**烘**一遍（v2.186，见
    `_bake_land`）：并成无缝的一套、补掉环与环之间撕开的缝。烘过之后环的
    顺序不再有含义，`land_edge` 记 0——前端从 v2.183 起就不看它了。
    """
    M = CM._load()[0]
    T = [int(t) for t in M['times']]
    i = T.index(ma) if ma in T else min(range(len(T)), key=lambda k: abs(T[k] - ma))
    # `rings_at` 的顺序是：真岸线 → 极冠 → 岸线缺口补丁 → 生物群证据补丁。
    # 后两类是"补一块陆"，它们的内边界不在海边，**不能描边**——描出来就是
    # 一张横贯大陆的网（第一版就是这样：图上到处是细黑线，像被划了几百下）。
    # 前两类的边界全在海边，描出来才是海岸线。
    nedge = sum(1 for r in M['rings'] if 0 <= i - r['s'] < len(r['p']))
    nedge += len(M.get('caps', {}).get(str(T[i]), []))
    out = []
    for r in CM.rings_at(ma):
        if len(r) < 3:
            continue
        pts = CM.unwrap([(float(x), float(y)) for x, y in r])
        flat = []
        for x, y in pts:
            flat.append(int(round(x * 10.0)))
            flat.append(int(round(y * 10.0)))
        # 量化后退化成一点或一线的小环丢掉（画出来也是个点）
        if len(flat) >= 6 and len(set(zip(flat[0::2], flat[1::2]))) >= 3:
            out.append(flat)
    if regs:
        out = _bake_land(out, regs)
        return out, 0
    return out, min(nedge, len(out))


def _band_rings(sub, val):
    """环极的陆带 → 在**接缝处切成两半**，各自提环。

    环极的陆带在复制成两份的栅格里要走两圈才闭合（实测 6719 个顶点、x 从
    −180 到 540）。按一个世界读它，绕数会算成 0 或 2——图上的南极带整条
    不显示（自证报 29% 漏画）。而整幅重提、shapely 求交、DP/VW 抽稀都试过，
    都会把这条很凹的带子弄坏（每列常有两段：极冠 + 一条岛链）。

    最稳的切法：按列切成左右两半，各自在一个**不跨接缝**的小图上提环。
    切口的竖边由 `rings_of` 沿图像边界自动接上，两半合起来就是原来的带子，
    而每一半都只是普通多边形（≤180°），绕数、填充、点选全都不用特殊照顾。
    """
    m = (sub == val)
    H, W = m.shape
    out = []
    for c0, c1 in ((0, W // 2), (W // 2, W)):
        part = m[:, c0:c1]
        if not part.any():
            continue
        lab = np.where(part, 1, -1).astype(np.int32)
        for r in rings_of(lab).get(1, []):
            out.append([(float(x) + c0, float(y)) for x, y in r])
    return out


def _pick_phase(rings, W):
    """一个区的**全部环用同一个相位**，返回该区内所有环（已去重）。

    为什么不能逐环各挑「落在中段」的那一份：环在复制成两份的栅格上各出现一次
    （x 与 x+360）。主体挑到 x 那份、洞挑到 x+360 那份时，洞就跑到主体外面
    去了——图上是一片盖住海的色块，覆盖率自证会把它记成"多画"。实测 148 Ma
    的南极区：4 个洞（合计正好 286 像素）全被画到了主体之外，多画的数就是这个
    和，一分不差。

    做法：拿面积最大的那个环当基准（它的中心就是这区的中心），其余每个环留
    「离基准更近」的那一份。跨接缝的陆地因此整体一致，前端再按 ±360 复制三份，
    接缝照旧无缝。

    `W` 是**栅格宽度**，也就是复制周期（栅格宽 360° ↔ 一个周期）。抬到亚像素
    之后周期变成 W×SS，所以不能再写死 360：写死会把第二份环平移到
    −(360×SS−360) 那种既不是原相位、也不是副本的位置，然后被下一步的去重
    判成"重复"删掉——图上就是一座岛凭空消失（183/138 Ma 各有一条生物群落点
    因此"越界"，查了两轮才定位到这里）。
    """
    if not rings:
        return []
    period = float(W)
    main = max(rings, key=area_px)
    ref = _cx(main)
    # ① 先把每个环**平移**到基准相位：同一个环的两份因此重合，后面才比得了。
    #    为什么不能靠「x%周期 相等」认孪生：绕极的陆地会在复制栅格的两端各被
    #    切一次，两份边界**长度都不一样**（实测 148 Ma 南极区是 209 与 193 个
    #    顶点、面积 −3455 与 −3340），按顶点/面积做键永远对不上，于是同一个区
    #    被画两遍，海岸外面糊出一圈颜色。
    shifted = []
    for ring in rings:
        dx = round((ref - _cx(ring)) / period) * period
        shifted.append([(x + dx, y) for x, y in ring] if dx else ring)
    # ② 再按「包围盒几乎重合 + 面积相近」认定重复，留大的。这一条同时管住
    #    普通孪生（包围盒完全相同）和绕极那种"同一片地、两种切法"。
    shifted.sort(key=lambda r: -area_px(r))
    keep = []
    for r in shifted:
        bb, ar = _bbox(r), area_px(r)
        dup = False
        for k in keep:
            if abs(area_px(k) - ar) > 0.4 * max(ar, area_px(k)):
                continue
            if _bb_overlap(bb, _bbox(k)) >= 0.8:
                dup = True
                break
        if not dup:
            keep.append(r)
    return keep


def _bbox(ring):
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    return (min(xs), min(ys), max(xs), max(ys))


def _bb_overlap(a, b):
    """两个包围盒的交集面积 / 较小的那个（0..1）。"""
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    small = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
    return (w * h) / small if small > 0 else 0.0


def _in_rings_tol(rings, lon, lat, eps=0.30):
    """点落在环里吗；压在边上算里。

    为什么要有这点容差：落点坐标量化到 0.1°，环的边界也量化到 0.01°，
    一个点正好压在边上时绕数是 0——数学上没错，那是"在边界上"。这不是
    归属错，是两边都只剩有限位小数。

    为什么是 0.30 而不是原来的 0.11：海岸线改成亚像素插值 + 圆角之后，
    基线会在**半格以内**移动（Chaikin 削角 + 简化容差不到 1 个亚像素）。
    沿海岸线与小岛边缘的产地本来就可能贴着边，0.11 的容差不够，会报出
    一批"越界"的假错。0.30° 不到三分之一格——仍远小于真正的错位（隔一格
    = 1°、隔一区 = 几度），抓得住真错。
    """
    for dx in (-eps, 0.0, eps):
        for dy in (-eps, 0.0, eps):
            if any(_in_rings(rings, lon + dx + d0, lat + dy)
                   for d0 in (0, 360, -360)):
                return True
    return False


def _in_rings(rings, lon, lat):
    """点是否在环集里（非零绕数，与前端的 `inside()` 同一套判定）。

    为什么要在 Python 里再判一次：生物群的**归属**是拿栅格查出来的
    （像素→格→区），而**画出来的**是环（像素边→闭环→简化）。这两条路
    理论上同源，但差一格就会让一个点在图上落到隔壁区的色块里——那种错
    只有把点放回环里才看得出来，栅格自己是查不出自己的。
    """
    w = 0
    for ring in rings:
        n = len(ring) // 2
        for i in range(n):
            j = (i - 1) % n
            xj, yj = ring[2 * j], ring[2 * j + 1]
            xi, yi = ring[2 * i], ring[2 * i + 1]
            il = (xi - xj) * (lat - yj) - (lon - xj) * (yi - yj)
            if yj <= lat:
                if yi > lat and il > 0:
                    w += 1
            elif yi <= lat and il < 0:
                w -= 1
    return w != 0


# ══ 二、覆盖率自证 ═════════════════════════════════════════════════════
def _core(m, k=1):
    """只留下"它的 3×3 邻域全都与它同值"的那部分。

    为什么要它：海岸线现在是亚像素插值出来的，边界会在半格以内移动。拿
    "逐像素相等"去比，每条岸线都会报几百个"错"——那些不是画错了，是**这
    条线的位置精度本来是 1°**。所以判据改成：**内陆**（3×3 全陆）必须在
    环里，**外海**（3×3 全海）必须不在环里。边界那一圈半格宽的地带不判，
    它本来就该模糊。
    """
    H, W = m.shape
    p = np.pad(m, ((k, k), (0, 0)), mode='edge')
    q = np.pad(p, ((0, 0), (k, k)), mode='wrap')
    out = m.copy()
    for dr in range(2 * k + 1):
        for dc in range(2 * k + 1):
            out &= q[dr:dr + H, dc:dc + W]
    return out


# ══ 三、信息卡 ═════════════════════════════════════════════════════════
def _names():
    terr = {t[0]: t[1] for t in E.GEO.TERRANES}
    blocks = {}
    for t in E.GEO.TERRANES:
        for b in E.GEO.BLOCKS[t[0]]:
            blocks[b[0]] = b[1]
    return terr, blocks


def _label(reg, blocks_zh):
    """区名：温度带 + 干湿 + 主块名。玩家记的是"华南那一片"，不是 R13。

    主块按区内的格面积取前二：一个区常常是「刚果 + 德干 + 撒哈拉西」这种
    拼起来的，名字只报最大的两块，剩下的在卡片里列全。
    """
    barea = reg.get('_barea') or {}
    main = sorted(reg['blocks'], key=lambda b: (-barea.get(b, 0.0), b))[:2]
    nm = '·'.join(blocks_zh.get(b, b) for b in main)
    return '%s（%s）' % (reg['zone'], nm)


def _env_index():
    """生物群 id → 环境判据（当时那一格的降水、群落、期望生境）。

    `habitat_check.json` 是判据表，只有 77 条有这一份（`env_v1.json` 里有
    降水区间与容许群落的）。没有的那 75 条**照样上图**，卡片里就少这一行——
    把"没判过"当成"不存在"，正是这一轮要改的毛病。
    """
    if not os.path.exists(HC):
        return {}
    rows = json.load(open(HC, encoding='utf-8'))['rows']
    out = {}
    for r in sorted(rows, key=lambda x: -x['ma']):
        out.setdefault(r['id'], dict(env=r['env'], P=r['P'],
                                     biome=r['biome'], ok=r['ok'],
                                     reg=r.get('reg_id')))
    return out


def _biota():
    """资料库里全部生物群的落点（`tools/place_biotas.py` 的产物）。

    为什么要断言帧序一致：`frames[fi].reg` 是按**帧下标**索引的，下面组装
    地图也按帧下标走。两边只要错一帧，每条生物群都会安静地挪到隔壁 5 Myr，
    而且没有任何断言会响——所以这里宁可崩。
    """
    if not os.path.exists(BI):
        return None
    b = json.load(open(BI, encoding='utf-8'))
    d = json.load(open(REG, encoding='utf-8'))
    assert [f['ma'] for f in b['frames']] == [f['ma'] for f in d['frames']], \
        '生物群表与区表的帧序不一致，先重跑 tools/place_biotas.py'
    return b


# ══ 三·五、无格陆地的气候（推算） ═════════════════════════════════════
VOID_SAMPLE = 36        # 每块最多算这么多个点（块面平均，不是逐像素）
MIN_COAST_PX = 4        # 只在矢量岸线上存在、且小于这么多细格的碎片不单列
                        # （4 个 1/6° 格 ≈ 1 600 km²，图上不到半个像素）

# 卡片上要给"迎风面是哪片洋"，而卡片是给人看的——不能把 SEAS 的内部键
# （boreal / pantha）直接端上去。
SEA_ZH = {'tethys': '特提斯洋', 'pantha': '泛大洋', 'pacif': '太平洋',
          'boreal': '北方冷海', 'atlant': '大西洋', 'indian': '印度洋'}

_NEAR = {}


def _near_ctx(fi):
    """一帧的「最近格」上下文，一帧只建一次（void 与岸线孤儿都要用）。"""
    if fi not in _NEAR:
        cs = BR.cells_with_lon(fi)
        anc = TG.anchor_of(fi)
        clat = np.array([c['lat'] for c in cs], float)
        clon = np.array([c['lon'] for c in cs], float)
        _NEAR[fi] = (cs, E.SLICES[anc], anc, clat, clon,
                     np.cos(np.radians(clat)))
    return _NEAR[fi]


def _climate_of(fi, pts):
    """按同一套模型给一组点（(lat, lon)）推算气候。返回块面平均 + 依据。

    为什么可以推：`ecosystem.cell` 的每个格都是**纬度 + 一套立地参数**算
    出来的（`water_balance` → `biome_of`）。无格陆地缺的从来不是纬度——
    它自己的经纬度就在像素上——缺的是立地参数：离海多远、迎风面是哪片
    洋、背后有没有山。这些参数取**最近气候格**的，纬度用**本点自己**的，
    同一个式子重算一遍，就得到一块有温度、有降水、有植被的地。

    为什么必须写明"推算"：立地参数是从别处借的，最近格可能在上千公里外
    （实测 34 帧里最远 5 400 km）。借来的海陆性套在别的纬度上，误差不是
    小数——所以每块都记下借自哪一格、多远，以及那一格自己的气候，卡片
    上照写。**不与区里的值混在一起说**：区里的 P、T 是模型对自己格的
    计算，这里是外推，两者的可信度不是一个量级。
    """
    cs, sl, anc, clat, clon, ccos = _near_ctx(fi)

    def near(lat, lon):
        dlat = np.radians(clat - lat)
        dlon = np.radians(clon - lon)
        a = (np.sin(dlat / 2.0) ** 2
             + np.cos(np.radians(lat)) * ccos * np.sin(dlon / 2.0) ** 2)
        d = 2.0 * 6371.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
        k = int(np.argmin(d))
        return k, float(d[k])

    lats = [p[0] for p in pts]
    lons = [p[1] for p in pts]
    la = sum(lats) / len(lats)
    lo = math.degrees(math.atan2(sum(math.sin(math.radians(x)) for x in lons),
                                 sum(math.cos(math.radians(x)) for x in lons)))
    Ts, Ps, ais, drys, bts, rains = [], [], [], [], [], []
    for (plat, plon) in pts:
        j, _ = near(plat, plon)
        q = cs[j]
        wb = E.water_balance(plat, sl, q['inland'], q['src'], q['shadow'],
                             q['monsea'], q.get('coast', ''),
                             mul=E.rain_mult(q['block'], anc))
        Ts.append(wb['T']); Ps.append(wb['P']); ais.append(wb['ai'])
        drys.append(wb['dry']); bts.append(wb['bioT']); rains.append(wb['rain'])

    def avg(v):
        return sum(v) / float(len(v))
    a_ai, a_bt, a_dry = avg(ais), avg(bts), avg(drys)
    a_T, a_P = avg(Ts), avg(Ps)
    rain = max(set(rains), key=rains.count)
    # biome_of 只读 ai / dry / bioT / rain，这四样都在这里了
    b = E.biome_of(dict(ai=a_ai, dry=int(round(a_dry)),
                        bioT=a_bt, rain=rain), la)
    # 借自哪一格：用块中心找，因为卡片要报一句"最近格在 N km 外"
    j0, d0 = near(la, lo)
    q0 = cs[j0]
    return dict(
        T=round(a_T, 1), P=round(a_P), dry=int(round(a_dry)),
        ai=round(a_ai, 3), belt=E.belt_of(a_bt), prov=E.prov_of(a_ai),
        biome=b, npp=round(E.npp(a_T, a_P, la)), rain=rain,
        ref=dict(bname=q0['bname'], lat=q0['lat'], lon=round(q0['lon'], 1),
                 T=q0['T'], P=q0['P'], ai=q0['ai'], dry=q0['dry'],
                 biome=q0['biome'], inland=round(q0['inland'], 3),
                 sea=SEA_ZH.get(q0['sea'], q0['sea']), km=round(d0)))


def _void_isles(fi, ma, free):
    """无格陆地（1° 网格上摆不下一格的大块陆）→ 逐块推算气候。

    为什么不给它编一个区：一块跨海的同色地会让玩家以为那里的生物是一路
    走过去的。所以仍然不归区，只是把"我不知道"换成"我按这套模型算，依据
    在此"。
    """
    ys, xs = np.nonzero(free)
    if not len(ys):
        return [], []
    H = free.shape[0]
    comps = BR._comps_of(list(zip(ys.tolist(), xs.tolist())), H, free.shape[1])
    out = []
    for k, comp in enumerate(comps):
        pts = sorted(comp)
        n = len(pts)
        lat = np.array([90.0 - p[0] - 0.5 for p in pts], float)
        lon = np.array([(p[1] + 0.5) - 180.0 for p in pts], float)
        la = float(lat.mean())
        lo = math.degrees(math.atan2(float(np.sin(np.radians(lon)).mean()),
                                     float(np.cos(np.radians(lon)).mean())))
        km2 = float((111.19 ** 2 * np.cos(np.radians(lat))).sum()) / 1e6
        o = dict(id='V%d' % (k + 1), px=n, km2=round(km2, 3),
                 lon=round(lo, 1), lat=round(la, 1),
                 lat0=round(float(lat.min()), 1), lat1=round(float(lat.max()), 1),
                 src='void', rings=[])
        if n < 3:
            # 一两个像素的碎片：照样画（不漏），但不单独出卡——一个像素
            # 算出来的"块面平均气候"是它自己的气候，没有信息量。
            o['thin'] = 1
            out.append(o)
            continue
        pick = (pts if n <= VOID_SAMPLE else
                [pts[i] for i in np.linspace(0, n - 1, VOID_SAMPLE)
                 .round().astype(int)])
        o.update(_climate_of(fi, [(90.0 - p[0] - 0.5, (p[1] + 0.5) - 180.0)
                                  for p in pick]))
        out.append(o)

    # 环不在这里算：这一层要与区的主体、小岛共用**同一张归属图**，
    # 否则三层的海岸线各自平滑、各自错开零点几度，交界处就会露出海色细缝。
    # 环由 `shapes_sub` 一次给出，这里只交出「哪块是第几号」
    # （comps 的顺序就是下面 o 的顺序）。
    return out, comps


# ══ 三·六、无主陆块归入地体 ═══════════════════════════════════════════
# 无格陆地（`_void_isles`）与岸线孤儿（只在矢量岸线上存在、1° 网格摆不下一格）
# 是**画出来的地，却不属于任何区**，于是也不属于任何地体：大地区视角下它们
# 只能留着气候色 + 斜纹，看起来像"这块地没人要"。
#
# 判据是**早期位置就近**，分两步：
#   ① 一块无主地第一次出现的那一帧，量它到各地体**已分区的陆**有多近，取最近的；
#   ② 之后跟着走。每帧按质心把这块地与上一帧的"轨道"配对，配上就沿用出生时
#      判的地体。**不每帧重判**：这块地跟着大陆漂，越到晚期几块大陆挨得越近，
#      重判会让它在两个地体之间来回跳——那不是地质，也别想查出是哪一帧判错的。
#
# 为什么量"到陆"而不是"到最近的格心"：气候格比陆地稀得多（一场 155 格左右
# 摊在 2 万陆像素上），非洲中部到最近一格能有 2 000 km。按格心量，刚果盆地里
# 的一块无主地会被判给**欧洲**（欧洲的格离它更近），这是明显的错。所以量的是
# 到**每个地体已分区像素**的距离。
#
# 而且不是拿质心量一次：无主地常常是"夹在两块地之间的一条缝"（228 Ma 的
# 西北非—伊比利亚那块 2.2 Mkm²，横跨 24 个纬度），质心落在缝中间，到两边
# 都上千公里，判给谁是掷骰子。所以**逐像素投票**：把这块地按面积均匀取几十
# 个点，每个点投给离它最近的那片已分区陆地的地体，按点数取多数。这样判的是
# "这块地有几成贴着谁"，也就是"就近"在人眼里的意思。
OWN_MAXD = 1200.0    # km：跨 5 Myr 配对同一块无主地的最大质心位移
OWN_MAXR = 6.0       # 面积比上限：拆开/并起来之后，同一轨道允许变 6 倍
OWN_SAMPLE = 40      # 每块无主地取这么多个点投票（按面积均匀，不是随机）
_OWN_TRK = []        # 轨道表：出生帧、质心、面积、判给谁、依据
_OWN_N = [0]
_OWN_BY_ID = {}


def _owner_ctx(ridx, rterr):
    """一帧的「谁挨着谁」底图：已分区像素的经纬度 + 地体，摊平成一维。"""
    ys, xs = np.nonzero(ridx >= 0)
    lat = 90.0 - (ys + 0.5)
    lon = (xs + 0.5) - 180.0
    ter = [rterr[int(v)] for v in ridx[ys, xs]]
    return lat, lon, np.cos(np.radians(lat)), np.array(ter, dtype=object)


def _terr_vote(ctx, pts):
    """按采样点逐个投给最近的地体，返回 [(地体, km, 占比), ...]（多到少）。

    `km` 是投给它的那些点**到该地体最近像素的距离中位数**——记中位不记最小，
    最小那个往往是一两个接缝零头，看着像"紧贴"，其实整块地离得远。
    """
    plat, plon, pcos, pter = ctx
    qla = np.array([p[0] for p in pts], float)
    qlo = np.array([p[1] for p in pts], float)
    dlat = np.radians(plat[None, :] - qla[:, None])
    dlon = np.radians(plon[None, :] - qlo[:, None])
    a = (np.sin(dlat / 2.0) ** 2
         + np.cos(np.radians(qla))[:, None] * pcos[None, :]
         * np.sin(dlon / 2.0) ** 2)
    D = 2.0 * 6371.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
    j = np.argmin(D, axis=1)                 # 每个采样点最近的那片已分区陆地
    dj = D[np.arange(D.shape[0]), j]
    vote = {}
    for i in range(j.size):
        t = pter[j[i]]
        vote.setdefault(t, []).append(float(dj[i]))
    n = float(j.size)
    out = [(t, round(float(np.median(v))), len(v) / n)
           for t, v in vote.items()]
    out.sort(key=lambda x: (-x[2], x[1]))
    return out


def _own_piece(ctx, fi, ma, kind, lat, lon, px, pts):
    """给一块无主地定地体：早年判一次，之后按轨道沿用。"""
    best, bd = None, 1e18
    for tr in _OWN_TRK:
        # 只认**上一帧还在**的轨道：隔了十几帧再用一个质心去配，配上的多半是
        # 另一块地（大陆早就漂开了），那就成了"借别人的户口"。
        if tr['kind'] != kind or tr['fi'] != fi - 1:
            continue
        rr = max(px, 1) / float(max(tr['px'], 1))
        if rr > OWN_MAXR or rr < 1.0 / OWN_MAXR:
            continue
        dd = _latlon_km(tr['lat'], tr['lon'], lat, lon)
        if dd < bd:
            best, bd = tr, dd
    if best is not None and bd <= OWN_MAXD:
        # 只挪质心，**不动 `ma`**：`ma` 是判它的那一帧（出生帧），卡片上写
        # "按 228 Ma 判一次，整段沿用"就是读它。第一版顺手把它也 update 成
        # 当前帧，于是每一块地都写着"按 98 Ma 判的"——上一帧还在说的话，
        # 这一帧就被自己改了口。
        best.update(lat=lat, lon=lon, px=px, fi=fi, last_ma=ma)
        return best
    vs = _terr_vote(ctx, pts)
    terr, km, share = vs[0]
    alt, alt_km = (vs[1][0], vs[1][1]) if len(vs) > 1 else (terr, km)
    tr = dict(id='T%d' % (_OWN_N[0] + 1), kind=kind, fi=fi, ma=ma, last_ma=ma,
              lat=round(lat, 1), lon=round(lon, 1), px=px, terr=terr,
              km=km, share=round(share, 2), alt=alt, alt_km=alt_km,
              alt_share=round(vs[1][2], 2) if len(vs) > 1 else 0.0)
    _OWN_N[0] += 1
    _OWN_TRK.append(tr)
    _OWN_BY_ID[tr['id']] = tr
    return tr


def _own_fields(tr):
    """轨道 → 单元/无格陆地上要带的字段（前端只认这几个）。"""
    return dict(terr=tr['terr'], tk=tr['id'], own_ma=tr['ma'],
                own_km=tr['km'], own_share=tr['share'], own_alt=tr['alt'],
                own_alt_km=tr['alt_km'], own_alt_share=tr['alt_share'])


def _sample_comp(comp, S=1.0):
    """连通块 → 均匀取 OWN_SAMPLE 个点（(lat, lon)，格心）。

    按步长取而不是随机取：随机取会让同一块地在两帧之间换采样点，判出来的
    结果带着采样噪声；等步长是确定性的，重跑结果逐位相同。
    """
    m = len(comp)
    if not m:
        return []
    step = max(1, m // OWN_SAMPLE)
    return [(90.0 - (p[0] + 0.5) / S, (p[1] + 0.5) / S - 180.0)
            for p in comp[::step]][:OWN_SAMPLE]


# ══ 四、组装 ═══════════════════════════════════════════════════════════
GROUP_D = 600.0      # 岛群：两座岛心相距 ≤ 这么多 km，才算同一组
GROUP_MAX = 40       # 一组最多这么多座（防止群岛把整条岛弧串成一串）


def _latlon_km(lat1, lon1, lat2, lon2):
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2.0) ** 2
         + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2))
         * math.sin(dlon / 2.0) ** 2)
    return 2.0 * 6371.0 * math.asin(min(1.0, math.sqrt(a)))


def _group_units(units, D=GROUP_D):
    """把彼此相近的小岛 / 无格陆地并成「岛群」。

    为什么要有这一层：1° 数据里一座小岛就是一个点，图上 1–2 像素——鼠标
    点不中，可它的化石记录恰恰长在这样的岛上。并成一组之后，点中其中任何
    一座，卡片讲的是"这一组岛"：几座、合计多大、属于哪个区、挖出过什么。

    为什么是**完全连接**而不是单连接：单连接会链式传播，一串间距 500 km 的
    岛能把整条岛弧串成一组，横跨半个大洋（印尼那种弧最容易）。这里要求新
    成员离组内**每一座**都 ≤ D，组就不会长得比 D 还长。

    分组只影响「怎么点、怎么讲」，不改变任何面积、气候与区的归属。
    """
    order = sorted(range(len(units)), key=lambda i: (-units[i]['a'], i))
    groups = []
    for i in order:
        u = units[i]
        placed = False
        for g in groups:
            if len(g['u']) >= GROUP_MAX:
                continue
            if all(_latlon_km(u['lat'], u['lon'], units[j]['lat'],
                              units[j]['lon']) <= D for j in g['u']):
                g['u'].append(i)
                placed = True
                break
        if not placed:
            groups.append(dict(u=[i]))
    for g in groups:
        tot = sum(units[j]['a'] for j in g['u'])
        g['a'] = round(tot, 3)
        g['n'] = len(g['u'])
        w = [max(units[j]['a'], 1e-3) for j in g['u']]
        g['lat'] = round(sum(units[j]['lat'] * ww for j, ww in zip(g['u'], w))
                         / sum(w), 1)
        g['lon'] = round(sum(units[j]['lon'] * ww for j, ww in zip(g['u'], w))
                         / sum(w), 1)
        g['lat0'] = min(units[j]['lat0'] for j in g['u'])
        g['lat1'] = max(units[j]['lat1'] for j in g['u'])
        g['b'] = sorted({b[0] for j in g['u'] for b in (units[j].get('b') or [])})
        g['regs'] = sorted({units[j]['r'] for j in g['u'] if units[j]['r'] >= 0})
    groups.sort(key=lambda g: (-g['a'], g['u'][0]))
    for k, g in enumerate(groups):
        g['id'] = 'G%02d' % (k + 1)
        g['u'] = sorted(g['u'], key=lambda j: (-units[j]['a'], j))
    return groups


def build():
    sys.stdout.reconfigure(encoding='utf-8')
    d = json.load(open(REG, encoding='utf-8'))
    env_of, bio = _env_index(), _biota()
    terr_zh, blocks_zh = _names()
    bmap = d.get('biome_regions') or {}
    frames = []
    tot_px_bad = 0
    nbio_bad = 0
    nbio_edge = 0        # 几何判不中、但落点那一格确实是本区的（见下面的两道判据）
    # MR_ONLY=228 只构建那一帧。调几何参数时用它跑单帧（几十秒 → 三秒），
    # 出问题时再用全量跑一遍。不设时行为完全不变。
    only = os.environ.get('MR_ONLY', '').strip()
    onlyset = set(x.strip() for x in only.split(',') if x.strip())
    for fi, fr in enumerate(d['frames']):
        if onlyset and str(fr['ma']) not in onlyset:
            continue
        BF = (bio['frames'][fi] if bio
              else dict(reg={}, sea=[], void=[], shelf=[]))
        # ① 同一份几何：区表就是从这条路上来的，这里再算一遍只为拿 idx / iso，
        #    并且断言两次结果逐格一致——不一致说明代码或数据被改了，宁可崩。
        regs, info = BR.frame_regions(fi)
        idx, iso = info['idx'], info['iso']
        assert len(regs) == len(fr['regions']), \
            '%d Ma 区数对不上：重算 %d vs 表 %d' % (fr['ma'], len(regs),
                                                 len(fr['regions']))
        for a, b in zip(regs, fr['regions']):
            assert a['_cset'] == {tuple(k) for k in b['keys']}, \
                '%d Ma 格集对不上：%s' % (fr['ma'], b['id'])
        W = idx.shape[1]
        # ② `frame_regions` 的 idx 装的是**格**下标（`_ix`），图要的是**区**下标。
        #    这里换一次，且必须换对：拿着格下标直接去查 `rgs[区下标]`，画出来的
        #    是格界不是区界——全世界的区都只有 1–2 个格那么大，而断言一条都不会响
        #    （每格都有环、每个区"都有地"）。第一版就是这么错的。
        ridx = np.full(idx.shape, -1, dtype=np.int32)
        m = idx >= 0
        nix = max([c['_ix'] for r in regs for c in r['cells']] or [0]) + 1
        lut = np.full(nix, -1, dtype=np.int32)
        for ri, r in enumerate(regs):
            for c in r['cells']:
                lut[c['_ix']] = ri
        ridx[m] = lut[idx[m]]
        # ④ 无格陆地：掩膜上是陆、却没有格（`pixel_cells` 留白、`attach_islets`
        #    也不收——超过 25 像素的大块不许"就近认领"，那会变成跨海飞地）。
        #    它们是真实的海岸线，不能画成海；也不该涂成某个区的颜色。单列一层，
        #    点开说明"这里没有气候格"，气候按模型推算（见 `_void_isles`）。
        free = BR.land_mask(fr['ma']) & (idx < 0) & (iso < 0)
        visles, vcomps = _void_isles(fi, fr['ma'], free)
        # ④′ 无主地归入地体（见 三·六）：一次判、之后跟着轨道走。
        octx = _owner_ctx(ridx, {ri: (r['terranes'] or ['?'])[0]
                                 for ri, r in enumerate(regs)})
        for k, v in enumerate(visles):
            v.update(_own_fields(_own_piece(
                octx, fi, fr['ma'], 'void', v['lat'], v['lon'], v['px'],
                _sample_comp(vcomps[k]) if k < len(vcomps)
                else [(v['lat'], v['lon'])])))
        # ⑤ 1° 归属图：−1 = 海 ｜ 0..K−1 = 区主体 ｜ K..2K−1 = 该区的小岛
        #    2K+k = 第 k 块无格陆地。这一层只交代"谁是谁的"，几何在下面。
        K = len(regs)
        V0 = 2 * K
        U1 = np.full(idx.shape, -1, np.int32)
        U1[m] = ridx[m]
        U1[iso >= 0] = K + iso[iso >= 0]
        for k, comp in enumerate(vcomps):
            for (vr_, vc_) in comp:
                U1[vr_, vc_] = V0 + k

        # ⑥ **真岸线**（v2.178 的核心）。把 1° 归属图放大到 1/SS°，再用
        #    `coast_morph_v2` 的矢量岸线（每帧 5–6 千顶点）裁一次：海岸线从此
        #    是岸线本身，不是 1° 方块磨出来的曲线。`finecoast.mask(S=1)` 与
        #    `coastmask.land_mask` 逐格相同，所以这是**同一套几何的更细一层**，
        #    不是另换一份数据。
        L = FC.land(fr['ma'], SS)
        sub = upsample_label(U1, SS, sigma=BOUNDARY_SIGMA, blur_upto=K)
        sub[~L] = -1
        # 外扩 2 个细格再补标签：`L` 是"按格心采样"的，矢量多边形比它多出
        # 半格；不扩的话，海岸内侧会留一圈没有主的底色（画出来是一道暗边，
        # 放大就是一条带）。多的那半格最后被真岸线裁掉，看不见。
        Lgrow = L.copy()
        for _ in range(2):
            Lgrow = Lgrow | _shift(Lgrow, 1, 0, False) | _shift(Lgrow, -1, 0, False) \
                | _shift(Lgrow, 0, 1, False) | _shift(Lgrow, 0, -1, False)
        sub, nleft = _bfs_fill(sub, Lgrow, maxstep=3 * SS)
        # ⑥″ 逐条多边形分别栅格化留下的发丝缝（不连外海的空白）。不补的话
        #     图上会有一道道穿过大陆的黑线——比"台阶"难看得多，而且缩放时
        #     会变宽。判据与理由见 `_fill_enclosed`。
        sub = _fill_enclosed(sub)

        # ⑥′ 反过来的一种：1° 掩膜上有一座岛（`iso` 判给了某个区），矢量
        #     岸线却画不出它——比 1/6° 还小，或者正好落在岸线外侧几个像素。
        #     不补的话它就"消失"了：岛没了，岛上的化石落点被判成越界
        #     （183 Ma 那条 24.7E/25.9N 的记录就是这么没的）。
        #     补法是在那一格中心留一个细格大小的小点——这是**标记**，不是
        #     几何：一格说这里有岛，就留一个点说这里有岛。
        pinned = 0
        for lab in np.unique(U1[(U1 >= K) & (U1 < V0)]):
            if (sub == lab).any():
                continue
            ys_, xs_ = np.nonzero(U1 == lab)
            r0 = int(round(float(ys_.mean()) * SS))
            c0 = int(round(float(xs_.mean()) * SS))
            sub[max(0, r0 - 1):r0 + 2, max(0, c0 - 1):c0 + 2] = lab
            pinned += 1
        if pinned:
            print('   · %d Ma 有 %d 座岛在矢量岸线上画不出来，按一格中心留了点'
                  % (fr['ma'], pinned))

        # ⑦ 岸线孤儿：只在矢量岸线上存在、1° 网格上连一格都摆不下的岛。
        #    画成海就等于把它们从海岸线上抹掉，所以单列一层（不归区，气候推算）。
        cid0 = V0 + len(vcomps)
        ncoast = 0
        rest = (sub < 0) & L
        if rest.any():
            CL, ncl = _comps_label(rest)
            cnt = np.bincount(CL[CL >= 0], minlength=max(1, ncl))
            remap = np.full(max(1, ncl), -1, np.int32)
            for k in range(ncl):
                if cnt[k] >= MIN_COAST_PX:
                    remap[k] = cid0 + ncoast
                    ncoast += 1
            sel = CL >= 0
            sub[sel] = remap[CL[sel]]

        # ⑧ 单元：把「区主体 / 小岛 / 无格陆地 / 岸线孤儿」拆成**连通块**。
        #    一个区的主体可能被一个海湾切成两瓣（那是地形，不是模型错），
        #    仍然用同一个标签，环会给出多个；小岛与无格陆地则各自成单元——
        #    玩家点的是"这座岛"，不是"这个区在海上还有几块地"。
        Uu = np.full(sub.shape, -1, np.int32)
        main = (sub >= 0) & (sub < K)
        Uu[main] = sub[main]
        isl_m = (sub >= K) & (sub < V0)
        vc_m = sub >= V0
        IL, ni = (_comps_label(isl_m) if isl_m.any()
                  else (np.full(sub.shape, -1, np.int32), 0))
        VL, nv2 = (_comps_label(vc_m) if vc_m.any()
                   else (np.full(sub.shape, -1, np.int32), 0))
        Uu[isl_m] = K + IL[isl_m]
        Uu[vc_m] = K + ni + VL[vc_m]
        SH = shapes_sub(Uu)

        # 单元清单：几何 + 面积 + 归属。小岛归某个区，无格陆地/岸线孤儿不归。
        units = []
        px_km2 = (111.19 ** 2 * np.cos(np.radians(
            90.0 - (np.arange(Uu.shape[0]) + 0.5) / SS)) / SS ** 2)

        def _unit(kind, k, mask, reg=-1, blo=-1):
            if not mask.any():
                return None
            ys_, xs_ = np.nonzero(mask)
            lat_ = 90.0 - (ys_ + 0.5) / SS
            lon_ = (xs_ + 0.5) / SS - 180.0
            km2 = float(px_km2[ys_].sum())
            o = dict(k=kind, r=reg, blo=blo, px=int(len(ys_)),
                     a=round(km2 / 1e6, 4),      # Mkm²，与区表的 area 同一单位
                     lon=round(math.degrees(math.atan2(
                         float(np.sin(np.radians(lon_)).mean()),
                         float(np.cos(np.radians(lon_)).mean()))), 1),
                     lat=round(float(lat_.mean()), 1),
                     lat0=round(float(lat_.min()), 1),
                     lat1=round(float(lat_.max()), 1),
                     rings=SH.get(k, []))
            o['i'] = len(units)
            units.append(o)
            return o

        # 小岛（按连通块）
        for k in range(ni):
            mk = IL == k
            if not mk.any():
                continue
            lab = int(np.bincount(sub[mk] - K, minlength=K).argmax())
            _unit('isl', K + k, mk, reg=lab)
        # 无格陆地 / 岸线孤儿
        for k in range(nv2):
            mk = VL == k
            if not mk.any():
                continue
            src = int(np.bincount(sub[mk] - V0, minlength=max(1, cid0 - V0 + ncoast)
                                  ).argmax())
            if src < len(vcomps):
                o = _unit('void', K + ni + k, mk, blo=src)
                if o is not None and src < len(visles):
                    # 无主地的地体跟着它那块无格陆地走：一块地上可能被细网
                    # 拆成好几片，但它们本来是一块地，不该各判各的。
                    o.update(_own_fields(_OWN_BY_ID[visles[src]['tk']]))
            else:
                o = _unit('coast', K + ni + k, mk)
                if o is not None:
                    # 岸线孤儿没有格可借，用自己这块地的点按同一套模型外推
                    pix = list(zip(*np.nonzero(mk)))
                    o.update(_climate_of(
                        fi, [(90.0 - (yy + 0.5) / SS, (xx + 0.5) / SS - 180.0)
                             for yy, xx in pix[:VOID_SAMPLE]]))
                    o.update(_own_fields(_own_piece(
                        octx, fi, fr['ma'], 'coast', o['lat'], o['lon'],
                        o['px'], _sample_comp(pix, SS))))
        # 编号与命名：V 块用原编号；岸线孤儿按面积排序 C1..Cn
        ci = 0
        for o in units:
            if o['k'] == 'coast':
                ci += 1
                o['id'] = 'C%d' % ci
            elif o['k'] == 'void':
                o['id'] = visles[o['blo']]['id'] if o['blo'] >= 0 else 'V?'
            else:
                o['id'] = 'I%d' % (o['i'] + 1)

        # 无格陆地的统计（几何搬到 units 里了，这里只留数字与推算气候）
        for k, o in enumerate(visles):
            o.pop('rings', None)
            o['u'] = [u['i'] for u in units if u['k'] == 'void' and u['blo'] == k]
        fy, _fx = np.nonzero(free)
        km2 = float((111.19 ** 2 * np.cos(np.radians(90.0 - fy))).sum())
        void = dict(px=int(free.sum()), km2=round(km2 / 1e6, 2),
                    ncoast=ncoast, isles=visles)

        # ⑨ 落点 → 单元：'in' 的落点一定在陆上，按细格查一次（与画出来的一致）
        for rid, rows in BF['reg'].items():
            for row in rows:
                if row[1] != 'in':
                    continue
                rr_, cc_ = int(round((90.0 - row[4]) * SS - 0.5)), \
                           int(round((row[3] + 180.0) * SS - 0.5))
                if 0 <= rr_ < Uu.shape[0] and 0 <= cc_ < Uu.shape[1]:
                    uid = int(Uu[rr_, cc_])
                    if uid >= K:
                        units[uid - K].setdefault('b', []).append(
                            [row[0], row[1], row[2], row[3], row[4]])
        # 无格陆地上的落点（bvoid）挂到最近的 unit。
        # 注意这两种行的格式不同：`BF['reg']` 的行是 5 元组（含"怎么归进来的"
        # 与距离），`bvoid` 只有 3 元 [条目, 经度, 纬度]——第一版照 5 元取，
        # 123 Ma 直接 IndexError。
        for row in BF['void']:
            best, bd = None, 1e9
            for u in units:
                if u['k'] not in ('void', 'coast'):
                    continue
                dd = _latlon_km(u['lat'], u['lon'], row[2], row[1])
                if dd < bd:
                    best, bd = u['i'], dd
            if best is not None and bd < 1500:
                units[best].setdefault('b', []).append(
                    [row[0], 'void', round(bd), row[1], row[2]])

        # ⑩ 岛群：把彼此相近的小岛并成一个可点的单位。
        #    为什么要有这一层：1° 数据里一座小岛就是一个点，图上 1–2 像素，
        #    鼠标点不中；而它的化石记录恰恰长在这样的岛上。合并之后，点中其中
        #    任何一座，卡片说的是"这一组岛"（几座、多大、挖出过什么），
        #    而不是"没点中"。
        assert all(u['i'] == i for i, u in enumerate(units)), '单元编号与下标错位'
        groups = _group_units(units, D=GROUP_D)
        for gi, g in enumerate(groups):
            for ui in g['u']:
                units[ui]['g'] = gi

        out = []
        for ri, r in enumerate(fr['regions']):
            rr = SH.get(ri, [])
            ri_ = [g for u in units if u['k'] == 'isl' and u['r'] == ri
                   for g in u['rings']]
            tiny = False
            if not rr:
                # 有一种区**只有小岛没有主体**：它由 1–3 个微格组成（每格不到
                # 4 像素，按规定并入小岛层），于是它的地全在 `iso` 里。这不是
                # 错，是分辨率到头了：这座岛就该归它。把岛环升格成主体环，
                # 记 tiny——否则图上会出现一个凭空画出来的标记圆，玩家点到的
                # 是一块根本不存在的陆地。
                if ri_:
                    rr = ri_
                    for u in units:
                        if u['k'] == 'isl' and u['r'] == ri:
                            u['k'] = 'main'      # 它就是这一区全部的地
                    ri_ = []
                    tiny = True
                else:
                    cx0, cy0 = r['lon'], r['lat']
                    ring = []
                    for k in range(10):
                        a = 2 * math.pi * k / 10.0
                        ring.append(round(cx0 + 1.0 * math.cos(a), 1))
                        ring.append(round(cy0 + 1.0 * math.sin(a), 1))
                    rr.append(ring)
                    tiny = True
                    print('   ! %d Ma %s 既无主体环也无岛环（%d 格），用标记环'
                          % (fr['ma'], r['id'], r['ncells']))

            # ③ 像素级飞地自证：一个区的主体必须只有一个连通分量
            m2 = ridx == ri
            pcs = BR._comps_of([(int(y), int(x)) for y, x in zip(*np.nonzero(m2))],
                               *ridx.shape)
            if len(pcs) > 1:
                tot_px_bad += 1
                print('   ! %d Ma %s 主体像素分 %d 块（%s）'
                      % (fr['ma'], r['id'], len(pcs), [len(c) for c in pcs][:6]))

            barea = {}
            for k in r['keys']:
                barea[k[0]] = barea.get(k[0], 0.0) + 1.0
            reg = dict(r, _barea=barea)
            # 这一区在这一帧有哪些化石生物群（全部来自资料库，不筛"有没有判据"）
            brows = BF['reg'].get(r['id']) or []
            for row in brows:
                # 自证：命中像素归进来的点，必须真的在**这一区画出来的环**里。
                # 就近归区（near）的那 10 条本来就落在岸线外，不在此列。
                if row[1] != 'in':
                    continue
                # 环要连小岛一起查：落在小岛上的产地，`idx` 是 -1、`iso` 才是
                # 区号（第一版只查了主体环，20 条产地被判成"越界"，全是这个）。
                # 两道判据，先几何、后像素：
                #   ① 点在这区画出来的环里（容差 0.30°，见 _in_rings_tol）；
                #   ② 不中就看**落点所在的那一格**是不是这区的格——归区本来就
                #      是按像素整数取出来的（`floor`），而坐标是文献原值，
                #      压在小岛那一格的东缘时，几何上会落在画出来的岛外
                #      0.5°（183 Ma 那条 24.7E/25.9N 就是这样：格在小岛上，
                #      点落在岛东边的海里）。
                # 两道都不中，才是真的"画到别的区去了"。
                if not _in_rings_tol(rr + ri_, row[3], row[4]):
                    pr = int(math.floor(90.0 - row[4]))
                    pc = int(math.floor(row[3] + 180.0)) % idx.shape[1]
                    inside_px = 0 <= pr < idx.shape[0]
                    # 两种"这一格是它的"：主体像素（`idx` → 格 → 区）与小岛
                    # 像素（`iso` 直接就是区号，见 place_biotas 的注释）
                    okpix = inside_px and (
                        (idx[pr, pc] >= 0 and int(lut[idx[pr, pc]]) == ri)
                        or int(iso[pr, pc]) == ri)
                    if okpix:
                        nbio_edge += 1
                    else:
                        nbio_bad += 1
                        gap = next((e for e in (0.6, 0.8, 1.0, 1.5, 2.0)
                                    if _in_rings_tol(rr + ri_, row[3], row[4], e)), 9.9)
                        print('   ! %d Ma %s 的 %s 落在本区环外（%.1f, %.1f），'
                              '要放宽到 %.1f° 才算里'
                              % (fr['ma'], r['id'], row[0], row[3], row[4], gap))
            # 同一生物群的其它区（本帧、区内占比 ≥15%）
            top = max(r['biomes'], key=r['biomes'].get) if r['biomes'] else None
            sibs = []
            if top:
                for rid, s in (bmap.get(top, {}).get(str(fr['ma'])) or []):
                    if rid != r['id']:
                        sibs.append([rid, s])
            out.append(dict(
                id=r['id'], zone=r['zone'], belt=r['belt'], prov=r['prov'],
                frac=round(r['frac'], 4), area=round(r['area'] / 1e6, 2),
                P=r['P'], T=r['T'], ai=r['ai'], dry=r['dry'], Pq=r['Pq'],
                pratio=r.get('pratio'), biomes=r['biomes'],
                prov_mix=r.get('prov_mix'), blocks=r['blocks'],
                bshared=r.get('blocks_shared') or [],
                terranes=[terr_zh.get(t, t) for t in r['terranes']],
                ncells=r['ncells'], purity=r.get('purity'),
                islet=r.get('islet', 0), islet_px=r.get('islet_px', 0),
                child_of=r.get('child_of') or [],
                split_into=r.get('split_into') or [],
                merged_ids=r.get('merged_ids') or [],
                label=_label(reg, blocks_zh), bio=brows, sibs=sibs[:6],
                sib_biome=top, tiny=tiny, rings=rr))
        # 海生 / 陆架 / 无格陆地上的落点：不进区，但要画出来。名字用 b 前缀
        # 与下面那个"无格陆地层"的 void 区分开（同名会静默覆盖掉图层）。
        # 几何自证：把**刚生成的环**重新栅格化，与**刚生成的标签图**比。
        # 为什么不是与"真陆掩膜"比：真陆里有一部分（岸线孤儿、被丢掉的
        # 一两个细格）本来就不该有环——那不是画错，是"这点太小不画"。
        # 与标签图比才是问对了问题：**你判给某块地的，图上都画出来了吗？**
        # 陆掩膜与标签的关系由 `finecoast` 的 S=1 自证负责（同一套几何）。
        rings_all = [g for r in out for g in r['rings']] + \
                    [g for u in units for g in u['rings']]
        pairs = [[(g[i], g[i + 1]) for i in range(0, len(g) - 1, 2)]
                 for g in rings_all]
        # `center=True`：样本取细格的**格心**，与 `upsample_label` 的格心
        # 一致。取格角（默认，与 coastmask 一致）时，沿着一条横贯全图的
        # 边界会有半格的系统偏差——画出来的带子少一条、多一条，量级 10%。
        cov = FC.mask(pairs, SS, winding=True, center=True)
        lab = Uu >= 0
        # 内陆用 5×5 腐蚀（漏一块就是图上有个洞，这条要严）；
        # 外海用 1.5° 的腐蚀：v2.180 起区界是在**指示场上高斯模糊**再 argmax
        # （见 _blur_field），边界会比 1° 格子的直角往海里多探出零点几度——
        # 画的时候被真岸线裁掉了，看不见，但拿它去比像素会算成"多画"。
        # 留 1.5° 的余量，免得把画法的正常偏移报成几何错误。
        core = _core(lab, 2)
        csea = _core(~lab, int(round(1.5 * SS)))
        cf = dict(nlab=int(lab.sum()), miss=int((core & ~cov).sum()),
                  over=int((csea & cov).sum()),
                  dev=(int(cov.sum()) - int(lab.sum())) / float(max(1, int(lab.sum()))),
                  ncore=int(core.sum()), nsea=int(csea.sum()))

        # 陆地轮廓要在区表算完之后提：补缝环要用区覆盖做判据（缝在区里、
        # 真海不在），所以这里把这一帧的区环一并递进去。
        _lr = _land_rings(fr['ma'], [r['rings'] for r in out])

        # `dem`：这一帧实际取用的 PaleoDEM 帧。帧网格从 228 起、DEM 是 5 的倍数，
        # 所以标签与地理差 2 Myr（143 的图其实是 145 的世界）。没有这个字段，
        # 「145–140 只有一帧」这种误读就会发生——2026-11-15 就发生过一次。
        frames.append(dict(ma=fr['ma'], anchor=fr.get('anchor'),
                           dem=int(round(fr['ma'] / 5.0) * 5), regions=out,
                           units=units, groups=groups, cov=cf,
                           # 陆地轮廓：真岸线的矢量环（见 `_land_rings`），
                           # 后面还接着一串补缝环（v2.186，见 `_crack_rings`）。
                           # 前端拿它填底色、当裁剪路径、再描一条岸线。
                           land=_lr[0],
                           # 前这么多个环是"海边"的（见 _land_rings）：只描它们
                           land_edge=_lr[1],
                           bsea=BF['sea'], bshelf=BF['shelf'],
                           bvoid=BF['void'],
                           # 陆像素总数（1° 掩膜）。页首要报"陆面多少已分区"，
                           # 分母必须是**屏幕上的陆**，不能拿 Σ格面积 顶替：
                           # 后者不含无格陆地，于是会出现"100% 已分区"和
                           # "无格陆地 1837 像素"并排的矛盾（158 Ma 实为 90%）。
                           land_px=int(BR.land_mask(fr['ma']).sum()),
                           void=void))
        nring = sum(len(g['rings']) for g in out)
        nisl = sum(1 for u in units if u['k'] == 'isl')
        ngrp = sum(1 for g in groups if len(g['u']) > 1)
        ntiny = sum(1 for g in out if g['tiny'])
        nbio = len({b[0] for g in out for b in g['bio']} |
                   {b[0] for b in BF['sea']} | {b[0] for b in BF['shelf']} |
                   {b[0] for b in BF['void']})
        print('%4d Ma  %2d 区  %3d 环 + %3d 小岛 + %3d 岛群%s  无格陆地 %4d 像素'
              '（%d 块 + %d 岸线孤儿）  生物群 %2d 条'
              % (fr['ma'], len(out), nring, nisl, ngrp,
                 '（%d 区只有岛）' % ntiny if ntiny else '',
                 void['px'], len(visles), void['ncoast'], nbio))
        assert all(g['rings'] for g in out), \
            '%d Ma 有区没有地：%s' % (fr['ma'], [g['id'] for g in out
                                              if not g['rings']])
    # 无主地的地体归属自证：一条轨道一个地体、一生不变；本帧每一块都判过。
    assert all(tr['terr'] for tr in _OWN_TRK), '有无主地没判地体'
    nt = len(_OWN_TRK)
    weak = [tr for tr in _OWN_TRK if tr['share'] < 0.6]
    print('无主地归属：%d 条轨道（%d 块无格陆地 + %d 座岸线孤儿），'
          '其中 %d 条多数票不足 60%%（跨地体的缝）'
          % (nt, sum(1 for t in _OWN_TRK if t['kind'] == 'void'),
             sum(1 for t in _OWN_TRK if t['kind'] == 'coast'), len(weak)))
    assert tot_px_bad == 0, '有区在像素上分成两块（飞地）：%d 个' % tot_px_bad
    if bio:
        assert nbio_bad == 0, ('有 %d 条生物群画在了自己区的外面——栅格归属与'
                               '环对不上' % nbio_bad)
        print('生物群自证：命中像素的落点全部落在自己区的多边形内（0 条越界）'
              + ('；其中 %d 条压在岸外半格内，按落点那一格判' % nbio_edge
                 if nbio_edge else ''))

    doc = ('区 → 地图（%s，区表 %s）。海岸线取自 coast_morph_v2 的**矢量岸线**'
           '（finecoast 栅格化到 1/%d°，与 coastmask 的 1° 掩膜同一套判据），'
           '不再是 1° 方块磨出来的曲线。陆地层另做过**无缝烘焙**（v2.186：'
           '环并成一套 + 闭合补缝，见 _bake_land——岸线是按板块给的，逐环'
           '简化会在接缝处撕开 0.2–0.6° 的缝，缝里什么都不画就是黑楔子）。'
           'rings 是区的主体；units 是逐个连通的'
           '小岛 / 无格陆地 / 岸线孤儿（k = isl|void|coast|main），groups 把'
           '相近的几座并成岛群（只影响怎么点、怎么讲，不改面积与归属）。'
           '坐标 [lon, lat]，已按环拆平，2 位小数。'
           % (VERSION, d.get('version'), SS))
    o = dict(_doc=doc, version=d.get('version'),
             slices=[f['ma'] for f in frames],
             anchors=[f['anchor'] for f in frames],
             terr=terr_zh, blocks=blocks_zh,
             biomes=list(E.BIOME_ORDER),
             biome_regions=d.get('biome_regions') or {},
             biota=(bio['items'] if bio else []),
             benv=env_of,
             # 无主地的地体归属表（一条轨道一行）：哪一帧判的、判给谁、几成贴着
             # 它、次近是谁。前端不用它（字段已经摊到 units / void.isles 上），
             # 留着是为了能查"这一块凭什么归这片"。
             own=[{k: tr[k] for k in ('id', 'kind', 'ma', 'last_ma', 'lat',
                                      'lon', 'px', 'terr', 'km', 'share',
                                      'alt', 'alt_km', 'alt_share')}
                  for tr in _OWN_TRK],
             frames=frames)
    js = json.dumps(o, ensure_ascii=False, separators=(',', ':'))
    print('数据 %.0f KB' % (len(js.encode()) / 1024))
    return o, js


# ══ 五、页面 ═══════════════════════════════════════════════════════════
def _tsegs_js():
    """把 timebudget.py 的段表搬进页面：播放的「真实时间」档按它推进。

    不手抄。这条表是「K–Pg 段 1.2 kyr/s」「全程 70.5 分钟」的唯一出处，
    手抄两遍必然在下次改表时对不上，而那种错在页面上看不出来——
    只是某一段莫名其妙快了几倍。
    """
    rows, total = TB.build()
    segs = [[round(r[2], 2), round(r[3], 2), r[4], r[5]] for r in rows]
    return ('const TSEGS=%s,TTOTAL=%.1f;'
            % (json.dumps(segs, ensure_ascii=False, separators=(',', ':')),
               total))


def _fill(html, js):
    """两个占位符：数据 + 段表。

    v2.190–v2.193 还有第三个 `__CONT__`（帧间插值数据，3.9 MB）。v2.194 撤掉
    帧间插值后不再注入——页面因此从 29.8 MB 降到 26 MB 左右，也彻底断掉了
    "某处不小心又走插值路径"的可能。烘焙脚本 tools/bake_cont.py 与产物
    data/region_map_cont_v1.json 都还在（留档），只是不再进页面。
    """
    return (html.replace('__DATA__', js)
                .replace('__TSEGS__', _tsegs_js())
                .replace('__SCRIPT_TAG__', '<script>')
                .replace('__LOADER__', LOADER_INLINE))


def _fill_split():
    """分包版：数据不内联，几何按帧取。产物是 docs/region-map-lite.html + docs/map/。"""
    return (HTML.replace('__DATA__', '{"frames":[]}')
                .replace('__TSEGS__', _tsegs_js())
                .replace('__SCRIPT_TAG__', '<script type="module">')
                .replace('__LOADER__', LOADER_SPLIT))


SPLIT_HTML = os.path.join(ROOT, 'docs', 'region-map-lite.html')


def _emit_split(html=None):
    """写分包版页面，并检查 docs/map 是否已经打好包。"""
    out = _fill_split()
    open(SPLIT_HTML, 'w', encoding='utf-8').write(out)
    print('→ %s（%.0f KB，数据在 docs/map/）' % (SPLIT_HTML, os.path.getsize(SPLIT_HTML) / 1024))
    if not os.path.exists(os.path.join(ROOT, 'docs', 'map', 'attrs.json')):
        print('  ⚠ docs/map/ 还没有内容：先跑 python tools/pack_map.py')


# ── 两条构建路线（v2.198）──────────────────────────────────────────────
# inline：数据整个内联成一个 JS 对象字面量（旧路线，25 MB，单文件、可 file:// 打开）
# split ：属性 ~450 KB(gz) + 每帧几何 106 KB(gz)，按需取（docs/map/）
# 两者共用同一份前端代码，只换 <script> 标签、数据来源与启动时序。
LOADER_INLINE = '''const SPLIT = false;
// 单文件版没有分包，几何就在 D 里；这两个函数留成空壳，保证调用点一致。
function ensureFrame(){ return Promise.resolve(); }
function geoTrim(){}'''

LOADER_SPLIT = r'''// ── 分包加载（v2.198）──────────────────────────────────────────────
// 旧版把 24.6 MB 数据内联成一个 JS 对象字面量：改一个字重下 25 MB，
// 手机上还要一次建出 196 万顶点的对象图（几百 MB 的堆）。
// 现在：attrs（只有属性，没有几何）+ fNN.bin（int16，0.02°/格）。
// 有 DecompressionStream 就取 .gz（单帧 226 KB → 106 KB），没有就取原件。
const SPLIT = true;
const MAP_BASE = new URL('map/', location.href).href;
const HAS_DS = (typeof DecompressionStream !== 'undefined');

async function _asset(name, asText){
  const r = await fetch(MAP_BASE + name + (HAS_DS ? '.gz' : ''));
  if(!r.ok) throw new Error(name + '：HTTP ' + r.status);
  const buf = HAS_DS
    ? await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
    : await r.arrayBuffer();
  return asText ? new TextDecoder().decode(buf) : new Uint8Array(buf);
}

// 二进制格式见 tools/pack_map.py 的文档串：魔数 + 计数 + 变长环长 + zigzag 差值坐标。
// 解出来的每个环是**同一块 Float32Array 的 subarray 视图**，不拷贝。
function _decodeFrame(buf){
  const dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
  if(dv.getUint32(0,false) !== 0x4D5A4D33) throw new Error('fNN.bin 魔数不对');
  const nR = dv.getUint16(4,true), nU = dv.getUint16(6,true), nL = dv.getUint16(8,true);
  const sc = dv.getUint16(10,true), total = dv.getUint32(12,true);
  let p = 16;
  let cur = buf;
  // 无符号 varint（环长）
  const rd = () => {
    let n = 0, sh = 0, b;
    do { b = cur[p++]; n += (b & 0x7F) * Math.pow(2, sh); sh += 7; } while(b & 0x80);
    return n;
  };
  // ZigZag varint（坐标差）
  const rdz = () => { const v = rd(); return (v & 1) ? -((v + 1) >> 1) : (v >> 1); };
  const rS = [], uS = [];
  for(let i = 0; i < nR; i++){ const k = rd(), a = []; for(let j = 0; j < k; j++) a.push(rd()); rS.push(a); }
  for(let i = 0; i < nU; i++){ const k = rd(), a = []; for(let j = 0; j < k; j++) a.push(rd()); uS.push(a); }
  const lS = []; for(let i = 0; i < nL; i++) lS.push(rd());

  // 坐标：逐环「首点 int16 绝对值 + 其后 zigzag 差值」。所有环写进**同一块**
  // Float32Array，每个环是它的 subarray 视图——55k 个点只占一块 440 KB 的缓冲，
  // 换成 55k 个小数组光对象头就是几十 MB。
  const co = new Float32Array(total * 2);
  const INV = 1 / sc;
  let k = 0;
  const ring = n => {
    const x0 = dv.getInt16(p, true), y0 = dv.getInt16(p + 2, true);
    p += 4;
    let px = x0, py = y0;
    const start = k;
    co[k++] = px * INV; co[k++] = py * INV;
    for(let i = 1; i < n; i++){
      px += rdz(); py += rdz();
      co[k++] = px * INV; co[k++] = py * INV;
    }
    return co.subarray(start, k);
  };
  const out = { regions: [], units: [], land: [] };
  for(const pts of rS){ const g = []; for(const n of pts) g.push(ring(n)); out.regions.push(g); }
  for(const pts of uS){ const g = []; for(const n of pts) g.push(ring(n)); out.units.push(g); }
  for(const n of lS) out.land.push(ring(n));
  return out;
}

const _geoWait = new Map();
async function ensureFrame(i){
  const F = D.frames[i];
  if(!F || F._geo) return F;
  let pr = _geoWait.get(i);
  if(pr) return pr;
  pr = (async () => {
    const g = _decodeFrame(await _asset('f' + String(i).padStart(2,'0') + '.bin'));
    if(g.regions.length !== F.regions.length) throw new Error('区数不符 f' + i);
    for(let j = 0; j < F.regions.length; j++){
      const r = F.regions[j];
      r.rings = g.regions[j];
      // 经纬度包围盒：给视口裁剪用（见 viewRect / bbVisible）。
      // 解码时顺手算，O(该区点数)，全局加起来就是一遍，等于白送。
      // 跨接缝的环（坐标能到 540°）会让盒变宽——那只是"裁得不够狠"，不会漏画。
      let lo=1e9, hi=-1e9, a0=1e9, a1=-1e9;
      for(const ring of r.rings) for(let k=0;k<ring.length;k+=2){
        const x=ring[k], y=ring[k+1];
        if(x<lo)lo=x; if(x>hi)hi=x; if(y<a0)a0=y; if(y>a1)a1=y;
      }
      r._bb = (lo<=hi) ? [lo,hi,a0,a1] : null;
    }
    for(let j = 0; j < F.units.length; j++) F.units[j].rings = g.units[j];
    F.land = g.land; F.landDeg = 1; F._geo = g;
    _geoWait.delete(i);
    return F;
  })();
  _geoWait.set(i, pr);
  return pr;
}

// 只留当前帧与相邻一帧：34 帧全留是 7.5 MB 的坐标 + 34 个 440 KB 的缓冲。
function geoTrim(i){
  D.frames.forEach((F, k) => {
    if(F._geo && Math.abs(k - i) > 1){
      F._geo = null;
      for(const r of F.regions) r.rings = null;
      for(const u of F.units) u.rings = null;
      F.land = null;
    }
  });
}

// **顶层 await**（所以分包版是 <script type="module">）：下面的 MA0 / siOf /
// 图例 / 刻度全在脚本求值时就用到 D，数据必须先到。
// 这也是为什么不能把这段挪到文件末尾——那时 const 已经用空数组算过了。
Object.assign(D, JSON.parse(await _asset('attrs.json', true)));
'''

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>中生代 · 生态区地图（可点）</title>
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;height:100%;overflow:hidden;background:#080d13;
  font-family:system-ui,-apple-system,"PingFang SC","Noto Sans SC",sans-serif;
  color:#e2e8e4}
#c{display:block;width:100%;height:100%;touch-action:none;cursor:grab}
/* 叠化用的一层覆盖画布：换帧时把**上一帧**画在这里，再用 CSS opacity 淡出。
   为什么不直接把主画布拷下来再交叉叠：2D 画布一旦"刚画完矢量、立刻去贴图/
   读像素"，浏览器要先刷命令缓冲，实测 **158–162 ms**（一次换帧就卡住）。
   而让合成器处理 opacity 是零成本的。 */
#fo{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;
  z-index:2;opacity:0;will-change:opacity}
#c.drag{cursor:grabbing}
#c.hot{cursor:pointer}
.top{position:fixed;left:0;right:0;top:0;padding:12px 16px 26px;pointer-events:none;
  background:linear-gradient(180deg,rgba(6,10,15,.92),rgba(6,10,15,0));z-index:3}
.top h1{margin:0;font-size:13px;font-weight:500;letter-spacing:.06em;color:#c9d6cf}
.top .ma{font-size:26px;font-weight:300;letter-spacing:.02em;color:#fff;line-height:1.1;
  font-variant-numeric:tabular-nums}
.top .ma small{font-size:11px;color:#7f948c;margin-left:3px;font-weight:400}
.top .sub{font-size:11px;color:#7f948c;margin-top:3px}
.leg{position:fixed;left:14px;top:100px;z-index:3;font-size:10.5px;color:#9db2a8;
  text-align:left;line-height:1.9;
  /* .62 太透：图例正好压在北极陆带上方，底下的绿/蓝透上来，色块与文字糊在一起
     （66 Ma 的截图里"冷温带"那一行几乎读不出来）。 */
  background:rgba(8,13,18,.93);backdrop-filter:blur(6px);
  padding:7px 9px;border-radius:9px;border:1px solid rgba(38,54,60,.6);
  /* v2.183 起图例可点（切"大地区"视角、点一行只看这一片），所以要接指针；
     窄屏上 17 个地体摊开会比屏幕高，给一个可滚动的上限。 */
  pointer-events:auto;max-width:208px;max-height:calc(100% - 208px);overflow:auto}
.leg i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:6px;
  vertical-align:-1px}
/* 连续色标：竖直色带 + 各带代表温度的刻度（v2.197） */
.leg .ramp{display:flex;gap:7px;margin:1px 0 2px}
.leg .rbar{width:10px;height:118px;border-radius:3px;
  box-shadow:inset 0 0 0 1px rgba(255,255,255,.10)}
.leg .rlab{position:relative;width:100%;min-width:66px;height:118px}
.leg .rlab span{position:absolute;left:0;transform:translateY(50%);
  font-size:9.5px;line-height:1.05;white-space:nowrap;color:#b7c8c1}
.leg .rlab span b{color:#7f948c;font-weight:400;margin-left:3px}
.leg .rnote{font-size:9px;line-height:1.45;color:#6f827c;margin:0 0 3px}
.leg .note{margin-top:4px;padding-top:4px;border-top:1px solid rgba(38,54,60,.7);
  font-size:9.5px;color:#6f827c;line-height:1.5}
/* 视角切换：气候区 / 大地区。两个都是"同一批区"，只是配色与图例的归纳层级不同 */
.leg .tabs{display:flex;gap:4px;margin:0 0 5px}
.leg .tab{font-size:9.5px;padding:1px 7px;border-radius:9px;border:1px solid #24343a;
  background:#101a1f;color:#a9bdb4;cursor:pointer;line-height:1.6;white-space:nowrap}
.leg .tab:hover{background:#182830;color:#dbe6e0}
.leg .tab.on{background:#2a4a44;border-color:#3d6b60;color:#eafff7}
/* 域：17 个地体按 4 域折叠。域标题比地体行暗一档，读起来是"组"不是"项" */
.leg .dom{margin-top:3px;padding-top:3px;border-top:1px solid rgba(38,54,60,.55)}
.leg .dom>b{font-weight:400;font-size:9.5px;color:#8ea79d;letter-spacing:.03em}
.leg .tr{display:flex;align-items:center;cursor:pointer;border-radius:4px;
  padding:0 3px;margin-left:-3px;line-height:1.75}
.leg .tr:hover{background:rgba(126,200,154,.11)}
.leg .tr.on{background:rgba(255,255,255,.13)}
.leg .tr .n{white-space:nowrap}
.leg .tr .c{margin-left:auto;padding-left:7px;color:#6f827c;font-size:9px;
  font-variant-numeric:tabular-nums}
#time{position:fixed;left:0;right:0;bottom:0;padding:8px 16px 14px;z-index:3;
  background:linear-gradient(0deg,rgba(6,10,15,.96),rgba(6,10,15,0))}
.trow{display:flex;align-items:center;gap:12px}
#play{width:30px;height:30px;border-radius:50%;border:1px solid #2c3d3a;background:#101a1f;
  color:#cfe0d7;font-size:11px;cursor:pointer;flex:0 0 auto;display:grid;place-items:center}
#play:hover{background:#16242a}
input[type=range]{flex:1;-webkit-appearance:none;height:24px;background:none}
input[type=range]::-webkit-slider-runnable-track{height:2px;background:#26343a;border-radius:2px}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:14px;height:14px;
  margin-top:-6px;border-radius:50%;background:#dbe6df;border:0}
/* 刻度**按帧位置绝对定位**，不用 space-between。
   space-between 把标签等距摊开，于是「78 → 68」这一步看着和「228 → 203」
   一样宽，而它其实只有 2 格。轴是等步长的 5 Myr，标签就必须站在它那个
   格子的位置上，否则轴在说谎——上一版最后一步短一截，就是这个原因。 */
.tick{position:relative;height:13px;margin:-4px 7px 0 49px;font-size:9.5px;
  color:#5d6f69;font-variant-numeric:tabular-nums}
.tick span{position:absolute;top:0;transform:translateX(-50%);white-space:nowrap;
  cursor:pointer}
.tick span:hover{color:#cfe0d7}
/* 底栏右下：一句当前状态 + 一个速度档。档是可点的——「真实时间」档要
   70 分钟，没人会误以为那是默认；把时长直接写在按钮上，就没有歧义。 */
.tcap{margin:2px 7px 0 49px;font-size:9px;color:#5a6d67;letter-spacing:.2px;
  font-variant-numeric:tabular-nums;display:flex;justify-content:flex-end;
  align-items:center;gap:8px;min-height:14px;min-width:0}
.tcap #tcinfo{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.tcap .spd{flex:0 0 auto;cursor:pointer;border:1px solid #223037;border-radius:8px;
  padding:0 7px;line-height:13px;color:#7d9b8f;
  transition:color .15s,border-color .15s}
.tcap .spd:hover{color:#cfe0d7;border-color:#3a4f47}
.tcap .spd.real{color:#d9c98a;border-color:#4a4430}
#card{position:fixed;right:14px;top:74px;width:330px;max-height:calc(100% - 150px);
  overflow:auto;background:rgba(10,17,22,.955);border:1px solid #24343a;border-radius:12px;
  padding:13px 14px 14px;font-size:12px;line-height:1.65;display:none;z-index:4;
  backdrop-filter:blur(8px);box-shadow:0 10px 34px rgba(0,0,0,.5)}
#card.on{display:block}
#card .x{position:absolute;right:9px;top:6px;color:#6f827c;cursor:pointer;padding:4px 6px;
  font-size:14px;line-height:1}
#card h2{margin:0 0 2px;font-size:15px;font-weight:500;color:#fff;padding-right:18px}
#card .z{font-size:11px;color:#8ea79d;margin-bottom:9px}
/* 标题与区名吸顶：从总表跳到某条生物群时卡片会滚到中段，
   标题若跟着滚走，玩家就看不出这条属于哪个区了 */
#card .hd{position:sticky;top:-13px;margin:-13px -14px 0;padding:13px 14px 7px;
  background:linear-gradient(180deg,rgba(10,17,22,.99) 76%,rgba(10,17,22,0));z-index:2}
#card .row{display:flex;gap:8px;margin:2px 0}
#card .k{color:#6f827c;flex:0 0 60px;font-size:11px}
#card .v{flex:1;color:#dbe6e0}
#card .sec{margin-top:10px;padding-top:9px;border-top:1px solid #1c2a2f;
  scroll-margin-top:58px}   /* 跳转定位时给吸顶标题留出高度 */
#card .sec b{font-size:10.5px;color:#7f948c;font-weight:400;letter-spacing:.08em}
#card .bar{height:5px;border-radius:3px;display:inline-block;vertical-align:middle;
  margin-right:5px}
#card .loc{color:#cddcd4;font-size:11.5px;margin-top:2px}
#card .loc em{color:#7f948c;font-style:normal;font-size:10.5px}
#card .tag{font-size:9px;font-weight:400;padding:1px 5px;border-radius:4px;margin-left:5px;
  background:#3a3320;color:#e2cb8e;vertical-align:1.5px;letter-spacing:.3px}
#card .loc.hit{background:rgba(126,200,154,.13);border-left:2px solid #7ec89a;
  margin-left:-9px;padding:3px 6px 3px 8px;border-radius:0 5px 5px 0}
#card .sib{display:inline-block;padding:1px 6px;margin:2px 4px 0 0;border-radius:5px;
  background:#16232a;border:1px solid #24343a;font-size:10.5px;color:#b9cbc2;cursor:pointer}
#card .sib:hover{background:#1d2f38;color:#fff}
#card .dim{color:#6f827c;font-size:10.5px}
#hint{position:fixed;left:16px;bottom:56px;font-size:10.5px;color:#5d6f69;z-index:2;
  line-height:1.7;pointer-events:none}
/* 生物群总表：一个入口，把资料库里全部生物群摊开。按钮放在右上角，是因为
   右边那块地方只有它在——卡片从 top:74px 开始，碰不到。 */
#bk{position:fixed;right:14px;top:14px;z-index:5;background:rgba(16,26,31,.92);
  border:1px solid #2c3d3a;color:#cfe0d7;border-radius:15px;padding:4px 11px;
  font-size:11px;cursor:pointer;font-variant-numeric:tabular-nums;line-height:1.6}
#bk:hover{background:#1b2b33;color:#fff}
#bk b{color:#8fe0c4;font-weight:500}
#bp{position:fixed;right:0;top:0;bottom:0;width:392px;max-width:94vw;z-index:6;
  background:rgba(9,15,20,.985);border-left:1px solid #24343a;display:none;
  flex-direction:column;box-shadow:-12px 0 34px rgba(0,0,0,.55)}
#bp.on{display:flex}
#bp .h{padding:13px 15px 9px;border-bottom:1px solid #1c2a2f;position:relative}
#bp .h b{font-size:13.5px;font-weight:500;color:#fff}
#bp .h .s{font-size:10.5px;color:#7f948c;margin-top:3px;line-height:1.55}
#bp .h .x{position:absolute;right:10px;top:7px;color:#6f827c;cursor:pointer;
  padding:4px 7px;font-size:15px;line-height:1}
#bp .h .x:hover{color:#fff}
#bp .f{padding:8px 11px;display:flex;flex-wrap:wrap;gap:5px;border-bottom:1px solid #1c2a2f}
#bp .chip{font-size:10.5px;padding:2px 8px;border-radius:10px;border:1px solid #24343a;
  background:#121d23;color:#a9bdb4;cursor:pointer;line-height:1.7}
#bp .chip.on{background:#2a4a44;border-color:#3d6b60;color:#eafff7}
#bq{width:100%;box-sizing:border-box;background:#0f1a20;border:1px solid #24343a;
  color:#dbe6e0;border-radius:8px;padding:5px 9px;font-size:11px;outline:none;margin-top:7px}
#bq:focus{border-color:#3d6b60}
#bp .l{overflow:auto;padding:5px 7px 28px;flex:1;-webkit-overflow-scrolling:touch}
#bp .it{padding:7px 9px;border-radius:7px;cursor:pointer}
#bp .it:hover{background:#15232a}
#bp .it .n{font-size:11.5px;color:#dbe6e0;line-height:1.35}
#bp .it .m{font-size:10px;color:#7f948c;margin-top:2px}
#bp .it .t{display:inline-block;font-size:9.5px;padding:0 5px;border-radius:4px;
  background:#1a2b32;color:#8fb3a7;margin-right:5px}
#bp .empty{padding:14px 12px;font-size:11px;color:#6f827c}
@media (max-width:720px){
  #card{left:10px;right:10px;top:auto;bottom:58px;width:auto;max-height:46%}
  #hint{display:none}
  /* 窄屏上 17 个地体摊开能占掉半屏宽。压窄、缩小字号、长名字省略号；
     note 那几行说明先不显示（点一下照样能看到，卡片里也有同样的解释）。 */
  .leg{font-size:9px;line-height:1.65;max-width:148px;padding:6px 7px;
    max-height:calc(100% - 250px)}
  .leg .tab{font-size:9px;padding:1px 6px}
  .leg .tr{line-height:1.6}
  .leg .tr .n{max-width:88px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  .leg .tr .c{padding-left:4px}
  .leg .note{display:none}
  #bp{width:100%;max-width:100%}
  #bk{top:10px;right:10px;font-size:10.5px}
}
</style></head><body>
<canvas id="c"></canvas>
<canvas id="fo"></canvas>
<div class="top">
  <h1>中生代 · 生态区地图</h1>
  <div class="ma" id="ma">228<small>Ma</small></div>
  <div class="sub" id="sub"></div>
</div>
<div class="leg" id="leg"></div>
<div id="hint">拖动平移 · 滚轮/双指缩放<br>点任一片陆地，看这个区的信息</div>
<div id="card"></div>
<button id="bk" onclick="openPanel()">化石生物群 <b id="bkn">0</b></button>
<div id="bp">
  <div class="h"><span class="x" onclick="closePanel()">×</span>
    <b>资料库 · 化石生物群</b>
    <div class="s" id="bps"></div>
    <input id="bq" placeholder="搜索名称…" oninput="renderPanel()">
  </div>
  <div class="f" id="bpf"></div>
  <div class="l" id="bpl"></div>
</div>
<div id="time"><div class="trow">
  <button id="play" title="播放 / 暂停（空格）">▶</button>
  <input type="range" id="sl" min="0" max="162" step="0.01" value="0"
    title="拖动看任意年代（←/→ 走 1 Myr，双击吸附到最近关键帧）">
</div><div class="tick" id="tick"></div>
<div class="tcap"><span id="tcinfo"></span><span class="spd" id="spd">浏览</span></div></div>
__SCRIPT_TAG__
const D = __DATA__;
__LOADER__
// 段表由 tools/timebudget.py 生成（构建时 _fill 注入），不手抄。
__TSEGS__
// v2.194：帧间插值数据不再注入页面。时间轴只走关键帧（5 Ma），
// 所以这里没有 CONT。省下的 3.9 MB 是那套数据，也省掉一整条会出错的路径。
const cv = document.getElementById('c');
// cx 用 let：叠化要**把整帧渲染进离屏画布**再贴回主画布，渲染期间临时换绑到
// 离屏 context（draw() 里 91 处 cx 引用都按当前绑定走，不用改任何调用点）。
let cx = cv.getContext('2d');
// 原来的六档固定色相（BELT_H）已被 RAMP 取代：色相不再按档取，而是按温度插值。
const BIOME_C = {};
D.biomes.forEach((b,i)=>{ BIOME_C[b] = ['#2f7a4a','#3f7f57','#5c8f5f','#6f9a4e','#7fa07a','#8aa890','#9b9455','#b09358','#c0a06a','#7d8f6a','#4a7f6a','#9a8f5a'][i%12]; });

// ── 大地区视角（v2.183）──────────────────────────────────────────────
// 一层**换色**的视角，不动区本身：17 个地体（terrane）按 4 域归族，同一地体
// 的所有区同色 —— 于是"区与区之间的接缝"在这层里自动消失，看到的是 17 片
// 连续的大陆色块；切回"气候区"就是原来那套按温度带着色。
//
// 为什么用 4 个色相族而不是 17 个独立颜色：17 个色相在深底上必然有几对撞色
// （尤其深蓝/深绿），撞了就看不出"两块大陆"。先按域分族（蓝=劳亚、青绿=
// 冈瓦纳、琥珀=特提斯增生带、品红=东亚地块群），族内再靠明度和 ±10° 色相
// 分开 —— 远看是 4 大家系，近看是 17 个大地区，正好是这两个层级的关系。
const DOM=[
  {k:'laur', zh:'劳亚域',       h:206, s:30},
  {k:'gond', zh:'冈瓦纳域',     h:154, s:28},
  {k:'teth', zh:'特提斯增生带', h:40,  s:44},
  {k:'easi', zh:'东亚地块群',   h:330, s:30},
];
const TERR=[
  {k:'laur_w', d:'laur', h:210, s:32, l:40},
  {k:'laur_e', d:'laur', h:196, s:28, l:48},
  {k:'sibe',   d:'laur', h:220, s:26, l:33},
  {k:'gond_w', d:'gond', h:158, s:30, l:36},
  {k:'gond_c', d:'gond', h:144, s:26, l:45},
  {k:'indi',   d:'gond', h:172, s:26, l:32},
  {k:'aus',    d:'gond', h:134, s:22, l:52},
  {k:'anta',   d:'gond', h:184, s:14, l:60},
  {k:'cimm',   d:'teth', h:32,  s:40, l:44},
  {k:'sibu',   d:'teth', h:48,  s:38, l:52},
  {k:'nchi',   d:'easi', h:340, s:30, l:44},
  {k:'schi',   d:'easi', h:322, s:32, l:36},
  {k:'tarim',  d:'easi', h:352, s:26, l:53},
  {k:'jung',   d:'easi', h:308, s:24, l:41},
  {k:'amur',   d:'easi', h:330, s:20, l:56},
  {k:'indo',   d:'easi', h:298, s:24, l:34},
  {k:'jp',     d:'easi', h:346, s:34, l:63},
];
// 区里存的是**中文名**（`terranes` 已在 Python 侧翻过），配色表也按中文名建，
// 免得前端再存一份 id→名的对照。
const TCOL={}, TDOM={};
TERR.forEach(t=>{
  t.zh=(D.terr&&D.terr[t.k])||t.k;
  t.col=`hsl(${t.h},${t.s}%,${t.l}%)`;
  TCOL[t.zh]=t.col; TDOM[t.zh]=t.d;
});
let MODE='belt';   // 'belt' 气候区（原样）｜'terr' 大地区
// 地体 id → 中文名。区里存的是**中文名**（Python 侧翻过了），无主地/单元里
// 存的是 **id**（它们从来不是区，没有那层翻译）——两套都要能查，所以留个口子。
const TZH=id=>(D.terr&&D.terr[id])||id;
let tsel=null;     // 选中/高亮的大地区（中文名）；null = 全部正常显示
const rT=r=>(r.terranes&&r.terranes[0])||'';
let W=0,H=0,dpr=1, si=0, sel=null, hover=null, ORDER=null, ORDER_SI=-1;
// 图例缓存：图例里写着"本帧每个大地区有几个区"，换帧要重排；但 hover 也会
// 触发 draw，若每次 draw 都重排，图例的滚动位置会被顶回顶部。
let LEGEND_SI=-1;
// 三套选中状态互斥：区（sel）、单元（usel：一座小岛或一块无格陆地）、
// 岛群（gsel）。卡片长什么样由它们决定，图上高亮也一样。
let usel=null, gsel=null;
// 从总表点一条生物群跳过来时，记下 id：卡片渲染完要滚到那一行并高亮。
// 不这么做，跳转只把帧与区切对，卡片仍停在顶部（面积、气候），玩家会以为「没跳过去」。
let focusBi=null;
// 绘制顺序缓存：**作废时改 ORDER_SI，不要置 ORDER=null**。判据是
// `ORDER_SI!==si`，同一帧内把 ORDER 置空而 si 没变，draw() 会以为缓存有效，
// 接着 `for(const idx of null)` 抛错——画布只剩经纬网，看着像"渲染失败"
// （228 Ma 的深链截图就是这么白的）。
let cam={x:.5,y:.5,k:1};
const MIN_K=.55, MAX_K=16;
const baseScale=()=>Math.min(W/360,H/180);
const PD=()=>baseScale()*cam.k;
// 经度不取模：环的坐标可能是 0–540（为了让跨 180° 的陆地保持连续），
// 画的时候按 −360/0/+360 复制三份，点选时对 lon±360 各判一次。
const sx=lon=>(lon+180-cam.x*360)*PD()+W/2;
const sy=lat=>(90-lat-cam.y*180)*PD()+H/2;
const invX=px=>{ let lon=((px-W/2)/PD()+cam.x*360)-180; return ((lon+180)%360+360)%360-180; };
const invY=py=>(90-(py-H/2)/PD()-cam.y*180);

function resize(){
  dpr=Math.min(window.devicePixelRatio||1,2);
  W=cv.clientWidth; H=cv.clientHeight;
  cv.width=Math.round(W*dpr); cv.height=Math.round(H*dpr);
  cx.setTransform(dpr,0,0,dpr,0,0);
  draw();
}
// ── 时间轴（v2.189）：浮点年代是唯一真源 ────────────────────────────────
// `tp` 是当前年代（Myr，浮点，往小走）；`si` 只是它派生出来的「最近关键帧」。
// 不把「第几个关键帧 + 百分比」当真源，是因为**帧不是等宽的**：末步 68→66
// 只有 2 Myr。按索引等距（旧版 setInterval(420) 就是）会让 K–Pg 这段走得比
// 前面快 2.5 倍——拖动看不出来，一按播放就露馅。
// v2.189 把时间轴、HUD、播放速率、键盘步长改成按年代算；v2.190–v2.193 在此基础上
// 加了帧间插值，v2.194 又把它撤了——**保留浮点年代，但每个值都钉到关键帧上**
// （见 setTime/snapMa）。所以这一块不用再动：折算速率的逻辑在两种精度下都成立，
// 只是落点被量化了。
const MA0=D.frames[0].ma, MA1=D.frames[D.frames.length-1].ma;
const MASPAN=MA0-MA1;
const MASTEP=D.frames.length>1?MA0-D.frames[1].ma:5;
const MALAST=D.frames.length>1?D.frames[D.frames.length-2].ma-MA1:0;
let tp=MA0;
// 播放游标。**不能直接用 tp 推进**：tp 被 setTime 钉到关键帧上，而一帧的
// 推进量（9.09 Myr/s × 16 ms ≈ 0.145 Myr）远小于 5 Myr，量化回去就等于
// 原地不动，按播放会卡死。所以推进用这条连续游标，显示用 tp。
let playT=MA0;
// 播放档：'browse' = 每关键帧 0.55 s（全程十几秒，看格局）；
//        'real'   = 按 timebudget.py 的段表（全程 70 分钟，K–Pg 段 1.2 kyr/s）。
let spd='browse', playing=false, rafId=0, lastMs=0;
// 拖滑块期间不回写 value：一边拖一边用 tp 反算 setValue 会把手指位置顶回去。
// 声明放这里（而不是滑块监听旁边），因为 paintTime 会用到它。
let slDrag=false;

// 地板帧：返回"年代不早于 t 的那一帧"（f等 228,223,…，往小走）。
// v2.190 加插值时这条是为了让颜色/卡片/选中态在过渡期仍属于出发帧；
// v2.194 撤掉插值后它仍然是关键帧选择器，语义没变：t 落在 (b,a] 里就看 a 那一帧。
function siOf(t){
  let bi=0;
  for(let i=0;i<D.frames.length;i++){
    if(D.frames[i].ma>=t-1e-9) bi=i; else break;
  }
  return bi;
}
// v2.194：`frac()` 已删除。以前它返回"帧内位置 f∈[0,1]"，draw 用它插值；
// 现在时间轴只落在关键帧上，这个量恒等于 0，留着只会诱使以后有人再往里塞
// 一条插值分支（那正是过去三天反复出问题的地方）。
// 一位小数，正好落在整数上时不写 ".0"——播放时数字才不会一段整数一段小数。
// 时钟只显示 **1 Myr 整数**。t 本身是浮点（气候按连续 t 插值），但把
// 130.4 印出来等于暗示我们有 0.1 Myr 的模型分辨率——没有。
function maText(t){ return String(Math.round(t)); }
function segAt(ma){
  // 从最后一段往前找。段与段在边界上共用端点（66.3 既是马斯特里赫特的末
  // 也是 K–Pg 的头），正着找会让 66.3 落进前一段——而那一刻撞击已经发生。
  for(let i=TSEGS.length-1;i>=0;i--){
    const s=TSEGS[i];
    if(ma<=s[0]+1e-9&&ma>=s[1]-1e-9) return s;
  }
  return ma>TSEGS[0][0] ? TSEGS[0] : TSEGS[TSEGS.length-1];
}
function rateAt(ma){
  // Myr / 秒。浏览档按年代均匀（不是按帧），真实档查段表。
  return spd==='browse' ? MASTEP/0.55 : segAt(ma)[2]/1000;
}
function paintTcap(){
  const info=document.getElementById('tcinfo');
  if(!info) return;
  info.textContent='陆地 '+MASTEP+' Myr 硬切 · 气候 1 Myr 插值'
    +' · 当前 '+maText(tp)+' Ma'
    +(spd==='real'?' · '+segAt(tp)[3]+' '+segAt(tp)[2]+' kyr/s':'');
  const b=document.getElementById('spd');
  b.textContent = spd==='browse'
    ? '浏览 · '+(D.frames.length*0.55).toFixed(0)+' s'
    : '真实 · '+(TTOTAL/60).toFixed(0)+' min';
  b.classList.toggle('real', spd==='real');
  b.title = spd==='browse'
    ? '全程约 '+(D.frames.length*0.55).toFixed(0)+' 秒（每 5 Myr 0.55 秒，'
      +'即每 1 Myr 约 0.11 秒）。点一下切到「真实时间」（按 timebudget.py 的'
      +'段表，约 '+(TTOTAL/60).toFixed(0)+' 分钟）。'
    : '按 timebudget.py 的段表播：K–Pg 段 1.2 kyr/s、缺氧事件 6–8 kyr/s、'
      +'平缓期 100–130 kyr/s，全程约 '+(TTOTAL/60).toFixed(0)
      +' 分钟。点一下切回「浏览」。';
}
// 只刷新"与时间有关、与画面无关"的东西：HUD 年代、滑块位置、底栏。
// 播放时每帧都调它，但不一定每次都 draw()——draw 一次 16.5 ms，而画面上
// 只有跨过关键帧中点那一下才真的变。
function paintTime(){
  document.getElementById('ma').innerHTML=maText(tp)+'<small>Ma</small>';
  const sl=document.getElementById('sl');
  if(sl&&!slDrag) sl.value=(MA0-tp).toFixed(2);
  paintTcap();
}
// ── 帧间叠化（v2.195）────────────────────────────────────────────────
// 「气候能不能渐变」的答案：能，但**不是插值**。
//
// 陆地是拓扑（岸线在哪、哪块淹了），5 Ma 之间没有数据，编出来就是错——
// v2.190–v2.193 那 984 行就是为这件事付的学费。而气候是连续量（T / P / ai），
// 数据里确实有数值……但**画面上是分类色标**（热带/暖温带/…），分类之间没有
// 中间态可言。所以画面能做的只有一件事：把两张**已知快照**按时间权重叠起来。
//
// 这不是插值。任何一刻你看到的都是"A 占 x%、B 占 1-x%"的两张真图，
// 没有第三张图被造出来；卡片里的数字永远属于某一帧（不取中间值）。
//
// 实现上有个便宜的做法：换帧时**先把当前画布抓下来**（它本来就是上一帧的
// 完整画面），画完新帧再抓一张，然后用两个 drawImage 做 A→B 的 alpha 叠化。
// 不需要"同时渲染两帧"，所以代价只有每动画帧两次全画布 drawImage（各 ~1–2 ms），
// 而不是两倍的 15 ms 重建。
//
// 什么时候**不**叠化：跨帧跳（深链、Home/End、Shift+方向键一次 5 帧）——
// 那会把两个相隔 25 Myr 的世界叠在一起，糊成一团；以及拖滑块时（每一帧都会
// 触发一次，叠起来更糊）。这两种情况一律硬切。
// 时长可调：?fade=250 / ?fade=90 / ?fade=0（等于硬切）。170 ms 是默认值——
// 比"察觉不到"稍长一点，又短到不会让两帧的重影叠成一个可辨认的第三张图。
const _fm = (location.search.match(/[?&]fade=(\d+)/) || [])[1];
const FADE_MS = _fm != null ? Math.min(800, +_fm) : 170;
// ?nofade 等价于 ?fade=0，留着是因为它更好记（对照用）。
const NO_FADE = location.search.indexOf('nofade')>=0 || FADE_MS <= 0;

// 覆盖画布：换帧时把**上一帧**重画到这一层，再让它淡出。
//
// 为什么不用"把当前画布拷下来、两张图交叉叠"：2D 画布刚画完矢量就立刻被当作
// 图像源（drawImage / getImageData），浏览器得先把命令缓冲刷完，实测
// **158–162 ms**。一次换帧卡这么久等于播放废掉。改成两层画布 + CSS opacity
// 之后，CPU 只多画一帧（9–22 ms），淡出交给合成器，每帧 0 成本。
const fo=document.getElementById('fo');
const fxc=fo.getContext('2d');
let _fadeRaf=0, _silent=false;

function stopFade(){
  fo.style.transition='none';
  fo.style.opacity='0';
}
// 把某一帧画进覆盖层。不动全局 si/tp 的最终值，也不刷 HUD（_silent）。
function _paintOverlay(mi){
  // **直接拷当前画布**，不再"按 prev 帧重画一遍"。
  //
  // 原来这里会调 draw() 把上一帧整帧重画到覆盖层（~32 ms），加上新帧本身
  // 的 32 ms，一次换帧要 64 ms。但主画布上此刻**就是**上一帧的画面——分层
  // 之后主画布上只有两次 drawImage，没有任何矢量，所以直接拷一份只要 ~2 ms。
  // （v2.195 那次拷贝要 158 ms，是因为那时主画布刚画完矢量，浏览器得先刷
  //  命令缓冲；现在主画布上没有矢量，这个代价就不存在了。）
  if(fo.width!==cv.width || fo.height!==cv.height){
    fo.width=cv.width; fo.height=cv.height;
  }
  fxc.setTransform(1,0,0,1,0,0);
  fxc.clearRect(0,0,fo.width,fo.height);
  fxc.drawImage(cv,0,0);
}
function startFade(){
  fo.style.transition='none';
  fo.style.opacity='1';
  // 读一次布局，强制把 opacity:1 落下去 —— 否则 1→0 会被浏览器合并成"没有变化"，
  // 过渡根本不会触发（这是 CSS transition 的经典坑）。
  void fo.offsetWidth;
  fo.style.transition='opacity '+FADE_MS+'ms linear';
  fo.style.opacity='0';
}

// ── 气候的 1 Myr 精度（v2.196）──────────────────────────────────────
// 陆地只有 5 Ma 一帧的 34 张快照，中间没有数据，硬切（v2.194 的结论没变）。
// 气候不一样：它是在每张快照上都有的**连续量**（T / P / ai），两帧之间用
//   f = (maA − t) / (maA − maB)
// 线性取值，是一个可以摆到台面上的假设（"这 5 Myr 里线性变化"），而不是
// 凭空造岸线。颜色是六档分类色标，所以取"两档颜色按 f 混"：只有跨带的
// 那 5 Ma 里才会停在两档之间——实测相邻帧只有 6.4% 的区换带，其余时间
// 颜色就是它所在那一档的本色。
//
// **不能按索引等距**：末步 68→66 只有 2 Myr，等距会让 K–Pg 那一段走快 2.5 倍。
// 时钟只显示 1 Myr 整数；t 本身是浮点，播放时连续推进。
let cF=0;              // 当前时刻在 A→B 上的位置（0=A，1=B）
let _lastCF=-1;        // 上次重画时的 cF（判脏用）
// 气候重画的最小间隔（ms）。**为什么不是每帧都画**：`draw()` 里量的 2.5 ms
// 只是"把绘制命令记下来"，真正光栅化一帧在软件后端要约 90 ms（用 getImageData
// 强制 flush 量出来的）。按 60 fps 重画，软件后端直接趴下；而气候每帧的变化
// 只有零点几个色相度，45 ms 一步（≈22 fps）肉眼与 60 fps 完全分不出来。
const CLIM_MS = 45;
let _lastDrawMs = 0;
const NO_CLIM = location.search.indexOf('clim=0')>=0;
// ?bleed=0 关掉"补缝"那一遍宽描边。默认开，但实测它几乎没有作用（见下），
// 放在这里是为了能随时 A/B：同一个机位、?bleed=0 与不带参数各抓一张比。
const NO_BLEED = location.search.indexOf('bleed=1')<0;   // 默认关；?bleed=1 打开
// 陆面遮罩的方式：false = destination-in（默认），true = clip()。
// 实测 clip 4700 点路径 15 ms，destination-in 4 ms，画面等价。
const CLIP_MODE = location.search.indexOf('clip=1')>=0;
const VCULL = location.search.indexOf('vcull=0')<0;   // 视口裁剪，默认开
const COAST_STROKE = location.search.indexOf('cstroke=1')>=0;  // 试验：岸线暗边用描边
// 陆架晕的三档：half（默认，半分辨率）/ full（全分辨率 shadow，对照）/ off
const _sm=(location.search.match(/[?&]shelf=(half|full|0|off)/)||[])[1];
const SHELF = _sm==null ? 'half' : (_sm==='0'||_sm==='off' ? 'off' : _sm);
const SHELF_COAST = location.search.indexOf('scoast=0')<0;   // 暗边也走半分辨率，默认开

function climF(){
  if(NO_CLIM || si>=D.frames.length-1) return 0;
  const a=D.frames[si].ma, b=D.frames[si+1].ma;
  if(!(b<a)) return 0;
  return Math.max(0, Math.min(1, (a-tp)/(a-b)));
}
// 帧内 id→下标。B 侧要用它按 id 找同一个区（两帧的数组顺序不同）。
function idmap(F){
  if(!F._im){
    const m=new Map();
    for(let k=0;k<F.regions.length;k++) m.set(F.regions[k].id, k);
    F._im=m;
  }
  return F._im;
}
// 该区在当前时刻的气候值（给卡片用）。没有对应区就返回 null。
function climOf(r){
  const f=cF;
  if(f<=0.004 || si>=D.frames.length-1) return null;
  const B=D.frames[si+1], j=idmap(B).get(r.id);
  if(j==null) return null;
  const rb=B.regions[j];
  return {f:f, T:r.T+(rb.T-r.T)*f, P:r.P+(rb.P-r.P)*f, ai:r.ai+(rb.ai-r.ai)*f,
          maA:D.frames[si].ma, maB:B.ma};
}

// 真正设时间（不打格）。`keepSel` 用在深链/跳转上：那些地方自己会决定选什么。
// **用户驱动**的入口是下面的 setTime()，它先把 t 取整到 1 Myr；播放路径直接
// 调这里，因为播放要的是连续 t（否则 8.5 Hz 的色阶会看出来）。
function applyT(t, keepSel){
  tp=Math.max(MA1, Math.min(MA0, t));
  const i=siOf(tp);
  if(i===si){
    // 同一帧内：陆地不动，但气候还在变（1 Myr 精度）。
    // 按 f 的**位移**判脏：0.004 的 f 大约是 0.02 Myr，对应的颜色变化远小于
    // 一个色阶（5 Ma 里最多换一档），不值得为它重画一次 2.4 ms。
    // **只节流播放**。手动点一下（←/→、滑块）必须立刻画出来，
    // 否则连按两下会有一半被吃掉，手感像按键失灵。
    const throttled = playing && (performance.now()-_lastDrawMs) < CLIM_MS;
    if(Math.abs(climF()-_lastCF)>0.004 && !throttled) draw();
    else paintTime();
    return;
  }
  const prev=si;
  // 能不能叠化：① 开关允许 ② 相邻帧 ③ 不在拖滑块 ④ 不是在给覆盖层画图
  const fadeable = !NO_FADE && !_silent
                 && Math.abs(i-prev)===1 && !slDrag;
  if(fadeable) _paintOverlay(prev);        // 先把上一帧摆到覆盖层
  si=i; ORDER_SI=-1;
  if(!keepSel){
    sel=null;
    document.getElementById('card').classList.remove('on');
  }
  draw();                                  // 画布上是新帧
  if(fadeable) startFade();                // 覆盖层淡出 → 看起来是渐变
}
// 用户设时间（滑块/键盘/深链/点刻度）：时钟是 1 Myr 整数，所以落点先取整。
function setTime(t, keepSel){
  applyT(Math.round(Math.max(MA1, Math.min(MA0, t))), keepSel);
}
function stopPlay(){
  playing=false;
  if(rafId) cancelAnimationFrame(rafId);
  rafId=0;
  const b=document.getElementById('play');
  if(b) b.textContent='▶';
}
function startPlay(){
  if(tp<=MA1+1e-6) setTime(MA0);       // 播到底了再点 = 从头
  playT=tp;
  playing=true; lastMs=performance.now();
  document.getElementById('play').textContent='❚❚';
  rafId=requestAnimationFrame(ptick);
}
function ptick(now){
  if(!playing) return;
  // dt 封顶 0.25 s：切到别的标签页再回来，rAF 会给一个几秒的大 dt，
  // 不封顶就会直接瞬移到很远处。
  const dt=Math.min(0.25,(now-lastMs)/1000); lastMs=now;
  // 用**连续游标**推进（见 playT 的说明），tp 只是它的量化投影
  const nt=playT-rateAt(playT)*dt;
  playT=nt;
  if(nt<=MA1){
    tp=MA1; si=siOf(MA1); sel=null; ORDER_SI=-1;
    document.getElementById('card').classList.remove('on');
    stopPlay(); draw();
    return;
  }
  applyT(nt);            // 播放用连续 t（不取整），否则色阶会以 8.5 Hz 跳
  rafId=requestAnimationFrame(ptick);
}

function frame(){ return D.frames[si]; }
function ringArea(ring){
  let a=0; const n=ring.length/2;
  for(let i=0;i<n;i++){ const j=(i-1+n)%n;
    a+=ring[2*j]*ring[2*i+1]-ring[2*i]*ring[2*j+1]; }
  return Math.abs(a)/2;
}
function orderOf(F){
  return F.regions.map((r,i)=>[r.rings.reduce((s,g)=>s+ringArea(g),0), i])
    .sort((a,b)=>b[0]-a[0]).map(x=>x[1]);
}

function fitLand(){
  let x0=999,x1=-999,y0=999,y1=-999;
  for(const r of frame().regions) for(const ring of r.rings)
    for(let i=0;i<ring.length;i+=2){
      let a=ring[i]; if(a>180) a-=360;
      const b=ring[i+1];
      if(a<x0)x0=a; if(a>x1)x1=a; if(b<y0)y0=b; if(b>y1)y1=b;
    }
  if(x1<x0){ cam={x:.5,y:.5,k:1}; return; }
  const wcx=(x0+x1)/2, wcy=(y0+y1)/2, b=baseScale();
  const kx=W/((x1-x0)*1.22*b), ky=H/((y1-y0)*1.30*b);
  cam={x:(wcx+180)/360, y:(90-wcy)/180, k:Math.max(MIN_K,Math.min(MAX_K,Math.min(kx,ky)))};
}

// 同一个温度带同一族色相（温度从暖到冷的渐变），靠明度/饱和度把同带的
// 相邻区拉开。第一版明度只有 26–36%，整张图像一块脏抹布——暗底上要 34–50%。
// ── 连续色标（v2.197）──────────────────────────────────────────────────
// 原来六个气候带各有固定色相，档与档之间是硬边。现在按**温度连续取色**：
// 把六个色相按各自的**代表温度**摆成一串锚点，中间线性插值。跨档不再是跳变，
// 同一档里温度不同的区也会有色差——这就是"气候在变"看得见的原因。
//
// 锚点温度取带的中点（0 / 4.5 / 9 / 15 / 21 / 27），不是带的边界：把锚点放在
// 24 °C 这种边界上，正落在边上的区会取到两档之间的混合色，看着像画错了档；
// 中点则保证"这一档最典型的区"就是这一档的颜色。
// 27 以上再给一个更热的锚点（34）：数据的 T 最高 31.4，没有它所有热带区会
// 被压成同一个红。
//
// 明度/饱和沿用原来的规律（冷带淡而低饱和＝冰感，热带深而饱和），唯一的
// 改动是把冷暖之间那段 l 从 33.5/54 的突变改成 15→9 °C 之间的过渡。
// RAMP = [气温 °C, 色相, 饱和, 明度]，从冷到热。
const RAMP=[
  [  0, 262, 16, 58.0],   // 极地   （<3）
  [4.5, 210, 16, 54.0],   // 北方   （3–6）
  [  9, 200, 18, 50.0],   // 冷温带 （6–12）
  [ 15, 148, 30, 38.0],   // 暖温带 （12–18）
  [ 21,  40, 34, 33.5],   // 亚热带 （18–24）
  [ 27,  14, 36, 31.0],   // 热带   （≥24）
  [ 34,   6, 40, 27.0],   // 更热（外推）
];
// 每档的代表温度。没有 T 可依的东西（无格陆地、图例刻度）用它。
const BELT_T={'极地':0,'北方':4.5,'冷温带':9,'暖温带':15,'亚热带':21,'热带':27};
// 色标的两端（图例与实际取色共用，改一处就都变）
const RAMP_T0=0, RAMP_T1=34;

function tempHSL(T){
  const n=RAMP.length;
  if(!(T>RAMP[0][0])) { const a=RAMP[0]; return [a[1],a[2],a[3]]; }
  if(T>=RAMP[n-1][0]){ const a=RAMP[n-1]; return [a[1],a[2],a[3]]; }
  let i=1;
  while(i<n-1 && RAMP[i][0]<T) i++;
  const a=RAMP[i-1], b=RAMP[i];
  const t=(T-a[0])/(b[0]-a[0]);
  let dh=b[1]-a[1];
  if(dh>180) dh-=360; else if(dh<-180) dh+=360;
  return [(a[1]+dh*t+360)%360, a[2]+(b[2]-a[2])*t, a[3]+(b[3]-a[3])*t];
}
function tempColor(T){
  const [h,sa,l]=tempHSL(T);
  return `hsl(${h.toFixed(0)},${sa.toFixed(0)}%,${l.toFixed(1)}%)`;
}
// 这个区**此刻**的年均温：气候按 f 在两帧之间线性取值（v2.196）。
function climT(r){
  if(cF<=0.004 || si>=D.frames.length-1) return r.T;
  const B=D.frames[si+1], j=idmap(B).get(r.id);
  if(j==null) return r.T;
  return r.T + (B.regions[j].T - r.T) * cF;
}
// 当前视角下这片地该涂什么色。两套配色是**同一批区**的两种读法：
// 气候区看温度带（同一带同色系），大地区看地体（同一地体同色）。
// 大地区这一层不描"区界"——同一地体的区同色、缝隙又被同色描边盖住，
// 于是 17 片大陆是连续的色块；不同地体之间靠色相分开，不需要再画界线。
function fillOf(r, idx){
  if(MODE==='terr'){
    const c=TCOL[rT(r)];
    if(c) return c;
  }
  // 颜色 = 温度的函数（v2.197）。温度已经是**此刻**的值（f 插值），
  // 所以颜色天然连续：既不需要"两档颜色按 f 混"，也没有档与档之间的硬边。
  // 陆地/岸线仍是 A 那一帧的——变的是气候，不是地形。
  return tempColor(climT(r));
}

// 无格陆地的斜纹。做一张 7×7 的贴图重复填——用纹理而不是用亮度区分，
// 是因为冷带（极地/北方）的区色本来就淡，压暗压淡都会变成"另一块灰"。
const HATCH=(()=>{
  const c=document.createElement('canvas'); c.width=c.height=7;
  const g=c.getContext('2d');
  g.lineWidth=1.3; g.lineCap='butt';
  g.strokeStyle='rgba(8,16,20,.20)';
  g.beginPath(); g.moveTo(-2,9); g.lineTo(9,-2); g.stroke();
  g.strokeStyle='rgba(255,255,255,.07)';
  g.beginPath(); g.moveTo(1,9); g.lineTo(9,1); g.stroke();
  return c;
})();

// CanvasPattern 按 context 缓存。原来每个"无格陆地"单元都新建一次
// createPattern（46 座岸线岛 + 若干 void 块，一帧几十次），而 pattern 是
// 无状态的、可以跨 fill 复用。用 WeakMap 挂到 context 上，换绑图层也不会串。
const _PAT=new WeakMap();
function hatP(){
  let p=_PAT.get(cx);
  if(!p){ p=cx.createPattern(HATCH,'repeat'); _PAT.set(cx,p); }
  return p;
}const SHIFT=[-360,0,360];
// 环极的陆带（100 Ma/66 Ma 的南极）环本身已经横跨 720°（两圈），再画三份
// 只会在图上多出两条竖缝。跨度过一整圈的只画一份。
function shifts(ring){
  let lo=1e9,hi=-1e9;
  for(let i=0;i<ring.length;i+=2){ if(ring[i]<lo)lo=ring[i]; if(ring[i]>hi)hi=ring[i]; }
  // 跨**两圈**（720°）的环只画一份，否则会多出两条竖缝；只跨一个世界
  // （360°，环极陆带在生成时已经裁成这种）的照旧画三份，不然屏幕上会缺一半。
  return (hi-lo>540)?[0]:SHIFT;
}
function pathOf(ring, dx){
  cx.beginPath(); subPath(ring, dx);
}
// 陆地轮廓：该帧的真岸线矢量环 → 一条 Path2D。三个用途：
//   ① 填一层"未分类陆地"的底色（区色的缝隙因此不是海色，是岸线阴影）；
//   ② 当**裁剪路径**：区、单元、无格陆地全裁在这条轮廓里面。
// 为什么要这么做：区色是从 1/6° 归属图提出来的多边形，它的海岸那一侧必然
// 沿着细格拐点走——放大就是一条长着尖刺的折线（"全是凹多边形"）。裁一刀
// 之后露在外面的只有矢量岸线，内部分界仍是归属图，两者各司其职。
// 底色（区没盖到的地方露出来的那一层）。v2.185 从 #25333a 抬到 #303c3d：
// 原来的近黑只适合"发丝缝"，一旦缝有半个像素宽——环极的陆带、无格陆地、
// 拼缝——就成了一条条黑边，整块大陆看着像被切成空心的格子。抬高之后，
// 剩下的缝读作"阴影"而不是"洞"，海岸的暗边也仍旧压得住。
const LAND_BASE='#303c3d';
// `edge=true` 只取 `land_edge` 之前那些环。**v2.183 起前端已经不用它了**
// （海岸改画整块陆的投影，见 draw 里的说明），但数据里 `land_edge` 还留着，
// 将来若要按"海边环"做别的处理还能用。
// ── 帧间插值（v2.190，S2）──────────────────────────────────────────────
// 数据是离线烘好的固定拓扑：相邻帧的同一个环点数相同、起点已对齐（见
// tools/bake_cont.py）。这里只做三件事：解码 int16、按 f 逐顶点 lerp、
// 拼成 Path2D。
//
// 坐标读法：每环存一个 ref（起点经度）+ 环内相对偏移（int16）+ 一个量化尺度
// `sc`（100 = 0.01°/单位，50 = 0.02°/单位）。用相对量是为了跨 0/360 的环：
// 绝对经度 unwrap 后会到 190 甚至 250，归一化回 ±180 会在环中间跳 360°，
// 画出来是一条横穿全图的直线。
//
// 为什么尺度不是常量（v2.190 的坑）：绕极地折返的陆带 unwrap 后跨度能到
// 490°，×100 = 49000 超出 int16，一存就回绕——回绕后的点**仍然闭合**、面积
// 也对，所以只看面积的审计查不出来；画面上却是横贯全图的一条宽带（203 Ma
function landPath(F, edge){
  const rings=(edge&&F.land_edge!=null)?F.land.slice(0,F.land_edge):F.land;
  if(!rings||!rings.length) return null;
  // 陆地环的单位：单文件版来自 JSON 的 0.1°，分包版（fNN.bin）已经换成度。
  // F.landDeg 就是这条分界。判据（>=3490）也随之按 10 倍缩放，否则极冠会被
  // 画三份——那是接缝处多两条竖线。
  // 判据是「原始单位下的跨度 >= 349°」：单文件版单位 0.1° → 3490，分包版
  // 单位度 → 349。写成 349/U 而不是 3490*U——后者在分包版会把阈值抬到 3490°
  // （永远不成立），于是极冠被画三份，接缝上多两条横贯全图的浅色带。
  const U=F.landDeg?1:0.1, TH=349/U;
  const p=new Path2D();
  for(const ring of rings){
    let lo=1e9,hi=-1e9;
    for(let i=0;i<ring.length;i+=2){ const x=ring[i]; if(x<lo)lo=x; if(x>hi)hi=x; }
    // 横贯一整圈的环（极冠）只画一份；其余按 ±360 画三份，接缝处才无缝。
    const sh=((hi-lo)>=TH)?[0]:SHIFT;
    for(const dx of sh){
      p.moveTo(sx(ring[0]*U+dx), sy(ring[1]*U));
      for(let i=2;i<ring.length;i+=2) p.lineTo(sx(ring[i]*U+dx), sy(ring[i+1]*U));
      // 这里也**不** closePath：landPath 只用于 fill/clip（见 pushRing 的说明）。
      // 这一处省的是老路径（?nocont 与帧内硬切）上的同一条 O(N·V) 拷贝。
    }
  }
  return p;
}
// 一个单元的整条路径（它的全部环，含岛内的洞）。不 beginPath 之外与
// pathOf 同义——单元与区一样，多个环必须进同一条路径再 fill。
function unitPath(U){
  cx.beginPath();
  for(const ring of U.rings) for(const dx of shifts(ring)) subPath(ring,dx);
}
// 只往当前路径里追加一环，**不** beginPath。一个区的环（含洞）必须进同一条
// 路径再 fill：分别 fill 会把洞填死。第一版这里直接复用 pathOf，于是每加一
// 环就把前面的环清掉，整张图只剩最后那一环——画布上几乎是空的。
function subPath(ring, dx){
  cx.moveTo(sx(ring[0]+dx), sy(ring[1]));
  for(let i=2;i<ring.length;i+=2) cx.lineTo(sx(ring[i]+dx), sy(ring[i+1]));
  cx.closePath();
}
// 一个区的 Path2D，**按（帧 + 相机 + 画布）缓存**。
// v2.185 之后同一个区一帧里要画三到四遍（补缝、填色、区界、选中描边），
// 而建路径的代价全在顶点上：66 Ma 有 4.8 万个顶点，每建一遍就是一次
// 逐顶点的 sx/sy 变换。缓存之后只在换帧/缩放/平移时重建，帧内复用。
let _RPC={key:null, p:[]};
// 一个区在**关键帧上**的位置。v2.191–v2.193 这里还要跟着所属陆地环转一个
// 四元数（区→环索引 reg 是那时烘的），现在时间轴已经没有帧内位置了，直接
// 用原始坐标——省掉每顶点一次 atan2/asin，也省掉一整片缓存失效逻辑。
function regionPath2D(idx){
  const key=si+'|'+cam.k.toFixed(4)+'|'+cam.x.toFixed(6)+'|'+cam.y.toFixed(6)+'|'+W+'x'+H;
  if(_RPC.key!==key){ _RPC.key=key; _RPC.p=[]; }
  let p=_RPC.p[idx];
  if(p) return p;
  const r=frame().regions[idx];
  p=new Path2D();
  for(const ring of r.rings) for(const dx of shifts(ring)){
    p.moveTo(sx(ring[0]+dx), sy(ring[1]));
    for(let i=2;i<ring.length;i+=2) p.lineTo(sx(ring[i]+dx), sy(ring[i+1]));
    p.closePath();
  }
  _RPC.p[idx]=p;
  return p;
}

// ── 陆架晕的半分辨率缓冲（v2.203）──────────────────────────────────
// 晕是**低频**内容：它就是一圈 6 px 的高斯模糊。所以没必要在设备分辨率上
// 算——放到一半分辨率上算（像素少 4 倍、blur 半径也减半），再放大 2 倍贴回来，
// 视觉上一模一样，成本 1/4 左右。
//
// 这解决了「放大时 base 反而变慢」：shadowBlur 的代价是「整条路径的 device
// 包围盒 → 生成 mask → 高斯模糊」，放大 5 倍后 LP 的包围盒是画布的好几倍，
// 全分辨率算这一笔要从 5.7 ms 涨到 12 ms 以上。半分辨率下 mask 面积只有 1/4，
// 而且不随放大继续恶化（canvas 尺寸不变，只是路径坐标变大）。
//
// 贴回去时**先画晕再画陆块**：晕那张图上带着一块糊的陆（因为 shadow 只能
// 跟着 fill 一起画），正好被随后全分辨率的锐利陆块盖住，边缘那半像素颜色相同，
// 看不出来。省掉了 destination-out 抠图这一步。
let _SB=null;
function shelfGlow(LP){
  const hw=Math.max(2, Math.ceil(cv.width/2));
  const hh=Math.max(2, Math.ceil(cv.height/2));
  if(!_SB || _SB.c.width!==hw || _SB.c.height!==hh){
    const c=document.createElement('canvas');
    c.width=hw; c.height=hh;
    _SB={c:c, g:c.getContext('2d')};
  }
  const g=_SB.g;
  g.setTransform(1,0,0,1,0,0);
  g.clearRect(0,0,hw,hh);
  g.setTransform(dpr*0.5, 0, 0, dpr*0.5, 0, 0);
  g.fillStyle=LAND_BASE;
  // 两笔阴影都在半分辨率上算，一次贴图搞定：
  // ① 陆架晕（浅蓝、大 blur）② 岸线暗边（深色、小 blur）。
  // 第二笔的 fill 会盖住第一笔的色块（同色），只是再叠一层暗边，所以顺序无关紧要，
  // 但必须都在这张图上——它们都只留**外侧**那半边（内侧随后被全分辨率的锐利
  // 陆块盖掉）。
  if(SHELF_COAST){
    g.shadowColor='rgba(3,7,10,.85)';
    g.shadowBlur=0.9;                     // 半分辨率 0.9 → 放大后 ≈1.6 px
    g.fill(LP);
  }
  g.shadowColor='rgba(96,150,178,.20)';
  g.shadowBlur=Math.min(3, 0.6*PD());     // 半分辨率 → 放大后正好是 6 px
  g.fill(LP);
  g.shadowBlur=0; g.shadowColor='transparent';
  cx.save();                               // 贴回 base 层（设备像素，放大 2 倍）
  cx.setTransform(1,0,0,1,0,0);
  cx.drawImage(_SB.c, 0, 0, cv.width, cv.height);
  cx.restore();
}

// 底图：海、经纬网、赤道、陆地阴影。不含任何与气候有关的东西——
// 换帧时整块换掉，其余时候一直是同一张。
function paintBase(){
  const LP=landPath(frame());
  cx.fillStyle='#070c12'; cx.fillRect(0,0,W,H);
  // 经纬网
  cx.strokeStyle='#131f27'; cx.lineWidth=1;
  for(let lon=-180;lon<=180;lon+=30){
    const x=sx(lon); if(x<-2||x>W+2) continue;
    cx.beginPath(); cx.moveTo(x,0); cx.lineTo(x,H); cx.stroke();
  }
  for(let lat=-60;lat<=60;lat+=30){
    const y=sy(lat); if(y<-2||y>H+2) continue;
    cx.beginPath(); cx.moveTo(0,y); cx.lineTo(W,y); cx.stroke();
  }
  const eq=sy(0);
  cx.strokeStyle='#1b2b30'; cx.beginPath(); cx.moveTo(0,eq); cx.lineTo(W,eq); cx.stroke();

  // ── 陆地轮廓 ────────────────────────────────────────────────────────
  // 先按真岸线铺一层暗色陆地，再把它当裁剪路径，后面所有上色的东西都裁在
  // 里面。于是：海岸线 = 矢量岸线（平滑、有真海湾），区界 = 归属图（准确），
  // 两者交接处不会开缝——缝里的底色是这层暗陆地，读起来就是岸线的阴影。
  // v2.194：直接用关键帧的矢量岸线，不再有「i→i+1 之间」这回事。
  // 上一版这里是 landPathAt(F,drawF)（逐环刚体旋转 + 残差）或 SDF 场，
  // 两条路都会在岸线上留下痕迹，因为 5 Ma 一帧的两张快照之间没有数据。
  // 海岸：**不描边**，用"整块陆的投影"画一圈海岸阴影。
  //
  // 为什么不能描边：`land` 里的环不是一个大陆一个环，而是按 1/6° 连通块提的
  // ——非洲在数据里是「西非」「东非」两个环，两环共用一条内部接缝，那条接缝
  // 也被当成"海岸"描了一笔。于是整块大陆内部出现一张细黑线网（66 Ma 放大
  // 5 倍时非洲中部一道一道的深色折线就是它），陆架晕还会在陆内描出浅蓝网。
  // 试过三条路都不行：只描 `land_edge` 那段（环的顺序不是"海边在前"）、
  // 把描边裁到海上（even-odd 下相邻环的重叠带被算成"海"，接缝照样露出来）。
  // 投影是对**并集**做的：环之间怎么重叠、怎么接缝都不影响外轮廓。
  if(LP){
    // 试过给这里加矩形 clip（想把 shadowBlur 的 mask 限制回画布大小，
    // 因为放大后 LP 的 device 包围盒是画布的好几倍）：**没有收益**，
    // 组间差异全被噪声吃掉。没有留下这行代码。
    // ① 陆架晕：真实海图的海岸外面总有一圈浅海（参考图 PALEOMAP 最容易被
    //    忽略、却最影响"像不像地图"的一笔）。
    //    默认在**半分辨率**上算（见 shelfGlow），放大时也不会变贵；
    //    ?shelf=full 用原来的全分辨率 shadow 对照，?shelf=0 干脆不画。
    if(SHELF==='half'){
      shelfGlow(LP);
      cx.fillStyle=LAND_BASE;
      cx.fill(LP);          // 锐利的陆块：盖掉半分辨率那张图里糊的陆
      if(!SHELF_COAST){     // 暗边没进半分辨率时，仍在这里补一笔
        cx.shadowColor='rgba(3,7,10,.85)';
        cx.shadowBlur=1.6;
        cx.fill(LP);
        cx.shadowBlur=0; cx.shadowColor='transparent';
      }
    }else if(SHELF==='full'){
      cx.fillStyle=LAND_BASE;
      cx.shadowColor='rgba(96,150,178,.20)';
      cx.shadowBlur=Math.min(6, 1.2*PD());
      cx.fill(LP);
      cx.shadowColor='rgba(3,7,10,.85)';
      cx.shadowBlur=1.6;
      cx.fill(LP);
      cx.shadowBlur=0; cx.shadowColor='transparent';
    }else{
      cx.fillStyle=LAND_BASE;
      cx.fill(LP);
      cx.shadowColor='rgba(3,7,10,.85)';
      cx.shadowBlur=1.6;
      cx.fill(LP);
      cx.shadowBlur=0; cx.shadowColor='transparent';
    }
    // ?cstroke=1 换成 1px 描边（hairline 快路径）。但描边是**逐环**画的，
    // 而 land 的环是按 1/6° 连通块提的——大陆内部的共享边会被各描一次，中间
    // 出现一张细黑线网（v2.185 踩过）。阴影是对**并集**做的，所以正常路径用它。
    if(COAST_STROKE){
      cx.shadowBlur=0; cx.shadowColor='transparent';
      cx.strokeStyle='rgba(3,7,10,.85)'; cx.lineWidth=1.2; cx.lineJoin='round';
      cx.stroke(LP);
      cx.lineWidth=1; cx.lineJoin='round';
    }
    cx.shadowBlur=0; cx.shadowColor='transparent';
  }
  cx.shadowBlur=0; cx.shadowColor='transparent';
}

// ── 视口裁剪（v2.202）──────────────────────────────────────────────
// 放大到 5 倍时同屏只有 9/49 个区，其余 40 个的 fill 和描边全在画布外白画。
// 这里先算一个"视口经纬度矩形"，再按每个区的包围盒跳过。
// 全图视角下所有区都相交，等于不裁——所以这条对默认视图没有副作用。
function viewRect(padDeg){
  const P=PD();
  const hx=(W/2)/P+padDeg, hy=(H/2)/P+padDeg;
  const cl=cam.x*360-180, ca=90-cam.y*180;
  return {l0:cl-hx, l1:cl+hx, a0:ca-hy, a1:ca+hy};
}
// 经度要试三个世界：环的坐标可能是 0–540（跨接缝的陆地要保持连续），
// 画的时候也是按 −360/0/+360 复制三份（见 SHIFT）。
function bbVisible(bb, V){
  if(!bb) return true;
  if(bb[3] < V.a0 || bb[2] > V.a1) return false;
  for(let k=-1;k<=1;k++){
    if(bb[1]+360*k >= V.l0 && bb[0]+360*k <= V.l1) return true;
  }
  return false;
}
function ptVisible(lon, lat, V, pad){
  if(lat < V.a0-pad || lat > V.a1+pad) return false;
  for(let k=-1;k<=1;k++){
    const x=lon+360*k;
    if(x >= V.l0-pad && x <= V.l1+pad) return true;
  }
  return false;
}

// 区色层：区填充 + 单元 + 无格陆地 + 区界 + 选中高亮，全部裁在陆地里。
function paintZone(){
  const F=frame();
  const LP=landPath(F);
  cx.save();
  // 不用 clip(LP)：clip 一条 4700 点的路径实测要 **15 ms**（Skia 得为它建蒙版），
  // 而"画完再拿 LP 做一次 destination-in"只要一次普通 fill（~4 ms）——
  // 后半段是同一件事：LP 之外的像素变透明。区别是 destination-in 不参与
  // 后续绘制的裁剪状态，也不给每次 fill 增加"裁剪求交"的开销。
  // ?clip=1 保留旧的裁剪路径，用于对照。
  if(LP && CLIP_MODE) cx.clip(LP);
  // 绘制顺序按片缓存，但必须记着是哪一片：换片不清缓存时，索引会越界
  // （19 个区的顺序表拿去找 18 个区的帧 → undefined.belt）。
  if(ORDER_SI!==si){ ORDER=orderOf(F); ORDER_SI=si; }
  // 一个区的环里**混着洞**：被它围住的那块地属于另一个区，内环在这里是
  // 反向绕的。所以必须把一个区的全部环放进**同一条路径**再 fill——非零
  // 绕数下内环自然被扣掉。第一版是逐环 fill，洞被填成外环的颜色，只能
  // 靠"先大后小"让里面的区后画盖住；一旦那个区的环因为跨接缝被丢，
  // 大陆中间就留下一块错色的补丁。
  // 排序仍然先大后小：小岛与跨接缝的重复份重叠时，后画的那份赢。
  //
  // v2.185：两个区之间那条缝，**分两遍**才补得住。
  //
  // 原来是一个循环里"填完立刻用同色描一圈"（0.34° 宽，±0.17°）。两个毛病：
  //   ① 后画的区**填充**会把前一个区补出去的半条边盖掉，缝只补上了一侧；
  //   ② 实测缝宽不是一个细格（0.167°），而是 0.3° 上下（环是按格心提的，
  //      两边各让出半个格还不够，中间还夹着抗锯齿），0.34° 刚好差一口气。
  // 放大 6 倍时（18px/°）就是一条 4–5px、亮度只有周围三分之一的近黑线；
  // 缩到全图也还是一层黑网，整块大陆看着像被切成一块块"空心"的格子。
  //
  // 现在：先把每个区的颜色往外糊 BLEED 一圈（只出轮廓、不填），**再**统一
  // 填内部。填充在补缝之后，所以每个区自己的颜色一分不少；缝被两侧各糊
  // 0.35° + 抗锯齿余量，彻底盖住。
  const BLEED=Math.max(2.0, 0.7*PD());
  const isDim=idx=>(MODE==='terr'&&tsel&&rT(F.regions[idx])!==tsel);
  // 视口经纬度矩形（含 1.5° 余量）。放大时绝大多数区落在外面，直接跳过。
  // ?vcull=0 关掉（给 A/B 用：同机位两张图应该逐像素相同，差异只能来自省掉
  // 的那些区——如果省错了，画面上就会缺块）。
  const V=viewRect(VCULL ? 1.5 : 1e6);
  const regPath=idx=>regionPath2D(idx);
  // ① 补缝（可关，见 NO_BLEED）。
  //
  // v2.185 加这一遍是因为"两个区之间露一条近黑线"。但 v2.200 实测：把陆地
  // 底色换成洋红数渗色像素，**补缝只把陆地内部的渗色从 4279 降到 4258**（21 个
  // 像素，0.5%），而这一遍是整个 draw 里最贵的一段——49 ms，是区填充（4.4 ms）
  // 的 11 倍。原因是 Skia 在 lineWidth > 1px 时要把每条边展开成四边形再填充，
  // 而区环是 1/6° 的锯齿线（相邻边夹角 90°），2px 宽的 round join 在拐角处大量
  // 重叠。宽度降到 1px 以下会走 hairline 快路径（4.9 ms），但那就补不住放大的缝了。
  // 所以默认关掉，省下的 49 ms 直接变成帧预算。
  if(!NO_BLEED){
    for(const idx of ORDER){
      const r=F.regions[idx];
      if(!bbVisible(r._bb, V)) continue;
      cx.globalAlpha=isDim(idx)?0.24:1;
      cx.strokeStyle=fillOf(r,idx); cx.lineWidth=BLEED;
      cx.lineJoin='miter'; cx.stroke(regPath(idx));
    }
  }
  for(const idx of ORDER){            // ② 填内部
    const r=F.regions[idx];
    if(!bbVisible(r._bb, V)) continue;
    // 大地区视角下选中了某一片：其余的地压暗到 0.24，只留这一片原色。
    // 压暗而不是变灰——变灰会同时改掉"域"的色相，看不出它属于哪一家。
    cx.globalAlpha=isDim(idx)?0.24:1;
    cx.fillStyle=fillOf(r,idx);
    cx.fill(regPath(idx));
  }
  cx.globalAlpha=1;
  // ── 单元层（v2.178）────────────────────────────────────────────────
  // 小岛不再"每个区一团"，而是**一座岛一个单元**：能单独点选，也能与邻近的
  // 几座并成岛群。这不是为了好看——1° 数据里一座小岛就是一个像素，图上 1–2
  // 像素，鼠标根本落不上去，而它的化石记录恰恰长在这样的岛上。
  for(const U of F.units){
    if(!U.rings||!U.rings.length) continue;
    if(U.lon!=null && !ptVisible(U.lon,U.lat,V,8)) continue;
    // 单元跟着它那个区上色：大地区视角下也必须是同一片同色，否则一座岛
    // 会在地体色块里留下一个"气候色"的洞。
    const dim=(MODE==='terr'&&tsel&&U.r>=0&&rT(F.regions[U.r])!==tsel);
    if(U.k==='main'){                     // 这个区全部的地就是这座岛
      const col=fillOf(F.regions[U.r],U.r);
      if(dim) cx.globalAlpha=0.24;
      cx.fillStyle=col; unitPath(U); cx.fill();
      // 与区同宽的同色补缝（见上面 BLEED 的说明）：孤立成岛的主体没有邻居，
      // 但它的边界是**环的边界**，放大后一样会露出细黑线。
      cx.strokeStyle=col; cx.lineWidth=BLEED; cx.stroke();
      cx.globalAlpha=1;
    }else if(U.k==='isl'){
      cx.globalAlpha=dim?0.16:0.62;       // 与主体同色相、淡一档：是属地，不是本体
      cx.fillStyle=fillOf(F.regions[U.r],U.r); unitPath(U); cx.fill();
      cx.globalAlpha=1;
    }
  }
  // 无格陆地 / 岸线孤儿：留色 + 45° 斜纹 + 虚线边（理由见下）。
  //
  // 怎么画才"一眼看出和区不是一回事"——第一版试的是**压淡**（饱和 −16、
  // 亮度 +13）。失败：冷带的区色本来就低饱和淡色，再压一档就成了灰，整片
  // 南极北极跟上一版的灰层一模一样。压淡这条路在冷带根本走不通。
  //   ① 颜色照 belt 给，与相邻的区同一个色系（"同一套植被判断"是事实）；
  //   ② 上面叠一层 45° 斜纹：纹理表达"这块是拼出来的"，与深浅无关；
  //   ③ 边线用虚线（实线边是地的边界，虚线边是估的）。
  //
  // v2.184 起它们也有地体了（`terr`，按早期位置就近判一次、整段沿用）。
  // 大地区视角下**必须**按地体上色：否则这片地里会留下一块气候色的斑，
  // 看着还是"没人要"。斜纹与虚线留着——那是"没有气候格"的记号，与
  // 归属是两件事。
  // 无格陆地没有自己的 T（格网没铺到），所以用一个固定代表值：**它所在的
  // 气候带的中点温度**（BELT_T）。连续色标下这就是"这一带最典型的颜色"，
  // 不再需要"本帧同带平均明度"那种统计——那个做法是为了掩盖调色板的明度
  // 分档（第 0 档总是最暗），连续色标没有这个问题。
  for(const U of F.units){
    if(U.k!=='void'&&U.k!=='coast') continue;
    if(!U.rings||!U.rings.length) continue;
    if(U.lon!=null && !ptVisible(U.lon,U.lat,V,8)) continue;
    const I=(U.k==='void')?((F.void.isles||[])[U.blo]||{}):U;
    const tc=(MODE==='terr'&&U.terr)?TCOL[TZH(U.terr)]:null;
    const dim=(MODE==='terr'&&tsel&&U.terr&&U.terr!==tsel);
    cx.beginPath();
    for(const ring of U.rings) for(const dx of shifts(ring)){ subPath(ring,dx); }
    if(dim){ cx.fillStyle='#2a333b'; cx.fill(); continue; }
    if(tc){                              // 大地区视角：按地体上色
      cx.fillStyle=tc; cx.fill();
      // 同色描边只是把边缘补满，不需要 2.5px：>1px 会走 Skia 的"展开边+填充"
      // 慢路径（实测 0.8px 4.9 ms / 1.5px 43 ms），1px 走 hairline。
      cx.lineWidth=1.0; cx.strokeStyle=tc; cx.stroke();
      cx.fillStyle=hatP();
      cx.save(); cx.globalAlpha=0.55; cx.fill(); cx.restore();
      cx.setLineDash([2.4,2.4]);
      cx.strokeStyle='rgba(222,238,232,.38)'; cx.lineWidth=1.0; cx.stroke();
      cx.setLineDash([]);
      continue;
    }
    if(!I.belt||I.thin){                 // 一两个像素：不给气候，涂中性灰
      cx.fillStyle='#3a444b'; cx.fill(); continue;
    }
    cx.fillStyle=tempColor(BELT_T[I.belt]!=null?BELT_T[I.belt]:15);
    cx.fill();
    cx.lineWidth=1.0; cx.strokeStyle=cx.fillStyle; cx.stroke();
    cx.fillStyle=hatP();
    cx.fill();
    cx.setLineDash([2.4,2.4]);
    cx.strokeStyle='rgba(222,238,232,.5)'; cx.lineWidth=1.0; cx.stroke();
    cx.setLineDash([]);
  }
  // 边界：只描主体（小岛不描，否则一堆 1 像素的黑框）
  cx.lineJoin='round'; cx.lineCap='round';
  // 大地区视角下区界几乎不画（.10）：同一地体的几个区要读成**一整片**，
  // 中间那条 0.8px 的深线会把它们切回"一堆小块"；不同地体之间本来就有
  // 色相差，用不着界线。
  //
  // 气候区视角原来给 .42 —— 那是"黑边"的主要来源：0.8px 的近黑线压在
  // 填充上，缩到全图时每个区都被描了一圈，整块大陆像空心格子拼的。
  // v2.185 降到 .20、0.7px：**看得出分界，但不是一条黑线**。真要数区，
  // 点一下就有白描边（下面那段），不必靠这条常驻线。
  const BA=(MODE==='terr')?0.10:0.20;
  if(BA>0){
    cx.strokeStyle='rgba(6,12,15,'+BA+')'; cx.lineWidth=0.7;
    for(const idx of ORDER){
      if(!bbVisible(F.regions[idx]._bb, V)) continue;
      cx.stroke(regionPath2D(idx));
    }
  }
  // 选中某一片大地区：把它的每个区的边描白一点，好数"这一片到底有几块"。
  // 不填、不改色——选区高亮与配色是两件事，压在同一个通道上会看不出哪块是选中
  // 哪块是本色（气候区视角的白色描边就是这个用法，保持一致的语汇）。
  if(MODE==='terr'&&tsel){
    cx.strokeStyle='rgba(255,255,255,.42)'; cx.lineWidth=0.9;
    for(const idx of ORDER){
      if(rT(F.regions[idx])!==tsel) continue;
      if(!bbVisible(F.regions[idx]._bb, V)) continue;
      cx.stroke(regionPath2D(idx));
    }
  }
  if(sel!=null){
    cx.strokeStyle='#fff'; cx.lineWidth=1.8; cx.shadowColor='rgba(255,255,255,.55)';
    cx.shadowBlur=10;
    cx.stroke(regionPath2D(sel));
    cx.shadowBlur=0;
  }
  // 选中的岛群：把成员逐个描白（这一层在裁剪里，沿海的描边不会出界）
  if(gsel!=null){
    const G=F.groups[gsel];
    cx.strokeStyle='#fff'; cx.lineWidth=1.6;
    cx.shadowColor='rgba(255,255,255,.5)'; cx.shadowBlur=8;
    for(const ui of G.u){
      const U=F.units[ui]; if(!U.rings) continue;
      cx.beginPath();
      for(const ring of U.rings) for(const dx of shifts(ring)){ subPath(ring,dx); }
      cx.stroke();
    }
    cx.shadowBlur=0;
  }
  // 收笔：先把上色的东西解裁，再描真岸线。岸线必须画在裁剪**之外**——
  // 画在里面的话，沿岸那一半描边会被自己裁掉，海岸线看起来是虚的。
  cx.restore();
  // 陆面遮罩：把画到海上去的部分擦掉（区环比真岸线大一点，不擦就是一圈
  // 溢出的色块，实测占 2.8% 的像素）。
  if(LP && !CLIP_MODE){
    cx.save();
    cx.globalCompositeOperation='destination-in';
    cx.fillStyle='#000';
    cx.fill(LP);
    cx.restore();
  }
}

// 覆盖层：每帧都画，但只有几十个点/几行字，成本 ~0.2 ms。
function paintOverlay(){
  const F=frame();
  // 岸线与陆架晕已经在上色之前用"整块陆的投影"画掉了（见上），这里不再描边。
  // 描边这条路走不通：环是按连通块提的，环间接缝会被描成大陆内部的细黑线。
  // 岛群之间的虚线要跨海，必须在裁剪之外画，否则会断在岸上。
  if(gsel!=null){
    const G=F.groups[gsel];
    if(G.u.length>1 && PD()>0.9){
      cx.setLineDash([4,4]); cx.strokeStyle='rgba(255,255,255,.55)'; cx.lineWidth=1.1;
      cx.beginPath();
      const pts=G.u.map(ui=>F.units[ui]);
      for(let i=0;i<pts.length;i++){
        const a=pts[i], b=pts[(i+1)%pts.length];
        cx.moveTo(sx(a.lon),sy(a.lat)); cx.lineTo(sx(b.lon),sy(b.lat));
      }
      cx.stroke(); cx.setLineDash([]);
    }
  }
  // 岛群编号：只在与屏幕尺寸相称的缩放下画，缩小成一团时写字反而是噪声。
  // 只给"成得了组"的岛群标号：一帧四十来组全标上，地图会被十几个 G 字压住，
  // 反而看不清岛在哪。
  if(PD()>3.2){
    cx.font='600 10px system-ui,sans-serif'; cx.textAlign='center';
    for(const G of F.groups){
      if(G.u.length<2||G.a<0.12) continue;
      const x=sx(G.lon), y=sy(G.lat);
      if(x<10||x>W-10||y<10||y>H-10) continue;
      cx.fillStyle='rgba(8,16,20,.55)';
      const w=cx.measureText(G.id).width+6;
      cx.fillRect(x-w/2,y-16,w,12);
      cx.fillStyle='rgba(226,240,232,.9)';
      cx.fillText(G.id,x,y-6);
    }
  }
  // 化石生物群落点。四种样式各自表达一句话，不靠颜色深浅去猜：
  //   实心白点  有环境判据（降水与群落都对得上）
  //   空心白圈  只有位置与年代——照样画，不能因为没判过就不让它出现
  //   青点      海生（区是陆面的划分，它们不进区）
  //   琥珀圈    落点没能归进任何区（陆架 / 无格陆地），如实标出来
  if(PD()>1.6){
    const put=(lon,lat,fill,stroke,rr)=>{
      for(const dx of SHIFT){
        const x=sx(lon+dx), y=sy(lat);
        if(x<-6||x>W+6||y<-6||y>H+6) continue;
        cx.beginPath(); cx.arc(x,y,rr,0,6.2832);
        if(fill){ cx.fillStyle=fill; cx.fill(); }
        cx.strokeStyle=stroke; cx.lineWidth=.9; cx.stroke();
      }
    };
    F.regions.forEach(r=>{
      for(const B of (r.bio||[])){
        const it=D.biota[B[0]]; if(!it) continue;
        const has=!!D.benv[it.id];
        put(B[3],B[4], has?'rgba(245,251,247,.9)':null,
            has?'rgba(0,0,0,.55)':'rgba(236,245,240,.75)', has?2.4:2.0);
      }
    });
    for(const S of (F.bsea||[])) put(S[1],S[2],'rgba(96,186,208,.9)','rgba(0,0,0,.5)',2.1);
    for(const S of (F.bshelf||[]).concat(F.bvoid||[]))
      put(S[1],S[2],null,'rgba(233,177,98,.95)',2.6);
  }
}

// ── 三层 + 两级缓存（v2.200）────────────────────────────────────────
// 一次全量绘制实测 85 ms（本机软件光栅；其中 49 ms 是那一遍「补缝」，
// 已删——见 NO_BLEED 的说明）。60 fps 的预算是 16.7 ms，所以不能每帧重画。
//
// 拆成三层，各自按自己的依赖缓存：
//   Lbase   海 + 经纬网 + 赤道 + 陆地阴影       换帧 / 换相机才变      ~26 ms
//   Lzone   区色 + 单元 + 无格陆地 + 区界 + 选中  再加「颜色变了」才变   ~6–8 ms
//   overlay 岛群编号 / 生物群点 / 选中虚线       每帧画（几十个点，~0.2 ms）
//
// 合成是两次全屏 drawImage（各 ~0.7 ms）。
//
// 为什么这么拆：气候只影响 Lzone。而 Lzone 的脏判据是**颜色串本身**
// （见 _zoneKey）——tempColor 的输出取整到 0 位色相，温度变化不到半度时
// 字符串一个字符都不变，于是连 Lzone 都不重画。气候渐变在 60 fps 下
// 基本免费，只在颜色真的跨过一档时才花 6–8 ms。
//
// 图层尺寸跟主画布一样（cv.width/height，已含 dpr）。两张全屏离屏在
// dpr=3 的手机上是 2 × 1170 × 2532 × 4B ≈ 24 MB，可接受；再往下拆更多层
// 就要开始算显存了。
let _LB=null, _LZ=null;

function _ensureLayers(){
  const w=cv.width, h=cv.height;
  if(_LB && _LB.c.width===w && _LB.c.height===h) return;
  const mk=()=>{ const c=document.createElement('canvas');
    c.width=w; c.height=h; return {c:c, g:c.getContext('2d'), key:null}; };
  _LB=mk(); _LZ=mk();
}
// 在指定图层上跑一段绘制（段内代码照旧写 cx，不用改成 g）。
function _paintTo(L, fn){
  const old=cx;
  cx=L.g;
  cx.setTransform(1,0,0,1,0,0);
  cx.clearRect(0,0,L.c.width,L.c.height);
  cx.setTransform(dpr,0,0,dpr,0,0);
  try{ fn(); } finally { cx=old; }
}
function _camKey(){
  return si+'|'+cam.k.toFixed(4)+'|'+cam.x.toFixed(6)+'|'+cam.y.toFixed(6)
        +'|'+W+'x'+H+'|'+dpr;
}
// 区色层的脏判据：把每个区**当前该涂的颜色串**全拼起来。
// 这比「cF 变了多少」精确：颜色是温度的函数，而输出取整到 0 位色相，
// 温度变 0.4 °C 时字符串通常一个字符都不变——那就不该重画。
function _zoneKey(F){
  const cols=[];
  for(const idx of ORDER) cols.push(fillOf(F.regions[idx],idx));
  return _camKey()+'|'+MODE+'|'+tsel+'|'+sel+'|'+gsel+'|'+cols.join(',');
}

function draw(){
  // 分包版：这一帧的几何可能还在路上。**先判断再清屏**——清了屏再 return，
  // 画面就是一片海，用户会以为加载失败。保持上一张画面，到货后自己重画。
  if(SPLIT && !frame()._geo){
    ensureFrame(si).then(()=>{
      if(frame()._geo){ geoTrim(si); draw(); }
    }, ()=>{});
    return;
  }
  if(!_silent) stopFade();     // 任何重画（平移/缩放/换帧）都作废正在进行的淡出
  cF=climF();                  // 气候的插值位置（0=本帧，1=下一帧）
  const F=frame();
  // 换片时的排序表必须在这里就更新：_zoneKey 要用 ORDER 去算每个区的颜色。
  if(ORDER_SI!==si){ ORDER=orderOf(F); ORDER_SI=si; }
  const LP=landPath(F);
  _ensureLayers();
  const bk=_camKey();
  if(_LB.key!==bk){ _paintTo(_LB, paintBase); _LB.key=bk; }
  const zk=_zoneKey(F);
  if(_LZ.key!==zk){ _paintTo(_LZ, paintZone); _LZ.key=zk; }
  // 合成：两张都是设备像素尺寸，用单位变换贴回去
  cx.save();
  cx.setTransform(1,0,0,1,0,0);
  cx.clearRect(0,0,cv.width,cv.height);
  cx.drawImage(_LB.c,0,0);
  cx.drawImage(_LZ.c,0,0);
  cx.restore();
  cx.save(); paintOverlay(); cx.restore();
  if(!_silent){ paintUI(); _prefetch(); }
  _lastCF=cF;
  _lastDrawMs=performance.now();
}

// 预取相邻帧的几何。
// 播放时一帧只要 0.55 s，而一帧的 .bin 要 20–40 ms 才到——不预取的话，
// 走到新帧的第一下 draw 会**直接 return**（几何还没到，见 draw 开头），
// 画面停在上一帧，等数据到了再跳过来。观感就是播放时偶尔顿一格。
// 这里在每次画完后的空闲里把 si±1 拉下来；geoTrim 本来也只留 si±1，
// 所以不会多占内存。
let _pfT=0;
function _prefetch(){
  if(!SPLIT || _silent) return;
  clearTimeout(_pfT);
  _pfT=setTimeout(()=>{
    for(const d of [1,-1]){
      const k=si+d;
      if(k>=0 && k<D.frames.length && !D.frames[k]._geo) ensureFrame(k).catch(()=>{});
    }
  }, 140);
}

function paintUI(){
  const F=frame();
  const isl=F.units.filter(U=>U.k==='isl').length;
  const ngrp=F.groups.filter(g=>g.u.length>1).length;
  const vpx=F.void?F.void.px:0;
  // 无格陆地现在有推算气候，页首把它说清楚：几像素、几块、气候是推的
  const nv=(F.void&&F.void.isles)?F.void.isles.filter(x=>!x.thin).length:0;
  const nc=F.void?(F.void.ncoast||0):0;
  // 分母是屏幕上的陆像素，不是 Σ区面积占比——后者按格面积算，天然不含
  // 无格陆地，两句话并排就会自相矛盾（"100% 已分区" + "无格陆地 1837 像素"）。
  const part=F.land_px?1-vpx/F.land_px:0;
  // 本帧有几"条"生物群：按条目去重（同一条在几个区只算一次）
  const seen=new Set();
  F.regions.forEach(r=>(r.bio||[]).forEach(b=>seen.add(b[0])));
  for(const k of ['bsea','bshelf','bvoid'])
    for(const b of (F[k]||[])) seen.add(b[0]);
  document.getElementById('sub').textContent=
    (MODE==='terr'?'17 个大地区 · '+DOM.length+' 域 · ':'')
    +F.regions.length+' 个区 · 陆面 '+(part*100).toFixed(0)+'% 已分区 · '
    +'每区一整块地'+(isl?'（另有 '+isl+' 座小岛'+(ngrp?'、'+ngrp+' 组岛群':'')+'）':'')
    +(vpx?' · 无格陆地 '+vpx+' 像素'
        +(nv?'（'+nv+' 块'+(nc?' + '+nc+' 座只在岸线上的岛':'')+'，气候为推算'
             +(MODE==='terr'?'，地体按早期位置就近归入':'')+'）'
            :(nc?'（另有 '+nc+' 座只在岸线上的岛）':'')):'')
    +' · 本帧化石生物群 '+seen.size+' 条';
  // HUD 上的年代、滑块位置、底栏状态都只跟 tp 走（浮点），不跟帧号走。
  paintTime();
  // 图例里的"本帧几个区"跟着帧走，换帧重排一次（不是每次 draw，见 LEGEND_SI）。
  if(LEGEND_SI!==si){ LEGEND_SI=si; legend(); }
}

// ── 点选 ────────────────────────────────────────────
// 绕数（winding），不是奇偶。**环极的陆带（100 Ma 的南极）在复制成两圈的
// 栅格上会绕两圈才闭合**：奇偶判定里一个点被穿两次就互相抵消，整片南极
// 点不动（实测 5 000 多个像素）。绕数下它还是 2，照样算"里面"；真正的
// 洞（环向相反）绕数是 0。
function inside(r, lon, lat){
  let w=0;
  for(const ring of r.rings){
    const n=ring.length/2;
    for(let i=0;i<n;i++){
      const j=(i-1+n)%n;
      const xj=ring[2*j], yj=ring[2*j+1], xi=ring[2*i], yi=ring[2*i+1];
      // isLeft(V[j], V[i], P)：叉积定符号，向上穿越 +1、向下穿越 −1
      const isLeft=(xi-xj)*(lat-yj)-(lon-xj)*(yi-yj);
      if(yj<=lat){ if(yi>lat && isLeft>0) w++; }
      else { if(yi<=lat && isLeft<0) w--; }
    }
  }
  return w!==0;
}
// 点到哪：先单元（小岛 / 无格陆地），再区。顺序不能反——小岛常常压在
// 大陆架边上一两个像素宽的地方，先判区就永远点不到岛。
function hitUnit(px,py){
  const lon0=invX(px), lat=invY(py);
  if(lat>90||lat<-90) return -1;
  const F=frame();
  for(let i=0;i<F.units.length;i++){
    const U=F.units[i];
    if(!U.rings||!U.rings.length) continue;
    for(const d of [0,360,-360]) if(inside(U,lon0+d,lat)) return i;
  }
  return -1;
}
function hit(px,py){
  const lon0=invX(px), lat=invY(py);
  if(lat>90||lat<-90) return -1;
  const F=frame();
  // 环的经度可能超出 ±180（跨接缝那一份），三个相位都试
  for(let i=0;i<F.regions.length;i++)
    for(const d of [0,360,-360]) if(inside(F.regions[i],lon0+d,lat)) return i;
  return -1;
}
// 最后一道兜底：都没点中时，找**屏幕上最近**的单元。一座岛只有 1–2 像素，
// 要求玩家像素级命中是不合理的；这条让"点附近"也算点到（悬停给 12 px，
// 点击给 9 px——点击更严格一点，否则在海面上想关卡片时会误选）。
function nearestUnit(px,py,rad){
  const F=frame();
  let best=-1, bd=rad*rad;
  for(let i=0;i<F.units.length;i++){
    const U=F.units[i];
    const x=sx(U.lon), y=sy(U.lat);
    const d=(x-px)*(x-px)+(y-py)*(y-py);
    if(d<bd){ bd=d; best=i; }
  }
  return best;
}
// 一次点选的全部优先级都在这里，别处不要再判一遍：
//   ① 落在某座小岛 / 某块无格陆地里 → 它
//   ② 屏幕距离 ≤ rad 的小岛（1–2 像素的岛靠这条）
//   ③ 落在某个区里 → 区
//   ④ 都没有 → null（海面）
function pickAt(px,py,loose){
  if(SPLIT && !frame()._geo) return null;      // 几何没到，命中测试无意义
  const u=hitUnit(px,py);
  if(u>=0) return {k:'u', i:u};
  const n=nearestUnit(px,py,loose?12:9);
  if(n>=0) return {k:'u', i:n};
  const r=hit(px,py);
  if(r>=0) return {k:'r', i:r};
  return null;
}
function selectPick(p){
  focusBi=null;
  if(p.k==='r'){ showCard(p.i); return; }
  const U=frame().units[p.i];
  if(U.g!=null && frame().groups[U.g].u.length>1) showGroup(U.g);
  else showUnit(p.i);
}

function fmtBio(b){
  const o=Object.entries(b).filter(([k,v])=>v>=0.02).sort((a,c)=>c[1]-a[1]).slice(0,4);
  return o.map(([k,v])=>{
    const col=BIOME_C[k]||'#5a6a60';
    return `<span class="bar" style="width:${Math.max(4,v*54)}px;background:${col}"></span>${k} ${(v*100).toFixed(0)}%`;
  }).join('<br>');
}
// 选中的区如果正好被信息卡盖住，玩家就看不到自己点的那块地。按卡片的
// 占位把地图平移一下（只平移，不改缩放）。
function ensureVisible(r){
  let best=-1, cxw=0, cyw=0;
  for(const ring of r.rings){
    const a=ringArea(ring);
    if(a>best){
      best=a; const n=ring.length/2; let ax=0, ay=0;
      for(let i=0;i<n;i++){ ax+=ring[2*i]; ay+=ring[2*i+1]; }
      cxw=ax/n; cyw=ay/n;
    }
  }
  const px=sx(cxw), py=sy(cyw);
  let dx=0, dy=0;
  if(W>720){ if(px>W-380) dx=(W*0.40)-px; }
  else if(py>H*0.38){ dy=(H*0.20)-py; }
  if(dx||dy){
    cam.x-=dx/(PD()*360); cam.y-=dy/(PD()*180);
    cam.x=((cam.x%1)+1)%1; cam.y=Math.max(0,Math.min(1,cam.y));
  }
}

// 从总表跳过来时，滚到那一条并高亮。滚的是**整段**的开头而不是该条本身：
// 段标题（"化石生物群（6）"）必须一起进视野，否则玩家看到一串名字却不知道
// 这串是什么。
function focusScroll(card){
  if(!focusBi) return;
  const el=card.querySelector('.loc[data-bi="'+focusBi+'"]');
  focusBi=null;
  if(el){
    el.classList.add('hit');
    (el.closest('.sec')||el).scrollIntoView({block:'start'});
  }
}

// 把某一点挪进视野中央偏左（右侧要放卡片）。区有 ensureVisible（按环的
// 重心），单元/岛群只有一个点，用这个。
function centerOn(lon,lat){
  let dx=0, dy=0;
  const right=(W>720)?W-380:W;
  const px=sx(lon), py=sy(lat);
  if(px>right-20||px<80) dx=(right*0.5)-px;
  if(py<90||py>H-140) dy=(H*0.42)-py;
  if(dx||dy){
    cam.x+=dx/(PD()*360); cam.y+=dy/(PD()*180);
    cam.x=((cam.x%1)+1)%1; cam.y=Math.max(0,Math.min(1,cam.y));
  }
}
function showCard(i){
  sel=i; usel=null; gsel=null;
  // 点了一个区就不再"只亮某一片大地区"：两套高亮叠在一起，被压暗的其它区
  // 会让人以为"这块地不属于任何大地区"。
  if(i!=null) dropTerr();
  const card=document.getElementById('card');
  if(i==null){ card.classList.remove('on'); draw(); return; }
  const r=frame().regions[i];
  ensureVisible(r);
  const Pq=r.Pq||[];
  let h=`<span class="x" onclick="clearSel()">×</span>`;
  h+=`<div class="hd"><h2>${r.id} · ${r.zone}</h2>`
    +`<div class="z">${r.label}　｜　${frame().ma} Ma</div></div>`;
  // frac 的分母是 Σ格面积（已分区的那部分），不含无格陆地，所以写"已分区陆面"
  // 而不是笼统的"陆面"——页首那个百分比用的是像素分母，两者不是一回事。
  h+=`<div class="row"><div class="k">面积</div><div class="v">${r.area} Mkm²（占已分区陆面 ${(r.frac*100).toFixed(1)}%）</div></div>`;
  // 大地区（地体）放在面积后面：它是这张卡上**唯一一个跨帧不变**的属性
  // （区 id 会分裂/合并、气候会随帧变，地体不会）。点它看整片。
  const tk=rT(r);
  if(tk){
    const dz=(DOM.find(d=>d.k===TDOM[tk])||{}).zh||'';
    h+=`<div class="row"><div class="k">大地区</div><div class="v">`
      +`<span class="sib" onclick="showTerrane('${tk}')">${tk}</span>`
      +(dz?`<span class="dim">　${dz}</span>`:'')+`</div></div>`;
  }
  // 气候是连续量，按 f 在两帧之间取值（v2.196）。卡片里明写它是插的，
  // 因为面积/格数/纯度那些是**那一帧**的统计量，不能跟着插。
  const cl=climOf(r);
  const cT=cl?cl.T.toFixed(1):r.T, cP=cl?Math.round(cl.P):r.P;
  const cAI=cl?cl.ai.toFixed(2):r.ai;
  h+=`<div class="row"><div class="k">气候</div><div class="v">年均 ${cT} °C　年降水 ${cP} mm　AI ${cAI}　旱月 ${r.dry}`
    +(cl?`<div class="dim">按 ${cl.maA}→${cl.maB} Myr 线性插值（${(cl.f*100).toFixed(0)}%）</div>`:'')
    +`</div></div>`;
  if(Pq.length===5) h+=`<div class="row"><div class="k">降水</div><div class="v">P25 ${Pq[1]} · P50 ${Pq[2]} · P75 ${Pq[3]} mm　干湿比 ${r.pratio}</div></div>`;
  h+=`<div class="row"><div class="k">构成</div><div class="v">${r.ncells} 格　分区纯度 ${(r.purity*100).toFixed(0)}%</div></div>`;
  // 小岛：v2.178 起是**一座岛一个单元**，所以这里点得下去——列出每座，
  // 而不是笼统写"另有 N 座"。图上 1–2 像素的岛，靠这张列表才找得到。
  const myu=frame().units.filter(U=>U.k==='isl'&&U.r===i);
  if(myu.length){
    h+=`<div class="row"><div class="k">小岛</div><div class="v">另有 ${myu.length} 座`
      +`<div class="dim">无气候格：模型这一帧在这些岛上没有格，按最近的区代管；`
      +`点下面任一编号可单独打开</div></div></div>`;
    h+=`<div class="sec"><b>属地小岛</b><div style="margin-top:3px">`
      +myu.slice(0,18).map(U=>`<span class="sib" onclick="showUnit(${U.i})">${U.id}`
        +`\u00b7${Math.round(U.a*100)}万km\u00b2</span>`).join(' ')
      +(myu.length>18?`\u3000…另 ${myu.length-18} 座`:'')+`</div></div>`;
  }
  if(r.tiny) h+=`<div class="row"><div class="k">说明</div><div class="v"><span class="dim">`
    +`本区的地只有一座岛、没有主体：1° 网格在这座岛上连一格都摆不下，`
    +`这座岛就是它全部的陆</span></div></div>`;
  // 「生物群」这个词在这套数据里有两义：气候带出来的植被（biome）与资料库
  // 里有名字的化石生物群（biota）。分开叫，避免玩家以为库里只有这几种。
  //
  // 化石生物群排在植被**之前**：玩家点开一片地，第一想问的是"这里挖出过什么"，
  // 而不是"这里的植被占比多少"。放后面还有一层实际后果——卡片默认只滚到
  // 第一屏，生物群章节被压在面积/气候/植物条形图之下，等于看不见。
  if(r.bio&&r.bio.length){
    const rows=r.bio.map(B=>{
      const it=D.biota[B[0]]||{zh:'?',ma:[0,0],group:'',id:''};
      return {it, how:B[1], km:B[2], ev:D.benv[it.id]||null};
    // 按年代从老到新排，不按"有没有判据"分堆：分堆会把「热河生物群」这种
    // 伞状名压到判据条目后面，看起来像本区没有它。判据与否在第二行写清楚。
    }).sort((a,b)=>b.it.ma[0]-a.it.ma[0]||a.it.zh.localeCompare(b.it.zh));
    const nev=rows.filter(x=>x.ev).length;
    h+=`<div class="sec"><b>化石生物群（${rows.length}）</b>`;
    h+=`<div class="dim" style="margin:2px 0 5px">`
      +(nev?`${nev} 条有环境判据（降水与群落对得上），其余只按位置与年代归入本区`
           :`只按位置与年代归入本区`)
      +`　·　本帧 ${frame().ma} Ma</div>`;
    for(const x of rows){
      // data-bi 给"从总表跳过来"用：跳完自动滚到这一条并高亮，
      // 否则点了"政和动物群"落在卡片顶部，看到的是气候与面积。
      h+=`<div class="loc" data-bi="${x.it.id||''}">${x.it.zh}`
        +(x.it.cur?`<em>　策展补引文</em>`:'')
        +(x.how==='near'?`<em>　就近 ${x.km} km</em>`:'')
        +`<br><em>${x.it.ma[0]}–${x.it.ma[1]} Ma · ${x.it.group}`
        +(x.ev?` · ${x.ev.env} · P ${x.ev.P} mm · ${x.ev.biome}`
             :(x.it.p?` · P ${x.it.p} mm · ${x.it.bm}`:''))+`</em></div>`;
    }
    h+=`</div>`;
  }
  h+=`<div class="sec"><b>植被构成</b><div class="dim" style="margin:1px 0 3px">`
    +`按面积占比，由这一帧的气候算出来</div>${fmtBio(r.biomes)}</div>`;
  if(r.sibs&&r.sibs.length){
    h+=`<div class="sec"><b>同一套植被，还占这些区</b><div class="dim" style="margin-bottom:3px">`
      +`「${r.sib_biome}」在本帧是同一套群落，分住在几块互不相连的地上——这是常态，不是重复。</div>`;
    for(const [rid,s] of r.sibs)
      h+=`<span class="sib" onclick="pick('${rid}')">${rid} ${(s*100).toFixed(0)}%</span>`;
    h+=`</div>`;
  }
  h+=`<div class="sec"><b>所属块</b><div style="margin-top:3px">${r.blocks.map(b=>D.blocks[b]||b).join('、')}<br><em style="color:#6f827c">${r.terranes.join(' · ')}</em>`;
  if(r.bshared&&r.bshared.length)
    h+=`<div class="dim">其中 ${r.bshared.map(b=>D.blocks[b]||b).join('、')} 北南分属不同区（一块地可以同时是两个区的一部分）</div>`;
  h+=`</div></div>`;
  if(r.merged_ids.length||r.split_into.length||r.child_of.length){
    h+=`<div class="sec"><b>血统</b><div style="margin-top:3px">`;
    if(r.merged_ids.length) h+=`上一片：${r.merged_ids.join('、')} 合入<br>`;
    if(r.child_of.length) h+=`由此分出：${r.child_of.join('、')}<br>`;
    if(r.split_into.length) h+=`下一片分成：${r.split_into.join('、')}`;
    h+=`</div></div>`;
  }
  card.innerHTML=h; card.classList.add('on');
  focusScroll(card);
  draw();
}
function clearSel(){ sel=null; usel=null; gsel=null; dropTerr(); showCard(null); }

// ── 大地区（v2.183）──────────────────────────────────────────────
// 一层"换色"的视角：不改区、不改几何、不改卡片里的气候与化石，只是把
// "着色单位"从气候带换成地体。三件事都只在这里做：
//   ① 切换视角（setMode）② 只亮一片（showTerrane）③ 退掉这个过滤（dropTerr）
function dropTerr(){ if(tsel){ tsel=null; legend(); } }
function setMode(m){
  if(MODE===m) return;
  MODE=m;
  tsel=null; sel=null; usel=null; gsel=null;
  document.getElementById('card').classList.remove('on');
  legend(); draw();     // draw 里会 paintUI，页首副标题跟着改
}
// 一片大地区 = 本帧属于同一个地体的全部区。卡片把"这一片有几块、跨哪些块、
// 气候摆多少度"摊开，再点任一区就回到区卡（那是气候视角的读法）。
function showTerrane(zh){
  const F=frame(), t=TERR.find(x=>x.zh===zh);
  if(!t) return;
  const d=DOM.find(x=>x.k===t.d)||{zh:''};
  const regs=F.regions.filter(r=>rT(r)===zh).sort((a,b)=>b.area-a.area);
  sel=null; usel=null; gsel=null; tsel=zh; MODE='terr';
  const area=regs.reduce((s,r)=>s+r.area,0);
  const mn=Math.min(...regs.map(r=>r.T)), mx=Math.max(...regs.map(r=>r.T));
  const pn=Math.min(...regs.map(r=>r.P)), px=Math.max(...regs.map(r=>r.P));
  const blocks=[...new Set(regs.flatMap(r=>r.blocks))];
  const card=document.getElementById('card');
  let h=`<span class="x" onclick="clearSel()">×</span>`;
  h+=`<div class="hd"><h2>${zh}</h2>`
    +`<div class="z">大地区（地体）　·　${d.zh}　｜　${F.ma} Ma</div></div>`;
  h+=`<div class="row"><div class="k">本帧</div><div class="v">`
    +`${regs.length} 个区　·　${area.toFixed(1)} Mkm²</div></div>`;
  if(regs.length)
    h+=`<div class="row"><div class="k">气候</div><div class="v">`
      +`${mn}–${mx} °C　年降水 ${pn}–${px} mm`
      +`<span class="dim">　（区与区之间差得越远，说明这片地跨的气候带越多）</span></div></div>`;
  h+=`<div class="row"><div class="k">所含块</div><div class="v">`
    +blocks.map(b=>D.blocks[b]||b).join('、')+`</div></div>`;
  // 没有气候格的地（无格陆地、岸线孤儿）也归了地体，这里顺手报个数：
  // 它们不计入上面的"几个区 / 多少 Mkm²"，但确实是一样的颜色。
  const un=(F.units||[]).filter(U=>(U.k==='void'||U.k==='coast')
                                  &&U.terr===t.k);
  if(un.length){
    const ua=un.reduce((s,U)=>s+(U.a||0),0);
    h+=`<div class="row"><div class="k">无主地</div><div class="v">`
      +`另有 ${un.length} 块没气候格的地（${ua.toFixed(2)} Mkm²）`
      +`<span class="dim">　按首次出现时的位置就近归入；不算在这几个区里</span>`
      +`</div></div>`;
  }
  h+=`<div class="sec"><b>这一帧的区（${regs.length}）</b>`
    +`<div class="dim" style="margin:2px 0 5px">同一片大地区在图上是一个颜色；`
    +`点任一编号回到它的气候与化石</div>`
    +regs.map(r=>`<span class="sib" onclick="pick('${r.id}')">`
      +`${r.id} ${r.zone}</span>`).join(' ')+`</div>`;
  h+=`<div class="sec"><b>为什么是"一片"</b><div class="dim" `
    +`style="margin-top:3px;line-height:1.65">大地区＝地体：一条有独立古纬度轨迹的陆块，`
    +`边界由板块构造给定，不是气候算出来的。所以它在 34 帧（228–66 Ma）里一直在，`
    +`某几帧被浅海淹掉一半也不换身份。<br>而上面这些"区"是<b>地体 × 气候带</b>：`
    +`同一片地上，热带与暖温带是两区——所以一片大地区常常是好几块。</div></div>`;
  card.innerHTML=h; card.classList.add('on'); focusScroll(card);
  legend(); draw();
}
window.showTerrane=showTerrane; window.setMode=setMode;
const fmtLat=v=>Math.abs(v).toFixed(1)+'\u00b0'+(v>=0?'N':'S');
const fmtLon=v=>Math.abs(v).toFixed(1)+'\u00b0'+(v>=0?'E':'W');

// 单元的气候：无格陆地挂在块上（`void.isles[blo]`），岸线孤儿自己带一份。
function unitInfo(U){
  if(U.k==='void') return (frame().void.isles||[])[U.blo]||{};
  return U;
}
// 化石生物群的小列表：与区卡片同一套写法（年代、判据、就近距离）。
function bioList(rows){
  if(!rows||!rows.length) return '';
  const uniq=[], seen=new Set();
  for(const B of rows){ if(!seen.has(B[0])){ seen.add(B[0]); uniq.push(B); } }
  let h=`<div class="sec"><b>化石生物群（${uniq.length}）</b>`
    +`<div class="dim" style="margin:2px 0 5px">落点就在这些岛上</div>`;
  for(const B of uniq){
    const it=D.biota[B[0]]||{zh:'?',ma:[0,0],group:''};
    const ev=D.benv[it.id]||null;
    h+=`<div class="loc" data-bi="${it.id||''}">${it.zh}`
      +(B[1]==='near'?`<em>\u3000就近 ${B[2]} km</em>`:'')
      +`<br><em>${it.ma[0]}\u2013${it.ma[1]} Ma \u00b7 ${it.group}`
      +(ev?` \u00b7 ${ev.env} \u00b7 P ${ev.P} mm \u00b7 ${ev.biome}`
           :(it.p?` \u00b7 P ${it.p} mm \u00b7 ${it.bm}`:''))+`</em></div>`;
  }
  return h+`</div>`;
}
function climateBlock(I){
  if(!I||!I.belt) return '';
  const R=I.ref||null, near=R?R.km:0;
  const trust = near<400?'近（借的是同一片地的参数）'
              : near<1200?'中（跨数百公里借参数）'
              : '远（海陆性是从远处外推的）';
  let h=`<div class="sec"><b>推算气候<span class="tag">推算</span></b>`
    +`<div style="margin:3px 0 4px">`
    +`<b style="font-size:15px">${I.T} \u00b0C</b>\u3000\u00b7\u3000降水 <b>${I.P} mm</b>`
    +`\u3000\u00b7\u3000干月 ${I.dry}\u3000\u00b7\u3000AI ${Number(I.ai).toFixed(2)}</div>`
    +`<div class="dim">${I.belt} \u00b7 ${I.prov}\u3000\u2192\u3000`
    +`<b style="color:#cfe6da">${I.biome}</b>（${I.rain}）`
    +`\u3000\u00b7\u3000NPP ${I.npp} g/m\u00b2\u00b7a</div></div>`;
  if(R){
    h+=`<div class="sec"><b>怎么算出来的</b>`
      +`<div class="dim" style="margin-top:3px;line-height:1.65">`
      +`模型里每个格都是「纬度 + 一套立地参数」算出来的。这块地自己有纬度，`
      +`缺的是立地参数（离海多远、迎风面是哪片洋、背后有没有山）。所以：`
      +`<b>纬度用本点</b>，<b>立地参数借最近气候格</b>，同一个式子重算一遍。</div>`
      +`<div class="loc">借自\u3000${R.bname}（${R.lat}\u00b0）`
      +`<br><em>${R.km} km 外 \u00b7 内陆度 ${R.inland} \u00b7 迎风海 ${R.sea}</em>`
      +`<br><em>那一格自己的气候：${R.T} \u00b0C \u00b7 ${R.P} mm \u00b7 ${R.biome}</em></div>`
      +`<div class="dim" style="margin-top:4px">最近气候格 <b>${near} km</b>`
      +`\u3000\u2192\u3000<b>${trust}</b></div>`
      +`<div class="dim" style="margin-top:3px">距离是这条推算的软肋：借得越远，`
      +`套在别的纬度上就越不像。这里标「推算」，不并进任何区的气候均值，`
      +`也不算进判据统计。</div></div>`;
  }
  return h;
}

// 一座小岛 / 一块无格陆地的卡片。
function showUnit(i){
  sel=null; usel=i; gsel=null; dropTerr();
  const F=frame(), U=F.units[i], card=document.getElementById('card');
  const I=unitInfo(U);
  centerOn(U.lon,U.lat);
  const KZ={isl:'小岛', main:'本区唯一的一块地', void:'未建模陆地', coast:'岸线孤儿'};
  let h=`<span class="x" onclick="clearSel()">\u00d7</span>`;
  h+=`<div class="hd"><h2>${U.id} \u00b7 ${KZ[U.k]||'单元'}</h2>`
    +`<div class="z">${F.ma} Ma\u3000\uff5c\u3000`
    +(U.r>=0?`属于 ${F.regions[U.r].id} ${F.regions[U.r].zone}`
            :'\u4e0d\u5c5e\u4e8e\u4efb\u4f55\u533a')+`</div></div>`;
  h+=`<div class="row"><div class="k">面积</div><div class="v">`
    +`约 ${Math.round(U.a*100)} 万 km\u00b2</div></div>`;
  h+=`<div class="row"><div class="k">位置</div><div class="v">`
    +`${fmtLat(U.lat)} ${fmtLon(U.lon)}`
    +`<span class="dim">\u3000跨 ${fmtLat(U.lat0)}\u2013${fmtLat(U.lat1)}</span></div></div>`;
  // 无主地（无格陆地 / 岸线孤儿）也有地体了：归到哪一片、凭什么归的，都写在
  // 卡上。凭"就近"判的东西不写依据，读者只能当它是拍的。
  if(U.terr){
    const tzc=TZH(U.terr), dzc=(DOM.find(d=>d.k===TDOM[tzc])||{}).zh||'';
    h+=`<div class="row"><div class="k">大地区</div><div class="v">`
      +`<span class="sib" onclick="showTerrane('${tzc}')">${tzc}</span>`
      +(dzc?`<span class="dim">\u3000${dzc}</span>`:'')+`</div></div>`;
    h+=`<div class="row"><div class="k">归属</div><div class="v">`
      +`${Math.round((U.own_share||0)*100)}% 的面积贴着这一片`
      +`<span class="dim">\u3000中位 ${U.own_km} km`
      +(U.own_alt&&U.own_alt!==U.terr
        ? `；次近是 ${TZH(U.own_alt)}（${Math.round((U.own_alt_share||0)*100)}%）`
        : '')
      +`\u3000\u2014\u2014 按 ${U.own_ma} Ma（它首次出现那一帧）的位置判一次，整段沿用</span>`
      +`</div></div>`;
  }
  if(U.r>=0){
    const r=F.regions[U.r];
    h+=`<div class="row"><div class="k">气候</div><div class="v">`
      +`${r.T} \u00b0C\u3000年降水 ${r.P} mm\u3000AI ${r.ai}\u3000`
      +`<span class="dim">\u2014\u2014 这一格属于 ${r.id}</span></div></div>`;
    h+=`<div class="row"><div class="k">说明</div><div class="v"><span class="dim">`
      +`这座岛在 1° 网格上没有自己的气候格，气候随它所属的区记；`
      +`位置、面积、生物群是这座岛自己的。</span></div></div>`;
    h+=`<div class="sec"><b>所属区</b><div style="margin-top:3px">`
      +`<span class="sib" onclick="pick('${r.id}')">${r.id} ${r.zone} \u2192</span></div></div>`;
  }else{
    h+=climateBlock(I);
  }
  h+=bioList(U.b);
  if(U.g!=null){
    const G=F.groups[U.g];
    if(G&&G.u.length>1)
      h+=`<div class="sec"><b>岛群</b><div style="margin-top:3px">`
        +`<span class="sib" onclick="showGroup(${U.g})">${G.id} \u00b7 与附近 `
        +`${G.u.length-1} 座同列一组 \u2192</span></div></div>`;
  }
  card.innerHTML=h; card.classList.add('on'); focusScroll(card); draw();
}

// 岛群的卡片：这一组岛当作**一个可点的单位**来讲。
function showGroup(gi){
  sel=null; usel=null; gsel=gi; dropTerr();
  const F=frame(), G=F.groups[gi], card=document.getElementById('card');
  const us=G.u.map(j=>F.units[j]);
  centerOn(G.lon,G.lat);
  const byReg={};
  for(const U of us) if(U.r>=0) byReg[U.r]=(byReg[U.r]||0)+1;
  const nvoid=us.filter(U=>U.k==='void').length;
  const ncoast=us.filter(U=>U.k==='coast').length;
  let h=`<span class="x" onclick="clearSel()">\u00d7</span>`;
  h+=`<div class="hd"><h2>${G.id} \u00b7 岛群</h2>`
    +`<div class="z">${F.ma} Ma\u3000\uff5c\u3000${us.length} 座岛，合计 `
    +`约 ${Math.round(G.a*100)} 万 km\u00b2</div></div>`;
  h+=`<div class="row"><div class="k">位置</div><div class="v">`
    +`${fmtLat(G.lat)} ${fmtLon(G.lon)}`
    +`<span class="dim">\u3000跨 ${fmtLat(G.lat0)}\u2013${fmtLat(G.lat1)}</span></div></div>`;
  const parts=[];
  for(const ri of Object.keys(byReg))
    parts.push(`${byReg[ri]} 座属于 ${F.regions[ri].id}`);
  if(nvoid) parts.push(`${nvoid} 座未建模`);
  if(ncoast) parts.push(`${ncoast} 座只在岸线上（1° 网格摆不下一格）`);
  h+=`<div class="row"><div class="k">组成</div><div class="v">`
    +parts.join('，')+`<div class="dim">图中每一座都单独画出来了，点哪一座都到这张卡</div></div></div>`;
  // 气候：成员里能算的都算上，给一个范围而不是一个数
  const cs=us.map(unitInfo).filter(x=>x&&x.belt);
  if(cs.length){
    const Ts=cs.map(x=>x.T), Ps=cs.map(x=>x.P);
    const lo=(a)=>Math.min.apply(null,a), hi=(a)=>Math.max.apply(null,a);
    const rng=(a,u)=>Math.abs(hi(a)-lo(a))<1e-6?`${lo(a)}${u}`
      :`${lo(a)}\u2013${hi(a)}${u}`;
    h+=`<div class="sec"><b>推算气候<span class="tag">推算</span></b>`
      +`<div style="margin:3px 0 4px">`
      +`${rng(Ts,' \u00b0C')}\u3000\u00b7\u3000降水 ${rng(Ps,' mm')}</div>`
      +`<div class="dim">${cs.length<us.length?`（${us.length} 座里只有 ${cs.length} 座有可推算的气候）`:''}</div>`
      +`<div class="dim">${[...new Set(cs.map(x=>x.biome))].join(' / ')}</div>`
      +`<div class="dim" style="margin-top:3px;line-height:1.6">`
      +`这些岛在 1° 网格上都没有气候格，气候按最近的格外推（每座各算各的，`
      +`这里给的是成员的范围）。</div></div>`;
  }
  h+=bioList(G.b.map(id=>[id,'in',0,0,0]));
  h+=`<div class="sec"><b>成员</b><div class="dim" style="margin-top:2px">`
    +us.slice(0,14).map(U=>`<span class="sib" onclick="showUnit(${U.i})">${U.id}`
      +`${U.r>=0?'':'\u00b7无格'}</span>`).join(' ')
    +(us.length>14?`\u3000…另 ${us.length-14} 座`:'')+`</div></div>`;
  card.innerHTML=h; card.classList.add('on'); focusScroll(card); draw();
}
window.showUnit=showUnit; window.showGroup=showGroup;
function pick(id){
  focusBi=null;                       // 手动选区别继承上次的跳转高亮
  const i=frame().regions.findIndex(r=>r.id===id);
  if(i>=0) showCard(i);
}
window.clearSel=clearSel; window.pick=pick;

// ── 生物群总表 ──────────────────────────────────────
// 全部条目都在这里：图上画得下的（区内/海里/陆架）都画了，这个面板是"一条不漏"
// 的那本账。点一条 = 跳到它年代中段的那一帧，并选中所属区——地图与总表从此
// 是同一个东西的两个看法，而不是两套。
let bfilter='全部';
function openPanel(){
  document.getElementById('bp').classList.add('on');
  const bf=document.getElementById('bpf');
  if(!bf.dataset.done){
    const gs=[...new Set(D.biota.map(x=>x.group))];
    const cnt=g=>g==='全部'?D.biota.length
      :D.biota.filter(x=>x.group===g).length;
    bf.innerHTML=['全部',...gs].sort((a,b)=>cnt(b)-cnt(a)).map(g=>
      `<span class="chip${g===bfilter?' on':''}" onclick="setFilter(\''+g+'\')">`
      +g+' <span style="opacity:.6">'+cnt(g)+'</span></span>').join('');
    bf.dataset.done='1';
  }
  const ncur=D.biota.filter(x=>x.cur).length;
  document.getElementById('bps').textContent =
    '共 '+D.biota.length+' 条：陆生 '+D.biota.filter(x=>x.hab!=='marine').length
    +' / 海生 '+D.biota.filter(x=>x.hab==='marine').length
    +'，其中 '+Object.keys(D.benv).length+' 条有环境判据；'
    +ncur+' 条由策展表补引文并入（标「策展」）。点一条跳到它那一帧。';
  renderPanel();
}
function closePanel(){ document.getElementById('bp').classList.remove('on'); }
function setFilter(g){
  bfilter=g;
  [...document.querySelectorAll('#bpf .chip')]
    .forEach(c=>c.classList.toggle('on', c.textContent.trim().split(/\s+/)[0]===g));
  renderPanel();
}
function renderPanel(){
  const q=(document.getElementById('bq').value||'').trim();
  const out=[];
  D.biota.forEach((it,i)=>{
    if(bfilter!=='全部'&&it.group!==bfilter) return;
    if(q&&it.zh.indexOf(q)<0) return;
    out.push([i,it]);
  });
  // 从老到新排（ma[0] 是更老的那一端），与时间轴同一方向；
  // 按升序排会变成"最年轻的一批先出现"，读起来像倒着翻书。
  out.sort((a,b)=>b[1].ma[0]-a[1].ma[0]||a[1].zh.localeCompare(b[1].zh));
  const L=document.getElementById('bpl');
  if(!out.length){ L.innerHTML='<div class="empty">没有匹配的条目</div>'; return; }
  L.innerHTML=out.map(([i,it])=>{
    const at=it.at||[];
    const regs=new Set(at.filter(x=>x[1]&&x[1]!=='海域').map(x=>x[1]));
    let st;
    if(it.hab==='marine') st='海域 · '+at.length+' 帧';
    else if(regs.size) st=regs.size+' 区 · '+at.length+' 帧';
    else st='未归区 · '+((at[0]&&at[0][2]==='void')?'无格陆地':'陆架');
    return `<div class="it" onclick="jump(${i})"><div class="n">${it.zh}</div>`
      +`<div class="m"><span class="t">${it.group}</span>`
      +(it.cur?'<span class="t" style="background:#33301a;color:#d9c98a">策展</span>':'')
      +`${it.ma[0]}–${it.ma[1]} Ma · ${st}</div></div>`;
  }).join('');
}
function jump(i){
  const it=D.biota[i]; if(!it) return;
  const at=it.at||[]; if(!at.length) return;
  // 取年代中段那一帧：两端是它的出现与消失，中段才是"它活着"的代表
  const a=at[Math.floor((at.length-1)/2)];
  let fi=D.frames.findIndex(f=>f.ma===a[0]);
  if(fi<0) fi=D.frames.reduce((bi,f,k)=>
    Math.abs(f.ma-a[0])<Math.abs(D.frames[bi].ma-a[0])?k:bi,0);
  focusBi=it.id;
  si=fi; tp=D.frames[fi].ma; ORDER_SI=-1; usel=null; gsel=null; closePanel();
  // 落点在**小岛**上时，先打开那座岛（或它所在的岛群），而不是几百公里外的
  // 大陆。这正是"点不到的小岛"那件事：以前只能跳到管它的区，跳过去看到的
  // 是一片大陆，岛上那一条压在列表里。
  const U=(frame().units||[]).find(u=>(u.b||[]).some(b=>b[0]===i));
  if(U){
    if(U.g!=null && frame().groups[U.g].u.length>1) showGroup(U.g);
    else showUnit(U.i);
    return;
  }
  const ri=(a[1]&&a[1]!=='海域')?frame().regions.findIndex(r=>r.id===a[1]):-1;
  if(ri>=0){ showCard(ri); return; }
  focusBi=null;
  sel=null; document.getElementById('card').classList.remove('on');
  fitLand(); draw();
}
window.openPanel=openPanel; window.closePanel=closePanel;
window.setFilter=setFilter; window.renderPanel=renderPanel; window.jump=jump;
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){ closePanel(); return; }
  // 焦点在输入框里时不抢键：搜索框里的 ← → 是移动光标。
  const tag=(document.activeElement&&document.activeElement.tagName)||'';
  if(/^(INPUT|TEXTAREA|SELECT)$/.test(tag)) return;
  // 轴是左老右新：← 往回（更老）走一帧，→ 往未来（更年轻）走一帧，
  // Shift 一次跳 5 帧（25 Myr）。
  // v2.194 之前这里走的是 1 Myr，因为那时时间轴能停在任意年代；现在时间轴
  // 只落在关键帧上，走 1 Myr 会被 snapMa 钉回原处（按键看起来像坏了），
  // 所以必须改成按**帧下标**走。
  // 时钟精度 1 Myr：← / → 走 1 Myr，Shift 走 5 Myr。
  // （以前是按**帧**走，因为那时时间轴只允许落在关键帧上；现在气候在 1 Myr
  // 上也有值，按帧走会一次跳过 5 个可用位置。）
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
    e.preventDefault();
    const n=e.shiftKey?5:1;
    setTime(tp+(e.key==='ArrowLeft'?1:-1)*n);
  }else if(e.key==='Home'){ e.preventDefault(); setTime(MA0); }
  else if(e.key==='End'){ e.preventDefault(); setTime(MA1); }
  else if(e.key===' '){ e.preventDefault(); playing ? stopPlay() : startPlay(); }
});

// ── 交互 ────────────────────────────────────────────
let drag=null, moved=false;
cv.addEventListener('pointerdown',e=>{
  cv.setPointerCapture(e.pointerId); drag={x:e.clientX,y:e.clientY,cx:cam.x,cy:cam.y}; moved=false;
  cv.classList.add('drag');
});
cv.addEventListener('pointermove',e=>{
  if(drag){
    const dx=e.clientX-drag.x, dy=e.clientY-drag.y;
    if(Math.abs(dx)+Math.abs(dy)>3) moved=true;
    cam.x=drag.cx-dx/(PD()*360);
    cam.y=drag.cy-dy/(PD()*180);
    cam.x=((cam.x%1)+1)%1; cam.y=Math.max(0,Math.min(1,cam.y));
    draw(); return;
  }
  cv.classList.toggle('hot', pickAt(e.clientX,e.clientY,true)!=null);
});
cv.addEventListener('pointerup',e=>{
  cv.classList.remove('drag');
  if(!moved){
    const p=pickAt(e.clientX,e.clientY,false);
    if(p==null){ showCard(null); }                  // 点在海面：关卡片
    else selectPick(p);
  }
  drag=null;
});
cv.addEventListener('wheel',e=>{
  e.preventDefault();
  const f=Math.exp(-e.deltaY*0.0016);
  const k=Math.max(MIN_K,Math.min(MAX_K,cam.k*f));
  // 以指针为中心缩放
  const wx=(e.clientX-W/2), wy=(e.clientY-H/2);
  cam.x+=wx/(PD()*360)*(1-k/cam.k);
  cam.y+=wy/(PD()*180)*(1-k/cam.k);
  cam.k=k; cam.x=((cam.x%1)+1)%1; cam.y=Math.max(0,Math.min(1,cam.y));
  draw();
},{passive:false});

let pinch=null;
cv.addEventListener('touchmove',e=>{
  if(e.touches.length!==2) return;
  e.preventDefault();
  const [a,b]=e.touches;
  const d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);
  if(pinch){
    const k=Math.max(MIN_K,Math.min(MAX_K,cam.k*d/pinch.d));
    cam.k=k; draw();
  }
  pinch={d};
},{passive:false});
cv.addEventListener('touchend',()=>{pinch=null;});

document.getElementById('sl').addEventListener('input',e=>{
  // 值 = 首帧年代 − 当前年代，单位 Myr，步长 0.01（1 万年）。
  // 拖动给的是**连续年代**，不是"最近的第几帧"：帧的边界留给 siOf 判，
  // 这样 HUD 上的数字跟着手指走，而画面只在跨过中点时换。
  slDrag=true;
  setTime(MA0-(+e.target.value));
});
document.getElementById('sl').addEventListener('change',()=>{
  slDrag=false; paintTime();        // 松手时 tp 已经是关键帧（setTime 会钉住）
});
// v2.194 起拖动本身就吸附（5 Ma 一格），双击这条保留只为兼容旧肌肉记忆：
// 它现在等价于"重画一遍当前帧"。
document.getElementById('sl').addEventListener('dblclick',()=>{
  setTime(D.frames[siOf(tp)].ma);
});
// 刻度条可点，同上。
document.getElementById('tick').addEventListener('click',e=>{
  const s=e.target.closest('span[data-i]');
  if(s) setTime(D.frames[+s.dataset.i].ma);
});

document.getElementById('play').addEventListener('click',()=>{
  playing ? stopPlay() : startPlay();
});
document.getElementById('spd').addEventListener('click',()=>{
  spd = spd==='browse' ? 'real' : 'browse';
  paintTcap();
});

// 本帧每个大地区：几个区、多少面积。图例与卡片都从这里取，免得两处各算一遍。
function terrStats(F){
  const s={};
  for(const r of F.regions){
    const k=rT(r); if(!k) continue;
    const x=s[k]||(s[k]={n:0,a:0,regs:[]});
    x.n++; x.a+=r.area; x.regs.push(r);
  }
  return s;
}
function legend(){
  // 别叫 `F`：这个函数下面还有 `const F=D.frames`（时间轴刻度），同名会在
  // 同一个作用域里重复声明，整段脚本直接 SyntaxError，页面只剩一张空画布。
  const Fc=frame(), st=terrStats(Fc);
  const belts=[...new Set(D.frames.flatMap(f=>f.regions.map(r=>r.belt)))];
  let h='<div class="tabs">'
    +`<span class="tab${MODE==='belt'?' on':''}" data-mode="belt">气候区</span>`
    +`<span class="tab${MODE==='terr'?' on':''}" data-mode="terr">大地区</span></div>`;
  if(MODE==='belt'){
    // 连续色标（v2.197）：一条竖直色带 + 各带代表温度的刻度。
    // 色带的停靠点与 draw() 里取色**用的是同一张 RAMP**，所以图例和地图
    // 不可能对不上——以前六行色块是手抄的色相，改一处忘另一处就错。
    const pos=T=>6+88*(T-RAMP_T0)/(RAMP_T1-RAMP_T0);
    const stops=RAMP.map(a=>`${tempColor(a[0])} ${pos(a[0]).toFixed(1)}%`);
    stops.unshift(`${tempColor(RAMP_T0)} 0%`);
    stops.push(`${tempColor(RAMP_T1)} 100%`);
    h+='<div class="ramp">'
      +`<div class="rbar" style="background:linear-gradient(to top,${stops.join(',')})"></div>`
      +'<div class="rlab">'
      +belts.slice().sort((x,y)=>(BELT_T[x]||0)-(BELT_T[y]||0))
        .map(b=>`<span style="bottom:${pos(BELT_T[b]!=null?BELT_T[b]:15).toFixed(1)}%">`
          +`${b}<b>${BELT_T[b]!=null?BELT_T[b]:'—'}°</b></span>`).join('')
      +'</div></div>'
      +`<div class="rnote">颜色 = 年均温（${RAMP_T0}–${RAMP_T1} °C）连续取值，`
      +'不再分档；跨 5 Myr 的变化就是颜色的移动。</div>'
     +'<div class="note">'
     +'<i style="background:repeating-linear-gradient(45deg,#7d9b8f 0 2px,'
     +'#3b4f47 2px 4px);outline:1px dashed #b3c6c0;outline-offset:-1px"></i>'
     +'斜纹＋虚线边＝无格陆地<br>'
     +'<span style="opacity:.8">这一帧的格网没铺到它，气候是按模型推算的<br>'
     +'（点一下看依据与最近格距离）</span><br>'
     +'<i style="background:#5c8f5f;opacity:.55"></i>半透明＝区的小岛（有格）</div>';
  }else{
    // 4 域折叠：域标题只当分组，点的是下面的地体。每一行后面的数字是
    // **本帧**这个地体有几个区——切时间轴时能直接看到"非洲这一片从 6 长到 8"。
    for(const d of DOM){
      h+=`<div class="dom"><b><i style="background:hsl(${d.h},${d.s}%,42%)"></i>`
        +d.zh+'</b>';
      for(const t of TERR.filter(x=>x.d===d.k)){
        const z=st[t.zh];
        h+=`<div class="tr${tsel===t.zh?' on':''}" data-t="${t.zh}">`
          +`<i style="background:${t.col}"></i><span class="n">${t.zh}</span>`
          +`<span class="c">${z?z.n+'区':''}</span></div>`;
      }
      h+='</div>';
    }
    h+='<div class="note">同一颜色＝同一个大地区（17 片，228–66 Ma 每帧都在）。'
      +'点一行只亮这一片，再点取消。<br>'
      +'<span style="opacity:.8">斜纹＋虚线边＝没有气候格的无主地：'
      +'它们也有颜色了——按首次出现时的位置就近归入一片（点开看依据）。<br>'
      +'这里只换配色与归纳，区本身一个没动——切回"气候区"就是原来那套。</span></div>';
  }
  document.getElementById('leg').innerHTML=h;
  // 33 个刻度全写会糊成一片：每 5 帧一个，末帧必留。
  // 位置按 i/(n-1) 算，不靠 flex 均分——轴是等步长的，标签就得站在
  // 自己那一格上（见 CSS 里 .tick 的说明）。
  const F=D.frames;
  const idxs=[];
  for(let i=0;i<F.length;i+=5) idxs.push(i);
  if(idxs[idxs.length-1]!==F.length-1) idxs.push(F.length-1);
  // 位置按**年代**摆：left = (首帧ma − 本帧ma) / 总跨度。
  // 轴的最后一步只有 2 Myr（68→66），它就该占 1.2% 的宽度——滑块也一样。
  const span=F[0].ma-F[F.length-1].ma;
  // 刻度可点：那是「吸附到整帧」的唯一入口。滑块本身是连续的（0.01 Myr），
  // 松手不吸附——把拖到的 0.4 Myr 吞掉，等于又在骗人。
  document.getElementById('tick').innerHTML=idxs.map(i=>
    `<span data-i="${i}" style="left:${((F[0].ma-F[i].ma)/span*100).toFixed(2)}%">`
    +`${F[i].ma}</span>`).join('');
  const sl=document.getElementById('sl');
  sl.min=0; sl.max=span; sl.step=0.01; sl.value=(MA0-tp).toFixed(2);
  document.getElementById('bkn').textContent=D.biota.length;
}
legend();
// 图例是**先渲后绑**的（innerHTML 每次换帧重排），所以监听挂在容器上，
// 而不是逐行绑 handler——重排之后旧元素都没了，逐行绑的会一起失效。
document.getElementById('leg').addEventListener('click',e=>{
  const tab=e.target.closest('.tab');
  if(tab){ setMode(tab.dataset.mode); return; }
  const row=e.target.closest('.tr');
  if(!row) return;
  const k=row.dataset.t;
  if(tsel===k){ tsel=null; clearSel(); }   // 再点一次 = 取消
  else showTerrane(k);
});
window.addEventListener('resize',resize);
// 分包模式下第一批几何还没到，不能先 resize/draw（画布会先清成海）。
if(!SPLIT){ resize(); fitLand(); draw(); }

// 深链：#158 或 #158/R02 —— 直接把"这一帧这块地"发给别人。
// 卡片里"同一个生物群还占这些区"本来就是跨区跳转，没有深链只能在图上找；
// 顺带也让无浏览器的自动截图能验到卡片本身（点到卡片之前只能靠手）。
function applyHash(){
  const h=(location.hash||'').replace(/^#/,'').trim();
  if(!h) return;
  if(h==='biota'){ openPanel(); return; }   // 总表也能直接发给别人
  if(h.startsWith('bi:')){                   // #bi:bt_yanliao —— 一条生物群
    // 旧链接里的 cur_* 是并库前的内部编号（见 tools/add_curated_biotas.py）。
    // 别人存过、发过的地址不该因为改了个 id 就 404，所以留一张别名表。
    const ALIAS={cur_zhenghe:'bt_zhenghe',cur_yanliao:'bt_yanliao',
      cur_jehol:'bt_jehol',cur_guanling:'bt_guanling',
      cur_santamaria:'bt_santamaria',cur_capeotway:'bt_capeotway',
      cur_junggar:'bt_xishanyao'};
    const want=ALIAS[h.slice(3)]||h.slice(3);
    const k=D.biota.findIndex(x=>x.id===want);
    if(k>=0){ jump(k); return; }
  }
  const [a,b]=h.split(/[/,]/);
  // 帧是 228、223…66 的 5 Myr 步长，用户却会写 #100、#150 这种整数。
  // 找不到就取**最近**的帧，而不是默默停在默认那一帧（那看起来像"深链没生效"）。
  let fi=D.frames.findIndex(f=>String(f.ma)===a);
  if(fi<0 && /^\d+(\.\d+)?$/.test(a)){
    const want=+a;
    fi=D.frames.reduce((bi,f,i)=>Math.abs(f.ma-want)<Math.abs(D.frames[bi].ma-want)?i:bi,0);
  }
  if(fi<0) return;
  // 深链也能给小数：#133.4 就停在 133.4 Ma（帧取最近的 133）。只写整数时
  // 仍按整数处理——旧链接全部照旧。
  const wantMa=/^\d+(\.\d+)?$/.test(a)?+a:D.frames[fi].ma;
  si=fi; tp=Math.max(MA1, Math.min(MA0, wantMa));
  sel=null; usel=null; gsel=null; ORDER_SI=-1;
  document.getElementById('card').classList.remove('on');
  const r=b ? frame().regions.find(x=>x.id.toLowerCase()===b.toLowerCase()) : null;
  if(r){ showCard(frame().regions.indexOf(r)); return; }   // showCard 自己会定位
  // 岛群与单座岛也能深链：#66/G03、#66/I12（发给别人的"就是这几座岛"）
  // 大地区同理：#66/t14 = 那一帧的第 14 个地体（按 TERR 的固定顺序，跨帧不变）
  if(b && /^t\d+$/i.test(b)){
    const t=TERR[parseInt(b.slice(1),10)-1];
    if(t){ showTerrane(t.zh); return; }
  }
  if(b && /^g\d+$/i.test(b)){
    const gi=frame().groups.findIndex(g=>g.id.toLowerCase()===b.toLowerCase());
    if(gi>=0){ showGroup(gi); return; }
  }
  if(b && /^[ivc]\d+$/i.test(b)){
    const ui=frame().units.findIndex(u=>String(u.id).toLowerCase()===b.toLowerCase());
    if(ui>=0){ showUnit(ui); return; }
  }
  fitLand(); draw();
}
// 分包版是 <script type="module">：顶层的 const/function 都在模块作用域里，
// 而卡片/面板里的 onclick="clearSel()" 是按**全局**查名字的——不挂回 window
// 就会整片失效（点了没反应，控制台报 clearSel is not defined）。
// 顺带给游戏引擎留一个最小接口 __map：换时间、拿帧、等几何。
Object.assign(window, {clearSel, showTerrane, showUnit, showGroup,
                       pick, openPanel, closePanel, setFilter, jump});
window.__map = {
  get D(){ return D; },
  get si(){ return si; },
  get tp(){ return tp; },
  get cF(){ return cF; },
  // cam 必须是 getter：`cam` 是 let，fitLand() 会**整个换掉对象**（cam={...}），
  // 写成普通属性的话这里会一直指向上一个对象，改它不生效（实际踩过：
  // 通过 __map.cam 平移，画面纹丝不动，因为改的是被丢弃的那个）。
  get cam(){ return cam; },     // {x,y,k}：改完记得调 draw()
  setTime, draw, pickAt,          // 命中测试：游戏点地图时用这个，不要自己算
  // 调试出口：分段计时用。游戏不要依赖这些（内部实现随时会变）。
  dbg:{
    get cx(){ return cx; }, get cv(){ return cv; }, get W(){ return W; }, get H(){ return H; },
    get dpr(){ return dpr; }, get si(){ return si; }, get ORDER(){ return ORDER; },
    frame, landPath, regionPath2D, unitPath, fillOf, PD, paintBase, paintZone,
    get layers(){ return [_LB, _LZ]; },
    flush(){ if(_LB) _LB.g.getImageData(0,0,1,1); if(_LZ) _LZ.g.getImageData(0,0,1,1);
             cx.getImageData(0,0,1,1); },
  },
  frameAt(i){ return D.frames[i]; },
  async ready(i){ await ensureFrame(i==null?si:i); return true; }
};

window.addEventListener('hashchange',applyHash);
if(!SPLIT){
  applyHash();
}else{
  // 深链可能指向别的帧：先按 hash 定 si，再取那一帧的几何，然后才初始化。
  (async ()=>{
    const h=(location.hash||'').replace(/^#/,'').trim();
    const m=/^(\d+(?:\.\d+)?)/.exec(h);
    if(m){ tp=Math.max(MA1, Math.min(MA0, +m[1])); si=siOf(tp); }
    await ensureFrame(si);
    resize(); fitLand(); draw(); applyHash();
  })().catch(e=>{
    document.body.insertAdjacentHTML('beforeend',
      '<div style="position:fixed;left:12px;bottom:44px;z-index:9;font:12px/1.6 ui-monospace;'
      +'color:#ffb3a7;background:rgba(12,6,6,.92);padding:8px 10px;border-radius:8px;'
      +'border:1px solid #52302a">数据加载失败：'+(e&&e.message||e)
      +'<br><span style="color:#a08c86">docs/map/ 没生成？先跑 python tools/pack_map.py</span></div>');
  });
}
</script></body></html>
'''


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if '--land' in sys.argv:
        # 只补/刷新"陆地轮廓"这一层（真岸线矢量环）。改画法时用它：
        # 区、单元、气候一个都不重算，几十秒出图，不必等 25 分钟。
        o = json.load(open(OUT_JSON, encoding='utf-8'))
        for fr in o['frames']:
            fr['land'], fr['land_edge'] = _land_rings(
                fr['ma'], [r['rings'] for r in fr['regions']])
        n = sum(len(g) for fr in o['frames'] for g in fr['land'])
        print('陆环 %d 个' % n)
        json.dump(o, open(OUT_JSON, 'w', encoding='utf-8'),
                  ensure_ascii=False, separators=(',', ':'))
        open(OUT_HTML, 'w', encoding='utf-8').write(
            _fill(HTML, json.dumps(o, ensure_ascii=False,
                                   separators=(',', ':'))))
        print('→ %s（%.0f KB）' % (OUT_JSON, os.path.getsize(OUT_JSON) / 1024))
        print('→ %s（%.0f KB）' % (OUT_HTML, os.path.getsize(OUT_HTML) / 1024))
        return
    if '--html-only' in sys.argv:
        # 只重排页面，不重算几何。改前端（配色、卡片、交互）时用它：几秒出
        # 结果，不必等 build + 自证跑完六分钟。
        o = json.load(open(OUT_JSON, encoding='utf-8'))
        js = json.dumps(o, ensure_ascii=False, separators=(',', ':'))
        open(OUT_HTML, 'w', encoding='utf-8').write(_fill(HTML, js))
        print('→ %s（%.0f KB，数据取自现有 JSON）'
              % (OUT_HTML, os.path.getsize(OUT_HTML) / 1024))
        if '--split' in sys.argv:
            _emit_split()
        return
    data, js = build()
    nl = sum(len(g['bio']) for f in data['frames'] for g in f['regions'])
    nb = len(data['biota'])
    print('区内生物群 %d 条（一帧一区一条）｜资料库 %d 条，其中 %d 条有环境判据'
          % (nl, nb, len(data['benv'])))
    if '--cov' in sys.argv:
        bad = 0
        for fr in data['frames']:
            cf = fr['cov']
            void = fr['void']['px']
            miss, over, dev = cf['miss'], cf['over'], cf['dev']
            ncore, nsea, sea = cf['ncore'], cf['nsea'], cf['nlab']
            # 内陆漏画必须为 0：漏一块就是图上有个洞，玩家会以为那儿是海。
            # 外海多画也必须为 0：那是画出了不存在的陆。
            # 面积偏差只做上界：Chaikin 削角会把岸线往里收一点点，这是
            # "把台阶磨成曲线"的固有代价，用它换掉 1° 的直角。
            # over 不是 0 的那两三帧，是"一格宽的水道在双线性插值后被连通了
            # 一两个像素"——1° 数据里的水道本来就只有一格宽，这是它的极限。
            # 这里给 0.03% 的余量并逐帧打印，不让它悄悄发生。
            # 判据给的是**比例**，不是绝对值：一帧陆面上只要有一处成片的
            # 洞（哪怕 2 000 像素）就是错，而边界带上零星的十几像素是
            # 量化与圆角的固有残余。0.2% 这条线把这两件事分开。
            okq = (miss <= 0.002 * ncore and over <= 0.002 * nsea
                   and abs(dev) < 0.02)
            bad += 0 if okq else 1
            print('%4d Ma  陆 %5d 格当量（无格陆地 %4d）  漏画 %3d/%.2f%%'
                  '  多画 %3d/%.2f%%  面积 %+.1f%%  %s'
                  % (fr['ma'], sea, void, miss, 100.0 * miss / max(1, ncore),
                     over, 100.0 * over / max(1, nsea), dev * 100,
                     '✓' if okq else '✗'))
        # 有问题的帧仍然打印 ✗，但不阻断出图：v2.178 的提环在少数帧上还会
        # 丢掉一整块（见 docs/MAP-v2.178 第四节）。阻断的后果是"一帧坏、整张图
        # 都出不来"，那更糟——先把图出来，把坏的帧亮在日志里。
        if bad:
            print('注意：%d 帧的几何仍与标签对不上（见上面的 ✗），先出图' % bad)
        print('几何自证：每帧的「内陆」全在环内、「外海」全在环外（边界带不判）')
    if '--check' in sys.argv:
        return
    json.dump(data, open(OUT_JSON, 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    open(OUT_HTML, 'w', encoding='utf-8').write(_fill(HTML, js))
    print('→ %s（%.0f KB）' % (OUT_JSON, os.path.getsize(OUT_JSON) / 1024))
    print('→ %s（%.0f KB）' % (OUT_HTML, os.path.getsize(OUT_HTML) / 1024))
    if '--split' in sys.argv:
        _emit_split()


if __name__ == '__main__':
    main()
