# -*- coding: utf-8 -*-
"""灾害模板校验（v2026.110）：类型决定可填字段，plan 是调用序列。

跑法：python tools/check_events.py
读 game/data/events.js（构建产物，也是真正进包的那份）。

十二条规则，任何一条不过就非零退出：

  1 每条事件（rand 与 plan 内联）的 fx 键与顺序**严格等于** schema[k]
  2 v 的键 ⊆ schema[k]，且 expand(k, v) 与产物 fx 逐项相等（防手改产物）
  3 sev ∈ {1,2,3}，且与 fx 反算的折减落在本级区间（±3pp）
  4 每场 plan 是 [[u, 对象], …]，长度 ≤ 5，u 严格递增且 ∈ (0,1)
  5 grade = plan 里最高的 sev（plan 为空时 = 1）
  6 危机对象不许有 fx / hardKill / seq / script
  7 每条事件至少一条效果；纯通知必须 k === 'misc' 且 notice:1
  8 hardKill 只能出现在 impact；host 只能出现在 disease（键存在即可，值可为 null）
  9 wipe ∈ (0,1]、pop ∈ [-1,0]；非 impact 不许有非零 wipe
 10 sc.site 必须是真区号、不许与 pick 并用、且该事件必须真的带 wipe
 11 rand 的 a > b、sc 至少一键；同一场 plan 的 u 不重复
 12 十二个 k 各至少出现一次；misc 的 fx 必须为空

反算口径与 game.js 一致：T=20 ℃ 的陆区（flat 0.9，非岛），把该事件的全部 fx
同时压上去取峰值；dis 走玩家侧 DIS_OUT_MAX，四条直接杀伤通道（tox/ash/uv/fire）
走 PRESS_AMP / TL_MUL / PRESS_CAP——这三个都从 game.js 用正则读，不在这里抄第二份。
wipe 是「这块地没了多少」，按 (1−v) 直接乘进合计，不走 press。
这是「单区合计折减」，不含 resolve 之后的时间衰减。

直接杀伤按**中性杂食**（TL 0.75）算：sev 是「这条灾害本身有多重」，不该按肉食线
最惨的那一档评。食肉玩家实际承受更高，由 Env.pressOf 在运行时按自己的食性算。

模板补 0 不影响这里的任何数：0 通道累加 0、press 乘 1、kOf 读 0。
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, 'game', 'data', 'events.js')
GAME = os.path.join(ROOT, 'game', 'game.js')

# 分级区间（见 docs/DESIGN-v2026.106 §2.2）。上界含，下界不含。
BANDS = {1: (-9.9, 0.10), 2: (0.10, 0.25), 3: (0.25, 9.9)}   # L1 不设下界：正向事件（恢复）也算扰动
TOL = 0.03          # ±3 pp 容差：反算用的是「T=20 的标准陆区」，真实区有差异
T_REF = 20.0
SEA_RATIO_REF = 0.15
FLAT = 0.9

# 两条通道的分类（v2026.108）：灾害至少要占其中一边。
FX_ENV = ('veg', 'temp', 'sea')                                  # 改环境参数
FX_KILL = ('pop', 'wipe', 'tox', 'ash', 'uv', 'fire', 'dis')     # 直接扣（存量 / 平衡值 / 按物种）


def kinds(e):
    """返回 (环境通道, 直接扣通道)。hardKill 也算直接扣，即使它不在 fx 里。"""
    fx = e.get('fx') or []
    env = [f[0] for f in fx if f[0] in FX_ENV]
    kill = [f[0] for f in fx if f[0] in FX_KILL]
    if e.get('hardKill') is not None:
        kill.append('hardKill')
    return env, kill


def load_events():
    s = io.open(EV, encoding='utf-8').read()
    m = re.match(r'\s*window\.EVENTS=', s)
    if not m:
        sys.exit('events.js 没有 window.EVENTS= 前缀')
    return json.loads(s[m.end():].rstrip().rstrip(';'))


def load_world_ids():
    """世界里出现过的区号集合（规则 10 用）。读的是构建产物 world.js。"""
    p = os.path.join(ROOT, 'game', 'data', 'world.js')
    s = io.open(p, encoding='utf-8').read()
    m = re.match(r'\s*window\.WORLD=', s)
    if not m:
        sys.exit('world.js 没有 window.WORLD= 前缀')
    W = json.loads(s[m.end():].rstrip().rstrip(';'))
    return {r['i'] for f in W['frames'] for r in f['regions']}


def dis_out_max():
    s = io.open(GAME, encoding='utf-8').read()
    m = re.search(r'const DIS_OUT_MAX\s*=\s*([\d.]+)', s)
    if not m:
        sys.exit('game.js 里找不到 DIS_OUT_MAX')
    return float(m.group(1))


def press_consts():
    """从 game.js 读四条直接杀伤通道的系数，不在这里抄第二份。

    中性食性取「杂食」（TL_MUL 的中间档）：sev 是「这条灾害本身有多重」，
    不该按肉食线最惨的那一档评。食肉的玩家实际承受的 tox 更高，那是另一回事，
    由 Env.pressOf 在运行时按自己的食性算。
    """
    s = io.open(GAME, encoding='utf-8').read()

    def obj(name):
        m = re.search(r'const %s = \{([^}]*)\}' % name, s)
        if not m:
            sys.exit('game.js 里找不到 ' + name)
        return {k: float(v) for k, v in re.findall(r'(\w+):\s*([\d.]+)', m.group(1))}

    cap = re.search(r'const PRESS_CAP\s*=\s*([\d.]+)', s)
    if not cap:
        sys.exit('game.js 里找不到 PRESS_CAP')
    return obj('PRESS_AMP'), obj('TL_MUL'), float(cap.group(1))


def crisis_press_mul():
    """危机期直接杀伤的加权（game.js 的 CRISIS_PRESS_MUL，v2026.111）。"""
    s = io.open(GAME, encoding='utf-8').read()
    m = re.search(r'const CRISIS_PRESS_MUL\s*=\s*([\d.]+)', s)
    if not m:
        sys.exit('game.js 里找不到 CRISIS_PRESS_MUL')
    return float(m.group(1))


def press_mul(env, amps, tls, cap):
    """Env.pressOf 的镜像，**轴项全 0**（野生素材没有节点记录的中性口径）。"""
    tl = tls.get('omni', 0.75)
    p_tox = min(cap, env.get('tox', 0.0) * amps['tox'] * tl)
    # ash 的代谢项基线 0.60（mtb=0 时），见 game.js 的 pressParts
    p_ash = min(cap, env.get('ash', 0.0) * amps['ash'] * 0.60)
    p_uv = min(cap, env.get('uv', 0.0) * amps['uv'])
    p_fire = min(cap, env.get('fire', 0.0) * amps['fire'])
    return (1 - p_tox) * (1 - p_ash) * (1 - p_uv) * (1 - p_fire)


def area_mul(d_sea):
    flat = 2.2 if False else (1.5 if SEA_RATIO_REF > 0.25 else FLAT)
    return max(0.35, min(1.25, 1 - d_sea * flat))


def k_of(env):
    """Env.kOf 的镜像：植被 × 温度 × 面积。

    v2026.111：与 game.js 同步——温度项的 0.30 地板已删（危机期不封顶），
    整体下限从 0.05 降到 0.02（那是防 0/0 的数值下限，不是伤害上限）。
    """
    k = 1.0 + env.get('veg', 0.0)
    d_t = env.get('temp', 0.0)
    if d_t:
        w = 1.7 if (d_t < 0 and T_REF < 15) else (0.7 if d_t < 0 else (1.6 if T_REF > 24 else 0.6))
        k *= max(0.0, 1 - abs(d_t) * 0.075 * w)
    k *= area_mul(env.get('sea', 0.0))
    return max(0.02, min(1.5, k))


def reduction(ev, out_max, amps=None, tls=None, cap=None, pmul=1.0):
    """单区合计折减（0..1）。pop 是即时存量损失，wipe 是整块地清空，
    环境是容量折减，四条直接杀伤通道再按食性放大一次，四者相乘。

    pmul：危机期（plan 内联的灾害）的 tox/ash/uv/fire 加权，
    镜像 game.js 的 CRISIS_PRESS_MUL；背景事件为 1。
    """
    env, pop, wipe = {}, 1.0, 1.0
    for fx in ev.get('fx') or []:
        ch, v = fx[0], fx[1]
        if ch == 'pop':
            pop *= (1 + v)
        elif ch == 'wipe':
            wipe *= (1 - min(1.0, max(0.0, v)))
        elif ch == 'dis':
            env['dis'] = env.get('dis', 0.0) + v
        elif ch in ('tox', 'ash', 'uv', 'fire'):
            env[ch] = env.get(ch, 0.0) + v * pmul
        else:
            env[ch] = env.get(ch, 0.0) + v
    dis_f = 1 - out_max * env.get('dis', 0.0)
    press = press_mul(env, amps, tls, cap) if amps else 1.0
    return 1 - pop * wipe * k_of(env) * dis_f * press


def level_of(red):
    for lv, (lo, hi) in BANDS.items():
        if red > lo and red <= hi:
            return lv
    return 1


def expand(k, v, schema):
    """build_play.expand 的镜像。JSON 里 tuple 变成 list，所以两者都认。"""
    out = []
    for ch in schema.get(k, []):
        if ch not in v:
            out.append([ch, 0])
        else:
            x = v[ch]
            if isinstance(x, (list, tuple)) and len(x) == 2:
                out.append([ch, x[0], x[1]])
            else:
                out.append([ch, x])
    return out


def main():
    E = load_events()
    schema = E.get('schema') or {}
    out_max = dis_out_max()
    amps, tls, pcap = press_consts()
    pmul = crisis_press_mul()
    rand = E.get('rand') or []
    kill = E.get('kill') or []
    bad = []

    # 全部事件：rand 24 条 + plan 内联 16 条。第三项是它归属的危机（随机为 None）。
    all_ev = [(e, None, None) for e in rand]
    for k in kill:
        plan = k.get('plan') or []
        for it in plan:
            if isinstance(it, (list, tuple)) and len(it) == 2 and isinstance(it[1], dict):
                all_ev.append((it[1], k.get('id'), it[0]))
            else:
                bad.append('%s：plan 条目必须是 [u, 对象]，现在是 %r' % (k.get('id'), it))

    # ── 规则 1/2：模板一致性（每条事件）────────────────────────
    for e, kid, u in all_ev:
        eid, ekk = e.get('id', '?'), e.get('k')
        if ekk not in schema:
            bad.append('%s：k=%r 不在 schema 里' % (eid, ekk))
            continue
        want = schema[ekk]
        got = [f[0] for f in (e.get('fx') or [])]
        if got != want:
            bad.append('%s：fx 通道 %s，模板要求 %s' % (eid, got, want))
        try:
            exp = expand(ekk, e.get('v') or {}, schema)
        except Exception as ex:
            bad.append('%s：v 展开失败（%s）' % (eid, ex))
        else:
            if exp != (e.get('fx') or []):
                bad.append('%s：v 展开与 fx 不一致（v=%r）' % (eid, e.get('v')))
        extra = set(e.get('v') or {}) - set(want)
        if extra:
            bad.append('%s：v 里有模板外的键 %s' % (eid, sorted(extra)))

    # ── 规则 3：sev 与 fx 反算一致 ────────────────────────────
    rows = []
    for e, kid, u in all_ev:
        eid = e.get('id', '?')
        if 'tier' in e:
            bad.append('%s：还有旧字段 tier（应删，改 sev）' % eid)
        sev = e.get('sev')
        if sev not in (1, 2, 3):
            bad.append('%s：sev 必须是 1/2/3，现在是 %r' % (eid, sev))
            continue
        red = reduction(e, out_max, amps, tls, pcap, pmul if kid else 1.0)
        lo, hi = BANDS[sev]
        if not (lo - TOL <= red <= hi + TOL):
            bad.append('%s：sev=%d 但反算折减 %.1f%%，不在 %.0f–%.0f%%（±3pp）'
                       % (eid, sev, red * 100, lo * 100, hi * 100))
        rows.append((sev, red, eid, e.get('n', ''), e.get('k')))

    # ── 规则 7：每条事件至少一条效果；纯通知必须是 misc ─────────
    for e, kid, u in all_ev:
        eid, fx = e.get('id', '?'), (e.get('fx') or [])
        if e.get('k') == 'misc':
            if fx:
                bad.append('%s：misc 是纯通知，却写了 fx' % eid)
            if not e.get('notice'):
                bad.append('%s：misc 必须标 notice:1' % eid)
        else:
            if not fx:
                bad.append('%s：k=%s 但 fx 为空' % (eid, e.get('k')))
            if e.get('notice'):
                bad.append('%s：标了 notice:1 却不是 misc' % eid)

    # ── 规则 4/5/6：每场危机 ──────────────────────────────────
    for k in kill:
        kid = k.get('id', '?')
        if 'fx' in k:
            bad.append('%s：危机对象不许写 fx（效果只能由灾害带来）' % kid)
        if 'hardKill' in k:
            bad.append('%s：危机对象不许写 hardKill（v2026.108 起下放到灾害）' % kid)
        if 'seq' in k:
            bad.append('%s：还有旧字段 seq（应删，改 plan）' % kid)
        if 'script' in k:
            bad.append('%s：危机对象不许写 script' % kid)
        plan = k.get('plan')
        if not isinstance(plan, list):
            bad.append('%s：缺 plan 字段（没有灾害也要写 plan: []，不能漏）' % kid)
            continue
        if len(plan) > 5:
            bad.append('%s：plan 有 %d 条，上限 5（最长的一场是 ETE）' % (kid, len(plan)))
        prev_u, seen_u, ids = -1.0, set(), []
        for it in plan:
            if not (isinstance(it, (list, tuple)) and len(it) == 2):
                bad.append('%s：plan 条目必须是 [u, 对象]，现在是 %r' % (kid, it))
                continue
            u, obj = it
            if not (isinstance(u, (int, float)) and 0 < u < 1):
                bad.append('%s：%r 的 u=%r，必须在 (0,1)' % (kid, obj, u))
            if u <= prev_u:
                bad.append('%s：plan 的 u 必须严格递增（%r 的 %s ≤ 前一条）' % (kid, obj, u))
            if u in seen_u:
                bad.append('%s：plan 的 u=%r 重复' % (kid, u))
            seen_u.add(u)
            prev_u = u
            if not isinstance(obj, dict):
                bad.append('%s：plan 的第二项必须是调用对象' % kid)
                continue
            ids.append(obj.get('id', '?'))
            env_k, kill_k = kinds(obj)
            if not env_k and not kill_k:
                bad.append('%s：plan 里的 %s 没有任何效果（环境与直接扣都为空）'
                           % (kid, obj.get('id')))
            if obj.get('k') == 'misc':
                bad.append('%s：plan 里不许放纯通知 %s' % (kid, obj.get('id')))
        want = max([it[1].get('sev', 0) for it in plan
                    if isinstance(it, (list, tuple)) and len(it) == 2 and isinstance(it[1], dict)]
                   or [1])
        got = k.get('grade')
        if got != want:
            bad.append('%s：grade=%r，但 plan 里最高 sev 是 %d' % (kid, got, want))
        k['_planIds'] = ids

    # ── 规则 8/9：类型固有字段与数值域 ─────────────────────────
    for e, kid, u in all_ev:
        eid = e.get('id', '?')
        if 'hardKill' in e and e['k'] != 'impact':
            bad.append('%s：hardKill 只能出现在 impact（k=%s）' % (eid, e['k']))
        if 'host' in e and e['k'] != 'disease':
            bad.append('%s：host 只能出现在 disease（k=%s）' % (eid, e['k']))
        for fx in (e.get('fx') or []):
            ch, v = fx[0], fx[1]
            if ch == 'wipe':
                if not (0 <= v <= 1):
                    bad.append('%s：wipe=%r，必须在 [0,1]' % (eid, v))
                if v > 0 and e['k'] != 'impact':
                    bad.append('%s：wipe 非零但 k=%s（只属于 impact）' % (eid, e['k']))
            if ch == 'pop' and not (-1 <= v <= 0):
                bad.append('%s：pop=%r，必须在 [-1,0]' % (eid, v))

    # ── 规则 10：sc.site 必须是真区号，且不许与 pick 并用 ──────
    ids_all = load_world_ids()
    nsite = 0
    for e, kid, u in all_ev:
        sc = e.get('sc') or {}
        if 'site' not in sc:
            if 'avoidOwn' in sc:
                bad.append('%s：avoidOwn 已废（v2026.109 改用 site）' % e.get('id'))
            continue
        nsite += 1
        if sc['site'] not in ids_all:
            bad.append('%s：sc.site=%r 不是任何一帧里的区号' % (e.get('id'), sc['site']))
        if sc.get('pick'):
            bad.append('%s：site 与 pick 不能并用（site 会静默盖掉 pick）' % e.get('id'))
        if not any(f[0] == 'wipe' and f[1] > 0 for f in (e.get('fx') or [])):
            bad.append('%s：指定了 site 却没有非零 wipe' % e.get('id'))

    # ── 规则 11：rand 的时间窗与作用域 ────────────────────────
    for e in rand:
        eid = e.get('id', '?')
        a, b = e.get('a'), e.get('b')
        if not (isinstance(a, (int, float)) and isinstance(b, (int, float)) and a > b):
            bad.append('%s：a=%r b=%r，必须 a > b' % (eid, a, b))
        if not (e.get('sc') or {}):
            bad.append('%s：sc 为空（至少要写 all / bl / T / pick / site 之一）' % eid)

    # ── 规则 12：十二个 k 各至少一次；misc 无 fx ───────────────
    kc = {}
    for e, kid, u in all_ev:
        kc[e.get('k')] = kc.get(e.get('k'), 0) + 1
    for kk in schema:
        if not kc.get(kk):
            bad.append('类型 %s 一次都没出现' % kk)
    for e, kid, u in all_ev:
        if e.get('k') == 'misc' and (e.get('fx') or []):
            bad.append('%s：misc 不许有 fx' % e.get('id'))

    # ── 报表 ─────────────────────────────────────────────────
    n_script = sum(len(k.get('_planIds') or []) for k in kill)
    print('灾害调用 %d 次（随机 %d / 剧本 %d）　危机 %d 场　类型 %d 种　落点写死 %d 条'
          % (len(all_ev), len(rand), n_script, len(kill), len(schema), nsite))
    cnt = {1: 0, 2: 0, 3: 0}
    for sev, _, _, _, _ in rows:
        cnt[sev] += 1
    print('等级分布 L1 %d / L2 %d / L3 %d' % (cnt[1], cnt[2], cnt[3]))
    print('类型分布 ' + '  '.join('%s %d' % (kk, kc.get(kk, 0)) for kk in schema))
    print()

    new_by_id = {e.get('id'): e for e, _, _ in all_ev}
    for k in kill:
        ids = k.get('_planIds', [])
        tag = '  '.join('%s L%d' % (i, new_by_id[i].get('sev', 0)) for i in ids) or '（无环境灾变）'
        print('%-5s grade %d  plan %d 条：%s' % (k.get('id'), k.get('grade', 0), len(ids), tag))
        acc, pop, wipe = {}, 1.0, 1.0
        for i in ids:
            for fx in new_by_id[i].get('fx') or []:
                if fx[0] == 'pop':
                    pop *= (1 + fx[1])
                elif fx[0] == 'wipe':
                    wipe *= (1 - min(1.0, max(0.0, fx[1])))
                else:
                    acc[fx[0]] = acc.get(fx[0], 0.0) + fx[1]
        if ids:
            print('      叠加峰值折减 ≈ %.0f%%'
                  % (100 * (1 - pop * wipe * k_of(acc) * (1 - out_max * acc.get('dis', 0.0)) *
                            press_mul(acc, amps, tls, pcap))))
    print()

    print('等级明细：')
    for sev in (3, 2, 1):
        grp = sorted([r for r in rows if r[0] == sev], key=lambda r: -r[1])
        print('  L%d (%d)：%s' % (sev, len(grp),
                                 '、'.join('%s %.0f%%' % (r[3] or r[2], r[1] * 100) for r in grp)))
    print()

    if bad:
        print('✗ %d 处不通过：' % len(bad))
        for b in bad:
            print('  - ' + b)
        return 1
    print('✓ 全部通过（%d 次调用 / %d 场危机 / %d 种类型）'
          % (len(all_ev), len(kill), len(schema)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
