#!/usr/bin/env python3
"""Update this kit from a newer download without losing the creator's work.

  update.py <new kit .zip or folder>            show what would change (nothing is written)
  update.py <new kit .zip or folder> --apply    update, keeping a backup of everything it replaces
  update.py <new .zip> --kit <their kit folder>  first update from a kit that doesn't have this helper yet (2.0.2 and
                                                 earlier): run it from inside the unzipped new version

It replaces only the kit's own files, the ones listed in the new download's MANIFEST.json, and checks
each against its recorded fingerprint first. It never replaces or deletes the creator's work:
  - Projects/, Raw/, Recipes/My recipes/, Recipes/My scenes/   (only adds a missing README)
  - Signature Style/   (style, fonts, learning, saved animations: only adds files that don't exist yet)
Kit files the creator edited are still updated, but their version is saved first and listed, so the
editor can bring their changes back. Every replaced or removed file goes to
Setup/.update-backups/<date-time>/ so the update can be undone by copying it back.
"""
import argparse, hashlib, json, shutil, sys, tempfile, zipfile
from datetime import datetime
from pathlib import Path

SETUP = Path(__file__).resolve().parents[1]
ROOT = SETUP.parent
OWNED = ('Projects/', 'Raw/', 'Recipes/My recipes/', 'Recipes/My scenes/')   # the creator's work: never replaced or deleted
KEEP_THEIRS = ('Signature Style/',)                                         # the creator's style: new files added, existing kept


def digest(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def read_manifest(kit):
    p = Path(kit) / 'MANIFEST.json'
    if not p.is_file(): return None
    m = json.loads(p.read_text(encoding='utf-8'))
    if not isinstance(m.get('files'), dict): raise ValueError(f'{p} has no file list.')
    return m


def safe_name(name):
    parts = Path(name).parts
    return bool(parts) and not Path(name).is_absolute() and '..' not in parts and not name.startswith(('/', '\\'))


def find_kit(source, tmp):
    """A .zip or a folder -> the folder that holds the new kit's MANIFEST.json."""
    source = Path(source).expanduser().resolve()
    if source.is_file() and zipfile.is_zipfile(source):
        with zipfile.ZipFile(source) as z:
            for n in z.namelist():
                if not safe_name(n): raise ValueError(f'Unsafe path inside the download: {n}')
            z.extractall(tmp)
        source = Path(tmp)
    if not source.is_dir(): raise ValueError(f'Not a kit download: {source}')
    for cand in [source, *sorted(p.parent for p in source.glob('*/MANIFEST.json'))]:
        if (cand / 'MANIFEST.json').is_file(): return cand
    raise ValueError('No MANIFEST.json in that download. Point to the new kit .zip or its "AI Video Editor" folder.')


def plan(root, new_kit):
    root, new_kit = Path(root), Path(new_kit)
    if root.resolve() == new_kit.resolve(): raise ValueError('That is this kit. Point to the new download.')
    new = read_manifest(new_kit); old = read_manifest(root)
    old_files = (old or {}).get('files', {})
    steps = {'update': [], 'add': [], 'remove': [], 'edited': [], 'kept': [], 'same': 0}
    for name, sha in sorted(new['files'].items()):
        if not safe_name(name): raise ValueError(f'Unsafe path in the new MANIFEST.json: {name}')
        src = new_kit / name
        if not src.is_file() or digest(src) != sha: raise ValueError(f'The download is incomplete or changed: {name}. Download it again.')
        dst = root / name
        if name.startswith(OWNED) or name.startswith(KEEP_THEIRS):
            if dst.exists(): steps['kept'].append(name)
            else: steps['add'].append(name)
            continue
        if not dst.exists(): steps['add'].append(name); continue
        here = digest(dst)
        if here == sha: steps['same'] += 1; continue
        steps['update'].append(name)
        if name not in old_files or here != old_files[name]: steps['edited'].append(name)
    for name, sha in sorted(old_files.items()):
        if name in new['files'] or not safe_name(name) or name.startswith(OWNED + KEEP_THEIRS): continue
        p = root / name
        if not p.is_file(): continue
        if digest(p) == sha: steps['remove'].append(name)
        else: steps['kept'].append(name)   # the kit dropped it, but the creator changed it: leave it
    version = lambda k: (Path(k) / 'VERSION').read_text().strip() if (Path(k) / 'VERSION').is_file() else '?'
    return {'from': version(root), 'to': version(new_kit), 'root': str(root), 'new_kit': str(new_kit), **steps}


def apply(p, stamp=None):
    root, new_kit = Path(p['root']), Path(p['new_kit'])
    backup = root / 'Setup/.update-backups' / (stamp or datetime.now().strftime('%Y-%m-%d_%H%M%S'))
    for name in p['update'] + p['remove']:
        src = root / name
        if src.is_file(): (backup / name).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, backup / name)
    for name in p['update'] + p['add']:
        dst = root / name; dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_name(dst.name + '.updating'); shutil.copy2(new_kit / name, tmp); tmp.replace(dst)
    for name in p['remove']: (root / name).unlink()
    if (root / 'MANIFEST.json').is_file():
        backup.mkdir(parents=True, exist_ok=True); shutil.copy2(root / 'MANIFEST.json', backup / 'MANIFEST.json')
    shutil.copy2(new_kit / 'MANIFEST.json', root / 'MANIFEST.json')
    return backup


def older(a, b):
    """True when version a is older than version b (2.0.10 > 2.0.9)."""
    num = lambda v: [int(x) for x in __import__('re').findall(r'\d+', v)]
    return bool(num(a)) and bool(num(b)) and num(a) < num(b)


def report(p, applied=None):
    lines = [f"Kit {p['from']} → {p['to']}" + ('' if applied else '  (preview: nothing written yet)')]
    if older(p['to'], p['from']): lines.append(f"  WARNING: this download ({p['to']}) is older than your kit ({p['from']}). Updating would undo newer changes; check you have the latest download.")
    lines.append(f"  {len(p['update'])} kit files updated, {len(p['add'])} added, {len(p['remove'])} removed, {p['same']} already current.")
    if p['kept']: lines.append(f"  Kept yours, untouched: {len(p['kept'])} files in your style, projects, recipes and scenes (or files you changed that the new kit dropped).")
    if p['edited']:
        lines.append('  You had changed these kit files; the new version replaces them and your version is saved in the backup:')
        lines += [f'    - {n}' for n in p['edited']]
    if applied: lines.append(f'  Backup of everything replaced or removed: {applied}')
    else: lines.append('  Run again with --apply to update.')
    return '\n'.join(lines)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('source', help='the new kit .zip, or its "AI Video Editor" folder')
    a.add_argument('--apply', action='store_true', help='write the update (default: preview only)')
    a.add_argument('--kit', help='the kit to update (default: the kit this script is in)')
    args = a.parse_args()
    kit = Path(args.kit).expanduser().resolve() if args.kit else ROOT
    if not (kit / 'Setup').is_dir() or not (kit / 'Recipes').is_dir(): raise ValueError(f'Not an AI Video Editor kit folder: {kit}')
    with tempfile.TemporaryDirectory() as tmp:
        p = plan(kit, find_kit(args.source, tmp))
        if not args.apply: return print(report(p))
        print(report(p, apply(p)))


if __name__ == '__main__':
    try: main()
    except (ValueError, OSError, zipfile.BadZipFile) as e: sys.exit(str(e))
