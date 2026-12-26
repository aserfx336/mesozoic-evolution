# -*- coding: utf-8 -*-
"""
把 data/theropod_routes_v{V}.json + data/nodes_v{V}.json 渲染成一张静态页：
左边是分支图（谁在谁的里面），右边是选中物种的**有序**节点路线。

为什么要有这张页：`prototype-nodes.html` 是「怎么点」，不回答「这张图上的每种动物
该怎么点」。这一页是「怎么点」的答案表——每一条路线都是构建脚本逐格模拟过的，
点不动的格子进不来。
"""
import json, os, html, sys

V = sys.argv[1] if len(sys.argv) > 1 else 'v102'

D = lambda *p: os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *p)

doc = json.load(open(D('data', f'theropod_routes_{V}.json'), encoding='utf-8'))
nodes = {n['id']: n for n in json.load(open(D('data', doc['nodeFile']), encoding='utf-8'))['nodes']}

_D_SPEC = tuple(doc.get('specDelta') or (0, 0))   # (新增末端, 删掉的占位)
NEW = doc.get('newNodes') or []
CUT = doc.get('cutNodes') or []
TREE = doc['cladeTree']
SPEC = doc['species']
BYC = {}
for s in SPEC:
    BYC.setdefault(s['clade'], []).append(s)

CHILD = {k: [] for k in TREE}
for k, v in TREE.items():
    if v['parent']:
        CHILD[v['parent']].append(k)


def depth(k):
    d = 0
    while TREE[k]['parent']:
        k = TREE[k]['parent']
        d += 1
    return d


ORDER = []
def walk(k):
    ORDER.append(k)
    for c in CHILD[k]:
        walk(c)
for k, v in TREE.items():
    if not v['parent']:
        walk(k)

COLCOLOR = {'头部': '#8a5a2b', '躯干': '#4e6b45', '四肢': '#3f6478', '生存': '#2f7d72'}
COLBG = {'头部': '#f6ede2', '躯干': '#eaf0e6', '四肢': '#e6eef3', '生存': '#e4f1ee'}


def _kg(m):
    """千克以下直接给 kg——树里有二十多只是两位数的公斤级，
    一律写成「0.0 t」等于把它们的体重抹平了。"""
    return f'{m / 1000:.1f} t' if m >= 1000 else f'{m:.0f} kg'


def chip(nid, cls=''):
    n = nodes.get(nid, {})
    c = n.get('col', '生存')
    return (f'<span class="chip {cls}" style="--c:{COLCOLOR[c]};--bg:{COLBG[c]}" '
            f'title="{html.escape(n.get("gain", "")[:80])}">{html.escape(nid)}'
            f'<i>{n.get("cost", "")}</i></span>')


rows = []
for k in ORDER:
    d = depth(k)
    own = ' · '.join(TREE[k]['own']) or '承自父支'
    nsp = len(BYC.get(k, []))
    rows.append(f'<div class="clade" style="--d:{d}" data-c="{k}">'
                f'<span class="cname">{k}</span>'
                f'<span class="cown">{own}</span>'
                f'<span class="cnum">{nsp or ""}</span></div>')
    for s in BYC.get(k, []):
        rows.append(
            f'<button class="sp" style="--d:{d + 1}" data-s="{s["name"]}">'
            f'<span class="sname">{s["name"]}</span>'
            f'<span class="slatin">{html.escape(s["latin"])}</span>'
            f'<span class="smeta">{_kg(s["mass"])} · {s["cost"]} EP</span>'
            f'</button>')

TREE_HTML = '\n'.join(rows)

DATA = {s['name']: s for s in SPEC}
NODE_JSON = json.dumps(nodes, ensure_ascii=False, separators=(',', ':'))

PAGE = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>坚尾龙类 · 分支图 ↔ 演化节点（v2.60）</title>
<style>
  :root{{
    --bg:#f7f4ec; --card:#fffefa; --line:#d3cbb6; --ink:#25221b; --dim:#635c4c;
    --head:#8a5a2b; --trunk:#4e6b45; --limb:#3f6478;
  }}
  *{{box-sizing:border-box}}
  html,body{{margin:0;background:var(--bg);color:var(--ink);
    font:13px/1.6 -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}}
  .wrap{{max-width:1180px;margin:0 auto;padding:34px 28px 80px}}
  h1{{font-size:22px;margin:0 0 6px;letter-spacing:.5px;font-weight:600}}
  .sub{{color:var(--dim);font-size:12.5px;max-width:820px;margin-bottom:18px}}
  .sub b{{color:var(--ink);font-weight:600}}
  .kpis{{display:flex;gap:26px;margin:18px 0 22px;flex-wrap:wrap}}
  .kpi{{font-size:11.5px;color:var(--dim)}}
  .kpi b{{display:block;font-size:19px;color:var(--ink);font-weight:600;line-height:1.3}}
  .kpi.good b{{color:#3f7a4a}}
  main{{display:grid;grid-template-columns:minmax(320px,420px) 1fr;gap:26px;align-items:start}}
  @media (max-width:900px){{main{{grid-template-columns:1fr}}}}

  /* ---- 左：分支图 ---- */
  .tree{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px 12px 16px;
    position:sticky;top:16px;max-height:calc(100vh - 36px);overflow:auto}}
  .tree::-webkit-scrollbar{{width:8px}}
  .tree::-webkit-scrollbar-thumb{{background:#ddd5c2;border-radius:4px}}
  .tree .cap{{font-size:10.5px;letter-spacing:2px;color:#8f8672;margin:0 0 10px 4px}}
  .clade{{padding-left:calc(var(--d) * 14px);display:flex;align-items:baseline;gap:7px;
    margin:13px 0 4px;border-left:2px solid #e2dbc9;padding-top:2px;padding-bottom:2px}}
  .clade[style*="--d:0"]{{border-left:0}}
  .clade .cname{{font-size:12.5px;font-weight:600;letter-spacing:.5px}}
  .clade .cown{{font-size:10.5px;color:#8a7f68;flex:1;min-width:0;line-height:1.4}}
  .clade .cnum{{font-size:10px;color:#a49a84;font-variant-numeric:tabular-nums}}
  .derived{{font-size:11px;color:#7d7359;margin:6px 0 2px;letter-spacing:.2px}}
  .derived b{{color:#4a4437;font-weight:600}}
  .derived .dim{{color:#a49a84}}
  .clade::before{{content:'';display:none}}
  .sp{{display:flex;align-items:baseline;gap:8px;width:calc(100% - var(--d) * 14px);
    margin-left:calc(var(--d) * 14px);padding:5px 8px;background:none;border:0;border-radius:5px;
    font:inherit;color:inherit;cursor:pointer;text-align:left;border-left:2px solid transparent}}
  .sp:hover{{background:#f1ece0}}
  .sp.on{{background:#e3edd9;border-left-color:#7d9c6d}}
  .sname{{font-size:12.5px;font-weight:500;white-space:nowrap}}
  .slatin{{font-size:10px;color:#9a917c;font-style:italic;flex:1;min-width:0;
    overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
  .smeta{{font-size:10.5px;color:#7a7260;font-variant-numeric:tabular-nums;white-space:nowrap}}

  /* ---- 右：路线 ---- */
  .detail{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:20px 22px 22px;
    min-height:340px}}
  .dhead{{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;border-bottom:1px dashed #e2dbc9;
    padding-bottom:12px;margin-bottom:14px}}
  .dhead h2{{font-size:19px;margin:0;font-weight:600}}
  .dhead .lat{{font-style:italic;color:#9a917c;font-size:12px}}
  .dhead .path{{margin-left:auto;font-size:11px;color:#8a7f68}}
  .note{{background:#fdf8e9;border-left:2px solid #d9b871;padding:8px 11px;border-radius:0 4px 4px 0;
    font-size:12px;color:#544d3f;margin:0 0 16px}}
  .grp{{margin:0 0 14px}}
  .grp h3{{font-size:10.5px;letter-spacing:2px;color:#8f8672;font-weight:500;margin:0 0 7px}}
  .chips{{display:flex;flex-wrap:wrap;gap:6px;align-items:center}}
  .chip{{display:inline-flex;align-items:baseline;gap:4px;padding:3px 8px;border-radius:5px;
    background:var(--bg);border:1px solid #ded6c2;font-size:11.5px;color:#2c2822;white-space:nowrap}}
  .chip::before{{content:'';width:3px;height:12px;border-radius:2px;background:var(--c);
    align-self:center;margin-right:2px}}
  .chip i{{font-style:normal;font-size:9.5px;color:#8f8672;font-variant-numeric:tabular-nums}}
  .chip .ord{{font-size:9px;color:#a49a84;font-weight:500;font-variant-numeric:tabular-nums;min-width:8px;text-align:right}}
  .hint{{font-size:11px;color:#8a7f68;margin:0 0 15px;padding-left:2px}}
  .hint b{{color:#635c4c}}
  .chip .ord{{font-size:9px;color:#a49a84;font-weight:500;font-variant-numeric:tabular-nums;
    min-width:8px;text-align:right}}
  .hint{{font-size:11px;color:#8a7f68;margin:0 0 16px;padding-left:2px}}
  .hint b{{color:#635c4c}}
  .chip.new{{border-color:#c9a44e;background:#fdf3d8}}
  .chip.new::after{{content:'新';font-size:8.5px;color:#a98025;margin-left:2px}}
  .arrow{{color:#c3bba6;font-size:11px}}
  .dfoot{{display:flex;gap:22px;border-top:1px dashed #e2dbc9;padding-top:12px;margin-top:6px;
    font-size:11.5px;color:var(--dim);flex-wrap:wrap}}
  .dfoot b{{color:var(--ink);font-weight:600;font-variant-numeric:tabular-nums}}
  .bar{{height:4px;border-radius:2px;background:#eae3d3;width:120px;position:relative;overflow:hidden}}
  .bar span{{position:absolute;left:0;top:0;bottom:0;background:#7d9c6d}}
  details{{margin-top:30px;border-top:1px solid var(--line);padding-top:16px}}
  summary{{cursor:pointer;font-size:12.5px;color:var(--dim)}}
  details ol{{font-size:12px;color:#4a4437;line-height:1.75;padding-left:20px;margin:14px 0 0}}
  details code{{background:#f1ece0;padding:1px 4px;border-radius:3px;font-size:11px}}
</style>
</head>
<body>
<div class="wrap">
  <h1>宽阔兽脚类 · 分支图 ↔ 演化节点</h1>
  <p class="sub">
    这是一整棵兽脚类，根在 <b>宽阔兽脚类 Averostra</b> 上，一直长到<b>鸟类</b>：
    <b>角鼻龙类</b>（基干 / 西北阿根廷龙科 / 阿贝力龙科）与
    <b>坚尾龙类</b>（巨齿龙超科 / 鸟兽脚类 → 异特龙超科 + 虚骨龙类 →
    手盗龙形类 → <b>手盗龙类</b>：阿尔瓦雷兹龙类 / 镰刀龙类 / 彭纳盗龙类 →
    窃蛋龙类 + <b>副鸟类</b>：驰龙科 / 伤齿龙科 / 擅攀鸟龙科 / <b>鸟翼类</b> → 会鸟类 → 鸟胸类）。
    右边是树里<b>按顺序真的能点下来</b>的节点链：每一格都在它前面，
    前置全满足、互斥不冲突、EP 够。<b>图上谁在谁的里面，右边就谁包含谁</b>——每个物种的路线
    都包含它所属各支的定义特征，且买不到敌对支的招牌。
  </p>
  <div class="kpis">
    <div class="kpi good"><b>{len(SPEC)}</b>个末端全部跑通</div>
    <div class="kpi"><b>{len(nodes)}</b>节点 / {sum(n["cost"] for n in nodes.values())} EP</div>
    <div class="kpi"><b>+{_D_SPEC[0]}</b> 新末端</div>
    <div class="kpi"><b>400 g–8 t</b>体重跨度</div>
    <div class="kpi"><b>{len(TREE)}</b>个支系</div>
  </div>

  <main>
    <div class="tree">
      <p class="cap">分支图 · 点一个物种看它的路线</p>
      {TREE_HTML}
    </div>
    <div class="detail" id="detail"></div>
  </main>

  <details open>
    <summary>v2.88：身份不可退，选择可退，体重是一条轴</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户两句话：<b>「身份不可以退，而齿型、吻形、腿、前肢这种是可以退的。」</b>
      <b>「体重做成轴向的『变大／变小』……如果改体重会退掉不让退的身份节点，
      那就不能改体重。」</b>
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:12px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">层</th>
        <th style="text-align:right;padding:6px 9px;border-bottom:1px solid #e6dfcc">数量</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">规则</th>
      </tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>身份</b>（支系共衍征）</td>
          <td style="text-align:right;padding:5px 9px;border-bottom:1px solid #f0ebdc">44</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>不可退</b>——退了就不再属于这一支</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>选择</b>（齿型·吻形·腿·足·装饰）</td>
          <td style="text-align:right;padding:5px 9px;border-bottom:1px solid #f0ebdc">57</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">可退，按列折价 <b>80% → 60% → 40% → 20%</b></td></tr>
      <tr><td style="padding:5px 9px"><b>体重</b>（轴）</td>
          <td style="text-align:right;padding:5px 9px">11 档</td>
          <td style="padding:5px 9px">↑ 变大 / ↓ 变小，级联退掉不再成立的格子，<b>弹清单确认</b></td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>① 「身份」只算你自己祖先链上的 own。</b>
      反例：<code>小型化 II</code>(3 kg) 是美颌龙科的 own，但小盗龙也买它。
      若按「全树 44 个 own 都不可退」，小盗龙会被锁死在 3 kg——它退不掉<b>别人的身份</b>。
      借来的 own 对 <code>derive_clade</code> 没有贡献，也就不该挡退化。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>② 拦截会传递。</b> 小盗龙退 <code>小型化 II</code>（3 → 50 kg）会把
      <code>后足翼羽</code>（≤6.6 kg）顶掉，而后者是小盗龙亚科的身份——
      所以这条被拦，理由不是「小型化 II 是身份」，而是「它会连带退掉身份」。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>③ 体重是两条梯子，不是一条全局尺。</b>
      按 kg 单排会得出「<code>壮硕化</code>(40) 比 <code>小型化 I</code>(50) 轻」的荒谬结论——
      前者是「根 8 kg × 5」，后者是虚骨龙类的体型底 50。
      <b>角鼻龙类一条（锚点 8）、虚骨龙类一条（锚点 50）</b>。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>④ 顺手拆掉了「想变小先变大」。</b>
      <code>轻度小型化</code> 的 prev 原来是 <code>小型化 I</code>(50)，于是速龙走
      8 → 50 → 20；<b>189 只里 78 只是这条路径</b>。锚点由支系 own 自动继承，
      不该同时当前置——这一改只动引擎，189 条路线<b>逐字节一致</b>。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>⑤ 一个必须处理的机制细节：遮蔽档。</b>
      <code>mass_of</code> 取「数组里最后一个 <code>mass=</code>」，而
      <code>小型化 III</code>(0.84) 排在 <code>小型化 II</code>(3) 之后——
      从小盗龙的 0.84 往「变大」走，光买 3 kg 那一格<b>算出来还是 0.84</b>。
      所以轴位移要连带退掉「比目标更靠后的体重档」，否则位移是假的。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      结果 <b>101 节点 / 1043 EP / 189 末端 0 差异</b>（只多一个 <code>own</code> 字段）；
      189/189 跑通、0 条问题；<b>二十三套守卫</b>全过（新增 <code>_g87</code> 六组、
      <code>_g88</code> 七组）；审查 260 条全过；回归 21 条<b>全部一致</b>。
    </p>
  </details>

  <details>
    <summary>v2.86：镰刀爪是「钉住」不是「踢砍」——它有 500 kg 的体型上限</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户：「<b>大型兽脚类恐龙应该不能点，或者点了会有惩罚。但是小型非驰龙类恐龙可以点，
      因为新生代的红腿叫鹤也有这种结构。主要功能是锚定猎物，参考 RPR 假说。</b>」
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>① 功能是固定，不是切开。</b>
      <b>RPR（Raptor Prey Restraint，Fowler et al. 2011）</b>：捕食时先用前肢与体重把猎物压住，
      II 趾的镰爪钩进皮肉<b>钉住</b>，然后像现生猛禽一样开始吃——猎物是活的。
      旧假说（Ostrom 1969 的「踢砍」）要求爪是刀片状，但实际爪尖横截面是<b>侧扁的钩</b>，
      II 趾的趾节比例与屈肌腱沟也与猛禽一致、与刀片不一致。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>② 它不是驰龙科的专利——这是你点出的关键。</b>
      现生的<b>红腿叫鹤</b>（<i>Cariama cristata</i>）II 趾就有同样的加大镰状爪，
      用来抓蛇与啮齿类。它<b>不是驰龙类，也不是猛禽</b>：
      <b>这套结构不需要驰龙类的身体</b>。所以这一版<b>不加任何支系限制</b>，只加体型限制。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>③ 大型点不了：两个方向各堵一半。</b>
      以前的机制都只堵一个方向：
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:10px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">机制</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">挡的是</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">玩家看到什么</th>
      </tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><code>maxMass = 500</code></td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">先长后买（读当前体重）</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">1.5 t 时点它：「体重 1.5 t，超过 500 kg 的上限」</td></tr>
      <tr><td style="padding:5px 9px"><code>SIZE_CAP = 500</code></td>
          <td style="padding:5px 9px">先买后长（excl 展开到更大体重档）</td>
          <td style="padding:5px 9px">买了它再点「大型化」：「✕ 第二趾巨镰爪」</td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:10px">
      <b>单个机制都只堵一半，这一版第一次把两者叠在同一格上。</b>
      500 的依据：现生最大的驰龙类是犹他盗龙（估计 300–500 kg）。钉住猎物靠杠杆，
      趾骨的弯矩随体重上升——过了这条线，<b>爪还没踩下去，骨头先断了</b>。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>④ 构建顺手抓到了现成的反例。</b>
      玩法路线里有一条 <code>恐爪龙·巨体型</code>，原本是 <b>1.5 t 的驰龙类</b>。
      加上这条上限之后，构建直接拒绝写文件并列出矛盾：
      <code>大型化 ⟂ 第二趾巨镰爪</code>。<b>它不是被删掉，是被降到了 500 kg</b>——
      这正是犹他盗龙的量级，也是这条结构真实的上限。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>⑤ 承重趾这条轴的两极也就显出来了</b>：<code>三趾承重</code>（大型，暴龙超科）
      与 <code>第二趾巨镰爪</code>（小型，恐爪龙类）本来就是一条轴上的两端——
      <b>体量决定脚怎么用。</b>
      结果 <b>101 节点 / 1043 EP / 189 末端 0 差异</b>；
      只改 1 个节点的 <code>excl</code>/<code>maxMass</code>/文案 + 3 个体重档的 <code>excl</code>；
      40 条玩法路线只有 <code>恐爪龙·巨体型</code> 一条变（99→113 EP，落到 500 kg）；
      189/189 跑通、0 条问题；二十三套守卫全过（新增 <code>_g86</code> 六组），
      审查 260 条全过，回归 21 条<b>全部一致</b>。
    </p>
  </details>

  <details>
    <summary>v2.85：抓握足补到树栖的小型兽脚类——文案里写了，树上没有</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户：「<b>抓握足其实中国鸟龙、长羽盗龙这些树栖的小型兽脚类也该有。</b>」
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      对。而且 <code>擅攀鸟龙</code> 的说明里<b>早就写着</b>：
      <b>「第三指长过体长的四分之一，配一对能对握的脚——爬树的配置」</b>。
      文案里有这件事，树上没有这一格。上一版只给了 6 只，漏掉两类。
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:12px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">补了谁</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">为什么必须有</th>
      </tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">擅攀鸟龙 · 奇翼龙 · 浑元龙</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>手已经不能抓了</b>：<code>奇翼龙</code> 的腕上是一根棒状骨，<code>膜翼</code> 根本合不拢。它却标着 <code>树栖</code>——那它在树上靠什么站住？<b>只能靠脚</b></td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">佛舞龙 · 天宇盗龙 · 长羽盗龙 · 纤细盗龙 · 西爪龙</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">四翼滑翔类：<code>后足翼羽</code> 把后脚也变成了翼面。<b>同一只脚，飞的时候当翼、落枝的时候当手</b></td></tr>
      <tr style="background:#f7f4ea"><td style="padding:6px 9px"><b>中国鸟龙 · 小盗龙</b></td>
          <td style="padding:6px 9px">本来就有（前者有 <code>树栖</code>，后者是四翼类的样板）</td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>判据写成了守卫，不靠手挑</b>：
      ① 所有买 <code>树栖</code> 的末端必须有 <code>抓握足</code>——
      <b>住在树上总得有个实物在抓</b>，要么手要么脚；
      ② <code>小盗龙亚科</code> 全体必须有（四翼类的落脚方式）。
      以后新增一只树栖的小型兽脚类，忘了加这一格，构建会直接红。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>一条边界：脚抓不能顶替树栖。</b>
      <code>抓握足</code> 只给 <code>arbor+0.04</code>，
      所以光有它而没有 <code>树栖</code> 的，<code>arbor</code> 不该跨过 0.30
      （页面把 ≥0.30 写成「真正的树栖者」）。
      <b>「能抓」和「住在树上」是两件事</b>——这一条也进了守卫。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      现在 <b>15 只</b>有抓握足：抓猎物 6 只（恐爪龙 / 伶盗龙 / 犹他盗龙 / 伤齿龙 / 蜥鸟龙 / 小盗龙）
      + 抓树 9 只。<b>101 节点 / 1043 EP 不变</b>（不新增节点，只补使用者）；
      189 个末端里 <b>9 只</b>变化（各 +10 EP / +0.10 战力 / +0.04 栖 / −0.03 地面），
      <b>其余 180 只逐项相等</b>，40 条玩法路线零变化；189/189 跑通、0 条问题；
      二十二套守卫全过（新增 <code>_g85</code> 五组），审查 260 条全过，回归 21 条<b>全部一致</b>。
    </p>
  </details>

  <details>
    <summary>v2.84：后肢的三条轴——腿的长短、脚怎么用、几只趾承重</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户：「<b>根据现实逻辑，再给下肢细分一些演化节点，最好是像齿型和颅型一样
      做出维度轴，而不是某一类的专供特征。</b>」
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      原来后肢只有四个散格子，而且大半是「某支的专供」：<code>三趾承重</code> 归暴龙超科、
      <code>加长小腿</code> 归暴龙超科与手盗龙形类、<code>长腿</code> 归似鸟龙类与伶盗龙亚科。
      <b>一只阿贝力龙想说「我腿短」，树上一个格子都没有。</b>
      这一版补三个取值，把后肢整理成三条跨支系的谱——机制与头部那四个维度完全一样。
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:12px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">轴</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">取值</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">现实里的谱</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">谁在用</th>
      </tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>后肢延展</b></td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>短腿</b>（新）· 加长小腿 · 长腿</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">股骨/胫骨比与腿占体长的比例</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">阿贝力龙科 11 ／ 暴龙超科·手盗龙形类 ／ 似鸟龙类</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>足部功能</b></td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>奔跑足</b>（新）· <b>抓握足</b>（新）</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">矢状面铰链 ↔ 能像手一样握住东西</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">似鸟龙·暴龙科 5 ／ 驰龙·伤齿龙科 6</td></tr>
      <tr><td style="padding:5px 9px"><b>承重趾</b></td>
          <td style="padding:5px 9px">三趾承重 · 第二趾巨镰爪</td>
          <td style="padding:5px 9px">着地的是三根趾，还是两根（II 趾抬起）</td>
          <td style="padding:5px 9px">暴龙超科 22 ／ 恐爪龙类 37</td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>为什么「短腿」不靠扣 loco 来表达。</b>
      最直接的做法是给它 <code>loco-0.06</code>，但那会把「地面节点都该给正 loco」
      这条轴改空（v2.53 的守卫守的就是这件事）。真正的代价是
      <b>拿不到</b> <code>加长小腿</code> 的 +0.20 与 <code>长腿</code> 的 +0.30——
      互斥就够了，不需要额外扣分。
      <b>互斥表达「你没走那条路」，扣分表达「你走了反方向」，两件事。</b>
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>一维度递进的例外照旧。</b>
      <code>加长小腿</code> → <code>长腿</code> 本来就是同一条路的两段（长腿的 prev
      就是加长小腿），所以这一对不互斥；只有 <code>短腿</code> 与两者都互斥。
      判据仍是 prev 的传递闭包，不是名字像不像。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>轴是正交的，跨轴随便组合。</b>
      <code>抓握足</code> 与 <code>第二趾巨镰爪</code> <b>不</b>互斥——
      恐爪龙类正是「镰爪负责钉住、抓握足负责扣住」，这是 raptor prey restraint 的整套配置
      （Fowler et al. 2011）。而 <code>抓握足</code> 与 <code>奔跑足</code> 互斥：
      同一只脚不能在「矢状面铰链」与「抓握」之间两头都要。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>排版跟着改</b>：四肢列原来是前肢后肢混排（T1 是 趾行足 / 三趾承重 / <b>三指手</b>），
      加了格子也塞不进每层 ≤3。现在<b>后肢 T1–T3 + T8、前肢 T4–T7</b>，
      18 格 → <b>21 格 8 层</b>，每条轴占一层。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      结果 <b>98 → 101 节点 / 1014 → 1043 EP</b>；189 个末端里 <b>22 只</b>按轴取值
      （阿贝力龙科 11 加 <code>短腿</code>、5 只加 <code>奔跑足</code>、6 只加 <code>抓握足</code>），
      <b>其余 167 只一格不动</b>，40 条玩法路线零变化；189/189 跑通、0 条问题；
      二十一套守卫全过（新增 <code>_g84</code> 七组），审查 260 条全过，回归 21 条<b>全部一致</b>。
    </p>
  </details>

  <details>
    <summary>v2.83：方颧骨接触是一张「我站这一支」的声明</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户：「<b>方颧骨接触（角鼻龙类的特征）应该设置成和其他某些演化节点互斥，
      来防止判定混乱。</b>」
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      对，而且这不是新机制——v2.68 就建过「<b>支系闸门</b>」（姊妹群的自有创新不能共存），
      只是当时只闸了 3 格：<code>三指手</code> / <code>飞羽</code> / <code>不对称尾羽</code>。
      于是留下这一片空白：一条路线可以同时买到
      <code>方颧骨接触</code> + <code>半月腕骨</code> + <code>第二趾巨镰爪</code> +
      <code>尾综骨</code> + <code>动力飞行</code>——
      角鼻龙类的颅骨 + 手盗龙类的腕子 + 恐爪龙的镰爪 + 鸟的尾综骨。
      <code>derive_clade()</code> 只会给出「角鼻龙类」，因为它只沿自己的祖先链查。
      <b>同一条路线同时挂着两支的共衍征，判定就没有意义了。</b>
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:12px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">闸门（14 格）</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">为什么闸</th>
      </tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>三指手</b>（已有）</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">坚尾龙类自己的定义特征</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>开颌斩击</b>（新）</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>最硬的一条</b>：它的卖点就是<b>方骨前摆</b>加大张口；<code>方颧骨接触</code> 的代价恰恰是「方骨不再能独立前后摆」</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>半月腕骨</b>（新）</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">腕子能折靠舟月骨——同样在讲「关节自由度」，方向相反</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">前肢延长 · 加长指头 · 巨型前爪 · 前肢强化</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><code>方颧骨接触</code> 的代价写着「前肢又短」，这条线全在往前肢上加东西</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">第二趾巨镰爪 · 后足翼羽 · 尾综骨 · 动力飞行</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">恐爪龙类到鸟胸类的整条下游</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">狭长颅</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">上颌窗开到只剩骨柱（减重 + 大开窗）↔ 颅骨闭合成三角</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">飞羽 · 不对称尾羽（已有）</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">羽翼一系</td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>闸不掉的 24 格，逐条写了理由。</b>
      齿型、感官、气腔、覆盖物、体型、比例、装饰、足部承重——这些不是「你站哪一支」的标记，
      两支各自都能演化出来。最硬的证据是 <b>泥潭龙自己</b>：它是角鼻龙类，却买了
      <code>无齿喙</code> 与 <code>轻化颅骨</code>；<code>速龙</code> 也是角鼻龙类，
      买了 <code>小型化 I</code>。把这一类也闸掉，等于把角鼻龙类自己的路堵死。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>完整性写成了守卫</b>：<code>坚尾龙类</code> 子树里 37 个自有特征，
      每一个都必须落在「闸门」或「放行」里；将来谁加了新的支系旗帜却忘了归类，
      构建直接红。这是 v2.78「不重不漏」那条做法的第二次使用。
      <b>数据一格没动</b>：98 节点 / 1014 EP / 189 末端路线逐项相等，40 条玩法路线零变化，
      只改了 14 个节点的 <code>excl</code> 与一条 <code>ecoNote</code>。
      189/189 跑通、0 条问题；二十套守卫全过（新增 <code>_g83</code> 七组），
      审查 260 条全过，回归 21 条基准<b>全部一致</b>。
    </p>
  </details>

  <details>
    <summary>v2.82：齿列是覆盖维度——喙长出来以后，牙就不在了</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户两句：<b>「现在点了轻化颅骨之后还能点碎骨齿。会不会有点矛盾？」</b>
      <b>「齿型在演化节点上是递进关系，但数值上永远按后面点的来算，就像体型一样——
      变成喙之后，之前锯齿齿带来的那份荡然无存。」</b>
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>① 是真矛盾，补双向互斥。</b>
      <code>轻化颅骨</code> 把颅骨挖空减重（jaw−0.10），<code>碎骨齿</code> 靠厚齿咬穿骨头
      （jaw+0.15）——现实里没有一个「中空颅骨 + 碎骨齿」的物种，暴龙的颅骨是加固的。
      189 个末端里同时买这两格的是 <b>0 只</b>，所以这条互斥只约束玩家，不误伤数据。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>② 齿列改成「覆盖」，和体型同一个机制。</b>
      <code>mass_of()</code> 只认数组里最后一个 <code>mass=</code>，所以体型是
      <b>状态</b>不是<b>事件</b>。齿列要的是同一条规则：新增 <code>_eff_ids()</code>，
      记账前先做一次覆盖，同一张嘴只留最深的那个节点。
      于是 <code>锯齿齿</code>（6 EP 的基础牙，189 个末端<b>全都</b>买）可以被覆盖——
      以前是「牙 + 喙」，喙反而多 0.15 战力、多 0.10 咬力。
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:12px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">齿型</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">改前（基础牙 + 增量）</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">改后（整张嘴）</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">合计</th>
      </tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">深切齿</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">w.15 j.10 + w.15 j.05</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">w.30 j.15</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">不变</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">长吻多齿</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">w.15 j.10 + f.10 j−.08 w−.05</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">w.10 j.02 f.10</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">不变</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">碎骨齿</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">w.15 j.10 + j.15 wd.05</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">w.15 j.25 wd.05</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">不变</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">长吻锥齿</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">w.15 j.10 + wd.10 j−.05</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">w.15 j.05 wd.10</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">不变</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>无齿喙</b></td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">w.15 j.10 + wd.22 j−.30</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">wd.22 j−.30</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>weapon −0.15 / jaw −0.10</b></td></tr>
      <tr style="background:#f7f4ea"><td style="padding:5px 9px"><b>细尖弯齿</b></td>
          <td style="padding:5px 9px">w.15 j.10 + f.14 j−.02</td>
          <td style="padding:5px 9px">f.14 j−.02</td>
          <td style="padding:5px 9px"><b>weapon −0.15 / jaw −0.10</b></td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>关键在最后两行：不是「加个负数抵消」，是那一格根本不参与合计。</b>
      前提是每一格的 eff 必须改成「整张嘴」——有牙的四种把基础牙那一份并进来，
      合计一格不变（<b>186 只末端数值一格没动</b>）；只有两种<b>故意不并</b>：
      喙不是牙（没有刃），细尖弯齿的牙细到开不了锯齿（也没有刃）。
      <b>25 只</b>因此掉了 0.15 战力 / 0.10 咬力（无齿喙 23、细尖弯齿 2）。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>卡片上现在能看见这条规则</b>：点开 <code>锯齿齿</code> 会显示
      「已被覆盖 —— 这一格不再进账（现由 无齿喙 接管）」，点开喙则显示
      「覆盖 —— 像体型一样，旧的那一格不再进账」。
      数据一格没动：<b>98 节点 / 1014 EP / 189 末端路线逐项相等</b>，
      只有 7 个节点的 <code>eff</code> / <code>excl</code> / 文案变了。
      189/189 跑通、0 条问题；十九套守卫全过（新增 <code>_g82</code> 七组），
      审查 260 条全过，回归 21 条基准 <b>2 条预期变化</b>（似鸟龙 / 镰刀龙，都是喙）。
    </p>
  </details>

  <details>
    <summary>v2.81：头部每个维度占一行</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      v2.79 已经把头部按维度分段了，但仍是「每层最多并排 3 个，超出换行」——
      齿列 6 格被拆成两行、装饰 7 格被拆成三行。这一版把它压成
      <b>一个维度 = 一行</b>。
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:12px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">层</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">维度</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">一行排开的格数</th>
      </tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">T1</td><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">基底</td><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">4：锯齿齿 · 上颌窗 · 颌力强化 · 方颧骨接触</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">T2</td><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>齿列</b></td><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>6</b>：深切齿 · 长吻锥齿 · 无齿喙 · 碎骨齿 · 细尖弯齿 · 长吻多齿</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">T3</td><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>吻形</b></td><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>3</b>：狭长颅 · 深颌短脸 · 短高颅</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">T4</td><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>颅骨结构</b></td><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>3</b>：轻化颅骨 · 头骨加固 · 致密实心颅</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">T5</td><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>尺寸</b></td><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>2</b>：巨型头骨 · 小头</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">T6 / T7</td><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">感知 ／ 咬合</td><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">3 ／ 2</td></tr>
      <tr><td style="padding:5px 9px">T8</td><td style="padding:5px 9px">装饰</td><td style="padding:5px 9px">7：头冠 · 角鼻 · 眶上角 · 羽冠 · 眶上脊 · 泪骨角 · 鼻骨隆起</td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:10px">
      <b>两处一起改</b>：构建期把 12 层压成 8 层（一个维度一个 tier），
      并把「每层 ≤3」的容量校验改成<b>按列配置</b>——头部上限由它最大的一组（装饰 7 格）
      决定，其他三列仍是 3；前端 <code>PERCOL</code> 按列自适应，
      头部列宽从 268 px 撑到 <b>636 px</b>（7 × 84 + 6 × 8）。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      顺带同步了审查脚本那条硬编码的「每列每层不超过 3 格」——
      它原本是给「3 个换行」的旧布局写的，现在改成「按列上限」。
      <b>数据一格没动</b>：98 节点 / 1014 EP / 189 末端逐项相等，只改了 28 个节点的 <code>tier</code>。
      189/189 跑通、十八套守卫全过、审查 260 条全过、回归 21 条全部一致。
    </p>
  </details>

  <details>
    <summary>v2.80：长吻锥齿不是棘龙的专利——一百克的反鸟也用它</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户：「一种小型的捕鱼反鸟，它能不能被说成是<b>长吻锥齿</b>？如果是，那就帮我改一下逻辑错误。」
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>能，而且树上本来就有一条这样的路线——`长翼鸟·无尾羽`。但它写着 `无齿喙`。</b>
      <i>Longipteryx chaoyangensis</i> 是反鸟类里最典型的「长吻 + 粗壮锥形齿 + 食鱼」，
      体长约 15 cm、体重 50–100 g。<b>把这一支最有名的特征写反了。</b>
      改挂 <code>长吻锥齿</code>——两者本来就互斥（`无齿喙 ⟂ 长吻锥齿`），
      所以这不是加一格，是<b>换一格</b>。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>根因：<code>长吻锥齿</code> 的 <code>minMass = 500</code> 是错的。</b>
      那个阈值是 v2.77 按「棘龙科最轻 1500 kg」拍的，只想到爬行类的大长吻。
      但这个取值在现实中<b>跨了五个数量级</b>：棘龙 8 t、重爪龙 1.5 t、长翼鸟 0.1 kg。
      按 v2.78 立的原则——「维度跨体型，门只加在取值上」——一个
      <b>本身就跨体型</b>的取值，不该有体型门。删掉。
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:12px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">档</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">条件</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">效果</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">谁</th>
      </tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">渔猎</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">半水生</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">width+0.20 / jaw−0.02 / aqua+0.08</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">棘龙 8 t</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>掠水</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>尾综骨</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>width+0.14 / jaw−0.03 / aqua+0.04</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>长翼鸟 0.1 kg</b></td></tr>
      <tr><td style="padding:6px 9px">只是长吻</td>
          <td style="padding:6px 9px">—</td>
          <td style="padding:6px 9px">width+0.10 / jaw−0.05 / aqua+0.08</td>
          <td style="padding:6px 9px">剩下的</td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>一百克做不了棘龙那种潜水。</b>长翼鸟是贴着水面掠过去夹鱼——短距离突袭，
      省掉潜水的阻力与浮力代价，所以水栖加成只有棘龙的一半。
      顺序不能反：<code>effByNode</code> 取第一个匹配，<code>半水生</code> 必须排在 <code>尾综骨</code> 前。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>顺带补一个 v2.77 的漏</b>：<code>长吻锥齿</code> / <code>长吻多齿</code> 与
      <code>短高颅</code> 没有互斥。加 <code>短高颅</code> 那一版只写了它与
      <code>深颌短脸</code> / <code>狭长颅</code> / <code>巨型头骨</code> 的关系，漏了这组长吻——
      于是「长吻 + 短高颅」可以同时成立。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      结果 <b>98 节点 / 1014 EP 不变</b>，<b>189 个末端逐项相等（0 差异）</b>——
      这一版改的是「长了长吻的小体型动物能不能买」，
      而不是任何一只已有个体的路线。`长翼鸟·无尾羽` 从 `无齿喙` 换成 `长吻锥齿`，
      水栖 +0.04。189/189 跑通、0 条问题；十八套守卫全过（新增 <code>_g80</code> 四组），
      审查 260 条全过，回归 21 条<b>全部一致</b>。
    </p>
  </details>

  <details>
    <summary>v2.79：删三条错互斥 + 头部列按维度重排 + 体型前置写进卡片</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      <b>① 删掉三条跨维度互斥。</b>
      <code>无齿喙 ⟂ 深颌短脸</code>、<code>无齿喙 ⟂ 巨型头骨</code>、
      <code>小头 ⟂ 深颌短脸</code>——按四个维度的框架，齿列与吻形是正交的：
      <b>短高颌 + 无齿喙正是窃蛋龙类与似鸟龙</b>，巨盗龙 1.5 t 就是大头 + 无齿喙。
      189 个末端里没有任何一只同时买这两对，所以删了不炸；删了之后，
      「短高 + 无齿」这条路才点得出来。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>② 头部列按维度重排。</b>
      原来 30 个格子混排：T3 是「深切齿 / 长吻锥齿 / <b>轻化颅骨</b>」——
      两个齿型夹一个颅骨结构；T8 是「狭长颅 / <b>颊齿列前伸</b> / 短高颅」——
      吻形、齿列长度、吻形混着。现在同一维度占连续的层：
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:10px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">层</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">内容</th>
      </tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">T1–T2</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">基底：锯齿齿 · 上颌窗 · 颌力强化 · 方颧骨接触</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>T3–T4</b></td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>齿列（6 格全在这两层）</b>：深切齿 · 长吻锥齿 · 无齿喙 / 碎骨齿 · 细尖弯齿 · 长吻多齿</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>T5</b></td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>吻形（3 格一层）</b>：狭长颅 · 深颌短脸 · 短高颅</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>T6</b></td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>颅骨结构（3 格一层）</b>：轻化颅骨 · 头骨加固 · 致密实心颅</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>T7</b></td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc"><b>头骨尺寸</b>：巨型头骨 · 小头</td></tr>
      <tr><td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">T8 / T9</td>
          <td style="padding:5px 9px;border-bottom:1px solid #f0ebdc">感知：大脑化 · 视觉增强 · 嗅觉增强 ／ 咬合：颊齿列前伸 · 开颌斩击</td></tr>
      <tr><td style="padding:5px 9px">T10–T12</td>
          <td style="padding:5px 9px">装饰：头冠 · 角鼻 · 眶上角 ／ 羽冠 · 眶上脊 · 泪骨角 ／ 鼻骨隆起</td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:10px">
      <b>安全前提</b>：<code>tier</code> 只用于排版与「每层 ≤3」的容量校验，<b>不参与任何逻辑</b>；
      而体重节点全在 <code>躯干</code> 列，所以重排头部层不动 <code>mass_of</code> 的取值。
      验证：<b>189 个末端逐项相等，0 差异</b>。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>③ 体型前置写进卡片。</b>
      v2.77 加的 <code>minMass</code>/<code>maxMass</code> 原来只在「买不动时」提示，
      卡片上不写「这一格要求 ≥300 kg」——玩家看不见这条前置，只能撞墙才知道。
      现在它和「前置」「互斥」并列：
      <b>体型前置（按当前体重判，不按「点过什么」）· 体重 ≥ 300 kg</b>
      （满足时绿、不满足时红）。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      结果 <b>98 节点 / 1014 EP 不变</b>，189 个末端逐项相等，40 条玩法路线零变化；
      189/189 跑通、0 条问题；十七套守卫全过（新增 <code>_g79</code> 四组：
      三条错互斥已删 / 每个维度层连续 / 同层不混维度 / 每层 ≤3），
      审查 260 条全过，回归 21 条<b>全部一致</b>。
    </p>
  </details>

  <details>
    <summary>v2.78：颅型与齿型做成四个维度——谱是跨体型的，门只加在取值上</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户：「相比于现在给一些大型兽脚类恐龙专门设定颅型和齿型，是不是颅型齿型能做成
      几个<b>大小型通用的维度</b>——牙齿从无齿的鸟喙到特化捕鱼的锥齿再到捕食小型动物的齿，
      颅型从南方盗龙的长嘴再到阿贝力龙的短脸，颅骨从中空到加固。」
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>对，而且这比「大小型分别设」更根本。</b>
      上一版（v2.77）我做错了一件事：为了区分「大型的短高」与「小型的短高」，
      把 <code>短高颅</code> 与 <code>深颌短脸</code> 做成两个格子、各加一道体型门——
      <b>这是把同一个维度的两个取值，伪装成两个物种的专属器官。</b>
      而互斥一直是手写的：v2.60 写了 5 条，v2.76 又补 2 条，<b>每加一格要补 N 条，
      漏一条就能同时点出来</b>。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <code>dim</code> 这个字段早就存在（7 个生态位节点在用，节点页会显示
      「同一维度只能占一个」），只是头部列一直没标。这一版标成四个维度，
      同维度互斥<b>自动生成</b>：
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:12px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">维度</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">取值（每格只能选一个）</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">现实里这条谱</th>
      </tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>齿列</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">无齿喙 · 细尖弯齿 · 深切齿 · 碎骨齿 · 长吻锥齿 · 长吻多齿</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">无齿 → 抓小的 → 切 → 压 → 扎 → 密</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>吻形</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">狭长颅 · 深颌短脸 · 短高颅</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">长嘴（南方盗龙）→ 短脸（阿贝力龙）</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>颅骨结构</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">轻化颅骨 · 头骨加固 · 致密实心颅</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">中空 → 加固</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>头骨尺寸</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">巨型头骨 · 小头</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">占体长六分之一 ↔ 整体缩小</td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>一条必要的例外：同维度里的递进不算互斥。</b>
      <code>头骨加固</code> → <code>致密实心颅</code> 是同一条路的两段（7 只暴龙科末端
      都同时有这两格）。判据是 prev 的传递闭包，不是名字像不像。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>维度跨体型，门只加在取值上。</b>
      这正是你那句话的真正含义：<code>狭长颅</code>（长嘴）与 <code>短高颅</code>（短脸）
      是<b>同一个维度的两端</b>，大小体型都可能落在任何一端——南方盗龙 15 kg 是长嘴，
      阿贝力龙 1.5 t 是短脸，但棘龙 8 t 也是长嘴。
      所以上一版的 <code>minMass</code>/<code>maxMass</code> 留在<b>取值</b>上
      （限定每个取值的适用范围），维度本身不设体型限制。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>顺手补上一个漏洞</b>：自动互斥一生成，<code>轻化颅骨 ⟂ 头骨加固</code> 就冒出来了——
      原来「中空颅骨」和「头骨加固」可以同时买，**加厚又减重**。
      <b>数据零变化</b>：189 个末端的路线 / EP / 体重 / 定义集<b>逐项相等</b>，
      98 节点 / 1014 EP 不变，只有 <code>excl</code> 与 <code>dim</code> 两个字段变了。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>还有三条可疑的没动</b>：<code>无齿喙 ⟂ 深颌短脸</code>、
      <code>无齿喙 ⟂ 巨型头骨</code>、<code>小头 ⟂ 深颌短脸</code>。
      按新框架，<b>短高颌 + 无齿喙正是窃蛋龙类</b>（还有似鸟龙），这三条不该互斥。
      但它们由来已久、牵动的路线多，这一版只把它们列进守卫输出，不动。
    </p>
  </details>

  <details>
    <summary>v2.77：颅型与齿型的体型门——按「现在多大」判，不按「曾经小过」判</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户：「根据现实补充一下小型兽脚类恐龙能买到的颅型和齿型，并且限制走小型兽脚类
      恐龙能买到的颅型和齿型。需要注意的是，<b>对于半吨化回到大型化的路线，
      不要因为此前点过小型化就限制颅型和齿型</b>。」
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>① 补两个小型兽脚类真正拥有的格子。</b>
      头部列原来清一色是「大型兽脚类怎么吃」：切割、压碎、锥形穿刺、小而密、满列刃。
      一只 3 kg 的驰龙类想描述自己的嘴，只能去借大型那一套。
      <code>短高颅</code>（T8）与 <code>细尖弯齿</code>（T9）补的就是这个空白——
      <b>「短高」有两种做法</b>：加深颌骨换咬力（<code>深颌短脸</code>），
      或放大眼眶换眼睛与脑子（<code>短高颅</code>）。两者形状像，理由完全不同。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>② 体型门不是 excl。</b> 原来的 <code>SIZE_CAP</code> 靠
      <code>_excl(节点, 体重档)</code> 展开，那是<b>「点过就永久记着」</b>——
      一条先小型化、再半吨化长回 500 kg 的路线，身上还挂着 <code>小型化 I</code>，
      于是被永久挡住。这正好是用户指出的毛病。
      新加的 <code>minMass</code> / <code>maxMass</code> 读的是 <code>mass()</code>
      ——它只遍历<b>已购节点</b>、取数组里最后一个 <code>mass=</code>，
      所以是「现在多大」，与「点过什么」无关。
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:12px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">节点</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">门</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">现实依据</th>
      </tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">深颌短脸</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">≥ 300 kg</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">暴龙科 / 阿贝力龙科，现存最轻 400 kg</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">狭长颅</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">≥ 200 kg</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">鲨齿龙科 / 非洲猎龙亚科，最轻 300 kg</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">长吻锥齿</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">≥ 500 kg</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">棘龙科，最轻 1500 kg</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">颊齿列前伸</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">≥ 800 kg</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">艾伯塔龙 1500 kg</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">巨型头骨 / 碎骨齿 / 致密实心颅 / 开颌斩击</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">≥ 1000 / 300 / 300 / 500 kg</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">大型支系的形态</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>短高颅 / 细尖弯齿 / 小头 / 视觉增强</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>≤ 300 / 100 / 600 / 500 kg</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>小型支系的形态</b></td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>③ 关键验证：半吨化之后，门自己开。</b>
      两条路线只差一个节点——
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:8px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">路线</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">当前体重</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">能买 深颌短脸（≥300 kg）？</th>
      </tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">小型化 I → 小型化 II</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">3 kg</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">✗ 关着</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">小型化 I → <b>半吨化</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>500 kg</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>✓ 开了</b></td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      两条路线上都挂着 <code>小型化 I</code>——如果用 <code>excl</code> 写，
      右边那条也会被永久挡住。体型门看的是「现在多重」，所以右边那条一长回 500 kg，
      门就自己开了。<b>这就是用户那句话的实现。</b>
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>④ 上锁当场抓出一只错的：野蛮盗龙 20 kg 在买 <code>深颌短脸</code>。</b>
      它是一只驰龙亚科，吻确实短而深，但那是<b>驰龙式</b>的短高（放大眼眶），
      不是暴龙式的（加深颌骨）。改挂 <code>短高颅</code>——新节点第一个真实使用者。
      这条改动让 EP 从 123 到 123，一格不多一格不少：<code>深颌短脸</code> 10 EP
      换 <code>短高颅</code> 10 EP。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      结果 <b>98 节点 / 1014 EP / 189 末端</b>，只有 3 只变（野蛮盗龙换颅型、
      小盗龙与近鸟龙补 <code>细尖弯齿</code>），<b>其余 186 只逐项相等</b>；
      189/189 跑通、0 条问题，十五套守卫全过（新增 <code>_g77</code> 五组），
      审查 260 条全过，回归 21 条基准<b>全部一致</b>。
    </p>
  </details>

  <details>
    <summary>v2.76：头部形状的五个方案——一条长吻，一张嘴只能选一种</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户问：<b>「现在颊齿列前伸、狭长颅、长吻锥齿、小头可以同时点出来，会不会有一些语义重复和错误？」</b>
      查完：<b>一处真错、两处措辞重复、一个孤儿。</b>
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>① 真错：文案说「不是」，数据说「可以」。</b>
      <code>长吻多齿</code> 的说明早就写着「这不是鲨齿龙类的<code>狭长颅</code>，
      也不是棘龙类的<code>长吻锥齿</code>」——可它只和 <code>长吻锥齿</code> 互斥，
      <b>和 <code>狭长颅</code> 那一格是空的</b>。矩阵和文案打架，而且没有任何守卫拦得住。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>② 措辞重复：三句话像同一件事。</b>
      <code>狭长颅</code> 写「吻部长，咬合面更大」、<code>长吻锥齿</code> 写「吻部拉长」、
      <code>颊齿列前伸</code> 写「咬合面一直铺到颌前端」。实际它们管的是<b>三个不同的轴</b>：
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:12px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">节点</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">管的是</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">一句话</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">和谁互斥</th>
      </tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">长吻锥齿</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">吻长 + 齿型（锥）</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">镊子：扎进去、拔出来</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">狭长颅 / 长吻多齿</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">长吻多齿</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">吻长 + 齿型（小多密）</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">锯条：一排小钉</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">狭长颅 / 长吻锥齿</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>狭长颅</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>颌的宽窄（窄）+ 开窗减重</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>刀身：侧向挥砍</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>上两条 / 深颌短脸</b></td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">颊齿列前伸</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">齿列的<b>位置</b>（前移）</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">剪刀铺满整条刃</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">长吻多齿 / 碎骨齿</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">小头</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">头骨的<b>总体积</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">轻，转身快</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">巨型头骨 / 深颌短脸 / 大脑化</td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>关键的一条：<code>颊齿列前伸</code> 不能和形状节点互斥。</b>
      艾伯塔龙亚科的 own 里<b>同时</b>写着 <code>深颌短脸</code>（短高颌）和它——
      真实的艾伯塔龙就是「短高颌 + 铺满整条刃的齿列」。所以
      <b>颌形决定「刀身什么样」，齿列位置决定「刃铺到哪」</b>，两者正交。
      我一度想把它们也设成互斥，被这一条拦住了。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>③ 顺带修 <code>狭长颅</code> 的自相矛盾。</b>
      price 说「咬合力摊在长颌上，单点咬压不如短而深」，eff 却给 <code>jaw+0.05</code>。
      改成 <code>weapon+0.12;jaw-0.05</code>：鲨齿龙类那把长窄颌是用来<b>侧向挥砍</b>的，
      不是用来咬穿的，这也和它同支的 <code>开颌斩击</code> 对得上。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>④ <code>小头</code> 是孤儿。</b> 189 个末端里<b>一只都没买它</b>（v2.71 也记过一次孤儿，
      那次是 <code>尾综骨</code>）。给 <code>单爪龙</code> 与 <code>似鸟龙</code> 补上——
      它们的头本来就小。数据变动只有这两条，<b>其余 187 个末端逐项相等</b>。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>⑤ 顺带撞出第二套分类树的一个手写错误</b>：<code>phylogeny_walk.py</code> 里
      「单鸟盗龙类」的 diag 同时写着 <code>狭长颅</code> 和 <code>长吻锥齿</code>——
      一颗 8 kg 的驰龙类带两排巨型长吻齿。删掉。
    </p>
  </details>

  <details>
    <summary>v2.75：滑翔的唯一入场券——先有折叠轴，才谈得上飞</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户两句话：<b>「现在不点半月腕骨，还是能被判定成擅攀鸟龙类。」</b>
      <b>「只有手盗龙类才能有滑翔能力，飞羽还有膜翼还有后足翼羽的前置应该都有它才对。」</b>
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>① 归属改成算出来的。</b>
      原来 <code>clade</code> 是手写的一列，校验只做单向的「写了这一支 → 该支定义集
      必须全买到」。反过来不成立：买了 <code>加长指头</code> 就能标
      <code>擅攀鸟龙科</code>，一个 <code>半月腕骨</code> 都没有——标签是标签，
      节点是装饰。现在加<b>反向派生</b>：沿这条支线的祖先链往上，找最深的
      「定义特征全买齐」的那一层，它<b>必须等于</b>标签所指的那一层。
      于是删掉 <code>半月腕骨</code>，归属立刻掉到 <code>手盗龙形类</code>。
      右侧每个末端因此多了一行<b>「归属（由节点推出）」</b>——那一行是算的，
      不是抄的。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>② 三个翼面节点都挂上 `半月腕骨`。</b>
      这一条<b>推翻 v2.73 / v2.74</b>：那两版说 <code>膜翼</code> 不依赖它，
      理由是「梁在指上」（翼龙一根巨指、蝙蝠四指、奇翼龙一根棒状骨）——
      那是现实世界的趋同演化。这张图里没有翼龙也没有蝙蝠，只有从宽阔兽脚类
      长出来的一条路；<b>「翼龙型」是形态目标，不是分类归属</b>。
      所以形态可以学，腕子必须自己长。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>③ 纯尾扇滑翔也走同一条路。</b>
      <code>尾羽扇</code> / <code>不对称尾羽</code> 的 glide 不能当通行证——
      <code>驰龙·滑翔</code>、<code>巨嵴彩虹龙</code> 这些原来只靠尾巴就起飞了，
      是 v2.73「纯尾帆不给折叠轴」留下的漏洞。一并补上。
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:14px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">路线</th>
        <th style="text-align:right;padding:6px 9px;border-bottom:1px solid #e6dfcc">v2.74</th>
        <th style="text-align:right;padding:6px 9px;border-bottom:1px solid #e6dfcc">v2.75</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">为什么</th>
      </tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">翼龙型</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">171 EP</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">180 EP</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">`膜翼` 挂上折叠轴，闭包自动补</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">翼龙型·拾荒</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">201 EP</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">210 EP</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">同上</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">膜翼鸟·蝙蝠型</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">218 EP</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">227 EP</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">同上</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">膜翼鸟·蝙蝠全能</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">251 EP</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">260 EP</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">同上</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">驰龙·滑翔</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">79 EP</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">88 EP</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">纯尾扇：原来只靠尾巴就起飞了</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">鸟·尾羽扇</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">75 EP</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">84 EP</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">同上</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">巨嵴彩虹龙</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">95 EP</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">104 EP</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">同上</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">雅尾鹓鶵</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">158 EP</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">167 EP</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">同上</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">炫耀型·扇形</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">179 EP</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">188 EP</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">同上</td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>④ 一条兜底不变式：<code>glide &gt; 0</code> ⟹ 有 <code>半月腕骨</code>。</b>
      逐节点加 prev 靠记性，这条靠结果：<b>27 条有滑翔的玩法路线全部通过</b>，
      189 个末端 0 例外。<b>数据上 189 个末端一格没动</b>（膜翼与后足翼羽的使用者
      本来就在手盗龙类里），动的只是这 9 条玩法路线 —— 各 +1 节点 / +9 EP，
      翼态一格没变。
    </p>
  </details>

  <details>
    <summary>v2.74：归属与机制——擅攀鸟龙类在手盗龙类里，但它的膜翼不靠舟月骨</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户一句话：<b>「擅攀鸟龙类明明在手盗龙类里啊。」</b>
      ——对，树上一格都没错：
      <code>手盗龙类 → 彭纳盗龙类 → 副鸟类 → 擅攀鸟龙科</code>，
      三个末端 <b>擅攀鸟龙 113 EP / 奇翼龙 147 / 浑元龙 155</b>，
      它们的 <code>半月腕骨</code> 是<b>继承</b>来的，不是手写进去的。
      全树 189 个末端里带这枚骨的正好 <b>94 个</b>，
      与手盗龙类的末端数<b>完全重合，差集为空</b>。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      错的是 v2.73 说明里的一句话：「翼龙型 / 膜翼鸟·蝙蝠型 / 膜鸭翼 / 混搭
      这些配置都不在手盗龙类里」。四个里有两个（<code>膜鸭翼·虚构</code>、
      <code>混搭·膜前羽后</code>）正是同一版自己写进「必须有」那一组的。
      这是第一稿分组的残留：代码拆成了 4 + 6，说明没跟着拆。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      于是这一版把两件事分开——<b>归属 ≠ 机制</b>：
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:8px">
      <b>归属</b>：奇翼龙 / 浑元龙 / 擅攀鸟龙 都是手盗龙类。说 <code>膜翼</code>
      「跨支线同形」，指的是<b>形态</b>跨支线，不是<b>归属</b>跨支线。
      奇翼龙的舟月骨不是「为了折膜」长出来的，是它作为手盗龙类本来就有的。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:8px">
      <b>机制</b>：<code>膜翼</code> 的 prev 里仍然不能写 <code>半月腕骨</code>，
      但理由换了一个——不是「它没有这枚骨」（<b>它有</b>），
      是「它的膜翼<b>不用</b>这枚骨折」。<b>有 ≠ 靠。</b>
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:14px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">谁</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">归属</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">翼面的梁在哪</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">能不能收，靠什么</th>
      </tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">翼龙</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">主龙类·翼龙目</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">一根巨指（IV）</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">指</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">蝙蝠</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">哺乳纲</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">II–V 四指</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">指</td></tr>
      <tr style="background:#f7f4ea"><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>奇翼龙 / 浑元龙</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>手盗龙类 → 副鸟类 → 擅攀鸟龙科</b></td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">腕上一根棒状骨</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">那根棒状骨（<b>仍然是指</b>）</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">鸟翼类</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">手盗龙类 → 副鸟类 → 鸟翼类</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">前臂 + 掌</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc"><b>舟月骨（半月腕骨）</b></td></tr>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      四行里「梁」没有一行是腕骨愈合——所以 <code>膜翼</code> 的 prev 不能写
      <code>半月腕骨</code>；但第三行的归属就在手盗龙类里，所以<b>它当然有这枚骨</b>。
      这就是为什么 <code>_g74</code> 要同时钉两头：
      <b>它必须在手盗龙类里</b>（归属），<b>膜翼不许靠这枚骨</b>（机制）。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      数据<b>一格没动</b>：96 节点 / 995 EP / 189 末端 / 19 条玩法路线，
      v2.73 → v2.74 的产物只差 <code>version</code> 一个字段。这一版改的是说法，
      以及把它钉进五组守卫：归属链 / 三末端继承 / 「手盗龙类 ⟺ 有半月腕骨」双向 /
      8 个膜翼配置两组不重不漏 / 上层三级父子不许改。
    </p>
  </details>

  <details>
    <summary>v2.73：折叠轴——羽翼要腕子，膜翼不要</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户问：「那有一些节点是不是要依赖这个半月腕骨，比如说<b>飞羽</b>还有<b>膜翼</b>。」
      一问两个答案，而且两个答案相反——这是 v2.57 那条结论的第二次应用：
      <b>能不能收，看它有几根可动的梁</b>。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>① 飞羽 依赖 半月腕骨（写进 prev）。</b>
      它已经有一条同类约束打底：<code>前肢退化 ⟂ 飞羽</code>——「羽面要撑在前臂上」。
      既然撑一片羽面要求前臂不退化，那么要求<b>腕子能折</b>是同一类要求：
      成熟的羽翼要能像折刀一样叠在体侧，那个折叠轴就是这枚骨。
      落到数据上：<b>189 个末端的路线、EP、体重、定义集全都没动</b>
      （鸟翼类 ⊂ 手盗龙类，本来就全体继承）；动的是 <b>19 条玩法路线</b>——
      <b>13 条羽系</b>由 <code>飞羽</code> 的 prev 自动补，<b>6 条手盗龙类的膜系/无羽配置</b>
      自己写进路线。每条 +1 节点 / +9 EP / 栖 +0.08，翼态一格没变。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>② 膜翼 不依赖，而且反着锁死。</b>
      膜的梁是指，不是腕：蝙蝠跨 II–V 四根延长的指，翼龙跨一根巨指，
      奇翼龙腕上一根棒状骨。<b>注意奇翼龙是手盗龙类、它有舟月骨</b>
      （见 v2.74）——只是它的膜不靠这枚骨折，梁在指上。<b>有 ≠ 靠。</b>
      更硬的一条：<code>膜翼</code> 是<b>跨支线同形结构</b>——把 prev 挂上去，等于宣布
      「翼龙也有手盗龙类的腕骨」。所以反过来分两组：
      <b>翼龙型 / 翼龙型·拾荒 / 膜翼鸟·蝙蝠型 / 膜翼鸟·蝙蝠全能</b> 这 4 个类比
      <b>一格都不许带</b>；而 <b>奇翼龙 / 奇翼龙·洞穴 / 膜鸭翼 / 混搭 / 擅攀鸟龙 /
      小羽面前翼·鸭翼式</b> 这 6 条是手盗龙类的配置，<b>必须有</b>。两组都写成守卫。
      边界：<b>纯尾帆、无翼面的配置不给</b>（<code>驰龙·滑翔</code> 就是这种——
      折叠轴的意义是「翼能收」，不是「是手盗龙类」）。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>③ 顺手改了 半月腕骨 的收益：<code>arbor+0.06;glide+0.02</code> → <code>arbor+0.08</code>。</b>
      不是为了绕开守卫，是它本来就说错了：折叠轴提供的是<b>收得拢</b>
      （栖、穿枝、起飞前蓄势），不是<b>滑翔比</b>——滑翔比归翼面。
      先试过原样加 prev：<code>鸭翼式·合格</code> 的滑翔比 0.19 → 0.21，越过了
      v2.39 阶梯里它上面那格（混搭 0.20），构建直接红。这个红是对的——它说明
      「多一枚腕骨就能让短臂鸭翼滑得比混搭好」不成立。
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-top:14px;color:#3b372d">
      <tr style="background:#faf7ee">
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">路线</th>
        <th style="text-align:right;padding:6px 9px;border-bottom:1px solid #e6dfcc">v2.72</th>
        <th style="text-align:right;padding:6px 9px;border-bottom:1px solid #e6dfcc">v2.73</th>
        <th style="text-align:left;padding:6px 9px;border-bottom:1px solid #e6dfcc">为什么</th>
      </tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">小盗龙·四点式</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">147 EP / 栖 0.64</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">156 EP / 栖 0.72</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">买飞羽 → 自动补折叠轴</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">奇翼龙</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">139 EP / 栖 0.54</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">148 EP / 栖 0.62</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">膜翼不带它，但它是手盗龙类</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">翼龙型</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">—</td>
          <td style="text-align:right;padding:6px 9px;border-bottom:1px solid #f0ebdc">不动</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">翼龙没有舟月骨，守卫禁止</td></tr>
    </table>
  </details>

  <details>
    <summary>v2.72：树的另一侧——手盗龙类 94 个末端，一格新节点</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      三张图一起看，暴露的不是新知识，是<b>这棵树从来只有一半</b>：
      v2.67 补的是角鼻龙类，v2.60 补的是巨齿龙超科与暴龙超科——
      而虚骨龙类往上走到<b>暴龙亚科就断了</b>。手盗龙类之后，一个末端都没有。
      三张图上点了名的种一共 86 个，树上 0 个。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>① 一个支系的 own，不能写「这一支里没人做过的」。</b>
      <code>手盗龙形类</code>（= 似鸟龙类 + 手盗龙类）的 own 里写着
      <code>前肢延长</code>。可手盗龙类里有一支<b>把前肢退化了</b>——
      阿尔瓦雷兹龙类，18 个末端，手最后只剩一根指头。而
      <code>前肢退化 ⟂ 前肢延长</code>：写进 own，这一支 18 只一格都点不动。
      改法不是放宽那条互斥，是<b>把 `前肢延长` 从「继承」降为「选择」</b>——
      它下移到 <code>似鸟龙类</code>（那一支真的全是长臂），
      手盗龙类里谁长臂谁自己买。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>② 图 2 是三种功能，不是三种大小。</b>
      手爪的 von Mises 应力图分三列：piercing（基干坚尾龙类）、
      hook-and-pull（镰刀龙类）、scratch-digging（阿尔瓦雷兹龙类）。
      而 <code>巨型前爪</code> 的第三档原来叫「镰刀龙式<b>掘</b>爪」，还给了
      <code>fossor +0.06</code>——<b>把「钩」写成了「掘」</b>。
      改成「镰刀龙式钩爪」，收益从掘土挪到 <code>width</code>（拉枝取食 → 植食）。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>③ 唯一新增的一格：<code>半月腕骨</code>（9 EP）。</b>
      手盗龙类的共衍征，也是这一支唯一能在词表里落地的一格——腕骨愈合成半圆垫块，
      前肢能像折刀一样叠在体侧。<code>半翼</code> 不行（<code>⟂ 膜翼</code>，奇翼龙在支内），
      <code>加长指头</code> 不行（<code>⟂ 前肢退化</code>，阿尔瓦雷兹龙类在支内）：
      <b>一个支系的 own 能不能写，取决于支内有没有反例。</b>
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>④ 同一支里，体重会决定 own 能不能成立。</b>
      <code>后足翼羽</code> 是「小盗龙亚科」的定义特征——可它有体重上限（3 kg 档，
      容差上界 6.6 kg）：后翼面积按体重的 2/3 次方长，体重是线性的，越重越不值钱。
      振元龙 12 kg，按图本该在小盗龙类里，可它<b>挂不上那排后翼</b>——
      所以它留在驰龙科基干（这也正合它在文献里的位置）。
      另一头，始中国羽龙同体型、同层位，偏偏<b>腿上没长羽</b>：
      一具化石就否掉了「这一支全体四点式」的写法。
    </p>

    <table style="border-collapse:collapse;font-size:11.5px;margin:14px 0 0;width:100%">
      <tr style="background:#f7f3e8">
        <td style="padding:6px 9px;width:132px;border-bottom:1px solid #e6dfcc">图</td>
        <td style="padding:6px 9px;border-bottom:1px solid #e6dfcc">落在树上</td>
        <td style="padding:6px 9px;border-bottom:1px solid #e6dfcc">补出来的支</td>
      </tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">图 1 · Avialae 时间树</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">13 个标签</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">鸟翼类 → 会鸟类 → 孔子鸟科 / 金翅鸟科 / 鸟胸类 → 反鸟类 / 今鸟型类</td></tr>
      <tr><td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">图 2 · 手爪应力三功能</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">31 个种</td>
          <td style="padding:6px 9px;border-bottom:1px solid #f0ebdc">阿尔瓦雷兹龙类（18）/ 镰刀龙类（13）</td></tr>
      <tr><td style="padding:6px 9px">图 3 · 手盗龙类拓扑</td>
          <td style="padding:6px 9px">42 个标签</td>
          <td style="padding:6px 9px">手盗龙类 → 彭纳盗龙类 → 副鸟类 → 恐爪龙类（驰龙科 4 亚科 / 伤齿龙科）/ 擅攀鸟龙科</td></tr>
    </table>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:14px">
      <b>验收：</b>95 → <b>189</b> 个末端，30 → <b>51</b> 个支系，95 → <b>96</b> 个节点，
      986 → <b>995</b> EP；<b>189/189 跑通，0 条问题</b>；
      九套守卫 + 新的 v2.72 一套全过；审查 <b>260 条全过</b>；
      21 条基准里 20 条逐字节一致，唯一的变化是镰刀龙那一格（钩取取代掘土）。
      图 1/2/3 上点了名的 86 个标签，逐个写成了构建期断言——少一个就报错、不写文件。
    </p>
  </details>

  <details>
    <summary>v2.71：尾综骨的上限是葬火龙 110 kg，不是翼面那个 50</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户一句话给了锚点：「<b>目前有尾综骨的体型最大的兽脚类恐龙葬火龙，体长 3 米。
      应该可以根据这个确定尾综骨节点的最大体重。</b>」
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      v2.68 把 <code>尾综骨</code> 塞进「翼面与尾器 = 50 kg」那一组，是<b>分类错误</b>。
      那一组的上限是<b>气动</b>的——一片羽面要兜住风，所以身体只能小；
      而尾综骨是<b>骨头愈合</b>，跟兜不兜风毫无关系。上限只能由一件事定：
      <b>长着它的最大个体是谁</b>。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>锚点：葬火龙 <i>Citipati osmolskae</i>，体长 2.5–2.9 m，体重 75–110 kg。</b>
      它是已知<b>确证有尾综骨</b>的最大兽脚类——杆状尾综骨托着一把大尾羽，
      而且和「大妈妈」抱窝标本、无齿喙长在同一个动物身上。
      巨盗龙 1.5 t 虽然也是窃蛋龙类，但尾端保存不全，<b>没有确认的尾综骨</b>，
      所以不能拿它当上限。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>110 这个数正好卡在两格之间的缝上</b>：<code>小型化 I</code>(50 kg) × 2.2
      （体重容差上界）= 110，而 <code>中型化</code>(300 kg) × 0.45（容差下界）= 135。
      也就是说 110 kg 的葬火龙<b>用 50 档刚好装得下</b>，而 300 档最轻只能到 135 kg，
      比它还重 25 kg。一格不多，一格不少。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>必须说清的一点：这一版在引擎里是零效果的。</b>因为体型轴上 110 与 50 之间
      没有任何一档，所以 <code>尾综骨</code> 的 excl 集合<b>一格都没变</b>，
      95 个末端、986 EP 一个不动。改的是这个数字的<b>出处</b>——
      把一个当初为了不堵飞行线而拍的 50，换成能说出物种名的 110。
      为此加了一套只验「数字从哪来」的守卫与 20 条审查：上限是 110、
      excl 里只许有体型、葬火龙必须跑得通且带不上一片翼面、
      rep 里不许再出现已经改成 <code>短尾</code> 的镰刀龙。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>补一条真路线：葬火龙·窃蛋龙</b>——16 节点 / 147 EP / 50 kg / 翼态 <code>none</code>。
      这一格原来是<b>孤儿</b>：95 个末端一个不碰它，只有玩法路线里的小鸟在借。
      现在它有了物种锚点，而且这条路线里<b>一片翼面都没有</b>，
      正好证明尾综骨不是飞行零件——窃蛋龙类要的只是「把一把大尾羽挂稳」。
    </p>
  </details>

  <details>
    <summary>v2.70：删一格、放开两格——「结构」与「行为」不是同一类约束</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户三问：「<b>荐椎融合值得单独做成节点吗，可不可以删掉？</b>」
      「<b>同类取食这个生存策略不应该跟任何东西互斥</b>」
      「<b>皮内成骨为什么和三指手互斥，限制应该是体型吧</b>」
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      三个问题指向同一件事：<b>v2.68 的支系闸门用错了对象</b>。那道闸的理由是
      「同源 vs 同形」——只对<b>解剖结构</b>成立。它却把「行为策略」和
      「会趋同的皮肤结构」一起闸了，而这两类根本没有「同源」可言。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>① <code>荐椎融合</code>：删掉，不是挪走。</b>三件事叠在一起：
    </p>
    <ul style="font-size:12px;color:#4a4437;line-height:1.85;padding-left:20px;margin:4px 0 0">
      <li><b>不是暴龙科的自有创新。</b>五节以上荐椎愈合成一块，在异特龙科、鲨齿龙科、
          窃蛋龙、鸟类里各自独立出现过——它是<b>巨体化的通用后果</b>，不是某一支的专利。</li>
      <li><b>它只挂在一条路上。</b>prev 是 <code>半吨化</code>（「先小后大」那一路），
          而鲨齿龙科、棘龙科走的是 <code>壮硕化 → 中型化 → 大型化</code>——
          它们<b>永远买不到它</b>。一件所有巨体者都该有的结构，被写成了暴龙科的专属账。</li>
      <li><b>它收的是必然的钱。</b>身体到了五吨，脊柱承重结构非变不可。为一件必然的事
          单开一格 10 EP，就是纯税。</li>
    </ul>
    <p style="font-size:11.5px;color:#3a352a;line-height:1.9;margin:6px 0 0">
      代价：暴龙科 11 个末端 <code>resist −0.12</code>、<code>loco +0.04</code>。
      <b>不补偿</b>——<code>巨型化</code> 那几格已经为体重收过一次费。暴龙科的 own
      现在只剩 <code>前肢退化</code>（v2.66 那条规律的延续：own 里只放这一支自己发明的）。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>② <code>同类取食</code>：行为不是结构，互斥清零。</b>
      吃同类尸体跟你有几根手指、有没有翼面毫无关系——鳄鱼、狮子、霸王龙都有同类相食的
      直接证据。这一格现在的 <code>excl</code> 是空数组，<code>prev</code> 也是空的：
      任何一副身体都能做出这个选择，代价写在它的 risk 上，不在入场券上。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>③ <code>皮内成骨</code>：从「支系闸」改成「体重下限」。</b>
      骨板不是角鼻龙类独有的：甲龙类、剑龙类、泰坦龙类、鳄鱼都有，各自独立演化。
      与手指数目无关。它真正的约束是体型——<b>骨板要跟体表面积一起长，
      300 kg 以下撑不起一层有意义的装甲</b>。所以 <code>prev</code> 加了
      <code>中型化</code>（300 kg）：现有 11 个末端最轻的正是 300 kg 的隐面龙与皱褶龙。
    </p>

    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin:8px 0 0;color:#3a352a">
      <tbody>
        <tr><td style="padding:5px 8px;border-bottom:1px solid #f0ebdc;width:150px">支系闸门</td>
            <td style="padding:5px 8px;border-bottom:1px solid #f0ebdc">
              5 格 → <b>3 格</b>（<code>方颧骨接触</code> / <code>角鼻</code> / <code>眶上角</code>），
              15 对 → <b>9 对</b>。留下的三格都写得出「这一支独有的骨性结构」。</td></tr>
        <tr><td style="padding:5px 8px">节点与 EP</td>
            <td style="padding:5px 8px">96 → <b>95</b> 节点，996 → <b>986</b> EP；95 个末端一个不少。</td></tr>
      </tbody>
    </table>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>验收：</b>95 节点 / 986 EP / 30 支系 / 95 末端；95/95 跑通；八套守卫全过
      （v2.60 / 2.59 / 2.65 / 2.66 / 2.67 / 2.68 / 2.69 / <b>2.70</b>）；
      审查 <b>211 条</b>全过；回归 21 条基准逐字节一致。
      八吨暴龙能买 <code>同类取食</code>（现实里就有证据），40 kg 的动物买不动
      <code>皮内成骨</code>（够不到 <code>中型化</code>）。
    </p>
    <p class="hint" style="margin-top:12px">本版见
    <code>docs/DESIGN-v2.70-删一格放开两格.md</code>。</p>
  </details>

  <details>
    <summary>v2.69：同一根吻部轴的两端，与一条「只有那三格」的区间闸</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户原话：「<b>深颌短脸和长吻锥齿应该互斥。回声定位应该限制在小型化 II，
      小型化 III，飞行大型化里面。</b>」
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>① <code>深颌短脸</code> ⟂ <code>长吻锥齿</code>——这一条 v2.68 放过了，放过得不对。</b>
      当时的理由抄的是 v2.25 的裁定：「长吻是吻部形态、巨颅是颅骨尺寸」。可 v2.25 裁的是
      <b>形态 vs 尺寸</b>，不是<b>形态 vs 形态</b>。这两格是同一根吻部轴的两端——
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin:8px 0 0;color:#3a352a">
      <tbody>
        <tr><td style="padding:5px 8px;border-bottom:1px solid #f0ebdc;width:130px"><code>长吻锥齿</code> 9 EP</td>
            <td style="padding:5px 8px;border-bottom:1px solid #f0ebdc">
              吻往<b>长</b>里拉，牙改锥形——穿刺，撕不开韧肉。棘龙类的渔具。</td></tr>
        <tr><td style="padding:5px 8px;border-bottom:1px solid #f0ebdc"><code>深颌短脸</code> 10 EP</td>
            <td style="padding:5px 8px;border-bottom:1px solid #f0ebdc">
              脸往<b>短高</b>里压，咬力集中——暴龙科与阿贝力龙科各自走了一遍。</td></tr>
        <tr><td style="padding:5px 8px"><code>巨型头骨</code> <b>不闸</b></td>
            <td style="padding:5px 8px">
              那是<b>尺寸</b>，不是方向。鲨齿龙科整个就是「长吻 + 巨颅」——
              v2.25 那条裁定在这里仍然成立，本版没动它。</td></tr>
      </tbody>
    </table>
    <p style="font-size:11.5px;color:#3a352a;line-height:1.9;margin:6px 0 0">
      两个都买，等于说这张嘴同时又长又短。互斥写双向，守卫同时盯两侧：
      棘龙科 4 个末端仍有 <code>长吻锥齿</code>、<code>深颌短脸</code> 仍有 21 个末端——
      这条闸只准拦交叉，不准把任一科带走。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>② <code>回声定位</code>：不是「小体型就行」，是「只有那三格」。</b>
      喉部发高频咔嗒、内耳接回波，前提是颅腔给听觉让位——现实模板全是小体型飞行者。
      这一格原来只跟 <code>巨型头骨</code> 互斥，于是任何买到 <code>视觉增强</code> +
      <code>昼夜活动</code> 的动物都能顺手点上它。
    </p>
    <p style="font-size:11.5px;color:#3a352a;line-height:1.9;margin:6px 0 0">
      允许：<code>小型化 II</code>（3 kg）· <code>小型化 III</code>（0.84 kg）·
      <code>飞行大型化</code>（15 kg）
      <b>⟂</b> 其余 7 格（壮硕化 40 / 中型化 300 / 半吨化 500 / 大型化 1.5 t /
      巨型化 5 t / 超巨型化 8 t / 轻度小型化 20）
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:10px">
      <b>这里有个坑，v2.68 已经踩过一次：</b>通往 3 kg 的必经格是 <code>小型化 I</code>（50 kg）。
      把 50 kg 一起闸掉，整条飞行支线连人带路全堵死——那不是物理，是脚手架。
      所以闸门只闸「其余全部」，单独放过 <code>小型化 I</code>，
      再把 <code>小型化 II</code> 写进它的 <code>prev</code>：入口锁在 3 kg 之下，
      而不是靠把 50 kg 判成不可能。停在 50 kg、从头到尾没变小的动物，
      一样点不动它。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>验收：</b>96 节点 / 996 EP / 30 支系 / 95 末端一格未改；95/95 跑通；
      七套守卫全过（v2.60 / 2.59 / 2.65 / 2.66 / 2.67 / 2.68 / <b>2.69</b>）；
      审查 203 条全过；回归 21 条基准逐字节一致。
      三格小体型买得到回声定位，七格体重一格都配不上；棘龙与暴龙两支各走各的嘴。
    </p>
    <p class="hint" style="margin-top:12px">本版见
    <code>docs/DESIGN-v2.69-一根吻轴与三格体重.md</code>。</p>
  </details>

  <details>
    <summary>v2.68：判定读的是数值——写在文案里的「不可能」不算</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      用户报了两件事：「一只鸟可以有角鼻龙类的演化特征」、
      「一只霸王龙体型的恐龙，判定出来竟然可以树栖、有滑翔能力」。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>看着是两件，其实是同一件：规则写进了说明，没写进约束。</b>
    </p>
    <ul style="font-size:12px;color:#4a4437;line-height:1.8;padding-left:20px">
      <li>v2.67 把「角鼻龙类是坚尾龙类的姊妹群」写进了<b>报告</b>的支系表，
          可引擎里没有「支系」这个概念——支系只活在报告里。于是任何一条买到
          <code>上颌窗</code> / <code>皮肤色素</code> 的路线，都能顺手把
          <code>方颧骨接触</code> / <code>皮内成骨</code> 买下来。</li>
      <li><code>树栖</code> 的文案写着「体重过了 200 kg 一样上不去，上去就是摔死」，
          可它 >200 kg 那一档<b>照样给 +0.30 分</b>。判定读的是数值：读到 0.30
          就写「真正的树栖者」——<b>它把「摔死」读成了「专业攀爬」。</b></li>
      <li><code>不对称尾羽</code>（羽轴不对称、能兜住空气的一片羽面）只要求
          <code>绒羽</code>。八吨的身体买了绒羽再买它，翼态直接变成「滑翔」。</li>
    </ul>

    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>① 体重否决：结构在不在，由体重决定。</b>每一格上限都写得出理由——
      树栖 200 kg 是枝条的承重极限；洞穴栖息 300 kg 是能钻进天然洞穴的上限；
      掘穴 50 kg 是自己刨的洞的直径；翼面与尾器全部卡在 <code>中型化</code>(300 kg) 以下。
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin:8px 0 0;color:#3a352a">
      <thead><tr style="color:#8a7f68;font-size:10.5px;text-align:left">
        <th style="padding:4px 8px;border-bottom:1px solid #e6dfcc">节点</th>
        <th style="padding:4px 8px;border-bottom:1px solid #e6dfcc">上限</th>
        <th style="padding:4px 8px;border-bottom:1px solid #e6dfcc">理由</th></tr></thead>
      <tbody>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc"><code>树栖</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">200 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">枝条的承重极限（节点自己写的就是这个数）</td></tr>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc"><code>洞穴栖息</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">300 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">能钻进天然洞穴的最大体量（洞熊的级别）</td></tr>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc"><code>掘穴</code> · <code>食虫专精</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">50 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">自己刨的洞受体重限制；靠昆虫吃饱，能量上限由猎物决定</td></tr>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc"><code>悬垂栖息</code> · <code>空中捕食</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">50 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">倒挂与空中捕食，都是小型飞行者的事</td></tr>
        <tr><td style="padding:4px 8px"><code>不对称尾羽</code> · <code>飞羽</code> · <code>膜翼</code> ·
            <code>四足弹射</code> · <code>动力飞行</code> · <code>后足翼羽</code> ·
            <code>尾羽扇</code> · <code>尾综骨</code></td>
            <td style="padding:4px 8px">50 kg</td>
            <td style="padding:4px 8px">翼面与尾器全部长在 <code>中型化</code>(300 kg) 以下</td></tr>
      </tbody>
    </table>
    <p style="font-size:11.5px;color:#8a7f68;line-height:1.7;margin:8px 0 0">
      为什么翼面写 50 不写 15：<b>50 kg 是 <code>小型化 I</code> 那一格</b>，而所有飞行支线
      都要从它穿过去（<code>小型化 II</code> 的 prev 就是它）。卡在 15 会把整条飞行线连人带路一起堵死——
      那不是物理，那是脚手架。物理上限由「不能与 <code>中型化</code> 及以上共存」表达，
      打得很准：一吨半的身体挂不上一片能兜风的尾帆。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>② 支系闸门：姊妹群的自有创新不能共存。</b>角鼻龙类真正独有的只有五格，
      闸门用坚尾龙类的自有创新 <code>三指手</code>，加上两片只有手盗龙形类才有的翼面
      （只闸三指手不够：滑翔的鸟不必买它）。
    </p>
    <p style="font-size:11.5px;color:#3a352a;line-height:1.9;margin:6px 0 0">
      闸门内：<code>方颧骨接触</code> <code>角鼻</code> <code>眶上角</code>
      <s><code>皮内成骨</code></s> <s><code>同类取食</code></s>
      <b>⟂</b> <code>三指手</code> <code>飞羽</code> <code>不对称尾羽</code>（15 对，双向）
      <br><b>v2.70 已缩到 3 格 / 9 对</b>：前两格划掉的——<code>皮内成骨</code>
      改按体重（300 kg 下限），<code>同类取食</code> 是行为，不该有互斥。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:10px">
      <b>故意没闸的三格：<code>深颌短脸</code> / <code>头骨加固</code> / <code>前肢退化</code>。</b>
      它们看着像阿贝力龙科的招牌，其实是<b>同形</b>：数据里 10 只暴龙科末端也买了深颌短脸、
      11 只买了前肢退化、7 只买了头骨加固——两支各自把脸压深、把前肢交出去了一遍。
      把它们也闸掉，等于把暴龙科的路一起堵死。守卫里写死了这一条：
      这三格只要在坚尾龙类里的同形末端少于 3 个，就必须重新判断该不该闸。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>③ 顺带照出来的三条错路线。</b>规则一上，有三条旧路线立刻点不动了——
      它们本来就是错的，只是以前没人拦：
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin:8px 0 0;color:#3a352a">
      <tbody>
        <tr><td style="padding:5px 8px;border-bottom:1px solid #f0ebdc;width:120px">镰刀龙</td>
            <td style="padding:5px 8px;border-bottom:1px solid #f0ebdc">
              <code>尾综骨</code> → <code>短尾</code>。尾综骨是<b>鸟的愈合尾骨</b>，镰刀龙没有——它只是尾巴短。
              原来那一格买的是「尾短」，记账却记在了「鸟的尾骨」上。</td></tr>
        <tr><td style="padding:5px 8px;border-bottom:1px solid #f0ebdc">牛龙</td>
            <td style="padding:5px 8px;border-bottom:1px solid #f0ebdc">
              撤掉 <code>前肢强化</code>（它的 prev 是 <code>三指手</code>）与
              <code>颊齿列前伸</code>（艾伯塔龙亚科的齿列）；改回阿贝力龙科的真实配置：
              <code>眶上角</code> + <code>皮内成骨</code> + <code>前肢退化</code>。
              食肉牛龙的前肢短得连腕骨都没了。</td></tr>
        <tr><td style="padding:5px 8px">恐爪龙·巨体型</td>
            <td style="padding:5px 8px">撤掉 <code>不对称尾羽</code>。一吨半的身体挂不上一片能兜风的尾帆——
              这正是用户报的第二件事。绒羽与长尾留着：大型驰龙类有羽、有长尾，但没有飞行羽面。</td></tr>
      </tbody>
    </table>

    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:12px">
      <b>验收：</b>96 节点 / 996 EP / 30 支系 / 95 末端不变；95/95 跑通；
      六套守卫全过（v2.60 / 2.59 / 2.65 / 2.66 / 2.67 / <b>2.68</b>）；
      八吨的暴龙买不动树栖、飞羽、膜翼、动力飞行、掘穴、洞穴栖息、食虫专精；
      鸟翼支买不动角鼻、方颧骨接触、皮内成骨、同类取食。
    </p>
    <p class="hint" style="margin-top:12px">本版见
    <code>docs/DESIGN-v2.68-判定读的是数值.md</code>。</p>
  </details>

  <details>
    <summary>v2.67：补上 Averostra 的另一半——角鼻龙类 20 个末端</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      v2.66 结尾把两件事列成了「遗留」。这一版把它们都做掉了，并且<b>撤回一处判断</b>。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>① 根上移一格：坚尾龙类 → 宽阔兽脚类。</b>原来把根记成坚尾龙类，
      等于<b>默认树上只有一半</b>——角鼻龙类连一个挂点都没有。上移之后才看清那四格是谁的：
      <code>僵直尾 / 趾行足 / 锯齿齿 / 上颌窗</code> 是 <b>Averostra</b> 的共衍征；
      留在坚尾龙类的只有 <code>三指手</code>，那才是这一支真正的自有创新。
      角鼻龙类一辈子保留四指——所以它的路线里<b>一格 `三指手` 都没有</b>。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>代价比我上一版说的低得多。</b>我说「74 条路线的公共前缀会全变」，那是错的：
      只要 Averostra 这一层不写自己的格，前缀的内容一个都不变，只是标签多了一层。
      实测 <b>21 条基准路线逐字节一致</b>。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>② 撤回 v2.66 对 Allosauroidea 的读法。</b>
      那一版看图 3 把 Neovenator 与 Allosaurus、Fukuiraptor 排得近，就判定
      Neovenatoridae 这一层不存在、把 Megaraptora 提到与它并列。<b>读错了。</b>
      Benson, Carrano &amp; Brusatte (2010) 的原意是 Megaraptora 就长在
      Neovenatoridae <b>里面</b>，三格气腔化正是这一科的共衍征。图上把它们画得近，
      画的正是这件事。现在恢复成：
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin:8px 0 0;
      color:#3a352a">
      <tbody>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc;width:130px">鲨齿龙类</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc;color:#8a7f68">
              Carcharodontosauria：下分两个科</td></tr>
        <tr style="background:#f7f3e8"><td style="padding:4px 8px;border-bottom:1px solid #e6dfcc">
            &nbsp;&nbsp;新猎龙科</td>
            <td style="padding:4px 8px;border-bottom:1px solid #e6dfcc">
              <code>气囊扩张 / 长骨气腔化 / 骨盆气腔</code>　新猎龙 · 吉兰泰龙 · 西亚茨龙</td></tr>
        <tr style="background:#f7f3e8"><td style="padding:4px 8px;border-bottom:1px solid #e6dfcc">
            &nbsp;&nbsp;&nbsp;&nbsp;大盗龙类</td>
            <td style="padding:4px 8px;border-bottom:1px solid #e6dfcc">
              <code>前肢强化</code>　福井盗龙 · 南方猎龙 · 气腔龙 · 大盗龙</td></tr>
        <tr><td style="padding:4px 8px">&nbsp;&nbsp;鲨齿龙科</td>
            <td style="padding:4px 8px"><code>深切齿</code>　驼背猎龙 … 南方巨兽龙</td></tr>
      </tbody>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:10px">
      差别落在这几只的 EP 上：<b>福井盗龙</b>从「异特龙类」挪回大盗龙类，
      于是不再付异特龙科的 <code>开颌斩击</code>；<b>新猎龙 / 吉兰泰龙 / 西亚茨龙</b>
      三格气腔从「自己买」变回「从科继承」。这不是记账上的方便——它们本来就是同一个科。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>③ 补 20 kg 那一档，鸟形龙才落得下来。</b>
      体重轴原来是 <code>0.84 / 3 / 15 / 40 / 50 / 300 …</code>，
      15 kg 那格是<b>飞行支线专用</b>（<code>飞行大型化</code> 要求先买到 <code>动力飞行</code>）。
      鸟形龙 15 kg、速龙 15 kg 无处可去，只能硬塞进 40 kg 的 <code>壮硕化</code>——2.7 倍，超出容差。
      新加 <code>轻度小型化</code>（躯干 T8·20 kg，prev = <code>小型化 I</code>）补上这段空档。
      它与 <code>飞行大型化</code> 同层、只差 5 kg，所以两者互斥（同层两个体重节点会互相顶掉）。
      <b>体重轴现在是 11 格，质量互不相同。</b>
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>④ 三个新节点，全是角鼻龙类自己的骨头。</b>
      <code>方颧骨接触</code>（头部 T1）——方骨侧缘与方颧骨整段骨化，颅骨后下方多一根斜撑，
      这是整支共有的颅骨改造；<code>皮内成骨</code>（生存 T4）——阿贝力龙科那一身「铆钉」，
      不是为了攻击，是同类顶撞时防划开皮肉的衬垫；<code>同类取食</code>（生存 T9）——
      玛君龙骨头上那一圈圈玛君龙的牙印，不是打斗，是进食。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      顺带修一处老错：<code>前肢退化</code> 的前置原来是 <code>三指手</code>。
      三指手是坚尾龙类的事，而<b>前肢退化最极端的恰恰是阿贝力龙科</b>——
      食肉牛龙的前肢只剩两根指头、连腕骨都没有。把「退化」挂在「已经是三指」下面，
      等于要求先变先进再变退化。改成无前置。
    </p>

    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>这一支为什么值得单独讲：它的形态史跟坚尾龙类方向相反。</b>
      坚尾龙类是把前肢拉长、把骨头掏空、把身体推向轻与快；
      角鼻龙类是<b>把前肢交出去、把颅骨做成撞锤、把皮肤做成装甲</b>。
      同一个 Averostra，两条完全相反的答卷——现在它们终于在树上是并列的两支。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>没动的地方：</b>虚骨龙类 → 手盗龙形类 → 鸟翼类那条链一格未改
      （<code>小型化 II / III / 飞行大型化</code> 的 prev 与 eff 仍是构建期冻结断言）。
      21 条基准路线逐字节一致；92 个原有节点一个也没改。
    </p>
    <p class="hint" style="margin-top:12px">v2.66 的骨架审查见
    <code>docs/DESIGN-v2.66-支系挂在哪才算对.md</code>（其中第 ① 条已被本版撤回）；
    本版见 <code>docs/DESIGN-v2.67-树的另一半.md</code>。</p>
  </details>

  <details>
    <summary>v2.66：拿第三张图（VP V 32005）审骨架——五个错，四个在支系上<span style="color:#b08a3e">（第 ① 条已被 v2.67 撤回）</span></summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      前两版都在补末端，这一版是<b>拿一张覆盖 Neotheropoda→Paraves 的整树去校准骨架</b>。
      结果发现：<b>节点本身大多没问题，错的是「谁挂在谁下面」</b>——而挂错父支不会让路线报错，
      引擎照样跑得通，只是每只身上多带或少带几格。这就是它一直没被发现的原因。
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin:14px 0 0;color:#3a352a">
      <thead>
        <tr style="text-align:left;color:#8a7f68;font-weight:500">
          <th style="padding:5px 8px;border-bottom:1px solid #e6dfcc;width:26px">#</th>
          <th style="padding:5px 8px;border-bottom:1px solid #e6dfcc">错在哪</th>
          <th style="padding:5px 8px;border-bottom:1px solid #e6dfcc">图 3 怎么画</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td style="padding:6px 8px;border-bottom:1px solid #f0ebdc;color:#a98025"><b>①</b></td>
          <td style="padding:6px 8px;border-bottom:1px solid #f0ebdc">
            <s><code>新猎龙类</code> 这一支<b>图上根本不存在</b>，而它把 <code>大盗龙类</code> 吞在里面</s>
            <br><b style="color:#a98025">v2.67 撤回：</b>读错了。Benson 等（2010）的原意是
            Megaraptora 就长在 Neovenatoridae <b>里面</b>——图上画得近，画的正是这件事</td>
          <td style="padding:6px 8px;border-bottom:1px solid #f0ebdc">
            <s>Neovenator 与 Allosaurus、Fukuiraptor 排在同一组；Megaraptora 是与它并列的另一组</s>
            <br>实际拓扑：Allosauroidea → Carcharodontosauria → 新猎龙科（含大盗龙类）+ 鲨齿龙科</td>
        </tr>
        <tr>
          <td style="padding:6px 8px;border-bottom:1px solid #f0ebdc;color:#a98025"><b>②</b></td>
          <td style="padding:6px 8px;border-bottom:1px solid #f0ebdc">
            两只末端挂错支：<code>西亚茨龙</code> 在「新猎龙类」、<code>福井盗龙</code> 在「大盗龙类」</td>
          <td style="padding:6px 8px;border-bottom:1px solid #f0ebdc">
            Siats 排在南方巨兽龙之后（Carcharodontosauria）；Fukuiraptor 紧挨 Neovenator（Allosauria）</td>
        </tr>
        <tr>
          <td style="padding:6px 8px;border-bottom:1px solid #f0ebdc;color:#a98025"><b>③</b></td>
          <td style="padding:6px 8px;border-bottom:1px solid #f0ebdc">
            <b>三个「物种」是支系名冒充的</b>：<code>棘龙类</code> / <code>基干虚骨龙类</code> /
            <code>手盗龙形类</code>。体重取的是整支平均值</td>
          <td style="padding:6px 8px;border-bottom:1px solid #f0ebdc">
            这三个都是<b>框</b>，不是末端。棘龙科有 4 个末端、虚骨龙类基部有 3 个、似鸟龙类有 2 个</td>
        </tr>
        <tr>
          <td style="padding:6px 8px;border-bottom:1px solid #f0ebdc;color:#a98025"><b>④</b></td>
          <td style="padding:6px 8px;border-bottom:1px solid #f0ebdc">
            <b>美颌龙科整支没有</b>，树上从 <code>虚骨龙类</code> 直接跳到 <code>手盗龙形类</code></td>
          <td style="padding:6px 8px;border-bottom:1px solid #f0ebdc">
            一个独立的框：侏罗猎龙 / 中华龙鸟 / 美颌龙，与手盗龙形类并列</td>
        </tr>
        <tr>
          <td style="padding:6px 8px;color:#a98025"><b>⑤</b></td>
          <td style="padding:6px 8px">
            <code>背脊</code> 被写进棘龙科的<b>定义集</b>，于是全科都被逼着长帆</td>
          <td style="padding:6px 8px">
            帆在科内不稳定：棘龙高帆、似鳄龙低脊、重爪龙与激龙只有神经棘略微增高</td>
        </tr>
      </tbody>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:14px">
      <b>①改起来最贵。</b>删掉一支 ≠ 删一行：<code>大盗龙类</code> 原来从 <code>新猎龙类</code> 白拿
      三个气腔格（<code>气囊扩张 / 长骨气腔化 / 骨盆气腔</code>），父支一改，这三格就得自己付。
      这正是「挂错父支」的真实代价——<b>两支共用一份历史</b>。改完之后气腔龙 85 EP、大盗龙 116 EP、
      南方猎龙 126 EP，三只体型不同、付的钱也不同了。
      顺带把大盗龙类的 <code>深切齿</code> 去掉：它们的牙小而细密，不是鲨齿龙的刀片。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>③是数据模型的错，不是分类学的。</b>把合系（node）写进 species 表，「物种」就会继承
      整支的平均体重——<code>棘龙类</code> 7000 kg 是四种动物平均出来的数，
      而真正的棘龙 7 t、似鳄龙 2.5 t、重爪龙 1.5 t、激龙 1 t，差 7 倍。
      拆开之后它们的路线才第一次分开：<b>同一条「长吻 + 半水生」，放大到不同尺寸就是四种动物</b>。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>⑤跟 v2.60 的原角鼻龙类是同一个错。</b>那一版把 <code>头冠</code> 写进定义集，
      结果被 <code>羽冠</code> 互斥卡住；这一版把 <code>背脊</code> 写进定义集，结果重爪龙与激龙
      买不到。规律是：<b>own 只放全支都有的，可选项用断言逐只点名</b>。
    </p>
    <p class="hint" style="margin-top:12px">
      <b>没动的地方：</b>92 个节点一个没改。回归脚本 21 条基准路线<b>逐字节一致</b>——
      因为这一版动的全是支系归属，不是节点本身。这既是「没误伤」的证据，
      也是「为什么这些错能活这么久」的解释。
    </p>
  </details>
  <details>
    <summary>v2.65：体型节点 16 格 → 10 格（一条链，多个入口）</summary>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin:14px 0 0">
      v2.60 为了让暴龙科「先变小、再重新长」，单独开了四格
      （<code>二次中型化</code> / <code>二次增重</code> / <code>二次巨兽化</code> / <code>二次超巨化</code>），
      与另一条增重链全程互斥。逻辑上跑得通，但玩家看到的是<b>同一根体型轴上写着两套名字</b>：
      1.5 吨有两条格、5 吨有两条格、8 吨有两条格——重量一模一样，只是「来路」不同。
      外加一处纯冗余：<code>修长巨型化</code> = <code>巨型化</code> + <code>加长颈</code> + <code>加长尾</code>。
    </p>
    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      错误的根子是<b>体重节点被要求回答两个问题</b>：「现在多重」是它的职责，
      「你是怎么变得这么重的」是入口（<code>prevOne</code>）的职责。
      后者被塞进节点之后，每条历史都得长出一整套自己的体重阶梯。本版把第二个问题还给入口：
    </p>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin:12px 0 0;
      color:#3a352a">
      <thead>
        <tr style="text-align:left;color:#8a7f68;font-weight:500">
          <th style="padding:5px 8px;border-bottom:1px solid #e6dfcc;width:78px">体重</th>
          <th style="padding:5px 8px;border-bottom:1px solid #e6dfcc;width:120px">节点</th>
          <th style="padding:5px 8px;border-bottom:1px solid #e6dfcc">入口（prevOne / prev）</th>
        </tr>
      </thead>
      <tbody>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">8 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc;color:#8a7f68">坚尾龙类（起点）</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc;color:#8a7f68">—</td></tr>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">40 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc"><code>壮硕化</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">—（另一支的起点）</td></tr>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">50 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc"><code>小型化 I</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">—（两支的共同起点）</td></tr>
        <tr style="background:#f7f3e8"><td style="padding:4px 8px;border-bottom:1px solid #e6dfcc">300 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #e6dfcc"><code>中型化</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #e6dfcc"><b>两个入口</b>：壮硕化 / 小型化 I</td></tr>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">500 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc"><code>半吨化</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">小型化 I + 长腿</td></tr>
        <tr style="background:#f7f3e8"><td style="padding:4px 8px;border-bottom:1px solid #e6dfcc">1500 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #e6dfcc"><code>大型化</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #e6dfcc"><b>两个入口</b>：中型化 / 半吨化</td></tr>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">5000 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc"><code>巨型化</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">大型化</td></tr>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">8000 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc"><code>超巨型化</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">巨型化</td></tr>
        <tr><td colspan="3" style="padding:8px 8px 4px;color:#8a7f68;font-size:11px">
            飞行支线（虚线，与上面六个大体型格全部互斥）——一格未动：</td></tr>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">3 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc"><code>小型化 II</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">小型化 I + 绒羽</td></tr>
        <tr><td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">0.84 kg</td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc"><code>小型化 III</code></td>
            <td style="padding:4px 8px;border-bottom:1px solid #f0ebdc">小型化 II</td></tr>
        <tr><td style="padding:4px 8px">15 kg</td>
            <td style="padding:4px 8px"><code>飞行大型化</code></td>
            <td style="padding:4px 8px">动力飞行 + 四足弹射 + 小型化 II</td></tr>
        <tr><td colspan="3" style="padding:8px 8px 4px;color:#8a7f68;font-size:11px">
            v2.67 又补了一格（3→40 kg 之间原来是空的）：</td></tr>
        <tr><td style="padding:4px 8px">20 kg</td>
            <td style="padding:4px 8px"><code>轻度小型化</code></td>
            <td style="padding:4px 8px">小型化 I　<span style="color:#8a7f68">
            —— 鸟形龙、速龙落在这里；与 <code>飞行大型化</code> 互斥</span></td></tr>
      </tbody>
    </table>
    <p style="font-size:12px;color:#4a4437;line-height:1.8;margin-top:10px">
      两条历史的骨头差异（中空骨、单向肺、绒羽、生长速度）<b>不靠重复节点表达</b>——
      那些东西不改变体重，只改变同样体重下的代价，所以写进共用节点的文案里。
      互斥表也顺带从手抄四十余对改成三条规则生成：① 分叉（<code>小型化 I ⟂ 壮硕化</code>）
      ② 同带两档（<code>中型化 ⟂ 半吨化</code>）③ 体重上限（飞行三格 ⟂ 六个大体型格）。
    </p>
    <ol style="margin-top:14px">
      <li><b><code>修长巨型化</code> 取消。</b>它本身就是 <code>巨型化</code> + <code>加长颈</code> +
          <code>加长尾</code> 三格，单独立一格等于把同一笔账记两遍。棘龙现在直接买这三格。</li>
      <li><b><code>二次中型化</code> 并进 <code>中型化</code>。</b>300 kg 与 200 kg 只差 1.5 倍，
          落在体重校验容差（0.45–2.2 倍）的重叠带里——它们本来就是同一档。
          <code>中型化</code> 现在两个入口：<code>壮硕化</code> / <code>小型化 I</code>。</li>
      <li><b><code>二次增重</code> 并进 <code>大型化</code>、<code>二次巨兽化</code> 并进 <code>巨型化</code>、
          <code>二次超巨化</code> 并进 <code>超巨型化</code>。</b>
          <code>大型化</code> 现在两个入口：<code>中型化</code> / <code>半吨化</code>。</li>
      <li><b><code>二次巨型化</code> 并进 <code>巨型化</code>。</b>镰刀龙改走
          <code>半吨化 → 大型化 → 巨型化</code>——手盗龙形类的巨体化第一次走通了自己那条历史。</li>
      <li><b><code>小型化 I</code> 不再是死路。</b>它的代价原来写着「从此与巨体型彻底无缘」，
          这在 v2.60 之后已经不成立。缩回去的真正代价不是「再也长不大」，而是
          <b>以后就算变大，骨架还是轻的那一套</b>——肉可以补，骨头里的历史补不回来。</li>
    </ol>
    <p style="font-size:12px;color:#4a4437;line-height:1.8">
      <b>没动的地方：</b>虚骨龙类 → 手盗龙形类 → 鸟翼类那条链，
      <code>小型化 II</code> / <code>小型化 III</code> / <code>飞行大型化</code> 的
      <code>prev</code> 与 <code>eff</code> 被做成<b>构建期冻结断言</b>——改一个字段构建即失败。
      这三格的 <code>excl</code> 确实变了，但只是把已合并的节点名换掉，另加严了
      <code>飞行大型化</code>（15 kg）与 <code>壮硕化</code>（40 kg）的互斥——
      那是 v2.60 留下的漏洞。回归脚本里 21 条基准路线有 <b>19 条逐字节一致</b>，
      剩下两条的变化都写在预期表里。
    </p>
    <p class="hint" style="margin-top:12px">v2.60 的六个错（其中第一个已被本版改写）见
    <code>docs/DESIGN-v2.60-坚尾龙类的另一半.md</code>；
    v2.59 的大盗龙类拆格见 <code>docs/DESIGN-v2.59-巨爪是形态压制是用法.md</code>；
    v2.58 的六个错见 <code>docs/DESIGN-v2.58-体型与取食解耦.md</code>。
    本版见 <code>docs/DESIGN-v2.65-一条体型链多个入口.md</code>。</p>
  </details>
</div>

<script>
const DATA = {json.dumps(DATA, ensure_ascii=False, separators=(',', ':'))};
const NODES = {NODE_JSON};
const NEW = new Set({json.dumps(NEW, ensure_ascii=False)});
const COLOR = {{'头部': '#8a5a2b', '躯干': '#4e6b45', '四肢': '#3f6478', '生存': '#2f7d72'}};
const BG = {{'头部': '#f6ede2', '躯干': '#eaf0e6', '四肢': '#e6eef3', '生存': '#e4f1ee'}};
const ORDER = ['头部', '躯干', '四肢', '生存'];
const esc = s => (s || '').replace(/[&<>]/g, c => ({{'&': '&amp;', '<': '&lt;', '>': '&gt;'}}[c]));
const fmt = k => k >= 1000 ? (k / 1000).toFixed(1) + ' t' : (k >= 1 ? (+k.toFixed(2)) + ' kg' : Math.round(k * 1000) + ' g');

function chip(id) {{
  const n = NODES[id] || {{}};
  const c = n.col || '生存';
  const ord = DATA[SEL].route.indexOf(id) + 1;
  return `<span class="chip ${{NEW.has(id) ? 'new' : ''}}" style="--c:${{COLOR[c]}};--bg:${{BG[c]}}"`
    + ` title="${{esc((n.gain || '').slice(0, 90))}}"><b class="ord">${{ord}}</b>${{esc(id)}}<i>${{n.cost}}</i></span>`;
}}

let SEL = null;
function render(name) {{
  SEL = name;
  const s = DATA[name];
  if (!s) return;
  const path = [];
  let cl = s.clade;
  while (cl) {{ path.unshift(cl); cl = (CLADE[cl] || {{}}).parent; }}
  const groups = ORDER.map(c => [c, s.route.filter(id => (NODES[id] || {{}}).col === c)]).filter(g => g[1].length);
  const ratio = s.mass / s.real;
  const el = document.getElementById('detail');
  el.innerHTML = `
    <div class="dhead">
      <h2>${{esc(s.name)}}</h2><span class="lat">${{esc(s.latin)}}</span>
      <span class="path">${{path.join(' › ')}}</span>
    </div>
    <div class="derived">归属（由节点推出）<b>${{esc(s.derived || '—')}}</b>${{s.derived && s.derived !== s.clade
      ? `　<span class="dim">${{esc(s.clade)}} 在节点表上没有独立特征，只能推到这一层</span>` : ''}}</div>
    <p class="note">${{esc(s.note)}}</p>
    <p class="hint">按列分组展示；<b>每格左上角的小数字就是它在整条路线里的点击次序</b>——
      列与列之间交替点击是正常的，前置只要求「它前面的那几格已经点过」。</p>
    ${{groups.map(([c, list]) => `
      <div class="grp"><h3>${{c}} · ${{list.length}} 格</h3>
        <div class="chips">${{list.map(chip).join('<span class="arrow">→</span>')}}</div></div>`).join('')}}
    <div class="dfoot">
      <span>节点 <b>${{s.route.length}}</b> 格 / <b>${{s.cost}}</b> EP</span>
      <span>树内体重 <b>${{fmt(s.mass)}}</b>　实测 <b>${{fmt(s.real)}}</b>　（×${{ratio.toFixed(1)}}）</span>
      <span>体型档 <b>${{(s.route.filter(x => NODES[x] && /mass=/.test(NODES[x].eff)).pop()) || '—'}}</b></span>
    </div>`;
}}
const CLADE = {json.dumps({k: {'parent': v['parent']} for k, v in TREE.items()}, ensure_ascii=False)};

document.querySelectorAll('.sp').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('.sp').forEach(x => x.classList.remove('on'));
  b.classList.add('on');
  render(b.dataset.s);
}}));
const first = document.querySelector('.sp[data-s="大盗龙"]') || document.querySelector('.sp');
if (first) {{ first.click(); }}
</script>
</body>
</html>
"""

open(D('theropod-routes.html'), 'w', encoding='utf-8').write(PAGE)
print('已写入 theropod-routes.html')
