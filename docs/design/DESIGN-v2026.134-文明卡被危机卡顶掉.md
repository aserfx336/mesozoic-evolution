# v2026.134 文明卡被同一步的危机卡顶掉

> 现象：玩家没看见「不安的预示」，但 `界限之外` / `另一种解读` / 三张结局卡弹出的都是
> 「看过」那一版文本。分支判据读 `S.civSeen`，说明这张卡**确实弹过**——只是玩家没看到。

## 一、根因

`advance(dt)` 里的顺序：

```js
tickCivEvent();     // ① 弹文明卡，同时 S.civSeen.add(id)
tickEvent(dt);      // ② 可能开危机卡 → showModal() 把 #modal 的 innerHTML 整块换掉
```

两个问题叠在一起：

1. `showModal()` 是**覆盖式**的，没有「已经有卡了」的守卫。文明卡刚写进 DOM，
   同一步的危机卡就把它换走。玩家看到的是危机卡，`civSeen` 里却已经记了文明事件。
2. `frameStep()` 的补步循环（`SPEED_X2` 与预算补步，最多一次补 90 步）只在**帧首**
   看 `S.paused`。文明卡把 `paused` 置真之后，同一个循环还在继续 `advance()`，
   于是下一拍又能弹第二张卡，继续互相覆盖。

## 二、修法

```js
// ① tickCivEvent 返回「这一拍有没有弹卡」
if (S.t >= S.civNext[e.id]) return fireCivEvent(e);
...
return false;

// ② advance 里弹了卡就结束这一步
if (tickCivEvent()) return;
tickEvent(dt);

// ③ frameStep 的两个补步循环，paused 一变真就停
while (simAcc >= SIM_STEP) { advance(SIM_STEP); simAcc -= SIM_STEP; if (S.paused) { simAcc = 0; break; } }
for (let k = 0; k < canDo; k++) { advance(dt); if (S.paused) break; }
```

代价：弹卡那一步不更新种群（游戏本来就要停住），危机被**推迟到下一拍**而不是丢掉——
玩家关掉文明卡之后，危机照常开始（探针里验了这一条）。

## 三、为什么不是「延后弹文明卡」

反过来的修法（让危机卡优先）会让文明卡的叙事顺序错位：那张卡讲的正是「危机之前」的事，
被危机卡插在前面就不成立了。而且危机卡本身有截止时间，先弹哪一个都是设计选择——
这里选择「先弹的赢」，因为先弹的是时间上更早发生的。

## 四、回归

新增 `tools/_probe_civ_order.js`（9 项）：

- 未看过「不安」→ 集体精神病分支；看过 → 读通乐谱分支（两条互斥）。
- 文明卡与 ete 危机卡同一步到点：先弹文明卡、`S.crisis` 仍为 null、`S.paused` 为真；
  关掉之后危机照常开始。

`_probe_scan_golden` 409 680 标量 0 差异；`_probe_civ` / `_probe_fullrun` / `_probe_press`
/ `_probe_family` / `_probe_diettag` / `_probe_eqmemo` 全过。
