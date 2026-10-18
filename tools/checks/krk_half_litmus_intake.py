"""Bounded intake probes of a supplied KRK half-board selector; no repairs.

This is not an exhaustive graph or draw-history check. Pass the retained
independent source as --source and write results with --output.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import chess


def inspect(source):
    data = source.read_bytes()
    spec = importlib.util.spec_from_file_location('independent_krk_half', source)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    fen = 'k7/2K1R3/8/8/8/8/8/8 w - - 0 1'
    board = chess.Board(fen)
    move = chess.Move.from_uci('e7b7')
    candidate_sets = {}
    for reading in ('unattacked', 'legal_capture'):
        candidate_sets[reading] = [
            {'move': c.move.uci(), 'san': board.san(c.move), 'rule': c.full_label}
            for c in module.select_candidates(board, cage_reading=reading)
        ]
    # Inspect the claimed destination independently; do not push an illegal move.
    destination = board.copy()
    destination.remove_piece_at(chess.E7)
    destination.set_piece_at(chess.B7, chess.Piece(chess.ROOK, chess.WHITE))
    destination.turn = chess.BLACK
    sample_fen = '8/8/8/4k3/8/8/8/R3K3 w - - 0 1'
    commands = []
    for extra in (['--candidates-only'], []):
        command = [sys.executable, '-B', str(source), '--fen', sample_fen, *extra]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        commands.append({'command': command, 'exit_code': result.returncode,
                         'stdout': result.stdout, 'stderr': result.stderr})
    assert hashlib.sha256(source.read_bytes()).digest() == hashlib.sha256(data).digest()
    return {
        'scope': 'Bounded coordinator checks only; no exhaustive method verdict.',
        'source_sha256_raw': hashlib.sha256(data).hexdigest(),
        'source_unchanged': True,
        'python_chess_version': chess.__version__,
        'reported_witness': {
            'fen': fen, 'valid_start': board.is_valid(),
            'claimed_move': move.uci(), 'move_is_legal': move in board.legal_moves,
            'blocking_piece': 'White king c7, between e7 and b7',
            'candidate_sets': candidate_sets,
            'hypothetical_destination_is_stalemate': destination.is_stalemate(),
            'conclusion': 'The destination is stalemate, but the proposed rook move cannot reach it legally.'
        },
        'sample_commands': commands,
        'exhaustive_run_complete': False,
        'all_start_maximum': None, 'all_start_mean': None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = inspect(args.source.resolve())
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result['reported_witness'], indent=2))


if __name__ == '__main__':
    main()
