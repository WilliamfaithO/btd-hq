"""Portable dispatch, locking and unchanged safety boundaries; native Windows remains a separate smoke test."""
from pathlib import Path
import errno
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

SCRIPTS=Path(__file__).resolve().parents[1]/'scripts'
sys.path.insert(0,str(SCRIPTS))
import platform_tools as pt
import file_lock

def load(name):
    spec=importlib.util.spec_from_file_location(name.replace('-','_'),SCRIPTS/(name+'.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

class PlatformTests(unittest.TestCase):
    def test_native_windows_detection_and_python_path(self):
        with patch.object(pt.platform,'system',return_value='Windows'):
            self.assertEqual(pt.system(),'windows')
            self.assertTrue(str(pt.venv_python(Path('workspace with spaces'))).replace('\\','/').endswith('.venv/Scripts/python.exe'))

    def test_mac_keeps_existing_environment_layout(self):
        self.assertEqual(pt.venv_python(Path('/tmp/editor'), 'macos'),Path('/tmp/editor/.venv/bin/python'))

    def test_hyperframes_uses_node_and_js_as_separate_arguments(self):
        with tempfile.TemporaryDirectory(prefix='editor with spaces ') as tmp:
            root=Path(tmp);cli=root/'node_modules/hyperframes/dist/cli.js';cli.parent.mkdir(parents=True);cli.write_text('// fixture')
            with patch.object(pt,'find_tool',return_value='C:/Program Files/nodejs/node.exe'):
                self.assertEqual(pt.hf_command(root),['C:/Program Files/nodejs/node.exe',str(cli)])

    def test_missing_engine_is_not_ready(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(pt,'find_tool',return_value='node'):
            with self.assertRaises(ValueError):pt.hf_command(Path(tmp))

    def test_only_empty_legacy_caption_overrides_are_migrated(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'caption-overrides.json';p.write_text('{}')
            pt.normalize_caption_overrides(tmp);self.assertEqual(json.loads(p.read_text()),[])
            p.write_text('{"custom":"keep"}')
            with self.assertRaises(ValueError):pt.normalize_caption_overrides(tmp)
            self.assertEqual(json.loads(p.read_text()),{'custom':'keep'})

    def test_npm_avoids_windows_cmd_shell(self):
        with tempfile.TemporaryDirectory(prefix='node with spaces ') as tmp:
            node=Path(tmp)/'node.exe';node.touch();cli=Path(tmp)/'node_modules/npm/bin/npm-cli.js';cli.parent.mkdir(parents=True);cli.touch()
            with patch.object(pt,'find_tool',side_effect=lambda n:str(node) if n=='node' else str(Path(tmp)/'npm.cmd')):
                self.assertEqual(pt.npm_command(),[str(node),str(cli)])

    def test_utf8_creator_profile_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'profile.json';value={'name':'Zoë 李','caption':'It’s ready ✓'}
            r=load('recipes');r.write(p,value);self.assertEqual(r.read(p),value)

    def test_unix_lock_excludes_a_second_editor(self):
        if os.name=='nt':self.skipTest('Native Windows exercised by the Windows lock test below.')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'lock'
            with p.open('a+') as first,p.open('a+') as second:
                file_lock.flock(first,file_lock.LOCK_EX|file_lock.LOCK_NB)
                with self.assertRaises(BlockingIOError):file_lock.flock(second,file_lock.LOCK_EX|file_lock.LOCK_NB)
            with p.open('a+') as third:file_lock.flock(third,file_lock.LOCK_EX|file_lock.LOCK_NB)

    def test_windows_lock_seeks_to_same_byte_and_reports_contention(self):
        calls=[]
        fake=types.SimpleNamespace(LK_UNLCK=0,LK_NBLCK=2,locking=lambda fd,mode,n:calls.append((os.lseek(fd,0,os.SEEK_CUR),mode,n)))
        with tempfile.TemporaryFile('w+b') as handle:
            with patch.object(os,'name','nt'),patch.dict(sys.modules,{'msvcrt':fake}):module=load('file_lock')
            module.flock(handle,module.LOCK_EX|module.LOCK_NB)
            self.assertEqual(calls,[(0,2,1)])
            def busy(*args):raise OSError(errno.EACCES,'busy')
            fake.locking=busy
            with self.assertRaises(BlockingIOError):module.flock(handle,module.LOCK_EX|module.LOCK_NB)

    def test_gotcha_checks_keep_timed_media_and_seek_guards(self):
        checker=load('check-gotchas')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'index.html';p.write_text('<video data-start="0"></video><script>tl.to([".a"],{repeat:-1})</script>')
            _,errors=checker.check([p]);self.assertEqual(len(errors),3)

    def test_dated_render_rejects_final_override_and_escape(self):
        renderer=load('dated-render')
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'Setup';root.mkdir();outputs=Path(tmp)/'Projects/test/outputs';outputs.mkdir(parents=True)
            with patch.object(renderer.pt,'ROOT',root),patch.dict(os.environ,{'OUTDIR':str(outputs)}):
                with self.assertRaises(ValueError):renderer.main(['--output',str(outputs/'test.final.mp4')])
                with self.assertRaises(ValueError):renderer.main(['--output',str(Path(tmp)/'escape.mp4')])

    def test_render_option_cannot_override_approved_media_contract(self):
        renderer=load('render')
        for flag in ['--fps=60','--resolution=4k','--output=elsewhere.mp4','--duration=100']:
            with patch.object(sys,'argv',['render.py','job','public','review',flag]):
                with self.assertRaisesRegex(ValueError,'approved media contract'):renderer.main()

    def test_setup_check_refuses_missing_tools(self):
        setup=load('setup')
        with patch.object(setup,'prerequisites',return_value=['ffmpeg']):
            with self.assertRaisesRegex(ValueError,'Missing system tools'):setup.check()

    def test_windows_runtime_has_a_concrete_repair(self):
        setup=load('setup')
        import ctypes
        with patch.object(setup.pt,'system',return_value='windows'),patch.object(setup.pt,'find_tool',return_value='tool'),patch.object(setup.subprocess,'run',return_value=types.SimpleNamespace(returncode=0,stdout='true')),patch.object(ctypes,'WinDLL',side_effect=OSError('missing'),create=True):
            self.assertIn('vc-runtime',setup.prerequisites())
            self.assertIn('Microsoft.VCRedist.2015+.x64',setup.fixes()['vc-runtime'])

    def test_windows_and_mac_install_the_same_speech_stack(self):
        root=SCRIPTS.parent
        self.assertIn('-r requirements-macos.txt',(root/'requirements-windows.txt').read_text())
        req=(root/'requirements-macos.txt').read_text()
        self.assertIn('whisperx==3.8.6',req);self.assertIn('torch==2.8.0',req);self.assertIn('av>=11,<19',req)

if __name__=='__main__':unittest.main()
