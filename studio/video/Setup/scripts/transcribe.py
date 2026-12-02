#!/usr/bin/env python3
"""Transcribe original clips once into durable raw-timeline words."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, hashlib, json, os, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
os.environ.setdefault('HF_HOME',str(ROOT/'.setup/models'))
os.environ.setdefault('TORCH_HOME',str(ROOT/'.setup/torch'))
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.setup/matplotlib'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('job');p.add_argument('--language',default='en');a=p.parse_args()
 job=(ROOT.parent/'Projects'/a.job).resolve()
 if job.parent!=ROOT.parent/'Projects':raise ValueError('Job must be a direct canonical project folder.')
 clips=sorted(x for x in (job/'raw').iterdir() if x.suffix.lower() in {'.mp4','.mov','.m4v','.mkv','.webm'})
 if not clips:raise ValueError('No source clips.')
 hashes={x.name:sha(x) for x in clips};out=job/'transcript/words.json'
 if out.exists():
  saved=json.loads(out.read_text(encoding='utf-8'))
  if saved.get('sources')!=hashes or saved.get('language')!=a.language:raise ValueError('Source or language changed. Preserve the existing transcript; explicitly resolve the new timeline before replacing it.')
  print('Reusing canonical transcript:',out);return
 import whisperx
 model=whisperx.load_model('large-v3','cpu',compute_type='int8',language=a.language)
 align,meta=whisperx.load_align_model(language_code=a.language,device='cpu')
 result={'language':a.language,'engine':'whisperx-large-v3','sources':hashes,'clips':[],'unaligned':[]}
 for clip in clips:
  print('Transcribing',clip.name,flush=True)
  audio=whisperx.load_audio(str(clip));raw=model.transcribe(audio,batch_size=8,language=a.language)
  aligned=whisperx.align(raw['segments'],align,meta,audio,'cpu',return_char_alignments=False)
  words=[]
  for seg in aligned.get('segments',[]):
   for w in seg.get('words',[]):
    if 'start' not in w or 'end' not in w:
     result['unaligned'].append({'clip':clip.name,'word':w.get('word',''),'segment_start':seg.get('start'),'segment_end':seg.get('end')});continue
    words.append({'w':w['word'].strip(),'start':float(w['start']),'end':float(w['end']),'prob':float(w.get('score',1))})
  result['clips'].append({'clip':clip.name,'duration':len(audio)/16000,'words':words})
 out.parent.mkdir(parents=True,exist_ok=True);tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(result,indent=2)+'\n', encoding='utf-8');tmp.replace(out)
 print('Saved',out)
 if result['unaligned']:print('REVIEW REQUIRED: unaligned tokens are recorded in words.json. Repair them from the actual audio before approving the cut.')
if __name__=='__main__':main()
