#!/usr/bin/env python3
"""Bulk inventory, reviewed descriptions, collection search and verified staging of supplied B-roll."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse,file_lock as fcntl,hashlib,json,re,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];LIB=ROOT/'Raw/Library';SUPPORTED={'.mp4','.mov','.webm','.m4v','.png','.jpg','.jpeg','.webp'}
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(4*1024*1024),b''):h.update(block)
 return h.hexdigest()
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);temp=p.with_suffix(p.suffix+'.tmp');temp.write_text(json.dumps(v,indent=2)+'\n', encoding='utf-8');temp.replace(p)
def index():return json.loads((LIB/'index.json').read_text(encoding='utf-8')) if (LIB/'index.json').exists() else {'version':2,'items':[]}
def job_path(name):
 if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',name):raise ValueError('Invalid job name.')
 job=ROOT/'Projects'/name
 if not (job/'job.json').exists():raise ValueError('Initialize the job first.')
 return job
def add(src,data,description,tags,rights,collection,provided_for_job=None):
 if src.is_symlink() or not src.is_file() or src.suffix.lower() not in SUPPORTED:raise ValueError('Supply a real supported image or video file.')
 ident=digest(src)[:20];existing=next((x for x in data['items'] if x['id']==ident),None)
 if existing:
  existing['collections']=sorted(set(existing.get('collections',[])+([collection] if collection else [])))
  if provided_for_job:existing['provided_for_jobs']=sorted(set(existing.get('provided_for_jobs',[])+[provided_for_job]))
  return ident,False
 folder=LIB/ident;folder.mkdir(parents=True,exist_ok=True);dest=folder/src.name
 if src!=dest:shutil.copy2(src,dest)
 if digest(dest)!=digest(src):raise ValueError('Media copy verification failed.')
 meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(dest)],text=True))
 duration=float(meta.get('format',{}).get('duration',0));times=[duration*.15,duration*.5,duration*.85] if duration else [0]
 for i,t in enumerate(times):subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(dest),'-frames:v','1','-vf','scale=480:-2',str(folder/f'frame-{i+1}.jpg')],check=True)
 item={'id':ident,'name':src.name,'path':str(dest.relative_to(ROOT)),'sha256':digest(dest),'description':description,'tags':tags,'rights':rights,'collections':[collection] if collection else [],'review_status':'described' if description else 'needs_visual_review','metadata':meta,'preview_frames':[str((folder/f'frame-{i+1}.jpg').relative_to(ROOT)) for i in range(len(times))]}
 item['provided_for_jobs']=[provided_for_job] if provided_for_job else []
 data['items'].append(item);return ident,True

def main():
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
 for name in ['add','import']:
  q=sub.add_parser(name);q.add_argument('source',type=Path);q.add_argument('--description',default='');q.add_argument('--tags',nargs='*',default=[]);q.add_argument('--rights',default='creator-supplied; confirm intended use');q.add_argument('--collection',default='');q.add_argument('--recursive',action='store_true');q.add_argument('--job',help='Use only when the creator supplied this batch for this specific edit.')
 q=sub.add_parser('describe');q.add_argument('asset_id');q.add_argument('--description',required=True);q.add_argument('--tags',nargs='*',default=[]);q.add_argument('--collection');q.add_argument('--evidence',required=True,help='Actual inspected frames or passages; do not infer scenes from filenames.')
 q=sub.add_parser('find');q.add_argument('query',nargs='?',default='');q.add_argument('--unreviewed',action='store_true')
 q=sub.add_parser('policy');q.add_argument('--reuse',choices=['provided-or-requested','automatic'],required=True);q.add_argument('--note',required=True,help='Actual creator standing instruction or revocation.')
 q=sub.add_parser('stage');q.add_argument('asset_id');q.add_argument('--job',required=True);q.add_argument('--note',default='',help='Actual creator agreement to use older library footage in this job.')
 a=p.parse_args();LIB.mkdir(parents=True,exist_ok=True)
 with (LIB/'.index.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);data=index()
  if a.action in {'add','import'}:
   if a.job:job_path(a.job)
   source=a.source.expanduser()
   if source.is_dir():
    if a.action!='import':raise ValueError('Use import for a folder.')
    source=source.resolve()
    if source==LIB or source.is_relative_to(LIB) or LIB.is_relative_to(source):raise ValueError('Import a separate supplied-media folder, not this library or the workspace containing it.')
    paths=sorted(x for x in (source.rglob('*') if a.recursive else source.iterdir()) if x.is_file() and not x.is_symlink() and x.suffix.lower() in SUPPORTED)
   else:paths=[source]
   results=[]
   for src in paths:
    ident,new=add(src.resolve(),data,a.description,a.tags,a.rights,a.collection,a.job);results.append({'id':ident,'added':new});write(LIB/'index.json',data)
   if len(results)==1 and a.action=='add':print(results[0]['id'])
   else:print(json.dumps({'items':results,'added':sum(x['added'] for x in results),'existing':sum(not x['added'] for x in results),'next':'Inspect preview_frames and relevant moving passages, then describe actual scenes and organize collections.'},indent=2))
  elif a.action=='describe':
   if not a.description.strip() or not a.evidence.strip():raise ValueError('Record an actual description and inspection evidence.')
   item=next((x for x in data['items'] if x['id']==a.asset_id),None)
   if item is None:raise ValueError('Unknown media asset.')
   item.update(description=a.description,tags=a.tags,review_status='reviewed',inspection_evidence=a.evidence)
   if a.collection:item['collections']=sorted(set(item.get('collections',[])+[a.collection]))
   write(LIB/'index.json',data);print(item['id'])
  elif a.action=='find':
   terms=a.query.casefold().split();print(json.dumps([x for x in data['items'] if (not a.unreviewed or x.get('review_status')!='reviewed') and all(term in ' '.join([x['name'],x['description'],*x['tags'],*x.get('collections',[])]).casefold() for term in terms)],indent=2))
  elif a.action=='policy':
   if not a.note.strip():raise ValueError('Record the actual creator standing instruction.')
   path=ROOT/'Signature Style/profile.json';profile=json.loads(path.read_text(encoding='utf-8'));profile.setdefault('library_preferences',{})['broll']={'reuse':a.reuse,'instruction':a.note};write(path,profile);print(json.dumps(profile['library_preferences']['broll'],indent=2))
  else:
   job=job_path(a.job)
   item=next((x for x in data['items'] if x['id']==a.asset_id),None)
   if item is None:raise ValueError('Unknown media asset.')
   usage={'basis':'job-request','instruction':a.note.strip()}
   if not usage['instruction']:
    if a.job in item.get('provided_for_jobs',[]):usage={'basis':'provided-for-job','instruction':'Creator supplied this asset for '+a.job}
    else:
     live=json.loads((ROOT/'Signature Style/profile.json').read_text(encoding='utf-8')).get('library_preferences',{}).get('broll',{});frozen=job/'context/Signature Style/profile.json';profile=json.loads(frozen.read_text(encoding='utf-8')) if frozen.exists() else {};policy=profile.get('library_preferences',{}).get('broll',{})
     if policy.get('reuse')!='automatic' or not policy.get('instruction','').strip() or policy!=live:raise ValueError('Older library footage needs creator agreement for this edit with --note, or an explicit standing instruction included in this job context. Current-job uploads can be imported with --job.')
     usage={'basis':'standing-instruction','instruction':policy['instruction']}
   src=(ROOT/item['path']).resolve()
   if not src.is_relative_to(LIB.resolve()) or digest(src)!=item['sha256']:raise ValueError('Library media changed.')
   dest=job/'assets/broll'/(item['id']+src.suffix.lower());dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest)
   if digest(dest)!=item['sha256']:raise ValueError('Staged media verification failed.')
   write(dest.with_suffix(dest.suffix+'.json'),{**item,'usage_authorization':usage,'staged_path':str(dest.relative_to(job))});print(dest.relative_to(job))
if __name__=='__main__':
 try:main()
 except (ValueError,OSError,subprocess.CalledProcessError) as e:raise SystemExit(str(e))
