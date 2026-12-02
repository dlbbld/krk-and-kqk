"""Rule examples and complete games in the explanations of the KRK quarter-board and KQK Knight Follow documents.

Daniel asked on 2026-12-02 for the structure the KRK half-board document has: an example for every rule, every
move of a manoeuvre where the rule is one, one game that uses most of the rules, and the longest defence.

tools/method_explanation_examples.json names the examples. A one-move example is a legal starting position;
the method's program gives its permitted first moves and their rule, and this module requires that all of
them belong to the rule shown. An example of several moves and each complete game is a PGN file with a rule
tag on every White move; the example-games check replays every such file through the method's graph. The
module renders both sections of a method document and checks that the document prints exactly them.

usage: method_explanation_examples.py METHOD           print the two sections
       method_explanation_examples.py --check          compare both method documents with the examples
"""
import json
from pathlib import Path
import re
import subprocess
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / 'docs/methods/examples'
SPEC = json.loads((Path(__file__).with_suffix('.json')).read_text(encoding='utf-8'))
PROGRAM = {'krk-quarter': ('krk_daniel', '--quarter'), 'kqk-knight-follow': ('kqk_daniel', '--knight-follow')}
DOCUMENT = {'krk-quarter': 'docs/methods/krk-quarter-board-method.md',
            'kqk-knight-follow': 'docs/methods/kqk-knight-follow-method.md'}
RULE = re.compile(r'\[%rule ([\w.()]+)\]')
NAMES = {chess.KING: 'king', chess.QUEEN: 'queen', chess.ROOK: 'rook'}
WORDS = ['zero', 'one', 'two', 'three', 'four', 'five']


def program(method, command, fen=None):
    exe, flag = PROGRAM[method]
    return subprocess.run([str(ROOT / 'target/release' / exe), flag, command], input=None if fen is None else fen + '\n',
                          capture_output=True, text=True, check=True).stdout.splitlines()


def number(label):
    """'3.2(1) King to shrink target' and '3.2' both give '3.2'."""
    return re.sub(r'\(\d+\)$', '', label.split()[0])


def position(board):
    pieces = [(colour, kind) for colour, kind in ((chess.WHITE, chess.KING), (chess.WHITE, chess.QUEEN),
                                                  (chess.WHITE, chess.ROOK), (chess.BLACK, chess.KING))
              if board.pieces(kind, colour)]
    return ', '.join(f"{'White' if colour else 'Black'} {NAMES[kind]} "
                     f'{chess.square_name(next(iter(board.pieces(kind, colour)))).upper()}'
                     for colour, kind in pieces) + '.'


def choice(sans):
    moves = [f'**{san}**' for san in sans]
    if len(moves) == 1:
        return 'White plays ' + moves[0] + '.'
    return 'White may play ' + (' or '.join(moves) if len(moves) == 2 else ', '.join(moves[:-1]) + ', or ' + moves[-1]) + '.'


def game_rows(name):
    """(start board, [(number, White move, rule tag, Black reply or '')])."""
    game = chess.pgn.read_game((EXAMPLES / name).open(encoding='utf-8'))
    assert game is not None and not game.errors, name
    board, nodes, out = game.board(), list(game.mainline()), []
    start = board.copy()
    for index in range(0, len(nodes), 2):
        tag = RULE.search(nodes[index].comment)
        assert tag, (name, index // 2 + 1, 'no rule tag')
        white = board.san(nodes[index].move)
        board.push(nodes[index].move)
        black = ''
        if index + 1 < len(nodes):
            black = board.san(nodes[index + 1].move)
            board.push(nodes[index + 1].move)
        out.append((index // 2 + 1, white, tag[1], black))
    assert board.is_checkmate(), name
    return start, out


def example(method, entry):
    heading = f"**Example — {entry['rule']}: {entry['title']}**"
    if 'fen' in entry:
        board = chess.Board(entry['fen'])
        lines = program(method, 'moves', entry['fen'])
        assert lines and all(line.startswith(entry['fen'] + ' | ') for line in lines), (entry, lines)
        moves = [line.split(' | ') for line in lines]
        wrong = [label for _, _, label in moves if number(label) != entry['rule']]
        assert not wrong, (entry['rule'], 'another rule applies in the example position', wrong)
        played = choice(sorted({board.san(chess.Move.from_uci(uci)) for _, uci, _ in moves}))
    else:
        board, rows = game_rows(entry['file'])
        shown = rows[:entry['show']]
        assert all(number(tag) == entry['rule'] for _, _, tag, _ in shown[entry.get('lead', 0):]), entry
        text = [f'{n}.{white}' + (f' {black}' if black and n < entry['show'] else '') for n, white, _, black in shown]
        if entry.get('lead'):
            first = ' '.join(f'{n}.{white} {black}' for n, white, _, black in shown[:entry['lead']])
            played = f"After **{first}**, White plays **{' '.join(text[entry['lead']:])}**."
        else:
            played = 'White plays **' + ' '.join(text) + '**.'
    return '\n\n'.join([heading, position(board), f'[FEN "{board.fen()}"].', played])


def table(method, entry, titles):
    board, rows = game_rows(entry['file'])
    out = [f"**{entry['heading']}, {len(rows)} White moves**", '', position(board), '', f'[FEN "{board.fen()}"].', '',
           '| Move | White | Rule | Black |', '| --- | --- | --- | --- |']
    out += [f'| {n} | {white} | {tag} {titles[tag]} | {black} |' for n, white, tag, black in rows]
    out += ['', f"[Game file](examples/{entry['file']})"]
    return '\n'.join(out)


def sections(method, document):
    spec = SPEC[method]
    titles = {}
    for label in program(method, 'labels'):
        tag, title = label.split(' ', 1)
        titles.setdefault(tag, title)
    phases = dict(re.findall(r'^### Phase (\w+): (.+)$', document[:document.index('## Explanations')], re.MULTILINE))
    out = ['### Complete games', '', spec['games_text'], '']
    out += ['\n\n'.join(table(method, entry, titles) for entry in spec['games']), '']
    out += ['### The rules in detail, with examples', '',
            'Each position gives the applicable rule, its FEN and every permitted first move.\n'
            'Where the rule is a manoeuvre, the example gives every move of the manoeuvre.\n'
            'Open the group for the phase you want to check.', '']
    for digit in sorted({entry['rule'][0] for entry in spec['examples']}):
        word = WORDS[int(digit)]
        out += ['<details>', f'<summary>Phase {word}: {phases[word]}</summary>', '']
        out += ['\n\n'.join(example(method, entry) for entry in spec['examples'] if entry['rule'][0] == digit), '', '</details>', '']
    return '\n'.join(out)


def check(method, document=None):
    document = (ROOT / DOCUMENT[method]).read_text(encoding='utf-8') if document is None else document
    expected = sections(method, document)
    if document[document.index('## Explanations'):].count(expected) != 1:
        raise SystemExit(f'The method document of {method} does not print the rule examples and games as specified')
    return len(SPEC[method]['examples']), len(SPEC[method]['games'])


if __name__ == '__main__':
    if sys.argv[1:] == ['--check']:
        for name in SPEC:
            examples, games = check(name)
            print(f'{name}: {examples} rule examples and {games} complete games agree with the program and the game files')
    else:
        print(sections(sys.argv[1], (ROOT / DOCUMENT[sys.argv[1]]).read_text(encoding='utf-8')))
