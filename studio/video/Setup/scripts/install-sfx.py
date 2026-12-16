#!/usr/bin/env python3
"""Install or verify the official, revision-pinned HyperFrames local SFX assets."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse,hashlib,importlib.util,json,subprocess,sys,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args()
 lock= json.loads((ROOT/'sfx-lock.json').read_text(encoding='utf-8'));folder=ROOT/'media/sfx'
 receipt=ROOT/'.setup/sfx-pass.json'
 if not a.check:receipt.unlink(missing_ok=True)
 for name,expected in lock['files'].items():
  target=folder/name
  if target.is_file() and digest(target)==expected:continue
  if a.check:raise ValueError('Missing or changed sound asset: '+name)
  target.parent.mkdir(parents=True,exist_ok=True);temp=target.with_suffix(target.suffix+'.download')
  url='https://raw.githubusercontent.com/'+lock['repository']+'/'+lock['revision']+'/'+lock['prefix']+name
  try:
   with urllib.request.urlopen(url,timeout=90) as response:temp.write_bytes(response.read())
   if digest(temp)!=expected:raise ValueError('Sound download checksum mismatch: '+name)
   temp.replace(target)
  finally:temp.unlink(missing_ok=True)
 spec=importlib.util.spec_from_file_location('sfx_check',ROOT/'scripts/check-sfx.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 report=module.check(folder);report['revision']=lock['revision'];report['lock_sha256']=digest(ROOT/'sfx-lock.json')
 receipt.parent.mkdir(exist_ok=True,parents=True);receipt.write_text(json.dumps(report,indent=2)+'\n', encoding='utf-8')
 print('Bundled HyperFrames SFX ready: '+str(report['count'])+' verified files. Use only local sound assets for the baseline; retain credits.')
if __name__=='__main__':
 try:main()
 except (ValueError,OSError,KeyError,subprocess.CalledProcessError) as e:print('SFX SETUP FAIL:',e,file=sys.stderr);sys.exit(1)
