"""Per-start longest line L(s): author graph vs frozen independent measurement
(and, if given, the paired graph). Read-only on all inputs.

  author: krk_daniel --quarter graph  (node lines with root flag 1; value column)
  mine:   /work/full-v1/per_start.jsonl  (field hW, success)
  paired: <paired run>/paired-per-start.jsonl (optional)

Usage: python3 compare_L.py AUTHOR_GRAPH.tsv.gz OUT.json [PAIRED_PER_START.jsonl]
"""
import collections
import gzip
import hashlib
import json
import os
import sys

graph, out = sys.argv[1], sys.argv[2]
paired = sys.argv[3] if len(sys.argv) > 3 else None

author = {}
author_nodes = 0
source = None
with gzip.open(graph, 'rt') as f:
    for line in f:
        if line.startswith('source\t'):
            source = line.split('\t')[1].strip()
        if not line.startswith('node\t'):
            continue
        author_nodes += 1
        _, idx, root, failed, value, fen, mem = line.rstrip('\n').split('\t')
        if root == '1':
            assert fen not in author, fen
            author[fen] = None if value == '-' else int(value)

mine = {}
with open('/work/full-v1/per_start.jsonl') as f:
    for line in f:
        r = json.loads(line)
        mine[r['fen']] = r['hW'] if r['success'] else None

pair = {}
if paired:
    with open(paired) as f:
        for line in f:
            r = json.loads(line)
            pair[r['fen']] = r['paired_L']

res = {'inputs': {p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
                  for p in [graph, '/work/full-v1/per_start.jsonl'] + ([paired] if paired else [])},
       'harness_sha256': hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest(),
       'author_graph_source_id': source,
       'author_graph_nodes': author_nodes,
       'author_roots': len(author), 'mine_starts': len(mine),
       'start_sets_equal': set(author) == set(mine),
       'only_author': sorted(set(author) - set(mine))[:20],
       'only_mine': sorted(set(mine) - set(author))[:20]}
diff = [(fen, mine[fen], author[fen]) for fen in sorted(set(author) & set(mine))
        if mine[fen] != author[fen]]
res['per_start_L_compared'] = len(set(author) & set(mine))
res['per_start_L_mismatches_mine_vs_author'] = len(diff)
res['per_start_L_mismatch_examples'] = diff[:50]
for name, d in (('mine', mine), ('author', author)):
    vals = [v for v in d.values() if v is not None]
    res[name] = {'success': len(vals), 'max': max(vals), 'sum': sum(vals),
                 'distribution': {str(k): v for k, v in sorted(collections.Counter(vals).items())}}
if paired:
    pd = [(fen, pair.get(fen), author[fen]) for fen in sorted(author) if pair.get(fen) != author[fen]]
    res['paired_starts'] = len(pair)
    res['per_start_L_mismatches_paired_vs_author'] = len(pd)
    res['per_start_L_mismatches_paired_vs_mine'] = sum(1 for fen in mine if pair.get(fen) != mine[fen])
    res['paired_mismatch_examples'] = pd[:50]
json.dump(res, open(out, 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if not k.endswith('examples')
                  and k not in ('mine', 'author')}, indent=1))
