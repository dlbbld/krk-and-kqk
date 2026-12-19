import sys, time, pickle, importlib
sys.path.insert(0, ".")
import harness
m = importlib.import_module(sys.argv[1]); t = time.time()
R = harness.solve(m.rule_moves)
tag = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
harness.report(tag + f" ({time.time()-t:.0f}s)", R)
pickle.dump({x: R[x] for x in ("starts", "length", "stuck", "unsafe")}, open(tag + ".pkl", "wb"))
