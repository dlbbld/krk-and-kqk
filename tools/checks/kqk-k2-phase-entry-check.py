"""Development check: re-enter phase two after a non-final K2 shrink.

Historical driver for runtime source 296768064c0f1e99; it refuses other checkouts.

Uses the independent review07 chess predicates and the complete current graph.
Does not adopt a new playing instruction or modify the Rust implementation.
Run: python tools/checks/kqk-k2-phase-entry-check.py
"""

from historical_scope import require_checkout_source
import ast
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import artifact_identity, executable


def instruction_model(literal_k1_restart=False):
    source = ROOT / 'tools/checks/review07_check.py'
    tree = ast.parse(source.read_text(encoding='utf-8'))
    functions = [item for item in tree.body if isinstance(item, ast.FunctionDef)]
    if literal_k1_restart:
        # Calling K1 directly does not check phase two's entry condition.
        # Disable only that entry check; retain K1/K2 priority and final exits.
        changed = 0
        for function in functions:
            if function.name == 'expected':
                for item in ast.walk(function):
                    if isinstance(item, ast.If) and ast.unparse(item.test) == (
                            "phase == 'ReachKnightDistance' and knight(q, b)"):
                        item.test = ast.Constant(value=False)
                        changed += 1
        assert changed == 1
    module = ast.fix_missing_locations(ast.Module(body=functions, type_ignores=[]))
    scope = {'chess': chess, 'lru_cache': lru_cache}
    exec(compile(module, str(source), 'exec'), scope)
    return scope


def main():
    require_checkout_source('296768064c0f1e99', 'K2 phase-entry experiment', commit='3660e4f')
    identity, _ = artifact_identity('queen')
    model, literal = instruction_model(), instruction_model(True)
    nodes, edges, choices, rules, values, roots = {}, {}, {}, {}, {}, []
    with tempfile.TemporaryDirectory(prefix='kqk-k2-entry-') as scratch:
        graph = Path(scratch) / 'graph.tsv'
        with graph.open('w', encoding='utf-8') as stream:
            subprocess.run([executable('queen'), 'graph'], stdout=stream, check=True)
        with graph.open(encoding='utf-8') as stream:
            for row in stream:
                fields = row.rstrip('\n').split('\t')
                if fields[0] == 'source':
                    assert fields[1] == identity
                elif fields[0] == 'node':
                    i = int(fields[1])
                    assert fields[3] == '0' and fields[4] != '-'
                    board = chess.Board(fields[5])
                    nodes[i] = (board.king(True), next(iter(board.pieces(chess.QUEEN, True))),
                                board.king(False), re.search(r'phase: (.+?) \}', fields[6]).group(1))
                    values[i] = int(fields[4])
                    choices[i], edges[i] = set(), []
                    if fields[2] == '1':
                        roots.append(i)
                elif fields[0] == 'edge':
                    i = int(fields[1])
                    label = fields[6].split()[0]
                    assert rules.setdefault(i, label) == label
                    choices[i].add(fields[3])
                    edges[i].append((fields[3], fields[4],
                                     None if fields[5] == '-' else int(fields[5])))

    # Verify the independent model's complete move sets, including all phases.
    for i, state in nodes.items():
        label, expected = model['expected'](*state)
        assert label == rules[i] and set(expected) == choices[i], (i, state)
        for move, _, child in edges[i]:
            if child is not None:
                assert expected[move] == nodes[child][3], (i, move, child)

    continuations = Counter()
    knight_replies = Counter()
    literal_differences = Counter()
    difference_examples = {}
    literal_move_differences = 0
    k2_choices = 0
    for i, (k, q, b, phase) in nodes.items():
        if rules[i] != 'K2':
            continue
        k2_choices += len(choices[i])
        board = model['board_at'](k, q, b)
        for move in choices[i]:
            after_white = board.copy()
            after_white.push_uci(move)
            assert {m.uci() for m in after_white.legal_moves} == {
                reply for white, reply, _ in edges[i] if white == move}
        for move, reply, child in edges[i]:
            assert child is not None
            after_white = board.copy()
            after_white.push_uci(move)
            nq = next(iter(after_white.pieces(chess.QUEEN, True)))
            target = model['band'](k, nq, b)
            after_reply = after_white.copy()
            after_reply.push_uci(reply)
            nk, nb = after_reply.king(True), after_reply.king(False)
            assert (nk, nq, nb) == nodes[child][:3]
            # Proposed continuation: explicit final-cage exit after White;
            # otherwise proceed to phase two, checking entry after Black.
            proposed_phase = ('Mate' if k in target else 'ReachBand') if target else 'ReachKnightDistance'
            candidate_label, candidate_moves = model['expected'](nk, nq, nb, proposed_phase)
            assert candidate_label == rules[child]
            assert set(candidate_moves) == choices[child]
            for next_move, _, grandchild in edges[child]:
                if grandchild is not None:
                    assert candidate_moves[next_move] == nodes[grandchild][3]
            continuations[candidate_label] += 1
            if target:
                assert set(model['band'](nk, nq, nb)) == set(target)
            elif model['knight'](nq, nb):
                knight_replies[candidate_label] += 1
                old_label, old_moves = literal['expected'](nk, nq, nb, 'ReachKnightDistance')
                assert old_label in ('K1', 'K2')
                literal_move_differences += set(old_moves) != choices[child]
                if set(old_moves) != choices[child]:
                    category = candidate_label + ('_literal_has_no_move' if not old_moves else '_different_moves')
                    literal_differences[category] += 1
                    if category not in difference_examples:
                        difference_examples[category] = {
                            'parent_fen': board.fen(), 'parent_remembered_phase': phase,
                            'white_move': board.san(chess.Move.from_uci(move)),
                            'black_reply': after_white.san(chess.Move.from_uci(reply)),
                            'child_fen': after_reply.fen(),
                            'phase_entry_rule': candidate_label,
                            'phase_entry_moves': sorted(after_reply.san(chess.Move.from_uci(m)) for m in candidate_moves),
                            'literal_restart_rule': old_label,
                            'literal_restart_moves': sorted(after_reply.san(chess.Move.from_uci(m)) for m in old_moves),
                        }

    # Count White moves until leaving the relevant phase over every continuation.
    def duration(labels):
        counts = {}
        for i in sorted(nodes, key=values.__getitem__):
            children = [c for _, _, c in edges[i] if c is not None]
            assert all(values[c] < values[i] for c in children)
            counts[i] = (1 + max((counts[c] for c in children), default=0)
                         if rules[i] in labels else 0)
        return max(counts.values())

    examples = []
    for fen, tokens in [
        ('8/8/8/3k4/8/8/8/K4Q2 w - - 0 1', ['Qf3+', 'Kd4', 'Qe2']),
        # The original second diagram already has a valid cage, so Qg1 is
        # not a C1 move from its startup phase. Its suffix is a valid start.
        ('8/8/3k4/8/8/8/8/6QK w - - 0 2', ['Qg5', 'Ke6', 'Qf4']),
        # Daniel's corrected complete C1 example.
        ('8/8/8/2k5/8/8/7K/7Q w - - 1 1', ['Qg1+', 'Kd6', 'Qg5', 'Ke6', 'Qf4']),
    ]:
        board = chess.Board(fen)
        phase = model['initial'](board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False))
        labels = []
        for token in tokens:
            move = board.parse_san(token)
            if board.turn:
                k, q, b = board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)
                label, moves = model['expected'](k, q, b, phase)
                assert move.uci() in moves
                labels.append(label)
                phase = moves[move.uci()]
            board.push(move)
        examples.append({'fen': fen, 'moves': tokens, 'white_rules': labels})

    original = chess.Board('8/8/8/3k4/8/8/7Q/7K w - - 1 1')
    original_phase = model['initial'](chess.H1, chess.H2, chess.D5)
    original_label, original_choices = model['expected'](chess.H1, chess.H2, chess.D5, original_phase)
    assert original_label == 'K1' and set(original_choices) == {'h2f4'}

    result = {
        'status': 'development proposal; playing instructions unchanged',
        'runtime_source': identity,
        'independent_model_sha256': hashlib.sha256((ROOT / 'tools/checks/review07_check.py').read_bytes()).hexdigest(),
        'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'states': len(nodes), 'white_choices': sum(map(len, choices.values())),
        'k2_states': sum(label == 'K2' for label in rules.values()),
        'k2_white_choices': k2_choices,
        'all_k2_reply_edges': sum(continuations.values()),
        'k2_reply_next_rules': dict(continuations),
        'nonfinal_k2_replies_at_knight_distance': dict(knight_replies),
        'literal_k1_restart_move_set_differences_on_knight_replies': literal_move_differences,
        'literal_k1_restart_difference_categories': dict(literal_differences),
        'literal_k1_restart_difference_examples': difference_examples,
        'proposed_restart_move_or_transition_differences_from_implementation': 0,
        'mating_starts': len(roots),
        'phase_two_longest_white_moves': duration({'K1', 'K2'}),
        'phase_three_longest_white_moves': duration({'F1', 'F2', 'F3', 'F4'}),
        'overall_longest_white_moves': max(values[i] for i in roots),
        'mean_start_longest_white_moves': sum(values[i] for i in roots) / len(roots),
        'examples': examples,
        'original_second_example_start': {
            'fen': original.fen(), 'already_valid_cage': model['cage'](chess.H1, chess.H2, chess.D5) is not None,
            'initial_phase': original_phase, 'rule': original_label,
            'permitted_moves': [original.san(chess.Move.from_uci(move)) for move in original_choices],
        },
    }
    assert result['phase_two_longest_white_moves'] == 2
    assert result['phase_three_longest_white_moves'] == 23
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)
    (ROOT / 'decisions/evidence/kqk-k2-phase-entry-results.json').write_text(
        json.dumps(result, indent=2, sort_keys=True) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
