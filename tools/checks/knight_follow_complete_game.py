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
    # Since 2026-11-30 the game follows the phase-one rules of 2026-11-28: the
    # queen starts on the edge, not in a corner, so 1.3 sends it to a corner.
    assert labels == ['1.3', '1.1', '2.1', '3.4', '3.2', '3.5', '3.4', '3.4', '4.4', '4.2', '4.2', '4.1']
    corners = (chess.A1, chess.H1, chess.A8, chess.H8)
    on_edge = lambda s: chess.square_file(s) in (0, 7) or chess.square_rank(s) in (0, 7)
    assert on_edge(q) and q not in corners and white[0].move.to_square in corners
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
    # 3.4 Follow: two moves from knight distance to knight distance, and
    # move 8 goes back to knight distance after Black has left it.
    follows = [n for n in white if rule(n) == '3.4']
    assert sum(at_knight_distance(n) for n in follows) == 2
    assert not at_knight_distance(white[7])
    # 3.5 Keep the queen in place on move 6.
    waiting = white[5]
    assert rule(waiting) == '3.5' and waiting.move.uci() == 'f1f2'
    waiting_cage = cage(*pieces(waiting.parent.board()))
    assert waiting_cage and not waiting_cage.contains(waiting.move.to_square)
    inversions = [n for n in white if rule(n) == '3.2']
    assert [chess.square_rank(n.move.from_square) for n in inversions] == [0]
    for node in inversions:
        old = cage(*pieces(node.parent.board()))
        new = cage(*pieces(node.board()))
        assert old and new and old.corner != new.corner
    # The king's walk: 4.4 diagonally, then 4.2 twice along the shared rank.
    approach = [n for n in white if rule(n) in ('4.2', '4.3', '4.4')]
    assert [rule(n) for n in approach] == ['4.4', '4.2', '4.2']
    assert [diagonal(n.move) for n in approach] == [True] + [False]*2
    k, q, b = pieces(approach[0].parent.board())
    final = final_cage(k, q, b)
    assert final
    support = next(s for lock, s in TABLE[final.corner] if lock == q)
    assert approach[-1].move.to_square == support
    route = [approach[0].move.from_square] + [n.move.to_square for n in approach]
    assert route == [chess.F2, chess.E3, chess.D3, chess.C3]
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
    # reached in phase four, 4.1 plays the same move.
    with (path.parent / 'kqk-knight-follow-illustrated-corner-mate.pgn').open(encoding='utf-8') as stream:
        short = chess.pgn.read_game(stream)
    assert decide('start', *pieces(short.board()))[:2] == ('Z1', ['d7b7'])
    assert decide('M2', *pieces(short.board()))[:2] == ('M2', ['d7b7'])
    assert rule(short.next()) == '0.1' and rule(white[-1]) == '4.1'
    line = '\t'.join(('knight-follow', game.headers['FEN'],
                      ','.join(n.move.uci() for n in nodes), ','.join(labels)))
    replay = subprocess.run([str(args.controller.resolve())], input=line+'\n', text=True, capture_output=True)
    assert replay.returncode == 0, replay.stderr
    assert replay.stdout.startswith('source\t'+source_digest()+'\n')
    result = dict(passed=True, runtime_source_identity=source_digest(), white_moves=len(white),
                  initial_construction_unavailable=True, first_move_to_a_corner=True,
                  first_cage_move=2, knight_distance_move=3,
                  edge_rank_inversions=1, inversion_ranks=[1], following_moves=len(follows),
                  keep_the_queen_in_place_move=6, knight_distance_regained_move=8,
                  written_model_replay_passed=True, target_cage_mate_labels_depend_on_continuation=True,
                  final_king_route=[chess.square_name(s) for s in route],
                  controller_output=replay.stdout.strip())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
