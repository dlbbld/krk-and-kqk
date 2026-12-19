import sys, importlib, collections
sys.path.insert(0, ".")
import harness, chess
m = importlib.import_module(sys.argv[1])
R = harness.solve(m.rule_moves)
harness.report(sys.argv[1], R)
L = R["length"]
def ed(b):
    f, r = chess.square_file(b), chess.square_rank(b); return min(f, 7-f, r, 7-r)
by = collections.defaultdict(list)
for s in R["starts"]:
    by[ed(s[2])].append(L[s])
for d in sorted(by): print("black edge dist", d, "max", max(by[d]), "mean %.2f" % (sum(by[d])/len(by[d])), "n", len(by[d]), "n>=30", sum(x >= 30 for x in by[d]))
