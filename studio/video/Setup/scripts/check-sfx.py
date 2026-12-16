#!/usr/bin/env python3
"""Verify the installed HyperFrames local sound library; never bundle private media."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse,hashlib,json,subprocess,sys
from pathlib import Path

def check(library):
 library=library.expanduser().resolve()
 manifest=library/'manifest.json';credits=library/'CREDITS.md'
 if not manifest.is_file() or not credits.is_file():raise ValueError('Install the complete HyperFrames audio assets, including manifest and credits.')
 entries=json.loads(manifest.read_text(encoding='utf-8'))
 if not isinstance(entries,dict) or not entries:raise ValueError('No indexed sounds found; inspect the installed audio library format.')
 sounds=[]
 for name,item in entries.items():
  if not isinstance(item,dict) or not item.get('file'):raise ValueError('Unrecognized sound entry: '+name)
  file=(library/item['file']).resolve()
  if not file.is_relative_to(library) or not file.is_file():raise ValueError('Missing or invalid bundled sound: '+name)
  result=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(file)],text=True))
  if not any(s.get('codec_type')=='audio' for s in result['streams']):raise ValueError('Not an audio file: '+name)
  duration=float(result['format']['duration'])
  if duration<=0:raise ValueError('Empty sound: '+name)
  subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(file),'-f','null','-'],capture_output=True,check=True)
  sounds.append({'name':name,'file':item['file'],'duration':duration,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
 return {'status':'available-and-decodable','library':str(library),'count':len(sounds),'sounds':sounds,'credits':str(credits),'listening_review':'not established by this file check'}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--library',required=True,type=Path);p.add_argument('--report',type=Path)
 a=p.parse_args();report=check(a.library)
 if a.report:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,indent=2)+'\n', encoding='utf-8')
 print('SFX CHECK PASS: '+str(report['count'])+' installed sounds decode correctly; credits retained. Include actual cues in the playable setup test.')
if __name__=='__main__':
 try:main()
 except (ValueError,KeyError,OSError,subprocess.CalledProcessError) as e:print('SFX CHECK FAIL: '+str(e),file=sys.stderr);sys.exit(1)
