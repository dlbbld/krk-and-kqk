"""Score the exercise roots independently and replay a UCI game for each one."""
import argparse
from functools import cache
from pathlib import Path
import sys

import chess
import chess.engine
import chess.pgn

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from method_tools import checked_graph_source
from checks.krk_half_edge_push_experiment import graph_data


def score_moves(edges, values):
    moves = {}
    for white, _, child, _ in edges:
        cost = 1 if child is None else 1 + values[child]
        moves[white] = max(cost, moves.get(white, 0))
    return moves


def mating_edge(board):
    rook, = board.pieces(chess.ROOK, chess.WHITE)
    king = board.king(chess.BLACK)
    if chess.square_rank(rook) == chess.square_rank(king):
        return chess.square_name(king)[1]
    assert chess.square_file(rook) == chess.square_file(king)
    return chess.square_name(king)[0]


def verify_forced_edge(game, root, positions, edges, values):
    longest_only = 'LongestEdge' in game.headers
    expected = game.headers['LongestEdge' if longest_only else 'ForcedEdge']
    first = game.headers.get('TrainingMove')

    @cache
    def visit(state):
        scores = score_moves(edges[state], values)
        for white, _, child, label in edges[state]:
            if state == root and first and white != first:
                continue
            cost = 1 if child is None else 1 + values[child]
            if cost != scores[white]:
                continue
            if longest_only and cost != values[state]:
                continue
            if label.startswith(('2.R', '2.F')):
                assert label.startswith('2.R' if expected.isdigit() else '2.F')
            if child is None:
                board = chess.Board(positions[state])
                board.push_uci(white)
                assert board.is_checkmate() and mating_edge(board) == expected
            else:
                visit(child)

    visit(root)


def check_game(game, engine, roots, positions, edges, values):
    board = game.board()
    state = roots[board.fen()]
    expected = int(game.headers['MethodMate'])
    assert values[state] == expected
    if 'ForcedEdge' in game.headers or 'LongestEdge' in game.headers:
        verify_forced_edge(game, state, positions, edges, values)
    node = game
    while not board.is_game_over():
        restricted = None
        if node is game and 'TrainingMove' in game.headers:
            restricted = [board.parse_uci(game.headers['TrainingMove'])]
        result = engine.play(board, chess.engine.Limit(time=1), game=game, root_moves=restricted,
                             info=chess.engine.INFO_SCORE)
        assert result.move in board.legal_moves
        white = result.move.uci()
        assert result.info['score'].white().mate() == values[state]
        assert score_moves(edges[state], values)[white] == values[state]
        replies = {black: (child, label) for move, black, child, label in edges[state] if move == white}
        node = node.add_variation(result.move)
        node.comment = next(iter(replies.values()))[1]
        board.push(result.move)
        if board.is_checkmate():
            assert set(replies) == {'-'}
            break
        assert set(replies) == {m.uci() for m in board.legal_moves}
        result = engine.play(board, chess.engine.Limit(time=1), game=game, info=chess.engine.INFO_SCORE)
        child, _ = replies[result.move.uci()]
        assert values[child] == values[state] - 1
        assert result.info['score'].white().mate() == values[child]
        node = node.add_variation(result.move)
        board.push(result.move)
        state = child
    assert board.is_checkmate() and board.ply() == 2 * expected - 1
    if 'LineEdge' in game.headers:
        assert mating_edge(board) == game.headers['LineEdge']
    game.headers['Result'] = board.result()
    print(f"{game.headers['Event']}: {expected} White moves, {board.peek().uci()} mates")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('method', choices=('half', 'quarter', 'queen'))
    parser.add_argument('graph', type=Path)
    parser.add_argument('engine', type=Path)
    parser.add_argument('exercises', type=Path)
    parser.add_argument('--solutions', type=Path)
    args = parser.parse_args()
    with args.graph.open() as stream:
        checked_graph_source(stream.readline() + stream.readline(), args.method)
    roots, longest, positions, _, edges, _ = graph_data(args.graph)
    assert len(roots) == (144508 if args.method == 'queen' else 175168)
    values = [0] * len(edges)
    for state in sorted(range(len(edges)), key=longest.__getitem__):
        assert all(child is None or longest[child] < longest[state] for _, _, child, _ in edges[state])
        values[state] = max(score_moves(edges[state], values).values())
    assert values == longest
    maximum = max(values[state] for state in roots.values())
    count = sum(values[state] == maximum for state in roots.values())
    print(f'{len(roots)} starts; longest permitted game {maximum} White moves from {count} starts')
    games = []
    with chess.engine.SimpleEngine.popen_uci(str(args.engine.resolve())) as engine, args.exercises.open() as fp:
        while (game := chess.pgn.read_game(fp)) is not None:
            assert not game.errors
            check_game(game, engine, roots, positions, edges, values)
            games.append(game)
    assert max(int(game.headers['MethodMate']) for game in games) == maximum
    if args.solutions:
        with args.solutions.open('w', encoding='utf-8', newline='\n') as fp:
            for game in games:
                print(game, file=fp, end='\n\n')


if __name__ == '__main__':
    main()
