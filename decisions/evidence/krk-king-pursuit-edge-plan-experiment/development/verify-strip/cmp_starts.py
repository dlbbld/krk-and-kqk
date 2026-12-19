import sys, pickle, collections
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge/verify-strip")
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge")
import harness as h, verify_strip as v
d = pickle.load(open("/private/tmp/claude-506/s/995144866266/scratchpad/edge/strip/strip_final.len.pkl", "rb"))
print(list(d.keys())); d = d["length"]
R = h.solve(v.rule_moves)
L = R["length"]
diff = collections.Counter()
ex = []
for s in R["starts"]:
    dk = d.get(s)
    if dk != L.get(s):
        diff[(L.get(s), dk)] += 1
        if len(ex) < 5: ex.append((h.fen(s), s[3], L.get(s), dk))
print("B_AFTER_A", v.B_AFTER_A, "starts differing:", sum(diff.values()), dict(list(diff.items())[:10]))
for e in ex: print(" ", e)
