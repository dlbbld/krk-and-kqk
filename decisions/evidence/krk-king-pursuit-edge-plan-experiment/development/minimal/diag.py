import sys, importlib, collections, random
sys.path.insert(0, ".")
import harness, chess
import krk_king_pursuit_all_starts as k
def sq(s): return chess.square_name(s)
def show(s): return f"K{sq(s[0])} R{sq(s[1])} k{sq(s[2])} {s[3] if s[3] else ''}"
def cycles(m, R, n=5, seed=0):
    rnd = random.Random(seed)
    L = R["length"]; rules = R["rules"]
    uns = [s for s in R["starts"] if s not in L]
    rnd.shuffle(uns)
    out = []
    for s in uns[:n]:
        path, seen = [], {}
        cur = s
        while cur not in seen:
            seen[cur] = len(path)
            lab, perm = rules[cur]
            av = k.moves(*cur[:3])
            ch = []
            for kk, r, p in perm:
                rep = av[kk, r]
                if rep is None: continue
                for x in rep:
                    c = (kk, r, x, p)
                    if c not in L: ch.append((c, kk, r))
            if not ch: path.append((cur, lab, "STUCK/UNSAFE")); break
            c, kk, r = ch[0]
            path.append((cur, lab, f"K{sq(kk)} R{sq(r)}"))
            cur = c
        i = seen.get(cur, None)
        print("start", show(s), harness.fen(s))
        for j, (st, lab, mv) in enumerate(path):
            mark = "*" if i is not None and j >= i else " "
            print("  ", mark, show(st), "|", lab, "->", mv)
        print()
if __name__ == "__main__":
    import os
    m = importlib.import_module(sys.argv[1])
    R = harness.solve(m.rule_moves)
    harness.report(sys.argv[1], R)
    cycles(m, R, int(sys.argv[2]) if len(sys.argv) > 2 else 5)
