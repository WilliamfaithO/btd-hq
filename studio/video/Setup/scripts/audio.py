#!/usr/bin/env python3
"""Original procedural cues, voice/SFX premix, and optional flat music bed."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, importlib.util, json, math, random, struct, subprocess, wave
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('workflow',ROOT/'scripts/workflow.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
def cue(kind,path):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 sr=48000;seconds={'click':.065,'hit':.24,'swish':.38,'thud':.55,'paper':.20,'resolve':.42}[kind];rng=random.Random(1208);samples=[];low=0
 for i in range(round(sr*seconds)):
  t=i/sr;u=t/seconds;noise=rng.uniform(-1,1);low=.78*low+.22*noise
  if kind=='click':v=.45*(math.sin(2*math.pi*1450*t)+noise*.35)*math.exp(-t*95)*min(1,t/.001)
  elif kind=='hit':v=.65*(math.sin(2*math.pi*(120-60*u)*t)+low*.4)*math.exp(-t*20)*min(1,t/.002)
  elif kind=='swish':v=.9*low*math.sin(math.pi*u)**2
  elif kind=='thud':
   phase=2*math.pi*(62*t+30*.045*(1-math.exp(-t/.045)))
   v=(.68*math.sin(phase)+.12*math.sin(phase*2)+low*.12)*math.exp(-t*8)*min(1,t/.003)
  elif kind=='paper':v=.52*(noise-low)*math.sin(math.pi*u)**.6*math.exp(-u*2.5)
  else:v=.37*(math.sin(2*math.pi*880*t)+.45*math.sin(2*math.pi*1320*t)+.20*math.sin(2*math.pi*1760*t))*math.exp(-t*10)*min(1,t/.002)
  samples.append(struct.pack('<h',round(max(-.95,min(.95,v))*32767)))
 with wave.open(str(path),'wb') as out:out.setnchannels(1);out.setsampwidth(2);out.setframerate(sr);out.writeframes(b''.join(samples))
 print(path)
def main():
 p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='action',required=True)
 q=s.add_parser('cue');q.add_argument('kind',choices=['click','hit','swish','thud','paper','resolve']);q.add_argument('--output',required=True)
 q=s.add_parser('mix');q.add_argument('job');q.add_argument('--config',required=True)
 q=s.add_parser('music');q.add_argument('job');q.add_argument('--video',required=True);q.add_argument('--track',required=True);q.add_argument('--output',required=True);q.add_argument('--gain-db',type=float,default=-18)
 a=p.parse_args()
 if a.action=='cue':cue(a.kind,a.output);return
 job=w.job_path(a.job);w.check_stage(job,'full')
 if a.action=='mix':
  cfg=w.read(w.inside(job,a.config));base=w.inside(job,cfg.get('voice',f'outputs/{job.name}.mp4'));out=w.inside(job,cfg.get('output','audio/voice-sfx.wav'))
  total,_=w.duration(base);cmd=['ffmpeg','-v','error','-y','-i',str(base)];filters=['[0:a]aresample=48000,aformat=channel_layouts=stereo[voice]'];labels=['[voice]']
  for i,c in enumerate(cfg.get('cues',[]),1):
   path=w.inside(job,c['path']);at=float(c['at']);gain=float(c.get('gain_db',-18))
   if at<0 or at>=total:raise ValueError('Cue is outside the cut.')
   cmd+=['-i',str(path)];delay=round(at*48000)
   filters.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain}dB,adelay={delay}S:all=1[s{i}]');labels.append(f'[s{i}]')
  filters.append(''.join(labels)+f'amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.95:level=disabled:latency=1,atrim=duration={total}[mix]')
  out.parent.mkdir(parents=True,exist_ok=True);cmd+=['-filter_complex',';'.join(filters),'-map','[mix]','-c:a','pcm_s24le',str(out)];subprocess.run(cmd,check=True);print(out)
 else:
  video=w.inside(job,a.video);track=w.inside(job,a.track);out=w.inside(job,a.output)
  if out.parent!=job/'outputs' or out.exists() or out.name.endswith('.final.mp4'):raise ValueError('Music output must be a fresh review artifact in outputs/.')
  total,_=w.duration(video);fade=max(0,total-.3)
  filters=f'[1:a]volume={a.gain_db}dB,atrim=duration={total},afade=t=out:st={fade}:d=0.3[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=.95:level=disabled:latency=1[a]'
  subprocess.run(['ffmpeg','-v','error','-y','-i',str(video),'-stream_loop','-1','-i',str(track),'-filter_complex',filters,'-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','320k','-t',str(total),'-movflags','+faststart',str(out)],check=True);print(out)
if __name__=='__main__':main()
