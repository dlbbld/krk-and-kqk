"""Recheck Gemini's frozen half-board comparison with explicit successor checks.

Export the exact author build's graph, validate the relation from every legal
root, and check terminal edges, next boards, coverage and length recurrences.
This is code-aware comparison, not a new blind derivation or draw-history run.
"""
import argparse
from collections import Counter, deque
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import chess

SELECTOR = '7b4d04fdc03234f966f24008172e30eff6f98a8b73b0bb88aaa853a7fe29d2ad'
COMPARATOR = '75fd3cbc9fdbb82251ba03edcb29879d9efef05439e6109567bc0de5fffd1127'
SUMMARY = '955049c25eedfd6081c655cfa9dbef85756d5f50e30b0cef640f7d320833fe7f'
BUILD = 'cb118d80c3a47924'


def load(path, name, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def target_matches(nodes, target, fen):
    assert target is not None and target in nodes
    assert nodes[target]['fen'] == fen, (target, nodes[target]['fen'], fen)


def negative_controls():
    nodes = {1: {'fen': 'correct'}}
    target_matches(nodes, 1, 'correct')
    for target, fen in ((None, 'correct'), (2, 'correct'), (1, 'wrong')):
        try:
            target_matches(nodes, target, fen)
        except AssertionError:
            continue
        raise AssertionError('invalid target accepted')
    return {'missing_null_and_wrong_board_targets_rejected': True}


def check(folder, exe):
    selector = load(folder / 'kqk_half_board.py', 'kqk_half_board', SELECTOR)
    comparator = load(folder / 'compare_kqk.py', 'frozen_half_comparator', COMPARATOR)
    raw_summary = (folder / 'comparison_summary.json').read_bytes()
    assert hashlib.sha256(raw_summary).hexdigest() == SUMMARY
    expected = json.loads(raw_summary)
    build = subprocess.check_output([str(exe), '--half', 'build-id'], text=True).strip()
    assert build == BUILD
    graph = subprocess.check_output([str(exe), '--half', 'graph'])
    graph_hash = hashlib.sha256(graph).hexdigest()
    build, method, nodes, edges = comparator.parse_author_graph(graph.decode('utf-8'))
    assert build == BUILD and method == 'KQK half-board'
    assert len(nodes) == expected['author_reachable_nodes'] == 202836
    roots = [n for n in nodes.values() if n['is_root']]
    assert len(roots) == len({n['fen'] for n in roots}) == 144508
    # Count plus validity proves root-set coverage, using the full legal-domain
    # count separately established in the frozen measurement and receiver check.
    assert all(chess.Board(n['fen']).is_valid() for n in roots)
    for idx, node in nodes.items():
        assert not node['failed'] and isinstance(node['value'], int)
        assert edges[idx]
        lengths = []
        for edge in edges[idx]:
            if edge['target'] is None:
                assert edge['black_uci'] is None
                lengths.append(1)
            else:
                assert edge['target'] in nodes and edge['black_uci'] is not None
                lengths.append(1 + nodes[edge['target']]['value'])
        assert node['value'] == max(lengths)
    queue = deque((n['index'], n['fen'], selector.MethodState()) for n in roots)
    seen = set(queue)
    independent = set((fen, state) for _, fen, state in queue)
    covered = set()
    state_counts = Counter()
    post_check = Counter()
    edge_count = 0
    while queue:
        idx, fen, state = queue.popleft()
        target_matches(nodes, idx, fen)
        covered.add(idx)
        node = nodes[idx]
        state_kind = (f'cont={state.continuation},dir={state.direction},'
                      f'corner={state.corner is not None},'
                      f'lock={state.cage_lock_square is not None},'
                      f'blocked={state.blocked_lock_square is not None}')
        state_counts[(node['memory'], state_kind)] += 1
        board = chess.Board(fen)
        choices = {}
        for edge in edges[idx]:
            choice = choices.setdefault(edge['choice'], {
                'key': (edge['white_uci'], edge['rule_code']), 'replies': {}})
            assert choice['key'] == (edge['white_uci'], edge['rule_code'])
            assert edge['black_uci'] not in choice['replies']
            choice['replies'][edge['black_uci']] = edge['target']
        by_move_rule = {c['key']: c['replies'] for c in choices.values()}
        assert len(by_move_rule) == len(choices), 'duplicate move/rule with different continuations'
        candidates = selector.select_candidates(board, state)
        assert len({(c.move.uci(), c.rule) for c in candidates}) == len(candidates)
        assert set(by_move_rule) == {(c.move.uci(), c.rule) for c in candidates}
        if state.continuation in ('FR6', 'FF6'):
            assert all(c.rule == state.continuation for c in candidates)
            post_check[state.continuation] += 1
        for candidate in candidates:
            assert candidate.move in board.legal_moves
            after = board.copy(stack=False)
            after.push(candidate.move)
            author_replies = by_move_rule[(candidate.move.uci(), candidate.rule)]
            if after.is_checkmate():
                assert author_replies == {None: None}
                edge_count += 1
                continue
            assert not after.is_stalemate()
            replies = list(after.legal_moves)
            assert replies and set(author_replies) == {m.uci() for m in replies}
            for reply in replies:
                moved = after.copy(stack=False)
                moved.push(reply)
                assert len(moved.pieces(chess.QUEEN, chess.WHITE)) == 1
                next_fen = moved.board_fen() + ' w - - 0 1'
                target = author_replies[reply.uci()]
                target_matches(nodes, target, next_fen)
                pair = (target, next_fen, candidate.next_state)
                independent.add((next_fen, candidate.next_state))
                edge_count += 1
                if pair not in seen:
                    seen.add(pair)
                    queue.append(pair)
        if len(covered) % 25000 == 0:
            print(f'checked pairs {len(seen) - len(queue)}; author nodes {len(covered)}', flush=True)
    assert covered == set(nodes)
    assert len(seen) == expected['bisimulation_pairs_verified'] == 249576
    assert len(independent) == expected['independent_reachable_nodes'] == 249576
    reported_counts = {(r['author_memory'], r['indep_state_kind']): r['pair_count']
                       for r in expected['state_correspondence_counts']}
    assert dict(state_counts) == reported_counts
    assert post_check == {'FR6': 1016, 'FF6': 1016}
    histogram = Counter(n['value'] for n in roots)
    assert max(histogram) == 47 and sum(k * v for k, v in histogram.items()) == 2782956
    # Concrete limit of the report's edge-line explanation, not a rule defect.
    example = chess.Board('8/8/8/8/8/8/3k4/KQ6 w - - 0 1')
    wk, queen, bk = selector.get_pieces(example)
    assert example.is_valid() and selector.has_cage(wk, queen, bk)
    return {'author_build_id': build, 'binary_sha256_raw': hashlib.sha256(exe.read_bytes()).hexdigest(),
            'exported_graph_sha256_raw': graph_hash, 'legal_roots': len(roots),
            'author_nodes_covered': len(covered), 'verified_state_pairs': len(seen),
            'independent_nodes': len(independent), 'paired_edges_checked': edge_count,
            'same_moves_rules_replies_and_successor_boards': True,
            'unique_move_rule_choices_in_received_domain': True,
            'all_author_length_recurrences_and_terminal_edges_verified': True,
            'maximum_L': 47, 'sum_L': 2782956, 'histogram': dict(sorted(histogram.items())),
            'post_check_continuation_nodes': dict(post_check),
            'state_correspondence_counts_match_received_summary': True,
            'negative_controls': negative_controls(),
            'overgeneral_edge_line_explanation_counterexample': example.fen(),
            'new_blind_review': False, 'new_full_draw_history_search': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--author-exe', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.input, args.author_exe)
    result['checker_sha256_lf'] = hashlib.sha256(
        Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
