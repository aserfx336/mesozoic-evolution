# -*- coding: utf-8 -*-
"""验收：四通道食性 + 立地结构。三件事各自独立可查。

1. 食虫者的进食量按 5.0 MJ/g 还是 7.0 MJ/g——两个数差 1.44 倍，直接比。
2. 同一副身体在不同生境的承载力：长颈蜥脚类该在森林里占优，
   鸭嘴龙该在疏林/草原占优，奔跑者在开阔地占优。
3. ptable 的一致性：裸身玩家的立地兑现率必须恰好 = 1.00
   （不然 ptable 与前端各乘一遍，玩家会凭空多出或丢掉一截承载力）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import energy_model as EM
import guild as G
import habitat as HB
import niche_test as NT

BIOMES = ['热带雨林', '温带森林', '稀树草原', '温带草原', '荒漠']
A = 1e6                                  # 1 M km²


def part1_insect():
    print('── 1. 食虫者的能量密度 ──')
    owned = {'食虫专精'}
    old = EM.energy_profile(0.03, owned, {'肉食': 1.0, '植食': 0.0, '鱼食': 0.0})
    new = EM.energy_profile(0.03, owned, G.energy_diet(0.03, owned, {'肉食': 1.0}))
    print('  30 g 食虫者：旧（肉 7.0）%.4f kg/d   新（虫 5.0）%.4f kg/d   ×%.2f'
          % (old['intakeKgDay'], new['intakeKgDay'], new['intakeKgDay'] / old['intakeKgDay']))
    # 拟合优度：小型食虫类的日食量约 0.5–1.3 倍体重（Churchfield 的 Sorex
    # 数据：5–10 g 的鼩鼱吃 0.8–1.3 倍，30 g 的吃 0.5–0.8 倍）
    r = new['intakeKgDay'] / 0.03
    print('  30 g 食虫者日食 %.1f g = %.2f 倍体重（现生 0.5–1.3）%s'
          % (new['intakeKgDay'] * 1000, r, '' if 0.5 <= r <= 1.3 else '  ⚠ 偏离'))
    # 8 kg 的肉食者仍以脊椎为主，几乎不受影响（Carbone 阈值）
    for m in (8, 20, 150):
        f = G.EC.insect_split(m, set())
        o = EM.energy_profile(m, set(), {'肉食': 1.0})
        n = EM.energy_profile(m, set(), G.energy_diet(m, set(), {'肉食': 1.0}))
        print('  %4d kg 肉食者：昆虫份额 %.2f  进食 %.0f → %.0f kg/yr（×%.2f）'
              % (m, f, o['intakeKgDay'] * 365.25, n['intakeKgDay'] * 365.25,
                 n['intakeKgDay'] / o['intakeKgDay']))


def part2_biome():
    print('\n── 2. 立地结构：同一副身体在不同生境的承载力（只/km²）──')
    names = ['Brachiosaurus', 'Camarasaurus', 'Diplodocus', 'Edmontosaurus',
             'Camptosaurus', 'Triceratops', 'Stegosaurus', 'Gallimimus',
             'Tyrannosaurus', 'Deinonychus']
    sp = {s['name']: s for s in G.build_species(names, {}, {})}
    print('  %-16s %-14s %s' % ('物种', '觅食层/奔跑', ''.join('%10s' % b[:4] for b in BIOMES)))
    for n in names:
        s = sp.get(n)
        if not s:
            continue
        row = ''.join('%10.3g' % (G.core_capacity(s, b, A) / A) for b in BIOMES)
        print('  %-16s b%d c%.2f %s' % (n, s['b'], s['curs'], row))

    print('\n  方向性判据：')
    br, ed = sp['Brachiosaurus'], sp['Edmontosaurus']
    r1 = (G.core_capacity(br, '温带森林', A) / G.core_capacity(br, '稀树草原', A))
    r2 = (G.core_capacity(ed, '温带森林', A) / G.core_capacity(ed, '稀树草原', A))
    print('    腕龙 森林/疏林 = %.2f，鸭嘴龙 森林/疏林 = %.2f  → %s'
          % (r1, r2, '长颈在森林里更吃香' if r1 > r2 else '⚠ 长颈没有优势'))
    ga, tr = sp['Gallimimus'], sp['Tyrannosaurus']
    r3 = (G.core_capacity(ga, '稀树草原', A) / G.core_capacity(ga, '温带森林', A))
    r4 = (G.core_capacity(tr, '稀树草原', A) / G.core_capacity(tr, '温带森林', A))
    print('    似鸡龙 疏林/森林 = %.2f，霸王龙 = %.2f  → %s'
          % (r3, r4, '奔跑者在开阔地占优' if r3 > 1 and r4 > 1 else '⚠ 方向不对'))


def part3_ptable():
    print('\n── 3. 裸身基线：ptable 的兑现率必须 = 1.00 ──')
    for m in (20, 1000, 5000):
        p = NT.player_from_args(m, 0.0, 1.0, 0.0, [])
        bad = []
        for b in BIOMES:
            # 裸身：curs=0 → open_gain=1；browse 由体重给 → 除以同一档基线
            pg = HB.plant_gain(b, p['b']) / HB.plant_gain(b, 1 if m > 1000 else 0)
            og = HB.open_gain(b, p['curs'])
            if abs(pg * og - 1.0) > 1e-9:
                bad.append((b, round(pg * og, 4)))
        print('  %5d kg 裸身玩家：%s' % (m, '兑现 1.000 全部生境' if not bad else '⚠ %s' % bad))


if __name__ == '__main__':
    part1_insect()
    part2_biome()
    part3_ptable()
