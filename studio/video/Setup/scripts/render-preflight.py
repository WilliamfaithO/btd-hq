#!/usr/bin/env python3
"""Protect native composition size, duration and canonical job output paths."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import importlib.util, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('workflow',ROOT/'scripts/workflow.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
job=w.job_path(sys.argv[1]);comp=w.inside(job,sys.argv[2]);mode=sys.argv[3]
html=(comp/'index.html').read_text(encoding='utf-8');root=re.search(r'<[^>]+data-composition-id=[^>]+>',html)
if not root:raise ValueError('Composition root missing.')
attrs=dict(re.findall(r'(data-[\w-]+)=[\'"]([^\'"]*)[\'"]',root.group()))
(width,height,fps),_,_=w.media.expected_media(job)
if mode=='final':
 w.native_authorized(job)
else:
 spec=importlib.util.spec_from_file_location('v2build',ROOT/'scripts/video-build.py');vb=importlib.util.module_from_spec(spec);spec.loader.exec_module(vb)
 c=vb.preview_contract(vb.contract(job));width,height=c['width'],c['height']
if (int(attrs['data-width']),int(attrs['data-height']))!=(width,height):raise ValueError('Composition canvas must match the selected 720p review or original-native final contract.')
length=float(attrs['data-duration']);total,_=w.duration(job/'outputs'/f'{job.name}.mp4')
if mode=='opening':
 if not min(total,10)-.15<=length<=min(total,15)+.15:raise ValueError('Opening should be 10–15s, or the complete shorter cut.')
elif abs(length-total)>max(.12,2/float(fps)):raise ValueError('Complete composition duration must match locked cut.')
print('Composition contract PASS:',width,height,str(fps),length)
