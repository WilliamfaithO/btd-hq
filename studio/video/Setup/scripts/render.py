#!/usr/bin/env python3
"""Same approved-stage, media-contract and quality gates on Mac and Windows."""
import os
import subprocess
import sys
import platform_tools as pt

def main():
    if len(sys.argv)<4:raise ValueError('Usage: render.py <job> <composition-relative-to-job> <opening|review|final> [engine args]')
    job,comp,mode=sys.argv[1:4];extra=sys.argv[4:]
    if mode not in ['opening','review','final']:raise ValueError('Unknown render mode.')
    stage='opening' if mode=='opening' else 'full';quality='high' if mode=='final' else 'standard'
    for arg in extra:
        if arg in ['-f','-o','-q','-c','--hdr','--sdr'] or arg.startswith(('--fps','--output','--quality','--resolution','--width','--height','--scale','--duration','--format','--composition')):
            raise ValueError('This render option is owned by the approved media contract: '+arg)
    os.chdir(pt.ROOT)
    subprocess.run(pt.script_command('workflow.py','check-stage',job,stage),check=True)
    subprocess.run(pt.script_command('render-preflight.py',job,comp,mode),check=True)
    compdir=pt.ROOT.parent/'Projects'/job/comp
    pt.normalize_caption_overrides(compdir)
    subprocess.run(pt.script_command('check-gotchas.py',compdir),check=True)
    for command in ['lint','validate','inspect']:
        subprocess.run(pt.hf_command()+[command,str(compdir)],check=True)
    fps=subprocess.check_output(pt.script_command('video-build.py','contract','--job','../Projects/'+job,'--field','fps'),text=True).strip()
    env=dict(os.environ,V2_JOB=job,V2_RENDER_MODE=mode,OUTDIR=str(pt.ROOT.parent/'Projects'/job/'outputs'),LABEL=mode)
    subprocess.run(pt.script_command('dated-render.py',compdir,'--fps',fps,'--quality',quality,'--workers','1',*extra),check=True,env=env)

if __name__=='__main__':
    try:main()
    except (ValueError,OSError,subprocess.CalledProcessError) as error:sys.exit(str(error))
