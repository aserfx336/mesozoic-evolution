# -*- coding: utf-8 -*-
"""Batch-convert assets/audio/*.ogg to AAC .m4a (96k) for iOS Capacitor support,
and validate assets/audio/manifest.json + assets/audio/schedule.json integrity.

Usage:
    python tools/convert_audio_m4a.py --check
    python tools/convert_audio_m4a.py
    python tools/convert_audio_m4a.py --bitrate 96k --force
    python tools/convert_audio_m4a.py --ids 01 14 15
"""
import argparse
import io
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(ROOT, 'assets', 'audio')
MANIFEST_PATH = os.path.join(AUDIO_DIR, 'manifest.json')
SCHEDULE_PATH = os.path.join(AUDIO_DIR, 'schedule.json')
DEFAULT_OUT_DIR = os.path.join(AUDIO_DIR, 'm4a')

REQUIRED_MOODS = (
    'menu',
    'triassic',
    'jurassic',
    'cretaceous',
    'crisis',
    'kpg',
    'civilization',
)
EXPECTED_TRACK_IDS = ['%02d' % i for i in range(1, 16)]
MIDDLE_DOT = '\u00b7'


def read_json(path, label, errors):
    if not os.path.isfile(path):
        errors.append('Missing %s: %s' % (label, path))
        return None, ''
    raw = io.open(path, 'r', encoding='utf-8').read()
    if MIDDLE_DOT in raw:
        errors.append('%s contains forbidden middle-dot U+00B7 character' % label)
    try:
        return json.loads(raw), raw
    except Exception as exc:
        errors.append('Invalid JSON in %s: %s' % (label, exc))
        return None, raw


def validate_assets(audio_dir=AUDIO_DIR, out_dir=DEFAULT_OUT_DIR):
    """Verify all 15 .ogg files match manifest.json and schedule.json."""
    errors = []
    warnings = []

    manifest_path = os.path.join(audio_dir, 'manifest.json')
    schedule_path = os.path.join(audio_dir, 'schedule.json')

    manifest, _ = read_json(manifest_path, 'manifest.json', errors)
    schedule, _ = read_json(schedule_path, 'schedule.json', errors)

    man_by_id = {}
    if isinstance(manifest, list):
        if len(manifest) != len(EXPECTED_TRACK_IDS):
            errors.append(
                'manifest.json expected %d tracks, found %d'
                % (len(EXPECTED_TRACK_IDS), len(manifest))
            )
        for idx, item in enumerate(manifest):
            if not isinstance(item, dict):
                errors.append('manifest.json[%d] is not an object' % idx)
                continue
            tid = str(item.get('id', '')).strip()
            title = str(item.get('title', '')).strip()
            dur = item.get('dur')
            if not tid:
                errors.append('manifest.json[%d] missing id' % idx)
                continue
            if tid in man_by_id:
                errors.append('Duplicate track id in manifest.json: %s' % tid)
            man_by_id[tid] = item
            if not title:
                errors.append('manifest.json track %s missing title' % tid)
            if not isinstance(dur, (int, float)) or dur <= 0:
                errors.append('manifest.json track %s has invalid dur: %r' % (tid, dur))
    elif manifest is not None:
        errors.append('manifest.json must be a JSON array')

    # Check all 15 expected IDs exist in manifest and on disk as .ogg
    ogg_found = []
    for tid in EXPECTED_TRACK_IDS:
        if tid not in man_by_id:
            errors.append('manifest.json missing expected track id %s' % tid)
        ogg_path = os.path.join(audio_dir, '%s.ogg' % tid)
        if not os.path.isfile(ogg_path):
            errors.append('Missing audio file: %s' % ogg_path)
        elif os.path.getsize(ogg_path) <= 0:
            errors.append('Empty audio file: %s' % ogg_path)
        else:
            ogg_found.append(tid)

    # Detect unexpected extra .ogg files not listed in manifest.json
    if os.path.isdir(audio_dir):
        for fn in sorted(os.listdir(audio_dir)):
            if fn.lower().endswith('.ogg'):
                stem = os.path.splitext(fn)[0]
                if stem not in man_by_id:
                    errors.append('Unlisted .ogg file not in manifest.json: %s' % fn)

    # Validate schedule.json against manifest.json
    sched_tracks = {}
    referenced_ids = set()
    if isinstance(schedule, dict):
        moods = schedule.get('moods')
        tracks = schedule.get('tracks')

        if not isinstance(moods, dict):
            errors.append('schedule.json missing "moods" object')
        else:
            for mood in REQUIRED_MOODS:
                if mood not in moods:
                    errors.append('schedule.json missing required mood: %s' % mood)
                    continue
                tlist = moods[mood]
                if not isinstance(tlist, list) or not tlist:
                    errors.append('schedule.json mood "%s" must be a non-empty list' % mood)
                    continue
                for ref in tlist:
                    sref = str(ref)
                    referenced_ids.add(sref)
                    if sref not in man_by_id:
                        errors.append(
                            'schedule.json mood "%s" references unknown track id "%s"'
                            % (mood, sref)
                        )

        if not isinstance(tracks, list):
            errors.append('schedule.json missing "tracks" array')
        else:
            for idx, item in enumerate(tracks):
                if not isinstance(item, dict):
                    errors.append('schedule.json tracks[%d] is not an object' % idx)
                    continue
                tid = str(item.get('id', '')).strip()
                if not tid:
                    errors.append('schedule.json tracks[%d] missing id' % idx)
                    continue
                if tid in sched_tracks:
                    errors.append('Duplicate track id in schedule.json: %s' % tid)
                sched_tracks[tid] = item

                expected_file = '%s.ogg' % tid
                expected_m4a = '%s.m4a' % tid
                if item.get('file') != expected_file:
                    errors.append(
                        'schedule.json track %s file mismatch: got %r, expected %r'
                        % (tid, item.get('file'), expected_file)
                    )
                if item.get('m4a') != expected_m4a:
                    errors.append(
                        'schedule.json track %s m4a mismatch: got %r, expected %r'
                        % (tid, item.get('m4a'), expected_m4a)
                    )

                man_item = man_by_id.get(tid)
                if not man_item:
                    errors.append('schedule.json track %s not found in manifest.json' % tid)
                else:
                    if item.get('title') != man_item.get('title'):
                        errors.append(
                            'schedule.json track %s title mismatch: %r vs %r'
                            % (tid, item.get('title'), man_item.get('title'))
                        )
                    if abs(float(item.get('dur') or 0) - float(man_item.get('dur') or 0)) > 0.01:
                        errors.append(
                            'schedule.json track %s dur mismatch: %r vs %r'
                            % (tid, item.get('dur'), man_item.get('dur'))
                        )

        for tid in EXPECTED_TRACK_IDS:
            if tid not in sched_tracks:
                errors.append('schedule.json tracks[] missing id %s' % tid)
            if tid not in referenced_ids:
                errors.append('schedule.json moods do not reference track id %s' % tid)
    elif schedule is not None:
        errors.append('schedule.json must be a JSON object')

    # Check existing .m4a conversions (informational)
    m4a_existing = []
    for tid in EXPECTED_TRACK_IDS:
        p = os.path.join(out_dir, '%s.m4a' % tid)
        if os.path.isfile(p) and os.path.getsize(p) > 0:
            m4a_existing.append(tid)

    return {
        'ok': len(errors) == 0,
        'errors': errors,
        'warnings': warnings,
        'manifest_tracks': man_by_id,
        'ogg_count': len(ogg_found),
        'schedule_tracks': len(sched_tracks),
        'mood_referenced': len(referenced_ids),
        'm4a_count': len(m4a_existing),
    }


def find_ffmpeg(explicit_path=None):
    if explicit_path:
        if os.path.isfile(explicit_path):
            return explicit_path
        found = shutil.which(explicit_path)
        return found
    return shutil.which('ffmpeg')


def print_missing_ffmpeg():
    print('[convert_audio_m4a] ERROR: ffmpeg was not found on PATH.', file=sys.stderr)
    print('  Install ffmpeg to convert .ogg tracks to iOS-compatible AAC .m4a:', file=sys.stderr)
    print('    Windows: winget install Gyan.FFmpeg  (or choco install ffmpeg)', file=sys.stderr)
    print('    macOS:   brew install ffmpeg', file=sys.stderr)
    print('    Linux:   sudo apt install ffmpeg', file=sys.stderr)
    print('  Or pass --ffmpeg <path/to/ffmpeg> explicitly.', file=sys.stderr)


def convert_tracks(ids, audio_dir, out_dir, ffmpeg_bin, bitrate='96k', force=False):
    os.makedirs(out_dir, exist_ok=True)
    converted = 0
    skipped = 0
    failed = 0

    for tid in ids:
        src = os.path.join(audio_dir, '%s.ogg' % tid)
        dst = os.path.join(out_dir, '%s.m4a' % tid)
        if not os.path.isfile(src):
            print('  [SKIP] %s.ogg not found' % tid, file=sys.stderr)
            failed += 1
            continue

        if (
            not force
            and os.path.isfile(dst)
            and os.path.getsize(dst) > 0
            and os.path.getmtime(dst) >= os.path.getmtime(src)
        ):
            print('  [KEEP] %s -> %s (up to date)' % (os.path.basename(src), dst))
            skipped += 1
            continue

        cmd = [
            ffmpeg_bin,
            '-y',
            '-hide_banner',
            '-loglevel', 'error',
            '-i', src,
            '-vn',
            '-c:a', 'aac',
            '-b:a', bitrate,
            '-movflags', '+faststart',
            dst,
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0 or not os.path.isfile(dst) or os.path.getsize(dst) <= 0:
            err_msg = (res.stderr or '').strip() or ('exit code %d' % res.returncode)
            print('  [FAIL] %s -> %s: %s' % (os.path.basename(src), dst, err_msg), file=sys.stderr)
            failed += 1
            continue

        src_kb = os.path.getsize(src) / 1024.0
        dst_kb = os.path.getsize(dst) / 1024.0
        print('  [OK]   %s (%.0f KB) -> %s (%.0f KB, AAC %s)'
              % (os.path.basename(src), src_kb, os.path.basename(dst), dst_kb, bitrate))
        converted += 1

    return converted, skipped, failed


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Validate assets/audio tracks and batch-convert .ogg to AAC .m4a for iOS.'
    )
    parser.add_argument(
        '--check',
        action='store_true',
        help='Dry-run check: verify all 15 .ogg files match manifest.json and schedule.json.',
    )
    parser.add_argument(
        '--audio-dir',
        default=AUDIO_DIR,
        help='Directory containing manifest.json, schedule.json, and *.ogg (default: assets/audio).',
    )
    parser.add_argument(
        '--out-dir',
        default=None,
        help='Output directory for .m4a files (default: <audio-dir>/m4a).',
    )
    parser.add_argument(
        '--bitrate',
        default='96k',
        help='AAC target bitrate for ffmpeg (default: 96k).',
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Overwrite existing .m4a files even when up to date.',
    )
    parser.add_argument(
        '--ffmpeg',
        default=None,
        help='Explicit path to ffmpeg executable.',
    )
    parser.add_argument(
        '--ids',
        nargs='+',
        default=None,
        help='Optional subset of track IDs to convert (e.g. --ids 01 14 15).',
    )
    args = parser.parse_args(argv)

    audio_dir = os.path.abspath(args.audio_dir)
    out_dir = os.path.abspath(args.out_dir) if args.out_dir else os.path.join(audio_dir, 'm4a')

    report = validate_assets(audio_dir=audio_dir, out_dir=out_dir)
    ffmpeg_bin = find_ffmpeg(args.ffmpeg)

    print('[convert_audio_m4a] Validation summary:')
    print('  audio_dir:        %s' % audio_dir)
    print('  ogg tracks:       %d / %d' % (report['ogg_count'], len(EXPECTED_TRACK_IDS)))
    print('  schedule tracks:  %d / %d' % (report['schedule_tracks'], len(EXPECTED_TRACK_IDS)))
    print('  mood coverage:    %d / %d unique tracks' % (report['mood_referenced'], len(EXPECTED_TRACK_IDS)))
    print('  m4a present:      %d / %d (%s)' % (report['m4a_count'], len(EXPECTED_TRACK_IDS), out_dir))
    print('  ffmpeg:           %s' % (ffmpeg_bin if ffmpeg_bin else 'NOT FOUND'))

    if not report['ok']:
        print('[convert_audio_m4a] VALIDATION FAILED (%d issue(s)):' % len(report['errors']), file=sys.stderr)
        for err in report['errors']:
            print('  - %s' % err, file=sys.stderr)
        return 1

    print('[convert_audio_m4a] OK: all 15 .ogg files match manifest.json and schedule.json.')
    if args.check:
        return 0

    if not ffmpeg_bin:
        print_missing_ffmpeg()
        return 2

    target_ids = []
    if args.ids:
        for raw_id in args.ids:
            tid = raw_id.strip()
            if tid.isdigit() and len(tid) == 1:
                tid = '0' + tid
            if tid not in report['manifest_tracks']:
                print('[convert_audio_m4a] ERROR: unknown track id "%s"' % raw_id, file=sys.stderr)
                return 1
            target_ids.append(tid)
    else:
        target_ids = list(EXPECTED_TRACK_IDS)

    print('[convert_audio_m4a] Converting %d track(s) to AAC %s -> %s'
          % (len(target_ids), args.bitrate, out_dir))
    converted, skipped, failed = convert_tracks(
        target_ids,
        audio_dir=audio_dir,
        out_dir=out_dir,
        ffmpeg_bin=ffmpeg_bin,
        bitrate=args.bitrate,
        force=args.force,
    )
    print('[convert_audio_m4a] Done: converted=%d skipped=%d failed=%d'
          % (converted, skipped, failed))
    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
