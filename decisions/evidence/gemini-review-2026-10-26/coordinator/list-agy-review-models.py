"""Inventory models using the existing isolated reviewer sign-in; no inference call."""
import json
from pathlib import Path
import subprocess
base=Path('/home/danie/independent-reviews/gemini-2026-10-26-2d007c8')
initial=json.loads((base/'coordinator/kqk-half/reading-access.json').read_text())
command=initial['command'][:]
index=next(i for i,arg in enumerate(command) if arg.endswith('/agy') and i>command.index('--clearenv'))
command=command[:index+1]+['models']
result=subprocess.run(command,text=True,capture_output=True)
print(result.stdout);print(result.stderr);raise SystemExit(result.returncode)
