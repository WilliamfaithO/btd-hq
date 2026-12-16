#!/usr/bin/env python3
import subprocess
import sys
import platform_tools as pt

if len(sys.argv)<2:sys.exit('Job required.')
subprocess.run(pt.script_command('workflow.py','check-stage',sys.argv[1],'full'),check=True)
subprocess.run(pt.script_command('dated-render.py',*sys.argv[2:]),check=True)
