#!/usr/bin/env python3
"""Measure where the creator's face is through the locked cut, so camera moves stay centered on it."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, hashlib, json, os, statistics, subprocess, sys, tempfile, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# YuNet face detector (MIT, OpenCV Zoo), downloaded at setup and verified; no weights ship in the ZIP.
MODEL_URL = 'https://huggingface.co/opencv/face_detection_yunet/resolve/3cc26e7f1014a5ee5d74a42acee58bafc9d0a310/face_detection_yunet_2023mar.onnx'
MODEL_SHA = '8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4'
MODEL = ROOT / '.setup/face/face_detection_yunet_2023mar.onnx'
STEP = .5
MAX_SAMPLES = 240


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(4 << 20), b''): h.update(b)
    return h.hexdigest()


def install(check=False):
    if MODEL.is_file() and sha(MODEL) == MODEL_SHA: return print('Face model ready.')
    if check: raise ValueError('Missing or changed face model. Ask the editor to resume setup.')
    MODEL.parent.mkdir(parents=True, exist_ok=True); temp = MODEL.with_suffix('.download')
    try:
        with urllib.request.urlopen(MODEL_URL, timeout=90) as r: temp.write_bytes(r.read())
        if sha(temp) != MODEL_SHA: raise ValueError('Face model checksum mismatch.')
        temp.replace(MODEL)
    finally: temp.unlink(missing_ok=True)
    print('Face model ready.')


def has_cv2():
    try:
        import cv2  # noqa: F401
        return True
    except ImportError:
        return False


def measure(video):
    import cv2
    if not MODEL.is_file(): raise ValueError('Face model missing. Ask the editor to resume setup.')
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
                            '-of', 'json', str(video)], capture_output=True, text=True, check=True)
    info = json.loads(probe.stdout); w, h = info['streams'][0]['width'], info['streams'][0]['height']; duration = float(info['format']['duration'])
    step = max(STEP, duration / MAX_SAMPLES); scale = min(1, 640 / max(w, h)); sw, sh = round(w * scale), round(h * scale)
    detector = cv2.FaceDetectorYN_create(str(MODEL), '', (sw, sh), .6)
    samples = []
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-vf', f'fps=1/{step},scale={sw}:{sh}', f'{tmp}/f%05d.png'], check=True)
        for i, frame in enumerate(sorted(Path(tmp).glob('f*.png'))):
            img = cv2.imread(str(frame)); _, faces = detector.detect(img)
            if faces is None or not len(faces): continue
            x, y, fw, fh = max((f[:4] for f in faces), key=lambda f: f[2] * f[3])
            samples.append({'t': round(i * step, 3), 'x': round(float(x + fw / 2) / sw, 4), 'y': round(float(y + fh / 2) / sh, 4), 'h': round(float(fh) / sh, 4)})
    return {'source_sha256': sha(video), 'step': step, 'samples': samples}


def load(job, base):
    """Face samples for the builder when they match the exact locked cut; otherwise none (frame center)."""
    p = Path(job) / 'face.json'
    if not p.is_file(): return []
    data = json.loads(p.read_text(encoding='utf-8'))
    return data['samples'] if data.get('source_sha256') == sha(base) else []


def run(job):
    video = job / 'outputs' / f'{job.name}.mp4'
    if not video.is_file(): raise ValueError('Approve the rough cut first; the face is measured on the locked cut.')
    if not has_cv2():
        venv = _platform_tools.venv_python()
        if not venv.is_file(): raise ValueError('Face measurement needs the setup environment. Ask the editor to resume setup.')
        out = subprocess.run([str(venv), str(Path(__file__)), job.name], capture_output=True, text=True)
        if out.returncode: raise ValueError(out.stderr.strip() or 'Face measurement failed.')
        return print(out.stdout.strip())
    data = measure(video); (job / 'face.json').write_text(json.dumps(data, indent=1) + '\n', encoding='utf-8')
    found = data['samples']
    if found: print(f"Face measured in {len(found)} frames: center {statistics.median(s['x'] for s in found):.2f} across, {statistics.median(s['y'] for s in found):.2f} down.")
    else: print('No face found; camera moves center on the frame instead.')


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('job', nargs='?'); p.add_argument('--install', action='store_true'); p.add_argument('--check', action='store_true')
    a = p.parse_args()
    if a.install or a.check: return install(check=a.check)
    if not a.job: p.error('Name the job.')
    job = (ROOT.parent / 'Projects' / a.job).resolve()
    if job.parent != ROOT.parent / 'Projects' or not job.is_dir(): raise ValueError('Unknown job.')
    run(job)


if __name__ == '__main__':
    try: main()
    except (ValueError, OSError, subprocess.CalledProcessError) as e: sys.exit(str(e))
