#!/usr/bin/env python3
"""Verify the exact completed opening/review/native render, not its command exit code."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import importlib.util, sys
from fractions import Fraction
from pathlib import Path

def load(name):
 s=importlib.util.spec_from_file_location(name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
w=load('workflow');vb=load('video-build')
job=w.job_path(sys.argv[1]);artifact=w.inside(job,sys.argv[2]);mode=sys.argv[3]
c=vb.contract(job)
if mode=='final':w.native_authorized(job)
else:c=vb.preview_contract(c)
width,height,fps,stream=w.media.probe(artifact)
if (width,height,fps)!=(c['width'],c['height'],Fraction(c['fps'])) or Fraction(stream['avg_frame_rate'])!=fps:raise ValueError('Rendered geometry/cadence mismatch.')
duration,probe=w.duration(artifact);total,_=w.duration(job/'outputs'/f'{job.name}.mp4')
if mode=='opening':
 if not min(total,10)-.15<=duration<=min(total,15)+.15:raise ValueError('Invalid opening duration.')
elif abs(duration-total)>max(.12,2/float(fps)):raise ValueError('Rendered duration differs from approved cut.')
if not any(s['codec_type']=='audio' for s in probe['streams']):raise ValueError('Rendered file has no intended audio track.')
print('RENDER VERIFIED:',width,height,str(fps),duration,w.sha(artifact))
