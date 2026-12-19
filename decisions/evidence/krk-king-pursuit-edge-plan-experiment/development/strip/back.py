import sys, importlib, collections
sys.path.insert(0, ".")
import harness, chess
import krk_king_pursuit_all_starts as k
from krk_king_pursuit_all_starts import view
m = importlib.import_module(sys.argv[1])
R = harness.solve(m.rule_moves)
rules = R["rules"]
par = collections.defaultdict(list)
for s, (lab, perm) in rules.items():
    av = k.moves(*s[:3])
    for a, b, p in perm:
        for x in av[a, b] or []:
            par[(a, b, x, p)].append((s, lab))
target = R["unsafe"][0]
def show(s):
    p = s[3]; fr = p[1:] if p and p[0] == "E" else p
    return f"{harness.fen(s).split()[0]} {p} {[view(q, fr) for q in s[:3]] if fr else ''} [{rules.get(s, ('-',))[0]}]"
s = target
print("TARGET", show(s))
for i in range(int(sys.argv[2]) if len(sys.argv) > 2 else 8):
    ps = par[s]
    if not ps: break
    s, lab = ps[0]
    print(" <-", show(s))
