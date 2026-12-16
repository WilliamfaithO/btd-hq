#!/usr/bin/env python3
"""Portable dated rendering with the same canonical-output and verification guards."""
from datetime import datetime
from pathlib import Path
import os
import re
import subprocess
import sys
import platform_tools as pt

def main(argv=None):
    args=list(sys.argv[1:] if argv is None else argv)
    if not os.environ.get('OUTDIR'):raise ValueError('Set OUTDIR to a canonical job outputs folder.')
    folder=Path(os.environ['OUTDIR']).resolve()
    if folder.name!='outputs' or folder.parent.parent!=(pt.ROOT.parent/'Projects').resolve():
        raise ValueError('Render outputs must be inside a canonical job outputs/.')
    output=None;engine_args=[];i=0
    while i<len(args):
        arg=args[i]
        if arg in ['--output','-o']:
            if i+1>=len(args):raise ValueError('Missing render output path.')
            output=Path(args[i+1]).resolve();i+=2
        elif arg.startswith(('--output=','-o=')):
            output=Path(arg.split('=',1)[1]).resolve();i+=1
        else:engine_args.append(arg);i+=1
    if output:
        if output.parent!=folder or output.name.endswith('.final.mp4'):
            raise ValueError('Render output override must remain a non-final artifact inside job outputs/.')
    else:
        label=os.environ.get('LABEL','render')
        if not re.fullmatch('[a-z0-9-]+',label):raise ValueError('Invalid render label.')
        base=datetime.now().strftime('%m-%d-%Y')+'_'+label
        output=folder/(base+'.mp4');n=2
        while output.exists():output=folder/(base+f'_{n}.mp4');n+=1
    folder.mkdir(parents=True,exist_ok=True)
    if engine_args and not engine_args[0].startswith('-'):
        pt.normalize_caption_overrides(engine_args[0])
    print('Rendering '+str(output),flush=True)
    subprocess.run(pt.hf_command()+['render',*engine_args,'--output',str(output)],check=True)
    if not output.is_file() or not output.stat().st_size:raise ValueError('Render produced no output.')
    mode=os.environ.get('V2_RENDER_MODE')
    if mode:
        subprocess.run(pt.script_command('verify-render.py',os.environ['V2_JOB'],output,mode),check=True)
    print('RENDERED: '+str(output),flush=True)

if __name__=='__main__':
    try:main()
    except (ValueError,OSError,subprocess.CalledProcessError) as error:sys.exit(str(error))
