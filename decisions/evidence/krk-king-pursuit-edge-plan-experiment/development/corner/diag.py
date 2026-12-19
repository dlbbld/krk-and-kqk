"""Run a variant and show sample cycles among unsolved states."""
import sys, time, importlib, collections, random
sys.path.insert(0, ".")
import harness
k = harness.k
import chess

def san(s, kk, r):
    b = k.position(*s[:3])
    mv = chess.Move(s[0], kk) if kk != s[0] else chess.Move(s[1], r)
    return b.san(mv)

def cycle(R, s, limit=60):
    L = R["length"]; path = []; seen = {}
    while s not in seen and len(path) < limit:
        seen[s] = len(path)
        lab, perm = R["rules"][s]
        av = k.moves(*s[:3])
        nxt = None
        for kk, r, p in perm:
            rep = av[kk, r]
            if rep is None: path.append((s, lab, san(s, kk, r) + "(UNSAFE)", None)); return path
            for x in rep:
                c = (kk, r, x, p)
                if c not in L:
                    nxt = (c, san(s, kk, r)); break
            if nxt: break
        if not nxt:
            path.append((s, lab, "STUCK", None)); return path
        c, m = nxt
        b = k.position(kk, r, None) if False else None
        path.append((s, lab, m, c))
        s = c
    return path

def show(R, s):
    path = cycle(R, s)
    print("start", harness.fen(s), s[3])
    for st, lab, m, c in path:
        bl = chess.square_name(c[2]) if c else ""
        print(f"   {harness.fen(st).split()[0]:28s} {str(st[3]):28s} {lab:30s} {m} ... K{bl}")

if __name__ == "__main__":
    m = importlib.import_module(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    R = harness.solve(m.rule_moves)
    harness.report(sys.argv[1], R)
    bad = [s for s in R["starts"] if s not in R["length"]]
    random.seed(1)
    for s in random.sample(bad, min(n, len(bad))):
        show(R, s)
