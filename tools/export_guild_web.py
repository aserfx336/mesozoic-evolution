# -*- coding: utf-8 -*-
"""把 guild_v1.json 打包成前端可用的 data.js。

只导出页面画图和重算需要的东西：
· 每帧、每区的物种名 / 平衡数量 / 密度
· 区的面积、生物群区、来源置信度
· 能量与生态参数（通道供给、Kleiber、PPMR 窗口、体型比阈值）

玩家物种的承载力与竞争系数在浏览器里重算——所以参数必须一起导出去，
否则页面和 Python 会用两套数。
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eco_capacity as EC
import guild as G
import guild_traits as GT
import dist_axis as DA
import season as SE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'guild', 'data.js')

BIOMES = sorted(EC.BIOME.keys())


def main():
    src = json.load(open(os.path.join(ROOT, 'data', 'guild_v1.json'), encoding='utf-8'))
    # 分布轴要地体与邻接表（guild_v1 里没存），只能跟地图取
    rmap = json.load(open(os.path.join(ROOT, 'data', 'region_map_v1.json'), encoding='utf-8'))
    frames = []
    for f in src['frames']:
        regs = []
        for r in f['regions']:
            regs.append({
                'id': r['id'],
                'a': r['area'],
                'b': r.get('biome'),
                'dry': r.get('dry', 0),
                'src': r.get('src'),
                'nf': r.get('nf', 0),
                'sp': r['sp'],          # [name, N, dens, ev, 季节]  ev=own/bor/fill
                # 季节：sea=留居 θ_res，fr=旱季可用面积，nb=走廊（邻区+边界距离 km）
                'sea': r.get('sea'),
                'fr': r.get('fr'),
                'nb': r.get('nb') or [],
            })
        frames.append({'ma': f['ma'], 'regions': regs})

    traits = {}
    for name, (zh, m, g, b, clade, conf) in GT.TRAITS.items():
        # 第 7 位是典型群体规模 ng —— 群居稀释要用，页面不能自己猜
        traits[name] = [zh, m, g, b, clade, conf, GT.group_size(name)[0]]

    payload = {
        'version': src['version'],
        'frames': frames,
        'traits': traits,
        # 属名 → 库内记录数。**不是种群大小的代理**，只在悬停提示里说明
        # 采样强度；页面不再用它判「数据缺乏」。
        'rec': src.get('rec', {}),
        # 属名 → 有本区化石的区数（确证点）。分布宽度只能用这个量。
        'att': {k: len(v) for k, v in G.attested_regions(src['frames']).items()},
        # 属名 → [占据区数, 陆块数, 最大陆块占比, 最大单区占比, 那一帧]
        'dst': {k: [v['n_cell'], v['n_land'], round(v['worst_land'], 3),
                    round(v['worst_cell'], 3), v['ma']]
                for k, v in DA.analyse(src, rmap).items()},
        'params': {
            'kleiber': 3.40,
            'actBase': 2.10,
            'channels': {b: EC.channels(b) for b in BIOMES},
            'biomeAlias': G.BIOME_ALIAS,
            'carbone': EC.CARBONE_MASS,
            'mvp': G.MVP,              # 旧值，页面已不用；保留以防外部引用
            'mvpAbs': G.MVP_ABS,       # 功能性灭绝下限
            'invEps': G.INV_EPS,       # 入侵增长率的数值零
            'mvpB0': G.MVP_B0,         # 体重标度截距
            'mvpBe': G.MVP_BE,         # 体重标度指数
            'mvpLongK': G.MVP_LONG_K,  # 长程/短程阈值比
            'mvpDim': G.MVP_DIM,
            'sigma': G.SIGMA,
            'alphaCap': G.ALPHA_CAP,
            'ppmrC': G.PPMR_C,
            'ppmrLo': G.PPMR_LO,
            'ppmrHi': G.PPMR_HI,
            'predHarvest': G.PRED_HARVEST,
            'sibMax': G.SIB_MAX,
            # 反捕食代价：页面必须用同一组参数，否则两端的 K 对不上
            'rhoArea': G.RHO_AREA,
            'cVigil': G.C_VIGIL,
            'piHalf': G.PI_HALF,
            'lossTotal': G.LOSS_TOTAL,
            'nIter': G.N_ITER,
            # 群居稀释
            'gBeta': G.GROUP_BETA,
            'gAr': G.GROUP_ARID,
            'gDmin': G.GROUP_DMIN,
            'openness': G.OPENNESS,
            # 机制 B：季节性瓶颈与迁徙。页面必须用同一组数，否则两端的 K 对不上
            'kappa': SE.KAPPA,
            'deltaDry': SE.DELTA_DRY,
            'cDisp': SE.C_DISP,
            'flyMul': SE.FLY_MUL,
            'flyClades': list(SE.FLY_CLADES),
            'etaK': SE.ETA_K,
            'etaMax': SE.ETA_MAX,
            'gapMax': SE.GAP_MAX,
            'dMin': SE.D_MIN,
            'refA': SE.REFUGE_A,
            'refB': SE.REFUGE_B,
            'refMin': SE.REFUGE_MIN,
        },
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write('window.GUILD=')
        json.dump(payload, fh, ensure_ascii=False, separators=(',', ':'))
        fh.write(';\n')
    print('→', OUT, '%.2f MB' % (os.path.getsize(OUT) / 1e6))
    print('   %d 帧  %d 区实例  %d 个性状'
          % (len(frames), sum(len(f['regions']) for f in frames), len(traits)))


if __name__ == '__main__':
    main()
