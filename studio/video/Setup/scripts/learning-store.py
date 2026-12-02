"""One locked, atomic selected-style learning store shared by live feedback and final write-back."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import contextlib,file_lock as fcntl,json,re
from datetime import datetime,timezone

def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,data):
 p.parent.mkdir(parents=True,exist_ok=True);temp=p.with_name('.'+p.name+'.tmp');temp.write_text(json.dumps(data,indent=2)+'\n', encoding='utf-8');temp.replace(p)
@contextlib.contextmanager
def transaction(root,style):
 if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',style):raise ValueError('Invalid style id.')
 path=root/'Signature Style/learning'/f'{style}.json';path.parent.mkdir(parents=True,exist_ok=True)
 with path.with_suffix('.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);data=read(path) if path.exists() else {'version':2,'style':style,'evidence':[],'candidates':[]}
  data['version']=2
  yield path,data
  write(path,data)
def upsert(data,job,item,final_sha256=None):
 ident=job+':'+item['id'];existing=next((e for e in data['evidence'] if e['id']==ident),None)
 evidence={**item,'id':ident,'job':job,'recorded':existing.get('recorded') if existing else now()}
 if final_sha256:evidence['final_sha256']=final_sha256
 if existing:existing.update(evidence);evidence=existing
 else:data['evidence'].append(evidence)
 key=item.get('candidate_key')
 if key:
  if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',key):raise ValueError('Invalid candidate key.')
  candidate=next((c for c in data['candidates'] if c['key']==key),None)
  if candidate is None:
   candidate={'key':key,'trigger':item['trigger'],'desired_behavior':item['desired_behavior'],'kind':item['kind'],'evidence_ids':[],'status':'watching'};data['candidates'].append(candidate)
  if ident not in candidate['evidence_ids']:candidate['evidence_ids'].append(ident)
  relevant=[e for e in data['evidence'] if e['id'] in candidate['evidence_ids'] and e['source']=='creator_feedback']
  count=len({e['job'] for e in relevant});candidate['creator_job_recurrence']=count
  if candidate['status'] in {'watching','promotion_proposed'} and (count>=2 or (item['source']=='creator_feedback' and item.get('always_requested'))):candidate['status']='promotion_proposed'
 return ident
