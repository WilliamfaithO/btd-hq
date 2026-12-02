#!/usr/bin/env python3
"""The recipe menu: a visual page of named editing recipes, each with the kit build it starts from.

  recipe-menu.py open             open the menu with saving on ("open the recipes"); keeps running until Ctrl-C
  recipe-menu.py open --file      open Recipes/index.html as a plain file (browse-only, nothing saves)
  recipe-menu.py find <name>      look up a recipe the creator named; prints its look, use and starting builds
  recipe-menu.py list             every recipe name, by group
  recipe-menu.py build            regenerate Recipes/index.html from Recipes/recipes.json
  recipe-menu.py check            validate names and builds, and confirm the page matches the JSON

Recipes are starting points, not presets: adapt each one to the creator's footage, words and style.
"""
import argparse, json, re, sys, webbrowser
from pathlib import Path

SETUP = Path(__file__).resolve().parents[1]
ROOT = SETUP.parent
DATA = ROOT / 'Recipes/recipes.json'
PAGE = ROOT / 'Recipes/index.html'
TEMPLATE = SETUP / 'templates/recipe-menu.html'
CATALOG = SETUP / 'recipes/effects-catalog.json'
EFFECTS = SETUP / 'scripts/effects.py'
TAGS = {'film it': 's', 'illustration': 'i'}


def load():
    return json.loads(DATA.read_text(encoding='utf-8'))


def norm(text):
    return re.sub(r'[^a-z0-9 ]+', '', text.lower().replace('-', ' ')).split()


def render(data):
    rows = [[r['group'], r['id'], r['name'], r['see'], r['use_when'], r['you_need'], r['how'], ''.join(TAGS[t] for t in r.get('tags', []))] for r in data['recipes']]
    groups = [[g['id'], g['name'], g['blurb']] for g in data['groups']]
    dump = '[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in rows) + ']'
    return TEMPLATE.read_text(encoding='utf-8').replace('__GROUPS__', json.dumps(groups, ensure_ascii=False)).replace('__RECIPES__', dump)


def camera_moves():
    m = re.search(r"CAMERA_MOVES=\{([^}]*)\}", EFFECTS.read_text(encoding='utf-8'))
    return set(re.findall(r"'([a-z]+)'", m.group(1))) if m else set()


def problems(data):
    out, ids = [], {e['id'] for e in json.loads(CATALOG.read_text(encoding='utf-8'))['effects']}
    moves, core, groups = camera_moves(), set(data.get('core', {})), {g['id'] for g in data['groups']}
    seen = {}
    for r in data['recipes']:
        key = ' '.join(norm(r['name']))
        if key in seen:
            out.append(f'"{r["name"]}" sounds the same as "{seen[key]}"; every name must be unique.')
        seen[key] = r['name']
        if r['group'] not in groups:
            out.append(f'{r["name"]}: unknown group {r["group"]}.')
        if not r.get('builds_with') and not r.get('custom'):
            out.append(f'{r["name"]}: name a starting build or mark it custom.')
        for b in r.get('builds_with', []):
            ok = b in ids or b in core or (b.startswith('camera:') and b[7:] in moves)
            if not ok:
                out.append(f'{r["name"]}: "{b}" is not a kit build, a camera move or a core ingredient.')
        for t in r.get('tags', []):
            if t not in TAGS:
                out.append(f'{r["name"]}: unknown tag {t}.')
    return out


def find(data, words):
    q = norm(' '.join(words))
    if not q:
        return []
    exact = [r for r in data['recipes'] if norm(r['name']) == q]
    if exact:
        return exact
    scored = []
    for r in data['recipes']:
        name = set(norm(r['name']))
        hits = sum(1 for w in q if w in name or w.rstrip('s') in name)
        if hits:
            scored.append((hits / max(len(name), len(q)), r))
    scored.sort(key=lambda x: -x[0])
    return [r for s, r in scored if s == scored[0][0]] if scored else []


def describe(r, data):
    lines = [f"{r['name']}  ({r['group']})", f"  What you see: {r['see']}", f"  Use it when: {r['use_when']}", f"  You need: {r['you_need']}", f"  How it's built: {r['how']}"]
    for b in r.get('builds_with', []):
        if b.startswith('camera:'):
            lines.append(f"  Starts from: face-reframing move \"{b[7:]}\" (Recipes/effects/face-reframing.md, Setup/references/camera-words.md)")
        elif b in data.get('core', {}):
            lines.append(f"  Starts from: {b}: {data['core'][b]}")
        else:
            lines.append(f"  Starts from: {b} (Recipes/effects/{b}.md; effects.py show {b})")
    if r.get('custom'):
        lines.append('  No close kit build: author a new construction in the same engine, using the closest build above as the base.')
    if r.get('tags'):
        lines.append('  Tags: ' + ', '.join(r['tags']) + ('. Label illustrations honestly; never pass them off as real proof.' if 'illustration' in r['tags'] else ''))
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    o = sub.add_parser('open'); o.add_argument('--file', action='store_true'); o.add_argument('--port', type=int, default=0)
    sub.add_parser('list'); sub.add_parser('build'); sub.add_parser('check')
    f = sub.add_parser('find'); f.add_argument('name', nargs='+')
    a = ap.parse_args()
    data = load()
    if a.cmd == 'open':
        if not PAGE.is_file():
            sys.exit('Recipes/index.html is missing; run recipe-menu.py build.')
        if a.file:
            webbrowser.open(PAGE.resolve().as_uri())
            return print(f'Opened the recipe menu (browse-only): {PAGE}')
        # My recipes, scenes and go-tos save through a small helper on this computer (scripts/my-recipes.py).
        import importlib.util
        spec = importlib.util.spec_from_file_location('my_recipes', SETUP / 'scripts/my-recipes.py')
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        try: mod.serve(a.port, True)
        except KeyboardInterrupt: pass
    elif a.cmd == 'list':
        names = {g['id']: g['name'] for g in data['groups']}
        for g in data['groups']:
            print(f"{names[g['id']]}: " + ', '.join(r['name'] for r in data['recipes'] if r['group'] == g['id']))
    elif a.cmd == 'find':
        hits = find(data, a.name)
        if not hits:
            sys.exit(f'No recipe called "{" ".join(a.name)}". Run recipe-menu.py list, or treat it as the creator\'s own description.')
        if len(hits) > 1:
            print('More than one recipe matches; ask which one the creator means:\n')
        print('\n\n'.join(describe(r, data) for r in hits))
    elif a.cmd == 'build':
        bad = problems(data)
        if bad:
            sys.exit('\n'.join(bad))
        PAGE.write_text(render(data), encoding='utf-8')
        print(f'Built {PAGE} with {len(data["recipes"])} recipes.')
    elif a.cmd == 'check':
        bad = problems(data)
        if not PAGE.is_file() or PAGE.read_text(encoding='utf-8') != render(data):
            bad.append('Recipes/index.html does not match Recipes/recipes.json; run recipe-menu.py build.')
        if bad:
            sys.exit('\n'.join(bad))
        print(f'Recipe menu OK: {len(data["recipes"])} recipes, unique names, every build exists, page up to date.')


if __name__ == '__main__':
    main()
