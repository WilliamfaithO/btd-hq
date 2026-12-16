#!/usr/bin/env python3
"""Native contract, content-verified cache, independent parts, one-pass SDR assembly."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, file_lock as fcntl, hashlib, importlib.util, json, os, re, subprocess, sys, time
from datetime import datetime
from fractions import Fraction
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('export_media', ROOT/'scripts/check-export-media.py')
media = importlib.util.module_from_spec(spec); spec.loader.exec_module(media)
IGNORED = {'renders','snapshots','render-cache','.cache','__pycache__','node_modules','.git'}

def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(4*1024*1024),b''): h.update(block)
    return h.hexdigest()

def inside(job,value):
    job=job.resolve()
    p=(job/value).resolve()
    if not p.is_relative_to(job): raise ValueError(f'Path must stay inside canonical job: {value}')
    return p

def contract(job):
    (w,h,fps),sources,override=media.expected_media(job)
    for source in sources:
        _,_,rate,s=media.probe(source)
        if Fraction(s.get('avg_frame_rate','0/1')) != rate:
            raise ValueError('Variable/inconsistent source cadence: resolve delivery settings first.')
    return {'width':w,'height':h,'fps':str(fps),'sources':[str(p) for p in sources],'approved_override':override}

def preview_contract(c):
    """Author a true smaller canvas from these values; never upscale it for final."""
    box=(1280,720) if c['width']>c['height'] else (720,1280)
    scale=min(1,box[0]/c['width'],box[1]/c['height'])
    return {**c,'width':max(2,int(c['width']*scale)//2*2),
            'height':max(2,int(c['height']*scale)//2*2),
            'native_width':c['width'],'native_height':c['height'],'review_proxy':True}

def walk(path,ancestry=()):
    resolved=path.resolve()
    if resolved in ancestry: raise ValueError(f'Circular asset directory: {path}')
    for p in sorted(path.iterdir()):
        if p.name in IGNORED: continue
        if p.is_dir(): yield from walk(p,ancestry+(resolved,))
        elif p.is_file(): yield p
        else: raise ValueError(f'Broken input: {p}')

def inputs_hash(job,inputs):
    job=job.resolve()
    result={}
    for value in inputs:
        # Dependencies may be shared read-only models/fonts/builders. Only output
        # paths are restricted to this job; preserve logical symlink paths in keys.
        p=Path(value) if Path(value).is_absolute() else job/value
        if not p.exists(): raise ValueError(f'Missing input: {value}')
        for f in ([p] if p.is_file() else walk(p)):
            label=str(f.relative_to(job)) if f.is_relative_to(job) else str(f)
            result[label]=digest(f)
    return result

def tool_versions():
    return {'ffmpeg':subprocess.check_output(['ffmpeg','-version'],text=True).splitlines()[0],
            'hyperframes':digest(ROOT/'node_modules/hyperframes/package.json'),
            'builder':digest(Path(__file__)), 'guard':digest(ROOT/'scripts/check-export-media.py'),
            'dated_render':digest(ROOT/'scripts/dated-render.py'),
            'matte_wrapper':digest(ROOT/'scripts/remove-background-safe.py'), 'platform':digest(ROOT/'scripts/platform_tools.py')}

def video_info(path,job=None):
    receipt=None
    if job:
        # Counting decoded frames is expensive. Reuse the exact count only while
        # both the media bytes and ffprobe version remain identical.
        signature=hashlib.sha256((digest(path)+subprocess.check_output(
            ['ffprobe','-version'],text=True).splitlines()[0]).encode()).hexdigest()
        state=job/'assets/render-cache/media-info';state.mkdir(parents=True,exist_ok=True)
        receipt=state/(signature+'.json')
        if receipt.exists():
            try:
                saved=json.loads(receipt.read_text(encoding='utf-8'))
                if saved.get('schema')==1 and saved.get('signature')==signature:
                    return saved['video'],saved['audio_streams']
            except (ValueError,KeyError):
                pass
    j=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(path)]))
    v=next(s for s in j['streams'] if s['codec_type']=='video')
    audio=sum(s['codec_type']=='audio' for s in j['streams'])
    if receipt:
        tmp=receipt.with_suffix(f'.{os.getpid()}.tmp')
        tmp.write_text(json.dumps({'schema':1,'signature':signature,'video':v,'audio_streams':audio})+'\n', encoding='utf-8')
        tmp.replace(receipt)
    return v,audio

def verify(path,expected,info=None,job=None):
    v,a=info or video_info(path,job)
    for key,actual in [('width',v['width']),('height',v['height']),('frames',int(v['nb_read_frames'])),('audio_streams',a)]:
        if key in expected and int(expected[key])!=actual: raise ValueError(f'{path.name}: {key} expected {expected[key]}, got {actual}')
    if 'fps' in expected:
        rate=Fraction(str(expected['fps']))
        if Fraction(v['r_frame_rate'])!=rate or Fraction(v['avg_frame_rate'])!=rate:
            raise ValueError(f'{path.name}: cadence must match {rate}')

def cached(job,step,force=False):
    job=job.resolve()
    key=step['id']
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*',key): raise ValueError('Cache id must be a lowercase slug.')
    state=job/'assets/render-cache';state.mkdir(parents=True,exist_ok=True)
    with (state/f'{key}.lock').open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise ValueError(f'Cache step already running: {key}')
        return cached_unlocked(job,step,force)

def cached_unlocked(job,step,force=False):
    job=job.resolve()
    key=step['id']
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*',key): raise ValueError('Cache id must be a lowercase slug.')
    if not step.get('inputs') or not step.get('command'): raise ValueError('Declare cache inputs and command.')
    output=inside(job,step['output'])
    if output.name.endswith('.final.mp4'): raise ValueError('Canonical finals require the exact-hash finalizer.')
    if not isinstance(step['command'],list) or not all(isinstance(x,str) for x in step['command']): raise ValueError('command must be an argv array.')
    if not any('{output}' in x for x in step['command']): raise ValueError('Command must write to {output}.')
    state=job/'assets/render-cache';state.mkdir(parents=True,exist_ok=True);receipt=state/f'{key}.json'
    signature_step=dict(step)
    if 'signature_output' in signature_step:
        signature_step['output']=signature_step.pop('signature_output')
    fingerprint={'inputs':inputs_hash(job,step['inputs']),'step':signature_step,'contract':contract(job),'tools':tool_versions()}
    signature=hashlib.sha256(json.dumps(fingerprint,sort_keys=True).encode()).hexdigest()
    old=json.loads(receipt.read_text(encoding='utf-8')) if receipt.exists() else {}
    previous=inside(job,old['output']) if old.get('output') else output
    if not force and old.get('signature')==signature and previous.is_file() and digest(previous)==old.get('output_sha256'):
        print(f'CACHE HIT · {key} · {previous}',flush=True);return previous
    output.parent.mkdir(parents=True,exist_ok=True)
    temp=output.with_name('.'+output.stem+f'.building-{os.getpid()}'+output.suffix)
    argv=[x.replace('{output}',str(temp)).replace('{job}',str(job)).replace('{repo}',str(ROOT)) for x in step['command']]
    env=os.environ.copy();env.update(step.get('env',{}));start=time.monotonic()
    try:
        for check in step.get('preflight',[]):
            subprocess.run([x.replace('{job}',str(job)).replace('{repo}',str(ROOT)) for x in check],
                           cwd=job,env=env,check=True)
        subprocess.run(argv,cwd=job,env=env,check=True)
        if not temp.is_file() or not temp.stat().st_size: raise ValueError('Build produced no nonempty output.')
        if step.get('verify'):verify(temp,step['verify'],job=job)
        if inputs_hash(job,step['inputs'])!=fingerprint['inputs']:
            raise ValueError('Inputs changed while building; previous good output retained.')
        if output.exists() and output.parent==job/'outputs':
            i=2
            while output.with_name(f'{output.stem}_{i}{output.suffix}').exists():i+=1
            output=output.with_name(f'{output.stem}_{i}{output.suffix}')
        temp.replace(output)
        data={'signature':signature,'output':str(output.relative_to(job)),'output_sha256':digest(output),'seconds':time.monotonic()-start,'fingerprint':fingerprint}
        tmp=receipt.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2)+'\n', encoding='utf-8');tmp.replace(receipt)
        print(f'CACHE BUILD · {key} · {data["seconds"]:.2f}s · {output}',flush=True);return output
    finally:temp.unlink(missing_ok=True)

def render_part(job,cfg,force=False,preview=False):
    if not preview:subprocess.run([sys.executable,str(ROOT/'scripts/workflow.py'),'native-authorized',job.name],check=True)
    c=preview_contract(contract(job)) if preview else contract(job)
    cfg=dict(cfg)
    if preview:cfg['id']+='-review-proxy'
    comp=inside(job,cfg['composition']);html=(comp/'index.html').read_text(encoding='utf-8')
    root=re.search(r'<[^>]+data-composition-id=[^>]+>',html)
    if not root:raise ValueError('Missing composition root.')
    for axis in ['width','height']:
        value=re.search(r'data-'+axis+r'=[\'"](\d+)[\'"]',root.group())
        if not value or int(value[1])!=c[axis]:raise ValueError('Part canvas must match the selected native/preview contract.')
    d=re.search(r'data-duration=[\'"]([\d.]+)[\'"]',root.group())
    if not d or abs(float(d[1])*float(Fraction(c['fps']))-cfg['frames'])>.001:raise ValueError('Duration must match declared frame count.')
    fmt=cfg.get('format','mov')
    if fmt not in ['mov','mp4']:raise ValueError('Parts support transparent MOV or opaque MP4.')
    hf=_platform_tools.hf_command()
    step={'id':cfg['id'],'inputs':[cfg['composition']]+cfg.get('inputs',[]),
          'output':'outputs/'+datetime.now().strftime('%m-%d-%Y')+'_'+cfg['id']+'.'+fmt,
          'signature_output':'outputs/'+cfg['id']+'.'+fmt,
          'preflight':[_platform_tools.script_command('check-gotchas.py',comp)]+
                      [[*hf,check,str(comp)] for check in ['lint','validate','inspect']],
          'command':[sys.executable,'{repo}/scripts/dated-render.py',str(comp),'--format',fmt,'--fps',c['fps'],'--quality',cfg.get('quality','standard' if preview else 'high'),'--browser-gpu','--output','{output}'],
          'env':{'OUTDIR':str(job/'outputs'),'LABEL':cfg['id']},
          'verify':{**{k:c[k] for k in ['width','height','fps']},'frames':cfg['frames']}}
    if job.parent==ROOT.parent/'Projects':
        # Production parts inherit the normal approved-plan/learning preflight.
        # Opening drafts before Gate1 still use render-opening-preview.sh.
        step['command']=[sys.executable,'{repo}/scripts/render-part.py',job.name]+step['command'][2:]
        step['env']['EDITING_MASTERCLASS_GUARDED']='1'
    return cached(job,step,force)

def assembly_step(job,cfg):
    c=contract(job);native={k:c[k] for k in ['width','height','fps']};base=inside(job,cfg['base']);info=video_info(base,job);v,_=info;frames=int(v['nb_read_frames']);verify(base,native,info)
    if v.get('color_transfer') in ['smpte2084','arib-std-b67']:raise ValueError('SDR assembler: use HDR-aware route for HDR.')
    rate=Fraction(c['fps']);tb=f'{rate.denominator}/{rate.numerator}'
    args=['ffmpeg','-v','error','-y','-threads','4','-filter_complex_threads','4','-i',str(base)];inputs=[cfg['base']];fc=[f'[0:v]settb={tb},setpts=N[base]'];current='base';n=1
    grade=cfg.get('grade')
    if grade:
        mask=inside(job,grade['mask']);verify(mask,{**native,'frames':frames},job=job);args+=['-i',str(mask)];inputs.append(grade['mask'])
        # Pin all three merge inputs to planar RGB. Otherwise FFmpeg can negotiate
        # gray for the whole graph; YUV masks also have neutral chroma rather than
        # the matching per-pixel weights needed for selective color correction.
        fc+=['[base]split[ri][si]',f'[ri]{grade["room_filter"]},format=gbrp[room]',
             f'[si]{grade["subject_filter"]},format=gbrp[subject]',
             f'[{n}:v]settb={tb},setpts=N,format=gray,format=gbrp[mask]',
             '[room][subject][mask]maskedmerge[graded]'];current='graded';n+=1
    if cfg.get('video_filter'):fc.append(f'[{current}]{cfg["video_filter"]}[camera]');current='camera'
    for i,part in enumerate(cfg.get('layers',[])):
        start,count=int(part['start_frame']),int(part['frames'])
        if start<0 or count<=0 or start+count>frames:raise ValueError('Layer interval exceeds locked cut.')
        path=inside(job,part['path']);verify(path,{**native,'frames':count},job=job);args+=['-i',str(path)];inputs.append(part['path'])
        offset=float(Fraction(start)/Fraction(c['fps']));end=float(Fraction(start+count)/Fraction(c['fps']))
        fc.append(f'[{n}:v]trim=end_frame={count},settb={tb},setpts=N+{start}[l{i}]')
        fc.append(f"[{current}][l{i}]overlay=eof_action=pass:repeatlast=0:format=auto:enable='gte(t,{offset:.12f})*lt(t,{end:.12f})'[p{i}]");current=f'p{i}';n+=1
    if cfg.get('audio'):args+=['-i',str(inside(job,cfg['audio']))];inputs.append(cfg['audio']);audio=f'{n}:a:0'
    else:audio='0:a:0'
    fc.append(f'[{current}]settb={tb},setpts=N[output]')
    args+=['-filter_complex',';'.join(fc),'-map','[output]','-map',audio,'-frames:v',str(frames),'-t',str(float(Fraction(frames)/Fraction(c['fps']))),'-fps_mode','passthrough','-enc_time_base',tb,'-c:v','libx264','-preset',cfg.get('preset','medium'),'-crf',str(cfg.get('crf',14)),'-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-movflags','+faststart','{output}']
    return {'id':cfg.get('id','assembly'),'inputs':inputs,'output':cfg['output'],'parameters':cfg,'command':args,'verify':{**native,'frames':frames,'audio_streams':1}}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['contract','verify-rate','run','render-part','render-preview','assemble','phone-preview']);p.add_argument('--job',required=True,type=Path);p.add_argument('--config',type=Path);p.add_argument('--artifact',type=Path);p.add_argument('--field');p.add_argument('--preview',action='store_true');p.add_argument('--force',action='store_true');a=p.parse_args();job=a.job.resolve();c=contract(job)
    if a.preview:
        if a.action!='contract':raise ValueError('--preview is only for reading the preview contract.')
        c=preview_contract(c)
    if a.action in ['render-part','render-preview','assemble']:
        subprocess.run([sys.executable,str(ROOT/'scripts/workflow.py'),'check-stage',job.name,'full'],check=True)
    elif a.action=='run':
        subprocess.run([sys.executable,str(ROOT/'scripts/workflow.py'),'check-stage',job.name,'opening'],check=True)
    if a.action=='contract':print(c[a.field] if a.field else json.dumps(c,indent=2))
    elif a.action=='verify-rate':verify(a.artifact,{'fps':c['fps']});print(f'PREVIEW CADENCE PASS · {c["fps"]}fps')
    elif a.action=='phone-preview':
        source=a.artifact.resolve()
        if not source.is_relative_to(job):raise ValueError('Preview input must belong to canonical job.')
        info=video_info(source,job)
        verify(source,{k:c[k] for k in ['width','height','fps']},info)
        v,_=info
        box=(1280,720) if c['width']>c['height'] else (720,1280)
        box=tuple(min(native,limit) for native,limit in zip((c['width'],c['height']),box))
        step={'id':'phone-preview','inputs':[str(source.relative_to(job))],'output':'outputs/'+datetime.now().strftime('%m-%d-%Y')+'_phone-preview.mp4',
              'signature_output':'outputs/phone-preview.mp4',
              'command':['ffmpeg','-v','error','-y','-i',str(source),'-vf',f'scale={box[0]}:{box[1]}:force_original_aspect_ratio=decrease:force_divisible_by=2','-c:v','libx264','-preset','fast','-crf','21','-fps_mode','passthrough','-c:a','copy','-movflags','+faststart','{output}'],
              'verify':{'fps':c['fps'],'frames':int(v['nb_read_frames'])}}
        cached(job,step,a.force)
    else:
        if not a.config:raise ValueError('--config required.')
        cfg=json.loads(a.config.read_text(encoding='utf-8'))
        if a.action=='run':cached(job,cfg,a.force)
        elif a.action in ['render-part','render-preview']:render_part(job,cfg,a.force,a.action=='render-preview')
        else:
            subprocess.run([sys.executable,str(ROOT/'scripts/workflow.py'),'native-authorized',job.name],check=True)
            artifact=cached(job,assembly_step(job,cfg),a.force)
            subprocess.run([sys.executable,str(ROOT/'scripts/check-export-media.py'),'--job-dir',str(job),'--artifact',str(artifact)],check=True)

if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,OSError,subprocess.CalledProcessError) as e:print(f'VIDEO BUILD FAIL: {e}',file=sys.stderr);sys.exit(1)
