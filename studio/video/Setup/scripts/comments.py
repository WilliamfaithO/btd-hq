#!/usr/bin/env python3
"""Comment boxes for the storyboard and beat-by-beat review pages.

`open <job>` serves the job's storyboard/ and review/ pages on this computer only (127.0.0.1) and
saves each beat's comment into <page>/comments.json as the creator types. The creator then tells the
chat they are done; `read <job>` prints the comments for the editor. Beats with no comment are fine as is.
"""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import argparse, json, sys, threading, time, webbrowser
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ('storyboard', 'review')
LIMIT = 200_000

# Injected into each page: one box per <section data-beat="N">, plus a general box. Saved on typing.
SNIPPET = r"""
<style>.cm{margin-top:14px}.cm textarea{width:100%;min-height:74px;box-sizing:border-box;font:15px/1.4 system-ui,sans-serif;padding:10px;border:1px solid #c9cec9;border-radius:8px;background:#fff}
.cm small{color:#5b6166;display:block;margin-top:4px}.cm-bar{position:sticky;top:0;z-index:5;background:#202124;color:#fff;padding:10px 24px;font:15px/1.4 system-ui,sans-serif}@media print{.cm,.cm-bar{display:none}}</style>
<script>(function(){
 const page=document.body.dataset.page,version=document.body.dataset.version,live=location.protocol.startsWith('http'),key='comments-'+page+'-'+version;
 let state={beats:{},general:''},timer=null;
 const bar=document.createElement('div');bar.className='cm-bar';bar.textContent=live?'Type notes under any beat. They save automatically. When you are done, tell the chat “done”.':'Opened as a file: notes stay in this browser. Ask the editor to open the page with comments.py so they save to the project.';document.body.prepend(bar);
 function status(t){document.querySelectorAll('.cm small.s').forEach(s=>s.textContent=t)}
 function save(){clearTimeout(timer);timer=setTimeout(()=>{if(!live){try{localStorage.setItem(key,JSON.stringify(state))}catch(e){};return}
  fetch('/comments?page='+page+'&version='+version,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(state)}).then(r=>status(r.ok?'Saved':'Not saved — is the page server still running?')).catch(()=>status('Not saved — is the page server still running?'))},400)}
 function box(target,label,get,set){const d=document.createElement('div');d.className='cm';d.innerHTML='<b>'+label+'</b><textarea placeholder="Leave blank if this looks right"></textarea><small class="s"></small>';const t=d.querySelector('textarea');t.value=get()||'';t.addEventListener('input',()=>{set(t.value);status('Saving…');save()});target.appendChild(d)}
 function build(){document.querySelectorAll('section[data-beat]').forEach(s=>box(s,'Your notes on beat '+s.dataset.beat,()=>state.beats[s.dataset.beat],v=>{state.beats[s.dataset.beat]=v}));
  box(document.querySelector('header'),'Notes on the whole edit',()=>state.general,v=>{state.general=v})}
 const load=live?fetch('comments.json?'+Date.now()).then(r=>r.ok?r.json():null).catch(()=>null):Promise.resolve((()=>{try{return JSON.parse(localStorage.getItem(key))}catch(e){return null}})());
 load.then(saved=>{if(saved&&String(saved.version)===String(version))state={beats:saved.beats||{},general:saved.general||''};build()});
})();</script>
"""


def job_path(name):
    job = (ROOT.parent / 'Projects' / name).resolve()
    if job.parent != ROOT.parent / 'Projects' or not job.is_dir(): raise ValueError('Unknown job.')
    return job


def inject(html, page, version):
    return html.replace('<body>', f'<body data-page="{page}" data-version="{version}">', 1).replace('</body>', SNIPPET + '</body>', 1)


def read(job, page=None):
    found = []
    for name in ([page] if page else PAGES):
        p = job / name / 'comments.json'
        if p.is_file(): found.append((name, json.loads(p.read_text(encoding='utf-8'))))
    return found


def serve(job, port=0, open_browser=True):
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *a, **k): super().__init__(*a, directory=str(job), **k)
        def log_message(self, *a): pass
        def _page(self):
            return self.path.split('?')[0].strip('/').split('/')[0]
        def do_GET(self):
            if self._page() not in PAGES: return self.send_error(404)
            path = Path(self.translate_path(self.path)); rng = self.headers.get('Range', '')
            if not (rng.startswith('bytes=') and path.is_file()): return super().do_GET()
            # Byte ranges let the page's video seek straight to a beat.
            size = path.stat().st_size; a, _, b = rng[6:].split(',')[0].partition('-')
            start = int(a) if a else max(0, size - int(b)); end = min(size - 1, int(b)) if a and b else size - 1
            if start >= size: return self.send_error(416)
            self.send_response(206); self.send_header('Content-Type', self.guess_type(str(path))); self.send_header('Accept-Ranges', 'bytes')
            self.send_header('Content-Range', f'bytes {start}-{end}/{size}'); self.send_header('Content-Length', str(end - start + 1)); self.end_headers()
            with open(path, 'rb') as f:
                f.seek(start); left = end - start + 1
                while left > 0:
                    chunk = f.read(min(1 << 20, left))
                    if not chunk: break
                    try: self.wfile.write(chunk)
                    except (BrokenPipeError, ConnectionResetError): return
                    left -= len(chunk)
        def do_POST(self):
            q = dict(x.split('=', 1) for x in self.path.partition('?')[2].split('&') if '=' in x)
            page, size = q.get('page'), int(self.headers.get('Content-Length') or 0)
            if not self.path.startswith('/comments') or page not in PAGES or not 0 < size <= LIMIT: return self.send_error(400)
            try: data = json.loads(self.rfile.read(size))
            except ValueError: return self.send_error(400)
            beats = {str(k): str(v)[:5000] for k, v in (data.get('beats') or {}).items() if str(k).isdigit()}
            record = {'version': q.get('version'), 'beats': beats, 'general': str(data.get('general') or '')[:5000], 'updated': datetime.now(timezone.utc).isoformat(timespec='seconds')}
            (job / page / 'comments.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
            self.send_response(204); self.end_headers()
    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    pages = [p for p in PAGES if (job / p / 'index.html').is_file()]
    if not pages: raise ValueError('Build the storyboard (or beat review) first.')
    urls = [f'http://127.0.0.1:{server.server_address[1]}/{p}/index.html' for p in pages]
    print(json.dumps({'pages': urls, 'comments': [str(job / p / 'comments.json') for p in pages], 'stop': 'Ctrl-C'}), flush=True)
    if open_browser:
        threading.Thread(target=lambda: (time.sleep(.4), webbrowser.open(urls[-1])), daemon=True).start()
    server.serve_forever()


def main():
    p = argparse.ArgumentParser(description=__doc__); sub = p.add_subparsers(dest='action', required=True)
    s = sub.add_parser('open'); s.add_argument('job'); s.add_argument('--port', type=int, default=0); s.add_argument('--no-browser', action='store_true')
    s = sub.add_parser('read'); s.add_argument('job'); s.add_argument('--page', choices=PAGES)
    a = p.parse_args(); job = job_path(a.job)
    if a.action == 'open': return serve(job, a.port, not a.no_browser)
    found = read(job, a.page)
    if not found: return print('No comments saved yet.')
    for page, data in found:
        manifest = job / page / 'manifest.json'; beats = json.loads(manifest.read_text(encoding='utf-8')).get('beats', []) if manifest.is_file() else []
        lines = {str(b.get('beat')): b.get('line', '') for b in beats}
        print(f"{page} v{data.get('version')} (saved {data.get('updated')}):")
        if data.get('general', '').strip(): print('  Whole edit:', data['general'].strip())
        notes = {k: v.strip() for k, v in data.get('beats', {}).items() if v.strip()}
        for k in sorted(notes, key=int): print(f"  Beat {k} — “{lines.get(k, '')}”: {notes[k]}")
        print(f"  {len(beats) - len(notes) if beats else 0} other beats: no notes (keep as is).")


if __name__ == '__main__':
    try: main()
    except (ValueError, OSError, KeyError) as e: sys.exit(str(e))
    except KeyboardInterrupt: pass
