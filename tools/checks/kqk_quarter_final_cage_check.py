"""Bounded queen quarter-board checks: R4 priority and one-line final cages.

This is not a full method controller. Phase-three tests inspect local rule
priority. The separate one-line experiment stops at the cage-knight final
geometry and uses no global stalemate filter.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

import chess

from kqk_quarter_connection_check import board_at, cage, connected, outcome, solve

ROOT = Path(__file__).resolve().parents[2]
INPUTS = ('tools/checks/kqk_quarter_final_cage_check.py',
          'tools/checks/kqk_quarter_connection_check.py',
          'docs/methods/krk-quarter-board-method.md',
          'docs/methods/kqk-cage-knight-method.md', 'src/krk/quarter.rs')


def dimensions(queen, black):
    return (queen % 8 if black % 8 < queen % 8 else 7 - queen % 8,
            queen // 8 if black // 8 < queen // 8 else 7 - queen // 8)


def size(queen, black):
    width, height = dimensions(queen, black)
    return (width + 1) * (height + 1)


def resulting(position, move):
    k, q, b = position
    return (move.to_square, q, b) if move.from_square == k else (k, move.to_square, b)


def phase_three(position, legal, counts):
    k, q, b = position
    targets = (q + (8 if b // 8 > q // 8 else -8),
               q + (1 if b % 8 > q % 8 else -1))
    blocked = [t for t in targets if chess.square_distance(k, t) == 1
               and chess.square_distance(b, t) == 1]
    counts['positions'] += 1
    counts['nearby_target_attacked_before_rule_priority'] += bool(blocked)
    for name, filtered, floor in [('original', False, False),
                                  ('filtered', True, False),
                                  ('filtered_size_floor', True, True)]:
        permitted = [m for m in legal if not filtered
                     or outcome(*resulting(position, m))[0] != 'stalemate']
        shrinks = [m for m in permitted if m.from_square == q
                   and cage(k, m.to_square, b) and size(m.to_square, b) < size(q, b)
                   and (q % 8 - b % 8) * (m.to_square % 8 - b % 8) > 0
                   and (q // 8 - b // 8) * (m.to_square // 8 - b // 8) > 0
                   and (not floor or dimensions(m.to_square, b)[0]
                        * dimensions(m.to_square, b)[1] > 2)]
        arrivals = [m for m in permitted if m.from_square == k and m.to_square in targets]
        if shrinks or arrivals or not blocked:
            continue
        counts[name + '_R4_condition'] += 1
        guarded = [m for m in permitted if m.from_square == k and connected(m.to_square, q)]
        r4 = {m for m in guarded if any(chess.square_distance(m.to_square, t) == 1
                                        for t in blocked)}
        r5 = {m for m in guarded if m.to_square % 8 == k % 8 or m.to_square // 8 == k // 8}
        counts[name + '_R4_R5_move_set_differences'] += r4 != r5


def one_line_moves(position, legal):
    k, q, b = position
    width, height = dimensions(q, b)
    rank = height == 1
    cx, cy = (0 if b % 8 < q % 8 else 7), (0 if b // 8 < q // 8 else 7)
    dx, dy = (1 if cx == 0 else -1), (1 if cy == 0 else -1)
    target = chess.square(cx + dx * (3 if rank else 1), cy + dy * (1 if rank else 3))
    guide = chess.square(cx + 2 * dx, cy + 2 * dy)
    prefix = 'FR' if rank else 'FF'
    shrinks = []
    for move in legal:
        d = move.to_square
        if move.from_square != q or not cage(k, d, b):
            continue
        along = (d // 8 == q // 8 and (d % 8 - q % 8) * dx < 0
                 and (d % 8 - target % 8) * dx >= 0) if rank else (
                     d % 8 == q % 8 and (d // 8 - q // 8) * dy < 0
                     and (d // 8 - target // 8) * dy >= 0)
        if along and size(d, b) < size(q, b):
            shrinks.append(move)
    if shrinks:
        minimum = min(size(m.to_square, b) for m in shrinks)
        return prefix + '1', [m for m in shrinks if size(m.to_square, b) == minimum]
    steps = [m for m in legal if m.from_square == k and cage(m.to_square, q, b)]
    minimum = min((chess.square_distance(m.to_square, guide) for m in steps), default=None)
    return prefix + '2', [m for m in steps if chess.square_distance(m.to_square, guide) == minimum]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'target/kqk-quarter-final-cage.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for relative in INPUTS:
        retained = subprocess.check_output(['git', 'show', f'{commit}:{relative}'], cwd=ROOT)
        actual = (ROOT / relative).read_bytes().replace(b'\r\n', b'\n')
        assert actual == retained.replace(b'\r\n', b'\n'), relative
        hashes[relative] = hashlib.sha256(actual).hexdigest()
    counts = Counter({variant + metric: 0
                      for variant in ('original', 'filtered', 'filtered_size_floor')
                      for metric in ('_R4_condition', '_R4_R5_move_set_differences')})
    nodes, labels, failures = {}, Counter(), Counter()
    already_final = 0
    for k in chess.SQUARES:
        for q in chess.SQUARES:
            if not connected(k, q):
                continue
            for b in chess.SQUARES:
                if b in (k, q) or chess.square_distance(k, b) <= 1 or not cage(k, q, b):
                    continue
                board = board_at(k, q, b)
                if not board.is_valid():
                    continue
                position = k, q, b
                legal = list(board.legal_moves)
                width, height = dimensions(q, b)
                if min(width, height) > 1:
                    phase_three(position, legal, counts)
                    continue
                if width * height < 3:
                    continue
                if width * height == 3:
                    already_final += 1
                    assert outcome(k, q, b)[0] == 'continue'
                    continue
                rule, moves = one_line_moves(position, legal)
                labels[rule] += 1
                edges = []
                for move in moves:
                    nk, nq, _ = resulting(position, move)
                    result, replies = outcome(nk, nq, b)
                    if result in ('capture', 'stalemate'):
                        failures[result] += 1
                        edges.append((move.uci(), '-', result))
                    elif result == 'mate':
                        edges.append((move.uci(), '-', None))
                    else:
                        for reply in replies:
                            assert cage(nk, nq, reply)
                            w, h = dimensions(nq, reply)
                            assert min(w, h) == 1 and w * h >= 3
                            edges.append((move.uci(), chess.square_name(b) + chess.square_name(reply),
                                          None if w * h == 3 else (nk, nq, reply)))
                if not edges:
                    failures['gap'] += 1
                    edges = [('-', '-', 'gap')]
                nodes[position] = rule, edges
    values = solve(nodes)
    examples = {}
    for name, squares in [('old_rook_final', ('b6', 'c7', 'a8')),
                           ('new_rank_final', ('e6', 'd7', 'a8')),
                           ('new_file_final', ('c5', 'b5', 'a8')),
                           ('too_small', ('c6', 'b6', 'a8'))]:
        position = tuple(map(chess.parse_square, squares))
        result, replies = outcome(*position)
        examples[name] = {'white_king_queen_black_king': squares, 'result': result,
                          'black_destinations': [chess.square_name(s) for s in replies]}
    result = {
        'scope': 'Local R4 priority and a separate one-line-to-final-cage experiment; not a full method.',
        'code_and_checker_commit': commit, 'checker_and_input_sha256_lf': hashes,
        'python_chess_version': chess.__version__, 'R4_pointwise_check': dict(counts),
        'one_line_experiment': {
            'global_stalemate_filter': False,
            'queen_target_corner_inward_coordinates': [[3, 1], [1, 3]],
            'king_guide_corner_inward_coordinates': [2, 2],
            'already_final_entries': already_final, 'nonfinal_entries': len(nodes),
            'universally_successful_entries': len(values),
            'unresolved_or_failed_entries': len(nodes) - len(values),
            'failure_choices_or_gaps': dict(failures), 'rule_position_counts': dict(labels),
            'maximum_white_moves_to_final': max(values.values(), default=0),
            'white_move_bound_distribution': dict(sorted(Counter(values.values()).items())),
        }, 'position_examples': examples,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
