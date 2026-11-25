from pathlib import Path
import json,subprocess,hashlib
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow'); c=r/'coordinator'
b=Path('/home/danie/codex-verification/agy-cli/1.4.7/agy')
v=subprocess.run([str(b),'--version'],capture_output=True,text=True)
h=subprocess.run([str(b),'--help'],capture_output=True,text=True)
(c/'cli-capabilities.json').write_text(json.dumps({'version_stdout':v.stdout,'version_stderr':v.stderr,'binary_sha256':hashlib.sha256(b.read_bytes()).hexdigest(),'help':h.stdout+h.stderr},indent=2))
s=r/'profile/.gemini/antigravity-cli/settings.json'; obj=json.loads(s.read_text());obj['model']='Gemini 4 Argon (High)';s.write_text(json.dumps(obj,indent=2))
print('CLI version',v.stdout.strip(),v.stderr.strip())
