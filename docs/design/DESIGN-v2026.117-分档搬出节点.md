# v2026.117 分档搬出节点

> 状态：**已落地**（2026-11-28 12:55）。分档求值已从引擎删除，数据留在 JSON，
> 可读版是 `docs/均衡-分档节点表.xlsx`。后续由独立判断实现，不再挂节点字段。

## 一、删之前的机制

```js
// effOf(n)：老版本
if (n.effByMass) {                       // 体重分段：取第一个 m ≤ max 的档
  const seg = n.effByMass.find(x => m <= x.max) || 最后一档;
  eff = withBaseMetab(seg.eff, n.eff);    // 补上 base 里的 metab
} else if (n.effByNode) {                 // 组合分段：取第一个 need 全部已拥有的档
  const seg = n.effByNode.find(x => (x.need||[]).every(id => S.owned.has(id)));
  eff = withBaseMetab(seg.eff, n.eff);
}
// 之后还有 effDropBy 删轴（不是分档，保留）
```

- 两字段互斥，`effByMass` 优先。
- `need: []` 是兜底档，必须排最后。
- 分段是**重写**不是叠加：基础 eff 里写了、分段里没写的轴会失效。

## 二、导出

`tools/export_tier_nodes.py` → `docs/均衡-分档节点表.xlsx`，三个 sheet：

| Sheet | 内容 | 规模 |
|---|---|---|
| 协同档 effByNode | 节点 / 列 / 价格 / 前置 / 基础 eff / 档序 / 条件 / 该档 eff / **与基础的差量** / label / note | 23 节点，71 档 |
| 体重档 effByMass | 节点 / 列 / 价格 / 前置 / 基础 eff / 档序 / 体重上限 / 该档 eff / **与基础的差量** / note | 10 节点，29 档 |
| 说明 | 字段含义、原选段规则（已停用）、差量列怎么读 | — |

「与基础的差量」是这次加的：调平衡时看一列比对着两串 `loco+0.12;arbor+0.04` 快。

## 三、删了什么

| 位置 | 内容 |
|---|---|
| `effOf()` | `effByMass` / `effByNode` 两个选段分支（含 `massOf()` 调用） |
| `withBaseMetab()` | 整个函数 + `RE_METAB` 常量（唯一使用者是上面两个分支） |
| `showNode` 卡面 | 「你现在这档」「已触发「X」，见上行当前」两段展示 |
| 注释 | 三处描述分档优先级的段落，改成「已停用」的历史注记 |

## 四、保留了什么

- **JSON 字段 `effByMass` / `effByNode`**：暂时保留，作为重做数值的数据源。
  独立判断实现之后可以清掉；在那之前 `check_seg_axes.py` 仍能读。
- **`effDropBy`**：不是分档。它按「拥有某节点后这条轴失效」删轴（如三指手 + 前肢退化），
  仍生效。
- **`glideEffOf()` 的前后配平**：本来就是独立计算（`PITCH_ARM` / `PITCH_FAN` /
  `PITCH_BALLAST`），不依赖 effOf 的分段，注释里已注明。

## 五、影响

- 所有带分段的节点现在只有**基础 eff**。基础值通常等于「兜底档」，所以不是全废，
  但组合加成（膜翼+前肢延长、加长颈+半水生…）与体重分段（三指手 25 kg 以下 arbor+0.10）
  全部消失。这是中间态，等独立判断补回。
- `_probe_horn3` 的期望值原来按 `effByNode` 选段算，已改为按基础 eff 算
  （删掉「协同档必须是加强」那条）。
- `_probe_decor` 的「实测差额来自 effByMass」现在恒等于名义值；探针本身不报错。
- `_probe_rmvp` / `_probe_crisis` / `_probe_end3`（bare/deflect/ascend）/ `_probe_civ` /
  `_probe_bmul` / `_probe_allee3` 全部通过——它们的断言是结构性的，不依赖分段绝对值。
- `check_seg_axes.py` 头加了「v2026.117 起只作历史审计」。

## 六、独立判断要覆盖的范围

33 个节点（23 + 10），其中带 `need: []` 兜底档的必须保留兜底语义。三条最容易漏的：

1. **优先级**：原规则是 `effByMass` 先于 `effByNode`，且同一字段内「第一个满足的档」。
2. **重写不是叠加**：选中档会**替换**基础 eff，不是往上加。独立实现若写成「基础 + 加成」，
   所有节点都会变强。
3. **metab 补齐**：原来 `withBaseMetab` 会把 base 里的 `metab` 拼进选中档。独立实现要么
   在每个条件档里显式写 metab，要么保留同样的补齐逻辑。
