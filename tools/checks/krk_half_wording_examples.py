"""Check legality and selector choices in supplied wording-feedback examples."""
import argparse
import hashlib
import json
from pathlib import Path

import chess

from krk_half_grok_measurement_check import import_file


def inspect_examples(source, fens):
    before = source.read_bytes()
    selector = import_file('frozen_gemini_wording_examples', source)
    examples = []
    for fen in fens:
        board = chess.Board(fen)
        result = {'fen': fen, 'valid_white_start': board.is_valid(),
                  'status': int(board.status()),
                  'black_already_attacked': board.is_attacked_by(chess.WHITE, board.king(chess.BLACK))}
        if board.is_valid():
            result['candidate_sets'] = {
                reading: [{'uci': c.move.uci(), 'rule': c.full_label,
                           'next_state': repr(c.next_state)}
                          for c in selector.select_candidates(board, cage_reading=reading)]
                for reading in ('unattacked', 'legal_capture')}
        else:
            result['outside_method_scope'] = True
        examples.append(result)
    assert source.read_bytes() == before
    return {'source_sha256_raw': hashlib.sha256(before).hexdigest(),
            'source_unchanged': True, 'python_chess_version': chess.__version__,
            'examples': examples}


def inspect_grok_boundaries(source, fens):
    """Inspect actual rank moves and a hypothetical second-line constraint.

    This checks geometry at separate legal starts. It does not apply the
    hypothetical constraint to the selector or measure an alternative method.
    """
    before = source.read_bytes()
    selector = import_file('frozen_grok_wording_examples', source)
    examples = []
    for fen in fens:
        board = chess.Board(fen)
        assert board.is_valid(), fen
        wk, bk, rook = selector.locate(board)
        actual = selector.select(board, selector.parse_state('rank'), explain=False)
        rows = []
        for candidate in actual['candidates']:
            move = chess.Move.from_uci(candidate['uci'])
            assert move in board.legal_moves
            row = {'uci': move.uci(), 'rule': candidate['rule']}
            if move.from_square == wk:
                old_side = chess.square_file(wk) - chess.square_file(rook)
                new_side = chess.square_file(move.to_square) - chess.square_file(rook)
                row['stays_strictly_on_own_side_of_unused_rook_file'] = old_side * new_side > 0
            rows.append(row)
        examples.append({'fen': fen, 'valid_white_start': True,
                         'rank_cage_depth': selector.cage_depth(wk, bk, rook, selector.RANK),
                         'file_cage_depth': selector.cage_depth(wk, bk, rook, selector.FILE),
                         'rank_targets': [chess.square_name(s) for s in selector.king_targets(wk, bk, rook, 'rank')],
                         'actual_rank_candidates': rows})
    assert source.read_bytes() == before
    return {'scope': 'Actual rank selection plus a geometric unused-file comparison; no alternative method adopted.',
            'source_sha256_raw': hashlib.sha256(before).hexdigest(),
            'source_unchanged': True, 'python_chess_version': chess.__version__,
            'examples': examples}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--fen', action='append', required=True)
    parser.add_argument('--kind', choices=('gemini', 'grok-boundary'), default='gemini')
    args = parser.parse_args()
    check = inspect_examples if args.kind == 'gemini' else inspect_grok_boundaries
    result = check(args.source.resolve(), args.fen)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
