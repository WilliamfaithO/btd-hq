#!/usr/bin/env python3
"""Creator-owned reusable animation source snapshots, versioned by bytes and isolated by style."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse,file_lock as fcntl,hashlib,importlib.util,json,re,shutil
from pathlib import Path
SETUP=Path(__file__).resolve().parents[1];ROOT=SETUP.parent
s=importlib.util.spec_from_file_location('workflow',SETUP/'scripts/workflow.py');w=importlib.util.module_from_spec(s);s.loader.exec_module(w)
BASE=ROOT/'Signature Style/Animations'
def library(style):return BASE/w.slug(style)
def index(style):
 path=library(style)/'index.json'
 return w.read(path) if path.exists() else {'version':1,'style':style,'reuse_policy':{'reuse':'suggest','instruction':''},'items':[]}
def manifest(source):
 result={}
 for p in sorted(source.rglob('*')):
  if p.is_symlink():raise ValueError('Freeze real component files, not linked inputs.')
  if not p.is_file():continue
  rel=p.relative_to(source)
  if any(x in {'node_modules','.git','__pycache__','raw','outputs','context','history'} for x in rel.parts):raise ValueError('Save an isolated reusable component and its assets, not a job or runtime/cache tree.')
  if p.suffix.lower() in {'.mp4','.mov','.m4v','.mkv','.webm'}:raise ValueError('Save editable animation source; bind the next job media instead of capturing a recording or rendered movie.')
  if p.suffix.lower() in {'.html','.css','.js','.mjs','.json'}:
   text=p.read_text(encoding='utf-8')
   if 'file://' in text or re.search(r'(?:src|href)=[\'\"](?:/|\.\./)',text):raise ValueError('Make component asset references self-contained or expose them as new-job bindings.')
  result[str(rel)]=w.sha(p)
 if not result or not any(Path(name).suffix.lower() in {'.html','.js','.mjs','.json'} for name in result):raise ValueError('Include actual editable animation code or recipe data.')
 return result

def verified(source,files):
 if manifest(source)!=files:raise ValueError('Animation source snapshot changed; choose an intact saved version.')

def main():
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
 q=sub.add_parser('save');q.add_argument('job');q.add_argument('--source',required=True);q.add_argument('--id',required=True);q.add_argument('--name',required=True);q.add_argument('--purpose',required=True);q.add_argument('--note',required=True,help='Actual creator request to save this animation; saving alone does not authorize future use.');q.add_argument('--tags',nargs='*',default=[]);q.add_argument('--parameters',type=Path);q.add_argument('--artifact')
 q=sub.add_parser('find');q.add_argument('query',nargs='?',default='');q.add_argument('--style',default='signature')
 q=sub.add_parser('policy');q.add_argument('--style',default='signature');q.add_argument('--reuse',choices=['suggest','automatic'],required=True);q.add_argument('--note',required=True,help='Actual creator standing instruction or revocation.')
 q=sub.add_parser('stage');q.add_argument('animation_id');q.add_argument('--job',required=True);q.add_argument('--as',dest='alias');q.add_argument('--version');q.add_argument('--note',default='',help='Actual creator agreement to use this saved animation in this job.')
 a=p.parse_args()
 if a.action=='find':
  terms=a.query.casefold().split();data=index(a.style);print(json.dumps([x for x in data['items'] if all(t in ' '.join([x['name'],x['purpose'],*x.get('tags',[])]).casefold() for t in terms)],indent=2));return
 if a.action=='policy':
  if not a.note.strip():raise ValueError('Record the actual creator standing instruction.')
  home=library(a.style);home.mkdir(parents=True,exist_ok=True)
  with (home/'.index.lock').open('a') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);data=index(a.style);data['reuse_policy']={'reuse':a.reuse,'instruction':a.note};w.write(home/'index.json',data)
  print(json.dumps(data['reuse_policy'],indent=2));return
 job=w.job_path(a.job);state=w.read(job/'job.json');style=state['style'];home=library(style);home.mkdir(parents=True,exist_ok=True)
 if a.action=='save':
  ident=w.slug(a.id);source=w.inside(job,a.source)
  if not source.is_dir() or source==job or not any(source.is_relative_to(job/name) for name in ['parts','assets','builders','hf-graphics']):raise ValueError('Save an isolated reusable source directory under parts, assets, builders or hf-graphics.')
  if not all(v.strip() for v in [a.name,a.purpose,a.note]):raise ValueError('Record a name, purpose and actual creator save instruction.')
  files=manifest(source);version=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()[:20]
  artifact=None
  if a.artifact:
   path=w.inside(job,a.artifact);digest=w.sha(path)
   approved=any(x.get('sha256')==digest for x in state.get('approvals',{}).values())
   artifact={'job_path':str(path.relative_to(job)),'sha256':digest,'job_artifact_approved':approved,'limitation':'Approval of a job artifact does not by itself verify correspondence to this source snapshot.'}
  parameters=w.read(a.parameters) if a.parameters else {'adapt':['copy','fonts','colors','geometry/aspect','word/contact timing','media','sound']}
  with (home/'.index.lock').open('a') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);data=index(style);snapshot=home/ident/'versions'/version
   if not snapshot.exists():snapshot.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(source,snapshot)
   verified(snapshot,files)
   entry=next((x for x in data['items'] if x['id']==ident),None)
   revision={'version':version,'files':files,'source_job':job.name,'source_path':str(source.relative_to(job)),'saved':w.now(),'creator_instruction':a.note,'artifact':artifact,'parameters':parameters}
   if entry is None:entry={'id':ident,'name':a.name,'purpose':a.purpose,'tags':a.tags,'versions':[]};data['items'].append(entry)
   if not any(x['version']==version for x in entry['versions']):entry['versions'].append(revision)
   entry.update(name=a.name,purpose=a.purpose,tags=a.tags,current_version=version);w.write(home/'index.json',data)
  w.log(job,'Editable animation saved at creator request: '+style+'/'+ident+' @ '+version+' | '+a.note)
  print(json.dumps({'id':ident,'version':version,'style':style,'files':len(files),'snapshot':str(snapshot.relative_to(ROOT))},indent=2));return
 # Frozen input cannot acquire standing permission silently; a live revocation also takes effect.
 frozen=job/'context/Signature Style/Animations'/style/'index.json';live=index(style);selected=w.read(frozen) if frozen.is_file() else live
 policy=selected.get('reuse_policy',{});usage={'basis':'job-request','instruction':a.note.strip()}
 if not usage['instruction']:
  if not frozen.is_file() or policy.get('reuse')!='automatic' or not policy.get('instruction','').strip() or policy!=live.get('reuse_policy',{}):raise ValueError('Saving is not permission to reuse. Record creator agreement for this job with --note, or use an explicit standing instruction included in this job context.')
  usage={'basis':'standing-instruction','instruction':policy['instruction']}
 data=selected if not a.version else live
 entry=next((x for x in data['items'] if x['id']==a.animation_id),None)
 if entry is None:raise ValueError('Animation is not in this selected style context. Use a new context/job or name an explicitly selected current version.')
 version=a.version or entry['current_version']
 if not re.fullmatch(r'[0-9a-f]{20}',version):raise ValueError('Invalid animation version.')
 revision=next((x for x in entry['versions'] if x['version']==version),None)
 if revision is None:raise ValueError('Unknown saved animation version.')
 snapshot=home/w.slug(a.animation_id)/'versions'/version;verified(snapshot,revision['files'])
 alias=w.slug(a.alias or a.animation_id);dest=job/'assets/animations'/alias;receipt=job/'assets/animations'/(alias+'.json')
 if dest.is_symlink() or not dest.resolve().is_relative_to(job):raise ValueError('Animation binding must stay inside this job.')
 if dest.exists():
  verified(dest,revision['files'])
  if not receipt.exists() or w.read(receipt).get('version')!=version:raise ValueError('Use a distinct local binding for a different version; do not overwrite edited work.')
 else:dest.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(snapshot,dest)
 verified(dest,revision['files']);w.write(receipt,{'id':entry['id'],'style':style,'version':version,'files':revision['files'],'parameters':revision['parameters'],'source_job':revision['source_job'],'usage_authorization':usage,'staged_path':str(dest.relative_to(job))})
 if (job/'recipe.json').exists():
  config=w.read(job/'recipe.json');bindings=config.setdefault('design',{}).setdefault('animation_bindings',[]);name=str(receipt.relative_to(job))
  if name not in bindings:bindings.append(name);w.write(job/'recipe.json',config)
 w.log(job,'Saved animation staged: '+style+'/'+entry['id']+' @ '+version+'; adapt to this job and review the actual result.');print(dest.relative_to(job))
if __name__=='__main__':
 try:main()
 except (ValueError,OSError,KeyError) as e:raise SystemExit(str(e))
