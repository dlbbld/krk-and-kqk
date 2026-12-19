"""Independent implementation of the EXPERIMENTAL "corner" KRK rule set, written from the rule text only.

State: (king, rook, black, phase) with phase None (phase one), ("cut", edge) (cut phase) or a push tuple
(right, up, kind) (phase two, adopted). Options select readings of ambiguous phrases.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "checks"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import chess
import krk_king_pursuit_all_starts as k

F, R = chess.square_file, chess.square_rank
EDGES = ("a", "h", "1", "8")

OPT = dict(
    c4_require_improvement=True,   # C4 plays only a square that improves on the current one
    c2_between_inclusive=False,    # C2: "rook between him and Black's king's rank" strict
    c2_alt_needs_condition=False,  # C2 "instead" move does not need the "only if" condition
    c4_fixed_target=False,         # C4(b): distance to the nearer of the opposition squares from each candidate
    oneC_begun_first=True,         # 1.C: "already on the line" checked over all edges before any rook move
    p16_joint=True,                # 1.6 preference: both conditions together
    c1_rook_left_of_target=False,  # C1: no extra condition on the rook's file
    oneC_fallthrough=False,
    c2_blacks_side=False,          # C2: designer's reading "rook on Black's side of him" instead of "between"
    c5_below_king=False,           # C5: designer's reading "lowest square below our king's rank"
        # 1.C "already begun" but the cut phase supplies nothing: go on to 1.2
)


def dist(sq, e):
    return {"a": F(sq), "h": 7 - F(sq), "1": R(sq), "8": 7 - R(sq)}[e]


def nearest(black):
    d = {e: dist(black, e) for e in EDGES}
    m = min(d.values())
    return m, [e for e in EDGES if d[e] == m]


def corner_edges(cf, cr):
    return {"a" if cf == 0 else "h", "1" if cr == 0 else "8"}


def corner_towards(frm, to):
    """Corner on `to`'s side of `frm`, by files and by ranks (None if they share a file or rank)."""
    if F(frm) == F(to) or R(frm) == R(to):
        return None
    return (7 if F(to) > F(frm) else 0, 7 if R(to) > R(frm) else 0)


def picture(e, king, black):
    """Push tuple whose view() is the cut picture: across towards the cut edge, ahead away from our king."""
    if e in ("h", "a"):
        right = 1 if e == "h" else -1
        up = 1 if R(king) <= R(black) else -1
        return (right, up, "file")
    up = 1 if e == "8" else -1
    right = 1 if F(king) <= F(black) else -1
    return (right, up, "rank")


def cut_line_holds(rook, black, e):
    return {"h": F(rook) == F(black) - 1, "a": F(rook) == F(black) + 1,
            "8": R(rook) == R(black) - 1, "1": R(rook) == R(black) + 1}[e]


def landing(rook, black, e):
    if e == "h":
        f = F(black) - 1; return chess.square(f, R(rook)) if 0 <= f < 8 else None
    if e == "a":
        f = F(black) + 1; return chess.square(f, R(rook)) if 0 <= f < 8 else None
    if e == "8":
        r = R(black) - 1; return chess.square(F(rook), r) if 0 <= r < 8 else None
    r = R(black) + 1; return chess.square(F(rook), r) if 0 <= r < 8 else None


def cut_moves(king, rook, black, e):
    av = k.moves(king, rook, black)
    safe = lambda a, b: av.get((a, b)) is not None
    cut = ("cut", e)
    mates = [(a, b, cut) for (a, b), rep in av.items() if rep == []]
    if mates:
        return "C0", mates
    P = picture(e, king, black)
    V = lambda s: k.view(s, P)
    (kx, ky), (rx, ry), (bx, by) = V(king), V(rook), V(black)
    kmoves = [a for (a, b) in av if b == rook and a != king and safe(a, b)]
    rfile = [b for (a, b) in av if a == king and b != rook and V(b)[0] == rx and safe(a, b)]

    # C1
    if by - 2 >= 1:
        T = k.square_at(bx, by - 2, P)
        if king == T and k.rook_behind(king, rook, black):
            lab, mv = k.rule_moves(king, rook, black, P)
            return "C1 begun/" + lab, mv
        if (king != T and T in kmoves and abs(by - ky) >= 2 and ry < by - 2
                and (not OPT["c1_rook_left_of_target"] or rx < bx)):
            return "C1", [(T, rook, P)]
    # C2
    if bx != rx + 1 and bx - 1 >= 0:
        tx = bx - 1
        T = k.square_at(tx, ry, P)
        if OPT["c2_between_inclusive"]:
            between = min(ky, by) < ry <= max(ky, by) if ky < by else min(ky, by) <= ry < max(ky, by)
        else:
            between = min(ky, by) < ry < max(ky, by)
        if OPT["c2_blacks_side"]:
            between = (ry - ky) * (by - ky) > 0
        cond = kx > tx or (kx == tx and between)
        if T == king:
            if cond or not OPT["c2_alt_needs_condition"]:
                if rfile:
                    far = max(k.steps(b, black) for b in rfile)
                    return "C2 alt", [(king, b, cut) for b in rfile if k.steps(b, black) == far]
        elif cond and safe(king, T):
            return "C2", [(king, T, cut)]
    # C3
    if kx == rx:
        c = [a for a in kmoves if V(a)[0] > rx]
        if c:
            return "C3", [(a, rook, cut) for a in c]
    # C4
    if kx > rx and ky != by:
        opps = [k.square_at(bx, y, P) for y in (by - 2, by + 2) if 1 <= y <= 6]
        width = 7 - rx
        if OPT["c4_fixed_target"]:
            near = min(k.steps(king, o) for o in opps)
            opps = [o for o in opps if k.steps(king, o) == near]

        def key(s):
            x = V(s)[0]
            a = abs(x - 6) if width == 3 else 0
            return (a, min(k.steps(s, o) for o in opps))
        c = [a for a in kmoves if V(a)[0] > rx]
        if OPT["c4_require_improvement"]:
            c = [a for a in c if key(a) < key(king)]
        if c:
            best = min(key(a) for a in c)
            return "C4", [(a, rook, cut) for a in c if key(a) == best]
    # C5
    if kx > rx and ky < by and ry >= ky:
        if OPT["c5_below_king"]:
            rfile_c5 = [b for b in rfile if V(b)[1] < ky]
        else:
            rfile_c5 = rfile
        if rfile_c5:
            rfile = rfile_c5
            low = min(V(b)[1] for b in rfile)
            return "C5", [(king, b, cut) for b in rfile if V(b)[1] == low]
    # C6
    if ky < by and ry < ky:
        c = [b for b in rfile if V(b)[1] < ky]
        if c:
            far = max(k.steps(b, black) for b in c)
            return "C6", [(king, b, cut) for b in c if k.steps(b, black) == far]
    # C7
    c = list(rfile)
    if kx == rx and ky != by:
        c = [b for b in c if (V(b)[1] - ky) * (by - ky) > 0]
    if c:
        far = max(k.steps(b, black) for b in c)
        return "C7", [(king, b, cut) for b in c if k.steps(b, black) == far]
    return "C none", []


def phase_one(king, rook, black):
    av = k.moves(king, rook, black)
    safe = lambda a, b: av.get((a, b)) is not None
    mates = [(a, b, None) for (a, b), rep in av.items() if rep == []]
    if mates:
        return "1.1", mates
    m, N = nearest(black)
    # 1.C
    if m <= 2:
        Es = [e for e in N if dist(king, e) <= m]
        begun = [e for e in Es if cut_line_holds(rook, black, e)]
        if OPT["oneC_begun_first"]:
            if begun:
                labs, mv = [], []
                for e in begun:
                    lab, x = cut_moves(king, rook, black, e)
                    labs.append(lab); mv += x
                if mv:
                    return "1.C begun/" + "+".join(labs), mv
                if not OPT["oneC_fallthrough"]:
                    return "1.C begun/none", []
            mv = []
            for e in Es:
                T = landing(rook, black, e)
                if T is not None and T != rook and safe(king, T):
                    mv.append((king, T, ("cut", e)))
            if mv:
                return "1.C move", mv
        else:
            mv, labs = [], []
            for e in Es:
                if e in begun:
                    lab, x = cut_moves(king, rook, black, e); labs.append(lab); mv += x
                else:
                    T = landing(rook, black, e)
                    if T is not None and T != rook and safe(king, T):
                        mv.append((king, T, ("cut", e))); labs.append("move")
            if mv:
                return "1.C/" + "+".join(labs), mv
    lab, mv = k.rule_moves(king, rook, black, None)
    Nset = set(N)
    if lab.startswith("2"):
        pref = [x for x in mv if edges_of_square(k.square_at(7, 7, x[2])) & Nset]
        return "1.2 " + lab, (pref or mv)
    if lab.startswith("5"):
        def ok(r):
            c = corner_towards(r, black)
            return c is not None and corner_edges(*c) & Nset
        pref = [x for x in mv if ok(x[1])]
        return "1.5", (pref or mv)
    if lab.startswith("6"):
        def ok(r):
            c = corner_towards(r, black)
            if OPT["p16_joint"]:
                return c is not None and bool(corner_edges(*c) & Nset)
            return c is not None
        pref = [x for x in mv if ok(x[1])]
        if not OPT["p16_joint"]:
            # lexicographic: first not on Black's lines, then corner
            pref2 = [x for x in pref if corner_edges(*corner_towards(x[1], black)) & Nset]
            pref = pref2 or pref
        return "1.6", (pref or mv)
    return "1." + lab, mv


def edges_of_square(sq):
    out = set()
    if F(sq) == 0: out.add("a")
    if F(sq) == 7: out.add("h")
    if R(sq) == 0: out.add("1")
    if R(sq) == 7: out.add("8")
    return out


def rule_moves(king, rook, black, p=None):
    if p is None:
        return phase_one(king, rook, black)
    if p[0] == "cut":
        return cut_moves(king, rook, black, p[1])
    lab, mv = k.rule_moves(king, rook, black, p)
    return "P2 " + lab, mv
