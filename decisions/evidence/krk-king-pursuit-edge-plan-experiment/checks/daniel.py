"""Independent implementation of EXPERIMENT "daniel" from its rule text only.

State: (king, rook, black, phase). phase None = phase one; ("E",) + picture = phase E;
a PUSHES tuple = phase two. A picture is a PUSHES tuple used through k.view: across = picture
file (h = 7), ahead = picture rank (1 = 0). Push corner h8 = (7, 7).

Options (for sensitivity checks; defaults are my reading of the text):
  three_ranks: "abs" (either side) | "above" (rook at least 3 ranks above Black) | "below"
  strip: "strict" (king on a strip file) | "loose" (only the rank-1/adjacency test)
  e7_cascade: False (literal "has no such square" = no legal move there) | True (no permitted move)
  entry_from_cut: False (rook must not already be on the cut file) | True
  fallthrough_12E: True (1.2E without a legal landing square passes to 1.2)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "checks"))
import chess
import krk_king_pursuit_all_starts as k

OPT = dict(three_ranks="abs", strip="strict", e7_cascade=False, entry_from_cut=False)

V = k.view


def edge_dist(sq):
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return min(f, 7 - f, r, 7 - r)


def pictures(king, black):
    out = []
    d = edge_dist(black)
    for P in k.PUSHES:
        (ka, kh), (ba, bh) = V(king, P), V(black, P)
        if 7 - ba == d and kh < bh:
            out.append(P)
    return out


def adjacent(a, b):
    return chess.square_distance(a, b) == 1


def rule_12E(king, rook, black, available):
    found = []
    for P in pictures(king, black):
        (ka, kh), (ra, rh), (ba, bh) = V(king, P), V(rook, P), V(black, P)
        if ba < 5:
            continue
        # (i)
        on_g1 = (ka, kh) == (6, 0)
        cond_i = ka >= ba or (ba == 7 and on_g1)
        if not cond_i:
            continue
        # (ii)
        a = ka in (6, 7) and ba <= ka <= ba + 1
        b = kh == 0 and bh >= 3
        c = ka == ba and bh - kh >= 2
        if not (a or b or c):
            continue
        cut = ba - 1
        if ra == cut and not OPT["entry_from_cut"]:
            continue
        for (nk, nr), rep in available.items():
            if nk != king or nr == rook or rep is None:
                continue
            na, nh = V(nr, P)
            if na != cut:
                continue
            if OPT["three_ranks"] == "abs":
                far = abs(nh - bh) >= 3
            elif OPT["three_ranks"] == "above":
                far = nh - bh >= 3
            else:
                far = bh - nh >= 3
            if not (far or adjacent(nr, king)):
                continue
            if ka == cut and not nh > kh:
                continue
            found.append((king, nr, ("E",) + P))
    return found


def rook_file_moves(king, rook, available, P):
    """Legal rook moves along its picture file: {ahead: (square, replies)}."""
    ra, rh = V(rook, P)
    out = {}
    for (nk, nr), rep in available.items():
        if nk == king and nr != rook and V(nr, P)[0] == ra:
            out[V(nr, P)[1]] = (nr, rep)
    return out


def far_along(king, rook, available, P, push, tag):
    """E.4 style: down as far as it can go, else up as far as it can go."""
    fm = rook_file_moves(king, rook, available, P)
    rh = V(rook, P)[1]
    down = [h for h in fm if h < rh]
    if down:
        sq, rep = fm[min(down)]
        if rep is not None:
            return tag + " down", [(king, sq, push)]
    up = [h for h in fm if h > rh]
    if up:
        sq, rep = fm[max(up)]
        if rep is not None:
            return tag + " up", [(king, sq, push)]
    return None


def phase_E(king, rook, black, phase, available):
    P = phase[1:]
    (ka, kh), (ra, rh), (ba, bh) = V(king, P), V(rook, P), V(black, P)

    def safe(nk, nr):
        return available.get((nk, nr)) is not None

    # E.2 start the push
    lab, perm = k.rule_moves(king, rook, black, None)
    if lab.startswith("2 "):
        return "E.2 " + lab, perm
    # E.3 corner
    if (ba, bh) == (7, 7):
        g6 = k.square_at(6, 5, P)
        if safe(g6, rook):
            return "E.3 corner", [(g6, rook, phase)]
    # E.4 rook out of reach
    if adjacent(black, rook) and not adjacent(king, rook):
        r = far_along(king, rook, available, P, phase, "E.4")
        if r:
            return r
    # E.5 rook closer
    cut = ba - 1
    if ra != cut and cut >= 4:
        cands = []
        for (nk, nr), rep in available.items():
            if nk != king or nr == rook or rep is None or V(nr, P)[0] != cut:
                continue
            nh = V(nr, P)[1]
            if ka > cut or (cut == 6 and (ka, kh) == (6, 0) and nh > kh):
                cands.append((king, nr, phase))
        if cands:
            return "E.5 rook closer", cands
    # E.6 king walk
    if bh >= 2:
        tgt = (min(ra + 2, 7), bh - 2)
        strip = range(ra + 1, 8)

        def dist(a, h):
            return abs(a - tgt[0]) + abs(h - tgt[1])
        now = dist(ka, kh)
        cands = []
        for (nk, nr), rep in available.items():
            if nr != rook or nk == king or rep is None:
                continue
            na, nh = V(nk, P)
            if nh < kh or nh >= bh:
                continue
            in_strip_file = na in strip
            next_all = all(abs(na - f) <= 1 for f in strip)
            if OPT["strip"] == "strict":
                ok = in_strip_file and (nh == 0 or next_all)
            else:
                ok = (nh == 0 and in_strip_file) or next_all
            if not ok:
                continue
            d = dist(na, nh)
            if d < now:
                cands.append((d, nk))
        if cands:
            m = min(d for d, _ in cands)
            return "E.6 king walk", [(nk, rook, phase) for d, nk in cands if d == m]
    # E.7 wait
    fm = rook_file_moves(king, rook, available, P)
    if rh < kh:
        one = [h for h in (rh - 1, rh + 1) if h in fm and h < kh]
        ok = [(king, fm[h][0], phase) for h in one if fm[h][1] is not None]
        if ok:
            return "E.7 wait", ok
        no_square = not ok if OPT["e7_cascade"] else not one
        if no_square and rh == kh - 1 and kh in fm and fm[kh][1] is not None:
            return "E.7 level", [(king, fm[kh][0], phase)]
    r = far_along(king, rook, available, P, phase, "E.7 as E.4")
    if r:
        return r
    for h, tag in ((rh - 1, "down"), (rh + 1, "up")):
        if h in fm and fm[h][1] is not None:
            return "E.7 one " + tag, [(king, fm[h][0], phase)]
    return "E stuck", []


def rule_moves(king, rook, black, phase=None):
    available = k.moves(king, rook, black)
    mates = [(kk, r, phase) for (kk, r), rep in available.items() if rep == []]
    if mates:
        return ("mate" if phase is None else ("E.1 mate" if phase[0] == "E" else "mate")), mates
    if phase is None:
        e = rule_12E(king, rook, black, available)
        if e:
            return "1.2E", e
        return k.rule_moves(king, rook, black, None)
    if phase[0] == "E":
        return phase_E(king, rook, black, phase, available)
    return k.rule_moves(king, rook, black, phase)
