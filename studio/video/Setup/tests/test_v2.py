"""Synthetic regression tests; no creator files or claimed human approval."""
import importlib.util, hashlib, json, os, shutil, subprocess, tempfile, unittest
from fractions import Fraction
from pathlib import Path

SOURCE=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text())
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

class V2Test(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=Path(tempfile.mkdtemp(prefix='video-editor-v2-tests-'));cls.kit=cls.tmp/'AI Video Editor'
  shutil.copytree(SOURCE,cls.kit,ignore=shutil.ignore_patterns('node_modules','.setup','__pycache__','*.mp4','*.webm','*.mov','history'))
  cls.setup=cls.kit/'Setup'
  runtime=SOURCE/'Setup/runtime/gsap.min.js'
  if not runtime.exists():raise unittest.SkipTest('Run setup first; tests require the local animation runtime.')
  (cls.setup/'runtime').mkdir(exist_ok=True);shutil.copy2(runtime,cls.setup/'runtime/gsap.min.js')
  profile=read(cls.kit/'Signature Style/profile.json');profile.update(status='approved',approval_evidence='Synthetic fixture instruction only',name='Fixture Creator');write(cls.kit/'Signature Style/profile.json',profile)
  cls.source=cls.tmp/'synthetic-source.mp4'
  subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=c=0x708090:s=1080x1920:r=30000/1001','-f','lavfi','-i','sine=frequency=440:sample_rate=48000','-t','2.002','-c:v','libx264','-preset','ultrafast','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac',str(cls.source)],check=True)
  cls.proxy=cls.tmp/'synthetic-proxy.mp4'
  subprocess.run(['ffmpeg','-v','error','-i',str(cls.source),'-an','-vf','scale=720:1280,fps=30','-c:v','libx264','-preset','ultrafast',str(cls.proxy)],check=True)

 @classmethod
 def tearDownClass(cls):print('Synthetic evidence retained:',cls.tmp)
 def run_cli(self,script,*args,ok=True):
  result=subprocess.run(['python3',str(self.setup/'scripts'/script),*map(str,args)],cwd=self.setup,capture_output=True,text=True)
  self.assertEqual(result.returncode==0,ok,result.stdout+result.stderr);return result
 def cli(self,*args,ok=True):return self.run_cli('workflow.py',*args,ok=ok)
 def new_job(self,name):
  self.cli('new-job',name,'--source',self.source);job=self.kit/'Projects'/name
  self.cli('context',name);shutil.copy2(self.source,job/'outputs'/f'{name}.mp4')
  words=[{'text':'A','start':0,'end':.4},{'text':'clear','start':.4,'end':.8},{'text':'example','start':.8,'end':1.2}]
  write(job/'outputs'/f'{name}.transcript.json',{'words':words});write(job/'transcript/words.json',{'unaligned':[],'words':words});write(job/'transcript/cuts.json',{'segments':[{'clip':self.source.name,'start':0,'end':2.002}]})
  return job
 def full_job(self,name):
  job=self.new_job(name);self.cli('approve',name,'rough-cut','--artifact',f'outputs/{name}.mp4','--note','Synthetic fixture rough-cut approval')
  self.run_cli('recipes.py','plan',name,'--treatment','light','--recipe','comparison-list')
  self.cli('approve',name,'direction','--artifact','creative-plan.md','--note','Synthetic fixture direction agreement')
  preview=job/'outputs/review.mp4'
  subprocess.run(['ffmpeg','-v','error','-i',str(self.source),'-vf','scale=720:1280','-c:v','libx264','-preset','ultrafast','-c:a','copy',str(preview)],check=True)
  self.cli('approve',name,'opening','--artifact','outputs/review.mp4','--note','Synthetic fixture opening acceptance')
  self.run_cli('recipes.py','project-plan',name)
  self.cli('approve',name,'plan','--artifact','graphics-plan.json','--note','Synthetic fixture full-build authorization')
  return job,preview
 def test_00_splice_delivers_720p_before_native_work(self):
  name='proxy-first'
  self.cli('new-job',name,'--source',self.source)
  self.cli('context',name)
  job=self.kit/'Projects'/name
  native=job/'outputs'/f'{name}.mp4'
  preview=job/'outputs'/f'{name}.rough-preview.mp4'
  timeline=job/'outputs'/f'{name}.transcript.json'
  cuts_path=job/'transcript/cuts.json'
  cuts={'segments':[{'clip':self.source.name,'start':.11,'end':.94},
                    {'clip':self.source.name,'start':1.12,'end':1.95}]}
  write(cuts_path,cuts)
  write(job/'transcript/words.json',{'language':'en','unaligned':[],
   'clips':[{'clip':self.source.name,'words':[{'w':'First','start':.2,'end':.4},
                                            {'w':'second','start':1.3,'end':1.5}]}]})
  self.run_cli('splice.py',name,'--gain-db','-2')
  self.assertFalse(native.exists())
  self.assertEqual([word['text'] for word in read(timeline)['words']],['First','second'])
  self.run_cli('recipes.py','plan',name,'--treatment','light',ok=False)
  self.assertFalse(native.exists())
  snapped=read(cuts_path)
  write(cuts_path,cuts)
  self.cli('approve',name,'rough-cut','--artifact',f'outputs/{preview.name}','--note','Synthetic stale timeline',ok=False)
  write(cuts_path,snapped)
  self.cli('approve',name,'rough-cut','--artifact',f'outputs/{preview.name}','--note','Synthetic rough-cut agreement')
  self.assertFalse(native.exists())
  self.run_cli('splice.py',name,ok=False)
  self.run_cli('recipes.py','plan',name,'--treatment','light')
  self.cli('approve',name,'direction','--artifact','creative-plan.md','--note','Synthetic opening direction')
  self.cli('approve',name,'opening','--artifact',f'outputs/{preview.name}','--note','Synthetic incorrect artifact',ok=False)
  self.run_cli('recipes.py','build',name,'--mode','opening')
  self.assertIn('data-width="720"',(job/'opening-preview/index.html').read_text())

  def video(path):
   data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
   return next(stream for stream in data['streams'] if stream['codec_type']=='video')
  def audio(path):
   return subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a',
                                   '-c:a','pcm_s16le','-f','hash','-hash','sha256','-'])
  rate=Fraction('30000/1001')
  frames=sum(round((seg['end']-seg['start'])*rate) for seg in snapped['segments'])
  for path,width,height in ((preview,720,1280),(native,1080,1920)):
   stream=video(path)
   self.assertEqual((stream['width'],stream['height']),(width,height))
   self.assertEqual(Fraction(stream['avg_frame_rate']),rate)
   self.assertEqual(int(stream['nb_frames']),frames)
  self.assertEqual(audio(preview),audio(native))
  native_timestamp=native.stat().st_mtime_ns
  self.cli('check-stage',name,'direction')
  self.assertEqual(native.stat().st_mtime_ns,native_timestamp)

 def test_01_native_is_blocked_until_full_preview_accepted(self):
  job,preview=self.full_job('native-guard')
  self.run_cli('recipes.py','build',job.name,'--mode','review')
  self.assertIn('data-width="720"',(job/'public/index.html').read_text())
  self.assertEqual(read(job/'public/build.json')['fps'],'30000/1001')
  self.run_cli('recipes.py','build',job.name,'--mode','final',ok=False)
  self.cli('accept-review',job.name,'--artifact','outputs/review.mp4','--note','Synthetic fixture: accept creative review and produce native export')
  self.run_cli('recipes.py','build',job.name,'--mode','final')
  self.assertIn('data-width="1080"',(job/'public-native/index.html').read_text())
  self.assertEqual(read(job/'public-native/build.json')['source_sha256'],sha(job/'outputs'/f'{job.name}.mp4'))
  self.run_cli('render-preflight.py',job.name,'public-native','review',ok=False)
  self.run_cli('render-preflight.py',job.name,'public','final',ok=False)
  self.run_cli('render-preflight.py',job.name,'public-native','final')
  plan=read(job/'graphics-plan.json');plan['visual_arc']='Changed';write(job/'graphics-plan.json',plan)
  self.cli('native-authorized',job.name,ok=False)
 def test_02_recipe_and_assets_are_bound(self):
  job,preview=self.full_job('recipe-binding')
  cfg=read(job/'recipe.json');cfg['scenes'][0]['text']='Changed';write(job/'recipe.json',cfg)
  self.cli('check-stage',job.name,'full',ok=False)
 def test_03_native_file_cannot_masquerade_as_preview(self):
  job,preview=self.full_job('preview-guard')
  self.cli('accept-review',job.name,'--artifact',f'outputs/{job.name}.mp4','--note','Synthetic invalid native preview',ok=False)
  self.cli('preview-ready',job.name,'--artifact','outputs/review.mp4')
 def test_04_final_still_requires_actual_qa_and_exact_hash(self):
  job,preview=self.full_job('final-guard')
  self.cli('approve',job.name,'final','--artifact','outputs/review.mp4','--note','Synthetic invalid proxy final',ok=False)
  self.cli('approve',job.name,'final','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic missing QA',ok=False)
 def test_05_delegation_is_explicit_and_skips_are_honest(self):
  job=self.new_job('delegated')
  self.run_cli('review-policy.py','skip-opening',job.name,ok=False)
  self.run_cli('review-policy.py','configure',job.name,'--mode','streamlined','--skip-opening','--note','Synthetic incompatible choice',ok=False)
  self.run_cli('review-policy.py','configure',job.name,'--mode','familiar','--skip-opening','--note','Synthetic fixture: delegate intermediate decisions and omit opening')
  self.run_cli('review-policy.py','record-delegated',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4')
  self.run_cli('recipes.py','plan',job.name,'--treatment','light')
  self.run_cli('review-policy.py','record-delegated',job.name,'direction','--artifact','creative-plan.md')
  self.run_cli('review-policy.py','skip-opening',job.name)
  self.run_cli('recipes.py','project-plan',job.name)
  self.assertIsNone(read(job/'graphics-plan.json')['opening_artifact'])
  self.run_cli('review-policy.py','record-delegated',job.name,'plan','--artifact','graphics-plan.json')
  self.cli('check-stage',job.name,'full')
  self.assertEqual(read(job/'job.json')['approvals']['plan']['decision_source'],'creator-delegated')
  policy=read(job/'review-policy.json');policy['skip_opening']=False;write(job/'review-policy.json',policy)
  self.cli('check-stage',job.name,'full',ok=False)
 def test_06_brief_drives_source_led_plan_without_demo_selection(self):
  job=self.new_job('brief-led');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic rough-cut approval')
  self.run_cli('recipes.py','plan',job.name,'--treatment','light','--brief','Quick word-triggered reveals with the real footage.')
  cfg=read(job/'recipe.json');self.assertEqual(cfg['recipe'],'source-led');self.assertEqual(cfg['design']['layout'],'source');self.assertEqual(cfg['design']['pace'],'snappy');self.assertEqual(cfg['design']['title'],[])
  self.assertEqual(len(cfg['scenes']),1);self.assertAlmostEqual(cfg['scenes'][0]['end'],2.002)
  self.run_cli('recipes.py','demo','clean-talking-head',ok=False)
 def test_07_generated_animatic_is_not_claimed_as_narration(self):
  script=self.tmp/'script.txt';script.write_text('Make a clear point. Show how it works.')
  self.run_cli('recipes.py','new-generated','text-explainer','--script',script,'--duration','2','--width','720','--height','1280')
  job=self.kit/'Projects/text-explainer';transcript=read(job/'outputs/text-explainer.transcript.json')
  self.assertIn('no spoken narration',transcript['timing_basis'])
  self.assertEqual(read(job/'job.json')['approvals'],{})
 def test_08_media_inventory_dedup_search_and_stage(self):
  job=self.new_job('broll-library')
  self.run_cli('media-library.py','add',self.source,'--job',job.name,'--description','Synthetic desk scene','--tags','desk','fixture')
  self.run_cli('media-library.py','add',self.source)
  found=json.loads(self.run_cli('media-library.py','find','desk').stdout);self.assertEqual(len(found),1)
  self.run_cli('media-library.py','stage',found[0]['id'],'--job',job.name)
  self.assertEqual(sha(job/'assets/broll'/(found[0]['id']+'.mp4')),sha(self.source))
  other=self.new_job('broll-new-edit');self.run_cli('media-library.py','stage',found[0]['id'],'--job',other.name,ok=False)
  self.run_cli('media-library.py','stage',found[0]['id'],'--job',other.name,'--note','Synthetic creator agreement: use that older desk clip in this edit.')
  receipt=read(other/'assets/broll'/(found[0]['id']+'.mp4.json'));self.assertEqual(receipt['usage_authorization']['basis'],'job-request')
 def test_09_frozen_fonts_detect_changes(self):
  job=self.new_job('font-binding');f=job/'context/Setup/assets/fonts/Inter-Bold.otf';self.assertTrue(f.exists());f.write_bytes(f.read_bytes()+b'changed')
  self.cli('check-stage',job.name,'rough-cut',ok=False)
 def test_10_paths_stay_inside_job(self):
  self.cli('new-job','../escape','--source',self.source,ok=False)
  self.run_cli('recipes.py','demo','../../escape',ok=False)
 def test_11_finish_exact_hash_learning_and_retained_review(self):
  job,preview=self.full_job('finish-loop')
  self.cli('accept-review',job.name,'--artifact','outputs/review.mp4','--note','Synthetic fixture: accept review and produce native')
  candidate=job/'outputs/native-candidate.mp4';shutil.copy2(self.source,candidate);digest=sha(candidate)
  write(job/'qa.json',{'artifact':'outputs/native-candidate.mp4','sha256':digest,'visual':{'result':'pass','reviewer':'synthetic fixture','notes':'Gate-behavior fixture, not subjective visual acceptance.'},'audio':{'result':'pass','reviewer':'synthetic fixture','notes':'Gate-behavior fixture, not a claimed human listening pass.'}})
  self.cli('approve',job.name,'final','--artifact','outputs/native-candidate.mp4','--note','Synthetic fixture final approval')
  review={'final_sha256':digest,'summary':'Synthetic finish-loop fixture; no creator preferences inferred.','corrections':[]};write(job/'learning-review.json',review)
  args=['finish',job.name,'--artifact','outputs/native-candidate.mp4','--sha256',digest,'--review','learning-review.json']
  self.cli(*args);self.assertFalse((job/'outputs/finish-loop.final.mp4').exists())
  self.cli(*args,'--apply');self.cli(*args,'--apply')
  self.assertEqual(sha(job/'outputs/finish-loop.final.mp4'),digest);self.assertTrue(preview.exists())
  self.cli('native-authorized',job.name)
  self.assertFalse((job/'learning.pending').exists());self.assertFalse((job/'finish.pending').exists())
  self.cli('register-cache',job.name,'--path','outputs/review.mp4','--input',f'raw/{self.source.name}','--rebuild-json','["synthetic-fixture-only"]','--verified','--note','Synthetic attempt to register protected review',ok=False)
 def test_11b_one_review_finishes_without_second_creator_approval(self):
  # The accepted 720p review is the creator's one final review; native QA is the editor's job.
  job,preview=self.full_job('one-review')
  self.cli('accept-review',job.name,'--artifact','outputs/review.mp4','--note','Synthetic fixture: accept review and produce native')
  candidate=job/'outputs/native-candidate.mp4';shutil.copy2(self.source,candidate);digest=sha(candidate)
  write(job/'qa.json',{'artifact':'outputs/native-candidate.mp4','sha256':digest,'visual':{'result':'pass','reviewer':'editor','notes':'Gate-behavior fixture, not subjective visual acceptance.'},'audio':{'result':'pass','reviewer':'editor','notes':'Gate-behavior fixture, not a subjective listening pass.'}})
  write(job/'learning-review.json',{'final_sha256':digest,'summary':'Synthetic one-review fixture; no creator preferences inferred.','corrections':[]})
  args=['finish',job.name,'--artifact','outputs/native-candidate.mp4','--sha256',digest,'--review','learning-review.json']
  self.cli(*args,'--apply')
  self.assertEqual(sha(job/'outputs/one-review.final.mp4'),digest)
  final=read(job/'job.json')['approvals']['final'];self.assertEqual(final['sha256'],digest);self.assertIn('from_review_sha256',final)
  # Editor QA is still required, and a creative change after the review blocks finishing.
  other,_=self.full_job('one-review-changed')
  self.cli('accept-review',other.name,'--artifact','outputs/review.mp4','--note','Synthetic fixture: accept review and produce native')
  native=other/'outputs/native-candidate.mp4';shutil.copy2(self.source,native);digest=sha(native)
  write(other/'learning-review.json',{'final_sha256':digest,'summary':'Synthetic fixture.','corrections':[]})
  args=['finish',other.name,'--artifact','outputs/native-candidate.mp4','--sha256',digest,'--review','learning-review.json']
  self.cli(*args,ok=False)
  write(other/'qa.json',{'artifact':'outputs/native-candidate.mp4','sha256':digest,'visual':{'result':'pass','reviewer':'editor','notes':'Fixture.'},'audio':{'result':'pass','reviewer':'editor','notes':'Fixture.'}})
  plan=read(other/'graphics-plan.json');plan['visual_arc']='Changed after the review';write(other/'graphics-plan.json',plan)
  self.cli(*args,ok=False);self.assertFalse((other/'outputs/one-review-changed.final.mp4').exists())
 def test_40_plan_splits_beats_and_suggests_hits(self):
  import importlib.util
  spec=importlib.util.spec_from_file_location('recipes_mod',self.setup/'scripts/recipes.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
  words=[{'text':t,'start':a,'end':b} for t,a,b in [('I',0,.2),('never',.25,.5),('edit',.55,.8),('alone.',.85,1.3),('It',2.0,2.2),('took',2.25,2.5),('3',2.55,2.8),('hours',2.85,3.2),('every',3.3,3.5),('week.',3.55,4.0),('Now',4.6,4.8),('it',4.85,5.0),('is',5.05,5.2),('fast.',5.25,5.9)]]
  beats=r.split_beats(words,6.5)
  self.assertGreaterEqual(len(beats),2);self.assertEqual(beats[0]['start'],0);self.assertEqual(beats[-1]['end'],6.5)
  for a,b in zip(beats,beats[1:]):self.assertAlmostEqual(a['end'],b['start'])
  found={h['word'] for b in beats for h in b['hits']};self.assertIn('never',found);self.assertIn('3',found)
 def test_41_full_edit_needs_decisions_camera_and_storyboard(self):
  job=self.new_job('full-default');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic rough-cut approval')
  self.run_cli('recipes.py','plan',job.name,'--brief','Make it engaging.')
  cfg=read(job/'recipe.json');self.assertEqual(cfg['direction']['treatment'],'full');self.assertIn('decisions',cfg['scenes'][0])
  self.assertNotIn('no_action_reason',cfg['design']['sfx'])
  args=['approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic: try the opening']
  self.cli('check-direction',job.name,ok=False);self.cli(*args,ok=False)
  for scene in cfg['scenes']:scene['decisions'].update(graphic='none — the line carries itself',camera='push on the key word',sound='quiet')
  write(job/'recipe.json',cfg)
  out=self.cli('check-direction',job.name,ok=False);self.assertIn('no graphics, camera moves or sound effects',out.stdout+out.stderr)
  inputs=self.tmp/'push.json';write(inputs,{'move':'push'})
  self.run_cli('effects.py','add',job.name,'face-reframing','--at','.4','--duration','1.2','--purpose','Push in on the key word','--inputs',inputs)
  out=self.cli('check-direction',job.name,ok=False);self.assertIn('storyboard',out.stdout+out.stderr);self.assertNotIn('No camera moves',out.stdout+out.stderr)
  engine=SOURCE/'Setup/node_modules'
  if not (engine/'.bin/hyperframes').exists():return
  if not (self.setup/'node_modules').exists():os.symlink(engine,self.setup/'node_modules')
  self.run_cli('storyboard.py',job.name)
  manifest=read(job/'storyboard/manifest.json');self.assertEqual(len(manifest['beats']),len(cfg['scenes']))
  page=(job/manifest['page']).read_text();self.assertIn('Clean frame',page);self.assertIn('camera push',page);self.assertIn('data-beat="1"',page)
  self.cli('check-direction',job.name);self.cli(*args)
  self.assertIn('storyboard/manifest.json',read(job/'job.json')['approvals']['direction']['files'])
 def test_43_graphics_refuse_placeholder_copy_and_land_steps_on_words(self):
  job=self.new_job('graphic-copy');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic rough-cut approval')
  self.run_cli('recipes.py','plan',job.name,'--brief','Make it engaging.')
  wrong=self.tmp/'wrong.json';write(wrong,{'text':'Three things'})
  out=self.run_cli('effects.py','add',job.name,'phrase-catch','--at','.2','--duration','1.6','--purpose','Title on the word','--inputs',wrong,ok=False);self.assertIn('does not read',out.stdout+out.stderr)
  partial=self.tmp/'partial.json';write(partial,{'first':'Three things'})
  out=self.run_cli('effects.py','add',job.name,'phrase-catch','--at','.2','--duration','1.6','--purpose','Title on the word','--inputs',partial,ok=False);self.assertIn('placeholder',out.stdout+out.stderr)
  ok=self.tmp/'ok.json';write(ok,{'first':'Three','second':'things','third':''})
  self.run_cli('effects.py','add',job.name,'phrase-catch','--at','.2','--duration','1.7','--purpose','Title on the word','--inputs',ok,'--steps','.4,.9')
  event=read(job/'recipe.json')['design']['effects'][-1];self.assertEqual(event['inputs']['third'],'\u200b')
  knots=event['clock_anchors'];self.assertEqual(knots[0]['at'],.4);self.assertEqual(knots[-1]['phase'],9.9)
  self.run_cli('effects.py','add',job.name,'step-by-step-list','--at','.2','--duration','1.7','--purpose','Steps','--inputs',ok,'--steps','.4,.9',ok=False)
 def test_44_words_camera_menu_picture_scene_and_beat_fingerprints(self):
  job=self.new_job('word-locked');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic rough-cut approval')
  self.run_cli('recipes.py','plan',job.name,'--brief','Make it engaging.')
  self.assertIn('broll',read(job/'recipe.json')['scenes'][0]['decisions'])
  # Camera: fractions only, gentle defaults, stepped push lands each level on a spoken word.
  bad=self.tmp/'bad-cam.json';write(bad,{'move':'push','focus':[540,700]})
  out=self.run_cli('effects.py','add',job.name,'face-reframing','--at','A','--until','example','--purpose','Push','--inputs',bad,ok=False);self.assertIn('fraction of the frame',out.stdout+out.stderr)
  step=self.tmp/'step.json';write(step,{'move':'step'})
  self.run_cli('effects.py','add',job.name,'face-reframing','--at','A','--duration','1.9','--purpose','Build','--inputs',step,'--steps','clear,example')
  cam=read(job/'recipe.json')['design']['effects'][-1];self.assertEqual(cam['inputs']['step_times'],[.4,.8]);self.assertEqual(cam['start'],0)
  out=self.run_cli('effects.py','add',job.name,'face-reframing','--at','A','--duration','1','--purpose','x','--inputs',step,'--steps','nowhere',ok=False);self.assertIn('not said',out.stdout+out.stderr)
  # Ready graphics need a reading hold after the last piece lands.
  ok=self.tmp/'title.json';write(ok,{'first':'Clear','second':'example','third':''})
  out=self.run_cli('effects.py','add',job.name,'phrase-catch','--at','A','--duration','1.2','--purpose','Title','--inputs',ok,'--steps','clear,example',ok=False);self.assertIn('to read',out.stdout+out.stderr)
  # Picture scene: pieces land on words; missing content and late pieces are refused.
  scene=self.tmp/'scene.json';write(scene,{'pieces':[{'kind':'emoji','x':.3,'y':.2,'on':'clear'}]})
  out=self.run_cli('effects.py','add',job.name,'picture-scene','--at','A','--duration','1.9','--purpose','Show it','--inputs',scene,ok=False);self.assertIn('needs content',out.stdout+out.stderr)
  write(scene,{'pieces':[{'id':'f','kind':'emoji','content':'📁','x':.3,'y':.2,'on':'clear'},{'kind':'check','x':.6,'y':.2,'on':'example','moves':[{'on':1.5,'x':.5,'y':.25}]}]})
  self.run_cli('effects.py','add',job.name,'picture-scene','--at','A','--duration','1.9','--purpose','Show it','--inputs',scene)
  pieces=read(job/'recipe.json')['design']['effects'][-1]['inputs']['pieces'];self.assertEqual([p['on'] for p in pieces],[.4,.8])
  late=self.tmp/'late.json';write(late,{'pieces':[{'kind':'emoji','content':'x','x':.3,'y':.2,'on':'example'}]})
  self.run_cli('effects.py','add',job.name,'picture-scene','--at','A','--duration','1.5','--purpose','Late','--inputs',late,ok=False)
  self.run_cli('recipes.py','build',job.name,'--mode','opening',ok=False)  # direction not approved yet
  # Beat fingerprints: only the beat whose graphics change gets a new hash.
  spec=importlib.util.spec_from_file_location('beats',self.setup/'scripts/beats.py');beats=importlib.util.module_from_spec(spec);spec.loader.exec_module(beats)
  whole,first,_,_=beats.fingerprint(job)
  cfg=read(job/'recipe.json');cfg['design']['effects'][-1]['inputs']['pieces'][0]['content']='📂';write(job/'recipe.json',cfg)
  whole2,second,_,_=beats.fingerprint(job)
  self.assertEqual(whole,whole2);self.assertNotEqual(first[0]['hash'],second[0]['hash'])
  out=self.tmp/'slice';beats.build(job,out,(.4,1.2));page=(out/'index.html').read_text()
  self.assertIn('"timeOffset":0.4',page);self.assertNotIn('<audio',page);self.assertIn('data-duration="0.800000000"',page)
  cfg['captions']=not cfg.get('captions',True);write(job/'recipe.json',cfg)
  self.assertNotEqual(beats.fingerprint(job)[0],whole2)
  # Per-video look: job fonts, grade, vignette, letterbox and piece material are data, validated.
  (job/'assets/fonts').mkdir(parents=True,exist_ok=True);shutil.copy2(self.setup/'assets/fonts/Inter-Bold.otf',job/'assets/fonts/hand.otf')
  cfg=read(job/'recipe.json');cfg['design']['fonts']={'hand':{'family':'Hand','weight':700,'path':'assets/fonts/hand.otf'}}
  cfg['design']['look']={'surface':'paper','tilt':4,'stroke':'marker','vignette':.3,'letterbox':.08,'grade':{'warmth':.1,'contrast':1.1}};write(job/'recipe.json',cfg)
  look=self.tmp/'look';beats.build(job,look);page=(look/'index.html').read_text()
  for needle in ['font-family:"Look-hand"','look-vignette','look-bars','id="look-grade"','feFuncR','url(#look-grade)','"surface":"paper"','front-plane']:self.assertIn(needle,page) if needle!='front-plane' else self.assertNotIn(needle,page)
  cfg['design']['look']={'surface':'neon'};write(job/'recipe.json',cfg)
  with self.assertRaises(ValueError):beats.build(job,self.tmp/'bad-look')
  cfg['design']['look']={};cfg['design']['fonts']={'hand':{'family':'Hand','weight':700,'path':'../../outside.otf'}};write(job/'recipe.json',cfg)
  with self.assertRaises(ValueError):beats.build(job,self.tmp/'bad-font')
  cfg['design'].pop('fonts');write(job/'recipe.json',cfg)
  # Depth moments and pieces behind the person need the cutout; validation and faceless rules.
  dm=self.tmp/'depth.json';write(dm,{'backdrop':'blur','subject':'sharp'})
  self.run_cli('effects.py','add',job.name,'depth-moment','--at','A','--until','example','--purpose','Rack focus','--inputs',dm)
  with self.assertRaises(ValueError) as e:beats.build(job,self.tmp/'needs-cut')
  self.assertIn('matte.py',str(e.exception))
  write(dm,{'backdrop':'neon'});self.run_cli('effects.py','add',job.name,'depth-moment','--at','A','--until','example','--purpose','x','--inputs',dm,ok=False)
  cfg=read(job/'recipe.json');cfg['design']['effects']=[x for x in cfg['design']['effects'] if x['id']!='depth-moment']
  cfg['design']['effects'].append({'id':'depth-moment','start':0,'end':1.5,'purpose':'Dim behind a title','inputs':{'backdrop':'dim','subject':'none'}});write(job/'recipe.json',cfg)
  beats.build(job,self.tmp/'faceless-dim')
  write(job/'face.json',{'source_sha256':'x','samples':[]})
  out=self.run_cli('matte.py',job.name,ok=False);self.assertIn('No person',out.stdout+out.stderr)
  bad=self.tmp/'layer.json';write(bad,{'pieces':[{'kind':'text','content':'Hi','x':.5,'y':.2,'on':'clear','layer':'under'}]})
  self.run_cli('effects.py','add',job.name,'picture-scene','--at','A','--duration','1.9','--purpose','x','--inputs',bad,ok=False)
  # Comments: the page carries a box per beat; saved notes are read back by beat.
  spec=importlib.util.spec_from_file_location('comments',self.setup/'scripts/comments.py');comments=importlib.util.module_from_spec(spec);spec.loader.exec_module(comments)
  page=comments.inject('<html><body><section data-beat="1"></section></body></html>','storyboard',3);self.assertIn('data-version="3"',page);self.assertIn('comments?page=',page)
  (job/'storyboard').mkdir(exist_ok=True);write(job/'storyboard/comments.json',{'version':'3','beats':{'1':'Make the folder bigger'},'general':''})
  out=self.run_cli('comments.py','read',job.name);self.assertIn('Beat 1',out.stdout);self.assertIn('Make the folder bigger',out.stdout)
 def test_42_creator_choice_of_a_light_edit_is_respected(self):
  job=self.new_job('light-choice');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic rough-cut approval')
  self.run_cli('recipes.py','plan',job.name,'--brief','Just captions and camera, keep it simple.')
  self.assertEqual(read(job/'recipe.json')['direction']['treatment'],'light')
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic: talking head only, try the opening')
  live=self.kit/'Signature Style/profile.json';saved=live.read_text();profile=read(live);profile['edit_defaults']={'treatment':'light'};write(live,profile)
  try:other=self.new_job('light-default')
  finally:live.write_text(saved)
  self.cli('approve',other.name,'rough-cut','--artifact',f'outputs/{other.name}.mp4','--note','Synthetic rough-cut approval')
  self.run_cli('recipes.py','plan',other.name,'--brief','Make it engaging.')
  self.assertEqual(read(other/'recipe.json')['direction']['treatment'],'light')
 def test_12_motion_language_models_are_distinct_and_seek_safe(self):
  result=subprocess.run(['node',str(self.setup/'tests/test_motion_components.cjs')],capture_output=True,text=True)
  self.assertEqual(result.returncode,0,result.stdout+result.stderr)
 def test_13_explicit_media_binding_is_hash_bound(self):
  job=self.new_job('bound-insert');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic fixture rough-cut approval')
  self.run_cli('recipes.py','plan',job.name,'--treatment','light','--recipe','broll-teaching')
  insert=job/'assets/broll/insert.mp4';shutil.copy2(self.source,insert);cfg=read(job/'recipe.json');cfg['design']['media']={'media-b':{'path':'assets/broll/insert.mp4','start':0,'end':1}};write(job/'recipe.json',cfg)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic fixture supplied insert agreement')
  self.cli('check-stage',job.name,'opening');insert.write_bytes(insert.read_bytes()+b'changed')
  self.cli('check-stage',job.name,'opening',ok=False)
 def test_14_core_motion_knowledge_is_frozen(self):
  job=self.new_job('motion-knowledge')
  directory=job/'context/Setup/references/motion-language'
  self.assertTrue((directory/'measured-motion.md').exists());self.assertTrue((directory/'motion-curves.json').exists())
  self.assertEqual(len(list(directory.glob('*-recipes.md'))),4)
  self.assertTrue((job/'context/Setup/workflows/motion-language/components.js').exists())
 def test_15_still_insert_remains_a_root_image(self):
  from PIL import Image
  job=self.new_job('still-insert');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic fixture rough-cut approval')
  self.run_cli('recipes.py','plan',job.name,'--treatment','light','--recipe','broll-teaching')
  image=job/'assets/broll/example.png';Image.new('RGB',(400,300),'#708090').save(image)
  cfg=read(job/'recipe.json');cfg['design']['media']={'media-b':{'path':'assets/broll/example.png','start':0,'end':2}};write(job/'recipe.json',cfg)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic fixture still insert agreement')
  self.run_cli('recipes.py','build',job.name,'--mode','opening');markup=(job/'opening-preview/index.html').read_text()
  self.assertIn('<img id="media-b"',markup);self.assertNotIn('<video id="media-b"',markup)

 def test_16_curated_recipes_keep_headline_and_remove_rejected_directions(self):
  cards=read(self.setup/'recipes/effects-catalog.json')['effects'];ids={c['id'] for c in cards}
  self.assertEqual(len(cards),len(ids));self.assertIn('headline-highlight',ids)
  self.assertFalse(ids & {'globe-arcs','laptop-reveal','isometric-flow','map-route','exploded-teardown','ink-wash','app-mockup','surrounding-media','floating-phone-screen'})
  runtime=(self.setup/'workflows/motion-language/effect-components.js').read_text()+(self.setup/'workflows/motion-language/advanced-components.js').read_text()
  for c in cards:
   for field in ['purpose','look','motion','avoid','requires','controls','timing','sound']:self.assertTrue(c[field],(c['id'],field))
   self.assertIn("'"+c['component']+"'",runtime)
 def test_17_taste_guidance_is_advisory_editable_and_frozen(self):
  job=self.new_job('taste-defaults')
  self.assertTrue((job/'context/Setup/references/taste-defaults.json').is_file())
  self.assertTrue((job/'context/Setup/recipes/effects-catalog.json').is_file())
  self.assertTrue((job/'context/Setup/references/motion-language/pacing.md').is_file())
  self.assertEqual(read(job/'context/Setup/recipes/effects-catalog.json')['effects'][0]['pacing'],read(self.setup/'recipes/effects-catalog.json')['effects'][0]['pacing'])
  cfg={'design':{'decorations':['decorative-glow']}};path=job/'taste-fixture.json';write(path,cfg)
  initial=json.loads(self.run_cli('taste.py',path).stdout);self.assertEqual(initial['mechanical'],'pass');self.assertEqual(len(initial['recommendations']),1)
  cfg['design']['taste_exceptions']=[{'rule':'decorative-glow','creator_direction':'Synthetic deliberate luminous-material fixture','reason':'The chosen orb emits its own light.'}];write(path,cfg)
  self.assertEqual(json.loads(self.run_cli('taste.py',path).stdout)['recommendations'],[])
  cfg['design'].pop('taste_exceptions');cfg['design']['taste_enabled']=False;write(path,cfg);disabled=json.loads(self.run_cli('taste.py',path).stdout);self.assertFalse(disabled['taste_guidance_enabled']);self.assertEqual(disabled['recommendations'],[])
  cfg['design']['effects']=[{'purpose':'Synthetic invalid timing','start':2,'end':1}];write(path,cfg);self.run_cli('taste.py',path,ok=False)
 def test_18_effect_addition_invalidates_existing_direction(self):
  job=self.new_job('effect-binding');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic fixture rough-cut approval')
  self.run_cli('recipes.py','plan',job.name,'--treatment','light')
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic fixture direction agreement')
  ttl=self.tmp/'day-title.json';write(ttl,{'title':'Synthetic progress'});self.run_cli('effects.py','add',job.name,'day-counter','--at','0','--duration','1.8','--purpose','Synthetic declared progress fixture','--inputs',ttl)
  self.cli('check-stage',job.name,'opening',ok=False)
  self.assertEqual(read(job/'recipe.json')['design']['effects'][0]['id'],'day-counter')
 def test_19_no_demo_generation_or_media_dependency_in_setup(self):
  self.assertNotIn('render-demo',(self.setup/'scripts/effects.py').read_text())
  self.assertNotIn('Preparing editable recipe demos',(self.setup/'scripts/setup.sh').read_text())
  self.run_cli('effects.py','show','globe-arcs',ok=False)
  self.run_cli('effects.py','show','headline-highlight')
  self.assertFalse(list(self.kit.rglob('preview.mp4')))
 def test_20_depth_component_rejects_unmatched_foreground(self):
  job=self.new_job('wrong-source-matte');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic rough-cut approval');self.run_cli('recipes.py','plan',job.name,'--treatment','light')
  foreground=job/'assets/foreground.webm';foreground.write_bytes(b'Synthetic wrong-source foreground')
  write(job/'assets/foreground.json',{'source_sha256':'f'*64,'foreground_sha256':sha(foreground),'duration':2.002})
  cfg=read(job/'recipe.json');cfg['design']['effects']=[{'id':'subject-outside-card','start':0,'end':1.8,'purpose':'Synthetic source guard'}];cfg['design']['foreground']={'path':'assets/foreground.webm','metadata':'assets/foreground.json'};write(job/'recipe.json',cfg)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic source guard')
  result=self.run_cli('recipes.py','build',job.name,'--mode','opening',ok=False);self.assertIn('not bound to this exact source',result.stderr)
 def test_21_depth_component_rejects_proxy_foreground_for_native_source(self):
  job=self.new_job('native-matte-guard');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic fixture rough-cut approval')
  self.run_cli('recipes.py','plan',job.name,'--treatment','light')
  foreground=job/'assets/foreground.mp4';shutil.copy2(self.proxy,foreground)
  write(job/'assets/foreground.json',{'source_sha256':sha(job/'outputs'/f'{job.name}.mp4'),'foreground_sha256':sha(foreground),'width':720,'height':1280,'fps':'30/1','duration':10})
  cfg=read(job/'recipe.json');cfg['design']['effects']=[{'id':'subject-outside-card','start':0,'end':1.8,'purpose':'Synthetic native matte guard'}];cfg['design']['foreground']={'path':'assets/foreground.mp4','metadata':'assets/foreground.json'};write(job/'recipe.json',cfg)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic fixture direction agreement')
  result=self.run_cli('recipes.py','build',job.name,'--mode','opening',ok=False)
  self.assertIn('locked source geometry and exact cadence',result.stderr)
 def test_22_native_tracking_is_bound_and_normalized(self):
  job=self.new_job('tracking-binding');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic fixture rough-cut approval')
  self.run_cli('recipes.py','plan',job.name,'--treatment','light')
  track=job/'assets/track.json';write(track,{'source_sha256':sha(job/'outputs'/f'{job.name}.mp4'),'width':1080,'height':1920,'fps':'30000/1001','frames':[{'x':540,'y':500,'scale':1,'rotation':0} for _ in range(61)]})
  cfg=read(job/'recipe.json');cfg['design']['tracking']='assets/track.json';cfg['design']['effects']=[{'id':'body-attached-label','start':0,'end':1.8,'purpose':'Synthetic measured anchor fixture'}];write(job/'recipe.json',cfg)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic track agreement');self.run_cli('recipes.py','build',job.name,'--mode','opening')
  data=read(track);data['frames'][0]['x']=600;write(track,data)
  self.cli('check-stage',job.name,'opening',ok=False)
 def test_23_proof_template_requires_real_capture_or_explicit_sample(self):
  job=self.new_job('proof-input');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic rough-cut approval');self.run_cli('recipes.py','plan',job.name,'--treatment','light')
  cfg=read(job/'recipe.json');cfg['design']['effects']=[{'id':'evidence-capture','start':0,'end':1.8,'purpose':'Synthetic proof-input guard'}];write(job/'recipe.json',cfg)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic direction agreement');self.run_cli('recipes.py','build',job.name,'--mode','opening',ok=False)
  cfg['design']['effects'][0]['inputs']={'illustrative':True};write(job/'recipe.json',cfg)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic explicit illustrative sample agreement');self.run_cli('recipes.py','build',job.name,'--mode','opening')

 def test_24_native_word_phase_anchors(self):
  job=self.new_job('word-anchors');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic rough-cut approval');self.run_cli('recipes.py','plan',job.name,'--treatment','light')
  cfg=read(job/'recipe.json');cfg['design']['effects']=[{'id':'headline-highlight','start':0,'end':1.8,'purpose':'Synthetic word anchor','inputs':{'illustrative':True,'phase_words':[{'phase':0,'word':0},{'phase':3,'word':1},{'phase':3.9,'word':2}]}}];write(job/'recipe.json',cfg)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic word anchor agreement');self.run_cli('recipes.py','build',job.name,'--mode','opening')
  import re
  markup=(job/'opening-preview/index.html').read_text();c=json.loads(re.search(r'const RECIPE=(.*?);\n',markup).group(1))
  self.assertAlmostEqual(c['effects'][0]['clock_anchors'][1]['at'],12/float(Fraction('30000/1001')))
  self.assertNotIn('id="hero-word"',markup);self.assertIn('MotionCraft.captionRenderer',markup)
 def test_25_word_sfx_are_root_mounted_and_hash_bound(self):
  import wave,array,math
  job=self.new_job('sound-binding');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic rough-cut approval');self.run_cli('recipes.py','plan',job.name,'--treatment','light')
  sound=job/'audio/catch.wav'
  with wave.open(str(sound),'wb') as wav:
   wav.setparams((1,2,48000,0,'NONE','not compressed'));wav.writeframes(array.array('h',(int(4000*math.sin(2*math.pi*880*i/48000)) for i in range(4800))).tobytes())
  cfg=read(job/'recipe.json');cfg['design']['sounds']=[{'path':'audio/catch.wav','word':1,'gain_db':-18,'action':'Synthetic word-contact cue'}];write(job/'recipe.json',cfg)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic cue agreement');self.run_cli('recipes.py','build',job.name,'--mode','opening')
  markup=(job/'opening-preview/index.html').read_text();self.assertIn('<audio id="action-sound-0"',markup);self.assertIn('data-volume="0.12589254117941673"',markup)
  sound.write_bytes(sound.read_bytes()+b'changed');self.cli('check-stage',job.name,'opening',ok=False)
 def test_26_word_onsets_and_fast_action_clock_are_seek_safe(self):
  result=subprocess.run(['node',str(self.setup/'tests/test_craft.cjs')],capture_output=True,text=True);self.assertEqual(result.returncode,0,result.stdout+result.stderr)

 def test_27_bulk_broll_import_review_and_collection_search(self):
  from PIL import Image
  folder=self.tmp/'batch-broll';folder.mkdir();shutil.copy2(self.source,folder/'clip-a.mp4');shutil.copy2(self.source,folder/'clip-b.mp4');Image.new('RGB',(320,240),'#334455').save(folder/'still.png')
  result=json.loads(self.run_cli('media-library.py','import',folder,'--collection','batch-fixture').stdout)
  # The video may already exist from an earlier test. Both aliases remain one asset.
  found=json.loads(self.run_cli('media-library.py','find','batch-fixture').stdout);self.assertEqual(len(found),2)
  image=next(x for x in found if x['name']=='still.png');self.assertEqual(image['review_status'],'needs_visual_review')
  self.run_cli('media-library.py','describe',image['id'],'--description','Synthetic flat blue fixture','--tags','flat','blue','--collection','backgrounds','--evidence','Generated test pixels and preview frame; no real scene inference.')
  selected=json.loads(self.run_cli('media-library.py','find','blue backgrounds').stdout);self.assertEqual(len(selected),1);self.assertEqual(selected[0]['review_status'],'reviewed')
  self.assertEqual(sha(folder/'clip-a.mp4'),sha(self.source))
 def test_28_reusable_animation_snapshot_load_stage_and_binding(self):
  job=self.new_job('saved-motion');part=job/'parts/keyword';part.mkdir();code=part/'motion.js';code.write_text('function pose(t){return {scale:1.04-t*.04}}')
  result=json.loads(self.run_cli('motion-library.py','save',job.name,'--source','parts/keyword','--id','keyword-catch','--name','Keyword catch','--purpose','Reusable short keyword catch','--note','Synthetic creator request: save this for reuse.','--tags','keyword','catch').stdout)
  saved=sha(code);code.write_text('Changed original source after saving; the snapshot must stay intact.')
  target=self.new_job('reuse-motion');frozen=read(target/'context/Signature Style/Animations/signature/index.json');self.assertEqual(frozen['items'][0]['current_version'],result['version'])
  self.cli('approve',target.name,'rough-cut','--artifact',f'outputs/{target.name}.mp4','--note','Synthetic rough-cut approval');self.run_cli('recipes.py','plan',target.name,'--treatment','light')
  self.run_cli('motion-library.py','stage','keyword-catch','--job',target.name,ok=False)
  self.assertFalse((target/'assets/animations/keyword-catch').exists())
  self.run_cli('motion-library.py','stage','keyword-catch','--job',target.name,'--note','Synthetic creator: use my saved keyword catch in this edit.');staged=target/'assets/animations/keyword-catch/motion.js';self.assertEqual(sha(staged),saved)
  self.assertEqual(len(read(target/'recipe.json')['design']['animation_bindings']),1)
  staged.write_text('function pose(t){return {scale:1.08-t*.08}}')
  self.cli('approve',target.name,'direction','--artifact','creative-plan.md','--note','Synthetic selected adapted animation agreement')
  self.assertTrue(read(target/'job.json')['approvals']['direction']['animation_sources'][0]['adapted'])
  staged.write_text('Changed after agreement');self.cli('check-stage',target.name,'opening',ok=False)
  self.assertEqual(json.loads(self.run_cli('motion-library.py','find','keyword','--style','other-style').stdout),[])
 def test_29_live_feedback_is_saved_once_and_loaded_by_next_job(self):
  job=self.new_job('live-feedback');before=sha(job/'context/manifest.json')
  args=['record',job.name,'--id','caption-lane','--quote','Synthetic creator: keep captions lower in my videos.','--trigger','Talking head with usable chest space','--behavior','Measure a lower readable caption lane','--scope','style','--key','caption-lane']
  self.run_cli('feedback.py',*args);self.run_cli('feedback.py',*args)
  track=read(self.kit/'Signature Style/learning/signature.json');self.assertEqual(sum(e['id']==job.name+':caption-lane' for e in track['evidence']),1);self.assertEqual(sha(job/'context/manifest.json'),before)
  next_job=self.new_job('after-feedback');loaded=read(next_job/'context/Signature Style/learning/signature.json');self.assertTrue(any(e['id']==job.name+':caption-lane' for e in loaded['evidence']))
  self.run_cli('feedback.py','record',job.name,'--id','local-cut','--quote','Synthetic creator: remove this one shot.','--trigger','This exact scene','--behavior','Remove only that shot','--scope','job','--kind','job_only')
  self.assertFalse(any(e['id']==job.name+':local-cut' for e in read(self.kit/'Signature Style/learning/signature.json')['evidence']))
 def test_30_finish_merges_captured_feedback_and_writes_receipt(self):
  job,preview=self.full_job('captured-finish')
  self.run_cli('feedback.py','record',job.name,'--id','catch-speed','--quote','Synthetic creator: use a quicker catch for my graphics.','--trigger','An authored graphic arrives','--behavior','Use short decisive arrival and a readable hold','--scope','style','--key','catch-speed')
  proof=job/'parts/change.txt';proof.write_text('Synthetic changed source: shorter catch with the same readable hold.')
  self.run_cli('feedback.py','resolve',job.name,'catch-speed','--change','Shortened the fixture catch','--evidence','parts/change.txt')
  self.cli('accept-review',job.name,'--artifact','outputs/review.mp4','--note','Synthetic review acceptance/native instruction');native=job/'outputs/candidate.mp4';shutil.copy2(self.source,native);digest=sha(native)
  write(job/'qa.json',{'artifact':'outputs/candidate.mp4','sha256':digest,'visual':{'result':'pass','reviewer':'synthetic fixture','notes':'Gate fixture only.'},'audio':{'result':'pass','reviewer':'synthetic fixture','notes':'Not a subjective listening pass.'}})
  self.cli('approve',job.name,'final','--artifact','outputs/candidate.mp4','--note','Synthetic final approval')
  write(job/'learning-review.json',{'final_sha256':digest,'summary':'Synthetic missing-manual-correction test; journal must merge automatically.','corrections':[]})
  args=['finish',job.name,'--artifact','outputs/candidate.mp4','--sha256',digest,'--review','learning-review.json','--apply'];self.cli(*args);self.cli(*args)
  receipt=read(job/'learning-receipt.json');self.assertIn(job.name+':catch-speed',receipt['evidence_ids']);self.assertEqual(receipt['captured_feedback_count'],1)
  audit=json.loads(self.run_cli('feedback.py','audit',job.name).stdout);self.assertEqual(audit['missing_style_writeback'],[]);self.assertTrue(audit['final_receipt_present']);self.assertFalse(audit['final_learning_pending'])
  track=read(self.kit/'Signature Style/learning/signature.json');item=next(e for e in track['evidence'] if e['id']==job.name+':catch-speed');self.assertEqual(item['final_sha256'],digest);self.assertEqual(item['feedback_state'],'resolved');self.assertEqual(sum(e['id']==item['id'] for e in track['evidence']),1)
 def test_31_audit_detects_and_retry_repairs_missing_writeback(self):
  job=self.new_job('repair-feedback');args=['record',job.name,'--id','hold-reading','--quote','Synthetic creator: keep the result readable.','--trigger','A result is shown','--behavior','Hold long enough to read','--scope','style']
  self.run_cli('feedback.py',*args);path=self.kit/'Signature Style/learning/signature.json';track=read(path);track['evidence']=[e for e in track['evidence'] if e['id']!=job.name+':hold-reading'];write(path,track)
  self.assertEqual(json.loads(self.run_cli('feedback.py','audit',job.name).stdout)['missing_style_writeback'],['hold-reading'])
  self.run_cli('feedback.py',*args);self.assertEqual(json.loads(self.run_cli('feedback.py','audit',job.name).stdout)['missing_style_writeback'],[])

 def test_32_daily_brief_stays_small_with_large_history_and_library(self):
  learning_path=self.kit/'Signature Style/learning/signature.json';track=read(learning_path)
  for n in range(25):track['evidence'].append({'id':'history-'+str(n),'job':'historical-fixture','source':'creator_feedback','kind':'style_preference','trigger':'Synthetic relevant context','desired_behavior':'Keep useful current behavior '+str(n),'evidence':'HISTORY_ONLY_FULL_TRACE '*2000,'always_requested':n==0})
  write(learning_path,track)
  library=self.kit/'Signature Style/Animations/signature/index.json';catalog=read(library);catalog['history_detail']='LIBRARY_ONLY_LONG_HISTORY '*20000;write(library,catalog)
  job=self.new_job('compact-daily');brief=(job/'context/brief.md').read_text()
  self.assertLess(len(brief.encode()),24000);self.assertNotIn('HISTORY_ONLY_FULL_TRACE',brief);self.assertNotIn('LIBRARY_ONLY_LONG_HISTORY',brief)
  self.assertIn('Keep useful current behavior 24',brief);self.assertIn('Keep useful current behavior 0',brief)
  self.assertGreater((job/'context/Signature Style/learning/signature.json').stat().st_size,500000)
  self.assertTrue((job/'context/Setup/references/motion-language/sequence-recipes.md').is_file())
  self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic rough-cut approval');self.run_cli('recipes.py','plan',job.name,'--treatment','light','--brief','A quick straightforward captioned edit.')
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic simple direction agreement');self.run_cli('recipes.py','build',job.name,'--mode','opening')
  self.assertFalse((job/'opening-preview/three-scenes.js').exists());self.assertEqual(read(job/'recipe.json')['design']['effects'],[])
  print('Compact daily brief bytes:',len(brief.encode()))

 def test_33_chest_caption_default_saved_choice_and_job_override(self):
  import importlib.util,re
  spec=importlib.util.spec_from_file_location('caption_craft',self.setup/'scripts/craft.py');craft=importlib.util.module_from_spec(spec);spec.loader.exec_module(craft)
  path=self.kit/'Signature Style/profile.json';profile=read(path)
  self.assertEqual(craft.caption_layout(profile,{})['y'],.64)
  saved=json.loads(json.dumps(profile));saved['caption_preferences'].update(position='top',color='#102030',x=.45)
  self.assertEqual(craft.caption_layout(saved,{})['y'],.16)
  self.assertEqual(craft.caption_layout(saved,{})['color'],'#102030')
  chosen={'y':.72,'x':.55,'width':.78,'font_size':.07,'color':'#FFFFFF','align':'left'}
  self.assertEqual(craft.caption_layout(saved,{'caption_layout':chosen}),chosen)
  with self.assertRaises(ValueError):craft.caption_layout(saved,{'caption_layout':{'y':float('nan')}})
  job=self.new_job('caption-placement');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic rough-cut agreement');self.run_cli('recipes.py','plan',job.name,'--treatment','light')
  cfg=read(job/'recipe.json');cfg['design']['caption_layout']=chosen;write(job/'recipe.json',cfg)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic creator chest-lane override');self.run_cli('recipes.py','build',job.name,'--mode','opening')
  markup=(job/'opening-preview/index.html').read_text();render=json.loads(re.search(r'const RECIPE=(.*?);\n',markup).group(1));self.assertEqual(render['captionLayout'],chosen)
  self.assertIn('camera movement',(job/'context/brief.md').read_text());self.assertIn('provisional creative judgment',(job/'context/brief.md').read_text())

 def test_34_first_job_can_use_honestly_provisional_style(self):
  path=self.kit/'Signature Style/profile.json';original=read(path)
  try:
   profile=json.loads(json.dumps(original));profile.update(status='provisional',approval_evidence='');write(path,profile)
   job=self.new_job('provisional-first-edit');self.assertEqual(read(job/'job.json')['context']['style_status'],'provisional');self.assertEqual(read(job/'context/Signature Style/profile.json')['approval_evidence'],'');self.assertEqual(read(job/'job.json')['approvals'],{})
   profile['status']='approved';write(path,profile);self.cli('new-job','false-style-acceptance','--source',self.source);self.cli('context','false-style-acceptance',ok=False)
  finally:write(path,original)

 def test_35_standing_library_permission_freeze_and_revocation(self):
  source=self.new_job('policy-source');part=source/'parts/pulse';part.mkdir();(part/'motion.js').write_text('function pose(t){return {x:t}}')
  self.run_cli('motion-library.py','save',source.name,'--source','parts/pulse','--id','policy-pulse','--name','Policy pulse','--purpose','Synthetic pulse','--note','Synthetic creator: save this pulse, no blanket reuse permission.')
  asset=self.run_cli('media-library.py','add',self.source).stdout.strip();before=self.new_job('before-reuse-permission')
  self.run_cli('motion-library.py','policy','--reuse','automatic','--note','Synthetic creator standing request: use relevant saved animations.')
  self.run_cli('media-library.py','policy','--reuse','automatic','--note','Synthetic creator standing request: use relevant library B-roll.')
  self.run_cli('motion-library.py','stage','policy-pulse','--job',before.name,ok=False);self.run_cli('media-library.py','stage',asset,'--job',before.name,ok=False)
  permitted=self.new_job('standing-reuse-permission');self.run_cli('motion-library.py','stage','policy-pulse','--job',permitted.name);self.run_cli('media-library.py','stage',asset,'--job',permitted.name)
  self.assertEqual(read(permitted/'assets/animations/policy-pulse.json')['usage_authorization']['basis'],'standing-instruction');self.assertEqual(read(permitted/'assets/broll'/(asset+'.mp4.json'))['usage_authorization']['basis'],'standing-instruction')
  self.run_cli('motion-library.py','policy','--reuse','suggest','--note','Synthetic creator: suggest animations first again.');self.run_cli('media-library.py','policy','--reuse','provided-or-requested','--note','Synthetic creator: ask before older footage again.')
  self.run_cli('motion-library.py','stage','policy-pulse','--job',permitted.name,'--as','another-pulse',ok=False);self.run_cli('media-library.py','stage',asset,'--job',permitted.name,ok=False)

 def test_36_job_palette_changes_render_inputs_without_publishing_creator_style(self):
  job=self.new_job('authored-palette');profile=sha(self.kit/'Signature Style/profile.json')
  self.assertTrue((job/'context/Setup/references/construction.md').is_file());self.assertTrue((job/'context/Setup/workflows/motion-language/optical-glass.js').is_file())
  self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic fixture rough-cut approval')
  self.run_cli('recipes.py','plan',job.name,'--treatment','light','--brief','A vivid original palette with supplied footage.')
  cfg=read(job/'recipe.json');cfg['design']['palette']={'background':'#102D42','ink':'#E9F5F7','accent':'#CAFA57','secondary':'#397CDB'};write(job/'recipe.json',cfg)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic fixture job-only art direction')
  self.run_cli('recipes.py','build',job.name,'--mode','opening');html=(job/'opening-preview/index.html').read_text()
  self.assertIn('#102D42',html);self.assertIn('#CAFA57',html);self.assertEqual(sha(self.kit/'Signature Style/profile.json'),profile)
  cfg['design']['palette']['accent']='#FF6644';write(job/'recipe.json',cfg);self.cli('check-stage',job.name,'opening',ok=False)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic fixture changed art direction')
  cfg['design']['palette']['accent']='red;display:none';write(job/'recipe.json',cfg)
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic invalid color validation fixture')
  self.run_cli('recipes.py','build',job.name,'--mode','opening',ok=False)

 def test_37_phrase_caption_default_and_creator_presentation_overrides(self):
  import importlib.util,re
  spec=importlib.util.spec_from_file_location('caption_presentation',self.setup/'scripts/craft.py');craft=importlib.util.module_from_spec(spec);spec.loader.exec_module(craft)
  profile=read(self.kit/'Signature Style/profile.json')
  self.assertEqual(craft.caption_options(profile,{}),{'reveal':'phrase','single_line':True,'words_per_group':4})
  saved=json.loads(json.dumps(profile));saved['caption_preferences'].update(reveal='progressive',single_line=False,words_per_group=6)
  self.assertEqual(craft.caption_options(saved,{}),{'reveal':'progressive','single_line':False,'words_per_group':6})
  self.assertEqual(craft.caption_options(saved,{'caption_layout':{'reveal':'word','words_per_group':1}}),{'reveal':'word','single_line':False,'words_per_group':1})
  job=self.new_job('phrase-captions');self.cli('approve',job.name,'rough-cut','--artifact',f'outputs/{job.name}.mp4','--note','Synthetic fixture rough-cut approval')
  self.run_cli('recipes.py','plan',job.name,'--treatment','light','--brief','Quick captions using the default complete phrases.')
  self.cli('approve',job.name,'direction','--artifact','creative-plan.md','--note','Synthetic fixture phrase captions')
  self.run_cli('recipes.py','build',job.name,'--mode','opening');markup=(job/'opening-preview/index.html').read_text()
  settings=json.loads(re.search(r'const RECIPE=(.*?);\n',markup).group(1));self.assertEqual(settings['captionOptions']['reveal'],'phrase');self.assertTrue(settings['captionOptions']['single_line'])
  self.assertIn('complete short phrase',(job/'context/brief.md').read_text());self.assertIn('one line',(job/'context/brief.md').read_text())

 def test_38_motion_language_is_core_and_portable(self):
  job=self.new_job('core-motion-language');brief=(job/'context/brief.md').read_text()
  self.assertIn('Core Motion Language',brief)
  for name in ['motion-language.md','motion-examples.md']:
   self.assertTrue((job/'context/references'/name).is_file(),name)
  for name in ['motion-language/measured-motion.md','motion-language/README.md']:
   self.assertTrue((job/'context/Setup/references'/name).is_file(),name)
  self.assertEqual({p.name for p in (self.setup/'workflows').iterdir() if p.is_dir()},{'motion-language'})
  self.assertTrue((self.setup/'scripts/motion-builder.py').is_file())
  runtime=(job/'context/workflows/motion-language/motion.js').read_text();self.assertIn('root.MotionLanguage=api',runtime)

 def test_39_effect_pacing_is_portable_and_available_through_lookup(self):
  import math
  cards=read(self.setup/'recipes/effects-catalog.json')['effects'];by_id={c['id']:c for c in cards}
  self.assertEqual(len(by_id),61)
  for card in cards:
   pace=card['pacing']
   for field in ['basis','trigger','coordination','faster','slower','sound','verify']:self.assertTrue(pace[field].strip(),(card['id'],field))
   self.assertGreaterEqual(len(pace['phases']),2)
   for phase in pace['phases']:
    self.assertTrue(phase['action']);self.assertTrue(phase['instruction']);bounds=phase['seconds']
    self.assertEqual(len(bounds),2)
    self.assertTrue(all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) and v>0 for v in bounds))
    self.assertLessEqual(bounds[0],bounds[1])
   for path in pace['construction_references']:self.assertTrue((self.kit/path).is_file(),path)
   page=self.kit/'Recipes/effects'/f"{card['id']}.md"
   self.assertTrue(page.is_file())
  for name,key,ident in [('recipes/motion-directions.json','directions','id'),('references/effects.json','effects','key')]:
   for item in read(self.setup/name)[key]:
    self.assertEqual(item['pacing'],by_id[item[ident]]['pacing'],item[ident])
  for ident in ['notification-stack','headline-highlight','interface-heat-and-fragments']:
   returned=json.loads(self.run_cli('effects.py','show',ident).stdout)
   self.assertEqual(returned['pacing'],by_id[ident]['pacing'])

if __name__=='__main__':unittest.main()
