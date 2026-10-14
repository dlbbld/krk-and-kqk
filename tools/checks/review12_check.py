"""Independent checks for review12: the quarter-board method, re-derived.

Requires python-chess is NOT needed; this uses its own move generation. It does
need a release build of `krk_daniel` only to export the graph, which the caller
passes as the single argument:

    ./target/release/krk_daniel --quarter graph > /tmp/q.tsv
    python tools/checks/review12_check.py /tmp/q.tsv

Every rule below is written from `docs/methods/krk-quarter-board-method.md` alone and is
then compared with the implementation over the whole reachable domain. The Quick
mating task is compared under the shortest-mate reading, which is what the
implementation plays; review12.md reports the wider reading separately.
"""
import re
import sys
from collections import Counter
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product

GRAPH = sys.argv[1]


def xy(s):
    return s % 8, s // 8


def adj(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return max(abs(ax - bx), abs(ay - by)) == 1


def kdist(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return max(abs(ax - bx), abs(ay - by))


def rook_hits(rook, target, blocker):
    if rook == target:
        return False
    rx, ry = xy(rook)
    tx, ty = xy(target)
    if rx != tx and ry != ty:
        return False
    bx, by = xy(blocker)
    if rx == tx and bx == rx and min(ry, ty) < by < max(ry, ty):
        return False
    if ry == ty and by == ry and min(rx, tx) < bx < max(rx, tx):
        return False
    return True


def legal_wtm(k, r, b):
    return len({k, r, b}) == 3 and not adj(k, b) and not rook_hits(r, b, k)


@lru_cache(None)
def white_moves(k, r, b):
    out = []
    kx, ky = xy(k)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == dy == 0:
                continue
            x, y = kx + dx, ky + dy
            if not (0 <= x < 8 and 0 <= y < 8):
                continue
            d = x + 8 * y
            if d == r or d == b or adj(d, b):
                continue
            out.append((d, r))
    rx, ry = xy(r)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, y = rx + dx, ry + dy
        while 0 <= x < 8 and 0 <= y < 8:
            d = x + 8 * y
            if d == k or d == b:
                break
            out.append((k, d))
            x += dx
            y += dy
    return tuple(out)


@lru_cache(None)
def black_moves(k, r, b):
    out = []
    bx, by = xy(b)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == dy == 0:
                continue
            x, y = bx + dx, by + dy
            if not (0 <= x < 8 and 0 <= y < 8):
                continue
            d = x + 8 * y
            if d == k or adj(d, k):
                continue
            if d == r:
                out.append((d, True))
                continue
            if rook_hits(r, d, k):
                continue
            out.append((d, False))
    return tuple(out)


# ---------------------------------------------------------------- the words
def rect(r, b):
    """The rook's rank and file with two edges; None when Black is on them."""
    rx, ry = xy(r)
    bx, by = xy(b)
    if rx == bx or ry == by:
        return None
    files = (0, rx) if bx < rx else (rx, 7)
    ranks = (0, ry) if by < ry else (ry, 7)
    return files, ranks


def inside(s, box):
    x, y = xy(s)
    return box[0][0] <= x <= box[0][1] and box[1][0] <= y <= box[1][1]


@lru_cache(None)
def cage_size(k, r, b):
    box = rect(r, b)
    if box is None or inside(k, box):
        return None
    (l, rr), (bo, t) = box
    return (rr - l + 1) * (t - bo + 1)


def cage_shape(r, b):
    """(width, height) of the cage counted without the rook's own walls."""
    rx, ry = xy(r)
    bx, by = xy(b)
    return (rx if bx < rx else 7 - rx), (ry if by < ry else 7 - ry)


def guarded(k, s):
    return adj(k, s)


def frames(s):
    x, y = xy(s)
    for fx in (0, 1):
        for fy in (0, 1):
            for swap in (0, 1):
                a, c = (7 - x if fx else x), (7 - y if fy else y)
                yield (c, a) if swap else (a, c)


def q1_shape(k, r, b):
    if not legal_wtm(k, r, b):
        return False
    kf, bf = list(frames(k)), list(frames(b))
    return any(bf[i] == (0, 0) and kf[i] == (0, 2) for i in range(8))


# ------------------------------------------------------- the Quick mating task
@lru_cache(None)
def forces_mate(nk, nr, b, left):
    replies = black_moves(nk, nr, b)
    if not replies:
        return rook_hits(nr, b, nk)
    if left <= 1:
        return False
    return all(not cap and can_mate(nk, nr, nb, left - 1) for nb, cap in replies)


@lru_cache(None)
def can_mate(k, r, b, left):
    if left <= 0:
        return False
    return any(forces_mate(nk, nr, b, left) for nk, nr in white_moves(k, r, b))


def quick_moves(k, r, b):
    """The shortest forced mate, which is what the implementation plays."""
    for left in (1, 2, 3):
        chosen = [m for m in white_moves(k, r, b) if forces_mate(m[0], m[1], b, left)]
        if chosen:
            return chosen
    return []


# ------------------------------------------------------------------- the rules
def smallest(moves, b):
    best = min(cage_size(nk, nr, b) for nk, nr in moves)
    return [m for m in moves if cage_size(m[0], m[1], b) == best]


def phase_one(k, r, b):
    if q1_shape(k, r, b):
        return 'C1', quick_moves(k, r, b)
    rook_to_guarded = [(nk, nr) for nk, nr in white_moves(k, r, b)
                       if nk == k and guarded(k, nr)]
    if rook_to_guarded:
        cages = [m for m in rook_to_guarded if cage_size(m[0], m[1], b) is not None]
        if cages:
            return 'C2', smallest(cages, b)
        return 'C3', rook_to_guarded
    prep = []
    for nk, via in white_moves(k, r, b):
        if nk != k or adj(via, b):
            continue
        for nk2, target in white_moves(k, via, b):
            if nk2 != k or not guarded(k, target):
                continue
            first_file = xy(via)[0] == xy(r)[0] and xy(target)[1] == xy(via)[1] \
                and xy(target)[0] != xy(via)[0]
            first_rank = xy(via)[1] == xy(r)[1] and xy(target)[0] == xy(via)[0] \
                and xy(target)[1] != xy(via)[1]
            if first_file or first_rank:
                prep.append((k, via))
                break
    return 'C4', prep


def phase_two(k, r, b):
    if q1_shape(k, r, b):
        return 'B1', quick_moves(k, r, b)
    rook_cages = [(nk, nr) for nk, nr in white_moves(k, r, b)
                  if nk == k and guarded(nk, nr) and cage_size(nk, nr, b) is not None]
    if rook_cages:
        return 'B2', rook_cages
    king_cages = [(nk, nr) for nk, nr in white_moves(k, r, b)
                  if nr == r and nk != k and adj(nk, r) and cage_size(nk, nr, b) is not None]
    if king_cages:
        return 'B3', king_cages
    step = []
    for nk, nr in white_moves(k, r, b):
        if nk != k:
            continue
        if xy(k)[1] == xy(r)[1] and xy(nr)[0] == xy(r)[0] and abs(xy(nr)[1] - xy(r)[1]) == 1:
            step.append((nk, nr))
        elif xy(k)[0] == xy(r)[0] and xy(nr)[1] == xy(r)[1] and abs(xy(nr)[0] - xy(r)[0]) == 1:
            step.append((nk, nr))
    return 'B4', step


def phase_three(k, r, b, size):
    shrinks = [(nk, nr) for nk, nr in white_moves(k, r, b)
               if nk == k and guarded(k, nr)
               and (cage_size(k, nr, b) or 99) < size]
    if shrinks:
        return 'R1', shrinks
    rx, ry = xy(r)
    bx, by = xy(b)
    targets = [square(rx, ry + (1 if by > ry else -1)), square(rx + (1 if bx > rx else -1), ry)]
    near = min(kdist(k, t) for t in targets)
    guards = [(nk, nr) for nk, nr in white_moves(k, r, b)
              if nr == r and nk != k and adj(nk, r)]
    moves = []
    for t in targets:
        if kdist(k, t) != near:
            continue
        if near > 1:
            moves += [m for m in guards if kdist(m[0], t) == near - 1]
        elif (t, r) in white_moves(k, r, b):
            moves.append((t, r))
        else:
            moves += [m for m in guards if kdist(m[0], t) == 1]
    return 'R2', moves


def square(x, y):
    return x + 8 * y


def targets_for(r, b, rank_cage):
    rx, ry = xy(r)
    bx, by = xy(b)
    corner = square(0 if bx < rx else 7, 0 if by < ry else 7)
    cx, cy = xy(corner)
    dx = 1 if cx == 0 else -1
    dy = 1 if cy == 0 else -1
    if rank_cage:
        return corner, square(cx + 2 * dx, cy + dy), square(cx + dx, cy + 2 * dy)
    return corner, square(cx + dx, cy + 2 * dy), square(cx + 2 * dx, cy + dy)


def phase_four(k, r, b, size, rank_cage):
    corner, rook_target, king_target = targets_for(r, b, rank_cage)
    rx, ry = xy(r)
    bx, by = xy(b)
    direction = (1 if (bx > rx if rank_cage else by > ry) else -1)
    shrinks = []
    if r != rook_target:
        for nk, nr in white_moves(k, r, b):
            if nk != k or not guarded(k, nr):
                continue
            nx, ny = xy(nr)
            if rank_cage:
                along = (ny == ry and (nx - rx) * direction > 0
                         and (1 if bx > nx else -1) == direction
                         and (xy(rook_target)[0] - nx) * direction >= 0)
            else:
                along = (nx == rx and (ny - ry) * direction > 0
                         and (1 if by > ny else -1) == direction
                         and (xy(rook_target)[1] - ny) * direction >= 0)
            if along and (cage_size(k, nr, b) or 99) < size:
                shrinks.append((nk, nr))
    if shrinks:
        return ('FR1' if rank_cage else 'FF1'), smallest(shrinks, b)
    rule = 'FR2' if rank_cage else 'FF2'
    box = rect(r, b)
    cands = [(nk, nr) for nk, nr in white_moves(k, r, b)
             if nr == r and nk != k and adj(nk, r) and not inside(nk, box)]
    if k == king_target:
        return rule, []
    if not cands:
        return rule, []
    best = min(kdist(nk, king_target) for nk, _ in cands)
    return rule, [m for m in cands if kdist(m[0], king_target) == best]


def finish(k, r, b):
    """Phase five, plus the prescribed move after the waiting move."""
    kf, rf, bf = list(frames(k)), list(frames(r)), list(frames(b))
    for i in range(8):
        if kf[i] != (1, 2):
            continue
        cont = rf[i] == (2, 2) and bf[i] == (0, 0)
        ready = rf[i] == (2, 1) and bf[i] in ((0, 0), (1, 0))
        if not (cont or ready):
            continue
        # the orientation maps frame (0,0) to a real corner; recover the rook move
        for nk, nr in white_moves(k, r, b):
            if nk != k:
                continue
            nrf = list(frames(nr))[i]
            if bf[i] == (0, 0) and nrf == (2, 0):
                return ('MR1' if frame_is_rank(i, k, r) else 'MF1'), [(nk, nr)]
            if bf[i] == (1, 0) and nrf == (2, 2):
                return ('MR2' if frame_is_rank(i, k, r) else 'MF2'), [(nk, nr)]
    return None


def frame_is_rank(i, k, r):
    """A rank cage when frame (0,0) and (1,0) share a real rank."""
    a = unframe(i, square(0, 0))
    c = unframe(i, square(1, 0))
    return xy(a)[1] == xy(c)[1]


FRAME_ORDER = [(fx, fy, swap) for fx in (0, 1) for fy in (0, 1) for swap in (0, 1)]


def unframe(i, s):
    fx, fy, swap = FRAME_ORDER[i]
    x, y = xy(s)
    if swap:
        x, y = y, x
    if fx:
        x = 7 - x
    if fy:
        y = 7 - y
    return square(x, y)


def instructed(k, r, b, quick, shrink_from):
    if quick:
        return None, quick_moves(k, r, b)
    if shrink_from is not None:
        return 'R2', [(nk, nr) for nk, nr in white_moves(k, r, b)
                      if nk == k and guarded(k, nr)
                      and (cage_size(k, nr, b) or 99) < shrink_from]
    if not adj(k, r):
        return phase_one(k, r, b)
    done = finish(k, r, b)
    if done:
        return done
    size = cage_size(k, r, b)
    if size is None:
        return phase_two(k, r, b)
    width, height = cage_shape(r, b)
    if width > 1 and height > 1:
        return phase_three(k, r, b, size)
    return phase_four(k, r, b, size, height == 1)


# ------------------------------------------------------------------- the graph
nodes, rules, choices = {}, defaultdict(set), defaultdict(set)
succ_of = defaultdict(list)
with open(GRAPH) as fh:
    for row in fh:
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node':
            i = int(f[1])
            board = f[5].split()[0]
            pieces = {}
            for rank, line in enumerate(board.split('/')):
                file = 0
                for ch in line:
                    if ch.isdigit():
                        file += int(ch)
                    else:
                        pieces[ch] = square(file, 7 - rank)
                        file += 1
            quick = 'quick_task: true' in f[6]
            m = re.search(r'shrink_from: Some\((\d+)\)', f[6])
            nodes[i] = (pieces['K'], pieces['R'], pieces['k'], quick,
                        int(m.group(1)) if m else None, f[5])
        elif f[0] == 'edge':
            i = int(f[1])
            rules[i].add(f[6].split()[0])
            choices[i].add(f[3])
            if f[5] != '-':
                succ_of[i].append(int(f[5]))

rule_of = {i: (next(iter(rules[i])) if rules[i] else None) for i in nodes}
print(f"graph: {len(nodes)} states, {sum(len(c) for c in choices.values())} White choices")


def uci(a, b_):
    return 'abcdefgh'[a % 8] + str(a // 8 + 1) + 'abcdefgh'[b_ % 8] + str(b_ // 8 + 1)


bad = Counter()
examples = {}
for i, (k, r, b, quick, shrink, fen) in nodes.items():
    rule, moves = instructed(k, r, b, quick, shrink)
    mine = set()
    for nk, nr in moves:
        mine.add(uci(k, nk) if nk != k else uci(r, nr))
    theirs = choices[i]
    label = rule_of[i]
    if quick:
        key = None if mine == theirs else 'moves during a Quick task'
        if key is None:
            continue
    elif rule != label:
        key = f'rule {rule} vs {label}'
    elif mine != theirs:
        key = f'moves under {rule}'
    else:
        continue
    bad[key] += 1
    examples.setdefault(key, (fen, rule, sorted(mine), label, sorted(theirs)))
print(f"states differing: {sum(bad.values())}")
for key, n in bad.most_common():
    fen, rule, mine, label, theirs = examples[key]
    print(f"   {key}: {n}")
    print(f"      e.g. {fen}")
    print(f"           document {rule} {mine}")
    print(f"           code     {label} {theirs}")

# ------------------------------------------------------------ structural probes
print()
print(f"states with no instructed move: {sum(1 for i in nodes if not choices[i])}")
spread = defaultdict(Counter)
for i in nodes:
    spread[rule_of[i]][len(choices[i])] += 1
print("choices per rule:")
for r in sorted(spread, key=lambda x: (x is None, x)):
    print(f"   {r}: {dict(sorted(spread[r].items()))}")

# phase two with the pieces only diagonally adjacent: B4 has no direction
diag = Counter()
for i, (k, r, b, quick, shrink, fen) in nodes.items():
    if quick or shrink is not None or not adj(k, r):
        continue
    if cage_size(k, r, b) is not None:
        continue
    if xy(k)[0] != xy(r)[0] and xy(k)[1] != xy(r)[1]:
        diag[rule_of[i]] += 1
print(f"phase-two states with the pieces diagonally adjacent (B4 undefined): {dict(diag)}")

# FR2/FF2 with our king already on the final king target
on_target = Counter()
for i, (k, r, b, quick, shrink, fen) in nodes.items():
    if quick or shrink is not None or not adj(k, r):
        continue
    size = cage_size(k, r, b)
    if size is None:
        continue
    width, height = cage_shape(r, b)
    if width > 1 and height > 1:
        continue
    _, rook_target, king_target = targets_for(r, b, height == 1)
    if k == king_target and r != rook_target:
        on_target[rule_of[i]] += 1
print(f"phase-four states with our king already on the final king target: {dict(on_target)}")


# ------------------------------------------- how wide is "at most three moves"?
wide = Counter()
shortest_lengths = Counter()
for k, r, b in product(range(64), repeat=3):
    if not legal_wtm(k, r, b):
        continue
    kf, bf = list(frames(k)), list(frames(b))
    shape = None
    for i in range(8):
        if bf[i] == (0, 0) and kf[i] == (0, 2):
            shape = 'Q1'
            break
    if shape is None:
        for i in range(8):
            if bf[i] == (0, 0) and kf[i] in ((1, 2), (2, 2), (2, 1)):
                shape = 'Q2'
                break
            if bf[i] == (1, 0) and kf[i] in ((1, 2), (2, 2)):
                shape = 'Q3'
                break
    if shape is None:
        continue
    short = quick_moves(k, r, b)
    for left in (1, 2, 3):
        if short and forces_mate(short[0][0], short[0][1], b, left):
            shortest_lengths[left] += 1
            break
    within = [m for m in white_moves(k, r, b) if forces_mate(m[0], m[1], b, 3)]
    if len(within) > len(short):
        wide[shape] += 1
print()
print(f"Quick shapes: {sum(shortest_lengths.values())} legal positions, shortest mate by "
      f"length {dict(sorted(shortest_lengths.items()))}")
print(f'   positions where "at most three moves" permits more than the shortest: '
      f'{sum(wide.values())} {dict(wide)}')

# ----------------------------------- does C2's smallest-cage requirement decide?
before = Counter()
for i, (k, r, b, quick, shrink, fen) in nodes.items():
    if rule_of[i] != 'C2':
        continue
    cages = [(nk, nr) for nk, nr in white_moves(k, r, b)
             if nk == k and guarded(k, nr) and cage_size(k, nr, b) is not None]
    before[len(cages)] += 1
print(f"C2 states {sum(before.values())}: cage moves available before the smallest-cage "
      f"filter {dict(sorted(before.items()))}")

# ------------------------------- is a cage ever lost outside R2's manoeuvre?
lost = Counter()
for i, (k, r, b, quick, shrink, fen) in nodes.items():
    if not adj(k, r) or cage_size(k, r, b) is None:
        continue
    for c in succ_of[i]:
        k2, r2, b2 = nodes[c][0], nodes[c][1], nodes[c][2]
        if adj(k2, r2) and cage_size(k2, r2, b2) is None:
            lost[rule_of[i]] += 1
print(f"moves from a caged, connected position to a connected position with no cage: "
      f"{dict(lost)}")
