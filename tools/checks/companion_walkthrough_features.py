"""Verify the requested teaching features and every branch of two companion PGNs.

Run with the current illustrated_game_moves Rust helper. This checks selected
examples, not a whole-domain measurement or a new playing instruction.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest

FILES = {
    'half': 'krk-half-illustrated-both-checks.pgn',
    'knight-follow': 'kqk-knight-follow-illustrated-diagonal-straight.pgn',
}


def leaves(node, path=()):
    if not node.variations:
        yield path
    for child in node.variations:
        yield from leaves(child, path + (child,))


def rule(node):
    return re.search(r'\[%rule ([\w.()]+)\]', node.comment)[1]


def diagonal(move):
    return (chess.square_file(move.from_square) != chess.square_file(move.to_square)
            and chess.square_rank(move.from_square) != chess.square_rank(move.to_square))


def inspect():
    games = {}
    lines, branches = [], {}
    for method, name in FILES.items():
        path = ROOT / 'docs/methods/examples' / name
        with path.open(encoding='utf-8') as stream:
            game = chess.pgn.read_game(stream)
            assert chess.pgn.read_game(stream) is None
        assert game and not game.errors
        assert game.headers['Source'] == source_digest()
        games[method] = game
        count = 0
        for nodes in leaves(game):
            board = game.board()
            assert board.is_valid() and board.turn and board.halfmove_clock == 0
            labels, moves = [], []
            for node in nodes:
                assert node.move in board.legal_moves
                if board.turn:
                    labels.append(rule(node))
                board.push(node.move)
                assert not board.is_repetition(3) and not board.is_fifty_moves()
                moves.append(node.move.uci())
            assert board.is_checkmate() and len(labels) == 7
            lines.append('\t'.join((method, game.headers['FEN'], ','.join(moves), ','.join(labels))))
            count += 1
        branches[name] = {'complete_lines': count, 'sha256_lf': hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()}

    half = list(games['half'].mainline())
    white = half[::2]
    assert [rule(n) for n in white] == ['2.R6', '2.R6', '2.R4', '2.R6', '2.R5', '2.R5(1)', '2.R5(2)']
    assert diagonal(white[0].move) and not diagonal(white[1].move)
    assert [n.move.uci() for n in white[:2]] == ['a2b3', 'b3b4']
    before_check = white[2].parent.board()
    k, b = before_check.king(chess.WHITE), before_check.king(chess.BLACK)
    assert chess.square_file(k) == chess.square_file(b) and chess.square_distance(k, b) == 2
    checked = white[2].board()
    assert checked.is_check() and not checked.is_checkmate()
    # Every legal opposition-check reply retreats from rank 6 to rank 7.
    assert {chess.square_rank(m.to_square) for m in checked.legal_moves} == {6}
    trap = white[4]
    assert trap.board().is_check()
    assert {n.move.uci() for n in trap.variations} == {'a7a6', 'a7a8'}
    retreat = next(n for n in trap.variations if n.move.uci() == 'a7a8')
    assert [rule(n) for n in list(retreat.mainline())[::2]] == ['2.R6', '2.R4']
    assert branches[FILES['half']]['complete_lines'] == 2

    follow = list(games['knight-follow'].mainline())[::2]
    # The king's walk since 2026-11-28: 4.4 diagonally, then 4.2 along the file.
    approach = [n for n in follow if rule(n) in ('4.2', '4.3', '4.4')]
    assert [rule(n) for n in approach] == ['4.4', '4.2', '4.2']
    assert [n.move.uci() for n in approach] == ['d3c4', 'c4c5', 'c5c6']
    assert [diagonal(n.move) for n in approach] == [True, False, False]
    assert all(n.parent.board().piece_at(chess.D7) == chess.Piece(chess.QUEEN, chess.WHITE) for n in approach)
    assert follow[-1].move.uci() == 'd7b7' and rule(follow[-1]) == '4.1'
    return lines, {'runtime_source_identity': source_digest(), 'games': branches,
                   'half_diagonal_then_straight': True,
                   'opposition_check_forces_one_rank_retreat': True,
                   'mate_trap_refusal_and_retreat_lines_complete': True,
                   'knight_follow_diagonal_then_two_straight_steps': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controller', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    lines, result = inspect()
    replay = subprocess.run([str(args.controller.resolve())], input='\n'.join(lines)+'\n', text=True, capture_output=True)
    assert replay.returncode == 0, replay.stderr
    assert replay.stdout.startswith('source\t'+result['runtime_source_identity']+'\n')
    result.update(passed=True, controller_output=replay.stdout.strip())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
