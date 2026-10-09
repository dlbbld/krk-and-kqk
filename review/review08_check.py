"""Independent checks for review08: claims the existing KQK evidence leaves open.

Requires python-chess and a release build of `kqk_daniel`. Read-only: it exports
the graph to a temporary file and derives every figure in `review08.md` from the
document's own wording, independently of `src/kqk.rs`.

    python review/review08_check.py [--root <checkout>]
"""

import argparse
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path

import chess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
root = parser.parse_args().root

# --------------------------------------------------------------------------
# The document's words, implemented from the document.
# --------------------------------------------------------------------------


def xy(square):
    return square % 8, square // 8


def adjacent(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return max(abs(ax - bx), abs(ay - by)) == 1


def corner(square):
    return square % 8 in (0, 7) and square // 8 in (0, 7)


def edge(square):
    return square % 8 in (0, 7) or square // 8 in (0, 7)


def knight(a, b):
    """Queen knight distance."""
    ax, ay = xy(a)
    bx, by = xy(b)
    return sorted((abs(ax - bx), abs(ay - by))) == [1, 2]


def manhattan(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return abs(ax - bx) + abs(ay - by)


def position(king, queen, black, white_to_move=True):
    board = chess.Board(None)
    board.set_piece_at(king, chess.Piece(chess.KING, True))
    board.set_piece_at(queen, chess.Piece(chess.QUEEN, True))
    board.set_piece_at(black, chess.Piece(chess.KING, False))
    board.turn = white_to_move
    return board


def rectangle(queen, black):
    """The queen's rank and file with two board edges; None if Black is on them."""
    qx, qy = xy(queen)
    bx, by = xy(black)
    if qx == bx or qy == by:
        return None
    return ((0, qx) if bx < qx else (qx, 7)), ((0, qy) if by < qy else (qy, 7))


def inside(square, rect):
    x, y = xy(square)
    return rect[0][0] <= x <= rect[0][1] and rect[1][0] <= y <= rect[1][1]


def unattacked(king, queen, black):
    """Cage squares unoccupied by White and not attacked; None when there is no cage."""
    rect = rectangle(queen, black)
    if rect is None or inside(king, rect):
        return None
    board = position(king, queen, black)
    attacked = set(board.attacks(king)) | set(board.attacks(queen))
    return [s for s in range(64) if s != queen and inside(s, rect) and s not in attacked]


@lru_cache(None)
def cage_size(king, queen, black):
    """Size of the valid cage, or None when there is none."""
    rect = rectangle(queen, black)
    if rect is None or inside(king, rect):
        return None
    if adjacent(queen, black) and not adjacent(queen, king):
        return None
    size = (rect[0][1] - rect[0][0]) * (rect[1][1] - rect[1][0])
    return size if size > 2 else None


@lru_cache(None)
def replies(king, queen, black):
    board = position(king, queen, black, white_to_move=False)
    return tuple((move.to_square, board.is_capture(move)) for move in board.legal_moves)


@lru_cache(None)
def final_cage(king, queen, black):
    """(corner, neighbour) when this is the final cage, else None."""
    if cage_size(king, queen, black) is None:
        return None
    answers = replies(king, queen, black)
    if len(answers) != 1 or answers[0][1]:
        return None
    other = answers[0][0]
    if manhattan(black, other) != 1:
        return None
    if replies(king, queen, other) != ((black, False),):
        return None
    if corner(black):
        return black, other
    if corner(other):
        return other, black
    return None


def target_band(king, queen, black):
    pair = final_cage(king, queen, black)
    if pair is None:
        return None
    place, other = pair
    x, y = xy(place)
    dx = 2 if x == 0 else -2
    dy = 2 if y == 0 else -2
    if x == other % 8:
        squares = ((x + dx) + 8 * y, (x + dx) + 8 * (other // 8), (x + dx) + 8 * (y + dy))
    else:
        squares = (x + 8 * (y + dy), (other % 8) + 8 * (y + dy), (x + dx) + 8 * (y + dy))
    return tuple(sorted(squares))


def permitted_queen_moves(king, queen, black):
    """Queen moves the method keeps: cage stays valid, queen not capturable."""
    kept = []
    for move in position(king, queen, black).legal_moves:
        if move.from_square != queen:
            continue
        destination = move.to_square
        if adjacent(destination, black) and not adjacent(destination, king):
            continue
        if cage_size(king, destination, black) is None:
            continue
        kept.append(destination)
    return kept


# --------------------------------------------------------------------------
# The exported graph.
# --------------------------------------------------------------------------

scratch = tempfile.TemporaryDirectory(prefix='review08-')
graph_path = Path(scratch.name) / 'graph.tsv'
with graph_path.open('w') as stream:
    subprocess.run([str(root / 'target/release/kqk_daniel'), 'graph'], stdout=stream, check=True)

nodes, rules, choices, value = {}, defaultdict(set), defaultdict(set), {}
successors = defaultdict(list)
source = None
with graph_path.open() as stream:
    for row in stream:
        field = row.rstrip('\n').split('\t')
        if field[0] == 'source':
            source = field[1]
        elif field[0] == 'node':
            index = int(field[1])
            board = chess.Board(field[5])
            nodes[index] = (
                board.king(True),
                next(iter(board.pieces(chess.QUEEN, True))),
                board.king(False),
                re.search(r'phase: (.+?) \}', field[6]).group(1),
                field[2] == '1',
                field[3] == '1',
            )
            value[index] = None if field[4] == '-' else int(field[4])
        elif field[0] == 'edge':
            index = int(field[1])
            rules[index].add(field[6].split()[0])
            choices[index].add(field[3])
            if field[5] != '-':
                successors[index].append((field[3], int(field[5])))

print(f'graph: source {source}, {len(nodes)} states, '
      f'{sum(len(c) for c in choices.values())} distinct White choices')
assert all(len(rules[i]) == 1 for i in nodes), 'one rule supplies each state'
rule_of = {i: next(iter(rules[i])) for i in nodes}

# 1 -- the document's Note: one pass always provides a move.
missing = [i for i in nodes if not choices[i]]
failed = [i for i in nodes if nodes[i][5]]
unresolved = [i for i in nodes if value[i] is None]
print(f'1. states with no instructed move {len(missing)}; failed {len(failed)}; '
      f'unresolved {len(unresolved)}')

# 2 -- how many moves each rule offers.
spread = defaultdict(Counter)
for i in nodes:
    spread[rule_of[i]][len(choices[i])] += 1
print('2. choices per rule:')
for rule in sorted(spread):
    print(f'      {rule}: {dict(sorted(spread[rule].items()))}')

# 3 -- phase four can never break the final cage.
broken = moved = band_states = 0
for i, (king, queen, black, *_rest) in nodes.items():
    if rule_of[i] not in ('T1', 'T2', 'T3'):
        continue
    band_states += 1
    before = target_band(king, queen, black)
    for uci in choices[i]:
        move = chess.Move.from_uci(uci)
        after_king = move.to_square if move.from_square == king else king
        after = target_band(after_king, queen, black)
        if after is None:
            broken += 1
        elif after != before:
            moved += 1
print(f'3. {band_states} phase-four states: king moves destroying the final cage {broken}; '
      f'changing the band {moved}')

# 4 -- F4 king marches keep the cage valid, although the rule does not say so.
invalid = sum(
    1
    for i, (king, queen, black, *_rest) in nodes.items()
    if rule_of[i] == 'F4'
    for uci in choices[i]
    if cage_size(chess.Move.from_uci(uci).to_square, queen, black) is None
)
print(f'4. F4 king moves leaving the cage invalid: {invalid}')

# 5 -- where the method gives a non-mating check.
checks = Counter()
for i, (king, queen, black, *_rest) in nodes.items():
    for uci in choices[i]:
        move = chess.Move.from_uci(uci)
        after_king = move.to_square if move.from_square == king else king
        after_queen = move.to_square if move.from_square == queen else queen
        board = position(after_king, after_queen, black, white_to_move=False)
        if board.is_check() and list(board.legal_moves):
            checks[rule_of[i]] += 1
print(f'5. non-mating checks by rule: {dict(sorted(checks.items()))}')

# 6 -- longest run of consecutive moves inside each phase.
GROUP = {'C1': 1, 'C2': 1, 'C3': 1, 'K1': 2, 'K2': 2, 'F1': 3, 'F2': 3, 'F3': 3,
         'F4': 3, 'T1': 4, 'T2': 4, 'T3': 4, 'M1': 5, 'Q1': 5, 'Z1': 0}
phase_of = {i: GROUP[rule_of[i]] for i in nodes}
sys.setrecursionlimit(1 << 16)
longest = {}


def run_length(index, phase):
    if (index, phase) in longest:
        return longest[(index, phase)]
    longest[(index, phase)] = 0
    best = 1
    for _uci, child in successors[index]:
        if phase_of[child] == phase:
            best = max(best, 1 + run_length(child, phase))
    longest[(index, phase)] = best
    return best


print('6. longest run of consecutive White moves inside a phase:')
for phase in (1, 2, 3, 4):
    runs = [run_length(i, phase) for i in nodes if phase_of[i] == phase]
    print(f'      phase {phase}: {len(runs)} states, longest {max(runs)}')

worst = max(value, key=lambda i: value[i] or 0)
king, queen, black, *_rest = nodes[worst]
line, cursor = [], worst
while True:
    line.append(phase_of[cursor])
    ahead = [c for _uci, c in successors[cursor] if value[c] == value[cursor] - 1]
    if not ahead:
        break
    cursor = ahead[0]
print(f"      worst case {value[worst]} moves from K{chess.square_name(king)} "
      f"Q{chess.square_name(queen)} k{chess.square_name(black)}: "
      f"{''.join(str(p) for p in line)} -> {dict(sorted(Counter(line).items()))}")

# 7 -- the written phase-advance procedure.
#      Phase two's goal is knight distance. A phase-two move can make the final
#      cage without reaching it, so a reader who only advances on reaching the
#      goal stays in phase two.
advanced = stayed = restored = 0
example = None
for i, (king, queen, black, *_rest) in nodes.items():
    if rule_of[i] not in ('K1', 'K2'):
        continue
    for uci in choices[i]:
        move = chess.Move.from_uci(uci)
        after_queen = move.to_square if move.from_square == queen else queen
        if final_cage(king, after_queen, black) is None:
            continue
        if knight(after_queen, black):
            advanced += 1
            continue
        stayed += 1
        reply = replies(king, after_queen, black)[0][0]
        if knight(after_queen, reply):
            restored += 1
            if example is None:
                example = (king, queen, black, uci, after_queen, reply)
print('7. phase-two moves that make the final cage: '
      f'{advanced} also reach knight distance (the reader advances), '
      f'{stayed} do not ({restored} of those have knight distance restored by '
      "Black's forced reply)")
if example:
    king, queen, black, uci, after_queen, reply = example
    name = chess.square_name
    following = permitted_queen_moves(king, after_queen, reply)
    follow_up = sorted(name(d) for d in following if knight(d, reply))
    print(f'      e.g. K{name(king)} Q{name(queen)} k{name(black)}: {uci} makes the final '
          f'cage, k{name(black)}-{name(reply)} forced, and phase-two K1 would then '
          f'permit {follow_up or "nothing"}')

# 8 -- scope of the F1 and F2 uniqueness claims, over every legal position
#      satisfying the condition a player can see.
h1, h2 = Counter(), Counter()
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    if position(king, queen, black).is_check():
        continue
    if cage_size(king, queen, black) is None or final_cage(king, queen, black):
        continue
    if corner(black):
        h1[sum(1 for d in permitted_queen_moves(king, queen, black)
               if final_cage(king, d, black))] += 1
    elif edge(queen) and knight(queen, black):
        h2[sum(1 for d in permitted_queen_moves(king, queen, black)
               if not edge(d) and knight(d, black)
               and (d % 8 == queen % 8 or d // 8 == queen // 8))] += 1
print(f'8. F1 over all legal valid non-final cages with Black in a corner: {dict(sorted(h1.items()))}')
print(f'   F2 over all legal valid non-final cages, Black outside a corner, '
      f'queen on an edge at knight distance: {dict(sorted(h2.items()))}')

# 9 -- the final cage has one shape, and F1 is one step towards the nearer edge.
shapes = Counter()
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    if position(king, queen, black).is_check():
        continue
    pair = final_cage(king, queen, black)
    if pair is None:
        continue
    place, other = pair
    px, py = xy(place)
    fx, fy = (1 if px == 0 else -1), (1 if py == 0 else -1)
    offset = (((queen % 8) - px) * fx, ((queen // 8) - py) * fy)
    along = (((other % 8) - px) * fx, ((other // 8) - py) * fy)
    if along == (1, 0):            # normalise both orientations to one picture
        offset = (offset[1], offset[0])
    shapes[offset] += 1
print(f'9. final-cage queen offsets from the corner, normalised: {dict(shapes)}')

h1_before, h1_after, h1_step = Counter(), Counter(), 0
for i, (king, queen, black, *_rest) in nodes.items():
    if rule_of[i] != 'F1':
        continue
    px, py = xy(black)
    fx, fy = (1 if px == 0 else -1), (1 if py == 0 else -1)
    h1_before[tuple(sorted((abs((queen % 8) - px), abs((queen // 8) - py))))] += 1
    for uci in choices[i]:
        destination = chess.Move.from_uci(uci).to_square
        h1_after[tuple(sorted((abs((destination % 8) - px),
                               abs((destination // 8) - py))))] += 1
        near_file = abs((queen % 8) - px) < abs((queen // 8) - py)
        step = (black % 8 if near_file else queen % 8, queen // 8 if near_file else black // 8)
        towards = (queen % 8 + (1 if step[0] > queen % 8 else -1) if near_file else queen % 8,
                   queen // 8 + (1 if step[1] > queen // 8 else -1) if not near_file else queen // 8)
        if destination == towards[0] + 8 * towards[1]:
            h1_step += 1
print(f'   queen offsets before F1: {dict(h1_before)}; after: {dict(h1_after)}')
print(f'   F1 moves that are one step towards the nearer edge: {h1_step} of '
      f'{sum(len(choices[i]) for i in nodes if rule_of[i] == "F1")}')

# 10 -- the two tables in the document.
table = {'a1': ['b3', 'c2'], 'a8': ['b6', 'c7'], 'h1': ['f2', 'g3'], 'h8': ['f7', 'g6']}
spans = {}
for place, posts in table.items():
    square = chess.parse_square(place)
    assert posts == sorted(chess.square_name(s) for s in range(64) if knight(s, square))
    for post in posts:
        queen = chess.parse_square(post)
        counts = set()
        for king in range(64):
            if len({king, queen, square}) != 3 or adjacent(king, square):
                continue
            if position(king, queen, square).is_check():
                continue
            available = unattacked(king, queen, square)
            if available is not None:
                counts.add(len(available))
        spans[(place, post)] = sorted(counts)
print('10. corner table: unattacked cage squares over every legal king placement')
for (place, post), counts in sorted(spans.items()):
    print(f'      Black {place}, queen {post}: {counts}')

documented = {('a1', 'rank'): ('a3', 'b3', 'c3'), ('a1', 'file'): ('c1', 'c2', 'c3'),
              ('a8', 'rank'): ('a6', 'b6', 'c6'), ('a8', 'file'): ('c6', 'c7', 'c8'),
              ('h1', 'rank'): ('f3', 'g3', 'h3'), ('h1', 'file'): ('f1', 'f2', 'f3'),
              ('h8', 'rank'): ('f6', 'g6', 'h6'), ('h8', 'file'): ('f6', 'f7', 'f8')}
bands = defaultdict(set)
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    if position(king, queen, black).is_check():
        continue
    pair = final_cage(king, queen, black)
    if pair is None:
        continue
    place, other = pair
    shape = 'rank' if place // 8 == other // 8 else 'file'
    band = target_band(king, queen, black)
    bands[(chess.square_name(place), shape)].add(
        (tuple(chess.square_name(s) for s in band), chess.square_name(queen)))
print('11. band table')
agree = True
for key in sorted(bands):
    seen = {band for band, _queen in bands[key]}
    posts = sorted({post for _band, post in bands[key]})
    expected = tuple(sorted(documented[key]))
    agree &= seen == {expected}
    print(f'      {key[0]} ({key[1]} pair): band {sorted(seen)[0]}, queen always {posts}, '
          f'matches document {seen == {expected}}')
print(f'    all eight documented bands reproduced: {agree}')

# 12 -- what the document's "valid cage" buys over "Black still has a move".
differ = Counter()
domain = 0
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    rect = rectangle(queen, black)
    if rect is None or inside(king, rect):
        continue
    if adjacent(queen, black) and not adjacent(queen, king):
        continue                       # the method never leaves the queen capturable
    domain += 1
    board = position(king, queen, black, white_to_move=False)
    document = cage_size(king, queen, black) is not None
    simple = bool(list(board.legal_moves))
    if document != simple:
        differ[(document, simple, board.is_check())] += 1
print(f'12. {domain} cage positions with the queen safe and our king outside; '
      f'"cage size greater than two" versus "Black still has a move" differ in '
      f'{sum(differ.values())}: {dict(differ)}')

# 13 -- Q1 is checked only at the start.
def opposition(king, black):
    return corner(black) and (
        (king % 8 == black % 8 and abs(king // 8 - black // 8) == 2)
        or (king // 8 == black // 8 and abs(king % 8 - black % 8) == 2))


later = Counter()
for i, (king, queen, black, phase, start, _failed) in nodes.items():
    if not start and opposition(king, black):
        later[phase] += 1
print(f'13. corner opposition reached during play, by remembered phase: {dict(later)}')
