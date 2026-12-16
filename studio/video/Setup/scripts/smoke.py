#!/usr/bin/env python3
"""Exercise a tiny local composition without personal footage or external assets."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
HF=_platform_tools.hf_command();comp=ROOT/'.setup/smoke';receipt=ROOT/'.setup/smoke-pass.json'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify():
 r=json.loads(receipt.read_text(encoding='utf-8'))
 if r['engine_sha256']!=digest(ROOT/'node_modules/hyperframes/package.json') or r['runtime_sha256']!=digest(ROOT/'runtime/gsap.min.js') or r.get('motion_language_sha256')!=digest(ROOT/'workflows/motion-language/motion.js'):raise ValueError('Setup runtime changed; rerun smoke check.')
 artifact=comp/'render.mp4'
 if r['artifact_sha256']!=digest(artifact):raise ValueError('Smoke artifact changed or missing.')
 streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(artifact)],text=True))['streams'];v=next(s for s in streams if s['codec_type']=='video')
 if (v['width'],v['height'],v['r_frame_rate'])!=(720,1280,'30/1'):raise ValueError('Smoke render contract mismatch.')
 if not any(x['codec_type']=='audio' for x in streams):raise ValueError('Setup test has no sound track.')
 pcm=subprocess.check_output(['ffmpeg','-v','error','-i',str(artifact),'-vn','-ac','1','-ar','48000','-f','f32le','-'])
 import array
 samples=array.array('f');samples.frombytes(pcm)
 if not samples or max(abs(x) for x in samples)<.00001:raise ValueError('Setup test sound is silent.')
 print('Tiny local render smoke check PASS (technical check, not creative/listening approval).')
def main():
 p=argparse.ArgumentParser();p.add_argument('--verify',action='store_true');a=p.parse_args()
 if a.verify:verify();return
 receipt.unlink(missing_ok=True)
 comp.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/'runtime/gsap.min.js',comp/'gsap.min.js');shutil.copy2(ROOT/'workflows/motion-language/motion.js',comp/'motion.js')
 shutil.copy2(ROOT/'assets/fonts/Inter-Bold.otf',comp/'Inter-Bold.otf')
 (comp/'index.html').write_text('''<!doctype html><html><head><meta charset="utf-8"><title>Setup test</title><script src="gsap.min.js"></script><script src="motion.js"></script><style>html,body{margin:0}#setup-main{width:360px;height:640px;position:relative;overflow:hidden}.canvas{position:absolute;inset:0;background:#f7f5f0}.label{position:absolute;left:30px;top:260px;width:300px;color:#222;font:700 36px Inter;line-height:1.1}.bar{position:absolute;left:30px;top:365px;width:300px;height:4px;background:#222;transform-origin:left}@font-face{font-family:Inter;src:url(Inter-Bold.otf);font-weight:700}#setup-main{width:720px;height:1280px}.label{left:60px;top:520px;width:600px;font-size:72px}.bar{left:60px;top:730px;width:600px;height:8px}</style></head><body><div id="setup-main" data-composition-id="setup" data-start="0" data-width="720" data-height="1280" data-duration="1"><div id="setup-canvas" class="canvas clip" data-start="0" data-duration="1" data-track-index="0"></div><div id="setup-title" class="label clip" data-start="0" data-duration="1" data-track-index="1">Your editing motion is ready.</div><div id="setup-bar" class="bar clip" data-start="0" data-duration="1" data-track-index="2"></div></div><script>(function(){window.__timelines=window.__timelines||{};var tl=gsap.timeline({paused:true});tl.fromTo("#setup-bar",{scaleX:0},{scaleX:1,duration:.4,ease:"power2.out"},.1);var path=MotionLanguage.track([{frame:0,values:{y:24}},{frame:7,values:{y:-3}},{frame:12,values:{y:0}},{frame:30,values:{y:0}}],30);var clock={f:0};tl.to(clock,{f:30,duration:1,ease:"none",onUpdate:function(){document.getElementById("setup-title").style.transform="translateY("+path.atFrame(clock.f).y+"px)";}},0);window.__timelines["setup"]=tl;})();</script></body></html>''', encoding='utf-8')
 env=os.environ.copy();env['HYPERFRAMES_SKIP_SKILLS']='1'
 subprocess.run(_platform_tools.script_command('check-gotchas.py',comp),check=True,env=env)
 for cmd in ['lint','validate','inspect']:subprocess.run([*HF,cmd,str(comp)],check=True,env=env)
 subprocess.run([*HF,'render',str(comp),'--output',str(comp/'render.mp4'),'--fps','30','--quality','standard','--workers','1'],check=True,env=env)
 # Attach actual bundled SFX without re-encoding the rendered picture.
 mixed=comp/'with-sound.mp4'
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(comp/'render.mp4'),'-i',str(ROOT/'media/sfx/click-soft.mp3'),'-i',str(ROOT/'media/sfx/whoosh-short.mp3'),'-filter_complex','[1:a]atrim=0:0.18,volume=0.25[a];[2:a]atrim=0:0.5,volume=0.15,adelay=450:all=1[b];[a][b]amix=inputs=2:duration=longest:normalize=0,apad,atrim=0:1[s]','-map','0:v:0','-map','[s]','-c:v','copy','-c:a','aac',str(mixed)],check=True)
 mixed.replace(comp/'render.mp4')
 receipt.write_text(json.dumps({'motion_language_sha256':digest(ROOT/'workflows/motion-language/motion.js'),'engine_sha256':digest(ROOT/'node_modules/hyperframes/package.json'),'runtime_sha256':digest(ROOT/'runtime/gsap.min.js'),'artifact_sha256':digest(comp/'render.mp4')},indent=2)+'\n', encoding='utf-8');verify()
if __name__=='__main__':
 try:main()
 except subprocess.CalledProcessError as error:
  print('Render smoke check failed; this workspace is not ready.',file=sys.stderr)
  print('If the output reports listen EPERM, bootstrap_check_in, or MachPortRendezvous Permission denied, retry the project Python with scripts/smoke.py with the host permission needed for a local server and headless Chrome, then run python scripts/setup.py --check. Existing downloads are retained.',file=sys.stderr)
  sys.exit(error.returncode or 1)
