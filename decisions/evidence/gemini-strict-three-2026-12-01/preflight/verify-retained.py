"""Verify retained snapshot and output SHA-256 receipts. Run from any directory."""
import argparse, gzip, hashlib, json
from pathlib import Path

def hash_file(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source,'sha256').hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('method',choices=['krk-half','krk-quarter','kqk-knight-follow'])
    root=Path(__file__).resolve().parents[1]/parser.parse_args().method
    sealed=outputs=0
    for receipt in sorted(root.glob('*/SHA256SUMS')):
        for line in receipt.read_text().splitlines():
            expected,name=line.split('  ',1)
            assert hash_file(receipt.parent/name)==expected,(receipt,name)
            sealed+=1
    for manifest in sorted(root.glob('*/outputs-manifest.json')):
        for entry in json.loads(manifest.read_text())['files']:
            source=manifest.parent/entry['path']
            if source.is_file():
                digest=hash_file(source)
                size=source.stat().st_size
            else:
                parts=source.with_name(source.name+'.gzip')
                index=json.loads((parts/'index.json').read_text())
                stream_hash=hashlib.sha256()
                size=0
                for member in index['members']:
                    packed=parts/member['file']
                    assert hash_file(packed)==member['gzip_sha256'],packed
                    assert packed.stat().st_size==member['gzip_bytes'],packed
                    chunk=gzip.decompress(packed.read_bytes())
                    assert len(chunk)==member['raw_bytes'],packed
                    size+=len(chunk)
                    stream_hash.update(chunk)
                digest=stream_hash.hexdigest()
                assert (digest,size)==(index['sha256'],index['bytes']),parts
            assert (digest,size)==(entry['sha256'],entry['bytes']),source
            outputs+=1
    assert sealed and outputs
    print(f'{root.name}: verified {sealed} snapshot entries and {outputs} original output files.')
if __name__=='__main__':
    main()
