"""Validate retained paired-comparison output integrity, not chess equivalence.

The frozen paired walker and its controls establish the comparison. This checks
the transport identities, counters and every retained mismatch against its summary.
"""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()


def check(collection_dir, snapshot):
    collection = json.loads((collection_dir / 'collection.json').read_text())
    execution = json.loads((collection_dir / 'execution.json').read_text())
    manifest = json.loads((snapshot / 'manifest.json').read_text())
    assert execution['exit_code'] == 0 and execution['source_bytes_unchanged']
    assert execution['network_isolated'] and not execution['profile_or_credentials_mounted']
    assert execution['manifest_sha256_raw'] == digest(snapshot / 'manifest.json')
    for name, identity in manifest['files'].items():
        assert execution['source_sha256_raw'][name] == identity['sha256_raw']
    originals = {}
    for logical, identity in collection['outputs'].items():
        path = collection_dir / identity['retained_file']
        assert digest(path) == identity['retained_sha256_raw'], logical
        opener = gzip.open if identity['retained_file'].endswith('.gz') and not logical.endswith('.gz') else open
        raw_hash, size = hashlib.sha256(), 0
        with opener(path, 'rb') as stream:
            while block := stream.read(1024 * 1024):
                raw_hash.update(block); size += len(block)
        assert raw_hash.hexdigest() == execution['outputs'][logical]['sha256_raw'], logical
        assert size == execution['outputs'][logical]['bytes'], logical
        originals[logical] = (path, opener)
    summary_name = next(n for n in originals if n.endswith('/comparison-summary.json'))
    state_name = next(n for n in originals if n.endswith('/comparison-states.jsonl'))
    path, opener = originals[summary_name]
    with opener(path, 'rt', encoding='utf-8') as stream:
        summary = json.load(stream)
    assert summary['checker_sha256_raw'] == manifest['files']['coordinator-paired-comparison.py']['sha256_raw']
    selector = 'selector_revised.py' if summary['mode'] == 'revised' else 'selector.py'
    assert summary['selector_sha256_raw'] == manifest['files'][selector]['sha256_raw']
    assert summary['author_binary_sha256_raw'] == manifest['files']['author-krk-daniel']['sha256_raw']
    counts, observed, rows = summary['counts'], Counter(), 0
    path, opener = originals[state_name]
    with opener(path, 'rt', encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line); rows += 1
            for issue in row.get('mismatches', []):
                observed[issue['kind']] += 1
            if row['turn'] == 'root_statistic' and not row['matched']:
                observed['root_longest_mismatch'] += 1
    assert rows == summary['states_rows']
    assert dict(observed) == summary['mismatch_counts']
    assert execution['outputs'][state_name]['sha256_raw'] == summary['states_sha256_raw']
    assert summary['roots'] == 175168 and summary['all_legal_roots_checked']
    assert counts['root_initial_memory_comparisons'] == summary['roots']
    assert counts['white_pairs'] == summary['known_white_pairs'] and summary['queue_exhausted']
    assert counts['candidate_set_comparisons'] == counts['white_pairs']
    assert counts['black_pairs'] > 0 and counts['black_reply_comparisons'] == counts['successor_memory_comparisons'] > 0
    if summary['complete_equivalence']:
        assert not observed and summary['all_author_states_covered']
        assert summary['author_states_covered'] == summary['author_states_total']
        assert counts['unpaired_author_contexts'] == counts['unpaired_independent_contexts'] == 0
        assert summary['mode'] == 'revised' and counts['root_longest_comparisons'] == summary['roots']
    return {'passed': True, 'scope': __doc__, 'mode': summary['mode'],
            'complete_equivalence_reported_by_frozen_walker': summary['complete_equivalence'],
            'retained_rows_checked': rows, 'observed_mismatch_counts': dict(observed),
            'summary_sha256_raw': digest(originals[summary_name][0]),
            'validator_sha256_raw': digest(Path(__file__))}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('collection', type=Path)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.collection, args.snapshot)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result))
