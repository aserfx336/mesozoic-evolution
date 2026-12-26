# -*- coding: utf-8 -*-
"""导出立地性状表到 docs/立地性状表.md，并跑一遍事实守卫。

用法：
    python tools/_report_habitat.py            # 生成表
    python tools/_report_habitat.py --check     # 只跑守卫
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import habitat as H
import guild_traits as GT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', '立地性状表.md')
BIOMES = ['热带雨林', '温带森林', '稀树草原', '温带草原', '荒漠']


def checks():
    """把「明显写反了」的条目逐条列出来。返回 (检查数, 失败列表)。"""
    bad = []
    cnt = [0]

    def want(cond, msg):
        cnt[0] += 1
        if not cond:
            bad.append(msg)

    # 长颈：雨林必须大幅占优，草原必须吃亏
    want(H.plant_gain('热带雨林', 3) > H.plant_gain('热带雨林', 0) * 3, '雨林里长颈优势不足 3 倍')
    want(H.plant_gain('温带草原', 0) > H.plant_gain('温带草原', 3) * 2.5, '草原上长颈没吃亏')
    want(H.plant_gain('稀树草原', 0) > H.plant_gain('稀树草原', 3), '疏林里地表取食者应略占优')
    # 齿列方向
    want(H.plant_gain('温带森林', 1, '鸟脚类') > H.plant_gain('温带森林', 1, '甲龙类'),
         '鸭嘴龙齿列不比甲龙强')
    want(H.plant_gain('温带草原', 0, '角龙类') > H.plant_gain('温带草原', 0, '蜥脚类'),
         '角龙在高冠齿上不比蜥脚类强')
    # 绝对可食量：森林必须显著低于疏林
    want(H.plant_rel('热带雨林') < H.plant_rel('稀树草原') * 0.2, '雨林可食量高估')
    want(H.plant_rel('温带森林') < H.plant_rel('稀树草原') * 0.3, '温带林可食量高估')
    want(H.plant_rel('温带草原') > H.plant_rel('稀树草原'), '草原应高于疏林')
    # 猎物窗口
    want(H.prey_share('热带雨林', 8000) < 0.85, '雨林里 8 t 捕食者拿到了满份')
    want(H.prey_share('热带雨林', 8000) < H.prey_share('稀树草原', 8000), '雨林与疏林的猎物窗口没拉开')
    want(abs(H.prey_share('稀树草原', 20) - 1.0) < 1e-9, '小捕食者不该被截断')
    want(abs(H.prey_share('热带雨林', 500) - 1.0) < 1e-9, '500 kg 参照捕食者必须 = 1.00')
    # 奔跑：陆生鳄 > 半水生鳄；似鸟龙 > 蜥脚类
    want(H.cursorial('Terrestrisuchus') > 0.8, '陆生鳄的奔跑度偏低')
    want(H.cursorial('Deinosuchus', '鳄形类') < 0.3, '半水生鳄的奔跑度偏高')
    want(H.cursorial('Gallimimus') > 0.9, '似鸡龙不是最高档的奔跑者')
    want(H.cursorial('Brachiosaurus') < 0.1, '腕龙不该会跑')
    want(H.cursorial('Lurdusaurus', '鸟脚类') < H.cursorial('Dryosaurus', '鸟脚类'),
         '河马型的 Lurdusaurus 不该比 Dryosaurus 能跑')
    want(H.cursorial('Spinosaurus') < H.cursorial('Allosaurus'), '棘龙不该比异龙能跑')
    want(H.cursorial('Zalmoxes') < 0.5, '岛屿矮化鸟脚类不该是奔跑型')
    for b in ('稀树草原', '温带草原', '荒漠'):
        want(H.open_gain(b, 1.0) > 1.0, '%s 的奔跑兑现率没有加成' % b)
    for b in ('热带雨林', '温带森林'):
        want(H.open_gain(b, 1.0) < 1.0, '%s 的奔跑兑现率没有折价' % b)
    # 每条 CURS 记录的物种必须真实存在
    for n in H.CURS:
        want(GT.lookup(n) is not None, 'CURS 里的 %s 不在性状表里' % n)
    return cnt[0], bad


def render():
    L = []
    A = L.append
    A('# 立地性状表（v2026.14）')
    A('')
    A('生境不是背景板。这张表把四件事数值化：**产量有多少是能吃的**（非木质份额）、')
    A('**产量在哪一层**（冠层份额 × 分层取食率）、**谁够得着**（觅食层取食能力）、')
    A('**运动的兑现条件**（开阔度）。生成脚本 `tools/_report_habitat.py`，')
    A('表里的数直接驱动 `guild.core_capacity` 与前端 `vegFit()`。')
    A('')

    A('## 一、非木质份额与可食生产量')
    A('')
    A('森林的初级生产有一半以上变成木质部与粗根——那不是食物。')
    A('`plant_rel` 以稀树草原为 1.00（`HARVEST_PLANT = 0.05` 是在塞伦盖蒂标定的，')
    A('绝对值不能动，只让相对关系变）。')
    A('')
    A('| 生境 | 非木质 | 冠层 | 地表 | 低冠 | 高冠 | 分层取食率合计 | 相对可食量 |')
    A('|---|---|---|---|---|---|---|---|')
    for b in BIOMES:
        l = H.layers(b)
        A('| %s | %.2f | %.0f%% | %.3f | %.3f | %.3f | %.4f | **%.2f** |'
          % (b, H.NONWOOD[b], H.canopy(b) * 100, l['地表'], l['低冠'], l['高冠'],
             H.avg_offtake(b), H.plant_rel(b)))
    A('')
    A('分层取食率（占该层产量）：地表 0.20（放牧草坪，塞伦盖蒂大型植食者取走')
    A('地上生产量 30–60%）、低冠 0.03、高冠 0.015（木质素与单宁防御强、周转慢）。')
    A('密闭林下的地表层只有 0.04–0.06：受光限制、没有大型食草者维持再生。')
    A('')

    A('## 二、植食兑现率（觅食层 × 生境）')
    A('')
    A('分母是「平均植食者」，所以 1.00 = 平均水平，不是上限。')
    A('')
    A('| 生境 | b0 地表 | b1 中层 | b2 冠层 | b3 超高冠层 | b3/b0 |')
    A('|---|---|---|---|---|---|')
    for b in BIOMES:
        g = [H.plant_gain(b, k) for k in (0, 1, 2, 3)]
        A('| %s | %.2f | %.2f | %.2f | %.2f | %.1f× |' % (b, g[0], g[1], g[2], g[3], g[3] / g[0]))
    A('')

    A('## 三、猎物窗口（捕食者能吃到哪一段）')
    A('')
    A('捕食者只吃 [M/1000, M/2] 的猎物，而每个生境的植食生产谱有不同的上限')
    A('`M_CAP`。以 500 kg 捕食者为 1.00（锚点按它标定，所以不动）。')
    A('')
    A('| 生境 | 谱上限 | ' + ' | '.join('%g kg' % m for m in (20, 150, 500, 1500, 3500, 8000)) + ' |')
    A('|---|---|' + '---|' * 6)
    for b in BIOMES:
        A('| %s | %g kg | %s |' % (b, H.M_CAP[b],
          ' | '.join('%.2f' % H.prey_share(b, m) for m in (20, 150, 500, 1500, 3500, 8000))))
    A('')

    A('## 四、齿列加工效率（类群档）')
    A('')
    A('| 类群 | 地表 | 冠层 | 依据 |')
    A('|---|---|---|---|')
    WHY = {
        '鸟脚类': '鸭嘴龙/禽龙的齿骨 battery：剪切+研磨两用',
        '角龙类': '高冠齿 + 鹦鹉嘴式剪切喙，适应干燥硬植食',
        '蜥脚类': '齿列替换快 + 胃石 + 巨型发酵腔；不能啃短草',
        '蜥脚形类': '同上，程度略轻',
        '剑龙类': '小叶片齿、颌力弱',
        '甲龙类': '叶状小齿、颌力弱，靠胃容量补',
        '鸟臀类': '基干鸟臀类，未特化',
        '二齿兽类': '獠牙 + 角质垫，无齿列',
        '哺乳形类': '三楔齿/多瘤齿：杂食偏植食，咀嚼效率高',
        '三列齿兽类': '三列齿，研磨有限',
        '龟类': '角质喙，无齿',
    }
    for c, (dg, db) in H.DENTAL.items():
        A('| %s | %.2f | %.2f | %s |' % (c, dg, db, WHY.get(c, '')))
    A('')
    A('幅度压在 ±10% 以内：这是类群档不是物种档，「甲龙类比鸭嘴龙差多少」')
    A('没有人量过，能确定的只有方向。')
    A('')

    A('## 五、奔跑度')
    A('')
    A('`open_gain = 1 + 0.55 × 奔跑度 × (开阔度 − 0.55)`，乘在全部取食通道上。')
    A('')
    A('### 类群默认（clade 档）')
    A('')
    A('| 类群 | 奔跑度 |')
    A('|---|---|')
    for c, v in H.CURS_CLADE.items():
        A('| %s | %.2f |' % (c, v))
    A('')
    n_cov = sum(1 for k in GT.TRAITS if k in H.CURS or k.split(' ')[0] in H.CURS)
    A('### 物种级覆盖：%d / %d' % (n_cov, len(GT.TRAITS)))
    A('')
    A('未单列的 %d 个物种按类群默认——蜥脚类全是柱状四肢、甲龙类全是重甲短腿、'
      % (len(GT.TRAITS) - n_cov))
    A('龟类全不用跑，给它们逐条写 0.06 只是抄一遍类群值、不增加信息。')
    A('')
    A('| 物种 | 奔跑度 | 置信 | 依据 |')
    A('|---|---|---|---|')
    for n, (v, conf, note) in sorted(H.CURS.items(), key=lambda kv: -kv[1][0]):
        A('| *%s* | %.2f | %s | %s |' % (n, v, conf, note))
    A('')

    ok, bad = checks()
    A('## 六、事实守卫')
    A('')
    A('共 %d 条，%s' % (ok, '全部通过。' if not bad else '%d 条未通过：' % len(bad)))
    for x in bad:
        A('- ✗ %s' % x)
    A('')
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
    return OUT, bad


if __name__ == '__main__':
    ok, bad = checks()
    print('守卫：通过 %d，失败 %d' % (ok, len(bad)))
    for x in bad:
        print('  ✗', x)
    if '--check' not in sys.argv:
        p, _ = render()
        print('→', p)
