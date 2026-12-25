"""Check the King-Pursuit playing instructions from every KRK position with White to move.

The instructions are in docs/methods/krk-king-pursuit-method.md. Each rule is coded here once, under
its number. The check follows every White move the instructions permit and every legal Black reply,
from all 175,168 legal starts. It fails if

- a position has no rule move, or a rule marked (*) allows several,
- a game can go on for ever, or can reach a position three times,
- the longest game, the total of all longest games or a phase length is not the recorded one,
- a saved game does not follow the instructions.

It takes less than a minute. With --pgn FILE it also writes the saved games anew.

Squares are (file, rank) pairs with a1 = (0, 0). A state is (king, rook, black, memory) with White to
move. The memory is None in phase one. Later it is (phase, picture, mark). The picture is one of the
eight ways to turn or mirror the board. The mark stands for "tighten first" in phase two and for
"rule 3.2 applies to this move" in phase three.
"""

import argparse
from collections import Counter
from functools import lru_cache
from pathlib import Path
import sys

import chess
import chess.pgn

SAVED = (Path(__file__).resolve().parents[2] / "decisions" / "evidence"
         / "krk-king-pursuit-rook-cuts" / "games.pgn")
STARTS, LONGEST, TOTAL = 175_168, 30, 3_333_748
# Longest set-up, with the move that ends it. Then the most White moves still to come after the move
# that begins phase two, three or four.
PHASES = {1: 14, 2: 21, 3: 27, 4: 16}

NAMES = {
    "1.1": "Mate", "1.2": "Escape along an existing cut", "1.3": "Cut", "1.4": "Start the push",
    "1.5a": "King off the edge", "1.5b": "King off the edge", "1.5c": "King off the edge",
    "1.5d": "Nearest safe cage", "1.5e": "Five-file cage", "1.5f": "King off the edge",
    "1.6": "Walk to Black", "1.7": "Rook behind the king", "1.8": "Prepare the rook move",
    "2.1": "Mate", "2.2": "Tighten first", "2.3a": "Choose the side", "2.3b": "Choose the side",
    "2.3c": "Choose the side", "2.3d": "Choose the side", "2.4": "Start the push",
    "2.5": "Tighten the five-file cage", "2.6": "Corner", "2.7": "Rook closer",
    "2.8": "Rook out of reach", "2.9": "Return on the cut", "2.10": "King walk", "2.11": "Wait",
    "3.1": "Mate", "3.2": "New cut", "3.3": "Corner", "3.4": "Opposition",
    "3.5": "Rook to the file beside Black", "3.6": "Wait",
    "4.1": "Mate", "4.2": "Opposition", "4.3": "Rook back", "4.4": "March", "4.5": "Push"}
# Marked (*) in the instructions. "2.4 3.6" stands for rule 2.4 leaving the choice to rule 3.6.
ONE_MOVE = {"1.1", "1.2", "1.4", "1.5a", "1.5d", "1.5e", "2.1", "2.2", "2.3b", "2.3c", "2.3d", "2.4",
            "2.5", "2.6", "2.7", "2.8", "2.9", "2.10", "3.1", "3.2", "3.3", "3.4", "3.5",
            "4.1", "4.2", "4.3", "4.4"}

# Squares ------------------------------------------------------------------------------------------

A, B, C, D, E, F, G, H = range(8)
SQUARES = [(file, rank) for file in range(8) for rank in range(8)]
KING_STEPS = {s: [(s[0] + x, s[1] + y) for x in (-1, 0, 1) for y in (-1, 0, 1)
                  if (x, y) != (0, 0) and 0 <= s[0] + x < 8 and 0 <= s[1] + y < 8] for s in SQUARES}


def picture(swap, mirror, turn):
    def look(square):
        file, rank = (square[1], square[0]) if swap else square
        return 7 - file if mirror else file, 7 - rank if turn else rank
    return {square: look(square) for square in SQUARES}


# TO[p] takes a square of the board into picture p, BACK[p] takes it back.
TO = [picture(swap, mirror, turn) for swap in (0, 1) for mirror in (0, 1) for turn in (0, 1)]
BACK = [{there: here for here, there in look.items()} for look in TO]
SAME = 0
LEFT_RIGHT = TO.index({s: (7 - s[0], s[1]) for s in SQUARES})
UPSIDE_DOWN = TO.index({s: (s[0], 7 - s[1]) for s in SQUARES})
# WITHIN[p][q]: picture q of what is seen in picture p, as one picture of the board.
WITHIN = [[TO.index({s: TO[q][TO[p][s]] for s in SQUARES}) for q in range(8)] for p in range(8)]


def apart(a, b):
    """Files plus ranks."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def touch(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1


def on_edge(square):
    return square[0] in (A, H) or square[1] in (0, 7)


def in_corner(square):
    return square[0] in (A, H) and square[1] in (0, 7)


def checks(rook, square, king):
    """The rook attacks the square. Only our king can stand in between."""
    for line, other in ((0, 1), (1, 0)):
        if rook[line] == square[line] and rook != square:
            low, high = sorted((rook[other], square[other]))
            return not (king[line] == rook[line] and low < king[other] < high)
    return False


def permitted(king, rook, black):
    """Permitted White moves as {(king, rook): Black's replies}. Mate leaves no reply."""
    moves = [(s, rook) for s in KING_STEPS[king] if s not in (rook, black) and not touch(s, black)]
    for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        file, rank = rook[0] + x, rook[1] + y
        while 0 <= file < 8 and 0 <= rank < 8 and (file, rank) not in (king, black):
            moves.append((king, (file, rank)))
            file, rank = file + x, rank + y
    found = {}
    for k, r in moves:
        replies = [s for s in KING_STEPS[black]
                   if s != k and not touch(s, k) and (s == r or not checks(r, s, k))]
        if r not in replies and (replies or checks(r, black, k)):
            found[k, r] = replies
    return found


# Rules used in more than one phase. They look at the position in every picture p. -------------------

def opposition(king, black):
    """The square two ranks below Black's king, if our king reaches it without moving back."""
    square = black[0], black[1] - 2
    up_or_right = square[1] > king[1] or square == (king[0] + 1, king[1])
    return square if up_or_right and square in KING_STEPS[king] else None


def into_opposition(king, rook, black, moves, after):
    """The king move into the opposition, or the parallel pursuit in its place."""
    square = opposition(king, black)
    if not square or (square, rook) not in moves:
        return []
    if rook[0] in (D, E, F) and black[0] == rook[0] + 1 and black[1] == king[1] + 3:
        parallel = rook[0] + 2, black[1] - 2
        if (parallel, rook) in moves and not (rook[0] == F and black[1] == 7):
            return [(parallel, rook, (2, SAME, rook[0] != D))]
    return [(square, rook, after)]


def push_rook(king, rook, black, moves):
    """Rules 3.5 and 3.6."""
    if rook[0] != black[0] - 1:
        return "3.5", [(king, (black[0] - 1, rook[1]))]
    squares = [(rook[0], rank) for rank in (rook[1] - 1, rook[1] + 1) if 0 <= rank < king[1]]
    squares = squares or [(rook[0], rook[1] + 1)]
    return "3.6", [(king, square) for square in squares if (king, square) in moves]


def in_picture(p, king, rook, black, moves):
    look = TO[p]
    return look[king], look[rook], look[black], {(look[k], look[r]) for k, r in moves}


def on_board(p, moves):
    """Moves (king, rook, memory) found in picture p, for the board it shows."""
    back = BACK[p]
    return [(back[k], back[r], memory and (memory[0], WITHIN[p][memory[1]], memory[2]))
            for k, r, memory in moves]


def start_push(king, rook, black, moves, first):
    """Rules 1.4 and 2.4 as ("" or the rule of phase three that chooses the move, moves)."""
    found, begun = [], ("", [])
    if in_corner(black):
        return begun
    for p in range(8):
        k, r, b, m = in_picture(p, king, rook, black, moves)
        square = opposition(k, b)
        if square and r[0] < square[0] and r[1] < square[1]:
            found += on_board(p, into_opposition(k, r, b, m, (3, SAME, first)))
        if b == (k[0], k[1] + 2) and r[0] < k[0] and r[1] < k[1]:
            rule, squares = push_rook(k, r, b, m)
            begun = " " + rule, on_board(p, [move + ((3, SAME, False),) for move in squares])
    return ("", found) if found else begun


def cuts(king, rook, black, moves):
    """Rule 1.3."""
    found = []
    for p in range(8):
        k, r, b = TO[p][king], TO[p][rook], TO[p][black]
        file = b[0] - 1
        if on_edge(b) and b[0] != H or r[0] == file and r[1] < b[1]:
            continue
        beside = b[0] >= E and k[0] in (b[0], b[0] + 1) and k[1] <= b[1] - 2
        far_file = b[0] == F and k[0] == H and k[1] <= b[1]
        if not beside and not far_file:
            continue
        for a, c in moves:
            square = TO[p][c]
            if a == king and square[0] == file:
                in_front = k == (G, b[1] - 2) and b[0] == G and r[0] != file and square[1] >= b[1] + 3
                width = 8 - file
                found.append((width, -apart(square, b), (king, c, (4 if in_front else 2, p, False))))
    best = min((cut[:2] for cut in found), default=None)
    return [cut[2] for cut in found if cut[:2] == best]


# Phase one ----------------------------------------------------------------------------------------

def behind(king, rook, black):
    """The rook is behind our king: beyond it from Black's king, by files and by ranks."""
    return all(king[i] != rook[i] and (black[i] - king[i]) * (king[i] - rook[i]) >= 0 for i in (0, 1))


def beside_black(king, rook, black, moves):
    """Rule 1.5c: the rook squares at least three ranks above Black, seen from our king's edge."""
    found = set()
    for look, back in zip(TO, BACK):
        k, b = look[king], look[black]
        if k[1] == 0:
            files = (b[0] - 1, b[0] + 1) if k[0] == b[0] else (b[0] + (1 if k[0] > b[0] else -1),)
            found |= {back[file, rank] for file in files if 0 <= file < 8 for rank in range(b[1] + 3, 8)
                      if (king, back[file, rank]) in moves}
    return sorted(found)


def attacked_rook(king, rook, black, moves):
    """Rules 1.5d and 1.5e as (safe cages, safe cages that come before 1.5c, five-file cages)."""
    safe, before, five = [], [], []
    for p in range(8):
        k, r, b = TO[p][king], TO[p][rook], TO[p][black]
        square = BACK[p][E, r[1]]
        if (r[0] == H and b[0] == G and touch(r, b) and not on_edge(b) and k[0] >= F
                and k[1] <= b[1] - 3 and (king, square) in moves):
            safe.append((king, square, (2, p, True)))
            if in_corner(king) and r[1] == b[1] - 1:
                before.append(safe[-1])
        square = BACK[p][D, 7]
        if (r == (D, b[1] - 1) and b[0] == E and b[1] in (3, 4, 5) and k in ((F, 0), (G, 0))
                and (king, square) in moves):
            five.append((king, square, (2, p, False)))
    return safe, before, five


def set_up(king, rook, black, replies):
    moves = set(replies)

    def stay(kings=(king,), rooks=(rook,)):
        return [(k, r, None) for k in kings for r in rooks]

    def nearest(squares):
        return [s for s in squares if apart(s, black) == min(apart(t, black) for t in squares)]

    def farthest(squares):
        return [s for s in squares if apart(s, black) == max(apart(t, black) for t in squares)]

    mates = [move for move, answers in replies.items() if not answers]
    if mates:
        return "1.1", [move + (None,) for move in mates]
    if touch(rook, black) and not touch(rook, king):
        for p in range(8):
            k, r, b = TO[p][king], TO[p][rook], TO[p][black]
            if k[0] == b[0] == H and r[0] == G and k[1] < b[1]:
                return "1.2", [(king, BACK[p][G, 0], (2, p, False))]
    found = cuts(king, rook, black, moves)
    if found:
        return "1.3", found
    then, found = start_push(king, rook, black, moves, True)
    if found:
        return "1.4" + then, found
    kings = [k for k, r in moves if k != king]
    rooks = [r for k, r in moves if r != rook]
    if on_edge(king):
        off = [k for k in kings if not on_edge(k)]
        if off:
            return "1.5a", stay(kings=nearest(off))
        if in_corner(king) and kings:
            return "1.5b", stay(kings=nearest(kings))
        safe, before, five = attacked_rook(king, rook, black, moves)
        if before:
            return "1.5d", before
        beside = beside_black(king, rook, black, moves)
        if beside:
            return "1.5c", stay(rooks=farthest(beside))
        if safe:
            return "1.5d", safe
        if five:
            return "1.5e", five
        return "1.5f", stay(rooks=farthest(rooks))
    if behind(king, rook, black):
        knight = [s for s in SQUARES if {abs(s[0] - black[0]), abs(s[1] - black[1])} == {1, 2}]
        walk = {k: min(apart(k, s) for s in knight) for k in kings if behind(k, rook, black)}
        if walk:
            return "1.6", stay(kings=[k for k in walk if walk[k] == min(walk.values())])
    placed = [r for r in rooks if touch(r, king) and behind(king, r, black)]
    if placed:
        return "1.7", stay(rooks=placed)
    return "1.8", stay(rooks=[r for r in rooks if any(
        abs(r[i] - king[i]) == 1 and (r[i] - king[i]) * (black[i] - king[i]) <= 0 for i in (0, 1))])


# Phases two to four, in the picture: our king below Black's king, the cage on the right --------------

def cage_play(king, rook, black, replies, tighten_first):
    moves, stay = set(replies), (2, SAME, tighten_first)

    def rook_to(square, memory=stay):
        return [(king, square, memory)]

    def tighten(above_king):
        """Along the rank, as far to the right as permitted, up to the file beside Black's king."""
        for file in range(black[0] - 1, rook[0], -1):
            fits = king[0] > file or above_king and file == G and king == (G, 0)
            if fits and (king, (file, rook[1])) in moves:
                return rook_to((file, rook[1]))
        return []

    def end_of_file():
        """Down the file as far as it goes, else up the file as far as it goes."""
        for step in (-1, 1):
            rank = rook[1]
            while 0 <= rank + step < 8 and (rook[0], rank + step) not in (king, black):
                rank += step
            if (king, (rook[0], rank)) in moves:
                return rook_to((rook[0], rank))
        return []

    mates = [move for move, answers in replies.items() if not answers]
    if mates:
        return "2.1", [move + (stay,) for move in mates]
    if tighten_first and not (black == (H, 7) and rook[0] == F):
        found = tighten(above_king=True)
        if found:
            return "2.2", found
    if king[0] == H and rook[0] == E and not tighten_first:
        if touch(rook, black) or king[1] == black[1]:
            squares = [r for k, r in moves if k == king and r[0] == E]
            distance = max(abs(r[1] - black[1]) for r in squares)
            return "2.3a", [(king, r, stay) for r in squares if abs(r[1] - black[1]) == distance]
        p = SAME if black[1] > king[1] else UPSIDE_DOWN
        k, r, b, m = in_picture(p, king, rook, black, moves)
        beside = b[0] - 1, r[1]
        if b[0] > F and (k, beside) in m:
            return "2.3b", on_board(p, [(k, beside, stay)])
        if k[1] <= 1 and b[1] == k[1] + 1:
            return "2.3c", on_board(p, [((H, b[1]), r, stay)])
        ranks = [a[1] for a, c in m if c == r and a[0] == G and a[1] <= b[1] - 2]
        return "2.3d", on_board(p, [((G, max(ranks)), r, stay)])
    then, found = start_push(king, rook, black, moves, False)
    if found:
        return "2.4" + then, found
    if rook[0] == D and (black[0] == F or king[0] == G):
        found = tighten(above_king=False)
        if found:
            return "2.5", found
    if black == (H, 7) and ((G, 5), rook) in moves:
        return "2.6", [((G, 5), rook, stay)]
    if rook[0] != black[0] - 1:
        square = black[0] - 1, rook[1]
        above_king = square[0] == king[0] == G and rook[1] > king[1] and (
            king[1] == 0 or rook[0] == F and rook[1] > black[1])
        if (king[0] > square[0] or above_king) and (king, square) in moves:
            return "2.7", rook_to(square)
    if touch(rook, black) and not touch(rook, king):
        found = end_of_file()
        if found:
            return "2.8", found
    if (tighten_first and king[0] == black[0] == H and rook[0] == G and rook[1] > black[1]
            and king[1] > 0 and (king, (G, 0)) in moves):
        return "2.9", rook_to((G, 0))
    if black[1] >= 2:
        file = min(rook[0] + 2, H)
        if rook[0] == D and black[0] >= G and abs(rook[1] - black[1]) >= 2:
            file = G
        target = file, black[1] - 2
        walk = {k: apart(k, target) for k, r in moves if k != king and k[1] >= king[1]
                and apart(k, target) < apart(king, target)}
        if walk:
            return "2.10", [(k, rook, stay) for k in walk if walk[k] == min(walk.values())]
    if rook[1] < king[1]:
        squares = [(rook[0], rank) for rank in (rook[1] - 1, rook[1] + 1) if 0 <= rank < king[1]]
        squares = squares or [(rook[0], rook[1] + 1)]
        return "2.11", [(king, square, stay) for square in squares if (king, square) in moves]
    return "2.11", end_of_file()


def push(king, rook, black, replies, new_cut):
    moves, stay = set(replies), (3, SAME, False)
    mates = [move for move, answers in replies.items() if not answers]
    if mates:
        return "3.1", [move + (stay,) for move in mates]
    if new_cut:
        found = cuts(king, rook, black, moves)
        if not found and king[0] == C and black[0] == B and (king, (D, rook[1])) in moves:
            found = [(king, (D, rook[1]), (2, LEFT_RIGHT, False))]
        if found:
            return "3.2", found
    if black == (H, 7) and ((G, 5), rook) in moves:
        return "3.3", [((G, 5), rook, stay)]
    found = into_opposition(king, rook, black, moves, stay)
    if found:
        return "3.4", found
    rule, found = push_rook(king, rook, black, moves)
    return rule, [move + (stay,) for move in found]


def rook_in_front(king, rook, black, replies):
    moves, stay = set(replies), (4, SAME, False)
    mates = [move for move, answers in replies.items() if not answers]
    if mates:
        return "4.1", [move + (stay,) for move in mates]
    square = opposition(king, black)
    taken = square and (square, rook) in moves
    if rook[1] > black[1]:
        if taken:
            return "4.2", [(square, rook, stay)]
        return "4.3", [(king, (F, 0), stay)]
    if black[1] >= king[1] + 4:
        return "4.4", [((king[0], king[1] + 1), rook, stay)]
    rule, found = push(king, rook, black, replies, False)
    found = [(k, r, stay if memory[0] == 3 else memory) for k, r, memory in found]
    if rule == "3.3" and taken:
        found.append((square, rook, stay))
    beside = G, rook[1]
    if rule == "3.4" and king[0] == black[0] == H and rook[0] == F and (king, beside) in moves:
        found.append((king, beside, stay))
    return "4.5 " + rule, found


@lru_cache(None)
def later_rule(king, rook, black, phase, mark):
    replies = permitted(king, rook, black)
    if phase == 2:
        return cage_play(king, rook, black, replies, mark)
    if phase == 3:
        return push(king, rook, black, replies, mark)
    return rook_in_front(king, rook, black, replies)


def rule_moves(king, rook, black, memory=None, replies=None):
    """(rule number, permitted moves). A move is (king, rook, memory afterwards)."""
    if memory is None:
        return set_up(king, rook, black, replies or permitted(king, rook, black))
    phase, p, mark = memory
    rule, moves = later_rule(TO[p][king], TO[p][rook], TO[p][black], phase, mark)
    return rule, on_board(p, moves)


# Every start --------------------------------------------------------------------------------------

def starts():
    return [(king, rook, black, None) for king in SQUARES for rook in SQUARES for black in SQUARES
            if len({king, rook, black}) == 3 and not touch(king, black) and not checks(rook, black, king)]


def solve(states, used=None):
    """White moves to mate for every state that can follow, if White and Black play the longest game."""
    length, active, graph = {}, set(), {}

    def visit(state):
        if state in length:
            return length[state]
        if state in active:
            raise ValueError(f"a game can repeat {fen(state)}")
        active.add(state)
        king, rook, black, memory = state
        replies = permitted(king, rook, black)
        rule, moves = rule_moves(*state, replies)
        if not moves:
            raise ValueError(f"no move under rule {rule} at {fen(state)}, {memory}")
        if used is not None:
            used[rule] = max(used[rule], len({move[:2] for move in moves}))
        longest, turns = 0, []
        for k, r, after in moves:
            answers = [(k, r, reply, after) for reply in replies[k, r]]
            longest = max([longest, *map(visit, answers)])
            graph[k, r, black, after, "Black"] = answers
            turns.append((k, r, black, after, "Black"))
        graph[state] = turns
        active.remove(state)
        length[state] = 1 + longest
        return length[state]

    for state in states:
        visit(state)
    return length, graph


def phase_lengths(states, length, graph):
    """The figures explained at PHASES."""
    longest, set_up = {1: 0, 2: 0, 3: 0, 4: 0}, {}
    for state in length:  # every state comes after all states that can follow it
        phase = state[3][0] if state[3] else 1
        later = [after for turn in graph[state] for after in graph[turn]]
        for after in later:
            if after[3] and after[3][0] != phase:
                longest[after[3][0]] = max(longest[after[3][0]], length[after])
        if phase == 1:
            set_up[state] = 1 + max((set_up[after] for after in later if not after[3]), default=0)
    longest[1] = max(set_up[state] for state in states)
    return longest


def repeated_position(graph):
    """A board that one game can reach three times with the same side to move, or None.

    No state repeats, so such a board needs three different memories. graph lists every node after
    its successors. Two sets of boards per node: reached at least once, at least twice from here on."""
    def board(node):
        return node[:3] + node[4:]
    memories = Counter(map(board, graph))
    boards = [b for b, number in memories.items() if number >= 3]
    for begin in range(0, len(boards), 4096):
        bit = {b: 1 << i for i, b in enumerate(boards[begin:begin + 4096])}
        once, twice = {}, {}
        for node, successors in graph.items():
            one = two = 0
            for successor in successors:
                one |= once[successor]
                two |= twice[successor]
            here = bit.get(board(node), 0)
            if here & two:
                return board(node)
            once[node], twice[node] = one | here, two | one & here
    return None


# Games --------------------------------------------------------------------------------------------

# (event, start, first moves of both sides). The rest is as long as the rules and Black can make it.
GAMES = (
    ("Longest game", "8/8/8/8/8/2k5/3R4/K7", ""),
    ("Cut at once", "8/8/8/8/8/1k6/8/K2R4", ""),
    ("Choosing the side", "8/8/8/8/8/8/2k5/K2R4", ""),
    ("Seventeen moves by seventeen instructions", "8/8/8/8/3k4/4R3/8/7K",
     "Re8 Kc4 Kg2 Kd3 Rh8 Kd4 Rh1 Ke4 Kf2 Ke5 Rd1 Kf6 Re1 Kg6 Kg3 Kf5 Re2 Kg6 Kg4 Kf6 Re1 Kg6 Rf1 Kg7 "
     "Kh5 Kh7 Rg1 Kh8 Kg6 Kg8 Rf1 Kh8 Rf8#"),
    ("Approved line, cut at once", "8/8/8/8/8/1k6/8/K2R4",
     "Rc1 Ka4 Ka2 Kb4 Rc2 Ka4 Rb2 Ka5 Ka3 Ka6 Ka4 Ka7 Ka5 Ka8 Kb6 Kb8 Rc2 Ka8 Rc8#"),
    ("Approved line, choosing the side", "8/8/8/8/8/8/2k5/K2R4",
     "Rh1 Kc3 Rh4 Kb3 Kb1 Kc3 Kc1 Kd3 Kb2 Kd2 Rh3 Ke2 Kc1 Ke1 Rh2 Kf1 Kd1 Kg1 Ra2"),
    ("Approved line, choosing the other side", "8/8/8/8/8/8/2k5/K2R4",
     "Rh1 Kc3 Rh4 Kb3 Kb1 Kc3 Kc1 Kb3 Kd2 Kb2 Rh3"),
    ("Approved line, early cut", "8/8/8/8/8/8/2k5/K2R4",
     "Rh1 Kc3 Rh4 Kb3 Kb1 Kc3 Kc1 Kd3 Kb2 Kd2 Rh3 Kd1 Rh2 Ke1 Kc1"),
    ("Approved line, nearest safe cage from the corner", "8/8/8/8/8/8/4k3/K2R4",
     "Rd4 Ke3 Ra4 Kd2 Ra3 Kc2 Rh3 Kd2 Kb1 Ke2 Kc1 Ke1 Rh2 Kf1 Ra2 Ke1 Rb2 Kf1 Kd1 Kg1 Ke1 Kh1 Kf2 Kh2 "
     "Rb3 Kh1 Rh3#"),
    ("Approved line, cut beyond both kings", "8/8/8/8/2k5/8/8/RK6",
     "Kc2 Kb4 Rd1 Kc4 Rd2 Kb4 Kb2 Kc4 Rd1 Kb4 Rc1"),
    ("Approved line, nearest safe cage", "8/8/8/8/8/8/5k2/K5R1",
     "Rg4 Kf3 Ra4 Ke3 Kb2 Kd3 Rb4 Kd2 Rb3 Kd1 Kb1 Kd2 Ra3 Ke1 Ra2 Kd1 Rb2 Ke1 Kc1 Kf1 Kd1 Kg1 Ke1 Kh1 "
     "Kf2 Kh2 Rb3 Kh1 Rh3#"),
    ("Approved line, parallel pursuit", "8/8/8/8/8/8/5k2/K5R1",
     "Rg4 Kf3 Ra4 Ke3 Kb2 Kd3 Rb4 Kd2 Rb3 Kd1 Kb1 Kd2 Ra3 Ke2 Kc1 Kf2 Kd1 Kg2 Ke1 Kh2 Kf2 Kh1 Rh3#"),
    ("Approved line, five-file cage", "8/8/8/8/3k4/4R3/8/1K6",
     "Re8 Kd3 Kc1 Kd4 Kc2 Kd5 Kc3 Kd6 Kc4 Kd7 Re1 Kd6 Re2 Kd7 Kc5 Kc7 Rd2 Kc8 Kb6 Kb8 Rd8#"),
    ("Approved line, escape along an existing cut", "8/8/8/8/8/8/3R4/K3k3",
     "Ra2 Kd1 Kb1 Ke1 Kc1 Kf1 Kd1 Kg1 Ke1 Kh1 Kf2 Kh2 Ra3 Kh1 Rh3#"),
    ("Approved line, rook in front", "5R2/8/8/8/8/1k6/8/1K6",
     "Rc8 Kb4 Kb2 Kb5 Kb3 Kb6 Kb4 Kb7 Rc1 Kb8 Kb5 Ka8 Ka6 Kb8 Rc2 Ka8 Rc8#"),
)


def name(square):
    return "abcdefgh"[square[0]] + str(square[1] + 1)


def fen(state):
    """The position with White to move, or with Black to move after a White move."""
    king, rook, black = state[:3]
    board = chess.Board(None)
    for square, piece in ((king, "K"), (rook, "R"), (black, "k")):
        board.set_piece_at(chess.square(*square), chess.Piece.from_symbol(piece))
    board.turn = state[4:] != ("Black",)
    return board.fen()


def state_of(board, memory=None):
    king, rook, black = (divmod(board.pieces(piece, color).pop(), 8)[::-1] for piece, color in (
        (chess.KING, chess.WHITE), (chess.ROOK, chess.WHITE), (chess.KING, chess.BLACK)))
    return king, rook, black, memory


def white_move(before, after):
    """The chess.Move that leads from state before to the king and rook squares of after."""
    piece = 1 if after[0] == before[0] else 0
    return chess.Move(chess.square(*before[piece]), chess.square(*after[piece]))


def label(rule, before, after):
    """Rule numbers with their headings, and the picture when it is new."""
    text = ", then ".join(f"{number} {NAMES[number]}" for number in rule.split())
    old, new = before[3], after[2]
    if rule[:3] in ("1.4", "2.4", "3.4", "4.5") and new[0] == 2:
        text += ", parallel pursuit"
    if new and (old is None or old[1] != new[1]):
        edge, corner = BACK[new[1]][H, 0], BACK[new[1]][H, 7]
        line = "file " + name(edge)[0] if edge[0] == corner[0] else "rank " + name(edge)[1]
        text += f"; picture {line}, corner {name(corner)}"
    return text


def games(length):
    """The games above with the rule of every White move as a comment."""
    for event, start, opening in GAMES:
        game = chess.pgn.Game.without_tag_roster()
        game.setup(start + " w - - 0 1")
        for tag, value in (("Event", event), ("White", "King-Pursuit"), ("Result", "1-0"),
                           ("Black", "Chosen replies" if opening else "Longest defence")):
            game.headers[tag] = value
        node, board, memory, fixed = game, game.board(), None, opening.split()
        while not board.is_checkmate():
            state = state_of(board, memory)
            replies = permitted(*state[:3])
            rule, moves = rule_moves(*state)
            ways = {}
            for move in moves:
                rest = max((length[*move[:2], b, move[2]] for b in replies[move[:2]]), default=0)
                ways.setdefault(board.san(white_move(state, move)), []).append((rest, move))
            san = fixed.pop(0) if fixed else min(ways, key=lambda san: (-max(ways[san])[0], san))
            if san not in ways:
                raise ValueError(f"{san} is not permitted at {board.fen()}, rule {rule}")
            king, rook, memory = max(ways[san])[1]
            node = node.add_variation(board.parse_san(san), comment=label(rule, state, (king, rook, memory)))
            board.push(node.move)
            if board.is_checkmate():
                break
            answers = {board.san(move): divmod(move.to_square, 8)[::-1] for move in board.legal_moves}
            san = fixed.pop(0) if fixed else min(
                answers, key=lambda san: (-length[king, rook, answers[san], memory], san))
            node = node.add_variation(board.parse_san(san))
            board.push(node.move)
        if event == "Longest game" and board.fullmove_number != LONGEST:
            raise ValueError(f"the longest game has {board.fullmove_number} moves")
        yield str(game) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--pgn", type=Path, metavar="FILE", help="write the games to this file")
    options = parser.parse_args()
    sys.setrecursionlimit(10_000)
    every, used = starts(), Counter()
    length, graph = solve(every, used)
    lengths = [length[state] for state in every]
    print(f"All {len(every):,} starts mate. Longest game {max(lengths)} White moves, "
          f"mean {sum(lengths) / len(every):.9f}.")
    if (len(every), max(lengths), sum(lengths)) != (STARTS, LONGEST, TOTAL):
        raise ValueError("the result differs from the recorded one")
    if {rule.split()[0] for rule in used} != set(NAMES):
        raise ValueError(f"rules never used: {sorted(set(NAMES) - {rule.split()[0] for rule in used})}")
    phases = phase_lengths(every, length, graph)
    print(f"Set-up at most {phases[1]} moves. After the move that begins phase two, three or four: at most "
          f"{phases[2]}, {phases[3]} or {phases[4]} more.")
    if phases != PHASES:
        raise ValueError("the phase lengths differ from the recorded ones")
    several = {rule for rule, number in used.items() if number > 1}
    if several & ONE_MOVE:
        raise ValueError(f"rules marked (*) with several moves: {sorted(several & ONE_MOVE)}")
    repeated = repeated_position(graph)
    if repeated:
        raise ValueError(f"a game can reach this position three times: {fen(repeated)}")
    print(f"{len(length):,} positions with White to move, counted once for each phase and picture. "
          "No game reaches a position three times.")
    text = "\n".join(games(length))
    if options.pgn:
        options.pgn.write_text(text, encoding="utf-8", newline="\n")
        print(f"Wrote {len(GAMES)} games to {options.pgn}.")
    elif text != SAVED.read_text(encoding="utf-8"):
        raise ValueError(f"{SAVED} differs from the games these rules give")
    else:
        print(f"The {len(GAMES)} saved games follow the instructions.")


if __name__ == "__main__":
    main()
