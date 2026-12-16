"""Portable synthetic checks for shared action/audio contacts and decoded cadence."""
import importlib.util,json,subprocess,tempfile,unittest,wave,struct,array
from pathlib import Path
from fractions import Fraction
from unittest.mock import patch
SETUP=Path(__file__).resolve().parents[1]
def load(name,file):
 s=importlib.util.spec_from_file_location(name,SETUP/'scripts'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
B=load('video_builder','video-build.py');C=load('action_craft','craft.py')

class ContactTests(unittest.TestCase):
 def test_one_contact_moves_picture_phase_and_trimmed_sound(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);sound=root/'cue.wav'
   with wave.open(str(sound),'wb') as w:
    w.setparams((1,2,48000,0,'NONE','not compressed'))
    w.writeframes(bytes(19200*2)+b''.join(struct.pack('<h',int(12000*(1-i/4800))) for i in range(4800)))
   for frame in [15,21]:
    design={'actions':[{'id':'drop','contact_frame':frame,'approach_frames':6,'settle_frames':3}],
            'sounds':[{'path':'cue.wav','action_id':'drop','duration':.08,'action':'Synthetic landing contact'}]}
    manifest=C.action_manifest(design,'30')
    event={'start':0,'end':2,'inputs':{'phase_actions':[{'action':'drop','phase':1}]}}
    visual=C.timed_inputs([event],[],30,manifest)[0]['clock_anchors'][0]['at']
    cue=C.sounds(design,[],30,2,root,lambda p:(.5,1),lambda p,o:str(p),root)[0]
    raw=array.array('f');raw.frombytes(subprocess.check_output(['ffmpeg','-v','error','-ss',str(cue['source_start']),'-i',str(sound),'-ac','1','-ar','48000','-t',str(cue['duration']),'-f','f32le','-']))
    bins=list(range(0,len(raw),240));peak=max(bins,key=lambda n:sum(x*x for x in raw[n:n+240]))
    self.assertLess(abs(cue['start']+(peak+120)/48000-visual),.006)
    runtime=SETUP/'workflows/motion-language/motion.js'
    js="const fs=require('fs'),vm=require('vm'),c=vm.createContext({});vm.runInContext(fs.readFileSync(process.argv[1],'utf8'),c);const a=c.MotionLanguage.actions(JSON.parse(fs.readFileSync(0,'utf8')));console.log(a.at('drop'));"
    clock=float(subprocess.check_output(['node','-e',js,str(runtime)],input=json.dumps(manifest).encode()))
    self.assertEqual(clock,visual)
 def test_unknown_and_duplicate_actions_rejected(self):
  with self.assertRaises(ValueError):C.action_manifest({'actions':[{'id':'x','contact_frame':1}]*2},30)
  with self.assertRaises(ValueError):C.action_contact({'events':[]},'missing')

class FrameClockTests(unittest.TestCase):
 def test_graded_native_assembler_preserves_every_picture(self):
  # Execute the actual assembly graph on small RGB MP4 + millisecond-clock MKV.
  with tempfile.TemporaryDirectory() as tmp:
   j=Path(tmp);n=60;w,h=32,48
   for fps in ['30/1','60000/1001']:
    src=j/'base.mp4';mask=j/'mask.mkv';out=j/'result.mp4'
    rgb=b''.join(bytes([20+i*3])*w*h*3 for i in range(n))
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',fps,'-i','-','-c:v','libx264','-crf','0','-pix_fmt','yuv420p',str(src)],input=rgb,check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'color=white:s={w}x{h}:r={fps}','-frames:v',str(n),'-c:v','ffv1',str(mask)],check=True)
    voice=j/'voice.wav'
    with wave.open(str(voice),'wb') as wav:wav.setparams((2,2,48000,0,'NONE','not compressed'));wav.writeframes(bytes(round(n/float(Fraction(fps))*48000)*4))
    c={'width':w,'height':h,'fps':fps}
    info=({'width':w,'height':h,'r_frame_rate':fps,'avg_frame_rate':fps,'nb_read_frames':str(n)},n/float(Fraction(fps)))
    with patch.object(B,'contract',return_value=c),patch.object(B,'video_info',return_value=info),patch.object(B,'verify'):
     step=B.assembly_step(j,{'base':'base.mp4','grade':{'mask':'mask.mkv','room_filter':'null','subject_filter':'null'},'output':'result.mp4','audio':'voice.wav','crf':0})
    cmd=step['command'];fc=cmd[cmd.index('-filter_complex')+1]
    # Raw output avoids judging a lossy encoder rather than framesync.
    run=cmd[:cmd.index('-filter_complex')]+['-filter_complex',fc,'-map','[output]','-frames:v',str(n),'-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','-']
    actual=subprocess.check_output(run)
    expected=subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-pix_fmt','yuv420p','-f','rawvideo','-'])
    self.assertEqual(actual,expected,'Every decoded picture must advance at its source index')
    self.assertEqual(cmd[cmd.index('-enc_time_base')+1],str(1/Fraction(fps)))
    subprocess.run([str(out) if x=='{output}' else x for x in cmd],check=True)
    encoded=subprocess.check_output(['ffmpeg','-v','error','-i',str(out),'-pix_fmt','yuv420p','-f','rawvideo','-'])
    self.assertEqual(encoded,expected)
    metadata=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=avg_frame_rate,nb_frames','-of','json',str(out)]))['streams'][0]
    self.assertEqual(Fraction(metadata['avg_frame_rate']),Fraction(fps))
    self.assertEqual(int(metadata['nb_frames']),n)
if __name__=='__main__':unittest.main()
