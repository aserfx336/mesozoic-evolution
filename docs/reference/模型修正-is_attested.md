# 模型修正：`is_attested` 把「体重可靠度」当成了「记录粒度」

日期：2026-11-15　一处**判定层**的修正，不动任何物种数据。
结果：节点 24 562 → **24 665**（+103），出场物种 1216 → **1243**（+27），**没有任何物种因此消失**。

---

## 1. 症状

上一轮补柯特兰组时，*Hoplochelys*（2 kg 的早期动胸龟类）在**所有帧、所有区**都是 0。
它明明有名字、有标本、有产地，还挂进了四个单元。

查下去发现它在 68 Ma/R09 的池子里，但求解结果的 N 恰好是 0：

```
68 Ma · R09 池内 32 种
  Hoplochelys    N = 0.0
  Dineobellator  N = 0.0   ← 当时 conf='clade'
  Richardoestesia N = 0.0
```

`intake.solve_groups` 本来有一道保护，注释写得很清楚：

> 本区有化石记录的属**一定在场**。化石组合是时间平均的，模型算出来的密度偏低
> 只说明「同一时刻挤不下这么多」，不说明「它不存在」。

它的实现是：

```python
def is_attested(s):
    """本区有化石记录、且是属级判定——它确实在这片地层里存在过。"""
    return s.get('ev') == EV_OWN and s.get('conf') != 'clade'
```

---

## 2. 两个不同的概念被写进了同一个表达式

| 字段 | 定义在哪 | 实际含义 |
|---|---|---|
| `ev` | `guild.build_species` | **证据来源**：own 本区化石 / bor 邻区借调 / fill 气候类比 |
| `conf` | `guild_traits.TRAITS` 第 6 位 | **体重估计的可靠度**：species 专门研究 / clade 科均值外推 / analog 现生类比 |

docstring 想要的是「**属级判定**」（化石鉴定到属，而不是只到科），
代码却用了 `conf`——它是「这个体重数字有多可信」。两件事没有必然关系：

- 一个属可以有完整的头骨、被正式命名，体重却只能按科均值外推（*Hoplochelys*）；
- 一个科级占位符可以凭空得到一个体重数字，`conf` 也可能是 `analog`（`theropod tracks`）。

全库统计：

| | 条目数 |
|---|---|
| `conf='species'` | 958 |
| `conf='clade'` | **199** |
| `conf='analog'` | 130 |
| 其中**真正的类群占位符**（科/目/类群名、遗迹） | **24** |

也就是说，`conf='clade'` 的 199 条里有 **183 条是货真价实的属**，
它们全都拿不到「本区挖到就一定在场」的托底。

### 反方向的错也在发生

`theropod tracks`（兽脚类足迹，`conf='analog'`）因为不是 `clade`，
**反而拿到了托底**——一个遗迹被当成「确证物种」维持在最小可维持密度。
一个判据同时漏了 183 个该保护的、保护了 3 个不该保护的。

---

## 3. 修法：显式登记「非属级条目」

在 `guild_traits.py` 里新增一个显式集合，**不再靠 `conf` 推断**：

```python
NON_GENUS = frozenset(
    list(PLACEHOLDER_MEMBERS) + list(CLADE_RANGE) + [
        'titanosaurs', 'pterosaurs',
        'Kota ornithischian', 'Kota thyreophoran',
        'Caudipteryx-like oviraptorosaurs',
        'theropod tracks', 'ornithopod tracks', 'sauropod tracks',
    ])

def is_genus_entry(name):
    return name.strip() not in NON_GENUS
```

`guild.is_attested` 改成两条**互相独立**的判断：

```python
def is_attested(s):
    # ① 证据来自本区（不是借调/类比）；② 名字是属，不是类群占位符
    return (s.get('ev') == EV_OWN
            and GT.is_genus_entry(s.get('name', '')))
```

24 条全部是「不是属的东西」：16 个科/目/类群占位符（Titanosauria、Hadrosauridae…）、
2 个非正式类群名（titanosaurs、pterosaurs）、2 个未命名标本（"Kota thyreophoran"、
"Kota ornithischian"）、1 个"似某属"的类群（Caudipteryx-like oviraptorosaurs）、
3 个遗迹（* tracks）。

---

## 4. 影响：只增不减

| 指标 | 修正前 | 修正后 |
|---|---|---|
| 节点 | 24 562 | **24 665（+103）** |
| 出场物种 | 1216 | **1243（+27）** |
| 消失的物种 | — | **0** |
| 年代越界（2709 条 own 记录） | 0 | **0** |
| 空区 | 0 | **0** |

新进场的 27 个全部是 `conf='clade'` 的真属，例如：

| 属 | 体重 | 首次出场 |
|---|---|---|
| *Hoplochelys* | 2 kg | 78 Ma · R09（连带解决了上一轮 5/6 的进场率） |
| *Rinconraptor* | 1000 kg | 88 Ma · R60 |
| *Kurupi* | 400 kg | 73 Ma · R12 |
| *Xenotarsosaurus* | 500 kg | 93 Ma · R60 |
| *Tralkasaurus* | 300 kg | 98 Ma · R60 |
| *Noasaurus* | 30 kg | 68 Ma · R12 |
| *Kawasphenodon* | 0.3 kg | 68 Ma · R60 |
| *Leonardus*、*Notosphenos*、*Rougiertherium* 等 6 种 0.05 kg 级小兽 | | 68–73 Ma · R60 |

局部变化：73 Ma 的 R09 由 64 种增至 **68 种**，68 Ma 的 R09 由 27 增至 **29**，
66 Ma 的 R09 由 26 增至 **28**。

### 没变的部分

类群占位符**仍然会出现**——该不该出现由模型算，不由保护决定。
`theropod tracks` 112 个区实例、`Titanosauria` 24 个、`Kota ornithischian` 66 个，
与修正前基本一致；变化只是它们不再被托底到最小可维持密度。

---

## 5. 防复发：审计第九类

`species_audit.py` 加了一类检查：按**名字形态**（小写开头、带 `tracks`/`like`、
超过两个词、第二词是类群俗名）扫 `TRAITS`，命中却没登记进 `NON_GENUS` 的报出来；
同时报「登记了但库里没有」的条目（防拼写漂移）。

以后加新占位符（比如某地未命名的 "Kota sauropodomorph"）忘了登记，
`docs/物种缺口报告.md` 第九节会点名，不会悄悄在地图上变成一个永远在场的假物种。

---

## 6. 还没动的

1. **`mvp_of()` 的托底语义**：现在「确证物种」一律托底到最小可维持密度，等于承认
   「模型算不准时间平均的化石组合」。这个兜底本身合理，但它让确证物种的个体数
   不能用于任何定量比较（N 全是 mv）。要不要给确证物种单独标一个「下界」字段，
   另议。
2. **R09 区过大**：同一区挂着弗鲁特兰、柯特兰、开帕罗维茨、阿古哈四条生物群，
   73 Ma 的池子仍在上限（68）。这轮 +4 种是靠托底拿到的，不是靠容量。
   切区比调 `OWN_CAP` 更对症。
