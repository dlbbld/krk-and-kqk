"""Bounded checks requested for queen quarter-board stalemate instructions.

Checks guarded cage pictures, two-line shrink-target moves and a corner-start
handover into the existing written finish. Not a complete method or adoption.
Commit this checker and its inputs before recording permanent measurements.
"""
import argparse
from collections import Counter
import hashlib
import json
from math import prod
from pathlib import Path
import subprocess

import chess

import kqk_quarter_stalemate_model as model
from kqk_quarter_connection_check import board_at, cage, connected, outcome, solve
from kqk_quarter_final_cage_check import dimensions, resulting
from kqk_quarter_two_line_check import initial_states, build, policy

ROOT = Path(__file__).resolve().parents[2]
INPUTS = (
    'tools/checks/kqk_quarter_stalemate_check.py',
    'tools/checks/kqk_quarter_stalemate_model.py',
    'tools/checks/kqk_quarter_connection_check.py',
    'tools/checks/kqk_quarter_final_cage_check.py',
    'tools/checks/kqk_quarter_two_line_check.py', 'tools/checks/kqk_model.py',
    'docs/methods/krk-quarter-board-method.md',
    'docs/methods/kqk-cage-knight-method.md',
)


def guarded_cages():
    counts = Counter()
    examples = {}
    for k in chess.SQUARES:
        for q in chess.SQUARES:
            if not connected(k, q):
                continue
            for b in chess.SQUARES:
                if b in (k, q) or chess.square_distance(k, b) <= 1 or not cage(k, q, b):
                    continue
                board = board_at(k, q, b, chess.BLACK)
                if not board.is_valid():
                    continue
                counts['guarded_cage_arrangements'] += 1
                result, replies = outcome(k, q, b)
                picture = model.cage_picture(k, q, b)
                area = prod(dimensions(q, b))
                assert (result == 'stalemate') == (picture == 'corner_knight_stalemate')
                assert bool(picture) == (area == 2)
                if area == 1:
                    assert result == 'mate'
                    counts['one_square_immediate_mates'] += 1
                if picture:
                    counts[picture] += 1
                    examples.setdefault(picture, board.fen())
                if picture == 'check_forces_corner_trap':
                    assert board.is_check() and result == 'continue' and len(replies) == 1
                    assert replies[0] in (0, 7, 56, 63)
                    after = board_at(k, q, replies[0])
                    kings = [m for m in after.legal_moves if m.from_square == k]
                    assert kings
                    for move in kings:
                        after.push(move)
                        assert after.is_stalemate()
                        after.pop()
    assert counts['corner_knight_stalemate'] == counts['check_forces_corner_trap'] == 40
    assert counts['one_square_immediate_mates'] == 20
    return dict(counts=counts, examples=examples,
                scope='Resulting guarded cage arrangements, Black to move; not source-move counts.')


def two_lines():
    roots = list(initial_states())
    counts, examples = Counter(), {}
    for k, q, b, _ in roots:
        for move in board_at(k, q, b).legal_moves:
            if move.from_square != k or move.to_square not in model.targets(q, b):
                continue
            bad = outcome(*resulting((k, q, b), move))[0] == 'stalemate'
            excluded = model.forbidden_target(q, b, move.to_square)
            assert bad == excluded, (k, q, b, move)
            counts['legal_target_moves'] += 1
            counts['stalemating_target_moves' if bad else 'safe_target_moves'] += 1
            examples.setdefault('stalemate' if bad else 'safe', dict(fen=board_at(k, q, b).fen(), move=move.uci()))
    nodes = build(roots, False)
    for state in nodes:
        rule, moves = policy(state, False)
        local_rule, local_moves = model.two_line_policy(state)
        assert rule == local_rule and set(moves) == set(local_moves), state
    values = solve(nodes)
    assert all(p in values for p in roots)
    broad = solve(build(roots, True))
    assert len(roots) - sum(p in broad for p in roots) == 424
    return dict(roots=len(roots), target_move_counts=counts, examples=examples,
                local_policy_alignment_states=len(nodes), choices_and_rules_identical=True,
                universally_reach_usable_one_line=len(roots),
                maximum_white_moves_to_one_line=max(values[p] for p in roots),
                blanket_ban_starts_permitting_repetition=424,
                global_stalemate_filter_in_local_policy=False,
                existing_minimum_three_interior_squares_retained=True)


def corner_starts():
    roots = []
    for c in (0, 7, 56, 63):
        for k in chess.SQUARES:
            for q in chess.SQUARES:
                if len({k, q, c}) != 3:
                    continue
                board = board_at(k, q, c)
                if board.is_valid() and (model.opposition(k, c) or model.knight(q, c)):
                    roots.append((k, q, c, 'Start', c, abs(q // 8 - c // 8) == 1))
    nodes, todo = {}, list(roots)
    counts = Counter()
    while todo:
        state = todo.pop()
        if state in nodes:
            continue
        k, q, b, _, c, rank = state
        rule, choices = model.corner_choices(state)
        assert choices, ('gap', state)
        board = board_at(k, q, b)
        edges = []
        for move, continuation in choices:
            assert move in board.legal_moves, state
            nk, nq, _ = resulting((k, q, b), move)
            result, replies = outcome(nk, nq, b)
            assert result not in ('capture', 'stalemate'), (state, rule, move, result)
            if result == 'mate':
                edges.append((move.uci(), '-', None))
            else:
                for reply in replies:
                    child = nk, nq, reply, continuation, c, rank
                    edges.append((move.uci(), chess.square_name(b) + chess.square_name(reply), child))
                    todo.append(child)
        counts[rule] += 1
        nodes[state] = rule, edges
    values = solve(nodes)
    assert len(roots) == 832 and all(p in values for p in roots)
    startup, maxima = Counter(), Counter()
    for root in roots:
        rule = nodes[root][0]
        startup[rule] += 1
        maxima[rule] = max(maxima[rule], values[root])
    assert counts['LeaveWall'] == 8
    return dict(roots=len(roots), states=len(nodes), all_choices_and_replies_mate=True,
                startup_rule_counts=startup, startup_maximum_white_moves=maxima,
                rule_state_counts=counts, wall_entries_requiring_explicit_king_step=counts['LeaveWall'],
                wall_example='Kd8/Qc7 v Ka8: Qd7 Kb8, Ke8 Ka8, then target-band finish',
                reuse='Only the written T1-T3/M1 tail, after establishing its entry conditions.',
                global_stalemate_filter=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'target/kqk-quarter-local-stalemate.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for p in INPUTS:
        data = (ROOT/p).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', f'{commit}:{p}'], cwd=ROOT).replace(b'\r\n', b'\n'), p
        hashes[p] = hashlib.sha256(data).hexdigest()
    result = dict(scope='Bounded proposals, not a complete queen quarter-board method or adoption.',
                  code_and_checker_commit=commit, checker_and_input_sha256_lf=hashes,
                  python_chess_version=chess.__version__, production_runtime_changed=False,
                  guarded_cage_pictures=guarded_cages(), two_line_shrink_targets=two_lines(),
                  proposed_corner_start_and_existing_finish=corner_starts())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
