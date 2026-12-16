"""My recipes: saved versions, scenes and go-tos stored next to the recipe menu (synthetic inputs only)."""
import base64, importlib.util, json, os, shutil, subprocess, sys, tempfile, time, unittest, urllib.request
from pathlib import Path

SETUP = Path(__file__).resolve().parents[1]
ROOT = SETUP.parent
SCRIPT = SETUP / 'scripts/my-recipes.py'
FFMPEG = shutil.which('ffmpeg')


def load(root):
    os.environ['MY_RECIPES_ROOT'] = str(root)
    spec = importlib.util.spec_from_file_location('my_recipes_t', SCRIPT)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def layer(**k):
    return dict({'text': 'Hello *there*', 'role': 'display', 'size': 120, 'color': 'ink', 'x': 60, 'y': 300, 'w': 960}, **k)


class MyRecipes(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()); self.m = load(self.tmp)

    def tearDown(self):
        os.environ.pop('MY_RECIPES_ROOT', None); shutil.rmtree(self.tmp, ignore_errors=True)

    def save(self, name, src='title-tucked-behind-head', **extra):
        return self.m.save_recipe(dict({'name': name, 'from': src, 'frame': {'scene': 'sketch', 'zoom': 1.15, 'layers': [layer(z='behind', anchor='head')]}}, **extra))

    def test_save_roundtrip_is_a_small_versioned_file(self):
        rid = self.save('Big word, high')
        self.assertEqual(rid, 'big-word-high')
        rec = json.loads((self.tmp / 'My recipes/big-word-high.json').read_text())
        self.assertEqual(rec['format'], 1); self.assertEqual(rec['group'], 'openings'); self.assertEqual(rec['from'], 'title-tucked-behind-head')
        l = rec['frame']['layers'][0]
        self.assertEqual((l['z'], l['anchor'], l['role'], l['color']), ('behind', 'head', 'display', 'ink'))
        self.assertNotIn('#', json.dumps(rec), 'colors are style roles, never fixed hex codes')
        self.m.save_recipe({'name': 'Big word, high', 'from': 'title-tucked-behind-head', 'replace': rid, 'frame': {'scene': 'sketch', 'zoom': 1.45, 'layers': [layer()]}}, replace=rid)
        self.assertEqual(len(self.m.saved()), 1)
        self.assertEqual(self.m.saved()[0]['frame']['zoom'], 1.45)

    def test_names_are_unique_and_never_a_built_in_name(self):
        self.save('My opener')
        with self.assertRaisesRegex(ValueError, 'already have'): self.save('my opener')
        with self.assertRaisesRegex(ValueError, 'built-in'): self.save('Snap zoom')
        with self.assertRaisesRegex(ValueError, 'Unknown starting recipe'): self.save('Other', src='not-a-recipe')
        with self.assertRaisesRegex(ValueError, 'Unknown scene'):
            self.m.save_recipe({'name': 'X', 'from': 'title-tucked-behind-head', 'frame': {'scene': 'nowhere', 'zoom': 1, 'layers': [layer()]}})

    def test_one_go_to_per_caption_or_opening_but_several_camera_moves(self):
        a = self.save('Opener A'); b = self.save('Opener B')
        self.m.set_goto('mine:' + a, True); self.m.set_goto('mine:' + b, True)
        self.assertEqual(self.m.gotos(), ['mine:' + b])
        self.m.set_goto('recipe:phrase-keyword-color', True); self.m.set_goto('recipe:low-caption-line', True)
        self.m.set_goto('recipe:subtle-reframe', True); self.m.set_goto('recipe:snap-zoom', True)
        self.assertEqual(self.m.gotos(), ['mine:' + b, 'recipe:low-caption-line', 'recipe:subtle-reframe', 'recipe:snap-zoom'])
        self.m.delete_recipe(b)
        self.assertNotIn('mine:' + b, self.m.gotos())
        with self.assertRaises(ValueError): self.m.set_goto('recipe:nope', True)

    def test_blank_recipe_needs_a_kind_and_saves_with_it(self):
        with self.assertRaisesRegex(ValueError, 'what kind'):
            self.m.save_recipe({'name': 'Plain', 'from': None, 'frame': {'scene': 'sketch', 'zoom': 1, 'layers': [layer()]}})
        rid = self.m.save_recipe({'name': 'Plain', 'from': None, 'group': 'beats', 'goto': True, 'frame': {'scene': 'sketch', 'zoom': 1, 'layers': [layer()]}})
        self.assertEqual(self.m.saved()[0]['group'], 'beats'); self.assertIn('mine:' + rid, self.m.gotos())

    def test_brief_tells_the_editor_go_tos_and_placement(self):
        self.assertIn('Go-tos: none yet', self.m.brief())
        rid = self.save('Big word, high', goto=True); self.m.set_goto('recipe:subtle-reframe', True)
        self.save('Spare version')
        brief = self.m.brief()
        self.assertIn('Big word, high (openings, saved recipe from Title behind head', brief)
        self.assertIn('behind the creator, follows the head', brief)
        self.assertIn('Subtle reframe (camera, built-in', brief)
        self.assertIn('Other saved versions (use when the creator names them): Spare version', brief)
        self.assertEqual(self.m.check(), [])

    def test_cards_are_placeable_pieces_behind_or_in_front(self):
        card = {'kind': 'card', 'color': 'background', 'x': 190, 'y': 300, 'w': 700, 'h': 560, 'radius': 36, 'opacity': .9, 'shadow': True, 'z': 'behind', 'anchor': 'head', 'text': 'ignored',
                'ink': {'x': 190, 'y': 300, 'w': 700, 'h': 560}}
        clean = self.m.clean_layer(card)
        self.assertEqual((clean['kind'], clean['text'], clean['h'], clean['radius'], clean['opacity'], clean['z']), ('card', '', 560, 36, .9, 'behind'))
        with self.assertRaises(ValueError): self.m.clean_layer(dict(card, opacity=0))
        self.m.save_recipe({'name': 'My card', 'from': 'card-behind-head', 'goto': True,
                            'frame': {'scene': 'sketch', 'zoom': 1, 'layers': [card, layer(text='3 things', z='behind', anchor='head')]}})
        self.assertEqual(self.m.saved()[0]['group'], 'beats')
        brief = self.m.brief()
        self.assertIn('card: background fill, 700x560, corners 36px, 90% see-through, soft shadow, sits at x190 y300 700x560, behind the creator, follows the head', brief)
        self.assertNotIn('WARNING', brief)
        self.assertIn('kind', json.loads((ROOT / 'Recipes/starting-layouts.json').read_text())['layouts']['card-behind-head']['layers'][0])

    def test_instagram_safe_area_matches_the_kit_and_reaches_the_editor(self):
        self.assertEqual(self.m.SAFE, {'top': 220, 'bottom': 450, 'left': 35, 'right': 35, 'buttons_w': 135, 'buttons_top': 1160})
        self.assertIn('top 220 px, the bottom 450 px (caption and music) and 35 px at each side, and out of the like/comment/share column, the right 135 px from y 1160 down', (ROOT / 'Setup/references/planning.md').read_text(), 'builder and planning guide must use the same field')
        self.assertEqual(self.m.state()['safe'], self.m.SAFE)
        inside = layer(ink={'x': 120, 'y': 320, 'w': 700, 'h': 120})
        buttons = layer(kind='caption', text='under the buttons', ink={'x': 700, 'y': 1300, 'w': 300, 'h': 80})
        low = layer(kind='caption', text='too low', ink={'x': 120, 'y': 1500, 'w': 600, 'h': 90})
        top = layer(text='too high', ink={'x': 120, 'y': 150, 'w': 600, 'h': 120})
        self.assertEqual(self.m.zone_warnings(self.m.clean_layer(inside)), [])
        self.assertEqual(self.m.zone_warnings(self.m.clean_layer(buttons)), ['runs under the like, comment and share buttons'])
        self.assertEqual(self.m.zone_warnings(self.m.clean_layer(low)), ['runs under the caption and music at the bottom'])
        self.assertEqual(self.m.zone_warnings(self.m.clean_layer(top)), ['runs into the top bar'])
        self.assertEqual(self.m.zone_warnings(self.m.clean_layer(layer())), [], 'no measurement, no guess')
        high_right = layer(ink={'x': 600, 'y': 400, 'w': 400, 'h': 100})
        self.assertEqual(self.m.zone_warnings(self.m.clean_layer(high_right)), [], 'the button column only starts at y1160')
        self.m.save_recipe({'name': 'Busy', 'from': 'phrase-keyword-color', 'goto': True, 'frame': {'scene': 'sketch', 'zoom': 1, 'layers': [inside, buttons]}})
        brief = self.m.brief()
        self.assertIn('WARNING: runs under the like, comment and share buttons (Instagram Reels: keep words out of the top 220px', brief)
        self.assertEqual(brief.count('WARNING'), 1)
        self.assertIn('Instagram Reels safe area (Setup/references/planning.md): keep words out of the top 220px, the bottom 450px and 35px at each side', brief)

    @unittest.skipUnless(FFMPEG, 'ffmpeg needed')
    def test_scene_from_any_photo_is_vertical_and_head_can_be_marked(self):
        src = self.tmp / 'wide.png'
        subprocess.run([FFMPEG, '-v', 'error', '-f', 'lavfi', '-i', 'color=c=0x334455:s=1600x900', '-frames:v', '1', str(src)], check=True)
        sid = self.m.add_scene(src, 'Desk', process=False)
        meta = json.loads((self.tmp / 'My scenes/desk/scene.json').read_text())
        self.assertEqual((sid, meta['name'], meta['head'], meta['cutout_status']), ('desk', 'Desk', None, 'none'))
        probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(self.tmp / 'My scenes/desk/still.jpg')], capture_output=True, text=True).stdout.strip()
        self.assertEqual(probe, '1080,1920')
        with self.assertRaisesRegex(ValueError, 'already have a scene'): self.m.add_scene(src, 'desk', process=False)
        self.m.set_head('desk', {'x': 400, 'y': 600, 'w': 240, 'h': 300})
        self.assertEqual(self.m.scenes()[0]['head_source'], 'manual')
        rid = self.m.save_recipe({'name': 'On desk', 'from': 'low-caption-line', 'goto': True, 'frame': {'scene': 'desk', 'zoom': 1, 'layers': [layer(y=950, anchor='head')]}})
        self.assertIn('50px below the chin', self.m.brief())
        self.m.delete_scene('desk')
        self.assertIn(f'{rid}: its scene “desk” was removed; it opens on the sketch', self.m.check())

    @unittest.skipUnless(FFMPEG, 'ffmpeg needed')
    def test_head_is_found_from_the_cutout_without_a_face_model(self):
        cut = self.tmp / 'cutout.png'
        subprocess.run([FFMPEG, '-v', 'error', '-f', 'lavfi', '-i', "color=c=white:s=1080x1920,format=rgba,geq=r=255:g=255:b=255:a='if(between(X\\,440\\,639)*between(Y\\,600\\,1919)\\,255\\,0)'",
                        '-frames:v', '1', str(cut)], check=True)
        head = self.m.head_from_cutout(cut)
        self.assertTrue(abs(head['x'] - 440) <= 8 and abs(head['y'] - 600) <= 8 and abs(head['w'] - 200) <= 12, head)

    @unittest.skipUnless(FFMPEG, 'ffmpeg needed')
    def test_page_helper_saves_over_local_http(self):
        (self.tmp / 'index.html').write_text('<!doctype html><title>menu</title>')
        env = dict(os.environ, MY_RECIPES_ROOT=str(self.tmp))
        p = subprocess.Popen([sys.executable, str(SCRIPT), 'serve', '--no-browser'], stdout=subprocess.PIPE, text=True, env=env)
        try:
            url = json.loads(p.stdout.readline())['menu']
            self.assertTrue(url.startswith('http://127.0.0.1:'))
            def post(path, data):
                req = urllib.request.Request(url + path.lstrip('/'), json.dumps(data).encode(), {'Content-Type': 'application/json'})
                try: return json.loads(urllib.request.urlopen(req, timeout=20).read())
                except urllib.error.HTTPError as e: return json.loads(e.read())
            s = json.loads(urllib.request.urlopen(url + 'api/state', timeout=10).read())
            self.assertEqual((s['format'], s['recipes'], s['gotos']), (1, [], []))
            self.assertIn('accent', s['profile']['colors'])
            r = post('/api/recipe', {'name': 'Mine', 'from': 'phrase-keyword-color', 'goto': True, 'frame': {'scene': 'sketch', 'zoom': 1, 'layers': [layer(kind='caption', role='caption', color='text', accent='accent')]}})
            self.assertEqual(r['saved'], 'mine'); self.assertEqual(r['state']['gotos'], ['mine:mine'])
            self.assertIn('error', post('/api/recipe', {'name': 'Mine', 'from': 'phrase-keyword-color', 'frame': {'scene': 'sketch', 'zoom': 1, 'layers': [layer()]}}))
            img = self.tmp / 'photo.jpg'
            subprocess.run([FFMPEG, '-v', 'error', '-f', 'lavfi', '-i', 'color=c=0x556677:s=720x1280', '-frames:v', '1', str(img)], check=True)
            r = post('/api/scene', {'name': 'Kitchen', 'image': 'data:image/jpeg;base64,' + base64.b64encode(img.read_bytes()).decode()})
            self.assertEqual(r['saved'], 'kitchen'); self.assertTrue((self.tmp / 'My scenes/kitchen/still.jpg').is_file())
            self.assertIn('error', post('/api/scene', {'name': 'Bad', 'image': 'not a picture'}))
            self.assertEqual(urllib.request.urlopen(url + 'My%20scenes/kitchen/still.jpg', timeout=10).status, 200)
        finally:
            p.terminate(); p.wait(timeout=10)
            for _ in range(50):   # the cutout runs in the background; let it finish writing before cleanup
                meta = json.loads((self.tmp / 'My scenes/kitchen/scene.json').read_text()) if (self.tmp / 'My scenes/kitchen/scene.json').is_file() else {}
                if meta.get('cutout_status') != 'working': break
                time.sleep(.1)


class MenuWiring(unittest.TestCase):
    def test_menu_loads_my_recipes_and_puts_go_tos_in_the_prompt(self):
        page = (ROOT / 'Recipes/index.html').read_text()
        self.assertIn('<script src="my-recipes.js"></script>', page)
        self.assertIn('window.MyRecipes.promptBlock()', page)
        js = (ROOT / 'Recipes/my-recipes.js').read_text()
        for needle in ['/api/recipe', '/api/goto', '/api/scene', 'Try on my shot', '☆ Go-to', 'promptBlock', 'like · comment · share', 'zoneWarn', 'S.safe', 'PIECES', 'addcard']: self.assertIn(needle, js)

    def test_starting_layouts_match_recipes_and_are_valid(self):
        recipes = {r['id']: r for r in json.loads((ROOT / 'Recipes/recipes.json').read_text())['recipes']}
        layouts = json.loads((ROOT / 'Recipes/starting-layouts.json').read_text())
        mod = load(Path(tempfile.mkdtemp()))
        try:
            self.assertGreaterEqual(len(layouts['layouts']), 8)
            for rid, lay in layouts['layouts'].items():
                self.assertIn(rid, recipes); self.assertIn(recipes[rid]['group'], {'openings', 'captions', 'beats'})
                for l in lay['layers']: mod.clean_layer(l)
                self.assertNotIn('#', json.dumps(lay), 'layouts use style roles, not hex colors')
        finally: os.environ.pop('MY_RECIPES_ROOT', None)

    def test_shipped_my_folders_hold_only_their_readmes(self):
        for folder in ['Recipes/My recipes', 'Recipes/My scenes']:
            names = sorted(p.name for p in (ROOT / folder).iterdir() if p.name != '.DS_Store')
            self.assertEqual(names, ['README.md'], f'{folder} must ship empty apart from its README (creator files never ship)')


if __name__ == '__main__':
    unittest.main()
