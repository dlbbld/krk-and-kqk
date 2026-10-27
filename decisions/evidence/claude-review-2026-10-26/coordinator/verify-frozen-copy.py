"""Verify raw and lossless-storage hashes of a copied Pro evidence snapshot."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
base=Path(sys.argv[1])
meta=json.loads((base/'manifest.json').read_text())
for name,item in meta['files'].items():
    path=base/'work'/item['stored_path']
    stored=hashlib.sha256(path.read_bytes()).hexdigest()
    assert stored==item.get('sha256_stored',item['sha256_raw']),name
    digest=hashlib.sha256();size=0
    opener=gzip.open if item['storage']=='gzip' else open
    with opener(path,'rb') as handle:
        while chunk:=handle.read(1024*1024):digest.update(chunk);size+=len(chunk)
    assert digest.hexdigest()==item['sha256_raw'] and size==item['bytes'],name
for name,expected in meta['trace_sha256_raw'].items():
    assert hashlib.sha256((base/'trace'/name).read_bytes()).hexdigest()==expected,name
print('Verified copied files:',len(meta['files']),'and all trace hashes')
