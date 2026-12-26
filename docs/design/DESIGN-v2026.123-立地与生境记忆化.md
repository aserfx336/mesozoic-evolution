# v2026.123 立地 / 生境兑现的记忆化（上一版方案 C）

> `cellOf` 每步对每个区、每个支系各调一次，里面 `vegFitRid`（立地兑现）与 `habFit`
> （生境兑现）合计占后期步耗 ~10%，而它们**一个字节都不读 `Env`**。
> 记忆化之后 12 区 16 支系再降 **17%**；叠加 v2026.122 的两处，从 965 降到 ~390 µs/步。

## 一、为什么不能缓存整个 `cellOf`

`cellOf` 的乘子链：

```
v = vegFitRid(fi,rid,body)        ← 纯（帧数据 + 身体）
  * tempFit(rid,reg,owned)        ← 读 Env.tOf（温度偏移，每步都在衰减）
  * habFit(fi,rid,body)           ← 纯
  * [insect 体型折减]              ← 纯（row + mass）
  * channelFit(owned,diet)        ← 纯（但只占 2.4%）
N = nBase * v * diseaseOf(...) * riskMul(...)
K = c[1] * v
```

`tempFit` 与 `diseaseOf` 都读 `Env`（`tOf` / `disFor`），每步变。
所以「把 `cellOf` 整体按 (帧,区,身体) 记忆化」必然粘住灾后读数。

也不能绕过去：「先把静态三项乘起来、再乘温度」——**乘法顺序变了，最后一位就不是原来那个数**，
`_probe_scan_golden` 的 `Object.is` 比对会立刻报差异。这一版的前提是**逐位等价**，所以顺序一字不动。

最终只缓存两个子函数，调用点表达式不变：

```js
v = vegFitRid(...) * tempFit(...) * habFit(...)   // 原样
```

## 二、键怎么定

| | 键 | 理由 |
|---|---|---|
| `vegFitRid` | `fi \| rid \| gen \| diet` | 帧/区决定群系占比；`gen` 决定身体（节点集 + 体型）；**`diet` 必须进键**——`bodyParts` 的植食份额 `plantW(diet)` 参与 `vegFitWith`，而 `recomputeDiet` 改 `S.diet` 时不一定会 bump `AX_GEN` |
| `habFit` | `fi \| rid \| gen` | 只依赖 `habCov(fi,rid)`（纯，且已有 `HAB_COV` 缓存）与节点集，不读 diet |

`gen` 的取法：

- 玩家（`body == null`）→ `AX_GEN`。它覆盖节点集与身体的一切变化（买/退/变异/跨档/微调）。
- 支系（`body`）→ `body.gen`，即 `br.gen`。支系只有一处改身体（`ownAdd(br.owned, mut.id)`），
  那里 `br.gen++`。支系不换档、不改食性（`br.tier/br.diet/br.mass` 在 `spawnBranch` 之后不再赋值）。

## 三、效果（独立进程交替，每格取最小）

| 场景 | 无 C（v2026.122） | 加 C（v2026.123） | 幅度 |
|---|---|---|---|
| 1 区 0 支系 | 28–29 µs | 20–25 µs | −20% |
| 8 区 8 支系 | 246–262 µs | 206–225 µs | −15% |
| 12 区 16 支系 | 460–524 µs | 385–400 µs | **−17%** |

累计（相对 v2026.121 的出货版）：12 区 16 支系 **945–983 → 385–400 µs/步（−59%）**，
8 区 8 支系 435–463 → 206–225（−52%），1 区 38–44 → 20–25（−45%）。

## 四、等价性

```
_probe_scan_golden：20 484 条 / 409 680 标量 / 差异 0
```

其余：`_probe_eqmemo` / `_probe_press` / `_probe_crisis` / `_probe_diettag` / `_probe_family` /
`_probe_cover` / `_probe_habitat` / `_probe_all` / `_probe_fullrun` 全过；字体 0 缺字、
内联资源 0 问题。

## 五、还剩下的（方案 D/E）

| | 做法 | 估计 | 前置 |
|---|---|---|---|
| D | 支系 `branchTarget` 在「不换档、不迁徙」时复用上一值（`cellOf` 的其余部分、`rivalN`、`kOf` 也可按 `br.gen` 缓存） | −10~15% | 支系状态变更点（目前只有 `ownAdd` 一处） |
| E | `evolveBranches` 降频到每 2–4 步 | −20% | **会改标定**（支系演化速度），不建议 |

另外 `diseaseOf` 仍然每步算（读 `Env.disFor`），`tempFit` 同理——这两个是「真·每步变」的，
不在缓存范围里。

## 六、给后人的一条判断规则

**能缓存的只有「不读 Env、不读时间」的量**。判据很硬：函数体里出现 `Env.`、`performance.now()`、
`S.t`、`S.ma` 就不要想着跨步缓存。`Env` 的温度/植被/疫情每步都在指数衰减，
一旦进了键，命中率就归零；不进键，值就会粘住。
