#!/usr/bin/env python3
"""Capture actual revision feedback immediately; retain scope, outcome and final write-back evidence."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse,hashlib,importlib.util,json
from pathlib import Path
SETUP=Path(__file__).resolve().parents[1];ROOT=SETUP.parent

def module(name):
 s=importlib.util.spec_from_file_location(name,SETUP/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
w=module('workflow');store=module('learning-store')
def journal(job):return w.read(job/'feedback.json') if (job/'feedback.json').exists() else {'version':1,'items':[]}
def correction(item):
 return {'id':item['id'],'scope':item['scope'],'source':item['source'],'evidence':item['quote']+' | '+item.get('context','')+((' | changed: '+item['resolution']['change']) if item.get('resolution') else ''),'creator_quote':item['quote'],'trigger':item['trigger'],'desired_behavior':item['desired_behavior'],'kind':item['kind'],'candidate_key':item.get('candidate_key'),'always_requested':item.get('always_requested',False),'feedback_state':'resolved' if item.get('resolution') else 'recorded','resolution':item.get('resolution')}
def publish(job,item):
 if item['scope']!='style':return None
 style=w.read(job/'job.json')['style']
 with store.transaction(ROOT,style) as (path,data):
  ident=store.upsert(data,job.name,correction(item))
  human=ROOT/'Signature Style/Learnings.md' if style=='signature' else ROOT/'Signature Style/styles'/style/'Learnings.md';human.parent.mkdir(parents=True,exist_ok=True)
  prior=human.read_text(encoding='utf-8') if human.exists() else '# Learnings\n';marker='<!-- feedback:'+ident+' -->'
  if marker not in prior:human.write_text(prior.rstrip()+'\n\n'+marker+'\n'+item['quote']+'\n\nWhen: '+item['trigger']+'\n\nRequested behavior: '+item['desired_behavior']+'\n', encoding='utf-8')
 return ident

def merge_review(job,review):
 # The journal supplies feedback even if the final handoff accidentally omitted it.
 merged={c['id']:dict(c) for c in review.get('corrections',[])}
 for item in journal(job)['items']:
  c=correction(item);prior=merged.get(c['id'],{});merged[c['id']]={**prior,**c}
 return {**review,'corrections':list(merged.values())}

def audit(job):
 state=w.read(job/'job.json');items=journal(job)['items'];path=ROOT/'Signature Style/learning'/f'{state["style"]}.json';data=w.read(path) if path.exists() else {'evidence':[]}
 evidence={e['id']:e for e in data['evidence']};present=set(evidence);missing=[item['id'] for item in items if item['scope']=='style' and job.name+':'+item['id'] not in present]
 mismatched=[item['id'] for item in items if item['scope']=='style' and job.name+':'+item['id'] in present and any(evidence[job.name+':'+item['id']].get(k)!=item[k] for k in ['trigger','desired_behavior','source'])]
 final=state.get('final');receipt=w.read(job/'learning-receipt.json') if (job/'learning-receipt.json').exists() else None
 return {'job':job.name,'style':state['style'],'feedback_count':len(items),'open_feedback':[x['id'] for x in items if not x.get('resolution')],'missing_style_writeback':missing,'mismatched_style_writeback':mismatched,'receipt_missing_evidence':[ident for ident in (receipt or {}).get('evidence_ids',[]) if ident not in present],'final_learning_pending':bool(final and (final.get('learning_pending') or (job/'learning.pending').exists())),'finish_pending':(job/'finish.pending').exists(),'final_receipt_present':bool(receipt and final and receipt.get('final_sha256')==final['sha256']),'learning_path':str(path.relative_to(ROOT))}

def main():
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
 q=sub.add_parser('record');q.add_argument('job');q.add_argument('--quote',required=True);q.add_argument('--trigger',required=True);q.add_argument('--behavior',required=True);q.add_argument('--scope',choices=['job','style'],default='job');q.add_argument('--context',default='');q.add_argument('--source',choices=['creator_feedback','self_caught','assistant_proposal'],default='creator_feedback');q.add_argument('--kind',choices=['style_preference','mechanical_bug','job_only'],default='style_preference');q.add_argument('--key');q.add_argument('--always',action='store_true');q.add_argument('--id')
 q=sub.add_parser('resolve');q.add_argument('job');q.add_argument('feedback_id');q.add_argument('--change',required=True);q.add_argument('--evidence',required=True)
 for name in ['list','audit']:
  q=sub.add_parser(name);q.add_argument('job')
 a=p.parse_args();job=w.job_path(a.job)
 if a.action=='audit':print(json.dumps(audit(job),indent=2));return
 if a.action=='list':print(json.dumps(journal(job),indent=2));return
 with (job/'.feedback.lock').open('a') as handle:
  import file_lock as fcntl
  fcntl.flock(handle,fcntl.LOCK_EX);data=journal(job)
  if a.action=='record':
   if not all(v.strip() for v in [a.quote,a.trigger,a.behavior]):raise ValueError('Record actual feedback, its trigger and intended behavior.')
   if a.always and (a.source!='creator_feedback' or a.scope!='style'):raise ValueError('Only an actual creator style instruction can request an always preference.')
   if a.kind=='job_only' and a.scope!='job':raise ValueError('Keep a job-only decision local.')
   key=w.slug(a.key) if a.key else None
   ident=w.slug(a.id) if a.id else 'fb-'+hashlib.sha256(json.dumps([a.quote,a.trigger,a.behavior,a.scope,a.source]).encode()).hexdigest()[:12]
   item=next((x for x in data['items'] if x['id']==ident),None)
   if item and [item['quote'],item['trigger'],item['desired_behavior'],item['scope']]!=[a.quote,a.trigger,a.behavior,a.scope]:raise ValueError('Feedback id already has different evidence; preserve it and record a new correction.')
   if item is None:
    item={'id':ident,'quote':a.quote,'trigger':a.trigger,'desired_behavior':a.behavior,'scope':a.scope,'source':a.source,'kind':a.kind,'candidate_key':key,'always_requested':a.always,'context':a.context,'recorded':w.now()};data['items'].append(item);w.write(job/'feedback.json',data);w.log(job,'Feedback recorded ['+a.scope+'] '+ident+': '+a.quote)
   publish(job,item)
  else:
   item=next((x for x in data['items'] if x['id']==a.feedback_id),None)
   if item is None:raise ValueError('Unknown feedback id.')
   evidence=w.inside(job,a.evidence)
   if not evidence.is_file() or not a.change.strip():raise ValueError('Resolve feedback against a real changed source/artifact and a specific result.')
   item['resolution']={'change':a.change,'evidence':str(evidence.relative_to(job)),'sha256':w.sha(evidence),'recorded':w.now()};w.write(job/'feedback.json',data);publish(job,item);w.log(job,'Feedback resolved '+item['id']+': '+a.change)
  print(json.dumps({'id':item['id'],'scope':item['scope'],'state':'resolved' if item.get('resolution') else 'recorded','writeback':'selected style' if item['scope']=='style' else 'current job'},indent=2))
if __name__=='__main__':
 try:main()
 except (ValueError,OSError,KeyError) as e:raise SystemExit(str(e))
