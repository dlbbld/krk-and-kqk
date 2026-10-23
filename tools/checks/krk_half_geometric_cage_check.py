"""Check the proposed local B1 safety wording and guarded-tightening geometry.

This is a proposal check against the frozen literal independent selector.
It does not edit or measure a changed production controller.
"""
import argparse
import hashlib
import json
from pathlib import Path

import chess

from krk_half_grok_measurement_check import import_file


def inspect(source):
    before = source.read_bytes()
    literal = import_file('frozen_half_for_geometric_proposal', source)
    depth_functions = (literal.rank_cage_depth_geometry, literal.file_cage_depth_geometry)
    counts = {'legal_starts': 0, 'uncaged_starts': 0, 'uncaged_starts_with_B1': 0,
              'B1_choices': 0, 'attacked_guarded_B1_choices': 0,
              'B1_candidate_set_differences': 0,
              'rank_tightening_candidates': 0, 'file_tightening_candidates': 0,
              'guarded_rank_tightening_candidates': 0, 'guarded_file_tightening_candidates': 0}
    samples = {}
    board = chess.Board(None)
    for wk in chess.SQUARES:
        for bk in chess.SQUARES:
            if chess.square_distance(wk, bk) <= 1:
                continue
            for rook in chess.SQUARES:
                if rook in (wk, bk):
                    continue
                board.clear_board()
                board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                board.set_piece_at(rook, chess.Piece(chess.ROOK, chess.WHITE))
                board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                board.turn = chess.WHITE
                if not board.is_valid():
                    continue
                counts['legal_starts'] += 1
                old_depths = [fn(wk, rook, bk) for fn in depth_functions]
                rook_moves = [move for move in board.legal_moves if move.from_square == rook]
                for axis, depth, fn in zip(('rank', 'file'), old_depths, depth_functions):
                    if depth is None:
                        continue
                    for move in rook_moves:
                        new_depth = fn(wk, move.to_square, bk)
                        if new_depth is None or new_depth >= depth:
                            continue
                        counts[axis + '_tightening_candidates'] += 1
                        if chess.square_distance(wk, move.to_square) == 1:
                            counts['guarded_' + axis + '_tightening_candidates'] += 1
                if any(depth is not None for depth in old_depths):
                    continue
                counts['uncaged_starts'] += 1
                # Safety is local to B1 and applied before each axis's minimum.
                eligible = [move for move in rook_moves
                            if chess.square_distance(move.to_square, bk) > 1
                            or chess.square_distance(move.to_square, wk) == 1]
                proposed = set()
                for fn in depth_functions:
                    choices = [(fn(wk, move.to_square, bk), move.uci()) for move in eligible]
                    choices = [(d, move) for d, move in choices if d is not None]
                    if choices:
                        smallest = min(d for d, _ in choices)
                        proposed.update(move for d, move in choices if d == smallest)
                current = {c.move.uci() for c in literal.evaluate_phase1(board, cage_reading='legal_capture')
                           if c.rule == 'B1'}
                if proposed != current:
                    counts['B1_candidate_set_differences'] += 1
                    samples.setdefault('difference', {'fen': board.fen(), 'current': sorted(current),
                                                      'proposed': sorted(proposed)})
                if proposed:
                    counts['uncaged_starts_with_B1'] += 1
                counts['B1_choices'] += len(proposed)
                for uci in proposed:
                    dest = chess.Move.from_uci(uci).to_square
                    if chess.square_distance(dest, bk) == 1 and chess.square_distance(dest, wk) == 1:
                        counts['attacked_guarded_B1_choices'] += 1
    assert counts['legal_starts'] == 175168
    assert counts['B1_candidate_set_differences'] == 0, samples
    assert counts['guarded_rank_tightening_candidates'] == 0
    assert counts['guarded_file_tightening_candidates'] == 0
    sample = chess.Board('8/8/8/1k6/8/RK6/8/8 w - - 0 1')
    choices = literal.select_candidates(sample, cage_reading='legal_capture')
    assert [(c.move.uci(), c.rule) for c in choices] == [('a3a4', 'B1')]
    samples['requested_B1_example'] = {'fen': sample.fen(), 'choices': [c.move.uci() for c in choices],
                                       'destination_attacked': True, 'destination_guarded': True}
    btm = chess.Board('8/8/8/1k6/R7/8/8/K7 b - - 0 1')
    capture = chess.Move.from_uci('b5a4')
    assert btm.is_valid() and capture in btm.legal_moves
    depth = literal.rank_cage_depth_geometry(chess.A1, chess.A4, chess.B5)
    btm.push(capture)
    samples['requested_geometric_cage_example'] = {
        'before_fen': '8/8/8/1k6/R7/8/8/K7 b - - 0 1', 'rank_depth': depth,
        'rook_capture_legal': True, 'after_capture_insufficient_material': btm.is_insufficient_material()}
    assert source.read_bytes() == before
    return {'scope': 'B1 equivalence on every uncaged legal White start, plus all same-axis geometric tightening moves.',
            'source_sha256_raw': hashlib.sha256(before).hexdigest(),
            'source_unchanged': True, 'python_chess_version': chess.__version__,
            'counts': counts, 'examples': samples,
            'production_controller_changed': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = inspect(args.source.resolve())
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
