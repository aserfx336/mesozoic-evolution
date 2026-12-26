# -*- coding: utf-8 -*-
"""Build and validate bilingual zh-CN / en-US localization bundle.

Validates:
  1. 100% key parity between data/i18n/zh-CN.json and data/i18n/en-US.json
  2. Zero empty or whitespace-only leaf strings
  3. Zero U+00B7 middle-dot characters in keys or values
  4. Placeholder parity ({var} tokens) across zh-CN and en-US
  5. Complete coverage of all 119 Theropod nodes in data/nodes_v103.json
  6. Complete coverage of all 5 major crises (ete, toae, jkle, oae2, kpg)

Compiles game/data/i18n_data.js exposing window.MESO_I18N_DATA.

Usage:
  python tools/build_i18n.py
  python tools/build_i18n.py --check
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I18N_DIR = os.path.join(ROOT, 'data', 'i18n')
ZH_PATH = os.path.join(I18N_DIR, 'zh-CN.json')
EN_PATH = os.path.join(I18N_DIR, 'en-US.json')
NODES_PATH = os.path.join(ROOT, 'data', 'nodes_v103.json')
OUT_PATH = os.path.join(ROOT, 'game', 'data', 'i18n_data.js')

REQUIRED_CRISES = ('ete', 'toae', 'jkle', 'oae2', 'kpg')
REQUIRED_CLADES = ('thero', 'ornith', 'sauro', 'pseudo', 'ptero', 'mammal')
REQUIRED_GENE_SLOTS = ('metabolism', 'dispersal', 'mutation', 'resistance', 'survival')
REQUIRED_GENES = (
    'burst_rad', 'steady_cat', 'ash_ember',
    'land_pioneer', 'island_raft', 'refuge_path',
    'pheno_plast', 'atavism_refund', 'tier_leap',
    'arid_tol', 'polar_warm', 'extremophile',
    'clade_split', 'dormant_buffer', 'shock_damp',
)
REQUIRED_SCENARIOS = (
    'standard', 'carnian_flood', 'archipelago',
    'angiosperm_rev', 'snowball_earth', 'no_impact',
)
FORBIDDEN_CHAR = '\u00b7'
PLACEHOLDER_RE = re.compile(r'\{([a-zA-Z0-9_]+)\}')


def load_json(path):
    with io.open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def flatten(obj, prefix='', out=None, errors=None, label=''):
    if out is None:
        out = {}
    if errors is None:
        errors = []
    if not isinstance(obj, dict):
        errors.append('%s: root or branch "%s" must be a JSON object' % (label, prefix))
        return out
    for k, v in obj.items():
        if not isinstance(k, str) or not k:
            errors.append('%s: invalid empty key under "%s"' % (label, prefix))
            continue
        if FORBIDDEN_CHAR in k:
            errors.append('%s: forbidden U+00B7 in key "%s"' % (label, k))
        full = '%s.%s' % (prefix, k) if prefix else k
        if isinstance(v, dict):
            if not v:
                errors.append('%s: empty object at "%s"' % (label, full))
            flatten(v, full, out, errors, label)
        elif isinstance(v, str):
            if not v.strip():
                errors.append('%s: empty translation at "%s"' % (label, full))
            if FORBIDDEN_CHAR in v:
                errors.append('%s: forbidden U+00B7 in value at "%s"' % (label, full))
            out[full] = v
        else:
            errors.append('%s: leaf "%s" must be string, got %s' % (label, full, type(v).__name__))
    return out


def validate_locales(zh_data, en_data, nodes_data):
    errors = []

    zh_flat = flatten(zh_data, '', {}, errors, 'zh-CN')
    en_flat = flatten(en_data, '', {}, errors, 'en-US')

    zh_keys = set(zh_flat.keys())
    en_keys = set(en_flat.keys())

    missing_in_en = sorted(zh_keys - en_keys)
    missing_in_zh = sorted(en_keys - zh_keys)

    for k in missing_in_en:
        errors.append('key missing in en-US.json: %s' % k)
    for k in missing_in_zh:
        errors.append('key missing in zh-CN.json: %s' % k)

    # Check placeholder parity for shared keys
    for k in sorted(zh_keys & en_keys):
        zh_vars = set(PLACEHOLDER_RE.findall(zh_flat[k]))
        en_vars = set(PLACEHOLDER_RE.findall(en_flat[k]))
        if zh_vars != en_vars:
            errors.append(
                'placeholder mismatch at "%s": zh=%s en=%s'
                % (k, sorted(zh_vars), sorted(en_vars))
            )

    # Verify all 119 Theropod nodes have both name and summary in both locales
    node_ids = [n['id'] for n in nodes_data.get('nodes', [])]
    zh_nodes = zh_data.get('nodes', {}) if isinstance(zh_data, dict) else {}
    en_nodes = en_data.get('nodes', {}) if isinstance(en_data, dict) else {}
    for nid in node_ids:
        for loc_name, loc_nodes in (('zh-CN', zh_nodes), ('en-US', en_nodes)):
            entry = loc_nodes.get(nid)
            if not isinstance(entry, dict):
                errors.append('%s: missing node entry "%s"' % (loc_name, nid))
                continue
            if not isinstance(entry.get('name'), str) or not entry['name'].strip():
                errors.append('%s: missing/empty nodes["%s"].name' % (loc_name, nid))
            if not isinstance(entry.get('summary'), str) or not entry['summary'].strip():
                errors.append('%s: missing/empty nodes["%s"].summary' % (loc_name, nid))

    # Verify all 5 crises exist in both locales
    zh_crises = zh_data.get('crises', {}) if isinstance(zh_data, dict) else {}
    en_crises = en_data.get('crises', {}) if isinstance(en_data, dict) else {}
    for cid in REQUIRED_CRISES:
        for loc_name, loc_crises in (('zh-CN', zh_crises), ('en-US', en_crises)):
            entry = loc_crises.get(cid)
            if not isinstance(entry, dict):
                errors.append('%s: missing crisis entry "%s"' % (loc_name, cid))
                continue
            if not isinstance(entry.get('title'), str) or not entry['title'].strip():
                errors.append('%s: missing/empty crises["%s"].title' % (loc_name, cid))
            if not isinstance(entry.get('summary'), str) or not entry['summary'].strip():
                errors.append('%s: missing/empty crises["%s"].summary' % (loc_name, cid))

    # Verify all 6 clades, 5 genetic code slots, 15 genes, 6 scenarios, and historyReplay core keys
    for loc_name, loc_data in (('zh-CN', zh_data), ('en-US', en_data)):
        clades = loc_data.get('clades', {}) if isinstance(loc_data, dict) else {}
        for cid in REQUIRED_CLADES:
            entry = clades.get(cid)
            if not isinstance(entry, dict):
                errors.append('%s: missing clade entry "%s"' % (loc_name, cid))
                continue
            for field in ('name', 'latin', 'intro', 'reps'):
                if not isinstance(entry.get(field), str) or not entry[field].strip():
                    errors.append('%s: missing/empty clades["%s"].%s' % (loc_name, cid, field))

        genes = loc_data.get('genes', {}) if isinstance(loc_data, dict) else {}
        slots = genes.get('slot', {}) if isinstance(genes, dict) else {}
        for sid in REQUIRED_GENE_SLOTS:
            entry = slots.get(sid)
            if not isinstance(entry, dict):
                errors.append('%s: missing genes.slot["%s"]' % (loc_name, sid))
                continue
            for field in ('name', 'role', 'desc'):
                if not isinstance(entry.get(field), str) or not entry[field].strip():
                    errors.append('%s: missing/empty genes.slot["%s"].%s' % (loc_name, sid, field))
        for gid in REQUIRED_GENES:
            entry = genes.get(gid)
            if not isinstance(entry, dict):
                errors.append('%s: missing genes["%s"]' % (loc_name, gid))
                continue
            for field in ('name', 'desc', 'unlockHint'):
                if not isinstance(entry.get(field), str) or not entry[field].strip():
                    errors.append('%s: missing/empty genes["%s"].%s' % (loc_name, gid, field))

        scens = loc_data.get('scenarios', {}) if isinstance(loc_data, dict) else {}
        for scid in REQUIRED_SCENARIOS:
            entry = scens.get(scid)
            if not isinstance(entry, dict):
                errors.append('%s: missing scenarios["%s"]' % (loc_name, scid))
                continue
            for field in ('name', 'subtitle', 'difficultyTag', 'summary'):
                if not isinstance(entry.get(field), str) or not entry[field].strip():
                    errors.append('%s: missing/empty scenarios["%s"].%s' % (loc_name, scid, field))

        hr = loc_data.get('historyReplay', {}) if isinstance(loc_data, dict) else {}
        for field in ('diffHeadline', 'diffSummary', 'secDiff', 'secReplay', 'btnPlay', 'btnPause'):
            if not isinstance(hr.get(field), str) or not hr[field].strip():
                errors.append('%s: missing/empty historyReplay.%s' % (loc_name, field))

    stats = {
        'zh_keys': len(zh_keys),
        'en_keys': len(en_keys),
        'nodes_expected': len(node_ids),
        'nodes_zh': sum(1 for nid in node_ids if isinstance(zh_nodes.get(nid), dict)),
        'nodes_en': sum(1 for nid in node_ids if isinstance(en_nodes.get(nid), dict)),
        'crises_expected': len(REQUIRED_CRISES),
        'crises_zh': sum(1 for cid in REQUIRED_CRISES if isinstance(zh_crises.get(cid), dict)),
        'crises_en': sum(1 for cid in REQUIRED_CRISES if isinstance(en_crises.get(cid), dict)),
    }
    return errors, stats


def build_js_bundle(zh_data, en_data):
    payload = {'zh-CN': zh_data, 'en-US': en_data}
    # ensure_ascii=False keeps bundle compact and lets check_font_coverage.py audit zh-CN glyphs
    serialized = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
    header = (
        '/* Auto-generated by tools/build_i18n.py from data/i18n/zh-CN.json and en-US.json.\n'
        ' * Do not edit manually; re-run `python tools/build_i18n.py` after updating JSON sources.\n'
        ' */\n'
    )
    body = (
        "(function (root) {\n"
        "  'use strict';\n"
        "  root.MESO_I18N_DATA = " + serialized + ";\n"
        "})(typeof window !== 'undefined' ? window : globalThis);\n"
    )
    out = header + body
    if FORBIDDEN_CHAR in out:
        raise ValueError('Compiled bundle contains forbidden U+00B7 character')
    return out


def main():
    check_only = '--check' in sys.argv[1:]

    for p in (ZH_PATH, EN_PATH, NODES_PATH):
        if not os.path.isfile(p):
            print('ERROR: required file missing: %s' % p, file=sys.stderr)
            return 1

    # Also check raw JSON source files for U+00B7 before parsing
    for p in (ZH_PATH, EN_PATH):
        raw = io.open(p, 'r', encoding='utf-8').read()
        if FORBIDDEN_CHAR in raw:
            print('ERROR: forbidden U+00B7 character found in %s' % p, file=sys.stderr)
            return 1

    zh_data = load_json(ZH_PATH)
    en_data = load_json(EN_PATH)
    nodes_data = load_json(NODES_PATH)

    errors, stats = validate_locales(zh_data, en_data, nodes_data)
    if errors:
        print('i18n validation FAILED (%d errors):' % len(errors), file=sys.stderr)
        for e in errors[:50]:
            print('  - %s' % e, file=sys.stderr)
        if len(errors) > 50:
            print('  ... and %d more errors' % (len(errors) - 50), file=sys.stderr)
        return 1

    if not check_only:
        bundle = build_js_bundle(zh_data, en_data)
        os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
        with io.open(OUT_PATH, 'w', encoding='utf-8', newline='\n') as f:
            f.write(bundle)
        size_kb = len(bundle.encode('utf-8')) / 1024.0
        print(
            'OK: 100%% zh-CN / en-US key parity (%d keys, %d/%d nodes, %d/%d crises, 0 U+00B7, 0 errors) -> %s (%.1f KB)'
            % (
                stats['zh_keys'],
                stats['nodes_en'], stats['nodes_expected'],
                stats['crises_en'], stats['crises_expected'],
                os.path.relpath(OUT_PATH, ROOT),
                size_kb,
            )
        )
    else:
        print(
            'OK (check-only): 100%% zh-CN / en-US key parity (%d keys, %d/%d nodes, %d/%d crises, 0 U+00B7, 0 errors)'
            % (
                stats['zh_keys'],
                stats['nodes_en'], stats['nodes_expected'],
                stats['crises_en'], stats['crises_expected'],
            )
        )
    return 0


if __name__ == '__main__':
    sys.exit(main())
