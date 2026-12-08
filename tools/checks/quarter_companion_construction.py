"""Verify construction, both shrinking techniques and the transposed KRK games."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest
from companion_walkthrough_features import rule


def rook(board):
    return next(iter(board.pieces(chess.ROOK, chess.WHITE)))


def guarded(board):
    return chess.square_distance(board.king(chess.WHITE), rook(board)) == 1


def cage(board):
    rx, ry = chess.square_file(rook(board)), chess.square_rank(rook(board))
    black = board.king(chess.BLACK)
    bx, by = chess.square_file(black), chess.square_rank(black)
    if rx == bx or ry == by:
        return None
    cx, cy = (0 if bx < rx else 7), (0 if by < ry else 7)
    squares = {chess.square(x, y)
               for x in range(min(rx, cx), max(rx, cx) + 1)
               for y in range(min(ry, cy), max(ry, cy) + 1)}
    if board.king(chess.WHITE) in squares or len(squares) == 4:
        return None
    return len(squares), chess.square_name(chess.square(cx, cy))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controller', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    games, lines, details = [], [], {}
    for name, axis in [('rank', 'R'), ('file', 'F')]:
        path = ROOT / f'docs/methods/examples/krk-quarter-illustrated-complete-{name}.pgn'
        with path.open(encoding='utf-8') as stream:
            game = chess.pgn.read_game(stream)
        assert game and not game.errors and game.headers['Source'] == source_digest()
        games.append(game)
        nodes = list(game.mainline())
        white = nodes[::2]
        assert len(white) == 18
        labels = [rule(n) for n in white]
        assert labels[:3] == ['1.3', '2.3', '2.2']
        assert {'3.1', '3.2(1)', '3.2(2)', '3.3', '3.4'} <= set(labels)
        assert {f'4.{axis}{n}' for n in range(1, 5)} <= set(labels)
        board = game.board()
        assert board.is_valid() and board.turn and board.halfmove_clock == 0
        assert not guarded(board) and cage(board) is None
        assert all(cage(n.board()) is None for n in nodes[:4])
        assert guarded(nodes[0].board())
        initial = cage(nodes[5].board())
        assert initial and initial[0] == 24
        shrink = white[4]
        before, after = shrink.parent.board(), shrink.board()
        # Move 4 is the king waiting move, rule 3.4 since 2026-11-29.
        assert rule(white[3]) == '3.4' and rule(shrink) == '3.1'
        assert cage(before) == initial and cage(after) == (20, initial[1])
        assert before.king(chess.WHITE) == after.king(chess.WHITE)
        for node in nodes:
            assert node.move in board.legal_moves
            board.push(node.move)
            assert not board.is_repetition(3) and not board.is_fifty_moves()
            assert board.is_checkmate() or guarded(board)
        assert board.is_checkmate()
        lines.append('\t'.join(('quarter', game.headers['FEN'],
                                ','.join(n.move.uci() for n in nodes), ','.join(labels))))
        details[name] = dict(white_moves=18, opening_rules=labels[:3],
                             first_cage_move=3, first_cage_area=24,
                             direct_rook_shrink_move=5, area_after_direct_shrink=20,
                             king_stays_put_for_direct_shrink=True,
                             all_reduction_and_preparation_rules=True,
                             rook_guarded_after_connection_until_final_mate=True)
    assert games[0].board().transform(chess.flip_diagonal).fen() == games[1].board().fen()
    for rank_node, file_node in zip(games[0].mainline(), games[1].mainline(), strict=True):
        assert rank_node.board().transform(chess.flip_diagonal).fen() == file_node.board().fen()
        if rank_node.parent.board().turn:
            assert rule(rank_node).replace('.R', '.F') == rule(file_node)
    replay = subprocess.run([str(args.controller.resolve())], input='\n'.join(lines)+'\n',
                            text=True, capture_output=True)
    assert replay.returncode == 0, replay.stderr
    assert replay.stdout.startswith('source\t'+source_digest()+'\n')
    result = dict(passed=True, runtime_source_identity=source_digest(), exact_transpose=True,
                  games=details, controller_output=replay.stdout.strip())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
