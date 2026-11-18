"""Check the complete Knight Follow teaching game's requested features."""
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
from companion_walkthrough_features import rule, diagonal
from kqk_knight_document_model import cage, final_cage, queen_moves, guarded, unattacked, TABLE


def pieces(board):
    return board.king(chess.WHITE), next(iter(board.pieces(chess.QUEEN, chess.WHITE))), board.king(chess.BLACK)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controller', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    path = ROOT / 'docs/methods/examples/kqk-knight-follow-illustrated-complete.pgn'
    with path.open(encoding='utf-8') as stream:
        game = chess.pgn.read_game(stream)
    assert game and not game.errors and game.headers['Source'] == source_digest()
    board = game.board()
    assert board.is_valid() and board.turn and board.halfmove_clock == 0
    k, q, b = pieces(board)
    assert cage(k, q, b) is None
    assert not any(cage(k, m.to_square, b) and (guarded(k, m.to_square) or unattacked(b, m.to_square))
                   for m in queen_moves(k, q, b)), 'A direct initial construction exists'
    nodes = list(game.mainline())
    white = nodes[::2]
    labels = [rule(n) for n in white]
    assert labels[:3] == ['1.2', '1.1', '2.1']
    edge = white[0].move.to_square
    assert chess.square_file(edge) in (0, 7) and chess.square_rank(edge) not in (0, 7)
    assert all(chess.square_file(s) != chess.square_file(edge) for s in (k, b))
    assert cage(*pieces(nodes[1].board())) is None
    before = cage(*pieces(white[2].parent.board()))
    after = cage(*pieces(white[2].board()))
    assert before and after and before.corner == after.corner
    assert (len(before.files)*len(before.ranks), len(after.files)*len(after.ranks)) == (56, 48)
    assert labels.count('3.3') == 2 and labels.count('3.5') == 4
    inversions = [n for n in white if rule(n) == '3.3']
    assert [chess.square_file(n.move.from_square) for n in inversions] == [0, 7]
    for node in inversions:
        old = cage(*pieces(node.parent.board()))
        new = cage(*pieces(node.board()))
        assert old and new and old.corner != new.corner
    approach = [n for n in white if rule(n) == '4.1']
    assert [diagonal(n.move) for n in approach] == [True]*4 + [False]*2
    k, q, b = pieces(approach[0].parent.board())
    final = final_cage(k, q, b)
    assert final
    support = next(s for lock, s in TABLE[final.corner] if lock == q)
    assert approach[-1].move.to_square == support
    route = [approach[0].move.from_square] + [n.move.to_square for n in approach]
    assert route == [chess.B1, chess.C2, chess.D3, chess.E4, chess.F5, chess.F6, chess.F7]
    for node in nodes:
        assert node.move in board.legal_moves
        board.push(node.move)
        assert not board.is_repetition(3) and not board.is_fifty_moves()
    assert board.is_checkmate()
    line = '\t'.join(('knight-follow', game.headers['FEN'],
                      ','.join(n.move.uci() for n in nodes), ','.join(labels)))
    replay = subprocess.run([str(args.controller.resolve())], input=line+'\n', text=True, capture_output=True)
    assert replay.returncode == 0, replay.stderr
    assert replay.stdout.startswith('source\t'+source_digest()+'\n')
    result = dict(passed=True, runtime_source_identity=source_digest(), white_moves=len(white),
                  initial_construction_unavailable=True, first_move_to_king_free_edge_file=True,
                  corner_move_needed=False, first_cage_move=2, shrink_move=3,
                  edge_file_inversions=2, inversion_files=['a', 'h'], following_moves=4,
                  final_king_route=[chess.square_name(s) for s in route],
                  controller_output=replay.stdout.strip())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
