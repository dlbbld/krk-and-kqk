import pickle, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as la, time, sys
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
states, moves, dtm = pickle.load(open("/private/tmp/claude-506/s/995144866266/scratchpad/random/graph.pkl", "rb"))
n = len(states); index = {s: i for i, s in enumerate(states)}
s0 = index[(chess.B1, chess.C2, chess.D3)]
# Black's tablebase choices: replies with the largest DTM
best = [[[j for j in succ if dtm[j] == max(dtm[x] for x in succ)] if succ else [] for _, succ in ms] for ms in moves]
def solve(choice):
    """choice[i][m] = list of (state, prob) for Black's reply after White move m."""
    rows, cols, vals = [], [], []
    for i, ms in enumerate(choice):
        p = 1.0 / len(ms)
        for reps in ms:
            for j, q in reps:
                rows.append(i); cols.append(j); vals.append(p * q)
    P = sp.csr_matrix((vals, (rows, cols)), shape=(n, n))
    return la.spsolve((sp.identity(n, format="csr") - P).tocsc(), np.ones(n))
t = time.time()
uniform = [[[(j, 1 / len(b)) for j in b] for b in bs] for bs in best]
E = solve(uniform)
print(f"Black uniform among tablebase-best replies: start {E[s0]:.2f}, max {E.max():.2f}, mean over all {E.mean():.2f}  ({time.time()-t:.0f}s)")
# worst case among tablebase-best replies: policy iteration
for it in range(50):
    pol = [[[(max(b, key=lambda j: E[j]), 1.0)] if b else [] for b in bs] for bs in best]
    E2 = solve(pol)
    if np.allclose(E2, E, rtol=1e-12, atol=1e-9):
        break
    E = E2
print(f"Black worst case among tablebase-best replies: start {E2[s0]:.2f}, max {E2.max():.2f}, mean {E2.mean():.2f}, iterations {it+1}")
# Black any reply maximising expected time (not tablebase)
allr = [[succ for _, succ in ms] for ms in moves]
E = E2
for it in range(100):
    pol = [[[(max(b, key=lambda j: E[j]), 1.0)] if b else [] for b in bs] for bs in allr]
    E3 = solve(pol)
    if np.allclose(E3, E, rtol=1e-12, atol=1e-9):
        break
    E = E3
print(f"Black maximising White's expected time (any reply): start {E3[s0]:.2f}, max {E3.max():.2f}, iterations {it+1}")
np.save("/private/tmp/claude-506/s/995144866266/scratchpad/random/E_uniform.npy", solve(uniform))
