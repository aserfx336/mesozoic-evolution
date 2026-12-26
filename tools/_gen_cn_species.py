# -*- coding: utf-8 -*-
"""把《中国恐龙数据库》的 339 条记录转成游戏数据。

生成 `tools/cn_species.py`（TRAITS / NUM / CURS / BIOTA 四张表），
由 guild_traits / econiche_num / habitat 在 import 时合并。

事实口径：
· 体重优先用表里的「重量（kg）」；缺的 119 条按同类群的体长—体重回归补，
  回归本身也是从表里的 220 条配对数据拟合出来的（幂指数 2.85–4.13，
  与 Campione & Evans 2012 的体积法量级一致），标 conf='analog'。
· 食性按表里的「食性」列；描述性文字（「树叶，软果，蚂蚁等昆虫」）按
  主项落到四档行会上。
· 类群按「亚目 / 科」判，不按「目」——鸟臀目里既有甲龙也有鸭嘴龙。
· 年代优先用「距今开始/结束年代」，缺的按「生存纪 / 世」落到标准区间。
· 产地按省份落到古地理块：华南（R19）、华北（R48）、蒙古–阿穆尔（R24）、
  准噶尔（R39-b/R50-b）、云南（R19）。这是中生代东亚的五个主要陆块，
  与现代省界不是一回事，但比「按现代经纬度就近」更接近当时的古地理。
"""
import csv
import io
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, 'data', 'xlsx', '中国恐龙.csv')
OUT = os.path.join(ROOT, 'tools', 'cn_species.py')

# ── 省份 → 古地理块 ──────────────────────────────────────────────
PROV_BLOCK = {
    '云南省': 'you',
    '四川省': 'sich', '重庆市': 'sich', '贵州省': 'sich', '广西壮族自治区': 'sich',
    '广东省': 'sich', '湖南省': 'sich', '湖北省': 'sich', '江西省': 'sich',
    '福建省': 'sich', '浙江省': 'sich', '安徽省': 'sich', '江苏省': 'sich',
    '上海市': 'sich', '海南省': 'sich', '台湾省': 'sich',
    '辽宁省': 'yanliao', '吉林省': 'yanliao', '黑龙江省': 'yanliao',
    '河北省': 'yanliao', '北京市': 'yanliao', '天津市': 'yanliao',
    '内蒙古自治区': 'mong', '宁夏回族自治区': 'mong', '甘肃省': 'mong', '青海省': 'mong',
    '新疆维吾尔自治区': 'jung', '西藏自治区': 'jung',
    '山东省': 'ordos', '河南省': 'ordos', '山西省': 'ordos', '陕西省': 'ordos',
}
BLOCK_ZH = {
    'you': '云南（华南块）', 'sich': '四川—华南块', 'yanliao': '燕辽（华北块）',
    'mong': '蒙古—阿穆尔', 'jung': '准噶尔—塔里木', 'ordos': '鄂尔多斯（华北块）',
}

# ── 地质年代标准区间（Ma）────────────────────────────────────────
EPOCH = {
    '晚三叠世': (237, 201), '三叠纪': (252, 201),
    '早侏罗世': (201, 174), '中侏罗世': (174, 163), '晚侏罗世': (163, 145),
    '侏罗纪': (201, 145),
    '早白垩世': (145, 100), '晚白垩世': (100, 66), '白垩纪': (145, 66),
}
# 纪级（'侏罗纪'/'白垩纪'/'三叠纪'）必须单列。原来它们不在这个表里，
# 归并时走 `else 0` → 全部落进 index 0 = 晚三叠世，于是「只精确到纪」的
# 属（马门溪龙就是这样，表格里「世」和「Ma」都空、只有「纪=侏罗纪」）
# 被塞进 237–201 Ma 的群里，三叠纪凭空出现马门溪龙。
EPOCH_ORDER = ['晚三叠世', '三叠纪', '早侏罗世', '中侏罗世', '晚侏罗世',
               '侏罗纪', '早白垩世', '晚白垩世', '白垩纪']


def epoch_of(ji, shi):
    """把「生存纪 / 世」落到标准区间。"""
    s = (ji or '') + ' ' + (shi or '')
    for k in ('晚三叠世', '早侏罗世', '中侏罗世', '晚侏罗世', '早白垩世', '晚白垩世'):
        if k in s:
            return k
    for k in ('三叠纪', '侏罗纪', '白垩纪'):
        if k in s:
            return k
    return ''


def clade_of(r):
    b, f = r[1].strip(), r[4].strip()
    low = b + f + r[2].strip() + r[3].strip()
    if '蜥脚' in low:
        return '蜥脚类'
    if '兽脚' in low:
        return '兽脚类'
    if any(k in low for k in ('角龙', '鹦鹉嘴', '原角', '新角龙', '尖角龙')):
        return '角龙类'
    if '剑龙' in low:
        return '剑龙类'
    if any(k in low for k in ('甲龙', '结节', '有甲', '装甲')):
        return '甲龙类'
    if any(k in low for k in ('鸭嘴', '鸟脚', '禽龙', '法布劳', '棱齿')):
        return '鸟脚类'
    if any(k in low for k in ('肿头', '平头')):
        return '鸟臀类'
    return '鸟臀类'


DIET_WORD = [
    ('植食', 'herb'), ('肉食', 'carn'), ('杂食', 'omni'),
    ('鱼', 'pisc'), ('蚁', 'insect'), ('昆虫', 'insect'),
]


CANON = {'植食': 'herb', '肉食': 'carn', '杂食': 'omni'}
HERB_WORD = ('树叶', '植物', '蕨', '松柏', '苏铁', '果实', '种子', '植食')


def diet_of(txt, clade):
    """返回 (行会, 是否规范标签)。

    只有「植食性 / 肉食性 / 杂食性」这种规范标签才算**结论**；描述性句子
    （「树叶，软果，蚂蚁等昆虫」）按主项落档，但只在**新增属**上使用，
    不动游戏里已有的属——那是食谱描述，不是行会归属。
    """
    t = (txt or '').strip()
    fallback = 'herb' if clade in ('蜥脚类', '角龙类', '剑龙类', '甲龙类', '鸟脚类') else 'carn'
    if not t:
        return fallback, False
    for k, g in CANON.items():
        if t.startswith(k):
            return g, True
    if any(k in t for k in HERB_WORD):
        return 'herb', False
    if any(k in t for k in ('蚁', '昆虫')):
        return 'insect', False
    if '鱼' in t:
        return 'pisc', False
    if any(k in t for k in ('蜥蜴', '哺乳', '恐龙', '肉')):
        return 'carn', False
    return fallback, False


# ── 体长 → 体重：按类群拟合（本次运行从表里现算）───────────────────
EXP_CLAMP = (2.6, 3.6)


def fit_mass(rows):
    pts = {}
    for r in rows:
        c = clade_of(r)
        try:
            L, M = parse_num(r[10]), parse_num(r[13])
        except Exception:
            continue
        if L and M and L > 0.05 and M > 0.001:
            pts.setdefault(c, []).append((L, M))
    out = {}
    for c, ps in pts.items():
        xs = [math.log10(l) for l, _ in ps]
        ys = [math.log10(m) for _, m in ps]
        n = len(xs)
        if n < 3:
            continue
        mx, my = sum(xs) / n, sum(ys) / n
        den = sum((x - mx) ** 2 for x in xs)
        if den <= 0:
            continue
        b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den
        b = max(EXP_CLAMP[0], min(EXP_CLAMP[1], b))
        a = my - b * mx
        out[c] = (a, b)
    return out


def parse_num(txt):
    """解析「140」「0.11-0.25」「1.4，臀高 0.9」这类单元格。"""
    t = (txt or '').strip().replace('，', ',').replace('～', '-').replace('—', '-')
    if not t:
        return None
    head = t.split(',')[0].strip()
    if '-' in head:
        a, _, b = head.partition('-')
        try:
            return (float(a) + float(b)) / 2
        except Exception:
            return None
    try:
        return float(head)
    except Exception:
        return None


def mass_of(r, fits):
    """体重：表值优先，但要与表里的体长自洽。

    1990 年代以前的旧文献常把体长写大、体重写小（或反过来）。用同类群的
    体长—体重回归做一道内部一致性检查：表值与回归值差 3 倍以上就判为
    录入错误，改用回归值并标 analog。Bagaceratops（长 2.3 m / 重 140 kg）
    与回归值 107 kg 自洽，采纳；若某条写「长 0.5 m / 重 200 kg」则会被拦下。
    """
    m_tab = parse_num(r[13])
    L = parse_num(r[10])
    c = clade_of(r)
    a, b = fits.get(c, (0.5, 3.0))
    # 体长低于 0.3 m 的生物在库里只有几克（小型哺乳类），但「0」或空值
    # 不能当 0.05 m 处理——那会算出 5e-5 kg，四舍五入成 0，后面脑容量
    # 公式取 0 的负数次幂直接抛 ZeroDivisionError。缺体长就交给下面
    # 的类群中位数兜底，不要用一个假的长度去外推。
    m_fit = 10 ** (a + b * math.log10(L)) if (L and L >= 0.3) else None
    if m_tab and m_tab > 0.001:
        if m_fit and (m_tab / m_fit > 3.0 or m_tab / m_fit < 0.33):
            return m_fit, 'analog'
        return m_tab, 'species'
    if m_fit:
        return max(0.005, m_fit), 'analog'
    return None, None


# ── 生态位：只给有证据的。其余留空 = 纯陆生、昼行。───────────────
# (aqua, arbor, burrow, volant, noct, conf, note)
NUM = {
    # 擅攀鸟龙科：第三指极度延长、膜翼，树栖 + 滑翔
    'Epidendrosaurus': (0, 0.55, 0, 0.30, 0, 'species', '第三指长于第二指、膜翼（Zhang et al. 2002；Wang 2007 归入 Scansoriopteryx）'),
    'Epidexipteryx':   (0, 0.50, 0, 0.15, 0, 'species', '尾羽四根加长、指骨延长；树栖（Zhang et al. 2008）'),
    'Ambopteryx':      (0, 0.55, 0, 0.30, 0, 'species', '膜翼 + 棒状腕骨，与 Yi 同科（Wang et al. 2019, Nature）'),
    # 驰龙科四翼类
    'Changyuraptor':   (0, 0.30, 0, 0.28, 0, 'species', '四翼、尾羽极长（Han et al. 2014, Nat Commun）'),
    'Zhenyuanlong':    (0, 0.20, 0, 0.20, 0, 'species', '前肢与后肢均有正羽，短臂（Lü & Brusatte 2015）'),
    'Graciliraptor':   (0, 0.20, 0, 0.15, 0, 'analog', '小型驰龙类，后肢细长'),
    'Tianyuraptor':    (0, 0.15, 0, 0.10, 0, 'analog', '驰龙类，前后肢羽'),
    'Zhongjianosaurus': (0, 0.20, 0, 0.18, 0, 'analog', '极小驰龙类'),
    # 近鸟类 / 基干鸟翼类：能上树但飞行弱
    'Pedopenna':       (0, 0.35, 0, 0.12, 0, 'species', '后肢长羽、跖骨短（Xu & Zhang 2005）'),
    'Aurornis':        (0, 0.30, 0, 0.10, 0, 'species', '长尾、后肢长于前肢（Godefroit et al. 2013）'),
    'Eosinopteryx':    (0, 0.30, 0, 0.08, 0, 'species', '短翼、后肢长（Godefroit et al. 2013）'),
    'Caihong':         (0, 0.35, 0, 0.12, 0, 'species', '彩虹色体羽、长尾（Hu et al. 2018）'),
    'Serikornis':      (0, 0.30, 0, 0.10, 0, 'analog', '丝羽、后肢长'),
    'Jianianhualong':  (0, 0.25, 0, 0.12, 0, 'analog', '长羽、后肢'),
    'Xiaotingia':      (0, 0.35, 0, 0.10, 0, 'species', '近鸟龙类'),
    'Jinfengopteryx':  (0, 0.25, 0, 0.10, 0, 'analog', '伤齿龙科 + 羽毛'),
    # 阿尔瓦兹龙类：单指前肢掘土
    'Linhenykus':      (0, 0, 0.35, 0, 0.45, 'species', '单指阿尔瓦兹龙类（Xu et al. 2011）'),
    'Xixianykus':      (0, 0, 0.35, 0, 0.45, 'analog', '同上'),
    'Xiyunykus':       (0, 0, 0.30, 0, 0.45, 'analog', '同上'),
    'Shishugounykus':  (0, 0, 0.30, 0, 0.45, 'analog', '同上'),
    'Haplocheirus':    (0, 0, 0.25, 0, 0.35, 'species', '基干阿尔瓦兹龙类，前肢仍长（Choiniere et al. 2010）'),
    # 半水生 / 涉水
    'Batrachognathus': (0, 0, 0, 0.85, 0.40, 'clade', '蛙嘴翼龙类，夜行空中捕食（类群推断）'),
    # 小型的穴居鸟脚类
    'Changmiania':     (0, 0, 0.40, 0, 0, 'species', '两具标本保存在巢穴中、姿态蜷曲（Yang et al. 2020）'),
    'Oryctodromeus':   (0, 0, 0.85, 0, 0, 'species', '实体 + 遗迹双证据'),
}

# 奔跑度的物种级覆盖（与类群默认明显不同的才写）
CURS = {
    'Sinornithomimus': (0.90, 'species', '成群、后肢细长（Kobayashi & Lü 2003 的骨床）'),
    'Archaeornithomimus': (0.90, 'analog', '似鸟龙科'),
    'Qiupalong':       (0.90, 'analog', '似鸟龙科'),
    'Hexing':          (0.75, 'analog', '小型基干鸟脚类'),
    'Xiaosaurus':      (0.75, 'analog', '小型棱齿龙类'),
    'Yandusaurus':     (0.75, 'analog', '小型棱齿龙类'),
    'Agilisaurus':     (0.75, 'analog', '小型棱齿龙类'),
    'Hexinlusaurus':   (0.75, 'analog', '小型棱齿龙类'),
    'Leshansaurus':    (0.70, 'analog', '中棘龙科'),
    'Xuanhanosaurus':  (0.60, 'analog', '异特龙超科'),
    'Gasosaurus':      (0.70, 'analog', '中棘龙科'),
    'Kaijiangosaurus': (0.65, 'analog', '中棘龙科'),
    'Sinosaurus':      (0.65, 'analog', '基干坚尾龙类'),
    'Monolophosaurus': (0.60, 'analog', '基干坚尾龙类'),
    'Guanlong':        (0.70, 'species', '基干暴龙类，后肢细长'),
    'Xiongguanlong':   (0.75, 'analog', '基干暴龙类'),
    'Sinotyrannus':    (0.65, 'analog', '大型基干暴龙类'),
    'Zhuchengtyrannus': (0.80, 'analog', '暴龙科'),
    'Asiatyrannus':    (0.80, 'analog', '暴龙科'),
    'Qianzhousaurus':  (0.85, 'species', '长吻暴龙类，体型轻'),
    'Alxasaurus':      (0.30, 'analog', '镰刀龙类'),
    'Beipiaosaurus':   (0.25, 'species', '镰刀龙类'),
    'Suzhousaurus':    (0.25, 'analog', '镰刀龙类'),
    'Nanshiungosaurus': (0.25, 'analog', '镰刀龙类'),
    'Gigantoraptor':   (0.40, 'species', '巨型窃蛋龙类'),
    'Beibeilong':      (0.40, 'analog', '巨型窃蛋龙类'),
    'Corythoraptor':   (0.45, 'analog', '窃蛋龙类'),
    'Heyuannia':       (0.45, 'analog', '窃蛋龙类'),
    'Jiangxisaurus':   (0.45, 'analog', '窃蛋龙类'),
    'Huanansaurus':    (0.45, 'analog', '窃蛋龙类'),
    'Tongtianlong':    (0.45, 'analog', '窃蛋龙类'),
    'Shixinggia':      (0.45, 'analog', '窃蛋龙类'),
    'Machairasaurus':  (0.50, 'analog', '窃蛋龙类'),
    'Caudipteryx':     (0.55, 'species', '尾羽龙：后肢较长'),
    'Similicaudipteryx': (0.55, 'analog', '尾羽龙科'),
    'Protarchaeopteryx': (0.55, 'analog', '尾羽龙科'),
    'Incisivosaurus':  (0.50, 'analog', '窃蛋龙类'),
    # 蜥脚类：柱状四肢
    'Lufengosaurus':   (0.12, 'analog', '近蜥脚类，可两足'),
    'Yunnanosaurus':   (0.15, 'analog', '同上'),
    'Anchisaurus':     (0.18, 'analog', '基干蜥脚形类'),
    'Jingshanosaurus': (0.10, 'analog', '近蜥脚类'),
    'Omeisaurus':      (0.06, 'analog', '蜥脚类'),
}


# ── 人工精修：纪级 fallback 的属级区间 ────────────────────────────
# 数据库按「距今开始/结束年代」取年代，缺这两列时回退到「纪」的跨度
# （早白垩 = 145–100、晚白垩 = 100–66）。这类值会与综合单元（同样按纪归并）
# 的 ma 逐位相同，审计报为「疑似未解绑」。下表用 PBDB 的实际首末现覆盖。
# 键 = 属名，值 = (较老, 较新, 依据)。
RANGE_OVERRIDE = {
    'Changzhousaurus': (121, 113, 'PBDB 121.4–113.2（义县期）'),
    'Corythoraptor': (72, 66, 'PBDB 72.2–66（赣州）'),
    'Datonglong': (100, 72, 'PBDB 100.5–72.2（助马堡）'),
    'Dilong': (126, 120, 'PBDB 125.8–119.6（义县）'),
    'Ganzhousaurus': (72, 66, 'PBDB 72.2–66（赣州）'),
    'Helioceratops': (121, 100, 'PBDB 121.4–100.5（泉头）'),
    'Huanghetitan': (126, 113, 'PBDB 125.8–113.2（河口群）'),
    'Kelmayisaurus': (137, 100, 'PBDB 137.1–100.5（吐谷鲁群）'),
    'Magnirostris': (84, 66, 'PBDB 83.6–66（无涯组）'),
    'Microhadrosaurus': (72, 66, 'PBDB 72.2–66（南雄）'),
    'Napaisaurus': (121, 113, 'PBDB 121.4–113.2（那派组）'),
    'Nanyangosaurus': (94, 72, 'PBDB 93.9–72.2（胡岗组）'),
    'Qiupalong': (72, 66, 'PBDB 72.2–66（秋扒组）'),
    'Sahaliyania': (72, 66, 'PBDB 72.2–66（渔亮子组）'),
    'Siluosaurus': (113, 110, 'PBDB 113.2–110.1（俞井子组）'),
    'Stegosaurides': (126, 113, 'PBDB 125.8–113.2（新民堡群）'),
    'Tanius': (90, 72, 'PBDB 89.8–72.2（王氏群）'),
    'Taohelong': (126, 113, 'PBDB 125.8–113.2（河口群）'),
    'Tianzhenosaurus': (100, 72, 'PBDB 100.5–72.2（助马堡组）'),
    'Tianyuraptor': (126, 120, 'PBDB 125.8–119.6（义县）'),
    'Xingtianosaurus': (126, 120, 'PBDB 125.8–119.6（义县）'),
    'Yuanyanglong': (121, 100, 'PBDB 121.4–100.5（庙沟组）'),
    'Zhejiangosaurus': (100, 94, 'PBDB 100.5–93.9（朝川组）'),
    'Agilisaurus': (171, 155, 'PBDB 170.9–154.8（下沙溪庙，新端含上沙溪庙归入）'),
    'Huayangosaurus': (171, 155, '同上'),
    'Jinchuanloong': (168, 165, 'PBDB 168.2–165.3（金川）'),
    'Jingiella': (155, 149, 'PBDB 154.8–149.2（井研）'),
    'Lingwulong': (175, 162, 'PBDB 174.7–161.5（灵武）'),
    'Pulaosaurus': (165, 155, 'PBDB 165.3–154.8（普拉）'),
    'Tianchisaurus': (165, 162, 'PBDB 165.3–161.5（天池）'),
    'Tianyulong': (168, 152, 'PBDB 168.2–152.2（天宇）'),
    'Tongnanlong': (162, 143, 'PBDB 161.5–143.1（潼南）'),
    'Xiaosaurus': (171, 155, 'PBDB 170.9–154.8（下沙溪庙）'),
    'Yuanmouraptor': (175, 168, 'PBDB 174.7–168.2（元谋）'),
    'Yuzhoulong': (168, 162, 'PBDB 168.2–161.5（渝州）'),
    'Wudingloong': (201, 193, 'PBDB 201.4–192.9（云南下禄丰组）'),
    'Zuolong': (161, 155, '石树沟组上部（PBDB 161.5–154.8）；旧值 155–149 偏年轻约 5 Myr，与所挂单元 164–158 不相交'),
    'Shunosaurus': (170, 155, '下沙溪庙组；PBDB 174.7–154.8（5 条）。旧值 159–153 偏新约 10 Myr，导致它在 cn_sich_2/shaximiao 的落帧外'),
    'Bactrosaurus': (101, 85, '二连达布苏组 + 巴彦希雷组（B. sp.）；PBDB 100.5–66 是阶粗格。旧值 145–100 过老'),
    'Yunnanosaurus': (201, 184, '禄丰组；PBDB 201.4–184.2（17 条）。旧值 190–185 偏新约 10 Myr'),
    'Mei': (126, 119, '义县组；PBDB 125.8–119.6。旧值 120–114 偏新，与单元 126–121 的 123 帧不相交'),
    'Pinacosaurus': (86, 72, '扎多赫塔 + 奈梅格特（PBDB 83.6–72.2）；旧值 85–81 只取扎多赫塔中段，导致 73 帧落窗外'),
}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    rows = list(csv.reader(io.open(CSV_PATH, encoding='utf-8-sig')))[1:]
    fits = fit_mass(rows)
    print('体长—体重拟合：', {k: '%.2f/%.2f' % v for k, v in fits.items()})

    # 按属去重，保留体重最完整、年代最全的一条
    best = {}
    for r in rows:
        g = r[8].strip()
        if not g or not g[0].isupper():
            continue
        score = (1 if r[13].strip() else 0) + (1 if r[25].strip() else 0) + (1 if r[16].strip() else 0)
        # 同一属常有多行（有效种 + 存疑种），优先取食性写成规范标签的那行：
        # 「蚁类」这种描述会把甲龙的 herb 改成 insect。
        if any(r[14].strip().startswith(k) for k in ('植食', '肉食', '杂食')):
            score += 2
        if g not in best or score > best[g][0]:
            best[g] = (score, r)

    traits, num, curs, biota_members = {}, {}, {}, {}
    CANON_NAMES = set()
    # 类群中位数：体重与体长都缺时的兜底（4 个属，全是残破材料）
    by_clade = {}
    for g_, (_, r_) in best.items():
        mm = parse_num(r_[13]) or 0
        if mm > 0.001:
            by_clade.setdefault(clade_of(r_), []).append(mm)
    med = {}
    for c_, vs in by_clade.items():
        vs.sort()
        med[c_] = vs[len(vs) // 2]

    # 属级 Ma 起止（表里只有 47 个属两项齐全）。用来算时间占有率 tf：
    # 均分假设给的是「生物群跨度」，而这里能拿到属自己的存续期。
    # 属级年代区间，精度递减：
    #   ① Ma 起止两项齐全（36 个属）——最准
    #   ② 只有 Ma 起点 —— 按「一个世」的宽度往回推（±6 Myr）
    #   ③ 只有「世」（晚侏罗世等）——用该世的标准区间
    #   ④ 只有「纪」（侏罗纪等）——用该纪的区间
    # 四条都没有的属不写，交给生物群跨度兜底（见 guild.build_tf_table）。
    RANGE = {}
    for g, (_, r) in best.items():
        try:
            a1 = parse_num(r[25]); a2 = parse_num(r[26])
        except Exception:
            a1 = a2 = None
        # 统一存 (老, 新)：老 = 数字大的一端。guild.clade_ok_in_frame
        # 判的是 (hi - PAD) <= ma <= (lo + PAD)，方向必须一致。
        if a1 and a2 and a1 > 0 and a2 > 0:
            if abs(a1 - a2) >= 1.0:
                RANGE[g] = (round(max(a1, a2), 1), round(min(a1, a2), 1))
                continue
        if a1 and a1 > 0:
            RANGE[g] = (round(min(252.0, a1), 1), round(max(66.0, a1 - 6.0), 1))
            continue
        ep = epoch_of(r[23], r[24])
        if ep in EPOCH:
            old, new = EPOCH[ep]                  # EPOCH 里就是 (老, 新)
            RANGE[g] = (float(old), float(new))

    skipped = []
    for g, (_, r) in sorted(best.items()):
        m, conf = mass_of(r, fits)
        if not m:
            m = med.get(clade_of(r), 100.0)
            conf = 'analog'
            skipped.append((g, '无体重也无体长，取类群中位数 %.0f kg' % m))
        cl = clade_of(r)
        gd, gd_canon = diet_of(r[14], cl)
        # 觅食层：按类群默认，蜥脚类按体型分档（>20 t 才够到超高冠层）
        if cl == '蜥脚类':
            b = 3 if m >= 25000 else (2 if m >= 5000 else 1)
        elif cl == '鸟脚类':
            b = 1 if m >= 1000 else 0
        elif cl in ('角龙类', '剑龙类', '甲龙类', '鸟臀类'):
            b = 0
        else:
            b = 0
        zh = (r[7] or r[6]).strip() or g
        traits[g] = (zh, round(max(m, 0.005), 3), gd, b, cl, conf)
        if gd_canon:
            CANON_NAMES.add(g)
        if g in NUM:
            num[g] = NUM[g]
        if g in CURS:
            curs[g] = CURS[g]
        # 年代
        try:
            a = float(r[25])
        except Exception:
            a = None
        try:
            z = float(r[26])
        except Exception:
            z = None
        ep = epoch_of(r[23], r[24])
        if a is not None:
            lo, hi = (z if z is not None else a - 6.0), a
        elif ep:
            lo, hi = EPOCH[ep]
        else:
            skipped.append((g, '无年代'))
            continue
        lo, hi = max(66.0, min(252.0, lo)), max(66.0, min(252.0, hi))
        if hi <= lo:
            hi = lo + 3.0
        blk = PROV_BLOCK.get((r[16] or '').strip(), 'sich')
        # 落块：epoch 名用于分组
        key = (blk, EPOCH_ORDER.index(ep) if ep in EPOCH_ORDER else 0)
        biota_members.setdefault(key, {'ma': [lo, hi], 'taxa': [], 'prov': set()})
        bm = biota_members[key]
        bm['ma'][0] = min(bm['ma'][0], lo)
        bm['ma'][1] = max(bm['ma'][1], hi)
        bm['taxa'].append(g)
        if (r[16] or '').strip():
            bm['prov'].add((r[16] or '').strip())

    print('属 %d，可用 %d，跳过 %d' % (len(best), len(traits), len(skipped)))
    for s in skipped[:10]:
        print('   跳过', s)

    # 生物群条目
    biota = []
    for (blk, ei), bm in sorted(biota_members.items()):
        ep = EPOCH_ORDER[ei] if ei < len(EPOCH_ORDER) else '中生代'
        bid = 'bt_cn_%s_%d' % (blk, ei)
        zh = '%s%s陆生脊椎动物群' % (BLOCK_ZH.get(blk, blk), ep)
        # 生物群的时间跨度 = 该**世**的标准区间与成员年代的交集。
        # 不取成员的 min/max：表里个别属的年代填错（例如把「1.4 亿年」写成
        # 148 却配了 66 的结束值），min/max 会把整条群拉到 80 Myr 长。
        ep_rng = EPOCH.get(ep, (bm['ma'][0], bm['ma'][1]))
        lo2 = max(ep_rng[0], bm['ma'][0])
        hi2 = min(ep_rng[1], bm['ma'][1])
        if hi2 - lo2 < 2.0:
            lo2, hi2 = ep_rng
        biota.append((bid, zh, 'Chinese %s biota (%s)' % (ep, blk),
                      [round(lo2), round(hi2)], blk, None,
                      '恐龙', sorted(bm['taxa']),
                      '《中国恐龙数据库》（中国古脊椎动物志汇编）',
                      '按省份与年代归并：%s，%d 个属。产地与年代取自数据库原表。'
                      % ('、'.join(sorted(bm['prov'])[:3]) or '未注明', len(bm['taxa']))))
        print('   %-16s %-28s ma %s  taxa %d' % (bid, zh, biota[ -1][3], len(bm['taxa'])))

    # ── 属名拼写修正 ─────────────────────────────────────────────
    # 数据库第 9 列（属名）里有个别拼错。直接用会生成一个错误的键：
    # 游戏按正确属名查性状查不到，那只动物永远不进场，而审计发现不了
    # ——因为两张表各自「有配对」，只是键名都不对。
    NAME_FIX = {'Xingtianosaurs': 'Xingtianosaurus'}

    def _fix(n):
        return NAME_FIX.get(n, n)

    traits = {_fix(k): v for k, v in traits.items()}
    num = {_fix(k): v for k, v in num.items()}
    curs = {_fix(k): v for k, v in curs.items()}
    RANGE = {_fix(k): v for k, v in RANGE.items()}
    biota = [tuple(list(t[:7]) + [sorted({_fix(x) for x in t[7]})] + list(t[8:]))
             for t in biota]
    if NAME_FIX:
        print('属名修正：', NAME_FIX)

    with io.open(OUT, 'w', encoding='utf-8') as f:
        f.write('# -*- coding: utf-8 -*-\n')
        f.write('"""由 tools/_gen_cn_species.py 从《中国恐龙数据库》生成，请勿手改。\n\n')
        f.write('TRAITS: name -> (中文, 体重kg, 食性, 觅食层, 类群, 置信)\n')
        f.write('NUM:    name -> (aqua, arbor, burrow, volant, noct, conf, note)\n')
        f.write('CURS:   name -> (奔跑度, conf, note)\n')
        f.write('BIOTA:  (id, zh, en, ma, block, ref, group, taxa, source, note)\n"""\n\n')
        f.write('TRAITS = {\n')
        for k in sorted(traits):
            f.write('    %r: %r,\n' % (k, traits[k]))
        f.write('}\n\n# 食性来自「植食性/肉食性/杂食性」这种规范标签的属——只有这些\n')
        f.write('# 允许覆盖游戏里已有属的食性判定。\n')
        f.write('CANON_DIET = %r\n\nNUM = {\n' % sorted(CANON_NAMES))
        for k in sorted(num):
            f.write('    %r: %r,\n' % (k, num[k]))
        f.write('}\n\nCURS = {\n')
        for k in sorted(curs):
            f.write('    %r: %r,\n' % (k, curs[k]))
        f.write('}\n\n# 属级年代区间（Ma，lo 老 / hi 新）。只有数据库里两项齐全的属才有，\n')
        f.write('# 其余按所属生物群的跨度均分（见 guild.build_tf_table）。\n')
        # 人工精修覆盖（见文件末 RANGE_OVERRIDE）——必须在写入前应用
        for _g, _v in RANGE_OVERRIDE.items():
            RANGE[_g] = (float(_v[0]), float(_v[1]))
        f.write('RANGE = %r\n\nBIOTA = [\n' % RANGE)
        for t in biota:
            f.write('    %r,\n' % (t,))
        f.write(']\n')
    print('→', OUT)


if __name__ == '__main__':
    main()

