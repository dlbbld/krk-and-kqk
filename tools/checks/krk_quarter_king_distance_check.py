"""Check the proposed strict king-distance reduction after adopted R1 fails.

Enumerates all legal phase-three boards using the independent coordinate model,
and checks a counterexample separately with python-chess. No rules are changed.
"""
from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path
import sys

import chess
import krk_quarter_noncrossing_shrink_check as research

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest


def main():
    m = research.model()
    phase_boards, shrink_boards = 0, 0
    by_rule, choice_counts, gaps_by_rule, gaps_by_distance = Counter(), Counter(), Counter(), Counter()
    first_gap = None
    for k, r, b in product(range(64), repeat=3):
        if not m['legal_wtm'](k, r, b) or m['cage_size'](k, r, b) is None:
            continue
        if min(m['cage_shape'](r, b)) <= 1:
            continue
        phase_boards += 1
        state = (k, r, b, False, 0, False)
        current = research.choices(m, state, 'noncrossing')
        if current[0][0] == 'R1':
            shrink_boards += 1
            continue
        rule = current[0][0]
        by_rule[rule] += 1
        distance = m['kdist'](k, b)
        moves = [v for v in m['white_moves'](k, r, b)
                 if v[1] == r and v[0] != k and m['adj'](v[0], r)
                 and m['kdist'](v[0], b) < distance]
        choice_counts[len(moves)] += 1
        if not moves:
            gaps_by_rule[rule] += 1
            gaps_by_distance[distance] += 1
            if first_gap is None:
                first_gap = {'king': chess.square_name(k), 'rook': chess.square_name(r),
                             'black': chess.square_name(b), 'rule': rule, 'distance': distance}

    # Current method's blocked-target example, verified using another move generator.
    board = chess.Board('8/8/8/4K3/3R4/4k3/8/8 w - - 0 1')
    k, r, b = chess.E5, chess.D4, chess.E3
    assert board.is_valid() and m['kdist'](k, b) == 2
    guards = [move for move in board.legal_moves if move.from_square == k
              and chess.square_distance(move.to_square, r) == 1]
    assert {v.uci() for v in guards} == {'e5d5'}
    assert all(chess.square_distance(v.to_square, b) == 2 for v in guards)
    rook_shrinks = []
    original_size = m['cage_size'](k, r, b)
    for move in board.legal_moves:
        if move.from_square != r or research.crosses(r, move.to_square, b):
            continue
        size = m['cage_size'](k, move.to_square, b)
        if size is not None and size < original_size:
            rook_shrinks.append(move.uci())
    assert not rook_shrinks
    assert research.choices(m, (k, r, b, False, 0, False), 'noncrossing') == [('R4', chess.D5, r)]
    result = {'source': source_digest(), 'phase_three_boards': phase_boards,
              'r1_shrink_boards': shrink_boards, 'king_move_boards': sum(by_rule.values()),
              'current_king_rules': dict(by_rule), 'reducing_king_move_counts': dict(choice_counts),
              'no_reducing_move_boards': sum(gaps_by_rule.values()),
              'no_reducing_move_by_rule': dict(gaps_by_rule),
              'no_reducing_move_by_king_distance': dict(gaps_by_distance), 'first_gap': first_gap,
              'counterexample': {'fen': board.fen(), 'noncrossing_rook_shrinks': rook_shrinks,
                'legal_rook_guarding_king_moves': [move.uci() for move in guards],
                'king_distance_before': 2, 'king_distance_after': 2},
              'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'model_sha256': hashlib.sha256((ROOT/'tools/checks/review12_check.py').read_bytes()).hexdigest(),
              'research_helper_sha256': hashlib.sha256((ROOT/'tools/checks/krk_quarter_noncrossing_shrink_check.py').read_bytes()).hexdigest()}
    (ROOT/'decisions/evidence/krk-quarter-king-distance-results.json').write_text(
        json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
