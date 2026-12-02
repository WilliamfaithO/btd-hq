#!/usr/bin/env python3
"""Portable checks for the existing silent-failure classes; no creative changes."""
from pathlib import Path
import re
import sys

def check(targets):
    files=[]
    for target in targets:
        p=Path(target)
        files.extend(sorted(p.rglob('*.html')) if p.is_dir() else [p] if p.is_file() else [])
    problems=[]
    for p in files:
        text=p.read_text(encoding='utf-8',errors='replace')
        patterns=[(r'\.(?:to|from|fromTo|set)\(\s*\[\s*[\"\x27]','GSAP array targets'),
                  (r'repeat\s*:\s*-1','Infinite repeat'),(r'id="root"','Generic root id')]
        for pattern,message in patterns:
            for match in re.finditer(pattern,text):problems.append(f'{p}:{text.count(chr(10),0,match.start())+1}: {message}')
        for tag in re.findall(r'<(?:video|audio|img)\b[^>]*>',text,re.S):
            if 'data-start=' in tag:
                cls=re.search(r'class\s*=\s*[\"\x27]([^\"\x27]*)[\"\x27]',tag)
                if not cls or 'clip' not in cls[1].split():problems.append(f'{p}: timed media without class="clip"')
        if 'cards' in p.parts and re.search(r'(?:const|let|var)\s+tl\b',text) and not re.search(r'\(\s*function|\(\s*\(\s*\)\s*=>',text):
            problems.append(f'{p}: card script is not IIFE-wrapped')
    return files,problems

if __name__=='__main__':
    files,errors=check(sys.argv[1:] or ['compositions','index.html'])
    for error in errors:print(error)
    print('check-gotchas: '+('FAILED' if errors else f'clean ({len(files)} files)'))
    sys.exit(bool(errors))
