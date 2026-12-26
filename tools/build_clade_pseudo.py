# -*- coding: utf-8 -*-
"""Build and validate the Pseudosuchia (假鳄类) clade data pack.

Reads:
  - data/clades/pseudosuchia/nodes.json
  - data/clades/pseudosuchia/routes.json
  - data/clades/pseudosuchia/events.json

Validates:
  - Node count (70..76), all 5 columns represented, unique IDs, required fields
  - 0 missing prev / prevOne / excl refs, excl symmetry, 0 ancestor-excl conflicts
  - 0 cycles in prev + prevOne DAG (Kahn topological sort)
  - Valid eff axes and diet tokens aligned to game/game.js
  - Valid seedNodes, seedTier, seedDiet, and capabilities.marineNodes
  - Valid routes (series without prev chain conflicts, family/subfamily/fallback
    without hardcoded theropod base=true, cladeTree, clades, species, gridLayout
    100% coverage with 0 collisions)
  - Valid events (K_SCHEMA alignment, civ refs, extraEndings refs)
  - 0 U+00B7 middle-dot characters across all 5 owned files
  - Font glyph audit against full LXGW WenKai (if cached) and game/index.html subset

Generates:
  - game/data/clades/pseudosuchia.js
"""
import collections
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, 'data', 'clades', 'pseudosuchia')
NODES_PATH = os.path.join(DATA_DIR, 'nodes.json')
ROUTES_PATH = os.path.join(DATA_DIR, 'routes.json')
EVENTS_PATH = os.path.join(DATA_DIR, 'events.json')
OUT_PATH = os.path.join(ROOT, 'game', 'data', 'clades', 'pseudosuchia.js')

VALID_COLS = ('头部', '躯干', '四肢', '生存', '文明')
VALID_EFF_KEYS = {
    'jaw', 'reach', 'forage', 'weapon', 'sense', 'loco', 'noct',
    'aqua', 'arbor', 'fossor', 'glide', 'metab', 'r',
    'showBone', 'showFeather', 'resist', 'risk',
    'tempC', 'tempH', 'know',
}
VALID_DIET_KEYS = {'plant', 'meat', 'fish', 'insect', 'width'}
VALID_SEED_DIETS = {'carn', 'herb', 'omni', 'pisc', 'insect'}
LADDER_COEL = [
    '小型化 V', '小型化 IV', '小型化 III', '小型化 II', '小型化 I',
    '轻度小型化', '中型化', '半吨化', '大型化', '巨型化', '超巨型化',
]
K_SCHEMA = {
    'impact': ['veg', 'pop', 'ash', 'uv', 'fire', 'wipe'],
    'volcanic': ['veg', 'temp', 'tox', 'ash'],
    'toxic': ['veg', 'temp', 'tox', 'uv'],
    'fire': ['veg', 'ash', 'fire'],
    'anox': ['veg', 'tox'],
    'cool': ['veg', 'temp', 'sea', 'ash', 'uv'],
    'warm': ['veg', 'temp'],
    'sea': ['sea'],
    'arid': ['veg', 'ash'],
    'disease': ['dis'],
    'bio': ['veg'],
    'misc': [],
}
REQUIRED_CIV_HOOKS = (
    '工具使用', '语言', '叙事', '文化累积', '定居', '冶炼',
    '计数与记录', '驯化', '天象观测', '计算体', '行星防御', '深空拦截', '飞升',
)
EXPECTED_MARINE_NODES = ('前肢化鳍', '下弯尾鳍', '眶区排盐腺')
MIDDLE_DOT = '\u00b7'


def load_json(path):
    with io.open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def check_no_middle_dot(paths, errors):
    for p in paths:
        if not os.path.isfile(p):
            continue
        text = io.open(p, 'r', encoding='utf-8').read()
        cnt = text.count(MIDDLE_DOT)
        if cnt:
            errors.append('Found %d forbidden middle-dot (U+00B7) chars in %s' % (cnt, os.path.relpath(p, ROOT)))


def validate_eff(nid, eff, errors):
    if not eff:
        return
    if not isinstance(eff, str):
        errors.append('Node %s: eff must be string' % nid)
        return
    for raw_tok in eff.split(';'):
        tok = raw_tok.strip()
        if not tok:
            continue
        m_mass = re.match(r'^mass\s*=\s*([\d.]+)$', tok)
        if m_mass:
            if float(m_mass.group(1)) <= 0:
                errors.append('Node %s: invalid mass value %r' % (nid, tok))
            continue
        m_wing = re.match(r'^wing\s*=\s*(glide|fly)$', tok)
        if m_wing:
            continue
        m_ax = re.match(r'^([A-Za-z0-9_]+)\s*([+-])\s*([\d.]+)$', tok)
        if not m_ax:
            errors.append('Node %s: unparseable eff token %r' % (nid, tok))
            continue
        key = m_ax.group(1)
        if key not in VALID_EFF_KEYS:
            errors.append('Node %s: invalid/unknown eff axis %r' % (nid, key))


def validate_diet(nid, diet, errors):
    if not diet:
        return
    if not isinstance(diet, str):
        errors.append('Node %s: diet must be string' % nid)
        return
    for raw_tok in diet.split(';'):
        tok = raw_tok.strip()
        if not tok:
            continue
        m = re.match(r'^([a-z]+)\s*([+-])\s*([\d.]+)$', tok)
        if not m:
            errors.append('Node %s: unparseable diet token %r' % (nid, tok))
            continue
        if m.group(1) not in VALID_DIET_KEYS:
            errors.append('Node %s: invalid diet key %r' % (nid, m.group(1)))


def transitive_prev_ancestors(nid, by_id):
    seen = set()
    stack = list(by_id[nid].get('prev') or [])
    while stack:
        cur = stack.pop()
        if cur in seen or cur not in by_id:
            continue
        seen.add(cur)
        stack.extend(by_id[cur].get('prev') or [])
    return seen


def validate_all(nodes_doc, routes_doc, events_doc):
    errors = []
    warnings = []

    if nodes_doc.get('clade') != 'pseudo':
        errors.append('Expected clade == "pseudo", got %r' % (nodes_doc.get('clade'),))

    meta = nodes_doc.get('meta') or {}
    if meta.get('open') is not True:
        errors.append('meta.open must be true')
    for mkey in ('n', 's', 'icon', 'pic', 'intro', 'reps'):
        if not meta.get(mkey):
            errors.append('meta missing required field %r' % mkey)

    nodes = nodes_doc.get('nodes') or []
    if not (70 <= len(nodes) <= 76):
        errors.append('Expected 70..76 nodes, got %d' % len(nodes))

    by_id = {}
    col_counts = collections.Counter()
    for idx, n in enumerate(nodes):
        nid = n.get('id')
        if not nid or not isinstance(nid, str):
            errors.append('Node #%d missing string id' % idx)
            continue
        if nid in by_id:
            errors.append('Duplicate node id: %s' % nid)
            continue
        by_id[nid] = n
        col = n.get('col')
        if col not in VALID_COLS:
            errors.append('Node %s has invalid col %r' % (nid, col))
        else:
            col_counts[col] += 1
        for req in ('tier', 'cost', 'prev', 'prevOne', 'eff', 'gain', 'rep'):
            if req not in n:
                errors.append('Node %s missing required field %r' % (nid, req))
        if not isinstance(n.get('cost'), (int, float)) or n.get('cost') < 0:
            errors.append('Node %s has invalid cost %r' % (nid, n.get('cost')))
        if n.get('minMass') is not None and n.get('maxMass') is not None:
            if n['minMass'] > n['maxMass']:
                errors.append('Node %s has minMass > maxMass' % nid)
        validate_eff(nid, n.get('eff', ''), errors)
        validate_diet(nid, n.get('diet', ''), errors)

    for col in VALID_COLS:
        if col_counts[col] == 0:
            errors.append('Column %s has 0 nodes' % col)

    for hook in REQUIRED_CIV_HOOKS:
        if hook not in by_id:
            errors.append('Missing required game.js civ hook node: %s' % hook)

    # Validate refs and excl symmetry
    for nid, n in by_id.items():
        for field in ('prev', 'prevOne', 'excl'):
            arr = n.get(field) or []
            if not isinstance(arr, list):
                errors.append('Node %s field %s must be list' % (nid, field))
                continue
            for ref in arr:
                if ref not in by_id:
                    errors.append('Node %s.%s references missing node %r' % (nid, field, ref))
                if ref == nid:
                    errors.append('Node %s.%s self-references itself' % (nid, field))
        for ex in (n.get('excl') or []):
            if ex in by_id:
                other_excl = by_id[ex].get('excl') or []
                if nid not in other_excl:
                    errors.append('Asymmetric excl: %s excludes %s, but %s does not exclude %s' % (nid, ex, ex, nid))

    # Acyclic DAG check via Kahn's algorithm on prev + prevOne
    indeg = {nid: 0 for nid in by_id}
    children = collections.defaultdict(list)
    for nid, n in by_id.items():
        parents = set((n.get('prev') or []) + (n.get('prevOne') or []))
        for p in parents:
            if p in by_id:
                children[p].append(nid)
                indeg[nid] += 1
    q = collections.deque([nid for nid, d in indeg.items() if d == 0])
    visited = 0
    while q:
        cur = q.popleft()
        visited += 1
        for ch in children[cur]:
            indeg[ch] -= 1
            if indeg[ch] == 0:
                q.append(ch)
    if visited != len(by_id):
        stuck = [nid for nid, d in indeg.items() if d > 0]
        errors.append('Cycle detected in evolution DAG involving: %s' % ', '.join(sorted(stuck)))

    # Ancestor vs excl conflict check (no node may exclude any transitive hard prev ancestor)
    if visited == len(by_id):
        for nid, n in by_id.items():
            anc = transitive_prev_ancestors(nid, by_id)
            excl_set = set(n.get('excl') or [])
            bad_ex = sorted(anc & excl_set)
            if bad_ex:
                errors.append('Node %s excludes its own hard prev ancestor(s): %s' % (nid, ', '.join(bad_ex)))

    # Validate seed config & capabilities
    seed_tier = nodes_doc.get('seedTier')
    if not isinstance(seed_tier, int) or not (0 <= seed_tier < len(LADDER_COEL)):
        errors.append('Invalid seedTier %r' % (seed_tier,))
    else:
        seed_tier_id = LADDER_COEL[seed_tier]
        if seed_tier_id not in by_id:
            errors.append('seedTier node %r not present in nodes.json' % seed_tier_id)
    seed_diet = nodes_doc.get('seedDiet')
    if seed_diet not in VALID_SEED_DIETS:
        errors.append('Invalid seedDiet %r' % (seed_diet,))
    seed_nodes = nodes_doc.get('seedNodes') or []
    if len(seed_nodes) < 3:
        errors.append('Expected at least 3 seedNodes, got %d' % len(seed_nodes))
    for sn in seed_nodes:
        if sn not in by_id:
            errors.append('seedNode %r not present in nodes.json' % sn)
        elif by_id[sn].get('prev') or by_id[sn].get('prevOne'):
            errors.append('seedNode %r should not require prerequisites' % sn)

    caps = nodes_doc.get('capabilities') or {}
    marine_nodes = caps.get('marineNodes') or []
    for mn in EXPECTED_MARINE_NODES:
        if mn not in marine_nodes:
            errors.append('capabilities.marineNodes missing required node %r' % mn)
    for mn in marine_nodes:
        if mn not in by_id:
            errors.append('capabilities.marineNodes references missing node %r' % mn)

    # Validate routes.json
    series = routes_doc.get('series') or {}
    for sk, members in series.items():
        mset = set(members)
        for m in members:
            if m not in by_id:
                errors.append('routes.series.%s references missing node %r' % (sk, m))
                continue
            for p in (by_id[m].get('prev') or []):
                if p in mset:
                    errors.append(
                        'routes.series.%s contains prev-chained pair %r -> %r (series replace would break prev)'
                        % (sk, p, m)
                    )
            for other_id, other in by_id.items():
                if m in (other.get('prev') or []):
                    errors.append(
                        'Node %r has hard prev %r which is in series.%s (replacing series node would cascade-delete %r)'
                        % (other_id, m, sk, other_id)
                    )

    for r in (routes_doc.get('familyRules') or []):
        rid = r.get('id', '?')
        for f in ('need', 'not'):
            for ref in (r.get(f) or []):
                if ref not in by_id:
                    errors.append('familyRule %s.%s references missing node %r' % (rid, f, ref))
        for grp in (r.get('any') or []):
            for ref in grp:
                if ref not in by_id:
                    errors.append('familyRule %s.any references missing node %r' % (rid, ref))

    fam_ids = {r.get('id') for r in (routes_doc.get('familyRules') or [])}
    for fam, subs in (routes_doc.get('subfamilyRules') or {}).items():
        if fam not in fam_ids:
            errors.append('subfamilyRules references unknown family %r' % fam)
        for sr in subs:
            sid = sr.get('id', '?')
            for f in ('need', 'not'):
                for ref in (sr.get(f) or []):
                    if ref not in by_id:
                        errors.append('subfamilyRule %s/%s.%s references missing node %r' % (fam, sid, f, ref))

    for fb in (routes_doc.get('familyFallback') or []):
        if fb.get('base'):
            errors.append('familyFallback[%s] must not set base=true (game.js hardcodes theropod fallback name)' % fb.get('parent'))
        for ref in (fb.get('need') or []):
            if ref not in by_id:
                errors.append('familyFallback %s references missing node %r' % (fb.get('parent'), ref))

    clade_tree = routes_doc.get('cladeTree') or {}
    for cname, cinfo in clade_tree.items():
        parent = cinfo.get('parent')
        if parent is not None and parent not in clade_tree:
            errors.append('cladeTree.%s parent %r not in cladeTree' % (cname, parent))
        for ref in (cinfo.get('own') or []):
            if ref not in by_id:
                errors.append('cladeTree.%s.own references missing node %r' % (cname, ref))

    for cl in (routes_doc.get('clades') or []):
        for f in ('own', 'diagnosis'):
            for ref in (cl.get(f) or []):
                if ref not in by_id:
                    errors.append('clades.%s.%s references missing node %r' % (cl.get('name'), f, ref))

    for sp in (routes_doc.get('species') or []):
        sname = sp.get('name', '?')
        if sp.get('clade') not in clade_tree:
            errors.append('species.%s references unknown clade %r' % (sname, sp.get('clade')))
        for f in ('route', 'owned'):
            arr = sp.get(f) or []
            for ref in arr:
                if ref not in by_id:
                    errors.append('species.%s.%s references missing node %r' % (sname, f, ref))
        owned_set = set(sp.get('owned') or [])
        for nid in owned_set:
            if nid not in by_id:
                continue
            for ex in (by_id[nid].get('excl') or []):
                if ex in owned_set:
                    errors.append('species.%s owns mutually exclusive pair (%s, %s)' % (sname, nid, ex))

    grid = routes_doc.get('gridLayout') or {}
    laid_out = set()
    for col in VALID_COLS:
        col_map = grid.get(col)
        if not isinstance(col_map, dict):
            errors.append('gridLayout missing column %r' % col)
            continue
        seen_cells = {}
        for nid, xy in col_map.items():
            if nid not in by_id:
                errors.append('gridLayout.%s references missing node %r' % (col, nid))
                continue
            if by_id[nid]['col'] != col:
                errors.append('gridLayout.%s contains node %r belonging to %r' % (col, nid, by_id[nid]['col']))
            if not (isinstance(xy, list) and len(xy) == 2 and all(isinstance(v, int) and v >= 0 for v in xy)):
                errors.append('gridLayout.%s.%s has invalid coords %r' % (col, nid, xy))
                continue
            key = (xy[0], xy[1])
            if key in seen_cells:
                errors.append('gridLayout.%s cell collision at %r: %s and %s' % (col, key, seen_cells[key], nid))
            seen_cells[key] = nid
            laid_out.add(nid)
    missing_layout = sorted(set(by_id.keys()) - laid_out)
    if missing_layout:
        errors.append('Nodes missing from gridLayout: %s' % ', '.join(missing_layout))

    # Validate events.json
    for ev in (events_doc.get('extraRand') or []):
        eid = ev.get('id', '?')
        k = ev.get('k')
        if k not in K_SCHEMA:
            errors.append('extraRand.%s has invalid kind %r' % (eid, k))
        else:
            fx = ev.get('fx') or []
            fx_keys = [row[0] for row in fx]
            expected = K_SCHEMA[k]
            if not set(fx_keys).issubset(set(expected)):
                errors.append('extraRand.%s fx keys %r not subset of K_SCHEMA[%r]=%r' % (eid, fx_keys, k, expected))
            order_idx = [expected.index(x) for x in fx_keys if x in expected]
            if order_idx != sorted(order_idx):
                errors.append('extraRand.%s fx keys %r out of schema order' % (eid, fx_keys))
        if not (isinstance(ev.get('a'), (int, float)) and isinstance(ev.get('b'), (int, float)) and ev['a'] > ev['b']):
            errors.append('extraRand.%s must satisfy a > b Ma' % eid)
        if ev.get('sev') not in (1, 2, 3):
            errors.append('extraRand.%s has invalid sev %r' % (eid, ev.get('sev')))

    for ce in (events_doc.get('civ') or []):
        cid = ce.get('id', '?')
        for f in ('own', 'after', 'before'):
            ref = ce.get(f)
            if ref and ref not in by_id:
                errors.append('civ.%s.%s references missing node %r' % (cid, f, ref))

    for ee in (events_doc.get('extraEndings') or []):
        eid = ee.get('id', '?')
        spec = ee.get('match') or {}
        for f in ('allOwned', 'anyOwned'):
            for ref in (spec.get(f) or []):
                if ref not in by_id:
                    errors.append('extraEndings.%s.match.%s references missing node %r' % (eid, f, ref))

    return errors, warnings, col_counts


def compile_civ_event_js(ce):
    if ce.get('bodyMode') == 'beyond':
        parts = [
            'id: %s' % json.dumps(ce['id'], ensure_ascii=False),
            'rand: true',
            'after: %s' % json.dumps(ce['after'], ensure_ascii=False),
            'before: %s' % json.dumps(ce['before'], ensure_ascii=False),
            'title: %s' % json.dumps(ce['title'], ensure_ascii=False),
            'body: function () {\n'
            '        var pre = %s;\n'
            '        var seen = (typeof S !== "undefined" && S && S.civSeen && typeof S.civSeen.has === "function")\n'
            '          ? S.civSeen.has("不安的预示") : false;\n'
            '        return pre + (seen ? %s : %s);\n'
            '      }' % (
                json.dumps(ce['bodyPre'], ensure_ascii=False),
                json.dumps(ce['bodySeen'], ensure_ascii=False),
                json.dumps(ce['bodyUnseen'], ensure_ascii=False),
            ),
        ]
        return '{\n      ' + ',\n      '.join(parts) + '\n    }'
    return json.dumps(ce, ensure_ascii=False)


def compile_ending_js(ee):
    spec = ee.get('match') or {}
    conds = []
    if 'win' in spec:
        conds.append('!!ctx.win === %s' % ('true' if spec['win'] else 'false'))
    for flag in ('ascended', 'prevented', 'deflected', 'civ', 'survivedKpg'):
        if flag in spec:
            conds.append('!!ctx.%s === %s' % (flag, 'true' if spec[flag] else 'false'))
    if spec.get('minMa') is not None:
        conds.append('ctx.ma >= %s' % spec['minMa'])
    if spec.get('maxMa') is not None:
        conds.append('ctx.ma <= %s' % spec['maxMa'])
    for req in (spec.get('allOwned') or []):
        conds.append('has(ctx.owned, %s)' % json.dumps(req, ensure_ascii=False))
    any_owned = spec.get('anyOwned') or []
    if any_owned:
        or_expr = ' || '.join('has(ctx.owned, %s)' % json.dumps(r, ensure_ascii=False) for r in any_owned)
        conds.append('(' + or_expr + ')')
    expr = ' && '.join(conds) if conds else 'false'
    return (
        '{\n'
        '      id: %s,\n'
        '      priority: %d,\n'
        '      match: function (ctx) {\n'
        '        if (!ctx) return false;\n'
        '        return %s;\n'
        '      },\n'
        '      title: %s,\n'
        '      sub: %s\n'
        '    }'
        % (
            json.dumps(ee['id'], ensure_ascii=False),
            int(ee.get('priority', 0)),
            expr,
            json.dumps(ee['title'], ensure_ascii=False),
            json.dumps(ee['sub'], ensure_ascii=False),
        )
    )


def build_js(nodes_doc, routes_doc, events_doc):
    routes_runtime = {
        'series': routes_doc.get('series') or {},
        'familyRules': routes_doc.get('familyRules') or [],
        'subfamilyRules': routes_doc.get('subfamilyRules') or {},
        'familyFallback': routes_doc.get('familyFallback') or [],
        'gridLayout': routes_doc.get('gridLayout') or {},
    }
    civ_js = ',\n    '.join(compile_civ_event_js(ce) for ce in (events_doc.get('civ') or []))
    endings_js = ',\n    '.join(compile_ending_js(ee) for ee in (events_doc.get('extraEndings') or []))

    return (
        '/* Mesozoic Evolution - Pseudosuchia (假鳄类) Clade Pack\n'
        ' * Generated by tools/build_clade_pseudo.py. Do not edit by hand.\n'
        ' */\n'
        '(function (root) {\n'
        '  "use strict";\n'
        '  if (!root || !root.MESO_CLADES || typeof root.MESO_CLADES.register !== "function") {\n'
        '    return;\n'
        '  }\n\n'
        '  function has(owned, id) {\n'
        '    if (!owned) return false;\n'
        '    if (typeof owned.has === "function") return owned.has(id);\n'
        '    if (Array.isArray(owned)) return owned.indexOf(id) >= 0;\n'
        '    return false;\n'
        '  }\n\n'
        '  var CLADE_DEF = {\n'
        '    id: %s,\n'
        '    meta: %s,\n'
        '    seedTier: %d,\n'
        '    seedNodes: %s,\n'
        '    seedDiet: %s,\n'
        '    capabilities: %s,\n'
        '    tree: {\n'
        '      nodes: %s\n'
        '    },\n'
        '    routes: %s,\n'
        '    events: {\n'
        '      extraRand: %s,\n'
        '      civ: [\n'
        '        %s\n'
        '      ]\n'
        '    },\n'
        '    extraEndings: [\n'
        '      %s\n'
        '    ]\n'
        '  };\n\n'
        '  root.MESO_CLADES.register(CLADE_DEF);\n'
        '  if (root.MESO_API && typeof root.MESO_API.refreshMenu === "function") {\n'
        '    try { root.MESO_API.refreshMenu(); } catch (_) {}\n'
        '  }\n'
        '})(typeof window !== "undefined" ? window : globalThis);\n'
        % (
            json.dumps(nodes_doc.get('clade', 'pseudo'), ensure_ascii=False),
            json.dumps(nodes_doc['meta'], ensure_ascii=False, indent=2),
            int(nodes_doc['seedTier']),
            json.dumps(nodes_doc['seedNodes'], ensure_ascii=False),
            json.dumps(nodes_doc['seedDiet'], ensure_ascii=False),
            json.dumps(nodes_doc.get('capabilities') or {}, ensure_ascii=False),
            json.dumps(nodes_doc['nodes'], ensure_ascii=False),
            json.dumps(routes_runtime, ensure_ascii=False),
            json.dumps(events_doc.get('extraRand') or [], ensure_ascii=False),
            civ_js,
            endings_js,
        )
    )


def audit_font_glyphs(js_text, errors, warnings):
    tools_dir = os.path.join(ROOT, 'tools')
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    try:
        import tempfile
        import check_font_coverage as cfc
    except Exception as exc:
        warnings.append('Font coverage audit skipped (%s)' % exc)
        return None

    stripped = cfc.strip_b64(js_text)
    used = sorted(set(ch for ch in stripped if cfc.is_text_char(ch)))

    # 1) Check against Wave 1 embedded subset in game/index.html (informational for Wave 3 subsetting)
    subset_missing = []
    try:
        tmp = tempfile.NamedTemporaryFile(suffix='.woff2', delete=False)
        tmp.write(cfc.inline_font_bytes())
        tmp.close()
        try:
            have_subset = cfc.cmap_of(tmp.name)
        finally:
            os.unlink(tmp.name)
        subset_missing = [ch for ch in used if ord(ch) not in have_subset]
    except Exception as exc:
        warnings.append('Embedded subset check skipped (%s)' % exc)

    # 2) Check against full local LXGW WenKai font if present (hard error if missing from full font)
    full_font_candidates = [
        os.path.join(ROOT, '.fontwork', 'wenkai.ttf'),
        r'c:\Users\heche\WorkBuddy\2026-10-21-20-33-04\mesozoic-evolution\.fontwork\wenkai.ttf',
    ]
    full_missing = None
    for fpath in full_font_candidates:
        if os.path.isfile(fpath):
            try:
                have_full = cfc.cmap_of(fpath)
                full_missing = [ch for ch in used if ord(ch) not in have_full]
                if full_missing:
                    errors.append(
                        'Missing %d glyphs from full LXGW WenKai font: %s'
                        % (len(full_missing), ''.join(full_missing))
                    )
            except Exception as exc:
                warnings.append('Full font check skipped (%s)' % exc)
            break

    return len(used), subset_missing, full_missing


def main():
    nodes_doc = load_json(NODES_PATH)
    routes_doc = load_json(ROUTES_PATH)
    events_doc = load_json(EVENTS_PATH)

    errors, warnings, col_counts = validate_all(nodes_doc, routes_doc, events_doc)
    js_text = build_js(nodes_doc, routes_doc, events_doc)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with io.open(OUT_PATH, 'w', encoding='utf-8', newline='\n') as f:
        f.write(js_text)

    owned_files = [NODES_PATH, ROUTES_PATH, EVENTS_PATH, os.path.abspath(__file__), OUT_PATH]
    check_no_middle_dot(owned_files, errors)
    font_stats = audit_font_glyphs(js_text, errors, warnings)

    nodes = nodes_doc['nodes']
    total_ep = sum(n.get('cost', 0) for n in nodes)
    total_k = sum(n.get('kCost', 0) or 0 for n in nodes)

    print('=== Pseudosuchia Clade Build & Validation Report ===')
    print('Nodes: %d (target 70..76)' % len(nodes))
    print('Columns: ' + ', '.join('%s=%d' % (c, col_counts[c]) for c in VALID_COLS))
    print('Seed: tier=%d (%s), diet=%s, nodes=%s' % (
        nodes_doc['seedTier'], LADDER_COEL[nodes_doc['seedTier']],
        nodes_doc['seedDiet'], ', '.join(nodes_doc['seedNodes'])
    ))
    print('Capabilities: %s' % json.dumps(nodes_doc.get('capabilities') or {}, ensure_ascii=False))
    print('Costs: total EP=%d, total K=%d' % (total_ep, total_k))
    print('Routes: %d clades, %d familyRules, %d subfamilies, %d species' % (
        len(routes_doc.get('clades') or []),
        len(routes_doc.get('familyRules') or []),
        sum(len(v) for v in (routes_doc.get('subfamilyRules') or {}).values()),
        len(routes_doc.get('species') or []),
    ))
    print('Events: %d extraRand, %d civ, %d extraEndings' % (
        len(events_doc.get('extraRand') or []),
        len(events_doc.get('civ') or []),
        len(events_doc.get('extraEndings') or []),
    ))
    if font_stats is not None:
        used_n, sub_miss, full_miss = font_stats
        full_msg = ('%d missing from full WenKai' % len(full_miss)) if full_miss is not None else 'full WenKai not local'
        print('Font audit: %d unique CJK chars, %s; %d new glyphs for Wave 3 subsetting%s' % (
            used_n, full_msg, len(sub_miss),
            (' (%s)' % ''.join(sub_miss)) if sub_miss else ''
        ))
    print('Output: %s (%d bytes)' % (os.path.relpath(OUT_PATH, ROOT), len(js_text.encode('utf-8'))))

    for w in warnings:
        print('[WARN]', w)
    if errors:
        print('\nValidation FAILED with %d error(s):' % len(errors))
        for e in errors:
            print('  [ERR]', e)
        return 1

    print('\nValidation PASSED (0 errors, 0 cycles, 0 missing refs, 0 grid overlaps, 0 U+00B7).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
