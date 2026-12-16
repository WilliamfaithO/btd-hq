"""Local platform and executable discovery shared by setup and editing helpers."""
import glob
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def system():
    return {'Darwin': 'macos', 'Windows': 'windows', 'Linux': 'linux'}.get(platform.system(), 'unsupported')

def venv_python(root=ROOT, os_name=None):
    return Path(root) / ('.venv/Scripts/python.exe' if (os_name or system()) == 'windows' else '.venv/bin/python')

def find_tool(name):
    found = shutil.which(name)
    def suitable(candidate):
        if name!='node':return True
        try:
            result=subprocess.run([str(candidate),'-p','process.versions.node'],capture_output=True,text=True,timeout=10)
            return result.returncode==0 and int(result.stdout.strip().split('.')[0])>=22
        except (OSError,ValueError,subprocess.TimeoutExpired):return False
    if found and suitable(found):
        return str(Path(found).absolute())
    home = Path.home()
    if system() == 'windows':
        local = Path(os.environ.get('LOCALAPPDATA', home/'AppData/Local'))
        pf = Path(os.environ.get('ProgramFiles', 'C:/Program Files'))
        patterns = [str(local/'Microsoft/WinGet/Links'), str(pf/'nodejs'),
                    str(local/'Microsoft/WinGet/Packages'/'*'/'*'/'bin'), str(home/'scoop/shims')]
        names = [name+'.exe', name+'.cmd', name]
    else:
        patterns = ['/opt/homebrew/bin', '/usr/local/bin', str(home/'.local/bin'),
                    str(home/'.nvm/versions/node/*/bin'), '/opt/homebrew/opt/node@22/bin']
        names = [name]
    for pattern in patterns:
        for directory in sorted(glob.glob(pattern), reverse=True):
            for filename in names:
                p = Path(directory)/filename
                if p.is_file() and suitable(p):
                    return str(p.absolute())
    return str(Path(found).absolute()) if found else None

def configure():
    os.environ.setdefault('PYTHONUTF8', '1')
    # Discover afresh: copying a workspace must never reuse another OS's paths.
    dirs = []
    for name in ['node', 'npm', 'ffmpeg', 'ffprobe', 'uv']:
        p = find_tool(name)
        if p and str(Path(p).parent) not in dirs:
            dirs.append(str(Path(p).parent))
    os.environ['PATH'] = os.pathsep.join(dirs + [os.environ.get('PATH', '')])
    for name, rel in {'UV_CACHE_DIR': 'uv-cache', 'HF_HOME': 'models', 'TORCH_HOME': 'torch',
                      'MPLCONFIGDIR': 'matplotlib', 'npm_config_cache': 'npm-cache', 'XDG_CACHE_HOME': 'cache'}.items():
        os.environ.setdefault(name, str(ROOT/'.setup'/rel))
    for stream in [sys.stdout, sys.stderr]:
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='replace')

def hf_command(root=ROOT):
    node = find_tool('node')
    cli = Path(root)/'node_modules/hyperframes/dist/cli.js'
    if not node or not cli.is_file():
        raise ValueError('Missing local HyperFrames or Node. Ask the editor to run setup.')
    return [node, str(cli)]

def npm_command():
    node, npm = find_tool('node'), find_tool('npm')
    if not node or not npm:
        raise ValueError('Node.js 22+ with npm is required. Run setup for the installation steps.')
    candidates = [Path(node).parent/'node_modules/npm/bin/npm-cli.js',
                  (Path(node).parent/'npm').resolve(), Path(npm).resolve()]
    for p in candidates:
        if p.is_file() and p.suffix == '.js':
            return [node, str(p)]
    if system() != 'windows':
        return [npm]
    raise ValueError('npm CLI could not be found beside Node. Repair the Node.js installation.')

def script_command(name, *args):
    py = venv_python()
    return [str(py) if py.is_file() else sys.executable, str(ROOT/'scripts'/name), *map(str, args)]

def normalize_caption_overrides(directory):
    path=Path(directory)/'caption-overrides.json'
    if not path.is_file():return
    value=json.loads(path.read_text(encoding='utf-8'))
    if value=={}:
        temp=path.with_suffix('.compat.tmp')
        temp.write_text('[]\n',encoding='utf-8');temp.replace(path)
    elif not isinstance(value,list):
        raise ValueError('Nonempty legacy caption overrides need explicit migration: '+str(path))

def save_machine(ready=False, stage='report'):
    data = {'schema': 1, 'os': system(), 'arch': platform.machine(), 'python_arch': platform.machine(),
            'ready': ready, 'stage': stage, 'python': str(venv_python()),
            'tools': {n: find_tool(n) for n in ['ffmpeg','ffprobe','node','npm','uv']},
            'hyperframes': json.loads((ROOT/'package.json').read_text(encoding='utf-8'))['devDependencies']['hyperframes']}
    (ROOT/'.setup').mkdir(exist_ok=True)
    target = ROOT/'.setup/platform.json'
    temp = target.with_suffix('.tmp')
    temp.write_text(json.dumps(data, indent=2)+'\n', encoding='utf-8')
    temp.replace(target)
    return data

configure()
