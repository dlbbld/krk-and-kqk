"""Find a cycle among unsolved states and print it."""
import os, sys, pickle, importlib, collections, chess
sys.path.insert(0, ".")
import harness
from harness import k
def find_cycle(R, rule_moves, n=3):
    L = R["length"]; un = [s for s in R["seen"] if s not in L and s not in set(R["stuck"]) ]
    unset = set(un)
    def children(s):
        lab, perm = rule_moves(*s); av = k.moves(*s[:3]); out = []
        for kk, r, p in perm:
            for x in av[kk, r] or []:
                c = (kk, r, x, p)
                if c in unset: out.append((lab, c))
        return out
    cnt = collections.Counter(); shown = 0
    import random; random.seed(1)
    for start in random.sample(un, min(len(un), 4000)):
        path = [start]; idx = {start: 0}; s = start
        while True:
            ch = children(s)
            if not ch: break
            lab, c = ch[0]
            if c in idx:
                cyc = path[idx[c]:]
                key = tuple(sorted(rule_moves(*x)[0] for x in cyc))
                cnt[key] += 1
                if cnt[key] == 1 and shown < n:
                    shown += 1
                    print("cycle len", len(cyc))
                    for x in cyc:
                        print("   ", harness.fen(x), x[3], rule_moves(*x)[0])
                break
            idx[c] = len(path); path.append(c); s = c
    for kk, v in cnt.most_common(10): print(v, kk)
if __name__ == "__main__":
    m = importlib.import_module(sys.argv[1])
    R = pickle.load(open(sys.argv[1] + os.environ.get("TAG", "") + ".pkl", "rb"))
    find_cycle(R, m.rule_moves, int(sys.argv[2]) if len(sys.argv) > 2 else 3)
