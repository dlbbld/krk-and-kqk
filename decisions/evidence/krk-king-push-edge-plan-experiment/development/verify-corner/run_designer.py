import sys, time
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge")
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge/corner")
import harness as H
import corner_final as D
t=time.time()
R = H.solve(D.rule_moves)
H.report("designer corner_final", R)
print(f"time {time.time()-t:.0f}s")
