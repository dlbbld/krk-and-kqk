"""Reproduce the L1 discrepancy in Gemini's frozen initial quarter-board code.

Check the reported counterexample in all board symmetries and confirm the
distinct four-square mating-cage reading. No author controller is used.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import chess

SOURCE = '1cf3cb3e1bd33d5cbd72c21c31d69a8a35d067dd43d015353341ca094920b69c'


def check(folder):
    path = folder / 'kqk.py'
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SOURCE
    spec = importlib.util.spec_from_file_location('frozen_gemini_quarter', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    witnesses = []
    transforms = (lambda f, r: (f, r), lambda f, r: (7-f, r),
                  lambda f, r: (f, 7-r), lambda f, r: (7-f, 7-r),
                  lambda f, r: (r, f), lambda f, r: (7-r, f),
                  lambda f, r: (r, 7-f), lambda f, r: (7-r, 7-f))
    for transform in transforms:
        def square(s):
            return chess.square(*transform(chess.square_file(s), chess.square_rank(s)))
        board = chess.Board(None)
        for original, symbol in ((chess.C6, 'K'), (chess.F7, 'Q'), (chess.D8, 'k')):
            board.set_piece_at(square(original), chess.Piece.from_symbol(symbol))
        assert board.is_valid()
        assert [module.check_phase_entry(i, board) for i in range(6)] == [False]*4 + [True, False]
        rule, candidates, _ = module.select_candidates(board, {'mode': 'start'})
        assert rule == 'L3' and candidates
        assert not module.evaluate_rule('L1', board, {})
        mate = chess.Move(square(chess.F7), square(chess.D7))
        assert mate in board.legal_moves
        before = board.fen()
        board.push(mate)
        assert board.is_checkmate() and not list(board.legal_moves)
        assert board.is_attacked_by(chess.WHITE, square(chess.E8))
        witnesses.append({'fen': before, 'permitted_L1_mate': mate.uci(),
                          'received_rule': rule, 'received_candidates': [m.uci() for m in candidates],
                          'claimed_escape_square_attacked': chess.square_name(square(chess.E8))})
    assert len({w['fen'] for w in witnesses}) == 8
    four_square_cases = []
    for corner, lock, support, mate_square in module.FINAL_TABLE:
        board = chess.Board(None)
        for sq, symbol in ((corner, 'k'), (lock, 'Q'), (support, 'K')):
            board.set_piece_at(sq, chess.Piece.from_symbol(symbol))
        assert board.is_valid()
        rule, candidates, _ = module.select_candidates(board, {'mode': 'start'})
        mate = chess.Move(lock, mate_square)
        assert rule == 'A1' and mate in candidates
        board.push(mate)
        assert board.is_checkmate()
        cage = module.get_cage(mate_square, corner, support)
        assert cage['size'] == 4
        four_square_cases.append({'corner': chess.square_name(corner), 'mate': mate.uci()})
    return {'source_sha256_raw': SOURCE, 'L1_discrepancy_witnesses': witnesses,
            'four_square_cages_are_permitted_mates': four_square_cases,
            'production_controller_compared': False, 'exhaustive_method_measurement': False,
            'selector_modified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.input)
    result['checker_sha256_lf'] = hashlib.sha256(
        Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2)+'\n').encode())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
