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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--fen', action='append', required=True)
    args = parser.parse_args()
    result = inspect_examples(args.source.resolve(), args.fen)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
