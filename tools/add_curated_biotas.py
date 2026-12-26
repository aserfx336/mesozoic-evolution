# -*- coding: utf-8 -*-
"""把策展表里那 7 条中国/南半球生物群补上引文，正式并进文献库。

为什么要这一步
──────────────
上一轮 `place_biotas.py` 为了「库里一条不漏」，从 `biotas_v114.csv` 白名单
收了 7 条文献库里没有的生物群：政和、燕辽、热河、关岭、圣玛丽亚、奥特韦、
准噶尔西山窑。策展表本身只有名字、年代、坐标、降水与岩相，**没有 source**
——图上能看见，书里查不到出处。

这个脚本把它们写成 `kind=biota` 的正式条目，字段与库里其余 152 条同构
（source / detail / constrains / note / grade / taxa / blocks），并把策展
表里那几项「已判过的数值」（P、biome、taxa_zh）一并带过去，标 `curated=True`
——它们是策展值，不是 `check_habitat` 判过的 `env_v1` 值，卡片上要能区分。

三条口径
────────
1. **引文只写查得到的。** 期刊名、卷、页、DOI 逐条核过；核不到的卷页宁可
   不写，也不补一个像样但错的数字。中文文献写中文刊名与卷期页。
2. **id 用 `bt_` 前缀**，与库里其余生物群一致；原来的 `cur_*` 是
   `place_biotas` 内部编号，并库后不再使用（地图上的「策展」标签改读
   `curated` 字段，不再读 id 前缀）。
3. **幂等**：重复运行只覆盖这 7 条，不动其余条目。

产物：data/lit_db_v2.json（biota 152 → 159）
用法：python tools/add_curated_biotas.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIT = os.path.join(ROOT, 'data', 'lit_db_v2.json')


def _blank(**kw):
    """库里 biota 条目的通用空槽；只填这次真有内容的字段。"""
    d = dict(kind='biota', id=None, zh=None, en=None, ma=None, grade=None,
             ref=None, blocks=None, group=None, habitat='land', taxa=None,
             constrains=None, source=None, note=None, between=None, states=None,
             width_km=None, lonlat=None, palaeolat=None, plate_ids=None,
             expect=None, T=None, P=None, sites=None, limit_km=None,
             expect_km=None, detail=None, err=None, obs=None)
    d.update(kw)
    return d


# 7 条 = 策展表 20 条里文献库确实没有的那 7 条。字段说明：
#   p / bm / taxa_zh  策展表算过的降水、植被、类群中文串（卡片上照原样显示）
#   curated=True      告诉下游「这几项是策展值」，与 env_v1 的判据不是一回事
ITEMS = [
    dict(
        id='bt_zhenghe', zh='政和动物群（福建政和，晚侏罗）', en='Zhenghe Fauna',
        ma=[150, 148], grade='A', ref=[118.8, 27.0], blocks=['xia'],
        group='恐龙', habitat='land',
        taxa=['Fujianvenator prodigiosus', 'Baminornis zhenghensis',
              'teleosts', 'testudines', 'choristoderes'],
        constrains='东亚最南、层位上最年轻的侏罗纪陆相生物群：鸟翼类（奇异福建龙）'
                   '与具尾综骨的鸟胸类（八闽鸟）同层，真骨鱼、龟鳖类、离龙类一起'
                   '保存在湖沼相黑色泥页岩里——燕辽生物群中这三类还很稀见',
        source='Xu, L., Wang, M., Chen, R. et al. 2023, Nature, '
               'doi:10.1038/s41586-023-06513-7（Fujianvenator 与 Zhenghe Fauna，'
               '150–148 Ma）；Wang, M., Lloyd, G.T., Zhang, C. et al. 2025, '
               'Nature, doi:10.1038/s41586-024-08410-z（Baminornis zhenghensis）',
        note='A 级。化石层用原位放射性同位素与剖面测量限在 150–148 Ma；'
             '「侏罗纪有没有鸟」由此从推测变成实体。',
        detail=[
            '地层与年代｜Xu et al. 2023, Nature（原位同位素测年；湖沼相黑色碳质泥岩与页岩，夹凝灰岩）',
            '鸟翼类｜Xu et al. 2023, Nature（Fujianvenator prodigiosus）',
            '鸟胸类与尾综骨｜Wang et al. 2025, Nature（Baminornis zhenghensis）',
            '古环境｜Xu et al. 2023（真骨鱼、龟鳖类、离龙类同层，指示沼泽—湿地）',
        ],
        p=1282, bm='热带季雨林',
        taxa_zh='奇异福建龙、八闽鸟、政和鸟、真骨鱼、龟鳖类、离龙类',
        site='福建政和杨源', curated=True,
    ),
    dict(
        id='bt_yanliao', zh='燕辽生物群（燕辽地区，中—晚侏罗）', en='Yanliao Biota',
        ma=[166, 159], grade='A', ref=[118.5, 41.7], blocks=['yanliao'],
        group='恐龙', habitat='land',
        taxa=['Anchiornis huxleyi', 'Xiaotingia zhengi', 'Juramaia sinensis',
              'Darwinopterus modularis', 'Czekanowskia rigida', 'Ginkgo'],
        constrains='带羽毛恐龙 + 过渡型翼龙 + 最早兽类之一的同层组合：道虎沟化石层'
                   '锆石定在 >161 Ma，因此带羽毛恐龙早于始祖鸟；这是热河生物群之前那一幕',
        source='Liu, Y.-Q., Kuang, H.-W., Jiang, X.-J., Peng, N., Xu, H. & '
               'Sun, H.-Y. 2012, Palaeogeogr. Palaeoclimatol. Palaeoecol. '
               '323–325: 1–12（SHRIMP U-Pb，>161 Ma）；Hu, D., Hou, L., Zhang, L. '
               '& Xu, X. 2009, Nature 461: 640–643（Anchiornis）；Xu, X., You, H., '
               'Du, K. & Han, F. 2011, Nature 475: 465–470（Xiaotingia）；'
               'Luo, Z.-X., Yuan, C.-X., Meng, Q.-J. & Ji, Q. 2011, Nature 476: '
               '442–445（Juramaia）',
        note='A 级。年代有 SHRIMP U-Pb 直接约束；「燕辽」是地层—生物群合名'
             '（道虎沟／海房沟组、蓝旗组等），各剖面略有先后，按 166–159 Ma 一整段处理。',
        detail=[
            '年代｜Liu et al. 2012（道虎沟化石层 SHRIMP U-Pb，>161 Ma）',
            '带羽毛恐龙｜Hu et al. 2009（Anchiornis）；Xu et al. 2011（Xiaotingia）',
            '哺乳动物｜Luo et al. 2011, Nature 476: 442–445（Juramaia sinensis）',
            '翼龙｜Lü, J., Unwin, D.M., Jin, X., Liu, Y. & Ji, Q. 2010, '
            'Proc R Soc B 277: 383–389（Darwinopterus）',
            '植物｜Czekanowskia—Ginkgo 组合（燕辽植物群）',
        ],
        p=1488, bm='常绿阔叶林',
        taxa_zh='近鸟龙、晓廷龙、中华侏罗兽、达尔文翼龙、燕辽杉、银杏',
        site='内蒙古宁城道虎沟', curated=True,
    ),
    dict(
        id='bt_jehol', zh='热河生物群（辽西—冀北，早白垩）', en='Jehol Biota',
        ma=[135, 120], grade='A', ref=[121.0, 41.6], blocks=['yanliao'],
        group='恐龙', habitat='land',
        taxa=['Sinosauropteryx prima', 'Confuciusornis sanctus', 'Jeholornis prima',
              'Archaefructus sinensis', 'Monjurosuchus splendens', 'Lycoptera'],
        constrains='陆相 Lagerstätte 的标尺：义县组与九佛堂组被 40Ar/39Ar 与 U-Pb '
                   '反复校准在 ~135–120 Ma；羽毛、黑素体、胃容物、花与早期鸟类同层保存',
        source='Zhou, Z., Barrett, P.M. & Hilton, J. 2003, Nature 421: 807–814；'
               'Chang, S.-C., Gao, K.-Q., Zhou, C.-F. & Jourdan, F. 2017, '
               'Palaeogeogr. Palaeoclimatol. Palaeoecol. 487: 399–406；'
               'Zhou, Z. 2014, Natl Sci Rev 1: 543–559',
        note='A 级。库内另有 9 条热河子门类（鸟、昆虫、鱼、哺乳、被子植物、翼龙、'
             '蜥蜴、埋藏学、年代学）。本条是伞状名：它不替代子条目，回答的是'
             '「热河生物群整体在哪、什么年代」。',
        detail=[
            '综述｜Zhou, Z., Barrett, P.M. & Hilton, J. 2003, Nature 421: 807–814',
            '年代｜Chang et al. 2017, Palaeogeogr. Palaeoclimatol. Palaeoecol. '
            '487: 399–406（义县组 40Ar/39Ar 重校准，陆家屯 125.8–126.0 Ma）',
            '早期年代学｜Swisher, C.C. et al. 1999, Nature 400: 58–61',
            '被子植物｜Sun, G. et al. 2002, Science 296: 899（Archaefructus）',
            '埋藏与色彩｜Pan, Y. et al. 2013, Nature 500: 444',
        ],
        p=1478, bm='暖温带混交林',
        taxa_zh='中华龙鸟、孔子鸟、热河鸟、辽宁古果、满洲鳄',
        site='辽宁北票四合屯', curated=True,
    ),
    dict(
        id='bt_guanling', zh='关岭生物群（贵州关岭，晚三叠卡尼期）',
        en='Guanling Biota',
        ma=[234, 230], grade='A', ref=[105.5, 25.9], blocks=['you'],
        group='海生无脊椎', habitat='marine',
        taxa=['Qianichthyosaurus zhoui', 'Guanlingsaurus liangae', 'Xinpusaurus suni',
              'Anshunsaurus huangguoshuensis', 'Sinocyamodus xinpuensis',
              'Traumatocrinus', 'Odontochelys semitestacea'],
        constrains='东特提斯唯一同时保存鱼龙、海龙、楯齿龙与假浮游海百合的卡尼期缺氧'
                   '海湾：把「关岭在低纬、是陆表海浅水海湾」这件事钉住',
        source='Wang, X., Bachmann, G.H., Hagdorn, H., Sander, P.M., Cuny, G., '
               'Chen, X., Wang, C., Chen, L., Cheng, L., Meng, F. & Xu, G. 2008, '
               'Palaeontology 51: 27–61, doi:10.1111/j.1475-4983.2007.00735.x；'
               'Li, C., Wu, X.-C., Rieppel, O., Wang, L.-T. & Zhao, L.-J. 2008, '
               'Nature 456: 497–501（Odontochelys）',
        note='A 级。海生，因此不进任何陆区——区是陆面的划分；图上画成青点。',
        detail=[
            '地层与埋藏｜Wang et al. 2008（小凹组下段黑色页岩，卡尼期，最大海泛面）',
            '海生爬行动物｜Wang et al. 2008（3 种鱼龙、4 种海龙、2 种楯齿龙）',
            '海百合｜Wang et al. 2008（Traumatocrinus 附着浮木，首个假浮游生活型）',
            '龟类起源｜Li et al. 2008, Nature 456: 497–501（Odontochelys semitestacea）',
        ],
        p=2116, bm='热带雨林',
        taxa_zh='周氏黔鱼龙、黄果树安顺龙、新铺中国豆齿龙、创孔海百合',
        site='贵州关岭新铺', curated=True,
    ),
    dict(
        id='bt_santamaria', zh='圣玛丽亚组（巴西南部，晚三叠卡尼期）',
        en='Santa Maria Formation',
        ma=[233, 228], grade='A', ref=[-53.7, -29.7], blocks=['para'],
        group='恐龙', habitat='land',
        taxa=['Staurikosaurus pricei', 'Saturnalia tupiniquim', 'Buriolestes schultzi',
              'Dinodontosaurus'],
        constrains='最古老恐龙之一的产地，且被 CA-ID-TIMS 锆石定在 233.23 ± 0.73 Ma：'
                   '冈瓦纳西部恐龙的出现与伊斯基瓜拉斯托组几乎同时',
        source='Langer, M.C., Abdala, F., Richter, M. & Benton, M.J. 1999, '
               'C. R. Acad. Sci. Paris 329: 511–517（Saturnalia）；Colbert, E.H. '
               '1970, Am. Mus. Novit. 2405: 1–39（Staurikosaurus）；Langer, M.C., '
               'Ramezani, J. & Da Rosa, Á.A.S. 2018, Gondwana Res. 57: 133–140, '
               'doi:10.1016/j.gr.2018.01.005（U-Pb 233.23 ± 0.73 Ma）',
        note='A 级。年代由单颗粒 CA-ID-TIMS 给出，是南美三叠系最硬的一组年龄之一。',
        detail=[
            '年代｜Langer et al. 2018, Gondwana Res. 57: 133–140',
            '恐龙｜Langer et al. 1999（Saturnalia）；Colbert 1970（Staurikosaurus）',
            '基干蜥脚形类｜Cabreira et al. 2016, Curr Biol（Buriolestes）',
            '岩相与组合带｜河泛平原红色泥岩（Alemoa 段，Hyperodapedon 组合带）',
        ],
        p=643, bm='地中海灌丛',
        taxa_zh='农神龙、南十字龙、二齿兽类',
        site='巴西里奥格兰德', curated=True,
    ),
    dict(
        id='bt_capeotway', zh='奥特韦群（澳大利亚维多利亚，早白垩）',
        en='Otway Group (Eumeralla Formation)',
        ma=[115, 105], grade='B', ref=[143.5, -38.8], blocks=['tas'],
        group='恐龙', habitat='land',
        taxa=['Leaellynasaura amicagraphica', 'Atlascopcosaurus loadsi',
              'Timimus hermani', 'Otwayemys cunicularius', 'Diluvicursor pickeringi'],
        constrains='极圈内的恐龙动物群：古纬度约 70–80°S，仍有鸟脚类、兽脚类与龟类；'
                   '「极地恐龙」这句话的落点',
        source='Rich, T.H. & Vickers-Rich, P. 1989, Natl Geogr Res 5: 15–53；'
               'Rich, P.V., Rich, T.H., Wagstaff, B.E., Mason, J.M., Douthitt, C.B., '
               'Gregory, R.T. & Felton, E.A. 1988, Science 242: 1403–1406；'
               'Duncan, R.J., Evans, A.R., Vickers-Rich, P., Rich, T.H. & '
               'Poropat, S.F. 2021, J. Vertebr. Paleontol. 41: e1946551',
        note='B 级。年代靠孢粉带与区域对比（Crybelosporites striatus 带，晚 Aptian—'
             '早 Albian，约 113–110 Ma），没有直接火山灰年龄；库里按 115–105 Ma 取整。',
        detail=[
            '动物群｜Rich, T.H. & Vickers-Rich, P. 1989, Natl Geogr Res 5: 15–53',
            '古温度｜Rich, P.V. et al. 1988, Science 242: 1403–1406',
            '层位与时代｜Eumeralla 组，Crybelosporites striatus 孢粉带（晚 Aptian—早 Albian）',
            '鸟脚类修订｜Duncan et al. 2021, J. Vertebr. Paleontol. 41: e1946551',
        ],
        p=1215, bm='暖温带混交林',
        taxa_zh='小猎龙类、雷利诺龙、极地蕨类与针叶',
        site='澳大利亚维多利亚奥特韦', curated=True,
    ),
    dict(
        id='bt_xishanyao', zh='准噶尔西山窑组（新疆，中侏罗）',
        en='Xishanyao Formation, Junggar Basin',
        ma=[170, 164], grade='B', ref=[84.9, 45.6], blocks=['jung'],
        group='植物群', habitat='land',
        taxa=['Coniopteris hymenophylloides', 'Phoenicopsis angustifolia',
              'Czekanowskia rigida', 'Podozamites lanceolatus',
              'Equisetites ferganensis'],
        constrains='中侏罗世早期西伯利亚植物区在我国西北的实体：'
                   '锥叶蕨—拟刺葵—茨康叶组合指示温暖湿润、季节性明显、成煤的河湖沼泽',
        source='刘兆生 1993，微体古生物学报 10(1): 13–36（西山窑组孢粉组合，'
               '中侏罗世早期）；苗雨雁 2005，古生物学报 44(4)（白杨河西山窑组植物化石）；'
               '池建强、靳军、肖继南等 2021，地质论评 67(6)（四棵树西山窑组孢粉与古气候）',
        note='B 级。时代由孢粉组合与植物群对比给出，没有火山灰年龄；'
             '「中侏罗世早期」是当前共识，不等同于某个具体万年。',
        detail=[
            '孢粉｜刘兆生 1993，微体古生物学报 10(1): 13–36',
            '植物群｜苗雨雁 2005，古生物学报 44(4)（Coniopteris 原位孢子与孢子囊群）',
            '古气候｜池建强等 2021，地质论评 67(6)',
            '岩相｜河湖相砂泥岩夹煤（西山窑组）',
        ],
        p=707, bm='常绿阔叶林',
        taxa_zh='中侏罗世真蕨与茨康叶植物群、恐龙足迹',
        site='新疆准噶尔', curated=True,
    ),
]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = json.load(open(LIT, encoding='utf-8'))
    ids = {it['id'] for it in d['items']}
    # 幂等：先摘掉旧版这 7 条（不碰别的）
    new_ids = {x['id'] for x in ITEMS}
    before = len(d['items'])
    d['items'] = [it for it in d['items'] if it['id'] not in new_ids]
    dropped = before - len(d['items'])

    for x in ITEMS:
        assert x['id'] not in ids or x['id'] in new_ids, '// id 撞了：%s' % x['id']
        assert x['source'] and len(x['source']) > 30, '// %s 没有引文' % x['zh']
        assert x['detail'] and len(x['detail']) >= 3, '// %s 引文层次不足' % x['zh']
        assert x['ma'][0] > x['ma'][1], '// %s 年代写反了' % x['zh']
        d['items'].append(_blank(**x))

    # kinds / count 跟着走
    n = {}
    for it in d['items']:
        n[it['kind']] = n.get(it['kind'], 0) + 1
    d['kinds'] = n
    d['count'] = len(d['items'])
    d['_doc'] = (
        '228–66 Ma 地图约束文献库 v2：v1 的海洋/通道条目 + 陆块、缝合带、气候带、'
        '生物地理、海平面、岩相、生物群。字段见 tools/build_lit_db.py 与 '
        'build_lit_db2.py。只收可被反驳的条目；模型分歧写在 note 里，不取平均。'
        'biota 中 7 条（政和、燕辽、热河、关岭、圣玛丽亚、奥特韦、西山窑）'
        '由 tools/add_curated_biotas.py 从策展表并入并补了引文，带 curated=True。')
    json.dump(d, open(LIT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('biota 152 → %d 条（本次覆盖 %d 条旧版）' % (n.get('biota'), dropped))
    print('条目合计 %d；按类群 %s' % (d['count'], n))
    for x in ITEMS:
        print('  %-18s %-28s %s' % (x['id'], x['zh'], x['source'].split('；')[0][:56]))


if __name__ == '__main__':
    main()
