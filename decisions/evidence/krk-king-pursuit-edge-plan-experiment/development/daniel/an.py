import os, sys, pickle, importlib, collections
sys.path.insert(0, ".")
import harness
from harness import k
m = importlib.import_module(sys.argv[1])
R = pickle.load(open(sys.argv[1] + os.environ.get("TAG", "") + ".pkl", "rb"))
L = R["length"]; TH = int(sys.argv[2])
def path(s):
    out = []
    while True:
        lab, perm = m.rule_moves(*s); av = k.moves(*s[:3])
        best = None
        for kk, r, p in perm:
            rep = av[kk, r]
            if rep == []: c = (0, None)
            else:
                x = max(rep, key=lambda x: L[(kk, r, x, p)]); c = (L[(kk, r, x, p)], (kk, r, x, p))
            if best is None or c[0] > best[0]: best = c
        out.append((s, lab))
        if best[1] is None: return out
        s = best[1]
c = collections.Counter(); ex = {}
for s in R["starts"]:
    if L[s] >= TH:
        pth = path(s)
        # phase-two entry state
        i = next(i for i, (st, lab) in enumerate(pth) if st[3] is not None and st[3][0] != "E" or lab.startswith("2 "))
        st = pth[i][0]; usedE = any(st2[3] is not None and st2[3][0] == "E" for st2, _ in pth)
        key = (i, usedE)
        c[key] += 1; ex.setdefault(key, (s, st))
for kk, v in sorted(c.items()): print(kk, v, harness.fen(ex[kk][0]), "->", harness.fen(ex[kk][1]))
