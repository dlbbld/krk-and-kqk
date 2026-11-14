#!/usr/bin/env python3
"""Check the KRK half-board illustrated games against the instruction text.

Written from docs/methods/krk-half-board-method.md alone ("The words" and
"How to play"), not from src/krk/half.rs. For every White move of the eight
krk-half-illustrated games it derives the rule that supplies the move and the
moves that rule permits, and compares both with the PGN's move and [%rule]
tag. It also checks facts the captions state: the king approach square they
name, "one reply" claims, and which side of the checking line Black goes to.

python-chess is used for PGN reading and Black's legal replies only.
Usage: python3 review-process/review/half_companion_check.py
"""
from pathlib import Path
import re
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
GAMES = sorted((ROOT / 'docs/methods/examples').glob('krk-half-illustrated-*.pgn'))


def near(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1


def slide(rook, king, black, dx, dy):
    """Squares the rook reaches in one direction; the kings block it."""
    out, (x, y) = [], rook
    while True:
        x, y = x + dx, y + dy
        if not (0 <= x < 8 and 0 <= y < 8) or (x, y) in (king, black):
            return out
        out.append((x, y))


def along_rank(rook, king, black):
    return slide(rook, king, black, 1, 0) + slide(rook, king, black, -1, 0)


def along_file(rook, king, black):
    return slide(rook, king, black, 0, 1) + slide(rook, king, black, 0, -1)


def rank_cage(king, rook, black):
    """Depth of the rank cage, or 0 when there is none."""
    if (black[1] - rook[1]) * (king[1] - rook[1]) >= 0:
        return 0
    return 7 - rook[1] if black[1] > rook[1] else rook[1]


def flip(square):
    return square[1], square[0]


def file_cage(king, rook, black):
    return rank_cage(flip(king), flip(rook), flip(black))


def far_edge_file(black):
    """The edge file farthest from Black's file."""
    return 7 if black[0] <= 3 else 0


def wait_square(king, rook, black):
    """2.R7 and step 2 of 2.R5: far edge file, or one square inward."""
    edge = far_edge_file(black)
    target = (edge, rook[1]) if rook[0] != edge else (edge + (1 if edge == 0 else -1), rook[1])
    return [target] if target in along_rank(rook, king, black) else []


def approach_square(rook, black):
    """King approach square in rank play, or None when it is not defined."""
    if abs(black[1] - rook[1]) != 1:
        return None
    return black[0] + (1 if black[0] <= 3 else -1), 2 * rook[1] - black[1]


def step_towards(king, target):
    sign = lambda v: (v > 0) - (v < 0)
    return king[0] + sign(target[0] - king[0]), king[1] + sign(target[1] - king[1])


def rank_rules(king, rook, black):
    """Rules 2.R1 to 2.R7 in order: (rule, rook moves, king moves)."""
    towards = 1 if black[1] > rook[1] else -1
    # 2.R1: tighten as far as possible to a square Black does not attack.
    tighter = [s for s in slide(rook, king, black, 0, towards)
               if (black[1] - s[1]) * towards > 0 and not near(s, black)]
    if tighter:
        return '1', [tighter[-1]], []
    # 2.R2: the one-square tightening square is attacked.
    one = (rook[0], rook[1] + towards)
    if (black[1] - one[1]) * towards > 0 and near(one, black):
        return '2', [(far_edge_file(black), rook[1])], []
    # 2.R3: Black attacks the rook.
    if near(rook, black):
        return '3', [(far_edge_file(black), rook[1])], []
    # 2.R4: the kings are in opposition; in rank play they share a file.
    if king[0] == black[0] and abs(king[1] - black[1]) == 2:
        return '4', [(rook[0], black[1])], []
    # 2.R5: check with mate trap, step 1.
    if (rank_cage(king, rook, black) > 1 and abs(king[1] - black[1]) == 2
            and 2 * rook[1] == king[1] + black[1]
            and (king[0] == 2 and black[0] in (0, 1) or king[0] == 5 and black[0] in (6, 7))):
        return '5(1)', [(rook[0], black[1])], []
    # 2.R6: king approach.
    target = approach_square(rook, black)
    if target is not None and king != target:
        return '6', [], [step_towards(king, target)]
    # 2.R7: wait.
    return '7', wait_square(king, rook, black), []


class Player:
    """The instructions with what a player remembers: phase, direction, step."""

    def __init__(self, king, rook, black):
        self.axis = None
        self.step = None           # ('0', case, n) or ('5', n) while inside a numbered rule
        self.phase = None
        corner = black in ((0, 0), (0, 7), (7, 0), (7, 7))
        share_rank = king[1] == black[1] and abs(king[0] - black[0]) == 2
        share_file = king[0] == black[0] and abs(king[1] - black[1]) == 2
        if corner and (share_rank and abs(rook[1] - king[1]) == 1
                       or share_file and abs(rook[0] - king[0]) == 1):
            self.phase, self.step = 0, ('0', 'rank' if share_rank else 'file', 1)
        elif not rank_cage(king, rook, black) and not file_cage(king, rook, black):
            self.phase = 1
        else:
            self.phase = 2

    def moves(self, king, rook, black):
        """(public rule label, rook destinations, king destinations, directions allowed)."""
        if self.phase == 0:
            _, case, n = self.step
            k, r, b = (king, rook, black) if case == 'file' else (flip(king), flip(rook), flip(black))
            # Written for "the kings share a file"; the other case is its reflection.
            if n == 1:
                away = 1 if r[0] > k[0] else -1
                rook_to = [(r[0] + away, r[1])]
            elif n == 2:
                rook_to = [s for s in along_file(r, k, b) if not near(s, b)]
            else:
                rook_to = [(r[0], b[1])]
            if case == 'rank':
                rook_to = [flip(s) for s in rook_to]
            return f'0.1({n})', rook_to, [], None
        if self.phase == 1:
            return ('1.' + self.build(king, rook, black)[0], self.build(king, rook, black)[1], [], None)
        directions = [self.axis] if self.axis else [
            a for a, depth in (('R', rank_cage(king, rook, black)), ('F', file_cage(king, rook, black))) if depth]
        return 'phase two', None, None, directions

    def build(self, king, rook, black):
        safe = lambda s: not near(s, black) or near(s, king)
        reach = along_rank(rook, king, black) + along_file(rook, king, black)
        cages = [(s, rank_cage(king, s, black), file_cage(king, s, black)) for s in reach if safe(s)]
        best = []
        for index in (1, 2):
            depths = [c[index] for c in cages if c[index]]
            if depths:
                best += [c[0] for c in cages if c[index] == min(depths)]
        if best:
            return '1', sorted(set(best))
        empty_edge = lambda s: any(
            line(s) and not line(king) and not line(black) for line in (
                lambda q: q[0] == 0, lambda q: q[0] == 7, lambda q: q[1] == 0, lambda q: q[1] == 7))
        corner = lambda s: s in ((0, 0), (0, 7), (7, 0), (7, 7))
        edge = [s for s in reach if empty_edge(s) and not near(s, black)]
        if not empty_edge(rook) and edge:
            return '2', edge
        corners = [s for s in reach if corner(s) and not near(s, black)]
        return ('4' if corner(rook) else '3'), corners

    def phase_two(self, axis, king, rook, black):
        """Rule and moves in phase two for a direction, in rank coordinates when axis is F."""
        turn = (lambda s: s) if axis == 'R' else flip
        k, r, b = turn(king), turn(rook), turn(black)
        if self.step and self.step[0] == '5':
            n = self.step[1]
            rook_to = wait_square(k, r, b) if n == 2 else [(b[0], r[1])]
            return f'2.{axis}5({n})', [turn(s) for s in rook_to], []
        rule, rook_to, king_to = rank_rules(k, r, b)
        return f'2.{axis}{rule}', [turn(s) for s in rook_to], [turn(s) for s in king_to]

    def advance(self, label, axis, king, rook, black):
        """Apply the named rule's continuation after Black's reply."""
        if label.startswith('0.1('):
            self.step = ('0', self.step[1], self.step[2] + 1)
        elif label == '1.1':
            self.phase = 2          # proceed to phase two; its entry condition holds
            assert rank_cage(king, rook, black) or file_cage(king, rook, black)
        elif label.startswith('2.'):
            self.axis = axis
            if label.endswith('5(1)'):
                turn = (lambda s: s) if axis == 'R' else flip
                k, r, b = turn(king), turn(rook), turn(black)
                refused = (b[1] - r[1]) * (k[1] - r[1]) > 0
                self.step = ('5', 2) if refused else None
            elif label.endswith('5(2)'):
                self.step = ('5', 3)
            else:
                self.step = None


def xy(square):
    return chess.square_file(square), chess.square_rank(square)


def name(square):
    return 'abcdefgh'[square[0]] + str(square[1] + 1)


def check(path):
    problems, notes = [], []
    game = chess.pgn.read_game(path.open(encoding='utf-8'))
    board = game.board()
    places = lambda: (xy(board.king(chess.WHITE)), xy(next(iter(board.pieces(chess.ROOK, chess.WHITE)))),
                      xy(board.king(chess.BLACK)))
    player = Player(*places())
    nodes = list(game.mainline())
    for i in range(0, len(nodes), 2):
        node, king, rook, black = nodes[i], *places()
        tag = re.search(r'\[%rule ([\w.()]+)\]', node.comment)[1]
        text = re.sub(r'\[%[^]]+\]\s*', '', node.comment).strip()
        where = f'{path.name} move {i // 2 + 1} ({board.san(node.move)}, tagged {tag})'
        label, rook_to, king_to, directions = player.moves(king, rook, black)
        axis = None
        if label == 'phase two':
            axis = tag[2] if tag[2] in 'RF' else None
            if axis not in directions:
                problems.append(f'{where}: direction {axis} is not available; the text allows {directions}')
                break
            label, rook_to, king_to = player.phase_two(axis, king, rook, black)
        to = xy(node.move.to_square)
        moved_king = node.move.from_square == board.king(chess.WHITE)
        allowed = king_to if moved_king else rook_to
        if label != tag:
            problems.append(f'{where}: the text gives rule {label}')
        elif to not in allowed:
            problems.append(f'{where}: the text permits {sorted(map(name, allowed))}')
        # Caption facts.
        named = re.search(r'king approach square (?:from the current position: |\()([a-h][1-8])', text)
        if named:
            turn = (lambda s: s) if axis == 'R' else flip
            target = approach_square(turn(rook), turn(black))
            if target is None or name(turn(target)) != named[1]:
                problems.append(f'{where}: caption names approach square {named[1]}; '
                                f'the text gives {name(turn(target)) if target else "none"}')
        depth_before = (rank_cage if axis == 'R' else file_cage)(king, rook, black) if axis else None
        board.push(node.move)
        if i + 1 < len(nodes):
            replies = list(board.legal_moves)
            if re.search(r'Black has (just )?one reply', text) and len(replies) != 1:
                problems.append(f'{where}: caption says one reply; Black has {len(replies)}')
            if len(replies) == 1 and not re.search(r'one reply', text) and tag.endswith('(2)'):
                notes.append(f'{where}: Black has exactly one reply (not stated)')
            board.push(nodes[i + 1].move)
            king, rook, black = places()
            if tag.endswith('5(1)'):
                turn = (lambda s: s) if axis == 'R' else flip
                k, r, b = turn(king), turn(rook), turn(black)
                refused = (b[1] - r[1]) * (k[1] - r[1]) > 0
                says_refusal = 'our king’s side' in text or "our king's side" in text
                if refused != says_refusal:
                    problems.append(f'{where}: caption and position disagree about the reply')
                notes.append(f'{where}: cage depth {depth_before} before the check; Black '
                             + ('stays on our king\'s side: steps 2 and 3' if refused else f'goes to the far side: 2.{axis}1'))
            player.advance(label, axis, king, rook, black)
        elif not board.is_checkmate():
            problems.append(f'{where}: the game does not end in mate')
    return len(nodes[::2]), problems, notes


def main():
    total, failed = 0, 0
    for path in GAMES:
        count, problems, notes = check(path)
        total += count
        failed += bool(problems)
        print(f'{path.name}: {count} White moves, ' + ('agrees with the text' if not problems else 'DIFFERS'))
        for line in problems:
            print('  ' + line)
        for line in notes:
            print('  note: ' + line)
    print(f'{len(GAMES)} games, {total} White moves; {failed} games differ from the instruction text')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
