"""The complete games in the explanations of the KRK half-board method document.

Three games are printed there as tables, every White move with its rule and
Black's reply: one game of rank play and one of file play in which every rule
of phase one and of that direction occurs, and the longest defence. In the two
rule games the check in king opposition occurs twice: once Black retreats and
the half cage shrinks, and once it is mate. Black's first eight replies are
chosen so that every rule occurs; from move 9 on Black plays a longest
defence, which was established on the method's graph when the games were
chosen and is not checked again here. The games
are PGN files with a rule tag on every White move; the example-games check
replays every such file through the method's graph. This module renders the
tables from the files and checks that the method document prints exactly
them, with the rule titles of the playing instructions.

usage: krk_half_explanation_games.py           print the section
       krk_half_explanation_games.py --check   compare the method document with the files
"""
from pathlib import Path
import re
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
DOCUMENT = ROOT / 'docs/methods/krk-half-board-method.md'
EXAMPLES = ROOT / 'docs/methods/examples'
GAMES = (
    ('krk-half-explanation-rank.pgn', 'Rank play: every rule of phase one and of the rank instructions'),
    ('krk-half-explanation-file.pgn', 'File play: every rule of phase one and of the file instructions'),
    ('krk-half-illustrated-longest.pgn', 'The longest defence'),
)
REQUIRED = {
    'krk-half-explanation-rank.pgn': ['1.1', '1.2', '1.3', '1.4'] + [f'2.R{n}' for n in range(1, 8)],
    'krk-half-explanation-file.pgn': ['1.1', '1.2', '1.3', '1.4'] + [f'2.F{n}' for n in range(1, 8)],
}
RULE = re.compile(r'\[%rule ([\w.()]+)\]')
TITLE = re.compile(r'^- \*\*(\d\.[RF]?\d) ([^*]+?)\.\*\*', re.MULTILINE)


def rule_titles(document):
    """{'1.2': 'Reach the edge', ...} from the playing instructions."""
    instructions = document[document.index('## Playing instructions'):document.index('## Explanations')]
    return dict(TITLE.findall(instructions))


def rows(path):
    """(start board, [(number, White move, rule number, Black reply or '')])."""
    game = chess.pgn.read_game(path.open(encoding='utf-8'))
    assert game is not None and not game.errors, path.name
    board, nodes, out = game.board(), list(game.mainline()), []
    start = board.copy()
    for index in range(0, len(nodes), 2):
        tag = RULE.search(nodes[index].comment)
        assert tag, (path.name, index // 2 + 1, 'no rule tag')
        white = board.san(nodes[index].move)
        board.push(nodes[index].move)
        black = ''
        if index + 1 < len(nodes):
            black = board.san(nodes[index + 1].move)
            board.push(nodes[index + 1].move)
        out.append((index // 2 + 1, white, tag[1], black))
    assert board.is_checkmate(), path.name
    return start, out


def position(board):
    names = (('White king', chess.KING, chess.WHITE), ('White rook', chess.ROOK, chess.WHITE),
             ('Black king', chess.KING, chess.BLACK))
    return ', '.join(f'{name} {chess.square_name(next(iter(board.pieces(kind, colour)))).upper()}'
                     for name, kind, colour in names) + '.'


def table(name, heading, titles):
    board, lines = rows(EXAMPLES / name)
    used = [rule for _, _, rule, _ in lines]
    for rule in REQUIRED.get(name, ()):
        assert rule in used, (name, 'rule does not occur', rule)
    if name in REQUIRED:
        assert set(used) == set(REQUIRED[name]), (name, 'another rule occurs', set(used) - set(REQUIRED[name]))
        check = used[-1]
        assert check.endswith('4') and check in used[:-1], (name, 'no check in king opposition before the mating one')
    out = [f'**{heading}, {len(lines)} White moves**', '', position(board), '', f'[FEN "{board.fen()}"].', '',
           '| Move | White | Rule | Black |', '| --- | --- | --- | --- |']
    out += [f'| {number} | {white} | {rule} {titles[rule]} | {black} |' for number, white, rule, black in lines]
    out += ['', f'[Game file](examples/{name})']
    return '\n'.join(out)


def section(document):
    titles = rule_titles(document)
    return '\n\n'.join(table(name, heading, titles) for name, heading in GAMES)


def check(document=None):
    document = DOCUMENT.read_text(encoding='utf-8') if document is None else document
    titles = rule_titles(document)
    explanations = document[document.index('## Explanations'):]
    for name, heading in GAMES:
        expected = table(name, heading, titles)
        if explanations.count(expected) != 1:
            raise SystemExit(f'The method document does not print the game of {name} as the file has it')
    return len(GAMES)


if __name__ == '__main__':
    if sys.argv[1:] == ['--check']:
        print(f'{check()} complete games in the explanations agree with their game files')
    else:
        print(section(DOCUMENT.read_text(encoding='utf-8')))
