import sys, importlib, collections, pickle
sys.path.insert(0, ".")
import harness, chess, chess.pgn
import krk_king_pursuit_all_starts as k
m = importlib.import_module(sys.argv[1])
R = harness.solve(m.rule_moves)
harness.report(sys.argv[1], R)
L, rules = R["length"], R["rules"]
def line(s):
    out = []
    while True:
        lab, perm = rules[s]
        av = k.moves(*s[:3])
        best = None
        for a, b, p in perm:
            reps = av[a, b]
            if reps == []:
                if L[s] == 1: best = (a, b, None, p); break
                continue
            for x in reps:
                c = (a, b, x, p)
                if L[c] == L[s] - 1: best = (a, b, x, p); break
            if best: break
        out.append((s, lab, best))
        if best[2] is None: return out
        s = best
def pgn(s):
    g = chess.pgn.Game(); g.setup(k.position(*s[:3]))
    node = g; b = k.position(*s[:3]); b.turn = chess.WHITE
    for st, lab, (a, bb, x, p) in line(s):
        mv = chess.Move(st[0], a) if a != st[0] else chess.Move(st[1], bb)
        node = node.add_variation(mv); node.comment = lab
        b.push(mv)
        if x is not None:
            mv2 = chess.Move(b.king(chess.BLACK), x); node = node.add_variation(mv2); b.push(mv2)
    return g
mx = max(L[s] for s in R["starts"])
worst = [s for s in R["starts"] if L[s] == mx]
print("longest", mx, "count", len(worst))
hist = collections.Counter(L[s] for s in R["starts"]); print(sorted(hist.items())[-8:])
for s in worst[:2]:
    print(pgn(s)); print()
pickle.dump({"length": L, "starts": R["starts"]}, open(sys.argv[1] + ".len.pkl", "wb"))
