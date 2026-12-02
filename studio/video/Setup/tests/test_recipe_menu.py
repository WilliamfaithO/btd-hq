import importlib.util, json, re, subprocess, sys, unittest
from pathlib import Path

SETUP = Path(__file__).resolve().parents[1]
SCRIPT = SETUP / 'scripts/recipe-menu.py'


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=SETUP, capture_output=True, text=True)


def load_effects():
    spec = importlib.util.spec_from_file_location('effects_mod', SETUP / 'scripts/effects.py')
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


class RecipeMenu(unittest.TestCase):
    def test_menu_is_valid_and_page_matches(self):
        r = run('check')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_names_are_found_exactly(self):
        data = json.loads((SETUP.parent / 'Recipes/recipes.json').read_text(encoding='utf-8'))
        for rec in data['recipes']:
            out = run('find', rec['name'])
            self.assertEqual(out.returncode, 0, rec['name'])
            self.assertTrue(out.stdout.startswith(rec['name'] + '  ('), (rec['name'], out.stdout[:80]))

    def test_spoken_variants_and_unknown_names(self):
        self.assertIn('Card behind head', run('find', 'card', 'behind', 'the', 'head').stdout)
        self.assertIn('face-reframing move "creep"', run('find', 'slow', 'creep').stdout)
        self.assertNotEqual(run('find', 'spinning', 'globe').returncode, 0)

    def test_page_is_light_and_self_contained(self):
        page = (SETUP.parent / 'Recipes/index.html').read_text(encoding='utf-8')
        self.assertLess(len(page.encode()), 120_000)
        self.assertIsNone(re.search(r'<(script|link)[^>]+(src|href)=["\']https?:', page), 'no network assets')
        self.assertNotIn('@font-face', page)

    def test_camera_words_are_engine_moves(self):
        effects = load_effects()
        self.assertTrue({'reframe', 'snap', 'creep', 'push', 'slide', 'pullback', 'cut'} <= effects.CAMERA_MOVES)
        craft = (SETUP / 'workflows/motion-language/craft.js').read_text(encoding='utf-8')
        for move in effects.CAMERA_MOVES:
            self.assertRegex(craft, r'[{,]' + move + r':\{', move)
        words = (SETUP / 'references/camera-words.md').read_text(encoding='utf-8')
        for move in ['reframe', 'snap', 'creep', 'push', 'slide', 'pullback', 'cut']:
            self.assertIn(f'`{move}`', words)


if __name__ == '__main__':
    unittest.main()
