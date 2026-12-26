# -*- coding: utf-8 -*-
"""把「文献里的现代坐标」换成「我们地图上的坐标」——三步旋转，一个都不能少。

为什么需要这个模块
------------------
地图上的岸线不是原始 PALEOMAP 岸线，它被搬过两次：

  ① **按板块**的 ΔR（v2.142）：东亚十一块 + 巽他三块被搬到古地磁位置上，
     228 Ma 时 ΔR ≈ 19°，约 2 100 km；
  ② **全局**的真极移 R_tpw（v2.143）：轴 0°N/11°E，最大 −4.5°；
  ③ 原始 PALEOMAP 旋转（`locate_evidence.paleo()` 做的就是这个）。

而证据点、文献 ref 里的古坐标只做了 ③。于是"拿文献点去查地图"时，
点在 PALEOMAP 的位置，图在搬过的位置——东亚差 2 000 km。
v2.148 之前 `check_map_vs_evidence` 与 `check_orogens_vs_lit` 都在犯这个错，
只是前者 53 条里东亚占少数，没显出来；后者 31 条造山带里东亚占一半，
一眼就炸（秦岭、索隆、松马全判"海"）。

用法：
    from mapcoord import to_map
    lon, lat = to_map(lon, lat, ma)      # 现代坐标 → 我们地图上的坐标
"""

import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import rotlib as RL               # noqa: E402
import locate_evidence as L       # noqa: E402

# v2.159：底图换 Matthews2016，这张表跟着换。
# 结构也变了：旧表是「每个板一个 ΔR」，新表是「只有东亚拼贴体一个 ΔR」——
# 因为 M16 的其它板块不再需要搬（这本来就是换模型的目的）。
import world_model as _W
_M16 = getattr(_W, 'BASE_MODEL', 'paleomap') != 'paleomap'
EA = os.path.join(ROOT, 'data',
                  'm16_rot_v1.json' if _M16 else 'ea_rot_v1.json')
_FR = None


def _frames():
    global _FR
    if _FR is None:
        d = json.load(open(EA, encoding='utf-8'))
        _FR = d['frames']
        _FR['_axis'] = d['tpw_axis_lonlat']
        _FR['_ea'] = set(d.get('ea_pids') or [])
        # 两种表结构：旧表每帧有 'dR'{pid: M}，新表只有 'dR_ea'
        _FR['_per_pid'] = any(isinstance(v, dict) and 'dR' in v
                              for v in _FR.values())
    return _FR


def frame_for(ma):
    fr = _frames()
    ks = [int(k) for k in fr if not k.startswith('_')]
    return fr[str(min(ks, key=lambda x: abs(x - ma)))]


def to_map(lon, lat, ma):
    """现代经纬度 → 地图坐标（依次做 PALEOMAP、ΔR、TPW）。"""
    plon, plat, pid, how = L.paleo(lon, lat, float(ma))
    if plon is None:
        return None, None, None
    fr = frame_for(ma)
    v = RL.vec(plon, plat)
    if _frames().get('_per_pid'):
        M = fr['dR'].get(str(pid))
        if M is not None:
            v = np.array(M, dtype=float) @ v
    else:
        import m16ea
        if m16ea.in_ea(pid):
            v = np.array(fr['dR_ea'], dtype=float) @ v
    axis = _frames()['_axis']
    v = RL.axis_angle(RL.vec(axis[0], axis[1]), fr['theta']) @ v
    lo, la = RL.lonlat(v)
    return lo, la, pid


if __name__ == '__main__':
    for nm, lon, lat, ma in (('秦岭 110/33', 110, 33, 215),
                             ('松马 104/20', 104, 20, 228),
                             ('安第斯 -70/-25', -70, -25, 150)):
        a, b, pid = to_map(lon, lat, ma)
        p2 = L.paleo(lon, lat, ma)
        print('%-16s %3d Ma  PALEOMAP %6.1f/%5.1f → 地图 %6.1f/%5.1f  (pid %s)'
              % (nm, ma, p2[0], p2[1], a, b, pid))
