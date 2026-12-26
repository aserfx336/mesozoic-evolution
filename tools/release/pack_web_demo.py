# -*- coding: utf-8 -*-
"""Build a clean deployment-ready Web Demo bundle for Itch.io / Cloudflare Pages.

Usage:
    python tools/release/pack_web_demo.py
    python tools/release/pack_web_demo.py --zip
    python tools/release/pack_web_demo.py --out dist/web-demo --zip-path dist/mesozoic-web-demo.zip

Layout produced in dist/web-demo/:
    index.html
    game.js
    core/, data/, map/, modules/ (all game assets excluding *.miora and _tmp*)
    audio/01.ogg .. 15.ogg, audio/manifest.json (and audio/schedule.json / m4a/ if present)
    manifest.webmanifest
    icon-512.png (or icon.jpg fallback)
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GAME_DIR = ROOT / 'game'
AUDIO_DIR = ROOT / 'assets' / 'audio'
DESKTOP_ICON_PNG = ROOT / 'desktop' / 'assets' / 'icon.png'
FALLBACK_ICON_JPG = GAME_DIR / 'data' / 'icon-src.jpg'
DEFAULT_OUT_DIR = ROOT / 'dist' / 'web-demo'
DEFAULT_ZIP_PATH = ROOT / 'dist' / 'mesozoic-web-demo.zip'

EXCLUDED_DIR_NAMES = {
    '__pycache__',
    '.git',
    '.tmp',
    'node_modules',
}

EXCLUDED_FILE_NAMES = {
    '.DS_Store',
    'Thumbs.db',
    'desktop.ini',
}


def should_skip_name(name: str) -> bool:
    lower = name.lower()
    if name in EXCLUDED_DIR_NAMES or name in EXCLUDED_FILE_NAMES:
        return True
    if name.startswith('_tmp') or name.startswith('.tmp'):
        return True
    if lower.endswith('.miora') or lower.endswith('.tmp') or lower.endswith('.bak'):
        return True
    if '.bak.' in lower or lower.endswith('.pyc') or lower.endswith('.pyo'):
        return True
    return False


def copy_tree_filtered(src_root: Path, dst_root: Path) -> tuple[int, int]:
    """Copy src_root into dst_root skipping excluded temporary/editor files."""
    if not src_root.is_dir():
        raise FileNotFoundError(f'Source directory not found: {src_root}')

    file_count = 0
    total_bytes = 0
    dst_root.mkdir(parents=True, exist_ok=True)

    for dirpath, dirnames, filenames in os.walk(src_root):
        dirnames[:] = sorted(d for d in dirnames if not should_skip_name(d))
        rel_dir = Path(dirpath).relative_to(src_root)
        target_dir = dst_root / rel_dir
        target_dir.mkdir(parents=True, exist_ok=True)

        for fname in sorted(filenames):
            if should_skip_name(fname):
                continue
            src_file = Path(dirpath) / fname
            dst_file = target_dir / fname
            shutil.copy2(src_file, dst_file)
            file_count += 1
            total_bytes += dst_file.stat().st_size

    return file_count, total_bytes


def install_demo_icons(out_dir: Path) -> list[dict[str, str]]:
    """Copy the best available icon asset into out_dir and return manifest icon entries."""
    icons: list[dict[str, str]] = []
    if DESKTOP_ICON_PNG.is_file():
        dst = out_dir / 'icon-512.png'
        shutil.copy2(DESKTOP_ICON_PNG, dst)
        icons.append({
            'src': './icon-512.png',
            'sizes': '512x512',
            'type': 'image/png',
            'purpose': 'any maskable',
        })
    elif FALLBACK_ICON_JPG.is_file():
        dst = out_dir / 'icon.jpg'
        shutil.copy2(FALLBACK_ICON_JPG, dst)
        icons.append({
            'src': './icon.jpg',
            'sizes': '512x512',
            'type': 'image/jpeg',
            'purpose': 'any',
        })
    return icons


def write_web_manifest(out_dir: Path, icons: list[dict[str, str]]) -> Path:
    manifest = {
        'name': '中生代演化 — 一个物种的一亿六千万年',
        'short_name': '中生代演化',
        'description': 'Mesozoic Evolution: guide a dinosaur lineage across 162 million years of continental drift, ecosystems, and mass extinctions.',
        'start_url': './index.html',
        'scope': './',
        'display': 'standalone',
        'orientation': 'any',
        'background_color': '#070e11',
        'theme_color': '#78e6be',
        'lang': 'zh-CN',
        'categories': ['games', 'strategy', 'simulation'],
        'icons': icons,
    }
    manifest_path = out_dir / 'manifest.webmanifest'
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    return manifest_path


def create_zip_archive(out_dir: Path, zip_path: Path) -> int:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    if zip_path.exists():
        zip_path.unlink()

    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for dirpath, dirnames, filenames in os.walk(out_dir):
            dirnames.sort()
            for fname in sorted(filenames):
                full_path = Path(dirpath) / fname
                arcname = full_path.relative_to(out_dir).as_posix()
                # Store already-compressed audio formats directly for fast packing
                ext = full_path.suffix.lower()
                compress_type = zipfile.ZIP_STORED if ext in {'.ogg', '.m4a', '.mp3', '.jpg', '.jpeg', '.webp', '.png', '.woff2'} else zipfile.ZIP_DEFLATED
                zf.write(full_path, arcname=arcname, compress_type=compress_type)

    return zip_path.stat().st_size


def verify_output(out_dir: Path) -> list[str]:
    errors: list[str] = []
    required = [
        out_dir / 'index.html',
        out_dir / 'game.js',
        out_dir / 'manifest.webmanifest',
        out_dir / 'audio' / 'manifest.json',
    ]
    for p in required:
        if not p.is_file():
            errors.append(f'Missing required output file: {p}')

    manifest_file = out_dir / 'audio' / 'manifest.json'
    if manifest_file.is_file():
        tracks = json.loads(manifest_file.read_text(encoding='utf-8'))
        for entry in tracks:
            tid = entry.get('id')
            if tid:
                ogg_path = out_dir / 'audio' / f'{tid}.ogg'
                if not ogg_path.is_file():
                    errors.append(f'Missing audio track: {ogg_path}')

    # Verify excluded patterns did not leak into output
    for dirpath, dirnames, filenames in os.walk(out_dir):
        for name in list(dirnames) + list(filenames):
            if name.lower().endswith('.miora') or name.startswith('_tmp'):
                errors.append(f'Excluded file leaked into bundle: {Path(dirpath) / name}')

    return errors


def build_web_demo(out_dir: Path, make_zip: bool, zip_path: Path) -> int:
    out_dir = out_dir.resolve()
    zip_path = zip_path.resolve()

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    game_files, game_bytes = copy_tree_filtered(GAME_DIR, out_dir)
    audio_files, audio_bytes = copy_tree_filtered(AUDIO_DIR, out_dir / 'audio')
    icons = install_demo_icons(out_dir)
    manifest_path = write_web_manifest(out_dir, icons)

    errors = verify_output(out_dir)
    if errors:
        for err in errors:
            print(f'[pack_web_demo] ERROR: {err}', file=sys.stderr)
        return 1

    icon_bytes = sum((out_dir / entry['src'].lstrip('./')).stat().st_size for entry in icons)
    total_files = game_files + audio_files + len(icons) + 1
    total_mb = (game_bytes + audio_bytes + icon_bytes + manifest_path.stat().st_size) / (1024 * 1024)
    print(f'[pack_web_demo] Output directory: {out_dir}')
    print(f'[pack_web_demo] Game files: {game_files} ({game_bytes / (1024 * 1024):.2f} MB)')
    print(f'[pack_web_demo] Audio files: {audio_files} ({audio_bytes / (1024 * 1024):.2f} MB)')
    print(f'[pack_web_demo] Manifest: {manifest_path.name} (icons: {len(icons)})')
    print(f'[pack_web_demo] Total bundled: {total_files} files ({total_mb:.2f} MB)')

    if make_zip:
        zip_bytes = create_zip_archive(out_dir, zip_path)
        print(f'[pack_web_demo] Zip archive: {zip_path} ({zip_bytes / (1024 * 1024):.2f} MB)')

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description='Package Mesozoic Evolution Web Demo (dist/web-demo/) for Itch.io / Cloudflare Pages.'
    )
    parser.add_argument(
        '--out',
        type=Path,
        default=DEFAULT_OUT_DIR,
        help='Output directory (default: dist/web-demo)',
    )
    parser.add_argument(
        '--zip',
        action='store_true',
        help='Also create dist/mesozoic-web-demo.zip archive',
    )
    parser.add_argument(
        '--zip-path',
        type=Path,
        default=None,
        help='Custom zip output path (automatically enables zip creation)',
    )
    args = parser.parse_args()
    make_zip = bool(args.zip or args.zip_path is not None)
    zip_path = args.zip_path if args.zip_path is not None else DEFAULT_ZIP_PATH
    return build_web_demo(args.out, make_zip, zip_path)


if __name__ == '__main__':
    raise SystemExit(main())
