from pathlib import Path
import re
r=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow/profile')
for p in r.rglob('cli-*.log'):
 for line in p.read_text(errors='replace').splitlines():
  if re.search(r'quota.*(exhaust|exceed)|RESOURCE_EXHAUSTED|status.{0,15}429|HTTP.{0,10}429|too many requests|rate.limit',line,re.I):
   print(p.name,re.sub(r'[A-Za-z0-9_\-]{40,}','[REDACTED]',line)[:1500])
