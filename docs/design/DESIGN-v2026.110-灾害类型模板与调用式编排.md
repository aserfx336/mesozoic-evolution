# DESIGN v2026.110 · 灾害类型模板与调用式编排

> 三条硬约束（用户 2026-11-27）：
> 1. 每一个**有效果的 `k`**，可填字段种类必须**完全统一**，不许「个别带」、不许「另加」；
>    K–Pg 用模板内的高数值表达，不开特例。
> 2. 危机容器按「**在某个时间点调用某个类型，并传入一组数值**」编排。
> 3. 先方案（标记替换/删除），再落地。

---

## 一、现状的三处不一致

### 1.1 同一 `k` 里通道集合不固定

| `k` | 现状 | 不一致之处 |
|---|---|---|
| `cool` | 8 条 | 3 条只有 `temp`；`cool_tur`/`cool_maas` 多带 `sea`；`ete_so2`/`kpg_dark` 带 `veg/ash/uv` |
| `impact` | 3 条 | 两条带 `pop/veg/ash/fire/uv`；`kpg_impact` 只有 `wipe`，**另加** `hardKill` |
| `volcanic` | 6 条 | `vol_carib` 不带 `tox/ash`；`vol_parana`/`vol_halip` 不带 `ash` |
| `toxic` | 2 条 | `ete_hg` 不带 `temp` |
| `bio` | 2 条 | `bio_recover` 有 `veg`；`bio_angio` 是纯通知，`fx: []` |

`fx` 是数组，写几条就是几条，所以「这条带了什么」只能逐条读，无法从 `k` 推出。

### 1.2 剧本灾害与随机灾害是同一张表里的两类东西

`plan: [[u, 'ete_so2'], ...]` 只存了一个 id。要回答「0.04 这一刻调用了什么、传了什么值」，
得跳到 `rand` 里查。id 是间接层，`script: 1` 只是为了把 16 条从随机池里摘出去。

### 1.3 危机容器与灾害的边界靠约定，不靠结构

`hardKill` 在 v2026.108 下放到了 `kpg_impact`，但它是**事件级字段**、不是 `fx` 通道；
`host` 同理只属于 `disease`。这些「类型固有字段」现在没有任何结构约束。

---

## 二、新架构

### 2.1 一句话

**灾害 = `k`（类型，决定可填字段）+ `v`（该类型的参数对象）+ 公共元数据。**
`fx` 不再手写，由 `k` 的模板把 `v` 展开成定长数组。

```
灾害 = { id, n, k, v, sc, tx, sev }        // 随机：再加 a / b
                                        // 剧本：外面套 [u, 对象]
fx   = expand(K_SCHEMA[k], v)            // 构建时生成，引擎仍读 fx
```

- `v` 的键**只能是** `K_SCHEMA[k]` 里的键，多写报错、少写补 0。
- `v` 的值：数字，或 `(数字, 半衰期秒)`。
- 引擎侧 `fx` 结构不变，`fireEvent` 一行不用改。

### 2.2 `K_SCHEMA`（11 个有效果的类型 + 1 个纯通知）

通道全序固定为 `veg → temp → sea → dis → pop → tox → ash → uv → fire → wipe`，
每个模板都是这个全序的子序列。产物里每条事件的 `fx` 顺序因此完全一致，可以逐行对比。

| `k` | 模板通道（固定） | 条数 | 类型固有字段 |
|---|---|---|---|
| `impact` | `veg` `pop` `ash` `uv` `fire` `wipe` | 3 | `hardKill`（kg 或 null） |
| `volcanic` | `veg` `temp` `tox` `ash` | 6 | — |
| `toxic` | `veg` `temp` `tox` `uv` | 2 | — |
| `fire` | `veg` `ash` `fire` | 3 | — |
| `anox` | `veg` `tox` | 4 | — |
| `cool` | `veg` `temp` `sea` `ash` `uv` | 8 | — |
| `warm` | `veg` `temp` | 1 | — |
| `sea` | `sea` | 5 | — |
| `arid` | `veg` `ash` | 2 | — |
| `disease` | `dis` | 3 | `host`（对象或 null） |
| `bio` | `veg` | 1 | — |
| `misc` | 无 | 2 | `notice: 1` |

`misc` 是**唯一**不参与模板约束的类型：它没有效果，按定义不受「有效果的类型」约束。
`bio_angio`（被子植物扩张）从 `bio` 移到 `misc`：它本来就是纯文案，留在 `bio`
会让 `bio` 出现「一条有 `veg`、一条没有」。

### 2.3 每个类型补齐的 0

补 0 是**纯结构**，不进 `Env`（`add` 对 0 早退），所以标定值一个都不动。

| `k` | 需要补 0 的条目 |
|---|---|
| `impact` | `imp_manic` / `imp_morok` 补 `wipe: 0`；`kpg_impact` 补 `veg/pop/ash/uv/fire: 0` |
| `volcanic` | `vol_parana` / `vol_halip` 补 `ash: 0`；`vol_carib` 补 `tox: 0` `ash: 0` |
| `toxic` | `ete_hg` 补 `temp: 0` |
| `cool` | 8 条按模板补齐：`cool_weiss`/`cool_apt`/`cool_jk`/`ete_cool` 补 `veg/sea/ash/uv: 0`；`cool_tur`/`cool_maas` 补 `veg/ash/uv: 0`；`ete_so2`/`kpg_dark` 补 `sea: 0` |

### 2.4 K–Pg 怎么用模板内的值表达

`impact` 的模板已经含 `wipe` 与 `hardKill`，所以 K–Pg 不需要任何特例：

```python
ev('kpg_impact', '撞击点', 'impact',
   sc={'site': 'R09-d'},
   wipe=1.0, hardKill=25,          # 模板内的高值：整块地清空 + 25 kg 绝对阈值
   sev=3, phase='cold')
# 展开 → fx: [veg 0, pop 0, ash 0, uv 0, fire 0, wipe 1.0(180s)]
```

另两条撞击是同一模板的低值：`wipe=0`、`hardKill=None`。**字段种类完全一致，只有值不同**
——这就是「K–Pg 填高数值来模拟」的落地方式。

### 2.5 `plan` = 时间 + 一次调用

```python
'plan': [
  [0.04, ev('ete_so2', '火山冬天', 'cool',
            temp=(-7.0, 18), veg=(-0.22, 30), ash=(0.80, 25), uv=(0.35, 90),
            sc={'all': 1}, sev=3, phase='cold', tx='岩床以 350–600 ℃ 烘烤…')],
  [0.22, ev('ete_co2', '碳酸盐烘烤', 'warm', temp=(5.5, 75), veg=(-0.12, 40), …)],
  …
]
```

- 条目 `[u, 对象]`：`u` 是危机内进度，`0 < u < 1`，严格递增。
- 对象就是一次完整的灾害调用，字段与随机灾害**同一套**（只是没有 `a/b`，多了外面的 `u`）。
- 16 条 `script: 1` 条目从 `rand` 删除，只存在于 `plan` 里；`script` 字段本身删掉。
- `rand` 只剩 24 条随机灾害，`initRandEvents` 不再需要 `if (e.script) continue`。

### 2.6 产物结构

```js
window.EVENTS = {
  schema: { impact: ['veg','pop','ash','uv','fire','wipe'], … },
  segs:   [ … ],
  rand:   [ {id,n,k,a,b,sc,v,fx,sev,tx}, …24 条 ],
  kill:   [ {id,name,t0,t1,m0,bands,maxM,phase0,mods,grade,note,
             plan: [[u, {id,n,k,sc,v,fx,sev,tx,phase?,hardKill?}], …]}, …5 场 ]
}
```

不新增 `byId`（JSON 里会让 16 条对象重复一份）。引擎加一个内部函数：

```js
function evById(id) {
  const r = (EV.rand || []).find(e => e.id === id);
  if (r) return r;
  for (const k of EV.kill) for (const it of (k.plan || []))
    if (it[1] && it[1].id === id) return it[1];
  return null;
}
```

---

## 三、要替换 / 删除的代码

标注：`[删]` 删除 / `[换]` 替换 / `[增]` 新增 / `[不动]` 明确不动。

### 3.1 `tools/build_play.py`

| 位置 | 动作 | 内容 |
|---|---|---|
| 事件段之前（约 line 258） | `[增]` | `K_SCHEMA` 常量、`CH_ORDER` 全序、`expand(k, v)`、`ev(...)` 辅助 |
| `'kill'` 五场的 `plan`（line 304/319/329/338/353） | `[换]` | `[[u, 'id'], …]` → `[[u, ev(...)], …]`；16 条剧本灾害的数值、文案、`phase`、`hardKill`、`sc.site` 全部搬进对象 |
| `'rand'` 里 16 条 `script: 1` | `[删]` | `vol_karoo` `vol_carib` `cool_jk` `sea_ceno` `sea_low` `anox_toar` `anox_oae2` `ete_so2` `ete_co2` `ete_hg` `ete_fire` `ete_cool` `kpg_impact` `kpg_dark` `kpg_fire` `kpg_acid` |
| `'rand'` 里 24 条 | `[换]` | `fx: [[通道, 值, 半衰期?], …]` → `v: {通道: 值 或 (值, 半衰期)}`；`sev`/`tx`/`sc`/`a`/`b` 保留 |
| `'rand'` 的 `bio_angio` | `[换]` | `k: 'bio'` → `k: 'misc'` |
| `events` 字典 | `[增]` | `'schema': K_SCHEMA` |
| 顶部注释（line 282–293、358–377、486–490） | `[换]` | 改成「模板 + v + 调用」的说法；删掉 `script:1`、`plan 引用 id` 的段落 |
| `events.js` 写出（line 545） | `[不动]` | `json.dump(events)` |

`ev()` 的签名与展开规则：

```python
def ev(eid, name, k, sc=None, sev=1, phase=None, hardKill=None, host=None, tx='', **v):
    """一次灾害调用。v 的键必须 ⊂ K_SCHEMA[k]；未写的补 0。
    值可以是数字，或 (数字, 半衰期秒)。"""
    obj = {'id': eid, 'n': name, 'k': k,
           'sc': sc or {'all': 1}, 'v': dict(v), 'sev': sev, 'tx': tx,
           'fx': expand(k, v)}
    if phase: obj['phase'] = phase
    if hardKill is not None: obj['hardKill'] = hardKill
    if host is not None: obj['host'] = host
    return obj
```

`expand()` 顺序取 `K_SCHEMA[k]`，0 也写进 `fx`：

```python
def expand(k, v):
    out = []
    for ch in K_SCHEMA[k]:
        if ch not in v:            out.append([ch, 0])
        elif isinstance(v[ch], tuple): out.append([ch, v[ch][0], v[ch][1]])
        else:                      out.append([ch, v[ch]])
    return out
```

### 3.2 `docs/play/game.js`

| 位置 | 动作 | 内容 |
|---|---|---|
| `tickEvent` line 4400–4410 | `[换]` | 见下 |
| `window.__evfire` line 8898–8903 | `[换]` | `EV.rand.find` → `evById` |
| `Env.add` line 3860 | `[增]` | 开头 `if (!v) return;`（0 值不建条目、不动 `HALF`） |
| `initRandEvents` line 4035 | `[删]` | `if (e.script) continue;` 两行（含注释） |
| `fireEvent` / `planLine` / `openCrisis` / `hardKillOf` / `showEventBanner` | `[不动]` | 仍读 `e.fx` / `e.sc` / `e.hardKill`，结构与旧版一致 |
| 模块顶部 | `[增]` | `evById(id)` |

`tickEvent` 的替换（旧 → 新）：

```js
// [删]
const sid = active.plan[S._planIdx][1];
S._planIdx++;
const se = (EV.rand || []).find(x => x.id === sid);
if (se) { … }

// [换]
const se = active.plan[S._planIdx][1];    // v2026.110：plan 里直接就是调用对象
S._planIdx++;
if (se) { … }                              // 其余一行不改
```

`__evfire` 的替换：

```js
// [删]  const e = (EV.rand || []).find(x => x.id === id);
// [换]  const e = evById(id);
```

### 3.3 `tools/check_events.py`

规则从 11 条改为 12 条，核心是**结构一致性**取代「靠人记」：

| 规则 | 内容 | 相对旧版 |
|---|---|---|
| 1 | 每条事件（`rand` + `plan` 内联）的 `fx` 键集合与顺序**严格等于** `schema[k]` | `[增]` |
| 2 | `v` 的键 ⊆ `schema[k]`；`expand(k, v)` 与产物 `fx` 逐项相等 | `[增]` |
| 3 | `sev ∈ {1,2,3}`，与 `fx` 反算折减落在本级区间（±3pp） | 保留 |
| 4 | 每场 `plan` 是 `[[u, 对象]]`，长度 ≤ 5，`u` 严格递增且 ∈ (0,1) | `[换]` |
| 5 | `grade` = `plan` 里最高 `sev` | 保留 |
| 6 | 危机对象不许有 `fx` / `hardKill` / `seq` / `script` | 保留 |
| 7 | 每条事件至少一条效果；纯通知必须 `k === 'misc'` 且 `notice: 1` | `[换]` |
| 8 | `hardKill` 只能出现在 `k === 'impact'`；`host` 只能出现在 `k === 'disease'` | `[换]` |
| 9 | `wipe ∈ (0,1]`、`pop ∈ [−1,0]`；非 `impact` 不许出现 `wipe` | `[换]` |
| 10 | `sc.site` 必须是真区号、不许与 `pick` 并用、带 `site` 必须带 `wipe` | 保留 |
| 11 | `rand` 的 `a > b`、`sc` 至少一键；`plan` 的 `u` 唯一 | `[增]` |
| 12 | 每个 `k` 至少出现一次；`misc` 不许有 `fx` | `[增]` |

`[删]`：旧规则 2 的「引用的 id 都存在」「带 `script:1`」、旧规则 4（script 孤儿）、
旧规则 9 的「script:1 限定」、`kinds()` 里对 `hardKill` 的特判。
`[换]`：`by_id` 的收集（rand + plan 内联）、报表按 `plan` 对象取 `sev`/`id`。

### 3.4 探针

| 文件 | 行 | 动作 |
|---|---|---|
| `tools/_probe_crisis.js` | 99 | `k.plan` 条目取 `it[1].id` 与 `it[1].sev` |
| `tools/_probe_crisis.js` | 124 | `planIds` 从 `p[1]` → `p[1].id` |
| `tools/_probe_press.js` | 127 | `EVENTS.rand.find(ete_hg)` → `__evById('ete_hg')` |
| `tools/_probe_site.js` | 78 | `EV.rand.find(kpg_impact)` → `__evById('kpg_impact')` |
| `tools/_probe_wipe.js` | 121/129 | `EV.rand.find` → `__evById`；`plan[0][1]` → `plan[0][1].id` |
| `tools/_probe_wipe.js` | 130–132 | `EV.rand.filter(notice)` → 收集 rand + plan 后过滤 |

### 3.5 文档

- `[换]` `docs/参考-灾害字段手册.md`：数量表述、字段表、`K_SCHEMA` 表、`plan` 结构。
- `[换]` `docs/数值口径速查.md` 第十五节：`plan` 语法与模板约束。
- `[增]` 本文。

---

## 四、数值不变性

补 0 与改结构都**不改变任何通道的取值**，因此所有标定值应逐位相同：

| 环节 | 为什么不变 |
|---|---|
| `Env.kOf` | `(1+veg)`、`ΔT`、`ΔS` 都只读到同一个非零值 |
| `Env.pressOf` | 0 强度 → `p=0` → 乘 1；`add` 已早退 |
| `Env.liveOf` | `wipe=0` → 1 |
| `killOf` | `m0` / `bands` / `mods` 一字未动 |
| `hardKillOf` | `null` 不触发，`25` 仍触发 |
| `sev` 反算 | 累加 0 不影响合计折减 |

验收：`_probe_crisis` ④ 的逐场折减表、`_probe_press` 的食性梯度（herb −4.9% …
carn −18.2%，3.71×）、`_probe_wipe` 的 `kA===kB` 与横幅读数，均应与 v2026.109 一致
（K–Pg 存活率本身有落点/快照波动，按区间看）。

---

## 五、落地顺序

1. `build_play.py`：加 `K_SCHEMA` / `expand` / `ev`；24 条 `rand` 改 `v`；16 条移入 `plan`；
   `bio_angio` 改 `misc`；输出 `schema`。跑 `python tools/build_play.py` 看产物。
2. `game.js`：`evById`、`tickEvent`、`__evfire`、`Env.add` 早退、删 `script` 过滤。
3. `check_events.py` 重写为新 12 条，跑通。
4. `build_standalone.py` → 成品；`check_font_coverage` / `check_inline_assets` / `check_node_bg`。
5. 探针修补后全回归（crisis / press / wipe / site / kill / ete / end3 四档 / fullrun 等）。
6. 文档三处更新；`_shot_crisis` 重拍一次危机卡（plan 条目变了，`planLine` 不变，应一致）。

## 六、风险与回退

| 风险 | 处理 |
|---|---|
| `plan` 内联对象被 `fireEvent` 直接使用，字段缺失 | `ev()` 统一构造；校验器规则 1/2 逐字段验；`expand` 补 0 |
| 探针按 id 找不到 `kpg_impact` | `evById` 同时查 `rand` 与 `plan` |
| events.js 体积增大（16 条对象从 rand 移到 plan，总量不变） | 实测；若超 5%，只保留 `fx` 不保留 `v`（`v` 仅构建期用） |
| 回退 | 数据层保留 `K_SCHEMA`，把 `v` 换回 `fx` 即可；`plan` 改回 `[u, id]` 需要一次构建，代码改动集中在 `tickEvent` 一处 |

---

## 附：方案后的数量口径

- **11 个有效果的 `k`** + **1 个纯通知 `k`（`misc`）**
- **40 次灾害调用** = 24 次随机（`rand`）+ 16 次剧本（`plan` 内联）
- 每次调用的字段 = 公共 7 项（`id` `n` `k` `sc` `v` `sev` `tx`）+ 该 `k` 的模板通道 + 类型固有字段
- `fx` 条目从 86 条涨到约 150 条（补 0），全部是 `0`，不进 `Env`
