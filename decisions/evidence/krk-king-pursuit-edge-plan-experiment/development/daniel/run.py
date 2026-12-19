import sys, time, importlib, os
sys.path.insert(0, ".")
import harness, tools
m = importlib.import_module(sys.argv[1]); t = time.time()
R = harness.solve(m.rule_moves)
harness.report(sys.argv[1] + f" ({time.time()-t:.0f}s)", R)
for s in R["unsafe"][:5]: print("  unsafe", harness.fen(s), s[3], m.rule_moves(*s)[0])
tools.replay(m.rule_moves, verbose="-v" in sys.argv)
if len(R["length"]) and "-g" in sys.argv:
    n, pgn = tools.longest_game(R, m.rule_moves); print(pgn)
import pickle; pickle.dump(R, open(sys.argv[1] + os.environ.get("TAG", "") + ".pkl", "wb"))
