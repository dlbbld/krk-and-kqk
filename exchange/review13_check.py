"""Independent checks for review13: the revised quarter-board method.

Needs no chess library. It does need the exported graph, which the caller passes
as the single argument:

    ./target/release/krk_daniel --quarter graph > /tmp/q.tsv
    python review/review13_check.py /tmp/q.tsv

Every rule is written from `docs/krk-quarter-board-method.md` alone — the cage
with its guarded rook, the mating task's whole-task budget, R1's non-crossing
minimum, R2 restoration, R3/R4/R5 and the final-cage rules — and is then
compared with the implementation over the whole reachable domain. The two
patched-build figures quoted in review13.md are not produced here and say so.
"""
import re
import sys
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


def square(x, y):
    return x + 8 * y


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
            d = square(x, y)
            if d == r or d == b or adj(d, b):
                continue
            out.append((d, r))
    rx, ry = xy(r)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, y = rx + dx, ry + dy
        while 0 <= x < 8 and 0 <= y < 8:
            d = square(x, y)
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
            d = square(x, y)
            if d == k or adj(d, k):
                continue
            if d == r:
                out.append((d, True))
                continue
            if rook_hits(r, d, k):
                continue
            out.append((d, False))
    return tuple(out)


# ------------------------------------------------------------------- the words
def rect(r, b):
    rx, ry = xy(r)
    bx, by = xy(b)
    if rx == bx or ry == by:
        return None
    return ((0, rx) if bx < rx else (rx, 7)), ((0, ry) if by < ry else (ry, 7))


def inside(s, box):
    x, y = xy(s)
    return box[0][0] <= x <= box[0][1] and box[1][0] <= y <= box[1][1]


@lru_cache(None)
def cage_size(k, r, b):
    """A cage: Black inside, our king outside, and the rook guarded."""
    box = rect(r, b)
    if box is None or inside(k, box) or not adj(k, r):
        return None
    (l, rr), (bo, t) = box
    return (rr - l + 1) * (t - bo + 1)


def cage_shape(r, b):
    rx, ry = xy(r)
    bx, by = xy(b)
    return (rx if bx < rx else 7 - rx), (ry if by < ry else 7 - ry)


def shrink_targets(r, b):
    rx, ry = xy(r)
    bx, by = xy(b)
    sy = 1 if by > ry else -1
    sx = 1 if bx > rx else -1
    return [square(rx, ry + sy), square(rx + sx, ry)]


def frames(s):
    x, y = xy(s)
    for fx in (0, 1):
        for fy in (0, 1):
            for swap in (0, 1):
                a, c = (7 - x if fx else x), (7 - y if fy else y)
                yield (c, a) if swap else (a, c)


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


def q1_shape(k, r, b):
    if not legal_wtm(k, r, b):
        return False
    kf, bf = list(frames(k)), list(frames(b))
    return any(bf[i] == (0, 0) and kf[i] == (0, 2) for i in range(8))


# -------------------------------------------------------------- the mating task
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


def task_moves(k, r, b, left):
    """Every first move of a forced mate within the task's remaining moves."""
    if left <= 0:
        return []
    return [m for m in white_moves(k, r, b) if forces_mate(m[0], m[1], b, left)]


# ------------------------------------------------------------------- the phases
def smallest(moves, b):
    best = min(cage_size(nk, nr, b) for nk, nr in moves)
    return [m for m in moves if cage_size(m[0], m[1], b) == best]


def phase_one(k, r, b):
    if q1_shape(k, r, b):
        return 'C1', task_moves(k, r, b, 3)
    cages = [(nk, nr) for nk, nr in white_moves(k, r, b)
             if nk == k and cage_size(k, nr, b) is not None]
    if cages:
        return 'C2', cages
    guarded = [(nk, nr) for nk, nr in white_moves(k, r, b) if nk == k and adj(k, nr)]
    if guarded:
        return 'C3', guarded
    prep = []
    for nk, via in white_moves(k, r, b):
        if nk != k or adj(via, b):
            continue
        for nk2, target in white_moves(k, via, b):
            if nk2 != k or not adj(k, target):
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
        return 'B1', task_moves(k, r, b, 3)
    rook_cages = [(nk, nr) for nk, nr in white_moves(k, r, b)
                  if nk == k and cage_size(k, nr, b) is not None]
    if rook_cages:
        return 'B2', rook_cages
    king_cages = [(nk, nr) for nk, nr in white_moves(k, r, b)
                  if nr == r and nk != k and cage_size(nk, r, b) is not None]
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
    rx, ry = xy(r)
    bx, by = xy(b)
    shrinks = [(nk, nr) for nk, nr in white_moves(k, r, b)
               if nk == k and (cage_size(k, nr, b) or 99) < size
               and (rx - bx) * (xy(nr)[0] - bx) > 0
               and (ry - by) * (xy(nr)[1] - by) > 0]
    if shrinks:
        return 'R1', smallest(shrinks, b)
    targets = shrink_targets(r, b)
    arrival = [(t, r) for t in targets if (t, r) in white_moves(k, r, b)]
    if arrival:
        return 'R3', arrival
    guarded = [(nk, nr) for nk, nr in white_moves(k, r, b)
               if nk != k and nr == r and adj(nk, r)]
    blocked = [t for t in targets if kdist(k, t) == 1 and adj(t, b)]
    if blocked:
        return 'R4', [m for m in guarded
                      if any(kdist(m[0], t) == 1 for t in blocked)]
    near = min(kdist(k, t) for t in targets)
    moves = []
    for t in targets:
        if kdist(k, t) == near:
            moves += [m for m in guarded if kdist(m[0], t) == near - 1]
    return 'R5', moves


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
    _corner, rook_target, king_target = targets_for(r, b, rank_cage)
    rx, ry = xy(r)
    bx, by = xy(b)
    direction = 1 if (bx > rx if rank_cage else by > ry) else -1
    shrinks = []
    if r != rook_target:
        for nk, nr in white_moves(k, r, b):
            if nk != k:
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
    if k == king_target or not cands:
        return rule, []
    best = min(kdist(nk, king_target) for nk, _ in cands)
    return rule, [m for m in cands if kdist(m[0], king_target) == best]


def finish(k, r, b):
    kf, rf, bf = list(frames(k)), list(frames(r)), list(frames(b))
    for i in range(8):
        if kf[i] != (1, 2):
            continue
        cont = rf[i] == (2, 2) and bf[i] == (0, 0)
        ready = rf[i] == (2, 1) and bf[i] in ((0, 0), (1, 0))
        if not (cont or ready):
            continue
        rank = xy(unframe(i, square(0, 0)))[1] == xy(unframe(i, square(1, 0)))[1]
        for nk, nr in white_moves(k, r, b):
            if nk != k:
                continue
            nrf = list(frames(nr))[i]
            if bf[i] == (0, 0) and nrf == (2, 0):
                return ('MR1' if rank else 'MF1'), [(nk, nr)]
            if bf[i] == (1, 0) and nrf == (2, 2):
                return ('MR2' if rank else 'MF2'), [(nk, nr)]
    return None


def instructed(k, r, b, quick, remaining, restore):
    if quick:
        return None, task_moves(k, r, b, remaining)
    if restore:
        return 'R2', [(nk, nr) for nk, nr in white_moves(k, r, b)
                      if nk == k and cage_size(k, nr, b) is not None]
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
def parse(fen):
    p = {}
    for rank, line in enumerate(fen.split()[0].split('/')):
        file = 0
        for ch in line:
            if ch.isdigit():
                file += int(ch)
            else:
                p[ch] = square(file, 7 - rank)
                file += 1
    return p['K'], p['R'], p['k']


nodes, rules, choices = {}, defaultdict(set), defaultdict(set)
succ_of = defaultdict(list)
with open(GRAPH) as fh:
    for row in fh:
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node':
            i = int(f[1])
            k, r, b = parse(f[5])
            quick = 'quick_task: true' in f[6]
            rem = int(re.search(r'quick_remaining: (\d+)', f[6]).group(1))
            restore = 'restore_cage: true' in f[6]
            nodes[i] = (k, r, b, quick, rem, restore, f[5])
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
for i, (k, r, b, quick, rem, restore, fen) in nodes.items():
    rule, moves = instructed(k, r, b, quick, rem, restore)
    mine = {uci(k, nk) if nk != k else uci(r, nr) for nk, nr in moves}
    theirs = choices[i]
    label = rule_of[i]
    if quick:
        if mine == theirs:
            continue
        key = 'moves during the mating task'
    elif rule != label:
        key = f'rule {rule} vs {label}'
    elif mine != theirs:
        key = f'moves under {rule}'
    else:
        continue
    bad[key] += 1
    examples.setdefault(key, (fen, rule, sorted(mine), label, sorted(theirs), rem))
print(f"states differing: {sum(bad.values())}")
for key, n in bad.most_common():
    fen, rule, mine, label, theirs, rem = examples[key]
    print(f"   {key}: {n}")
    print(f"      e.g. {fen} (remaining {rem})")
    print(f"           document {rule} {mine}")
    print(f"           code     {label} {theirs}")

print()
print(f"states with no instructed move: {sum(1 for i in nodes if not choices[i])}")
spread = defaultdict(Counter)
for i in nodes:
    spread[rule_of[i]][len(choices[i])] += 1
print("choices per rule:")
for rule in sorted(spread, key=lambda x: (x is None, x)):
    print(f"   {rule}: {dict(sorted(spread[rule].items()))}")

GROUP = {'Quick': 0, 'C1': 1, 'C2': 1, 'C3': 1, 'C4': 1, 'B1': 2, 'B2': 2, 'B3': 2, 'B4': 2,
         'R1': 3, 'R2': 3, 'R3': 3, 'R4': 3, 'R5': 3, 'FR1': 4, 'FR2': 4, 'FF1': 4, 'FF2': 4,
         'MR1': 5, 'MR2': 5, 'MF1': 5, 'MF2': 5}
sys.setrecursionlimit(1 << 16)
longest = {}


def run(i, g):
    if (i, g) in longest:
        return longest[(i, g)]
    longest[(i, g)] = 0
    best = 1
    for c in succ_of[i]:
        if GROUP.get(rule_of[c]) == g:
            best = max(best, 1 + run(c, g))
    longest[(i, g)] = best
    return best


print("longest run of consecutive White moves inside a phase:")
for g in range(6):
    runs = [run(i, g) for i in nodes if GROUP.get(rule_of[i]) == g]
    print(f"   phase {g}: {len(runs)} states, longest {max(runs) if runs else 0}")


# ------------------------------------------------------------- further probes
diag = Counter()
for i, (k, r, b, quick, rem, restore, fen) in nodes.items():
    if quick or restore or not adj(k, r) or cage_size(k, r, b) is not None:
        continue
    if xy(k)[0] != xy(r)[0] and xy(k)[1] != xy(r)[1]:
        diag[rule_of[i]] += 1
print(f"phase-two states with the pieces only diagonally adjacent, where B4 has no "
      f"shared line: {dict(diag)}")

on_target = Counter()
for i, (k, r, b, quick, rem, restore, fen) in nodes.items():
    if quick or restore or not adj(k, r):
        continue
    size = cage_size(k, r, b)
    if size is None:
        continue
    w, h = cage_shape(r, b)
    if w > 1 and h > 1:
        continue
    _c, rt, kt = targets_for(r, b, h == 1)
    if k == kt and r != rt:
        on_target[rule_of[i]] += 1
print(f"phase-four states with our king already on the final king target: "
      f"{dict(on_target) or 'none'}")

budget = Counter(nodes[i][4] for i in nodes if nodes[i][3])
stuck = sum(1 for i in nodes if nodes[i][3] and not choices[i])
print(f"mating-task states {sum(budget.values())}, by remaining budget "
      f"{dict(sorted(budget.items()))}; budget exhausted with no move: {stuck}")

# R5: does the king-distance comparison ever discriminate, anywhere?
spread5 = Counter()
for k, r, b in product(range(64), repeat=3):
    if not legal_wtm(k, r, b) or not adj(k, r):
        continue
    size = cage_size(k, r, b)
    if size is None:
        continue
    w, h = cage_shape(r, b)
    if w <= 1 or h <= 1:
        continue
    rule, moves = phase_three(k, r, b, size)
    if rule != 'R5':
        continue
    d = sorted(kdist(k, t) for t in shrink_targets(r, b))
    spread5[(d[0], d[1], len(moves))] += 1
print(f"R5 over every legal position matching its condition "
      f"(nearer, farther, moves): {dict(sorted(spread5.items()))}")

# R1: one axis, and the farthest move along it
axes = Counter()
farthest = Counter()
for i, (k, r, b, quick, rem, restore, fen) in nodes.items():
    if rule_of[i] != 'R1':
        continue
    size = cage_size(k, r, b)
    rx, ry = xy(r)
    bx, by = xy(b)
    cands = [nr for nk, nr in white_moves(k, r, b)
             if nk == k and cage_size(k, nr, b) is not None
             and (rx - bx) * (xy(nr)[0] - bx) > 0 and (ry - by) * (xy(nr)[1] - by) > 0
             and (cage_size(k, nr, b) or 99) < size]
    axes[len({'file' if xy(nr)[1] == ry else 'rank' for nr in cands})] += 1
    chosen = sorted(choices[i])[0]
    dest = ('abcdefgh'.index(chosen[2]), int(chosen[3]) - 1)
    best = max(cands, key=lambda nr: abs(xy(nr)[0] - rx) + abs(xy(nr)[1] - ry))
    farthest[dest == xy(best)] += 1
print(f"R1 states {sum(axes.values())}: distinct axes among the permitted shrinks "
      f"{dict(axes)}; the chosen move is the farthest along its axis {dict(farthest)}")
