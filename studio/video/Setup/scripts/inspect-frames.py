#!/usr/bin/env python3
"""Extract native, PTS-labelled reference/action frames. Needs FFmpeg and Pillow only."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse,hashlib,json,subprocess,tempfile
from pathlib import Path
from fractions import Fraction
from PIL import Image,ImageDraw

def run(a):
 source=Path(a.video).expanduser().resolve();out=Path(a.output).expanduser().resolve()
 if not source.is_file():raise ValueError('Supply an existing local video.')
 if not (0<=a.start<a.end) or a.step<1 or a.width<80 or a.columns<1:raise ValueError('Use a positive time window, step, width and column count.')
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_frames','-show_entries','stream=width,height,avg_frame_rate,r_frame_rate:stream_side_data=rotation:frame=best_effort_timestamp_time','-of','json',str(source)]))
 stream=probe['streams'][0];frames=probe['frames'];pts=[float(f['best_effort_timestamp_time']) for f in frames]
 chosen=[i for i,t in enumerate(pts) if a.start<=t<a.end][::a.step]
 if not chosen:raise ValueError('No video frames in this time window.')
 if len(chosen)>180:raise ValueError('Inspect at most 180 frames per sheet; shorten the window or increase --step for an overview.')
 out.mkdir(parents=True,exist_ok=True)
 if any(out.iterdir()):raise ValueError('Use a new or empty output folder to preserve the previous construction.')
 filt='select='+ '+'.join(f'eq(n\\,{n})' for n in chosen)
 if a.crop:
  x,y,w,h=map(int,a.crop.split(','))
  if min(x,y)<0 or min(w,h)<=0 or x+w>stream['width'] or y+h>stream['height']:raise ValueError('Crop must fit the measured frame.')
  filt+=f',crop={w}:{h}:{x}:{y}'
 subprocess.run(['ffmpeg','-v','error','-noautorotate','-i',str(source),'-vf',filt,'-fps_mode','vfr','-q:v','2',str(out/'frame-%04d.jpg')],check=True)
 rows=[];cols=min(a.columns,len(chosen));thumbs=[]
 for k,n in enumerate(chosen,1):
  p=out/f'frame-{k:04d}.jpg';im=Image.open(p);im.thumbnail((a.width,round(a.width*im.height/im.width)));thumbs.append(im.copy());rows.append({'frame':n,'pts_seconds':pts[n],'image':p.name})
 h=max(im.height for im in thumbs);sheet=Image.new('RGB',(cols*a.width,((len(chosen)+cols-1)//cols)*(h+24)),(24,24,24));draw=ImageDraw.Draw(sheet)
 for k,(im,r) in enumerate(zip(thumbs,rows)):
  x=k%cols*a.width;y=k//cols*(h+24);sheet.paste(im,(x,y+24));draw.text((x+5,y+5),f'f{r["frame"]} / {r["pts_seconds"]:.6f}s',fill='white')
 sheet.save(out/'contact-sheet.jpg',quality=94)
 with source.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
 rate=Fraction(stream['avg_frame_rate']);deltas=[b-a for a,b in zip(pts,pts[1:])];cfr=all(abs(d-1/float(rate))<.0001 for d in deltas)
 report={'source':str(source),'sha256':digest,'width':stream['width'],'height':stream['height'],'orientation':'Stored pixels; auto-rotation disabled so crop and measured coordinates agree.','display_rotation_metadata':stream.get('side_data_list',[]),'average_fps':str(rate),'uniform_pts_grid':cfr,'selection':{'start':a.start,'end':a.end,'step':a.step,'crop':a.crop},'frames':rows,'limits':'Pixels/PTS only. The editor must inspect the frames and moving clip. This does not infer easing, camera motion, sound, preference or acceptance.'}
 (out/'construction.json').write_text(json.dumps(report,indent=2)+'\n', encoding='utf-8');print(json.dumps({'sheet':str(out/'contact-sheet.jpg'),'frames':len(rows),'fps':str(rate),'uniform_pts_grid':cfr}))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('video');p.add_argument('--output',required=True);p.add_argument('--start',type=float,required=True);p.add_argument('--end',type=float,required=True);p.add_argument('--step',type=int,default=1);p.add_argument('--width',type=int,default=180);p.add_argument('--columns',type=int,default=6);p.add_argument('--crop',help='x,y,width,height in source pixels');a=p.parse_args()
 try:run(a)
 except (ValueError,OSError,subprocess.CalledProcessError,KeyError) as e:p.exit(1,str(e)+'\n')
