# -*- coding: utf-8 -*-
"""把 docs/文案-界面提示清单.md 的 107 条界面文案导成可手改的 xlsx。

用法：python tools/export_ui_text.py
产物：docs/文案-界面提示清单.xlsx（3 页：文案清单 / 说明 / 分组统计）

改完的 xlsx 交回后，按「位置」列的文件:行去改；新字若不在字体子集里，
check_font_coverage.py 会报，需要重烘一次字体。
"""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

EN = ' \u2002 '          # 原文里那个间隔：普通空格 + U+2002 + 普通空格

# (编号, 分组, 位置, 元素/键, 何时出现, 当前原文, 备注)
ROWS = [
    # ── 一、暂停横幅 ── v2026.386 整组删除：暂停牌 #pausetag 与 PAUSE_LABEL 文案表已删，
    #    暂停只由中菱形的暂停图标提示（无文字）。编号 1–9 空缺。 ──

    # ── 二、下一步提示 ─────────────────────────────────────────
    (10, '下一步提示', 'game.js:5520', 'hintText() 分支 1', "phase==='pick'（开局选地）",
     '点击高亮的陆地，落下第一群。', ''),
    (11, '下一步提示', 'game.js:5520', 'hintText() 分支 2', '危机期',
     '危机中，EP 节点<b>半价</b>（含体型档）。', '<b> 是标签，改字别删'),
    (12, '下一步提示', 'game.js:5520', 'hintText() 分支 3', '一个区都没了',
     '你没有区了。', ''),
    (13, '下一步提示', 'game.js:5520', 'hintText() 分支 4', '有可达邻区',
     '点<b>虚线邻区</b>扩张（下一块 N EP，越铺越贵）。点自己的区看情况。', '<b> 是标签'),
    (14, '下一步提示', 'game.js:5520', 'hintText() 分支 5', '没有可达邻区',
     '没有可达邻区了——需要更大的体型才能走得更远。', ''),
    (15, '下一步提示', 'game.js:8831', 'beginPick()', '开局时覆盖 #10',
     '地图上<b>金色闪烁</b>的三块可以落脚。别处不行——20 kg 走不过去，或者那里没有你的位置。',
     '20 kg 是硬编码数字'),
    (16, '下一步提示', 'game.js:8837', '#pickhint 居中浮层', '开局',
     '点一块金色陆地' + '\u2002\u2002' + '其余不可落脚', '两个 U+2002，不是空格'),

    # ── 三、顶栏按钮 ───────────────────────────────────────────
    (17, '顶栏按钮', 'index.html:1269', '事件按钮', 'title + 按钮文本',
     'title：事件时间线 ／ 文本：◈ 事件', ''),
    (18, '顶栏按钮', 'index.html:1270', '暂停键', 'title + 按钮文本',
     'title：暂停时间（空格） ／ 文本：❚❚', 'title 会被 JS 覆写，见 #17a'),
    (19, '顶栏按钮', 'index.html:1272', '倍速 4×', 'title', '4 倍速', ''),
    (20, '顶栏按钮', 'index.html:1273', '倍速 2×', 'title', '2 倍速', ''),
    (21, '顶栏按钮', 'index.html:1274', '倍速 1×', 'title', '1 倍速（默认）', ''),
    (22, '顶栏按钮', 'index.html:1275', '倍速 0.5×', 'title', '0.5 倍速（慢放）', ''),
    (23, '顶栏按钮', 'index.html:1284', '音乐键', 'title + 按钮文本',
     'title：音乐与音量 ／ 文本：音乐', ''),
    (24, '顶栏按钮', 'index.html:1290', '右栏标题', '常显', '疆域', ''),
    (25, '顶栏按钮', 'index.html:1291', '右栏标题', '常显（title 是长解释）',
     '生态位', 'title：生态位五轴，0–1：越高越适应。与物种库里的每个物种用同一把尺子量——'
     '你的位置和它的位置相减，差得越多越不抢同一份资源。'),
    (26, '顶栏按钮', 'index.html:1292', '右栏标题', '常显（初值）',
     '下一步', '初值：选择一块陆地作为繁育地。'),

    # ── 四、底栏与进化面板 ─────────────────────────────────────
    (27, '底栏与面板', 'index.html:1320', '按钮', '常显', '进化', ''),
    (28, '底栏与面板', 'index.html:1323', '类别', '常显', '种群', ''),
    (29, '底栏与面板', 'index.html:1326', '类别', '常显', '演化点', ''),
    (30, '底栏与面板', 'index.html:1329', '类别', '文化累积后出现', '文明', ''),
    (31, '底栏与面板', 'index.html:1356', '面板标题', '打开进化序列', '进化序列', ''),
    (32, '底栏与面板', 'index.html:1360-1365', '页签 ×6', '打开进化序列',
     '物种概览 ／ 头部进化 ／ 躯干进化 ／ 四肢进化 ／ 生存进化 ／ 文明进化',
     '六个页签名，用 ／ 分隔'),
    (33, '底栏与面板', 'index.html:1367', '关闭键', 'title', '关闭（Esc）', ''),
    (34, '底栏与面板', 'index.html:1369', '拖动条', 'title', '左右拖动', ''),
    (35, '底栏与面板', 'index.html:1373', '页脚', '打开进化序列',
     'EP 0 / 已用 0', "JS 覆写成 EP N / 已用 M（game.js:5866）"),
    (36, '底栏与面板', 'index.html:1374', '体型标签', '打开进化序列',
     '轻度小型化', 'JS 覆写成当前档名'),
    (37, '底栏与面板', 'index.html:1376', '按钮', '打开进化序列', '返回地图', ''),

    # ── 五、音频面板 ───────────────────────────────────────────
    (38, '音频面板', 'index.html:1297', '标题', '打开音频面板', '音频' + EN + 'AUDIO', 'AUDIO 是固定词'),
    (39, '音频面板', 'index.html:1298', '关闭键', 'title', '关闭（Esc）', ''),
    (40, '音频面板', 'index.html:1304', '曲目序号', '打开音频面板',
     '01 / 01' + EN + '原声', '原声 是固定词'),
    (41, '音频面板', 'index.html:1307', '进度条', 'title', '点击跳转', ''),
    (42, '音频面板', 'index.html:1310', '上一首', 'title', '上一首', ''),
    (43, '音频面板', 'index.html:1311', '播放 / 暂停', 'title', '播放 / 暂停', ''),
    (44, '音频面板', 'index.html:1312', '下一首', 'title', '下一首', ''),
    (45, '音频面板', 'index.html:1313', '播放模式', '按钮文本 + title',
     '文本：顺序循环 ／ title：播放模式：顺序循环 / 随机播放', ''),
    (46, '音频面板', 'index.html:1315', '音乐开关', 'title + 标签',
     'title：音乐开 / 关 ／ 标签：音乐', ''),
    (47, '音频面板', 'index.html:1316', '音效开关', 'title + 标签',
     'title：音效开 / 关 ／ 标签：音效', ''),

    # ── 六、生态面板 ───────────────────────────────────────────
    (48, '生态面板', 'game.js:7677', '标题', '打开生态位面板',
     '区号' + EN + '群系名', '例：R04　热带雨林'),
    (49, '生态面板', 'game.js:7678', '副标题', '打开生态位面板',
     '150.0 Ma' + EN + '侏罗纪' + EN + '晚侏罗', '末尾再接 你的区 / 未占领'),

    # ── 七、节点卡小节标题 ─────────────────────────────────────
    (50, '节点卡小节', 'game.js:6565', '小节标题', '打开节点卡', '数值', ''),
    (51, '节点卡小节', 'game.js:6603', '小节标题', '打开节点卡', '生态位', ''),
    (52, '节点卡小节', 'game.js:6612', '小节标题', '打开节点卡', '得到什么', ''),
    (53, '节点卡小节', 'game.js:6615', '小节标题', '打开节点卡', '形态与用法', ''),
    (54, '节点卡小节', 'game.js:6620', '小节标题', '打开节点卡', '形态变体', ''),
    (55, '节点卡小节', 'game.js:6627', '小节标题', '打开节点卡', '代价 / 取舍', ''),
    (56, '节点卡小节', 'game.js:6631', '小节标题', '打开节点卡', '不可逆', ''),
    (57, '节点卡小节', 'game.js:6636', '小节标题', '打开节点卡', '常见误解', ''),
    (58, '节点卡小节', 'game.js:6638', '小节标题', '打开节点卡', '证据', ''),
    (59, '节点卡小节', 'game.js:6643', '小节标题', '打开节点卡', '跨档预演', ''),
    (60, '节点卡小节', 'game.js:6650', '小节标题', '打开节点卡', '前置', ''),
    (61, '节点卡小节', 'game.js:6651', '小节标题', '打开节点卡', '前置（任一）', ''),
    (62, '节点卡小节', 'game.js:6659', '小节标题', '打开节点卡', '同系列（换一档）', ''),
    (63, '节点卡小节', 'game.js:6664', '小节标题', '打开节点卡', '体型梯子', ''),
    (64, '节点卡小节', 'game.js:6667', '小节标题', '打开节点卡', '互斥', ''),
    (65, '节点卡小节', 'game.js:6671', '小节标题', '打开节点卡', '起点体型', ''),

    # ── 八、右下角快讯 toast ───────────────────────────────────
    (66, '快讯 toast', 'game.js:3453', '竞争排斥', '挤出竞争者',
     '竞争排斥：<b>X</b> 在 R04 被你挤到当地灭绝。<small>它在竞争中失败。</small>',
     'X = 物种名、R04 = 区号，均为变量'),
    (67, '快讯 toast', 'game.js:3776', '内部错误', '异常', '内部错误：<b>错误信息</b>', ''),
    (68, '快讯 toast', 'game.js:3973', '种群稀疏', '存量过低',
     '<b>R04</b> 的种群过于稀疏。<small>…</small>', '<small> 里是补充说明'),
    (69, '快讯 toast', 'game.js:4609', '事件在别处', '事件落在非己方区',
     '<b>事件名</b> 发生在别处。<small>没有发生在你的栖息地上，对你没有直接影响。</small>', ''),
    (70, '快讯 toast', 'game.js:4837', '事件开始', '灾害 / 事件开场',
     '<b>事件名</b> 开始了。<small>事件说明</small>', ''),
    (71, '快讯 toast', 'game.js:4940', '放弃区', '主动撤出',
     '放弃了 <b>R04</b>。<small>剩下的区各多了 25% 个体。</small>', '25% 是硬编码'),
    (72, '快讯 toast', 'game.js:4966', '陨石偏了', '行星防御成功',
     '<b>那颗陨石偏了。</b><small>它撞击的威力也减小了。</small>', '<b> 里是整句'),
    (73, '快讯 toast', 'game.js:4983', '陨石没来', '提前改变轨道',
     '<b>那颗陨石没有来。</b><small>你的物种早在二十年前就改变了它的轨道。</small>', ''),
    (74, '快讯 toast', 'game.js:5004', '事件结束', '事件收场',
     '<b>事件名</b> 过去了。空出来的生态位正在被填满。', ''),
    (75, '快讯 toast', 'game.js:5014', '幸存', '大灭绝后存活',
     '你的物种活了下来，占到了空出来的承载力。', ''),
    (76, '快讯 toast', 'game.js:5297', '节点出现', '解锁新节点',
     '<b>节点名</b> 出现了。<small>原因</small>', ''),
    (77, '快讯 toast', 'game.js:6725', '同系列换档', '买同系列高 / 低档',
     '<b>旧节点</b>换成了「新节点」。<small>被顶掉的：…</small>', ''),
    (78, '快讯 toast', 'game.js:6754', '体型变化退化', '跨档',
     '体型变化，<b>节点列表</b> 不再适用，一并退化。', ''),
    (79, '快讯 toast', 'game.js:6761', '跨档提示', '跨档',
     '<b>节点名</b>：体型跨到 <某档>。', ''),
    (80, '快讯 toast', 'game.js:6836', '购买失败', 'canBuy 返回 false',
     'why', '内容来自第九节 12 条，原文不在这一行'),
    (81, '快讯 toast', 'game.js:6846', '起点体型', '点体型链根节点',
     '这是<b>起点体型</b>，不是一个性状。', ''),
    (82, '快讯 toast', 'game.js:6869', '体型退化', '跨档回退',
     '体型退化，<b>节点列表</b> 不再适用，一并退化。', ''),
    (83, '快讯 toast', 'game.js:6877', '退回起点', '退化到底',
     '退回到起点体型 <b>档名（体重）</b>', ''),
    (84, '快讯 toast', 'game.js:6910', '退化返 EP', '退回节点',
     '退化 节点列表，退回 N EP。', ''),
    (85, '快讯 toast', 'game.js:7006', '拒绝变异', '跳过变异',
     '你拒绝了这个变异。', ''),
    (86, '快讯 toast', 'game.js:7051', '自然迁徙', '自动扩散',
     '自然迁徙：一部分种群迁到了 <b>R07</b>。', ''),
    (87, '快讯 toast', 'game.js:7082', '后路已存', '存支系',
     '后路已存：<b>支系名</b> 留在 R04。<small>…</small>', ''),
    (88, '快讯 toast', 'game.js:7909', '无法扩张', '扩张被拒',
     '无法扩张：' + '年均温低于你的临界低温' + ' / ' + '这个生态位已经空了',
     '两种原因二选一'),
    (89, '快讯 toast', 'game.js:7914', 'EP 不够', '扩张时 EP 不足', 'EP 不够，还差 N。', ''),
    (90, '快讯 toast', 'game.js:7939', '落区成功', '扩张成功',
     '落到了 <b>R04</b>（热带雨林）。<small>…</small>', ''),
    (91, '快讯 toast', 'game.js:7951', '最后一区', '无可扩张邻区', '这是最后一个区。', ''),
    (92, '快讯 toast', 'game.js:7963', '撤出', '主动撤退',
     '撤出 R04，一半个体并进了 R02。', ''),
    (93, '快讯 toast', 'game.js:8131', '夺舍救援', '主线灭绝后夺舍',
     '（两串）rescued ? … : …', '两个分支文案在同一处'),
    (94, '快讯 toast', 'game.js:8214', '接手支系', '夺舍成功',
     '以<b>支系名</b>的身份继续。<small>新长出的节点：…</small>', ''),
    (95, '快讯 toast', 'game.js:8852', '开局落区', '第一块地',
     '<b>R04</b> 成为了最初的栖息地。<small>热带雨林　7.4 Mkm²，…</small>', ''),

    # ── 九、canBuy 拒绝理由 ────────────────────────────────────
    (96, '拒绝理由', 'game.js:5820', 'canBuy', '未知 id', '未知节点', ''),
    (97, '拒绝理由', 'game.js:5821', 'canBuy', '已买过', '已拥有', ''),
    (98, '拒绝理由', 'game.js:5824', 'canBuy', '前置全不满足', '先要：A、B', 'A、B 是节点名'),
    (99, '拒绝理由', 'game.js:5826', 'canBuy', '前置任一不满足', '先要（任一）：A、B', ''),
    (100, '拒绝理由', 'game.js:5834', 'canBuy', '与已买节点互斥', '与「X」互斥', 'X 是节点名'),
    (101, '拒绝理由', 'game.js:5837', 'canBuy', '基干链用在兽脚类身上',
     '这是基干恐龙的体型链，你这支走的是兽脚类链——它在你身上不产生档位', ''),
    (102, '拒绝理由', 'game.js:5843', 'canBuy', '已在目标档', '已经在这个档', ''),
    (103, '拒绝理由', 'game.js:5844', 'canBuy', '一次跨两档', '体型一次只能跨一档', ''),
    (104, '拒绝理由', 'game.js:5846', 'canBuy', '超过 maxMass', '要体重 ≤ N kg', ''),
    (105, '拒绝理由', 'game.js:5847', 'canBuy', '不足 minMass', '要体重 ≥ N kg', ''),
    (106, '拒绝理由', 'game.js:5851', 'canBuy', '知识不足', '还差 N 知识', ''),
    (107, '拒绝理由', 'game.js:5854', 'canBuy', 'EP 不足', '还差 N EP', ''),
]

assert len(ROWS) == 107, len(ROWS)
assert [r[0] for r in ROWS] == list(range(1, 108))

HEAD = ['编号', '分组', '位置（文件:行）', '元素 / 键', '何时出现', '当前原文', '改成（待填）', '备注']
WIDTH = [6, 13, 20, 20, 22, 62, 52, 34]

FILL_HEAD = PatternFill('solid', fgColor='1F4E4A')
FILL_A = PatternFill('solid', fgColor='EFF6F2')
FILL_B = PatternFill('solid', fgColor='FFFFFF')
FILL_EDIT = PatternFill('solid', fgColor='FFFDF0')
FILL_WARN = PatternFill('solid', fgColor='FDECEC')
SIDE = Side(style='thin', color='D6E4DD')
BORDER = Border(left=SIDE, right=SIDE, top=SIDE, bottom=SIDE)

wb = Workbook()
ws = wb.active
ws.title = '文案清单'

for c, h in enumerate(HEAD, 1):
    cell = ws.cell(row=1, column=c, value=h)
    cell.font = Font(name='微软雅黑', size=10.5, bold=True, color='FFFFFF')
    cell.fill = FILL_HEAD
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = BORDER
ws.row_dimensions[1].height = 28

prev_group = None
band = 0
for i, (no, grp, pos, elem, when, text, note) in enumerate(ROWS, start=2):
    if grp != prev_group:
        band ^= 1
        prev_group = grp
    fill = FILL_A if band else FILL_B
    vals = [no, grp, pos, elem, when, text, None, note]
    for c, v in enumerate(vals, 1):
        cell = ws.cell(row=i, column=c, value=v)
        cell.font = Font(name='微软雅黑', size=10, color='1A2B26')
        cell.border = BORDER
        if c in (1, 2):
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        elif c in (3, 4, 5):
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        elif c == 6:
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            cell.font = Font(name='微软雅黑', size=10, color='0F1F1B')
        elif c == 7:
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            cell.fill = FILL_EDIT
        else:
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            cell.font = Font(name='微软雅黑', size=9, color='5B6F68')
        if c != 7:
            cell.fill = fill

    # 需要「三处一起改」和「不能删标签」的行标红备注
    if ('三处' in note) or ('<b>' in note) or ('标签' in note) or ('两串' in note) or ('不在这一行' in note):
        ws.cell(row=i, column=8).fill = FILL_WARN

    # 行高：按各列「中文字符/行」的估算取最大行数，避免长文案被裁
    def nline(s, per):
        if not s:
            return 1
        # 全角字符按 2 个半角算
        w = sum(2 if ord(ch) > 0x2E80 else 1 for ch in str(s))
        return max(1, -(-w // per))
    lines = max(nline(pos, 34), nline(elem, 34), nline(when, 38),
                nline(text, 60), nline(note, 34))
    ws.row_dimensions[i].height = min(112, 14.2 * lines + 5)

for c, w in enumerate(WIDTH, 1):
    ws.column_dimensions[get_column_letter(c)].width = w

ws.freeze_panes = 'C2'
ws.auto_filter.ref = 'A1:H%d' % (len(ROWS) + 1)
ws.sheet_view.zoomScale = 100
ws.print_title_rows = '1:1'

# ── 说明页 ─────────────────────────────────────────────────
ws2 = wb.create_sheet('说明')
ws2.column_dimensions['A'].width = 4
ws2.column_dimensions['B'].width = 110
ws2['B2'] = '界面文案清单 · 使用说明'
ws2['B2'].font = Font(name='微软雅黑', size=15, bold=True, color='1F4E4A')
notes = [
    ('改哪里', '只在「改成（待填）」列写新文案；「当前原文」列是代码里现在的样子，留作对照，不要改它。'),
    ('隐藏字符', '「已暂停」「灾变事件」这类两段式文案，中间那个看不见的间隔是「空格 + U+2002（EN SPACE）+ 空格」，'
              '不是普通空格。复制文本时连它一起复制，或者整段替换成你要的字符。'),
    ('三处同文', '#1 #2 #3 是同一句「已暂停…」的三份拷贝（初始 HTML、HUD 兜底、暂停键回写）。只改一处，'
             '另外两个场景还会冒旧文案——三行必须给同一个新值。'),
    ('不能删的标签', '快讯 toast 里的 <b>…</b> 与 <small>…</small> 是 HTML 标签，<b> 里通常包着变量'
              '（物种名、区号、节点名）。可以在标签内改字，但删掉标签或把变量挪到引号外，运行时会显示 undefined。'),
    ('编号即行号', '编号 1–107 与 md 清单、代码行号一一对应；落地时按「位置（文件:行）」列去找。'
              '编号不要改，改了会对不上。'),
    ('改完交回', '保存后把 xlsx 发回。新加的字若不在字体子集里，check_font_coverage.py 会报缺字，'
             '需要重烘一次子集（约 1 分钟），否则游戏里显示成方框。'),
    ('颜色', '浅绿 / 白交替只是分组视觉；黄色列是可编辑区；粉色备注行表示该条有坑（三处同文 / 含标签 / 两串文案 / 内容来自别处）。'),
]
r = 4
for k, v in notes:
    ws2.cell(row=r, column=2, value=k).font = Font(name='微软雅黑', size=10.5, bold=True, color='1F4E4A')
    ws2.cell(row=r, column=2).alignment = Alignment(vertical='top')
    # 说明文字另起一行放在同行右侧不方便阅读，改成上下两行
    ws2.cell(row=r + 1, column=2, value=v).font = Font(name='微软雅黑', size=10, color='1A2B26')
    ws2.cell(row=r + 1, column=2).alignment = Alignment(wrap_text=True, vertical='top')
    ws2.row_dimensions[r + 1].height = 16 * (1 + len(v) // 60)
    r += 3

# ── 分组统计页 ─────────────────────────────────────────────
ws3 = wb.create_sheet('分组统计')
ws3.column_dimensions['A'].width = 22
ws3.column_dimensions['B'].width = 10
ws3.column_dimensions['C'].width = 48
ws3.column_dimensions['D'].width = 24
heads = ['分组', '条数', '编号区间', '所在文件']
for c, h in enumerate(heads, 1):
    cell = ws3.cell(row=1, column=c, value=h)
    cell.font = Font(name='微软雅黑', size=10.5, bold=True, color='FFFFFF')
    cell.fill = FILL_HEAD
    cell.alignment = Alignment(horizontal='center', vertical='center')
    cell.border = BORDER
ws3.row_dimensions[1].height = 26

order, stat = [], {}
for no, grp, pos, *_ in ROWS:
    if grp not in stat:
        stat[grp] = [0, no, no, set()]
        order.append(grp)
    s = stat[grp]
    s[0] += 1
    s[1] = min(s[1], no)
    s[2] = max(s[2], no)
    s[3].add(pos.split(':')[0])

r = 2
for grp in order:
    n, a, b, files = stat[grp]
    vals = [grp, n, '#%d–#%d' % (a, b), ' / '.join(sorted(files))]
    for c, v in enumerate(vals, 1):
        cell = ws3.cell(row=r, column=c, value=v)
        cell.font = Font(name='微软雅黑', size=10, color='1A2B26')
        cell.border = BORDER
        cell.alignment = Alignment(horizontal='center' if c in (2, 3) else 'left', vertical='center')
    r += 1
cell = ws3.cell(row=r, column=1, value='合计')
cell.font = Font(name='微软雅黑', size=10.5, bold=True)
cell.border = BORDER
cell = ws3.cell(row=r, column=2, value=len(ROWS))
cell.font = Font(name='微软雅黑', size=10.5, bold=True)
cell.border = BORDER
cell.alignment = Alignment(horizontal='center')

out = 'docs/文案-界面提示清单.xlsx'
wb.save(out)
print('saved', out, os.path.getsize(out), 'bytes;', len(ROWS), 'rows')
