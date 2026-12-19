import sys, json, time
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge")
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge/verify-corner")
import harness as H
import corner_verify as C

for kv in sys.argv[1:]:
    key, val = kv.split("=")
    C.OPT[key] = val == "1"
t = time.time()
R = H.solve(C.rule_moves)
H.report("corner " + " ".join(sys.argv[1:]), R)
print(f"time {time.time()-t:.0f}s")
L = [R["length"][s] for s in R["starts"] if s in R["length"]]
bad = [s for s in R["starts"] if s not in R["length"]]
for s in bad[:5]:
    print("  unsolved start", H.fen(s))
for s in R["unsafe"][:5]:
    print("  unsafe", H.fen(s), s[3], R["rules"][s][0])
