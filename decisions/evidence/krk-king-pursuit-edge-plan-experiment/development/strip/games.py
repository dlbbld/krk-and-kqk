import sys, importlib, collections, random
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
                if L[c] == L[s] - 1: best = c; break
            if best: break
        out.append((s, lab, best))
        if best[2] is None: return out
        s = best
def short(s):
    b = k.position(*s[:3]); toks = []
    for st, lab, (a, bb, x, p) in line(s):
        mv = chess.Move(st[0], a) if a != st[0] else chess.Move(st[1], bb)
        tag = "E" if (p and p[0] == "E") else ("P" if p else "1")
        toks.append(b.san(mv) + "/" + lab.split()[0].replace("adopted", "a" + lab.split()[1] if len(lab.split()) > 1 else "")[:6]); b.push(mv)
        if x is not None:
            mv2 = chess.Move(b.king(chess.BLACK), x); toks.append(b.san(mv2)); b.push(mv2)
    return " ".join(toks)
mx = max(L[s] for s in R["starts"])
thr = int(sys.argv[2]) if len(sys.argv) > 2 else mx
pool = [s for s in R["starts"] if L[s] >= thr]
random.seed(1); random.shuffle(pool)
print("starts >=", thr, ":", len(pool))
for s in pool[:int(sys.argv[3]) if len(sys.argv) > 3 else 6]:
    print(L[s], harness.fen(s).split()[0]); print("   ", short(s))
