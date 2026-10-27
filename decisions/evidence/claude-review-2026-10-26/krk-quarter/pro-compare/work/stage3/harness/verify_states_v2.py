"""v2: Black-node successor lists compared as sorted sets (v1 compared list
order; the harness writes them in square order, the reply list in UCI order).

Independent re-check of comparison-states.jsonl (reads the file only).

Re-derives every comparison from the recorded fields instead of trusting the
'match' flags: candidate sets, rule labels (same mapping as stated in
comparison.md), memory classes, target memory, reply sets and each successor's
paired memory class. Checks closure: every referenced successor node is a
record in the file. Counts start records (my memory next=['enter', 0]).
Usage: python3 verify_states.py STATES.jsonl SUMMARY.json OUT.json
"""
import collections
import hashlib
import json
import os
import sys

MAP = {'Z1': 'QUICK', 'mating task': 'QUICK', 'R2 step 2': 'R2Rook'}
path, summ, out = sys.argv[1:4]
S = json.load(open(summ))
C = collections.Counter()
bad = collections.Counter()
ids, refs = set(), set()
for line in open(path):
    r = json.loads(line)
    assert r['node'] not in ids
    ids.add(r['node'])
    if r['match'] is not True or r['mismatch_kinds']:
        bad['flagged_record'] += 1
    if r['side'] == 'w':
        C['w'] += 1
        if r['mine_memory']['next'] == ['enter', 0]:
            C['start_records'] += 1
        C['cand_mine'] += len(r['mine_candidates'])
        C['cand_author'] += len(r['author_candidates'])
        if r['mine_candidates'] != r['author_candidates']:
            bad['white_candidates'] += 1
        if MAP.get(r['mine_rule'], r['mine_rule']) != r['author_rule']:
            bad['white_rule'] += 1
        if r['mine_class'] != r['author_class']:
            bad['memory_class_white'] += 1
        if 'target_memory' in r:
            C['target'] += 1
            t = r['target_memory']
            if t['mine'] is None or t['author_derived'] is None or \
                    any(t['mine'].get(k) != v for k, v in t['author_derived'].items()):
                bad['target_memory'] += 1
        if [s['move'] for s in r['successors']] != r['mine_candidates']:
            bad['successor_list_incomplete'] += 1
        for s in r['successors']:
            C['succ_wb'] += 1
            if s['mine_class'] != s['author_class']:
                bad['successor_memory_black_node'] += 1
            refs.add(f"b{s['black_node']}")
    else:
        C['b'] += 1
        C['rep_mine'] += len(r['mine_replies'])
        C['rep_author'] += len(r['author_replies'])
        if r['mine_replies'] != r['author_replies']:
            bad['black_replies'] += 1
        if r['terminal']:
            C['terminal_' + r['terminal']] += 1
            if r['mine_replies']:
                bad['terminal_with_replies'] += 1
        if sorted(s['reply'] for s in r['successors']) != r['mine_replies']:
            bad['successor_list_incomplete'] += 1
        for s in r['successors']:
            if s.get('capture'):
                bad['rook_capture'] += 1
                continue
            C['succ_bw'] += 1
            if s['mine_class'] != s['author_class']:
                bad['successor_memory_white_node'] += 1
            refs.add(f"w{s['white_node']}")
missing = refs - ids
k = S['counts']
checks = {
    'records_equal_paired_states': C['w'] + C['b'] == S['paired_states'],
    'white_records': C['w'] == S['paired_white_states'] == k['white_candidate_sets'],
    'black_records': C['b'] == S['paired_black_states'] == k['black_reply_sets'],
    'start_records_equal_starts': C['start_records'] == S['starts_enumerated'] == S['starts_explored'],
    'white_candidates_mine': C['cand_mine'] == k['white_candidates_mine'],
    'white_candidates_author': C['cand_author'] == k['white_candidates_author'],
    'black_replies_mine': C['rep_mine'] == k['black_replies_mine'],
    'black_replies_author': C['rep_author'] == k['black_replies_author'],
    'successors_white_to_black': C['succ_wb'] == k['successor_memories_white_to_black'],
    'successors_black_to_white': C['succ_bw'] == k['successor_memories_black_to_white'],
    'target_memory_compared': C['target'] == k['target_memory_compared'],
    'closure_no_missing_successor': not missing,
}
res = {'verifier_sha256': hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest(),
       'states_file_sha256': hashlib.sha256(open(path, 'rb').read()).hexdigest(),
       'recounted': dict(C), 'rederived_mismatches': dict(bad),
       'missing_successor_records': len(missing), 'checks': checks,
       'all_checks_pass': all(checks.values()) and not bad}
json.dump(res, open(out, 'w'), indent=1)
print(json.dumps(res, indent=1))
