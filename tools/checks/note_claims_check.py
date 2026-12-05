#!/usr/bin/env python3
"""Check every factual claim that a Note of a method document makes.

Notes are explanation, not playing instruction, but they state facts. For
each of the three methods this check reads the Notes from the instruction
part of the method document and requires that every Note is one it knows.
It then tests each claim: a claim about play on every choice and reply of the
exported graph, a claim about geometry on every placement it speaks of, with
python-chess for the legal moves.

Usage: note_claims_check.py METHOD graph.tsv [--json receipt.json]
METHOD is krk-half, krk-quarter or kqk-knight-follow.
"""
import collections
import json
from pathlib import Path
import re
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
DOCUMENT = {'krk-half': 'docs/methods/krk-half-board-method.md',
            'krk-quarter': 'docs/methods/krk-quarter-board-method.md',
            'kqk-knight-follow': 'docs/methods/kqk-knight-follow-method.md'}
CORNERS = [(0, 0), (0, 7), (7, 0), (7, 7)]
SQUARES = [(f, r) for f in range(8) for r in range(8)]
KNIGHT = [(1, 2), (2, 1)]


def notes(method, text=None):
    """The Notes of the instruction part, each as one line of text."""
    if text is None:
        text = (ROOT / DOCUMENT[method]).read_text(encoding='utf-8')
    part = text[text.index('\n## Definitions'):text.index('\n## Explanations')]
    found = []
    for paragraph in re.split(r'\n\s*\n|\n(?=- \*\*)', part):
        line = ' '.join(paragraph.split())
        if line.startswith('**Note:**'):
            found.append(line[len('**Note:**'):].strip())
    return found


def cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def knight(a, b):
    return sorted((abs(a[0] - b[0]), abs(a[1] - b[1]))) == [1, 2]


def parse(fen):
    pieces = {}
    for rank, row in zip(range(7, -1, -1), fen.split()[0].split('/')):
        file = 0
        for symbol in row:
            if symbol.isdigit():
                file += int(symbol)
            else:
                pieces[symbol] = (file, rank)
                file += 1
    return pieces['K'], pieces.get('R') or pieces['Q'], pieces['k']


def square(text):
    return (ord(text[0]) - 97, int(text[1]) - 1)


def board(wk, piece, bk, symbol, white_to_move):
    b = chess.Board(None)
    b.set_piece_at(chess.square(*wk), chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(chess.square(*piece), chess.Piece(symbol, chess.WHITE))
    b.set_piece_at(chess.square(*bk), chess.Piece(chess.KING, chess.BLACK))
    b.turn = chess.WHITE if white_to_move else chess.BLACK
    return b


def block(piece, corner):
    return {(f, r) for f in range(min(piece[0], corner[0]), max(piece[0], corner[0]) + 1)
            for r in range(min(piece[1], corner[1]), max(piece[1], corner[1]) + 1)}


def quarter_cage(wk, piece, bk):
    """(corner, files, ranks) of the quarter cage, or None; shared by the rook and the queen method."""
    for corner in CORNERS:
        squares = block(piece, corner)
        if bk in squares and bk[0] != piece[0] and bk[1] != piece[1] and wk not in squares:
            return corner, abs(corner[0] - piece[0]) + 1, abs(corner[1] - piece[1]) + 1
    return None


class Graph:
    def __init__(self, lines):
        self.fen, self.value, self.choices = {}, {}, collections.defaultdict(dict)
        for line in lines:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'node':
                self.fen[f[1]], self.value[f[1]] = f[5], int(f[4])
            elif f[0] == 'edge':
                number, _, title = f[6].partition(' ')
                choice = self.choices[f[1]].setdefault(f[2], dict(move=f[3], number=number, title=title, replies=[]))
                choice['replies'].append((f[4], None if f[5] == '-' else f[5]))

    def all_choices(self):
        for node, choices in self.choices.items():
            for choice in choices.values():
                yield node, choice

    def most_on_one_game(self, counted):
        """The largest number of counted choices on any game from any node."""
        most = {}
        for node in sorted(self.choices, key=lambda n: self.value[n]):
            best = 0
            for choice in self.choices[node].values():
                after = max((most[t] for _, t in choice['replies'] if t is not None), default=0)
                best = max(best, counted(choice) + after)
            most[node] = best
        return max(most.values(), default=0)


class Report:
    def __init__(self):
        self.claims = {}

    def claim(self, name, cases, exceptions):
        self.claims[name] = dict(cases=cases, exceptions=exceptions[:5], holds=bool(cases) and not exceptions)


def phases_forward(graph, report):
    cases, exceptions = 0, []
    for node, choice in graph.all_choices():
        for _, target in choice['replies']:
            if target is None:
                continue
            cases += 1
            later = min(c['number'][0] for c in graph.choices[target].values())
            if later < choice['number'][0]:
                exceptions.append((graph.fen[node], choice['number'], later))
    report.claim('Phases go forward only', cases, exceptions)


# ---- KRK half-board ---------------------------------------------------------

def half(graph, report):
    cases, exceptions = 0, []
    for rook in SQUARES:
        for bk in SQUARES:
            for axis in (0, 1):  # 1: rank play, 0: file play on the other coordinate
                if abs(bk[axis] - rook[axis]) != 1:
                    continue
                along = 1 - axis
                target = [0, 0]
                target[axis] = rook[axis] - (bk[axis] - rook[axis])
                target[along] = bk[along] + (1 if bk[along] <= 3 else -1)
                if not 0 <= target[axis] <= 7:
                    continue
                cases += 1
                if not knight(tuple(target), bk):
                    exceptions.append((rook, bk, tuple(target)))
    report.claim("The king approach square is a knight's move from Black's king", cases, exceptions)
    phases_forward(graph, report)


# ---- KRK quarter-board ------------------------------------------------------

def one_line(wk, rook, bk):
    cage = quarter_cage(wk, rook, bk)
    if cage is None or (cage[1], cage[2]) == (2, 2):
        return None
    corner, files, ranks = cage
    if ranks == 2:
        kind = 'rank'
    elif files == 2:
        kind = 'file'
    else:
        return None
    squares = block(rook, corner)
    locks = [s for s in SQUARES if knight(s, corner)]
    return corner, kind, [s for s in locks if s in squares], [s for s in locks if s not in squares]


def quarter(graph, report):
    # A quarter cage of two times two squares with the rook guarded and Black's king in the corner.
    cases, exceptions = 0, []
    for corner in CORNERS:
        rook = (1 if corner[0] == 0 else 6, 1 if corner[1] == 0 else 6)
        for wk in SQUARES:
            if cheb(wk, rook) != 1 or wk in block(rook, corner) or wk == corner:
                continue
            b = board(wk, rook, corner, chess.ROOK, False)
            if not b.is_valid():
                continue
            cases += 1
            if not b.is_stalemate():
                exceptions.append(b.fen())
    report.claim('Two times two quarter cage, rook guarded, Black in the corner: stalemate', cases, exceptions)

    # The target cage leaves the corner and one square next to it, and confines Black to them.
    cases, exceptions = 0, []
    for wk in SQUARES:
        for rook in SQUARES:
            for bk in SQUARES:
                if len({wk, rook, bk}) < 3 or cheb(wk, bk) <= 1:
                    continue
                line = one_line(wk, rook, bk)
                if line is None or [rook] != line[2] or [wk] != line[3]:
                    continue
                corner = line[0]
                free = {s for s in block(rook, corner) if s[0] != rook[0] and s[1] != rook[1]}
                cases += 1
                confined = all(
                    {(chess.square_file(m.to_square), chess.square_rank(m.to_square))
                     for m in board(wk, rook, s, chess.ROOK, False).legal_moves} <= free for s in free)
                if not (len(free) == 2 and corner in free and all(cheb(s, corner) <= 1 for s in free) and confined):
                    exceptions.append((wk, rook, bk))
    report.claim('Target cage: the corner and one square next to it, Black confined to them', cases, exceptions)
    phases_forward(graph, report)

    most = graph.most_on_one_game(lambda c: c['number'] == '2.3')
    report.claim('2.3 is played at most once', sum(c['number'] == '2.3' for _, c in graph.all_choices()),
                 [] if most <= 1 else [f'{most} times on one game'])
    cases, exceptions = 0, []
    for node, choice in graph.all_choices():
        if choice['number'] != '2.3':
            continue
        for _, target in choice['replies']:
            cases += 1
            cage = quarter_cage(*parse(graph.fen[target]))
            valid = cage is not None and (cage[1], cage[2]) != (2, 2)
            rules = {c['number'][:3] for c in graph.choices[target].values()}
            if not (valid or rules <= {'2.1', '2.2'}):
                exceptions.append((graph.fen[target], sorted(rules)))
    report.claim('After the reply to 2.3: a valid quarter cage, or 2.1 or 2.2 supplies the move', cases, exceptions)

    cases, exceptions = 0, []
    for node, choice in graph.all_choices():
        if choice['number'] == '3.1':
            cases += 1
            if cheb(square(choice['move'][:2]), square(choice['move'][2:])) > 2:
                exceptions.append((graph.fen[node], choice['move']))
    report.claim('When 3.1 applies, the rook moves at most two squares', cases, exceptions)

    cases, exceptions = 0, []
    for node, choice in graph.all_choices():
        if not choice['number'].startswith('4.'):
            continue
        before = one_line(*parse(graph.fen[node]))
        for _, target in choice['replies']:
            after = one_line(*parse(graph.fen[target]))
            if before and after and before[0] == after[0]:
                cases += 1
                if before[2:] != after[2:]:
                    exceptions.append((graph.fen[node], choice['move']))
    report.claim('The lock squares do not change while the one-line quarter cage keeps its corner', cases, exceptions)

    cases, exceptions = 0, []
    for node, choice in graph.all_choices():
        if choice['number'] in ('1.1(1)', '2.1(1)', '1.1(2)', '2.1(2)') and 'waiting move' in choice['title']:
            cases += 1
            if len(choice['replies']) != 1 or choice['replies'][0][1] is None:
                exceptions.append((graph.fen[node], choice['move']))
    report.claim('Rare corner start mate: exactly one legal reply after the first and after the second move',
                 cases, exceptions)


# ---- KQK Knight Follow ------------------------------------------------------

LOCKS = {(0, 7): ['d7', 'b5'], (7, 7): ['e7', 'g5'], (0, 0): ['d2', 'b4'], (7, 0): ['e2', 'g4']}


def valid_queen_cage(wk, queen, bk):
    cage = quarter_cage(wk, queen, bk)
    if cage is None or knight(queen, cage[0]) or (abs(queen[0] - cage[0][0]), abs(queen[1] - cage[0][1])) == (1, 1):
        return None
    return cage


def target_cage(wk, queen, bk):
    cage = valid_queen_cage(wk, queen, bk)
    return cage is not None and queen in [square(s) for s in LOCKS[cage[0]]]


def knight_follow(graph, report):
    cases, exceptions = 0, []
    for corner in CORNERS:
        for queen in SQUARES:
            if not (knight(queen, corner) or (abs(queen[0] - corner[0]), abs(queen[1] - corner[1])) == (1, 1)):
                continue
            size = sorted((abs(queen[0] - corner[0]) + 1, abs(queen[1] - corner[1]) + 1))
            for wk in SQUARES:
                if wk in block(queen, corner) or cheb(wk, corner) <= 1:
                    continue
                b = board(wk, queen, corner, chess.QUEEN, False)
                cases += 1
                if knight(queen, corner):
                    good = size == [2, 3] and not any(b.legal_moves) and not b.is_check()
                else:
                    good = size == [2, 2] and b.is_check()
                if not good:
                    exceptions.append(b.fen())
    report.claim("Queen a knight's move from the corner: two by three squares and no legal move; "
                 'diagonally next to it: two by two squares and check', cases, exceptions)
    phases_forward(graph, report)

    corner_rules = lambda c: c['number'] in ('1.3', '1.4')
    most = graph.most_on_one_game(corner_rules)
    report.claim('Rules 1.3 and 1.4 are played at most once in total', sum(corner_rules(c) for _, c in graph.all_choices()),
                 [] if most <= 1 else [f'{most} times on one game'])
    cases, exceptions = 0, []
    for node, choice in graph.all_choices():
        if not corner_rules(choice):
            continue
        for _, target in choice['replies']:
            wk, queen, bk = parse(graph.fen[target])
            for following in graph.choices[target].values():
                cases += 1
                to = square(following['move'][2:])
                built = following['move'][:2] == 'abcdefgh'[queen[0]] + str(queen[1] + 1) and valid_queen_cage(wk, to, bk)
                if following['number'] != '1.1' or not built:
                    exceptions.append((graph.fen[target], following['number'], following['move']))
    report.claim('After 1.3 or 1.4, 1.1 builds a valid quarter cage on our next move', cases, exceptions)

    cases, exceptions = 0, []
    for node, choice in graph.all_choices():
        if choice['number'] != '3.1':
            continue
        wk, queen, bk = parse(graph.fen[node])
        b = chess.Board(graph.fen[node])
        reachable = [s for s in LOCKS[bk] if chess.Move(chess.square(*queen), chess.parse_square(s)) in b.legal_moves]
        cases += 1
        if reachable != [choice['move'][2:]] or not target_cage(wk, square(choice['move'][2:]), bk):
            exceptions.append((graph.fen[node], choice['move'], reachable))
    report.claim('At 3.1 the queen reaches exactly one of the two lock squares, and the move creates the target cage',
                 cases, exceptions)


# Complete Note texts, with whitespace normalized by notes(), and their checked claims.
PHASE_NOTE = 'Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it.'
KNOWN = {
    'krk-half': {
        "The king approach square is a knight's move from Black's king.":
            ["The king approach square is a knight's move from Black's king"],
        PHASE_NOTE: ['Phases go forward only'],
    },
    'krk-quarter': {
        ("If our king guards the rook in a quarter cage of two times two squares and Black's king is in the corner, "
         "Black has no legal move when it is Black's turn. This is stalemate."):
            ['Two times two quarter cage, rook guarded, Black in the corner: stalemate'],
        ("In the target cage, only two squares of the quarter cage are not on the rook's rank or file: "
         "the quarter cage's corner and one square next to it. Black's king is confined to these two squares."):
            ['Target cage: the corner and one square next to it, Black confined to them'],
        PHASE_NOTE: ['Phases go forward only'],
        ("2.3 is played at most once. After Black's reply there is a valid quarter cage, "
         "or 2.1 or 2.2 supplies the move."):
            ['2.3 is played at most once', 'After the reply to 2.3: a valid quarter cage, or 2.1 or 2.2 supplies the move'],
        'When 3.1 applies, the rook moves at most two squares.': ['When 3.1 applies, the rook moves at most two squares'],
        'They do not change while the one-line quarter cage keeps its corner.':
            ['The lock squares do not change while the one-line quarter cage keeps its corner'],
        ('In either three-move manoeuvre, Black has exactly one legal reply after the first move and exactly one '
         'after the second. No mating search is required.'):
            ['Rare corner start mate: exactly one legal reply after the first and after the second move'],
    },
    'kqk-knight-follow': {
        ("With the queen a knight's move from its corner, the quarter cage consists of two times three or three "
         "times two squares. With Black's king in its corner and Black to move, Black has no legal move. With the "
         "queen diagonally next to its corner, the quarter cage consists of two times two squares, and Black's king "
         "in its corner is in check. The rules therefore require a valid quarter cage."):
            ["Queen a knight's move from the corner: two by three squares and no legal move; "
             'diagonally next to it: two by two squares and check'],
        PHASE_NOTE: ['Phases go forward only'],
        ('Rules 1.3 and 1.4 are played at most once in total. After either rule, 1.1 builds a valid quarter cage '
         'on our next move.'):
            ['Rules 1.3 and 1.4 are played at most once in total',
             'After 1.3 or 1.4, 1.1 builds a valid quarter cage on our next move'],
        ('In positions reached here, the queen can reach exactly one of the two queen cage lock squares, '
         'and this move creates the target cage.'):
            ['At 3.1 the queen reaches exactly one of the two lock squares, and the move creates the target cage'],
    },
}
CHECKS = {'krk-half': half, 'krk-quarter': quarter, 'kqk-knight-follow': knight_follow}


def audit(method, lines, document=None):
    report = Report()
    CHECKS[method](Graph(lines), report)
    problems = []
    document_notes = notes(method, document)
    for note in document_notes:
        if note not in KNOWN[method]:
            problems.append(f'a Note that this check does not know: {note}')
            continue
        for name in KNOWN[method][note]:
            if not report.claims[name]['holds']:
                problems.append(f'claim fails or was not exercised: {name}')
    problems += [f'the document no longer has the Note: {note}' for note in KNOWN[method] if note not in document_notes]
    return dict(method=method, notes=len(document_notes), claims=report.claims, problems=sorted(set(problems)))


def main():
    method, path = sys.argv[1], sys.argv[2]
    with open(path, encoding='utf-8') as stream:
        receipt = audit(method, stream)
    text = json.dumps(receipt, indent=1)
    if '--json' in sys.argv:
        Path(sys.argv[sys.argv.index('--json') + 1]).write_text(text + '\n', encoding='utf-8')
    print(text)
    return 1 if receipt['problems'] else 0


if __name__ == '__main__':
    sys.exit(main())
