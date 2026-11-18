"""Check the two complete half-board walkthroughs and their refusal variations."""
import argparse
import json
import re
from pathlib import Path
import subprocess
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest
from companion_walkthrough_features import leaves, rule, diagonal


def cage(board, axis):
    coord = chess.square_rank if axis == 'R' else chess.square_file
    k, r, b = map(coord, (board.king(chess.WHITE), next(iter(board.pieces(chess.ROOK, chess.WHITE))), board.king(chess.BLACK)))
    return (8-r if b > r else r+1) if (k-r)*(b-r) < 0 else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controller', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    lines, details, games = [], {}, []
    for axis, name in [('R', 'rank'), ('F', 'file')]:
        path = ROOT / f'docs/methods/examples/krk-half-illustrated-complete-{name}.pgn'
        with path.open(encoding='utf-8') as stream:
            game = chess.pgn.read_game(stream)
        assert game and not game.errors
        games.append(game)
        assert game.headers['Source'] == source_digest()
        assert cage(game.board(), 'R') is None and cage(game.board(), 'F') is None
        mainline = list(game.mainline())
        white = mainline[::2]
        assert len(white) == 15 and [rule(n) for n in white[:3]] == ['1.2', '1.3', '1.1']
        for node in mainline[:4]:
            assert cage(node.board(), 'R') is None and cage(node.board(), 'F') is None
        edge = white[0].board()
        rook = next(iter(edge.pieces(chess.ROOK, chess.WHITE)))
        assert any(coord(rook) in (0, 7) and all(coord(edge.king(c)) != coord(rook) for c in chess.COLORS)
                   for coord in (chess.square_file, chess.square_rank))
        assert white[1].move.to_square in (chess.A1, chess.A8, chess.H1, chess.H8)
        assert cage(mainline[5].board(), axis) == 5
        assert {f'2.{axis}{n}' for n in range(1, 8)} <= {rule(n) for n in white}
        approach = [n for n in white if rule(n) == f'2.{axis}6']
        assert diagonal(approach[0].move) and not diagonal(approach[1].move)
        for node in white:
            if rule(node) not in (f'2.{axis}6', f'2.{axis}7'):
                continue
            board = node.parent.board()
            r = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
            b = board.king(chess.BLACK)
            along, cross = ((chess.square_rank, chess.square_file) if axis == 'R'
                            else (chess.square_file, chess.square_rank))
            a = along(r) - (1 if along(b) > along(r) else -1)
            c = cross(b) + (1 if cross(b) <= 3 else -1)
            target = chess.square(c, a) if axis == 'R' else chess.square(a, c)
            stated = re.search(r'approach square(?: is|:)? ([a-h][1-8])', node.comment)
            assert stated and chess.parse_square(stated[1]) == target, node.comment
        assert rule(white[6]) == f'2.{axis}4' and not white[6].board().is_checkmate()
        assert cage(mainline[13].board(), axis) == 3
        trap = white[4]
        assert rule(trap) == f'2.{axis}5' and len(trap.variations) == 2
        assert cage(trap.parent.board(), axis) == 5
        assert cage(trap.variations[0].board(), axis) == 4
        assert cage(trap.variations[1].board(), axis) is None
        assert [rule(n) for n in list(trap.variations[1].mainline())[::2]] == [f'2.{axis}5(1)', f'2.{axis}5(2)']
        assert rule(white[-1]) == f'2.{axis}4'
        branches = list(leaves(game))
        assert len(branches) == 2
        assert [len(branch[::2]) for branch in branches] == [15, 7]
        for branch in branches:
            board = game.board()
            labels, moves = [], []
            assert board.is_valid() and board.turn and board.halfmove_clock == 0
            for node in branch:
                assert node.move in board.legal_moves
                if board.turn:
                    labels.append(rule(node))
                moves.append(node.move.uci())
                board.push(node.move)
                assert not board.is_repetition(3) and not board.is_fifty_moves()
            assert board.is_checkmate()
            lines.append('\t'.join(('half', game.headers['FEN'], ','.join(moves), ','.join(labels))))
        details[name] = dict(main_line_white_moves=15, refusal_white_moves=7,
                             retreat_continuation_white_moves=10, refusal_continuation_white_moves=2,
                             complete_branches=2, initial_cage_depth=5,
                             cage_build_move=3, opening_rules=['1.2', '1.3', '1.1'],
                             all_seven_rules=True, first_two_king_approaches='diagonal, straight',
                             opposition_shrink_move=7, mate_trap_move=5, opposition_mate_move=15)
    for rank_branch, file_branch in zip(leaves(games[0]), leaves(games[1]), strict=True):
        for rank_node, file_node in zip(rank_branch, file_branch, strict=True):
            assert rank_node.board().transform(chess.flip_diagonal).fen() == file_node.board().fen()
            if rank_node.parent.board().turn:
                assert rule(rank_node).replace('.R', '.F') == rule(file_node)
    assert games[0].board().transform(chess.flip_diagonal).fen() == games[1].board().fen()
    replay = subprocess.run([str(args.controller.resolve())], input='\n'.join(lines)+'\n', text=True, capture_output=True)
    assert replay.returncode == 0, replay.stderr
    assert replay.stdout.startswith('source\t'+source_digest()+'\n')
    result = dict(passed=True, runtime_source_identity=source_digest(), games=details, controller_output=replay.stdout.strip())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
