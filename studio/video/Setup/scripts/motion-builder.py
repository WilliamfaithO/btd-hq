"""Footage-led templates: shared Motion Language paths, live media, measured type and causal builds."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import hashlib, html, importlib.util, json, re, shutil
from fractions import Fraction
from pathlib import Path

SETUP=Path(__file__).resolve().parents[1]
LAYOUTS={'clean-talking-head':'clean','broll-teaching':'broll','screen-tutorial':'tutorial','story-opinion':'story','comparison-list':'comparison','faceless-explainer':'explainer','product-reveal':'product','website-walkthrough':'walkthrough','youtube-opening':'youtube','motion-card':'motion'}
COPY={
 'clean':['Less editing.','More creating.'],
 'broll':['One recording.','More possibilities.'],
 'tutorial':['A clearer','creative process.'],
 'story':['Let the story','land.'],
 'comparison':['Same footage.','A different feel.'],
 'explainer':['A simple idea.','Made visible.'],
 'product':['Your next idea.','Ready to share.'],
 'walkthrough':['Everything','in its place.'],
 'youtube':['Make room','for the story.'],
 'motion':['Make it','move.'], 'effects':['Motion effect'], 'source':[]}

def load_recipes():
 s=importlib.util.spec_from_file_location('recipe_base',SETUP/'scripts/recipes.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

FONT_ROLES={'display','captions','body','hand','mono'}
SURFACES={'card','glass','paper','dark','soft','none'}
def job_fonts(fonts,asset_root,output):
 css=[':root{--hand-font:var(--display-font);--mono-font:ui-monospace,Menlo,monospace}']
 for role,font in fonts.items():
  if role not in FONT_ROLES:raise ValueError('design.fonts roles are display, captions, body, hand and mono.')
  family=str(font.get('family','')).strip();weight=int(font.get('weight',400));style='italic' if font.get('italic') else 'normal'
  if not re.fullmatch(r'[\w -]{1,60}',family) or not 100<=weight<=900:raise ValueError('Each job font needs a family name and a weight 100–900.')
  if font.get('path'):
   src=(Path(asset_root)/font['path']).resolve() if asset_root else None
   if not src or not src.is_relative_to(Path(asset_root).resolve()) or not src.is_file() or src.suffix.lower() not in {'.ttf','.otf','.woff','.woff2'}:raise ValueError('Job fonts must be .ttf/.otf/.woff(2) files inside this job (e.g. assets/fonts/).')
   dest=output/'fonts'/('job-'+role+src.suffix.lower());dest.parent.mkdir(exist_ok=True);shutil.copy2(src,dest)
   css.append(f'@font-face{{font-family:"Look-{role}";src:url("fonts/{dest.name}");font-weight:100 900;font-style:{style};font-display:block}}');family='Look-'+role
  css.append(f':root{{--{role}-font:"{family}",sans-serif;--{role}-weight:{weight}}}')
 return '\n'.join(css)
def curve_grade(g):
 """A gentle curve grade as an SVG filter: contrast S-curve, lifted blacks, warm highlights, cool shadows."""
 c=float(g.get('contrast',1))-1;lift=float(g.get('lift',0));warm=float(g.get('warmth',0));cool=float(g.get('cool_shadows',0));b=float(g.get('brightness',1))
 xs=[i/8 for i in range(9)];tables={'R':[],'G':[],'B':[]}
 for x in xs:
  y=x+c*(x-.5)*(1-abs(2*x-1))*2;y=(lift+(1-lift)*y)*b
  r=y+warm*.10*x**.7-cool*.035*(1-x);gch=y+warm*.025*x;bl=y-warm*.10*x+cool*.06*(1-x)
  for k,v in (('R',r),('G',gch),('B',bl)):tables[k].append(f'{max(0,min(1,v)):.4f}')
 sat=float(g.get('saturate',1))
 return ('<filter id="look-grade" color-interpolation-filters="sRGB">'+(f'<feColorMatrix type="saturate" values="{sat}"/>' if sat!=1 else '')
  +'<feComponentTransfer>'+''.join(f'<feFunc{k} type="table" tableValues="{" ".join(v)}"/>' for k,v in tables.items())+'</feComponentTransfer></filter>')
def read_look(look):
 if not isinstance(look,dict):raise ValueError('design.look must be an object.')
 surface=look.get('surface','card');tilt=float(look.get('tilt',0));stroke=look.get('stroke','clean')
 if surface not in SURFACES or not 0<=tilt<=8 or stroke not in {'clean','marker'}:raise ValueError('design.look: surface card|glass|paper|dark|soft|none, tilt 0–8 degrees, stroke clean|marker.')
 g=look.get('grade') or {}
 for key,lo,hi in [('brightness',.6,1.4),('contrast',.6,1.5),('saturate',0,1.6),('warmth',-.5,.5),('lift',0,.15),('cool_shadows',0,1),('hue',-30,30)]:
  if key in g and not lo<=float(g[key])<=hi:raise ValueError(f'grade.{key} must be {lo}–{hi}.')
 grade_svg=curve_grade(g) if g else ''
 vignette=float(look.get('vignette',0));letterbox=float(look.get('letterbox',0));vcolor=look.get('vignette_color','#000000')
 if not 0<=vignette<=.8 or not 0<=letterbox<=.15 or not re.fullmatch(r'#[0-9A-Fa-f]{6}',vcolor):raise ValueError('design.look: vignette 0–0.8, letterbox 0–0.15, vignette_color #RRGGBB.')
 return {'surface':surface,'tilt':tilt,'stroke':stroke,'grade':('url(#look-grade)'+(f" hue-rotate({float(g['hue'])}deg)" if g.get('hue') else '')) if g else 'none','grade_svg':grade_svg,'vignette':vignette,'vignette_color':vcolor,'letterbox':letterbox,'seed':int(look.get('seed',7))}
def build(config,output,profile,width,height,fps,duration,base=None,words=None,asset_root=None,font_root=None,window=None):
 r=load_recipes()
 # window=(start,end): a picture-only slice of the same composition for re-rendering one beat. Every
 # absolute time stays the same; the player adds the offset, so the frames match a full render.
 ws,we=(float(window[0]),float(window[1])) if window else (0.0,float(duration))
 if not 0<=ws<we<=duration+.05:raise ValueError('Invalid render window.')
 span=we-ws
 r.module('taste').check(config,font_root if font_root and (Path(font_root)/'Setup/references/taste-defaults.json').is_file() else None)
 if not base or not Path(base).is_file():raise ValueError('A footage-led template needs a real supplied recording. Use the text-only builder for generated work.')
 output=Path(output);output.mkdir(parents=True,exist_ok=True)
 if (output/'index.html').exists():
  history=output/'history';history.mkdir(exist_ok=True);shutil.copy2(output/'index.html',history/(r.sha(output/'index.html')[:16]+'.html'))
 design=dict(config.get('design',{}));design['media']=dict(design.get('media',{}));layout=design.get('layout','source')
 if layout=='source':
  for i,scene in enumerate(config.get('scenes',[])):
   if scene.get('asset'):design['media']['scene-'+str(i)]={'path':scene['asset'],'start':scene['start'],'end':scene['end'],'source_start':scene.get('asset_start',0)}
   elif scene.get('type') not in {'footage','broll','screen'} and scene.get('text') and not design.get('effects'):raise ValueError('Author this graphic with a timed mechanism or custom composition; the source-led canvas does not silently substitute a generic title card.')
 design['media']={name:dict(binding,end=min(duration,float(binding.get('end',duration)))) for name,binding in design['media'].items() if float(binding.get('start',0))<duration}
 if layout not in COPY:raise ValueError('Unknown Motion Language layout.')
 context=Path(font_root) if font_root else None
 def runtime(name):
  if context:
   for candidate in [context/'Setup/workflows/motion-language'/name,context/'workflows/motion-language'/name]:
    if candidate.is_file():return candidate
  return SETUP/'workflows/motion-language'/name
 for name,src in [('gsap.min.js',SETUP/'runtime/gsap.min.js'),('motion.js',runtime('motion.js')),('components.js',runtime('components.js')),('craft.js',runtime('craft.js')),('effect-components.js',runtime('effect-components.js')),('advanced-components.js',runtime('advanced-components.js'))]:shutil.copy2(src,output/name)
 logical_w,logical_h=(1280,720) if width>height else (720,1280);scale=width/logical_w
 media=r.stage_asset(Path(base),output)
 font_css=r.font_assets(profile,output,font_root or r.ROOT)
 # Per-video look: job fonts (display/captions/body/hand/mono files inside this job), color grade,
 # vignette, letterbox and the material of picture pieces. All optional; defaults keep the profile look.
 font_css+=job_fonts(design.get('fonts') or {},asset_root,output)
 look=read_look(design.get('look') or {})
 colors=r.palette(profile,design);ink=colors['ink'];paper=colors['background'];accent=colors.get('accent') or '#59636E';on_footage=colors.get('text_on_footage') or '#FFFFFF'
 for value in [ink,paper,accent,on_footage]:
  if not re.fullmatch(r'#[0-9a-fA-F]{6}',value):raise ValueError('Invalid style color.')
 titles=design.get('title',COPY[layout])
 if not isinstance(titles,list) or not (0 if layout=='source' else 1)<=len(titles)<=3 or any(not isinstance(t,str) or len(t)>80 for t in titles):raise ValueError('Use one to three short display-title lines; fit long copy in the storyboard instead.')
 title=''.join('<div>'+html.escape(t)+'</div>' for t in titles)
 label=html.escape(design.get('label',''))
 contour=None
 if design.get('subject_contours'):
  path=(asset_root/design['subject_contours']).resolve()
  if not path.is_relative_to(Path(asset_root).resolve()):raise ValueError('Contours must stay inside the asset root.')
  contour=json.loads(path.read_text(encoding='utf-8'))
  if contour.get('source_sha256')!=r.sha(Path(base)):raise ValueError('Subject contour does not match these exact footage bytes.')
  if (contour['width'],contour['height'])!=(720,1280):raise ValueError('Normalize the source contour coordinates before using this template.')
 settings={'layout':layout,'duration':duration,'motionDuration':min(duration,float(design.get('motion_duration',10))),'fps':str(fps),'logicalWidth':logical_w,'logicalHeight':logical_h,'pixelScale':scale,'silent':bool(config.get('silent',False)),'demo':bool(config.get('demo',False)),'titles':titles,'captionWords':words or [],'captions':bool(config.get('captions',True)),'contours':contour,'labels':design.get('steps',['Record','Shape','Share']),'payoff':design.get('payoff','Then make it land.' if config.get('demo') else ''),'creatorName':profile.get('name') or ('Your name' if config.get('demo') else '')}
 effect_root=font_root if font_root and (Path(font_root)/'Setup/recipes/effects-catalog.json').is_file() else None
 settings['actions']=r.module('craft').action_manifest(design,fps)
 settings['effects']=r.module('craft').timed_inputs(r.module('effects').resolve(config,duration,effect_root),words or [],fps,settings['actions'])
 # Picture-scene images are the creator's own files inside this job, staged locally for the render.
 for e in settings['effects']:
  if e['component']!='scene':continue
  e['inputs']=json.loads(json.dumps(e.get('inputs',{})))
  for pc in e['inputs'].get('pieces',[]):
   if pc.get('src'):
    f=(Path(asset_root)/pc['src']).resolve()
    if not asset_root or not f.is_relative_to(Path(asset_root).resolve()):raise ValueError('Scene images must be files inside this job.')
    pc['src']=r.stage_asset(f,output)
 settings['pace']=design.get('pace',config.get('direction',{}).get('pace','snappy'))
 settings['captionGroup']=int(profile.get('caption_preferences',{}).get('words_per_group',4))
 settings['captions']=bool(config.get('captions',profile.get('caption_preferences',{}).get('enabled',True)))
 settings['captionLayout']=r.module('craft').caption_layout(profile,design)
 settings['captionOptions']=r.module('craft').caption_options(profile,design)
 settings['look']=look
 settings['mediaSlots']={k:v for k,v in design.get('media',{}).items() if v.get('placement','full')=='full'}
 # Measured face samples (face.json for this exact cut) keep camera moves centered on the creator.
 settings['face']=r.module('face').load(asset_root,base) if asset_root and base else []
 settings['accent']=accent
 settings['palette']=colors
 settings['comparisonLabel']=design.get('comparison_label','')
 foreground=None
 if design.get('foreground'):
  fg=design['foreground'];foreground=(asset_root/fg['path']).resolve();metadata=(asset_root/fg['metadata']).resolve()
  if not foreground.is_relative_to(Path(asset_root).resolve()) or not metadata.is_relative_to(Path(asset_root).resolve()):raise ValueError('Foreground assets must stay inside this job.')
  evidence=json.loads(metadata.read_text(encoding='utf-8'))
  if evidence['source_sha256']!=r.sha(Path(base)) or evidence['foreground_sha256']!=r.sha(foreground):raise ValueError('Foreground RGB/matte metadata is not bound to this exact source and cutout.')
  probe=r.module('check-export-media').probe
  source_w,source_h,source_fps,_=probe(Path(base));fg_w,fg_h,fg_fps,fg_stream=probe(foreground)
  if (source_w,source_h,source_fps)!=(fg_w,fg_h,fg_fps) or (evidence['width'],evidence['height'],Fraction(evidence['fps']))!=(source_w,source_h,source_fps):raise ValueError('Foreground must retain the locked source geometry and exact cadence, including for native output.')
  tags={str(k).lower():v for k,v in fg_stream.get('tags',{}).items()}
  if 'a' not in fg_stream.get('pix_fmt','') and str(tags.get('alpha_mode','0'))!='1':raise ValueError('Foreground has no declared alpha channel.')
  if float(evidence['duration'])<duration-.04:raise ValueError('Foreground does not cover the composition.')
  actual_duration,_=r.module('workflow').duration(foreground)
  if actual_duration<duration-.04:raise ValueError('The actual foreground stream does not cover the composition.')
 if any(v['component'] in r.module('effects').MATTE_COMPONENTS for v in settings['effects']) and not foreground:raise ValueError('This depth effect requires a source-matched full-subject foreground and metadata; no synthetic mask is generated.')
 settings['hasForeground']=bool(foreground)
 if any(v['component']=='rear-type' for v in settings['effects']) and not contour and not foreground:raise ValueError('Behind-subject type requires an exact source-matched contour or matte; no fake cutout is generated.')
 prepared=dict(config,design=dict(design,effects=settings['effects']))
 settings['advancedAssets']=r.module('effect-assets').prepare(prepared,output,Path(base),asset_root,font_root,duration,fps,r.stage_asset)
 has_three=any(v['component'] in r.module('effect-assets').THREE for v in settings['effects'])
 if has_three:shutil.copy2(runtime('three-scenes.js'),output/'three-scenes.js')
 if config.get('demo'):
  settings['captionWords']=[]
 settings['phrases']=design.get('phrases',[[.45,2.65,'Start with your footage.'],[3.15,5.75,'Keep the story clear.'],[6.2,9.2,'Make it feel like you.']]) if config.get('demo') else []
 css=font_css+f'''
 :root{{--paper:{paper};--ink:{ink};--on-footage:{on_footage}}}
 *{{box-sizing:border-box}}html,body{{margin:0;width:{width}px;height:{height}px;background:transparent}}#recipe-root{{position:relative;width:{width}px;height:{height}px;overflow:hidden}}.backdrop{{position:absolute;inset:0;background:{paper}}}
 .look-overlay{{position:absolute;inset:0;pointer-events:none}}
 .media{{position:absolute;left:0;top:0;width:{720*scale}px;height:{1280*scale}px;object-fit:cover;transform-origin:0 0;z-index:2}}.plane{{position:absolute;left:0;top:0;width:{logical_w}px;height:{logical_h}px;transform:scale({scale});transform-origin:0 0;z-index:100;font-family:var(--body-font);color:{ink}}}
 .headline{{position:absolute;left:48px;top:132px;width:624px;font:var(--display-weight) 74px/1.025 var(--display-font);letter-spacing:-.03em;transform-origin:50% 50%}}.eyebrow{{position:absolute;left:50px;top:92px;font:500 15px/1 var(--body-font);letter-spacing:2.3px}}.rule{{position:absolute;left:50px;top:111px;width:40px;height:2px;background:{ink};transform-origin:left}}
 .caption{{position:absolute;left:48px;top:820px;width:624px;text-align:center;font:var(--captions-weight) 45px/1.13 var(--captions-font);letter-spacing:-.03em;color:white;text-shadow:0 2px 5px #0008,0 0 1px #000;paint-order:stroke fill;-webkit-text-stroke:.6px #0005}}
 .caption span{{display:inline-block;white-space:pre}}.underline{{display:block;width:230px;height:12px;margin:10px auto 0;transform-origin:left}}.underline path{{fill:none;stroke:currentColor;stroke-width:3;stroke-linecap:round}}
 .lower-third{{position:absolute;left:48px;top:1010px;padding:2px 0;color:white;text-shadow:0 2px 5px #0007}}.lower-third strong{{font:700 26px var(--display-font);letter-spacing:-.03em}}.lower-third p{{margin:6px 0 0;font-size:16px}}
 .frame{{position:absolute;left:0;top:0;width:720px;height:1280px;transform-origin:0 0;border:2px solid #fff;border-radius:12px}}.frame::after{{content:"";position:absolute;inset:0;border-radius:10px;border:1px solid #10182020}}.media-caption{{position:absolute;left:48px;top:930px;font:700 43px/1.1 var(--display-font);letter-spacing:-.03em;width:624px;text-align:center;color:white;text-shadow:0 2px 6px #0007}}
 .footnote{{position:absolute;left:48px;bottom:28px;font:500 12px var(--body-font);letter-spacing:1.5px;color:{ink};opacity:.65}}
 .editor{{position:absolute;left:48px;top:115px;width:624px;height:630px;background:linear-gradient(#fafaf8,#fafaf8) 0 0/100% 150px no-repeat,linear-gradient(#fafaf8,#fafaf8) 0 420px/100% 210px no-repeat,linear-gradient(#fafaf8,#fafaf8) 0 150px/24px 270px no-repeat,linear-gradient(#fafaf8,#fafaf8) 600px 150px/24px 270px no-repeat;border:1px solid #d8d9d6;border-radius:12px;transform-origin:50% 50%}}.editor-top{{height:60px;padding:22px 24px;border-bottom:1px solid #e0e0dc;display:flex;justify-content:space-between;font-size:13px;letter-spacing:1.3px}}.editor-heading{{padding:22px 24px;font:700 34px/1.1 var(--display-font);letter-spacing:-.03em}}.toolbar{{position:absolute;left:24px;right:24px;bottom:170px;display:flex;justify-content:space-between;font:500 12px var(--body-font);letter-spacing:1px}}.timeline{{position:absolute;left:24px;right:24px;bottom:25px;height:125px;overflow:hidden}}.track{{position:absolute;left:0;width:100%;height:31px;display:flex;gap:5px}}.track div{{height:100%;border-radius:4px;background:#c5cec8}}.track:nth-child(2){{top:42px}}.track:nth-child(3){{top:84px}}.track:nth-child(2) div{{background:#ded8c8}}.track:nth-child(3) div{{background:#ced3d9}}.track label{{font-size:10px;padding:9px 10px;letter-spacing:1px;color:#283135}}.playhead{{position:absolute;left:110px;top:0;width:2px;height:125px;background:#252d32}}.playhead::before{{content:"";position:absolute;left:-4px;width:10px;height:9px;background:#252d32}}.cursor{{position:absolute;left:340px;top:560px;width:26px;height:32px;filter:drop-shadow(0 2px 2px #0003)}}
 .tutorial-copy{{position:absolute;left:48px;top:795px;width:370px;font:700 68px/1.03 var(--display-font);letter-spacing:-.03em;color:white}}.tutorial-copy .muted{{color:#aab4bd}}.stage-number{{font-size:15px;letter-spacing:2px;display:block;margin-bottom:25px;font-weight:400}}.subline{{font:400 21px/1.4 var(--body-font);letter-spacing:0;max-width:360px;margin-top:20px}}
 .divider{{position:absolute;left:360px;top:0;width:2px;height:1280px;background:white;box-shadow:0 0 0 1px #0001}}.handle{{position:absolute;left:-21px;top:850px;width:44px;height:44px;background:white;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#252d32;font-size:20px;box-shadow:0 3px 12px #0002}}.compare-label{{position:absolute;top:155px;padding:9px 13px;background:#fafaf8ee;color:#252d32;border-radius:3px;font:500 15px var(--body-font);letter-spacing:1px}}
 .diagram{{position:absolute;left:48px;top:690px;width:624px}}.step{{position:relative;display:flex;align-items:center;gap:23px;height:115px;transform-origin:30px 40px}}.step strong{{font:700 47px var(--display-font);letter-spacing:-.03em}}.step p{{margin:5px 0 0;font-size:16px;color:#626b70}}.badge{{width:60px;height:60px;border:1px solid #b4b9b9;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:22px;background:{paper};position:relative;z-index:2}}.connector{{position:absolute;left:29px;top:48px;width:2px;height:225px;background:#8a9991;transform-origin:top}}.packet{{position:absolute;left:21px;top:45px;width:18px;height:18px;border-radius:4px;background:{ink}}}
 .product-title{{position:absolute;left:48px;top:150px;width:624px;font:700 72px/1.02 var(--display-font);letter-spacing:-.03em;color:white}}.product-label{{position:absolute;top:940px;left:48px;width:624px;text-align:center;color:white;font:500 19px var(--body-font);letter-spacing:.2px}}.product-button{{display:inline-flex;align-items:center;justify-content:center;gap:26px;margin-top:27px;padding:15px 25px;border:1px solid #ffffff70;border-radius:40px;font-size:17px}}.product-button svg{{width:18px;height:18px}}
 .folder-list{{position:absolute;left:48px;top:420px;width:335px}}.folder{{height:100px;display:flex;gap:18px;align-items:center;border-bottom:1px solid #b6bdb9;font:500 28px var(--body-font);letter-spacing:-.03em}}.folder svg{{width:31px;height:28px;flex:none}}.folder.focus{{font-weight:700}}.folder-child{{font-size:15px;position:absolute;left:48px;top:925px;color:#626b70}}.folder-child span{{display:block;margin-top:11px}}.selection{{position:absolute;left:34px;top:620px;width:363px;height:100px;background:#cbd5ce88;border-radius:8px}}
 .hero-word{{position:absolute;left:48px;top:130px;width:624px;font:700 122px/.96 var(--display-font);letter-spacing:-.03em;transform-origin:50% 50%}}.hero-word em{{font-style:normal;color:{accent}}}.small-claim{{position:absolute;left:48px;top:450px;width:624px;font:400 22px var(--body-font);letter-spacing:-.03em}}
 .yt-headline{{position:absolute;left:60px;top:125px;width:740px;font:700 91px/1 var(--display-font);letter-spacing:-.03em}}.yt-eyebrow{{position:absolute;left:63px;top:80px;font-size:15px;letter-spacing:2px}}.yt-steps{{position:absolute;left:63px;top:545px;display:flex;gap:44px}}.yt-step{{font-size:20px;border-top:1px solid #bfc6c1;width:190px;padding-top:20px}}.yt-step span{{display:block;margin-bottom:12px;font-size:13px;color:#68746e;letter-spacing:1px}}
 '''
 elements=[];track=0
 def clip(tag,ident,content='',cls='',attrs='',start=0,end=duration):
  nonlocal track
  if window:
   cs,ce=max(start,ws),min(end,we)
   if ce<=cs:return
   if 'data-media-start="' in attrs:
    attrs=re.sub(r'data-media-start="([\d.]+)"',lambda m:f'data-media-start="{float(m[1])+cs-start:.6f}"',attrs)
   start,end=cs-ws,ce-ws
  track+=1;elements.append(f'<{tag} id="{ident}" class="clip {cls}" data-start="{start:.9f}" data-duration="{end-start:.9f}" data-track-index="{track}" {attrs}>{content}</{tag}>')
 clip('div','motion-bg',cls='backdrop')
 media_ids={'broll':['base','media-a','media-b','media-c'],'tutorial':['base','preview'],'comparison':['base','compare'],'product':['preview']}.get(layout,['base'])
 if any(v['component']=='before-after-slider' for v in settings['effects']) and 'compare' not in media_ids:media_ids.append('compare')
 needs_subject=any(v['component']=='depth' and v.get('inputs',{}).get('subject','sharp')!='none' or v['component']=='scene' and any(pc.get('layer')=='behind' for pc in v.get('inputs',{}).get('pieces',[])) for v in settings['effects'])
 if needs_subject and not foreground:raise ValueError('Graphics behind the person and depth moments need the cutout: run python3 scripts/matte.py <job> first (or use subject "none" on a faceless video).')
 if any(v['component'] in r.module('effects').MATTE_COMPONENTS or (v['component']=='rear-type' and foreground) for v in settings['effects']) or needs_subject:media_ids.append('subject')
 if any(v['component']=='subject-copies' for v in settings['effects']):media_ids+=['subject-a','subject-b']
 if any(v['component'] in {'media-grid'} for v in settings['effects']):media_ids+=['media-a','media-b','media-c']
 if any(v['component']=='cutout-broll' for v in settings['effects']):media_ids.append('media-a')
 if any(v['component']=='shot-transition' for v in settings['effects']):media_ids.append('transition-next')
 if not config.get('demo'):
  if any(v['component']=='shot-transition' for v in settings['effects']) and 'transition-next' not in design.get('media',{}):raise ValueError('Bind the actual next shot in design.media.transition-next; the working transition never invents a new production shot.')
  if any(v['component']=='cutout-broll' for v in settings['effects']) and 'media-a' not in design.get('media',{}):raise ValueError('Bind supplied supporting media in design.media.media-a.')
 media_ids=list(dict.fromkeys(media_ids+list(design.get('media',{}))))
 if any(not re.fullmatch(r'[a-z][a-z0-9-]{0,50}',name) for name in media_ids):raise ValueError('Invalid media slot name.')
 for ident in media_ids:
  binding=design.get('media',{}).get(ident);source=foreground if ident.startswith('subject') else Path(base);start=0;end=duration;offset=0;tag='video'
  if binding:
   source=(asset_root/binding['path']).resolve()
   if not source.is_relative_to(Path(asset_root).resolve()) or not source.is_file():raise ValueError('Declared media must exist inside this job.')
   start=float(binding.get('start',0));end=float(binding.get('end',duration));offset=float(binding.get('source_start',0))
   if not 0<=start<end<=duration or offset<0:raise ValueError('Invalid media interval.')
   if source.suffix.lower() in {'.png','.jpg','.jpeg','.webp'}:
    tag='img'
    if offset:raise ValueError('A still image has no playback offset.')
   else:
    length,_=r.module('workflow').duration(source)
    if length-offset<end-start-.08:raise ValueError('Declared media is too short. Shorten its visible interval or choose a longer clip.')
  filt='filter:grayscale(1);' if ident=='compare' else 'z-index:120;' if ident.startswith('subject') else ''
  # The pinned engine deduplicates identical source/start/duration discovery.
  # Distinct local URLs retain independently seeked live instances of one clip.
  alias='media/'+ident+'-'+r.sha(source)[:16]+source.suffix.lower()
  target=output/alias
  if not target.exists() or r.sha(target)!=r.sha(source):shutil.copy2(source,target)
  playback=f'data-media-start="{offset}" muted playsinline preload="auto"' if tag=='video' else ''
  clip(tag,ident,cls='media',attrs=f'src="{alias}" {playback} style="opacity:{1 if ident=="base" else 0};{filt}"',start=start,end=end)
 for key,url in settings['advancedAssets'].get('urls',{}).items():
  clip('img','asset-'+key,cls='media',attrs=f'src="{url}" style="opacity:0"')
 if any(v['component']=='freeze-annotations' for v in settings['effects']):clip('img','held-frame',cls='media',attrs=f'src="{settings["advancedAssets"]["urls"]["photo"]}" style="opacity:0"')
 if not config.get('silent') and not window:clip('audio','voice',attrs=f'src="{media}"')
 for i,cue in enumerate([] if window else r.module('craft').sounds(design,words or [],fps,duration,asset_root,r.module('workflow').duration,r.stage_asset,output,source_duration=r.module('workflow').duration(Path(base))[0])):
  clip('audio','action-sound-'+str(i),attrs=f'src="{cue["url"]}" data-media-start="{cue["source_start"]}" data-volume="{cue["volume"]}"',start=cue['start'],end=cue['start']+cue['duration'])
 steps=settings['labels'];step_copy=['Bring the real material.','Keep what moves the story.','Finish in your own voice.']
 diagram=''.join(f'<div id="step-{i}" class="step"><div class="badge">0{i+1}</div><div><strong>{html.escape(s)}</strong><p>{step_copy[i]}</p></div></div>' for i,s in enumerate(steps[:3]))
 folder_svg='<svg viewBox="0 0 32 28" fill="none"><path d="M2 6V24Q2 26 4 26H28Q30 26 30 24V9Q30 7 28 7H14L11 3H4Q2 3 2 6Z" stroke="currentColor" stroke-width="1.6"/></svg>'
 folders=''.join(f'<div id="folder-{i}" class="folder">{folder_svg}<span>{s}</span></div>' for i,s in enumerate(['Raw','Projects','Signature Style','Templates','Setup']))
 drawing=f'''<svg width="0" height="0" style="position:absolute"><defs><clipPath id="subject-hole"><path id="subject-hole-path" fill-rule="evenodd" clip-rule="evenodd" d="M0 0H720V1280H0Z"/></clipPath></defs></svg>
 <div id="eyebrow" class="eyebrow">{label}</div><div id="rule" class="rule"></div>
 <div id="rear-title" style="position:absolute;inset:0"><div id="headline" class="headline">{title}</div></div>
 <div id="caption" class="caption"></div>
 <div id="lower-third" class="lower-third"><strong>{html.escape(settings['creatorName'])}</strong><p>Your story. Your style.</p></div>
 <div id="frame-a" class="frame"></div><div id="frame-b" class="frame"></div><div id="frame-c" class="frame"></div><div id="frame-preview" class="frame"></div>
 <div id="media-caption" class="media-caption">Show the detail. Keep the story.</div>
 <div id="editor" class="editor"><div class="editor-top"><span>YOUR WORKSPACE</span><span>01 / EDIT</span></div><div class="editor-heading">Make the next step easier.</div><div class="toolbar"><span>THE EDIT</span><span>00:00 — 00:10</span></div><div class="timeline"><div id="video-track" class="track"><div style="width:42%"><label>VIDEO</label></div><div id="moving-clip" style="width:52%;margin-left:26px"></div></div><div id="caption-track" class="track"><div style="width:32%"><label>CAPTIONS</label></div><div style="width:24%"></div><div style="width:35%"></div></div><div id="sound-track" class="track"><div style="width:18%"><label>SOUND</label></div><div style="width:18%"></div><div style="width:18%"></div><div style="width:18%"></div></div><div id="playhead" class="playhead"></div></div></div>
 <svg id="cursor" class="cursor" viewBox="0 0 26 32"><path d="M2 2L23 19L13 20L9 29Z" fill="white" stroke="#273036" stroke-width="1.5"/></svg>
 <div id="tutorial-copy" class="tutorial-copy"><span class="stage-number">A SMALLER NEXT STEP</span>Cut.<div class="muted">Caption.</div>Create.<p class="subline">One clear decision at a time.</p></div>
 <div id="divider" class="divider"><div class="handle">↔</div></div><div id="before-label" class="compare-label" style="left:48px">ORIGINAL</div><div id="after-label" class="compare-label" style="right:48px">TREATMENT</div>
 <div id="diagram" class="diagram"><div id="connector" class="connector"></div><div id="packet" class="packet"></div>{diagram}</div>
 <div id="product-title" class="product-title">{title}</div><div id="product-label" class="product-label">A simple idea, ready to share.<div><span id="product-button" class="product-button">Make it yours <svg viewBox="0 0 20 20" fill="none"><path d="M3 10H17M11 4L17 10L11 16" stroke="currentColor" stroke-width="1.4"/></svg></span></div></div>
 <div id="selection" class="selection"></div><div id="folders" class="folder-list">{folders}</div><div id="folder-child" class="folder-child">Your footage. Your files.<span>One place to pick up again.</span></div>
 <div id="hero-plane" style="position:absolute;inset:0"><div id="hero-word" class="hero-word">Make it<div><em>move.</em></div></div></div><div id="small-claim" class="small-claim">Then give the thought room to breathe.</div>
 <div id="yt-eyebrow" class="yt-eyebrow">CREATE WITH INTENTION</div><div id="yt-headline" class="yt-headline">{title}</div><div id="yt-steps" class="yt-steps">{''.join(f'<div id="yt-step-{i}" class="yt-step"><span>0{i+1}</span>{html.escape(s)}</div>' for i,s in enumerate(steps[:3]))}</div>
 <div id="footnote" class="footnote"></div>'''
 if layout in {'effects','source'}:
  # Keep only the definitions and canonical caption rail visible. The unused
  # broad-template elements retain IDs for the shared sampler, but are static
  # hidden content, never participating in this effect construction's layout.
  drawing=drawing.replace('<div id="caption" class="caption"></div>','')
  drawing=drawing.replace('</svg>','</svg><div style="display:none">',1)+'</div><div id="caption" class="caption"></div>'
 if layout=='source':
  drawing='<svg width="0" height="0" style="position:absolute"><defs><clipPath id="subject-hole"><path id="subject-hole-path" fill-rule="evenodd" clip-rule="evenodd" d="M0 0H720V1280H0Z"/></clipPath></defs></svg>'
 # Canonical words stay above the source-matched foreground and selected graphics.
 # Graphic planes may intentionally sit behind the person; captions do not.
 drawing=drawing.replace('<div id="caption" class="caption"></div>','')
 # The grouping plane includes intentionally departing non-text frames. Leaf
 # text still has measured boxes and is checked/inspected at encoded holds.
 depth_occlusion=' data-layout-allow-occlusion="true"' if foreground else ''
 if look['vignette']:
  rgb=','.join(str(int(look['vignette_color'][i:i+2],16)) for i in (1,3,5))
  clip('div','look-vignette',cls='look-overlay',attrs=f'style="z-index:3;background:radial-gradient(ellipse 75% 65% at 50% 42%,rgba({rgb},0) 55%,rgba({rgb},{look["vignette"]}) 100%)"')
 if look['letterbox']:
  bar=f'{look["letterbox"]*100:.2f}%'
  clip('div','look-bars',cls='look-overlay',attrs=f'style="z-index:150;background:linear-gradient(#000,#000) top/100% {bar} no-repeat,linear-gradient(#000,#000) bottom/100% {bar} no-repeat"')
 defs='<svg width="0" height="0" style="position:absolute"><defs>'+look['grade_svg']+'<filter id="look-boil" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence id="look-boil-noise" type="fractalNoise" baseFrequency=".05" numOctaves="2" seed="1" result="t"/><feDisplacementMap in="SourceGraphic" in2="t" scale="4" xChannelSelector="R" yChannelSelector="G"/></filter><filter id="look-crumple" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".012" numOctaves="5" seed="11" result="n"/><feDiffuseLighting in="n" surfaceScale="3.2" lighting-color="#fff"><feDistantLight azimuth="235" elevation="52"/></feDiffuseLighting><feColorMatrix type="matrix" values=".95 0 0 0 .05  0 .92 0 0 .05  0 0 .86 0 .05  0 0 0 1 0"/></filter></defs></svg>'
 clip('div','motion-plane',defs+drawing,'plane','data-layout-allow-overflow="true"'+depth_occlusion)
 if foreground:clip('div','front-plane','','plane','data-layout-allow-overflow="true" style="z-index:140"')
 clip('div','caption-plane','<div id="caption" class="caption"></div>','plane','style="z-index:200"')
 if window:settings['duration']=span;settings['timeOffset']=ws
 settings_text=json.dumps(settings,separators=(',',':')).replace('</','<'+chr(92)+'/')
 code=runtime('template-player.js').read_text(encoding='utf-8')
 three_script='<script src="three-scenes.js"></script>' if has_three else ''
 markup=f'<!doctype html><html><head><meta charset="utf-8"><title>Creator composition</title><script src="gsap.min.js"></script><script src="motion.js"></script><script src="components.js"></script><script src="craft.js"></script><script src="effect-components.js"></script>{three_script}<script src="advanced-components.js"></script><style>{css}</style></head><body><div id="recipe-root" data-composition-id="recipe" data-start="0" data-width="{width}" data-height="{height}" data-duration="{span:.9f}">'+''.join(elements)+f'</div><script>const RECIPE={settings_text};\n{code}</script></body></html>'
 (output/'index.html').write_text(markup, encoding='utf-8')
 (output/'build.json').write_text(json.dumps({'engine':'motion-language','layout':layout,'width':width,'height':height,'fps':str(fps),'duration':duration,'silent':bool(config.get('silent')),'source_sha256':r.sha(Path(base)),'config_sha256':hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest(),'builder_sha256':r.sha(Path(__file__)),'runtime_sha256':r.sha(runtime('components.js'))},indent=2)+'\n', encoding='utf-8')
 return output
