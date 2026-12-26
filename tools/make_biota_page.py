# -*- coding: utf-8 -*-
"""把 v2.112 的生物群表画成 docs/biotas.html。

这一版没有新的气候图，因为气候没变。变的是「样本」：
从 21 条岩性记录换成 20 个化石生物群，于是暴露出来的第一件事是坐标。

两张图：
    A  每个生物群在 (时间, 古纬度) 上，实心点是 GPlates 的古纬度，
       短横线是模型块纬度，竖线就是两者的差；右半是各地体的中位差。
    B  反事实：把块纬度换成 GPlates 的纬度，看 AI 往哪边走。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import biotas as B
import ecosystem as E

COL = {'一致': '#3f6b4a', '矛盾': '#a8503f', '不判': '#8a8172',
       '缺块': '#c9a94e', '海相': '#5a7f92'}

CSS = """*{box-sizing:border-box}body{margin:0;background:#faf8f3;color:#2e2a24;
font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans SC","PingFang SC",sans-serif;
-webkit-font-smoothing:antialiased}
.wrap{max-width:940px;margin:0 auto;padding:64px 32px 96px}
h1{font-size:27px;font-weight:500;margin:0 0 12px;letter-spacing:-.01em}
.sub{font-size:15px;line-height:1.78;color:#6b6453;margin:0;max-width:690px}
.meta{font-size:13px;color:#a89e8c;margin-top:24px;padding-top:18px;border-top:1px solid #e8e1d2}
section{margin-top:68px}
h2{font-size:17px;font-weight:500;margin:0 0 8px;padding-left:12px;border-left:3px solid #3f6b4a}
.cap{font-size:13.5px;line-height:1.72;color:#6b6453;margin:0 0 18px;padding-left:15px;max-width:760px}
svg{width:100%;height:auto;display:block}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:10px}
th{text-align:right;font-weight:500;color:#8a8172;padding:8px 7px;border-bottom:1.5px solid #d8cfbc;white-space:nowrap}
th:first-child,td:first-child{text-align:left}
td{padding:7px;border-bottom:1px solid #eee7d8;text-align:right;white-space:nowrap}
td.n{text-align:left;color:#6b6453;white-space:normal}
tbody tr:hover{background:#f3efe4}
.legend{display:flex;flex-wrap:wrap;gap:13px;font-size:12.5px;color:#6b6453;margin:14px 0 0;padding-left:15px}
.legend span{display:flex;align-items:center;gap:6px}
.sw{width:11px;height:11px;display:inline-block;border-radius:2px}
.note{font-size:13px;line-height:1.75;color:#6b6453;margin:18px 0 0;padding:15px 18px;
background:#f3efe4;border-radius:8px;border-left:3px solid #d8cfbc}
.kpi{display:flex;gap:22px;margin:22px 0 0;padding-left:15px}
.kpi div{flex:1 1 0;font-size:12.5px;color:#8a8172;line-height:1.55;min-width:0}
.kpi b{display:block;font-size:21px;font-weight:500;color:#2e2a24;margin-bottom:2px}
code{font-size:12px;background:#f0ebdd;padding:1px 4px;border-radius:3px}"""


def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))


# ── 图 A：时间 × 古纬度，模型 vs GPlates ──────────────────────────────────
def fig_lat(rows):
    W, H = 940, 372
    x0, x1 = 70, 600
    y0, y1 = 44, 300
    o = ['<svg viewBox="0 0 %d %d" role="img">' % (W, H),
         '<title>生物群的古纬度：模型块纬度 vs GPlates</title>',
         '<rect width="%d" height="%d" fill="#faf8f3"/>' % (W, H)]

    def xx(ma):
        return x0 + (234 - ma) / (234 - 66.0) * (x1 - x0)

    def yy(lat):
        return y1 - (lat + 90) / 180.0 * (y1 - y0)

    # 纬线
    for lat in (-60, -30, 0, 30, 60):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e8e1d2" '
                 'stroke-width="1"/>' % (x0, yy(lat), x1, yy(lat)))
        o.append('<text x="%d" y="%.1f" font-size="10" fill="#b0a692" '
                 'text-anchor="end">%+d°</text>' % (x0 - 8, yy(lat) + 3.5, lat))
    o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#cfc5ae" '
             'stroke-width="1.2"/>' % (x0, yy(0), x1, yy(0)))
    # 时间轴
    for ma in (228, 201, 168, 135, 100, 66):
        o.append('<text x="%.1f" y="%d" font-size="10" fill="#b0a692" '
                 'text-anchor="middle">%d</text>' % (xx(ma), y1 + 18, ma))
    o.append('<text x="%.1f" y="%d" font-size="10.5" fill="#8a8172" '
             'text-anchor="middle">Ma</text>' % ((x0 + x1) / 2, y1 + 36))
    o.append('<text x="%d" y="%d" font-size="10.5" fill="#8a8172">古纬度</text>'
             % (x0 - 8, y0 - 14))
    for lat in (90, -90):
        o.append('<text x="%d" y="%.1f" font-size="9.5" fill="#b0a692" '
                 'text-anchor="end">%+d°</text>' % (x0 - 8, yy(lat) + 3.5, lat))

    for r in rows:
        if r['probe'] is None or r['palat'] is None:
            continue
        c = COL.get(r['judge'], '#8a8172')
        x = xx(r['mid'])
        yp, ym = yy(r['palat']), yy(r['probe']['lat'])
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" '
                 'stroke-width="1.6" opacity=".55"/>' % (x, yp, x, ym, c))
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" '
                 'stroke-width="2.4"/>' % (x - 5, ym, x + 5, ym, c))
        o.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s"><title>%s：'
                 'GPlates %.1f°，模型 %.1f°，差 %+.1f°</title></circle>'
                 % (x, yp, c, esc(r['name']), r['palat'], r['probe']['lat'],
                    r['palat'] - r['probe']['lat']))
        # 只给差 ≥8° 或关键的那几条标名字
        d = r['palat'] - r['probe']['lat']
        if r['key'] in ('zhenghe', 'kemkem', 'tendaguru', 'ischigualasto',
                        'dinosaurpark'):
            right = x < 500
            o.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="%s" '
                     'text-anchor="%s">%s</text>'
                     % (x + (6 if right else -6), yp + 3, c,
                        'start' if right else 'end', r['name'][:6]))

    # 右半：按地体的中位差
    bx, bw = 700, 150
    o.append('<text x="%d" y="%d" font-size="11" fill="#6b6453">'
             '按地体的中位差（GPlates − 模型）</text>' % (bx, y0 - 12))
    by = {}
    for r in rows:
        if r['probe'] is None or r['palat'] is None:
            continue
        by.setdefault(r['tid'], []).append(r['palat'] - r['probe']['lat'])
    items = sorted(by.items(), key=lambda kv: -abs(sorted(kv[1])[len(kv[1]) // 2]))
    cx = bx + bw * 0.55
    for k, (tid, v) in enumerate(items):
        v = sorted(v)
        med = v[len(v) // 2]
        yy0 = y0 + 12 + k * 33
        w = med / 30.0 * (bw * 0.45)
        c = '#a8503f' if abs(med) >= 8 else '#3f6b4a'
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#e8e1d2" '
                 'stroke-width="1"/>' % (cx, yy0, cx, yy0 + 22))
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="14" fill="%s" '
                 'opacity=".8"/>' % (min(cx, cx + w), yy0 + 4, abs(w), c))
        o.append('<text x="%d" y="%.1f" font-size="10" fill="#6b6453" '
                 'text-anchor="end">%s</text>' % (bx, yy0 + 15, B.REGION.get(tid, tid)))
        if w >= 0:
            o.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s">%+.1f°</text>'
                     % (cx + w + 5, yy0 + 15, c, med))
        else:
            o.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" '
                     'text-anchor="end">%+.1f°</text>'
                     % (cx + w - 5, yy0 + 15, c, med))
    o.append('</svg>')
    return ''.join(o)


# ── 图 B：反事实，换纬度之后 AI 怎么走 ───────────────────────────────────
def fig_cf(rows):
    pairs = []
    for r in rows:
        if r['probe'] is None or r['palat'] is None or r['judge'] in ('海相', '缺块'):
            continue
        alt = B.probe(r['tid'], r['bid'], r['si'], lat=r['palat'])
        pairs.append((r, alt))
    n = len(pairs)
    W = 940
    RH = 21
    y0 = 46
    H = y0 + n * RH + 42
    x0, x1 = 150, 610
    o = ['<svg viewBox="0 0 %d %d" role="img">' % (W, H),
         '<title>反事实：换成 GPlates 纬度后的 AI</title>',
         '<rect width="%d" height="%d" fill="#faf8f3"/>' % (W, H)]

    def xx(ai):
        return x0 + min(ai, 2.4) / 2.4 * (x1 - x0)

    for t in (0, 0.5, 1.0, 1.5, 2.0):
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#e8e1d2"/>'
                 % (xx(t), y0 - 16, xx(t), y0 + n * RH))
        o.append('<text x="%.1f" y="%d" font-size="9.5" fill="#b0a692" '
                 'text-anchor="middle">%.1f</text>' % (xx(t), y0 - 22, t))
    # 判据线
    for t, lab in ((0.45, '干'), (0.75, '湿')):
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#c9a94e" '
                 'stroke-width="1" stroke-dasharray="3,3"/>'
                 % (xx(t), y0 - 16, xx(t), y0 + n * RH))
        o.append('<text x="%.1f" y="%d" font-size="9" fill="#c9a94e" '
                 'text-anchor="middle">%s</text>' % (xx(t), y0 - 24, lab))
    for k, (r, alt) in enumerate(pairs):
        y = y0 + k * RH + RH / 2
        a0, a1 = r['probe']['ai'], alt['ai']
        lb = B.lit_bin(r['wet'])
        b0 = B.model_bin(a0)
        j0 = '一致' if b0 == lb else ('不判' if b0 == 'M' else '矛盾')
        b1 = B.model_bin(a1)
        j1 = '一致' if b1 == lb else ('不判' if b1 == 'M' else '矛盾')
        moved = (j0 != j1)
        o.append('<text x="%d" y="%.1f" font-size="10.5" fill="#6b6453" '
                 'text-anchor="end">%s</text>' % (x0 - 12, y + 3.5, r['name'][:7]))
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" '
                 'stroke-width="%d"/>'
                 % (xx(a0), y, xx(a1), y,
                    '#a8503f' if moved else '#cfc5ae', 2.2 if moved else 1.4))
        o.append('<circle cx="%.1f" cy="%.1f" r="3.6" fill="#faf8f3" stroke="%s" '
                 'stroke-width="1.6"><title>%s：原纬 %.2f</title></circle>'
                 % (xx(a0), y, '#8a8172', esc(r['name']), a0))
        o.append('<circle cx="%.1f" cy="%.1f" r="3.6" fill="%s"><title>%s：'
                 'GPlates 纬 %.2f</title></circle>'
                 % (xx(a1), y, '#a8503f' if moved else '#3f6b4a', esc(r['name']), a1))
        if moved:
            o.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="#a8503f">'
                     '改判 %s→%s</text>'
                     % (max(xx(a0), xx(a1)) + 10, y - 5, j0, j1))
    o.append('</svg>')
    return ''.join(o)


def table_rows(rows):
    o = []
    for r in rows:
        pr = r['probe'] or {}
        pal = '—' if r['palat'] is None else '%.1f' % r['palat']
        o.append('<tr><td>%s</td><td class="n">%s</td><td>%.1f</td><td>%d</td>'
                 '<td>%.1f</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>'
                 '<td class="n">%s</td><td>%s</td></tr>'
                 % (esc(r['name']), esc(r['site']), r['mid'],
                    E.SLICES[r['si']].ma, r['dt'], esc(r['bid'] or '—'),
                    pal, ('%.0f' % pr['P']) if pr else '—',
                    ('%.2f' % pr['ai']) if pr else '—',
                    esc(pr.get('biome', '—')) if pr else '—',
                    '<span style="color:%s">%s</span>'
                    % (COL.get(r['judge'], '#8a8172'), r['judge'])))
    return ''.join(o)


def main():
    rows = B.evaluate()
    n_ok = len([r for r in rows if r['judge'] == '一致' and not r['overlap']])
    n_bad = len([r for r in rows if r['judge'] == '矛盾' and not r['overlap']])
    n_mid = len([r for r in rows if r['judge'] == '不判' and not r['overlap']])
    by = {}
    for r in rows:
        if r['probe'] is None or r['palat'] is None:
            continue
        by.setdefault(r['tid'], []).append(r['palat'] - r['probe']['lat'])
    africa = sorted(by['gond_c'])[len(by['gond_c']) // 2]

    html = ['<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width,initial-scale=1">',
            '<title>中生代生物群 · v2.112</title><style>%s</style></head><body>'
            '<div class="wrap">' % CSS,
            '<h1>把生物群钉到时间与地点上</h1>',
            '<p class="sub">20 个化石生物群，每个给三套坐标：现代经纬度、GPlates 重建的'
            '古经纬度、模型里的块。时间上不取最近片，而是给出前后两片的权重。'
            '这一层不加任何动物量——它只回答「某年某地有一群什么」，'
            '以及「模型给的气候和这群东西对得上吗」。</p>',
            '<div class="meta">v2.122 · 20 个生物群（16 条可判）· 一致 %d / 矛盾 %d / 不判 %d · '
            '古坐标来自 GPlates PALEOMAP（v2.119 起，与底图同一套）· 表见 tools/biotas.py，'
            '页面见 tools/make_biota_page.py</div>'
            % (n_ok, n_bad, n_mid),

            '<div class="kpi">',
            '<div><b>20</b>个生物群<br>从政和到地狱溪，跨 167 Myr</div>',
            '<div><b>62.5%</b>对得上<br>16 条独立里 10 对、1 错、5 条不下结论；岩性记录是 87.5%</div>',
            '<div><b>1</b>条矛盾（本地异常）<br>索伦霍芬是礁后潟湖，hinterland 的干旱不等于区域气候</div>',
            '<div><b>10.0</b>Myr 最大取片误差<br>奥特韦群 110 Ma 取 120 片</div>',
            '</div>',

            '<div class="note">接上生物群之前，这套模型<b>一条生物群都没有</b>。'
            '21 条记录全是岩性：煤、蒸发岩、风成砂岩、钙质层、红层。'
            '判据是「这层沉积物只能在这种气候下形成」，不是「这里活着什么」。<br>'
            '换成生物群之后，第一件出事的不是气候，是<b>坐标</b>：'
            '在 21 条记录密的地方（北美 +2.9°、南美 +0.8°）两套纬度对得上；'
            '在一条记录都没有的地方（非洲 <b>+27.5°</b>、华南 +14.8°、欧洲 −8.1°）'
            '差得很远。第三件是命中率：从 92.5% 掉到 46%。<br>'
            '<b>v2.113 补了六块地，命中率回到 56%</b>（16 条里 9 对），'
            '而那三条「落不了格」的记录补上以后<b>全对</b>——'
            '坐实了「缺的不是参数是地体」这个诊断。<br>'
            '<b>v2.114 又把非洲切成七块、南美拆了一刀</b>，命中率到 <b>62.5%</b>'
            '（16 条里 10 对、2 错、4 不判）。用户点名的五条矛盾里，'
            '两条变成一致（伊斯基瓜拉斯托、圣玛丽亚）、一条从「261 mm 荒漠」'
            '变成「1 076 mm 但没算出干季」（坦达古鲁，判不判）、两条还在（禄丰、索伦霍芬）。<br>'
            '<b>v2.115 补了副热带下沉</b>，命中率到 <b>68.8%</b>（16 条里 11 对、1 错、4 不判）。'
            '禄丰变一致、坦达古鲁变一致，<b>只剩索伦霍芬一条矛盾</b>——'
            '它和政和同纬度、同片海，模型没有「东岸 vs 西岸」这一维能分开它们。</div>',

            '<section><h2>一、三套坐标，角色不同</h2>',
            '<p class="cap">同一件事在三个坐标系里，不能互相替代。</p>',
            '<table><thead><tr><th>列</th><th>是什么</th><th>谁给的</th><th>用在哪</th>'
            '</tr></thead><tbody>',
            '<tr><td>lat / lon</td><td class="n">现代经纬度（化石点）</td>'
            '<td class="n">文献、地图</td><td class="n">GPlates 的输入；游戏里的「地点」</td></tr>',
            '<tr><td>palat / palon</td><td class="n">古经纬度</td>'
            '<td class="n">GPlates Web Service</td><td class="n">图上的位置、跨模型比对</td></tr>',
            '<tr><td>terrane / block</td><td class="n">地体 + 块</td>'
            '<td class="n">本模型</td><td class="n">查气候的键（格是「块 × 切片」）</td></tr>',
            '</tbody></table>',
            '<div class="note"><b>块纬度不是古纬度。</b>块纬度按 21 条记录标定过，'
            '已经吸收了雨影、海陆分布、双锚点外推；拿它当观测值去和文献比，是自己跟自己比。'
            '反过来也不行：<b>GPlates 的纬度不能直接喂给气候式子</b>，'
            '因为式子的输入是块纬度，换掉它等于换掉整套标定。所以两列并列，不互相替换。</div>',
            '</section>',

            '<section><h2>二、古纬度：差在哪儿</h2>',
            '<p class="cap">每个生物群一条竖线：实心点是 GPlates 重建的古纬度，'
            '短横线是模型块纬度，竖线的长度就是两者的差。颜色是气候判词。'
            '右半是按地体的中位差。</p>',
            fig_lat(rows),
            '<div class="legend">',
            *['<span><i class="sw" style="background:%s"></i>%s</span>' % (c, k)
              for k, c in (('一致', COL['一致']), ('矛盾', COL['矛盾']),
                           ('不判', COL['不判']), ('缺块', COL['缺块']),
                           ('海相', COL['海相']))],
            '</div>',
            '<div class="note">非洲那块最长：<b>凯姆凯姆</b>（摩洛哥，100 Ma）'
            '模型给 −6.8°，GPlates 给 +20.7°，差 27.5°——真实的凯姆凯姆在副热带干旱带，'
            '模型把它放到赤道附近去了。<b>坦达古鲁</b>（152 Ma）同理：−14.0° 对 −34.9°。<br>'
            '往上追一层，错在锚点不在插值：<code>congo</code> 表里写 −24/−16，'
            'GPlates 同一参考点给 −37.2/−25.8；<code>wafr</code> 写 −18/−13，'
            'GPlates 给 −8.1/+4.2。两块在表里只差 6°，实际应差 29°。<br>'
            '为什么 92.5% 没抓到：<code>gond_c</code> 上唯一的记录是安哥拉 Loeme 盐'
            '（120 Ma，−12°），而盐在 10–30° 都能成，判不出来。</div>',
            '</section>',

            '<section><h2>三、20 个生物群，逐条</h2>',
            '<p class="cap">「取片」是实际用的切片，「Δt」是取片误差。'
            '判词只有三种：一致、矛盾、不判（模型 AI 落在 0.45–0.75 的中间态，'
            '不下结论）。奥特韦群用<b>极地判据</b>（−70° 有恐龙与常绿植物、无冰筏碎屑'
            '→ 模型必须给森林），不是湿度判据。与 21 条岩性记录同层位的三条标「重账」，'
            '不计入命中率。</p>',
            '<table><thead><tr><th>生物群</th><th>地点</th><th>Ma</th><th>取片</th>'
            '<th>Δt</th><th>块</th><th>古纬</th><th>P</th><th>AI</th><th>模型立地</th>'
            '<th>判</th></tr></thead><tbody>', table_rows(rows), '</tbody></table>',
            '</section>',

            '<section><h2>四、矛盾是坐标的锅还是气候式子的锅</h2>',
            '<p class="cap">把块纬度换成 GPlates 的纬度、别的都不动，看判词会不会翻。'
            '空心点是原纬度，实心点是换纬之后；红线是改判的那两条。</p>',
            fig_cf(rows),
            '<div class="note"><b>16 条里只有 2 条翻</b>（自贡、凯姆凯姆），14 条不改判。'
            '所以：坐标错了 2 条，剩下的 5 条矛盾不是坐标的锅。<br>'
            '再往下看方向：模型在「半干旱 + 强干季」这一档<b>系统性偏湿</b>'
            '（伊斯基瓜拉斯托、圣玛丽亚、禄丰都判成 1000–1800 mm），'
            '在「季节性湿润」这一档<b>偏干</b>（坦达古鲁只给 524 mm）。'
            '两个方向相反的偏差，不是一个旋钮能修的。</div>',
            '</section>',

            '<section><h2>四·五、判据：两边都改成三档，加了「干季」这一维</h2>',
            '<p class="cap">v2.114 改了判据。改法不是放松阈值，是补上缺的那一维——'
            '原来是「年降水量 / 年蒸散」一个数，现在是「年量 × 干季」两个。</p>',
            '<div class="note"><b>旧判据的漏是很具体的。</b>它对「800 mm 集中在 3 个月」'
            '与「800 mm 全年均匀」给同一个 AI。而文献里「半干旱」这个判读，'
            '是从<b>钙质层、红层、蒸发岩夹层</b>来的——那些是<b>干季</b>的指标，'
            '不是年水量的指标。只用 AI 判，等于把文献判读里的一半信息扔掉。'
            '<br>所以两边都改成三档，同一套：<br>'
            '· 模型：<code>D</code> = AI &lt; 0.65 或旱月 ≥ 4；<code>W</code> = AI ≥ 0.75 且旱月 ≤ 2；'
            '其余 <code>M</code><br>'
            '· 文献：<code>swamp</code>（湖沼/煤）= W；<code>fluvial</code>（河泛平原、有旱季）= M；'
            '<code>redbed</code> / <code>erg</code> = D<br>'
            '同档判一致，跨两档判矛盾，一方是 M 判不下结论。<br>'
            '<b>为什么「河泛平原」不再是「湿」</b>：煤是全年积水，河泛平原有明显干季，'
            '这两件事在干季上是相反的。合并的后果是自贡（模型 0.60、4 个旱月，'
            '正是「半湿有干季」）被判成矛盾——那不是模型的错。<br>'
            '<b>代价要说清楚</b>：判据变细以后，「不判」从 2 条涨到 4 条'
            '（自贡、准噶尔、耐梅盖特、坦达古鲁）。这不是模型变差，是判据更保守。</div>',
            '<section><h2>五·五、为什么 92.5% 和 62.5% 差这么多</h2>',
            '<p class="cap">数一下 21 条记录落在哪儿。</p>',
            '<table><thead><tr><th>记录类型</th><th>条数</th><th>性质</th>'
            '</tr></thead><tbody>',
            '<tr><td>煤</td><td>10</td><td class="n">端元（湿）</td></tr>',
            '<tr><td>蒸发岩</td><td>3</td><td class="n">端元（干）</td></tr>',
            '<tr><td>风成砂岩</td><td>2</td><td class="n">端元（干）</td></tr>',
            '<tr><td>冰筏 / glendonite</td><td>1</td><td class="n">端元（冷）</td></tr>',
            '<tr><td>红层</td><td>2</td><td class="n">中间偏干</td></tr>',
            '<tr><td>钙质层</td><td>2</td><td class="n">中间偏干</td></tr>',
            '<tr><td>森林</td><td>2</td><td class="n">中间</td></tr>',
            '</tbody></table>',
            '<div class="note"><b>16 / 21 是端元</b>（22 个标签摊在 21 条记录上，'
            'Chinle 同时算红层与钙质层）。模型的三个判据参数'
            '（<code>aiCoal</code> 0.9、<code>aiSalt</code> 0.45、<code>aiErg</code> 0.4）'
            '全是端元阈值。所以那一串 92.5% 主要证明的是「湿的地方够湿、干的地方够干」，'
            '没有证明中间态分得开。<br>生物群把样本推进了中间态，于是掉到 46%，'
            '补地体之后回到 56%。'
            '<b>这不是模型变差了，是尺子变长了。</b></div>',
            '</section>',

            '<section><h2>六、那三块地补上了</h2>',
            '<p class="cap">v2.112 说「20 条里 3 条落不了格，因为 11 个地体 31 个块的表里'
            '没有它们」。v2.113 把地体扩到 17 个、块扩到 45 个，三条全部接上，而且全对。</p>',
            '<table><thead><tr><th>生物群</th><th>补的地体</th><th>补上以后</th>'
            '</tr></thead><tbody>',
            '<tr><td>准噶尔西山窑（167 Ma）</td><td class="n">准噶尔 jung（0.6 Mkm²，2 块）</td>'
            '<td class="n">52.2° / 707 mm / AI 0.76 → <b>一致</b></td></tr>',
            '<tr><td>缅甸琥珀（99 Ma）</td><td class="n">西缅 sibu（0.9 Mkm²，2 块）</td>'
            '<td class="n">20.1° / 1 299 mm / AI 0.77 → <b>一致</b></td></tr>',
            '<tr><td>耐梅盖特（71 Ma）</td><td class="n">蒙古–阿穆尔 amur（2.6 Mkm²，3 块）</td>'
            '<td class="n">44.6° / 754 mm / AI 0.82 → <b>一致</b></td></tr>',
            '</tbody></table>',
            '<div class="note">这三条是「缺地」诊断的直接检验：如果问题是参数，'
            '补地不会让它们变对；如果问题是地体，补上就对了，不需要动任何气候参数。'
            '结果是后者。<b>顺带补的日本与印支</b>目前没有对应的记录，'
            '它们的作用是把东亚的海岸线补完整（日本 0.35 Mkm²、印支 1.8 Mkm²）。</div>',
            '</section>',

            '<section><h2>七、这一版没做的</h2>',
            '<div class="note">'
            '<b>1. 非洲还是 3 块，块内纬度差 11–13°。</b>v2.113 重锚以后，GPlates 给 120 Ma '
            '的撒哈拉 +6.7°、刚果 −22.7°，中间差 29°——而安哥拉 Loeme 盐盆（−12°）正好落在'
            '中间，现在只能挂刚果块，差 10.7°。非洲是最大的地体，也是分辨率最短的一块。<br>'
            '<b>1b. 五条矛盾一条都没动。</b>反事实已经把责任分清了：换 GPlates 纬度只改判 2 条，'
            '剩下的是气候式子的锅，而且方向相反——半干旱档偏湿、季节性湿润档偏干。<br>'
            '<b>2. 没接 GCM。</b>GPlates 只给坐标，不给气候。<br>'
            '<b>3. 有 3–4 条的「文献环境」是二手判读</b>（禄丰、坦达古鲁、圣玛丽亚），'
            '标 B 级。判成矛盾时只能算「待查」，不能算「模型错」。<br>'
            '<b>4. 只有 20 条。</b>中国境内能列到 40 条以上，但每条都要对层位、对年代、'
            '对沉积相，这一版先立骨架。<br>'
            '<b>5. 六块新地体的轨迹全是手工。</b>它们是增生地体，GPlates 给的是欧亚的纬度'
            '（给西缅 228 Ma −0.5°，而 Sibumasu 那时在冈瓦纳北缘）。手工轨迹误差按 ±8–10° 算，'
            '是这套表里精度最低的一批。</div>',
            '</section>',
            '</div></body></html>']

    out = os.path.join(os.path.dirname(HERE), 'docs', 'biotas.html')
    open(out, 'w', encoding='utf-8').write(''.join(html))
    print('已写入 %s（%d 字节）' % (out, os.path.getsize(out)))


if __name__ == '__main__':
    main()
