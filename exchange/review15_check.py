"""Independent checks for review15: the rewritten half-board method.

Needs no chess library. Takes the exported graph, and "optimized" when the graph
came from the optional optimization:

    ./target/release/krk_daniel --half graph > /tmp/h.tsv
    python review/review15_check.py /tmp/h.tsv
    ./target/release/krk_daniel --half-optimized graph > /tmp/ho.tsv
    python review/review15_check.py /tmp/ho.tsv optimized

Every rule is written from `docs/methods/krk-half-board-method.md` alone: the two cages,
B1-B3, S1-S3, FR1-FR6/FF1-FF6 and the optional FR0/FF0. FR0/FF0 are implemented
here **with** the requirement that the rook not be capturable, which the rule
text omits and the explanation implies; review15.md reports what happens without
it. The patched-build figures quoted there are not produced here.
"""
"""The half-board method from its document, against the implementation."""
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache

GRAPH = sys.argv[1]


def xy(s):
    return s % 8, s // 8


def sq(x, y):
    return x + 8 * y


def adj(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return max(abs(ax - bx), abs(ay - by)) == 1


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
            d = sq(x, y)
            if d == r or d == b or adj(d, b):
                continue
            out.append((d, r))
    rx, ry = xy(r)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, y = rx + dx, ry + dy
        while 0 <= x < 8 and 0 <= y < 8:
            d = sq(x, y)
            if d == k or d == b:
                break
            out.append((k, d))
            x += dx
            y += dy
    return tuple(out)


def rook_safe(nr, b, k):
    """Not capturable: either Black does not attack it, or our king guards it."""
    return not adj(nr, b) or adj(nr, k)


# ------------------------------------------------------------------- the cages
def rank_cage(k, r, b):
    kr, rr, br = xy(k)[1], xy(r)[1], xy(b)[1]
    if kr == rr or br == rr or (kr < rr) == (br < rr):
        return None
    return (7 - rr) if br > rr else rr


def file_cage(k, r, b):
    kf, rf, bf = xy(k)[0], xy(r)[0], xy(b)[0]
    if kf == rf or bf == rf or (kf < rf) == (bf < rf):
        return None
    return (7 - rf) if bf > rf else rf


def cage(k, r, b, axis):
    return rank_cage(k, r, b) if axis == 'Rank' else file_cage(k, r, b)


def is_corner(s):
    return s % 8 in (0, 7) and s // 8 in (0, 7)


def empty_edge(s, k, b):
    """One of the four outer lines, with neither king standing on it."""
    x, y = xy(s)
    return ((x == 0 and xy(k)[0] != 0 and xy(b)[0] != 0)
            or (x == 7 and xy(k)[0] != 7 and xy(b)[0] != 7)
            or (y == 0 and xy(k)[1] != 0 and xy(b)[1] != 0)
            or (y == 7 and xy(k)[1] != 7 and xy(b)[1] != 7))



# ----------------------------------------------------------------- B1 B2 B3
def phase_one(k, r, b):
    rook_moves = [(nk, nr) for nk, nr in white_moves(k, r, b) if nk == k]
    makers = [m for m in rook_moves
              if rook_safe(m[1], b, k)
              and (rank_cage(k, m[1], b) is not None or file_cage(k, m[1], b) is not None)]
    if makers:
        out = []
        for fn in (rank_cage, file_cage):
            depths = [fn(k, m[1], b) for m in makers if fn(k, m[1], b) is not None]
            if not depths:
                continue
            best = min(depths)
            out += [('B1', m) for m in makers if fn(k, m[1], b) == best]
        return [e for i, e in enumerate(out) if e not in out[:i]]
    if not (empty_edge(r, k, b) or is_corner(r)):
        return [('B2', m) for m in rook_moves if empty_edge(m[1], k, b) and not adj(m[1], b)]
    return [('B3', m) for m in rook_moves if is_corner(m[1]) and not adj(m[1], b)]


def switch(k, r, b, axis):
    """FR0/FF0, with the safety requirement the explanation implies."""
    other = 'File' if axis == 'Rank' else 'Rank'
    depth = cage(k, r, b, axis)
    rook_moves = [(nk, nr) for nk, nr in white_moves(k, r, b) if nk == k]
    same = [m for m in rook_moves if not adj(m[1], b)
            and cage(k, m[1], b, axis) is not None and cage(k, m[1], b, axis) < depth]
    best_same = min((cage(k, m[1], b, axis) for m in same), default=depth)
    current = cage(k, r, b, other)
    cands = [m for m in rook_moves
             if rook_safe(m[1], b, k)
             and cage(k, m[1], b, other) is not None
             and cage(k, m[1], b, other) < best_same
             and (current is None or cage(k, m[1], b, other) < current)]
    if not cands:
        return []
    best = min(cage(k, m[1], b, other) for m in cands)
    tag = 'FR0' if axis == 'Rank' else 'FF0'
    return [(tag, m, other) for m in cands if cage(k, m[1], b, other) == best]


def play_axis(k, r, b, axis, optimized):
    if optimized:
        s = switch(k, r, b, axis)
        if s:
            return s
    depth = cage(k, r, b, axis)
    rook_moves = [(nk, nr) for nk, nr in white_moves(k, r, b) if nk == k]
    same = [m for m in rook_moves if not adj(m[1], b)
            and cage(k, m[1], b, axis) is not None and cage(k, m[1], b, axis) < depth]
    if same:
        best = min(cage(k, m[1], b, axis) for m in same)
        tag = 'FR1' if axis == 'Rank' else 'FF1'
        return [(tag, m, axis) for m in same if cage(k, m[1], b, axis) == best]
    return follow(k, r, b, axis)


def follow(k, r, b, axis):
    rank = axis == 'Rank'
    kx, ky = xy(k); rx, ry = xy(r); bx, by = xy(b)
    if rank:
        ka, kc, ra, rc, ba, bc = kx, ky, rx, ry, bx, by
    else:
        ka, kc, ra, rc, ba, bc = ky, kx, ry, rx, by, bx
    toward = 1 if bc > rc else -1
    far_end = 7 if ba <= 3 else 0
    tag = 'FR' if rank else 'FF'
    real = (lambda a, c: sq(a, c)) if rank else (lambda a, c: sq(c, a))
    along = [(nk, nr) for nk, nr in white_moves(k, r, b)
             if nk == k and (xy(nr)[1] if rank else xy(nr)[0]) == rc]
    axis_of = lambda nr: (xy(nr)[0] if rank else xy(nr)[1])
    advance = real(ra, rc + toward)
    adv_ok = (0 <= rc + toward < 8 and (rc + toward - bc) * toward < 0
              and advance != k and advance != b)
    if adv_ok and adj(advance, b):
        return [(tag + '2', m, axis) for m in along if axis_of(m[1]) == far_end]
    if adj(r, b):
        return [(tag + '3', m, axis) for m in along if axis_of(m[1]) == far_end]
    if ka == ba and (bc - kc) * toward == 2 and (rc - kc) * toward > 0 and (bc - rc) * toward > 0:
        movement = (k, real(ra, bc))
        return [(tag + '4', m, axis) for m in white_moves(k, r, b) if m == movement]
    target = real(ba + (1 if ba <= 3 else -1), rc - toward)
    if k != target:
        tx, ty = xy(target)
        step = sq(kx + (1 if tx > kx else -1 if tx < kx else 0),
                  ky + (1 if ty > ky else -1 if ty < ky else 0))
        movement = (step, r)
        return [(tag + '5', m, axis) for m in white_moves(k, r, b) if m == movement]
    edge = far_end
    want = (1 if edge == 0 else 6) if ra == edge else edge
    return [(tag + '6', m, axis) for m in along if axis_of(m[1]) == want]


def instructed(k, r, b, held, quick, optimized):
    if quick is not None:
        return None
    if rank_cage(k, r, b) is None and file_cage(k, r, b) is None:
        return [(rule, m, None) for rule, m in phase_one(k, r, b)]
    axes = [held] if held else [a for a in ('Rank', 'File') if cage(k, r, b, a) is not None]
    out = []
    for axis in axes:
        for e in play_axis(k, r, b, axis, optimized):
            if e not in out:
                out.append(e)
    return out


# ------------------------------------------------------------------- the graph
import re as _re
def parse(fen):
    p = {}
    for rank, line in enumerate(fen.split()[0].split('/')):
        file = 0
        for ch in line:
            if ch.isdigit(): file += int(ch)
            else: p[ch] = sq(file, 7 - rank); file += 1
    return p['K'], p['R'], p['k']

OPT = len(sys.argv) > 2 and sys.argv[2] == 'optimized'
nodes, edges = {}, defaultdict(set)
with open(GRAPH) as fh:
    for row in fh:
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node':
            i = int(f[1])
            axis = _re.search(r'axis: Some\((\w+)\)', f[6])
            quick = _re.search(r'quick: Some', f[6])
            nodes[i] = (*parse(f[5]), axis.group(1) if axis else None,
                        True if quick else None, f[5])
        elif f[0] == 'edge':
            edges[int(f[1])].add((f[6].split()[0], f[3]))

def uci(a, b_):
    return 'abcdefgh'[a % 8] + str(a // 8 + 1) + 'abcdefgh'[b_ % 8] + str(b_ // 8 + 1)

print(f"graph: {len(nodes)} states, {sum(len(e) for e in edges.values())} rule-and-move pairs"
      f"  ({'optimized' if OPT else 'base'})")
bad = Counter(); examples = {}; skipped = 0
for i, (k, r, b, held, quick, fen) in nodes.items():
    if quick:
        skipped += 1
        continue
    mine_entries = instructed(k, r, b, held, quick, OPT)
    mine = {(rule, uci(k, m[0]) if m[0] != k else uci(r, m[1])) for rule, m, _a in mine_entries}
    theirs = edges[i]
    if mine != theirs:
        key = tuple(sorted({x for x, _ in theirs})) or ('none',)
        bad[key] += 1
        examples.setdefault(key, (fen, held, sorted(mine), sorted(theirs)))
print(f"states compared: {len(nodes) - skipped} (corner sequences skipped: {skipped})")
print(f"states differing: {sum(bad.values())}")
for key, n in bad.most_common(5):
    fen, held, mine, theirs = examples[key]
    print(f"   code {key}: {n}")
    print(f"      e.g. {fen}  axis {held}")
    print(f"           document {mine}")
    print(f"           code     {theirs}")


# ------------------------------------------------- the two corner sequences
roots_quick = []
succ = defaultdict(list)
with open(GRAPH) as fh:
    for row in fh:
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node' and f[2] == '1' and 'quick: Some' in f[6]:
            roots_quick.append(int(f[1]))
        elif f[0] == 'edge':
            succ[int(f[1])].append((f[3], f[4], f[5], f[6].split()[0]))
lengths = Counter(); replies = Counter(); by_rule = Counter(); problems = 0
for root in roots_quick:
    node, plies = root, 0
    while True:
        rows = succ[node]
        by_rule[rows[0][3]] += 1
        whites = {e[0] for e in rows}
        if len(whites) != 1:
            problems += 1
            break
        plies += 1
        answers = {e[1] for e in rows if e[1] != '-'}
        if not answers:
            lengths[plies] += 1
            break
        replies[len(answers)] += 1
        if len(answers) != 1:
            problems += 1
            break
        child = [e[2] for e in rows if e[2] != '-']
        if not child:
            problems += 1
            break
        node = int(child[0])
print()
print(f"corner-sequence starts: {len(roots_quick)}, by rule {dict(by_rule)}")
print(f"   White moves to mate {dict(lengths)}, Black replies per turn {dict(replies)}, "
      f"problems {problems}")

# ------------------------------------- does any FR0/FF0 move leave the rook loose?
loose = 0
for i, (k, r, b, held, quick, fen) in nodes.items():
    if quick or held is None:
        continue
    for rule, move in edges[i]:
        if rule not in ('FR0', 'FF0'):
            continue
        dest = 'abcdefgh'.index(move[2]) + 8 * (int(move[3]) - 1)
        if adj(dest, b) and not adj(dest, k):
            loose += 1
print(f"FR0/FF0 moves the implementation permits that leave the rook capturable: {loose}")

# ------------------------------- what the rule text alone would additionally permit
unsafe = 0
sample = None
for i, (k, r, b, held, quick, fen) in nodes.items():
    if quick or held is None:
        continue
    with_safety = {m for _rule, m, _a in switch(k, r, b, held)}
    other = 'File' if held == 'Rank' else 'Rank'
    depth = cage(k, r, b, held)
    if depth is None:
        continue
    rook_moves = [(nk, nr) for nk, nr in white_moves(k, r, b) if nk == k]
    same = [m for m in rook_moves if not adj(m[1], b)
            and cage(k, m[1], b, held) is not None and cage(k, m[1], b, held) < depth]
    best_same = min((cage(k, m[1], b, held) for m in same), default=depth)
    current = cage(k, r, b, other)
    worded = [m for m in rook_moves
              if cage(k, m[1], b, other) is not None
              and cage(k, m[1], b, other) < best_same
              and (current is None or cage(k, m[1], b, other) < current)]
    if not worded:
        continue
    best = min(cage(k, m[1], b, other) for m in worded)
    worded = {m for m in worded if cage(k, m[1], b, other) == best}
    extra_moves = worded - with_safety
    if extra_moves:
        unsafe += 1
        if sample is None:
            m = sorted(extra_moves)[0]
            sample = (fen, held, m, adj(m[1], b), adj(m[1], k))
print(f"states where FR0/FF0 as worded names a move the implementation rejects: {unsafe}")
if sample:
    fen, held, m, touches, guarded = sample
    name = lambda s: 'abcdefgh'[s % 8] + str(s // 8 + 1)
    print(f"   e.g. {fen} ({held} play): rook to {name(m[1])}; "
          f"next to the black king {touches}, guarded by our king {guarded}")
