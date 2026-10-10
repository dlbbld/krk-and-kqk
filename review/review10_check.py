"""Independent checks for review10: a ground-up re-derivation of the KQK method.

Requires python-chess and a release build of `kqk_daniel`. Read-only. Every
figure in `review10.md` comes from here. Nothing is imported from `src/kqk.rs`;
the predicates below are written from the document's wording.

    python review/review10_check.py [--root <checkout>]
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

CORNERS = (chess.A1, chess.H1, chess.A8, chess.H8)

# --------------------------------------------------------------------------
# The document's words.
# --------------------------------------------------------------------------


def xy(square):
    return square % 8, square // 8


def adjacent(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return max(abs(ax - bx), abs(ay - by)) == 1


def corner(square):
    return square % 8 in (0, 7) and square // 8 in (0, 7)


def on_edge(square):
    return square % 8 in (0, 7) or square // 8 in (0, 7)


def knight(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return sorted((abs(ax - bx), abs(ay - by))) == [1, 2]


def manhattan(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return abs(ax - bx) + abs(ay - by)


def king_distance(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return max(abs(ax - bx), abs(ay - by))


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


def interior(queen, black):
    """The cage's interior: the rectangle without the queen's walls."""
    qx, qy = xy(queen)
    bx, by = xy(black)
    if qx == bx or qy == by:
        return None
    files = (0, qx - 1) if bx < qx else (qx + 1, 7)
    ranks = (0, qy - 1) if by < qy else (qy + 1, 7)
    return files, ranks


def walls(queen, black):
    """The whole rectangle, interior plus the queen's rank and file."""
    inner = interior(queen, black)
    if inner is None:
        return None
    (left, right), (bottom, top) = inner
    qx, qy = xy(queen)
    return (min(left, qx), max(right, qx)), (min(bottom, qy), max(top, qy))


def inside(square, rect):
    x, y = xy(square)
    return rect[0][0] <= x <= rect[0][1] and rect[1][0] <= y <= rect[1][1]


@lru_cache(None)
def cage(king, queen, black):
    """The document's cage: Black inside, our king outside the walls, queen safe."""
    rect = walls(queen, black)
    if rect is None or inside(king, rect):
        return None
    if adjacent(queen, black) and not adjacent(queen, king):
        return None
    return rect


@lru_cache(None)
def cage_size(king, queen, black):
    """The document's cage size: squares inside the cage, walls not counted."""
    if cage(king, queen, black) is None:
        return None
    (left, right), (bottom, top) = interior(queen, black)
    return (right - left + 1) * (top - bottom + 1)


@lru_cache(None)
def valid(king, queen, black):
    """The document: a cage with a cage size greater than two."""
    size = cage_size(king, queen, black)
    return size is not None and size > 2


@lru_cache(None)
def unattacked_in_walls(king, queen, black):
    """The retired wording: cage squares unoccupied by White and unattacked."""
    rect = cage(king, queen, black)
    if rect is None:
        return None
    board = position(king, queen, black)
    attacked = set(board.attacks(king)) | set(board.attacks(queen))
    return [s for s in range(64) if s != queen and inside(s, rect) and s not in attacked]


@lru_cache(None)
def replies(king, queen, black):
    board = position(king, queen, black, white_to_move=False)
    return tuple((m.to_square, board.is_capture(m)) for m in board.legal_moves)


@lru_cache(None)
def final_cage(king, queen, black):
    """A valid cage confining Black to a corner and the square next to it."""
    if not valid(king, queen, black):
        return None
    answers = replies(king, queen, black)
    if len(answers) != 1 or answers[0][1]:
        return None
    other = answers[0][0]
    if manhattan(black, other) != 1 or replies(king, queen, other) != ((black, False),):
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
        return tuple(sorted(((x + dx) + 8 * y, (x + dx) + 8 * (other // 8),
                             (x + dx) + 8 * (y + dy))))
    return tuple(sorted((x + 8 * (y + dy), (other % 8) + 8 * (y + dy),
                         (x + dx) + 8 * (y + dy))))


def crosses(old, new, black):
    """A straight queen move crosses Black's rank or file iff it changes side."""
    return not (((old % 8 > black % 8) == (new % 8 > black % 8))
                and ((old // 8 > black // 8) == (new // 8 > black // 8)))


def queen_destinations(king, queen, black):
    return [m.to_square for m in position(king, queen, black).legal_moves
            if m.from_square == queen]


def king_destinations(king, queen, black):
    return [m.to_square for m in position(king, queen, black).legal_moves
            if m.from_square == king]


# --------------------------------------------------------------------------
# The document's rules, written from the document.
# --------------------------------------------------------------------------

PHASE_OF = {'Z1': 0, 'C1': 1, 'C2': 1, 'C3': 1, 'K1': 2, 'K2': 2,
            'F1': 3, 'F2': 3, 'F3': 3, 'F4': 3, 'T1': 4, 'T2': 4, 'T3': 4, 'M1': 5}


def mates(king, queen, black):
    out = []
    for move in position(king, queen, black).legal_moves:
        nk = move.to_square if move.from_square == king else king
        nq = move.to_square if move.from_square == queen else queen
        board = position(nk, nq, black, white_to_move=False)
        if board.is_checkmate():
            out.append(move.to_square)
    return out


def empty_edge_line(square, king, black):
    return any((square % 8 == e and king % 8 != e and black % 8 != e)
               or (square // 8 == e and king // 8 != e and black // 8 != e)
               for e in (0, 7))


def phase_one(king, queen, black):
    build = [d for d in queen_destinations(king, queen, black) if valid(king, d, black)]
    if build:
        return 'C1', sorted(build)
    if not (corner(queen) or empty_edge_line(queen, king, black)):
        return 'C2', sorted(d for d in queen_destinations(king, queen, black)
                            if empty_edge_line(d, king, black) and not adjacent(d, black))
    return 'C3', sorted(d for d in queen_destinations(king, queen, black)
                        if corner(d) and not adjacent(d, black))


def phase_two(king, queen, black):
    kept = [d for d in queen_destinations(king, queen, black)
            if not crosses(queen, d, black) and valid(king, d, black)]
    reach = sorted(d for d in kept if knight(d, black))
    if reach:
        return 'K1', reach
    current = cage_size(king, queen, black)
    smaller = [d for d in kept if cage_size(king, d, black) < current]
    if not smaller:
        return 'K2', []
    best = min(cage_size(king, d, black) for d in smaller)
    return 'K2', sorted(d for d in smaller if cage_size(king, d, black) == best)


def phase_three(king, queen, black):
    if corner(black):
        here = edge_distance(queen)
        return 'F1', sorted(d for d in queen_destinations(king, queen, black)
                            if manhattan(queen, d) == 1 and edge_distance(d) < here
                            and valid(king, d, black))
    if on_edge(queen) and knight(queen, black):
        return 'F2', sorted(d for d in queen_destinations(king, queen, black)
                            if not on_edge(d) and knight(d, black)
                            and (d % 8 == queen % 8 or d // 8 == queen // 8)
                            and valid(king, d, black))
    follow = sorted(d for d in queen_destinations(king, queen, black)
                    if d != queen and knight(d, black)
                    and not crosses(queen, d, black) and valid(king, d, black))
    if follow:
        return 'F3', follow
    rect = cage(king, queen, black)
    return 'F4', sorted(d for d in king_destinations(king, queen, black)
                        if rect is not None and not inside(d, rect))


def phase_four(king, queen, black, band):
    rect = cage(king, queen, black)
    steps = [d for d in king_destinations(king, queen, black)
             if rect is not None and not inside(d, rect)]
    on_band = sorted(d for d in steps if d in band)
    if on_band:
        return 'T1', on_band
    distance = lambda square: min(king_distance(square, t) for t in band)
    here = distance(king)
    closer = sorted(d for d in steps if distance(d) < here)
    if closer:
        return 'T2', closer
    return 'T3', sorted(d for d in steps if distance(d) == here)


def instructed(king, queen, black, phase):
    """The document's rule and every move it permits, for a remembered phase."""
    if phase == 'Quick':
        return 'Z1', sorted(mates(king, queen, black))
    band = target_band(king, queen, black)
    if phase == 'Mate' or (band and king in band):
        return 'M1', sorted(mates(king, queen, black))
    if band:
        return phase_four(king, queen, black, band)
    if phase == 'BuildCage' and not valid(king, queen, black):
        return phase_one(king, queen, black)
    if phase in ('BuildCage', 'ReachKnightDistance') and not knight(queen, black):
        return phase_two(king, queen, black)
    return phase_three(king, queen, black)


# --------------------------------------------------------------------------
# The exported graph.
# --------------------------------------------------------------------------

scratch = tempfile.TemporaryDirectory(prefix='review10-')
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
            nodes[index] = (board.king(True),
                            next(iter(board.pieces(chess.QUEEN, True))),
                            board.king(False),
                            re.search(r'phase: (.+?) \}', field[6]).group(1),
                            field[2] == '1', field[3] == '1')
            value[index] = None if field[4] == '-' else int(field[4])
        elif field[0] == 'edge':
            index = int(field[1])
            rules[index].add(field[6].split()[0])
            choices[index].add(field[3])
            if field[5] != '-':
                successors[index].append((field[3], int(field[5])))

print(f'graph: source {source}, {len(nodes)} states, '
      f'{sum(len(c) for c in choices.values())} distinct White choices')
rule_of = {i: next(iter(rules[i])) for i in nodes}

# 1 -- every state supplies a move, and the document agrees with the code.
print(f'1. states with no instructed move: {sum(1 for i in nodes if not choices[i])}; '
      f'failed: {sum(1 for i in nodes if nodes[i][5])}; '
      f'unresolved: {sum(1 for i in nodes if value[i] is None)}')

mismatch = []
for index, (king, queen, black, phase, _root, _failed) in nodes.items():
    rule, moves = instructed(king, queen, black, phase)
    mine = {chess.square_name(queen if rule in ('T1', 'T2', 'T3', 'F4') else king)
            + chess.square_name(d) for d in moves}
    mine = {(chess.square_name(king) if rule in ('T1', 'T2', 'T3', 'F4')
             else chess.square_name(queen)) + chess.square_name(d) for d in moves}
    if rule in ('Z1', 'M1'):
        mine = set()
        for d in moves:
            for origin in (king, queen):
                if chess.Move(origin, d) in position(king, queen, black).legal_moves:
                    mine.add(chess.square_name(origin) + chess.square_name(d))
    if rule != rule_of[index] or mine != choices[index]:
        mismatch.append((index, king, queen, black, phase, rule, sorted(mine),
                         rule_of[index], sorted(choices[index])))
print(f'2. states where the document and the implementation differ: {len(mismatch)}')
for row in mismatch[:5]:
    index, king, queen, black, phase, rule, mine, theirs, played = row
    name = chess.square_name
    print(f'      K{name(king)} Q{name(queen)} k{name(black)} [{phase}]: '
          f'document {rule} {mine}; code {theirs} {played}')

# 3 -- choices per rule: where the document implies one move and more exist.
spread = defaultdict(Counter)
for index in nodes:
    spread[rule_of[index]][len(choices[index])] += 1
print('3. choices per rule:')
for rule in sorted(spread, key=lambda r: (PHASE_OF[r], r)):
    print(f'      {rule}: {dict(sorted(spread[rule].items()))}')

# 4 -- the per-rule continuations against the final cage appearing early.
CONTINUATION = {'C1': 'phase two', 'C2': 'C1', 'C3': 'C1',
                'K1': 'phase three', 'K2': 'phase four if final cage, else K1',
                'F1': 'phase four', 'F2': 'F1',
                'F3': 'phase four if final cage, else F1', 'F4': 'F1'}
early = Counter()
for index, (king, queen, black, _phase, _root, _failed) in nodes.items():
    rule = rule_of[index]
    if rule not in CONTINUATION:
        continue
    for uci in choices[index]:
        move = chess.Move.from_uci(uci)
        nk = move.to_square if move.from_square == king else king
        nq = move.to_square if move.from_square == queen else queen
        if final_cage(nk, nq, black) is not None:
            early[rule] += 1
print('4. moves that leave a final cage, by rule:', dict(sorted(early.items())))
print('      the document sends these to phase four only from K2, F1 and F3:',
      {r: n for r, n in sorted(early.items()) if r not in ('K2', 'F1', 'F3')} or 'no others')

# 5 -- F1 and F2: availability, uniqueness, and the conditions the document omits.
f1_states = [i for i in nodes if rule_of[i] == 'F1']
f2_states = [i for i in nodes if rule_of[i] == 'F2']
f1_final = sum(1 for i in f1_states for uci in choices[i]
               if final_cage(nodes[i][0], chess.Move.from_uci(uci).to_square, nodes[i][2]))
f1_offsets = Counter()
for i in f1_states:
    king, queen, black, *_ = nodes[i]
    px, py = xy(black)
    f1_offsets[tuple(sorted((abs((queen % 8) - px), abs((queen // 8) - py))))] += 1
print(f'5. F1: {len(f1_states)} states, '
      f'{sum(len(choices[i]) for i in f1_states)} moves, {f1_final} leaving the final cage; '
      f'queen offsets from the corner {dict(f1_offsets)}')
f2_shrink = all(cage_size(nodes[i][0], chess.Move.from_uci(uci).to_square, nodes[i][2])
                < cage_size(*nodes[i][:3])
                for i in f2_states for uci in choices[i])
print(f'   F2: {len(f2_states)} states, all unique: '
      f'{all(len(choices[i]) == 1 for i in f2_states)}, all strictly shrinking: {f2_shrink}')

# 6 -- F4's claim: every king step lets the queen move again after any Black reply.
f4_states = [i for i in nodes if rule_of[i] == 'F4']
queen_again = again_total = 0
for i in f4_states:
    for uci, child in successors[i]:
        again_total += 1
        if rule_of[child] in ('F1', 'F2', 'F3', 'T1', 'T2', 'T3', 'M1'):
            queen_again += 1
print(f'6. F4: {len(f4_states)} states, {sum(len(choices[i]) for i in f4_states)} king moves; '
      f'of {again_total} resulting positions, {queen_again} let the queen move again '
      f'(or have reached the final cage)')
consecutive = Counter()
for i in f4_states:
    for _uci, child in successors[i]:
        if rule_of[child] == 'F4':
            consecutive[i] += 1
print(f'   states whose king step can be followed by another king march: {len(consecutive)}')

# 7 -- phase bounds.
sys.setrecursionlimit(1 << 16)
longest = {}


def run(index, phase):
    if (index, phase) in longest:
        return longest[(index, phase)]
    longest[(index, phase)] = 0
    best = 1
    for _uci, child in successors[index]:
        if PHASE_OF[rule_of[child]] == phase:
            best = max(best, 1 + run(child, phase))
    longest[(index, phase)] = best
    return best


print('7. longest run of consecutive White moves inside a phase:')
for phase in (1, 2, 3, 4):
    runs = [run(i, phase) for i in nodes if PHASE_OF[rule_of[i]] == phase]
    print(f'      phase {phase}: {len(runs)} states, longest {max(runs) if runs else 0}')

# 8 -- the new validity wording against the retired one.
differ = Counter()
placements = 0
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    if cage(king, queen, black) is None:
        continue
    placements += 1
    free = unattacked_in_walls(king, queen, black)
    if valid(king, queen, black) != (len(free) >= 2):
        differ[(valid(king, queen, black), len(free))] += 1
print(f'8. {placements} cage placements: "cage size greater than two" versus the retired '
      f'"two unattacked squares": {dict(differ) or "identical"}')
sizes = Counter()
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    size = cage_size(king, queen, black)
    if size is not None and size <= 2:
        sizes[size] += 1
print(f'   invalid placements by cage size: {dict(sorted(sizes.items()))}')

# 9 -- the final cage still has one shape; the band table.
shapes = Counter()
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
    px, py = xy(place)
    fx, fy = (1 if px == 0 else -1), (1 if py == 0 else -1)
    offset = (((queen % 8) - px) * fx, ((queen // 8) - py) * fy)
    along = (((other % 8) - px) * fx, ((other // 8) - py) * fy)
    if along == (1, 0):
        offset = (offset[1], offset[0])
    shapes[offset] += 1
    shape = 'rank' if place // 8 == other // 8 else 'file'
    bands[(chess.square_name(place), shape)].add(
        (tuple(chess.square_name(s) for s in target_band(king, queen, black)),
         chess.square_name(queen)))
print(f'9. final-cage queen offsets from the corner, normalised: {dict(shapes)}')
documented = {('a1', 'rank'): ('a3', 'b3', 'c3'), ('a1', 'file'): ('c1', 'c2', 'c3'),
              ('a8', 'rank'): ('a6', 'b6', 'c6'), ('a8', 'file'): ('c6', 'c7', 'c8'),
              ('h1', 'rank'): ('f3', 'g3', 'h3'), ('h1', 'file'): ('f1', 'f2', 'f3'),
              ('h8', 'rank'): ('f6', 'g6', 'h6'), ('h8', 'file'): ('f6', 'f7', 'f8')}
agree = all({b for b, _q in bands[key]} == {tuple(sorted(documented[key]))}
            for key in bands)
print(f'   all eight documented bands reproduced: {agree and len(bands) == 8}')

# 10 -- phase four cannot break the final cage.
broken = 0
for index, (king, queen, black, *_rest) in nodes.items():
    if rule_of[index] not in ('T1', 'T2', 'T3'):
        continue
    for uci in choices[index]:
        move = chess.Move.from_uci(uci)
        nk = move.to_square if move.from_square == king else king
        if final_cage(nk, queen, black) is None:
            broken += 1
print(f'10. phase-four king moves that destroy the final cage: {broken}')

# 11 -- scope of F1 outside the method's own path.
scope = Counter()
pointless = 0
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    if position(king, queen, black).is_check() or not corner(black):
        continue
    if not valid(king, queen, black) or final_cage(king, queen, black):
        continue
    here = edge_distance(queen)
    steps = [d for d in queen_destinations(king, queen, black)
             if manhattan(queen, d) == 1 and edge_distance(d) < here and valid(king, d, black)]
    scope[len(steps)] += 1
    if len(steps) == 1 and final_cage(king, steps[0], black) is None:
        pointless += 1
print(f'11. F1 over all legal valid non-final cages with Black in a corner: '
      f'{dict(sorted(scope.items()))} steps; {pointless} unique steps that do not finish')

# 12 -- checks given before the mate.
checks = Counter()
for index, (king, queen, black, *_rest) in nodes.items():
    for uci in choices[index]:
        move = chess.Move.from_uci(uci)
        nk = move.to_square if move.from_square == king else king
        nq = move.to_square if move.from_square == queen else queen
        board = position(nk, nq, black, white_to_move=False)
        if board.is_check() and list(board.legal_moves):
            checks[rule_of[index]] += 1
print(f'12. non-mating checks by rule: {dict(sorted(checks.items()))}')
