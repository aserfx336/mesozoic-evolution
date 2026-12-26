# Mesozoic Evolution Headless Balance Audit Report

> Generated: `2026-12-26T16:52:51.600Z` | Engine: `dist/中生代01.html` (`v0.1.0`) | Total Runs: **189** | Runtime: **75.6s** (10 workers, stepMode=`hybrid`)

## 1. Executive Summary

- **Simulation Scope**: **189** full 228 Ma -> 66 Ma runs across **7** authentic legal playstyles, **3** difficulty presets (`explore`, `standard`, `extinction` via `MESO_API.setDifficultyModifiers`), **3** starting candidate regions (`R07, R02, R06`), and **3** deterministic RNG seeds per combination, plus a **12-frame x 11-tier x 5-diet** static MVP density audit.
- **Step-Fidelity Cross-Check (`hybrid` vs exact `__step`)**: Seed `20260001` on `R07` produced `179.41 Ma / 69 EP` (hybrid) vs `179.39 Ma / 68 EP` (exact `1/60s __step`), delta = **`0.02 Ma`**, **`1 EP`**.
- **Headline Survival**: Overall **41.3%** to 66 Ma (**36.0%** primary-lineage without branch possession). On `standard` difficulty: **44.4%** overall, **44.4%** active primary-lineage.
- **Top 4 Actionable Findings**:
  1. **MVP Mortality Line Drift (Confirmed from `PROJECT_MEMORY.md`)**: After the diet channel rework (`f_meat = 0.70`), bare carnivore median density sits at **`0.69x`** of current `REF_DENS` (median `N/line` dropped from `10.2x` to **`6.8x`**; Tier 9-10 giant carnivores hit 16%-17% unviable cells). Simultaneously, herbivores (`46.2x`) and omnivores (`33.0x`) sit 5x-7x above the line.
  2. **K-Pg Branch-Possession Exploit (`>= 25 kg` HardKill Bypass)**: **10 / 71** (14.1%) non-deflected `>= 25 kg` runs survived K-Pg by chaining `possess()` branch respawns (each spawning `>= 100,000` individuals during `S.crisis`, bypassing the `§3.40` crisis cap).
  3. **Civilization Knowledge Hyper-Inflation**: `civ_rush` unlocks `文化累积` early (median **124.1 Ma** on `standard`) and accumulates median **6,839 K** (**3,611 K** even on `extinction`) against a 265 K total tech+ending budget, making all 3 K-Pg endings simultaneously affordable in **88.9%** of Standard civ runs.
  4. **Mid-Game Lull & Starting-Region Spread**: TOAE (**2.1%** fatal, retention **65.6%**) and JKLE (**0.0%** fatal, retention **94.0%**) exert minimal threat on active builds, while starting in `R02` savanna suffers **50.8%** ETE mortality vs **4.8%** in `R07` and **14.3%** in `R06` (a 10x early-crisis gap).

## 2. Survival & Progression by Difficulty Preset

| Difficulty | Modifiers (`ep` / `crisis` / `mvp`) | Runs | Overall Win % | Primary-Lineage Win % (No Possess) | Active Win % | Active Primary Win % | Active Median EP | Active Median Max Regions | Density Deaths / Run (Crisis / Non-Crisis) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `explore` | `1.35` / `0.70` / `0.65` | 63 | 49.2% | 42.9% | 57.4% | 50.0% | 976 | 12.0 | 4.87 / 0.75 |
| `standard` | `1.00` / `1.00` / `1.00` | 63 | 44.4% | 38.1% | 51.9% | 44.4% | 649 | 12.0 | 4.73 / 0.84 |
| `extinction` | `0.85` / `1.30` / `1.35` | 63 | 30.2% | 27.0% | 35.2% | 31.5% | 496 | 11.0 | 4.56 / 0.76 |

## 3. Survival & Outcomes by Playstyle and Difficulty

| Playstyle | Difficulty | Runs | Win % | No-Possess Win % | Median Extinct Ma | Median Earned EP | Median Max Regions | Median Owned | Median Final Mass (kg) | Avg Density Deaths (Crisis / Non-Crisis) | Avg Possess |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `passive` | `explore` | 9 | 0.0% | 0.0% | 183.0 | 66 | 1.0 | 7 | 50.00 | 0.78 / 0.22 | 0.00 |
| `passive` | `standard` | 9 | 0.0% | 0.0% | 200.8 | 36 | 1.0 | 6 | 50.00 | 1.00 / 0.00 | 0.00 |
| `passive` | `extinction` | 9 | 0.0% | 0.0% | 201.3 | 34 | 1.0 | 7 | 50.00 | 1.00 / 0.00 | 0.00 |
| `apex_carnivore` | `explore` | 9 | 11.1% | 0.0% | 66.1 | 1140 | 12.0 | 35 | 5000.00 | 9.11 / 3.33 | 1.44 |
| `apex_carnivore` | `standard` | 9 | 0.0% | 0.0% | 66.2 | 787 | 11.0 | 34 | 1500.00 | 6.78 / 3.44 | 1.00 |
| `apex_carnivore` | `extinction` | 9 | 0.0% | 0.0% | 200.6 | 49 | 4.0 | 10 | 50.00 | 5.78 / 2.56 | 0.44 |
| `omnivore_adapt` | `explore` | 9 | 100.0% | 100.0% | Survived | 989 | 12.0 | 36 | 20.00 | 0.33 / 0.33 | 0.00 |
| `omnivore_adapt` | `standard` | 9 | 100.0% | 100.0% | Survived | 671 | 13.0 | 36 | 20.00 | 1.22 / 0.33 | 0.00 |
| `omnivore_adapt` | `extinction` | 9 | 66.7% | 66.7% | 200.8 | 586 | 12.0 | 35 | 20.00 | 1.67 / 0.44 | 0.00 |
| `herbivore_therizino` | `explore` | 9 | 33.3% | 0.0% | 66.2 | 837 | 12.0 | 33 | 500.00 | 10.78 / 0.00 | 1.22 |
| `herbivore_therizino` | `standard` | 9 | 44.4% | 0.0% | 66.1 | 605 | 12.0 | 33 | 500.00 | 11.22 / 0.22 | 1.78 |
| `herbivore_therizino` | `extinction` | 9 | 22.2% | 0.0% | 66.1 | 489 | 12.0 | 33 | 500.00 | 10.56 / 0.33 | 1.56 |
| `semi_aquatic_pisc` | `explore` | 9 | 0.0% | 0.0% | 66.2 | 1064 | 12.0 | 34 | 500.00 | 10.67 / 0.67 | 1.56 |
| `semi_aquatic_pisc` | `standard` | 9 | 0.0% | 0.0% | 66.2 | 728 | 11.0 | 33 | 1500.00 | 9.44 / 0.44 | 1.44 |
| `semi_aquatic_pisc` | `extinction` | 9 | 0.0% | 0.0% | 66.2 | 630 | 11.0 | 31 | 500.00 | 8.22 / 0.67 | 1.00 |
| `avian_flight` | `explore` | 9 | 100.0% | 100.0% | Survived | 986 | 13.0 | 38 | 0.84 | 2.22 / 0.33 | 0.00 |
| `avian_flight` | `standard` | 9 | 77.8% | 77.8% | 201.0 | 714 | 12.0 | 37 | 0.84 | 2.11 / 0.78 | 0.00 |
| `avian_flight` | `extinction` | 9 | 55.6% | 55.6% | 200.8 | 528 | 12.0 | 36 | 0.84 | 2.33 / 0.33 | 0.00 |
| `civ_rush` | `explore` | 9 | 100.0% | 100.0% | Survived | 872 | 12.0 | 44 | 20.00 | 0.22 / 0.33 | 0.00 |
| `civ_rush` | `standard` | 9 | 88.9% | 88.9% | 200.5 | 606 | 11.0 | 45 | 20.00 | 1.33 / 0.67 | 0.00 |
| `civ_rush` | `extinction` | 9 | 66.7% | 66.7% | 200.7 | 474 | 11.0 | 44 | 20.00 | 2.33 / 1.00 | 0.00 |

### Playstyle Archetype Highlights (All Difficulties Pooled)

- **`passive`** (Passive Baseline (No Buy / No Expand)): **0.0%** win (**0.0%** without possess), median **36 EP**, **6** nodes, **50.00 kg**. Endings: `extinct_ete`: 19, `extinct_kpg`: 3, `extinct_noncrisis`: 2, `extinct_toae`: 2, `extinct_oae2`: 1.
- **`apex_carnivore`** (Apex Carnivore (Large Theropod)): **3.7%** win (**0.0%** without possess), median **787 EP**, **34** nodes, **5000.00 kg**. Endings: `extinct_kpg`: 18, `extinct_ete`: 8, `kpg_survivor`: 1.
- **`omnivore_adapt`** (Adaptable Omnivore (Small-Med Generalist)): **88.9%** win (**88.9%** without possess), median **671 EP**, **36** nodes, **20.00 kg**. Endings: `kpg_survivor`: 24, `extinct_ete`: 3.
- **`herbivore_therizino`** (Herbivore (Therizinosaur Archetype)): **33.3%** win (**0.0%** without possess), median **605 EP**, **33** nodes, **500.00 kg**. Endings: `extinct_kpg`: 18, `kpg_survivor`: 9.
- **`semi_aquatic_pisc`** (Semi-Aquatic Piscivore (Spinosaurid Archetype)): **0.0%** win (**0.0%** without possess), median **728 EP**, **33** nodes, **500.00 kg**. Endings: `extinct_kpg`: 22, `extinct_ete`: 5.
- **`avian_flight`** (Avian Flight (Small-Body Powered Flight)): **77.8%** win (**77.8%** without possess), median **714 EP**, **38** nodes, **0.84 kg**; powered flight (`动力飞行`) unlocked in **77.8%** of runs. Endings: `kpg_survivor`: 21, `extinct_ete`: 5, `extinct_toae`: 1.
- **`civ_rush`** (Civilization Rush (Tech / K-Pg Deflection)): **85.2%** win (**85.2%** without possess), median **606 EP**, **44** nodes, **20.00 kg**. Endings: `ascended`: 23, `extinct_ete`: 4.

## 4. Starting Region Asymmetry (228 Ma Candidates)

| Region | Biome | Area (Mkm2) | Initial N | Initial MVP Line | Initial `N/line` | Runs | Overall Win % | Standard Win % | ETE Mortality % | Passive Median Final Ma |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `R07` | 温带森林 | 6.85 | 23,803,555 | 29,044 | **819.6x** | 63 | 49.2% | 47.6% | 4.8% | 179.4 |
| `R02` | 稀树草原 | 14.48 | 675,080 | 61,395 | **11.0x** | 63 | 30.2% | 38.1% | 50.8% | 201.3 |
| `R06` | 温带森林 | 7.05 | 138,415 | 29,892 | **4.6x** | 63 | 44.4% | 47.6% | 14.3% | 200.8 |

## 5. EP Pacing Curve by Era (200 / 150 / 100 / 66 Ma)

Full Theropoda tree nominal cost is **1,003 EP** (`PROJECT_MEMORY.md`). Active builds spend ~110-160 EP on regional expansion (8-12 regions) plus traits.

### Active Playstyles Pooled by Difficulty (Cumulative Earned EP = `ep + spent`)

| Difficulty | 200 Ma EP (Rate / Regs) | 150 Ma EP (Rate / Regs) | 100 Ma EP (Rate / Regs) | 66.3 Ma Pre-K-Pg EP (Rate / Regs) | 66.0 Ma Post-K-Pg EP |
|---|---|---|---|---|---|
| `explore` | **76** (`0.093/s`, 3 regs) | **326** (`0.213/s`, 11 regs) | **684** (`0.265/s`, 12 regs) | **939** (`0.256/s`, 11 regs) | **978** (36 nodes) |
| `standard` | **60** (`0.057/s`, 2 regs) | **221** (`0.130/s`, 8 regs) | **464** (`0.174/s`, 11 regs) | **664** (`0.190/s`, 12 regs) | **675** (36 nodes) |
| `extinction` | **54** (`0.047/s`, 2 regs) | **194** (`0.107/s`, 8 regs) | **382** (`0.136/s`, 11 regs) | **551** (`0.155/s`, 11 regs) | **586** (36 nodes) |

### Standard Difficulty EP Curve by Playstyle (Median Earned EP / Owned Nodes)

| Playstyle | 200 Ma | 150 Ma | 100 Ma | 66.3 Ma (Pre-K-Pg) | 66.0 Ma (Final) |
|---|---:|---:|---:|---:|---:|
| `passive` | 47 EP / 8n | 118 EP / 8n | 193 EP / 8n | 248 EP / 8n | - |
| `apex_carnivore` | 59 EP / 12n | 250 EP / 27n | 564 EP / 34n | 806 EP / 34n | - |
| `omnivore_adapt` | 60 EP / 14n | 220 EP / 30n | 464 EP / 36n | 623 EP / 36n | 671 EP / 36n |
| `herbivore_therizino` | 58 EP / 12n | 213 EP / 29n | 413 EP / 30n | 584 EP / 31n | 587 EP / 33n |
| `semi_aquatic_pisc` | 60 EP / 12n | 227 EP / 30n | 496 EP / 31n | 712 EP / 31n | - |
| `avian_flight` | 60 EP / 12n | 206 EP / 26n | 466 EP / 37n | 671 EP / 37n | 726 EP / 37n |
| `civ_rush` | 60 EP / 13n | 214 EP / 27n | 454 EP / 42n | 606 EP / 45n | - |

## 6. Mass Extinction Crisis Lethality Breakdown

| Crisis | Entered | Fatal Deaths | Mortality % | First-Extinction Hits % | Median Survivor Pop Retention | Avg Regions Lost (Density / Wipe) | Explore / Standard / Extinction Mortality % |
|---|---:|---:|---:|---:|---:|---:|---|
| ETE (201.4 Ma End-Triassic) | 189 | 44 | **23.3%** | 23.3% | 9.8% | 0.83 / 0.00 | 6.3% / 22.2% / 41.3% |
| TOAE (183.5 Ma Toarcian Anoxia) | 145 | 3 | **2.1%** | 2.1% | 65.6% | 0.07 / 0.00 | 3.4% / 0.0% / 2.7% |
| JKLE (145.0 Ma Jurassic-Cretaceous) | 140 | 0 | **0.0%** | 0.0% | 94.0% | 0.00 / 0.00 | 0.0% / 0.0% / 0.0% |
| OAE2 (94.5 Ma Cenomanian-Turonian) | 140 | 1 | **0.7%** | 0.7% | 33.4% | 0.19 / 0.00 | 0.0% / 2.0% / 0.0% |
| K-Pg (66.3 Ma Chicxulub Impact) | 116 | 61 | **52.6%** | 61.2% | 16.1% | 6.03 / 0.46 | 52.2% / 50.0% / 56.7% |

### K-Pg `hardKill` (25 kg) & Branch-Possession Audit

- **Small-body (`< 25 kg`, non-deflected)**: **45 / 45** survived (**100.0%**).
- **Large-body (`>= 25 kg`, non-deflected)**: **10 / 71** survived (**14.1%**), of which **10** (**14.1%** of all heavy K-Pg entrants) survived exclusively by chaining `possess()` branch respawns during 66.2 -> 66.0 Ma.
- **Civilization Pre-Impact Exits**: **23** runs (`civ_rush`) selected `飞升` in `末日将临` immediately prior to 66.3 Ma and concluded cleanly before K-Pg impact began.

## 7. MVP Mortality Line Audit (Post-Diet-Rework Calibration)

### 7.1 Dynamic Simulation Triggers

- Total regional extinctions across all 189 runs: **1093**
  - In-crisis density kills (`N < line`, immediate): **892** (**81.6%**)
  - Non-crisis Allee density kills (`N < line` for `2.5 Myr`): **148** (**13.5%**)
  - Direct wipe / Chicxulub impact kills (`R09-d` or wipe): **53** (**4.8%**)
- Global `MVP = 500` total-population kills: **0** runs (regional `line` nearly always triggers first).
- Endangered warning (`totalN < 20 * MVP`) triggered in **12** runs (**6.3%**).

### 7.2 Static 12-Frame x 11-Tier Density Drift vs Legacy `REF_DENS`

Original target from `docs/reference/数值口径速查.md`: bare carnivore `N/line` median **`10.2x`**, under-line cells **`5.0%`**.

| Tier | Mass Tier ID | Current `REF_DENS` | Measured Bare `carn` Median | Drift (`carn/cur`) | Measured All-Diet Median | `carn` `N/line` p50 | `carn` `<1` Line % | All-Diet `N/line` p50 | Proposed `REF_DENS` (Carn Recal) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| T0 | 小型化 V | 354,000,000 | 250,678,704 | **0.71x** | 333,567,228 | 7.1x | 5.2% | 9.3x | 250,678,704 |
| T1 | 小型化 IV | 70,600,000 | 49,565,888 | **0.70x** | 70,475,580 | 7.0x | 4.4% | 9.9x | 49,565,888 |
| T2 | 小型化 III | 19,600,000 | 13,270,138 | **0.68x** | 18,473,221 | 6.8x | 4.5% | 9.3x | 13,270,138 |
| T3 | 小型化 II | 7,650,000 | 5,425,983 | **0.71x** | 7,125,910 | 7.1x | 4.7% | 9.2x | 5,425,983 |
| T4 | 小型化 I | 640,000 | 438,411 | **0.69x** | 617,829 | 6.8x | 5.5% | 9.6x | 438,411 |
| T5 | 轻度小型化 | 42,400 | 28,255 | **0.67x** | 186,960 | 6.7x | 4.1% | 43.6x | 28,255 |
| T6 | 中型化 | 12,300 | 9,349 | **0.76x** | 44,469 | 7.6x | 7.0% | 35.9x | 9,349 |
| T7 | 半吨化 | 10,600 | 7,821 | **0.74x** | 36,033 | 7.4x | 8.3% | 33.5x | 7,821 |
| T8 | 大型化 | 8,410 | 6,043 | **0.72x** | 27,167 | 7.2x | 10.1% | 32.0x | 6,043 |
| T9 | 巨型化 | 13,400 | 8,380 | **0.62x** | 22,674 | 6.2x | 16.4% | 16.7x | 8,380 |
| T10 | 超巨型化 | 10,600 | 6,551 | **0.62x** | 17,640 | 6.2x | 17.2% | 16.6x | 6,551 |

### 7.3 Static Cross-Diet Disparity Under Flat `REF_DENS`

| Diet | Cells Sampled | Viable % | Under MVP Line (`<1`) % | `N/line` p10 | `N/line` p50 | `N/line` p90 |
|---|---:|---:|---:|---:|---:|---:|
| `carn` | 6,776 | 98.3% | **7.9%** | 1.39x | **6.80x** | 50.2x |
| `herb` | 6,776 | 99.8% | **5.6%** | 1.55x | **46.25x** | 1587.1x |
| `omni` | 6,776 | 99.8% | **1.2%** | 4.60x | **32.96x** | 441.3x |
| `pisc` | 6,776 | 99.8% | **8.1%** | 1.21x | **7.86x** | 63.0x |
| `insect` | 3,080 | 99.8% | **1.3%** | 4.06x | **28.96x** | 83.9x |

## 8. Civilization Ending Reachability (`civ_rush`)

| Difficulty | Runs | Win % | Reached `文化累积` % (Median Ma) | Reached `天象观测` % (Median Ma) | Reached `计算体` % | Can Deflect (`55K`) % | Can Intercept (`135K`) % | Can Ascend (`150K`) % | Median `knowAll` | Median `knowAtKpg` |
|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|
| `explore` | 9 | 100.0% | 100.0% (151.3 Ma) | 100.0% (150.9 Ma) | 100.0% | 100.0% | 100.0% | 100.0% | **13,094** | **12,979** |
| `standard` | 9 | 88.9% | 88.9% (124.1 Ma) | 88.9% (123.2 Ma) | 88.9% | 88.9% | 88.9% | 88.9% | **6,839** | **6,724** |
| `extinction` | 9 | 66.7% | 66.7% (95.8 Ma) | 66.7% (95.6 Ma) | 66.7% | 66.7% | 66.7% | 66.7% | **3,611** | **3,496** |

Note: Total spendable Knowledge cost across the entire civilization tree (`计数与记录` 20 + `天象观测` 35 + `计算体` 60 + `飞升` 150) is **265 K**. Because `S.knowRate = Σknow` reaches 3.6-5.6 K/s right after `文化累积`, every run that unlocks culture early overshoots by 15x-45x. Also note a data discrepancy: `data/nodes_v103.json` lists `深空拦截.kCost = 80`, whereas `game/game.js` `DOOM_PICK_CFG.a.cost = 135`.

## 9. Concrete Tuning Recommendations

All structured recommendations are exported in `data/balance_recommendations.json` with explicit `safeToAutoApply` flags, exact symbols, empirical evidence, and before/after projections.

| ID | Priority | Category | `safeToAutoApply` | Target | Summary |
|---|---|---|---|---|---|
| `mvp_ref_dens_recalibration` | **HIGH** | `mvp_threshold` | `true` | `game/game.js` (`REF_DENS`) | Recalibrate REF_DENS table to match post-diet-rework baseline densities |
| `mvp_diet_aware_multiplier` | **HIGH** | `mvp_threshold` | `false` | `game/game.js` (`mvpOf`) | Add mild diet-class scaling to mvpOf() to close the 5x-7x carn-vs-herb/omni gap |
| `kpg_possess_crisis_spawn_cap` | **HIGH** | `exploit_fix` | `false` | `game/game.js` (`possess`) | Apply crisis population cap inside possess() to prevent >=25 kg K-Pg branch-hopping |
| `civ_knowledge_rate_rebalance` | **HIGH** | `civilization_pacing` | `false` | `game/game.js` (`S.knowRate (advance) & data/nodes_v103.json know values`) | Scale down per-node know rates (or tie K to civ era/cap) to prevent 15x-45x Knowledge overflow |
| `ep_pacing_v399_calibration` | **MEDIUM** | `ep_pacing` | `true` | `game/game.js` (`epParts`) | Gently temper late-game EP build-bonus cap while preserving early-game (228-200 Ma) momentum |
| `mid_game_crisis_teeth` | **MEDIUM** | `crisis_balance` | `false` | `tools/build_play.py` (`EVENTS.kill (toae / jkle / oae2)`) | Sharpen TOAE and JKLE regional pressure so mid-game crises demand active adaptation |
| `starting_region_parity_warning` | **MEDIUM** | `starting_balance` | `false` | `game/game.js` (`findCands`) | Surface starting-region risk cues or rebalance R02 savanna ETE exposure at 228 Ma |
| `difficulty_preset_validation` | **LOW** | `crisis_balance` | `true` | `game/modules/difficulty.js` (`PRESETS`) | Keep Explore / Standard / Extinction multipliers as baseline; tighten Extinction crisisSeverityMul slightly if possess fix lands |

### 9.1 `mvp_ref_dens_recalibration` (HIGH, `safeToAutoApply=true`)

- **Target**: `game/game.js` -> `REF_DENS`
- **Rationale**: After the new diet channel rework (DIET_BASE=0, starter 锯齿齿 meat+0.5 plus STAPLE_BONUS +0.2 yields f_meat=0.70 instead of 1.00), bare carnivore equilibrium density dropped to 0.69x of legacy REF_DENS across all 11 tiers. Consequently median N/line fell from the documented 10.2x target to 6.8x, and Tier 9-10 giant carnivores suffer 16.4%-17.2% unviable under-line cells even outside crises, causing chronic mid-game non-crisis region attrition.
- **Projected Impact**: `carnMedianNOverLine`: `6.8` -> `10.0`; `carnUnderLineCellsPct`: `7.9` -> `4.8`; `tier9To10UnderLineCellsPct`: `16.8` -> `8.5`
- **Guardrails**: Low risk because REF_DENS is strictly an external reference ruler. Re-verify ETE crisis lethality on Standard difficulty after updating REF_DENS; pair with diet-aware MVP multipliers (recommendation #2) before loosening herb/omni lines further.

### 9.2 `mvp_diet_aware_multiplier` (HIGH, `safeToAutoApply=false`)

- **Target**: `game/game.js` -> `mvpOf`
- **Rationale**: Because REF_DENS was derived from carnivore carrying capacity, herbivores (p50=46.2x) and omnivores (p50=33.0x, only 1.2% cells under-line) sit 4.8x-6.8x higher above the MVP death line than carnivores and piscivores. Applying a conservative diet-class multiplier (capped at 2.2x so herbivores retain real trophic abundance advantage without becoming immune to crisis density collapse) restores meaningful survival tension for omnivore/herbivore builds and upcoming Ornithischia/Sauropoda clades.
- **Projected Impact**: `omniMedianNOverLine`: `32.96` -> `16.5`; `herbMedianNOverLine`: `46.25` -> `21.0`; `omniExtinctionCrisisDensityLosses`: `near zero` -> `2-4 regions per severe crisis`
- **Guardrails**: Requires design review because docs/reference/数值口径速查.md previously kept mvpOf() diet-independent to prevent sudden line jumps when changing teeth. Must test tooth-swap transitions (锯齿齿 -> 叶状齿 / 细尖弯齿) and Ornithischia/Sauropoda 228 Ma candidate regions.

### 9.3 `kpg_possess_crisis_spawn_cap` (HIGH, `safeToAutoApply=false`)

- **Target**: `game/game.js` -> `possess`
- **Rationale**: In 71 non-deflected runs entering K-Pg at >=25 kg (which hardKill=25 kg is designed to wipe out unconditionally), 10 runs (14.1%) actually survived K-Pg and 10 of those succeeded solely by chaining branch possessions during 66.2->66.0 Ma. Each possess() injects >=100,000 fresh individuals regardless of S.crisis, mirroring the exact expand() loophole previously patched in §3.40.
- **Projected Impact**: `heavyNonDeflectedKpgSurvivalPct`: `14.1` -> `0.0`; `largeBodyCladeDesignIntegrity`: `bypassable via 2+ saved branches` -> `requires <25 kg shrink or civ deflection`
- **Guardrails**: Gameplay rule change (not safe to auto-apply without designer confirmation). Preserving possess() into a <25 kg saved branch during K-Pg is ecologically valid and rewarding; only >=25 kg branch respawns during hardKill or uncapped 100k crisis respawns should be restricted.

### 9.4 `civ_knowledge_rate_rebalance` (HIGH, `safeToAutoApply=false`)

- **Target**: `game/game.js` -> `S.knowRate (advance) & data/nodes_v103.json know values`
- **Rationale**: Once 文化累积 is unlocked (median 124.1 Ma on Standard), cumulative Σknow reaches 3.6-5.6 K/s across ~1,800-2,400 remaining sim-seconds, producing median 6,839 K on Standard and 3,611 K even on Extinction against a total tech+ending budget of only 265 K. As a result, every civ_rush run trivially qualifies for all three K-Pg endings (55 K / 135 K / 150 K) simultaneously, collapsing the intended economic trade-off. Additionally, data/nodes_v103.json lists 深空拦截 kCost=80 while game.js charges 135 K in DOOM_PICK_CFG.
- **Projected Impact**: `standardCivRushKnowAtKpg`: `6724` -> `185`; `standardCanDeflectPct`: `88.9` -> `88.9`; `standardCanPreventPct`: `88.9` -> `66.7`; `standardCanAscendPct`: `88.9` -> `40.0`
- **Guardrails**: Requires design sign-off on exact target difficulty of Ascend vs Deep-Space Intercept. Verify late-unlock players (unlocking 文化累积 around 95-110 Ma) can still comfortably hit KNOW_GOAL=90 and 55 K 行星防御.

### 9.5 `ep_pacing_v399_calibration` (MEDIUM, `safeToAutoApply=true`)

- **Target**: `game/game.js` -> `epParts`
- **Rationale**: Under the v2026.399 epParts() formula (explicitly flagged in game.js as pending full-auto recalibration), Standard active runs earn median 60 EP by 200 Ma, 221 EP by 150 Ma, 464 EP by 100 Ma, and 664 EP by K-Pg (~60-75% of the entire 1003 EP tree, and 800-1000+ EP on Explore). By 100 Ma most focused builds have already bought every synergistic trait in their archetype, causing mid-late game (100->66 Ma) EP saturation. Slightly trimming the late build-bonus cap (1.8 -> 1.35) and EP_BASE (0.027 -> 0.025) while nudging START_EP (20 -> 22) preserves snappy early Triassic choices and keeps 100->66 Ma build decisions meaningful.
- **Projected Impact**: `standardMedianEpAt200Ma`: `60.0` -> `60.8`; `standardMedianEpAt100Ma`: `464.0` -> `403.7`; `standardMedianEpAt66_3Ma`: `663.5` -> `564.0`
- **Guardrails**: Conservative (-12% to -15% late EP, +2 start EP). Verify civ_rush on Extinction difficulty still unlocks 文化累积 comfortably before 100 Ma after applying.

### 9.6 `mid_game_crisis_teeth` (MEDIUM, `safeToAutoApply=false`)

- **Target**: `tools/build_play.py` -> `EVENTS.kill (toae / jkle / oae2)`
- **Rationale**: Across all 189 runs, TOAE (2.1% fatal, median survivor retention 65.6%) and JKLE (0.0% fatal, retention 94.0%) barely dent active multi-region lineages, creating a ~100 Myr lull between ETE (201 Ma) and K-Pg (66 Ma). Modestly raising TOAE/JKLE/OAE2 baseline mortality m0 (while keeping refuge/resist counters strong) turns mid-game crises into genuine inflection points without causing unfair wipes.
- **Projected Impact**: `toaeMedianSurvivorRetentionPct`: `65.6` -> `48.0`; `jkleMedianSurvivorRetentionPct`: `94.0` -> `50.0`; `oae2MedianSurvivorRetentionPct`: `33.4` -> `28.0`
- **Guardrails**: Must regenerate game/data/events.js via tools/build_play.py and verify tools/check_events.py. Do not raise TOAE/JKLE so high that single-region beginners die unavoidably on Explore.

### 9.7 `starting_region_parity_warning` (MEDIUM, `safeToAutoApply=false`)

- **Target**: `game/game.js` -> `findCands`
- **Rationale**: The three 228 Ma golden starts exhibit severe unannounced risk disparity: R07 (temperate forest, initRatio=819.57x) suffers only 4.8% ETE mortality, R06 (temperate forest, initRatio=4.63x) suffers 14.3%, while R02 (savanna, 14.48 Mkm2, initRatio=11x) suffers 50.8% ETE mortality (10x higher than R07) because savanna peaks at fireFuel=0.94 during ETE wildfire, incurs warmHi=1.30x thermal stress, and carries a 2.1x higher absolute MVP line (61,395 vs ~29,000) due to its large area.
- **Projected Impact**: `R02_eteMortalityPct`: `50.8` -> `15-20% (with ETE cue or candidate normalization)`; `newPlayerEarlyEteTrapRate`: `hidden 10x ETE mortality spread across starts` -> `transparent starting difficulty cue`
- **Guardrails**: UI/UX or candidate-filter change; requires coordination with the external UI redesign.

### 9.8 `difficulty_preset_validation` (LOW, `safeToAutoApply=true`)

- **Target**: `game/modules/difficulty.js` -> `PRESETS`
- **Rationale**: The three Wave 2 difficulty presets cleanly separate EP pacing (975.5 / 649.0 / 496.5 median active EP), primary-lineage survival (50.0% / 44.4% / 31.5%), and ETE mortality (6.3% / 22.2% / 41.3%). A tiny +0.05 bump to Extinction crisisSeverityMul (1.30 -> 1.35) sharpens late-game pressure on <25 kg survivors.
- **Projected Impact**: `extinctionSmallBodyCrisisRetention`: `comfortable` -> `tighter ~5-8% margin`
- **Guardrails**: Very small delta (+3.8% crisis severity on Extinction only); safe to auto-apply.
