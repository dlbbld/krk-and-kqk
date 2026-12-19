import sys, pickle, collections
sys.path.insert(0, ".")
import harness
import krk_king_pursuit_all_starts as k
R = harness.solve(k.rule_moves)
harness.report("adopted", R)
pickle.dump(R["length"], open("adopted.len.pkl", "wb"))
