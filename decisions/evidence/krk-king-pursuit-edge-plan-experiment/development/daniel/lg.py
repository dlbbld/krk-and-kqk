import os, sys, pickle, importlib, collections
sys.path.insert(0, ".")
import harness, tools
from harness import k
m = importlib.import_module(sys.argv[1])
R = pickle.load(open(sys.argv[1] + os.environ.get("TAG", "") + ".pkl", "rb"))
n, pgn = tools.longest_game(R, m.rule_moves); print(n); print(pgn)
L = R["length"]; c = collections.Counter(L[s] for s in R["starts"])
print(sorted(c.items())[-8:])
