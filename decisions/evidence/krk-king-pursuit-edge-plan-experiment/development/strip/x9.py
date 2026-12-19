"""EXPERIMENT 'strip' x9 (not the adopted method): edge plan with a strip invariant.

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
FWD = opt("FWD", 1)
W1 = opt("W1", 1)          # E2 push only from a width-1 strip
HAND = opt("HAND", 0)      # phase two hands over to E
SLIP = opt("SLIP", 1)
NEAREST = opt("NEAREST", 1)
URGENT = opt("URGENT", 1)
HROW = opt("HROW", 5)
RC2 = opt("RC2", 1)


def V(p, *sqs):
    return [view(s, p) for s in sqs]


def blocking(ka, c):
    """Our king on line ka covers every strip line (c+1..7) one square ahead of him."""
    return ka - 1 <= c + 1 and ka + 1 >= 7


def can_slip(ka, kh, ba, bh, c):
    """Black can reach, next move, a square one row ahead of our king that our king does not cover."""
    return any(bh - kh == 2 and abs(ba - a) <= 1 for a in range(c + 1, 8) if abs(a - ka) >= 2)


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
        if (7 - ba != d) if NEAREST else (7 - ba > 2):
            continue
        c = ba - 1
        if ka <= c:
            continue
        if SLIP:
            if bh - kh < 2 or (not blocking(ka, c) and can_slip(ka, kh, ba, bh, c)):
                continue
        else:
            need = 2 if blocking(ka, c) else 3
            if bh - kh < need:
                continue
        if ra == c:
            if blocking(ka, c) or abs(rh - bh) >= 3 or chess.square_distance(rook, king) <= 1:
                already.append(p)
            continue
        for h in range(8):
            t = square_at(c, h, p)
            if t == rook or av.get((king, t)) is None:
                continue
            if ROOK_LOW and h > kh:
                continue
            if chess.square_distance(t, black) <= 1 and chess.square_distance(t, king) > 1:
                continue
            if not blocking(ka, c) and abs(h - bh) < 3:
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
    walkline = 6 if c == 4 else 7
    guarded = lambda s: chess.square_distance(s, king) <= 1
    attacked = lambda s: chess.square_distance(s, black) <= 1 and not guarded(s)

    def push_start():
        if W1 and c != 6:
            return None
        if (ba, bh) == (7, 7):
            t = square_at(6, 5, p)
            if ok(t, rook):
                return "E2 corner", [(t, rook, p)]
        if ka == ba and bh - kh == 2 and ra < ka and rh < kh:
            lab, mv = k.rule_moves(king, rook, black, p)
            return "E2 push begun: " + lab, mv
        t = square_at(ba, bh - 2, p)
        if t is not None and t != king and ok(t, rook) and (k.forward(king, t, p) or not FWD) and ra < ba and rh < bh - 2:
            return "E2 start the push", [(t, rook, p)]
        return None

    def rook_away():
        if attacked(rook):
            got = []
            for h in range(0, kh + 1):
                s = square_at(c, h, p)
                if s != rook and ok(king, s):
                    got.append((king, s, tag))
            if got:
                return "E3 rook away", got
            far = [(abs(h - bh), h) for h in range(8) if square_at(c, h, p) != rook
                   and ok(king, square_at(c, h, p)) and not attacked(square_at(c, h, p))]
            if far:
                mx = max(far)[0]
                return "E3 rook away far", [(king, square_at(c, h, p), tag) for d, h in far if d == mx]
        return None

    def rook_closer():
        if ba > c + 1 and (ka > c + 1 or (RC2 and ka == c + 1 and rh > kh and blocking(ka, c + 1))):
            s = square_at(c + 1, rh, p)
            if ok(king, s) and not attacked(s):
                return "E4 rook closer", [(king, s, tag)]
        return None

    def urgent():
        if blocking(ka, c):
            return None
        got = []
        for a in range(c + 1, 8):
            if not blocking(a, c):
                continue
            for h in (kh, kh + 1):
                s = square_at(a, h, p)
                if s is not None and s != king and ok(s, rook) and h <= bh - 2:
                    got.append((s, rook, tag))
        return ("E5 king to the middle", got) if got else None

    order = (push_start, rook_closer, urgent, rook_away) if URGENT else (
        (push_start, rook_away, rook_closer) if PUSH_FIRST else (rook_away, rook_closer, push_start))
    for f in order:
        r = f()
        if r:
            return r
    # E5 king to the walking line
    if ka != walkline:
        got = []
        for h in (kh, kh + 1):
            s = square_at(walkline, h, p)
            if s is not None and ok(s, rook) and h <= bh - 2:
                got.append((s, rook, tag))
        if got:
            return "E5 king to the walking line", got
    # E6 walk forward
    if bh - kh >= 3 and ka == walkline:
        s = square_at(ka, kh + 1, p)
        if s is not None and ok(s, rook):
            return "E6 walk", [(s, rook, tag)]
    # E7 rook down
    if rh > kh:
        got = [(king, square_at(c, h, p), tag) for h in range(0, kh + 1) if ok(king, square_at(c, h, p))]
        if got:
            return "E7 rook down", got
    # E8 wait
    got = []
    for h in (rh - 1, rh + 1):
        if 0 <= h <= kh:
            s = square_at(c, h, p)
            if ok(king, s) and not attacked(s):
                got.append((king, s, tag))
    if got:
        return "E8 wait", got
    far = [(abs(h - bh), h) for h in range(8) if h != rh and ok(king, square_at(c, h, p))
           and not attacked(square_at(c, h, p))]
    if far:
        m = max(far)[0]
        return "E8 wait far", [(king, square_at(c, h, p), tag) for d, h in far if d == m]
    return "E none", []


def rule_moves(king, rook, black, push=None):
    if push is not None and push[0] == "E":
        return phaseE(king, rook, black, push[1:])
    if push is not None:
        if HAND:
            (ka, kh), (ra, rh), (ba, bh) = V(push, king, rook, black)
            c = ra
            if c >= 7 - HAND and c < ba and ka > c and bh - kh >= 2 and c < 6 and bh <= HROW and (
                    blocking(ka, c) or not can_slip(ka, kh, ba, bh, c)):
                lab, mv = phaseE(king, rook, black, push)
                return "2.0 to edge/" + lab, mv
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
