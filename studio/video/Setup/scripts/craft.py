"""Native speech anchors and real local action audio; no template or demo media dependency."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import math, array, subprocess
from fractions import Fraction
from pathlib import Path

def caption_options(profile,design):
 prefs=profile.get('caption_preferences',{});custom=design.get('caption_layout',{})
 options={'reveal':prefs.get('reveal','phrase'),'single_line':prefs.get('single_line',True),'words_per_group':prefs.get('words_per_group',4)}
 options.update({k:custom[k] for k in options if k in custom})
 if options['reveal'] not in {'phrase','progressive','word'}:raise ValueError('Caption reveal supports phrase, progressive or word; custom compositions can author other treatments.')
 if not isinstance(options['single_line'],bool):raise ValueError('Caption single_line must be true or false.')
 if not isinstance(options['words_per_group'],int) or isinstance(options['words_per_group'],bool) or options['words_per_group']<1:raise ValueError('Caption group size must be a positive integer.')
 return options

def caption_layout(profile,design):
 prefs=profile.get('caption_preferences',{});custom=design.get('caption_layout',{})
 position=custom.get('position',prefs.get('position','chest'))
 named={'chest':.64,'top':.16,'center':.5,'bottom':.8,'lower-safe':.64}
 if position not in {*named,'custom'}:raise ValueError('Use a named caption position or custom normalized geometry.')
 anchor=prefs.get('anchor_y',.64) if position in {'chest','custom'} else named.get(position,.64)
 layout={'x':prefs.get('x',.5),'y':anchor,'width':prefs.get('width',.86),'font_size':prefs.get('font_size',.0625),'color':prefs.get('color') or profile['colors'].get('text_on_footage','#FFFFFF'),'align':prefs.get('align','center')}
 layout.update({k:v for k,v in custom.items() if k in layout})
 for key in ['x','y','width','font_size']:
  value=layout[key]
  if not isinstance(value,(int,float)) or not math.isfinite(value) or not 0<=value<=1 or (key in {'width','font_size'} and value<=0):raise ValueError('Caption geometry uses normalized source coordinates: '+key)
 import re
 if layout['align'] not in {'left','center','right'} or not re.fullmatch(r'#[0-9a-fA-F]{6}',layout['color']):raise ValueError('Invalid caption alignment or color.')
 return layout

def onset(seconds,fps):
 rate=Fraction(str(fps));return math.ceil(float(seconds)*float(rate)-1e-7)/float(rate)

def timed_inputs(events,words,fps,actions=None):
 for event in events:
  marks=event.get('inputs',{}).get('phase_words',[]);last_time=-1;last_phase=-1;anchors=[]
  for mark in marks:
   index=mark['word'];phase=float(mark['phase'])
   if not isinstance(index,int) or isinstance(index,bool) or not 0<=index<len(words):raise ValueError('Use an actual canonical word index for a phase trigger.')
   at=onset(words[index]['start'],fps)
   if not math.isfinite(phase) or not 0<=phase<=10 or at<event['start'] or at>=event['end'] or at<=last_time or phase<last_phase:raise ValueError('Phase/word anchors must be ordered, finite and inside their effect interval.')
   anchors.append({'at':at,'phase':phase,'word':index});last_time=at;last_phase=phase
  for mark in event.get('inputs',{}).get('phase_actions',[]):
   at=action_contact(actions or {},mark['action']);phase=float(mark['phase'])
   if not math.isfinite(phase) or not 0<=phase<=10 or not event['start']<=at<event['end']:raise ValueError('Action phase must fit its visual interval.')
   anchors.append({'at':at,'phase':phase,'action':mark['action']})
  anchors.sort(key=lambda a:a['at'])
  if any(b['at']<=a['at'] or b['phase']<a['phase'] for a,b in zip(anchors,anchors[1:])):raise ValueError('Action/word phases must be ordered.')
  if anchors:event['clock_anchors']=anchors
  for key in ['hold_phase','active_seconds']:
   value=event.get('inputs',{}).get(key)
   if value is not None and (not isinstance(value,(int,float)) or not math.isfinite(value) or value<=0 or (key=='hold_phase' and value>10)):raise ValueError('Invalid action timing: '+key)
 return events

def sounds(design,words,fps,duration,asset_root,probe,stage,output,source_duration=None):
 if design.get('sfx',{}).get('enabled') is False:
  if not design['sfx'].get('creator_direction','').strip():raise ValueError('An SFX opt-out needs the actual creator direction.')
  return []
 result=[];root=Path(asset_root).resolve();manifest=action_manifest(design,fps)
 for cue in design.get('sounds',[]):
  if not str(cue.get('action','')).strip():raise ValueError('Name the visual action for each sound cue.')
  path=(root/cue['path']).resolve()
  if not path.is_relative_to(root) or not path.is_file():raise ValueError('Sound assets must exist inside the current job.')
  if 'action_id' in cue:
   if 'word' in cue or 'at' in cue:raise ValueError('Use one action anchor, not a second sound timestamp.')
   start=action_contact(manifest,cue['action_id'])
  elif 'word' in cue:
   index=cue['word']
   if not isinstance(index,int) or isinstance(index,bool) or not 0<=index<len(words):raise ValueError('Sound cue needs an actual canonical word index.')
   start=onset(words[index]['start'],fps)
  else:start=onset(cue['at'],fps)
  offset=float(cue.get('source_start',0));gain=float(cue.get('gain_db',-18));length,_=probe(path)
  if not all(math.isfinite(v) for v in [start,offset,gain]) or not 0<=start<(source_duration or duration) or not 0<=offset<length or not -60<=gain<=6:raise ValueError('Invalid action sound timing, trim or gain.')
  if start>=duration:continue
  if cue.get('align_attack',bool(cue.get('action_id'))):
   offset,attack=measured_attack(path,offset,float(cue.get('duration',length-offset)))
   intended=start-attack;start=max(0,intended);offset+=max(0,-intended)
  span=min(float(cue.get('duration',length-offset)),length-offset,duration-start)
  if not math.isfinite(span) or span<=0:raise ValueError('Action sound must have a positive duration.')
  result.append({'url':stage(path,output),'start':start,'duration':span,'source_start':offset,'volume':10**(gain/20),'action':cue['action']})
 return result


def action_manifest(design,fps):
 rate=Fraction(str(fps));seen=set();events=[]
 if rate<=0:raise ValueError('Positive source cadence required.')
 for src in design.get('actions',[]):
  e=dict(src);name=e.get('id');c=e.get('contact_frame');a=e.get('approach_frames',0);z=e.get('settle_frames',0)
  if not isinstance(name,str) or not name or name in seen or any(not isinstance(v,int) or isinstance(v,bool) or v<0 for v in [c,a,z]) or a>c:raise ValueError('Use unique action ids and nonnegative native frame anchors.')
  seen.add(name);e.update(approach_frames=a,settle_frames=z);events.append(e)
 return {'fps':str(rate),'events':events}

def action_contact(manifest,name):
 for e in manifest.get('events',[]):
  if e['id']==name:return float(Fraction(e['contact_frame'])/Fraction(manifest['fps']))
 raise ValueError('Unknown shared action: '+str(name))

def measured_attack(path,offset,span):
 if not math.isfinite(span) or span<=0:raise ValueError('Positive sound duration required.')
 rate=48000;pcm=array.array('f')
 pcm.frombytes(subprocess.check_output(['ffmpeg','-v','error','-ss',str(offset),'-i',str(path),'-vn','-ac','1','-ar',str(rate),'-f','f32le','-']))
 peak=max(map(abs,pcm),default=0)
 if not peak:raise ValueError('Silent sound cannot establish an attack.')
 first=next(i for i,x in enumerate(pcm) if abs(x)>peak*.1);trim=max(0,first-48);body=pcm[trim:trim+round(span*rate)]
 bins=range(0,min(len(body),5760),240)
 hit=max(bins,key=lambda n:sum(x*x for x in body[n:n+240]));attack=min(len(body)-1,hit+120)/rate
 return offset+trim/rate,attack
