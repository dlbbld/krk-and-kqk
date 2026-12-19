"""Independent implementation of the EXPERIMENT "strip" rule text (written from the words only).

State: (king, rook, black, phase) with phase None (phase one), ("E", right, up, kind) (phase E in the
edge picture of that push), or a push tuple (phase two, adopted rules).

Switches for ambiguities in the text:
  MIRROR    True: the edge picture may mirror the board (both orientations along an edge, as the
            adopted pushes do); False: only one orientation per edge (pure rotation).
  B_AFTER_A True: 1.E b applies whenever a does not supply a move (also when the rook is on the
            cut file but fails a's extra condition); False: b only when the rook is not on the cut file.
"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "checks"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import chess
import krk_king_pursuit_all_starts as k

MIRROR = os.environ.get("MIRROR", "1") == "1"
B_AFTER_A = os.environ.get("B_AFTER_A", "1") == "1"

view, square_at, forward = k.view, k.square_at, k.forward
FILE_PICTURES = list(k.PUSHES)  # every adopted push picture; across=7 is "file h", ahead is rank


def rotation_only(push):
    """One orientation per edge: the picture reached by turning (no mirror)."""
    right, up, kind = push
    # Turning the board keeps orientation (determinant +1). The view map (x, y) with the given flips
    # and swap has determinant right*up*(+1 for file, -1 for rank).
    return right * up * (1 if kind == "file" else -1) == 1


PICTURES = FILE_PICTURES if MIRROR else [p for p in FILE_PICTURES if rotation_only(p)]


def edge_pictures(king, black):
    """Edge pictures: Black's nearest edge is file h and our king stands on a lower rank."""
    dist = {p: 7 - view(black, p)[0] for p in FILE_PICTURES}
    near = min(dist.values())
    return [p for p in PICTURES if dist[p] == near and view(king, p)[1] < view(black, p)[1]]


def guards(k_across, width, rook, king, push):
    if width == 1:
        if k_across == 7:
            return True
        r_across, r_ahead = view(rook, push)
        return k_across == 6 and r_across == 6 and r_ahead > view(king, push)[1]
    if width == 2:
        return k_across in (6, 7)
    return k_across == 6


def phase_e(king, rook, black, push, av):
    """Phase E rules E1-E9 in the edge picture `push`. Returns (label, moves)."""
    E = ("E",) + push
    safe = lambda kk, rr: av.get((kk, rr)) is not None
    mates = [(kk, rr, E) for (kk, rr), rep in av.items() if rep == []]
    if mates:
        return "E1", mates
    (ka, kh), (ra, rh), (ba, bh) = view(king, push), view(rook, push), view(black, push)
    width = 7 - ra  # cut file = rook's file in phase E
    # E2
    if ra == 6:
        if (ba, bh) == (7, 7):
            g6 = square_at(6, 5, push)
            if safe(g6, rook) and g6 != king:
                return "E2a", [(g6, rook, push)]
        if ka == ba and bh - kh == 2 and rh < kh:
            lab, mv = k.rule_moves(king, rook, black, push)
            return "E2b->" + lab, mv
        t = square_at(ba, bh - 2, push)
        if (t is not None and t != king and chess.square_distance(t, king) == 1 and safe(t, rook)
                and forward(king, t, push) and rh < bh - 2):
            return "E2c", [(t, rook, push)]
    # E3
    nxt = ra + 1
    if (ba != nxt and ka > nxt) or (nxt == 6 and ba == 7 and ka == 6 and kh < rh):
        sq = square_at(nxt, rh, push)
        if safe(king, sq):
            return "E3", [(king, sq, E)]
    # E4
    if not guards(ka, width, rook, king, push):
        t = [square_at(6, h, push) for h in (kh, kh + 1) if bh - h >= 2]
        t = [s for s in t if s is not None and s != king and chess.square_distance(s, king) == 1
             and safe(s, rook)]
        if t:
            return "E4", [(s, rook, E) for s in t]
    file_moves = [rr for (kk, rr) in av if kk == king and rr != rook and view(rr, push)[0] == ra
                  and safe(kk, rr)]

    def farthest():
        if not file_moves:
            return []
        far = max(abs(view(r, push)[1] - bh) for r in file_moves)
        return [(king, r, E) for r in file_moves if abs(view(r, push)[1] - bh) == far]

    # E5
    if chess.square_distance(black, rook) == 1 and chess.square_distance(king, rook) > 1:
        low = [(king, r, E) for r in file_moves if view(r, push)[1] <= kh]
        mv = low or farthest()
        if mv:
            return "E5", mv
    # E6
    walking = 7 if width <= 2 else 6
    if ka != walking:
        t = [square_at(walking, h, push) for h in (kh, kh + 1) if bh - h >= 2]
        t = [s for s in t if s is not None and chess.square_distance(s, king) == 1 and safe(s, rook)]
        if t:
            return "E6", [(s, rook, E) for s in t]
    # E7
    if ka == walking and bh - kh >= 3:
        s = square_at(ka, kh + 1, push)
        if s is not None and safe(s, rook):
            return "E7", [(s, rook, E)]
    # E8
    if rh > kh:
        mv = [(king, r, E) for r in file_moves if view(r, push)[1] <= kh]
        if mv:
            return "E8", mv
    # E9
    mv = [(king, r, E) for r in file_moves if abs(view(r, push)[1] - rh) == 1 and view(r, push)[1] <= kh]
    mv = mv or farthest()
    return "E9", mv


def rule_1e(king, rook, black, av):
    found, labs = [], set()
    for p in edge_pictures(king, black):
        (ka, kh), (ra, rh), (ba, bh) = view(king, p), view(rook, p), view(black, p)
        if ba < 5:
            continue
        cut, width = ba - 1, 8 - ba
        if not (ka >= ba and bh - kh >= 2):
            continue
        g = guards(ka, width, rook, king, p)
        if not g and not (bh - kh > 2 or ka == ba):
            continue
        a_ok = ra == cut and (g or abs(rh - bh) >= 3 or chess.square_distance(rook, king) == 1)
        if a_ok:
            lab, mv = phase_e(king, rook, black, p, av)
            if mv:
                found += mv; labs.add("1.Ea/" + lab)
            continue
        if ra == cut and not B_AFTER_A:
            continue
        mv = [(king, rr, ("E",) + p) for (kk, rr) in av if kk == king and rr != rook
              and view(rr, p)[0] == cut and av[kk, rr] is not None
              and (g or abs(view(rr, p)[1] - bh) >= 3)]
        if mv:
            found += mv; labs.add("1.Eb")
    if found:
        return "+".join(sorted(labs)) if len(labs) < 3 else "1.E multi", sorted(set(found), key=str)
    return None


def rule_moves(king, rook, black, phase=None):
    av = k.moves(king, rook, black)
    if phase is None:
        mates = [(kk, rr, None) for (kk, rr), rep in av.items() if rep == []]
        if mates:
            return "1.1 mate", mates
        r = rule_1e(king, rook, black, av)
        if r:
            return r
        lab, mv = k.rule_moves(king, rook, black, None)
        return "1:" + lab, mv
    if phase[0] == "E":
        return phase_e(king, rook, black, tuple(phase[1:]), av)
    lab, mv = k.rule_moves(king, rook, black, phase)
    return "2:" + lab, mv
