"""Losslessly store large TSV/JSONL output using reproducible gzip members small enough for ordinary Git."""
from pathlib import Path
import sys,gzip,hashlib,json
src=Path(sys.argv[1]);dst=Path(sys.argv[2]);dst.mkdir(parents=True,exist_ok=False)
sha=hashlib.sha256();members=[]
with src.open('rb') as f:
 for i,chunk in enumerate(iter(lambda:f.read(32*1024**2),b'')):
  sha.update(chunk); packed=gzip.compress(chunk,compresslevel=6,mtime=0)
  name='part-%04d.gz'%i;(dst/name).write_bytes(packed)
  members.append(dict(file=name,raw_bytes=len(chunk),gzip_bytes=len(packed),gzip_sha256=hashlib.sha256(packed).hexdigest()))
(dst/'index.json').write_text(json.dumps(dict(original=src.name,bytes=src.stat().st_size,sha256=sha.hexdigest(),members=members,reconstruct='gzip -dc part-*.gz > '+src.name),indent=2)+'\n')
