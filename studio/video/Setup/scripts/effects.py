"""Internal construction repertoire: inspect and add a timed mechanism to the existing recipe."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse
import importlib.util
import json
import math
import re
from pathlib import Path

SETUP=Path(__file__).resolve().parents[1];ROOT=SETUP.parent
MATTE_COMPONENTS={'frame-break','subject-copies','media-grid','cutout-interface','subject-light','subject-plate','wall-articles','cutout-broll'}
def module(name):
 s=importlib.util.spec_from_file_location(name,SETUP/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def catalog(root=None):
 p=Path(root)/'Setup/recipes/effects-catalog.json' if root else SETUP/'recipes/effects-catalog.json'
 return json.loads(p.read_text(encoding='utf-8'))['effects']
def lookup(ident,root=None):
 return next((v for v in catalog(root) if v['id']==ident),None) or fail('Unknown effect: '+ident)
def fail(message):raise ValueError(message)
ALIASES={'title':'editorial-type','edit-timeline':'interface-reveal'}
# Phase points that let each piece of a ready graphic land on a spoken word (--steps). "pre" is just
# before the first piece; "done" is where each piece has fully landed (and the next has not begun).
STEP_PHASES={'checklist':{'pre':1.45,'done':[2.4,3.9,5.4]},'editorial-type':{'pre':.04,'done':[.9,3.9,6.8]},
 'chips':{'pre':.25,'done':[.7,1.15,1.6]},'icons':{'pre':.25,'done':[.7,1.15,1.6,4.35,4.95,5.55]},
 'notification-stack':{'pre':.15,'done':[.7,2.4,3.75,4.6]},'stack':{'pre':.15,'done':[.6,1.25,1.9]},
 'timeline':{'pre':.2,'done':[.6,3.4,6.2]},'versus':{'pre':.65,'done':[2.0,3.4,4.6]},'swatches':{'pre':.25,'done':[1.1,3.0]},
 'pile':{'pre':.2,'done':[.94,1.64,2.6]},'stamp':{'pre':.95,'done':[1.4]},'note':{'pre':.95,'done':[1.35,3.1]}}
# Value graphics: each listed value lands on a word. Phase where value j is reached = start+span*inverse-ease(j/(n-1)).
VALUE_PHASES={'odometer':(1,5.5),'meter':(.4,6)}
CAMERA_MOVES={'reframe','snap','push','step','zoom','creep','cut','slide','pullback'}
NO_HOLD={'face-reframe','flash','shot-transition','depth'}
READ_HOLD=1.0
GENERIC_INPUTS={'illustrative','values','from','left','right','max','box','hold_phase','active_seconds','exit','move','scale','focus','shift','in_seconds','out','out_seconds','levels','step_times','icons','side','hold_seconds'}
SCENE_KINDS={'emoji','text','image','window','card','check','arrow','circle','underline','tape','video'}
MATERIALS={'paper','scrap','lined','glass','glass-dark','soft','none'}
ENTERS={'pop','drop','rise','stamp','slide-left','slide-right','fade','draw','type','write','blurin','glass','slap','letters','words','track'}
SOUNDS_DIR=SETUP/'media/sfx'
def component_inputs(component):
 """Input names a component reads, and the copy it would otherwise fill with placeholder text."""
 if component=='scene':return {'pieces'}|GENERIC_INPUTS,{'pieces'}
 if component=='depth':return {'backdrop','amount','color','subject','tilt','scale'},set()
 name=ALIASES.get(component,component)
 for f in ['effect-components.js','advanced-components.js']:
  s=(SETUP/'workflows/motion-language'/f).read_text(encoding='utf-8')
  m=re.search(r"case '"+re.escape(name)+r"'",s)
  if not m:continue
  block=s[m.start():s.find('break;',m.start())]
  keys=set(re.findall(r"inp\.(\w+)",block));copy=set(re.findall(r"inp\.(\w+)\s*\|\|\s*[('\"\[]",block))
  if re.search(r"\bwords\b",block):keys.add('labels');copy.add('labels')
  return keys|GENERIC_INPUTS,copy
 return None,set()
def _smoother_inverse(y):
 lo,hi=0.,1.
 for _ in range(60):
  m=(lo+hi)/2;v=m*m*m*(m*(m*6-15)+10)
  lo,hi=(m,hi) if v<y else (lo,m)
 return (lo+hi)/2
def step_table(component,inputs):
 name=ALIASES.get(component,component)
 if name in VALUE_PHASES:
  start,span=VALUE_PHASES[name];n=len(inputs.get('values') or [])
  if n<2:fail('List the values first; each value after the first lands on a word.')
  done=[start+span*_smoother_inverse(j/(n-1))+.02 for j in range(1,n)]
  return {'pre':start,'done':[min(d,start+span) for d in done]}
 return STEP_PHASES.get(name)
def anchors(component,at,end,steps,inputs=None):
 table=step_table(component,inputs or {})
 if not table:fail('Word steps are available for '+', '.join(sorted(set(STEP_PHASES)|set(VALUE_PHASES)|{'scene (each piece has its own word)','face-reframing move step'}))+'. Start this effect on its word with --at instead.')
 if len(steps)>len(table['done']):fail(f'This graphic has {len(table["done"])} steps.')
 if any(b<=a for a,b in zip(steps,steps[1:])) or steps[0]<=at or steps[-1]>=end-.35:fail('Steps must be increasing word times inside the effect, ending at least 0.35s before it does.')
 knots=[{'at':round(steps[0],3),'phase':table['pre']}]
 for j,t in enumerate(steps[1:]):knots.append({'at':round(t,3),'phase':table['done'][j]})
 knots.append({'at':round(end-.3,3),'phase':table['done'][len(steps)-1]});knots.append({'at':round(end,3),'phase':9.9})
 return knots
def _norm(t):return re.sub(r"[^\w']+",'',str(t).lower().replace('’',"'"))
def word_time(token,words,after=0.0):
 """A number of seconds, or a spoken word (optionally word#2 for the second time it is said after `after`)."""
 token=str(token).strip()
 try:return float(token)
 except ValueError:pass
 name,_,nth=token.partition('#');target=_norm(name);count=int(nth or 1)
 if not target or count<1:fail(f'Use a time in seconds or a spoken word, not "{token}".')
 seen=0
 for w in words:
  if float(w['start'])+1e-6<after-.05:continue
  if _norm(w['text'])==target:
   seen+=1
   if seen==count:return round(float(w['start']),3)
 fail(f'"{name}" is not said '+(f'{count} times ' if count>1 else '')+f'after {after:.2f}s in the transcript. Use the exact spoken word or a time in seconds.')
def validate_camera(inputs):
 move=inputs.get('move','push')
 if move not in CAMERA_MOVES:fail('Camera move must be one of '+', '.join(sorted(CAMERA_MOVES))+'.')
 for key in ['focus','shift']:
  v=inputs.get(key)
  if v is None:continue
  lo=0 if key=='focus' else -.5
  if not isinstance(v,list) or len(v)!=2 or any(not isinstance(x,(int,float)) or not lo<=x<=(1 if key=='focus' else .5) for x in v):
   fail(f'{key} is a fraction of the frame, e.g. [0.5, 0.36]. Usually leave focus out: the measured face is used.')
 if 'scale' in inputs and not (isinstance(inputs['scale'],(int,float)) and 1<=inputs['scale']<=1.3):fail('Camera scale is 1.0–1.3 (reframe 1.06, push 1.06, creep 1.14, zoom 1.2, slide 1.22, snap 1.25, pullback 1.3).')
 if 'side' in inputs and (move!='slide' or inputs['side'] not in ('left','right')):fail('side is "left" or "right" and belongs to a slide (where the speaker moves; the graphic gets the other side).')
 if 'levels' in inputs and (move!='step' or not isinstance(inputs['levels'],list) or not 2<=len(inputs['levels'])<=4 or any(not isinstance(x,(int,float)) or not 1<=x<=1.3 for x in inputs['levels']) or inputs['levels']!=sorted(inputs['levels'])):
  fail('A stepped push takes 2–4 increasing levels between 1.0 and 1.3.')
def scene_pieces(inputs,words,at,end,job=None):
 pieces=inputs.get('pieces')
 if not isinstance(pieces,list) or not 1<=len(pieces)<=12:fail('A picture scene needs 1–12 pieces.')
 ids={p.get('id') for p in pieces if p.get('id')};out=[];last=at
 for i,p in enumerate(pieces):
  p=dict(p);kind=p.get('kind')
  if kind not in SCENE_KINDS:fail(f'Piece {i+1}: kind must be one of '+', '.join(sorted(SCENE_KINDS))+'.')
  if p.get('layer','front') not in {'front','behind'}:fail(f'Piece {i+1}: layer is front or behind (behind sits under the person and needs the cutout).')
  if p.get('material') is not None and p['material'] not in MATERIALS:fail(f'Piece {i+1}: material is one of '+', '.join(sorted(MATERIALS))+'.')
  if kind in {'emoji','text','card','window'} and not str(p.get('content','')).strip():fail(f'Piece {i+1} ({kind}) needs content.')
  if kind=='image':
   if not p.get('src'):fail(f'Piece {i+1}: image needs src, a file inside this job.')
   if job is not None:
    f=(job/p['src']).resolve()
    if not f.is_relative_to(job.resolve()) or not f.is_file():fail(f'Piece {i+1}: {p["src"]} is not a file inside this job. Put the creator\'s file in assets/.')
  if p.get('font') not in (None,'hand','display','body','mono'):fail(f'Piece {i+1}: font is hand, display, body or mono (set the files in design.fonts).')
  if p.get('color') is not None and p['color']!='accent' and not re.fullmatch(r'#[0-9A-Fa-f]{6}',str(p['color'])):fail(f'Piece {i+1}: color is #RRGGBB or "accent".')
  if kind=='video' and not p.get('media'):fail(f'Piece {i+1}: video needs media, a design.media slot with "placement": "scene".')
  for key in ['x','y']:
   if not isinstance(p.get(key),(int,float)) or not 0<=p[key]<=1:fail(f'Piece {i+1}: {key} is a fraction of the frame (0–1).')
  p['on']=word_time(p.get('on',at),words,at)
  if not at-1e-6<=p['on']<end-READ_HOLD+1e-6:fail(f'Piece {i+1} lands at {p["on"]:.2f}s; it must land inside the scene and leave {READ_HOLD:.0f}s to read.')
  if p.get('enter','pop') not in ENTERS:fail(f'Piece {i+1}: enter must be one of '+', '.join(sorted(ENTERS))+'.')
  moves=[]
  for m in p.get('moves',[]):
   m=dict(m);m['on']=word_time(m['on'],words,p['on'])
   if not p['on']<m['on']<end:fail(f'Piece {i+1}: each move happens after it lands and before the scene ends.')
   moves.append(m)
  p['moves']=sorted(moves,key=lambda m:m['on'])
  if 'off' in p:
   p['off']=word_time(p['off'],words,p['on'])
   if not p['on']<p['off']<=end:fail(f'Piece {i+1}: off must come after it lands and by the scene end.')
  if p.get('into') and p['into'] not in ids:fail(f'Piece {i+1}: into names an unknown piece id.')
  out.append(p);last=max(last,p['on'])
 return out
def sound_cues(job,name,times,action,gain=-16):
 src=SOUNDS_DIR/f'{name}.mp3'
 if not src.is_file():fail(f'Sound "{name}" is not in the installed library ({", ".join(sorted(x.stem for x in SOUNDS_DIR.glob("*.mp3"))) or "run setup first"}). Or add your own cue in design.sounds.')
 dst=job/'assets/sfx'/src.name;dst.parent.mkdir(parents=True,exist_ok=True)
 if not dst.exists():dst.write_bytes(src.read_bytes())
 return [{'path':str(dst.relative_to(job)),'at':round(t,3),'action':action,'gain_db':gain} for t in times]
def resolve(config,duration,root=None):
 result=[]
 for event in config.get('design',{}).get('effects',[]):
  effect=lookup(event['id'],root)
  if not effect['component']:fail(effect['title']+' is a construction recipe. Author and prove its required assets/geometry before rendering; no placeholder substitute will be generated.')
  start=float(event['start']);end=float(event['end'])
  if start<0 or end<=start:fail('Invalid effect interval.')
  if start>=duration:continue
  data=event.get('inputs',{})
  if not isinstance(data,dict):fail('Effect inputs must be an object.')
  values=data.get('values')
  if values is not None and (not isinstance(values,list) or not 2<=len(values)<=8 or any(not isinstance(n,(int,float)) or not math.isfinite(n) or n<0 for n in values)):
   fail('Use two to eight finite nonnegative numeric values.')
  if effect['component']=='odometer' and values and max(values)>999999:fail('The rolling display supports at most six digits. Use a labeled scaled unit or author a wider measured display.')
  if effect['component']=='ranking-bars' and values is not None and len(values)!=3:fail('The ranking component has three measured rows; supply exactly three values.')
  for key in ['from','left','right']:
   if key in data and (not isinstance(data[key],list) or len(data[key])!=3 or any(not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 for v in data[key])):fail(key+' needs three finite nonnegative values.')
  if effect['component']=='meter' and values and max(values)>100:fail('Progress values must be percentages from 0 to 100.')
  if data.get('max') is not None and (not isinstance(data['max'],(int,float)) or not math.isfinite(data['max']) or data['max']<=0):fail('Chart maximum must be a positive finite number.')
  box=event.get('box',data.get('box'))
  if box and (len(box)!=4 or not all(isinstance(x,(int,float)) and math.isfinite(x) for x in box) or box[2]<=0 or box[3]<=0):fail('Use box [left,top,width,height] in logical coordinates.')
  result.append(dict(event,component=effect['component'],title=effect['title'],end=min(end,duration)))
 return result
def main():
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
 s=sub.add_parser('list');s.add_argument('--search',default='');s.add_argument('--ready',action='store_true')
 s=sub.add_parser('show');s.add_argument('effect')
 s=sub.add_parser('add');s.add_argument('job');s.add_argument('effect');s.add_argument('--at',required=True,help='Seconds, or the spoken word it lands on (word#2 = second time said)');s.add_argument('--after',type=float,default=0,help='Search for the --at word after this time');s.add_argument('--duration',type=float,help='Seconds on screen');s.add_argument('--until',help='Seconds or spoken word where it ends (instead of --duration)');s.add_argument('--purpose',required=True);s.add_argument('--inputs',type=Path);s.add_argument('--steps',help='Comma-separated words (or seconds) where each next piece or camera level lands');s.add_argument('--sound',help='Installed sound name (pop, whoosh-short, click-soft…) played as it lands and on each step')
 a=p.parse_args()
 if a.action=='list':
  for v in catalog():
   if a.ready and not v['component']:continue
   if a.search.lower() not in json.dumps(v).lower():continue
   print(v['id']+' — '+v['title']+' ['+v['status']+']')
 elif a.action=='show':print(json.dumps(lookup(a.effect),indent=2))

 else:
  r=module('recipes');job=module('workflow').job_path(a.job);lookup(a.effect)
  config=r.read(job/'recipe.json')
  if config.get('design',{}).get('engine')!='motion-language':fail('Adapt the existing animatic/custom composition to the Motion Language effect runtime before adding timed effects; the current basic builder cannot silently render them.')
  effect=lookup(a.effect);inputs=r.read(a.inputs) if a.inputs else {}
  known,copy=component_inputs(effect['component'])
  if known is not None:
   unknown=sorted(set(inputs)-known)
   if unknown:fail(f"{a.effect} does not read {unknown}. Its inputs: {sorted(known-GENERIC_INPUTS) or 'none'}.")
   missing=sorted(copy-set(inputs))
   if missing:fail(f"{a.effect} would show placeholder text. Supply {missing} in --inputs (use \"\" to leave one out).")
   inputs={k:('\u200b' if v=='' else v) for k,v in inputs.items()}
  words=r.read(job/'outputs'/f'{job.name}.transcript.json').get('words',[])
  at=word_time(a.at,words,a.after)
  if (a.duration is None)==(a.until is None):fail('Give --duration (seconds) or --until (a time or spoken word).')
  end=at+a.duration if a.duration is not None else word_time(a.until,words,at)
  if end<=at:fail('The effect must end after it starts.')
  steps=[word_time(x,words,at) for x in a.steps.split(',')] if a.steps else []
  for j in range(1,len(steps)):
   if steps[j]<=steps[j-1]:steps[j]=word_time(a.steps.split(',')[j],words,steps[j-1]+.01)
  event={'id':a.effect,'start':round(at,3),'end':round(end,3),'purpose':a.purpose,'inputs':inputs}
  component=effect['component']
  if component=='face-reframe':
   validate_camera(inputs)
   if steps:
    if inputs.get('move')!='step':fail('Camera steps belong to a stepped push: set "move": "step" in --inputs.')
    if len(steps)+1>len(inputs.get('levels',[1.06,1.12,1.18])):fail('A stepped push has one more level than steps; add levels or remove a step.')
    if any(not at<t<end for t in steps):fail('Each camera step lands inside the move.')
    inputs['step_times']=steps
  elif component=='scene':
   inputs['pieces']=scene_pieces(inputs,words,at,end,job)
  elif component=='depth':
   if inputs.get('backdrop','blur') not in {'blur','dim','dream','paper','color','none'} or inputs.get('subject','sharp') not in {'sharp','sticker','none'}:fail('A depth moment takes backdrop blur|dim|dream|paper|color|none and subject sharp|sticker|none.')
   if not 0<float(inputs.get('amount',.7))<=1:fail('Depth amount is 0–1.')
   if inputs.get('backdrop')=='color' and not re.fullmatch(r'#[0-9A-Fa-f]{6}',str(inputs.get('color',''))):fail('A color backdrop needs color #RRGGBB.')
  elif steps:event['clock_anchors']=anchors(component,at,end,steps,inputs)
  if component not in NO_HOLD and component!='scene':
   landed=steps[-1] if steps else at
   if end-landed<READ_HOLD-1e-6:fail(f'Leave at least {READ_HOLD:.0f}s to read after the last piece lands (it ends {end-landed:.2f}s after). Lengthen it with --duration/--until.')
  cues=[]
  if a.sound:cues=sound_cues(job,a.sound,[at]+steps,a.effect+' lands')
  if component=='scene':
   for i,pc in enumerate(inputs['pieces']):
    if pc.get('sound'):cues+=sound_cues(job,pc['sound'],[pc['on']],f"{a.effect} piece {pc.get('id') or i+1} lands")
  config.setdefault('design',{}).setdefault('effects',[]).append(event)
  config['design'].setdefault('sounds',[]).extend(cues)
  config['design'].setdefault('sfx',{}).pop('no_action_reason',None)
  module('taste').check(config)
  r.write(job/'recipe.json',config)
  print('Added to the existing recipe. Reconcile its existing creative plan and refresh affected direction approval before building.')
if __name__=='__main__':
 try:main()
 except (ValueError,OSError,KeyError) as e:raise SystemExit(str(e))
