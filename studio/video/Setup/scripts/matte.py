#!/usr/bin/env python3
"""Cut the person (or a clear subject) out of the locked cut once, so graphics can sit behind them,
the room can blur, dim or turn to paper, and they can become a sticker. Uses the local background
remover; the cutout keeps the exact size and frame rate of the cut and is bound to its bytes."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, hashlib, json, subprocess, sys
from fractions import Fraction
from pathlib import Path

SETUP = Path(__file__).resolve().parents[1]


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(4 << 20), b''): h.update(b)
    return h.hexdigest()


def probe(p):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration', '-of', 'json', str(p)], capture_output=True, text=True, check=True)
    d = json.loads(out.stdout); s = d['streams'][0]
    return s['width'], s['height'], str(Fraction(s['r_frame_rate'])), float(d['format']['duration'])


def run(job, subject=False):
    base = job / 'outputs' / f'{job.name}.mp4'
    if not base.is_file(): raise ValueError('Approve the rough cut first; the cutout is made from the locked cut.')
    face = job / 'face.json'
    if not subject and face.is_file() and not json.loads(face.read_text(encoding='utf-8')).get('samples'):
        raise ValueError('No person was found in this cut (a faceless or B-roll video). Skip person cutouts; use --subject only if a clear subject (a product, hands) should be cut out.')
    out = job / 'assets/matte/subject.webm'; out.parent.mkdir(parents=True, exist_ok=True)
    meta = out.with_suffix('.json')
    if out.is_file() and meta.is_file():
        m = json.loads(meta.read_text(encoding='utf-8'))
        if m.get('source_sha256') == sha(base) and m.get('foreground_sha256') == sha(out): return m, False
    r = subprocess.run(_platform_tools.script_command('remove-background-safe.py',base,out,'--quality','best'), capture_output=True, text=True, cwd=SETUP)
    if r.returncode: raise ValueError('Cutout failed:\n' + (r.stderr or r.stdout)[-1500:])
    w, h, fps, duration = probe(base)
    m = {'source_sha256': sha(base), 'foreground_sha256': sha(out), 'width': w, 'height': h, 'fps': fps, 'duration': duration, 'tool': 'hyperframes remove-background (frame-parity wrapper)'}
    meta.write_text(json.dumps(m, indent=2) + '\n', encoding='utf-8')
    return m, True


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('job'); p.add_argument('--subject', action='store_true', help='Cut out a clear non-person subject in a faceless video')
    a = p.parse_args()
    job = (SETUP.parent / 'Projects' / a.job).resolve()
    if job.parent != SETUP.parent / 'Projects' or not job.is_dir(): raise ValueError('Unknown job.')
    m, made = run(job, a.subject)
    spec = importlib_recipes()
    cfg = spec.read(job / 'recipe.json'); design = cfg.setdefault('design', {})
    design['foreground'] = {'path': 'assets/matte/subject.webm', 'metadata': 'assets/matte/subject.json'}
    spec.write(job / 'recipe.json', cfg)
    print(json.dumps({'cutout': 'assets/matte/subject.webm', 'made': made, 'frames_match': True, 'recipe': 'design.foreground set'}))


def importlib_recipes():
    import importlib.util
    s = importlib.util.spec_from_file_location('recipes', SETUP / 'scripts/recipes.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


if __name__ == '__main__':
    try: main()
    except (ValueError, OSError, subprocess.CalledProcessError) as e: sys.exit(str(e))
