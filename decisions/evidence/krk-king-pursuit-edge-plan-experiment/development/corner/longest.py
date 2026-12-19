"""Longest game of a variant: White picks the permitted move keeping the remaining length maximal, Black too."""
import sys, importlib, chess, chess.pgn
sys.path.insert(0, ".")
import harness
k = harness.k

def game(R, s):
    L = R["length"]; out = []
    while True:
        lab, perm = R["rules"][s]
        av = k.moves(*s[:3])
        best = None
        for kk, r, p in perm:
            rep = av[kk, r]
            if rep == []:
                cand = (0, kk, r, p, None)
            else:
                cand = (max(L.get((kk, r, x, p), 999) for x in rep), kk, r, p,
                        max(rep, key=lambda x: (L.get((kk, r, x, p), 999), -x)))
            if best is None or cand[0] > best[0]: best = cand
        n, kk, r, p, x = best
        out.append((s, lab, kk, r, p, x))
        if x is None: return out
        s = (kk, r, x, p)

def pgn(R, s, event):
    g = chess.pgn.Game(); g.headers["Event"] = event; b = k.position(*s[:3]); b.turn = chess.WHITE
    g.setup(b); node = g
    for st, lab, kk, r, p, x in game(R, s):
        mv = chess.Move(st[0], kk) if kk != st[0] else chess.Move(st[1], r)
        node = node.add_variation(mv, comment=lab + ("" if p is None else f" {p}"))
        if x is not None:
            node = node.add_variation(chess.Move(st[2], x))
    g.headers["Result"] = "1-0"
    return g

if __name__ == "__main__":
    m = importlib.import_module(sys.argv[1])
    R = harness.solve(m.rule_moves)
    harness.report(sys.argv[1], R)
    L = R["length"]
    sol = [s for s in R["starts"] if s in L]
    mx = max(L[s] for s in sol)
    worst = [s for s in sol if L[s] == mx]
    print(len(worst), "starts of length", mx)
    for s in worst[: int(sys.argv[2]) if len(sys.argv) > 2 else 1]:
        print(pgn(R, s, f"{sys.argv[1]} longest {mx}"))
