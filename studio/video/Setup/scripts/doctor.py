#!/usr/bin/env python3
"""Report installed tools and pinned-version repairs. Optional update lookup is read-only."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, importlib.metadata, json, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def command(args):
 try:
  p=subprocess.run(args,capture_output=True,text=True,timeout=30)
  return {'exit_code':p.returncode,'output':(p.stdout or p.stderr).strip()[:4000]}
 except (OSError,subprocess.TimeoutExpired) as e:return {'error':str(e)}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--updates',action='store_true');a=p.parse_args()
 checks=[]
 for name,args in [('ffmpeg',['ffmpeg','-version']),('ffprobe',['ffprobe','-version']),('node',['node','--version']),('npm',['npm','--version']),('uv',['uv','--version'])]:
  found=shutil.which(name);result=command(_platform_tools.npm_command() if name=='npm' else args) if found else {'error':'missing'}
  checks.append({'tool':name,'installed':bool(found),'detail':result})
 node=command(['node','-p','Number(process.versions.node.split(".")[0])>=22'])
 checks.append({'tool':'Node >=22','ready':node.get('output')=='true'})
 package=ROOT/'node_modules/hyperframes/package.json';pin=json.loads((ROOT/'package.json').read_text(encoding='utf-8'))['dependencies']['hyperframes'] if 'dependencies' in json.loads((ROOT/'package.json').read_text(encoding='utf-8')) else json.loads((ROOT/'package.json').read_text(encoding='utf-8'))['devDependencies']['hyperframes']
 current=json.loads(package.read_text(encoding='utf-8'))['version'] if package.exists() else None
 checks.append({'tool':'HyperFrames','installed':current,'required':pin,'ready':current==pin,'repair':'npm ci --no-audit --no-fund'})
 py=_platform_tools.venv_python()
 checks.append({'tool':'Python / WhisperX','detail':command([str(py),'-c','import importlib.metadata as m; print(m.version("whisperx")); import PIL, yt_dlp']) if py.exists() else {'error':'missing'},'required_whisperx':'3.8.6'})
 for name,rel in [('GSAP','runtime/gsap.min.js'),('speech models','.setup/models-ready.json'),('sound library','.setup/sfx-pass.json'),('render smoke','.setup/smoke-pass.json'),('neutral font','assets/fonts/Inter-Regular.otf')]:
  checks.append({'tool':name,'present':(ROOT/rel).is_file(),'note':'Presence is not a readiness test; setup --check verifies receipts and runtime.'})
 result={'version':'2.0.0','platform':{'os':_platform_tools.system(),'arch':__import__('platform').machine()},'checks':checks,'next':'Ask the editor to run scripts/setup.py --install, then --check. Preserve existing profiles and projects.','updates':'Not queried. Use --updates for an optional network lookup. Newer versions are not automatically compatible.'}
 # Surface incomplete/missing learning instead of reporting only installed binaries.
 import importlib.util
 spec=importlib.util.spec_from_file_location('feedback',ROOT/'scripts/feedback.py');feedback=importlib.util.module_from_spec(spec);spec.loader.exec_module(feedback)
 audits=[]
 for state_path in sorted((ROOT.parent/'Projects').glob('*/job.json')):
  try:
   audit=feedback.audit(state_path.parent)
   if audit['missing_style_writeback'] or audit['mismatched_style_writeback'] or audit['receipt_missing_evidence'] or audit['final_learning_pending'] or audit['finish_pending'] or audit['open_feedback'] or ('final' in json.loads(state_path.read_text(encoding='utf-8')) and not audit['final_receipt_present']):audits.append(audit)
  except (ValueError,OSError,KeyError) as error:audits.append({'job':state_path.parent.name,'audit_error':str(error)})
 result['project_learning_attention']=audits
 if a.updates:
  result['updates']=command(_platform_tools.npm_command()+['outdated','--json','--prefix',str(ROOT)])
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
