"""Independent model of the KQK quarter-board method, from the text alone.

It reads docs/methods/kqk-quarter-board-method.md, including the finishing
table, and imports no repository code: the chess mechanics below were checked
against python-chess on every legal start, White move and Black reply. Gaps
in the text are recorded, never repaired; no stalemate filter is applied.

  python tools/checks/kqk_quarter_document_model.py [--binary-dir DIR]
      [--output PATH] [--variant NAME ...]

Without --variant it explores every legal start under the written method,
solves every line, and compares every state of `kqk_daniel --quarter graph`
with the model: rule, complete move set and continuation. Variants measure
reading choices and simplifications (they are not the written method):
r1-same-side, b-exit, zero-without-Z2, no-A1, no-phase-zero, no-B2, no-B3,
no-R1, no-R2, no-R4, no-L2.
Default output: target/kqk-quarter-document-model.json (ignored).
"""
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


# ---- Chess mechanics (verified against python-chess) ----------------------

FILES = "abcdefgh"


def name(s):
    return FILES[s % 8] + str(s // 8 + 1)


def sq(f, r):
    return r * 8 + f if 0 <= f < 8 and 0 <= r < 8 else None


def fr(s):
    return s % 8, s // 8


def dist(a, b):
    (af, ar), (bf, br) = fr(a), fr(b)
    return max(abs(af - bf), abs(ar - br))


def adjacent(a, b):
    return a != b and dist(a, b) == 1


DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def queen_squares(q, blockers):
    """Squares the queen reaches; a blocker square is included (attacked) and stops the ray."""
    out = []
    f, r = fr(q)
    for df, dr in DIRS:
        nf, nr = f + df, r + dr
        while 0 <= nf < 8 and 0 <= nr < 8:
            s = sq(nf, nr)
            out.append(s)
            if s in blockers:
                break
            nf, nr = nf + df, nr + dr
    return out


def queen_attacks(q, target, blockers):
    return target in queen_squares(q, blockers)


def king_steps(s):
    f, r = fr(s)
    return [sq(f + df, r + dr) for df, dr in DIRS if sq(f + df, r + dr) is not None]


def legal_wtm(k, q, b):
    if len({k, q, b}) < 3 or dist(k, b) < 2:
        return False
    return not queen_attacks(q, b, {k})


def white_moves(k, q, b):
    """Legal White moves as (king, queen) after the move."""
    out = []
    for s in king_steps(k):
        if s != q and dist(s, b) >= 2:
            out.append((s, q))
    for s in queen_squares(q, {k, b}):
        if s not in (k, b):
            out.append((k, s))
    return out


def black_replies(k, q, b):
    """Legal Black king destinations, White having just moved."""
    out = []
    for s in king_steps(b):
        if s == k or dist(s, k) < 2:
            continue
        if s == q:
            if not adjacent(q, k):
                out.append(s)
            continue
        # The black king does not block the queen's line through its old square.
        if queen_attacks(q, s, {k}):
            continue
        out.append(s)
    return out


def in_check(k, q, b):
    return queen_attacks(q, b, {k})


def stalemate(k, q, b):
    return not in_check(k, q, b) and not black_replies(k, q, b)


def mate(k, q, b):
    return in_check(k, q, b) and not black_replies(k, q, b)



CORNERS = (0, 7, 56, 63)


def parse_square(t):
    return FILES.index(t[0]) + 8 * (int(t[1]) - 1)


def finish_table(markdown):
    """corner -> {cage lock square: (support mating square, mating square)}"""
    table = {}
    for line in markdown.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and all(re.fullmatch(r"[a-h][1-8]", c) for c in cells):
            corner, lock, support, mating = map(parse_square, cells)
            table.setdefault(corner, {})[lock] = (support, mating)
    assert sorted(table) == sorted(CORNERS) and all(len(v) == 2 for v in table.values())
    return table


TABLE = None
VARIANT = set()  # reading choices and removal experiments
STATS = Counter()

# ---- The words --------------------------------------------------------------


def block(q, b):
    """The block whose opposite corners are the queen and the board corner on
    Black's side, if Black is off the queen's rank and file. Returns
    (files range, ranks range, corner, interior files, interior ranks)."""
    (qf, qr), (bf, br) = fr(q), fr(b)
    if qf == bf or qr == br:
        return None
    cf = 0 if bf < qf else 7
    cr = 0 if br < qr else 7
    files = range(min(qf, cf), max(qf, cf) + 1)
    ranks = range(min(qr, cr), max(qr, cr) + 1)
    return files, ranks, sq(cf, cr), abs(qf - cf), abs(qr - cr)


def in_block(s, blk):
    return fr(s)[0] in blk[0] and fr(s)[1] in blk[1]


def cage(k, q, b, black_to_move):
    """Cage per the definition; with Black to move an adjacent queen must be guarded."""
    blk = block(q, b)
    if blk is None or in_block(k, blk):
        return None
    if black_to_move and adjacent(q, b) and not adjacent(q, k):
        return None
    return blk


def size(blk):
    return (blk[3] + 1) * (blk[4] + 1)


def one_line(blk):
    return blk[3] == 1 or blk[4] == 1


def forbidden(q, b):
    """Two-square-interior cages listed in the words, rotated or reflected."""
    for c in CORNERS:
        cf, cr = fr(c)
        dx, dy = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
        if q == sq(cf + 2 * dx, cr + dy) and b in (c, sq(cf + dx, cr)):
            return True
        if q == sq(cf + dx, cr + 2 * dy) and b in (c, sq(cf, cr + dy)):
            return True
    return False


def shrink_targets(q, b, blk):
    (qf, qr), (bf, br) = fr(q), fr(b)
    out = []
    if blk[3] > 1:
        out.append(sq(qf + (1 if bf > qf else -1), qr))
    if blk[4] > 1:
        out.append(sq(qf, qr + (1 if br > qr else -1)))
    return out


def target_distance(k, q, blk, target):
    """Shortest king route; intermediate squares outside the cage (walls count
    as inside); queen square forbidden; the target only as the endpoint."""
    if adjacent(k, target):
        return 1
    seen, frontier, d = {k}, [k], 0
    while frontier:
        d += 1
        nxt = []
        for s in frontier:
            for t in king_steps(s):
                if t == target:
                    return d
                if t in seen or t == q or in_block(t, blk):
                    continue
                seen.add(t)
                nxt.append(t)
        frontier = nxt
    return None


def finish_squares(q, b, blk):
    """Corner, cage lock square, support mating square, mating square for a
    one-line cage (the lock square is on the queen's line next to the edge)."""
    corner = blk[2]
    cf, cr = fr(corner)
    dx, dy = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
    if blk[4] == 1:      # one interior rank: lock on the queen's rank
        lock = sq(cf + 3 * dx, cr + dy)
    else:                # one interior file
        lock = sq(cf + dx, cr + 3 * dy)
    support, mating = TABLE[corner][lock]
    return corner, lock, support, mating


def final_cage(k, q, b):
    """The queen and edges confine Black to two neighbouring edge squares, one a
    corner; our king outside the inclusive rectangle; queen unattacked or
    guarded; interior larger than two."""
    blk = block(q, b)
    if blk is None or in_block(k, blk):
        return False
    if adjacent(q, b) and not adjacent(q, k):
        return False
    if blk[3] * blk[4] <= 2:
        return False
    free = [s for s in range(64) if in_block(s, blk) and fr(s)[0] != fr(q)[0]
            and fr(s)[1] != fr(q)[1] and not queen_attacks(q, s, {k})]
    if len(free) != 2 or b not in free or not adjacent(free[0], free[1]):
        return False
    edge = lambda s: fr(s)[0] in (0, 7) or fr(s)[1] in (0, 7)
    return any(s in CORNERS for s in free) and all(edge(s) for s in free)


def knight(a, b):
    return {abs(fr(a)[0] - fr(b)[0]), abs(fr(a)[1] - fr(b)[1])} == {1, 2}


def opposition(k, b):
    (kf, kr), (bf, br) = fr(k), fr(b)
    return (kf == bf and abs(kr - br) == 2) or (kr == br and abs(kf - bf) == 2)


def edge_line_empty(line, k, b):
    kind, idx = line
    return all((fr(s)[1] if kind == "r" else fr(s)[0]) != idx for s in (k, b))


def edge_lines(s):
    f, r = fr(s)
    return [l for l, ok in ((("r", 0), r == 0), (("r", 7), r == 7), (("f", 0), f == 0), (("f", 7), f == 7)) if ok]


def same_side(q, nq, b):
    """Not crossing Black's rank or file: the queen stays on the same side of both."""
    (qf, qr), (nf, nr), (bf, br) = fr(q), fr(nq), fr(b)
    return (qf - bf) * (nf - bf) > 0 and (qr - br) * (nr - br) > 0


# ---- Phases ------------------------------------------------------------------


def queen_moves(k, legal):
    return [m for m in legal if m[0] == k]


def entry(phase, k, q, b):
    blk = cage(k, q, b, False)
    if phase == 0:
        if "zero-opposition-only" in VARIANT:
            return b in CORNERS and opposition(k, b)
        if "zero-without-Z2" in VARIANT:
            if b not in CORNERS:
                return False
            cf, cr = fr(b)
            dx, dy = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
            if q == sq(cf + 2 * dx, cr + dy):
                blocked = {sq(cf + 3 * dx, cr + dy), sq(cf + 3 * dx, cr)}
            elif q == sq(cf + dx, cr + 2 * dy):
                blocked = {sq(cf + dx, cr + 3 * dy), sq(cf, cr + 3 * dy)}
            else:
                blocked = set()
            return opposition(k, b) or k in blocked
        return b in CORNERS and (opposition(k, b) or knight(q, b))
    if phase == 1:
        return blk is None
    if phase == 2:
        return blk is not None and bool(phase_two_candidates(k, q, b, blk))
    if phase == 3:
        return blk is not None and not one_line(blk)
    if phase == 4:
        return blk is not None and one_line(blk) and not final_cage(k, q, b)
    if phase == 5:
        return final_cage(k, q, b)


def proceed(start, k, q, b, gaps):
    for p in range(start, 6):
        if p == 2 and "no-A1" in VARIANT:
            continue
        if entry(p, k, q, b):
            return p
    gaps.append(f"no phase from {start} applies")
    return None


def phase_two_candidates(k, q, b, blk):
    out = []
    for m in queen_moves(k, white_moves(k, q, b)):
        nq = m[1]
        nb = cage(k, nq, b, True)
        if nb and same_side(q, nq, b) and size(nb) < size(blk) and not forbidden(nq, b):
            out.append((m, size(nb)))
    return out


def rules_for(memory, k, q, b, gaps):
    """(rule, moves, next memory) for the rule that supplies a move."""
    legal = white_moves(k, q, b)
    kind = memory[0]
    if kind == "proceed":
        start = memory[1]
        if "no-phase-zero" in VARIANT and start == 0:
            start = 1
        if "no-A1" in VARIANT and start == 2:
            start = 3
        p = proceed(start, k, q, b, gaps)
        if p is None:
            return None, [], None
        memory = {0: ("Z", b), 1: ("B",), 2: ("A",), 3: ("R",), 4: ("L",), 5: ("M",)}[p]
        kind = memory[0]
    if kind == "R1c":  # after R1: phase five if final cage, otherwise phase four
        memory = ("M",) if final_cage(k, q, b) else ("proceed", 4)
        return rules_for(memory, k, q, b, gaps)
    if kind == "B2c":
        memory = ("proceed", 2) if cage(k, q, b, False) else ("B",)
        return rules_for(memory, k, q, b, gaps)
    if kind == "Z":
        return zero(memory[1], k, q, b, legal, gaps)
    if kind == "Z4":
        corner = memory[1]
        cf, cr = fr(corner)
        dx, dy = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
        lock_r, lock_f = sq(cf + 3 * dx, cr + dy), sq(cf + dx, cr + 3 * dy)
        nb_r, nb_f = sq(cf + 3 * dx, cr), sq(cf, cr + 3 * dy)  # edge neighbours
        if k in (lock_r, nb_r):
            dest = lock_f
        elif k in (lock_f, nb_f):
            dest = lock_r
        else:
            gaps.append("Z4: our king on neither blocked square")
            return "Z4", [], None
        if (k, dest) not in legal:
            gaps.append("Z4: move illegal")
            return "Z4", [], None
        return "Z4", [(k, dest)], ("proceed", 5)
    if kind == "B":
        if cage(k, q, b, False):
            STATS["B1 continuation with a cage already present"] += 1
            if "b-exit" in VARIANT:
                return rules_for(("proceed", 2), k, q, b, gaps)
        return one(k, q, b, legal)
    if kind == "A":
        blk = cage(k, q, b, False)
        cands = phase_two_candidates(k, q, b, blk) if blk else []
        if not cands:
            gaps.append("A1 without candidate")
            return "A1", [], None
        best = min(s for _, s in cands)
        return "A1", [m for m, s in cands if s == best], ("proceed", 3)
    if kind == "R":
        return three(k, q, b, legal, gaps)
    if kind == "L":
        return four(k, q, b, legal, gaps)
    if kind == "M":
        return five(k, q, b, legal, gaps)
    raise ValueError(memory)


def zero(corner, k, q, b, legal, gaps):
    if opposition(k, b):
        mates = [m for m in legal if mate(m[0], m[1], b)]
        if mates:
            return "Z1", mates, ("end",)
    cf, cr = fr(corner)
    dx, dy = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
    k_r, k_f = sq(cf + 2 * dx, cr + dy), sq(cf + dx, cr + 2 * dy)  # knight squares
    if q == k_r:
        lock, nbr = sq(cf + 3 * dx, cr + dy), sq(cf + 3 * dx, cr)
    elif q == k_f:
        lock, nbr = sq(cf + dx, cr + 3 * dy), sq(cf, cr + 3 * dy)
    else:
        gaps.append("Z2/Z3: queen not at knight distance; no cage lock square")
        return "Z2", [], None
    if k not in (lock, nbr):
        if (k, lock) not in legal:
            gaps.append("Z2: shift illegal")
            return "Z2", [], None
        return "Z2", [(k, lock)], ("proceed", 5)
    # Z3: one square perpendicular to Z2's direction, away from the nearer edge
    (qf, qr), (lf, lr) = fr(q), fr(lock)
    if lf != qf:
        dest = sq(qf, qr + (1 if qr < 7 - qr else -1))
    else:
        dest = sq(qf + (1 if qf < 7 - qf else -1), qr)
    if (k, dest) not in legal:
        gaps.append("Z3: move illegal")
        return "Z3", [], None
    return "Z3", [(k, dest)], ("Z4", corner)


def one(k, q, b, legal):
    qm = queen_moves(k, legal)
    b1 = [m for m in qm if cage(k, m[1], b, True) and not forbidden(m[1], b)]
    if b1:
        return "B1", b1, ("proceed", 2)
    on_empty = any(edge_line_empty(l, k, b) for l in edge_lines(q))
    if not on_empty and "no-B2" not in VARIANT:
        b2 = [m for m in qm if not adjacent(m[1], b) and any(edge_line_empty(l, k, b) for l in edge_lines(m[1]))]
        if b2:
            return "B2", b2, ("B2c",)
    if "no-B3" in VARIANT:
        b2 = [m for m in qm if not adjacent(m[1], b) and any(edge_line_empty(l, k, b) for l in edge_lines(m[1]))]
        return "B2", b2, ("B",)
    b3 = [m for m in qm if m[1] in CORNERS and not adjacent(m[1], b)]
    return "B4" if q in CORNERS else "B3", b3, ("B",)


def three(k, q, b, legal, gaps):
    blk = cage(k, q, b, False)
    if blk is None:
        gaps.append("phase three without a cage")
        return "R?", [], None
    qm = queen_moves(k, legal)
    r1 = []
    for m in qm:
        nb = cage(k, m[1], b, True)
        if dist(q, m[1]) == 1 and nb and one_line(nb) and not forbidden(m[1], b):
            if "r1-same-side" in VARIANT and not same_side(q, m[1], b):
                continue
            r1.append((m, size(nb)))
    if r1 and "no-R1" not in VARIANT:
        best = min(s for _, s in r1)
        return "R1", [m for m, s in r1 if s == best], ("R1c",)
    (qf, qr), (bf, br) = fr(q), fr(b)
    r2 = []
    for dest in (sq(qf + (1 if bf > qf else -1), qr), sq(qf, qr + (1 if br > qr else -1))):
        if dest is None or (k, dest) not in legal or not same_side(q, dest, b):
            continue
        if cage(k, dest, b, True) and not forbidden(dest, b):
            r2.append((k, dest))
    if r2 and "no-R2" not in VARIANT:
        return "R2", r2, ("R",)
    targets = shrink_targets(q, b, blk)
    if not targets:
        gaps.append("R3/R4: no queen shrink target")
        return "R3", [], None
    dists = {t: target_distance(k, q, blk, t) for t in targets}
    known = [d for d in dists.values() if d is not None]
    if not known:
        gaps.append("R3: no king route to a shrink target")
        return "R3", [], None
    nearest = min(known)
    kings = [m for m in legal if m[1] == q and not in_block(m[0], blk)]
    if nearest > 1 or "no-R4" in VARIANT:
        r3 = [m for m in kings if min((d for d in (target_distance(m[0], q, blk, t) for t in targets) if d is not None), default=99) < nearest]
        if not r3:
            gaps.append("R3: no reducing king move")
        return "R3", r3, ("R",)
    guarded = [t for t, d in dists.items() if d == 1]
    if len(guarded) > 1:
        gaps.append("R4: our king guards both shrink targets")  # 'the same' target is ambiguous
    r4 = [m for m in kings if any(adjacent(m[0], t) for t in guarded)]
    if not r4:
        gaps.append("R4: no move keeps guarding the same target")
    return "R4", r4, ("R",)


def four(k, q, b, legal, gaps):
    blk = cage(k, q, b, False)
    if blk is None or not one_line(blk):
        gaps.append("phase four without a one-line cage")
        return "L?", [], None
    corner, lock, support, mating = finish_squares(q, b, blk)
    (bf, br) = fr(b)

    def not_past(nq):
        # "without going past Black's rank or file": landing on it is not past
        (qf, qr), (nf, nr) = fr(q), fr(nq)
        return (qf - bf) * (nf - bf) >= 0 and (qr - br) * (nr - br) >= 0
    safe = lambda s: not adjacent(s, b) or adjacent(s, k)
    if ((k, lock) in legal and safe(lock) and not_past(lock)
            and fr(lock)[0] != bf and fr(lock)[1] != br):
        return "L1", [(k, lock)], ("proceed", 5)
    here = dist(q, lock)
    l2 = []
    for m in queen_moves(k, legal):
        nq = m[1]
        if fr(nq)[0] != fr(q)[0] and fr(nq)[1] != fr(q)[1]:
            continue
        nb = cage(k, nq, b, True)
        if safe(nq) and dist(nq, lock) < here and not_past(nq) and nb and one_line(nb) and not forbidden(nq, b):
            l2.append((m, dist(nq, lock)))
    if l2 and "no-L2" not in VARIANT:
        best = min(d for _, d in l2)
        return "L2", [m for m, d in l2 if d == best], ("L",)
    kings = [m for m in legal if m[1] == q and not in_block(m[0], blk)]
    if k == support:
        l3 = [m for m in kings if dist(m[0], support) == 1]
    else:
        best = min((dist(m[0], support) for m in kings), default=None)
        l3 = [m for m in kings if dist(m[0], support) == best]
    if not l3:
        gaps.append("L3: no available square")
    return "L3", l3, ("L",)


def five(k, q, b, legal, gaps):
    blk = block(q, b)
    if blk is None:
        gaps.append("phase five without a rectangle")
        return "M?", [], None
    corner = blk[2]
    if q not in TABLE.get(corner, {}):
        gaps.append("phase five: queen not on a cage lock square")
        return "M?", [], None
    support, mating = TABLE[corner][q]
    if k == support:
        if (k, mating) not in legal:
            gaps.append("M2: mating square unreachable")
            return "M2", [], None
        return "M2", [(k, mating)], ("end",)
    kings = [m for m in legal if m[1] == q and not in_block(m[0], blk)]
    if not kings:
        gaps.append("M1: no available square")
        return "M1", [], None
    best = min(dist(m[0], support) for m in kings)
    return "M1", [m for m in kings if dist(m[0], support) == best], ("M",)


# ---- Exploration -------------------------------------------------------------


def explore():
    starts = [(k, q, b) for k in range(64) for q in range(64) for b in range(64) if legal_wtm(k, q, b)]
    index, nodes, stack = {}, [], []

    def intern(state):
        if state not in index:
            index[state] = len(nodes)
            nodes.append(state)
            stack.append(state)
        return index[state]

    roots = [intern((k, q, b, ("proceed", 0))) for k, q, b in starts]
    edges, gaps_at, problems, rule_use = {}, {}, defaultdict(list), Counter()
    while stack:
        state = stack.pop()
        k, q, b, mem = state
        gaps = []
        rule, moves, nmem = rules_for(mem, k, q, b, gaps)
        if gaps or not moves:
            gaps_at[state] = (rule, gaps or ["no move"])
        rule_use[rule] += 1
        out = []
        for nk, nq in moves:
            if mate(nk, nq, b):
                out.append((rule, (nk, nq), None, "mate"))
                continue
            if stalemate(nk, nq, b):
                problems[(rule, "stalemate")].append(state)
                out.append((rule, (nk, nq), None, "fail"))
                continue
            if nmem == ("end",):
                problems[(rule, "said mate, is not")].append(state)
                out.append((rule, (nk, nq), None, "fail"))
                continue
            for r in black_replies(nk, nq, b):
                if r == nq:
                    problems[(rule, "queen captured")].append(state)
                    out.append((rule, (nk, nq), r, "fail"))
                else:
                    out.append((rule, (nk, nq), r, intern((nk, nq, r, nmem))))
        edges[state] = (rule, out)
    return starts, roots, nodes, edges, gaps_at, problems, rule_use


def solve(nodes, edges):
    """Longest line under all choices and replies; None = can fail or cycle."""
    sys.setrecursionlimit(200000)
    value, busy = {}, set()

    def val(s):
        if s in value:
            return value[s]
        if s in busy:
            return None
        busy.add(s)
        rule, out = edges[s]
        best = 0 if out else None
        for _, _, _, tgt in out:
            if tgt == "mate":
                v = 1
            elif tgt == "fail":
                v = None
            else:
                sub = val(nodes[tgt])
                v = None if sub is None else sub + 1
            if v is None:
                best = None
                break
            best = max(best, v)
        busy.discard(s)
        value[s] = best
        return best

    for s in nodes:
        val(s)
    return value


def fmt(state):
    k, q, b, mem = state
    return f"K{name(k)} Q{name(q)} v K{name(b)} [{mem}]"


def rust_memory(text):
    m = re.search(r"next: (\w+)(?:\((\d+)\)| \{ corner: (\d+) \})?", text)
    kind, n, corner = m.group(1), m.group(2), m.group(3)
    return {"Proceed": ("proceed", int(n) if n else 0), "Z4": ("Z4", int(corner) if corner else 0),
            "B1": ("B",), "R1": ("R",), "L1": ("L",), "M": ("M",), "AfterR1": ("R1c",), "AfterB2": ("B2c",)}[kind]


def compare(graph_text):
    nodes, edges = {}, defaultdict(set)
    for line in graph_text.splitlines():
        p = line.rstrip("\n").split("\t")
        if p[0] == "node":
            fen = p[5].split()[0]
            pieces, rows = {}, fen.split("/")
            for i, row in enumerate(rows):
                f = 0
                for ch in row:
                    if ch.isdigit():
                        f += int(ch)
                    else:
                        pieces[ch] = sq(f, 7 - i)
                        f += 1
            nodes[p[1]] = (pieces["K"], pieces["Q"], pieces["k"], rust_memory(p[6]), p[4] if p[2] == "1" else None)
        elif p[0] == "edge":
            edges[p[1]].add((p[3], p[6].split()[0]))
    diffs, examples = Counter(), []
    for idx, (k, q, b, mem, _) in nodes.items():
        gaps = []
        rule, moves, nmem = rules_for(mem, k, q, b, gaps)
        mine = {(name(k) + name(nk) if nk != k else name(q) + name(nq), rule) for nk, nq in moves}
        if mine != edges[idx]:
            key = (str(mem), " ".join(sorted({r for _, r in mine})), " ".join(sorted({r for _, r in edges[idx]})))
            diffs[key] += 1
            if len(examples) < 12:
                examples.append((fmt((k, q, b, mem)), sorted(mine), sorted(edges[idx])))
    return len(nodes), diffs, examples


def run_graph(binary_dir):
    binary = binary_dir / "kqk_daniel"
    return subprocess.run([str(binary), "--quarter", "graph"], check=True,
                          capture_output=True, text=True).stdout


def measure():
    starts, roots, nodes, edges, gaps_at, problems, rule_use = explore()
    value = solve(nodes, edges)
    values = [value[nodes[r]] for r in roots]
    mating = [v for v in values if v is not None]
    firing = Counter(rule for s, (rule, out) in edges.items() if out)
    return {
        "starts": len(starts), "states": len(nodes), "mating_starts": len(mating),
        "max_white_moves": max(mating) if mating else None,
        "mean_longest": sum(mating) / len(mating) if mating else None,
        "gaps": dict(Counter(g for _, gs in gaps_at.values() for g in gs)),
        "gap_examples": [fmt(s) for s in list(gaps_at)[:6]],
        "problems": {f"{r} {w}": len(v) for (r, w), v in problems.items()},
        "problem_examples": {f"{r} {w}": [fmt(s) for s in v[:3]] for (r, w), v in problems.items()},
        "states_where_rule_moves": dict(sorted(firing.items(), key=str)),
        "continue_with_B1_while_caged": STATS["B1 continuation with a cage already present"],
    }


def main():
    global TABLE
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary-dir", type=Path, default=ROOT / "target" / "release")
    parser.add_argument("--output", type=Path, default=ROOT / "target" / "kqk-quarter-document-model.json")
    parser.add_argument("--variant", action="append", default=[])
    args = parser.parse_args()
    TABLE = finish_table((ROOT / "docs" / "methods" / "kqk-quarter-board-method.md").read_text())
    checker = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    result = {"checker_sha256_lf": hashlib.sha256(checker).hexdigest()}
    if args.variant:
        VARIANT.update(args.variant)
        result["variant"] = sorted(VARIANT)
        result["model"] = measure()
        ok = True
    else:
        result["model"] = measure()
        graph = run_graph(args.binary_dir)
        source = graph.split("\n", 1)[0].split("\t")[1]
        n, diffs, examples = compare(graph)
        result["controller"] = {"source": source, "states": n,
                                "graph_payload_sha256": hashlib.sha256(graph.split("\n", 1)[1].encode()).hexdigest(),
                                "differing_states": sum(diffs.values()),
                                "differences": {str(k): v for k, v in diffs.items()},
                                "examples": examples}
        model = result["model"]
        ok = (not diffs and model["mating_starts"] == model["starts"]
              and not model["gaps"] and not model["problems"] and model["states"] == n)
    result["passed"] = ok
    print(json.dumps(result, indent=1, default=str))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=1, default=str) + "\n")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
