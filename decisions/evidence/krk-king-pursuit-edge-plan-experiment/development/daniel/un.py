import os, sys, pickle, importlib, collections
sys.path.insert(0, ".")
import harness
from harness import k
m = importlib.import_module(sys.argv[1])
R = pickle.load(open(sys.argv[1] + os.environ.get("TAG", "") + ".pkl", "rb"))
L = R["length"]
un = [s for s in R["seen"] if s not in L]
E = [s for s in un if s[3] is not None]
print(len(un), "unsolved;", len(E), "in phase E")
c = collections.Counter()
for s in E:
    p = s[3][1]
    K, Rr, B = (k.view(x, p) for x in s[:3])
    c[(K, Rr, B)] += 1
pat = collections.Counter((K[1] <= 1, B[1] <= 1, K[0]==Rr[0]) for (K, Rr, B) in c)
print(pat)
import random; random.seed(2)
for s in random.sample(E, 12):
    p = s[3][1]
    print(harness.fen(s), p, [k.view(x, p) for x in s[:3]], m.rule_moves(*s)[0])
