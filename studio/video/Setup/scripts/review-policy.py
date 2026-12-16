#!/usr/bin/env python3
"""Record creator-selected review stops without inventing individual approvals."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, importlib.util, json
from pathlib import Path
from types import SimpleNamespace

spec=importlib.util.spec_from_file_location('workflow',Path(__file__).with_name('workflow.py'))
w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
MODES={'guided':[], 'streamlined':['direction','plan'], 'familiar':['rough-cut','direction','opening','plan']}

def main():
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
 q=sub.add_parser('configure');q.add_argument('job');q.add_argument('--mode',choices=MODES,default='guided');q.add_argument('--delegate',nargs='*',choices=['rough-cut','direction','opening','plan']);q.add_argument('--skip-opening',action='store_true');q.add_argument('--note',required=True)
 q=sub.add_parser('record-delegated');q.add_argument('job');q.add_argument('stage',choices=['rough-cut','direction','opening','plan']);q.add_argument('--artifact',required=True)
 q=sub.add_parser('skip-opening');q.add_argument('job')
 a=p.parse_args();job=w.job_path(a.job);state=w.read(job/'job.json')
 if a.action=='configure':
  if not a.note.strip():raise ValueError('Record the creator instruction choosing review stops.')
  delegated=a.delegate if a.delegate is not None else MODES[a.mode]
  if a.skip_opening and 'opening' not in delegated:raise ValueError('Skipping the opening requires the creator to delegate that stage.')
  w.write(job/'review-policy.json',{'version':1,'mode':a.mode,'delegated':delegated,'skip_opening':a.skip_opening,'user_instruction':a.note,'recorded':w.now(),'always_review':['complete-720p']})
  if state.get('approvals',{}).get('opening',{}).get('skipped'):
   for key in ['opening','plan','final']:state['approvals'].pop(key,None)
   w.write(job/'job.json',state)
  w.log(job,'Creator selected review policy: '+a.note);print(job/'review-policy.json');return
 policy=w.read(job/'review-policy.json')
 if not policy.get('user_instruction'):raise ValueError('No creator-authorized policy.')
 if a.action=='skip-opening':
  if not policy.get('skip_opening') or 'opening' not in policy.get('delegated',[]):raise ValueError('Opening skip was not requested.')
  state=w.check_stage(job,'opening')
  state['approvals']['opening']={'skipped':True,'artifact':None,'sha256':None,'rough_basis':w.rough_basis(job),'direction_sha256':state['approvals']['direction']['sha256'],'policy_sha256':w.sha(job/'review-policy.json'),'decision_source':'creator-delegated','note':policy['user_instruction']}
  for key in ['plan','final']:state['approvals'].pop(key,None)
  w.write(job/'job.json',state);w.log(job,'Opening render/review skipped under explicit creator policy. No unseen opening was approved.');return
 if a.stage not in policy.get('delegated',[]):raise ValueError('This stage still requires creator review.')
 w.approve(SimpleNamespace(stage=a.stage,artifact=a.artifact,note='Delegated decision under creator instruction: '+policy['user_instruction'],storyboard=[]),job)
 state=w.read(job/'job.json');state['approvals'][a.stage].update(decision_source='creator-delegated',policy_sha256=w.sha(job/'review-policy.json'));w.write(job/'job.json',state)

if __name__=='__main__':main()
