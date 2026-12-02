#!/usr/bin/env python3
"""Check final export geometry/cadence against the original primary footage."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def probe(path):
    result = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_streams', '-of', 'json', str(path)], check=True, capture_output=True, text=True)
    stream = json.loads(result.stdout)['streams'][0]
    width, height = stream['width'], stream['height']
    rotation = stream.get('tags', {}).get('rotate', 0)
    for side in stream.get('side_data_list', []):
        rotation = side.get('rotation', rotation)
    if round(float(rotation)) % 180:
        width, height = height, width
    fps = Fraction(stream['r_frame_rate'])
    if fps <= 0:
        raise ValueError(f'Cannot determine frame rate: {path}')
    return width, height, fps, stream


def expected_media(job):
    """One source of truth for builders, previews and the final-export guard."""
    job = Path(job).resolve()
    settings_path = job / 'export-settings.json'
    settings = json.loads(settings_path.read_text(encoding='utf-8')) if settings_path.exists() else {}
    source = settings.get('primary_source')
    if source:
        sources = [(job / source).resolve()]
    else:
        cuts_path = job / 'transcript/cuts.json'
        clips = set()
        if cuts_path.exists():
            clips = {segment['clip'] for segment in json.loads(cuts_path.read_text(encoding='utf-8'))['segments']}
        sources = [job / 'raw' / clip for clip in sorted(clips)]
        if not sources:
            sources = sorted(p for p in (job / 'raw').glob('*')
                             if p.suffix.lower() in {'.mp4', '.mov', '.mkv', '.webm', '.m4v'})
    expected = None
    if sources:
        geometries = {probe(p)[:3] for p in sources}
        if len(geometries) != 1:
            raise ValueError('Mixed source formats: declare primary_source in export-settings.json.')
        expected = next(iter(geometries))
    override = settings.get('approved_override')
    if override:
        if not str(override.get('user_instruction', '')).strip():
            raise ValueError('Export override requires the explicit user instruction.')
        expected = int(override['width']), int(override['height']), Fraction(str(override['fps']))
    elif not sources and settings.get('mode') == 'generated':
        expected = int(settings['width']), int(settings['height']), Fraction(str(settings['fps']))
    if expected is None:
        raise ValueError('No original source found. Declare primary_source, or generated-video export settings.')
    return expected, sources, bool(override)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--job-dir', required=True, type=Path)
    parser.add_argument('--artifact', required=True, type=Path)
    args = parser.parse_args()
    expected, sources, override = expected_media(args.job_dir)
    width, height, fps, stream = probe(args.artifact)
    actual = width, height, fps
    if actual != expected:
        raise ValueError(f'Export mismatch: expected {expected[0]}x{expected[1]} at {expected[2]} fps; '
                         f'got {width}x{height} at {fps} fps. Rebuild from original footage.')
    average = Fraction(stream.get('avg_frame_rate', '0/1'))
    if average != fps:
        raise ValueError(f'Final cadence is inconsistent: nominal {fps}, average {average} fps.')
    print(f'EXPORT MEDIA PASS: {width}x{height} at {fps} fps' +
          (' (explicit approved override)' if override else ' (matches original)' if sources else ' (generated)'))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, ZeroDivisionError, KeyError, IndexError, OSError, subprocess.CalledProcessError) as error:
        print(f'EXPORT MEDIA FAIL: {error}', file=sys.stderr)
        sys.exit(1)
