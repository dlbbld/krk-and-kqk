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
    lines, details = [], {}
    for axis, name in [('R', 'rank'), ('F', 'file')]:
        path = ROOT / f'docs/methods/examples/krk-half-illustrated-complete-{name}.pgn'
        with path.open(encoding='utf-8') as stream:
            game = chess.pgn.read_game(stream)
        assert game and not game.errors
        assert game.headers['Source'] == source_digest()
        assert cage(game.board(), 'R') is None and cage(game.board(), 'F') is None
        mainline = list(game.mainline())
        white = mainline[::2]
        assert len(white) == 12 and rule(white[0]) == '1.1'
        assert cage(mainline[1].board(), axis) == 5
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
        assert rule(white[5]) == f'2.{axis}4' and not white[5].board().is_checkmate()
        assert cage(mainline[11].board(), axis) == 3
        trap = white[9]
        assert rule(trap) == f'2.{axis}5' and len(trap.variations) == 2
        assert cage(trap.variations[0].board(), axis) == 2
        assert cage(trap.variations[1].board(), axis) is None
        assert [rule(n) for n in list(trap.variations[1].mainline())[::2]] == [f'2.{axis}5(1)', f'2.{axis}5(2)']
        assert rule(white[-1]) == f'2.{axis}4'
        branches = list(leaves(game))
        assert len(branches) == 2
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
        details[name] = dict(main_line_white_moves=12, complete_branches=2, initial_cage_depth=5,
                             all_seven_rules=True, first_two_king_approaches='diagonal, straight',
                             opposition_shrink_move=6, mate_trap_move=10, opposition_mate_move=12)
    replay = subprocess.run([str(args.controller.resolve())], input='\n'.join(lines)+'\n', text=True, capture_output=True)
    assert replay.returncode == 0, replay.stderr
    assert replay.stdout.startswith('source\t'+source_digest()+'\n')
    result = dict(passed=True, runtime_source_identity=source_digest(), games=details, controller_output=replay.stdout.strip())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
