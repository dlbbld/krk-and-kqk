import sys, importlib, collections
sys.path.insert(0, ".")
import harness, chess, chess.pgn
import krk_king_pursuit_all_starts as k
def line(R, s):
    L, rules = R["length"], R["rules"]
    out = []
    while True:
        lab, perm = rules[s]
        av = k.moves(*s[:3])
        best = None
        for kk, r, p in perm:
            rep = av[kk, r]
            if rep == []:
                cand = (0, kk, r, p, None)
            else:
                m = max(L[(kk, r, x, p)] for x in rep)
                x = max(rep, key=lambda x: L[(kk, r, x, p)])
                cand = (m, kk, r, p, x)
            if best is None or cand[0] > best[0]: best = cand
        m, kk, r, p, x = best
        out.append((s, lab, kk, r, p, x))
        if x is None: return out
        s = (kk, r, x, p)
def pgn(R, s):
    b = k.position(*s[:3]); b.turn = chess.WHITE
    g = chess.pgn.Game(); g.setup(b); node = g
    rows = []
    for st, lab, kk, r, p, x in line(R, s):
        mv = chess.Move(st[0], kk) if kk != st[0] else chess.Move(st[1], r)
        san = b.san(mv); b.push(mv); node = node.add_variation(mv); node.comment = lab
        bsan = ""
        if x is not None:
            bm = chess.Move(st[2], x); bsan = b.san(bm); b.push(bm); node = node.add_variation(bm)
        rows.append((san, lab, p, bsan))
    return g, rows
if __name__ == "__main__":
    m = importlib.import_module(sys.argv[1])
    R = harness.solve(m.rule_moves)
    harness.report(sys.argv[1], R)
    L = R["length"]
    mx = max(L[s] for s in R["starts"])
    longs = [s for s in R["starts"] if L[s] == mx]
    print("starts with longest", len(longs))
    hist = collections.Counter(L[s] for s in R["starts"]); print(sorted(hist.items()))
    for s in longs[:int(sys.argv[2]) if len(sys.argv) > 2 else 2]:
        g, rows = pgn(R, s)
        print(harness.fen(s))
        for i, (a, lab, p, b2) in enumerate(rows, 1): print(f"  {i:2d} {a:6s} {lab:28s} {str(p):28s} {b2}")
