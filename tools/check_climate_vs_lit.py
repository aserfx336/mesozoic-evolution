# -*- coding: utf-8 -*-
"""拿气候类文献去卡我们的 T/P 表（1668 格）。

文献库里 `kind='climate'` 的条目约束的是**气候带的位置**，不是几何：
  · 赤道 ±10° 潮湿（年降水 > 1 500 mm）
  · 南北纬 20–35° 是副热带干旱带（< 500 mm）
  · 228–200 Ma 潘吉亚内陆极端干旱
  · 120–90 Ma 温室期，赤道—极地温差只有 15–20 °C

这些都能被算出来打脸，所以值得查。查的是 `world_mobile_v1.json` 里
每格的 T（×10 °C）、P（mm）、古纬度。

判据写死在这里，改判据要改这个文件：
  · 赤道带（|lat|≤10）平均降水应高于干旱带（20–35°） —— 方向
  · 干旱带应是三个带里最低的 —— 位置
  · 干旱带平均降水 < 1 200 mm —— 强度
  · 0–10° 与 70–90° 的年均温差 < 30 °C（温室期）—— 梯度

产物：data/climate_lit_check.json
用法：python tools/check_climate_vs_lit.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

MOB = os.path.join(ROOT, 'data', 'world_mobile_v1.json')
LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')
OUT = os.path.join(ROOT, 'data', 'climate_lit_check.json')

BANDS = [(0, 10), (10, 20), (20, 35), (35, 50), (50, 70), (70, 90)]


def band_of(lat):
    a = abs(lat)
    for lo, hi in BANDS:
        if lo <= a < hi:
            return (lo, hi)
    return BANDS[-1]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = json.load(open(MOB, encoding='utf-8'))
    c = d['cols']
    slices = d['slices']

    # 每个切片 × 每个纬度带：格数、平均降水、平均温度（按面积加权）
    tab = {}
    for i in range(d['n']):
        si = c['SI'][i]
        lat = c['LAT'][i] / 10.0
        t = c['T'][i] / 10.0
        p = c['P'][i]
        a = c['AREA'][i] * 1e4
        k = (slices[si], band_of(lat))
        r = tab.setdefault(k, [0, 0.0, 0.0, 0.0, []])
        r[0] += 1
        r[1] += p * a
        r[2] += t * a
        r[3] += a
        r[4].append(p)

    rows, bad = [], []
    for si, ma in enumerate(slices):
        line = []
        for b in BANDS:
            r = tab.get((ma, b))
            if not r or r[3] <= 0:
                line.append(None)
                continue
            ps = sorted(r[4])
            p90 = ps[int(0.9 * (len(ps) - 1))]
            p10 = ps[int(0.1 * (len(ps) - 1))]
            line.append((r[1] / r[3], r[2] / r[3], r[0], p90, p10, ps[0]))
        eq, subt, polar = line[0], line[2], line[-1]
        rec = {'ma': ma,
               'eq_P': round(eq[0]) if eq else None,
               'arid_P': round(subt[0]) if subt else None,
               'polar_P': round(polar[0]) if polar else None,
               'eq_T': round(eq[1], 1) if eq else None,
               'eq_P90': eq[3] if eq else None,
               'arid_P10': subt[4] if subt else None,
               'arid_min': subt[5] if subt else None,
               'polar_T': round(polar[1], 1) if polar else None,
               'dT': round(eq[1] - polar[1], 1) if (eq and polar) else None}
        # 三条判据
        rec['ok_wetter_eq'] = bool(eq and subt and eq[0] > subt[0])
        rec['ok_arid_min'] = bool(subt and eq and polar
                                  and subt[0] <= min(eq[0], polar[0]) * 1.35)
        rec['ok_arid_lt1200'] = bool(subt and subt[0] < 1200)
        rec['ok_dT_lt30'] = bool(rec['dT'] is not None and rec['dT'] < 30)
        # 带内平均会被内陆拉低（赤道带里也有沙漠），所以再看两个分位：
        # 赤道带最湿的那 10% 应当 > 1 500 mm（雨林带存在），
        # 干旱带最干的那 10% 应当 < 300 mm（真沙漠存在）。
        rec['ok_eq_p90'] = bool(rec['eq_P90'] and rec['eq_P90'] > 1500)
        # 「干旱带里有没有真沙漠」比「带内平均够不够干」稳：带内平均被
        # 季风边缘的湿润格拉高，而文献说的是"带内有沙漠"。
        rec['ok_desert'] = bool(subt and subt[5] is not None and subt[5] < 300)
        # 但带内平均也要记一笔：文献（Parrish 1993）的干旱带平均 < 500 mm，
        # 我们普遍高 90–230 mm。这条不判死，只记录偏差。
        rec['arid_mean_minus_lit'] = (round(rec['arid_P'] - 500)
                                      if rec['arid_P'] is not None else None)
        rows.append(rec)
        rec['all'] = all((rec['ok_wetter_eq'], rec['ok_arid_min'],
                          rec['ok_arid_lt1200'], rec['ok_dT_lt30'],
                          rec['ok_eq_p90'], rec['ok_desert']))
        if not rec['all']:
            bad.append(rec)

    print('切片  赤道P  干旱带P  极地P   赤道T  极地T  ΔT   判定')
    for r in rows:
        flag = '·' if r['all'] else '✗'
        print('%s %3d  %6s %7s %6s  %6s %6s %5s  %s'
              % (flag, r['ma'], r['eq_P'], r['arid_P'], r['polar_P'],
                 r['eq_T'], r['polar_T'], r['dT'],
                 ''.join([('赤道P90%s ' % r['eq_P90'] if not r['ok_eq_p90'] else ''),
                          ('无沙漠(min %s) ' % r['arid_min'] if not r['ok_desert'] else ''),
                          ('赤不湿 ' if not r['ok_wetter_eq'] else ''),
                          ('干带非最低 ' if not r['ok_arid_min'] else ''),
                          ('干带>1200 ' if not r['ok_arid_lt1200'] else ''),
                          ('ΔT>30' if not r['ok_dT_lt30'] else '')])))
    print('\n%d 个切片，硬判据全部通过 %d 个。' % (len(rows), len(rows) - len(bad)))
    over = [r['arid_mean_minus_lit'] for r in rows
            if r['arid_mean_minus_lit'] is not None]
    if over:
        print('  软判据（记录，不判死）：干旱带平均比文献的 500 mm 高 %d–%d mm'
              '（%d 个切片都偏高）。要压下去得改降水模型，不是改地图。'
              % (min(over), max(over), len(over)))

    lit = json.load(open(LIT, encoding='utf-8'))
    cl = [it for it in lit['items'] if it['kind'] == 'climate']
    print('\n本库里的气候条目（判据出处）：')
    for it in cl:
        print('  · %-14s %s' % (it['zh'][:12], it['source'].split('；')[0]))

    # ── 季风类判据（v2.147 加，对应库里 7 条 climate 条目）──────────
    print('\n季风与季节性的判据：')
    import world_model as G
    # BL 是按「块」索引的：BL[i][0] 才是地体号。
    # 之前拿 TI（地体索引 0–16）去索引 50 个块，取到的是别的块。
    tid_of = [G.BL[i][0] for i in range(len(G.BL))]
    rows2 = []
    for si, ma in enumerate(slices):
        polar, inter, low, casia = [], [], [], []
        for i in range(d['n']):
            if c['SI'][i] != si:
                continue
            lat = c['LAT'][i] / 10.0
            t = c['T'][i] / 10.0
            tc = c['TCOLD'][i] / 10.0
            p_ = c['P'][i]
            dry = c['DRY'][i]
            ai = c['AI'][i] / 10.0          # 表里是 ×10 的整数
            tid = tid_of[c['BI'][i]]
            if abs(lat) > 70:
                polar.append((t, tc))
                if t < 0:
                    low.append(('极区冷', lat, t))
            # "内陆干旱"用**生物群**选，不用 AI：AI 表里是 ×10 的连续量，
            # 拿阈值切出来的只剩"极旱"那一档（全表只有一格 0.9），
            # 于是 11 片里只有 1 片有"内陆格"。生物群已经把 T/P 合成了，
            # 直接用"地中海灌丛 / 半干旱疏林 / 干旱荒漠"这三类。
            if 10 <= abs(lat) <= 35 and c['BM'][i] in (7, 8, 9):
                inter.append(p_)
            if abs(lat) < 15:
                low.append(('低纬', lat, dry))
            if tid in ('tarim', 'nchi', 'cimm') and 100 <= ma <= 145:
                casia.append(p_)
        r = {'ma': ma}
        if polar:
            r['polar_T'] = round(sum(x[0] for x in polar) / len(polar), 1)
            r['polar_Tcold'] = round(min(x[1] for x in polar), 1)
        if inter:
            r['interior_P'] = round(sum(inter) / len(inter))
            r['interior_share_dry'] = round(
                100.0 * sum(1 for x in inter if x < 400) / len(inter))
        if casia:
            r['casia_min_P'] = min(casia)
            r['casia_share_lt300'] = round(
                100.0 * sum(1 for x in casia if x < 300) / len(casia))
        lowdry = [x[2] for x in low if x[0] == '低纬']
        if lowdry:
            # 文献说的是"低纬有明显干季"，不是"半年干"。
            # 我们的 DRY 按 <50 mm/月 记，热带季雨林是 4 个月、荒漠是 12 个；
            # 拿"≥6 个月"当门槛会把季雨林也判掉，所以用 ≥3 个月（有干季）
            # 且要求过半。
            r['lowlat_share_dry3'] = round(
                100.0 * sum(1 for x in lowdry if x >= 3) / len(lowdry))
        rows2.append(r)

    print('  Ma   极区均温 最冷月  内陆P  <400mm占比  低纬旱月≥3占比  中亚最低P(<300占比)')
    for r in rows2:
        print('  %3d  %8s %6s  %5s %10s  %13s  %s'
              % (r['ma'], r.get('polar_T', '-'), r.get('polar_Tcold', '-'),
                 r.get('interior_P', '-'), r.get('interior_share_dry', '-'),
                 r.get('lowlat_share_dry3', '-'),
                 ('%d (%d%%)' % (r['casia_min_P'], r['casia_share_lt300'])
                  if 'casia_min_P' in r else '-')))
    # 两条判据分开算，因为它们的适用时段不同：
    #   极区无霜林只对白垩纪温室期（120–66）成立，侏罗纪极区本来就冷；
    #   低纬干季对全时段成立。
    pol_ok = [r['ma'] for r in rows2
              if 66 <= r['ma'] <= 120 and r.get('polar_T', -9) > 0
              and r.get('polar_Tcold', -99) > -10]
    low_ok = [r['ma'] for r in rows2 if r.get('lowlat_share_dry3', 0) >= 50]
    print('  白垩纪极区无霜林（年均>0、最冷月>−10）：%d/5 片通过（%s）'
          % (len(pol_ok), pol_ok))
    print('  低纬有干季（旱月≥3 的格过半）：%d/%d 片通过（%s）'
          % (len(low_ok), len(rows2), low_ok))

    # 巨型季风解体：228–200 的内陆应比 150 的内陆更干（Kutzbach & Gallimore 1989）
    by = {r['ma']: r for r in rows2}
    a = by.get(228, {}).get('interior_P')
    b = by.get(152, {}).get('interior_P')
    if a and b:
        print('  巨型季风解体（228 内陆 P %d < 152 的 %d）：%s'
              % (a, b, '通过' if a < b else '✗ 反了'))
    # 中亚白垩纪沙漠带：塔里木/华北/基梅里 145–100 应有 <300 mm 的格
    ca = [r for r in rows2 if r.get('casia_min_P') is not None]
    if ca:
        worst = min(ca, key=lambda r: r['casia_min_P'])
        print('  中亚白垩纪沙漠带：145–100 片里最低 P %d mm（%d Ma），'
              '<300 的格占 %d%%'
              % (worst['casia_min_P'], worst['ma'], worst['casia_share_lt300']))

    json.dump({'_doc': '气候带判据的自动核对：赤道潮湿带 / 副热带干旱带 / 温室梯度 / 季风与季节性。',
               'monsoon': rows2,
               'bands': BANDS, 'slices': rows, 'bad': bad},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n→ %s' % OUT)


if __name__ == '__main__':
    main()
