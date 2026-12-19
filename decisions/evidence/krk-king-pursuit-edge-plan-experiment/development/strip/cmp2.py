import sys, pickle, collections, importlib
sys.path.insert(0, ".")
import harness
A = pickle.load(open("adopted.len.pkl", "rb"))
m = importlib.import_module(sys.argv[1])
R = harness.solve(m.rule_moves)
harness.report(sys.argv[1], R)
L = R["length"]
starts = R["starts"]
h = collections.Counter((A[s], L[s]) for s in starts)
print("adopted length of new >=31 starts:", collections.Counter(A[s] for s in starts if L[s] >= 31))
print("new length of adopted >=36 starts:", collections.Counter(L[s] for s in starts if A[s] >= 36))
worse = [s for s in starts if L[s] > A[s]]
print("starts made longer:", len(worse), "max increase", max((L[s]-A[s] for s in worse), default=0))
print("hist new:", sorted(collections.Counter(L[s] for s in starts).items()))
print("hist adopted:", sorted(collections.Counter(A[s] for s in starts).items()))
