"""Retain actual isolated execution outputs, compressing large originals losslessly."""
import argparse
import datetime
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


def stream_hash(stream):
    digest = hashlib.sha256()
    while block := stream.read(1024 * 1024):
        digest.update(block)
    return digest.hexdigest()


def file_hash(path):
    with path.open('rb') as stream:
        return stream_hash(stream)


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('label')
parser.add_argument('destination', type=Path)
args = parser.parse_args()
assert args.label.replace('-', '').isalnum()
repo = Path(subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip())
destination = args.destination.resolve()
destination.relative_to(repo / 'decisions' / 'evidence')
base = Path('/home/danie/independent-reviews/gemini-2026-11-01-6255fe1-krk-half-restricted/executions')
execution = base / args.label
record_file = execution / 'execution.json'
record = json.loads(record_file.read_text())
assert 'finished_utc' in record and ('exit_code' in record or 'coordinator_exception' in record)
assert record['source_bytes_unchanged'] is True
destination.mkdir(parents=True, exist_ok=False)
shutil.copyfile(record_file, destination / 'execution.json')
retained = {}
for name, identity in record['outputs'].items():
    original = execution / name
    original.resolve().relative_to(execution.resolve())
    assert original.stat().st_size == identity['bytes'], name
    assert file_hash(original) == identity['sha256_raw'], name
    compressed = identity['bytes'] >= 8 * 1024 * 1024
    relative = name + ('.gz' if compressed else '')
    target = destination / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    if compressed:
        with original.open('rb') as source, target.open('wb') as raw:
            with gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as archive:
                shutil.copyfileobj(source, archive, 1024 * 1024)
        with gzip.open(target, 'rb') as replay:
            assert stream_hash(replay) == identity['sha256_raw'], name
    else:
        shutil.copyfile(original, target)
        assert file_hash(target) == identity['sha256_raw'], name
    retained[name] = {
        'original_bytes': identity['bytes'], 'original_sha256_raw': identity['sha256_raw'],
        'retained_file': relative, 'lossless_gzip': compressed,
        'retained_bytes': target.stat().st_size, 'retained_sha256_raw': file_hash(target),
        'decoded_identity_verified': True,
    }
collection = {
    'collected_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'original_execution_directory': str(execution),
    'source_commit': record['source_commit'], 'source_snapshot': record['snapshot'],
    'original_execution_record_sha256_raw': file_hash(record_file),
    'collector_sha256_raw': file_hash(Path(__file__)),
    'original_logs_not_recreated': True, 'outputs': retained,
}
(destination / 'collection.json').write_text(json.dumps(collection, indent=2) + '\n')
print('Retained', len(retained), 'actual execution outputs; decoded identities verified.')
