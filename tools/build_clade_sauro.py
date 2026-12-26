# -*- coding: utf-8 -*-
"""Build and validate the Sauropoda (蜥脚类) clade pack.

Reads:
  - data/clades/sauropoda/nodes.json
  - data/clades/sauropoda/routes.json
  - data/clades/sauropoda/events.json

Validates:
  - Node count (65-75), unique IDs, valid 5 columns
  - DAG acyclicity (0 cycles), 0 missing prev/prevOne/excl references
  - Valid eff axes and diet tokens matching game/game.js
  - Valid massTiers alignment, seedTier, seedNodes, seedDiet='herb'
  - Taxonomic routes (cladeTree, clades, species, series, familyRules,
    subfamilyRules, familyFallback, gridLayout with 0 collisions)
  - Events schema parity against game/data/events.js
  - ZERO U+00B7 middle-dot characters across all clade source/output files
  - ZERO missing LXGW WenKai CJK glyphs in generated game/data/clades/sauropoda.js

Writes:
  - game/data/clades/sauropoda.js
"""
import io
import json
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, 'data', 'clades', 'sauropoda')
NODES_PATH = os.path.join(DATA_DIR, 'nodes.json')
ROUTES_PATH = os.path.join(DATA_DIR, 'routes.json')
EVENTS_PATH = os.path.join(DATA_DIR, 'events.json')
OUT_PATH = os.path.join(ROOT, 'game', 'data', 'clades', 'sauropoda.js')

VALID_COLS = {'头部', '躯干', '四肢', '生存', '文明'}
VALID_EFF_AXES = {
    'width', 'forage', 'jaw', 'loco', 'sense', 'weapon', 'reach', 'resist',
    'r', 'tempC', 'tempH', 'o2', 'risk', 'know', 'noct', 'aqua', 'arbor',
    'fossor', 'glide', 'showBone', 'showFeather', 'metab'
}
VALID_DIET_KEYS = {'plant', 'meat', 'fish', 'insect', 'width'}
EVENT_SCHEMA = {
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
    'misc': []
}
MIDDLE_DOT = '\u00b7'


def load_json(path):
    with io.open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def check_no_middle_dot(paths):
    errs = []
    for p in paths:
        if not os.path.isfile(p):
            continue
        text = io.open(p, 'r', encoding='utf-8').read()
        cnt = text.count(MIDDLE_DOT)
        if cnt:
            errs.append('U+00B7 found %d time(s) in %s' % (cnt, os.path.relpath(p, ROOT)))
    return errs


def validate_nodes(nodes_doc):
    errs = []
    nodes = nodes_doc.get('nodes', [])
    if not (65 <= len(nodes) <= 75):
        errs.append('Node count %d outside required range 65..75' % len(nodes))

    by_id = {}
    col_counts = {c: 0 for c in VALID_COLS}
    for idx, n in enumerate(nodes):
        nid = n.get('id')
        if not nid or not isinstance(nid, str):
            errs.append('Node #%d missing string id' % idx)
            continue
        if nid in by_id:
            errs.append('Duplicate node id: %s' % nid)
        by_id[nid] = n

        col = n.get('col')
        if col not in VALID_COLS:
            errs.append('Node %s has invalid col: %r' % (nid, col))
        else:
            col_counts[col] += 1

        tier = n.get('tier')
        if not isinstance(tier, int) or tier < 0:
            errs.append('Node %s has invalid tier: %r' % (nid, tier))
        cost = n.get('cost')
        if not isinstance(cost, (int, float)) or cost < 0:
            errs.append('Node %s has invalid cost: %r' % (nid, cost))

        eff = n.get('eff', '')
        if eff:
            for tok in eff.split(';'):
                t = tok.strip()
                if not t:
                    continue
                if re.match(r'^mass\s*=\s*[\d.]+$', t):
                    continue
                if re.match(r'^wing\s*=\s*(glide|flap|fly)$', t):
                    continue
                m = re.match(r'^([A-Za-z0-9_]+)\s*([+-])\s*([\d.]+)$', t)
                if not m:
                    errs.append('Node %s malformed eff token: %r' % (nid, t))
                elif m.group(1) not in VALID_EFF_AXES:
                    errs.append('Node %s unknown eff axis: %r' % (nid, m.group(1)))

        diet = n.get('diet', '')
        if diet:
            for tok in diet.split(';'):
                t = tok.strip()
                if not t:
                    continue
                m = re.match(r'^([A-Za-z0-9_]+)\s*([+-])\s*([\d.]+)$', t)
                if not m:
                    errs.append('Node %s malformed diet token: %r' % (nid, t))
                elif m.group(1) not in VALID_DIET_KEYS:
                    errs.append('Node %s unknown diet key: %r' % (nid, m.group(1)))

        if n.get('minMass') is not None and n.get('maxMass') is not None:
            if n['minMass'] > n['maxMass']:
                errs.append('Node %s has minMass > maxMass' % nid)

    for c, cnt in col_counts.items():
        if cnt == 0:
            errs.append('Column %s has 0 nodes' % c)

    # Check references
    for nid, n in by_id.items():
        for field in ('prev', 'prevOne', 'excl'):
            arr = n.get(field) or []
            for ref in arr:
                if ref not in by_id:
                    errs.append('Node %s.%s references missing node: %s' % (nid, field, ref))
                if ref == nid:
                    errs.append('Node %s.%s self-references itself' % (nid, field))

    # Acyclic DAG check via Kahn topological sort on prev + prevOne
    indeg = {nid: 0 for nid in by_id}
    adj = {nid: [] for nid in by_id}
    for nid, n in by_id.items():
        deps = set((n.get('prev') or []) + (n.get('prevOne') or []))
        for d in deps:
            if d in by_id:
                adj[d].append(nid)
                indeg[nid] += 1

    queue = [nid for nid, deg in indeg.items() if deg == 0]
    visited = 0
    while queue:
        cur = queue.pop(0)
        visited += 1
        for nxt in adj[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    if visited != len(by_id):
        stuck = [nid for nid, deg in indeg.items() if deg > 0]
        errs.append('Cycle detected in DAG involving nodes: %s' % ', '.join(stuck))

    # Validate massTiers & seed configuration
    mass_tiers = nodes_doc.get('massTiers') or []
    if len(mass_tiers) < 11:
        errs.append('massTiers must have at least 11 entries aligned to PTABLE.mass[0..10]')
    seed_tier = nodes_doc.get('seedTier')
    if not isinstance(seed_tier, int) or not (0 <= seed_tier < len(mass_tiers)):
        errs.append('Invalid seedTier: %r' % seed_tier)
    elif not mass_tiers[seed_tier].get('id'):
        errs.append('seedTier %d points to null massTier slot' % seed_tier)

    for idx, mt in enumerate(mass_tiers):
        mid = mt.get('id')
        if mid is None:
            continue
        if mid not in by_id:
            errs.append('massTiers[%d] references missing node: %s' % (idx, mid))
        else:
            m = re.search(r'mass\s*=\s*([\d.]+)', by_id[mid].get('eff', ''))
            if not m or abs(float(m.group(1)) - float(mt['kg'])) > 1e-6:
                errs.append('massTiers[%d] (%s) kg=%r disagrees with node eff=%r'
                            % (idx, mid, mt.get('kg'), by_id[mid].get('eff')))

    if nodes_doc.get('seedDiet') != 'herb':
        errs.append('Expected seedDiet == "herb", got %r' % nodes_doc.get('seedDiet'))

    seed_nodes = nodes_doc.get('seedNodes') or []
    if not (3 <= len(seed_nodes) <= 4):
        errs.append('Expected 3..4 seedNodes, got %d' % len(seed_nodes))
    plant_sum = 0.0
    for sid in seed_nodes:
        if sid not in by_id:
            errs.append('seedNode missing from nodes: %s' % sid)
            continue
        if by_id[sid].get('prev') or by_id[sid].get('prevOne'):
            errs.append('seedNode %s should not require prerequisites' % sid)
        for tok in (by_id[sid].get('diet') or '').split(';'):
            m = re.match(r'^plant\s*([+-])\s*([\d.]+)$', tok.strip())
            if m:
                plant_sum += (-1 if m.group(1) == '-' else 1) * float(m.group(2))
    if plant_sum < 0.40:
        errs.append('seedNodes plant sum %.2f < 0.40 (will not resolve to herb diet)' % plant_sum)

    return errs, by_id, col_counts


def validate_routes(routes_doc, by_id):
    errs = []
    # Check cladeTree
    ct = routes_doc.get('cladeTree') or {}
    if not ct:
        errs.append('routes.json missing cladeTree')
    for cname, info in ct.items():
        par = info.get('parent')
        if par is not None and par not in ct:
            errs.append('cladeTree[%s] references unknown parent %s' % (cname, par))
        for nid in (info.get('own') or []):
            if nid not in by_id:
                errs.append('cladeTree[%s].own references unknown node %s' % (cname, nid))

    # Check clades array
    for c in (routes_doc.get('clades') or []):
        for field in ('own', 'diagnosis'):
            for nid in (c.get(field) or []):
                if nid not in by_id:
                    errs.append('clades[%s].%s references unknown node %s' % (c.get('name'), field, nid))

    # Check species routes
    for sp in (routes_doc.get('species') or []):
        if sp.get('clade') not in ct:
            errs.append('species[%s] references unknown clade %s' % (sp.get('name'), sp.get('clade')))
        for field in ('route', 'owned'):
            for nid in (sp.get(field) or []):
                if nid not in by_id:
                    errs.append('species[%s].%s references unknown node %s' % (sp.get('name'), field, nid))

    # Check series (and verify no series node is a hard prev of another node in same series)
    series = routes_doc.get('series') or {}
    for sk, members in series.items():
        mset = set(members)
        for nid in members:
            if nid not in by_id:
                errs.append('series.%s references unknown node %s' % (sk, nid))
            else:
                for p in (by_id[nid].get('prev') or []):
                    if p in mset:
                        errs.append('series.%s member %s has same-series prev %s (would cascade-delete!)' % (sk, nid, p))

    # Check familyRules & subfamilyRules
    fam_ids = set()
    for r in (routes_doc.get('familyRules') or []):
        fid = r.get('id')
        fam_ids.add(fid)
        for field in ('need', 'not'):
            for nid in (r.get(field) or []):
                if nid not in by_id:
                    errs.append('familyRules[%s].%s references unknown node %s' % (fid, field, nid))
        for grp in (r.get('any') or []):
            for nid in grp:
                if nid not in by_id:
                    errs.append('familyRules[%s].any references unknown node %s' % (fid, nid))

    for fid, subs in (routes_doc.get('subfamilyRules') or {}).items():
        if fid not in fam_ids:
            errs.append('subfamilyRules key %s not found in familyRules' % fid)
        for sr in subs:
            for field in ('need', 'not'):
                for nid in (sr.get(field) or []):
                    if nid not in by_id:
                        errs.append('subfamilyRules[%s][%s].%s references unknown node %s'
                                    % (fid, sr.get('id'), field, nid))

    for fb in (routes_doc.get('familyFallback') or []):
        if fb.get('base'):
            errs.append('familyFallback[%s] must not set base=true (game.js hardcodes theropod name)' % fb.get('parent'))
        for nid in (fb.get('need') or []):
            if nid not in by_id:
                errs.append('familyFallback[%s].need references unknown node %s' % (fb.get('parent'), nid))

    # Check gridLayout completeness & zero overlaps
    grid = routes_doc.get('gridLayout') or {}
    placed = set()
    for col, cells in grid.items():
        if col not in VALID_COLS:
            errs.append('gridLayout has unknown col: %s' % col)
        seen_pos = {}
        for nid, pos in cells.items():
            if nid not in by_id:
                errs.append('gridLayout[%s] references unknown node %s' % (col, nid))
                continue
            if by_id[nid]['col'] != col:
                errs.append('gridLayout[%s] places %s which belongs to col %s' % (col, nid, by_id[nid]['col']))
            coord = tuple(pos)
            if coord in seen_pos:
                errs.append('gridLayout[%s] overlap at %s: %s and %s' % (col, coord, seen_pos[coord], nid))
            seen_pos[coord] = nid
            placed.add(nid)
    missing_grid = sorted(set(by_id.keys()) - placed)
    if missing_grid:
        errs.append('Nodes missing from gridLayout: %s' % ', '.join(missing_grid))

    return errs


def validate_events(events_doc, by_id):
    errs = []
    for ev in (events_doc.get('extraRand') or []):
        eid = ev.get('id')
        k = ev.get('k')
        if k not in EVENT_SCHEMA:
            errs.append('extraRand[%s] invalid kind: %r' % (eid, k))
        else:
            fx = ev.get('fx') or []
            fx_keys = [row[0] for row in fx]
            allowed = EVENT_SCHEMA[k]
            for fk in fx_keys:
                if fk not in allowed:
                    errs.append('extraRand[%s] fx key %r not in schema for %s' % (eid, fk, k))
        if not (ev.get('a', 0) > ev.get('b', 0)):
            errs.append('extraRand[%s] must have a > b (Ma descending)' % eid)
        if ev.get('sev') not in (1, 2, 3):
            errs.append('extraRand[%s] invalid sev: %r' % (eid, ev.get('sev')))

    for cev in (events_doc.get('extraCiv') or []):
        cid = cev.get('id')
        if cev.get('own') and cev['own'] not in by_id:
            errs.append('extraCiv[%s].own references unknown node %s' % (cid, cev['own']))
        if cev.get('after') and cev['after'] not in by_id:
            errs.append('extraCiv[%s].after references unknown node %s' % (cid, cev['after']))
        if cev.get('before') and cev['before'] not in by_id:
            errs.append('extraCiv[%s].before references unknown node %s' % (cid, cev['before']))

    for end in (events_doc.get('extraEndings') or []):
        eid = end.get('id')
        when = end.get('when') or {}
        for field in ('owned', 'anyOwned'):
            for nid in (when.get(field) or []):
                if nid not in by_id:
                    errs.append('extraEndings[%s].when.%s references unknown node %s' % (eid, field, nid))

    return errs


def compile_endings_js(extra_endings):
    items = []
    for end in extra_endings:
        w = end.get('when') or {}
        conds = ["ctx && ctx.clade === 'sauro'"]
        if 'win' in w:
            conds.append('!!ctx.win === ' + ('true' if w['win'] else 'false'))
        if w.get('ascended'):
            conds.append('!!ctx.ascended')
        if w.get('civ'):
            conds.append('!!ctx.civ')
        if w.get('survivedKpg'):
            conds.append('!!ctx.survivedKpg')
        if w.get('maxMa') is not None:
            conds.append('ctx.ma <= ' + str(w['maxMa']))
        if w.get('anyFlag'):
            parts = ['!!ctx.' + f for f in w['anyFlag']]
            conds.append('(' + ' || '.join(parts) + ')')
        if w.get('owned'):
            for nid in w['owned']:
                conds.append('ctx.owned && ctx.owned.has(' + json.dumps(nid, ensure_ascii=False) + ')')
        if w.get('anyOwned'):
            parts = ['ctx.owned.has(' + json.dumps(nid, ensure_ascii=False) + ')' for nid in w['anyOwned']]
            conds.append('(ctx.owned && (' + ' || '.join(parts) + '))')

        expr = ' && '.join(conds)
        item = (
            '      {\n'
            '        id: %s,\n'
            '        priority: %d,\n'
            '        match: function (ctx) { return %s; },\n'
            '        title: %s,\n'
            '        sub: %s\n'
            '      }'
        ) % (
            json.dumps(end['id'], ensure_ascii=False),
            int(end.get('priority', 10)),
            expr,
            json.dumps(end['title'], ensure_ascii=False),
            json.dumps(end['sub'], ensure_ascii=False),
        )
        items.append(item)
    return '[\n' + ',\n'.join(items) + '\n    ]'


def build_js(nodes_doc, routes_doc, events_doc):
    tree_payload = {
        'nodes': nodes_doc['nodes'],
        'massTiers': nodes_doc['massTiers'],
        'axes': {
            'ladders': {'root': []},
            'axes': {'root': []}
        }
    }
    routes_payload = {
        'series': routes_doc['series'],
        'familyRules': routes_doc['familyRules'],
        'subfamilyRules': routes_doc['subfamilyRules'],
        'familyFallback': routes_doc['familyFallback'],
        'gridLayout': routes_doc['gridLayout']
    }
    events_payload = {
        'extraRand': events_doc.get('extraRand') or [],
        'extraCiv': events_doc.get('extraCiv') or []
    }
    endings_js = compile_endings_js(events_doc.get('extraEndings') or [])

    out = (
        '/* Mesozoic Evolution - Sauropoda Clade Pack\n'
        ' * Generated by tools/build_clade_sauro.py from data/clades/sauropoda/*.json\n'
        ' * Do not edit manually; re-run python tools/build_clade_sauro.py after data edits.\n'
        ' */\n'
        '(function (root) {\n'
        '  \'use strict\';\n'
        '  if (!root || !root.MESO_CLADES || typeof root.MESO_CLADES.register !== \'function\') {\n'
        '    return;\n'
        '  }\n'
        '  root.MESO_CLADES.register({\n'
        '    id: %s,\n'
        '    meta: %s,\n'
        '    seedTier: %d,\n'
        '    seedNodes: %s,\n'
        '    seedDiet: %s,\n'
        '    tree: %s,\n'
        '    routes: %s,\n'
        '    events: %s,\n'
        '    extraEndings: %s\n'
        '  });\n'
        '})(typeof window !== \'undefined\' ? window : globalThis);\n'
    ) % (
        json.dumps(nodes_doc['clade'], ensure_ascii=False),
        json.dumps(nodes_doc['meta'], ensure_ascii=False, separators=(',', ':')),
        int(nodes_doc['seedTier']),
        json.dumps(nodes_doc['seedNodes'], ensure_ascii=False, separators=(',', ':')),
        json.dumps(nodes_doc['seedDiet'], ensure_ascii=False),
        json.dumps(tree_payload, ensure_ascii=False, separators=(',', ':')),
        json.dumps(routes_payload, ensure_ascii=False, separators=(',', ':')),
        json.dumps(events_payload, ensure_ascii=False, separators=(',', ':')),
        endings_js
    )
    return out


def check_font_coverage_for_file(js_path):
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    try:
        import check_font_coverage as cfc
    except Exception as exc:
        return ['Failed to import check_font_coverage: %s' % exc]
    tmp = tempfile.NamedTemporaryFile(suffix='.woff2', delete=False)
    tmp.write(cfc.inline_font_bytes())
    tmp.close()
    try:
        have = cfc.cmap_of(tmp.name)
    finally:
        os.unlink(tmp.name)
    text = cfc.strip_b64(io.open(js_path, 'r', encoding='utf-8').read())
    missing = sorted(set(ch for ch in text if cfc.is_text_char(ch) and ord(ch) not in have))
    if missing:
        return ['Missing %d LXGW WenKai glyph(s) in %s: %s'
                % (len(missing), os.path.relpath(js_path, ROOT), ''.join(missing))]
    return []


def main():
    nodes_doc = load_json(NODES_PATH)
    routes_doc = load_json(ROUTES_PATH)
    events_doc = load_json(EVENTS_PATH)

    errs = []
    node_errs, by_id, col_counts = validate_nodes(nodes_doc)
    errs.extend(node_errs)
    errs.extend(validate_routes(routes_doc, by_id))
    errs.extend(validate_events(events_doc, by_id))
    errs.extend(check_no_middle_dot([
        NODES_PATH, ROUTES_PATH, EVENTS_PATH, os.path.abspath(__file__)
    ]))

    if errs:
        print('VALIDATION FAILED (%d issue(s)):' % len(errs))
        for e in errs:
            print('  [ERR] ' + e)
        return 1

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    js_code = build_js(nodes_doc, routes_doc, events_doc)
    with io.open(OUT_PATH, 'w', encoding='utf-8', newline='\n') as f:
        f.write(js_code)

    post_errs = []
    post_errs.extend(check_no_middle_dot([OUT_PATH]))
    post_errs.extend(check_font_coverage_for_file(OUT_PATH))
    if post_errs:
        print('POST-BUILD VALIDATION FAILED (%d issue(s)):' % len(post_errs))
        for e in post_errs:
            print('  [ERR] ' + e)
        return 1

    total_ep = sum(n.get('cost', 0) for n in nodes_doc['nodes'])
    total_k = sum(n.get('kCost', 0) or 0 for n in nodes_doc['nodes'])
    print('=== Sauropoda Clade Build & Validation Report ===')
    print('  Nodes: %d (cols: %s)' % (
        len(nodes_doc['nodes']),
        ', '.join('%s=%d' % (c, col_counts[c]) for c in ('头部', '躯干', '四肢', '生存', '文明'))
    ))
    print('  Total EP budget: %d  |  Total K budget: %d' % (total_ep, total_k))
    print('  Seed: tier=%d (%s, %g kg), diet=%s, nodes=%s' % (
        nodes_doc['seedTier'],
        nodes_doc['massTiers'][nodes_doc['seedTier']]['id'],
        nodes_doc['massTiers'][nodes_doc['seedTier']]['kg'],
        nodes_doc['seedDiet'],
        ', '.join(nodes_doc['seedNodes'])
    ))
    print('  Routes: %d clades, %d species, %d familyRules, %d subfamily groups' % (
        len(routes_doc['clades']),
        len(routes_doc['species']),
        len(routes_doc['familyRules']),
        len(routes_doc['subfamilyRules'])
    ))
    print('  Events: %d extraRand, %d extraCiv, %d extraEndings' % (
        len(events_doc.get('extraRand') or []),
        len(events_doc.get('extraCiv') or []),
        len(events_doc.get('extraEndings') or [])
    ))
    print('  DAG: 0 missing refs, 0 cycles, 0 grid overlaps')
    print('  Invariants: 0 U+00B7 middle-dots, 0 missing LXGW WenKai glyphs')
    print('  Output: %s (%d bytes)' % (os.path.relpath(OUT_PATH, ROOT), len(js_code.encode('utf-8'))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
