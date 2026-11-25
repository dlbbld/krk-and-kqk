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
from kqk_knight_document_model import cage, final_cage, queen_moves, guarded, unattacked, TABLE, decide, after_white
from rule_labels import number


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
    # 2.1 since 2026-11-25: the queen moves to knight distance and keeps the
    # valid quarter cage's corner.
    before = cage(*pieces(white[2].parent.board()))
    after = cage(*pieces(white[2].board()))
    assert before and after and before.corner == after.corner
    def at_knight_distance(node):
        _, queen, black = pieces(node.parent.board())
        return {abs(chess.square_file(queen) - chess.square_file(black)),
                abs(chess.square_rank(queen) - chess.square_rank(black))} == {1, 2}
    def reaches_knight_distance(node):
        _, queen, black = pieces(node.board())
        return {abs(chess.square_file(queen) - chess.square_file(black)),
                abs(chess.square_rank(queen) - chess.square_rank(black))} == {1, 2}
    assert not at_knight_distance(white[2]) and reaches_knight_distance(white[2])
    # 3.4 Follow: three moves from knight distance to knight distance, and
    # move 8 goes back to knight distance after Black has left it.
    assert labels.count('3.3') == 1 and labels.count('3.4') == 4
    assert labels[3] == '3.5' and labels[7] == '3.4'
    follows = [n for n in white if rule(n) == '3.4']
    assert sum(at_knight_distance(n) for n in follows) == 3
    assert not at_knight_distance(white[7])
    waiting = white[3]
    assert waiting.move.uci() == 'f1e1'
    waiting_cage = cage(*pieces(waiting.parent.board()))
    assert waiting_cage and not waiting_cage.contains(waiting.move.to_square)
    inversions = [n for n in white if rule(n) == '3.3']
    assert [chess.square_file(n.move.from_square) for n in inversions] == [0]
    for node in inversions:
        old = cage(*pieces(node.parent.board()))
        new = cage(*pieces(node.board()))
        assert old and new and old.corner != new.corner
    approach = [n for n in white if rule(n) == '4.1']
    assert [diagonal(n.move) for n in approach] == [True]*2 + [False]*3
    k, q, b = pieces(approach[0].parent.board())
    final = final_cage(k, q, b)
    assert final
    support = next(s for lock, s in TABLE[final.corner] if lock == q)
    assert approach[-1].move.to_square == support
    route = [approach[0].move.from_square] + [n.move.to_square for n in approach]
    assert route == [chess.E1, chess.D2, chess.C3, chess.C4, chess.C5, chess.C6]
    memory = 'start'
    for node in nodes:
        assert node.move in board.legal_moves
        if board.turn:
            selected, candidates, continuation = decide(memory, *pieces(board))
            assert number('knight-follow', selected) == rule(node)
            assert node.move.uci() in candidates
        board.push(node.move)
        if not board.turn:
            memory = after_white(continuation, *pieces(board))
        assert not board.is_repetition(3) and not board.is_fifty_moves()
    assert board.is_checkmate()
    # Same placement, different history: as a start, phase zero's 0.1 mates;
    # reached in phase four, 4.2 plays the same move.
    with (path.parent / 'kqk-knight-follow-illustrated-corner-mate.pgn').open(encoding='utf-8') as stream:
        short = chess.pgn.read_game(stream)
    assert decide('start', *pieces(short.board()))[:2] == ('Z1', ['d7b7'])
    assert decide('M1', *pieces(short.board()))[:2] == ('M2', ['d7b7'])
    assert rule(short.next()) == '0.1' and rule(white[-1]) == '4.2'
    line = '\t'.join(('knight-follow', game.headers['FEN'],
                      ','.join(n.move.uci() for n in nodes), ','.join(labels)))
    replay = subprocess.run([str(args.controller.resolve())], input=line+'\n', text=True, capture_output=True)
    assert replay.returncode == 0, replay.stderr
    assert replay.stdout.startswith('source\t'+source_digest()+'\n')
    result = dict(passed=True, runtime_source_identity=source_digest(), white_moves=len(white),
                  initial_construction_unavailable=True, first_move_to_king_free_edge_file=True,
                  corner_move_needed=False, first_cage_move=2, knight_distance_move=3,
                  edge_file_inversions=1, inversion_files=['a'], following_moves=len(follows),
                  king_waiting_move=4, knight_distance_regained_move=8,
                  written_model_replay_passed=True, target_cage_mate_labels_depend_on_continuation=True,
                  final_king_route=[chess.square_name(s) for s in route],
                  controller_output=replay.stdout.strip())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
