"""Reanalysis R1 (stage-two completion): integrity check of the coordinator's
retained full-v1 outputs.  Reads only; recomputes the summary from
per_start.jsonl and compares it with summary.json and the manifest hashes.

  python3 -I /work/stage2/reanalysis/verify_outputs.py
"""
import collections
import hashlib
import json
import sys

W = '/work'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


man = json.load(open(W + '/coordinator-provenance/manifest.json'))
ok = True
for rel, d in man['files'].items():
    got = sha(W + '/' + rel)
    print('manifest', rel, 'OK' if got == d['sha256_raw'] else 'MISMATCH ' + got)
    ok &= got == d['sha256_raw']
for rel, h in man['trace_sha256_raw'].items():
    got = sha(W + '/coordinator-provenance/' + rel)
    print('trace', rel, 'OK' if got == h else 'MISMATCH ' + got)
    ok &= got == h

recs = [json.loads(l) for l in open(W + '/full-v1/per_start.jsonl')]
idx = [r['i'] for r in recs]
print('records', len(recs), 'unique i', len(set(idx)), 'i range', min(idx), max(idx),
      'contiguous', idx == list(range(len(recs))))
fens = [r['fen'] for r in recs]
print('unique fens', len(set(fens)))
flags = collections.Counter(x for r in recs for x in r['flags'])
labels = collections.Counter(x for r in recs for x in r['labels'])
succ = [r for r in recs if r['success']]
fifty = sum(r['fifty'] for r in recs)
hs = [r['hW'] for r in succ]
dist = collections.Counter(hs)
summ = json.load(open(W + '/full-v1/summary.json'))
print('success', len(succ), 'fifty', fifty, 'hW None', sum(r['hW'] is None for r in recs))
print('flags', dict(sorted(flags.items())))
print('labels', dict(labels))
print('max', max(hs), 'mean', sum(hs) / len(hs), 'min', min(hs))
checks = [
    ('examined', summ['examined_starts'] == len(recs)),
    ('success', summ['success_starts'] == len(succ)),
    ('flags', summ['starts_per_flag'] == dict(sorted(flags.items()))),
    ('labels', summ['starts_per_label'] == dict(labels)),
    ('max', summ['all_start_max_L'] == max(hs)),
    ('mean', abs(summ['all_start_mean_L'] - sum(hs) / len(hs)) < 1e-12),
    ('dist', {int(k): v for k, v in summ['success_L_distribution'].items()} == dict(dist)),
]
for n, c in checks:
    print('summary', n, 'OK' if c else 'MISMATCH')
    ok &= c
# starts reaching L = max, and the shortest
print('starts with L=36:', dist[36], ' L=2 starts:', [r['fen'] for r in recs if r['hW'] == 2])
# per-start flags combinations
combo = collections.Counter(tuple(r['flags']) for r in recs)
for k, v in combo.most_common():
    print('flag combination', v, k)
ch = [json.loads(l) for l in open(W + '/full-v1/chunks.jsonl')]
nf = collections.Counter()
for c in ch:
    nf.update(c['node_findings'])
print('chunks', len(ch), 'starts in chunks', sum(c['starts'] for c in ch),
      'sum nodes', sum(c['nodes'] for c in ch), 'max nodes', max(c['nodes'] for c in ch),
      'cyclic components', sum(c['cyclic_components'] for c in ch),
      'rep_pairs', sum(c['rep_pairs'] for c in ch), 'node_findings', dict(nf))
print('ALL INTEGRITY CHECKS OK' if ok else 'INTEGRITY PROBLEM')
sys.exit(0 if ok else 1)
