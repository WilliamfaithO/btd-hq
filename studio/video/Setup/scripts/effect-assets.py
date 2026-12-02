"""Stage real effect inputs and native stills; generated samples never become production proof."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import hashlib,json,math,shutil,subprocess
from fractions import Fraction
from pathlib import Path
SETUP=Path(__file__).resolve().parents[1]
THREE={'interface-burn'}
NEW={'social-receipt','paper-desk','headline-highlight','frosted-ui','wall-articles','shot-transition','body-label','freeze-annotations','tracked-connectors','cutout-broll','proof-capture','flash'}|THREE
TRACKING={'body-label','tracked-connectors','wall-articles'}
FOREGROUND={'wall-articles','cutout-broll'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def prepare(config,output,base,asset_root,font_root,duration,fps,stage):
 selected=[v for v in config.get('design',{}).get('effects',[]) if v.get('component') in NEW]
 # Caller resolves IDs before preparing assets.
 if not selected:return {}
 asset_root=Path(asset_root).resolve();output=Path(output);base=Path(base);design=config.get('design',{});demo=bool(config.get('demo'))
 def source(relative):
  if font_root:
   p=Path(font_root)/'Setup'/relative
   if p.is_file():return p
  return SETUP/relative
 def bound(value):
  p=(asset_root/value).resolve()
  if not p.is_relative_to(asset_root) or not p.is_file():raise ValueError('Effect asset must exist inside this job: '+value)
  return p
 components={v['component'] for v in selected};assets={}
 if components & {'paper-desk'}:
  assets['materials']=stage(source('assets/materials/material-atlas.png'),output)
 # Native extraction from the locked original, not a rendered preview.
 freeze_event=next((v for v in selected if v['component'] in {'freeze-annotations','paper-desk'}),selected[0])
 requested=float(freeze_event.get('inputs',{}).get('freeze_time',freeze_event['start']+min(2.5,(freeze_event['end']-freeze_event['start'])*.4)))
 if not math.isfinite(requested):raise ValueError('freeze_time must be a finite source timestamp in seconds.')
 freeze=min(max(0,duration-1/float(Fraction(fps))),max(0,requested));frame=math.ceil(freeze*float(Fraction(fps)));freeze=frame/float(Fraction(fps))
 def still(source_path,kind):
  name=sha(source_path)[:16]+'-'+str(frame)+'-'+kind+'.png';p=output/'media'/name
  if not p.exists():
   decoder=['-c:v','libvpx-vp9'] if source_path.suffix.lower()=='.webm' else []
   subprocess.run(['ffmpeg','-v','error',*decoder,'-i',str(source_path),'-ss',str(freeze),'-frames:v','1',str(p)],check=True)
  return 'media/'+name
 if components & {'paper-desk','freeze-annotations'}:assets['photo']=still(base,'photo')
 if components & {'social-receipt','headline-highlight','wall-articles','proof-capture'}:
  needed=[]
  if 'social-receipt' in components:needed.append(('post','sample-post.svg'))
  if components & {'headline-highlight','wall-articles','proof-capture'}:needed.append(('article','sample-article.svg'))
  for key,filename in needed:
   given=next((v.get('inputs',{}).get(key) for v in selected if v.get('inputs',{}).get(key)),None)
   if given:assets[key]=stage(bound(given),output)
   elif demo or all(v.get('inputs',{}).get('illustrative') for v in selected if v['component'] in ({'social-receipt'} if key=='post' else {'headline-highlight','wall-articles','proof-capture'})):assets[key]=stage(source('assets/effect-samples/'+filename),output)
   else:raise ValueError('Choose a supplied '+key+' capture, or explicitly select an illustrative sample. The working template will not invent evidence.')
 tracking=None
 if components & TRACKING:
  value=design.get('tracking')
  if not value:raise ValueError('This working tracked template needs design.tracking with a source-matched track/plane file. The bundled sample has one; adapt it to the new shot.')
  tracking=json.loads(bound(value).read_text(encoding='utf-8'))
  if tracking.get('source_sha256')!=sha(base):raise ValueError('Tracking does not match the exact locked source.')
  if (tracking['width'],tracking['height'],Fraction(tracking['fps']))!=(720,1280,Fraction(fps)):
   # The runtime consumes normalized logical coordinates at the actual cadence.
   # A native track is normalized once here rather than upscaling the picture.
   sx=720/tracking['width'];sy=1280/tracking['height']
   tracking=dict(tracking,frames=[dict(p,x=p['x']*sx,y=p['y']*sy) for p in tracking.get('frames',[])])
   if tracking.get('wall'):
    wall=dict(tracking['wall'])
    if wall.get('quad'):wall['quad']=[[x*sx,y*sy] for x,y in wall['quad']]
    if wall.get('frames'):wall['frames']=[[[x*sx,y*sy] for x,y in quad] for quad in wall['frames']]
    tracking['wall']=wall
   if Fraction(tracking['fps'])!=Fraction(fps):raise ValueError('Tracking cadence must match the source exactly.')
  if components & {'body-label','tracked-connectors'} and len(tracking.get('frames',[]))<math.ceil(duration*float(Fraction(fps))):raise ValueError('The track does not cover the effect timeline.')
 land=None
 return {'urls':assets,'tracking':tracking,'landPoints':land,'freezeTime':freeze,'freezeFrame':frame,'source_sha256':sha(base)}
