// Select the local Python first, then a usable system interpreter; no shell needed.
const {spawnSync} = require('node:child_process');
const path = require('node:path');
const fs = require('node:fs');
const root = path.resolve(__dirname, '..');
const venv = path.join(root, '.venv', process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python');
const candidates = [];
if (fs.existsSync(venv)) candidates.push([venv]);
candidates.push(...(process.platform === 'win32' ? [['py', '-3'], ['python']] : [['python3'], ['python']]));
for (const [exe, ...prefix] of candidates) {
  const probe = spawnSync(exe, [...prefix, '-c', 'import sys; assert sys.version_info >= (3,10)'], {encoding:'utf8', windowsHide:true});
  if (probe.status !== 0) continue;
  const result = spawnSync(exe, [...prefix, ...process.argv.slice(2)], {cwd:root, stdio:'inherit'});
  if (result.error) { console.error(result.error.message); process.exit(1); }
  process.exit(result.status ?? 1);
}
console.error('Python 3.10+ is needed to begin setup. Ask your editor to install Python, then resume. On Windows: winget install --id Python.Python.3.12 -e');
process.exit(1);
