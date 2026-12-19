import sys, pickle, collections, chess, chess.pgn
sys.path.insert(0, ".")
import harness, longest, minimal
import krk_king_pursuit_all_starts as k
R = harness.solve(minimal.rule_moves)
L = R["length"]; S = R["starts"]
A = harness.solve(k.rule_moves)["length"]
mx = max(L[s] for s in S)
print("longest", mx, "mean", sum(L[s] for s in S) / len(S))
d = collections.Counter((L[s] > A[s]) - (L[s] < A[s]) for s in S)
print("shorter", d[-1], "same", d[0], "longer", d[1])
print("max increase", max(L[s] - A[s] for s in S), "max decrease", max(A[s] - L[s] for s in S))
ds = (chess.A1, chess.D1, chess.C2, None); print("Daniel start", L[ds], "adopted", A[ds])
hist = collections.Counter(L[s] for s in S); print(sorted(hist.items()))
longs = sorted([s for s in S if L[s] == mx])
print(len(longs), "longest starts:", [harness.fen(s) for s in longs])
g, rows = longest.pgn(R, longs[0])
g.headers["Event"] = "EXPERIMENT minimal: a longest game"
g.headers["Result"] = "1-0"
open("minimal_longest.pgn", "w").write(str(g) + "\n")
print(g)
g2, rows2 = longest.pgn(R, ds)
g2.headers["Event"] = "EXPERIMENT minimal: Daniel's start, longest permitted line"; g2.headers["Result"] = "1-0"
open("minimal_daniel_start.pgn", "w").write(str(g2) + "\n")
print(g2)
