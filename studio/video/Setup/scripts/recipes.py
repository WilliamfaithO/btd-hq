#!/usr/bin/env python3
"""Editable recipe planning and deterministic HTML builds. Commands run from Setup."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, hashlib, html, importlib.util, json, math, os, re, shutil, subprocess, sys
from pathlib import Path

SETUP = Path(__file__).resolve().parents[1]
ROOT = SETUP.parent
TYPES = {'footage','broll','screen','title','callout','quote','comparison','steps'}

def read(p): return json.loads(p.read_text(encoding='utf-8'))
def write(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, indent=2)+'\n' if isinstance(value,(dict,list)) else value, encoding='utf-8')
def module(name):
    spec=importlib.util.spec_from_file_location(name,SETUP/'scripts'/f'{name}.py')
    obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj
def catalog(): return read(SETUP/'recipes/catalog.json')['recipes']
def recipe(ident):
    return next((r for r in catalog() if r['id']==ident),None) or fail('Unknown recipe: '+ident)
def fail(message): raise ValueError(message)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def palette(profile, design=None):
    """Job art direction can replace fallback colors without changing creator identity."""
    colors=dict(profile['colors'])
    override=(design or {}).get('palette',{})
    if not isinstance(override,dict):fail('design.palette must be an object of named six-digit hex colors.')
    colors.update(override)
    for name,value in colors.items():
        if not isinstance(name,str) or not re.fullmatch(r'[a-z][a-z0-9_]*',name) or not isinstance(value,str) or not re.fullmatch(r'#[0-9A-Fa-f]{6}',value):
            fail('Use named six-digit hex colors in the creator profile and design.palette.')
    return colors
def safe_text(value):
    text=str(value)
    if len(text)>240: fail('Keep a graphic below 240 characters; split the thought into scenes.')
    return html.escape(text)
def font_assets(profile, output, font_root=ROOT):
    css=[]
    for role in ['display','captions','body']:
        font=profile['fonts'][role];family=font['family'];weight=int(font['weight'])
        source=(font_root/font['path']).resolve() if font.get('path') else None
        if source:
            if not source.is_relative_to(font_root) or not source.is_file():fail('Missing local creator font: '+str(source))
            dest=output/'fonts'/source.name;dest.parent.mkdir(exist_ok=True);shutil.copy2(source,dest)
            css.append(f'@font-face{{font-family:"Recipe-{role}";src:url("fonts/{source.name}");font-weight:{weight};font-display:block}}')
            family='Recipe-'+role
        if not re.fullmatch(r'[\w -]+',family):fail('Invalid font family.')
        css.append(f':root{{--{role}-font:"{family}",sans-serif;--{role}-weight:{weight}}}')
    return '\n'.join(css)
def stage_asset(path,output):
    if not path.is_file():fail('Missing supplied media: '+str(path))
    ident=sha(path)[:16]+path.suffix.lower();target=output/'media'/ident;target.parent.mkdir(exist_ok=True)
    if not target.exists() or sha(target)!=sha(path):shutil.copy2(path,target)
    return 'media/'+ident

def build(config,output,profile,width,height,fps,duration,base=None,words=None,asset_root=None,font_root=ROOT,window=None):
    """All dimensions scale from one layout; originals are staged for native rebuilds."""
    module('taste').check(config,font_root if (Path(font_root)/'Setup/references/taste-defaults.json').is_file() else None)
    if config.get('design',{}).get('effects') and config.get('design',{}).get('engine')!='motion-language':fail('Timed effects require the Motion Language builder or an explicit custom composition. They cannot be silently ignored by the basic animatic builder.')
    if window and config.get('design',{}).get('engine')!='motion-language':fail('Beat re-rendering needs the Motion Language builder.')
    if config.get('design',{}).get('engine')=='motion-language':
        return module('motion-builder').build(config,output,profile,width,height,fps,duration,base,words,asset_root,font_root,window=window)
    if output.exists() and (output/'index.html').exists():
        # Source revisions are preserved; no output video is ever overwritten.
        previous=output/'index.html';history=output/'history';history.mkdir(exist_ok=True)
        shutil.copy2(previous,history/(sha(previous)[:16]+'.html'))
    output.mkdir(parents=True,exist_ok=True)
    runtime=SETUP/'runtime/gsap.min.js'
    if not runtime.is_file():fail('Run setup first: local GSAP runtime is missing.')
    shutil.copy2(runtime,output/'gsap.min.js')
    colors=palette(profile,config.get('design'))
    for c in [colors['background'],colors['ink'],colors.get('accent') or '#59636E',colors.get('text_on_footage') or '#FFFFFF']:
        if not re.fullmatch(r'#[0-9A-Fa-f]{6}',c):fail('Use six-digit hex colors in the creator profile.')
    unit=min(width,height);scale=unit/720;landscape=width>height
    pad=round(unit*.075);top=round(height*.12);bottom=round(height*.18)
    css=font_assets(profile,output,font_root)
    css+=f'''html,body{{margin:0;width:{width}px;height:{height}px;background:transparent}}
    *{{box-sizing:border-box}}#recipe-root{{position:relative;width:{width}px;height:{height}px;overflow:hidden}}
    .canvas{{position:absolute;inset:0;background:{colors['background']}}}
    .graphic{{position:absolute;left:{pad}px;width:{width-2*pad}px;top:{top}px;color:{colors['ink']};font-family:var(--display-font);font-weight:var(--display-weight)}}
    .title{{font-size:{round(unit*.078)}px;line-height:1.08;letter-spacing:-.035em;max-width:{min(width-2*pad,round(unit*1.3))}px}}
    .subtitle{{font-family:var(--body-font);font-weight:var(--body-weight);font-size:{round(unit*.031)}px;line-height:1.4;margin-top:{round(unit*.03)}px}}
    .over-footage{{background:{colors['background']};padding:{round(unit*.035)}px;border-radius:{round(unit*.012)}px}}
    .caption{{position:absolute;left:{pad}px;width:{width-2*pad}px;bottom:{bottom}px;text-align:center;font-family:var(--captions-font);font-weight:var(--captions-weight);font-size:{round(unit*.044)}px;line-height:1.18;color:{colors.get('text_on_footage') or '#FFFFFF'};text-shadow:0 2px 5px #000,0 0 2px #000}}
    .screen{{position:absolute;left:{pad}px;top:{round(height*.3)}px;width:{width-2*pad}px;height:{round(height*.39)}px;object-fit:contain;background:#16181b;border:{max(1,round(scale))}px solid #a0a4a8;border-radius:{round(unit*.015)}px}}
    .full-media{{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:#16181b}}
    .comparison{{display:grid;grid-template-columns:1fr 1fr;gap:{round(unit*.04)}px;font-size:{round(unit*.047)}px;line-height:1.2}}
    .column{{border-top:{max(2,round(unit*.006))}px solid {colors.get('accent') or '#59636E'};padding-top:{round(unit*.035)}px}}
    .step{{display:flex;align-items:center;gap:{round(unit*.03)}px;margin-top:{round(unit*.035)}px;font-size:{round(unit*.045)}px;line-height:1.25}}
    .number{{display:block;flex:0 0 {round(unit*.065)}px;color:{colors.get('accent') or '#59636E'};font-variant-numeric:tabular-nums}}
    .demo-label{{position:absolute;left:{pad}px;bottom:{round(height*.018)}px;font:500 {round(unit*.019)}px var(--body-font);color:#59636E}}
    '''
    elements=[];animations=[];track=0
    def clip(tag,ident,start,end,cls,content='',attrs=''):
        nonlocal track
        track+=1
        elements.append(f'<{tag} id="{ident}" class="clip {cls}" data-start="{start:.6f}" data-duration="{end-start:.6f}" data-track-index="{track}" {attrs}>{content}</{tag}>')
    clip('div','recipe-canvas',0,duration,'canvas')
    if base:
        src=stage_asset(base,output)
        clip('video','recipe-primary',0,duration,'full-media',attrs=f'src="{src}" muted playsinline preload="auto"')
        clip('audio','recipe-voice',0,duration,'',attrs=f'src="{src}" preload="auto"')
    for i,scene in enumerate(config['scenes']):
        start=float(scene['start']);end=min(duration,float(scene['end']))
        if start>=duration:continue
        typ=scene['type'];ident=f'recipe-scene-{i}'
        if typ not in TYPES:fail('Unknown scene type: '+typ)
        if start<0 or end<=start:fail('Invalid scene timing.')
        text=safe_text(scene.get('text',''));sub=safe_text(scene.get('detail',''))
        asset=scene.get('asset');has_media=False
        if asset:
            path=(asset_root/asset).resolve()
            if not path.is_relative_to(asset_root.resolve()):fail('Scene assets must stay inside this job.')
            src=stage_asset(path,output);tag='video' if path.suffix.lower() in {'.mp4','.mov','.webm','.m4v'} else 'img'
            if path.suffix.lower() not in {'.mp4','.mov','.webm','.m4v','.png','.jpg','.jpeg','.webp'}:fail('Unsupported scene media.')
            attrs=f'src="{src}"'
            if tag=='video':
                offset=float(scene.get('asset_start',0))
                if offset<0:fail('asset_start must be nonnegative.')
                length,_=module('workflow').duration(path)
                if length-offset<end-start-.08:fail('Supporting video is too short for the scene. Trim the scene or supply a longer clip.')
                attrs+=f' muted playsinline data-media-start="{offset}"'
            clip(tag,ident+'-media',start,end,'screen' if typ=='screen' else 'full-media',attrs=attrs);has_media=True
        if typ in {'footage','broll','screen'}:
            if not asset and not base:
                text=text or 'Add your media';sub=sub or 'Demo placeholder — replace with your own recording.'
            elif typ=='footage':continue
            elif not asset:
                # Real edits retain the primary recording, never invent a B-roll replacement.
                if not config.get('demo'):continue
                text=text or 'Your supporting footage';sub='Demo placeholder — supply a clip or screenshot.'
            if has_media and not text:continue
        extra=' over-footage' if base or has_media else ''
        if typ=='comparison':
            labels=scene.get('labels',['Before','After']);details=scene.get('details',['',''])
            if len(labels)!=2 or len(details)!=2:fail('Comparison needs exactly two labels/details.')
            content='<div class="comparison">'+''.join(f'<div class="column">{safe_text(l)}<div class="subtitle">{safe_text(d)}</div></div>' for l,d in zip(labels,details))+'</div>'
        elif typ=='steps':
            items=scene.get('items',['Start','Build','Finish'])
            if not 1<=len(items)<=4:fail('Use one to four short steps per scene.')
            content=(f'<div class="title">{text}</div>' if text else '')+''.join(f'<div class="step"><span class="number">{n+1:02}</span><span>{safe_text(item)}</span></div>' for n,item in enumerate(items))
        else:
            content=f'<div class="title">{text}</div>'+(f'<div class="subtitle">{sub}</div>' if sub else '')
        clip('div',ident,start,end,'graphic'+extra,content)
        if typ!='footage':animations.append(f'tl.fromTo("#{ident}",{{y:{round(unit*.018)},opacity:0}},{{y:0,opacity:1,duration:{min(.25,(end-start)/3):.4f},ease:"power2.out",immediateRender:false}},{start:.6f});')
    caption_script=''
    if config.get('captions',profile.get('caption_preferences',{}).get('enabled',True)):
        shutil.copy2(SETUP/'workflows/motion-language/craft.js',output/'craft.js')
        clip('div','recipe-captions',0,duration,'caption')
        design=config.get('design',{});presentation=module('craft').caption_options(profile,design)
        options={'width':width,'height':height,'layout':module('craft').caption_layout(profile,design),'reveal':presentation['reveal'],'singleLine':presentation['single_line'],'limit':presentation['words_per_group']}
        caption_script='const captionClock={t:0};const drawCaptions=MotionCraft.captionRenderer(document.getElementById("recipe-captions"),'+json.dumps(words or [])+','+json.dumps(str(fps))+','+json.dumps(options)+');tl.to(captionClock,{t:'+str(duration)+',duration:'+str(duration)+',ease:"none",onUpdate:()=>drawCaptions(captionClock.t)},0);drawCaptions(0);'
    if config.get('demo'):clip('div','recipe-demo-label',0,duration,'demo-label','SYNTHETIC DEMO · REPLACE WITH YOUR CONTENT')
    body='\n'.join(elements)
    script='\n'.join(animations)
    caption_runtime='<script src="craft.js"></script>' if caption_script else ''
    markup=f'''<!doctype html><html><head><meta charset="utf-8"><title>Editable recipe</title><script src="gsap.min.js"></script>{caption_runtime}<style>{css}</style></head><body><div id="recipe-root" data-composition-id="recipe" data-start="0" data-width="{width}" data-height="{height}" data-duration="{duration:.6f}">{body}</div><script>window.__timelines=window.__timelines||{{}};var tl=gsap.timeline({{paused:true}});{script}\n{caption_script}\ntl.to({{}},{{duration:{duration:.6f}}},0);window.__timelines.recipe=tl;</script></body></html>'''
    write(output/'index.html',markup)
    write(output/'build.json',{'recipe':config['recipe'],'width':width,'height':height,'fps':str(fps),'duration':duration,'source_sha256':sha(base) if base else None,'config_sha256':hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest(),'builder_sha256':sha(Path(__file__))})
    return output

HIT_WORDS=re.compile(r"^(never|always|every|only|first|last|best|worst|biggest|secret|mistake|mistakes|free|stop|easy|fast|faster|instantly|minutes?|hours?|days?|weeks?|money|actually|exactly|literally|everything|nothing|finally|huge|simple|wrong|right|entire|whole|zero|one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|million)$",re.I)
TURN_WORDS={'so','now','but','here',"here's",'then'}
LIGHT_BRIEF=re.compile(r"\b(light edit|just captions|captions only|talking[- ]head only|just (a )?talking head|no (motion )?graphics|keep it simple|minimal edit|captions and (camera|zooms?))\b",re.I)
DECISIONS=('graphic','camera','sound')

def split_beats(words,total,pause=.45,shortest=1.2,longest=4.0):
    """One beat per thought: sentence ends, commas or real pauses, kept between ~1.2 and ~4 seconds."""
    groups=[];current=[]
    for i,w in enumerate(words):
        current.append(w);nxt=words[i+1] if i+1<len(words) else None
        text=str(w['text']).rstrip('"\')');sentence=text.endswith(('.','?','!'));length=w['end']-current[0]['start']
        gap=(nxt['start']-w['end']) if nxt else 0
        if nxt is None or sentence or gap>=pause or (text.endswith((',',';',':')) and length>=1.5):groups.append(current);current=[]
        elif length>=longest:
            # Too long without a natural break: split at the largest pause after the first ~1.2s.
            options=[j for j in range(len(current)-1) if current[j]['end']-current[0]['start']>=shortest]
            j=max(options,key=lambda j:current[j+1]['start']-current[j]['end']) if options else len(current)-1
            groups.append(current[:j+1]);current=current[j+1:]
    merged=[]
    for g in groups:
        if merged and (g[-1]['end']-g[0]['start']<shortest or merged[-1][-1]['end']-merged[-1][0]['start']<shortest):merged[-1]=merged[-1]+g
        else:merged.append(g)
    beats=[]
    for i,g in enumerate(merged):
        start=0 if i==0 else round((merged[i-1][-1]['end']+g[0]['start'])/2,3)
        end=total if i==len(merged)-1 else round((g[-1]['end']+merged[i+1][0]['start'])/2,3)
        hits=[]
        for k,w in enumerate(g):
            bare=re.sub(r"[^\w$%'-]","",str(w['text']))
            turn=k==0 and i>0 and bare.lower() in TURN_WORDS
            if re.search(r"[\d$%]",bare) or HIT_WORDS.match(bare) or turn or str(w['text']).endswith(('!','?')):hits.append({'word':bare,'at':round(w['start'],3)})
        beats.append({'start':start,'end':end,'line':' '.join(str(w['text']) for w in g),'hits':hits[:3]})
    return beats or [{'start':0,'end':total,'line':'','hits':[]}]

def plan(a):
    w=module('workflow');job=w.job_path(a.job);state=w.check_stage(job,'direction');r=recipe(a.recipe)
    targets=[job/'recipe.json',job/'creative-plan.md']
    if any(p.exists() for p in targets):fail('Recipe plan already exists. Edit the existing files; do not reset accepted work.')
    total,_=w.duration(job/'outputs'/f'{job.name}.mp4');words=read(job/'outputs'/f'{job.name}.transcript.json')['words']
    pace=a.pace or ('relaxed' if re.search(r'\b(slower|slow|calm|spacious|breathe)\b',a.brief,re.I) else 'snappy')
    profile=read(job/'context/Signature Style/profile.json')
    treatment=a.treatment or profile.get('edit_defaults',{}).get('treatment') or ('light' if LIGHT_BRIEF.search(a.brief) else 'full')
    if treatment not in {'full','light'}:fail('Treatment must be full or light.')
    scenes=[]
    for b in split_beats(words,total):
        decided={'graphic':'none — the creator chose a light edit'} if treatment=='light' else {}
        scenes.append({'start':b['start'],'end':b['end'],'type':'footage','text':'','asset':None,'line':b['line'],'hits':b['hits'],
                       'decisions':{'graphic':decided.get('graphic',''),'broll':'','camera':'','sound':'','captions':'ordinary'}})
    cfg={'version':3,'recipe':r['id'],'captions':profile.get('caption_preferences',{}).get('enabled',True),'scenes':scenes,'direction':{'brief':a.brief,'pace':pace,'treatment':treatment,'basis':'Current creator direction, accepted job choices, saved style, then provisional creative judgment; no template selection required.'}}
    if not (job/'export-settings.json').exists() or read(job/'export-settings.json').get('mode')!='generated':
        cfg['design']={'engine':'motion-language','layout':'source','title':[],'pace':pace,'media':{},'effects':[],'sounds':[],'sfx':{'enabled':True} if treatment=='full' else {'enabled':True,'no_action_reason':'Light edit chosen by the creator; add a cue for any planned action that needs sound.'}}
    write(targets[0],cfg)
    try:module('face').run(job)
    except (ValueError,OSError,subprocess.CalledProcessError) as e:print('Face not measured ('+str(e).splitlines()[0]+'); camera moves center on the frame. Run python3 scripts/face.py '+job.name+' after setup.')
    full=treatment=='full'
    lines=['# Creative direction','',a.brief,'',f'Pace: {pace}. Treatment: {treatment}' + (' (the creator asked for a lighter edit; respect it).' if not full else ' (default: every beat gets a graphic, camera and sound decision; the creator can change any of it).'),'',
           'Read context/Setup/references/storyboard.md, craft.md and the relevant action construction. For each beat, decide what appears (or none, with a reason), what the camera does (hold, reframe, snap, push, creep, slide, pullback, cut, step or zoom; references/camera-words.md) and what sound lands (or quiet, with a reason). Hits are suggested key moments: a likely place for a camera push, a graphic or a sound — not a requirement. Respect current creator direction and saved style. No approvals are implied.','',
           '| # | Seconds | Spoken line | Hits | Graphic | B-roll | Camera | Sound |','|---|---|---|---|---|---|---|---|']
    for i,sc in enumerate(scenes,1):
        hits=', '.join(f"{h['word']} @{h['at']:.2f}s" for h in sc['hits']) or '—'
        d=sc['decisions'];todo='to decide'
        lines.append(f"| {i} | {sc['start']:.2f}–{sc['end']:.2f} | {sc['line'] or 'Primary recording'} | {hits} | {d['graphic'] or todo} | {d.get('broll') or '—'} | {d['camera'] or todo} | {d['sound'] or todo} |")
    lines+=['','Captions: canonical words, grouped for readability. Brand: frozen selected style. Music: off unless requested. Missing B-roll: retain the primary recording and identify the dependency.','',
            ('Storyboard: make the visual storyboard with `python3 scripts/storyboard.py <job>` after filling the decisions; one page per beat.' if full else 'Storyboard: light edit — this timestamped list is the plan. Make a visual storyboard only if the creator asks.'),'',
            'Record each decision in recipe.json scenes[].decisions; add graphics and camera moves with effects.py and sounds in design.sounds. If recipe.json changes, update this plan and refresh affected approval before rebuilding.']
    write(targets[1],'\n'.join(lines)+'\n');print(targets[1])

def build_job(a):
    w=module('workflow');vb=module('video-build');job=w.job_path(a.job)
    w.check_stage(job,'opening' if a.mode=='opening' else 'full')
    cfg=read(job/'recipe.json');recipe(cfg['recipe'])
    if a.mode!='opening' and (job/'graphics-plan.json').exists():
        planned=read(job/'graphics-plan.json').get('sfx',{}).get('cues',[])
        if planned!=cfg.get('design',{}).get('sounds',[]):fail('Reconcile the existing full-plan sound map with recipe design.sounds before building.')
    direction=w.read(job/'job.json')['approvals']['direction']
    bound=direction.get('files',{}).get('recipe.json')
    if bound!=sha(job/'recipe.json'):fail('Direction approval must bind recipe.json. Re-record actual agreement to the updated plan.')
    if a.mode=='final':w.native_authorized(job)
    c=vb.contract(job)
    native_cut=w.media.probe(job/'outputs'/f'{job.name}.mp4')
    if (native_cut[0],native_cut[1],str(native_cut[2]))!=(c['width'],c['height'],str(__import__('fractions').Fraction(c['fps']))):fail('Locked cut does not match native delivery. Rebuild it from originals rather than enlarging a proxy.')
    if native_cut[3].get('color_transfer') in {'smpte2084','arib-std-b67'}:fail('Convert HDR to the agreed SDR working space through the documented color-managed route before recipe rendering.')
    if a.mode!='final':c=vb.preview_contract(c)
    total,_=w.duration(job/'outputs'/f'{job.name}.mp4');duration=min(total,12) if a.mode=='opening' else total
    profile=read(job/'context/Signature Style/profile.json')
    path=build(cfg,job/('opening-preview' if a.mode=='opening' else 'public-native' if a.mode=='final' else 'public'),profile,c['width'],c['height'],c['fps'],duration,job/'outputs'/f'{job.name}.mp4',read(job/'outputs'/f'{job.name}.transcript.json')['words'],job,job/'context')
    print(path)

def project_plan(a):
    w=module('workflow');job=w.job_path(a.job);state=w.check_stage(job,'opening');opening=w.checked_opening(job,state)
    if (job/'graphics-plan.json').exists():fail('Full plan exists; revise that plan instead of resetting it.')
    cfg=read(job/'recipe.json');plan=read(SETUP/'templates/graphics-plan.json')
    plan.update(style=state['style'],visual_arc=recipe(cfg['recipe'])['description'],opening_artifact=opening['artifact'],recipe_sha256=sha(job/'recipe.json'))
    template=plan['beats'][0];beats=[]
    for scene in cfg['scenes']:
        beat=json.loads(json.dumps(template));beat.update(start=scene['start'],end=scene['end'],source='user-clip' if scene.get('asset') else 'face-only' if scene['type']=='footage' else 'motion-graphic',spoken_words=scene.get('line',''),visual=scene.get('decisions',{}).get('graphic') or scene.get('text') or 'Primary recording',type_and_caption_ownership='Full canonical grouped captions; no suppressed words.',camera=scene.get('decisions',{}).get('camera') or 'Hold',occlusion='none',grade='preserve established SDR source; no automatic LUT',assets=[scene['asset']] if scene.get('asset') else [],sound=[scene['decisions']['sound']] if scene.get('decisions',{}).get('sound') else [],implementation_status='ready-component')
        beat['motion'].update(approach='Decisive speech-triggered catch; author the selected mechanism.',hold='Readable result, governed by delivery and the next thought.',exit_handoff='Preserve object identity or make a deliberate cut at the next thought.');beats.append(beat)
    plan['beats']=beats;design=cfg.get('design',{});plan['sfx']['cues']=design.get('sounds',[])
    plan['sfx']['no_action_reason']=design.get('sfx',{}).get('no_action_reason','')
    plan['sfx']['enabled']=design.get('sfx',{}).get('enabled',True)
    plan['pace']=cfg.get('direction',{}).get('pace','snappy')
    write(job/'graphics-plan.json',plan);write(job/'graphics-plan.md',(job/'creative-plan.md').read_text(encoding='utf-8')+'\nFull build projection of recipe.json: each beat carries its graphic, camera and sound decision. Preserve the accepted opening. Music off unless requested.\n')
    print(job/'graphics-plan.json')

def new_generated(a):
    from fractions import Fraction
    from types import SimpleNamespace
    w=module('workflow');w.slug(a.job)
    if (ROOT/'Projects'/a.job).exists():fail('Resume the existing job.')
    text=a.script.read_text(encoding='utf-8').strip();tokens=text.split()
    if not tokens:fail('Supply a plain-text script.')
    if not 2<=a.duration<=600 or min(a.width,a.height)<180 or max(a.width,a.height)>7680 or a.width%2 or a.height%2:fail('Use 2–600 seconds and even canvas dimensions between 180 and 7680.')
    fps=Fraction(a.fps)
    if not 1<=fps<=120:fail('Invalid frame rate.')
    length=math.ceil(a.duration*float(fps))/float(fps)
    source=SETUP/'.setup/generated-inputs'/f'{a.job}.mp4';source.parent.mkdir(parents=True,exist_ok=True)
    if source.exists():fail('Generated source already exists; inspect and resume instead of overwriting it.')
    subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',f'color=c=0xf4f4f2:s={a.width}x{a.height}:r={fps}', '-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t',str(length),'-c:v','libx264','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac',str(source)],check=True)
    w.new_job(SimpleNamespace(job=a.job,source=[str(source)],style=a.style));job=w.job_path(a.job)
    shutil.copy2(source,job/'outputs'/f'{a.job}.mp4');write(job/'script.txt',text+'\n')
    words=[{'text':t,'start':i*length/len(tokens),'end':(i+1)*length/len(tokens)} for i,t in enumerate(tokens)]
    write(job/'outputs'/f'{a.job}.transcript.json',{'words':words,'timing_basis':'estimated text animatic; no spoken narration','language':'en'})
    write(job/'transcript/words.json',{'unaligned':[],'timing_basis':'generated text, not a transcription','clips':[{'clip':source.name,'words':words}]})
    write(job/'transcript/cuts.json',{'segments':[{'clip':source.name,'start':0,'end':length,'transcript':text}]})
    write(job/'export-settings.json',{'mode':'generated','width':a.width,'height':a.height,'fps':str(fps),'audio':'intentionally silent; no synthetic voice generated'})
    w.log(job,'Generated silent text animatic with estimated word timing. Review script/timing; no speech transcription or approval is claimed.')
    print('Freeze onboarding context, review the script/timing, then approve the text animatic as the rough cut. No narration has been generated.')

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
    sub.add_parser('list');sub.add_parser('motion')
    q=sub.add_parser('plan');q.add_argument('job');q.add_argument('--recipe',default='source-led');q.add_argument('--treatment',choices=['full','light']);q.add_argument('--brief',default='Follow the creator direction and actual recording.');q.add_argument('--pace',choices=['snappy','relaxed'])
    q=sub.add_parser('build');q.add_argument('job');q.add_argument('--mode',choices=['opening','review','final'],default='review')
    q=sub.add_parser('project-plan');q.add_argument('job')
    q=sub.add_parser('new-generated');q.add_argument('job');q.add_argument('--script',type=Path,required=True);q.add_argument('--duration',type=float,default=12);q.add_argument('--width',type=int,default=1080);q.add_argument('--height',type=int,default=1920);q.add_argument('--fps',default='30');q.add_argument('--style',default='signature')
    a=p.parse_args()
    if a.action=='list':
        for r in catalog():print(r['id']+' — '+r['description'])
    elif a.action=='motion':print(json.dumps(read(SETUP/'recipes/motion-directions.json'),indent=2))
    elif a.action=='plan':plan(a)
    elif a.action=='build':build_job(a)
    elif a.action=='project-plan':project_plan(a)
    elif a.action=='new-generated':new_generated(a)
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError,StopIteration,subprocess.CalledProcessError) as error:print('RECIPE FAIL:',error,file=sys.stderr);sys.exit(1)
