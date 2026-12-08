"""Render a complete annotated game for the formal method explanations."""
from pathlib import Path
import re

import chess
import chess.pgn


EXAMPLES = Path(__file__).resolve().parents[1] / 'docs/methods/examples'
RULE = re.compile(r'\[%rule ([\w.()]+)\]')
LONGEST = {
    'krk-half': (37, 60, 8, 9_801_024),
    'krk-quarter': (36, 1_096, 137, 3_505_320_360),
    'kqk-knight-follow': (31, 56, 7, 175),
}


def read_game(path):
    with path.open(encoding='utf-8') as stream:
        game = chess.pgn.read_game(stream)
    assert game is not None and not game.errors, path.name
    return game


def rows(path):
    """Return the starting board and each White move, rule, and Black reply."""
    game = read_game(path)
    start = game.board()
    board = start.copy()
    assert board.turn == chess.WHITE, path.name
    nodes = iter(game.mainline())
    result = []
    for node in nodes:
        tag = RULE.search(node.comment)
        assert tag, (path.name, board.fullmove_number, 'no rule tag')
        number = board.fullmove_number
        white = board.san(node.move)
        board.push(node.move)
        reply = next(nodes, None)
        black = ''
        if reply is not None:
            black = board.san(reply.move)
            board.push(reply.move)
        result.append((number, white, tag[1], black))
    assert board.is_checkmate(), path.name
    return start, result


def position(board):
    pieces = ((chess.WHITE, chess.KING), (chess.WHITE, chess.QUEEN),
              (chess.WHITE, chess.ROOK), (chess.BLACK, chess.KING))
    names = []
    for colour, kind in pieces:
        for square in board.pieces(kind, colour):
            side = 'White' if colour else 'Black'
            names.append(f'{side} {chess.piece_name(kind)} {chess.square_name(square).upper()}')
    return ', '.join(names) + '.'


def game_table(heading, name, board, moves, titles):
    unit = 'White move' if len(moves) == 1 else 'White moves'
    title = heading if heading == 'A longest defense' else f'{heading}, {len(moves)} {unit}'
    lines = [f'**{title}**', '', position(board), '', f'[FEN "{board.fen()}"].', '',
             '| Move | White | Rule | Black |', '| --- | --- | --- | --- |']
    lines.extend(f'| {number} | {white} | {rule} {titles[rule]} | {black} |'
                 for number, white, rule, black in moves)
    lines += ['', f'[Annotated PGN](examples/{name})']
    return '\n'.join(lines)


def longest_counts(method):
    maximum, starts, distinct_starts, distinct_games = LONGEST[method]
    return (f'The maximum of {maximum} White moves can be reached from {starts:,} starting positions '
            'on the labelled board.\n'
            f'Counting rotations and reflections as the same gives **{distinct_starts:,} distinct starting positions**\n'
            f'and **{distinct_games:,} distinct complete games** of that length. A different White choice\n'
            'or Black reply counts as a different game unless one rotation or reflection maps\n'
            'the starting position and every move of one game onto the other.\n'
            '[How the games were counted](../../decisions/longest-games-up-to-symmetry-2026-12-03.md)')
