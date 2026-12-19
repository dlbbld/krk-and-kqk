"""Distribution of start lengths and the phase at which long games spend moves."""
import sys, importlib, collections
sys.path.insert(0, ".")
import harness, longest
k = harness.k
m = importlib.import_module(sys.argv[1])
R = harness.solve(m.rule_moves)
harness.report(sys.argv[1], R)
L = R["length"]
c = collections.Counter(L[s] for s in R["starts"] if s in L)
print(sorted(c.items())[-10:])
# for the starts with length >= threshold: frame position of Black at push start
th = int(sys.argv[2]) if len(sys.argv) > 2 else max(c)
pos = collections.Counter()
ex = {}
for s in R["starts"]:
    if L.get(s, 0) < th: continue
    g = longest.game(R, s)
    for i, (st, lab, kk, r, p, x) in enumerate(g):
        if p is not None and p[0] != "E" and (st[3] is None or st[3][0] == "E"):
            key = (lab.split(",")[0], k.view(st[2], p), "move", i + 1)
            pos[key] += 1; ex.setdefault(key, harness.fen(st))
            break
for key, n in pos.most_common(15): print(n, key, ex[key])
