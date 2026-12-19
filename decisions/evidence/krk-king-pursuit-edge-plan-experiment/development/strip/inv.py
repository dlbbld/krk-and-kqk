import sys, importlib, collections
sys.path.insert(0, ".")
import harness, chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view
m = importlib.import_module(sys.argv[1])
R = harness.solve(m.rule_moves)
harness.report(sys.argv[1], R)
rules = R["rules"]
def inv(s):
    p = s[3]
    if not p or p[0] != "E": return True
    (ka, kh), (ra, rh), (ba, bh) = [view(x, p[1:]) for x in s[:3]]
    return ka > ra and ba > ra and bh - kh >= 2
def show(s): return f"{harness.fen(s)} {s[3]} [{rules[s][0] if s in rules else '-'}]"
bad = collections.Counter(); ex = {}
for s, (lab, perm) in rules.items():
    if not inv(s): continue
    av = k.moves(*s[:3])
    for a, b, p in perm:
        for x in av[a, b] or []:
            c = (a, b, x, p)
            if not inv(c):
                bad[lab] += 1; ex.setdefault(lab, []).append((s, c))
print("invariant breaks:", bad)
for lab, l in ex.items():
    for s, c in l[:4]: print(" ", show(s), "->", harness.fen(c))
uns = [s for s in R["seen"] if s not in R["length"]]
print("unsolved violating invariant:", sum(not inv(s) for s in uns), "of", len(uns))
