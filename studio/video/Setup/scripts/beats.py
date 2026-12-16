#!/usr/bin/env python3
"""Beat-by-beat review: watch and comment per beat, and re-render only the beats that changed.

record <job> --artifact outputs/<review>.mp4   after a full 720p review render: fingerprint every beat
                                                and build review/index.html (video, beat list, comments).
update <job>                                    after changes: re-render only the changed beats (picture
                                                only), swap them into the last review and record it again.
Anything that affects the whole video (captions, style, sound, footage) still needs a full review render.
"""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, hashlib, html, importlib.util, json, os, re, shutil, subprocess, sys, tempfile, time
from datetime import datetime
from fractions import Fraction
from pathlib import Path

SETUP = Path(__file__).resolve().parents[1]


def module(name):
    spec = importlib.util.spec_from_file_location(name, SETUP / 'scripts' / f'{name}.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def digest(value): return hashlib.sha256(value if isinstance(value, bytes) else json.dumps(value, sort_keys=True).encode()).hexdigest()


def build(job, out, window=None):
    """The review composition exactly as recipes.py build --mode review makes it (optionally one window)."""
    r = module('recipes'); vb = module('video-build'); w = module('workflow'); job = Path(job).resolve()
    cfg = r.read(job / 'recipe.json'); c = vb.preview_contract(vb.contract(job))
    total, _ = w.duration(job / 'outputs' / f'{job.name}.mp4')
    profile = r.read(job / 'context/Signature Style/profile.json')
    if out.exists(): shutil.rmtree(out)
    r.build(cfg, out, profile, c['width'], c['height'], c['fps'], total, job / 'outputs' / f'{job.name}.mp4',
            r.read(job / 'outputs' / f'{job.name}.transcript.json')['words'], job, job / 'context', window=window)
    return cfg, c, total


def fingerprint(job):
    """One hash for everything that touches the whole video, and one per beat for its own graphics."""
    job = Path(job).resolve()
    with tempfile.TemporaryDirectory(dir=job) as tmp:
        comp = Path(tmp) / 'probe'; cfg, c, total = build(job, comp)
        page = (comp / 'index.html').read_text(encoding='utf-8')
        m = re.search(r'const RECIPE=(\{.*?\});\n', page, re.S)
        settings = json.loads(m[1].replace('<\\/', '</'))
        effects = settings.pop('effects', [])
        rest = page.replace(m[1], json.dumps(settings, sort_keys=True))
        files = {p.name: digest(p.read_bytes()) for p in sorted(comp.iterdir()) if p.is_file() and p.suffix == '.js'}
    whole = digest({'page': digest(rest.encode()), 'runtime': files, 'contract': c})
    fps = Fraction(c['fps']); beats = []
    for i, sc in enumerate(cfg['scenes'], 1):
        a, b = float(sc['start']), float(sc['end'])
        mine = [e for e in effects if float(e['start']) < b and float(e['end']) > a
                or (e.get('component') == 'face-reframe' and a - .13 <= float(e['end']) <= a)]
        fs, fe = round(a * fps), round(b * fps)
        beats.append({'beat': i, 'start': a, 'end': b, 'line': sc.get('line', ''), 'frames': [fs, fe], 'hash': digest(mine)})
    return whole, beats, cfg, c


def frames(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_frames', '-show_entries', 'stream=nb_read_frames,width,height,r_frame_rate', '-of', 'json', str(path)], capture_output=True, text=True, check=True)
    s = json.loads(out.stdout)['streams'][0]; return int(s['nb_read_frames']), s['width'], s['height'], Fraction(s['r_frame_rate'])


def dated(job, label):
    base = f"{datetime.now().strftime('%m-%d-%Y')}_{label}"; out = job / 'outputs' / f'{base}.mp4'; n = 2
    while out.exists(): out = job / 'outputs' / f'{base}_{n}.mp4'; n += 1
    return out


def page(job, manifest):
    review = job / 'review'; v = manifest['version']
    rows = ''.join(f"""<section data-beat="{b['beat']}"><div class="notes"><h2><button onclick="play({b['start']:.3f},{b['end']:.3f})">▶ Beat {b['beat']}</button> {b['start']:.2f}–{b['end']:.2f}s{' · re-rendered' if b['beat'] in manifest.get('rerendered', []) else ''}</h2><blockquote>{html.escape(b['line'])}</blockquote></div></section>""" for b in manifest['beats'])
    body = f"""<header><h1>Review v{v}</h1><p>Play any beat, type notes under it, then tell the chat “done”. Only the beats you change are re-rendered.</p>
<video id="v" src="v{v}.mp4" controls playsinline preload="auto"></video></header>{rows}
<script>let stop=null;const v=document.getElementById('v');function play(a,b){{v.currentTime=a;stop=b;v.play()}}v.addEventListener('timeupdate',()=>{{if(stop!==null&&v.currentTime>=stop){{v.pause();stop=null}}}});</script>"""
    doc = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Review v%d</title><style>'
           'body{margin:0;background:#f4f4f2;color:#202124;font:16px/1.5 system-ui,sans-serif}header,section{max-width:760px;margin:0 auto;padding:20px 24px}'
           'video{width:100%%;max-height:70vh;background:#000;border-radius:10px;position:sticky;top:44px;z-index:2}section{border-top:1px solid #d6d9d5}'
           'h1{font-size:30px;margin:0 0 6px}h2{font-size:18px;margin:0 0 6px}blockquote{margin:0}button{font:600 15px system-ui;padding:6px 12px;border-radius:8px;border:1px solid #b9bfba;background:#fff;cursor:pointer}'
           '</style><body>%s</body></html>') % (v, body)
    (review / 'index.html').write_text(module('comments').inject(doc, 'review', v), encoding='utf-8')


def record(job, artifact, rerendered=()):
    w = module('workflow'); w.check_stage(job, 'full')
    whole, beats, cfg, c = fingerprint(job)
    count, width, height, rate = frames(artifact)
    if (width, height, rate) != (c['width'], c['height'], Fraction(c['fps'])): raise ValueError('This is not a 720p review render at the source frame rate.')
    if abs(count - beats[-1]['frames'][1]) > 1: raise ValueError(f'The review has {count} frames but the cut has {beats[-1]["frames"][1]}; record the full review render.')
    review = job / 'review'; review.mkdir(exist_ok=True)
    old = json.loads((review / 'manifest.json').read_text(encoding='utf-8')) if (review / 'manifest.json').is_file() else {}
    version = old.get('version', 0) + 1; copy = review / f'v{version}.mp4'
    try: os.link(artifact, copy)
    except OSError: shutil.copy2(artifact, copy)
    manifest = {'version': version, 'artifact': str(artifact.relative_to(job)), 'artifact_sha256': digest(artifact.read_bytes()), 'frames': count,
                'whole': whole, 'beats': beats, 'rerendered': list(rerendered), 'recorded': datetime.now().isoformat(timespec='seconds')}
    (review / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8'); page(job, manifest)
    return manifest


def reapprove(job, note):
    """A review note is the creator's agreement to that change: refresh the storyboard and plan, record both."""
    r = module('recipes'); cfg = r.read(job / 'recipe.json')
    run = lambda *a: subprocess.run([sys.executable, str(SETUP / 'scripts' / a[0]), *a[1:]], capture_output=True, text=True, cwd=SETUP)
    out = run('storyboard.py', job.name)
    if out.returncode: raise ValueError(out.stderr.strip() or out.stdout.strip())
    opening = r.read(job / 'job.json').get('approvals', {}).get('opening', {})
    out = run('workflow.py', 'approve', job.name, 'direction', '--artifact', 'creative-plan.md', '--note', note)
    if out.returncode: raise ValueError(out.stderr.strip() or out.stdout.strip())
    if opening.get('artifact'):  # the creator is reviewing the full edit now; their accepted opening carries forward
        out = run('workflow.py', 'approve', job.name, 'opening', '--artifact', opening['artifact'], '--note', 'Carried forward at full review; accepted opening unchanged in scope. Review note: ' + note)
        if out.returncode: raise ValueError(out.stderr.strip() or out.stdout.strip())
    plan = r.read(job / 'graphics-plan.json')
    for beat, scene in zip(plan.get('beats', []), cfg['scenes']):
        d = scene.get('decisions', {})
        if d.get('graphic'): beat['visual'] = d['graphic']
        if d.get('camera'): beat['camera'] = d['camera']
        if d.get('sound'): beat['sound'] = [d['sound']]
    plan.setdefault('sfx', {})['cues'] = cfg.get('design', {}).get('sounds', [])
    plan['recipe_sha256'] = r.sha(job / 'recipe.json'); r.write(job / 'graphics-plan.json', plan)
    with open(job / 'graphics-plan.md', 'a') as f: f.write(f"\nRevision ({datetime.now().strftime('%Y-%m-%d %H:%M')}): {note}\n")
    out = run('workflow.py', 'approve', job.name, 'plan', '--artifact', 'graphics-plan.json', '--note', note)
    if out.returncode: raise ValueError(out.stderr.strip() or out.stdout.strip())


def update(job, note=None):
    w = module('workflow'); began = time.time()
    try: w.check_stage(job, 'full')
    except ValueError:
        if not note: raise ValueError('The plan changed since it was approved. Pass the creator\'s note as their agreement: beats.py update <job> --note "<their words>"')
        reapprove(job, note); w.check_stage(job, 'full')
    m = job / 'review/manifest.json'
    if not m.is_file(): raise ValueError('Record a full review first: beats.py record <job> --artifact outputs/<review>.mp4')
    last = json.loads(m.read_text(encoding='utf-8')); previous = job / last['artifact']
    if digest(previous.read_bytes()) != last['artifact_sha256']: raise ValueError('The recorded review file changed; render and record a full review.')
    whole, beats, cfg, c = fingerprint(job); total = module('workflow').duration(job / 'outputs' / f'{job.name}.mp4')[0]
    if whole != last['whole']: raise ValueError('This change affects the whole video (captions, style, sound, footage or runtime). Render the full review again (recipes.py build --mode review, then render.sh), then beats.py record.')
    if [b['frames'] for b in beats] != [b['frames'] for b in last['beats']]: raise ValueError('The beats changed length; render and record a full review.')
    changed = [b for b, o in zip(beats, last['beats']) if b['hash'] != o['hash']]
    if not changed: return print('Nothing changed in any beat; the last review is current.')
    windows = []  # neighbouring changed beats render as one slice
    for b in changed:
        if windows and windows[-1][1] == b['frames'][0]: windows[-1][1] = b['frames'][1]; windows[-1][2].append(b['beat'])
        else: windows.append([b['frames'][0], b['frames'][1], [b['beat']]])
    fps = Fraction(c['fps']); parts = []
    for fs, fe, ids in windows:
        comp = job / 'review/parts' / f'frames-{fs}-{fe}'
        build(job, comp, (float(fs / fps), min(float(fe / fps), total) - 1e-6))  # a hair short so the engine's frame count rounds to fe-fs
        env = dict(os.environ, OUTDIR=str(job / 'outputs'), LABEL=f'beats-{fs}-{fe}')
        run = subprocess.run(_platform_tools.script_command('dated-render.py',comp)+[ '--fps', c['fps'], '--quality', 'standard', '--workers', '1'], env=env, capture_output=True, text=True)
        if run.returncode: raise ValueError('Beat render failed:\n' + (run.stderr or run.stdout)[-2000:])
        part = Path(re.findall(r'RENDERED: (.+)', run.stdout)[-1].strip())
        if not fe - fs <= frames(part)[0] <= fe - fs + 1: raise ValueError(f'Beat render has the wrong length ({part.name}).')
        parts.append((fs, fe, part))
    # Swap the new frames in, keep the reviewed audio untouched, encode once.
    args = ['ffmpeg', '-v', 'error', '-y', '-i', str(previous)] + [x for _, _, p in parts for x in ('-i', str(p))]
    pieces, at = [], 0  # (source stream, start frame, end frame) in playback order; empty gaps are skipped
    for k, (fs, fe, _) in enumerate(parts):
        if fs > at: pieces.append(('0:v', at, fs))
        pieces.append((f'{k + 1}:v', None, None)); at = fe
    if at < last['frames']: pieces.append(('0:v', at, None))
    olds = [x for x in pieces if x[0] == '0:v']; graph = []
    if olds: graph.append(f'[0:v]split={len(olds)}' + ''.join(f'[o{k}]' for k in range(len(olds))) if len(olds) > 1 else '[0:v]null[o0]')
    cuts, n = [], 0
    for j, (src, a0, a1) in enumerate(pieces):
        if src == '0:v':
            graph.append(f'[o{n}]trim=start_frame={a0}' + (f':end_frame={a1}' if a1 is not None else '') + f',setpts=PTS-STARTPTS[c{j}]'); n += 1
        else:
            k = int(src.split(':')[0]) - 1; graph.append(f'[{src}]trim=end_frame={parts[k][1] - parts[k][0]},setpts=PTS-STARTPTS[c{j}]')
        cuts.append(f'[c{j}]')
    graph.append(''.join(cuts) + f'concat=n={len(cuts)}:v=1:a=0,fps={c["fps"]}[v]')
    out = dated(job, 'review')
    subprocess.run(args + ['-filter_complex', ';'.join(graph), '-map', '[v]', '-map', '0:a?', '-c:a', 'copy', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out)], check=True)
    if frames(out)[0] != last['frames']: raise ValueError('The swapped review does not match the original length; render a full review.')
    ids = [i for _, _, g in windows for i in g]; manifest = record(job, out, ids)
    print(json.dumps({'review': str(out), 'rerendered_beats': ids, 'seconds': round(time.time() - began, 1), 'page': str(job / 'review/index.html'), 'version': manifest['version']}))


def main():
    p = argparse.ArgumentParser(description=__doc__); sub = p.add_subparsers(dest='action', required=True)
    s = sub.add_parser('record'); s.add_argument('job'); s.add_argument('--artifact', required=True)
    s = sub.add_parser('update'); s.add_argument('job'); s.add_argument('--note', help="The creator's note, in their words; recorded as their agreement to the change")
    a = p.parse_args(); job = module('workflow').job_path(a.job)
    if a.action == 'record':
        art = (job / a.artifact).resolve()
        if not art.is_relative_to(job / 'outputs') or not art.is_file(): raise ValueError('Record a review render inside this job\'s outputs/.')
        m = record(job, art); print(json.dumps({'review': str(art), 'version': m['version'], 'beats': len(m['beats']), 'page': str(job / 'review/index.html')}))
    else: update(job, a.note)


if __name__ == '__main__':
    try: main()
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as e: sys.exit(str(getattr(e, 'stderr', '') or e))
