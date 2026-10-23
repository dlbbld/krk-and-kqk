"""Reproduce a frozen Grok KRK half-board submission's bounded claims.

The supplied selector remains unchanged. Its self-check is a single-turn
census plus corner-sequence traversal, not a complete game-graph measurement.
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
    original = source.read_bytes()
    command = [sys.executable, '-B', str(source), '--self-check']
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    marker = completed.stdout.find('{')
    summary = json.loads(completed.stdout[marker:]) if marker >= 0 else None
    spec = importlib.util.spec_from_file_location('frozen_grok_krk_half', source)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    # Independently replay the reported Q1 line using actual Black legal moves.
    board = chess.Board('5K1k/R7/8/8/8/8/8/8 w - - 0 1')
    state = None
    line = []
    for expected in ('a7a6', 'a6b6', 'b6h6'):
        result = module.select(board, state, explain=False)
        assert len(result['candidates']) == 1, result
        candidate = result['candidates'][0]
        assert candidate['uci'] == expected, candidate
        move = chess.Move.from_uci(candidate['uci'])
        assert move in board.legal_moves
        row = {'white': move.uci(), 'rule': candidate['rule'],
               'next': candidate['next']}
        board.push(move)
        state = candidate['next_state']
        if not board.is_checkmate():
            replies = list(board.legal_moves)
            assert len(replies) == 1, replies
            row['black'] = replies[0].uci()
            board.push(replies[0])
        line.append(row)
    assert board.is_checkmate()

    probes = []
    for label, fen, remembered in (
        ('B1 independent minima', '6k1/8/4K3/8/3R4/8/8/8 w - - 0 1', 'start'),
        ('Initial S3 unequal cage depths', '8/8/8/8/4k3/8/3R4/K7 w - - 0 1', 'start'),
        ('B1 resume with an existing cage', '5k2/8/8/8/3R4/8/1K6/8 w - - 0 1', 'b1'),
        ('Nonedge check continuation', '8/8/8/4k3/R7/4K3/8/8 w - - 0 1', 'start'),
    ):
        probe = chess.Board(fen)
        assert probe.is_valid(), fen
        result = module.select(probe, module.parse_state(remembered), explain=False)
        probes.append({'label': label, 'fen': fen, 'state': remembered,
                       'result': result})

    assert source.read_bytes() == original
    reproduced = (
        completed.returncode == 0 and summary is not None
        and summary['valid'] == 175168 and not summary['start_gap_examples']
        and all(summary['q'][q]['roots'] == 28
                and summary['q'][q]['leaves']['checkmate'] == 28
                and all(count == 0 for kind, count in summary['q'][q]['leaves'].items()
                        if kind != 'checkmate') for q in ('Q1', 'Q2'))
    )
    return {
        'scope': 'Single-turn census, corner trees and selected probes only.',
        'source_sha256_raw': hashlib.sha256(original).hexdigest(),
        'source_unchanged': True,
        'checker_sha256_lf': hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        'python': sys.version,
        'python_chess_version': chess.__version__,
        'self_check': {'command': command, 'exit_code': completed.returncode,
                       'stdout': completed.stdout, 'stderr': completed.stderr,
                       'summary': summary},
        'headline_claims_reproduced': reproduced,
        'reported_q1_line_replay': line,
        'reported_q1_line_is_mate': board.is_checkmate(),
        'interpretation_probes': probes,
        'full_defence_graph_checked': False,
        'draw_history_checked': False,
        'all_start_maximum': None,
        'all_start_mean': None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = inspect(args.source.resolve())
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode('utf-8'))
    print(json.dumps({k: result[k] for k in
                     ('headline_claims_reproduced', 'reported_q1_line_is_mate',
                      'full_defence_graph_checked', 'source_unchanged')}))


if __name__ == '__main__':
    main()
