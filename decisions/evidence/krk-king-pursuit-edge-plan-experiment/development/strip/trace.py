import sys, importlib, collections
sys.path.insert(0, ".")
import harness, chess
import krk_king_pursuit_all_starts as k
m = importlib.import_module(sys.argv[1])
R = harness.solve(m.rule_moves)
harness.report(sys.argv[1], R)
rules = R["rules"]
par = {}
for s, (lab, perm) in rules.items():
    av = k.moves(*s[:3])
    for a, b, p in perm:
        for x in av.get((a, b)) or []:
            c = (a, b, x, p)
            if c not in par: par[c] = s
bad = R["stuck"] + R["unsafe"]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 3
shown = 0
for t in bad:
    path = [t]
    while path[-1] in par and par[path[-1]][3] is not None and len(path) < 30: path.append(par[path[-1]])
    if path[-1] in par: path.append(par[path[-1]])
    print("----")
    for s in reversed(path): print("  ", harness.fen(s).split()[0], s[3], rules[s][0] if s in rules else "")
    shown += 1
    if shown >= n: break
