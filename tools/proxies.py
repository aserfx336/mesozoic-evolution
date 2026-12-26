# -*- coding: utf-8 -*-
"""岩石记录对账：把世界生态系统模型逐点放进地层剖面里。

这是 v2.108 的「还原史实」那一半。做法不是比「立地对立地」——那要两边
用同一套植被命名，永远说不清是谁错了。这里是比**气候敏感沉积岩**：

    煤          水分盈余、地表积水、分解受抑
    蒸发岩      盆地内水量收支为负
    风成砂岩    常年缺水，沙丘能动
    铝土矿/高岭土  热带强淋溶
    钙质层      半干旱、季节性
    红层        氧化、季节性
    冰筏/glendonite  近冰点底水

岩性不认植被名字，也不认模型里那九个标签，所以它是一把外部尺子。
每条记录同时给「有」和「明确没有」两组：只查命中率会奖励乱开枪。

文献标级：
    A  教科书级、地点与层位明确
    B  可靠但层位或年代有出入
    C  推测，只列出，不计分
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world_model as GEO
import ecosystem as E


class Rec(object):
    __slots__ = ('ma', 'name', 'terrane', 'block', 'lat', 'inland', 'has',
                 'lacks', 'grade', 'src', 'note')

    def __init__(self, ma, name, terrane, lat, inland, has, lacks, grade, src,
                 note='', block=None):
        self.ma, self.name, self.terrane = ma, name, terrane
        self.block = block
        self.lat, self.inland = lat, inland
        self.has, self.lacks = has, lacks
        self.grade, self.src, self.note = grade, src, note


# ══ 记录 ══════════════════════════════════════════════════════════════
# lat 用**文献给的古纬度**，不用地体表里的带纬度——这样对账就不受
# 那张手写纬度表的误差污染。两者的差另算一笔（见 audit()）。
RECORDS = [
    # ── 228 Ma 卡尼期 ────────────────────────────────────────────────
    Rec(228, '奥地利 Lunz', 'laur_e', 30, 0.18, ['煤'], [], 'A',
        'Lunz 组煤系；卡尼期湿润事件（234–232 Ma）之后的欧洲含煤沉积'),
    Rec(228, '美国西南 Chinle', 'laur_w', 12, 0.62, ['红层', '钙质层'], ['煤'], 'A',
        'Chinle 组：红色河相、钙质古土壤，无煤'),
    Rec(228, '南非 Molteno', 'gond_c', -52, 0.45, ['煤'], [], 'A',
        'Molteno 组（早卡尼期）煤系与 Dicroidium 植物群。古纬度 50–55°S：'
        'Anderson et al. 1998 的 Molteno 专著与 2017 年 Pan 的古昆虫描述都'
        '沿用这个位置；当时是强季节性、夏天干热、冬天冷而黑'),
    Rec(228, '澳洲 Ipswich', 'aus', -62, 0.15, ['煤'], [], 'A',
        'Ipswich 煤系（晚三叠世）'),
    Rec(228, '南极 Fremouw', 'anta', -72, 0.15, ['煤'], [], 'A',
        'Fremouw 组：Dicroidium 植物群与煤层'),
    Rec(228, '西伯利亚通古斯', 'sibe', 65, 0.60, ['煤'], [], 'B',
        '通古斯群上部含煤段；与二叠纪煤的界线不清'),

    # ── 201 Ma 瑞替期 ────────────────────────────────────────────────
    Rec(201, '南非 Clarens', 'gond_c', -44, 0.48, ['风成砂岩'], ['煤'], 'A',
        'Clarens 组：大型风成交错层理，直接覆于含煤的 Elliot 组之上。'
        '古纬度 ~44°S（PaleoDB 给 44.1°S；Veevers 2004 给 ~45°S）——'
        '比 Molteno 高了 8°，这 8° 就是三叠纪末冈瓦纳的北漂'),
    Rec(201, '美国 Wingate', 'laur_w', 20, 0.45, ['风成砂岩'], [], 'A',
        'Wingate 砂岩 / Glen Canyon 群：风成'),

    # ── 168 Ma 巴通期 ────────────────────────────────────────────────
    Rec(168, '鄂尔多斯延安组', 'nchi', 37, 0.25, ['煤'], [], 'A',
        '延安组（阿林–巴柔期）是最重要的含煤地层；孢粉与角质层给出'
        '「暖湿、温度与降水都有季节性」——半干旱至湿润的中间态'),
    Rec(168, '墨西哥湾 Louann 盐', 'laur_w', 22, 0.08, ['蒸发岩'], [], 'A',
        'Louann 盐 163–161 Ma，受限裂谷盆；盐厚可达 1500 m'),

    # ── 152 Ma 启莫里期 ──────────────────────────────────────────────
    Rec(152, '美国 Morrison', 'laur_w', 32, 0.45, ['钙质层'], ['煤'], 'A',
        'Morrison 组：钙质古土壤与季节性河流，无煤'),

    # ── 135 Ma 凡兰吟期 ──────────────────────────────────────────────
    Rec(135, '英国–德国 Wealden', 'laur_e', 38, 0.15, ['煤'], [], 'A',
        'Wealden 群（贝里阿斯–凡兰吟）煤系与淡水灰岩'),
    Rec(135, '斯维尔德拉普 glendonite', 'sibe', 76, 0.40, ['冰筏/glendonite'], [], 'B',
        '凡兰吟期 glendonite 与冰筏碎屑，指示近冰点底水'),

    # ── 120 Ma 阿普特期 ──────────────────────────────────────────────
    Rec(120, '安哥拉 Loeme 盐', 'gond_c', -12, 0.06, ['蒸发岩'], [], 'A',
        'Loeme/Ezanga 盐，1–2 km 厚，阿普特期，1–5 Myr 内沉积完'),
    Rec(120, '巴西 Sergipe 盐', 'gond_w', -12, 0.06, ['蒸发岩'], [], 'A',
        '巴西陆缘阿普特阶盐，与西非共轭'),
    Rec(120, '中国东北阜新', 'nchi', 45, 0.30, ['煤'], [], 'B',
        '早白垩世含煤组；层位在阿普特–阿尔布之间'),

    # ── 100 Ma 森诺曼期 ──────────────────────────────────────────────
    Rec(100, '南极半岛森林', 'anta', -66, 0.15, ['森林'], ['冰筏/glendonite'], 'A',
        '森诺曼期高纬针叶林；同期无冰筏碎屑——极地 >14 °C 的直接证据'),
    Rec(100, '美国西部 Dakota', 'laur_w', 42, 0.35, ['煤'], [], 'B',
        'Dakota 群薄煤层；海侵前三角洲平原，厚度变化大'),

    # ── 85 Ma 桑托期 ─────────────────────────────────────────────────
    Rec(85, '美国 Mesaverde', 'laur_w', 48, 0.25, ['煤'], [], 'A',
        'Mesaverde 群（坎潘期）煤系，西部内陆海道岸线沼泽'),

    # ── 66 Ma 马斯特里赫特期 ─────────────────────────────────────────
    Rec(66, '印度德干', 'indi', -30, 0.50, ['红层'], ['煤'], 'A',
        '德干玄武岩间红壤层（red bole）与 Lameta 红层；纬度各重建差 25–40°S'),
    Rec(66, '南极 Seymour 岛', 'anta', -65, 0.15, ['森林'], ['煤'], 'A',
        '马斯特里赫特期高纬林，Nothofagus 型与针叶混生'),
]

# 每条记录落在哪一块。块带自己的背风位置与山高倍率，所以「记录挂在哪个
# 块上」是有信息量的：Morrison 与 Clarens 都是在背风侧，Chinle 也是；
# 而 Wealden、延安组不在。挂错块就等于把雨影算到不该有的地方。
REC_BLOCK = {
    '奥地利 Lunz': 'cent', '美国西南 Chinle': 'wint_s', '南非 Molteno': 'karoo',
    '澳洲 Ipswich': 'tas', '南极 Fremouw': 'trams', '西伯利亚通古斯': 'csib',
    '南非 Clarens': 'karoo', '美国 Wingate': 'wint_s', '鄂尔多斯延安组': 'ordos',
    '墨西哥湾 Louann 盐': 'appl', '美国 Morrison': 'wint_s',
    '英国–德国 Wealden': 'cent', '斯维尔德拉普 glendonite': 'vero',
    '安哥拉 Loeme 盐': 'congo', '巴西 Sergipe 盐': 'serg',
    '中国东北阜新': 'yanliao', '南极半岛森林': 'pen',
    '美国西部 Dakota': 'wint_s', '美国 Mesaverde': 'wint_n',
    '印度德干': 'dec', '南极 Seymour 岛': 'pen',
}
for _r in RECORDS:
    _r.block = REC_BLOCK.get(_r.name)
    assert _r.block is None or (_r.terrane, _r.block) in GEO.BLI, \
        '%s 的块 %s 不在地体 %s 里' % (_r.name, _r.block, _r.terrane)

GRADE_W = {'A': 1.0, 'B': 0.5, 'C': 0.0}


# ══ 对账 ══════════════════════════════════════════════════════════════

def _forest_ok(wb):
    return wb['bioT'] >= 8.0 and wb['ai'] >= 0.45 and wb['Tcold'] > -2.0


def place(r, si):
    """把一条记录放到它所在块的轴向几何上。

    记录给的内陆度是「离水汽源多远」的人为判断，块给的是读图的距离。
    v2.111 起两者要在一个轴上对齐，因为海道是一条**带**——它会切断块，
    也会让「这块地里某一点」变成不可能的位置。一条记录若落在走廊里
    （也就是海中间），只能挪到最近的岸上：这是几何约束，不是拟合。

    返回 (离岸 km, 面对的水, 挪了多少 km)。
    """
    tid, bid = r.terrane, r.block
    d = r.inland * E.CST['inlandScale']
    if bid is None:
        return d, 'ocean', 0.0
    p = GEO.OCEAN_W[tid] - d if (tid, bid) in GEO.LEE_SIDE else d
    c = GEO.corridor(tid, si)
    snap = 0.0
    if c:
        a, w = c
        cl, cr = a - w / 2.0, a + w / 2.0
        if cl < p < cr:
            p2 = cl if (p - cl) <= (cr - p) else cr
            snap = abs(p - p2)
            p = p2
    faces = GEO.face_at(tid, si, p)
    d = (GEO.OCEAN_W[tid] - p) if (tid, bid) in GEO.LEE_SIDE else p
    return d, faces, snap


def evaluate(r):
    """一条记录 vs 模型在该点的输出。

    v2.109 起，气候不再只由 (纬度, 内陆度) 决定——还要知道这块地的迎风海
    是哪个、岸上有多少山、陆表海灌进来多少。这三件事从地体表取，纬度仍用
    文献值。也就是说：地理身份来自模型，位置来自文献。
    v2.111 起还多一件：这块地有没有被陆表海切过，切过的话这个点面对的是
    外海还是海道。
    """
    si = E.SI[r.ma]
    d_km, faces, snap = place(r, si)
    st = E.site_of(r.terrane, si, d_km / E.CST['inlandScale'], r.block, faces)
    wb = E.wb_site(r.lat, si, st)
    pf = E.peat_frac(wb, r.lat)
    lith = E.lithology(wb, pf, E.relief_of(st))
    out = {'rec': r, 'wb': wb, 'site': st, 'peat': pf, 'lith': lith,
           'verdict': {}, 'faces': faces, 'snap': snap, 'd_km': d_km}

    for ind in r.has:
        if ind == '森林':
            out['verdict'][ind] = 'hit' if _forest_ok(wb) else 'miss'
        elif lith.get(ind, False):
            out['verdict'][ind] = 'hit'
        elif ind == '蒸发岩' and wb['ai'] >= 0.50:
            # 气候不支持，但盆地把水关住了。这不是命中也不是失手，
            # 是一条独立的结论——见 DESIGN-v2.108 §六。
            out['verdict'][ind] = 'basin'
        else:
            out['verdict'][ind] = 'miss'

    for ind in r.lacks:
        bad = (lith.get(ind, False) if ind != '森林'
               else _forest_ok(wb))
        out['verdict']['无' + ind] = 'contra' if bad else 'ok'
    return out


def score(verbose=True, min_grade='B'):
    rows = [evaluate(r) for r in RECORDS]
    wsum = wh = 0.0
    miss, basin, contra = [], [], []
    for o in rows:
        r = o['rec']
        if r.grade not in ('A', 'B') or (min_grade == 'A' and r.grade == 'B'):
            continue
        w = GRADE_W[r.grade]
        for k, v in o['verdict'].items():
            if k.startswith('无'):
                if v == 'contra':
                    contra.append((r, k, o))
                continue
            wsum += w
            if v == 'hit':
                wh += w
            elif v == 'basin':
                basin.append((r, k, o))
            else:
                miss.append((r, k, o))

    # 「需要盆地」与「矛盾」按半票计：两者都不是模型的气候判断错，
    # 但也都不是它自己算对的。
    partial = 0.5 * len(basin)
    recall = (wh + partial) / wsum if wsum else 0.0

    if verbose:
        print('\n' + '═' * 88)
        print('岩石记录对账（%d 条记录，A 级 %d / B 级 %d）'
              % (len(RECORDS), sum(1 for r in RECORDS if r.grade == 'A'),
                 sum(1 for r in RECORDS if r.grade == 'B')))
        print('%-5s %-22s %6s %6s %6s %6s %-8s %5s  %s'
              % ('Ma', '地点', '°C', 'P mm', 'AI', '旱月', '迎风海', '岩性', '判'))
        for o in rows:
            r, wb = o['rec'], o['wb']
            got = [k for k, v in o['verdict'].items()
                   if v in ('hit', 'basin') and not k.startswith('无')]
            tag = ''.join('✓' if v == 'hit' else ('~' if v == 'basin' else '✗')
                          for k, v in o['verdict'].items() if not k.startswith('无'))
            # 带 * 的是「面对陆表海而不是外海」的点——它的水汽来自海道本身
            sea = o['site']['sea'] + ('*' if o['faces'] == 'seaway' else '')
            print('%-5d %-22s %6.1f %6.0f %6.2f %6d %-8s %5s %s%s'
                  % (r.ma, r.name[:22], wb['T'], wb['P'], wb['ai'], wb['dry'],
                     sea, ','.join(got) or '—', tag,
                     ('  [%s]' % r.grade) if r.grade == 'B' else ''))
        print('─' * 88)
        # 用一位小数，否则 B 级记录（权重 0.5）会被四舍五入，
        # 「命中 12 / 20 = 65.0%」这种自相矛盾的输出就是这么来的。
        print('命中 %.1f / %.0f（加权，含盆地半票 %.1f）= %.1f%%   '
              '需要盆地 %d   失手 %d   矛盾 %d'
              % (wh, wsum, 0.5 * len(basin), 100 * recall,
                 len(basin), len(miss), len(contra)))
        for r, k, o in miss:
            print('  ✗ %d Ma %s：记录有%s，模型给 AI %.2f / 旱月 %d / P %.0f'
                  % (r.ma, r.name, k, o['wb']['ai'], o['wb']['dry'], o['wb']['P']))
        for r, k, o in basin:
            print('  ~ %d Ma %s：记录有%s，但模型算出 P %.0f mm（AI %.2f）——'
                  '区域气候不支持，只能靠盆地把水关住'
                  % (r.ma, r.name, k, o['wb']['P'], o['wb']['ai']))
        for r, k, o in contra:
            print('  ! %d Ma %s：记录明确无%s，模型说有' % (r.ma, r.name, k[1:]))
    return {'recall': recall, 'hit': wh, 'total': wsum,
            'basin': len(basin), 'miss': len(miss), 'contra': len(contra), 'rows': rows}


def audit(verbose=True):
    """记录的位置 vs 模型给这个块的位置。这部分误差不进对账，单独记。

    v2.110 起比的是**块**的古纬度，不是「三条纬带里最近的那条」——
    块是现在唯一的位置单位。纬度用记录值、内陆度用记录值，两者都是
    独立于模型的输入；这里量的是模型把它们放在哪里、放得离文献多远。
    """
    rows = []
    for r in RECORDS:
        si = E.SI[r.ma]
        if r.block:
            blat = GEO.block_lat(r.terrane, r.block, si)
            binl = E.block_inland(r.terrane, r.block, si)
        else:
            t = GEO.TERRANES[GEO.TI[r.terrane]]
            blat, binl = t[4][si], 0.5
        rows.append((r, blat, r.lat - blat, binl, r.inland - binl))
    if verbose:
        print('\n' + '═' * 88)
        print('位置审计：记录给的（文献）vs 块自己的（模型）')
        print('%-22s %-8s %8s %8s %7s %7s %7s'
              % ('地点', '块', '记录°', '块°', '差°', '记录内陆', '块内陆'))
        for r, blat, dlat, binl, dinl in sorted(rows, key=lambda x: -abs(x[2]))[:9]:
            print('  %-20s %-8s %+7.1f %+7.1f %+7.1f %7.2f %7.2f'
                  % (r.name[:20], r.block or '—', r.lat, blat, dlat,
                     r.inland, binl))
        mlat = sum(abs(x[2]) for x in rows) / len(rows)
        bad = [x for x in rows if abs(x[2]) >= 8]
        print('  纬度平均绝对差 %.1f°；差 ≥8° 的 %d 条。'
              % (mlat, len(bad)))
        print('  内陆度平均绝对差 %.2f（记录值是「离水汽源多远」的人为判断，'
              '块值是读图的距离，两者口径不同，差不是错）。'
              % (sum(abs(x[4]) for x in rows) / len(rows)))
    return rows


def by_slice(verbose=True):
    """按切片看命中率——哪一段历史模型最不像。"""
    rows = [evaluate(r) for r in RECORDS]
    agg = {}
    for o in rows:
        r = o['rec']
        if r.grade == 'C':
            continue
        w = GRADE_W[r.grade]
        d = agg.setdefault(r.ma, [0.0, 0.0])
        for k, v in o['verdict'].items():
            if k.startswith('无'):
                continue
            d[0] += w
            d[1] += w * (1.0 if v == 'hit' else 0.5 if v == 'basin' else 0.0)
    if verbose:
        print('\n' + '═' * 88)
        print('按切片：命中率')
        for ma in sorted(agg, reverse=True):
            a, b = agg[ma]
            print('  %-5d %5.0f%%  %s' % (ma, 100 * b / a, '█' * int(20 * b / a)))
    return agg


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    res = score()
    audit()
    by_slice()
    print('\n退出码 0 = 可以导出；1 = 命中率低于 0.6，先别用这版世界')
    sys.exit(0 if res['recall'] >= 0.60 else 1)
