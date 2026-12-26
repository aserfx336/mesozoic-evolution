# -*- coding: utf-8 -*-
"""Build and validate official challenge scenarios bundle.

Reads data/scenarios.json, validates schema, engine modifier keys/bounds,
and zero U+00B7 (middle dot) invariant, then compiles:
  game/data/scenarios_data.js  (exposing window.MESO_SCENARIOS_DATA)

Usage:
  python tools/build_scenarios.py
  python tools/build_scenarios.py --check
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_PATH = os.path.join(ROOT, 'data', 'scenarios.json')
OUT_PATH = os.path.join(ROOT, 'game', 'data', 'scenarios_data.js')

FORBIDDEN_CHAR = '\u00b7'

REQUIRED_IDS = (
    'standard',
    'carnian_flood',
    'archipelago',
    'angiosperm_rev',
    'snowball_earth',
    'no_impact',
)

NUMERIC_MODIFIER_BOUNDS = {
    'startEpBonus': (-200.0, 500.0),
    'epRateMul': (0.05, 10.0),
    'crisisSurviveEpBonus': (0.0, 200.0),
    'expandCostMul': (0.1, 5.0),
    'crisisExpandCostMul': (0.1, 5.0),
    'dispCapMul': (0.1, 20.0),
    'overseasSmallMaxKg': (0.0, 1e6),
    'seaBarrierMul': (0.1, 20.0),
    'crisisDisperseFlowMul': (0.1, 10.0),
    'mutationRateMul': (0.0, 10.0),
    'refundRatio': (0.0, 1.0),
    'maxTierStep': (1.0, 10.0),
    'tierCostMul': (0.1, 5.0),
    'aridPenaltyMul': (0.0, 3.0),
    'coldShiftC': (-20.0, 30.0),
    'globalTempOffsetC': (-30.0, 30.0),
    'habFloorBonus': (-0.5, 1.0),
    'divergeCdMul': (0.1, 5.0),
    'branchEpBonusPerKin': (0.0, 1.0),
    'mvpMul': (0.0, 5.0),
    'pressDampMul': (0.0, 5.0),
    'globalWetOffset': (-1.0, 1.0),
    'diseaseMul': (0.0, 5.0),
    'giantMassPenaltyAboveKg': (0.0, 1e6),
    'giantPenaltyMul': (0.05, 3.0),
    'smallIslandBonusBelowKg': (0.0, 1e6),
    'smallBonusMul': (0.1, 5.0),
    'cretaceousHerbToothReqAfterMa': (0.0, 230.0),
    'crisisSeverityMul': (0.0, 5.0),
}

BOOL_MODIFIERS = ('disableKpgImpact',)


def check_no_forbidden(obj, path, errors):
    if isinstance(obj, str):
        if FORBIDDEN_CHAR in obj:
            errors.append('forbidden U+00B7 at %s' % path)
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            check_no_forbidden(item, '%s[%d]' % (path, idx), errors)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str) and FORBIDDEN_CHAR in k:
                errors.append('forbidden U+00B7 in key %s.%s' % (path, k))
            check_no_forbidden(v, '%s.%s' % (path, k), errors)


def validate_scenarios(data):
    errors = []
    if not isinstance(data, dict):
        return ['root must be a JSON object']

    check_no_forbidden(data, 'root', errors)

    if data.get('version') != 1:
        errors.append('root.version must be 1')

    default_id = data.get('defaultId')
    if not isinstance(default_id, str) or not default_id.strip():
        errors.append('root.defaultId must be a non-empty string')

    scenarios = data.get('scenarios')
    if not isinstance(scenarios, list) or not scenarios:
        errors.append('root.scenarios must be a non-empty list')
        return errors

    seen = set()
    for idx, sc in enumerate(scenarios):
        label = 'scenarios[%d]' % idx
        if not isinstance(sc, dict):
            errors.append('%s must be an object' % label)
            continue
        sid = sc.get('id')
        if not isinstance(sid, str) or not sid.strip():
            errors.append('%s.id must be a non-empty string' % label)
            continue
        if sid in seen:
            errors.append('duplicate scenario id "%s"' % sid)
        seen.add(sid)

        for req_str in ('name', 'enName', 'subtitle', 'era', 'difficultyTag', 'summary'):
            val = sc.get(req_str)
            if not isinstance(val, str) or not val.strip():
                errors.append('scenario "%s": missing or empty "%s"' % (sid, req_str))

        if not isinstance(sc.get('official'), bool):
            errors.append('scenario "%s": "official" must be boolean' % sid)

        rules = sc.get('rules')
        if not isinstance(rules, list) or not rules:
            errors.append('scenario "%s": "rules" must be a non-empty list' % sid)
        else:
            for r_i, rule in enumerate(rules):
                if not isinstance(rule, str) or not rule.strip():
                    errors.append('scenario "%s": rules[%d] must be non-empty string' % (sid, r_i))

        mods = sc.get('modifiers')
        if not isinstance(mods, dict):
            errors.append('scenario "%s": "modifiers" must be an object' % sid)
        else:
            for mk, mv in mods.items():
                if mk in BOOL_MODIFIERS:
                    if not isinstance(mv, bool):
                        errors.append('scenario "%s": modifier "%s" must be boolean' % (sid, mk))
                elif mk in NUMERIC_MODIFIER_BOUNDS:
                    if isinstance(mv, bool) or not isinstance(mv, (int, float)):
                        errors.append('scenario "%s": modifier "%s" must be numeric' % (sid, mk))
                    else:
                        lo, hi = NUMERIC_MODIFIER_BOUNDS[mk]
                        if mv < lo or mv > hi:
                            errors.append(
                                'scenario "%s": modifier "%s"=%r out of bounds [%r, %r]'
                                % (sid, mk, mv, lo, hi)
                            )
                else:
                    errors.append('scenario "%s": unknown modifier key "%s"' % (sid, mk))

    if isinstance(default_id, str) and default_id not in seen:
        errors.append('root.defaultId "%s" not found in scenarios' % default_id)

    for req_id in REQUIRED_IDS:
        if req_id not in seen:
            errors.append('required scenario "%s" missing' % req_id)

    return errors


def build_js_bundle(data):
    serialized = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    header = (
        '/* Auto-generated by tools/build_scenarios.py from data/scenarios.json.\n'
        ' * Do not edit manually; re-run `python tools/build_scenarios.py` after updating JSON sources.\n'
        ' */\n'
    )
    body = (
        "(function (root) {\n"
        "  'use strict';\n"
        "  root.MESO_SCENARIOS_DATA = " + serialized + ";\n"
        "})(typeof window !== 'undefined' ? window : globalThis);\n"
    )
    out = header + body
    if FORBIDDEN_CHAR in out:
        raise ValueError('Compiled scenarios bundle contains forbidden U+00B7 character')
    return out


def main():
    check_only = '--check' in sys.argv[1:]

    if not os.path.isfile(SRC_PATH):
        print('ERROR: missing source file: %s' % SRC_PATH, file=sys.stderr)
        return 1

    raw = io.open(SRC_PATH, 'r', encoding='utf-8').read()
    if FORBIDDEN_CHAR in raw:
        print('ERROR: forbidden U+00B7 found in %s' % SRC_PATH, file=sys.stderr)
        return 1

    try:
        data = json.loads(raw)
    except Exception as exc:
        print('ERROR: failed to parse %s: %s' % (SRC_PATH, exc), file=sys.stderr)
        return 1

    errors = validate_scenarios(data)
    if errors:
        print('scenarios validation FAILED (%d errors):' % len(errors), file=sys.stderr)
        for err in errors:
            print('  - %s' % err, file=sys.stderr)
        return 1

    sc_list = data['scenarios']
    official_count = sum(1 for sc in sc_list if sc.get('official'))

    if not check_only:
        bundle = build_js_bundle(data)
        os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
        with io.open(OUT_PATH, 'w', encoding='utf-8', newline='\n') as f:
            f.write(bundle)
        size_kb = len(bundle.encode('utf-8')) / 1024.0
        print(
            'OK: %d scenarios (%d official + standard, 0 U+00B7, 0 errors) -> %s (%.1f KB)'
            % (len(sc_list), official_count, os.path.relpath(OUT_PATH, ROOT), size_kb)
        )
    else:
        print(
            'OK (check-only): %d scenarios (%d official + standard, 0 U+00B7, 0 errors)'
            % (len(sc_list), official_count)
        )
    return 0


if __name__ == '__main__':
    sys.exit(main())
