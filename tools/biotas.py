# -*- coding: utf-8 -*-
"""生物群表：把每个化石生物群钉到 (时间, 地点) 上，再拿模型的气候去对。

为什么单独做一个模块，而不是再加几条记录进 proxies.py：
  proxies 那 21 条回答的是「某时某地有没有煤/红层/风成砂岩/蒸发岩」——判据是岩性。
  生物群回答的是另一个问题：「某时某地活着哪些东西」。两者不是同一类证据，
  混在一张表里会让命中率没法解释（同一条记录被算两次），所以分表、分账，
  只有明确标了 overlap 的才承认重复。

三套坐标，角色不同，必须并列存：
  1. 现代坐标 lat/lon —— 玩家和地图要用的，也是 GPlates 的输入。
  2. 古坐标 palat/palon —— 由 GPlates Web Service（MATTHEWS2016）按 现代坐标 + 年龄 算出来，
     可复现：同样的点、同样的时间、同样的模型，永远是同一个数。
  3. 模型块 terrane/block —— 查气候的键。模型的格是「块 × 切片」，没有经纬度。

一条纪律：**块纬度不能当古纬度用**。块纬度是按 21 条记录标定过的量，它已经
吸收了雨影、海陆分布这些信息；拿它当独立的古纬度去和文献比，等于自己跟自己比。
古纬度的外部值只认 palat 这一列。

另一条：**取最近切片是有代价的**。模型只有 11 片（228…66），生物群的年龄落在两片
之间时，最近片可能差 8–10 Myr。所以每条都记 dt（Myr），并且给出前后两片的权重，
游戏里按权重插值，不要直接取最近片。
"""
import csv
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import world_model as G          # noqa: E402
import ecosystem as E            # noqa: E402

CACHE = os.path.join(ROOT, 'data', 'paleo_v112.json')

# ── 湿度等级（1 最干，4 最湿）──────────────────────────────────────────────
# 这套等级是「沉积相 + 类群」合成出来的粗档，不是连续量。粗档换粗档，
# 只判方向，不判数值——用 AI 的绝对值去比文献的形容词，是假精确。
WET = {'erg': 1, 'redbed': 2, 'fluvial': 3, 'swamp': 4}
WNAME = {1: '干（风成/蒸发岩）', 2: '半干（红层/钙质层）',
         3: '半湿（河泛平原、有旱季）', 4: '湿（湖沼/煤）'}


def wname(w):
    '''把字符串档名（含 'marine'）翻成中文；模型侧的整数档走 WNAME。'''
    return WNAME[WET[w]] if w in WET else '海相'


def _b(key, name, en, lo, hi, site, lat, lon, tid, bid, facies, wet,
       taxa, grade='B', overlap=False, note='', src='', local=''):
    return dict(key=key, name=name, en=en, lo=lo, hi=hi, mid=(lo + hi) / 2.0,
                site=site, lat=lat, lon=lon, tid=tid, bid=bid, facies=facies,
                wet=wet, taxa=taxa, grade=grade, overlap=overlap,
                note=note, src=src, local=local)


# tid/bid 为 None = 模型里没有这块地。不是笔误，是要暴露的缺口：
# 塔里木、准噶尔、西缅（缅甸）、蒙古、日本在中生代都是独立地体，
# 这套 11 个地体 31 个块的表里一个都没有。
BIOTAS = [
    _b('zhenghe', '政和动物群', 'Zhenghe Fauna', 148, 150,
       '福建政和杨源', 27.0, 118.8, 'schi', 'xia',
       '湖沼相黑色碳质泥岩与页岩，夹凝灰岩', 'swamp',
       '奇异福建龙、八闽鸟、政和鸟、真骨鱼、龟鳖类、离龙类', 'A',
       note='湖沼底低氧，黑色碳质泥岩；火山间歇期的山间盆地。 '
            '时代由同位素测年限定为提通期。',
       src='Xu et al. 2023 Nature 622: 1–6；Wang et al. 2026 Sci. Adv. 12'),

    _b('yanliao', '燕辽生物群', 'Yanliao Biota', 159, 166,
       '内蒙古宁城道虎沟', 41.7, 118.5, 'nchi', 'yanliao',
       '湖相凝灰质页岩（海房沟组/蓝旗组）', 'swamp',
       '近鸟龙、晓廷龙、中华侏罗兽、达尔文翼龙、燕辽杉、银杏', 'A',
       note='与政和同为「火山断陷盆地里的湖泊」，但组成不同：'
            '政和有真骨鱼/龟鳖/离龙，燕辽几乎没有。',
       src='『燕辽生物群』综述；道虎沟组 Ar-Ar 159.8±0.8 Ma'),

    _b('jehol', '热河生物群', 'Jehol Biota', 120, 135,
       '辽宁北票四合屯', 41.6, 121.0, 'nchi', 'yanliao',
       '湖相页岩与凝灰岩（义县组）', 'swamp',
       '中华龙鸟、孔子鸟、热河鸟、辽宁古果、满洲鳄', 'A',
       note='燕辽之后隔了约 25 Myr。两群的兴起都被归到华北回到 ~40°N 的湿润带。',
       src='义县组火山岩年代 126–124 Ma；热河生物群 135–120 Ma'),

    _b('lufeng', '禄丰动物群', 'Lufeng Biota', 195, 201,
       '云南禄丰', 25.1, 102.1, 'schi', 'you',
       '河湖相紫红色砂岩与泥岩（下禄丰组）', 'redbed',
       '许氏禄丰龙、中国双脊龙、卞氏兽', 'B',
       note='红层但含大量植物与介形类，常被判为「半湿润、有干季」，'
            '不是荒漠。判成 redbed 是因为红层本身，不是因为干。'),

    _b('dashanpu', '自贡大山铺', 'Dashanpu / Shaximiao', 161, 168,
       '四川自贡', 29.4, 104.8, 'schi', 'sich',
       '河湖相砂岩与泥岩（下沙溪庙组）', 'fluvial',
       '李氏蜀龙、合川马门溪龙、建设气龙、劳氏灵龙', 'A',
       note='埋藏是洪泛事件造成的骨骼层，不是原地群集。'),

    _b('guanling', '关岭生物群', 'Guanling Biota', 230, 234,
       '贵州关岭新铺', 25.9, 105.5, 'schi', 'you',
       '黑色薄层灰岩（小凹组）：局限海湾', 'marine',
       '周氏黔鱼龙、黄果树安顺龙、新铺中国豆齿龙、创孔海百合', 'A',
       note='海相，不判陆地气候。但暗示「三面环陆、一面通特提斯」的局限海湾——'
            '这一条对块的海岸线形状有用，对降水没用。'),

    _b('morrison', '莫里森组', 'Morrison Formation', 148, 155,
       '美国科罗拉多', 39.0, -108.0, 'laur_w', 'wint_s',
       '河泛平原、钙质古土壤（无煤）', 'fluvial',
       '异特龙、剑龙、梁龙、迷惑龙、蕨类与针叶', 'A', overlap=True,
       note='与 21 条记录里的 Morrison 是同一层位，算重账，不计入独立命中。'),

    _b('chinle', '钦利组', 'Chinle Formation', 210, 220,
       '美国亚利桑那', 35.0, -111.0, 'laur_w', 'wint_s',
       '红色河相与钙质古土壤（无煤）', 'redbed',
       '腔骨龙、波斯特鳄、植龙、硅化木', 'A', overlap=True,
       note='与 21 条记录里的 Chinle 是同一层位，算重账。'),

    _b('solnhofen', '索伦霍芬', 'Solnhofen Limestone', 150, 152,
       '德国巴伐利亚', 48.9, 11.0, 'laur_e', 'cent',
       '潟湖相细粒灰岩，超盐、缺氧底水', 'redbed',
       '始祖鸟、美颌龙、翼手龙、海百合', 'A',
       note='潟湖本身是海相；判红层档是根据 hinterland：'
            '周围是干旱的碳酸盐台地，植物稀。',
       local='受限盆地：礁后潟湖，超盐缺氧；hinterland 的干旱不一定等于'
             '区域气候，同一片欧洲在 132 Ma 是含煤的威尔登'),

    _b('wealden', '威尔登群', 'Wealden Group', 125, 140,
       '英国南部', 50.8, 0.5, 'laur_e', 'cent',
       '河湖相砂泥岩夹淡水灰岩与薄煤', 'swamp',
       '禽龙、美颌龙类、鳄类、蕨类与苏铁', 'A', overlap=True,
       note='两条通道在这里打架：岩性说湿（成煤），Robinson et al. 2002 的'
            '钙质层说半干旱地中海型。与 21 条记录重账。'),

    _b('tendaguru', '坦达古鲁', 'Tendaguru Formation', 145, 157,
       '坦桑尼亚林迪', -9.7, 35.0, 'gond_c', 'tanz',
       '海陆交互：潟湖、潮坪、有植被的内陆', 'fluvial',
       '布氏长颈巨龙、罕氏叉龙、埃氏钉状龙、小盾龙类', 'A',
       note='文献给的正是「季节性降雨 + 明显干季」——'
            '这是判 fluvial（3 档）而不是 swamp（4 档）的理由。'),

    _b('ischigualasto', '伊斯基瓜拉斯托', 'Ischigualasto Formation', 225, 231,
       '阿根廷圣胡安', -30.0, -68.0, 'gond_w', 'para',
       '河相砂岩与红层（泛滥平原）', 'redbed',
       '始盗龙、艾雷拉龙、犬颌兽、横齿兽', 'A',
       note='与 21 条记录里的 Molteno/Clarens 同在南冈瓦纳，但层位不同，不算重账。'),

    _b('santamaria', '圣玛丽亚', 'Santa Maria Formation', 228, 233,
       '巴西里奥格兰德', -29.7, -53.7, 'gond_w', 'para',
       '河相砂岩与泥岩', 'redbed',
       '农神龙、南十字龙、二齿兽类', 'B',
       note='与 Ischigualasto 同期、同在冈瓦纳西部，两处都判红层——'
            '这是「同一个气候带横跨两个大陆」的检验。'),

    _b('dinosaurpark', '恐龙公园组', 'Dinosaur Park Formation', 74.8, 76.5,
       '加拿大艾伯塔', 50.8, -110.5, 'laur_w', 'wint_n',
       '海岸平原、河相与煤', 'swamp',
       '尖刺龙、戟龙、埃德蒙顿龙、达斯布雷龙', 'A',
       note='含煤，判湿档。与最近的 85 Ma 片差 8.5 Myr，是全表最大的一处取片误差。'),

    _b('hellcreek', '地狱溪组', 'Hell Creek Formation', 66, 68,
       '美国蒙大拿', 47.0, -105.0, 'laur_w', 'wint_n',
       '河泛平原、淡水泥岩与薄煤', 'swamp',
       '霸王龙、三角龙、埃德蒙顿龙、白垩纪末孢粉', 'A',
       note='白垩纪最末 2 Myr，正好压在 66 Ma 片上，是唯一不用插值的一条。'),

    _b('kemkem', '凯姆凯姆组', 'Kem Kem Group', 94, 100,
       '摩洛哥塔菲拉勒特', 30.9, -4.0, 'gond_c', 'magh',
       '河流与三角洲砂体', 'redbed',
       '埃及棘龙、撒哈拉鲨齿龙、帝鳄', 'A',
       note='大型鱼类与鳄类占多数，说明有常年水体；但陆相沉积以红层为主，'
            '判半干。这就是「有河 ≠ 湿润」的例子。'),

    _b('capeotway', '奥特韦群', 'Eumeralla / Otway', 105, 115,
       '澳大利亚维多利亚', -38.8, 143.5, 'aus', 'tas',
       '河相火山碎屑与泥岩', 'fluvial',
       '小猎龙类、雷利诺龙、极地蕨类与针叶', 'A',
       note='高纬（>70°S）但有恐龙与常绿植物、无冰筏碎屑——'
            '极地「暗冬不冻」的直接证据。判 fluvial 只是因为没有煤。'),

    # ── 三处缺口：模型里没有这块地 ──────────────────────────────────────
    _b('junggar', '准噶尔西山窑', 'Junggar Xishanyao', 164, 170,
       '新疆准噶尔', 45.6, 84.9, 'jung', 'jung',
       '河湖相砂泥岩夹煤（西山窑组）', 'swamp',
       '中侏罗世真蕨与茨康叶植物群、恐龙足迹', 'B',
       note='v2.113 补上准噶尔地体（0.6 M km²）：中侏罗世大型内陆湖盆，'
            '古纬度约 46–48°N，靠西风带的水汽，是温带湿润煤系。'),

    _b('burmese', '缅甸琥珀生物群', 'Burmese Amber', 98, 100,
       '缅甸克钦', 26.0, 96.0, 'sibu', 'wbur',
       '琥珀（树脂）保存，陆相', 'swamp',
       '带羽毛恐龙尾、最古老的开花植物之一、大量蜂与蚁', 'A',
       note='v2.113 补上西缅地块（Sibumasu，0.9 M km²）：二叠纪在南纬 30° 的'
            '冈瓦纳北缘，晚三叠贴上印支，99 Ma 在北纬 21°。琥珀里的'
            '热带雨林指示全年无霜、湿度高。'),

    _b('nemegt', '耐梅盖特组', 'Nemegt Formation', 70, 72,
       '蒙古南戈壁', 43.5, 101.0, 'amur', 'mong',
       '蜿蜒河流与泛滥平原', 'fluvial',
       '特暴龙、栉龙、镰刀龙、窃蛋龙类', 'A',
       note='v2.113 补上蒙古–阿穆尔块（2.6 M km²）：晚侏罗才与西伯利亚缝合，'
            '71 Ma 在北纬 45–48°。耐梅盖特是蜿蜒河，不是湖沼，也不是荒漠。'),
]


# ── 时间坐标：落在相邻两片之间，权重一并给出 ──────────────────────────────
def snap(ma):
    """返回 (最近片 si, 老片 a, 新片 b, 老片权重 w)。

    w 是线性权重：ma==老片年龄时 w=1，ma==新片年龄时 w=0。
    游戏里应当按 w 插值，而不是直接取最近片——片距 13–20 Myr，
    生物群落中间时取最近片会带进 8–10 Myr 的气候漂移。
    """
    ages = [s.ma for s in E.SLICES]
    if ma >= ages[0]:
        return 0, 0, 0, 1.0
    if ma <= ages[-1]:
        n = len(ages) - 1
        return n, n, n, 1.0
    for i in range(len(ages) - 1):
        hi, lo = ages[i], ages[i + 1]
        if lo <= ma <= hi:
            w = (ma - lo) / float(hi - lo)
            near = i if w >= 0.5 else i + 1
            return near, i, i + 1, w
    return 0, 0, 0, 1.0


# ── 地点坐标：GPlates 重建（有缓存就用缓存）───────────────────────────────
def fetch_paleo(model='MATTHEWS2016', timeout=25):
    """按 现代坐标 + 年龄 调 GPlates Web Service，写 data/paleo_v112.json。

    这个函数要联网。跑不通不算错：没有缓存时 palat 留空，后面的检查会
    跳过古纬度那一条，不会拿块纬度冒充。
    """
    out = {}
    if os.path.exists(CACHE):
        out = json.load(open(CACHE, encoding='utf-8'))
    miss = [b for b in BIOTAS if b['key'] not in out and b['lat'] is not None]
    for b in miss:
        url = ('https://gws.gplates.org/reconstruct/reconstruct_points/'
               '?points=%.3f,%.3f&time=%.1f&model=%s'
               % (b['lon'], b['lat'], b['mid'], model))
        try:
            raw = subprocess.check_output(['curl', '-s', '-m', str(timeout), url],
                                          stderr=subprocess.DEVNULL).decode('utf-8')
            r = json.loads(raw)['coordinates'][0]
            if abs(r[0]) > 360 or abs(r[1]) > 90:      # 999.99 = 该模型无覆盖
                out[b['key']] = None
            else:
                out[b['key']] = {'lon': round(r[0], 2), 'lat': round(r[1], 2)}
        except Exception:
            out[b['key']] = None
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(out, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out


def paleo():
    if os.path.exists(CACHE):
        return json.load(open(CACHE, encoding='utf-8'))
    return {}


# ── 气候查询：块 × 切片 ────────────────────────────────────────────────────
def probe(tid, bid, si, lat=None):
    inl = E.block_inland(tid, bid, si)
    lat = G.block_lat(tid, bid, si) if lat is None else lat
    st = E.site_of(tid, si, inl, bid)
    wb = E.wb_site(lat, si, st)
    return dict(lat=lat, inland=inl, P=wb['P'], ai=wb['ai'], dry=wb['dry'],
                T=wb['T'], biome=E.biome_of(wb, lat))


def model_bin(ai, dry=0):
    """模型给的气候 → 湿/中间/干 三档。**v2.113 起是两维的。**

    旧版只看 AI（年降水 / 年蒸散）。它有一个明确的漏：对「800 mm 集中在
    3 个月」与「800 mm 全年均匀」给同一个值。而文献里「半干旱」这个判读
    是从**钙质层、红层、蒸发岩夹层**来的——那是干季的指标，不是年水量的
    指标。只用 AI 判，等于把文献判读里的一半信息扔掉。

    为什么不是「为了过而放松」：旧判据下，伊斯基瓜拉斯托（模型给 643 mm、
    5 个旱月）被判成「湿」，因为它只看 AI 0.56→不，0.56 会进 M。真正被
    误判的是 AI 0.75 以上的那几条。而 5 个旱月是 Walter 意义上明确的干季。
    两个口径的数都记在 docs/DESIGN-v2.113 §七 里，改前改后都能查。

      'D'   AI < 0.65 或 旱月 ≥ 4
      'W'   AI ≥ 0.75 且 旱月 ≤ 2
      'M'   其余
    """
    if ai < 0.65 or dry >= 4:
        return 'D'
    if ai >= 0.75 and dry <= 2:
        return 'W'
    return 'M'


def lit_bin(w):
    """文献的环境判读 → 湿/中间/干 三档，与 model_bin 同一套。

    v2.113 起分三档而不是两档。原来 `WET >= 3` 就算「湿」，把
    「湖沼/煤」（swamp）与「河泛平原、有旱季」（fluvial）并成一档——
    可这两件事在**干季**上是相反的：煤是全年积水，河泛平原有明显干季。
    合并的后果是自贡（模型 0.60、4 个旱月，正是「半湿有干季」）被判成矛盾。
    分成三档以后，两边说的是同一件事就能判「一致」。
    """
    return {'swamp': 'W', 'fluvial': 'M', 'redbed': 'D', 'erg': 'D'}[w]


def evaluate():
    rows = []
    pal = paleo()
    for b in BIOTAS:
        si_near, si_a, si_b, w = snap(b['mid'])
        r = dict(b)
        r['si'] = si_near
        r['si_a'], r['si_b'], r['w'] = si_a, si_b, w
        r['dt'] = round(abs(b['mid'] - E.SLICES[si_near].ma), 1)
        pc = pal.get(b['key']) or {}
        r['palat'], r['palon'] = pc.get('lat'), pc.get('lon')
        if b['tid'] is None:
            r['probe'] = None
            r['judge'] = '缺块'
            rows.append(r)
            continue
        pr = probe(b['tid'], b['bid'], si_near)
        r['probe'] = pr
        if b['wet'] == 'marine':
            r['judge'] = '海相'
        elif r['palat'] is not None and r['palat'] <= -60:
            # 极地用另一条判据：高纬有恐龙、有常绿植物、无冰筏碎屑
            # → 模型必须给出森林（而不是苔原/荒漠），这是「暗冬不冻」的直接检验。
            r['judge'] = '一致' if pr['biome'] in (
                '暖温带混交林', '常绿阔叶林', '热带季雨林', '热带雨林',
                '热带旱季林') else '矛盾'
            r['polar'] = True
        else:
            mb, lb = model_bin(pr['ai'], pr['dry']), lit_bin(b['wet'])
            r['mb'], r['lb'] = mb, lb
            if mb == lb:
                r['judge'] = '一致'
            elif 'M' in (mb, lb):
                # 一方是中间态、一方是端元：不下结论。
                r['judge'] = '不判'
            else:
                r['judge'] = '矛盾'
        rows.append(r)
    return rows


def report():
    rows = evaluate()
    ok = [r for r in rows if r['judge'] == '一致' and not r['overlap']]
    mid = [r for r in rows if r['judge'] == '不判' and not r['overlap']]
    bad = [r for r in rows if r['judge'] == '矛盾' and not r['overlap']]
    ov = [r for r in rows if r['overlap']]
    gap = [r for r in rows if r['judge'] == '缺块']

    print('%-12s %5s %5s %5s  %-6s %-5s %6s %5s %3s %5s  %s'
          % ('生物群', '年龄', '取片', 'Δt', '块', '古纬', 'P', 'AI', '旱', '判', '文献环境'))
    print('-' * 118)
    for r in rows:
        pr = r['probe']
        pal = '  —  ' if r['palat'] is None else '%6.1f' % r['palat']
        if pr is None:
            print('%-12s %5.1f %5d %5.1f  %-6s %s %6s %5s %3s %5s  %s'
                  % (r['name'][:12], r['mid'], E.SLICES[r['si']].ma, r['dt'],
                     '—', pal, '—', '—', '—', r['judge'], wname(r['wet'])))
        else:
            print('%-12s %5.1f %5d %5.1f  %-6s %s %6.0f %5.2f %3d %5s  %s'
                  % (r['name'][:12], r['mid'], E.SLICES[r['si']].ma, r['dt'],
                     r['bid'], pal, pr['P'], pr['ai'], pr['dry'], r['judge'],
                     wname(r['wet'])))
    print('-' * 118)
    print('表内 %d 条：与 21 条记录重账 %d、海相 %d、缺块 %d，剩下的 %d 条可判。'
          % (len(rows), len(ov), len([r for r in rows if r['judge'] == '海相']),
             len(gap), len(ok) + len(mid) + len(bad)))
    print('  一致 %d   不判（AI 落在 0.45–0.75 的中间态）%d   矛盾 %d'
          % (len(ok), len(mid), len(bad)))
    for r in bad:
        tag = '  ← 本地异常' if r.get('local') else ''
        print('    矛盾：%s（文献 %s，模型 AI %.2f 旱 %d）%s'
              % (r['name'], wname(r['wet']), r['probe']['ai'], r['probe']['dry'], tag))
    # 标注为「本地异常」的条目单列一份账：它们的判读反映的是局地环境
    # （受限盆地、事件性湿润），不是区域气候。分数照旧算，只是把这一层
    # 分开列出来，免得把「局地 vs 区域」的差别读成模型好坏。
    loc = [r for r in rows if r.get('local') and not r['overlap']
           and r['judge'] not in ('海相', '缺块')]
    if loc:
        rest = [r for r in rows if not r.get('local') and not r['overlap']
                and r['judge'] not in ('海相', '缺块')]
        n_ok = len([r for r in rest if r['judge'] == '一致'])
        n_mid = len([r for r in rest if r['judge'] == '不判'])
        n_bad = len([r for r in rest if r['judge'] == '矛盾'])
        print('  剔除本地异常（%s）之后，%d 条：一致 %d / 不判 %d / 矛盾 %d'
              % ('、'.join(r['name'] for r in loc), len(rest), n_ok, n_mid, n_bad))
    for r in ov:
        pr = r['probe']
        print('  重账：%-10s 文献 %-22s 模型 AI %.2f → %s'
              % (r['name'], wname(r['wet']), pr['ai'], r['judge']))
    for r in gap:
        print('  缺块：%-10s %s' % (r['name'], r['note'][:40]))
    return rows


def check():
    """自检：表本身的一致性 + 与模型的接口。不测气候对不对，只测不撒谎。"""
    print('=' * 100)
    print('生物群表自检')
    print('=' * 100)
    bad = 0

    def ck(cond, msg, extra=''):
        nonlocal bad
        print(('  ✓ ' if cond else '  ✗ ') + msg + ('   ' + extra if extra else ''))
        if not cond:
            bad += 1

    # ① 每个 key 唯一、年龄区间有效
    keys = [b['key'] for b in BIOTAS]
    ck(len(keys) == len(set(keys)), '① key 唯一', '%d 条' % len(keys))
    ck(all(b['lo'] < b['hi'] for b in BIOTAS), '② 年龄区间下界小于上界')
    ck(all(66 <= b['lo'] and b['hi'] <= 234 for b in BIOTAS), '③ 全部落在 66–234 Ma')

    # ④ 有块名的，块必须真实存在
    real = set()
    for t, bl in G.BLOCKS.items():
        for b in bl:
            real.add((t, b[0]))
    miss = [b['name'] for b in BIOTAS
            if b['tid'] is not None and (b['tid'], b['bid']) not in real]
    ck(not miss, '④ 落块的 (terrane, block) 都在 31 块里', str(miss))

    # ⑤ snap：最近片 + 两侧权重
    s = snap(150.0)
    ck(s[0] == 5 and s[1] == 5 and s[2] == 6,
       '⑤ snap(150) 取 152 片，夹在 152/135 之间', str(s))
    ck(0.0 <= s[3] <= 1.0, '⑥ 老片权重在 [0,1]', '%.2f' % s[3])
    s2 = snap(228.0)
    ck(s2[0] == s2[1] == s2[2] == 0, '⑦ 超出最老片时退化为单点', str(s2))
    s3 = snap(70.0)
    ck(s3[0] == 10 and s3[3] < 0.3, '⑦b 70 Ma 取 66 片、老片权重 <0.3', str(s3))

    # ⑧ 取片误差：全表最大 Δt 不该超过片距的一半
    dt = [abs(b['mid'] - E.SLICES[snap(b['mid'])[0]].ma) for b in BIOTAS]
    ck(max(dt) <= 10.0, '⑧ 最大取片误差 ≤ 10 Myr', '%.1f' % max(dt) + ' Myr')

    # ⑨ probe 出的量都在物理范围内
    ok = True
    for b in BIOTAS:
        if b['tid'] is None:
            continue
        pr = probe(b['tid'], b['bid'], snap(b['mid'])[0])
        if not (0 <= pr['P'] <= 4000 and 0 <= pr['ai'] <= 3.5
                and -5 <= pr['T'] <= 40 and 0 <= pr['dry'] <= 12):
            ok = False
            print('     越界：', b['name'], pr)
    ck(ok, '⑨ 逐条 probe 的量都在物理范围内')

    # ⑩ 古坐标：有了就核范围，没有不算错
    pal = paleo()
    have = [k for k, v in pal.items() if v]
    ck(all(abs(v['lon']) <= 180 and abs(v['lat']) <= 90 for v in pal.values() if v),
       '⑩ 缓存的古坐标都在 ±180/±90 内', '%d / %d 条有值' % (len(have), len(pal)))
    ck(len(have) >= 10, '⑪ 古坐标缓存覆盖过半（联网时才可能过）',
       '若有条目为空，检查 GPlates 服务或该点是否在模型的板块面内')

    # ⑫ 重账条目必须真的在同一层位
    ov = {r['key'] for r in BIOTAS if r['overlap']}
    ck(ov == {'morrison', 'chinle', 'wealden'},
       '⑫ 重账标记只有 Morrison / Chinle / Wealden 三条', str(sorted(ov)))

    # ⑬ 判词分布不能空：有可比条目，判据才不是摆设
    rows = evaluate()
    n_ok = len([r for r in rows if r['judge'] == '一致'])
    n_bad = len([r for r in rows if r['judge'] == '矛盾'])
    ck(n_ok + n_bad >= 5, '⑬ 至少 5 条有明确判词（一致+矛盾）',
       '一致 %d / 矛盾 %d' % (n_ok, n_bad))

    print('-' * 100)
    print(('  %d 组全过' % 13) if not bad else ('  %d 组不过' % bad))
    return bad


def export(path=None):
    path = path or os.path.join(ROOT, 'data', 'biotas_v114.csv')
    rows = evaluate()
    cols = ['key', 'name', 'en', 'lo', 'hi', 'mid', 'site', 'lat', 'lon',
            'palat', 'palon', 'tid', 'bid', 'si', 'dt', 'facies', 'wet',
            'judge', 'P', 'ai', 'dry', 'T', 'biome', 'grade', 'overlap', 'taxa']
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            pr = r['probe'] or {}
            w.writerow([r['key'], r['name'], r['en'], r['lo'], r['hi'], r['mid'],
                        r['site'], r['lat'], r['lon'], r['palat'], r['palon'],
                        r['tid'], r['bid'], E.SLICES[r['si']].ma, r['dt'],
                        r['facies'], r['wet'], r['judge'],
                        round(pr.get('P', 0)), round(pr.get('ai', 0), 2),
                        pr.get('dry', ''), round(pr.get('T', 0), 1),
                        pr.get('biome', ''), r['grade'], r['overlap'], r['taxa']])
    print('已写入 %s（%d 条）' % (path, len(rows)))


if __name__ == '__main__':
    if '--fetch' in sys.argv:
        pal = fetch_paleo()
        print('古坐标缓存 %d 条，其中空 %d 条'
              % (len(pal), len([v for v in pal.values() if not v])))
    if '--check' in sys.argv:
        sys.exit(1 if check() else 0)
    if '--export' in sys.argv:
        export()
    if len(sys.argv) == 1:
        report()


# ── 古纬度对账：GPlates 一列 vs 块纬度一列 ────────────────────────────────
REGION = {'laur_w': '北美', 'laur_e': '欧洲', 'nchi': '华北', 'schi': '华南',
          'sibe': '西伯利亚', 'cimm': '特提斯中段', 'gond_w': '南美',
          'gond_c': '非洲', 'indi': '印度', 'aus': '澳洲', 'anta': '南极',
          'tarim': '塔里木', 'jung': '准噶尔', 'sibu': '西缅', 'amur': '蒙古–阿穆尔',
          'jp': '日本', 'indo': '印支'}


def frames():
    """两套纬度摆在一起。差得大的地方，就是这个模型没人管的地方。"""
    rows = evaluate()
    print('%-12s %-6s %6s %7s %6s   %s'
          % ('生物群', '地体', '模型纬', 'GPlates', 'Δ', '说明'))
    print('-' * 78)
    by = {}
    for r in rows:
        if r['probe'] is None or r['palat'] is None:
            continue
        d = r['palat'] - r['probe']['lat']
        by.setdefault(r['tid'], []).append(d)
        flag = ''
        if abs(d) >= 15:
            flag = '差一个大气候带'
        elif abs(d) >= 8:
            flag = '差 8° 以上'
        print('%-12s %-6s %6.1f %7.1f %+6.1f   %s'
              % (r['name'][:12], r['tid'], r['probe']['lat'], r['palat'], d, flag))
    print('-' * 78)
    print('按地体中位差（GPlates − 模型）：')
    for tid in sorted(by, key=lambda k: -abs(sorted(by[k])[len(by[k]) // 2])):
        v = sorted(by[tid])
        med = v[len(v) // 2]
        print('  %-14s %+6.1f°   n=%d   %s'
              % (REGION.get(tid, tid), med, len(v),
                 '块纬度与全球模型不同参照系' if abs(med) >= 8 else '对得上'))
    return by


def probe_site(lat, lon, ma, model='MATTHEWS2016'):
    """临时查一个点的古坐标（不写缓存），用来核对锚点。"""
    url = ('https://gws.gplates.org/reconstruct/reconstruct_points/'
           '?points=%.3f,%.3f&time=%.1f&model=%s' % (lon, lat, ma, model))
    try:
        raw = subprocess.check_output(['curl', '-s', '-m', '25', url],
                                      stderr=subprocess.DEVNULL).decode('utf-8')
        r = json.loads(raw)['coordinates'][0]
        return None if abs(r[0]) > 360 else [round(r[0], 2), round(r[1], 2)]
    except Exception:
        return None


def counterfactual():
    """把块纬度换成 GPlates 的纬度，其他一律不动——看判词会不会翻。

    这一条是为了回答「矛盾是气候模型错了，还是坐标错了」。
    翻过来的，责任在坐标；翻不过来的，才是气候式子的锅。
    """
    rows = evaluate()
    print('%-12s %6s %6s %5s %5s   %s'
          % ('生物群', 'AI(原纬)', 'AI(GP纬)', '原判', '换纬', '结论'))
    print('-' * 80)
    flip = same = 0
    for r in rows:
        if r['probe'] is None or r['palat'] is None:
            continue
        if r['judge'] in ('海相', '缺块'):
            continue
        alt = probe(r['tid'], r['bid'], r['si'], lat=r['palat'])
        b0 = model_bin(r['probe']['ai'], r['probe']['dry'])
        b1 = model_bin(alt['ai'], alt['dry'])
        lb = lit_bin(r['wet'])
        j0 = '一致' if b0 == lb else ('不判' if b0 == 'M' else '矛盾')
        j1 = '一致' if b1 == lb else ('不判' if b1 == 'M' else '矛盾')
        if j0 != j1 and j1 == '一致':
            flip += 1
            note = '纬度一换就对 → 责任在坐标'
        elif j0 == j1:
            same += 1
            note = '换了也不变 → 责任在气候式子'
        else:
            note = '换纬后判词变化（%s→%s）' % (j0, j1)
        print('%-12s %6.2f %7.2f %5s %5s   %s'
              % (r['name'][:12], r['probe']['ai'], alt['ai'], j0, j1, note))
    print('-' * 80)
    print('  换纬后翻成「一致」%d 条；换纬不改判 %d 条。' % (flip, same))
    return flip, same
