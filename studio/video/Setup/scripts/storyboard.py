#!/usr/bin/env python3
"""Visual storyboard: one page per beat, built from the real cut and the planned composition. Stills only."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, hashlib, html, importlib.util, json, shutil, subprocess, sys
from pathlib import Path

SETUP = Path(__file__).resolve().parents[1]
ROOT = SETUP.parent


def module(name):
    spec = importlib.util.spec_from_file_location(name, SETUP / 'scripts' / f'{name}.py')
    obj = importlib.util.module_from_spec(spec); spec.loader.exec_module(obj); return obj


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def step_times(e):
    """Word times where a ready graphic's next pieces land (from --steps), excluding the exit knots."""
    knots = e.get('clock_anchors') or []
    return [float(k['at']) for k in knots[:-2]]


ENTER_WORDS = {'pop': 'pops in', 'drop': 'drops in', 'rise': 'rises in', 'stamp': 'stamps in', 'slide-left': 'slides in', 'slide-right': 'slides in', 'fade': 'fades in', 'draw': 'draws in', 'type': 'types out'}
SETTLE = {'reframe': .05, 'snap': .05, 'push': .65, 'step': .25, 'zoom': .25, 'cut': .05, 'slide': .55}


def word_at(t, words):
    near = [w for w in words if abs(float(w['start']) - t) < .03]
    return f" on “{near[0]['text'].strip(' ,.!?')}”" if near else ''


def actions(e, words):
    """Every landing moment of one effect: (time, still time, label)."""
    inp, start, end = e.get('inputs', {}), float(e['start']), float(e['end'])
    if e['id'] == 'face-reframing':
        move = inp.get('move', 'push'); out = []
        times = [start] + [float(t) for t in inp.get('step_times', [])]
        levels = inp.get('levels', [1.06, 1.12, 1.18])
        for j, t in enumerate(times):
            scale = levels[j] if move == 'step' else inp.get('scale', {'reframe': 1.06, 'snap': 1.25, 'push': 1.06, 'zoom': 1.2, 'creep': 1.14, 'cut': 1.1, 'slide': 1.22, 'pullback': 1.3}.get(move, 1.06))
            settle = (end - start) * .8 if move == 'creep' else float(inp.get('hold_seconds', .4)) + float(inp.get('in_seconds', 1.5)) if move == 'pullback' else SETTLE.get(move, .4)
            out.append((t, min(end - .05, t + settle), f"camera {move + ' level ' + str(j + 1) if move == 'step' else move} to {scale}×{word_at(t, words)}"))
        return out
    if e['id'] == 'picture-scene':
        return [(float(pc['on']), min(end - .05, float(pc['on']) + .4), f"{pc.get('label') or pc.get('content') or pc['kind']} {ENTER_WORDS.get(pc.get('enter') or ('draw' if pc['kind'] in ('check', 'arrow') else 'pop'), 'lands')}{word_at(float(pc['on']), words)}") for pc in inp.get('pieces', [])]
    steps = step_times(e)
    out = [(start, min(end - .05, (steps[0] if steps else start) + .4), f"{e['id']} arrives{word_at(start, words)}")]
    for n, t in enumerate(steps[1:] if steps else [], 2):
        out.append((t, min(end - .05, t + .4), f"{e['id']} piece {n} lands{word_at(t, words)}"))
    return out


def beat_actions(scene, effects, sounds, words):
    inside = lambda t: scene['start'] - .02 <= t < scene['end'] - .02  # boundary actions belong to the beat they open
    found = [x for e in effects for x in actions(e, words) if inside(x[0])]
    return sorted(found)


def key_times(scene, effects, sounds, words=()):
    """The picture strip: up to five stills, each just after something lands in this beat."""
    found = beat_actions(scene, effects, sounds, words)
    if not found:
        hits = [h['at'] for h in scene.get('hits', []) if scene['start'] <= h['at'] < scene['end']]
        return [(round(min(scene['end'] - .05, hits[0] + .3) if hits else (scene['start'] + scene['end']) / 2, 3), 'the performance')]
    if len(found) > 5: found = [found[round(k * (len(found) - 1) / 4)] for k in range(5)]
    picks = []
    for t, still, label in sorted(((t, min(still, scene['end'] - .05), label) for t, still, label in found), key=lambda x: x[1]):
        if picks and abs(picks[-1][0] - still) < .12: picks[-1] = (picks[-1][0], picks[-1][1] + ' + ' + label); continue
        picks.append((round(still, 3), label))
    return picks


def cue_time(cue, words):
    if 'at' in cue: return float(cue['at'])
    if isinstance(cue.get('word'), int) and 0 <= cue['word'] < len(words): return float(words[cue['word']]['start'])
    return None


def walkthrough(scene, effects, sounds, words):
    inside = lambda t: scene['start'] - .02 <= t < scene['end'] - .02
    rows = [(t, label + (f" — {e.get('purpose')}" if i == 0 and e.get('purpose') else '')) for e in effects for i, (t, _, label) in enumerate(actions(e, words)) if inside(t)]
    for cue in sounds:
        at = cue_time(cue, words)
        if at is not None and inside(at): rows.append((at, f"sound ({Path(str(cue.get('path', 'cue'))).name}): {cue.get('action', '')}".strip()))
    for h in scene.get('hits', []):
        rows.append((h['at'], f"hit word: “{h['word']}”"))
    return [f"{t:.2f}s — {text}" for t, text in sorted(rows)]


def run(a):
    w = module('workflow'); r = module('recipes'); vb = module('video-build')
    job = w.job_path(a.job); w.check_stage(job, 'direction')
    cfg = r.read(job / 'recipe.json'); design = cfg.get('design', {})
    problems = w.direction_problems(job, require_storyboard=False)
    if problems: raise ValueError('Finish the beat decisions before the storyboard:\n- ' + '\n- '.join(problems))
    hf = _platform_tools.hf_command()
    if not (SETUP / 'node_modules/hyperframes/dist/cli.js').is_file(): raise ValueError('Run setup first; the storyboard renders planned-look stills with the local engine.')
    contract = vb.preview_contract(vb.contract(job))
    total, _ = w.duration(job / 'outputs' / f'{job.name}.mp4')
    words = r.read(job / 'outputs' / f'{job.name}.transcript.json')['words']
    profile = r.read(job / 'context/Signature Style/profile.json')
    board = job / 'storyboard'; comp = board / 'composition'
    if comp.exists(): shutil.rmtree(comp)
    r.build(cfg, comp, profile, contract['width'], contract['height'], contract['fps'], total,
            job / 'outputs' / f'{job.name}.mp4', words, job, job / 'context')
    effects = list(design.get('effects', [])); sounds = list(design.get('sounds', []))
    scenes = cfg['scenes']; per_beat = [key_times(s, effects, sounds, words) for s in scenes]; keys = [t for ts in per_beat for t, _ in ts]
    version = 1
    while (board / f'storyboard-v{version}.html').exists(): version += 1
    frames = board / f'v{version}'; frames.mkdir(parents=True)
    snaps = board / '.snapshots'
    if snaps.exists(): shutil.rmtree(snaps)
    subprocess.run([*hf, 'snapshot', '--no-end', '--at', ','.join(f'{k:.3f}' for k in keys), '-o', str(snaps)], cwd=comp, check=True, capture_output=True, text=True)
    looks = sorted(snaps.glob('frame-*.png'))
    if len(looks) != len(keys): raise ValueError('Planned-look stills are missing; check the composition with the render checks.')
    pages = []
    looks = iter(looks)
    for i, (scene, times) in enumerate(zip(scenes, per_beat), 1):
        src = frames / f'beat-{i:02d}-source.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{scene["start"] + .05:.3f}', '-i', str(job / 'outputs' / f'{job.name}.mp4'), '-frames:v', '1', '-vf', 'scale=540:-2', str(src)], check=True)
        look_frames = []
        for k, (t, label) in enumerate(times, 1):
            dst = frames / f'beat-{i:02d}-look-{k}.png'; shutil.copy2(next(looks), dst); look_frames.append({'time': t, 'label': label, 'path': str(dst.relative_to(job))})
        d = scene.get('decisions', {})
        pages.append({'beat': i, 'start': scene['start'], 'end': scene['end'], 'key_time': scene['start'] + .05, 'line': scene.get('line', ''),
                      'graphic': d.get('graphic', ''), 'broll': d.get('broll', ''), 'needs': d.get('needs', ''), 'camera': d.get('camera', ''), 'sound': d.get('sound', ''), 'captions': d.get('captions', 'ordinary'),
                      'walkthrough': walkthrough(scene, effects, sounds, words), 'source_frame': str(src.relative_to(job)), 'look_frames': look_frames})
    shutil.rmtree(snaps)
    rel = lambda p: html.escape(Path(p).relative_to('storyboard').as_posix())
    direction = cfg.get('direction', {})
    body = [f"<header><h1>Storyboard v{version}</h1><p>{html.escape(direction.get('brief', ''))}</p><p>Pace: {html.escape(direction.get('pace', ''))} · Treatment: {html.escape(direction.get('treatment', 'full'))} · {len(pages)} beats · each still is the actual planned picture just after that moment lands.</p></header>"]
    for p in pages:
        steps = ''.join(f'<li>{html.escape(x)}</li>' for x in p['walkthrough']) or '<li>Hold on the performance.</li>'
        strip = f'<figure><img src="{rel(p["source_frame"])}"><figcaption>Clean frame · {p["start"]:.2f}s</figcaption></figure>' + ''.join(
            f'<figure><img src="{rel(l["path"])}"><figcaption>{l["time"]:.2f}s · {html.escape(l.get("label", ""))}</figcaption></figure>' for l in p['look_frames'])
        extra = ''.join(f'<p><b>{k}:</b> {html.escape(v)}</p>' for k, v in [('B-roll', p['broll']), ('Still needed', p['needs'])] if v)
        body.append(f"""<section data-beat="{p['beat']}"><h2>Beat {p['beat']} · {p['start']:.2f}–{p['end']:.2f}s · {p['end']-p['start']:.1f}s</h2><blockquote>{html.escape(p['line'])}</blockquote>
<div class="strip">{strip}</div>
<div class="notes"><div><h3>What happens, step by step</h3><ol>{steps}</ol></div>
<div><p><b>Graphic:</b> {html.escape(p['graphic'])}</p>{extra}<p><b>Camera:</b> {html.escape(p['camera'])}</p><p><b>Captions:</b> {html.escape(p['captions'])}</p><p><b>Sound:</b> {html.escape(p['sound'])}</p></div></div></section>""")
    page = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Storyboard v%d</title><style>'
            'body{margin:0;background:#f4f4f2;color:#202124;font:16px/1.5 system-ui,sans-serif}header,section{max-width:1180px;margin:0 auto;padding:26px 24px}'
            'section{border-top:1px solid #d6d9d5;break-inside:avoid}.strip{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin:14px 0}'
            'img{width:100%%;border-radius:8px;display:block}figure{margin:0}figcaption{font-size:13px;line-height:1.35;color:#5b6166;margin-top:4px}'
            '.notes{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:28px}'
            'h1{font-size:34px;margin:0 0 6px}h2{font-size:20px;margin:0 0 6px}h3{font-size:15px;margin:6px 0 4px}blockquote{margin:0;font-size:18px}ol{padding-left:20px;margin:0}'
            '@media(max-width:760px){.strip{grid-template-columns:repeat(2,minmax(0,1fr))}.notes{grid-template-columns:1fr}}</style><body>%s</body></html>') % (version, '\n'.join(body))
    page = module('comments').inject(page, 'storyboard', version)
    out = board / f'storyboard-v{version}.html'; out.write_text(page, encoding='utf-8'); shutil.copy2(out, board / 'index.html')
    files = {str(out.relative_to(job)): sha(out)}
    for p in pages:
        files[p['source_frame']] = sha(job / p['source_frame'])
        for l in p['look_frames']: files[l['path']] = sha(job / l['path'])
    manifest = {'version': version, 'recipe_sha256': sha(job / 'recipe.json'), 'page': str(out.relative_to(job)), 'beats': pages, 'files': files}
    (board / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'storyboard': str(out), 'beats': len(pages), 'comments': f'python3 scripts/comments.py open {job.name}  (keep running; the creator types notes per beat, then says done; read them with comments.py read {job.name})'}))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('job')
    a = p.parse_args()
    try: run(a)
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as e: sys.exit(str(getattr(e, 'stderr', '') or e))
