"""Independent implementation of the EXPERIMENT 'minimal' rule text (1.E + edge phase E1-E5).

Written from the rule words only. State: (king, rook, black, p) with
  p = None             phase one
  p = ("edge", w)      edge phase, picture w (one of k.PUSHES, a 'file'-style view of the board)
  p = w                phase two, file push w (adopted rules 2.1-2.5 via k.rule_moves)
Variant switches (module globals) cover the text ambiguities listed in the report.
"""
import sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge")
import chess
import krk_king_pursuit_all_starts as k

# Ambiguity switches (defaults = my primary reading).
E4_FILE_E_SIDEWAYS_FROM_H = True   # rook on e: allow the sideways step h->g (listed in the text)
FALLTHROUGH_1E = True              # 1.E conditions hold but no move: continue with 1.2
BEHIND_PHYSICAL = True             # E2 "rook behind": adopted physical definition (either side by files if Black on king's file)

def V(sq, w):
    return k.view(sq, w)

def edge_pictures(king, black):
    """Edge pictures: views in which our king stands lower than Black (any edge can be the chosen file h)."""
    return [w for w in k.PUSHES if V(king, w)[1] < V(black, w)[1]]

def behind(king, rook, black, w):
    if BEHIND_PHYSICAL:
        return k.rook_behind(king, rook, black)
    (kx, ky), (rx, ry) = V(king, w), V(rook, w)
    return rx < kx and ry < ky

def edge_moves(king, rook, black, w):
    """Edge phase in fixed picture w. Returns (label, [(k, r, p)])."""
    av = k.moves(king, rook, black)
    safe = lambda a, b: av.get((a, b)) is not None
    E = ("edge", w)
    mates = [(a, b, E) for (a, b), rep in av.items() if rep == []]
    if mates:
        return "E1", mates
    (kx, ky), (rx, ry), (bx, by) = V(king, w), V(rook, w), V(black, w)
    # E2
    if kx == bx and by - ky == 2 and behind(king, rook, black, w):
        lab, perm = k.rule_moves(king, rook, black, w)
        return "E2>" + lab, perm
    t = k.square_at(bx, by - 2, w)
    if t is not None and safe(t, rook) and chess.square_distance(t, king) == 1 \
            and k.forward(king, t, w) and behind(t, rook, black, w):
        return "E2", [(t, rook, w)]
    # E3
    if rx != bx - 1 and bx - 1 >= 0:
        if kx > bx - 1 or (bx == 7 and kx == bx - 1 and ky < ry):
            t = k.square_at(bx - 1, ry, w)
            if safe(king, t):
                return "E3", [(king, t, E)]
    # E4
    king_moves = [a for (a, b) in av if b == rook and a != king and safe(a, b)]
    walk = []
    for a in king_moves:
        ax, ay = V(a, w)
        if rx == 4:
            if ax != 6:
                continue
            ok = ay == ky + 1 or (ay == ky and (kx in (5, 7) if E4_FILE_E_SIDEWAYS_FROM_H else kx == 5))
        else:
            ok = k.forward(king, a, w) and ax > rx
        if ok:
            walk.append((a, rook, E))
    if walk:
        return "E4", walk
    # E5
    along = [b for (a, b) in av if a == king and b != rook and safe(a, b) and V(b, w)[0] == rx]
    if along:
        far = max(k.steps(b, black) for b in along)
        return "E5", [(king, b, E) for b in along if k.steps(b, black) == far]
    return "edge stuck", []


def rule_moves(king, rook, black, p=None):
    if p is not None and p[0] == "edge":
        return edge_moves(king, rook, black, p[1])
    if p is not None:
        return k.rule_moves(king, rook, black, p)      # phase two, adopted 2.1-2.5
    av = k.moves(king, rook, black)
    mates = [(a, b, None) for (a, b), rep in av.items() if rep == []]
    if mates:
        return "1.1", mates
    # 1.E
    found, labels, qualified = [], set(), False
    for w in edge_pictures(king, black):
        (kx, ky), (rx, ry), (bx, by) = V(king, w), V(rook, w), V(black, w)
        if bx not in (5, 6, 7) or not ky < by or not kx > bx - 1:
            continue
        if bx == 5 and kx == 7 and by - ky < 4:
            continue
        qualified = True
        if rx == bx - 1:
            lab, perm = edge_moves(king, rook, black, w)
            labels.add("1.E/" + lab)
            found += perm
        else:
            t = k.square_at(bx - 1, ry, w)
            if av.get((king, t)) is not None:
                labels.add("1.E rook")
                found.append((king, t, ("edge", w)))
    if found or (not FALLTHROUGH_1E and qualified):
        return "+".join(sorted(labels)), list(dict.fromkeys(found))
    lab, perm = k.rule_moves(king, rook, black, None)
    return "1:" + lab, perm


if __name__ == "__main__":
    import harness, time
    t0 = time.time()
    R = harness.solve(rule_moves)
    harness.report("verify-minimal", R)
    L = [R["length"][s] for s in R["starts"] if s in R["length"]]
    print("mean exact", sum(L) / len(L) if L else None, "time", round(time.time() - t0, 1))
    import pickle
    pickle.dump({s: R["length"].get(s) for s in R["starts"]}, open(sys.argv[1] if len(sys.argv) > 1 else "/private/tmp/claude-506/s/995144866266/scratchpad/edge/verify-minimal/lengths.pkl", "wb"))
