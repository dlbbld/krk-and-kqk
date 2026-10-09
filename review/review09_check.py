"""Independent checks for review09, at the four-picture valid-cage definition.

Requires python-chess and a release build of `kqk_daniel`. Read-only. Every
figure in `review09.md` comes from here; `review08_check.py` still covers the
structural claims that did not change.

    python review/review09_check.py [--root <checkout>]
"""

import argparse
import subprocess
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path

import chess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
root = parser.parse_args().root
executable = root / 'target/release/kqk_daniel'

# --------------------------------------------------------------------------
# The document's words.
# --------------------------------------------------------------------------

CORNERS = (chess.A1, chess.H1, chess.A8, chess.H8)


def xy(square):
    return square % 8, square // 8


def adjacent(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return max(abs(ax - bx), abs(ay - by)) == 1


def corner(square):
    return square % 8 in (0, 7) and square // 8 in (0, 7)


def knight(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return sorted((abs(ax - bx), abs(ay - by))) == [1, 2]


def diagonal(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return (abs(ax - bx), abs(ay - by)) == (1, 1)


def manhattan(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return abs(ax - bx) + abs(ay - by)


def edge_distance(square):
    x, y = xy(square)
    return min(x, 7 - x, y, 7 - y)


def position(king, queen, black, white_to_move=True):
    board = chess.Board(None)
    board.set_piece_at(king, chess.Piece(chess.KING, True))
    board.set_piece_at(queen, chess.Piece(chess.QUEEN, True))
    board.set_piece_at(black, chess.Piece(chess.KING, False))
    board.turn = white_to_move
    return board


def rectangle(queen, black):
    qx, qy = xy(queen)
    bx, by = xy(black)
    if qx == bx or qy == by:
        return None
    return ((0, qx) if bx < qx else (qx, 7)), ((0, qy) if by < qy else (qy, 7))


def inside(square, rect):
    x, y = xy(square)
    return rect[0][0] <= x <= rect[0][1] and rect[1][0] <= y <= rect[1][1]


def cage(king, queen, black):
    """Black inside, our king outside, the queen safe. The document's 'cage'."""
    rect = rectangle(queen, black)
    if rect is None or inside(king, rect):
        return None
    if adjacent(queen, black) and not adjacent(queen, king):
        return None
    return rect


def size(rect):
    return (rect[0][1] - rect[0][0] + 1) * (rect[1][1] - rect[1][0] + 1)


def enclosed_corner(rect):
    x = rect[0][0] if rect[0][0] == 0 else rect[0][1]
    y = rect[1][0] if rect[1][0] == 0 else rect[1][1]
    return x + 8 * y


def unattacked(king, queen, black, rect):
    board = position(king, queen, black)
    attacked = set(board.attacks(king)) | set(board.attacks(queen))
    return [s for s in range(64) if s != queen and inside(s, rect) and s not in attacked]


def valid_by_count(king, queen, black, rect):
    """src/kqk.rs: at least two cage squares unoccupied by White and unattacked."""
    return len(unattacked(king, queen, black, rect)) >= 2


def valid_by_four_pictures(king, queen, black, rect):
    """The document: invalid when the queen is a knight's move from a corner and
    Black is in it, or on a neighbouring edge square diagonally next to the queen."""
    for place in CORNERS:
        if not knight(queen, place):
            continue
        if black == place:
            return False
        on_edge = black % 8 in (0, 7) or black // 8 in (0, 7)
        if adjacent(black, place) and on_edge and diagonal(black, queen):
            return False
    return True


def valid_by_enclosed_corner(king, queen, black, rect):
    """The exact restatement in kqk-geometric-valid-cage.md."""
    place = enclosed_corner(rect)
    return not (diagonal(queen, place) or knight(queen, place))


def same_side(old, new, black):
    return ((old % 8 > black % 8) == (new % 8 > black % 8)
            and (old // 8 > black // 8) == (new // 8 > black // 8))


# --------------------------------------------------------------------------
# 1. The three readings of 'valid cage'.
# --------------------------------------------------------------------------

disagree = Counter()
cases = []
placements = 0
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    rect = cage(king, queen, black)
    if rect is None:
        continue
    placements += 1
    counted = valid_by_count(king, queen, black, rect)
    document = valid_by_four_pictures(king, queen, black, rect)
    exact = valid_by_enclosed_corner(king, queen, black, rect)
    if not counted == document == exact:
        disagree[(counted, document, exact)] += 1
        cases.append((king, queen, black))
print(f'1. {placements} cage placements (queen safe, our king outside)')
print(f'   disagreements (count, four pictures, enclosed corner): {dict(disagree) or "none"}')
outcomes = Counter()
for king, queen, black in cases:
    board = position(king, queen, black, white_to_move=False)
    outcomes[(board.is_check(), board.is_checkmate(), len(list(board.legal_moves)))] += 1
print(f'   those placements, Black to move (check, mate, replies): {dict(outcomes)}')

# --------------------------------------------------------------------------
# 2. Legal positions where the document requires a move the code does not play.
# --------------------------------------------------------------------------

@lru_cache(None)
def instructed(fen):
    out = subprocess.run([str(executable), 'moves', fen], capture_output=True,
                         text=True, cwd=root).stdout.strip().splitlines()
    if not out or 'illegal' in out[0]:
        return None, set()
    return out[0].split('|')[2].strip(), {line.split('|')[1].strip() for line in out}


def quick_check(king, black):
    return corner(black) and (
        (king % 8 == black % 8 and abs(king // 8 - black // 8) == 2)
        or (king // 8 == black // 8 and abs(king % 8 - black % 8) == 2))


divergent = []
for king, target, black in cases:
    for queen in range(64):
        if queen == target or len({king, queen, black}) != 3:
            continue
        start = position(king, queen, black)
        if not start.is_valid() or start.is_check():
            continue
        if quick_check(king, black):
            continue                      # Q1 already plays the mate
        if chess.Move(queen, target) not in start.legal_moves:
            continue
        rect = cage(king, queen, black)
        if rect is None or not valid_by_four_pictures(king, queen, black, rect):
            rule = 'C1'                   # phase one: any valid cage, crossing allowed
        else:
            if knight(queen, black) or not same_side(queen, target, black):
                continue                  # phase three, or L2 forbids crossing
            smaller = [size(cage(king, d, black)) for d in range(64)
                       if d != queen and chess.Move(queen, d) in start.legal_moves
                       and cage(king, d, black) is not None
                       and same_side(queen, d, black)
                       and valid_by_four_pictures(king, d, black, cage(king, d, black))
                       and size(cage(king, d, black)) < size(rect)]
            if not smaller or size(cage(king, target, black)) != min(smaller):
                continue
            rule = 'L2'
        label, played = instructed(start.fen())
        uci = chess.square_name(queen) + chess.square_name(target)
        if uci not in played:
            divergent.append((start.fen(), rule, uci, label, sorted(played)))
print(f'2. legal positions where the document permits a mate the code does not play: '
      f'{len(divergent)}')
print(f'   by rule: {dict(Counter(row[1] for row in divergent))}')
for fen, rule, uci, label, played in divergent[:4]:
    board = chess.Board(fen)
    name = chess.square_name
    print(f'      K{name(board.king(True))} '
          f'Q{name(next(iter(board.pieces(chess.QUEEN, True))))} '
          f'k{name(board.king(False))}  ({fen})')
    print(f'         document {rule}: {uci}, checkmate;  code {label}: {played}')

# --------------------------------------------------------------------------
# 3. The pictures, over every legal king placement.
# --------------------------------------------------------------------------

print('3. the document\'s four a8 pictures, and the one its table omits')
for black, queen, kind in (('a8', 'b6', 'listed'), ('a8', 'c7', 'listed'),
                           ('a7', 'b6', 'listed'), ('b8', 'c7', 'listed'),
                           ('a8', 'b7', 'OMITTED')):
    b, q = chess.parse_square(black), chess.parse_square(queen)
    seen = Counter()
    for king in range(64):
        if len({king, q, b}) != 3 or adjacent(king, b):
            continue
        if cage(king, q, b) is None:
            continue
        board = position(king, q, b, white_to_move=False)
        if not board.is_valid():
            continue
        seen[(board.is_check(), board.is_checkmate(), board.is_stalemate())] += 1
    for (check, mate, stale), count in seen.items():
        state = 'checkmate' if mate else 'stalemate' if stale else 'check' if check else 'quiet'
        print(f'      Black {black}, queen {queen} ({kind}): {count} king placements, {state}')

# --------------------------------------------------------------------------
# 4. Scope of the new H1 wording.
# --------------------------------------------------------------------------

@lru_cache(None)
def replies(king, queen, black):
    board = position(king, queen, black, white_to_move=False)
    return tuple((m.to_square, board.is_capture(m)) for m in board.legal_moves)


def final_cage(king, queen, black):
    rect = cage(king, queen, black)
    if rect is None or not valid_by_count(king, queen, black, rect):
        return False
    answers = replies(king, queen, black)
    if len(answers) != 1 or answers[0][1]:
        return False
    other = answers[0][0]
    return (manhattan(black, other) == 1
            and replies(king, queen, other) == ((black, False),)
            and (corner(black) or corner(other)))


steps_available = Counter()
pointless = 0
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    if position(king, queen, black).is_check() or not corner(black):
        continue
    rect = cage(king, queen, black)
    if rect is None or not valid_by_count(king, queen, black, rect):
        continue
    if final_cage(king, queen, black):
        continue
    steps = [m.to_square for m in position(king, queen, black).legal_moves
             if m.from_square == queen and manhattan(queen, m.to_square) == 1
             and edge_distance(m.to_square) < edge_distance(queen)
             and (r := cage(king, m.to_square, black)) is not None
             and valid_by_count(king, m.to_square, black, r)]
    steps_available[len(steps)] += 1
    if len(steps) == 1 and not final_cage(king, steps[0], black):
        pointless += 1
print(f'4. new H1 over all legal valid non-final cages with Black in a corner: '
      f'{dict(sorted(steps_available.items()))} steps available')
print(f'   single steps that do not establish the final cage: {pointless}')

# --------------------------------------------------------------------------
# 5. The document's own phase-two example and the phase-advance wording.
# --------------------------------------------------------------------------

S = chess.parse_square


def phase_two(king, queen, black):
    legal = [m.to_square for m in position(king, queen, black).legal_moves
             if m.from_square == queen]
    kept = [d for d in legal
            if (r := cage(king, d, black)) is not None
            and valid_by_count(king, d, black, r) and same_side(queen, d, black)]
    first = sorted(chess.square_name(d) for d in kept if knight(d, black))
    if first:
        return 'L1', first
    current = size(cage(king, queen, black))
    smaller = [d for d in kept if size(cage(king, d, black)) < current]
    if not smaller:
        return 'L2', []
    best = min(size(cage(king, d, black)) for d in smaller)
    return 'L2', sorted(chess.square_name(d) for d in smaller
                        if size(cage(king, d, black)) == best)


print("5. the document's phase-two example, White Kd6 Qh2 against Kb8")
print(f"      after 1. Qh7 Ka8, phase two gives {phase_two(S('d6'), S('h7'), S('a8'))}")
print(f"      2. Qc7 stalemates Black: "
      f"{position(S('d6'), S('c7'), S('a8'), False).is_stalemate()}")
print(f"      2. Qd7 makes the final cage: {final_cage(S('d6'), S('d7'), S('a8'))}; "
      f"queen at knight distance from a8: {knight(S('d7'), S('a8'))}")
print(f"      after 2...Kb8 the phase-two goal is reached "
      f"({knight(S('d7'), S('b8'))}), but a reader restarting phase two "
      f"finds {phase_two(S('d6'), S('d7'), S('b8'))}")
print(f"      that move leaves a valid cage "
      f"({valid_by_count(S('d6'), S('c6'), S('b8'), cage(S('d6'), S('c6'), S('b8')))}) "
      f"and gives up the final cage "
      f"({not final_cage(S('d6'), S('c6'), S('b8'))})")
