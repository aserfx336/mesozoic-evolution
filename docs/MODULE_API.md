# Mesozoic Evolution - Modular Architecture & Plugin API (`v1.0.0`)

This document defines the exact runtime contracts exposed by Wave 1 (`game/core/*` and `game/game.js`) so Wave 2 feature modules, clade packs, and future AI providers can be built and tested independently **without editing `game/game.js` or existing UI/CSS in `game/index.html`**.

---

## 1. Script Load Order & Build Pipeline

### Development (`game/index.html`)

Scripts load in the following order:

1. `data/*.js` (`world.js`, `tree.js`, `events.js`, `ptable.js`, `music.js`, `maptex.js`, `news.js`, `parts.js`)
2. `core/bus.js` -> exposes `window.MESO_BUS` and `window.MESO_MODULES`
3. `core/clade_registry.js` -> exposes `window.MESO_CLADES` (pre-registers default `'thero'` from `window.TREE`)
4. `core/ai_hook.js` -> exposes `window.MESO_AI` (defaults to 100% vanilla passthrough)
5. *(Wave 2 clade packs)* `data/clades/<id>.js` -> calls `window.MESO_CLADES.register(...)`
6. `game.js` -> exposes `window.MESO_API`, runs `boot()`, emits `'game:init'` and `'menu:open'`
7. *(Wave 2 modules)* `modules/<name>.js` -> registers on `window.MESO_MODULES`, subscribes via `window.MESO_BUS`, and calls `window.MESO_API.*`

> Note: Modules loaded **before** `game.js` can listen on `window.MESO_BUS.on('game:init', ...)` to access `window.MESO_API` once initialized. Modules loaded **after** `game.js` can access `window.MESO_API` immediately and should also handle the case where `'game:init'` may already have fired (check `window.MESO_API.getState().phase`).

### Standalone Bundling (`tools/build_standalone.py`)

Running `python tools/build_standalone.py` builds `dist/中生代01.html` automatically:

- Any `<link rel="stylesheet" href="modules/...">` in `<head>` (for example `modules/modules.css`) is automatically read from `game/modules/...` and inlined into `<head>` as `<style>...</style>`.
- All `<script src="data/*.js">` and map/image binaries are inlined into `<script>` blocks first (`window.WORLD`, `window.TREE`, `window.__MAPS`, `window.__IMG`, etc.).
- Any `<script src="(?:core|modules|data/clades)/[^"]+\.js"></script>` appearing before `<script src="game.js"></script>` is automatically inlined in exact document order right before `game.js`.
- Any `<script src="(?:core|modules|data/clades)/[^"]+\.js"></script>` appearing after `<script src="game.js"></script>` is automatically inlined in exact document order right after `game.js`.
- `tools/smoke_standalone.js` executes every inlined `<script>` block in document order inside a Node `vm` sandbox.

### Font Coverage & Subsetting

`tools/check_font_coverage.py` and `tools/build_font_subset.py` automatically scan:

- `game/index.html`
- `game/game.js`
- `game/data/*.js`
- `game/core/*.js`
- `game/modules/*.js`
- `game/data/clades/*.js`

Every Chinese character appearing in UI strings inside any of these files must exist in the embedded `LXGW WenKai` font subset (`python tools/check_font_coverage.py` must report 0 missing glyphs).

---

## 2. Event Bus & Module Registry (`game/core/bus.js`)

### `window.MESO_BUS`

Lightweight synchronous pub/sub with per-listener `try/catch` error isolation (one broken listener cannot break other listeners or the simulation loop).

| Method | Signature | Behavior |
|---|---|---|
| `on` | `on(event, fn) -> unsubscribeFn` | Subscribes `fn(payload, eventName)`. Supports wildcard `'*'` to observe all events. Returns `() => off(event, fn)`. |
| `off` | `off(event, fn?)` | Unsubscribes `fn` (including `once` wrappers). If `fn` is omitted, clears all listeners for `event`. |
| `once` | `once(event, fn) -> unsubscribeFn` | Invokes `fn` at most once and auto-unsubscribes before calling `fn`. |
| `emit` | `emit(event, payload) -> number` | Snapshots listeners and invokes each inside `try/catch`. Returns count of listeners successfully invoked. |
| `listeners` | `listeners(event) -> Function[]` | Returns a shallow copy of listeners registered for `event`. |
| `clear` | `clear(event?)` | Removes all listeners for `event`, or all events if omitted. |

### `window.MESO_MODULES`

| Method | Signature | Behavior |
|---|---|---|
| `register` | `register(name, api) -> api` | Registers module `api` under non-empty string `name`, emits `'module:register'`, returns `api`. |
| `get` | `get(name) -> api \| undefined` | Retrieves a registered module API. |
| `has` | `has(name) -> boolean` | Returns whether `name` is registered. |
| `list` | `list() -> string[]` | Returns registered module names in registration order. |

### Lifecycle Events

All core game events emitted by `game/game.js` through `window.MESO_BUS`:

| Event | When Emitted | Payload Schema |
|---|---|---|
| `game:init` | End of `boot()` after menu bind & initial HUD paint | `{ version, clade, phase, ma }` |
| `menu:open` | Menu initialized and whenever menu view switches (`main` / `dino` / `slots` / `set`) | `{ view, clade }` |
| `pick:begin` | Player enters landing-region pick mode (`beginPick(cladeId)`) | `{ clade, cands, ma, tier, diet }` |
| `game:start` | Player chooses starting region (`startAt(rid)`) | `{ clade, rid, region: { id, biome, area } \| null, ma, tier, diet }` |
| `frame:advance` | Geological frame changes (`fi !== prevFi`, 34 frames 228 -> 66 Ma, also `__jump`) | `{ fi, prevFi, ma, t, period, epoch, clade, regions, totalN, ep, fracHeld }` |
| `node:buy` | After node purchase succeeds in `buyNode(id)` | `{ id, node, isTier, price, kCost, replaced, ownedCount, clade, ma }` |
| `region:expand` | After region expansion succeeds in `expand(rid, cost)` | `{ rid, cost, biome, area, inCrisis, regionsCount, ma, clade }` |
| `crisis:start` | Mass extinction window begins in `tickEvent()` | `{ id, name, grade, t0, t1, ma, clade }` |
| `crisis:resolve` | Crisis ends (`endCrisis()`) or K-Pg intercepted (`preventImpact()`) | `{ id, name, mode, deflected, prevented, bonus, survivedCount, ma, clade }` |
| `civ:milestone` | Civ narrative event fires (`kind: 'event'`), civ era increases (`kind: 'era'`), or K-Pg doom choice resolves (`kind: 'doom'`) | `{ kind, id?, title?, era?, prevEra?, eraInfo?, pick?, nodeId?, civEra?, knowAll, ma, clade }` |
| `game:finish` | Run concludes (`finish(win, why)`) | `{ win, why, title, stars, maxStars, starSurv, starArea, survivedKpg, surv, fracHeld, realFrac, know, civ, deflected, prevented, ascended, clade, ma, t, owned, mutGot, regions, branches, spent, family }` |
| `save:write` | Save written to a slot (`writeSave` or `importSaveJson`) | `{ slot, clade, ma, t, regions, size, imported? }` |
| `save:load` | Save applied (`applySave` / `loadSave`) | `{ slot, clade, ma, t, regions }` |

Auxiliary registry/bridge events:

- `module:register`: `{ name, api }`
- `clade:register`: `{ id, clade }`
- `ai:providerChange`: `{ provider }`
- `difficulty:change`: `{ epRateMul, crisisSeverityMul, mvpMul }`
- `i18n:register`: `{ adapter }`
- `storage:register`: `{ adapter }`

---

## 3. Clade Registry (`game/core/clade_registry.js`)

### `window.MESO_CLADES`

| Method | Signature | Behavior |
|---|---|---|
| `register` | `register(cladeDef) -> normalizedDef` | Validates & normalizes a clade definition, registers it, emits `'clade:register'`. |
| `get` | `get(id) -> cladeDef \| null` | Returns the normalized clade definition or `null`. |
| `has` | `has(id) -> boolean` | Returns `true` if `id` is registered (`'thero'` is registered by default). |
| `list` | `list() -> cladeDef[]` | Returns all registered clade definitions in registration order. |
| `getDefaultId` | `getDefaultId() -> 'thero'` | Returns the default clade id (`'thero'`). |

### Clade Definition Schema

```js
{
  id: 'ornith',                     // Required unique string id ('thero' | 'ornith' | 'sauro' | ...)
  meta: {
    n: '鸟臀目',                    // Display title (Chinese)
    s: 'ORNITHISCHIA',              // Subtitle / Latin clade label
    icon: 'clade_ornith',           // Icon key in data/img/ (or explicit path / data URI)
    pic: 'clade_ornith_pic',        // Card illustration key in data/img/ (or explicit path / data URI)
    open: true,                     // true unlocks the clade card in the menu immediately
    intro: '...',                   // Short clade description shown on menu card
    reps: '...'                     // Representative taxa shown on menu card
  },
  seedTier: 5,                      // Starting mass tier index (0..10 aligned to PTABLE.mass)
  seedNodes: ['角质喙基座', ...],    // Starting owned node ids (must exist in tree.nodes)
  seedDiet: 'herb',                 // 'carn' | 'herb' | 'omni' | 'pisc' | 'insect'
  tree: {
    nodes: [                        // Array of node objects matching tree.js node schema
      {
        id: '...',
        col: '头部',                // Valid tabs: '头部' | '躯干' | '四肢' | '生存' | '文明'
        sub: '',
        tier: 0,
        cost: 5,
        prev: [],
        prevOne: [],
        excl: [],
        eff: '...',
        diet: 'plant+0.5',
        gain: '...',
        rep: '...',
        gate: false,
        irreversible: false,
        minMass: undefined,
        maxMass: undefined,
        maxTier: undefined
      }
    ],
    // Option A: omit axes & massTiers to reuse standard 11-tier mass ladder from window.TREE.axes
    // Option B: provide shorthand massTiers (array of node id strings or { id, kg, lo?, hi? })
    massTiers: undefined,
    // Option C: provide full axes object { ladders: { coel, root }, axes: { coel, root }, ... }
    axes: undefined,
    routes: undefined               // Alias for top-level routes
  },
  routes: {                         // Optional clade-specific taxonomy, series, and layout overrides
    series: { tooth: [...], skull: [...] },
    familyRules: [ /* { id, latin, need, not?, any?, min?, max?, text } */ ],
    subfamilyRules: { /* [familyId]: [...] */ },
    familyFallback: [ /* { need, parent, base? } */ ],
    gridLayout: { /* [colName]: { [nodeId]: [colIdx, rowIdx] } */ }
  },
  events: {                         // Optional clade-specific event overrides / additions
    segs: undefined,                // Replace timeline segments (defaults to window.EVENTS.segs)
    kill: undefined,                // Replace mass extinctions (or use extraKill to append)
    extraKill: undefined,
    rand: undefined,                // Appended to window.EVENTS.rand unless replaceRand: true
    replaceRand: false,
    extraRand: undefined,
    civ: undefined,                 // Replace civ narrative events (or use extraCiv to append)
    extraCiv: undefined
  },
  extraEndings: [                   // Optional clade-specific endings evaluated in finish()
    {
      id: 'ornith_herd_age',
      priority: 10,                 // Higher priority checked first
      match(ctx) { return ctx.win && ctx.clade === 'ornith'; },
      title: '...',                 // String or (ctx) => string
      sub: '...'                    // String or (ctx) => string
    }
  ]
}
```

### Menu Unlocking & Save Compatibility

- In `game/game.js`, `MN_CLADE` keeps the 3 default slots in order (`thero`, `ornith`, `sauro`) and overlays any matching entry from `window.MESO_CLADES` (plus appends any brand-new clade ids).
- When `ornith.js` or `sauro.js` calls `window.MESO_CLADES.register({ id: 'ornith', meta: { ..., open: true }, ... })` (either before or after `boot()`), its menu card unlocks automatically. Clicking it activates that clade's tree, seed tier, seed nodes, seed diet, routes, events, and extra endings, then enters `pick` mode. Selecting `'thero'` restores the built-in theropod tables cleanly.
- **Saves**: `packSave()` stores `clade: S.clade`. Legacy saves without `clade` default to `'thero'`.
  - `'thero'` fingerprint format remains `<nodeCount>:<frameCount>:<killCount>` (100% compatible with existing saves).
  - Non-thero clades use `<cladeId>:<nodeCount>:<frameCount>:<killCount>`.
  - `loadSave()` / `applySave()` automatically activates `d.clade || 'thero'` before unpacking bitsets (`own`, `mut`) against `SAVE_NODES`.

---

## 4. Pluggable AI Hook (`game/core/ai_hook.js`)

### `window.MESO_AI`

Reserved as the clean boundary for future ecological and competitor AI redesign. **Default behavior (`provider === null`) is 100% vanilla passthrough.**

| Method | Signature | Behavior |
|---|---|---|
| `setProvider` | `setProvider(provider \| null) -> provider \| null` | Installs a custom AI provider (or `null` to restore vanilla). Emits `'ai:providerChange'`. |
| `getProvider` | `getProvider() -> provider \| null` | Returns the active custom provider, or `null` in vanilla mode. |
| `evaluateBranchTarget` | `evaluateBranchTarget(ctx, fallbackFn)` | Delegates to `provider.evaluateBranchTarget(ctx, fallbackFn)` if present, else `fallbackFn(ctx)`. |
| `chooseDivergence` | `chooseDivergence(ctx, fallbackFn)` | Delegates to `provider.chooseDivergence(ctx, fallbackFn)` if present, else `fallbackFn(ctx)`. |
| `stepCompetitors` | `stepCompetitors(ctx, fallbackFn)` | Delegates to `provider.stepCompetitors(ctx, fallbackFn)` if present, else `fallbackFn(ctx)`. |

### Hook Call Sites & Context Payloads

1. **`evaluateBranchTarget(ctx, fallbackFn)`**:
   - `ctx.kind === 'region'` (inside `regionTarget(rid, fi, noEnv)`, called when a provider is active):
     `{ kind: 'region', rid, fi, noEnv, state }` -> returns `{ N, B, pr, K }`.
   - `ctx.kind === 'possess'` (inside `possessCand(br)`):
     `{ kind: 'possess', branch, fi, ma, state }` -> returns `{ br, owned, add, regs }`.
2. **`chooseDivergence(ctx, fallbackFn)`**:
   - `ctx.kind === 'mutation'` (inside `divergeMutation(press)`):
     `{ kind: 'mutation', press, fi, ma, state, nodes }` -> returns a node object or `null`.
   - `ctx.kind === 'tryDiverge'` (inside `tryDiverge(dt)`, called when a provider is active):
     `{ kind: 'tryDiverge', dt, fi, ma, regions, branches, state, pressures, divergeMutation, spawnBranch, openDiverge }` -> void.
3. **`stepCompetitors(ctx, fallbackFn)`**:
   - `ctx.kind === 'squeeze'` (inside `advance(dt)` when dominance squeeze triggers, when a provider is active):
     `{ kind: 'squeeze', dt, fi, ma, region, regions, state }` -> void.
   - `ctx.kind === 'tick'` (once per simulation step in `advance(dt)`, when a provider is active):
     `{ kind: 'tick', dt, fi, ma, regions, state, trySqueeze, rivalN, regionTarget }` -> void.

> Error isolation: If any provider method throws an exception, `MESO_AI` logs it via `console.error` and invokes `fallbackFn(ctx)` so gameplay never freezes.

---

## 5. Game Bridge API (`window.MESO_API`)

Exposed by `game/game.js` before `boot()` runs.

### Read-Only Inspection

| Method | Returns | Description |
|---|---|---|
| `getVersion()` | `{ app, api, save, geo }` | Current app, plugin API, save schema (`SAVE_V`), and map geometry (`GEO_V`) versions. |
| `getState()` | `StateSnapshot` | Read-only snapshot of live state (`phase`, `clade`, `t`, `ma`, `fi`, `period`, `epoch`, `ep`, `epRate`, `spent`, `know`, `knowAll`, `knowRate`, `tier`, `tierId`, `mass`, `diet`, `dietMix`, `owned`, `mutGot`, `regions`, `branches`, `totalN`, `areaHeld`, `fracHeld`, `realFrac`, `fitness`, `crisis`, `extinctions`, `civEra`, `civSeen`, `deflected`, `prevented`, `ascended`, `endangered`, `speed`, `paused`, `pauseBy`, `family`, `difficulty`). |
| `getActiveClade()` | `{ id, def, seedTier, seedNodes, seedDiet }` | Active clade metadata and starting parameters. |
| `getTree()` | `{ nodes, byId, ladder, ladderAx, tierOf }` | Active clade's evolution tree nodes and mass ladder. |
| `getEvents()` | `{ segs, kill, rand, civ }` | Active clade's timeline segments, mass extinctions, random events, and civ events. |
| `getAudio()` | `{ music, sfx }` | Access to `MusicPlayer` (including `getTracks()`, `idxByTitle()`, `idxById()`, `playByTitle()`, `playById()`, `changeTrack()`, `_state()`) and `AudioFX`. |

### Saves & Storage Abstraction

| Method | Signature | Description |
|---|---|---|
| `getSavePayload()` | `getSavePayload() -> object` | Generates a fresh serializable save payload (`packSave()`) for the current state. |
| `exportSaveJson(slot?)` | `exportSaveJson(slot?) -> string \| null` | Reads stored JSON string from slot `1..3`, or serializes live state if `slot` is omitted. |
| `importSaveJson(slot, jsonStr)` | `importSaveJson(slot, jsonStr) -> { ok, slot?, clade?, ma?, regions?, error? }` | Validates version, non-empty regions, known clade, and clade-aware fingerprint before writing to `slot`. Emits `'save:write'`. |
| `registerStorageAdapter(adapter)` | `registerStorageAdapter(adapter \| null)` | Hooks slot persistence. Supports either `{ readSlot(slot), writeSlot(slot, str), removeSlot(slot) }` or `{ getItem(key), setItem(key, val), removeItem(key) }`. Falls back to `localStorage` when `null`. |
| `getSaveMeta(slot)` | `getSaveMeta(slot) -> { ma, t, n, sec, clade } \| null` | Returns validated slot summary. |
| `getSaveSlots()` | `getSaveSlots() -> Array<meta \| { bad: true } \| null>` | Returns status of all 3 save slots. |
| `writeSlot(slot, force?)` | `writeSlot(slot, force?) -> boolean` | Writes current play state to `slot`. |
| `loadSlot(slot)` | `loadSlot(slot) -> boolean` | Loads and applies `slot`. |

### Difficulty, Audio, i18n & Assets

| Method | Signature | Description |
|---|---|---|
| `setDifficultyModifiers(mods)` | `setDifficultyModifiers({ epRateMul?, crisisSeverityMul?, mvpMul? } \| null) -> mods` | Scales EP gain rate (`epParts().rate`, clamped `0.05..10`), crisis mortality & crisis direct-disaster severity (`killOf()`, `Env.pressOf()` during crisis, hardKill when `> 0`, clamped `0..5`), and MVP death/endangered thresholds (`mvpOf()` & global `MVP`, clamped `0..5`). Defaults to `{ epRateMul: 1, crisisSeverityMul: 1, mvpMul: 1 }` (100% vanilla). Pass `null` to reset. |
| `getDifficultyModifiers()` | `getDifficultyModifiers() -> { epRateMul, crisisSeverityMul, mvpMul }` | Returns a copy of active difficulty multipliers. |
| `registerAudioDirector(director)` | `registerAudioDirector(director \| null)` | Hooks era/crisis/menu/finish music orchestration. Optional callbacks on `director`: `attach({ music, sfx, bus, api })`, `onMenu({ view, clade })`, `onGameStart({ clade, rid, ma, period, epoch })`, `onEra({ fi, prevFi, ma, period, epoch, civEra, inCrisis })`, `onCrisisStart(ctx) -> boolean?` (return `true` to suppress default K-Pg drama track override), `onCrisisEnd(ctx)`, `onFinish(ctx) -> boolean?` (return `true` to suppress default `dramaEnd()`). |
| `registerI18n(adapter)` | `registerI18n(adapter \| null)` | Registers localization adapter (`{ t(key, fallback, params), getLang?(), setLang?(lang), applyDom?(root) }`). Emits `'i18n:register'`. Also exposes `getI18n()` and `t(key, fallback, params)`. |
| `registerExtraEvPics(map)` | `registerExtraEvPics({ [eventId]: imgKeyOrUrl })` | Merges event illustration entries into `EV_PIC`. Values may be bare `data/img/` keys (resolved via `window.__IMG` in standalone or `data/img/<k>.jpg` in dev) OR explicit `data:` URIs / URLs / paths with extension. |
| `registerExtraNodeBgs(ids)` | `registerExtraNodeBgs(string[] \| { [nodeId]: imgKeyOrUrl })` | Merges node icon mappings into `NODE_BG` (array elements auto-map `id -> 'n_' + id`; object maps explicit keys or URLs/data URIs). Refreshes the evolution tree immediately if open. |

### UI & Pause Helpers

| Method | Signature | Description |
|---|---|---|
| `toast(html, kind?)` | `toast(html, '' \| 'bad' \| 'mut')` | Displays a standard in-game toast notification. |
| `holdFor(tag)` | `holdFor(tag)` | Safely pauses simulation for a modal/overlay without overwriting a user manual pause. |
| `releaseFrom(tag)` | `releaseFrom(tag)` | Releases pause only if paused by matching `tag`. |
| `refreshMenu()` | `refreshMenu()` | Re-renders the clade selection deck in the menu. |

---

## 6. Wave 2 File-Ownership & Isolation Rules

To allow all 8 Wave 2 modules to develop in parallel without merge conflicts or regressions:

1. **Do NOT modify `game/game.js`**. All needed hooks are exposed via `MESO_BUS`, `MESO_CLADES`, `MESO_AI`, and `MESO_API`.
2. **Do NOT modify existing HTML markup or `<style>` CSS in `game/index.html`**. Claude is externally redesigning `game/index.html` UI/CSS. Only integration wires `<link rel="stylesheet" href="modules/modules.css">` and `<script src="...">` tags cleanly at the designated slot.
3. **Do NOT modify `dist/中生代01.html` by hand**. Always regenerate via `python tools/build_standalone.py`.
4. **File ownership per Wave 2 feature**:
   - Module JS files live in `game/modules/<feature>.js` (one file per worker), wrapped in an IIFE, registering on `window.MESO_MODULES.register('<feature>', api)`.
   - Clade data packs live in `game/data/clades/<cladeId>.js`, registering on `window.MESO_CLADES.register(...)`.
   - Module CSS rules live in `game/modules/modules.css` (or feature-owned CSS merged there), scoped under `.meso-mod-*` classes using existing CSS variables (`--kw`, `--ink`, `--dim`, `--line`, `--gold`, `--green`, `--red`, `--bg`, theme accent `#78e6be`).
5. **Hard project invariants (checked before PR merge)**:
   - **ZERO middle-dot (U+00B7)** characters anywhere in UI strings, data, comments, or docs (use `、`, `；`, `／`, or U+2002 EN SPACE).
   - `python tools/build_standalone.py` succeeds cleanly.
   - `node tools/smoke_standalone.js dist/中生代01.html` passes with 0 errors.
   - `python tools/check_font_coverage.py` reports **0 missing glyphs**.
   - `python tools/check_inline_assets.py game/index.html` reports **0 issues**.
   - `python tools/check_inline_assets.py dist/中生代01.html` reports **0 issues**.
