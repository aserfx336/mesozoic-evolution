# -*- coding: utf-8 -*-
"""物种缺口审计：把「文献/清单里应该有的属」和「库里实际有的属」对起来。

为什么要有这个：靠记忆和按类群搜，永远只能补到想得起来的那些。正确顺序是
先把每个化石单元的动物群清单**逐字**抄进 data/fauna_sheets/*.txt（附来源与年代），
再让脚本做差集——缺什么一目了然，而且可以复现、可以验收。

用法：
    python tools/species_audit.py            # 打印 + 写 docs/物种缺口报告.md
    python tools/species_audit.py --quiet    # 只写文件

清单文件格式（每个单元一个 .txt）：
    # unit: bt_xxx
    # zh: 中文名（地点，年代）
    # ma: 99-94
    # region: R60
    # source: 文献
    # note: 备注
    ---
    GenusA
    GenusB
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import guild_traits as GT
import range_manual as RM
import cn_species as CS

SHEET_DIR = os.path.join(ROOT, 'data', 'fauna_sheets')
CAT = os.path.join(ROOT, 'data', 'biota_catalog.json')
OUT = os.path.join(ROOT, 'docs', '物种缺口报告.md')

# 同物异名 / 旧组合 → 库里使用的属名
# 同物异名 → 本库采用的属名。**只放真正合并过的**，写错一条会让清单里的属
# 被静默改名后「查无此属」，看起来像没补。
# 2026-11-15 删掉 `'Rioarribasuchus': 'Poposaurus'`——前者是坚蜥类（原名
# Desmatosuchus chamaensis），后者是波波龙类，毫无关系；这条错映射让钦利组
# 清单里的 Rioarribasuchus 被改写成 Poposaurus 后整条消失。
SYN = {
    'Scaphonyx': 'Hyperodapedon',   # 斯卡弗鳄 = 异平齿龙
    'Syntarsus': 'Megapnosaurus',   # 被甲虫占用的旧名，2001 年改现名
    'Titanosaurus': 'Titanosauria', # 疑名，并入类群占位符
}

SKIP = re.compile(r'(indet|indeterminate|^cf\.|^aff\.|^sp\.|incertae|^[?])', re.I)


def norm(name):
    n = name.strip().strip('\u2018\u2019\'"')
    if n.startswith('~'):          # ~ 开头 = 只作记录，按范围排除（鱼类、现生属等）
        return None
    n = re.sub(r'\s+', ' ', n)
    if not n or SKIP.search(n):
        return None
    g = n.split(' ')[0]
    g = SYN.get(g, g)
    return g[:1].upper() + g[1:]


def parse_sheets():
    units = []
    for fn in sorted(os.listdir(SHEET_DIR)):
        if not fn.endswith('.txt'):
            continue
        path = os.path.join(SHEET_DIR, fn)
        meta, taxa, in_body = {}, [], False
        for line in io.open(path, encoding='utf-8'):
            s = line.rstrip('\n')
            if not in_body:
                if s.strip() == '---':
                    in_body = True
                    continue
                m = re.match(r'^#\s*(\w+):\s*(.*)$', s)
                if m:
                    meta[m.group(1)] = m.group(2).strip()
                continue
            if not s.strip() or s.lstrip().startswith('#'):
                continue
            for tok in re.split(r'[,;]', s):
                g = norm(tok)
                if g and g not in taxa:
                    taxa.append(g)
        ma = meta.get('ma', '')
        try:
            lo, hi = [float(x) for x in re.split(r'[-–~]', ma)]
        except Exception:
            lo, hi = None, None
        units.append({'file': fn, 'id': meta.get('unit', fn[:-4]), 'zh': meta.get('zh', ''),
                      'ma': (lo, hi), 'source': meta.get('source', ''),
                      'scope': meta.get('scope', 'local'), 'taxa': taxa})
    return units


def rng(n):
    return CS.RANGE.get(n) or RM.RANGE.get(n)


def main():
    quiet = '--quiet' in sys.argv
    fix = '--fix' in sys.argv
    cat = json.load(io.open(CAT, encoding='utf-8'))
    by_id = {i['id']: i for i in cat['items']}

    # 属 → 挂靠的生物群 id 列表（去重）
    where = {}
    for it in cat['items']:
        for t in it.get('taxa') or []:
            where.setdefault(t, set()).add(it['id'])

    if fix:
        units0 = parse_sheets()
        changed = []
        for u in units0:
            it = by_id.get(u['id'])
            if not it:
                continue
            for g in u['taxa']:
                if g in GT.TRAITS and rng(g) and g not in it['taxa']:
                    it['taxa'].append(g)
                    changed.append((u['id'], g))
        if changed:
            json.dump(cat, io.open(CAT, 'w', encoding='utf-8', newline='\n'),
                      ensure_ascii=False, indent=1)
        for uid, g in changed:
            print('补挂 %-18s %s' % (uid, g))
        print('共补挂 %d 条\n' % len(changed))
        where = {}
        for it in cat['items']:
            for t in it.get('taxa') or []:
                where.setdefault(t, set()).add(it['id'])

    units = parse_sheets()
    rows, all_missing, unattached, no_range, mis_window = [], {}, [], [], []

    for u in units:
        miss = []
        for g in u['taxa']:
            if g not in GT.TRAITS:
                miss.append(g)
                all_missing.setdefault(g, []).append(u['id'])
                continue
            r = rng(g)
            if not r:
                no_range.append((g, u['id']))
                continue
            glo, ghi = max(r), min(r)
            bids = where.get(g, set())
            if not bids:
                unattached.append((g, u['id']))
                continue
            # 挂靠的生物群年代是否与属区间相交
            ok = False
            for b in bids:
                bm = by_id.get(b, {}).get('ma')
                if bm and not (min(bm) > glo or max(bm) < ghi):
                    ok = True
                    break
            if not ok:
                mis_window.append((g, u['id'], '、'.join(sorted(bids)[:3]), (glo, ghi)))
        cov = (len(u['taxa']) - len(miss)) / max(1, len(u['taxa']))
        rows.append((u['id'], u['zh'], u['ma'], len(u['taxa']), len(miss), cov, miss, u['scope']))

    # 六类：属区间与所挂生物群 ma 逐位相同 —— 疑似「拿生物群年代当属年代」
    bound = []
    for it in cat['items']:
        bm = it.get('ma')
        if not (isinstance(bm, list) and len(bm) == 2):
            continue
        for t in it.get('taxa') or []:
            r = rng(t)
            if r and (max(r), min(r)) == (max(bm), min(bm)):
                bound.append((t, it['id'], '%g–%g' % (max(bm), min(bm))))
    bm_of = {i['id']: i.get('ma') for i in cat['items']}
    bound = sorted({(g, b, rg, abs(bm_of[b][0] - bm_of[b][1])) for g, b, rg in set(bound)})

    # 七类：性状四字段完整性（食性 / 觅食层 / 可靠度 / 体重）
    bad_trait = []
    for g, v in GT.TRAITS.items():
        zh, m, diet, browse, clade, conf = v[0], v[1], v[2], v[3], v[4], v[5]
        if diet not in ('herb', 'carn', 'insect', 'pisc', 'omni'):
            bad_trait.append((g, '食性取值非法 ' + str(diet)))
        if browse not in (0, 1, 2, 3):
            bad_trait.append((g, '觅食层非法 ' + str(browse)))
        if conf not in ('species', 'clade', 'analog'):
            bad_trait.append((g, '可靠度非法 ' + str(conf)))
        if not isinstance(m, (int, float)) or m <= 0:
            bad_trait.append((g, '体重非正 ' + str(m)))

    # 九类：非属级条目是否已登记进 NON_GENUS
    # 为什么要查：`guild.is_attested()` 靠 `NON_GENUS` 区分「属」与「类群占位符」。
    # 新加一个占位符（如 "Kota sauropodomorph"）却忘了登记，它就会被当成真属、
    # 托底到最小可维持密度，在地图上变成一个永远在场的假物种。
    # 这里按「名字形态」兜一遍：小写开头、带 tracks/like、超过两个词、
    # 或第二个词是类群俗名 —— 命中且未登记就报出来。
    _GENUS_WORDS = {'tracks', 'thyreophoran', 'ornithischian', 'sauropod',
                    'theropod', 'dinosaur', 'oviraptorosaurs', 'pterosaurs',
                    'titanosaurs', 'ceratopsian', 'hadrosaur', 'ankylosaur'}
    non_genus_missing = []
    for g in GT.TRAITS:
        ks = g.strip()
        parts = ks.split()
        looks = (not ks[:1].isupper() or len(parts) > 2
                 or ' tracks' in ks or 'like' in ks.lower()
                 or (len(parts) == 2 and parts[1].lower() in _GENUS_WORDS))
        if looks and ks not in GT.NON_GENUS:
            non_genus_missing.append(g)
    non_genus_orphan = sorted(n for n in GT.NON_GENUS if n not in GT.TRAITS)

    # 十类：逐条「属 × 单元」的年代相交检查
    # 第四类是属级判定（只要有一个挂靠单元相交就算过关），会漏掉「同一属既挂对了
    # 一处、又挂错了一处」的情况。这里逐对算：属区间与该单元窗口不相交 = 这条挂靠
    # 一定是误归（如 PBDB 把 Triceratops 记进恐龙公园组），要删掉那一条，不是改年代。
    # RANGE 方向校验：格式是 (较老, 较新)，第一个数必须 >= 第二个数。
    # 写反会让 guild.clade_ok_in_frame 的判定区间变成空集
    # （`(hi-2) <= ma <= (lo+2)` 里 lo/hi 互换后 hi<lo，区间不存在），
    # 属从此任何帧都不出场，而其它每一项检查都照常通过——只能靠这条抓。
    # 2026-11-16：Nemegtomaia 写成 (66,75) 踩过一次。
    dir_bad = []
    for _tbl, _nm in ((RM.RANGE, 'range_manual'), (CS.RANGE, 'cn_species')):
        for _k, _v in _tbl.items():
            if isinstance(_v, (tuple, list)) and len(_v) == 2 and _v[0] < _v[1]:
                dir_bad.append((_nm, _k, tuple(_v)))

    pair_bad = []
    for it in cat['items']:
        bm = it.get('ma')
        if not (isinstance(bm, list) and len(bm) == 2):
            continue
        for t in it.get('taxa') or []:
            r = rng(t)
            if not r:
                continue
            if min(r) > max(bm) + 0.1 or max(r) < min(bm) - 0.1:
                pair_bad.append((t, it['id'], '%g–%g' % (max(bm), min(bm)),
                                 '%g–%g' % (max(r), min(r))))

    L = ['# 物种缺口报告', '',
         '由 `tools/species_audit.py` 生成。清单来源见 `data/fauna_sheets/` 各文件头部。',
         '口径：只比到属；清单里的 `indet. / cf. / sp.` 记录无法入库，已在解析时剔除。', '',
         '## 一、单元覆盖率', '',
         '| 单元 | 层位 | 窗口 (Ma) | 范围 | 清单属数 | 缺 | 覆盖率 |',
         '|---|---|---|---|---|---|---|']
    for uid, zh, ma, n, miss, cov, _, scope in rows:
        L.append('| %s | %s | %s | %s | %d | %d | %.0f%% |'
                 % (uid, zh, ('%g–%g' % ma) if ma[0] else '?',
                    '本地' if scope == 'local' else '非本地', n, miss, cov * 100))

    L += ['', '## 二、清单里有、库里没有的属', '']
    if all_missing:
        L += ['| 属 | 出现在 |', '|---|---|']
        for g, us in sorted(all_missing.items()):
            L.append('| %s | %s |' % (g, '、'.join(us)))
    else:
        L.append('无。')
    L += ['', '## 三、有性状有年代，但没挂任何生物群（永不进场）', '']
    if unattached:
        L += ['| 属 | 首次出现于清单 |', '|---|---|']
        for g, u in sorted(set(unattached)):
            L.append('| %s | %s |' % (g, u))
    else:
        L.append('无。')
    L += ['', '## 四、属区间与所挂生物群窗口不相交（进不了场）', '']
    if mis_window:
        L += ['| 属 | 清单 | 所挂 | 属区间 |', '|---|---|---|---|']
        for g, u, bs, rg in sorted(set(mis_window)):
            L.append('| %s | %s | %s | %g–%g |' % (g, u, bs, rg[0], rg[1]))
    else:
        L.append('无。')
    L += ['', '## 五、有性状但缺独立年代', '']
    if no_range:
        L += ['| 属 | 清单 |', '|---|---|']
        for g, u in sorted(set(no_range)):
            L.append('| %s | %s |' % (g, u))
    else:
        L.append('无。')
    # 已核登记表：data/range_reviewed.json（由 tools/check_unbound.py 的批次核对产生）
    _rev = {}
    _p = os.path.join(ROOT, 'data', 'range_reviewed.json')
    if os.path.exists(_p):
        import json as _json
        _d = _json.load(io.open(_p, encoding='utf-8'))
        for _r in _d.get('reviewed', []):
            _rev[_r['genus']] = '已核'
        for _r in _d.get('pending', []):
            _rev[_r['genus']] = '待查'
    L += ['', '## 六、属区间与所挂生物群 ma 完全一致（疑似未解绑）', '',
          '属级年代必须独立于生物群。下面这些属的 `[hi, lo]` 与其生物群的 `ma` 逐位相同，',
          '要么是巧合（该属仅产于该组且研究恰好给出同一区间），要么是拿生物群年代顶替了属年代。',
          '逐条回原始描述核对，确认是前者才能留。', '']
    wide = [x for x in bound if x[3] > 10]
    narrow = [x for x in bound if x[3] <= 10]
    L += ['**高优先（生物群窗口 > 10 Myr，几乎不可能是巧合，共 %d 条）：**' % len(wide), '']
    if wide:
        L += ['| 属 | 生物群 | 相同区间 | 窗口宽度 | 核对 |', '|---|---|---|---|---|']
        for g, b, rg, w in wide:
            L.append('| %s | %s | %s | %g Myr | %s |' % (g, b, rg, w, _rev.get(g, '待查')))
    else:
        L.append('无。')
    # 完整清单落成 JSON：报告里低优先只印前 60 条，核对工具需要全量。
    # (属, 生物群, 区间, 窗宽) —— 窗宽 > 10 为高优先。
    json.dump([{'genus': g, 'unit': b, 'range': rg, 'width': w}
               for g, b, rg, w in bound],
              io.open(os.path.join(ROOT, 'data', 'unbound_list.json'), 'w',
                      encoding='utf-8'), ensure_ascii=False, indent=1)
    L += ['', '**低优先（窗口 ≤ 10 Myr，可能是该组本身的沉积区间，共 %d 条）：**' % len(narrow), '',
          '同窗口窄区间的属只产自该组时，属区间与组区间相同是正常的，逐条抽查即可。', '']
    if narrow:
        L += ['| 属 | 生物群 | 相同区间 | 核对 |', '|---|---|---|---|']
        for g, b, rg, w in narrow[:60]:
            L.append('| %s | %s | %s | %s |' % (g, b, rg, _rev.get(g, '待查')))
        if len(narrow) > 60:
            L.append('| … | 其余 %d 条略 | |' % (len(narrow) - 60))
    L += ['', '## 七、性状四字段完整性', '']
    if bad_trait:
        L += ['| 属 | 问题 |', '|---|---|']
        for g, why in sorted(bad_trait):
            L.append('| %s | %s |' % (g, why))
    else:
        L.append('全部合法。')
    # 八类：清单属的实际进场率（读 guild_v1.json）
    gp = os.path.join(ROOT, 'data', 'guild_v1.json')
    sheet_genera = sorted({g for u in units for g in u['taxa'] if g in GT.TRAITS})
    L += ['', '## 八、清单属的进场率', '']
    if os.path.exists(gp):
        gj = json.load(io.open(gp, encoding='utf-8'))
        seen = set()
        for f in gj['frames']:
            for r in f['regions']:
                for row in r['sp']:
                    seen.add(row[0])
        absent = [g for g in sheet_genera if g not in seen]
        data_bad = [g for g in absent if not rng(g)]
        L += ['清单内属 %d 个，实际进场 %d 个，进场率 **%.0f%%**。'
              % (len(sheet_genera), len(sheet_genera) - len(absent),
                 (len(sheet_genera) - len(absent)) * 100.0 / max(1, len(sheet_genera))), '']
        if absent:
            L += ['| 未进场属 | 判定 |', '|---|---|']
            for g in absent:
                why = '缺独立年代' if g in data_bad else '竞争淘汰（同生态位被同化）'
                L.append('| %s | %s |' % (g, why))
        else:
            L.append('全部进场。')
    else:
        L.append('未找到 guild_v1.json，先跑 `python tools/guild.py`。')

    L += ['', '## 九、非属级条目的登记（`NON_GENUS`）', '',
          '`guild.is_attested()` 给「本区挖到的属」托底到最小可维持密度，',
          '靠 `guild_traits.NON_GENUS` 把类群占位符（Titanosauria、titanosaurs、',
          '`theropod tracks` 等）排除在外。新加占位符必须同步登记，否则它会被当成真属托底，',
          '变成一个永远在场的假物种。', '']
    if non_genus_missing:
        L += ['| 疑似非属级但未登记 |', '|---|']
        L += ['| %s |' % g for g in non_genus_missing]
    else:
        L.append('无。')
    if non_genus_orphan:
        L += ['', '登记了但库里没有的条目（拼写/已删属）：', '']
        L += ['- %s' % g for g in non_genus_orphan]

    L += ['', '## 十、逐条「属 × 单元」的年代相交（疑似误归）', '',
          '第四类只判「这个属有没有挂对至少一个单元」；这里逐对判「这一条挂靠本身对不对」。',
          '不相交说明这条记录一定是误归（PBDB 常见：把 Maastrichtian 的属记进 Campanian 的组），',
          '**处理办法是从该单元的 taxa 里删掉它，不是改年代**。', '']
    if pair_bad:
        L += ['共 %d 条。' % len(pair_bad), '',
              '| 属 | 单元 | 单元窗口 | 属区间 |', '|---|---|---|---|']
        for t, b, bm, rg in sorted(pair_bad):
            L.append('| %s | %s | %s | %s |' % (t, b, bm, rg))
    else:
        L.append('无。')

    L += ['', '---', '',
          '覆盖率 100% 不等于做完：清单本身可能不全。补完一个单元后，',
          '要回到 SOP 第二步换一份**更新的综述或新种索引**，再重跑本脚本。', '']

    # ── 永不出场：属窗口与它所在单元的全部落帧都不相交 ──────────────
    # `guild.clade_ok_in_frame` 的判据是「较新 − 2 ≤ 帧 ≤ 较老 + 2」。
    # 若单元的每一帧都在窗外，这个属永远不会以 own 身份出现在本单元，
    # 只会以借调身份飘到别处。这与「窗口不相交」不是一回事——后者查的是
    # 「属区间与单元 ma 是否重叠」，两者可以「刚刚擦到」而仍然一帧不进：
    # bt_dsungaria 的 Dsungaripterus（125–120）对单元 [133,125] 有触点，
    # 不报警，但单元的 133/128 两帧都落在它的窗（118–127）之外。
    PAD9 = 2.0
    never = []
    _p = os.path.join(ROOT, 'data', 'biota_regions_v1.json')
    if os.path.exists(_p):
        _br = {x['id']: x for x in json.load(io.open(_p, encoding='utf-8'))['items']}
        for it in cat['items']:
            ats = [a[0] for a in (_br.get(it['id'], {}).get('at') or [])
                   if isinstance(a[0], int)]
            if not ats:
                continue
            for g in it.get('taxa') or []:
                if g not in GT.TRAITS:
                    continue
                r = rng(g)
                if not r:
                    continue
                glo, ghi = max(r), min(r)
                if not any(ghi - PAD9 <= f <= glo + PAD9 for f in ats):
                    never.append((it['id'], g, (glo, ghi), tuple(ats[:4])))
    if never:
        L += ['', '---', '',
              '## 九、永不出场（属窗口与单元落帧完全不相交）', '',
              '这些属挂在单元上，但单元的每一帧都落在属的出场窗（±2 Myr）之外——',
              '它们永远不会以 `own` 身份出现在本单元，只可能以借调身份飘到别处。',
              '**成因两类**：单元年代写错（整批属都进不去）／属挂错了单元（单个属）。', '']
        for uid, g, rg, ats in sorted(set(never)):
            L.append('- `%s` @ `%s`：属 %d–%d，单元帧 %s'
                     % (g, uid, rg[0], rg[1], '、'.join(map(str, ats))))
        L.append('')

    io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    if not quiet:
        for uid, zh, ma, n, miss, cov, ms, scope in rows:
            print('%-22s %-6s %3d 属  缺 %2d  %.0f%%  %s'
                  % (uid, '本地' if scope == 'local' else '非本地', n, miss, cov * 100, ', '.join(ms[:6])))
        print('\n清单里有库里没有：%d 属' % len(all_missing))
        print('未挂生物群：%d ／ 窗口不相交：%d ／ 缺年代：%d'
              % (len(set(unattached)), len(set(mis_window)), len(set(no_range))))
        # 只统计 status 明确为「已核」的；pending 的也在 _rev 里，但值是「待查」
        _ok = len([x for x in bound if _rev.get(x[0]) == '已核'])
        print('疑似未解绑：%d（宽窗 %d；已核 %d / 待查 %d）／ 性状非法：%d'
              % (len(bound), len([x for x in bound if x[3] > 10]),
                 _ok, len(bound) - _ok, len(bad_trait)))
        # 键形态：TRAITS 的键必须是**属级**（单字、首字母大写）。
        # 种级双名（带空格）与占位短语（小写开头）会被 guild 当成独立条目
        # 计进物种数，同一只动物算两次；'theropod tracks' 这类遗迹占位
        # 还会真的占掉一个名额。2026-11-16 清过 24 个种级 + 4 个占位。
        _badkey = [k for k in GT.TRAITS
                   if (' ' in k) or (k and k[0].islower())]
        print('TRAITS 键非属级：%d %s' % (len(_badkey), _badkey[:5] if _badkey else ''))
        print('RANGE 方向写反：%d %s' % (len(dir_bad), dir_bad[:4] if dir_bad else ''))
        _nv = sorted(set(never))
        print('永不出场：%d %s' % (len(_nv), [x[1] for x in _nv[:4]] if _nv else ''))
        print('→', OUT)


if __name__ == '__main__':
    main()
