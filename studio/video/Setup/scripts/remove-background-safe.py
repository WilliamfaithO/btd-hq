#!/usr/bin/env python3
"""Preserve the existing lossless grid normalization and exact matte frame guard."""
from fractions import Fraction
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import platform_tools as pt

def probe(path,frames=False):
    args=['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json']
    if frames:args+=['-count_frames']
    return json.loads(subprocess.check_output(args+[str(path)]))['streams'][0]

def main():
    if len(sys.argv)<3:raise ValueError('Usage: remove-background-safe.py <input> <output> [engine args]')
    source=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();extra=sys.argv[3:]
    if not source.is_file():raise ValueError('Input missing: '+str(source))
    if source.suffix.lower() in ['.png','.jpg','.jpeg','.webp']:
        subprocess.run(pt.hf_command()+['remove-background',str(source),'-o',str(out),*extra],check=True);return
    info=probe(source,True);frames=int(info['nb_read_frames']);rate=Fraction(info['r_frame_rate']);period=1/float(rate)
    raw=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts_time','-of','json',str(source)]))
    pts=sorted(float(p['pts_time']) for p in raw['packets'] if 'pts_time' in p)
    jitter=any(abs((b-a)-period)>period*.25 for a,b in zip(pts,pts[1:]))
    with tempfile.TemporaryDirectory(prefix='video-editor-matte-') as tmp:
        clean=source
        if jitter:
            clean=Path(tmp)/'cfr.mp4'
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-fps_mode','passthrough','-vf',f'setpts=N/({rate})/TB','-an','-c:v','libx264','-qp','0','-preset','veryfast','-pix_fmt',info['pix_fmt'],str(clean)],check=True)
            if int(probe(clean,True)['nb_read_frames'])!=frames:raise ValueError('Intermediate broke frame parity.')
        subprocess.run(pt.hf_command()+['remove-background',str(clean),'-o',str(out),*extra],check=True)
    actual=probe(out,True)
    if int(actual['nb_read_frames'])!=frames or Fraction(actual['r_frame_rate'])!=rate:
        raise ValueError('Matte frame count/cadence mismatch; do not mount this output.')
    print(f'PARITY OK — {frames} frames at {rate}')

if __name__=='__main__':
    try:main()
    except (ValueError,OSError,subprocess.CalledProcessError) as error:sys.exit(str(error))
