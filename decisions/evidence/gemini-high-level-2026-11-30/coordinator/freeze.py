"""Coordinator snapshot. Run only once the independent review has finished."""
from datetime import datetime,timezone
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib,json,sys
base=Path('/var/tmp/gemini-high-level-d3de1c19-nov30')
key=sys.argv[1]
assert key in ('krk-half','krk-quarter','kqk-knight-follow')
co=base/'coordinator'
run=base/key
dest=co/'frozen'/key
dest.mkdir(parents=True, exist_ok=False)
def digest(p):
 with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def stage(src,prefix):
 result={}
 for p in sorted(src.rglob('*')):
  if p.is_symlink(): raise ValueError(f'Unexpected symlink {p}')
  if p.is_dir(): continue
  rel=p.relative_to(src)
  if prefix=='work' and rel.parts[0] in ('prompt.md','method.md','companion','chess'):
   assert p.stat().st_size==0, rel
   continue  # underlying mount point; packet files are frozen under input
  t=dest/prefix/rel
  t.parent.mkdir(parents=True,exist_ok=True)
  sha=digest(p)
  copyfile(p,t)
  if sha!=digest(t) or sha!=digest(p): raise ValueError(f'Changed during freeze {rel}')
  result[rel.as_posix()]=sha
 return result
i=stage(run/'input','input')
w=stage(run/'work','work')
assert i==json.loads((co/f'glossary-{key}-packet'/'manifest.json').read_text())['packet_sha256']
for name in ('per-start.tsv','reached.tsv','companion-review.md','text-gaps.md','measurement.md','access.md'):
 assert name in w and (dest/'work'/name).stat().st_size>0, name
report={'method':key,'candidate':'d3de1c1993860e82c3d9f09019481f18ebd8e2f2','utc':datetime.now(timezone.utc).isoformat(),'input_sha256':i,'reviewer_work_sha256':w}
(dest/'freeze.json').write_text(json.dumps(report,indent=2)+'\n')
print(key, len(i),len(w),digest(dest/'freeze.json'))
