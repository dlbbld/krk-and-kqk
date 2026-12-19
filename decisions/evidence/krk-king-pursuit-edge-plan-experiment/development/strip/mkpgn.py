import sys, importlib
sys.path.insert(0, ".")
import harness, chess, chess.pgn
import krk_king_pursuit_all_starts as k
m = importlib.import_module("strip_final")
fens = sys.argv[1:]
starts = []
for f in fens:
    b = chess.Board(f)
    starts.append((b.king(chess.WHITE), next(iter(b.pieces(chess.ROOK, chess.WHITE))), b.king(chess.BLACK), None))
R = harness.solve(m.rule_moves, starts)
L, rules = R["length"], R["rules"]
out = []
for s, f in zip(starts, fens):
    g = chess.pgn.Game(); g.setup(chess.Board(f))
    g.headers["Event"] = f"EXPERIMENT strip: longest permitted game, {L[s]} White moves"
    g.headers["White"] = "strip variant"; g.headers["Black"] = "longest defence"
    node = g; cur = s
    while True:
        lab, perm = rules[cur]; av = k.moves(*cur[:3]); best = None
        for a, bb, p in perm:
            reps = av[a, bb]
            if reps == [] and L[cur] == 1: best = (a, bb, None, p); break
            for x in reps or []:
                if L[(a, bb, x, p)] == L[cur] - 1: best = (a, bb, x, p); break
            if best: break
        a, bb, x, p = best
        mv = chess.Move(cur[0], a) if a != cur[0] else chess.Move(cur[1], bb)
        node = node.add_variation(mv); node.comment = lab
        if x is None:
            g.headers["Result"] = "1-0"; break
        bk = node.board().king(chess.BLACK)
        node = node.add_variation(chess.Move(bk, x))
        cur = (a, bb, x, p)
    out.append(str(g))
open("strip_longest.pgn", "w").write("\n\n".join(out) + "\n")
print("\n\n".join(out))
