"""Kit updates keep the creator's work (synthetic kits only)."""
import hashlib, importlib.util, json, shutil, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path

SETUP = Path(__file__).resolve().parents[1]
SCRIPT = SETUP / 'scripts/update.py'
spec = importlib.util.spec_from_file_location('kit_update', SCRIPT)
U = importlib.util.module_from_spec(spec); spec.loader.exec_module(U)


def make_kit(root, files, version):
    root.mkdir(parents=True)
    for name, text in files.items():
        p = root / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)
    (root / 'VERSION').write_text(version)
    listed = dict(files, VERSION=version)
    (root / 'MANIFEST.json').write_text(json.dumps({'version': version, 'files': {n: hashlib.sha256(t.encode()).hexdigest() for n, t in listed.items()}}))


OLD = {'Setup/scripts/a.py': 'v1', 'Setup/SKILL.md': 's1', 'Recipes/recipes.json': 'r1', 'Signature Style/profile.json': 'p1',
       'Recipes/My recipes/README.md': 'm1', 'Setup/scripts/gone.py': 'g', 'Setup/scripts/gone-edited.py': 'ge'}
NEW = {'Setup/scripts/a.py': 'v2', 'Setup/SKILL.md': 's2', 'Recipes/recipes.json': 'r1', 'Signature Style/profile.json': 'p2',
       'Signature Style/new-guide.md': 'n', 'Recipes/My recipes/README.md': 'm2', 'Recipes/My scenes/README.md': 'sc', 'Setup/scripts/new.py': 'n'}


class KitUpdate(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()); self.kit = self.tmp / 'mine'; self.new = self.tmp / 'download' / 'AI Video Editor'
        make_kit(self.kit, OLD, '2.0.1'); make_kit(self.new, NEW, '2.1.0')
        # the creator's own work and edits
        (self.kit / 'Signature Style/profile.json').write_text('my style')
        (self.kit / 'Recipes/My recipes/big-word.json').write_text('{"name": "Big word"}')
        (self.kit / 'Recipes/My scenes/desk').mkdir(parents=True); (self.kit / 'Recipes/My scenes/desk/still.jpg').write_bytes(b'jpg')
        (self.kit / 'Projects/my-video/raw').mkdir(parents=True); (self.kit / 'Projects/my-video/raw/take.mp4').write_bytes(b'video')
        (self.kit / 'Setup/SKILL.md').write_text('s1 plus my own rule')
        (self.kit / 'Setup/scripts/gone-edited.py').write_text('ge, changed by me')

    def tearDown(self): shutil.rmtree(self.tmp, ignore_errors=True)

    def test_preview_writes_nothing_and_lists_what_changes(self):
        p = U.plan(self.kit, self.new)
        self.assertEqual((p['from'], p['to']), ('2.0.1', '2.1.0'))
        self.assertEqual(p['update'], ['Setup/SKILL.md', 'Setup/scripts/a.py', 'VERSION'])
        self.assertEqual(p['edited'], ['Setup/SKILL.md'])
        self.assertEqual(sorted(p['add']), ['Recipes/My scenes/README.md', 'Setup/scripts/new.py', 'Signature Style/new-guide.md'])
        self.assertEqual(p['remove'], ['Setup/scripts/gone.py'])
        self.assertIn('Signature Style/profile.json', p['kept']); self.assertIn('Setup/scripts/gone-edited.py', p['kept'])
        self.assertEqual((self.kit / 'Setup/scripts/a.py').read_text(), 'v1')
        self.assertIn('preview: nothing written yet', U.report(p))

    def test_apply_keeps_the_creators_work_and_backs_up_what_it_replaces(self):
        backup = U.apply(U.plan(self.kit, self.new), stamp='test')
        k = self.kit
        self.assertEqual((k / 'Setup/scripts/a.py').read_text(), 'v2')
        self.assertEqual((k / 'Setup/SKILL.md').read_text(), 's2')
        self.assertEqual((backup / 'Setup/SKILL.md').read_text(), 's1 plus my own rule', 'their edited version is saved')
        self.assertEqual((k / 'Signature Style/profile.json').read_text(), 'my style', 'style is never overwritten')
        self.assertEqual((k / 'Signature Style/new-guide.md').read_text(), 'n', 'new style files are added')
        self.assertEqual((k / 'Recipes/My recipes/README.md').read_text(), 'm1')
        self.assertEqual((k / 'Recipes/My recipes/big-word.json').read_text(), '{"name": "Big word"}')
        self.assertEqual((k / 'Recipes/My scenes/desk/still.jpg').read_bytes(), b'jpg')
        self.assertEqual((k / 'Recipes/My scenes/README.md').read_text(), 'sc')
        self.assertEqual((k / 'Projects/my-video/raw/take.mp4').read_bytes(), b'video')
        self.assertFalse((k / 'Setup/scripts/gone.py').exists()); self.assertEqual((backup / 'Setup/scripts/gone.py').read_text(), 'g')
        self.assertEqual((k / 'Setup/scripts/gone-edited.py').read_text(), 'ge, changed by me', 'a dropped file they changed stays')
        self.assertEqual(json.loads((k / 'MANIFEST.json').read_text())['version'], '2.1.0')
        self.assertEqual(U.plan(k, self.new)['update'], [], 'running it again changes nothing')

    def test_refuses_a_damaged_or_unsafe_download(self):
        (self.new / 'Setup/scripts/a.py').write_text('tampered')
        with self.assertRaisesRegex(ValueError, 'incomplete or changed'): U.plan(self.kit, self.new)
        (self.new / 'Setup/scripts/a.py').write_text('v2')
        m = json.loads((self.new / 'MANIFEST.json').read_text()); m['files']['../outside.txt'] = 'x'; (self.new / 'MANIFEST.json').write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError, 'Unsafe path'): U.plan(self.kit, self.new)
        with self.assertRaisesRegex(ValueError, 'That is this kit'): U.plan(self.kit, self.kit)

    def test_zip_download_through_the_command(self):
        z = self.tmp / 'AI-Video-Editor-2.1.zip'
        with zipfile.ZipFile(z, 'w') as zf:
            for p in self.new.rglob('*'):
                if p.is_file(): zf.write(p, 'AI Video Editor/' + str(p.relative_to(self.new)))
        with tempfile.TemporaryDirectory() as t:
            kit_dir = U.find_kit(z, t)
            self.assertEqual(U.plan(self.kit, kit_dir)['to'], '2.1.0')
        out = subprocess.run([sys.executable, str(SCRIPT), str(self.tmp / 'nothing.zip')], capture_output=True, text=True)
        self.assertNotEqual(out.returncode, 0)
        out = subprocess.run([sys.executable, str(SCRIPT), str(z), '--kit', str(self.kit)], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr); self.assertIn('Kit 2.0.1 → 2.1.0  (preview', out.stdout)
        out = subprocess.run([sys.executable, str(SCRIPT), str(z), '--kit', str(self.tmp)], capture_output=True, text=True)
        self.assertIn('Not an AI Video Editor kit folder', out.stderr)
        bad = self.tmp / 'evil.zip'
        with zipfile.ZipFile(bad, 'w') as zf: zf.writestr('../escape.txt', 'x')
        with tempfile.TemporaryDirectory() as t, self.assertRaisesRegex(ValueError, 'Unsafe path inside the download'): U.find_kit(bad, t)

    def test_warns_when_the_download_is_older(self):
        self.assertTrue(U.older('2.0.1', '2.0.2')); self.assertTrue(U.older('2.0.9', '2.0.10')); self.assertFalse(U.older('2.1.0', '2.0.2'))
        p = dict(U.plan(self.kit, self.new), **{'from': '2.2.0'})
        self.assertIn('WARNING: this download (2.1.0) is older than your kit (2.2.0)', U.report(p))
        self.assertNotIn('WARNING', U.report(U.plan(self.kit, self.new)))

    def test_member_folders_are_protected_by_name(self):
        for folder in ['Projects/', 'Raw/', 'Recipes/My recipes/', 'Recipes/My scenes/']: self.assertIn(folder, U.OWNED)
        self.assertIn('Signature Style/', U.KEEP_THEIRS)


if __name__ == '__main__':
    unittest.main()
