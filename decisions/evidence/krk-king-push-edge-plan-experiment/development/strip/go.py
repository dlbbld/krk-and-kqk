import sys, time, pickle, importlib
sys.path.insert(0, ".")
import harness
m = importlib.import_module(sys.argv[1]); t = time.time()
R = harness.solve(m.rule_moves)
harness.report(sys.argv[1] + f" ({time.time()-t:.0f}s)", R)
pickle.dump({x: R[x] for x in ("starts", "length", "stuck", "unsafe")}, open(sys.argv[1] + ".pkl", "wb"))
