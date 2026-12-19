"""EXPERIMENT 'strip' x1 (not the adopted method): edge plan with a strip invariant.

Frame p = one of PUSHES; in view(.., p) the strip edge is across 7 and the push corner (7,7).
Phase E state: push = ("E",) + p.
"""
import sys, os
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view, square_at, moves, PUSHES

OPT = {kv.split("=")[0]: int(kv.split("=")[1]) for kv in os.environ.get("OPT", "").split(",") if kv}
def opt(name, default):
    return OPT.get(name, default)

EDGE_FIRST = opt("EDGE_FIRST", 1)     # entry checked before adopted 1.2
ROOK_LOW = opt("ROOK_LOW", 0)         # entry rook square must be at ahead <= our king's
PUSH_FIRST = opt("PUSH_FIRST", 1)     # in E, start the push before rook closer


def V(p, *sqs):
    return [view(s, p) for s in sqs]


def blocking(ka, c):
    """Our king on line ka covers every strip line (c+1..7) one square ahead of him."""
    return ka - 1 <= c + 1 and ka + 1 >= 7


def edge_dist(black):
    f, r = chess.square_file(black), chess.square_rank(black)
    return min(f, 7 - f, r, 7 - r)


def entry(king, rook, black):
    av = moves(king, rook, black)
    d = edge_dist(black)
    if d > 2:
        return [], []
    out, already = [], []
    for p in PUSHES:
        (ka, kh), (ra, rh), (ba, bh) = V(p, king, rook, black)
        if 7 - ba != d:
            continue
        c = ba - 1
        if ka <= c:
            continue
        need = 2 if blocking(ka, c) else 3
        if bh - kh < need:
            continue
        if ra == c:
            already.append(p)
            continue
        for h in range(8):
            t = square_at(c, h, p)
            if t == rook or av.get((king, t)) is None:
                continue
            if ROOK_LOW and h > kh:
                continue
            # not next to Black's king (unless guarded is irrelevant: we demand not attacked)
            if chess.square_distance(t, black) <= 1 and chess.square_distance(t, king) > 1:
                continue
            out.append((king, t, ("E",) + p))
    return out, already


def phaseE(king, rook, black, p):
    av = moves(king, rook, black)
    ok = lambda kk, r: av.get((kk, r)) is not None
    tag = ("E",) + p
    mates = [(kk, r, tag) for (kk, r), rep in av.items() if rep == []]
    if mates:
        return "E1 mate", mates
    (ka, kh), (ra, rh), (ba, bh) = V(p, king, rook, black)
    c = ra

    def push_start():
        # already in opposition with rook behind
        if ka == ba and bh - kh == 2 and ra < ka and rh < kh:
            lab, mv = k.rule_moves(king, rook, black, p)
            return "E2 push begun: " + lab, mv
        t = square_at(ba, bh - 2, p)
        if t is not None and t != king and ok(t, rook) and k.forward(king, t, p) and ra < ba and rh < bh - 2:
            return "E2 start the push", [(t, rook, p)]
        if (ba, bh) == (7, 7):
            t = square_at(6, 5, p)
            if ok(t, rook):
                return "E2 corner", [(t, rook, p)]
        return None

    def rook_away():
        if chess.square_distance(rook, black) == 1 and chess.square_distance(rook, king) > 1:
            got = []
            for h in range(0, kh + 1):
                s = square_at(c, h, p)
                if s != rook and ok(king, s):
                    got.append((king, s, tag))
            if got:
                return "E3 rook away", got
        return None

    def rook_closer():
        if ba > c + 1 and ka > c + 1:
            s = square_at(c + 1, rh, p)
            if ok(king, s) and not (chess.square_distance(s, black) <= 1 and chess.square_distance(s, king) > 1):
                return "E4 rook closer", [(king, s, tag)]
        return None

    for f in ((push_start, rook_away, rook_closer) if PUSH_FIRST else (rook_away, rook_closer, push_start)):
        r = f()
        if r:
            return r
    # E5 king to the blocking line (width 3: middle line)
    if not blocking(ka, c):
        got = []
        for a in range(c + 1, 8):
            if not blocking(a, c):
                continue
            for h in (kh, kh + 1):
                s = square_at(a, h, p)
                if s is not None and s != king and ok(s, rook) and h <= bh - 2:
                    got.append((s, rook, tag))
        if got:
            return "E5 king to the middle", got
    # E6 walk forward
    if bh - kh >= 3:
        got = []
        for a in range(c + 1, 8):
            if blocking(a, c):
                s = square_at(a, kh + 1, p)
                if s is not None and ok(s, rook):
                    got.append((s, rook, tag))
        if got:
            return "E6 walk", got
    # E7 rook below / wait
    got = []
    if rh > kh:
        for h in range(0, kh + 1):
            s = square_at(c, h, p)
            if ok(king, s):
                got.append((king, s, tag))
        if got:
            return "E7 rook down", got
    for h in (rh - 1, rh + 1):
        if 0 <= h <= max(kh - 1, 0) or (kh == 0 and h == 1):
            s = square_at(c, h, p)
            if s is not None and ok(king, s):
                got.append((king, s, tag))
    if got:
        return "E8 wait", got
    return "E none", []


def rule_moves(king, rook, black, push=None):
    if push is not None and push[0] == "E":
        return phaseE(king, rook, black, push[1:])
    if push is not None:
        return k.rule_moves(king, rook, black, push)
    av = moves(king, rook, black)
    mates = [(a, b, None) for (a, b), r in av.items() if r == []]
    if mates:
        return "1.1 mate", mates
    if not EDGE_FIRST:
        lab, mv = k.rule_moves(king, rook, black, None)
        if lab in ("2 opposition", "2 already in opposition"):
            return "adopted " + lab, mv
    out, already = entry(king, rook, black)
    labs = []
    for p in already:
        lab, mv = phaseE(king, rook, black, p)
        labs.append("begun/" + lab.split(":")[0]); out += mv
    if out:
        return "1.E " + " | ".join(sorted(set(labs))), out
    lab, mv = k.rule_moves(king, rook, black, None)
    return "adopted " + lab, mv
