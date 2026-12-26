# -*- coding: utf-8 -*-
"""浅海补水面：把「文献说是海、我们画成陆」的地方补成水。

背景
────
v2.154 的生物群产地判据查出 16 组「海生化石落在陆上」，全部是
**海生画成陆**，且扎堆在四个区（特提斯西段、俄罗斯台地、北极陆架、
威德尔—东非）。这不是一个 bug，是两条数据链的结构性偏差：

  · 岸线是 PALEOMAP 的「现代 0 m 线旋转」，**不含陆表海**，
    在特提斯这种被两块大陆夹住的窄洋里，粗多边形会把洋面盖成陆；
  · PaleoDEM 的陆表海以 0~−200 m 判，可它在俄罗斯台地、阿纳巴尔、
    坦达古鲁给的是 +80~+520 m 的低地——**高程模型没把那里的陆表海画出来**。

两种偏差要用两种办法，混着用一个参数解决不了（试过：全球抬高水位
H=80 m 能救 5 个点，但把南极汉森组、西班牙蒙特塞克一起淹了）。

办法一：挖（carve）
──────────────────
**岸线判陆、DEM 判深海（z ≤ −200 m）且周围也深**的格，按海处理。
依据是「两个 PALEOMAP 产品打架时信深海」：深海是不会错的信号
（−3000 m 的格不可能是陆地），而岸线在窄洋里确实会糊成一片。
单格毛刺（8 邻域里深水格 < 5 个）不挖，避免在大陆内部啃出小洞。
极区（|lat| > 72）不挖：那里的 DEM 不可靠，且 v2.145 的极冠环是从
原始多边形重建的，不该被这里再改一遍。

办法二：补片（patch）
────────────────────
文献明确记载的陆表海，用**现代坐标的矩形窗口 + 时间窗**定义，
每帧把窗口内的 1° 采样点按 `mapcoord.to_map()` 转到地图坐标，
逐格落水。这样补片会跟着板块走，不是钉在屏幕上的色块。

只淹 z ≤ PATCH_ZMAX（200 m）的格：文献说的是「海侵到了这个台地」，
台地上的高地当时仍是岛——**文献给范围，DEM 给哪块低得够进水**。

每条补片都带出处，写进 `data/shelf_fix_v1.json` 的 `patches` 字段。

产物
────
  data/seaway_v3.json    v2 的副本，补片格改成 1（浅海）；挖掉的格保持 0
  data/shelf_fix_v1.json 挖的格（按行游程）+ 补片清单与落格数

用法：python tools/build_shelf.py [--probe]
"""

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import build_seaway as B      # noqa: E402
import coastmask as C         # noqa: E402
import mapcoord as MC         # noqa: E402

SRC = os.path.join(ROOT, 'data', 'seaway_v2.json')
CAPS = os.path.join(ROOT, 'data', 'caps_v2.json')
OUT = os.path.join(ROOT, 'data', 'seaway_v3.json')
FIX = os.path.join(ROOT, 'data', 'shelf_fix_v1.json')

H, W = 181, 360

# 挖：阈值
CARVE_DEEP = -200.0     # DEM 判深海的界线（与 pack_seaway.SHALLOW 一致）
CARVE_NBR = 8           # 8 邻域**全部**是深海才算「成片」
CARVE_LAT = 72.0        # 极区不挖

# 补片：只淹低地
PATCH_ZMAX = 200.0

# 极冠环：环内 DEM 陆地占比低于这个数，就当成「围着极区洋的岸线」而不是
# 「盖住极点的陆」。228 Ma 的北极环内部只有 4% 是 DEM 陆地——它是
# 北冰洋的岸线，可 v2.145 一律按陆地填，于是在 228–198 Ma 的图上
# 出现一条横贯图顶的绿色长条。
CAP_LAND_MIN = 0.30

# ── 文献补片表 ──────────────────────────────────────────────────
# box = (lon0, lon1, lat0, lat1)，**现代坐标**；win = (老, 新) Ma。
# 每条都给「为什么是海」和出处；落格数在主程序里统计。
PATCHES = [
    dict(id='ru_platform', zh='俄罗斯台地海（中—晚侏罗）',
         box=(30.0, 62.0, 44.0, 60.0), win=(190, 145),
         why='早—晚侏罗的俄罗斯台地海侵（托阿尔期起，巴通—伏尔加期最大）：'
             '从佩乔拉经莫斯科凹陷到里海，菊石与箭石是北方区分子，'
             '说明它与北极海连通、不是内陆湖',
         src='Zakharov et al. 2003；Golonka 2007, Palaeogeogr Palaeoclimatol '
             'Palaeoecol 252:2；库内 bt_boreal_ammonite / bt_belemnite'),
    dict(id='german_basin', zh='日耳曼盆地（早—晚侏罗陆表海）',
         box=(4.0, 13.0, 45.0, 53.0), win=(200, 145),
         why='早侏罗 Posidonienschiefer 的缺氧泥岩 + 鱼龙，晚侏罗索伦霍芬/'
             '努斯普林根的潟湖—海绵礁：这一带长期是浅海台地，'
             '陆地只是台地之间的岛',
         src='Röhl et al. 2001；Barthel et al. 1990；Ziegler 1990, '
             'Palaeogeogr Palaeoclimatol Palaeoecol 79:1'),
    dict(id='anabar_shelf', zh='阿纳巴尔—勒拿陆架（侏罗纪）',
         box=(100.0, 135.0, 68.0, 77.0), win=(205, 145), zmax=600.0,
         why='阿纳巴尔与勒拿河下游的侏罗系是海相（菊石、双壳、箭石），'
             '说明西伯利亚北缘当时是陆架浅海，不是高地。'
             'PaleoDEM 在这一带给 360–640 m，比别处高一个量级，'
             '所以这一片把高程上限放到 600 m——**只对这一片放**，'
             '否则西西伯利亚与泰米尔会被一起淹掉',
         src='Nikitenko et al. 2013；Zakharov et al. 2003；库内 bt_anabar'),
    dict(id='ob_sea', zh='鄂毕海（西西伯利亚海南段）',
         box=(60.0, 90.0, 55.0, 70.0), win=(200, 90), zmax=250.0,
         why='西西伯利亚海在侏罗—白垩纪反复灌入，南端沿鄂毕凹陷到 55–60°N，'
             '经鄂毕湾与北冰洋连通；巴热诺夫组（厚 20–50 m、TOC 5–15%）'
             '就是这套海的深水缺氧相。PaleoDEM 只给 40–160 m 低地，没画成海',
         src='Kontorovich et al. 1997；Zakharov et al. 2003；'
             'Golonka 2007, Palaeogeogr Palaeoclimatol Palaeoecol 252:2；'
             '库内 oc_west_siberian / lf_bazhenov'),
    dict(id='eromanga_sea', zh='埃罗曼加海（澳中内陆海）',
         box=(135.0, 150.0, -30.0, -20.0), win=(130, 95), zmax=300.0,
         why='130–100 Ma 澳大利亚中东部被一条南北向浅海覆盖（占大陆约 1/3），'
             '有海相化石与海绿石，100 Ma 后退去；温顿组就叠在这套海相层之上',
         src='Frakes et al. 1987；Bryan et al. 2012, Earth-Sci Rev 114:180；'
             '库内 oc_eromanga / lf_winton'),
    dict(id='trans_sahara', zh='跨撒哈拉海道',
         box=(0.0, 18.0, 13.0, 21.0), win=(100, 66), zmax=450.0,
         why='晚白垩世海水从特提斯南下穿过撒哈拉，经伊乌莱姆登盆地到乍得，'
             '把西非与中非分开；尼日尔有一整套海相化石（含鱼类与海生爬行类）。'
             'PaleoDEM 在这一带给 360–800 m 高地',
         src='Reyment & Dingle 1987；Sereno et al. 1996；'
             '库内 sw_trans_sahara'),
    dict(id='khatanga_trough', zh='哈坦加海槽（泰米尔南缘）',
         box=(95.0, 120.0, 69.0, 77.0), win=(228, 145), zmax=600.0,
         why='哈坦加湾—诺尔德维克一带的侏罗系是海相（北方区菊石、双壳），'
             '说明这条海槽在侏罗纪反复张开，把北方海与北冰洋连起来；'
             '它一闭，西伯利亚北缘就变成陆。'
             'PaleoDEM 在这一带（真极移转后落在 78–82°N）给 440–560 m，'
             '同样把上限放到 600 m——极区的高程本来就不可靠',
         src='Zakharov et al. 2003；Nikitenko et al. 2013；'
             '库内 oc_west_siberian / bt_anabar'),
    dict(id='tendaguru_lagoon', zh='坦达古鲁潟湖（晚侏罗）',
         box=(38.0, 41.5, -12.0, -8.0), win=(155, 145),
         why='坦达古鲁骨床夹在海相层之间（腹足、双壳、菊石），'
             '沉积环境是潮坪—潟湖边缘，不是内陆高地',
         src='Aberhan et al. 2002, Palaeogeogr Palaeoclimatol Palaeoecol '
             '185:1；Bussert et al. 2009'),
    # ── 北美西部内陆（2026-11-15 补）────────────────────────────────
    # `check_seaways_vs_lit` 在 168 Ma 报「桑丹斯海 ref 周围 5° 全是陆」。
    # 查文献：中—晚侏罗北美西部内陆有**五期**海侵（Gypsum Spring →
    # early Sundance → Pine Butte → late Sundance → Windy Hill），
    # 从阿林期断续到末牛津期，最盛时自犹他南到不列颠哥伦比亚约 2 000 km，
    # 末牛津（约 157 Ma）退尽、上覆莫里森组陆相。168 Ma 正落在
    # early Sundance / Pine Butte 之间，PaleoDEM 那两帧没画出来。
    dict(id='sundance', zh='桑丹斯海（北美西部内陆，中—晚侏罗）',
         box=(-113.0, -104.0, 37.0, 50.0), win=(176, 156), zmax=200.0,
         why='五期海侵的阿林—末牛津期：海水自北极经加拿大西部的海槽南侵，'
             '在怀俄明—蒙大拿—犹他一带形成浅海；最盛时约 2 000 km 长，'
             '末牛津期退尽并被莫里森组陆相覆盖',
         src='Imlay 1980; USGS Bull. 1917-J（Powder River Basin, Jurassic '
             'depositional history）; Kocurek & Dott 1983; 库内 sw_sundance'),
]


def decode(fr, n):
    b = bytearray(n)
    p = 0
    for i in range(0, len(fr), 2):
        b[p:p + fr[i + 1]] = bytes([fr[i]]) * fr[i + 1]
        p += fr[i + 1]
    return np.frombuffer(bytes(b), dtype=np.uint8).reshape(H, W).copy()


def encode(a):
    out = []
    flat = a.ravel()
    prev = int(flat[0])
    n = 1
    for v in flat[1:]:
        v = int(v)
        if v == prev:
            n += 1
        else:
            out.append(prev)
            out.append(n)
            prev = v
            n = 1
    out.append(prev)
    out.append(n)
    return out


def dem(ma):
    g = B.load_frame(int(round(ma / 5.0) * 5))
    if g is None:
        return None
    return np.array([[(-9999.0 if v is None else float(v)) for v in row]
                     for row in g], dtype=float)


_ZM = None


def dem_m16(ma):
    """**搬移后**的高程（米），坐标系与 `coastmask.land_mask` 一致。

    为什么不能用 `dem()`：`dem()` 是 Scotese 原生栅格，位置是 PALEOMAP 的
    古位置；而岸线（`coastmask`）与区表已经是 Matthews2016 + ΔR + 真极移的
    位置。两者差 5–19°，拿原生 DEM 去和搬家后的岸线求交，等于在图纸上
    错位地挖——93 Ma 北美西部那条「海」就是这么来的。
    """
    global _ZM
    if _ZM is None:
        p = os.path.join(ROOT, 'data', 'seaway_m16_z.json')
        if not os.path.exists(p):
            raise SystemExit('缺 %s：先跑 tools/build_dem_m16.py' % p)
        _ZM = json.load(open(p, encoding='utf-8'))['frames']
    k = str(int(round(ma / 5.0) * 5))
    if k not in _ZM:
        k = min(_ZM, key=lambda x: abs(int(x) - ma))
    fr = _ZM[k]
    b = np.zeros(W * H, dtype=np.int32)
    p = 0
    for i in range(0, len(fr), 2):
        b[p:p + fr[i + 1]] = int(fr[i])
        p += fr[i + 1]
    return b.reshape(H, W)


def deep_mask(d):
    """深海 + 8 邻域里至少 CARVE_NBR 个也是深海（输入是布尔掩膜）。

    门槛取 8（全邻域都深）是为了**去斑**：陆架边缘的深水格是零散的，
    挖出来是一地小黑洞。全邻域都深的那一块才是真正的深水盆地。
    """
    cnt = np.zeros_like(d, dtype=np.int16)
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            cnt += np.roll(np.roll(d, dr, axis=0), dc, axis=1).astype(np.int16)
    return d & (cnt >= CARVE_NBR)


def runs(mask):
    """把布尔格转成 [(lat, lon0, lon1), …]，同一行相邻的合并。"""
    out = []
    for r in range(H):
        row = mask[r]
        if not row.any():
            continue
        c = 0
        while c < W:
            if not row[c]:
                c += 1
                continue
            c2 = c
            while c2 + 1 < W and row[c2 + 1]:
                c2 += 1
            out.append([90 - r, c - 180, c2 - 180 + 1])
            c = c2 + 1
    return out


def patch_cells(p, ma, z, zmax=None):
    """把补片窗口按现代坐标采样、逐点转到地图坐标，返回 (H, W) 布尔。"""
    m = np.zeros((H, W), dtype=bool)
    lo0, lo1, la0, la1 = p['box']
    lo = lo0
    while lo <= lo1 + 1e-9:
        la = la0
        while la <= la1 + 1e-9:
            q = MC.to_map(lo, la, float(ma))
            if q[0] is not None:
                r = int(round(90 - q[1]))
                c = int(round((q[0] + 180) % 360))
                if 0 <= r < H:
                    m[r, c] = True
            la += 1.0
        lo += 1.0
    return m & (z <= (zmax if zmax is not None else PATCH_ZMAX))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    probe = '--probe' in sys.argv
    sw = json.load(open(SRC, encoding='utf-8'))
    CAPSD = json.load(open(CAPS, encoding='utf-8'))['caps']
    times = sorted((int(k) for k in sw['frames']), reverse=True)

    carve_out, patch_out = {}, {}
    tot_c = tot_p = 0
    for ma in times:
        z = dem_m16(ma)              # 搬移后的高程，与岸线同一坐标系
        a = decode(sw['frames'][str(ma)], W * H)
        coast = C.land_mask(ma)
        lat = np.abs(np.arange(90, -91, -1, dtype=float))[:, None]

        carve = coast & deep_mask(a == 0) & (lat <= CARVE_LAT) & (a != 1)
        n_c = int(carve.sum())
        # 值 3 = 「挖开的水」：前端据此把陆地裁剪掉，判据据此判海。
        # 不用 0 是因为 0 与「本来就没有陆地」同义，判据分不开。
        a[carve] = 3

        # 极冠环：内部以深海为主的话，把环内挖成水
        n_cap = 0
        for cp in CAPSD.get(str(ma), []):
            mr = np.zeros((H, W), dtype=bool)
            C._fill_ring(mr, [(cp[k], cp[k + 1]) for k in range(0, len(cp), 2)])
            if not mr.any():
                continue
            landfrac = float((z[mr] > 0).mean())
            if landfrac < CAP_LAND_MIN:
                hole = mr & (~carve) & (a != 1)
                a[hole] = 3
                n_cap += int(hole.sum())
        n_c = n_c + n_cap

        n_p = 0
        for p in PATCHES:
            if not (p['win'][1] - 2 <= ma <= p['win'][0] + 2):
                continue
            m = patch_cells(p, ma, z, p.get('zmax')) & (a != 1)
            if m.any():
                a[m] = 1
                n_p += int(m.sum())
                patch_out.setdefault(str(ma), {})[p['id']] = int(m.sum())

        if n_c:
            carve_out[str(ma)] = runs(carve)
        tot_c += n_c
        tot_p += n_p
        if probe:
            print('%3d Ma  挖 %4d 格  补片 %4d 格  %s'
                  % (ma, n_c, n_p,
                     ' '.join('%s:%d' % kv for kv in
                              patch_out.get(str(ma), {}).items())))
        if not probe:
            sw['frames'][str(ma)] = encode(a)

    print('合计 挖 %d 格、补片 %d 格（%d 帧）' % (tot_c, tot_p, len(times)))
    if probe:
        return
    sw['_doc'] = sw['_doc'] + ' v3：已叠加浅海补水面（挖掉岸线盖住的深海、' \
                             '按文献补陆表海），见 shelf_fix_v1.json。'
    json.dump(sw, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False,
              separators=(',', ':'))
    json.dump({
        '_doc': '浅海补水面（seaway_v3 里值 3 = 挖开的水）。'
                'carve：岸线判陆但 DEM 判深海（8 邻域 ≥5 个也深）'
                '且 |lat|≤72 的格，按行游程存 [lat, lon0, lon1]。'
                'patches：文献补片，box 为现代坐标窗口，win 为时间窗，'
                '每帧按 mapcoord 转到地图坐标后只淹 z ≤ 200 m 的低地。',
        'carve': carve_out,
        'patches': PATCHES,
        'by_frame': patch_out,
        'params': dict(CARVE_DEEP=CARVE_DEEP, CARVE_NBR=CARVE_NBR,
                       CARVE_LAT=CARVE_LAT, PATCH_ZMAX=PATCH_ZMAX),
    }, open(FIX, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('→ %s（%.0f KB）\n→ %s'
          % (OUT, os.path.getsize(OUT) / 1024.0, FIX))


if __name__ == '__main__':
    main()
