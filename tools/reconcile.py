# -*- coding: utf-8 -*-
"""对账：把九套判据的结果汇成一张表，**每条不符都要有名字、有数、有处置**。

为什么需要这个
--------------
判据越写越多（产地、海道、造山带、生物地理、岩相、区域气候、气候带、古纬度、
证据落图），每条判据各自吐一份 JSON，谁在管什么、还差几条，只有跑一遍才知道。
更要紧的是：**不符的原因分好几类，处置完全不同**——

  judge    判据自己错了（坐标没转、量错了、拿格子比点）→ 修判据，不算地图的账
  data     文献条目写错了（属性标错、数值抄错）→ 改库
  geom     块放错（南极偏北、印度偏北、塔里木偏南）→ 改地图，但牵动整块拼合
  climate  气候模型给偏了（中纬偏湿、低纬一片湿）→ 调参数
  limit    1° 栅格 / 块粒度 / 一维环流做不到 → 记下来，不硬凑
  conflict 文献前提与**所有**模型冲突 → 不判，写明取舍

不分类的话，40 条不符看上去一样糟；分完类才知道真正能动的是哪几条。

用法：python tools/reconcile.py      （产物 data/reconcile_v1.json + 控制台表）
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

D = os.path.join(ROOT, 'data')

# id → (原因, 一句话处置)。只登记当前不符的条目，修好了要删。
CAUSE = {
    # ── 古纬度 ────────────────────────────────────────────────
    'blk_tarim': ('conflict',
                  '文献 21–30°N，六套模型 40–63°N，差 10–20°。塔里木再往南会'
                  '离开阿尔金—昆仑缝合带（那两条判据现在是过的），故跟随模型'),
    # blk_india 的 6 行 v2.158 已改为 interp（曲线只有 4 个锚点，中间 108 Myr
    # 是空的）。有观测支撑的那条（blk_india_tethyan）是过的，差 3.1 / 8.1。
    # ── 区域气候 ──────────────────────────────────────────────
    'clm_ordos_arid': ('climate',
                       '中纬内陆偏湿 1.8×（789 vs ≤450）：contFloor/干旱带'
                       '已调到边界，再压低会把地中海与美国南部一起变沙漠'),
    'clm_sahara_cret': ('conflict',
                        '六套模型都把这个点放在 12°N（我们 12.5），'
                        '而文献要求「副热带沙漠」。12°N 在我们的环流里是季风区，'
                        '要它干就得把赤道湿带整条压掉——Rees 2000 不允许'),
    # v2.158：这四条从 geom 改判 limit，理由不是「南极偏北」，是**极温不对称**。
    # 温度式 T = Tpole + (Teq−Tpole)·cos^1.5(lat)，一个 Tpole 管两个半球：
    #   100 Ma：Tpole=14（北冰洋 14–15 °C 的著名结论）→ 75°S 得 16.4 °C；
    #           文献要 0–8 °C，需要 Tpole ≤ 3。
    #   201 Ma：Tpole=8 → 60°S 得 15.8 °C；文献要 4–12 °C，需要 Tpole ≤ 2。
    # 也就是说「南极点 ≈ 2–3 °C、北极 ≈ 14 °C」能同时满足，而单极温做不到。
    # 见 docs/MAP-v2.158 第三节：这是要加 TpoleS 的活，不是挪块能解决的。
    'clm_antarctic_forest_limit': ('limit',
                                   '极温不对称：100/85 Ma 的 Tpole=14/11 是北冰洋'
                                   '的数，在同一条剖面里给 75°S 16.4/13.4 °C；'
                                   '文献要 0–8 °C，倒推需要南半球极温 ≈2–3 °C'),
    'clm_transantarctic_jur': ('limit',
                               '同上：201/183 Ma 的 Tpole=8/10 给 60°S 15.8 °C，'
                               '文献要 4–12 °C，倒推南半球极温 ≈1–2 °C'),
    # ── 岩相 ──────────────────────────────────────────────────
    'lf_newark': ('conflict',
                  '纽瓦克红层在 10–17°N，六模型一致；一维环流在 15°N 给不出'
                  '「红层级别的干」，除非压掉赤道湿带'),
    'lf_louann': ('conflict', '同纽瓦克：盐盆在 12–15°N，模型给热带季雨林'),
    'lf_aptian_salt': ('conflict', '阿普特盐在赤道大西洋两侧（5–10°N），同上'),
    'lf_botucatu': ('climate',
                    '博图卡图 849 mm，只要 ≤400：它在 25–30°S，正压在副热带'
                    '干旱带边缘，差在带宽而不是强度'),
    'lf_sahara_intercalaire': ('conflict', '撒哈拉陆相夹层，同 clm_sahara_cret'),
    'lf_gondwana_coal': ('climate',
                         '印度 Damodar 煤 567 mm（要 ≥800）：印度在 201 Ma 落在'
                         '26°S 的副热带干旱带边缘——位置本身有实测支撑'
                         '（特提斯喜马拉雅 177 Ma 实测 −31.8°，我们差 3.1°），'
                         '差在 26–30°S 这条带的湿度，不在块位置'),
    'lf_provence_bauxite': ('limit',
                            '普罗旺斯与索伦霍芬相距 5°，一个要 >1200、一个要 <900：'
                            '这是「特提斯南岸湿、北岸干」的东西岸差，一维环流做不出来'),
    'lf_solnhofen': ('limit', '同上，同一条东西岸差'),
    'lf_winton': ('climate', '澳中 1157 vs ≤900，比中纬带高 1.3×'),
    # ── 剩下的 open ───────────────────────────────────────────
    'blk_southchina': ('conflict',
                       '华南 201 Ma 26.8° vs 文献 20°（Huang 2018）：六套模型给'
                       '28.0–52.4°（中位 47.9），我们已是最接近文献的一个，'
                       '比所有模型都靠南——再往南就与秦岭缝合带（现过）冲突'),
    'org_altyn': ('limit',
                  '阿尔金 215 Ma 落在海里，228 与 201 都是陆：量下来是'
                  '「DEM 判深海 + 岸线也没盖住」只在这一帧成立，'
                  '参考点离 201 的陆地 1.1°——1° 栅格压在陆缘上的翻转，不是块放错'),
    'org_antarctic_peninsula': ('limit',
                                '南极半岛 120 Ma 那几帧没有岸线覆盖（PALEOMAP 把'
                                '南极拆成东南极/极冠/西南极三块，缝正好在半岛）'),
    # ── v2.159 换基准模型（Matthews2016）带来的新账 ────────────────
    'blk_northchina': ('conflict',
                       'M16 不认华北古地磁：168 Ma 给 47.6°，文献（Hou 2024）'
                       '37.5°，差 10–15°。换模型时把 RIGID 刚体表撤了，'
                       '这 5 行就从"过"变成"冲突"——这是换模型的代价，'
                       '不是新错误（PALEOMAP 同样差 10°，只是当年用 ΔR 硬掰过）'),
    'blk_southchina': ('conflict',
                       '同上，差 23°（M16 给 47.1°，文献 24.0°）。'
                       '两块差 12°、一次刚体旋转摊不平，所以按 B 方案撤掉 ΔR'),
    'blk_india': ('conflict',
                  'M16 在侏罗纪与实测吻合（1.5–1.7°），但在 228/120/85 三个'
                  '锚点上偏 7–8°。同一套旋转两头不能同时满足，取侏罗纪'
                  '（有实测的那一段）'),
    'bg2_sibumasu_indochina': ('conflict',
                               'M16 把 Sibumasu 与印支分在相距 2 200–3 300 km '
                               '的两个板上，而中三叠世之后它们是一块的。'
                               'M16 的东南亚拼贴比 PALEOMAP 松散'),
    'bg2_lhasa_qiangtang': ('conflict',
                            '同上：M16 的拉萨—羌塘在 120/100 Ma 相距 2 000–2 600 km，'
                            '班公—怒江闭合后不该如此'),
    'bg_beringia': ('limit', '白令陆桥的连通判定受块粒度限制（M16 把楚科奇细分）'),
    'bt_chubut': ('limit',
                  '丘布特 168/173 Ma：岸线判陆、DEM 判"挖开的水"（v=3），'
                  '画法上算海。南美南端那条岸线在两个产品之间差一格，'
                  'v2.156 的挖水规则在这里赢了岸线'),
    'bt_maevarano': ('limit',
                     '马埃瓦拉诺（马达加斯加西岸）73 Ma：同一类——岸线判陆、'
                     'DEM 是挖开的水。马达加斯加西岸宽不到 2 格，1° 栅格压不住'),
    'bt_ohio_ammonite': ('limit',
                         '西内陆菊石 93 Ma 判成陆：西部内陆海道在 1° 栅格与 '
                         'PALEOMAP 的 DEM 里那一段没有连成水道，'
                         '岸线又把那一片涂成陆。要修得靠 0.5° 栅格或一条手绘水道'),
    'bt_tetori': ('limit', '手取群落在日本海的格子边缘（1° 栅格）'),
    'lf_sichuan_red': ('climate', '四川红层：M16 下四川盆地纬度变化，干湿随之改变'),
    'sw_sundance': ('limit', '桑丹斯海在 M16 里被北美西岸的岸线盖住（1° 栅格）'),
    # ── v2.166 扩充生境期望后新露出来的两条 ────────────────────────
    # 两条都是**单源**：一条琥珀林（要 ≥750，实际 597）、一条红层
    # （要 ≤900，实际 1 040）。按台账的规矩单源不动地图（煤那种硬阈值岩性
    # 例外），所以它们停在「知道方向、缺第二条出处」的状态。
    'bt_amber_iberia': ('climate',
                        '伊比利亚早白垩琥珀林要 P ≥ 750，模型给 597：'
                        '这一带在 120 Ma 被画成半干旱疏林，而琥珀需要成林。'
                        '单源，缺第二条独立出处；同期欧洲（cent）是 830–886，'
                        '说明是这一块的局部偏干，不是整条带'),
    'bt_shaximiao': ('climate',
                     '四川自贡中侏罗红层（紫红色泥岩 + 钙质结核）要 ≤900，'
                     '模型给 1 040（常绿阔叶林）。与同块 120 Ma 的嘉定群红层'
                     '（lf_sichuan_red）方向一致，但两条不在同一片，'
                     '按「同块同片才动」的规矩不能合成一条'),
    'bt_fergana': ('limit',
                   '费尔干纳两问都差一点：193 Ma 的块归属——到自己的块 kaz '
                   '723 km、到塔里木南 254 km（差 469 > 400），因为它夹在天山'
                   '与塔里木之间，一个块的代表点装不下 1 500 km 的山系；'
                   '201 Ma 的生境——**格是对的**（911 mm / 暖温带混交林），'
                   '但同地体（sibe）只有 2 格，其中 1 格合格，面积份额 32%'
                   '差 1 个百分点到 33%（=一格）。两格的区分辨不出四分之一。'),
    # ── v2.170：区这一级的三条不符 ────────────────────────────────
    # 三条的共同形状：**格是对的，区里合格面积差一点到 25%**。都不是气候
    # 画错，也不是几何，是「跨带相（煤 / 红层）落在一个大区里」：
    # 煤只需要一小块常年积水的沼泽，不需要整片大陆都湿。
    'bt_damodar': ('limit',
                   '达莫达尔 201 Ma：格是对的（983 mm / 暖温带混交林），'
                   '但印度块 6 格里只有 1 格到 humid（22% < 25%）。'
                   '模型把印度其余 5 格放在 AI 0.5–1.0 的亚湿润带——'
                   '煤是**跨带相**，它要的是那一小片沼泽，不是整块地都湿。'
                   '25% 这条线对跨带相本来就偏严，记 limit 而不是硬压印度'),
    'bt_lufeng': ('limit',
                  '禄丰 201 Ma：格是对的（899 mm / 半干旱疏林），'
                  '但华南 9 格里只有 2 格到 semiarid（22% < 25%）。'
                  '红层是盆地内的氧化相，周围山地更湿——同一块地上'
                  '「盆地干、山地湿」在 1° 栅格里就是一格之差。'),
    'org_kopet_dagh': ('conflict',
                       '科佩特—达格要求 152 Ma 是浅海：DEM 给 +80 m 陆地、'
                       '岸线也没盖住，两个产品都说陆'),
}


def load(name):
    p = os.path.join(D, name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def rows_block(d):
    if not d:
        return []
    times = d.get('times') or []
    out = []
    for r in d.get('lat', []):
        # v2.158：ok 为 None = 该时刻离锚点 >10 Myr，只有内插值，不判。
        # 这类行不进退账表，但要在末尾报数，否则「少了 13 条」像是把账抹了。
        if r.get('ok') is not False:
            continue
        out.append(dict(judge='古纬度', id=r['id'], zh=r['zh'], ma=r['ma'],
                        want=r.get('want'), got=r.get('got'), d=r.get('d'),
                        tol=r.get('tol'), unit='°'))
    return out


def rows_simple(d, judge, want_k, got_k, unit):
    if not d:
        return []
    out = []
    for r in d.get('bad', []):
        out.append(dict(judge=judge, id=r['id'], zh=r['zh'], ma=r.get('ma'),
                        want=r.get(want_k), got=r.get(got_k),
                        d=None, tol=None, unit=unit))
    return out


def interp_count():
    d = load('block_lit_check.json') or {}
    return len([r for r in d.get('lat', []) if r.get('ok') is None])


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    rows = []
    rows += rows_block(load('block_lit_check.json'))
    rows += rows_simple(load('orogen_lit_check.json'), '造山带', 'exp', 'got', '')
    rows += rows_simple(load('litho_check.json'), '岩相', 'want', 'P', 'mm')
    _cp = load('climate_point_check.json')
    if _cp:
        for r in _cp.get('bad', []):
            if r.get('okP') is False:
                rows.append(dict(judge='区域气候', id=r['id'], zh=r['zh'],
                                 ma=r.get('ma'), want=r.get('wantP'),
                                 got=r.get('P'), d=None, tol=None, unit='mm'))
    for r in load('climate_point_check.json')['bad'] if load('climate_point_check.json') else []:
        if r.get('okT') is False:
            rows.append(dict(judge='区域气候', id=r['id'], zh=r['zh'], ma=r['ma'],
                             want=r.get('wantT'), got=r.get('T'), d=None,
                             tol=None, unit='°C'))
    # v2.165：产地的第四问——那里的环境对不对（生境）。只收 hard：
    # P 与 biome 都不过才算「地图把这里画成了另一种地方」；只一项不过的
    # soft 记在 habitat_check.json 里，在末尾报数（同「内插不判」的处理）。
    # v2.170：生境判据升到三级（cell / region / span），输出键从 hard/soft
    # 改成 bad，并带 kind。**三级全过才算过**，任何一条不过都进表。
    # kind 只决定「要修什么」，不决定算不算：
    #   regime 格错 → climate（区域降水/气候参数）
    #   region 区错（格对）→ 见下，逐条在 CAUSE 里写明
    #   spot   格错区对 → limit（分辨率）
    _h = load('habitat_check.json') or {}
    for r in _h.get('bad', []):
        rows.append(dict(judge='生境', id=r['id'], zh=r['zh'], ma=r.get('ma'),
                         want='/'.join(r.get('want') or []) or r.get('env'),
                         got='%s %s mm（区 %s 符合 %.0f%%）'
                             % (r.get('biome'), r.get('P'), r.get('reg_id'),
                                100 * (r.get('share') or 0)),
                         d=None, tol=None, unit='', kind=r.get('kind')))
    # v2.163：产地的第三问「落在哪块地上」。单独列，因为它与「是不是陆」
    # 「是不是同一块陆」是三个不同的断言，混在一起看不出是哪一问没过。
    _b = load('biota_check.json') or {}
    for r in _b.get('attr_bad', []):
        rows.append(dict(judge='块归属', id=r['id'], zh=r['zh'], ma=r.get('ma'),
                         want='/'.join(r.get('hint') or []),
                         got=r.get('att_near'), d=r.get('att_own_km'),
                         tol=None, unit='km'))
    for name, judge in (('biota_check.json', '产地'),
                        ('seaway_lit_check.json', '海道'),
                        ('biogeo_check.json', '生物地理')):
        d = load(name)
        for r in (d.get('bad', []) if d else []):
            rows.append(dict(judge=judge, id=r['id'], zh=r['zh'], ma=r.get('ma'),
                             want=r.get('exp'), got=r.get('got'), d=None,
                             tol=None, unit=''))

    seen, out = set(), []
    for r in rows:
        k = (r['judge'], r['id'], r['ma'], r['unit'])
        if k in seen:
            continue
        seen.add(k)
        c, note = CAUSE.get(r['id'], ('open', ''))
        r['cause'] = c
        r['note'] = note
        out.append(r)

    order = ['geom', 'climate', 'limit', 'conflict', 'data', 'judge', 'open']
    out.sort(key=lambda r: (order.index(r['cause']), r['judge'], r['id']))

    print('%-8s %-24s %5s %10s %10s  %s'
          % ('判据', '条目', 'Ma', '要求', '实得', '原因'))
    for r in out:
        print('%-8s %-24s %5s %10s %10s  %s'
              % (r['judge'], r['zh'][:22], r['ma'] if r['ma'] else '-',
                 r['want'], r['got'], r['cause']))

    from collections import Counter
    cnt = Counter(r['cause'] for r in out)
    print('\n合计不符 %d 条：' % len(out)
          + '  '.join('%s %d' % (k, cnt[k]) for k in order if cnt[k]))
    print('  geom   = 块位置（改它要重投影整块大陆，牵动拼合）')
    print('  climate= 气候模型参数（可以调，但有守卫）')
    print('  limit  = 分辨率/一维环流做不到')
    print('  conflict= 文献前提与所有模型冲突（不判，写明取舍）')
    h = load('habitat_check.json') or {}
    if False and h.get('soft'):
        print('\n另有 %d 条生境判据「一项过、一项不过」（P 或 biome 压在边界上，'
              '差 <15%%）：%s'
              % (len(h['soft']), '、'.join(sorted({x['zh'][:10]
                                                  for x in h['soft']}))))
    ni = interp_count()
    if ni:
        print('\n另有 %d 行古纬度只有**内插值**（离最近锚点 >10 Myr），列在'
              ' block_lit_check.json 里但不计：判一条 100 Myr 的直线，'
              '量的不是地图。' % ni)

    json.dump({'_doc': '对账总表：每条不符都有原因与处置。原因分类见 tools/reconcile.py。',
               'rows': out, 'count': dict(cnt)},
              open(os.path.join(D, 'reconcile_v1.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\n→ data/reconcile_v1.json')


if __name__ == '__main__':
    main()
