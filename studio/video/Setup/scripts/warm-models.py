#!/usr/bin/env python3
"""Download and load the models during onboarding; no token/API required."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import json, os
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
os.environ.setdefault('HF_HOME',str(ROOT/'.setup/models'))
os.environ.setdefault('TORCH_HOME',str(ROOT/'.setup/torch'))
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.setup/matplotlib'))
import whisperx
print('Loading large-v3 locally on CPU/int8...',flush=True)
asr=whisperx.load_model('large-v3','cpu',compute_type='int8',language='en')
print('Loading English word alignment...',flush=True)
alignment,metadata=whisperx.load_align_model(language_code='en',device='cpu')
# Exercise actual transcription/alignment on short synthetic silence; content QA happens on real speech.
import numpy as np
result=asr.transcribe(np.zeros(16000,dtype=np.float32),batch_size=1,language='en')
whisperx.align(result.get('segments',[]),alignment,metadata,np.zeros(16000,dtype=np.float32),'cpu',return_char_alignments=False)
(ROOT/'.setup').mkdir(exist_ok=True)
(ROOT/'.setup/models-ready.json').write_text(json.dumps({'asr':'large-v3','alignment':'en','whisperx':'3.8.6','loaded':True},indent=2)+'\n', encoding='utf-8')
print('Speech environment ready. Silence smoke check is not a transcription-accuracy test.',flush=True)
