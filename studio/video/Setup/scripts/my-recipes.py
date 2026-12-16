#!/usr/bin/env python3
"""Your own recipes, scenes and go-tos, next to the recipe menu.

  my-recipes.py serve [--port N] [--no-browser]    open the recipe menu with saving on ("open the recipes")
  my-recipes.py brief                              the creator's go-tos, saved recipes and scenes, for planning
  my-recipes.py list                               names only
  my-recipes.py add-scene <image-or-video> --name Desk [--at SECONDS]
  my-recipes.py check                              validate every saved file

A scene is a still of a place the creator films (a photo, or a frame from one of their videos) with
their head measured and, when the local background remover is installed, a cutout so text can sit
behind them. A saved recipe is a recipe placed on one of those scenes, stored as a small JSON file.
A go-to is a recipe (built-in or saved) the editor uses on every video for consistency.

Everything is saved in Recipes/My recipes/ and Recipes/My scenes/. Those folders belong to the
creator: kit updates never include or replace their contents.
"""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools  # noqa: F401
import argparse, base64, json, os, re, shutil, subprocess, sys, tempfile, threading, time, webbrowser
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

SETUP = Path(__file__).resolve().parents[1]
ROOT = SETUP.parent
RECIPES = Path(os.environ.get('MY_RECIPES_ROOT') or ROOT / 'Recipes')   # override only for tests
MINE = RECIPES / 'My recipes'
SCENES = RECIPES / 'My scenes'
GOTOS = MINE / 'go-tos.json'
CATALOG = ROOT / 'Recipes/recipes.json'
LAYOUTS = ROOT / 'Recipes/starting-layouts.json'
PROFILE = ROOT / 'Signature Style/profile.json'
FONT_DIRS = [SETUP / 'assets/fonts', ROOT / 'Signature Style/fonts']
FACE_MODEL = SETUP / '.setup/face/face_detection_yunet_2023mar.onnx'
FORMAT = 1
W, H = 1080, 1920
ONE_PER_GROUP = {'openings', 'captions', 'color'}   # only one caption style or opening look can run at once
# Instagram Reels interface on a 1080x1920 frame (Setup/references/planning.md): top bar 220, caption/music band 450 at the
# bottom, 35 at each side, and the like/comment/share column, the right 135 px from y 1160 down to the caption band.
SAFE = {'top': 220, 'bottom': 450, 'left': 35, 'right': 35, 'buttons_w': 135, 'buttons_top': 1160}
SAFE_TEXT = (f"keep words out of the top {SAFE['top']}px, the bottom {SAFE['bottom']}px and {SAFE['left']}px at each side, "
             f"and out of the like/comment/share column (the right {SAFE['buttons_w']}px from y{SAFE['buttons_top']} down)")
ROLES = {'display', 'caption', 'body', 'hand'}
# Piece types the builder places (mirrors PIECES in Recipes/my-recipes.js). A card is a plain shape; add new kinds in both places.
KINDS = ('title', 'caption', 'card')
COLORS = {'text', 'ink', 'accent', 'background'}
LIMIT = 40_000_000
lock = threading.Lock()


def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')


def slug(name):
    s = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')[:48]
    return s or 'untitled'


def read_json(p, default=None):
    try: return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError): return default


def write_json(p, data):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + '.tmp'); tmp.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8'); tmp.replace(p)


def catalog():
    d = read_json(CATALOG, {'groups': [], 'recipes': []})
    return {r['id']: r for r in d['recipes']}, [g['id'] for g in d['groups']]


def profile():
    p = read_json(PROFILE, {}) or {}
    c = p.get('colors') or {}
    fonts = p.get('fonts') or {}
    def font(key, weight):
        f = fonts.get(key) or {}
        path = f.get('path') or ''
        return {'family': f.get('family') or 'system-ui', 'weight': int(f.get('weight') or weight), 'file': Path(path).name if path else ''}
    return {
        'colors': {'text': c.get('text_on_footage') or '#FFFFFF', 'ink': c.get('ink') or '#202124', 'accent': c.get('accent') or '#59636E', 'background': c.get('background') or '#F4F4F2'},
        'fonts': {'display': font('display', 700), 'caption': font('captions', 700), 'body': font('body', 400)}
    }


# ---------------------------------------------------------------- scenes
def scene_dirs():
    return sorted([d for d in SCENES.iterdir() if (d / 'scene.json').is_file()], key=lambda d: d.name) if SCENES.is_dir() else []


def scenes():
    out = []
    for d in scene_dirs():
        s = read_json(d / 'scene.json', {})
        s['id'] = d.name
        out.append(s)
    return out


def ffmpeg():
    return shutil.which('ffmpeg') or 'ffmpeg'


def normalize_still(src, dst, at=None):
    """Any photo or video frame -> a 1080x1920 vertical JPEG (fills the frame, centered)."""
    args = [ffmpeg(), '-v', 'error', '-y']
    if at is not None: args += ['-ss', str(float(at))]
    args += ['-i', str(src), '-frames:v', '1', '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}', '-q:v', '3', str(dst)]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode or not Path(dst).is_file(): raise ValueError('Could not read that picture or video: ' + (r.stderr.strip()[-200:] or 'unknown format'))


def add_scene(src, name, at=None, process=True, background=False):
    name = (name or '').strip()[:40]
    if not name: raise ValueError('Give the scene a name, like Desk or Kitchen.')
    with lock:
        taken = {s.get('name', '').lower() for s in scenes()}
        if name.lower() in taken: raise ValueError(f'You already have a scene called {name}.')
        base, sid, k = slug(name), slug(name), 2
        while (SCENES / sid).exists(): sid = f'{base}-{k}'; k += 1
        d = SCENES / sid; d.mkdir(parents=True)
    try:
        normalize_still(src, d / 'still.jpg', at)
    except Exception:
        shutil.rmtree(d, ignore_errors=True); raise
    write_json(d / 'scene.json', {'format': FORMAT, 'name': name, 'still': 'still.jpg', 'cutout': None, 'cutout_status': 'working' if process else 'none',
                                  'head': None, 'head_source': None, 'added': now()})
    if process:
        if background: threading.Thread(target=process_scene, args=(sid,), daemon=True).start()
        else: process_scene(sid)
    return sid


def detect_head(still):
    """Find the face with the kit's face model and widen it to the whole head. None if unavailable."""
    try:
        import cv2
    except ImportError:
        return None
    if not FACE_MODEL.is_file(): return None
    img = cv2.imread(str(still))
    if img is None: return None
    h, w = img.shape[:2]; scale = min(1, 640 / max(w, h)); sw, sh = round(w * scale), round(h * scale)
    det = cv2.FaceDetectorYN_create(str(FACE_MODEL), '', (sw, sh), .6)
    _, faces = det.detect(cv2.resize(img, (sw, sh)))
    if faces is None or not len(faces): return None
    x, y, fw, fh = [float(v) / scale for v in max((f[:4] for f in faces), key=lambda f: f[2] * f[3])]
    return {'x': round(x - fw * .12), 'y': round(y - fh * .38), 'w': round(fw * 1.24), 'h': round(fh * 1.38)}


def head_from_cutout(cutout):
    """No face model? The top of the cutout is the top of the head; its width a little lower is the head's width."""
    sw, sh = W // 4, H // 4
    r = subprocess.run([ffmpeg(), '-v', 'error', '-i', str(cutout), '-vf', f'alphaextract,scale={sw}:{sh}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True)
    a = r.stdout
    if r.returncode or len(a) != sw * sh: return None
    rows = [a[y * sw:(y + 1) * sw] for y in range(sh)]
    top = next((y for y, row in enumerate(rows) if sum(1 for v in row if v > 128) >= 3), None)
    if top is None or top > sh * .8: return None
    xs = [x for y in range(top, min(sh, top + 40)) for x, v in enumerate(rows[y]) if v > 128]
    if not xs: return None
    x0, x1 = min(xs) * 4, (max(xs) + 1) * 4
    w = x1 - x0
    if not 60 <= w <= W * .7: return None
    return {'x': x0, 'y': top * 4, 'w': w, 'h': round(w * 1.3)}


def process_scene(sid):
    d = SCENES / sid; meta = read_json(d / 'scene.json', {})
    head = detect_head(d / 'still.jpg')
    if head: meta.update(head=head, head_source='auto')
    write_json(d / 'scene.json', meta)
    remover = SETUP / 'scripts/remove-background-safe.py'
    status = 'failed'
    try:
        r = subprocess.run([sys.executable, str(remover), str(d / 'still.jpg'), str(d / 'cutout.png')], capture_output=True, text=True, timeout=600)
        status = 'ready' if r.returncode == 0 and (d / 'cutout.png').is_file() else 'failed'
    except (OSError, subprocess.TimeoutExpired):
        status = 'failed'
    meta = read_json(d / 'scene.json', {})
    meta.update(cutout='cutout.png' if status == 'ready' else None, cutout_status=status)
    if status == 'ready' and not meta.get('head'):
        guess = head_from_cutout(d / 'cutout.png')
        if guess: meta.update(head=guess, head_source='cutout')
    write_json(d / 'scene.json', meta)


def set_head(sid, box):
    d = SCENES / sid
    if not (d / 'scene.json').is_file(): raise ValueError('Unknown scene.')
    try: box = {k: int(round(float(box[k]))) for k in ('x', 'y', 'w', 'h')}
    except (KeyError, TypeError, ValueError): raise ValueError('Head outline needs x, y, w and h.')
    if not (40 <= box['w'] <= W and 40 <= box['h'] <= H and -W < box['x'] < W and -H < box['y'] < H): raise ValueError('That head outline is off the picture.')
    meta = read_json(d / 'scene.json', {}); meta.update(head=box, head_source='manual'); write_json(d / 'scene.json', meta)


def delete_scene(sid):
    d = SCENES / sid
    if not (d / 'scene.json').is_file() or d.parent != SCENES: raise ValueError('Unknown scene.')
    shutil.rmtree(d)


# ---------------------------------------------------------------- saved recipes
def saved():
    if not MINE.is_dir(): return []
    out = []
    for p in sorted(MINE.glob('*.json')):
        if p.name == 'go-tos.json': continue
        r = read_json(p)
        if isinstance(r, dict): r['id'] = p.stem; out.append(r)
    return out


def clean_layer(l):
    if not isinstance(l, dict): raise ValueError('Bad layer.')
    def num(k, lo, hi, default=0):
        v = l.get(k, default)
        if not isinstance(v, (int, float)) or not lo <= v <= hi: raise ValueError(f'Layer {k} is out of range.')
        return round(float(v), 2)
    out = {
        'text': str(l.get('text', ''))[:400], 'kind': l.get('kind') if l.get('kind') in KINDS else 'title',
        'role': l.get('role') if l.get('role') in ROLES else 'display',
        'color': l.get('color') if l.get('color') in COLORS else 'ink',
        'accent': l.get('accent') if l.get('accent') in COLORS or l.get('accent') == 'same' else 'same',
        'align': l.get('align') if l.get('align') in ('left', 'center', 'right') else 'center',
        'x': num('x', -2000, 3000), 'y': num('y', -2000, 4000), 'w': num('w', 20, 3000, 900), 'size': num('size', 8, 800, 96),
        'rot': num('rot', -45, 45), 'z': 'behind' if l.get('z') == 'behind' else 'front',
        'anchor': 'head' if l.get('anchor') == 'head' else 'screen', 'shadow': bool(l.get('shadow'))
    }
    if out['kind'] == 'card':
        out.update(text='', h=num('h', 20, 4000, 400), radius=num('radius', 0, 500, 36), opacity=num('opacity', .1, 1, 1))
    # measured where the letters actually sit (the text box can be wider than the words), for safe-area checks
    ink = l.get('ink')
    if isinstance(ink, dict) and all(isinstance(ink.get(k), (int, float)) for k in ('x', 'y', 'w', 'h')) and 0 < ink['w'] < 4000 and 0 < ink['h'] < 4000:
        out['ink'] = {k: round(float(ink[k])) for k in ('x', 'y', 'w', 'h')}
    return out


def zone_warnings(l):
    """Where a placed piece runs into Instagram's interface (needs the measured height saved with it)."""
    ink = l.get('ink')
    if not ink: return []
    x0, y0, x1, y1, w = ink['x'], ink['y'], ink['x'] + ink['w'], ink['y'] + ink['h'], []
    if y0 < SAFE['top']: w.append('runs into the top bar')
    if y1 > H - SAFE['bottom']: w.append('runs under the caption and music at the bottom')
    if x1 > W - SAFE['buttons_w'] and y1 > SAFE['buttons_top'] and y0 < H - SAFE['bottom']: w.append('runs under the like, comment and share buttons')
    elif x1 > W - SAFE['right']: w.append('runs past the right edge')
    if x0 < SAFE['left']: w.append('runs past the left edge')
    return w


def save_recipe(data, replace=None):
    recipes, groups = catalog()
    name = str(data.get('name') or '').strip()[:60]
    if not name: raise ValueError('Give your recipe a name.')
    src = data.get('from')
    if src is not None and src not in recipes: raise ValueError('Unknown starting recipe.')
    group = recipes[src]['group'] if src else data.get('group')
    if group not in groups: raise ValueError('Pick what kind of recipe this is.')
    frame = data.get('frame') or {}
    scene = frame.get('scene') or 'sketch'
    if scene != 'sketch' and not (SCENES / scene / 'scene.json').is_file(): raise ValueError('Unknown scene.')
    zoom = frame.get('zoom', 1)
    if not isinstance(zoom, (int, float)) or not 1 <= zoom <= 2.5: raise ValueError('Framing is out of range.')
    layers = frame.get('layers') or []
    if not isinstance(layers, list) or not 0 < len(layers) <= 20: raise ValueError('A recipe needs between 1 and 20 pieces.')
    with lock:
        others = [r for r in saved() if r['id'] != replace]
        if name.lower() in {r.get('name', '').lower() for r in others}: raise ValueError(f'You already have a recipe called “{name}”.')
        if name.lower() in {r['name'].lower() for r in recipes.values()}: raise ValueError(f'“{name}” is a built-in recipe name. Pick a name of your own.')
        if replace:
            if not (MINE / f'{replace}.json').is_file(): raise ValueError('That recipe no longer exists.')
            rid = replace; created = read_json(MINE / f'{rid}.json', {}).get('created') or now()
        else:
            base = rid = slug(name); k = 2
            while (MINE / f'{rid}.json').exists() or rid == 'go-tos': rid = f'{base}-{k}'; k += 1
            created = now()
        record = {'format': FORMAT, 'name': name, 'from': src, 'group': group,
                  'frame': {'scene': scene, 'zoom': round(float(zoom), 3), 'layers': [clean_layer(l) for l in layers]},
                  'created': created, 'updated': now()}
        write_json(MINE / f'{rid}.json', record)
    if data.get('goto'): set_goto('mine:' + rid, True)
    return rid


def delete_recipe(rid):
    p = MINE / f'{rid}.json'
    if rid == 'go-tos' or p.parent != MINE or not p.is_file(): raise ValueError('Unknown recipe.')
    p.unlink(); set_goto('mine:' + rid, False)


# ---------------------------------------------------------------- go-tos
def gotos():
    d = read_json(GOTOS, {}) or {}
    keys = [k for k in d.get('gotos', []) if isinstance(k, str)]
    return [k for k in keys if group_of(k)]


def group_of(key):
    recipes, _ = catalog()
    kind, _, ident = key.partition(':')
    if kind == 'recipe' and ident in recipes: return recipes[ident]['group']
    if kind == 'mine':
        r = read_json(MINE / f'{ident}.json') if re.fullmatch(r'[a-z0-9-]+', ident or '') else None
        if isinstance(r, dict): return r.get('group')
    return None


def set_goto(key, on):
    with lock:
        current = gotos()
        if not on: current = [k for k in current if k != key]
        else:
            g = group_of(key)
            if not g: raise ValueError('Unknown recipe.')
            if g in ONE_PER_GROUP: current = [k for k in current if group_of(k) != g]
            if key not in current: current.append(key)
        write_json(GOTOS, {'format': FORMAT, 'gotos': current, 'updated': now()})
    return current


# ---------------------------------------------------------------- state + brief
def state():
    return {'format': FORMAT, 'safe': SAFE, 'profile': profile(), 'scenes': scenes(), 'recipes': saved(), 'gotos': gotos(), 'one_per_group': sorted(ONE_PER_GROUP)}


SKETCH_HEAD = {'x': 410, 'y': 630, 'w': 260, 'h': 300}


def head_of(scene_id, zoom=1):
    """The head box as it sits in the frame at this framing (the shot scales around the head's center)."""
    h = SKETCH_HEAD if scene_id == 'sketch' else (read_json(SCENES / scene_id / 'scene.json', {}) or {}).get('head')
    if not h: return None
    cx, cy = h['x'] + h['w'] / 2, h['y'] + h['h'] / 2
    return {'x': cx + (h['x'] - cx) * zoom, 'y': cy + (h['y'] - cy) * zoom, 'w': h['w'] * zoom, 'h': h['h'] * zoom}


def describe_layer(l, head):
    ink = l.get('ink')
    where = (f"{'sits' if l['kind'] == 'card' else 'letters'} at x{ink['x']} y{ink['y']} {ink['w']}x{ink['h']}" if ink else f"box x{round(l['x'])} y{round(l['y'])} w{round(l['w'])}")
    warn = zone_warnings(l)
    rel = ''
    if head:
        if l['y'] < head['y']: rel = f"; top edge {round(head['y'] - l['y'])}px above the top of the head"
        elif l['y'] > head['y'] + head['h']: rel = f"; {round(l['y'] - head['y'] - head['h'])}px below the chin"
        else: rel = '; level with the head'
    callout = '' if l.get('accent', 'same') == 'same' else f", *word* in {l['accent']}"
    if l['kind'] == 'card':
        see = '' if l.get('opacity', 1) >= 1 else f", {round(l['opacity'] * 100)}% see-through"
        what = f"card: {l['color']} fill, {round(l['w'])}x{round(l['h'])}, corners {round(l.get('radius', 0))}px{see}{', soft shadow' if l.get('shadow') else ''}, {where}"
    else:
        what = f"{l['kind']} “{l['text'].replace(chr(10), ' / ')}”: {l['role']} font, {round(l['size'])}px, {l['color']}{callout}, {l['align']}, {where}"
    return (f"{what}"
            f"{', tilted ' + str(l['rot']) + '°' if l.get('rot') else ''}, {'behind the creator' if l['z'] == 'behind' else 'in front'}, "
            f"{'follows the head' if l['anchor'] == 'head' else 'fixed on screen'}{rel}"
            + (f". WARNING: {'; '.join(warn)} (Instagram Reels: {SAFE_TEXT}); move it or ask the creator" if warn else ''))


def brief():
    recipes, _ = catalog(); mine = {r['id']: r for r in saved()}; keys = gotos()
    lines = ['MY RECIPES (Recipes/My recipes, Recipes/My scenes). Coordinates are 1080x1920 pixels.']
    if not keys: lines.append('Go-tos: none yet. Recommend from the content and the creator\'s style as usual.')
    else:
        lines.append('Go-tos: use these on every video for consistency; everything else stays open, beat by beat.')
        for k in keys:
            kind, _, ident = k.partition(':')
            if kind == 'recipe': r = recipes[ident]; lines.append(f"- {r['name']} ({r['group']}, built-in, as described in Recipes/recipes.json)")
            else:
                r = mine[ident]; f = r['frame']; base = recipes.get(r.get('from') or '', {}).get('name', 'blank')
                lines.append(f"- {r['name']} ({r['group']}, saved recipe from {base}, designed on scene {f['scene']} at {f['zoom']}x):")
                lines += [f"    {describe_layer(l, head_of(f['scene'], f['zoom']))}" for l in f['layers']]
    extra = [r for r in mine.values() if 'mine:' + r['id'] not in keys]
    if extra: lines.append('Other saved versions (use when the creator names them): ' + ', '.join(r['name'] for r in extra))
    sc = scenes()
    if sc: lines.append('Scenes: ' + '; '.join(f"{s['id']} “{s.get('name')}” head {s['head'] if s.get('head') else 'not set'}, cutout {s.get('cutout_status')}" for s in sc))
    lines.append(f"Instagram Reels safe area (Setup/references/planning.md): {SAFE_TEXT}.")
    lines.append('Fonts and colors are roles from Signature Style/profile.json (display, caption, body; text, ink, accent, background). '
                 '“Follows the head” pieces move with the measured head on other shots and framings; swap in the real words and keep the placement.')
    return '\n'.join(lines)


def check():
    problems = []
    recipes, groups = catalog()
    for r in saved():
        if r.get('format') != FORMAT: problems.append(f"{r['id']}: unknown format {r.get('format')}")
        if r.get('from') and r['from'] not in recipes: problems.append(f"{r['id']}: started from a recipe that no longer exists ({r['from']}); it still works on its own")
        if r.get('group') not in groups: problems.append(f"{r['id']}: unknown kind {r.get('group')}")
        sc = (r.get('frame') or {}).get('scene')
        if sc and sc != 'sketch' and not (SCENES / sc / 'scene.json').is_file(): problems.append(f"{r['id']}: its scene “{sc}” was removed; it opens on the sketch")
    raw = (read_json(GOTOS, {}) or {}).get('gotos', [])
    for k in raw:
        if not group_of(k): problems.append(f'go-to {k} points at a recipe that no longer exists')
    for s in scenes():
        if not (SCENES / s['id'] / 'still.jpg').is_file(): problems.append(f"scene {s['id']}: still missing")
    return problems


# ---------------------------------------------------------------- local page server
def serve(port=0, open_browser=True):
    if not (RECIPES / 'index.html').is_file(): raise ValueError('Recipe menu missing. Run recipe-menu.py build first.')
    MINE.mkdir(parents=True, exist_ok=True); SCENES.mkdir(parents=True, exist_ok=True)

    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *a, **k): super().__init__(*a, directory=str(RECIPES), **k)
        def log_message(self, *a): pass
        def end_headers(self):
            self.send_header('Cache-Control', 'no-store'); super().end_headers()
        def reply(self, data, code=200):
            body = json.dumps(data).encode()
            self.send_response(code); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            path = unquote(self.path.split('?')[0])
            if path == '/api/state': return self.reply(state())
            if path.startswith('/kit-fonts/'):
                name = path.rsplit('/', 1)[-1]
                if re.fullmatch(r'[\w .-]+\.(otf|ttf|woff2?)', name):
                    for d in FONT_DIRS:
                        f = d / name
                        if f.is_file():
                            data = f.read_bytes(); self.send_response(200); self.send_header('Content-Type', 'font/' + f.suffix[1:]); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data); return
                return self.send_error(404)
            if path == '/': self.path = '/index.html'
            return super().do_GET()
        def do_POST(self):
            size = int(self.headers.get('Content-Length') or 0)
            if not 0 < size <= LIMIT: return self.reply({'error': 'That file is too big. Try a smaller photo.'}, 413)
            try: data = json.loads(self.rfile.read(size))
            except ValueError: return self.reply({'error': 'Bad request.'}, 400)
            try:
                path = self.path.split('?')[0]
                if path == '/api/recipe': rid = save_recipe(data, data.get('replace')); return self.reply({'saved': rid, 'state': state()})
                if path == '/api/recipe/delete': delete_recipe(str(data.get('id'))); return self.reply({'state': state()})
                if path == '/api/goto': set_goto(str(data.get('key')), bool(data.get('on'))); return self.reply({'state': state()})
                if path == '/api/scene':
                    m = re.match(r'data:image/[\w.+-]+;base64,(.*)$', str(data.get('image') or ''), re.S)
                    if not m: raise ValueError('Pick a photo (JPG, PNG or HEIC).')
                    with tempfile.TemporaryDirectory() as tmp:
                        src = Path(tmp) / 'upload'; src.write_bytes(base64.b64decode(m.group(1)))
                        sid = add_scene(src, data.get('name'), background=True)
                    return self.reply({'saved': sid, 'state': state()})
                if path == '/api/scene/head': set_head(str(data.get('id')), data.get('head') or {}); return self.reply({'state': state()})
                if path == '/api/scene/delete': delete_scene(str(data.get('id'))); return self.reply({'state': state()})
            except (ValueError, OSError) as e:
                return self.reply({'error': str(e)}, 400)
            self.reply({'error': 'Unknown request.'}, 404)

    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    url = f'http://127.0.0.1:{server.server_address[1]}/'
    print(json.dumps({'menu': url, 'saves_to': [str(MINE), str(SCENES)], 'stop': 'Ctrl-C'}), flush=True)
    if open_browser: threading.Thread(target=lambda: (time.sleep(.4), webbrowser.open(url)), daemon=True).start()
    server.serve_forever()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='action', required=True)
    s = sub.add_parser('serve'); s.add_argument('--port', type=int, default=0); s.add_argument('--no-browser', action='store_true')
    sub.add_parser('brief'); sub.add_parser('list'); sub.add_parser('check')
    s = sub.add_parser('add-scene'); s.add_argument('source'); s.add_argument('--name', required=True); s.add_argument('--at', type=float); s.add_argument('--skip-cutout', action='store_true')
    a = p.parse_args()
    if a.action == 'serve': return serve(a.port, not a.no_browser)
    if a.action == 'brief': return print(brief())
    if a.action == 'list':
        keys = set(gotos())
        for r in saved(): print(('★ ' if 'mine:' + r['id'] in keys else '  ') + f"{r['name']}  ({r['group']})")
        for k in keys:
            if k.startswith('recipe:'): print('★ ' + catalog()[0][k[7:]]['name'] + '  (built-in)')
        for s_ in scenes(): print(f"scene: {s_.get('name')}  head {'set' if s_.get('head') else 'not set'}, cutout {s_.get('cutout_status')}")
        return
    if a.action == 'check':
        problems = check()
        for x in problems: print('-', x)
        return print('My recipes OK.' if not problems else f'{len(problems)} note(s) above; nothing was changed.')
    if a.action == 'add-scene':
        src = Path(a.source).expanduser()
        if not src.is_file(): raise ValueError('No file at ' + str(src))
        sid = add_scene(src, a.name, a.at, process=not a.skip_cutout)
        s_ = read_json(SCENES / sid / 'scene.json', {})
        print(json.dumps({'scene': sid, 'head': s_.get('head'), 'cutout': s_.get('cutout_status')}))


if __name__ == '__main__':
    try: main()
    except (ValueError, OSError, KeyError) as e: sys.exit(str(e))
    except KeyboardInterrupt: pass
