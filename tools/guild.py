# -*- coding: utf-8 -*-
"""区级营养级群落：装配 → 竞争 → 捕食 → 平衡数量。

── 要回答的三件事 ───────────────────────────────────────────
1. 这个区当时有谁？（按营养级排开，不是一串属名）
2. 谁跟谁抢、谁吃谁？（生态位重叠 + 体型结构捕食）
3. 玩家的物种放进去，能活多少只、站不站得住？

── 为什么不直接数化石 ────────────────────────────────────────
化石记录给的是「这里出现过这些属」，不是「同一时刻这些属共存多少只」。
34 帧、1708 个区实例里，有生物群落点的只有一小部分（153 Ma 是 8/45）。
所以分两条路：
  - 有记录：直接用该区的属表
  - 无记录：用同帧、同纬度带、生物群区最接近的有记录区作**类比区**
    （空间外推，不是凭空造），标 src='analog'
两条路都用同一套能量与竞争算法，差别只在物种池。

── 数量怎么算 ────────────────────────────────────────────────
单物种承载力（v2.104 已经做对）：
    K_i = 该通道年供给 / 该物种年需求
但一群物种不能各自都把全部资源算成自己的。所以用 Lotka-Volterra 竞争平衡：
    N_i = K_i − Σ_j α_ij N_j
    α_ij = (D_j / D_i) · O_ij
`D_j / D_i` 是关键：一只 30 t 的蜥脚类占的资源是一只 20 kg 棱齿龙的 1500 倍，
竞争系数必须按**需求折算**，不能按个体数。这是很多「物种数上限」模型错的地方。

捕食用体型结构（Brose et al. 2019：陆生捕食者/猎物体重比中位数 10²）：
    捕食链接成立的条件是 M_pred / M_prey ∈ [20, 500]
捕食者拿走猎物的**生产量**（P/B × 生物量），不是生物量本身。
猎物的承载力按被拿走的那部分打折——这就是 top-down 压缩。

── 参数出处 ──────────────────────────────────────────────────
· 通道供给、收获率、生产/同化效率：v2.104，锚点了象/狮/霸王龙三个数量级
· Damuth 定律与霸王龙密度：Marshall et al. 2021, Science 372:284
· 捕食者/猎物体重比：Brose et al. 2019, Nature Ecol Evol 3:919（陆生 log10≈2）
· 共存捕食者体型比 ≥1.3：Farlow & Pianka 2002, Hist Biol 16:21（Hutchinson 比值）
· 植食恐龙按植物部位分化：Norris et al. 2025, Palaeogeogr Palaeoclimatol Palaeoecol 675:113103
· 时间生态位分化（夜行 vs 昼行）降低竞争：Schoener 1974；Crombie et al. 2019, Ecol Evol
· 垂直分层（树栖/穴居/水层）是陆生脊椎动物共存的主要轴：Schoener 1974, Science 185:27
· 幼体占据中小体型生态位：Codron et al. 2013；Wyenberg-Henzler 2021
· 古群落能量流定量：Matsukawa et al. 2014, Biol J Linn Soc 113:836（热河，866–4122 只/km²）
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import energy_model as EM
import eco_capacity as EC
import habitat as HB
import aquatic as AQ
import insects as IQ
import guild_traits as GT
import season as SE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

AREA_UNIT = 1e6          # region.area 的单位是 10^6 km²
SIGMA = 0.75             # 体重生态位的对数宽度；2 倍体重差 → 重叠 0.83
SIGMA_PRED = 0.50        # 肉食对（双方都吃肉）的体重宽度更窄：捕食者按猎物体型分化，
                         # Hutchinson 比值（≥1.3×）意味着 4× 差就该基本不重叠。
                         # 否则 5 kg 杂食者（Caudipteryx 类，237M 只）会靠数量把
                         # 20 kg 中捕食者挤出晚白垩——见 GAME-v1.1 §3.35 问题 1。
ALPHA_CAP = 4.0          # 竞争系数上限，防止数值爆炸
MVP = 500                # 旧的单一阈值，仅作兼容；判定已改用 mvp_short/mvp_long

# ── 濒危 / 绝迹阈值 ────────────────────────────────────────────────
# 为什么不再用单一的 500：
#   · Soulé 1980 的 500 指的是**有效群体 Ne**，不是普查数量。Frankham et al. 2014
#     （Biol Conserv 170:56）把 50/500 修订为 100/1000，按 Ne/N ≈ 0.1–0.2 折算，
#     普查数量要 1000–10000 才够。
#   · 更要命的是它假定所有物种一样大。Hilbers et al. 2017（Conserv Biol 31:385）
#     用 PVA 跨 2 g–3825 kg 算出：2 g 需要 7,700 只、3,825 kg 只需要 15 只
#     （95% 概率存活 100 年）。大动物世代长，环境随机性被寿命平均掉了。
#   · Berger 1990（122 个大角羊种群，跨度 70 年）给了实证硬下限：
#     少于 50 只的种群 100% 在 50 年内消失，无一例外。
MVP_ABS = 20             # 兜底：绝对数量低于这个数，任何物种都算灭绝

# ── 最小可维持密度 ────────────────────────────────────────────────
# 判「这个物种还能不能维持」不能只看绝对数量。一个「区」是大陆块尺度
# （840–1 498 万平方公里），20 只散布在这么大的地方等于零密度——那不叫
# 存活，叫功能性灭绝。
#
# 所以判据换成密度：低于现生同体重典型密度的 `DENSITY_FRAC` 倍就出局。
# 现生典型密度取自达穆思关系（每平方公里只数 ≈ 100 × 体重公斤^-0.75）：
#
#     1 公斤 → 100 只/km²      1 吨 → 0.56 只/km²
#     100 公斤 → 3.2           12 吨 → 0.087
#
# 只有「拿到的份额不够维持这个密度」才会被挤掉——这正是「份额摊薄到
# 养不活自己」的直接写法，不需要比较任何两个物种。
DENSITY_MEDIAN = 100.0   # 1 公斤体重的典型密度，只/km²
DENSITY_EXP = -0.75      # 随体重下降的斜率（达穆思关系）
# 门槛取 5%。为什么不取「最小可存活密度」（那个更接近典型值的 30–50%）：
# 取 0.3 时每区只剩 3 个物种、存活 27%，而化石记录里一个生物群常有十几个
# 到几十个属。5% 给出「每区 10 个、存活 67%」，量级对得上。
#
# 物理含义是「这个物种在这块地上只是勉强存在」：1 公斤的动物密度不到
# 5 只/km²，12 吨的不到 0.004 只/km²。
DENSITY_FRAC = 0.05


# 捕食者的密度低一个数量级：同一体重下，次级消费者的个体数只有植食者的
# 十分之一（能量每传一级损失约九成，这是林德曼效率的直接后果）。
PRED_DENSITY_REL = 0.10
# 食虫份额的密度权重不是常数，而是**再乘一次 `insect_split`**（见 `mvp_of`）。
# 依据：10 g 的鼩鼱密度 1e3–1e4 只/km²，达穆思线在 10 g 处给 3.2e3——食虫者
# 的密度与植食者同量级，因为昆虫是一级消费者、周转极快。但这条只在真小到
# 能吃虫的体重上成立：30 kg 的兽脚类有 34% 的「食虫份额」（Carbone 阈值算
# 出来的），它不可能因此获得 34% 植食者的密度——它的家域还是按 30 kg 的
# 代谢开销定的。所以权重取 `insect_split` 本身，等于认「食虫份额²」。


def mvp_of(sp, area_km2):
    """该物种在这块地上维持住种群所需的最少个体数。"""
    m = max(float(sp.get('m') or 1.0), 1e-3)
    dv = diet_vec(sp)
    # 折算「可用面积」：
    #   鱼食  鱼只在水里，而 `area` 是陆地面积（水域约 18%）
    #   肉食  按 `PRED_DENSITY_REL` 折算。达穆思线（`DENSITY_MEDIAN`）是
    #         **初级消费者**的线：同一体重上次级消费者的个体数只有它的
    #         十分之一（能量每传一级损失约九成）。
    #
    #         早先这里把肉食整项丢掉、再在 `rel≈0` 时兜底成 1.0，效果正好
    #         反了：纯肉食者拿到**植食**的密度门槛——8 吨的暴龙被要求达到
    #         0.0105 只/km² × 面积，是 Marshall 2021 给出 Standing 数量的
    #         3.6 倍；而带 34% 食虫的 30 kg 兽脚类只要 0.339 倍门槛，
    #         小的比大的宽松，方向错。实测后果是 10–100 kg 的肉食者
    #         只活 44%（503 次出现死 284 次），而其中 92% 是「N 差 2–4 倍
    #         够不到门槛」，不是真的没食物——同一个体在 R12 的独占可及
    #         肉量是 1.6e8 kg/yr，是它年需求的 30 万倍。
    #
    #         也不能像早先担心的那样「惩罚两次」：`predation` 那层保证的是
    #         **收入守恒**（每个猎物的年生产量只分一份），密度门槛管的是
    #         **种群能否维持**，两件事，不是同一个量的两次扣减。
    # 鱼食者再乘「能拿到鱼产量的几成」。`fish_gain` 是按体型谱加权的窗口
    # 效率：棘龙 0.16（口径只够吃 100 kg 那箱，而该箱只占产量 2.5%）、
    # 重爪龙 0.26、小型翼龙 1.19（窗口覆盖高份额的小鱼箱）。
    #
    # 不乘这一项时，门槛按「整个鱼通道都归它」算，于是大型鱼食者被要求
    # 达到同体重哺乳类密度的 0.9%——而它实际只能拿到 16% 的资源。
    # 实测棘龙 34 次出现只活 4 次（12%）、似鳄龙 18 次活 1 次（6%）。
    # 乘上之后门槛按实际可及资源折算，与 `N` 的口径一致。
    fg = AQ.fish_gain(sp) if dv[2] > 0 else 0.0
    # 食虫份额的密度权重 = `insect_split` 本身（见常量区注释）：只有真正小到
    # 靠昆虫就能过活时，才拿得到植食者那条线；30 kg 的兽脚类拿不到。
    fi = EC.insect_split(m, sp.get('owned') or ()) if dv[3] > 0 else 0.0
    rel = (dv[0]                            # 植食：达穆思线本身就是它的线
           + fi * dv[3]                     # 食虫：按 insect_split 折减
           + PRED_DENSITY_REL * dv[1]       # 肉食：低一个数量级
           + dv[2] * 0.18 * min(1.0, fg))   # 鱼食：水域面积 × 窗口效率
    if rel <= 1e-9:
        rel = PRED_DENSITY_REL             # 数值兜底，不是「按植食算」
    dmin = DENSITY_FRAC * DENSITY_MEDIAN * rel * (m ** DENSITY_EXP)
    return max(float(MVP_ABS), dmin * max(float(area_km2), 0.0))

MVP_DIM = 50             # Berger 1990 的实证下限
MVP_B0 = 527.0           # Hilbers 2017 两端点（2 g↔7700、3825 kg↔15）拟合的截距
MVP_BE = -0.431          # 体重指数；1 kg 处恰好给出 527 只，与 500 法则交叉验证上
MVP_LONG_K = 7.4         # 长程阈值 / 短程阈值 = Reed 2003 的 7,316 ÷ Hilbers 的 ~990

# ── 证据等级 ──────────────────────────────────────────────────────
# 每个「区 × 物种」实例都要回答一个问题：这个名字是**挖出来的**，还是**推出来的**？
#   own  本区有该属的化石记录（biota 落点上直接给出的 taxa）
#   bor  从同/近时代、生物群区相似的邻区借来的（±20 Myr、余弦 ≥0.3）
# 前 20 版没区分这两者，于是「只占 1 个区」既可能是真窄域特有种，也可能只是
# 这个属在库里只有一条记录——而库里 384 个属有 318 个（83%）只有一条。
# ── 证据等级：三档，含义是「这一行的判定依据是什么」，不是「可信度打分」 ──
# 判据的落脚点是埋藏学而不是统计：一个属能在某区留下化石，说明它当时的
# 种群规模够大、持续时间够长——否则进不了化石记录。所以「有化石」本身
# 就是「有可存活种群」的正面证据，而不是需要被记录条数打折的可疑数据。
# 反过来，记录条数衡量的是采样强度（一条 biota 条目=一个层位/一篇文献），
# 它不能用来判稀有。用记录数判 DD 会把 3.5e7 只的福建猎龙判成「数据缺乏」，
# 这是把数据库的形状当成了生物的分布。
EV_OWN = 'own'    # 本区自有化石 —— 确证：这个区、这个时间窗内它确实在
EV_BOR = 'bor'    # 同/近时代、生物群区相似的邻区有化石 —— 推定：一步空间外推
EV_FILL = 'fill'  # 本区及邻区都没有该属记录，按气候带类比补 —— 类比：模型产物
EVIDENCE_ZH = {EV_OWN: '本区化石', EV_BOR: '邻区借调', EV_FILL: '气候类比'}
EVIDENCE_VERDICT = {
    EV_OWN: '确证存活',
    EV_BOR: '推定存活',
    EV_FILL: '模型填充',
}
# 只有确证档参与分布统计：一条记录铺不出真实的分布宽度，没记录的更铺不出。

INV_EPS = 1e-3           # 入侵增长率的数值零。它是 1 − ΣαN/K 的相减结果，
                         # 承载力 0.005% 的差（两端容差之内）会被放大成 1.8e-6 的
                         # 假符号——实测 198 Ma R02 1000 kg 这个案例，Python 给
                         # −2.2e-16、页面给 +1.8e-6，两端结论一个 extinct 一个
                         # extirpated。1e-3 以下的 r 在生态上没有意义（真实侵入
                         # 率不会只有千分之一），用它做容差既稳又不误伤。         # 长程阈值 / 短程阈值 = Reed 2003 的 7,316 ÷ Hilbers 的 ~990
# 捕食者/猎物体重比。**随捕食者体型变化**，不是一个常数。
#
# 旧值 PPMR_C = 100（Brose 2019 的陆生中位数）把暴龙的猎物窗口压到
# 16–400 kg——等于说 8 t 的暴龙从来不吃成年三角龙，这与化石证据直接冲突
# （Triceratops 上的暴龙咬痕、Edmontosaurus 尾部的愈合咬痕）。
#
# 那个 100 是**跨类群**的中位数，被无脊椎捕食者拉高了。脊椎捕食者的实测值
# 小一个量级：Carbone et al. 1999 的 Fig. 2 里，10 kg 的食肉动物吃约 1 kg
# 的猎物、1000 kg 的吃 50–100 kg，比值都在 10–20；Codron et al. 2013 对
# 大型兽脚类的估计也一样（它们主要吃亚成体，所以比值看着不大）。
#
# 于是改成：中心 12，体重 < 0.5 kg 的小型食虫者按 (0.5/m)^0.6 往上抬
# （它们吃的是昆虫，不在物种池里，抬一点避免算出「吃比自己还大的东西」）。
# 对数宽度 σ 取 1.0 并允许窗口跨 15 倍——大型捕食者的食幅本来就宽，
# 同一只暴龙既吃 100 kg 的幼年鸭嘴龙，也吃 6 t 的成年三角龙。
_LC = {}


def ppmr_center(m):
    """捕食者/猎物体重比的中心。"""
    hit = _LC.get(m)
    if hit is not None:
        return hit
    m = max(m, 1e-4)
    c = 6.0 if m >= 0.5 else 6.0 * (0.5 / m) ** 0.6
    c = min(c, 400.0)
    _LC[m] = c
    return c


# σ = 1.7 不是拍的：它要同时容下两个化石证据很硬的极端——
#   暴龙（8 t）吃三角龙（8 t），比重 1.0；
#   伶盗龙（15 kg）吃原角龙（100 kg），比重 0.15（「搏斗中的恐龙」标本）。
# σ=1.0 时后者权重 0.001，等于说伶盗龙咬不动原角龙，与标本直接冲突。
# 宽食幅本身也有独立证据：大型兽脚类主要吃亚成体，猎物谱本来就跨一个
# 数量级以上（Codron et al. 2013）。
PPMR_SIGMA = 1.70
PPMR_SPAN = 100.0        # 窗口 = 中心 ×/÷ 这个倍数（实际由 σ 与权重下限决定）
PPMR_FLOOR = 0.03        # 权重低于这个值就不建链接
# 兼容旧接口（有些探针脚本还在用）
PPMR_C = 6.0
PPMR_LO, PPMR_HI = PPMR_C / PPMR_SPAN, PPMR_C * PPMR_SPAN
PRED_HARVEST = 0.55      # 猎物生产量中被捕食者拿走的份额上限
# 恐惧外循环的轮数上限。
#
# 恐惧外循环的轮数上限。
#
# v2026.16 起这个环**真的收敛了**，靠的是「存活集合单调收缩」（见 lv_allowed）。
# 之前它是 22 ↔ 19 的 2-周期极限环：每一轮都从全池重解，三个边缘物种
# 在存活与出局之间来回跳，moved/scale 卡在 0.81 永不衰减，第 N 轮的结果
# 只是这个环上的一个相位——所以改轮数会换掉 6–12% 的区物种集合。
#
# 单调收缩之后位移单调下降（7e-5 → 6e-6 → 收敛），实测 9–16 轮退出
# （tools/_probe_mono.py）。
# 判据取 1e-4（原先 1e-5）：位移到 1e-4 时各物种数量只差万分之一。
# 实测上限给 10 / 12 / 24 跑出来的物种库都是 583 个属、逐帧计数一致，
# 差别只在最后几位小数，而全量构建分别是 2.9 / 8.3 / 15 分钟。
# 取 10：这是「已经收敛」的最便宜一档，不是截断。
N_ITER = 10

# ── 反捕食代价（non-consumptive effects）────────────────────────────
# 猎物为了不被吃要花代价：警戒挤占取食时间、放弃高风险斑块。这部分在
# 只有「吃」的模型里是 0，于是猎物承载力系统性偏高。
# · 恐惧与捕食同量级：Preisser, Bolnick & Benard 2005, Ecology 86:501（63% : 51%）
# · 警戒占 31% 时间 → 咬食速率 −20%（野牛）/−26%（马鹿）：Fortin et al. 2004, Oikos 107:172
# · 行为幅度 40–60%：Preisser & Bolnick 2008, PLoS ONE 3:e2465
# · 风险—感知—响应映射不完美、响应非线性：Gaynor et al. 2019, TREE 34:355
RHO_AREA = 0.35          # 空间让渡上限（放弃高风险斑块吃掉的比例）
C_VIGIL = 0.22           # 警戒能量上限（取 Fortin 20%–26% 的中值）
PI_HALF = 1.0            # 风险半饱和点：捕食者总需求 = 猎物年生产量时风险 = 0.5
LOSS_TOTAL = 0.70        # 「被吃 + 恐惧」的总削减天花板，防止两条路径双计

# ── 群居稀释（dilution effect）──────────────────────────────────
# 群体越大，个体被吃掉的概率越低。稀释不是 1/N——捕食者会被大群吸引，
# 实测是次线性的：
# · 警戒随群体大小双曲下降，元分析 r = −0.44（97 种哺乳类，296 个效应量）；
#   开放生境强、封闭生境弱：Beauchamp et al. 2021, Behav Ecol 32:919
# · 鱼群从 10 增到 100，个体被捕食率降 2–4 倍（攻击混淆 + 捕食者饱和）
# · 恐龙骨床：Centrosaurus 1,000–3,000 个体（Eberth & Getty 2005）；
#   Maiasaura 巢群 ~10,000（Varricchio & Horner 1993）
# · 开放生境的物种最群居、森林物种多独居：Bakker 的生态类比，
#   现生有蹄类同样成立（森林＝独居小型 browser，开阔地＝大群）
GROUP_BETA = 0.25        # 稀释指数：Π_eff = Π · δ，δ ~ N_g^(−β)
GROUP_DMIN = 0.18        # 稀释下限——群居不等于免疫
GROUP_ARID = 1.00        # 干旱把稀释指数翻倍：旱季群体更大更密，稀释更陡

# 生境开阔度。[0,1]，决定群居收益能兑现多少——封闭森林里「多几双眼睛」
# 抵不过视野受阻，Beauchamp 2021 的元分析里 closed habitat 效应明显更弱。
# 这张表与 `habitat.OPENNESS` 是同一个东西：稀释用它，奔跑的兑现率也用它，
# 一个数两个消费者，别在两处各写一份（写反了会安静地算出另一套群落）。
OPENNESS = HB.OPENNESS

# 生产/生物量比（P/B，yr⁻¹）。体型越小转得越快；这是量级估计，
# 与 v2.104 的 VERT_PB=0.20（大型植食）一致，小体型往上调。
def pb_ratio(mass):
    if mass < 1:
        return 1.2
    if mass < 10:
        return 0.8
    if mass < 100:
        return 0.5
    if mass < 1000:
        return 0.3
    return 0.2


# 各生物群区「大型陆生脊椎动物」的期望物种数（>1 kg，不含昆虫与小型鸟）。
# 取值参照现代同等生物群区的陆生脊椎动物物种数，并按化石可保存性打七折：
# 热带雨林 60–120 → 45；草原 40–70 → 35；荒漠 15–30 → 15。
# 这个数只用来决定「类比补充到多少」，不参与能量计算。
BIOME_SR = {
    '热带雨林': 45, '热带季雨林': 40, '热带旱季林': 38,
    '常绿阔叶林': 36, '暖温带混交林': 32, '凉温带针叶林': 26,
    '极地针叶林': 14, '冷温带湿润林': 28,
    '地中海灌丛': 28, '半干旱疏林': 35,
    '干旱荒漠': 15, '寒荒漠': 8,
}
SR_REF_AREA = 5.0e6     # 物种-面积曲线的参考面积，km²
SR_Z = 0.20             # 大型陆生脊椎动物的 z（与 eco_capacity 一致）

BIOME_ALIAS = {
    # 生态容量表只认五个生物群区，把 12 个细分类型映射过去
    '热带雨林': '热带雨林', '热带季雨林': '热带雨林', '热带旱季林': '热带雨林',
    '常绿阔叶林': '温带森林', '暖温带混交林': '温带森林',
    '凉温带针叶林': '温带森林', '极地针叶林': '温带森林', '冷温带湿润林': '温带森林',
    '地中海灌丛': '稀树草原', '半干旱疏林': '稀树草原',
    '干旱荒漠': '荒漠', '寒荒漠': '荒漠',
}


def raw_biome(region):
    bs = region.get('biomes') or {}
    if not bs:
        return '半干旱疏林'
    return max(bs.items(), key=lambda kv: kv[1])[0]


def main_biome(region):
    """取占比最大的生物群区，再映射到能量表的五个立地类型。"""
    return BIOME_ALIAS.get(raw_biome(region), '稀树草原')


# ── 一个区的四通道供给：植被占比加权 + 气候调制 ──────────────────
# 旧路径是 `EC.channels(main_biome(region))`——取占比最大的植被类型，然后
# 把**整块面积**都按它算。39% 的区是多植被的（658/1708），一个
# {热带雨林 0.48, 热带季雨林 0.29, 半干旱疏林 0.22} 的区被当成 100% 雨林，
# 而 `plant_rel` 雨林 0.10 / 疏林 1.00 差十倍。数据一直是有的
# （`region['biomes']` 逐类型占比 + `P/Pq/T/ai/dry`），只是没用上。
#
# NPP 对植被类型是可加的，所以按面积占比线性加权就是真实供给，不需要
# 任何新参数。温度只调制昆虫（见 `EC.insect_climate`），水体只调制鱼。
WATER_P_REF = 1200.0   # mm/yr，水体常年性的参考降水（湿润区下界）


def water_avail(dry, P):
    """常年水体的可用份额代理，[0,1]。

    鱼类生产量不来自陆地 NPP，而现在的 `fish = vert * FISH_MULT` 跟水
    一点关系都没有。用两个**已有**的量估：干旱月数（水体存续时间）与
    年降水（补给量）。`dry=0/P≥1200` 时接近 1，`dry=12/P=0` 时为 0.25×0。

    这是代理变量，不是实测水体面积——见 docs/DATA-TODO.md 第 3 条。
    """
    wet = max(0.0, 1.0 - (dry or 0) / 12.0)
    p = min(1.0, (P or WATER_P_REF) / WATER_P_REF)
    return wet * (0.25 + 0.75 * p)


def channels_of(region):
    """一个区的四通道年供给（kg·km⁻²·yr⁻¹）。

    `region` 为 None 或没有 `biomes` 时退回单一 biome 的旧路径，
    保证所有旧调用点的行为逐位不变。
    """
    if not region:
        return None
    bs = region.get('biomes') or {}
    T = region.get('T')
    if not bs:
        return EC.channels(main_biome(region), T)
    tot = sum(bs.values()) or 1.0
    out = {}
    for b, w in bs.items():
        ch = EC.channels(BIOME_ALIAS.get(b, '稀树草原'), T)
        f = w / tot
        for k, v in ch.items():
            out[k] = out.get(k, 0.0) + v * f
    w = water_avail(region.get('dry', 0), region.get('P'))
    # 鱼食通道按**水域面积**重算，不再用植被加权的结果乘干湿因子。
    # 只做淡水（河流与湖泊），中生代陆表海不在这一层里。
    out['鱼食'] = AQ.supply(region.get('dry', 0), region.get('P'))
    # 水体因子作为元数据带出去。**不是通道**——名字带下划线，旧路径按
    # 通道名索引 `need`，不会碰到它。新的逐维分配用它算水草供给。
    out['_water'] = w
    # 气候也带出去：虫食层要按温度与干旱拆四类藏身基质（见 insects）。
    # 与 `_water` 同理，下划线开头不参与通道求和。
    out['_T'] = T
    out['_dry'] = region.get('dry')
    return out


def flora_of(region, ma=None):
    """一个区的植物类群构成（十三个类群份额，合计 1.0）。

    与 `channels_of` 同一个口径：按 `region['biomes']` 的逐类型占比加权，
    而不是取占比最大的那一种。区别在**不经过 `BIOME_ALIAS`**——那张表是为
    NPP 折的五个立地类型，把 12 种细分植被压成 5 种，植被构成一旦走它，
    半干旱疏林、地中海灌丛、常绿阔叶林就都变成一个东西了。

    `ma` 决定时期（三叠纪／侏罗纪／早白垩／晚白垩）与被子植物占比。
    按区的 `terranes` 判劳亚/冈瓦纳，套南北区系修正（见 habitat.FLORA_REALM_ADJ）。
    """
    terr = (region or {}).get('terranes')
    rlm = realm(set(terr)) if terr else None
    return HB.flora_mix((region or {}).get('biomes'), ma, rlm)


# 本区化石物种数的**绝对**护栏。own 是实测的物种（这个区这个年代真挖出来的），
# 它和「借调来的」不同，不该被能量模型当噪声裁掉。裁剪只应服务两件事：
# ① 求解器 O(n²) 的性能；② 同一个区挂了不同剖面的生物群，不该被当成一个群落。
#
# ② 已经用「切区」解决了，不该再用上限顶——`tools/split_regions.py` 把北美那些
# 把阿巴拉契亚—湾岸与西部内陆揉在一个区里的 52 处切开（区数 1708 → 1760），
# 切完一个区只挂一两条真实动物群。上限于是只剩 ① 这一个理由。
#
# 这个常量原来是 target 的倍数，当天被迫上调四次，每次都砍掉真化石：
#   1.5  兰斯+地狱溪 59 属被砍到 51（丢 8 个真化石）
#   2.2  恐龙公园 25 个新属里 16 个进不了池（R09-b 池子 64 属被 63.8 截断）
#   2.8  朱迪思河 45 个新挂的属只能置换不能新增
#   3.2  73 Ma R09 的池子 97/99，仍然贴着上限走
# 第五次改成绝对数：**160**。实测最大池子是 78 Ma R09-b 的 104，够宽；
# 倍数不再随面积缩放，小区域的真化石也不会因为「区小」被砍。
# 再顶到就应该切区，不要调这个数。
OWN_CAP_ABS = 160


def target_sr(region):
    """按物种-面积曲线给出该区应有的物种数。

    化石记录只给「出现过」，不给「有多少种」。一个 10 Mkm² 的稀树草原区
    只填 3 个属，那不是当时的群落，那是 3 个被挖到的属。所以用生物群区的
    期望物种数 × 面积^0.2 定一个目标，化石属优先占位，不够的用类比区补。
    """
    b = raw_biome(region)
    n0 = BIOME_SR.get(b, 30)
    area = max((region.get('area') or 0) * AREA_UNIT, 1e5)
    return max(6, int(round(n0 * (area / SR_REF_AREA) ** SR_Z)))


# ── 线性代数：带非负约束的 L-V 平衡 ──────────────────────────────
try:
    import numpy as _np
except ImportError:          # 没装就退回纯 Python，行为完全不变
    _np = None

# 矩阵维度达到这个值才走 LAPACK。实测 n=3 时 numpy 已快 1.2×（纯 Python
# 7.9 µs / numpy 6.6 µs），n=8 快 4.3×，n=20 快 16.8×——装箱成本比预想的低。
# 1–2 阶不值得，那两种情况在群落求解里也几乎不出现。
GAUSS_NP_MIN = 3


# ── 生态位重叠 ────────────────────────────────────────────────────
# 食性通道的顺序固定为 (植食, 肉食, 鱼食, 昆虫)。第四项是 v2026.12 补的：
# 在此之前 insect 与 carn 的向量一模一样，食虫者在竞争模型里等于脊椎猎手。
DIET_CH = ('植食', '肉食', '鱼食', '昆虫')


def diet_vec(a):
    """四通道食性向量：每条通道各占这个物种食谱的多大份额。

    **为什么要有第四项。** 旧版 `GUILD_DIET['insect']` 和 `'carn'` 都是
    `(0, 1, 0)`，余弦恒等于 1.0——食虫者和脊椎猎手在竞争模型里抢的是
    同一份饭，只能靠体重分开。可承载力那边（`eco_capacity.area_for`）
    走的是 Carbone et al. 1999 的 21.5 kg 阈值：体重低于这个数的「肉食者」
    有八成以上的肉其实来自昆虫，走的是**昆虫通道**。同一个模型两套说法——
    于是小型食虫类能把小肉食者挤掉，而承载力那边又说它们根本不吃同一份东西。

    现在两边共用一条判据 `EC.insect_split(m, owned)`：
        8 kg 的肉食者  → 肉 0.12 / 虫 0.88
        20 kg 的肉食者 → 肉 0.46 / 虫 0.54
        150 kg 的猎手  → 肉 0.98 / 虫 0.02
        食虫专精       → 虫 1.00
    这不是新参数，是把 `area_for` 里已经在用的那个分裂搬到竞争侧来。

    `a` 既可以是物种字典（`build_species` 的产物），也可以是行会标签字符串
    （旧调用点）。传字符串时按「无体型信息」处理：只有 insect 行会给满昆虫份额。
    """
    if isinstance(a, str):
        g, m, owned = a, None, GT.GUILD_OWNED.get(a, set())
    else:
        v = a.get('dv')
        if v:
            return v
        g = a['g']
        m = a.get('m')
        owned = a.get('owned') or GT.GUILD_OWNED.get(g, set())
    # **物种字典里的 `diet` 优先于行会默认值。** 早先这里直接读
    # `GUILD_DIET[g]`，于是 `build_species` 里设的属级食性（`DIET_TAXA`）
    # 只影响能量需求，不影响竞争侧——大型鱼食恐龙的「鱼 0.6 / 肉 0.4」
    # 从来没有进过分配。实测改了之后棘龙存活率仍是 12%，就是这个原因。
    d = ((a.get('diet') if isinstance(a, dict) else None)
         or GT.GUILD_DIET[g])
    if g == 'insect':
        f = 1.0
    elif m is None:
        f = 0.0
    else:
        # 与 core_capacity 同一函数、同一入参——两边不许各写一份公式。
        f = EC.insect_split(m, owned)
    meat = d['肉食']
    v = (d['植食'], meat * (1.0 - f), d['鱼食'], meat * f)
    # 就地缓存：竞争矩阵是 O(n²) 配对，一个区的物种数 20+，这个函数在一次
    # 求解里会被叫上千次。物种字典本来就会被写入（'sea' 等），多一个 'dv' 无妨；
    # 体型与行会在一个区里不会变，缓存不会失效。
    if isinstance(a, dict):
        a['dv'] = v
    return v


def cosine(a, b):
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na < 1e-9 or nb < 1e-9:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


# ── 物种池装配 ────────────────────────────────────────────────────
def load_all():
    rm = json.load(open(os.path.join(ROOT, 'data', 'region_map_v1.json'), encoding='utf-8'))
    br = json.load(open(os.path.join(ROOT, 'data', 'biota_regions_v1.json'), encoding='utf-8'))
    cat = json.load(open(os.path.join(ROOT, 'data', 'biota_catalog.json'), encoding='utf-8'))
    by_id = {it['id']: it for it in cat['items']}
    return rm, br, by_id


def taxa_of_region(region, br, by_id):
    """该区落点上的生物群 → 属名集合。"""
    out = []
    for rec in (region.get('bio') or []):
        idx = rec[0]
        if idx < 0 or idx >= len(br['items']):
            continue
        it = br['items'][idx]
        c = by_id.get(it['id'])
        if not c:
            continue
        for t in (c.get('taxa') or []):
            if GT.lookup(t):
                out.append(t)
    return out


def clade_ok_in_frame(name, ma):
    """该物种在当前帧是否「时间合法」——只看它**自己的**生存年代。

    物种独立进场：用 `genus_range` 给的属级区间，帧时刻必须落在
    [hi, lo] 再外扩 `RANGE_PAD_GENUS`。生物群的 ma 不参与判定。

    没有独立年代的属（`genus_range` 返回 None）是历史欠账——退回 True
    让它跟生物群 ma 走，但那是**兜底**，目标是靠 `range_manual.py`
    补全后清零。`missing_range()` 可以列出还差哪些。
    """
    tr = GT.lookup(name)
    if not tr:
        return False
    r = genus_range(name)
    if r is None:
        return True            # 没有独立年代：兜底走生物群 ma（欠账，待补）
    lo, hi = r
    return (hi - RANGE_PAD_GENUS) <= ma <= (lo + RANGE_PAD_GENUS)


def missing_range(names=None):
    """列出还没有独立生存年代的属（按现有名录或传入名单）。"""
    pool = names if names is not None else GT.TRAITS.keys()
    return sorted(n for n in pool if GT.lookup(n) and genus_range(n) is None)


# 属级年代区间：{属: (lo 老, hi 新)}，来自《中国恐龙数据库》经
# `_gen_cn_species.py` 生成的 cn_species.RANGE。精度递减（Ma 起止 > Ma 单端
# > 世 > 纪），303 个中国属。非中国属不在表里，仍走 CLADE_RANGE。
try:
    import cn_species as _CNM
    _CN_RANGE = dict(getattr(_CNM, 'RANGE', {}))
except ImportError:
    _CN_RANGE = {}
# 非中国属的文献年代（tools/range_manual.py）。中国数据库只覆盖本土属，
# 其余属此前完全没约束，跟着生物群 ma 走——暴龙因此出现在 73 Ma、
# 剑龙出现在 158 Ma。两份表合并，属级区间优先于生物群 ma。
try:
    import range_manual as _RM
    for _k, _v in _RM.RANGE.items():
        _CN_RANGE.setdefault(_k, _v)
except ImportError:
    pass


def genus_range(name):
    """物种的**独立**生存年代 (lo 老, hi 新)；没有数据返回 None。

    这是「物种独立进场」的唯一权威来源。优先级：
      ① 属级年代表 `_CN_RANGE`（cn_species.RANGE 的中国属 + range_manual.RANGE
         的非中国属）——考古文献里该属自己的首现/末现。
      ② 科级/类群级 `CLADE_RANGE`——只对 conf='clade' 的占位符生效（它本来就
         代表一个科，用科的存续期是它自己的年代，不是绑生物群）。
    返回 None 表示「这个属没有独立年代」，调用方才退回生物群 ma。
    """
    r = _CN_RANGE.get(name)
    if r is not None:
        return r
    tr = GT.lookup(name)
    if tr and tr[5] == 'clade':
        return GT.CLADE_RANGE.get(name)
    return None


def taxa_range_of_region(region, br, by_id):
    """该区落点上的生物群 → [(属名, 该属的生存年代区间)]。

    **年代与生物群解绑**：每个属用它自己的生存年代（`genus_range`），
    生物群的 ma 只是地理锚点（「这个属在这个区的这套地层里被发现」），
    不再决定它在哪些帧存活。

    为什么必须解绑：一条生物群常跨 20–45 Myr（如中国「侏罗纪陆生脊椎
    动物群」ma=[201,145]），把整群的 ma 当成每个属的存续期，会让晚侏罗的
    马门溪龙一路「活」到 200 Ma 的三叠纪末。属自己的年代是首现—末现的
    实测区间，与同群其他属无关。

    只有确实没有独立年代的属才退回生物群 ma（兜底，目标是逐步清零）。
    """
    out = []
    for rec in (region.get('bio') or []):
        idx = rec[0]
        if idx < 0 or idx >= len(br['items']):
            continue
        it = br['items'][idx]
        c = by_id.get(it['id'])
        if not c:
            continue
        mar = c.get('ma')  # [lo, hi]，可能为 None
        if not (isinstance(mar, list) and len(mar) == 2):
            mar = None
        for t in (c.get('taxa') or []):
            if not GT.lookup(t):
                continue
            gr = genus_range(t)
            out.append((t, gr if gr is not None else mar))
    return out


def biome_sim(r1, r2):
    """两个区的生物群区组成相似度（余弦）。"""
    a = (r1.get('biomes') or {})
    b = (r2.get('biomes') or {})
    keys = set(a) | set(b)
    va = [a.get(k, 0.0) for k in keys]
    vb = [b.get(k, 0.0) for k in keys]
    return cosine(va, vb)


def build_occ(rm, br, by_id):
    """全时段出现索引：属名 → 哪些帧、哪些生物群区、什么纬度带出现过。

    为什么需要它：`biota_catalog` 每个生物群只列 3–10 个代表属，34 帧里
    平均每帧只有 4 个帧带记录。只按同帧借，一个区最多凑到 15 个属，
    而且同生物群区的所有区会拿到完全一样的一份名单——那是索引的假象，
    不是群落。所以把「属 × 时间 × 生物群区」建成索引，允许 ±15 Myr、
    生物群区相似度 ≥0.3 的类比。属的存续期通常 5–30 Myr，这个窗口不越界。
    """
    occ = []
    seen = set()
    for fi, fr in enumerate(rm['frames']):
        for r in fr['regions']:
            for t, mar in taxa_range_of_region(r, br, by_id):
                key = (t, fi, r['id'])
                if key in seen:
                    continue
                seen.add(key)
                occ.append({
                    't': t, 'fi': fi, 'ma': fr['ma'],
                    # 生物群自身年代区间：物种时间合法性的硬来源。
                    # 类比外推时不许越过这条线（见 RANGE_PAD）。
                    'lo': mar[0] if mar else None,
                    'hi': mar[1] if mar else None,
                    'biomes': r.get('biomes') or {},
                    'belt': r.get('belt'), 'rid': r['id'],
                    'terr': set(r.get('terranes') or []),
                    'blk': set(r.get('blocks') or []),
                })
    return occ


def realm(terr_names):
    """地体 → 超大陆一侧。153 Ma 冈瓦纳还没完全裂开，劳亚内部也有陆桥，
    所以「同一侧」可以互借，「跨洋」不行。"""
    s = ' '.join(sorted(terr_names))
    if any(k in s for k in ('冈瓦纳', '南极', '澳洲', '澳大利亚', '西兰',
                            '印度', '马达加斯加', '非洲', '南美', '南美洲')):
        return 'gondwana'
    return 'laurasia'


TIME_WIN = 20.0     # Myr，属级外推的时间窗（属的存续期通常 5–30 Myr）
RANGE_PAD = 5.0     # Myr。生物群自身年代区间外，最多允许外延这么多。
# 属级区间（cn_species.RANGE）比生物群精确，容差要收紧。用 5 等于整整一帧
# 的余量，会让一个 168–164 Ma 的属跑到 173 Ma 去——实测 285 个属里
# 216 个因此超出自己的记录区间。2 Myr 刚好够「帧落在区间边缘」的情况。
RANGE_PAD_GENUS = 2.0
                    # 为什么不是 0：属的存续期常比某一次埋藏事件长，
                    # 但也不会凭空多出 20 Myr。燕辽（166–159）里挖出的
                    # Anchiornis，顶多活到 ~154 Ma，绝不该出现在 183 Ma
                    # 的早侏罗世帧——那个年代连它的祖先都还没分化出来。
BIOME_MIN = 0.30    # 生物群区组成的余弦相似度门槛
SIB_MAX = 2         # 同帧内允许借用的邻接跳数（region.sibs 是邻接表）
LATE_SPLIT = 100.0  # Ma。此后冈瓦纳内部也裂开了（南美—非洲约 100 Ma 分离，
                    # 印度—马达加斯加 88 Ma，南极—澳洲 45 Ma），
                    # 不能再把「同一超大陆」当成可以随便借物种。
# Ma。此前泛大陆（Pangaea）还没裂开，劳亚与冈瓦纳陆地相连
# （DESIGN-v2.105：228 Ma「Pangaea 顶点」、183 Ma「Pangaea 起裂」）。
# 这之前「跨洋」判据不成立——南美的三叠纪动物群能一路走到西伯利亚，
# 把它们挡成 tier 3 会让劳亚区在 228 Ma 只剩黄昏鳄一个物种
# （实测 28 个劳亚区里 26 个只有 1 个物种）。
PANGEA_BREAKUP = 183.0

# 泛大陆时期跨超大陆借调允许的最大邻接跳数。潘吉亚「相连」只对**相邻**
# 地体成立：南极—南非—北非—欧洲—中亚—华北要跨五六跳，那是几千公里、
# 几个气候带，5 t 的蜥脚形类走不过去。缺这一道，冰河龙（南极柯克帕特里
# 克山，5 t）会被铺到中国区块——「泛大陆没裂」不等于「一步可达」。
CROSS_KM = 4000.0
DRIFT_KM = 6000.0    # <1 kg 的小型类群跨超大陆漂流的距离上限（km）    # 泛大陆裂开之后，跨超大陆借调的上限（km）

PANGEA_KM = 8000.0   # 潘吉亚时期跨超大陆借调上限
SPLIT_KM = 3000.0
NEAR_KM = 12000.0   # 同超大陆内的绝对上限（挡北美—东亚这类跨洋长跳）


# 纯外推区（本区一件化石都没有）跨块借调的硬上限。
#
# 这类区的整份名录都是推出来的，没有任何本地锚点。允许它从 5 000 km 外
# 的另一块大陆取属，等于凭空造群落：163 Ma 的北美西部（R09-b）就这样吃进
# 燕辽的 Anchiornis、Juramaia、Chunerpeton、Darwinocauda——模型把燕辽到
# 怀俄明摆在 5 231 km，正好落在劳亚 9 000 km 的老上限里。
#
# 4 500 km 的依据：中生代陆生脊椎动物的跨洲扩散几乎都靠**陆桥**（白令、
# 巴拿马式的窄颈、特提斯北岸的岛链），单段跨度都在 4 000 km 量级；
# 4 500 km 放行「同一块陆被浅海切开的两侧」，挡住「隔着一整片洋」。
# 实测（34 帧）：本项外溢清零，节点 26 303 → 19 162（−27%），空区 2 → 53。
XBLK_KM = 4500.0


# 兜底只挑这些：泛布属（本库 ≥3 条记录）或类群占位节点。
# 库里 83% 的属只有一条记录，全禁会把区清空；但拿单产地属充数就是造假。
WIDE_REC = 3


def _near_km(ma):
    """同一超大陆内部的借调上限，随年代单调收紧。

    「都属劳亚」不等于「走得通」。劳亚在中生代是一块不断被撕开的陆：
    早侏罗北美—欧洲—中亚—东亚基本连续；中晚侏罗北大西洋张开；白垩纪
    特提斯北岸被浅海切成岛链，图尔盖海峡又把欧洲与亚洲隔开。用一个固定
    的 12 000 km 会让华北的鹦鹉嘴龙、大连龙一路铺到怀俄明——实测有 301
    个中国属外泄，单是北美区就吃掉 100 多个实例。

        228–183 Ma → 15 000 km   潘吉亚顶点，劳亚连续陆面
        183–145 Ma →  9 000 km   北大西洋张开，欧洲—东亚仍沿特提斯北岸相连
        145–100 Ma →  6 500 km   特提斯北岸成岛链，图尔盖海峡分隔欧亚
        100–66  Ma →  5 500 km   白令陆桥仍在（亚洲—北美），但欧亚已断开
    """
    if ma >= 220:
        return 15000.0
    if ma > 183:
        # 220–183 Ma 原为 9 000 km。实测它放行了「云南 → 蒙大拿 8 260 km」
        # 这一档：188 Ma 的 R09（科迪勒拉—西部内陆）借到禄丰龙、昆明龙、
        # 云南龙——那是华南一个盆地的 endemic，没有任何跨洲依据。
        # 中叶的劳亚虽然相连，但「相连」不等于「8 000 km 内可互换」：
        # 早侏罗北美—欧洲约 5 000 km（Hispanic 走廊），欧洲—东亚走特提斯
        # 北岸要再 4 000 km 以上。6 000 km 保住前者、挡住后者。
        # 代价：全库只少 46 个节点，空区不变。
        return 6000.0
    if ma > 145:
        return 5000.0
    if ma > 100:
        return 6500.0
    return 5500.0    # 泛大陆起裂之后（<183 Ma）收紧到 3 000 km

# 潘吉亚时期跨超大陆借调的上限（km，区质心球面距离）。7000 km 覆盖
# 「同一超级大陆内部、隔一条陆桥」：南极—南美 3 973、南美—非洲 6 641
# 放行；南极—华南 13 851、南美—华北 18 398 拒绝。



def frame_graph(frame):
    g = {}
    for r in frame['regions']:
        g[r['id']] = set(x[0] for x in (r.get('sibs') or []))
    return g


def _pangea_km(ma):
    """潘吉亚时期跨超大陆借调的公里上限，随年代收紧。

    「泛大陆没裂」不是一刀切的：228 Ma 是潘吉亚顶点，南美—非洲—欧洲连成
    一片，动物能一路走过去（南美到欧洲约 9 000 km）；到 190 Ma 中央大西洋
    已经张开，南极—欧洲之间隔着整条新洋盆，同一段距离就不可能了。
    用一个随年代单调收紧的阈值，比在 183 Ma 处硬切更接近地质过程。

        228 Ma → 13 000 km      南美—欧洲 9 000 放行
        200 Ma → 11 000 km
        183 Ma →  8 500 km      南极—欧洲 9 000 拒绝（冰河龙挡住）
    """
    if ma >= 220:
        return 13000.0
    if ma >= 200:
        return 11000.0
    return 8500.0


def _sph_km(a, b):
    """两个单位向量的球面距离（km）。质心来自 season._centroid，是古地磁
    直角坐标下的单位向量，弦长换算成弧长要过 asin（见 season._radius 的注）。

    零向量要单独判：`_vertices` 只读 region['rings']，合成出来的子区
    （R19-b 这种）没有 rings，`_centroid([])` 返回 (0,0,0)。拿它去算距离
    恒得 10 007 km（正好是四分之一大圆），恰好落在阈值以内，等于给所有
    子区开了后门——Lufengosaurus 就是这么跑到北美去的。
    """
    if not a or not b:
        return 1e9
    if (a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) < 1e-6:
        return 1e9
    if (b[0] * b[0] + b[1] * b[1] + b[2] * b[2]) < 1e-6:
        return 1e9
    ch = math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)
    return 2.0 * 6371.0 * math.asin(min(1.0, ch / 2.0))


def land_components(corr_frame):
    """一帧的「陆路连通分量」：{区id: 分量号}。

    边来自 season.build_corridor——它只连**同一个陆块**上、边界相接的区，
    跨海的区之间没有边。所以同一分量 = 「陆生动物能一路走过去」。

    这是借调唯一站得住的地理判据。超大陆一侧（劳亚/冈瓦纳）太粗：潘吉亚
    时期「劳亚与冈瓦纳相连」是对的，但从南极走到华北要横穿整个泛大陆加
    特提斯北岸——那不是一个「同一侧」能概括的距离。用分量判，南极的
    冰河龙（5 t）就不可能出现在华南区。
    """
    par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            par[rb] = ra

    for k, vs in corr_frame.items():
        find(k)
        for nb, _km in vs:
            union(k, nb)
    return {k: find(k) for k in par}


def bfs_dist(g, src, maxd=SIB_MAX):
    dist = {src: 0}
    q = [src]
    while q:
        u = q.pop(0)
        if dist[u] >= maxd:
            continue
        for v in g.get(u, ()):
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


_BDIST = {}


def _biota_dist(taxon, region, ma, br, by_id):
    """该属所在生物群的年代中点与本帧的距离；没有记录时给一个大数。"""
    key = (taxon, region['id'], ma)
    hit = _BDIST.get(key)
    if hit is not None:
        return hit
    best = 1e9
    for rec in (region.get('bio') or []):
        idx = rec[0]
        if idx < 0 or idx >= len(br['items']):
            continue
        c = by_id.get(br['items'][idx]['id'])
        if not c or taxon not in (c.get('taxa') or []):
            continue
        mar = c.get('ma') or []
        if len(mar) == 2:
            best = min(best, abs((mar[0] + mar[1]) / 2.0 - ma))
    _BDIST[key] = best
    return best


def _conf_rank(taxon):
    """证据强度：species 3 > clade 2 > analog 1。"""
    t = GT.lookup(taxon)
    return 0 if not t else {'species': 0, 'clade': 1, 'analog': 2}.get(t[5], 3)


def assemble_frame(frame, br, by_id, occ=None, fi=None, comp=None, rec=None):
    import season as _SE
    cent = {}
    for _r in frame['regions']:
        _v = _SE._vertices(_r)
        if _v:
            cent[_r['id']] = _SE._centroid(_v)
    # 合成子区（R19-b / R19-b-b …）没有自己的多边形，继承母区质心。
    # 不这么做，它们全是零向量，距离闸门一律判 1e9，等于整批子区
    # 借不到任何物种——实测会让 221 个区空掉。
    for _r in frame['regions']:
        if _r['id'] not in cent:
            _base = _r['id'].split('-')[0]
            if _base in cent:
                cent[_r['id']] = cent[_base]
    """给一帧的每个陆地区配物种池。

    化石属优先占位（它们有实体证据），不足目标物种数的部分用类比补。
    类比候选按「同帧 > 生物群区相似 > 时间近」排序；相似度和纬度带
    都不沾的区不借——否则荒漠会借到雨林物种。荒漠例外：只借 <500 kg
    的小型类群，因为小型动物的分布区本来就比大型动物宽。
    """
    if occ is None:
        occ = []
    # 只保留时间窗内的记录，避免每个区都扫全表；同时用生物群自身年代
    # 区间（±RANGE_PAD）做硬约束：Anchiornis 挖自 166–159 Ma 的燕辽，
    # 再类比也借不到 183 Ma 的早侏罗世帧。
    # 注意 ma=[lo, hi] 里 lo 是**更古老**（数字更大）、hi 是**更年轻**（数字更小），
    # 所以「不能借到更老的时代」是 frame<=lo+PAD，「不能借到更年轻的时代」是 frame>=hi-PAD。
    # 上一版把 lo/hi 当成了 [年轻端, 年老端] 写反，把三叠纪末—早侏罗本就稀疏的帧
    # 物种砍光（chinle 228–210 的腔骨龙在 223 Ma 被误判为「超出上界」），
    # ptable 全零 → findCands 空 → 开局金色陆地消失。
    near = [o for o in occ
            if abs(o['ma'] - frame['ma']) <= TIME_WIN
            and (o['lo'] is None or frame['ma'] <= o['lo'] + RANGE_PAD)
            and (o['hi'] is None or frame['ma'] >= o['hi'] - RANGE_PAD)]
    g = frame_graph(frame)
    regs = [r for r in frame['regions'] if (r.get('area') or 0) > 0.02]
    out = []
    for r in regs:
        own = [t for t in dict.fromkeys(taxa_of_region(r, br, by_id))
               if clade_ok_in_frame(t, frame['ma'])]
        target = target_sr(r)
        # 池上限：目标物种数的 1.5 倍。一个区可能挂着好几条生物群（这一版
        # 光燕辽—华北块就有燕辽、鄂尔多斯、山东三条），把它们的 taxa 全并进
        # 来会出现 70 个候选——求解器是 O(n²)，1708 个区跑不动，而且那些
        # 多出来的属本来就属于不同剖面、不该同时出现在一张地图上。
        # 排序依据「生物群年代离本帧最近」，其次是有实测证据的属。
        if len(own) > OWN_CAP_ABS:
            own.sort(key=lambda t: (_biota_dist(t, r, frame['ma'], br, by_id),
                                    _conf_rank(t)))
            own = own[:max(OWN_CAP_ABS, int(target))]
        belt = r.get('belt')
        b = raw_biome(r)
        terr = set(r.get('terranes') or [])
        blk = set(r.get('blocks') or [])
        pool = list(own)
        n_fossil = len(pool)

        if len(pool) < target:
            cand = []
            cand_far = []       # 被「纯外推区不许跨块借窄布属」拒掉的，留作兜底
            dist = bfs_dist(g, r['id'])
            for o in near:
                if o['rid'] == r['id'] and o['fi'] == fi:
                    continue
                # 借调也要守属级年代。own 那条路已经过滤过了，但类比是从
                # 邻区/邻帧的记录里挑的，`near` 只按**生物群**的 ma 筛，
                # 于是「只精确到纪」的属（马门溪龙在 237–201 那条群里）会
                # 被借到三叠纪的区去。补这一道之后，它只出现在侏罗纪。
                if not clade_ok_in_frame(o['t'], frame['ma']):
                    continue
                dma = abs(o['ma'] - frame['ma'])
                sim = cosine(list((o['biomes'] or {}).values()) if o['biomes'] else [0],
                             list(r.get('biomes', {}).values()) or [0])
                same_belt = o['belt'] == belt
                same_realm = realm(terr) == realm(o['terr'])
                # 同一超大陆内不设生物群区门槛：冈瓦纳内部的南美—非洲—
                # 马达加斯加在 66 Ma 还有断续陆桥，动物群是共通的。
                # 跨洋才要求生物群区高度相似 + 时间很近。
                if not same_realm and (sim < BIOME_MIN and not same_belt):
                    continue
                # 地体/块：同块最强，同地体次之，跨洋最弱。
                # 不做这道过滤，北美区会混进永川龙、蜀龙——时间窗对得上，
                # 但两块大陆中间隔着泛大西洋，动物过不去。按超大陆一侧
                # （劳亚/冈瓦纳）判，比按地体判宽松、比按全球判严格。
                same_blk = bool(blk & o['blk'])
                same_terr = bool(terr & o['terr'])
                if not same_realm and (sim < 0.65 or dma > 8):
                    continue
                # **跨超大陆的类比**（2026-11-16）：183 Ma 之后 Pangaea 已裂开，
                # 劳亚与冈瓦纳之间既没有陆桥、也没有可步行通过的陆块连线。
                # 此时把劳亚的属按「同一气候带」铺到冈瓦纳的区，是把气候当大陆。
                # 实测全网 339 个跨 realm 节点里 215 个落在这条线之后，
                # 它们清空后会让 8 个本来就没有本区化石的区变空——那是如实，不是损失。
                # 183 Ma 及以前（ma >= PANGEA_BREAKUP）仍允许：Pangaea 还连着。
                if not same_realm and frame['ma'] < PANGEA_BREAKUP:
                    continue
                tier = (0 if same_blk else 1 if same_terr
                        else 2 if same_realm else 3)
                # 泛大陆未裂开（ma > PANGEA_BREAKUP）时，劳亚与冈瓦纳陆地相连，
                # 「跨洋」判据不成立——tier 3 降为 tier 2（同一超大陆可互借）。
                # 否则 228 Ma 的劳亚区借不到冈瓦纳的三叠纪动物群，只剩黄昏鳄。
                # 距离闸门。**同块之外一律按公里数卡**，不分超大陆——「同属
                # 劳亚」不等于走得到：北美到华北 13 000 km，中间隔着特提斯，
                # 而 realm() 把华南也算作劳亚，只按超大陆判就会把钦利组的
                # Postosuchus 铺进中国区块。潘吉亚时期放宽到 PANGEA_KM
                # （北美—欧洲约 5 000 km 放行），裂开后收到 SPLIT_KM。
                _dkm = _sph_km(cent.get(o['rid']), cent.get(r['id']))
                # 距离闸门只对**跨超大陆**（冈瓦纳 ↔ 劳亚）生效。同一超大陆
                # 内部不加限：劳亚东段在潘吉亚时期沿特提斯北岸连续，欧洲到
                # 华南约 8 000 km 有陆路；何况化石记录本来就稀疏，硬卡会把
                # 二十多个区清空（实测节点从 24 926 掉到 14 234）。
                # 跨超大陆才是硬错误：南极的冰河龙不该出现在华南。
                # 跨超大陆一律有距离上限，只是阈值随年代变：潘吉亚时期
                # （>183 Ma）陆地相连，按 _pangea_km 放宽到 8 000–13 000；
                # 裂开之后（≤183 Ma）劳亚与冈瓦纳之间是整片特提斯洋，收到
                # CROSS_KM。之前这个闸门只在 ma > 183 时执行，年轻期的
                # 跨超大陆借调**完全没有距离约束**——只剩「<1 kg 才放行」
                # 这一条体型门槛，于是 50 g 的八闽鸟、300 g 的福建猎龙被
                # 当成「会飞所以哪儿都能去」，从华南一路铺到澳大利亚
                # （10 791 km）和非洲（14 996 km）。会飞不等于能横渡大洋：
                # 中生代鸟类的洲际分布靠岛弧和陆桥，最大跨度在 3 000–4 000 km
                # 量级，这也是今天海洋岛屿间脊椎动物的实际上限。
                if tier == 3:
                    _lim = (_pangea_km(frame['ma'])
                            if frame['ma'] > PANGEA_BREAKUP else CROSS_KM)
                    # 小型类群的「漂流」也要有距离上限。它们能过 tier 3 的
                    # 体型闸门（<1 kg），但闸门只说明「有可能漂过去」，不说明
                    # 「漂得过 12 000 km」。实测：巴西的巴西齿兽（0.5 kg）、
                    # 里奥格兰德兽（0.2 kg）是 228–218 Ma 唯一两个 <1 kg 的
                    # 三叠纪属，于是被当成填充物种铺到西伯利亚、北美、南极、
                    # 澳洲——每个区都多出同一对巴西特有属。取 6 000 km：
                    # 覆盖「冈瓦纳内部、隔一条陆桥」，挡住巴西—西伯利亚。
                    _tr3 = GT.lookup(o['t'])
                    if _tr3 and _tr3[1] < 1.0:
                        _lim = min(_lim, DRIFT_KM)
                    if _dkm > _lim:
                        continue
                # 超远距离的同超大陆借调也挡：北美西部到华南 13 287 km，
                # 中间隔着泛大西洋加整个特提斯，晚三叠的陆生动物走不过去。
                # 12 000 km 能挡住它，放行欧洲—华南（约 8 000 km）。
                # 收紧只对劳亚。冈瓦纳在早白垩同样已经碎成几块（印度—
                # 马达加斯加—南极—澳洲彼此分离），但那里的化石记录本来就
                # 稀薄，一收紧就有 30 多个区变空——那是「采集不足」，不是
                # 「动物过不去」。劳亚不一样：中国—欧洲—北美三块都有丰富
                # 的产地，收紧之后是「各回各家」，不是「集体消失」。
                _lim = (_near_km(frame['ma'])
                        if realm(terr) == 'laurasia' else NEAR_KM)
                # 窄布属（全库只挂在一条生物群记录上）不许做长距离借调。
                # `record_counts` 数的是一个属在 `biota_catalog` 里被几条
                # 组合独立报道过。只出现一次的是地方性属——禄丰龙、金山龙、
                # 昆明龙、浙江龙——把它从华南搬到怀俄明没有任何依据；出现
                # 两三次的才是真有跨区分布（鹦鹉嘴龙、原角龙）。窄布属的
                # 跨块上限压到 3 500 km，约等于「同一大陆 + 一条陆桥」。
                # 只对本区**有化石记录**的区生效：一个区如果自己有产地，
                # 它的动物群就该由自己的物种构成；反过来，一件化石都没有
                # 的区（晚三叠的华南、中侏罗的北美）本来整份名单都是外推，
                # 再按窄布属卡死只会得到空区，那是把数据缺口伪装成荒漠。
                if n_fossil > 0 and rec and rec.get(o['t'], 1) <= 1:
                    _lim = min(_lim, 3500.0)
                # **跨产地块的借调**：`o['blk']` 是这个属在该条记录所属产地的
                # 地体块。如果它与目标区的地体块没有交集，那就是「跨大陆借调」——
                # 一条记录在辽宁、目标是德国，中间隔着整个特提斯。这种情形按
                # 「同一大陆 + 一条陆桥」压到 3 500 km，与窄布属同一档。
                # 反例（2026-11-16）：128 Ma 的中欧 R10-b 借到了 Psittacosaurus、
                # Liaoceratops、Sinemys 三个纯东亚属，证据标 `bor`（邻区借调）——
                # 它们与欧洲相距 7 000 km 以上，根本没有「邻区」可言。
                if o.get('blk') and blk and not (set(o['blk']) & blk):
                    _lim = min(_lim, XBLK_KM)
                # **纯外推区**（本区一件化石都没有）的跨块借调单独收紧。
                # 这类区的整份名单都是推出来的，从 5 000 km 外的另一块大陆
                # 拿属，等于凭空造一个「怀俄明的燕辽湖」：163 Ma 的 R09-b
                # 就这么吃进 Anchiornis、Juramaia、Chunerpeton。
                # 邻区/同块不受影响（它们本来就有化石或同属一块陆）。
                if n_fossil == 0 and not same_blk and _dkm > XBLK_KM:
                    cand_far.append((tier, _dkm, 0 if o['fi'] == fi else 1,
                                     -sim, dma, o['t']))
                    continue
                if not same_blk and _dkm > _lim:
                    continue
                # 跨超大陆**不降级**。潘吉亚「相连」只成立在超大陆内部
                # （劳亚内部、冈瓦纳内部），不成立在劳亚与冈瓦纳之间：
                # 南北美直到 300 万年前才由巴拿马地峡连上，晚三叠世南美的
                # 南十字龙、始盗龙绝无可能走到北美。之前按「潘吉亚没裂」
                # 一刀切降级，等于把整个冈瓦纳动物群搬到劳亚。
                # 需要物种就补真实物种（钦利组已扩到 18 属），不是放宽地理。
                # 同帧但隔着 >2 跳邻接的区，等同于不同地体：物种过不去
                if o['fi'] == fi and dist.get(o['rid'], 99) > SIB_MAX:
                    tier = max(tier, 2)

                # 排序：tier（同块/同地体/同超大陆）→ **距离** → 是否同帧 → 相似度。
                # 「距离」必须排在「同帧」前面：同区的跨帧记录（同一个区，一两个
                # 帧之前）距离记 0，本来就比 5 000 km 外的另一个大陆更该借。
                # 原来同帧排第二、距离根本不在键里，末位 tie-break 是属名——
                # 于是 163 Ma 的北美西部借到了燕辽的 Anchiornis / Juramaia。
                cand.append((tier, _dkm, 0 if o['fi'] == fi else 1, -sim, dma, o['t']))
            cand.sort()
            dry = b in ('干旱荒漠', '寒荒漠')
            # 两轮填充：第一轮只在本侧（同块/同地体/同一超大陆）找，
            # 第二轮才允许跨洋，且只放行 <1 kg 的小型类群——小型动物的
            # 分布区靠漂流就能跨过去，8 t 的蜥脚类不行。这样南美区不会
            # 一上来就拿到北美的剑龙。
            for allow_cross in (False,):
                for tier, _dkm, _, _sim, _dma, t in cand:
                    if len(pool) >= target:
                        break
                    if t in pool:
                        continue
                    tr = GT.lookup(t)
                    if not tr:
                        continue
                    # 类群级占位符（Sauropoda / Ornithischia / Titanosauria…）
                    # 只能从**本区化石**进场。它的语义是「这个区的化石只采到
                    # 这一级」，所以本区没有记录时它没有任何存在理由；靠邻区
                    # 借调或气候类比把它铺出去，等于凭空造出一个匿名物种。
                    # 反例：bt_dinosaur_global 把 Sauropoda 挂在 200–160 Ma 的
                    # 全球块上，结果 203 Ma 六十多个区全部多出一只「蜥脚类 12t」，
                    # 255 个实例里只有 6 个有本区化石支撑。
                    # `and pool` 是兜底：池子完全空时（纯类比区、本区一件化石
                    # 都没有），宁可给一个标了「未定属」的类群节点，也不要留一个
                    # 空区让玩家无处可去。池子一旦有东西，占位符立刻被拒。
                    if t in GT.PLACEHOLDER_MEMBERS and pool:
                        continue
                    # 跨洋（tier 3）只有 <1 kg 的小型类群能过：靠漂流、靠飞。
                    # 5 t 的剑龙不可能从北美走到南美——153 Ma 中间隔着海，
                    # 66 Ma 隔着已经张开的大西洋。物种不够就让它少，那是真情况。
                    if tier >= 3 and tr[1] >= 1.0:
                        continue
                    # 晚白垩世：同一超大陆内部也已裂开，跨地体的物种
                    # 只允许补到目标的 60%，剩下的宁可空着——那不是
                    # 群落贫乏，是化石记录贫乏。硬禁止会让南美区只剩 1 种。
                    if (frame['ma'] < LATE_SPLIT and tier >= 2
                            and not same_terr and not same_blk
                            and len(pool) >= int(target * 0.6)):
                        continue
                    # 荒漠只留小体型——但飞行类群不受此限。荒漠的承载力
                    # 约束的是**地面**的植食与捕食链，翼龙与鸟类靠的是
                    # 更大空间尺度上的气流与迁徙，它们本来就会飞越荒漠。
                    # 不加这一条例外，刚果 128 Ma 那种「无化石 + 干旱荒漠」
                    # 的碎片区连一个占位节点都拿不到，直接变空区。
                    if dry and tr[1] > 500 and 'volant' not in GT.econiche(t):
                        continue
                    if tr[2] == 'pisc':
                        # 鱼类只在有水的区成立；一个陆地区的鱼节点不超过 3 个，
                        # 否则「细鳞鱼」会跑到内陆稀树草原上占掉一整条通道。
                        if sum(1 for x in pool if GT.lookup(x) and GT.lookup(x)[2] == 'pisc') >= 3:
                            continue
                    pool.append(t)

        # 下限 2：一个只有单一物种的区，食物链是断的（只有肉食者时
        # 植食通道为零），能量模型算出来的 target 对小块地常常是 1。
        #
        # 这里原本还有一层「空池兜底」：本区一件化石都没有时，从**被距离
        # 闸门拒掉的候选**里捞最近的三个填进来。它已经删除，原因有两条：
        #
        # 1. 它把闸门本身废掉。距离闸门刚刚判定「这个物种走不到这里」，
        #    兜底立刻把它捡回来，等于所有地理约束只在有别的候选时有效。
        #    中国的属就是这样外泄的——本土一件化石都没有的区，兜底会拿
        #    最近的邻居，而「最近」在球面上往往跨越整个特提斯。
        # 2. 它把「化石记录贫乏」伪装成「动物群贫乏的填充」。空区是真实
        #    信息：那个地方那个年代就是没有采到陆生脊椎动物。用三只借来
        #    的动物填上，玩家看到的是一个不存在的群落。
        #
        # 空区由数据解决，不由算法解决：缺什么就补那个地区、那个年代真实
        # 产出的化石群（见 docs/北美补遗.md）。
        # 兜底：本区一件化石都没有、地理规则又把候选全拒了 → 用**泛布属或
        # 类群占位节点**补 1–2 个，而不是拿单产地的中国属充数。
        # 这一档的存在理由是「不要让玩家点到一片空白」，但它不会把
        # Anchiornis 这类只在一个盆地采到过的属搬过来——那种属的分布区
        # 就是那个盆地，借过去等于凭空造群落。
        if not pool and cand_far:
            cand_far.sort()
            for tier, _dkm, _, _sim, _dma, t in cand_far:
                if t in pool:
                    continue
                if not (t in GT.PLACEHOLDER_MEMBERS or
                        (rec and rec.get(t, 1) >= WIDE_REC)):
                    continue
                if GT.lookup(t) is None:
                    continue
                pool.append(t)
                if len(pool) >= 2:
                    break

        pool = pool[:max(target, n_fossil, 2)]
        # 类群级占位符去重：同区已有某占位符的成员属时，删掉占位符。
        # 见 guild_traits.PLACEHOLDER_MEMBERS。占位符语义是「化石只到科级」，
        # 一旦本区有确切的属，它那一条就是冗余——留着会白占一个物种名额、
        # 还把「占位符 + 成员属」这对几乎相同的竞争重叠顶到 1.0。
        members_in_pool = set(pool)
        for ph, members in GT.PLACEHOLDER_MEMBERS.items():
            if ph in members_in_pool and members_in_pool & set(members):
                pool = [t for t in pool if t != ph]
                members_in_pool.discard(ph)
        # 证据等级：own 的都在 pool 前段（pool 从 own 起头、截断也只砍尾部），
        # 所以按成员是否属于本区自有名录判定，而不是按位置。
        # 本区一个化石都没有时，池子整个是从别处类比过来的——那不是「借调」，
        # 是一条记录锚点都没有，必须单列一档，否则 90% 的节点会被记成推断。
        own_set = set(own)
        if n_fossil == 0:
            ev = {t: EV_FILL for t in pool}
            src = 'analog'
        else:
            ev = {t: (EV_OWN if t in own_set else EV_BOR) for t in pool}
            src = 'fossil' if len(pool) <= n_fossil else 'fossil+analog'
        out.append((r, pool, src, n_fossil, ev))
    return out


def record_counts(by_id):
    """属名 → 它在库里出现过多少个生物群条目（记录数）。

    这是「分布宽度可不可信」的唯一硬指标。注意它数的是**库内条目数**，
    不是标本数——一条 biota 条目背后可能是一个层位、也可能是一篇文献里的
    一个物种名单。但至少它能区分「1 条」和「多条」。
    """
    rec = {}
    for it in by_id.values():
        for t in set(it.get('taxa') or []):
            rec[t] = rec.get(t, 0) + 1
    return rec


def attested_regions(frames):
    """属名 → 它在多少个区有本区化石（确证点）。

    这是分布宽度唯一可用的度量：只有 own 是「动物在那个区被挖出来过」，
    bor/fill 都是模型推出来的。1 个确证点 = 分布范围不可知（不是窄域）。
    """
    out = {}
    for f in frames:
        for r in f.get('regions', []):
            for e in r.get('sp', []):
                if len(e) > 3 and e[3] == EV_OWN:
                    out.setdefault(e[0], set()).add(r['id'])
    return out


def _eq_vec(name):
    """五轴数值向量；没有记录返回 None（纯陆生/昼行，不参与错峰打折）。"""
    import econiche_num as EN
    return EN.vec(name)


def build_species(pool, ev=None, rec=None):
    sp = []
    seen = set()
    for name in pool:
        t = GT.lookup(name)
        if not t:
            continue
        zh, m, g, b, clade, conf = t
        key = name.split(' ')[0]
        if key in seen:
            continue
        seen.add(key)
        # **复制一份**。`GUILD_OWNED[g]` 是全局共享的 set，直接 add 会污染
        # 整个行会（第一版就是这么写的，一改全库物种都带上了巨爪）。
        owned = set(GT.GUILD_OWNED[g])
        if key in GT.CLAW_TAXA:
            owned.add('巨型前爪')      # 见 guild_traits.CLAW_TAXA
        # 属级食性覆盖优先于行会默认值（见 guild_traits.DIET_TAXA）。
        # 大型鱼食恐龙不能按「pisc = 纯鱼食」处理：鱼产量的大鱼箱只占 2.5%，
        # 纯鱼食会让棘龙/似鳄龙/帝鳄在多数区里活不下来。
        _dt = GT.DIET_TAXA.get(key)
        diet = ({'植食': 0.0, '肉食': _dt[1], '鱼食': _dt[0]} if _dt
                else GT.GUILD_DIET[g])
        e = EM.energy_profile(m, owned, energy_diet(m, owned, diet))
        sp.append({
            'name': name, 'zh': zh, 'm': float(m), 'g': g, 'b': b,
            'clade': clade, 'conf': conf,
            # 生态位（burrow/aquatic/arboreal/volant/nocturnal），来自
            # guild_traits.ECONICHE。竞争重叠要用它错开（见 eco_damp）。
            'eco': GT.econiche(name),
            # 五轴数值版，顺序同 ECO_AXES。eco_damp 现在读这个而不是 tags：
            # 棘龙 0.48 与前石龟 0.25 必须能分辨，标签分不出。
            'eq': _eq_vec(name),
            'd': max(e['intakeKgDay'] * 365.25, 1e-9),   # 年进食 kg
            'owned': owned, 'diet': diet,
            # 奔跑度 0–1：并蹠骨、跖骨/股骨比、四肢比例的读法。
            # 只在开阔地兑现（见 habitat.open_gain），密林里是负资产。
            'curs': HB.cursorial(name, clade),
            'ng': GT.group_size(name)[0],                # 典型群体规模
            'ev': (ev or {}).get(name, EV_FILL),         # own=本区化石 / bor=借调 / fill=类比
            'rec': (rec or {}).get(name, 0),             # 库内记录数（采样强度，不是种群大小）
        })
    return sp


def energy_diet(m, owned, diet):
    """把行会食性拆成四类**能量**食性：肉食份额按 Carbone 阈值分给昆虫通道。

    为什么要有这一步：肉（7.0 kJ/g）与昆虫（5.0 kJ/g）的能量密度差 1.4 倍，
    而「一天吃多少公斤」是拿能量需求除以能量密度算出来的。以前食虫者
    用肉食的密度，进食量被低估 1.4 倍，承载力就高估 1.4 倍。

    拆分只在这一处做。竞争侧（diet_vec）与承载力侧（need_by_channel）
    都从这里取，别再各写一份——上一版 α 的 bug 就是两边各写了一份。
    """
    d = diet or {}
    meat = d.get('肉食', 0.0)
    f = EC.insect_split(m, owned or ())
    return {'植食': d.get('植食', 0.0),
            '肉食': meat * (1.0 - f),
            '鱼食': d.get('鱼食', 0.0),
            '昆虫': meat * f}


def need_by_channel(sp, biome, ma=None, shares=None, T=None, dry=None):
    """该物种在各取食通道上的**年**需求（kg/yr），含立地兑现率。

    `core_capacity` 与 `cap_by_channel` 都调这一个函数。以前两处各写一份
    几乎相同的 need 字典，改一处漏一处就是「独占承载力按 A 算、通道上限
    按 B 算」，玩家会在某些区看到「K=0 但 N>0」这种矛盾的输出。

    两个生境因子都写成「需求 ÷ 兑现率」——等价于「供给 × 兑现率」，
    但能把 0 兑现率（理论上吃不到）表达成无穷需求，不必特判：

        plant_gain  觅食层 × 齿列，在这片植被上能吃到几成（habitat.py）
        open_gain   奔跑骨架在这么开阔的地方能兑现几成（habitat.py）

    `open_gain` 乘在**全部**通道上，不只是肉食：一副长腿在密林里同样是
    白花的钱，不管你是追猎物还是找草。
    """
    # 结果缓存在物种字典上，键含全部输入。没有这一层缓存时，一次
    # `insert_player` 会调它一万次（`cap_by_channel` 每轮迭代都要重算），
    # 而所有输入在一次求解里根本不变——实测占玩家插入耗时的 72%。
    # 键里带上 b/curs/m/g：任何一项变了就重算，不做乐观假设。
    # `shares` 是区域混合植被（`flora_of`）。给了就用它算兑现率，否则按
    # `biome` 单一立地——后者是粗近似：一个「半干旱疏林 0.5 + 地中海灌丛 0.5」
    # 的区被当成纯疏林，两类表算出的兑现率能差两倍。
    sk = None if shares is None else tuple(round(shares[k], 4) for k in sorted(shares))
    # 气候进键：虫食层的四类基质份额随温度与干旱变，同一物种在不同气候的
    # 区里兑现率不同（冷湿区枯木虫多、热干区地表虫多），不能跨区共用。
    ck = (None if T is None else round(float(T), 2),
          None if dry is None else round(float(dry), 2))
    key = (biome, sp.get('b', 0), sp.get('curs', 0.0), sp['m'], sp['g'], ma,
           sk, ck)
    nc = sp.get('_nc')
    if nc is None:
        nc = sp['_nc'] = {}
    hit = nc.get(key)
    if hit is not None:
        return hit
    e = EM.energy_profile(sp['m'], sp['owned'], energy_diet(sp['m'], sp['owned'], sp['diet']))
    bk = e['intakeByKind']
    pg = HB.plant_gain(biome, sp.get('b', 0), sp.get('clade', ''), sp['m'],
                       ma, sp.get('name'), shares)
    # **单物种的植食兑现因子要和 `intake._alloc_groups` 同口径。**
    # 那里收入写的是 `供给 × 份额 × 消化率`，而单物种时份额恒为 1（只有它
    # 一个在分），所以兑现因子只剩「生产份额加权的消化率」，与 acc/齿型无关。
    # 早先这里用 `plant_gain`（acc × 齿型 × 可食率 ÷ 参照），两者差一个常数，
    # 实测单物种 N/K 从 1.000 掉到 0.773。改成同一个因子后回到 1。
    #
    # 代价：单物种的 K 不再随「够不够得着」变（森林里的 5 吨与草原上的
    # 5 吨只差在 `ch['植食']` 上）。这是「份额归一」的固有失真——只有它一个
    # 物种时，它总是占 100% 份额。群落里 acc 通过份额起作用，不受影响。
    sh_p = shares if shares is not None else HB.group_share(biome, ma)
    psp = HB.prod_share(sh_p)
    dref = HB.digest_ref()
    dg = sum(psp[g] * HB.digest_at(sp['m'], g) / dref for g in HB.VEG_GROUPS)
    og = HB.open_gain(biome, sp.get('curs', 0.0))
    # 猎物分体型：捕食者只吃 [M/1000, M/2] 这个窗口里的猎物，而每个生境的
    # 植食生产谱有不同的上限（M_CAP）。以 500 kg 捕食者为 1，所以锚点不动。
    # 8 t 暴龙：稀树草原 1.00、温带森林 0.92、雨林 0.74。
    ps = HB.prey_share(biome, sp['m'])
    plant = bk['植食'] / dg if dg > 1e-9 else float('inf')
    meat = bk['肉食'] / ps if ps > 1e-9 else float('inf')
    # 鱼食现在有分层（6 个体型箱 + 口径），兑现率不再恒为 1——一个 7 吨的
    # 棘龙和一个 1 公斤的鱼，能拿到的鱼产量份额差 20 倍以上。
    # **鱼食与虫食也不除兑现率。** 与植食同一个理由：它们走的是
    # `intake._alloc_groups` 的份额分配，单物种时份额恒为 1，兑现率只在
    # 多物种竞争时通过份额起作用。早先这里除以 fg/ig，等于让「够不着」
    # 在单物种时也打折，实测纯虫食者的 N/K 只有 0.773。
    # 保留 `fg > 1e-9` 的判断：完全够不着时 K=0 仍是对的。
    fg = AQ.fish_gain(sp)
    fish = bk['鱼食'] if fg > 1e-9 else float('inf')
    # 虫食同理：四类藏身基质（空中/叶面/地表/枯木）各有自己的兑现率，
    # 掘虫丘的与抓飞虫的拿到的不是同一份。见 `insects`。
    ig = IQ.insect_gain(sp, T, dry)
    insect = bk['昆虫'] if ig > 1e-9 else float('inf')
    out = {'植食': plant * 365.25 / og,
           '昆虫': insect * 365.25 / og,
           '肉食': meat * 365.25 / og,
           '鱼食': fish * 365.25 / og}
    nc[key] = out
    return out


def core_capacity(sp, biome, area_km2, ch=None, ma=None, shares=None):
    """单物种在给定面积上的承载力（只考虑资源供给，不考虑竞争者）。

    `ch` 是该区的四通道供给（`channels_of(region)`）。传 None 时退回
    `EC.channels(biome)`——单一植被类型的旧路径。
    """
    if ch is None:
        ch = EC.channels(biome)
    # 虫食的兑现率随气候变（冷湿区枯木虫多、热干区地表虫多），把区的气候
    # 透传下去。`ch` 是 `channels_of` 的产物时带 `_T`/`_dry`，旧路径没有。
    need = need_by_channel(sp, biome, ma, shares,
                           ch.get('_T'), ch.get('_dry'))
    K = float('inf')
    for k, kg_yr in need.items():
        if kg_yr <= 0:
            continue
        K = min(K, ch[k] * area_km2 / kg_yr)
    # 注意：承载力**不乘** tf。这是有意为之——tf 表达的是「两个属同时
    # 出现的概率」，它只该作用在竞争上（见 alpha_pair）。乘在 K 上会连锁：
    # K 小 → N 小 → 猎物生产量 prod 小 → 捕食者的可及产量 avail 小 →
    # 捕食者承载力 cap_pred 小。实测这么做会让 228 Ma 全帧 53 个区的
    # 20 kg 肉食者 K 全部归零，游戏开不了局。
    return K


def fear_factor(R):
    """恐惧折减：φ = (1 − ρR)(1 − c_v·R)。

    下限 0.65 × 0.78 = 0.507——最多砍一半，而且只有 Π 极大时才接近。
    不做「应激降繁殖」那条路径：证据最弱（真正测过 NCE 对种群大小影响的
    只有十来项研究，多在受控环境），而且我们没有繁殖模块。
    """
    return (1.0 - RHO_AREA * R) * (1.0 - C_VIGIL * R)


def fear_of_pressure(pi):
    """捕食压力 Π → 恐惧折减 φ。半饱和 R = Π/(Π + PI_HALF) 后套 `fear_factor`。

    这是 `fear_factor` 在**新框架**下的入口：Π 来自 `predation.prey_pressure`
    （天敌取食能力之和），不再走旧 α/L-V 路径的 `predation_pressure`。
    Π=0（没有天敌）→ φ=1；Π→∞ → φ 趋近 0.507 下限。
    """
    return fear_factor(pi / (pi + PI_HALF))


# ── 濒危 / 绝迹判定 ────────────────────────────────────────────────
# 判据分两条**正交**的轴，不要混：
#
#   数量轴（本函数）：还剩多少只 → 会不会绝灭
#
# 一个物种可以数量很多（1 亿只）却生态位没占住（被挤在边角料），
# 也可以数量很少（50 只）但生态位没人抢（孤悬的顶级捕食者）。
# 之前的实现把两件事塞进同一个 MVP，于是「濒危」被当成「已灭绝」一砍了之。
def mvp_short(m):
    """濒危阈值：95% 概率存活 100 年。Hilbers et al. 2017, Conserv Biol 31:385。"""
    return max(MVP_DIM, MVP_B0 * float(m) ** MVP_BE)


def mvp_long(m):
    """易危阈值：99% 概率存活 40 代。Reed et al. 2003 的尺度。"""
    return max(10.0 * MVP_DIM, MVP_B0 * MVP_LONG_K * float(m) ** MVP_BE)


def status_of(N, m):
    """数量轴的五档状态。局部判据——本区之内。

    extinct     本区数量归零（可能只是局部绝迹，要看邻区）
    extirpated  跌破功能性下限，Allee 效应下不可逆，等同本区灭绝
    endangered  低于 100 年存活阈值
    vulnerable  低于 40 代存活阈值
    stable      以上
    """
    if N < 1e-6:
        return 'extinct'
    if N < MVP_ABS:
        return 'extirpated'
    if N < mvp_short(m):
        return 'endangered'
    if N < mvp_long(m):
        return 'vulnerable'
    return 'stable'


STATUS_ZH = {
    'extinct': '绝迹', 'extirpated': '功能性灭绝',
    'endangered': '濒危', 'vulnerable': '易危', 'stable': '稳定',
}


def judgement(N, m, ev):
    """数量轴 + 证据轴合成一句判定。返回 (code, 中文标签)。

    这不是在给可信度打分，而是回答两个不同的问题：
        这个区里它还剩多少只？（N，生态）
        我们凭什么说它在这个区？（ev，埋藏学）

    有化石的实例直接判「确证存活」：一个属能留下化石，说明当年的种群
    规模足够大、持续时间足够长。本区普查数（10^5–10^7 只）本来就分辨不出
    「濒危」——那个尺度上的阈值（10^2 只）永远差三个数量级——所以对
    确证档来说，唯一有意义的信息就是「它在」。
    若哪天模型把有化石的物种算到阈值以下，那是模型与证据冲突，
    标成 'conflict' 让人看见，而不是悄悄按数量判它濒危。
    """
    st = status_of(N, m)
    if ev == EV_OWN:
        if st in ('endangered', 'vulnerable', 'extirpated'):
            return 'conflict', '与化石矛盾'
        return 'attested', '确证存活'
    if st == 'stable':
        return 'inferred', ('推定存活' if ev == EV_BOR else '模型填充')
    return st, STATUS_ZH[st]


def is_attested(s):
    """本区有化石记录、且是属级判定——它确实在这片地层里存在过。

    这类物种不该被竞争剔除。化石组合是**时间平均**的（一条生物群常跨
    20–45 Myr，而一帧只有 5 Myr），所以「31 个属挤在一个区、模型只能容纳
    15 个」不代表其中 16 个不在场——它们只是不同时期在场。把名录砍掉
    一半，等于把「时间平均」误读成「竞争排斥」。

    判据是**两条独立的事**，不能互相顶替（2026-11-15 修）：
      ① 证据来源：`ev == 'own'`（本区挖到，不是借调/类比）；
      ② 名字级别：属级条目，不是类群占位符（见 `guild_traits.NON_GENUS`）。

    旧写法第二条用的是 `conf != 'clade'`——`conf` 是**体重可靠度**，
    被当成「化石鉴定到哪一级」的代理，导致 183 个真属失去托底
    （Hoplochelys 一帧不进），而遗迹属 `theropod tracks`（conf='analog'）
    反而拿到了托底。全库对比：修正后 +105 节点 / +27 个出场物种，
    没有任何物种因此消失。
    """
    return (s.get('ev') == EV_OWN
            and GT.is_genus_entry(s.get('name', '')))


def solve_region(sp, biome, area_km2, aridity=0.0, region=None, ma=None):
    """返回每个物种的平衡数量与生态位诊断。"""
    n = len(sp)
    if n == 0:
        return [], {}
    # ── 求解路径：逐维完全分配（唯一路径）────────────────────────
    # 旧的 α/L-V 路径（`_drop_loop` + `_solve_core`）已删除（2026-11-14）。
    #
    # 新路径的结构：
    #   能力 = 植食 16 类群（可达区间 × 齿型 × 可食率 × 消化率）
    #        + 鱼食 6 体型箱（口径 × 取食方式）
    #        + 虫食 4 基质（空中/叶面/地表/枯木）
    #   供给 = 生产份额 × 各维度产量
    #   份额 = 我的能力 ÷ 所有人能力之和 → 产出被分完
    #   N   = 年收入 ÷ 每只年需求，低于 MVP 出局
    #
    # `intake` 反过来 import 了本模块，所以这里只能在函数内延迟导入。
    import intake as IT
    ch = channels_of(region)
    sh = flora_of(region, ma) if region else None
    N, info = IT.solve_groups(sp, ch, area_km2, biome, ma=ma, shares=sh)
    comm = [(s, x) for s, x in zip(sp, N) if x >= MVP_ABS]
    dropped = info.get('dropped') or []
    return comm, {'kept': len(comm), 'dropped': len(dropped), 'names': dropped}


# ── 玩家物种插入 ──────────────────────────────────────────────────
def trophic_level(g):
    return EM_diet_tl(GT.GUILD_DIET[g])


def EM_diet_tl(diet):
    sh = EM.diet_shares(diet)
    return 1.0 + sum(s * EC.PREY_TL[k] for k, s in sh.items())


def insert_player(community, player, biome, area_km2, aridity=0.0, region=None,
                  ch=None, ma=None, shares=None):
    """把玩家物种插进已有群落，返回平衡数量与占位诊断。

    平衡数量走 `intake.allocate_once`（与群落同一个逐维完全分配模型，只分
    一次账、不重跑淘汰）；肉食承载力走 `predation.solo_capacity`。`_solve_core`
    只在末尾调一次，仅为 `PI`/`R`/`delta` 这几个竞争诊断标签——那些标签
    仍建立在 α 上（见下），不影响数量。
    """
    if ch is None:
        # `channels_of(None)` 返回 None——没给 region 时退回单一植被的旧路径。
        # 不兜这一步的话 `allocate_once` 会在 `ch.get('植食')` 上抛 AttributeError。
        ch = channels_of(region) or EC.channels(biome)
    if shares is None and region is not None:
        shares = flora_of(region, ma)
    old_sp = [s for s, _ in community]
    N0 = [x for _, x in community]

    sp = old_sp + [player]
    n = len(sp)

    # ── 平衡数量：与群落同一个模型（逐维完全分配）──────────────
    # 群落已经淘汰过，这里只在现有成员上加一个玩家再分一次账——
    # 不重跑淘汰循环，否则刚插进来的玩家也会被「生态位太近」判掉。
    #
    # 旧写法用 `_solve_core` + `lv_from` 迭代，分母是「总消耗」（需求式），
    # 与群落的分配模型不是同一套，会出现「群落说它进不来、插入说它活得很好」。
    import intake as IT
    N, _, _ = IT.allocate_once(sp, ch, area_km2, biome, ma=ma, shares=shares)
    pN = N[-1] if n else 0.0

    K_p = max(core_capacity(player, biome, area_km2, ch=ch, ma=ma, shares=shares), 1e-9)

    # 掠食者的承载力不能用那个标量通道：`ch['肉食']` 是从植食产量按固定
    # 传递效率估的，和「猎物生物量 × 折算系数」不是同一个数。实测 8 吨
    # 兽脚类会算出 N = 3.7 × K（占位率 369%），逻辑上不可能。
    # 这里改用「它能碰到的猎物生产量全部归它」——独占定义，必然 ≥ 实际。
    dvp = diet_vec(player)
    if dvp[1] > 0.05:
        import predation as PR
        e_p = player.get('d') or 0.0
        if e_p <= 0:
            e_p = EM.energy_profile(player['m'], player.get('owned') or set(),
                                    energy_diet(player['m'],
                                                player.get('owned') or set(),
                                                player['diet']))['intakeKgDay'] * 365.25
        kp = PR.solo_capacity(old_sp, N0, player, e_p)
        # 混合食性取更紧的那个（与 core_capacity 的「通道取最小」同一个口径）
        K_p = max(kp, 1e-9) if sum(dvp[:1] + dvp[2:]) < 0.05 else min(K_p, max(kp, 1e-9))

    # ── 反捕食代价：玩家作为猎物，头顶天敌时承载力被恐惧压低 ──────
    # DESIGN-v2.126 机制 A。Π 来自新食物网的 `predation.prey_pressure`
    # （天敌取食能力之和），φ = fear_of_pressure(Π) 把 K 与 N 一起压低。
    # 小动物落进多个天敌的体型窗口、φ≈0.6，大恐龙没有天敌、φ=1.0。
    #
    # 只作用在玩家这一侧：群落里的猎物走稳态分配，N 由资源决定，恐惧
    # 不进入它们的数量（否则等于和 PRED_HARVEST 双计，见 v2.126 2.3）。
    import predation as PR
    pi_pressure, eaters = PR.prey_pressure(sp, n - 1)
    phi = fear_of_pressure(pi_pressure)
    K_p *= phi
    pN *= phi

    return {
        'N': pN,
        'K': K_p,
        'occupy': pN / K_p if K_p > 0 else 0.0,
        'fear': phi,                       # 反捕食恐惧折减（已乘回 N 与 K）
        'prey_pressure': pi_pressure,       # 捕食压力 Π（天敌取食能力之和）
        'predators': eaters[:5],            # 本区天敌 [(name, m, capacity)]
    }


# ── 全量导出 ──────────────────────────────────────────────────────
def sea_of(s, biome, dry, tag, nb):
    """从季节身份反推 K 乘子。页面里的 seaFactorOf 是同一件事。

    为什么要「反推」而不是直接存这个数：存数只有一处会算错，反推有两处，
    两处还能对上才说明真同步了。和 mvp / phi 的存法一个道理。
    """
    if tag and tag[0] == 'm':
        # 路费按 max(边界距, D_MIN) 算：跨过 0 km 的边界不等于不走路
        dist = max(nb.get(tag[2:], 0.0), SE.d_min(s.get('clade')))
        return SE.theta_mig(biome, dry) * (1.0 - SE.eta_cost(s['m'], dist))
    return SE.theta(biome, dry)


def build_all(limit_frames=None, verbose=True):
    rm, br, by_id = load_all()
    occ = build_occ(rm, br, by_id)
    rec = record_counts(by_id)
    if verbose:
        print('  算走廊（区间最小边界距离，按帧缓存到 data/corridor_v1.json）…')
    corr = SE.load_corridor(rm, SE.land_of)
    frames_out = []
    used = set()
    for fi, fr in enumerate(rm['frames']):
        if limit_frames and fi not in limit_frames:
            continue
        nb = corr[fi]
        comp = land_components(nb)
        dry_of = {r['id']: r.get('dry', 0) for r in fr['regions']}
        rows = []
        for region, pool, src, nf, ev in assemble_frame(fr, br, by_id, occ, fi, comp, rec):
            if not pool:
                rows.append({'id': region['id'], 'area': region['area'],
                             'dry': region.get('dry', 0), 'src': 'empty', 'sp': []})
                continue
            biome = main_biome(region)
            area = region['area'] * AREA_UNIT
            dry = region.get('dry', 0)
            sp = build_species(pool, ev, rec)
            # 季节身份先定，乘子从身份反推——和页面走同一条路，两边各算一遍
            nbmap = dict((k, v) for k, v in nb[region['id']])
            for s in sp:
                t = SE.pick_target(s['m'], s['clade'], biome, dry,
                                   nb[region['id']], dry_of)
                s['mig'] = t['to'] if t else None
                tag = ('m:' + s['mig']) if s['mig'] else 'r'
                s['sea'] = sea_of(s, biome, dry, tag, nbmap)
            comm, info = solve_region(sp, biome, area, dry / 12.0, region=region,
                                      ma=fr['ma'])
            rows.append({
                'id': region['id'],
                'area': round(region['area'], 3),
                'biome': biome,
                'ch': {k: round(v, 2) for k, v in (channels_of(region) or {}).items()},
                'dry': dry,                   # 干旱月数，群居稀释要用
                'src': src,
                'nf': nf,
                # 第 4 位是证据等级：own 本区化石 / bor 邻区借调 / fill 气候类比
                # 第 5 位是季节身份：r 留居 / m:邻区id 迁徙
                'sp': [[s['name'], int(round(N)), round(N / area, 5), s['ev'],
                        ('m:' + s['mig']) if s.get('mig') else 'r']
                       for s, N in comm],
                'sea': round(SE.theta(biome, dry), 3),
                'fr': round(SE.f_refuge(dry), 3),
                # 走廊：同陆块、2000 km 内的邻区，按距离升序。页面要用它判迁徙资格
                'nb': nb[region['id']],
                'dropped': info.get('dropped', 0),
            })
            used.update(s['name'] for s, _ in comm)
        frames_out.append({'ma': fr['ma'], 'regions': rows})
        if verbose:
            tot = sum(len(r['sp']) for r in rows)
            nmig = sum(1 for r in rows for e in r['sp'] if len(e) > 4 and e[4] != 'r')
            print('  %4d Ma  %2d 区  %3d 个物种节点（迁徙 %d）'
                  % (fr['ma'], len(rows), tot, nmig))
    return {'version': 'v1.3',
            'unit': 'N=个体数, dens=只/km², sp=[名, N, 密度, 证据, 季节]',
            'rec': {k: rec[k] for k in used if k in rec},
            'frames': frames_out}


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'one':
        ma = int(args[1]) if len(args) > 1 else 153
        rm, br, by_id = load_all()
        fr = min(rm['frames'], key=lambda f: abs(f['ma'] - ma))
        occ = build_occ(rm, br, by_id)
        rec = record_counts(by_id)
        fi = rm['frames'].index(fr)
        nb = SE.build_corridor(fr, SE.land_of)
        dry_of = {r['id']: r.get('dry', 0) for r in fr['regions']}
        print('帧 %d Ma，%d 个区' % (fr['ma'], len(fr['regions'])))
        for region, pool, src, nf, ev in assemble_frame(fr, br, by_id, occ, fi, None, rec):
            if not pool:
                continue
            biome = main_biome(region)
            area = region['area'] * AREA_UNIT
            dry = region.get('dry', 0)
            sp = build_species(pool, ev, rec)
            nbmap = dict((k, v) for k, v in nb[region['id']])
            for s in sp:
                t = SE.pick_target(s['m'], s['clade'], biome, dry,
                                   nb[region['id']], dry_of)
                s['mig'] = t['to'] if t else None
                tag = ('m:' + s['mig']) if s['mig'] else 'r'
                s['sea'] = sea_of(s, biome, dry, tag, nbmap)
            comm, info = solve_region(sp, biome, area, dry / 12.0, region=region,
                                      ma=fr['ma'])
            if not comm:
                continue
            print('\n%s  %.2f Mkm²  %s  dry=%d  θ=%.3f  src=%s  %d 种'
                  % (region['id'], region['area'], biome, dry,
                     SE.theta(biome, dry), src, len(pool)))
            for s, N in sorted(comm, key=lambda z: z[1], reverse=True):
                mstr = '%.3g kg' % s['m'] if s['m'] < 1000 else '%.1f t' % (s['m'] / 1000)
                seatag = ('→' + s['mig']) if s.get('mig') else '留居'
                print('   %-24s %-5s %9s  %10d 只  %8.4f /km²  %-6s θ/η %.2f'
                      % (s['zh'], s['g'], mstr, N, N / area,
                         seatag, s.get('sea', 1.0)))
        sys.exit(0)

    if args and args[0] == 'coverage':
        rm, br, by_id = load_all()
        allt = []
        for fr in rm['frames']:
            for r in fr['regions']:
                allt.extend(taxa_of_region(r, br, by_id))
        uniq = list(dict.fromkeys(allt))
        hit, tot, ok = GT.coverage(uniq)
        print('属名 %d，性状表命中 %d（%.0f%%）' % (tot, hit, 100.0 * hit / max(tot, 1)))
        miss = [n for n in uniq if not GT.lookup(n)]
        print('缺:', ', '.join(miss[:80]))
        sys.exit(0)

    frames = None
    if args and args[0] == 'frames':
        frames = set(int(x) for x in args[1:])
    out = build_all(frames)
    p = os.path.join(ROOT, 'data', 'guild_v1.json')
    json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('→', p, '%.1f MB' % (os.path.getsize(p) / 1e6))
