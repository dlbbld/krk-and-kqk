"""Assemble /work/comparison-summary.json from retained stage-three outputs
(no new comparison is performed here). Usage: python3 build_summary.py OUT.json"""
import hashlib
import json
import os
import sys

S3 = '/work/stage3'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


run = json.load(open(f'{S3}/runs/full-v1/summary.json'))
ver = json.load(open(f'{S3}/runs/verify-states-v2-full-v1.json'))
L3 = json.load(open(f'{S3}/runs/L-author-mine-paired.json'))
lat = json.load(open(f'{S3}/runs/latent-scan-v1.json'))
k = run['counts']
KINDS = ['white_candidates', 'white_rule', 'memory_class_white', 'target_memory',
         'mine_gap_or_error', 'author_empty', 'mine_several_rules',
         'successor_memory_black_node', 'successor_memory_white_node', 'black_replies',
         'rook_capture_reachable']
mk = {x: run['mismatch_records_by_kind'].get(x, 0) for x in KINDS}
assert set(run['mismatch_records_by_kind']) <= set(KINDS)
states = '/work/comparison-states.jsonl'
cmd = ('cd /work/stage3 && PYTHONDONTWRITEBYTECODE=1 python3 harness/compare_paired.py '
       '--oracle /work/stage3/oracle-target/release/quarter-oracle '
       '--out /work/stage3/runs/full-v1 --states-mode full')
out = {
    'date': '2026-10-26',
    'scope': 'Every paired state reachable from every legal start (all White candidates '
             'supplied by both implementations, every legal Black reply).',
    'verdict': {
        'reachable_domain': 'complete equivalence',
        'supported_by': ['starts', 'paired_states', 'compared', 'mismatches (all 0)',
                         'states_file.verifier.all_checks_pass',
                         'per_start_L.mismatches_*'],
        'not_claimed': 'identity of code or memory layout; equivalence on constructed '
                       'unreachable states (see latent_scan_constructed); instruction '
                       'compliance of either implementation',
    },
    'starts': {'mine_python_chess': run['starts_enumerated'],
               'author_legal_wtm_and_graph_roots': L3['author_roots'],
               'start_set_mismatches': run['start_set_mismatches'],
               'explored': run['starts_explored']},
    'paired_states': run['paired_states'],
    'paired_white_states': run['paired_white_states'],
    'paired_black_states': run['paired_black_states'],
    'compared': {
        'white_candidate_sets': k['white_candidate_sets'],
        'white_candidates_mine': k['white_candidates_mine'],
        'white_candidates_author': k['white_candidates_author'],
        'white_rule_labels': k['white_candidate_sets'],
        'white_memory_pairs': k['white_memory_pairs'],
        'target_memory_pairs': k['target_memory_compared'],
        'black_reply_sets': k['black_reply_sets'],
        'black_replies_mine': k['black_replies_mine'],
        'black_replies_author': k['black_replies_author'],
        'successor_memories_white_to_black': k['successor_memories_white_to_black'],
        'successor_memories_black_to_white': k['successor_memories_black_to_white'],
        'successor_memories_total': k['successor_memories_white_to_black']
        + k['successor_memories_black_to_white'],
    },
    'mismatches': mk,
    'mismatch_records_total': run['mismatch_records_total'],
    'terminal_black_nodes': {'mate': k.get('terminal_mate', 0),
                             'stalemate': k.get('terminal_stalemate', 0)},
    'rule_label_pairs_mine_author': run['rule_label_pairs_mine_author'],
    'author_play_values_seen': run['author_play_debug'],
    'per_start_L': {
        'compared_starts': L3['per_start_L_compared'],
        'mismatches_mine_full_v1_vs_author_graph': L3['per_start_L_mismatches_mine_vs_author'],
        'mismatches_paired_vs_author_graph': L3['per_start_L_mismatches_paired_vs_author'],
        'mismatches_paired_vs_mine_full_v1': L3['per_start_L_mismatches_paired_vs_mine'],
        'author': L3['author'], 'mine_full_v1': L3['mine'], 'paired': run['paired_L'],
        'harness_sha256': L3['harness_sha256'], 'inputs_sha256': L3['inputs'],
    },
    'harness': {
        'compare_paired.py': sha(f'{S3}/harness/compare_paired.py'),
        'oracle/src/main.rs': sha(f'{S3}/oracle/src/main.rs'),
        'oracle/Cargo.toml': sha(f'{S3}/oracle/Cargo.toml'),
        'oracle/Cargo.lock': sha(f'{S3}/oracle/Cargo.lock'),
        'oracle binary': sha(f'{S3}/oracle-target/release/quarter-oracle'),
        'recorded_in_run': run['identity'],
        'hashes_recorded_before_execution': 'stage3/hashes/harness-v1-sha256-before-full.txt',
        'command': cmd,
        'oracle_build_command': 'cd /work/stage3/oracle && CARGO_TARGET_DIR=/work/stage3/oracle-target '
                                'cargo build --release',
        'elapsed_s': run['elapsed_s'],
    },
    'author_source': {'build_id': run['identity']['author_build_id'],
                      'manifest_runtime_source_identity': 'e4e7d81c5b593e36',
                      'files_matching_manifest_sha256': 21,
                      'build_command': 'cargo build --release --bins --manifest-path /author/Cargo.toml',
                      'audit_stdout': open(f'{S3}/logs/author-audit.stdout.log').read().splitlines()},
    'selector_sha256': run['identity']['selector_sha256'],
    'states_file': {
        'path': states, 'sha256': sha(states), 'bytes': os.path.getsize(states),
        'records': ver['recounted']['w'] + ver['recounted']['b'], 'complete': True,
        'note': 'Full file (every paired state), hard link of stage3/runs/full-v1/comparison-states.jsonl. '
                'The clock/move-number fields of each FEN come from the first path that reached '
                'the state; they are not part of the state identity.',
        'regenerate_command': cmd,
        'verifier': {'script': 'stage3/harness/verify_states_v2.py',
                     'sha256': ver['verifier_sha256'],
                     'all_checks_pass': ver['all_checks_pass'],
                     'rederived_mismatches': ver['rederived_mismatches'],
                     'missing_successor_records': ver['missing_successor_records'],
                     'superseded_v1': 'stage3/runs/verify-states-full-v1.json (verifier bug: '
                                      'list-order comparison; 130,382 false flags, all same-set)'},
    },
    'harness_controls': {
        'description': 'Mutated COPIES of the frozen selector; each must produce its mismatch kind.',
        'results': {
            'm0_identity (40 starts)': {}, 'm0_identity (5 C4-check starts)': {},
            'm1_candidates (5 C4-check starts)': {'white_candidates': 5},
            'm1_candidates (40 starts)': 'inconclusive: no checking C4 move reached',
            'm2_rule_label': {'white_rule': 319},
            'm3_successor_memory': {'successor_memory_black_node': 5,
                                    'successor_memory_white_node': 5, 'memory_class_white': 3},
            'm4_target_memory': {'target_memory': 228, 'white_rule': 27, 'white_candidates': 28},
            'm5_gap': {'white_candidates': 202, 'white_rule': 202, 'mine_gap_or_error': 202}},
        'log': 'stage3/logs/controls.stdout.log',
    },
    'latent_scan_constructed': {
        'not_part_of_verdict': True,
        'S1_boards': lat['S1']['boards'],
        'S1_differing_boards': lat['S1']['differing_boards'],
        'S1_by_rule_pair': lat['S1']['by_rule_pair'],
        'S2_step2_positions': lat['S2']['step2_positions'],
        'S2_differing': lat['S2']['differing'],
        'harness_sha256': lat['harness_sha256'],
    },
}
json.dump(out, open(sys.argv[1], 'w'), indent=1)
print('written', sys.argv[1])
