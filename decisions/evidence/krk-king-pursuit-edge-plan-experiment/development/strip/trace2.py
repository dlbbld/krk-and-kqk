import sys, importlib, chess
sys.path.insert(0, ".")
import harness
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view
m = importlib.import_module(sys.argv[1])
fen = sys.argv[2].replace("_", " ")
b = chess.Board(fen if " " in fen else fen + " w - - 0 1")
s0 = (b.king(chess.WHITE), next(iter(b.pieces(chess.ROOK, chess.WHITE))), b.king(chess.BLACK), None)
starts = [s0]
R = harness.solve(m.rule_moves, starts)
L, rules = R["length"], R["rules"]
s = s0
while True:
    lab, perm = rules[s]
    av = k.moves(*s[:3]); best = None
    for a, bb, p in perm:
        reps = av[a, bb]
        if reps == [] and L[s] == 1: best = (a, bb, None, p); break
        for x in reps or []:
            if L[(a, bb, x, p)] == L[s] - 1: best = (a, bb, x, p); break
        if best: break
    p = s[3]; fr = p[1:] if p and p[0] == "E" else p
    coords = [view(q, fr) for q in s[:3]] if fr else ""
    print(L[s], harness.fen(s).split()[0], p, "K,R,B=", coords, lab)
    if best[2] is None: break
    s = best
