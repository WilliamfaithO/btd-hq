#!/usr/bin/env python3
"""Guided, resumable local setup. --report installs nothing; --install is explicit."""
import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import urllib.request
from pathlib import Path
import platform_tools as pt
import file_lock

ROOT = pt.ROOT
GSAP_URL = 'https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js'
GSAP_SHA = '92bb9a96476f983d212a2bc4f54c889039c1696dd4461d40a736860938570fbb'

def run(args, **kwargs):
    print('RUN ' + subprocess.list2cmdline(list(map(str,args))), flush=True)
    return subprocess.run(list(map(str,args)), cwd=ROOT, check=True, **kwargs)

def fixes():
    if pt.system() == 'windows':
        return {'ffmpeg':'winget install --id Gyan.FFmpeg -e', 'uv':'winget install --id astral-sh.uv -e',
                'node':'winget install --id OpenJS.NodeJS.LTS -e',
                'vc-runtime':'winget install --id Microsoft.VCRedist.2015+.x64 -e'}
    if pt.system() == 'macos':
        return {'ffmpeg':'brew install ffmpeg','uv':'brew install uv','node':'brew install node@22'}
    return {'ffmpeg':'sudo apt install ffmpeg','uv':'Install uv from https://docs.astral.sh/uv/getting-started/installation/',
            'node':'Install Node.js 22+ from https://nodejs.org'}

def prerequisites():
    missing=[]
    for name in ['ffmpeg','ffprobe','node','npm','uv']:
        tool=pt.find_tool(name)
        print(f'STATUS {name}: '+('found '+tool if tool else 'missing'),flush=True)
        if not tool:missing.append(name)
    if pt.find_tool('node'):
        p=subprocess.run([pt.find_tool('node'),'-p','Number(process.versions.node.split(".")[0])>=22'],capture_output=True,text=True)
        if p.returncode or p.stdout.strip()!='true':missing.append('node')
    if pt.system()=='windows':
        import ctypes
        try:ctypes.WinDLL('msvcp140.dll')
        except OSError:
            missing.append('vc-runtime')
            print('STATUS Microsoft C++ runtime: missing (needed by the speech tools)',flush=True)
    return sorted(set('ffmpeg' if n=='ffprobe' else 'node' if n=='npm' else n for n in missing))

def ensure_system(missing):
    commands=fixes()
    for name in missing:
        if pt.system()=='macos' and pt.find_tool('brew'):
            run([pt.find_tool('brew'),'install',{'node':'node@22'}.get(name,name)])
        elif pt.system()=='windows' and pt.find_tool('winget'):
            # Do not hide agreements or permission prompts by accepting them for the user.
            run(commands[name].split()+['--disable-interactivity'],timeout=900)
        else:
            print('INSTALL '+commands[name],flush=True)
    pt.configure()
    remaining=prerequisites()
    if remaining:
        for name in remaining:print('INSTALL '+commands[name],flush=True)
        if pt.system()=='macos' and not pt.find_tool('brew'):
            print('Homebrew is missing. Its official installer may need an interactive Terminal and your Mac password: https://brew.sh')
        print('If tools were just installed, quit and reopen your AI app, then ask it to resume setup. Keep this workspace.')
        raise ValueError('System prerequisites are incomplete. Setup has not finished.')

def report():
    print(f'STATUS computer: {pt.system()} / {platform.machine()}',flush=True)
    missing=prerequisites()
    for name in missing:print('INSTALL '+fixes()[name])
    for label,path in [('Python environment',pt.venv_python()),('HyperFrames',ROOT/'node_modules/hyperframes/package.json'),
                       ('speech models',ROOT/'.setup/models-ready.json'),('sounds',ROOT/'.setup/sfx-pass.json'),
                       ('render test',ROOT/'.setup/smoke-pass.json')]:
        print(f'STATUS {label}: '+('present; verification required' if path.is_file() else 'not installed'))
    print('Next: ask your editor to run this script with --install, then --check. Existing tools and downloads are reused.')
    pt.save_machine(False,'reported')

def check():
    if prerequisites():raise ValueError('Missing system tools; ask the editor to resume setup.')
    py=pt.venv_python()
    if not py.is_file():raise ValueError('Project Python is missing; resume setup.')
    pin=json.loads((ROOT/'package.json').read_text(encoding='utf-8'))['devDependencies']['hyperframes']
    package=ROOT/'node_modules/hyperframes/package.json'
    if not package.is_file() or json.loads(package.read_text(encoding='utf-8'))['version']!=pin:
        raise ValueError('Pinned HyperFrames is missing or changed; resume setup.')
    run([py,'-c','import whisperx, PIL, cv2, yt_dlp; import importlib.metadata as m; assert m.version("whisperx")=="3.8.6"; assert hasattr(cv2,"FaceDetectorYN_create")'])
    receipt=ROOT/'.setup/models-ready.json'
    if not receipt.is_file():
        raise ValueError('Speech model warmup is incomplete; resume setup.')
    models=json.loads(receipt.read_text(encoding='utf-8'))
    if not models.get('loaded') or any(models.get(k)!=v for k,v in {'asr':'large-v3','alignment':'en','whisperx':'3.8.6'}.items()):
        raise ValueError('Speech model warmup is incomplete; resume setup.')
    for name,args in [('install-sfx.py',['--check']),('face.py',['--check']),('smoke.py',['--verify'])]:
        run([py,ROOT/'scripts'/name,*args])
    run(pt.hf_command()+['browser','path'])
    pt.save_machine(True,'verified')
    print('READY — tools, speech warmup, sound and the local render test verified. Continue creator onboarding.')

def install():
    pt.save_machine(False,'installing')
    print(f'STATUS computer: {pt.system()} / {platform.machine()}',flush=True)
    if pt.system()=='unsupported':raise ValueError('Unsupported operating system.')
    if pt.system()=='windows' and platform.machine().lower() in ['arm64','aarch64']:
        raise ValueError('The pinned speech stack needs x64 Python on Windows ARM. Install x64 Python and x64 uv, reopen the app and resume. Native ARM wheels are not assumed.')
    lock=(ROOT/'.setup/install.lock').open('a+')
    try:
        file_lock.flock(lock,file_lock.LOCK_EX|file_lock.LOCK_NB)
        ensure_system(prerequisites())
        uv=pt.find_tool('uv');py=pt.venv_python()
        print('[1/6] Project Python 3.11 / unchanged WhisperX speech stack',flush=True)
        if py.is_file():
            run([py,'-c','import sys; assert sys.version_info[:2]==(3,11), "Existing environment is not Python 3.11; preserve it and resolve before setup."'])
        else:run([uv,'venv',ROOT/'.venv','--python','3.11'])
        req=ROOT/('requirements-windows.txt' if pt.system()=='windows' else 'requirements-macos.txt')
        # Install CPU Torch from its explicit official index; remaining packages use PyPI.
        if pt.system()=='windows':
            run([uv,'pip','install','--python',py,'torch==2.8.0','torchaudio==2.8.0','torchvision==0.23.0','--index-url','https://download.pytorch.org/whl/cpu'])
        run([uv,'pip','install','--python',py,'-r',req])
        print('[2/6] Pinned HyperFrames',flush=True)
        package=ROOT/'node_modules/hyperframes/package.json'
        pin=json.loads((ROOT/'package.json').read_text(encoding='utf-8'))['devDependencies']['hyperframes']
        lock_sha=hashlib.sha256((ROOT/'package-lock.json').read_bytes()).hexdigest()
        npm_receipt=ROOT/'.setup/npm-lock.sha256'
        if not package.is_file() or json.loads(package.read_text(encoding='utf-8'))['version']!=pin or not npm_receipt.is_file() or npm_receipt.read_text(encoding='utf-8').strip()!=lock_sha:
            run(pt.npm_command()+['ci','--no-audit','--no-fund'])
            npm_receipt.write_text(lock_sha+'\n', encoding='utf-8')
        print('[3/6] Rendering browser and local animation runtime',flush=True)
        run(pt.hf_command()+['browser','ensure'])
        dest=ROOT/'runtime/gsap.min.js';dest.parent.mkdir(exist_ok=True)
        if not dest.is_file() or hashlib.sha256(dest.read_bytes()).hexdigest()!=GSAP_SHA:
            with urllib.request.urlopen(GSAP_URL,timeout=60) as response:data=response.read()
            if hashlib.sha256(data).hexdigest()!=GSAP_SHA:raise ValueError('Animation runtime checksum mismatch.')
            temp=dest.with_suffix('.download');temp.write_bytes(data);temp.replace(dest)
        print('[4/6] Same sound library and face model',flush=True)
        for name,args in [('install-sfx.py',[]),('face.py',['--install'])]:run([py,ROOT/'scripts'/name,*args])
        print('[5/6] large-v3 speech and English alignment models; downloads can take minutes',flush=True)
        run([py,ROOT/'scripts/warm-models.py'])
        print('[6/6] Motion runtime and actual video/sound test',flush=True)
        run([pt.find_tool('node'),ROOT/'workflows/motion-language/verify.cjs'])
        run([py,ROOT/'scripts/smoke.py'])
        with (ROOT/'.setup/python-resolved.txt').open('w') as out:
            run([uv,'pip','freeze','--python',py],stdout=out)
        check()
    finally:lock.close()

def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group()
    for name in ['report','check','install']:g.add_argument('--'+name,action='store_true')
    a=p.parse_args()
    try:
        if a.install:install()
        elif a.check:check()
        else:report()
    except (ValueError,OSError,subprocess.SubprocessError) as error:
        pt.save_machine(False,'incomplete')
        print('NOT READY: '+str(error),file=sys.stderr)
        print('Keep completed downloads. Resolve the displayed error, then resume --install and --check.',file=sys.stderr)
        return 1
    return 0

if __name__=='__main__':sys.exit(main())
