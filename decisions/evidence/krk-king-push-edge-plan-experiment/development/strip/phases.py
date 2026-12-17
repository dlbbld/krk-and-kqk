import sys, importlib, collections
sys.path.insert(0, ".")
import harness
m = importlib.import_module(sys.argv[1])
R = harness.solve(m.rule_moves)
harness.report(sys.argv[1], R)
L = R["length"]
mx = collections.Counter()
for s, l in L.items():
    p = s[3]
    kind = "one" if p is None else ("E" if p[0] == "E" else "two")
    mx[kind] = max(mx[kind], l)
print("longest remaining from a state in phase:", dict(mx))
# starts whose first rule enters E
ent = [L[s] for s in R["starts"] if R["rules"][s][0].startswith("1.E")]
print("starts entering E at move 1:", len(ent), "longest", max(ent), "mean", sum(ent)/len(ent))
