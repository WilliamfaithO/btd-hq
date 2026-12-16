#!/usr/bin/env python3
"""Shared creator context, approval gates, exact-hash finalization and learning."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, file_lock as fcntl, hashlib, importlib.util, json, os, re, shutil, subprocess, sys
from contextlib import contextmanager
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('media',ROOT/'Setup/scripts/check-export-media.py');media=importlib.util.module_from_spec(spec);spec.loader.exec_module(media)
VIDEO={'.mp4','.mov','.m4v','.mkv','.webm'}
def feature(name):
 s=importlib.util.spec_from_file_location(name,ROOT/'Setup/scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def now():return datetime.now(timezone.utc).isoformat()
def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for block in iter(lambda:f.read(4*1024*1024),b''):h.update(block)
 return h.hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,data):
 p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name('.'+p.name+'.tmp');tmp.write_text(json.dumps(data,indent=2)+'\n', encoding='utf-8');tmp.replace(p)
def slug(s):
 if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',s):raise ValueError('Use a short lowercase content-name slug.')
 return s
def job_path(name):
 p=(ROOT/'Projects'/slug(name)).resolve()
 if p.parent!=ROOT/'Projects':raise ValueError('Job must stay in canonical Projects/.')
 if not (p/'job.json').is_file():raise ValueError('No initialized job: '+name)
 return p
def inside(job,value):
 p=(job/value).resolve()
 if not p.is_relative_to(job):raise ValueError('Path must stay inside canonical job: '+str(value))
 return p
def log(job,message):
 with (job/'WORKLOG.md').open('a') as f:f.write('\n'+now()+' — '+message+'\n')
def source_check(job,state):
 for item in state['sources']:
  if sha(inside(job,item['path']))!=item['sha256']:raise ValueError('Original source changed; resolve source/timeline before continuing.')
def context_check(job,state):
 receipt=state.get('context')
 if not receipt:raise ValueError('Freeze and read creator/craft context before editing.')
 manifest=job/'context/manifest.json'
 if sha(manifest)!=receipt['sha256']:raise ValueError('Frozen context manifest changed.')
 for name,digest in read(manifest).items():
  if sha(inside(job,name))!=digest:raise ValueError('Frozen context changed: '+name)
ROUGH_PREVIEW_RECEIPT = 'transcript/.rough-preview.json'

@contextmanager
def rough_lock(job):
 with (job/'transcript/.splice.lock').open('a') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise ValueError('A rough cut operation is already running for this job.') from None
  yield

def rough_artifact(job):
 preview=job/'outputs'/f'{job.name}.rough-preview.mp4'
 if preview.exists() or (job/ROUGH_PREVIEW_RECEIPT).exists():return preview
 return job/'outputs'/f'{job.name}.mp4'

def rough_basis(job):
 artifact=rough_artifact(job)
 cuts=job/'transcript/cuts.json'
 artifact_key=f'outputs/{artifact.name}'
 basis={artifact_key:sha(artifact),f'outputs/{job.name}.transcript.json':sha(job/'outputs'/f'{job.name}.transcript.json'),
        'transcript/cuts.json':sha(cuts)}
 if artifact.name.endswith('.rough-preview.mp4'):
  receipt=job/ROUGH_PREVIEW_RECEIPT
  if not receipt.is_file():raise ValueError('Rough preview is incomplete. Run splice.py again.')
  receipt_sha=sha(receipt);rendered=read(receipt)
  if (rendered.get('sha256')!=basis[artifact_key]
      or rendered.get('cuts_sha256')!=basis['transcript/cuts.json']):
   raise ValueError('Rough preview and cut sheet no longer match. Rebuild the rough cut.')
  basis[ROUGH_PREVIEW_RECEIPT]=receipt_sha
 return basis
def check_transcript(job):
 data=read(job/'outputs'/f'{job.name}.transcript.json');words=data.get('words',[])
 if not words:raise ValueError('Canonical transcript has no words.')
 previous=-1
 for w in words:
  s,e=float(w['start']),float(w['end'])
  if s<0 or e<=s or s<previous or not w.get('text','').strip():raise ValueError('Invalid or unordered canonical word timings.')
  previous=s
 raw=read(job/'transcript/words.json')
 if raw.get('unaligned') and not raw.get('unaligned_reviewed'):raise ValueError('Unreviewed alignment uncertainties.')

def delegated_check(job,stage,receipt):
 if receipt.get('decision_source')!='creator-delegated':return
 policy=read(job/'review-policy.json')
 if not policy.get('user_instruction') or stage not in policy.get('delegated',[]) or receipt.get('policy_sha256')!=sha(job/'review-policy.json'):raise ValueError('Delegated '+stage+' decision is stale or outside the current creator policy.')

def checked_opening(job,state):
 opening=state.get('approvals',{}).get('opening')
 if not opening:raise ValueError('Opening acceptance or an explicit creator-authorized skip is required.')
 if opening.get('skipped'):
  policy=read(job/'review-policy.json')
  if not policy.get('skip_opening') or 'opening' not in policy.get('delegated',[]) or not policy.get('user_instruction') or opening.get('policy_sha256')!=sha(job/'review-policy.json') or opening.get('rough_basis')!=rough_basis(job) or opening.get('direction_sha256')!=state['approvals']['direction']['sha256']:raise ValueError('Opening skip is stale or unauthorized.')
 else:
  delegated_check(job,'opening',opening)
  if sha(inside(job,opening['artifact']))!=opening['sha256']:raise ValueError('Accepted opening changed or missing.')
 return opening
def check_stage(job,stage):
 if stage=='rough-cut':
  state=read(job/'job.json');source_check(job,state);context_check(job,state)
  return state
 with rough_lock(job):
  state=read(job/'job.json');source_check(job,state);context_check(job,state)
  rough=state.get('approvals',{}).get('rough-cut')
  if not rough:raise ValueError('Rough cut/transcript changed or not approved.')
  basis=rough_basis(job)
  if rough['basis']!=basis:raise ValueError('Rough cut/transcript changed or not approved.')
  delegated_check(job,'rough-cut',rough)
  check_transcript(job)
  if ROUGH_PREVIEW_RECEIPT in basis:feature('splice').ensure_native_cut(job,state,basis)
 if stage=='direction':return state
 direction=state.get('approvals',{}).get('direction')
 if not direction or direction.get('rough_basis')!=basis:raise ValueError('Approve the creative plan or selected storyboard before building the opening.')
 delegated_check(job,'direction',direction)
 for name,digest in direction.get('files',{}).items():
  if sha(inside(job,name))!=digest:raise ValueError('Creative plan/storyboard changed; review the changed direction before rendering.')
 if not direction.get('files') or direction.get('sha256')!=sha(job/'creative-plan.md'):raise ValueError('Approved creative plan is missing or changed.')
 if stage=='opening':return state
 plan=state.get('approvals',{}).get('plan')
 if not plan or plan['sha256']!=sha(job/'graphics-plan.json'):raise ValueError('Complete plan changed or not approved at Gate 1.')
 delegated_check(job,'plan',plan)
 if not (job/'graphics-plan.md').is_file() or plan.get('human_plan_sha256')!=sha(job/'graphics-plan.md'):raise ValueError('Human plan changed or missing; resolve its approval scope.')
 opening=checked_opening(job,state)
 if plan['opening_sha256']!=opening['sha256'] or plan['rough_basis']!=basis:raise ValueError('Plan is not bound to current opening/timeline.')
 return state
def duration(path):
 data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(path)],text=True))
 return float(data['format']['duration']),data

def preview_ready(job,artifact):
 check_stage(job,'full');artifact=inside(job,artifact)
 if artifact.parent!=job/'outputs' or artifact.suffix.lower()!='.mp4':raise ValueError('Review must be an MP4 inside this job outputs/.')
 if artifact==job/'outputs'/f'{job.name}.rough-preview.mp4':
  raise ValueError('Use the styled render for creative review. The rough preview is for the rough-cut check.')
 spec=importlib.util.spec_from_file_location('v2build',ROOT/'Setup/scripts/video-build.py');vb=importlib.util.module_from_spec(spec);spec.loader.exec_module(vb)
 expected=vb.preview_contract(vb.contract(job));w,h,fps,stream=media.probe(artifact)
 if (w,h,str(fps))!=(expected['width'],expected['height'],str(Fraction(expected['fps']))) or Fraction(stream.get('avg_frame_rate','0/1'))!=fps:raise ValueError('Creative review must use the 720p contract at source cadence.')
 actual,data=duration(artifact);total,_=duration(job/'outputs'/f'{job.name}.mp4')
 if abs(actual-total)>max(.12,2/float(fps)):raise ValueError('Review duration differs from the locked cut.')
 if not any(s['codec_type']=='audio' for s in data['streams']):raise ValueError('Review needs the intended audio track (explicit silence is valid for a silent graphic).')
 return {'artifact':str(artifact.relative_to(job)),'sha256':sha(artifact),'width':w,'height':h,'fps':str(fps),'duration':actual}

def opening_media_check(job,artifact):
 if artifact==job/'outputs'/f'{job.name}.rough-preview.mp4':
  raise ValueError('Use the styled render for creative review. The rough preview is for the rough-cut check.')
 spec=importlib.util.spec_from_file_location('v2build',ROOT/'Setup/scripts/video-build.py');vb=importlib.util.module_from_spec(spec);spec.loader.exec_module(vb)
 expected=vb.preview_contract(vb.contract(job));width,height,fps,stream=media.probe(artifact)
 if (width,height,str(fps))!=(expected['width'],expected['height'],str(Fraction(expected['fps']))) or Fraction(stream.get('avg_frame_rate','0/1'))!=fps:raise ValueError('Opening acceptance requires the 720p source-cadence artifact.')
 _,data=duration(artifact)
 if not any(s['codec_type']=='audio' for s in data['streams']):raise ValueError('Opening is missing its intended audio track.')

def creative_basis(job):
 state=read(job/'job.json')
 return {'rough':rough_basis(job),'plan':sha(job/'graphics-plan.json'),'human_plan':sha(job/'graphics-plan.md'),'direction':state['approvals']['direction']['sha256'],'recipe':sha(job/'recipe.json') if (job/'recipe.json').exists() else None}

def native_authorized(job):
 check_stage(job,'full');state=read(job/'job.json');receipt=state.get('creative_review')
 if not receipt or receipt.get('basis')!=creative_basis(job):raise ValueError('Accept the complete 720p review and authorize native production first.')
 if sha(inside(job,receipt['artifact']))!=receipt['sha256']:raise ValueError('Accepted review changed.')
 settings=read(job/'export-settings.json') if (job/'export-settings.json').exists() else {}
 auth=settings.get('native_production',{})
 if not auth.get('user_instruction') or auth.get('review_sha256')!=receipt['sha256']:raise ValueError('Native production authorization is missing or for another review.')
 return receipt

def accept_review(a,job):
 if not a.note.strip():raise ValueError('Record the actual instruction accepting this review and authorizing native export.')
 receipt=preview_ready(job,a.artifact);receipt.update(basis=creative_basis(job),note=a.note,recorded=now())
 state=read(job/'job.json');state['creative_review']=receipt;write(job/'job.json',state)
 settings=read(job/'export-settings.json') if (job/'export-settings.json').exists() else {}
 settings['native_production']={'review_sha256':receipt['sha256'],'user_instruction':a.note,'recorded':now()};write(job/'export-settings.json',settings)
 log(job,'Complete 720p creative review accepted; native production authorized: '+a.note)
 print(json.dumps(receipt,indent=2))

def review_ready(job,artifact):
 native_authorized(job);artifact=inside(job,artifact)
 if artifact.parent!=job/'outputs' or artifact.suffix.lower()!='.mp4':raise ValueError('Selected complete candidate must be an MP4 in this job outputs/.')
 expected,_,_=media.expected_media(job);w,h,fps,stream=media.probe(artifact)
 if (w,h,fps)!=expected or Fraction(stream.get('avg_frame_rate','0/1'))!=fps:raise ValueError('Candidate fails original/approved native geometry/cadence contract.')
 actual,data=duration(artifact);base,_=duration(job/'outputs'/f'{job.name}.mp4')
 if abs(actual-base)>max(.12,2/float(fps)):raise ValueError('Complete candidate duration does not match locked cut.')
 if not any(s['codec_type']=='audio' for s in data['streams']):raise ValueError('Complete candidate has no audio stream.')
 return {'artifact':str(artifact.relative_to(job)),'sha256':sha(artifact),'duration':actual,'width':w,'height':h,'fps':str(fps)}
def qa_check(job,artifact,receipt):
 qa=read(job/'qa.json')
 if qa.get('sha256')!=receipt['sha256'] or inside(job,qa.get('artifact',''))!=artifact:raise ValueError('QA is not for this exact artifact/hash.')
 for kind in ['visual','audio']:
  item=qa.get(kind,{})
  if item.get('result')!='pass' or not item.get('notes','').strip() or not item.get('reviewer','').strip():raise ValueError('Record actual '+kind+' review, reviewer and evidence in qa.json. Never assert unperformed QA.')
 return qa

def new_job(a):
 name=slug(a.job);job=ROOT/'Projects'/name
 selected=slug(a.style)
 if selected!='signature' and not (ROOT/'Signature Style/styles'/selected/'STYLE.md').is_file():raise ValueError('Describe and save the selected creator style before starting its job.')
 if job.exists():raise ValueError('Job already exists; resume it rather than creating a derivative.')
 sources=[Path(p).expanduser().resolve() for p in a.source]
 if not sources or len({p.name for p in sources})!=len(sources):raise ValueError('Supply unique source filenames.')
 for p in sources:
  if not p.is_file() or p.suffix.lower() not in VIDEO:raise ValueError('Not a supported source video: '+str(p))
 job.mkdir(parents=True)
 for folder in ['raw','transcript','audio','assets/broll','outputs','opening-preview','public','parts','context']:(job/folder).mkdir(parents=True,exist_ok=True)
 shutil.copy2(ROOT/'Setup/templates/WORKLOG.md',job/'WORKLOG.md')
 state={'version':1,'job':name,'style':slug(a.style),'created':now(),'sources':[],'approvals':{}}
 for p in sources:
  dest=job/'raw'/p.name;shutil.copy2(p,dest)
  digest=sha(dest)
  if digest!=sha(p):raise ValueError('Source copy verification failed; original retained.')
  w,h,fps,stream=media.probe(dest)
  state['sources'].append({'path':str(dest.relative_to(job)),'sha256':digest,'width':w,'height':h,'fps':str(fps),'metadata':stream})
 write(job/'job.json',state)
 # Preserve the supplied Raw/recording as well as its verified project copy.
 log(job,'Intake complete; original sources verified and preserved in raw/. Style: '+a.style)
 print(job)
def context(a,job):
 state=read(job/'job.json')
 if state.get('context'):context_check(job,state);print(job/'context/brief.md');return
 profile=read(ROOT/'Signature Style/profile.json')
 if profile.get('status') not in {'provisional','approved'}:raise ValueError('Use a defined provisional baseline or an actually approved creator profile.')
 if profile.get('status')=='approved' and not profile.get('approval_evidence','').strip():raise ValueError('An approved profile needs actual creator evidence; a provisional first edit must stay labeled provisional.')
 selected=state['style'];style=ROOT/'Signature Style/My Style.md' if selected=='signature' else ROOT/'Signature Style/styles'/selected/'STYLE.md'
 human=ROOT/'Signature Style/Learnings.md' if selected=='signature' else style.parent/'Learnings.md'
 if style.is_file() and not human.exists():human.write_text('# Learnings for '+selected+'\n', encoding='utf-8')
 if not style.is_file():raise ValueError('Selected creator style not defined.')
 learning=ROOT/'Signature Style/learning'/f'{selected}.json'
 if not learning.exists():write(learning,{'version':1,'style':selected,'evidence':[],'candidates':[]})
 animations=ROOT/'Signature Style/Animations'/selected/'index.json'
 if not animations.exists():write(animations,{'version':1,'style':selected,'items':[]})
 files=[ROOT/'Signature Style/profile.json',style,learning,human,animations]+[ROOT/'Setup/references'/n for n in ['motion-language.md','motion.md','motion-examples.md','grading.md','build-craft.md','hyperframes.md','effects.json','finishing.md','creator-library.md','learning.md','revisions.md']]+[ROOT/'Setup/workflows/motion-language/motion.js']
 manifest={}
 for p in files:
  rel=p.relative_to(ROOT);rel=Path(*rel.parts[1:]) if rel.parts[0]=='Setup' else rel;dest=job/'context'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
  manifest[str(dest.relative_to(job))]=sha(dest)

 # Fonts and recipe knowledge are real inputs, frozen with the selected profile.
 extra=[ROOT/'Setup/recipes/catalog.json',ROOT/'Setup/recipes/motion-directions.json',ROOT/'Setup/references/recipes.md']
 extra += sorted((ROOT/'Setup/references/motion-language').glob('*'))
 extra += [ROOT/'Setup/workflows/motion-language'/name for name in ['components.js','craft.js','template-player.js','effect-components.js','advanced-components.js','three-scenes.js','three-scenes.mjs','optical-glass.js']]
 extra += [p for group in ['materials','effect-samples','three'] for p in (ROOT/'Setup/assets'/group).glob('*') if p.is_file()]
 extra += [ROOT/'Setup/recipes/effects-catalog.json',ROOT/'Setup/references/taste-defaults.json',ROOT/'Setup/references/craft.md',ROOT/'Setup/references/construction.md',ROOT/'Setup/references/action-sound.md',ROOT/'Setup/references/motion-engine-findings.md']
 for font in profile.get('fonts',{}).values():
  if font.get('path'):
   original=(ROOT/font['path']).resolve()
   if not original.is_relative_to(ROOT) or not original.is_file():raise ValueError('Creator font must exist inside this workspace.')
   extra.append(original)
 for original in extra:
  dest=job/'context'/original.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(original,dest);manifest[str(dest.relative_to(job))]=sha(dest)
 brief=job/'context/brief.md'
 brief.write_text(feature('context-brief').build(profile=json.dumps(profile,indent=2),style=style.read_text(encoding='utf-8'),learning=read(learning),animations=read(animations),craft=(ROOT/'Setup/references/craft.md').read_text(encoding='utf-8')), encoding='utf-8')
 manifest[str(brief.relative_to(job))]=sha(brief);write(job/'context/manifest.json',manifest)
 state['context']={'sha256':sha(job/'context/manifest.json'),'created':now(),'brief_bytes':brief.stat().st_size,'reading_policy':'core plus selected references on demand','style_status':profile['status']};write(job/'job.json',state)
 log(job,'Frozen selected creator style, craft guidance and learning; read context/brief.md before planning.');print(brief)
def validate_plan(job,state,artifact):
 if artifact!=job/'graphics-plan.json':raise ValueError('Approve the canonical graphics-plan.json.')
 plan=read(artifact)
 if (job/'recipe.json').exists() and plan.get('recipe_sha256')!=sha(job/'recipe.json'):raise ValueError('Full plan must bind the current recipe.json; reconcile the human plan before approval.')
 for field in ['visual_arc','caption_system','music','sfx','beats']:
  if not plan.get(field):raise ValueError('Plan missing '+field)
 if plan.get('style')!=state['style']:raise ValueError('Plan style differs from selected style.')
 opening=checked_opening(job,state)
 if opening.get('skipped'):
  if plan.get('opening_artifact') is not None:raise ValueError('Use null opening_artifact for an explicitly skipped opening; do not claim an unseen approval.')
 elif inside(job,plan.get('opening_artifact',''))!=inside(job,opening['artifact']):raise ValueError('Plan must reuse the accepted opening.')
 if not (job/'graphics-plan.md').is_file():raise ValueError('Present the human beat plan before Gate 1.')
 total,_=duration(job/'outputs'/f'{job.name}.mp4');cursor=0
 for beat in plan['beats']:
  start,end=float(beat['start']),float(beat['end'])
  if abs(start-cursor)>.08 or end<=start:raise ValueError('Beats must cover the cut in chronological order; declare face-only holds.')
  for field in ['source','visual','type_and_caption_ownership','motion','camera','occlusion','grade','assets','sound','implementation_status']:
   if field not in beat:raise ValueError('Beat missing '+field)
  cursor=end
 if abs(cursor-total)>.12:raise ValueError('Plan does not cover complete locked cut.')
 cues=plan['sfx'].get('cues',[])
 if plan['sfx'].get('enabled') and not cues and not plan['sfx'].get('no_action_reason'):raise ValueError('Declare timestamped SFX cues or why no action needs sound.')
 if plan['music'].get('enabled') and not plan['music'].get('path'):raise ValueError('Music selected but no local track declared.')
 return opening

def direction_problems(job,require_storyboard=True):
 """Default full edits are planned beat by beat. A creator-chosen light edit skips these checks."""
 if not (job/'recipe.json').exists():return []
 cfg=read(job/'recipe.json');direction=cfg.get('direction',{})
 settings=read(job/'export-settings.json') if (job/'export-settings.json').exists() else {}
 if direction.get('treatment','full')!='full' or settings.get('mode')=='generated':return []
 problems=[];design=cfg.get('design',{})
 for i,scene in enumerate(cfg.get('scenes',[]),1):
  missing=[k for k in ['graphic','camera','sound'] if not str(scene.get('decisions',{}).get(k,'')).strip()]
  if missing:problems.append(f"Beat {i} ({scene['start']:.2f}–{scene['end']:.2f}s) needs a {', '.join(missing)} decision (\"none\"/\"hold\"/\"quiet\" plus a short reason is fine).")
 effects=design.get('effects',[]);sounds=design.get('sounds',[])
 for i,scene in enumerate(cfg.get('scenes',[]),1):
  d=scene.get('decisions',{});starts=[e for e in effects if scene['start']-.02<=float(e['start'])<scene['end']-.02]
  if any(e.get('id')!='face-reframing' for e in starts) and str(d.get('graphic','')).lower().startswith('none'):problems.append(f'Beat {i} says graphic "none" but a graphic starts there; make the decision match the plan.')
  if any(e.get('id')=='face-reframing' for e in starts) and str(d.get('camera','')).lower().startswith(('hold','none','still')):problems.append(f'Beat {i} says the camera holds but a camera move starts there; make the decision match the plan.')
 if not effects and not sounds:problems.append('This full edit has no graphics, camera moves or sound effects. Add them, or if the creator asked for something lighter, set direction.treatment to "light" and quote their words in direction.treatment_note.')
 if not any(e.get('id')=='face-reframing' for e in effects) and not str(direction.get('static_camera_reason','')).strip():
  problems.append('No camera moves are planned. Add subtle reframes and push-ins (plus a snap zoom, slow creep, slide or pull-back where a moment calls for it) with effects.py face-reframing, or record why the camera stays still in direction.static_camera_reason.')
 for e in effects:
  inp=e.get('inputs',{})
  if e.get('id')=='face-reframing' and inp.get('move','push') not in {'zoom','step','creep','snap','slide','pullback'} and float(inp.get('scale',1))>1.2:
   problems.append(f"The camera {inp.get('move','push')} at {float(e['start']):.2f}s goes to {inp['scale']}×. Keep reframes and pushes gentle (about 1.04–1.10×); use a snap zoom, step, creep, slide or pull-back for a deliberate deep moment.")
 cams=sorted((float(e['start']),float(e['end'])) for e in effects if e.get('id')=='face-reframing')
 total,_=duration(job/'outputs'/f'{job.name}.mp4') if (job/'outputs'/f'{job.name}.mp4').is_file() else (0,None)
 budget=max(1,round(total/8))
 if len(cams)>budget:problems.append(f'{len(cams)} camera moves in {total:.0f}s is too busy. Hold the frame by default: about one motivated move per idea (roughly one per 8–15s, {budget} here); let focus pulls, cutouts and graphics carry the rest.')
 for (a0,a1),(b0,b1) in zip(cams,cams[1:]):
  if .12<b0-a1<.35:problems.append(f'Camera moves at {a0:.2f}s and {b0:.2f}s leave a {b0-a1:.2f}s flash of the wide shot. Start the second where the first ends (they join smoothly) or hold wide for at least 0.35s.')
 if require_storyboard:
  manifest=job/'storyboard/manifest.json'
  if not manifest.is_file():problems.append('Make the visual storyboard (python3 scripts/storyboard.py <job>) and show it before approving the direction.')
  else:
   m=read(manifest)
   if m.get('recipe_sha256')!=sha(job/'recipe.json'):problems.append('The storyboard is out of date with recipe.json; rebuild it and show the new version.')
   elif any(not (job/f).is_file() or sha(job/f)!=h for f,h in m.get('files',{}).items()):problems.append('Storyboard files changed or are missing; rebuild it.')
 return problems

def approve(a,job):
 if a.stage=='rough-cut':
  with rough_lock(job):return record_approval(a,job)
 return record_approval(a,job)

def record_approval(a,job):
 if not a.note.strip():raise ValueError('Record the creator\'s actual approval and scope.')
 stage=a.stage;artifact=inside(job,a.artifact);state=check_stage(job,'rough-cut' if stage=='rough-cut' else 'direction' if stage=='direction' else 'opening' if stage in ['opening','plan'] else 'full')
 receipt={'artifact':str(artifact.relative_to(job)),'sha256':sha(artifact),'note':a.note,'recorded':now()}
 if stage=='rough-cut':
  if artifact!=rough_artifact(job):raise ValueError('Approve the canonical rough cut: '+str(rough_artifact(job)))
  check_transcript(job);receipt['basis']=rough_basis(job)
  for key in ['direction','opening','plan','final']:state['approvals'].pop(key,None)
 elif stage=='direction':
  if artifact!=job/'creative-plan.md' or not artifact.read_text(encoding='utf-8').strip():raise ValueError('Present and approve creative-plan.md before the opening.')
  files={str(artifact.relative_to(job)):sha(artifact)}
  if (job/'recipe.json').exists():
   files['recipe.json']=sha(job/'recipe.json')
   for scene in read(job/'recipe.json').get('scenes',[]):
    if scene.get('asset'):
     asset=inside(job,scene['asset']);files[str(asset.relative_to(job))]=sha(asset)
   for binding in read(job/'recipe.json').get('design',{}).get('media',{}).values():
    asset=inside(job,binding['path']);files[str(asset.relative_to(job))]=sha(asset)
   for cue in read(job/'recipe.json').get('design',{}).get('sounds',[]):
    asset=inside(job,cue['path']);files[str(asset.relative_to(job))]=sha(asset)
   for value in read(job/'recipe.json').get('design',{}).get('animation_bindings',[]):
    binding_receipt=inside(job,value);binding=read(binding_receipt);files[str(binding_receipt.relative_to(job))]=sha(binding_receipt)
    staged=inside(job,binding['staged_path']);current=feature('motion-library').manifest(staged)
    for name,digest in current.items():files[str(inside(job,str(Path(binding['staged_path'])/name)).relative_to(job))]=digest
    receipt.setdefault('animation_sources',[]).append({'id':binding['id'],'version':binding['version'],'adapted':current!=binding['files'],'current_files':current})
   design=read(job/'recipe.json').get('design',{})
   for value in [design.get('subject_contours'),design.get('tracking')]+list(design.get('foreground',{}).values()):
    if value:
     asset=inside(job,value);files[str(asset.relative_to(job))]=sha(asset)
   for event in design.get('effects',[]):
    for field in ['article','post']:
     value=event.get('inputs',{}).get(field)
     if value:
      asset=inside(job,value);files[str(asset.relative_to(job))]=sha(asset)
  problems=direction_problems(job)
  if problems:raise ValueError('Not ready to approve the direction:\n- '+'\n- '.join(problems))
  if (job/'storyboard/manifest.json').is_file() and read(job/'recipe.json').get('direction',{}).get('treatment','full')=='full':
   board=read(job/'storyboard/manifest.json');files['storyboard/manifest.json']=sha(job/'storyboard/manifest.json');files.update(board['files'])
  for name in a.storyboard:
   frame=inside(job,name)
   if frame.suffix.lower() not in {'.png','.jpg','.jpeg','.webp'} or not frame.is_file() or not frame.stat().st_size:raise ValueError('Storyboard approval must name actual presented image files.')
   files[str(frame.relative_to(job))]=sha(frame)
  receipt.update(files=files,rough_basis=rough_basis(job))
  for key in ['opening','plan','final']:state['approvals'].pop(key,None)
 elif stage=='opening':
  if artifact.parent!=job/'outputs':raise ValueError('Opening render belongs in job outputs/.')
  opening_media_check(job,artifact)
  length,_=duration(artifact);total,_=duration(job/'outputs'/f'{job.name}.mp4')
  if not min(10,total)-.15<=length<=min(15,total)+.15:raise ValueError('Opening must be 10–15s or entire shorter cut.')
  state['approvals'].pop('plan',None);state['approvals'].pop('final',None)
 elif stage=='plan':
  opening=validate_plan(job,state,artifact);receipt.update(opening_sha256=opening['sha256'],rough_basis=rough_basis(job),human_plan_sha256=sha(job/'graphics-plan.md'));state['approvals'].pop('final',None)
 else:
  ready=review_ready(job,a.artifact);qa_check(job,artifact,ready);receipt.update(ready)
 state['approvals'][stage]=receipt;write(job/'job.json',state);log(job,'Creator approval recorded for '+stage+': '+a.note+' | '+receipt['artifact']+' | SHA256 '+receipt['sha256']);print(json.dumps(receipt,indent=2))
def invalidate(a,job):
 if a.stage=='rough-cut':
  with rough_lock(job):return clear_approvals(a,job)
 return clear_approvals(a,job)

def clear_approvals(a,job):
 state=read(job/'job.json');keys=['rough-cut','direction','opening','plan','final'];start=keys.index(a.stage)
 for key in keys[start:]:state['approvals'].pop(key,None)
 write(job/'job.json',state);log(job,'Approval invalidated from '+a.stage+' after creator instruction: '+a.note);print('Downstream approvals cleared; preserved sources/renders remain.')
def finalize(a,job):
 artifact=inside(job,a.artifact);ready=review_ready(job,a.artifact);state=read(job/'job.json');qa_check(job,artifact,ready)
 approved=state['approvals'].get('final')
 if not approved:
  # One creator review: the accepted 720p cut plus native authorization (accept-review) covers the
  # native rebuild. review_ready already refused if any creative input changed since that review;
  # the editor's exact-file QA above stands in for a second creator review.
  review=state['creative_review']
  approved={'artifact':str(artifact.relative_to(job)),'sha256':ready['sha256'],'recorded':now(),
            'note':'Finalized from the accepted 720p review: '+review['note'],'from_review_sha256':review['sha256']}
 if approved['sha256']!=a.sha256 or ready['sha256']!=a.sha256:raise ValueError('Exact selected artifact/hash is not the verified native final.')
 target=job/'outputs'/f'{job.name}.final.mp4'
 print(('FINALIZE' if a.apply else 'DRY RUN')+': '+str(artifact)+' → '+str(target)+' SHA256 '+a.sha256)
 if not a.apply:return
 if artifact!=target:
  temp=target.with_name('.final.building.mp4');shutil.copy2(artifact,temp)
  if sha(temp)!=a.sha256:temp.unlink();raise ValueError('Final copy hash mismatch.')
  if target.exists() and sha(target)!=a.sha256:
   previous=target.with_name(f'{job.name}.previous-{sha(target)[:12]}.mp4');shutil.copy2(target,previous)
  temp.replace(target)
 state['approvals']['final']=approved
 state['final']={**ready,'artifact':str(target.relative_to(job)),'finalized':now(),'learning_pending':True};write(job/'job.json',state)
 (job/'learning.pending').write_text('Write the draft-to-final learning review for approved SHA256 '+a.sha256+'\n', encoding='utf-8')
 log(job,'Finalized exact approved hash; learning write-back pending.');print(target)
def validate_learning(review,digest):
 if review.get('final_sha256')!=digest:raise ValueError('Learning review must name exact final SHA256.')
 if not review.get('summary','').strip():raise ValueError('Record an honest draft-to-final learning summary.')
 if not isinstance(review.get('corrections'),list):raise ValueError('Learning corrections must be a list; empty is valid.')
 for item in review['corrections']:
  for key in ['id','source','evidence','trigger','desired_behavior','kind']:
   if not item.get(key):raise ValueError('Learning correction missing '+key)
  if item['source'] not in ['creator_feedback','self_caught','assistant_proposal']:raise ValueError('Unknown evidence source.')
  if item.get('candidate_key'):slug(item['candidate_key'])

def cache_target(job,value):
 # Heavy prepared plates/mattes, captured frames and review images are regenerable
 # only with an explicit recipe and durable inputs. Never infer from age or file size.
 rel=Path(value)
 if rel.is_absolute() or '..' in rel.parts:raise ValueError('Cache path must stay in this job.')
 permitted=['assets/prepared','public/media','render-cache','snapshots']
 is_draft=rel.parent==Path('outputs') and rel.suffix.lower()=='.mp4'
 if not is_draft and not any(rel==Path(x) or rel.is_relative_to(Path(x)) for x in permitted):raise ValueError('Use a designated cache folder or a registered rendered draft.')
 state=read(job/'job.json')
 protected=[f'outputs/{job.name}.mp4',f'outputs/{job.name}.final.mp4']+[x.get('artifact','') for x in state.get('approvals',{}).values()]+[state.get('final',{}).get('artifact',''),state.get('creative_review',{}).get('artifact','')]
 if str(rel) in protected or '.previous-' in rel.name or rel.name.endswith('.final.mp4'):raise ValueError('Never prune the cut, accepted opening, approved candidate or retained final.')
 target=job/rel
 for q in [target,*target.parents]:
  if q==job:break
  if q.is_symlink():raise ValueError('Never register linked cache.')
 if not (target.is_dir() or (is_draft and target.is_file())):raise ValueError('Cache/draft is missing.')
 return target

def cache_inventory(target):
 if target.is_file():return {'.':sha(target)}
 files={}
 for p in target.rglob('*'):
  if p.is_symlink() or not (p.is_file() or p.is_dir()):raise ValueError('Linked or unusual cache entry; keep it.')
  if p.is_file():files[str(p.relative_to(target))]=sha(p)
 return files

def register_cache(a,job):
 if not a.verified or not a.note.strip():raise ValueError('Record an actual successful rebuild before registering cache.')
 target=cache_target(job,a.path);inputs={}
 for value in a.input:
  source=inside(job,value)
  if source==target or source.is_relative_to(target):raise ValueError('Rebuild inputs must survive cleanup.')
  if not source.is_file():raise ValueError('List concrete durable input files.')
  inputs[str(source.relative_to(job))]=sha(source)
 command=json.loads(a.rebuild_json)
 if not isinstance(command,list) or not command or not all(isinstance(x,str) for x in command):raise ValueError('Rebuild command must be an argv array.')
 builders=[v for v in inputs if Path(v).suffix in ['.py','.js','.mjs','.sh']]
 if not any(v in command for v in builders):raise ValueError('Rebuild command must name a retained input builder.')
 raw=read(job/'job.json')['sources']
 if not any(v in inputs for v in [x['path'] for x in raw]+[f'outputs/{job.name}.mp4']):raise ValueError('Include a durable original or locked cut in rebuild inputs.')
 manifest=job/'cleanup-plan.json';data=read(manifest) if manifest.exists() else {'items':[]}
 rel=str(target.relative_to(job))
 for item in data['items']:
  prior=Path(item['path'])
  if prior!=Path(rel) and (prior.is_relative_to(Path(rel)) or Path(rel).is_relative_to(prior)):raise ValueError('Register disjoint cache directories.')
 data['items']=[x for x in data['items'] if x['path']!=rel]+[{'path':rel,'inputs':inputs,'rebuild':command,'files':cache_inventory(target),'rebuild_evidence':a.note,'recorded':now()}]
 write(manifest,data);log(job,'Registered verified regenerable cache: '+rel);print('CACHE REGISTERED: '+rel)

def registered_cache(job,default_roots):
 manifest=job/'cleanup-plan.json';roots=[];skipped=[]
 if not manifest.exists():return roots,skipped
 items=read(manifest)['items'];all_targets=default_roots+[job/x['path'] for x in items]
 for item in items:
  value=item['path']
  if not (job/value).exists():continue
  try:
   target=cache_target(job,value)
   if not item.get('rebuild_evidence') or not item.get('rebuild') or not item.get('inputs'):raise ValueError('No verified rebuild recipe.')
   if cache_inventory(target)!=item['files']:raise ValueError('Cache changed after registration.')
   for name,digest in item['inputs'].items():
    source=inside(job,name)
    if any(source==r or source.is_relative_to(r) for r in all_targets):raise ValueError('Rebuild input would be pruned.')
    if sha(source)!=digest:raise ValueError('Rebuild input changed.')
   roots.append(target)
  except (ValueError,KeyError,OSError):skipped.append(value)
 return roots,skipped

def prune(job,apply=False):
 state=check_stage(job,'full');final=state.get('final',{})
 if state.get('approvals',{}).get('final',{}).get('sha256')!=final.get('sha256'):raise ValueError('Current final approval required before cleanup.')
 if not final or final.get('learning_pending',True) or (job/'learning.pending').exists():raise ValueError('Save the approved final and learning before cleanup.')
 if sha(inside(job,final['artifact']))!=final['sha256']:raise ValueError('Saved final changed; cleanup stopped.')
 # Only known engine scratch and builder metadata. Never infer that old media is disposable.
 # Do not follow directory links, even links to another location within this job.
 roots=[job/'assets/render-cache']+sorted((job/'outputs').glob('work-*'))
 extra,skipped=registered_cache(job,roots);roots+=extra
 candidates=[];locks=[]
 try:
  for root in roots:
   if not root.exists() and not root.is_symlink():continue
   parents=list(root.relative_to(job).parents)
   if root.is_symlink() or any((job/p).is_symlink() for p in parents) or not (root.is_dir() or root in extra and root.is_file()):
    skipped.append(str(root.relative_to(job)));continue
   if root.is_dir() and root.parent==job/'outputs' and not ((root/'compiled/index.html').is_file() and (root/'perf-summary.json').is_file()):
    skipped.append(str(root.relative_to(job)));continue
   entries=list(root.rglob('*')) if root.is_dir() else [root]
   if any(p.is_symlink() or not (p.is_dir() or p.is_file()) for p in entries):
    skipped.append(str(root.relative_to(job)));continue
   for lockfile in root.rglob('*.lock'):
    handle=lockfile.open('a');locks.append(handle)
    try:fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:raise ValueError('A build is still running; cleanup stopped.')
   candidates.append({'path':str(root.relative_to(job)),'bytes':sum(p.stat().st_size for p in entries if p.is_file())})
  receipt={'final_sha256':final['sha256'],'applied':apply,'items':candidates,'skipped':skipped,'bytes':sum(p['bytes'] for p in candidates),'recorded':now()}
  print(json.dumps({'cleanup':receipt},indent=2))
  if apply:
   # Persist the exact removal list before deleting; unknown files outside these roots stay put.
   write(job/'cleanup.json',receipt)
   for item in candidates:
    target=job/item['path']
    if target.is_dir():shutil.rmtree(target)
    else:target.unlink()
   log(job,'Automatic cleanup complete; removed '+str(receipt['bytes'])+' bytes of regenerable render data and registered superseded drafts. Originals, editable sources, audio/assets and protected outputs preserved.')
  return receipt
 finally:
  for handle in locks:handle.close()

def finish(a,job):
 with (job/'.finish.lock').open('a') as handle:
  try:fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise ValueError('This job is already finishing; wait for that process.')
  return finish_unlocked(a,job)

def finish_unlocked(a,job):
 # The host prepares a sourced review; the script never invents creative learning.
 review=feature('feedback').merge_review(job,read(inside(job,a.review)));validate_learning(review,a.sha256)
 if not (ROOT/'Signature Style/learning'/f'{read(job/"job.json")["style"]}.json').is_file():raise ValueError('Selected style learning track is missing.')
 finalize(a,job)
 if not a.apply:
  print('DRY RUN: final approval and learning review checked. Apply to save, learn and clean temporary render files.');return
 state=read(job/'job.json');state['final']['finish_pending']=True;write(job/'job.json',state)
 (job/'finish.pending').write_text('Complete learning and temporary-file cleanup for '+a.sha256+'\n', encoding='utf-8')
 learn(a,job)
 prune(job,True)
 state=read(job/'job.json');state['final']['finish_pending']=False;write(job/'job.json',state);(job/'finish.pending').unlink(missing_ok=True)
 log(job,'Finish complete: approved final saved, learning written and temporary render files cleaned.')
 print('FINISH COMPLETE: '+str(job/'outputs'/f'{job.name}.final.mp4'))

def learn(a,job):
 state=read(job/'job.json');final=state.get('final')
 if not final or sha(inside(job,final['artifact']))!=final['sha256']:raise ValueError('Finalize the approved artifact before postbuild learning.')
 feedback=feature('feedback');review=feedback.merge_review(job,read(inside(job,a.review)));validate_learning(review,final['sha256'])
 store=feature('learning-store');ids=[]
 with store.transaction(ROOT,state['style']) as (path,data):
  for item in review['corrections']:
   if item.get('scope')=='job' or item.get('kind')=='job_only':continue
   ids.append(store.upsert(data,job.name,item,final['sha256']))
  proposals=[c for c in data['candidates'] if c['status']=='promotion_proposed']
  human=ROOT/'Signature Style/Learnings.md' if state['style']=='signature' else ROOT/'Signature Style/styles'/state['style']/'Learnings.md';marker='<!-- final:'+job.name+':'+final['sha256']+' -->'
  prior=human.read_text(encoding='utf-8') if human.exists() else '# Learnings from my edits\n'
  if marker not in prior:
   lines=[marker,'## '+job.name+' — '+final['sha256'][:12],review['summary']]
   for item in review['corrections']:
    if item.get('scope')!='job' and item.get('kind')!='job_only':lines.append('- '+item['source']+': '+item['evidence']+' → '+item['desired_behavior'])
   human.parent.mkdir(parents=True,exist_ok=True);human.write_text(prior.rstrip()+'\n\n'+'\n\n'.join(lines)+'\n', encoding='utf-8')
 journal=feedback.journal(job)
 for item in journal['items']:item['final_sha256']=final['sha256']
 if journal['items']:write(job/'feedback.json',journal)
 receipt={'version':1,'style':state['style'],'final_sha256':final['sha256'],'learning_path':str(path.relative_to(ROOT)),'learning_sha256_at_write':sha(path),'evidence_ids':ids,'captured_feedback_count':len(journal['items']),'open_feedback':[item['id'] for item in journal['items'] if not item.get('resolution')],'recorded':now()}
 write(job/'learning-receipt.json',receipt)
 state['final']['learning_pending']=False;write(job/'job.json',state);(job/'learning.pending').unlink(missing_ok=True);log(job,'Learning saved and verified in selected style; receipt includes captured feedback and final hash. No hard rule changed.')
 print(json.dumps({'learning':str(path),'receipt':'learning-receipt.json','evidence_ids':ids,'proposals':proposals,'open_feedback':receipt['open_feedback']},indent=2))

def main():
 p=argparse.ArgumentParser(description=__doc__);subs=p.add_subparsers(dest='action',required=True)
 q=subs.add_parser('new-job');q.add_argument('job');q.add_argument('--source',action='append',required=True);q.add_argument('--style',default='signature')
 q=subs.add_parser('context');q.add_argument('job')
 q=subs.add_parser('check-stage');q.add_argument('job');q.add_argument('stage',choices=['rough-cut','direction','opening','full'])
 q=subs.add_parser('approve');q.add_argument('job');q.add_argument('stage',choices=['rough-cut','direction','opening','plan','final']);q.add_argument('--artifact',required=True);q.add_argument('--note',required=True);q.add_argument('--storyboard',action='append',default=[])
 q=subs.add_parser('invalidate');q.add_argument('job');q.add_argument('stage',choices=['rough-cut','direction','opening','plan','final']);q.add_argument('--note',required=True)
 q=subs.add_parser('review-ready');q.add_argument('job');q.add_argument('--artifact',required=True)
 q=subs.add_parser('preview-ready');q.add_argument('job');q.add_argument('--artifact',required=True)
 q=subs.add_parser('accept-review');q.add_argument('job');q.add_argument('--artifact',required=True);q.add_argument('--note',required=True)
 q=subs.add_parser('native-authorized');q.add_argument('job')
 q=subs.add_parser('check-direction');q.add_argument('job')
 q=subs.add_parser('finalize');q.add_argument('job');q.add_argument('--artifact',required=True);q.add_argument('--sha256',required=True);q.add_argument('--apply',action='store_true')
 q=subs.add_parser('learn');q.add_argument('job');q.add_argument('--review',required=True)
 q=subs.add_parser('finish');q.add_argument('job');q.add_argument('--artifact',required=True);q.add_argument('--sha256',required=True);q.add_argument('--review',required=True);q.add_argument('--apply',action='store_true')
 q=subs.add_parser('register-cache');q.add_argument('job');q.add_argument('--path',required=True);q.add_argument('--input',action='append',required=True);q.add_argument('--rebuild-json',required=True);q.add_argument('--verified',action='store_true');q.add_argument('--note',required=True)
 q=subs.add_parser('prune');q.add_argument('job');q.add_argument('--apply',action='store_true')
 a=p.parse_args()
 if a.action=='new-job':new_job(a);return
 job=job_path(a.job)
 if a.action=='context':context(a,job)
 elif a.action=='check-stage':check_stage(job,a.stage);print('GATE CHECK PASS:',a.stage)
 elif a.action=='approve':approve(a,job)
 elif a.action=='invalidate':invalidate(a,job)
 elif a.action=='review-ready':print(json.dumps(review_ready(job,a.artifact),indent=2))
 elif a.action=='preview-ready':print(json.dumps(preview_ready(job,a.artifact),indent=2))
 elif a.action=='accept-review':accept_review(a,job)
 elif a.action=='check-direction':
  problems=direction_problems(job)
  print('DIRECTION READY' if not problems else 'NOT READY:\n- '+'\n- '.join(problems))
  if problems:sys.exit(1)
 elif a.action=='native-authorized':native_authorized(job);print('NATIVE AUTHORIZATION PASS')
 elif a.action=='finalize':finalize(a,job)
 elif a.action=='finish':finish(a,job)
 elif a.action=='register-cache':register_cache(a,job)
 elif a.action=='prune':prune(job,a.apply)
 else:learn(a,job)
if __name__=='__main__':
 try:main()
 except (ValueError,KeyError,OSError,subprocess.CalledProcessError) as e:print('WORKFLOW FAIL:',e,file=sys.stderr);sys.exit(1)
