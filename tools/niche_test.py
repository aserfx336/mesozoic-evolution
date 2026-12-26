# -*- coding: utf-8 -*-
"""玩家物种插入测试：放进某个区，算它还剩多少只、站不站得住。

用法：
    python tools/niche_test.py --ma 66 --region R09 --mass 500 --plant 0.2 --meat 0.8
    python tools/niche_test.py --ma 153 --region R09 --mass 8000 --meat 1
    python tools/niche_test.py --ma 66 --region R09 --scan 1        # 体型扫描

输出四件事：
1. 平衡数量与密度
2. 占位率（平衡数量 ÷ 单独承载力）——低说明被竞争者压着
3. 最近竞争者、体型比、重叠度
4. 判据：failed / squeezed / contested / settled

判据的出处：
· 体型比 1.3：Farlow & Pianka 2002（Hutchinson 比值，共存捕食者的最小体型间隔）
· 入侵增长率 > 0：Tilman 1982 的 invasibility criterion，现代入侵生态学的标准判据
· MVP 500：Soulé 1980
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import energy_model as EM
import eco_capacity as EC
import guild as G
import guild_traits as GT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUILD = os.path.join(ROOT, 'data', 'guild_v1.json')

VERDICT_ZH = {
    'settled': '站住了',
    'contested': '挤在一起，随时可能被替掉',
    'squeezed': '进不去（被现有物种压住）',
    'marginal': '站住了，但数量低于 100 年存活阈值',
    'failed': '活不下来（跌破功能性下限）',
}


def species_from_name(name):
    t = GT.lookup(name)
    if not t:
        return None
    zh, m, g, b, clade, conf = t
    owned = GT.GUILD_OWNED[g]
    diet = GT.GUILD_DIET[g]
    # 四通道能量食性（肉/昆虫分开），与 guild.build_species 走同一个函数。
    # 两边各算一份的话，'d' 会一个按肉一个按虫，α 立刻分叉。
    e = EM.energy_profile(m, owned, G.energy_diet(m, owned, diet))
    return {
        'name': name, 'zh': zh, 'm': float(m), 'g': g, 'b': b,
        'clade': clade, 'conf': conf,
        'd': max(e['intakeKgDay'] * 365.25, 1e-9),
        'owned': owned, 'diet': diet,
        'curs': G.HB.cursorial(name, clade),
        'ng': GT.group_size(name)[0],
    }


def player_from_args(mass, plant, meat, fish, owned_extra, zh='玩家物种',
                     curs=0.0, browse=None, insect=0.0):
    """构造玩家物种。

    `curs` / `browse` 是立地性状（奔跑度、觅食层）。ptable 一律按
    `curs=0`、`browse=1 if mass>1000 else 0` 的**裸身基线**预计算，
    玩家点出来的节点由前端按比值补上——比值见 game.js 的 vegFit()。
    这样 ptable 的维度不必再加两维（那是 11×4×34 再乘几十个节点组合）。
    """
    diet = {'植食': plant, '肉食': meat, '鱼食': fish}
    if insect:
        diet['昆虫'] = insect
    owned = set(owned_extra or [])
    # 「群居」不进 owned：ACT_MOD 里那 -0.10 是警戒省下的能量，
    # 而警戒收益已经在稀释里算过，两边都算就是双计。
    ng = 20 if '群居' in owned else 1
    owned.discard('群居')
    sh = EM.diet_shares(diet)
    # 虫食优先判：ptable 的 insect 列就是靠这一条生成的（肉 45% + 虫 55%）。
    # 不依赖 owned 里的「食虫专精」——ptable 是按裸身预计算的，其它列都没节点。
    if sh.get('昆虫', 0.0) >= 0.50:
        g = 'insect'
    elif sh['鱼食'] >= 0.40:
        g = 'pisc'
    elif sh['植食'] >= 0.50:
        g = 'herb'
    elif sh['肉食'] >= 0.50:
        g = 'insect' if '食虫专精' in owned else 'carn'
    else:
        g = 'omni'
    e = EM.energy_profile(mass, owned, G.energy_diet(mass, owned, diet))
    if browse is None:
        browse = 1 if mass > 1000 else 0
    return {
        'name': 'player', 'zh': zh, 'm': float(mass),
        'g': g, 'b': browse,
        'clade': '玩家', 'conf': 'player',
        'd': max(e['intakeKgDay'] * 365.25, 1e-9),
        'curs': curs,
        'owned': owned, 'diet': diet,
        # 群居是玩家能选的行为性状：勾了就给 20 只一群
        'ng': ng,
    }


def load_frame(ma):
    d = json.load(open(GUILD, encoding='utf-8'))
    return min(d['frames'], key=lambda f: abs(f['ma'] - ma))


def community_of(row):
    """把导出的群落还原成物种对象。

    K 里必须带上季节因子：存下来的 N 是被旱季折过的，这里不给回去，
    插进玩家之后所有原物种都会凭空涨一截——那不是玩家的影响，是基准错了。
    """
    biome = row.get('biome') or G.main_biome(row)
    dry = row.get('dry', 0)
    nbmap = dict((k, v) for k, v in (row.get('nb') or []))
    out = []
    for e in row['sp']:
        name, N = e[0], float(e[1])
        tag = e[4] if len(e) > 4 else 'r'
        s = species_from_name(name)
        if s:
            s['sea'] = G.sea_of(s, biome, dry, tag, nbmap)
            out.append((s, N))
    return out


def links_of(player, community):
    """谁吃玩家、玩家吃谁。用和求解器同一套体型窗口。"""
    predators, prey = [], []
    for s, N in community:
        r1 = s['m'] / player['m']
        if s['g'] in ('carn', 'insect', 'pisc', 'omni') and G.PPMR_LO <= r1 <= G.PPMR_HI:
            w = math.exp(-(math.log(r1 / G.PPMR_C) ** 2) / (2 * 0.55 ** 2))
            if w >= 0.05:
                predators.append((s['zh'], s['m'], N, round(w, 2)))
        r2 = player['m'] / s['m']
        if player['g'] in ('carn', 'insect', 'pisc', 'omni') and G.PPMR_LO <= r2 <= G.PPMR_HI:
            w = math.exp(-(math.log(r2 / G.PPMR_C) ** 2) / (2 * 0.55 ** 2))
            if w >= 0.05:
                prey.append((s['zh'], s['m'], N, round(w, 2)))
    predators.sort(key=lambda x: -x[3])
    prey.sort(key=lambda x: -x[3])
    return predators, prey


def run(ma, region_id, mass, plant, meat, fish, owned, scan=False, verbose=True):
    fr = load_frame(ma)
    row = next((r for r in fr['regions'] if r['id'] == region_id), None)
    if row is None:
        print('区 %s 在 %d Ma 不存在。可选：%s'
              % (region_id, fr['ma'], ', '.join(r['id'] for r in fr['regions'][:20])))
        return None
    biome = row.get('biome') or G.main_biome(row)
    area = row['area'] * G.AREA_UNIT
    aridity = row.get('dry', 0) / 12.0
    comm = community_of(row)
    if verbose:
        print('%d Ma   %s   %s   %.2f Mkm²   %d 个物种节点（记录 %d）'
              % (fr['ma'], row['id'], biome, row['area'], len(comm), row.get('nf', 0)))

    def one(m, sea=None, tag='r'):
        p = player_from_args(m, plant, meat, fish, owned)
        p['sea'] = G.SE.theta(biome, row.get('dry', 0)) if sea is None else sea
        res = G.insert_player(comm, p, biome, area, aridity)
        res['mass'] = m
        res['dens'] = res['N'] / area
        res['sea'] = p['sea']
        return res

    if scan:
        rows = []
        m = 0.1
        while m <= 20000:
            rows.append(one(m))
            m *= 10 ** 0.25
        if verbose:
            print('\n  体重        平衡数量      密度/km²   占位     φ   入侵r   占住后  数量     结论')
            for r in rows:
                print('  %9.4g  %12s  %9.5f  %5.0f%%  %5.2f  %+6.2f %+7.2f  %-8s %s'
                      % (r['mass'], f"{int(r['N']):,}", r['dens'],
                         100 * r['occupy'], r['phi'], r['r_invasion'], r['r_hold'],
                         G.STATUS_ZH[r['status']], VERDICT_ZH[r['verdict']]))
        return rows

    res = one(mass)
    # 迁徙是一条**可选项**，不是自动的：只有同陆块内、旱月少 3 个月以上、
    # 且边界距离在 D_cap 内的邻区才算数。走不了就只报留居。
    dry = row.get('dry', 0)
    dry_of = {x['id']: x.get('dry', 0) for x in fr['regions']}
    tgt = G.SE.pick_target(mass, None, biome, dry, row.get('nb') or [], dry_of)
    if tgt:
        sea_m = (G.SE.theta_mig(biome, dry)
                 * (1.0 - G.SE.eta_cost(mass, tgt['dist'])))
        res['mig'] = one(mass, sea=sea_m, tag='m')
        res['mig']['to'] = tgt['to']
        res['mig']['gap'] = tgt['gap']
    pl = player_from_args(mass, plant, meat, fish, owned)
    res['player'] = {'mass': mass, 'guild': pl['g'],
                     'plant': plant, 'meat': meat, 'fish': fish}
    pred, prey = links_of(pl, comm)
    res['predators'] = pred
    res['prey'] = prey
    res['region'] = {
        'ma': fr['ma'], 'id': row['id'], 'biome': biome,
        'area_Mkm2': row['area'], 'n_species': len(comm), 'nf': row.get('nf'),
    }
    if verbose:
        print_report(res)
    return res


def print_report(r):
    pl = r.get('player') or {}
    print('\n玩家：%.4g kg  %s  (植食 %.0f%% / 肉食 %.0f%% / 鱼食 %.0f%%)'
          % (r['mass'], pl.get('guild', ''),
             100 * pl.get('plant', 0), 100 * pl.get('meat', 0), 100 * pl.get('fish', 0)))
    print('  平衡数量   %s 只   %.4f /km²'
          % (f"{int(r['N']):,}", r['dens']))
    # 季节：留居被旱季定死，迁徙只吃湿季那一份。两条路差多少，是玩家真正要做的决定
    m = r.get('mig')
    if m:
        print('  留居/迁徙  %s / %s 只   θ %.2f → %.2f（去 %s，%d km）'
              % (f"{int(r['N']):,}", f"{int(m['N']):,}",
                 r['sea'], m['sea'], m['to'], m['gap']))
    else:
        print('  留居       θ=%.2f（同陆块内无互补邻区，走不了）' % r['sea'])
    print('  单独承载力 %s 只   占位率 %.0f%%'
          % (f"{int(r['K']):,}", 100 * r['occupy']))
    # 恐惧折减：可用资源被「躲着活」扣掉多少。φ=1 表示没天敌。
    print('  捕食压力   Π=%.2f   群居稀释 δ=%.2f   恐惧折减 φ=%.2f%s'
          % (r['PI'], r['delta'], r['phi'],
             '' if r['phi'] > 0.999 else '（可用资源 ×%.2f）' % r['phi']))
    print('  入侵增长率 %+.2f   占住后 %+.2f' % (r['r_invasion'], r['r_hold']))
    if r['competitor']:
        print('  最近竞争者 %s（%s kg）  重叠 %.2f  体型比 %.2f'
              % (r['competitor'], f"{r['competitor_m']:.0f}",
                 r['overlap'], r['size_ratio']))
    print('  结论       %s' % VERDICT_ZH[r['verdict']])
    # 数量轴与生态位轴正交：这句话回答「还剩多少」，上面那句回答「占没占住」
    print('  数量状态   %s（濒危阈值 %s · 易危阈值 %s）'
          % (G.STATUS_ZH[r['status']],
             f"{int(r['mvp_short']):,}", f"{int(r['mvp_long']):,}"))
    if r['lost']:
        print('  被排除     %s' % ', '.join(r['lost'][:8]))
    if r['released']:
        print('  被释放     %s' % ', '.join(r['released'][:8]))
    if r['predators']:
        print('  吃你       %s' % ', '.join('%s(%s kg)' % (z, f'{m:.0f}')
                                         for z, m, N, w in r['predators'][:4]))
    if r['prey']:
        print('  你吃       %s' % ', '.join('%s(%s kg)' % (z, f'{m:.0f}')
                                         for z, m, N, w in r['prey'][:4]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ma', type=float, default=66)
    ap.add_argument('--region', default='R09')
    ap.add_argument('--mass', type=float, default=500)
    ap.add_argument('--plant', type=float, default=0.0)
    ap.add_argument('--meat', type=float, default=1.0)
    ap.add_argument('--fish', type=float, default=0.0)
    ap.add_argument('--owned', default='')
    ap.add_argument('--scan', action='store_true')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    owned = [x for x in a.owned.split(',') if x]
    r = run(a.ma, a.region, a.mass, a.plant, a.meat, a.fish, owned, scan=a.scan)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
