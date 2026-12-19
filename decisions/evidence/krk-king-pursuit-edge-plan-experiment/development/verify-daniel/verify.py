"""Independent implementation of EXPERIMENT "daniel" (rule 1.2E and phase E), written from the rule text only.

State: (king, rook, black, phase) with phase None (phase one), ("E", picture) or a push (phase two).
A picture is one of k.PUSHES used as a board symmetry: view(square, picture) = (file x, rank y) in the
edge picture, so file h is x == 7 and rank 1 is y == 0.
"""
import sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge")
import chess
import krk_king_pursuit_all_starts as k
import harness

view, square_at = k.view, k.square_at
dist = chess.square_distance

# Variant switches for text ambiguities (defaults = my primary reading).
OPT = dict(
    entry_rook_already_on_cut=False,  # 1.2E: may a rook already on the cut file move along it?
    entry_three_ranks="abs",          # 1.2E: "at least three ranks from Black" = abs | below
    strip="strict",                   # E.6: strict = in strip AND (rank 1 or covers); loose = rank 1 or covers
    e2_any_direction=True,            # E.2: 1.2 in any push direction (True) or only the picture's (False)
)


def pictures(king, black):
    """Edge pictures: nearest edge of Black is file h, our king on a lower rank."""
    d = min(chess.square_file(black), 7 - chess.square_file(black),
            chess.square_rank(black), 7 - chess.square_rank(black))
    out = []
    for pic in k.PUSHES:
        bx, by = view(black, pic)
        if 7 - bx == d and view(king, pic)[1] < by:
            out.append(pic)
    return out


def rook_line(king, rook, black, pic, direction):
    """Squares the rook can reach moving along its file in the picture (direction +1 up, -1 down), nearest first."""
    rx, ry = view(rook, pic)
    out, y = [], ry + direction
    while 0 <= y < 8:
        sq = square_at(rx, y, pic)
        if sq in (king, black):
            break
        out.append(sq)
        y += direction
    return out


def entry_moves(king, rook, black, avail):
    """Rule 1.2E."""
    found = []
    for pic in pictures(king, black):
        (kx, ky), (rx, ry), (bx, by) = (view(s, pic) for s in (king, rook, black))
        if bx < 5 or not ky < by:
            continue
        cond_i = kx >= bx or (bx == 7 and (kx, ky) == (6, 0))
        cond_ii = ((kx in (6, 7) and bx <= kx <= bx + 1)
                   or (ky == 0 and by >= 3)
                   or (kx == bx and by - ky >= 2))
        if not (cond_i and cond_ii):
            continue
        cut = bx - 1
        if rx == cut and not OPT["entry_rook_already_on_cut"]:
            continue
        for (nk, nr), rep in avail.items():
            if nk != king or nr == rook or rep is None:
                continue
            nx, ny = view(nr, pic)
            if nx != cut:
                continue
            if OPT["entry_three_ranks"] == "abs":
                far = abs(ny - by) >= 3
            else:
                far = by - ny >= 3
            if not (far or dist(nr, king) == 1):
                continue
            if kx == cut and not ny > ky:
                continue
            found.append((king, nr, ("E", pic)))
    return found


def rook_far(king, rook, black, pic, avail):
    """E.4: down its file as far as it can go; if not permitted or not possible, up as far as it can go."""
    for direction in (-1, 1):
        line = rook_line(king, rook, black, pic, direction)
        if line and avail.get((king, line[-1])) is not None:
            return [line[-1]]
    return []


def phase_e(king, rook, black, pic, avail):
    st = ("E", pic)

    def safe(nk, nr):
        return avail.get((nk, nr)) is not None

    (kx, ky), (rx, ry), (bx, by) = (view(s, pic) for s in (king, rook, black))
    # E.2
    lab, perm = k.rule_moves(king, rook, black, None)
    if lab.startswith("2 "):
        if not OPT["e2_any_direction"]:
            perm = [m for m in perm if m[2] == pic]
        if perm:
            return "E.2 " + lab, perm
    # E.3
    if (bx, by) == (7, 7):
        g6 = square_at(6, 5, pic)
        if safe(g6, rook):
            return "E.3 corner", [(g6, rook, st)]
    # E.4
    if dist(black, rook) == 1 and dist(king, rook) != 1:
        r = rook_far(king, rook, black, pic, avail)
        if r:
            return "E.4 rook out of reach", [(king, r[0], st)]
    # E.5
    cut = bx - 1
    if rx != cut and cut >= 4 and (kx > cut or (cut == 6 and (kx, ky) == (6, 0))):
        found = []
        for (nk, nr), rep in avail.items():
            if nk == king and nr != rook and rep is not None and view(nr, pic)[0] == cut:
                if cut == 6 and (kx, ky) == (6, 0) and not view(nr, pic)[1] > ky and not kx > cut:
                    continue
                found.append((king, nr, st))
        if found:
            return "E.5 rook closer", found
    # E.6
    if by >= 2:
        tx, ty = min(rx + 2, 7), by - 2
        strip = range(rx + 1, 8)

        def d(x, y):
            return abs(x - tx) + abs(y - ty)

        cands = []
        for (nk, nr), rep in avail.items():
            if nr != rook or nk == king or rep is None:
                continue
            nx, ny = view(nk, pic)
            if ny < ky or ny >= by or d(nx, ny) >= d(kx, ky):
                continue
            covers = all(abs(nx - f) <= 1 for f in strip)
            if OPT["strip"] == "strict":
                ok = nx > rx and (ny == 0 or covers)
            else:
                ok = ny == 0 or covers
            if ok:
                cands.append((d(nx, ny), nk))
        if cands:
            best = min(c[0] for c in cands)
            return "E.6 king walk", [(nk, rook, st) for dd, nk in cands if dd == best]
    # E.7
    targets = []
    if ry < ky:
        ys = [y for y in (ry - 1, ry + 1) if 0 <= y < ky]
        if ys:
            targets = [square_at(rx, y, pic) for y in ys]
        elif ry == ky - 1:
            targets = [square_at(rx, ry + 1, pic)]
    else:
        targets = rook_far(king, rook, black, pic, avail)
    ok = [t for t in targets if safe(king, t)]
    if ok:
        return "E.7 wait", [(king, t, st) for t in ok]
    for y in (ry - 1, ry + 1):
        t = square_at(rx, y, pic)
        if t is not None and safe(king, t):
            return "E.7 fallback", [(king, t, st)]
    return "E stuck", []


def rule_moves(king, rook, black, phase=None):
    avail = k.moves(king, rook, black)
    if isinstance(phase, tuple) and phase and phase[0] == "E":
        mates = [(nk, nr, phase) for (nk, nr), rep in avail.items() if rep == []]
        if mates:
            return "E.1 mate", mates
        return phase_e(king, rook, black, phase[1], avail)
    if phase is not None:
        return k.rule_moves(king, rook, black, phase)
    mates = [(nk, nr, None) for (nk, nr), rep in avail.items() if rep == []]
    if mates:
        return "1.1 mate", mates
    e = entry_moves(king, rook, black, avail)
    if e:
        return "1.2E cut", e
    return k.rule_moves(king, rook, black, None)


if __name__ == "__main__":
    import json
    for arg in sys.argv[1:]:
        key, val = arg.split("=")
        OPT[key] = json.loads(val) if val not in ("abs", "below", "strict", "loose") else val
    print(OPT)
    R = harness.solve(rule_moves)
    harness.report("verify-daniel", R)
    import pickle
    L = {s: R["length"][s] for s in R["starts"] if s in R["length"]}
    print("mean exact", sum(L.values()) / len(L) if L else None)
    tag = "_".join(sys.argv[1:]) or "default"
    with open(f"/private/tmp/claude-506/s/995144866266/scratchpad/edge/verify-daniel/len_{tag}.pkl", "wb") as f:
        pickle.dump(R["length"], f)
