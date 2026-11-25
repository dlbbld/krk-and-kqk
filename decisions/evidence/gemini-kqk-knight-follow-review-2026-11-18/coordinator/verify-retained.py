"""Check retained hashes against Git blobs, including cited execution sources."""
from pathlib import Path
import hashlib,json,subprocess
root=Path('decisions/evidence/gemini-kqk-knight-follow-review-2026-11-18')
proc=subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
cache={};checked=0;source_checks=0;snapshots=0
def digest(ref):
 if ref in cache:return cache[ref]
 proc.stdin.write((ref+'\n').encode());proc.stdin.flush()
 header=proc.stdout.readline().decode().strip().split()
 assert len(header)==3 and header[1]=='blob',(ref,header)
 data=proc.stdout.read(int(header[2]));assert proc.stdout.read(1)==b'\n'
 value=hashlib.sha256(data).hexdigest();cache[ref]=value;return value
try:
 for manifest in sorted(root.glob('*/manifest.json')):
  data=json.loads(manifest.read_text())
  files=data.get('files')
  if not isinstance(files,dict):continue
  snapshots+=1
  for name,entry in files.items():
   if 'sha256_raw' in entry:
    path=manifest.parent/'work'/name;expected=entry['sha256_raw']
   else:
    path=manifest.parent/name;expected=entry['stored_sha256']
   actual=digest('HEAD:'+path.as_posix());assert actual==expected,(str(path),expected,actual)
   checked+=1
  if data.get('coordinator_execution'):
   status=json.loads((manifest.parent/'status.json').read_text())
   assert status.get('source_unchanged') is True,status
   for name,expected in status['source_sha256_raw'].items():
    source=root/status['source_snapshot']/'work'/name
    actual=digest(status['source_commit']+':'+source.as_posix())
    assert actual==expected,(str(source),expected,actual)
    source_checks+=1
 print(json.dumps({'snapshots':snapshots,'retained_files_verified_against_HEAD':checked,'cited_execution_sources_reconstructed':source_checks,'all_hashes_match':True},indent=2))
finally:
 proc.stdin.close();proc.wait()
